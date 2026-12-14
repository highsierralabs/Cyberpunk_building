"""Fog: a thin general haze through the whole street, and a denser ground layer that thins
with height and lies in soft patches. Both scatter forward (anisotropy), so the neon and the
lamps wear halos when the camera looks toward them while the dark walls stay dark: density
is kept low enough that the far wall is still legible and the frame is not greyed.

Objects `atmos.haze` and `atmos.ground_fog`, boxes with a Principled Volume, each tagged
`cpb_fog`. The fog is still (no animation): the seam needs nothing from it.
"""
import bpy
from mathutils import Matrix

from cpb.core import geom, palette
from cpb.core.scene import tag

from . import params

HAZE_COLOR = "#8a93b8"
GROUND_COLOR = "#9aa2c4"
ANISOTROPY = 0.45


def _volume_material(name, color, density, ground=False):
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    L = nt.links
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = palette.rgba(color)
    pv.inputs["Anisotropy"].default_value = ANISOTROPY
    pv.inputs["Density"].default_value = density
    if ground:
        # density = d * (1 - smoothstep(0, top, z)) * patches; world coordinates (object at origin)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        L.new(tc.outputs["Object"], sep.inputs["Vector"])
        hz = nt.nodes.new("ShaderNodeMapRange")
        hz.interpolation_type = "SMOOTHSTEP"
        hz.inputs["From Min"].default_value = -0.2
        hz.inputs["From Max"].default_value = params.GROUND_FOG_TOP
        hz.inputs["To Min"].default_value = 1.0
        hz.inputs["To Max"].default_value = 0.0
        L.new(sep.outputs["Z"], hz.inputs["Value"])
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 0.18
        noise.inputs["Detail"].default_value = 2.0
        L.new(tc.outputs["Object"], noise.inputs["Vector"])
        pr = nt.nodes.new("ShaderNodeMapRange")
        pr.inputs["From Min"].default_value = 0.35
        pr.inputs["From Max"].default_value = 0.65
        pr.inputs["To Min"].default_value = 0.25
        pr.inputs["To Max"].default_value = 1.0
        L.new(noise.outputs["Fac"], pr.inputs["Value"])
        m1 = nt.nodes.new("ShaderNodeMath")
        m1.operation = "MULTIPLY"
        L.new(hz.outputs["Result"], m1.inputs[0])
        L.new(pr.outputs["Result"], m1.inputs[1])
        m2 = nt.nodes.new("ShaderNodeMath")
        m2.operation = "MULTIPLY"
        m2.inputs[1].default_value = density
        L.new(m1.outputs[0], m2.inputs[0])
        L.new(m2.outputs[0], pv.inputs["Density"])
    L.new(pv.outputs["Volume"], out.inputs["Volume"])
    if hasattr(m, "cycles"):
        m.cycles.volume_step_rate = 2.0 if ground else 1.0
    return m


def build(ctx):
    haze_m = _volume_material(ctx.name("haze"), HAZE_COLOR, params.HAZE_DENSITY)
    haze = geom.box_from(ctx, "haze", params.HAZE_BOX, haze_m, uv=None)
    ground_m = _volume_material(ctx.name("ground_fog"), GROUND_COLOR, params.GROUND_FOG_DENSITY, ground=True)
    ground = geom.box_from(ctx, "ground_fog", params.GROUND_FOG_BOX, ground_m, uv=None)
    for o in (haze, ground):
        # the box's walls are not surfaces: nothing to see, nothing to shadow
        tag(o, "cpb_fog", True)
        o.display_type = "WIRE"
        o.hide_select = True
    # the boxes are placed by their centres; Object coordinates in the ground material need
    # world positions, so move the mesh to put the origin at the world origin
    for o in (ground,):
        loc = o.location.copy()
        o.data.transform(Matrix.Translation(loc))
        o.location = (0.0, 0.0, 0.0)
    return haze, ground
