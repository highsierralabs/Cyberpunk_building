"""A small node-graph builder for the atmosphere's Geometry Nodes and compositor groups.

`Graph(name, tree)` makes a node group (replacing one of that name); `math`, `vmath`,
`xyz`, `sep`, `attr` add nodes and return output sockets, so a formula reads as nested
calls. Inputs given as sockets are linked, numbers are set as default values.

`loop_time(g, offset, period)` is the one clock every animated part uses: the integer frame
within the loop, `floored_mod(frame - 1 + offset, period)`. Frames are whole numbers and
`period` divides `core.anim.LOOP_FRAMES`, so frame 289 gives exactly the value of frame 1
(float32 holds such integers exactly): the seam is exact by construction, not by tolerance.
"""
import bpy

from cpb.core import anim


class Graph:
    """A node group under construction."""

    def __init__(self, name, tree="GeometryNodeTree"):
        old = bpy.data.node_groups.get(name)
        if old is not None:
            bpy.data.node_groups.remove(old)
        self.ng = bpy.data.node_groups.new(name, tree)
        self.nodes, self.links = self.ng.nodes, self.ng.links
        self._n = 0

    # -- plumbing
    def new(self, kind, **props):
        n = self.nodes.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        n.location = ((self._n % 12) * 190.0, -(self._n // 12) * 220.0)
        self._n += 1
        return n

    def feed(self, sock, v):
        """Link a socket into sock, or set its default value."""
        if isinstance(v, bpy.types.NodeSocket):
            self.links.new(v, sock)
        elif v is not None:
            sock.default_value = v
        return sock

    # -- maths
    def math(self, op, a, b=None, c=None, clamp=False):
        n = self.new("ShaderNodeMath", operation=op, use_clamp=clamp)
        self.feed(n.inputs[0], a)
        if b is not None:
            self.feed(n.inputs[1], b)
        if c is not None:
            self.feed(n.inputs[2], c)
        return n.outputs[0]

    def vmath(self, op, a, b=None, scale=None):
        n = self.new("ShaderNodeVectorMath", operation=op)
        self.feed(n.inputs[0], a)
        if b is not None:
            self.feed(n.inputs[1], b)
        if scale is not None:
            self.feed(n.inputs["Scale"], scale)
        return n.outputs["Vector"] if op not in ("LENGTH", "DOT_PRODUCT", "DISTANCE") else n.outputs["Value"]

    def xyz(self, x=0.0, y=0.0, z=0.0):
        n = self.new("ShaderNodeCombineXYZ")
        self.feed(n.inputs["X"], x)
        self.feed(n.inputs["Y"], y)
        self.feed(n.inputs["Z"], z)
        return n.outputs["Vector"]

    def sep(self, v):
        n = self.new("ShaderNodeSeparateXYZ")
        self.feed(n.inputs[0], v)
        return n.outputs["X"], n.outputs["Y"], n.outputs["Z"]

    def map_range(self, v, a, b, c, d, interp="LINEAR", clamp=True):
        n = self.new("ShaderNodeMapRange", interpolation_type=interp, clamp=clamp)
        self.feed(n.inputs["Value"], v)
        self.feed(n.inputs["From Min"], a)
        self.feed(n.inputs["From Max"], b)
        self.feed(n.inputs["To Min"], c)
        self.feed(n.inputs["To Max"], d)
        return n.outputs["Result"]

    # -- geometry nodes
    def attr(self, name, dtype="FLOAT"):
        n = self.new("GeometryNodeInputNamedAttribute", data_type=dtype)
        n.inputs["Name"].default_value = name
        return n.outputs["Attribute"]

    def position(self):
        return self.new("GeometryNodeInputPosition").outputs["Position"]

    def frame(self):
        return self.new("GeometryNodeInputSceneTime").outputs["Frame"]

    def camera_location(self):
        """The scene's active camera's world location (the origin when there is none)."""
        cam = self.new("GeometryNodeInputActiveCamera")
        info = self.new("GeometryNodeObjectInfo", transform_space="ORIGINAL")
        self.links.new(cam.outputs[0], info.inputs["Object"])
        return info.outputs["Location"]

    def io(self):
        """A geometry-in, geometry-out interface; returns (group input geometry, output node)."""
        self.ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        self.ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        if hasattr(self.ng, "is_modifier"):
            self.ng.is_modifier = True
        gi = self.new("NodeGroupInput")
        go = self.new("NodeGroupOutput")
        return gi.outputs[0], go

    def set_position(self, geo, offset=None, position=None):
        n = self.new("GeometryNodeSetPosition")
        self.feed(n.inputs["Geometry"], geo)
        if offset is not None:
            self.feed(n.inputs["Offset"], offset)
        if position is not None:
            self.feed(n.inputs["Position"], position)
        return n.outputs["Geometry"]

    def store(self, geo, name, value, dtype="FLOAT", domain="POINT"):
        n = self.new("GeometryNodeStoreNamedAttribute", data_type=dtype, domain=domain)
        self.feed(n.inputs["Geometry"], geo)
        n.inputs["Name"].default_value = name
        self.feed(n.inputs["Value"], value)
        return n.outputs["Geometry"]


def loop_time(g, offset=0.0, period=anim.LOOP_FRAMES):
    """The integer frame within a period: floored_mod(frame - 1 + offset, period)."""
    f = g.frame()
    t = g.math("SUBTRACT", f, float(anim.FRAME_START))
    if not (isinstance(offset, (int, float)) and offset == 0):
        t = g.math("ADD", t, offset)
    return g.math("FLOORED_MODULO", t, period)


def modifier(obj, graph, name="atmos"):
    """Put a node group on an object as a Geometry Nodes modifier."""
    mod = obj.modifiers.new(name, "NODES")
    mod.node_group = graph.ng
    return mod
