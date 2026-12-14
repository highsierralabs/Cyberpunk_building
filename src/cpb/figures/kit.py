"""The figure kit: faceted body parts lathed from rings, each with its pivot at its joint,
parented in a chain under one root empty per figure (no armature), posed by joint angles or
by a two-bone solver, and dressed in pixel-textured materials.

Frames. A figure is built in its root's frame: origin at the anchor's `pos`, facing -Y
(the street, heading 0), +X the figure's left, Z up. The root carries the anchor's heading.
Limbs hang along their local -Z from their joint; an elbow bends with a negative X
rotation (the forearm swings to local -Y), a knee with a positive one (to local +Y).

Everything here is construction: `people.py` and `cat.py` say who is who.
"""
import math

import bpy
from mathutils import Euler, Matrix, Vector

from cpb.core import geom, layout, materials, pixel
from cpb.core import scene as cscene

DENSITY = 64
"""Texels a metre on figures (cloth, skin): finer than the 32 of architecture, so a texel is
about 1.6 cm and a shirt shows a few dozen of them across."""

FACE_SPAN_X = 0.07
"""Half the width of the face texture on the head's front faces, metres."""
FACE_SPAN_Z = (0.0, 0.24)
"""The head-local heights the face texture spans."""

ANKLE_H = 0.087
"""Ankle joint above the sole's underside: foot 0.075 and sole 0.012."""


def rad(v):
    """Degrees to radians for a scalar or a 3-tuple."""
    if isinstance(v, (int, float)):
        return math.radians(v)
    return tuple(math.radians(x) for x in v)


# ----------------------------------------------------------------------------- mesh data


class MeshData:
    """Vertices, faces and a material index per face, accumulated from primitives."""

    def __init__(self):
        self.v, self.f, self.m = [], [], []

    def add(self, vf, mat=0, xform=None):
        """Append (verts, faces); xform: a 4x4 Matrix applied to the vertices."""
        verts, faces = vf
        base = len(self.v)
        if xform is not None:
            verts = [tuple(xform @ Vector(p)) for p in verts]
        self.v += [tuple(float(c) for c in p) for p in verts]
        self.f += [tuple(base + i for i in f) for f in faces]
        self.m += [mat] * len(faces)
        return self

    @property
    def faces(self):
        return len(self.f)


def _normal(verts, face):
    n = Vector((0.0, 0.0, 0.0))
    for i in range(len(face)):
        a, b = Vector(verts[face[i]]), Vector(verts[face[(i + 1) % len(face)]])
        n.x += (a.y - b.y) * (a.z + b.z)
        n.y += (a.z - b.z) * (a.x + b.x)
        n.z += (a.x - b.x) * (a.y + b.y)
    return n.normalized() if n.length > 1e-12 else n


def _center(verts, face):
    c = Vector((0.0, 0.0, 0.0))
    for i in face:
        c += Vector(verts[i])
    return c / len(face)


def compact(verts, faces):
    """Drop vertices no face uses; renumber."""
    used = sorted({i for f in faces for i in f})
    remap = {o: n for n, o in enumerate(used)}
    return [verts[i] for i in used], [tuple(remap[i] for i in f) for f in faces]


def lathe(rings, sides=8, phase=0.0, bottom=True, top=True, keep=None):
    """A faceted solid through rings in ascending z: each ring (z, rx, ry) or (z, rx, ry,
    cx, cy), an ellipse of half-axes rx, ry centred at (cx, cy). phase 0 puts a vertex at
    the front (-Y) and back; 0.5 puts a flat face there. keep(center, normal): a filter on
    faces (shells, open hoods). Returns (verts, faces)."""
    verts, faces = [], []
    for r in rings:
        z, rx, ry = r[0], r[1], r[2]
        cx, cy = (r[3], r[4]) if len(r) > 3 else (0.0, 0.0)
        for k in range(sides):
            a = 2 * math.pi * (k + phase) / sides
            verts.append((cx + rx * math.cos(a), cy + ry * math.sin(a), z))
    n = len(rings)
    for i in range(n - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    if bottom:
        faces.append(tuple(reversed(range(sides))))
    if top:
        last = (n - 1) * sides
        faces.append(tuple(range(last, last + sides)))
    if keep is not None:
        faces = [f for f in faces if keep(_center(verts, f), _normal(verts, f))]
    return compact(verts, faces)


def box_vf(x0, x1, y0, y1, z0, z1, top=(1.0, 1.0), shift=(0.0, 0.0)):
    """A box (or a frustum: top scales the top face about its centre, shift moves it)."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
    tx, ty = hx * top[0], hy * top[1]
    sx, sy = cx + shift[0], cy + shift[1]
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (sx - tx, sy - ty, z1), (sx + tx, sy - ty, z1), (sx + tx, sy + ty, z1), (sx - tx, sy + ty, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return v, f


def octa_vf(c, r):
    """A small octahedron (8 faces): rain beads, buttons, eyes."""
    x, y, z = c
    v = [(x + r, y, z), (x - r, y, z), (x, y + r, z), (x, y - r, z), (x, y, z + r), (x, y, z - r)]
    f = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
    return v, f


def tube_vf(points, radius, sides=4):
    """A low-poly tube along points (in the part's frame), capped. radius: one value or one
    per point."""
    P = [Vector(p) for p in points]
    radii = list(radius) if isinstance(radius, (list, tuple)) else [radius] * len(P)
    verts, faces = [], []
    t0 = (P[1] - P[0]).normalized()
    ref = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((0, 1, 0))
    n1 = (ref - t0 * ref.dot(t0)).normalized()
    for i, p in enumerate(P):
        if i == 0:
            t = t0
        elif i == len(P) - 1:
            t = (P[-1] - P[-2]).normalized()
        else:
            t = ((P[i + 1] - P[i]).normalized() + (P[i] - P[i - 1]).normalized()).normalized()
        n1 = (n1 - t * n1.dot(t))
        if n1.length < 1e-9:
            n1 = t.orthogonal()
        n1.normalize()
        n2 = t.cross(n1).normalized()
        for k in range(sides):
            a = 2 * math.pi * (k + 0.5) / sides
            verts.append(tuple(p + (n1 * math.cos(a) + n2 * math.sin(a)) * radii[i]))
    for i in range(len(P) - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    faces.append(tuple(reversed(range(sides))))
    last = (len(P) - 1) * sides
    faces.append(tuple(range(last, last + sides)))
    return verts, faces


def along_y(vf, y0=0.0, sign=-1.0):
    """Turn a lathe built along +Z into one along sign*Y from y0 (a proper rotation: the
    ring's ry becomes height). For feet, the cat's body, a bag's handle."""
    verts, faces = vf
    out = []
    for x, y, z in verts:
        if sign < 0:
            out.append((x, y0 - z, y))
        else:
            out.append((-x, y0 + z, y))
    return out, faces


# ----------------------------------------------------------------------------- materials


def surface(ctx, name, canvas, roughness=0.8, emission=None, strength=0.0, metallic=0.0):
    """A pixel-textured material `figures.<name>` from a Canvas (and an emission canvas)."""
    full = ctx.name(name)
    m = bpy.data.materials.get(full)
    if m is not None:
        return m
    img = canvas.to_image(full)
    em = emission.to_image(full + "_glow") if emission is not None else None
    return materials.pixel_surface(full, img, roughness=roughness, metallic=metallic, emission_image=em,
                                   emission_strength=strength)


def glow(ctx, name, color, strength):
    """A flat emissive accent `figures.<name>` (LED trims, a lit shaft, a cigarette)."""
    return materials.neon(color, strength, name=ctx.name(name))


def clear_plastic(ctx, name, tint=(0.85, 0.92, 1.0, 1.0), clarity=0.78):
    """See-through plastic for a thin sheet: a transparent BSDF mixed with a gloss, so it
    shows highlights and the rain without refracting like thick glass."""
    full = ctx.name(name)
    m = bpy.data.materials.get(full)
    if m is not None:
        return m
    m = bpy.data.materials.new(full)
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = tint
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.06
    gl.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = 1.0 - clarity
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    m.diffuse_color = (0.8, 0.9, 1.0, 0.3)
    return m


# ----------------------------------------------------------------------------- the figure


class Figure:
    """One figure: a root empty at its anchor, tagged `cpb_figure`, and its parts.

    parts are kept by key; `local[key]` is the part's matrix in its parent's frame and
    `world(key)` its matrix in the root's frame, computed here (not from the depsgraph).
    """

    def __init__(self, ctx, anchor_name):
        a = layout.FIGURE_ANCHORS[anchor_name]
        self.ctx, self.anchor, self.key = ctx, a, anchor_name
        root = bpy.data.objects.new(ctx.name(anchor_name), None)
        root.empty_display_type = "PLAIN_AXES"
        root.empty_display_size = 0.2
        ctx.link(root)
        root.location = a.pos
        root.rotation_euler = (0.0, 0.0, math.radians(a.heading))
        cscene.tag(root, "cpb_figure", anchor_name)
        self.root = root
        self.objs, self.local, self.parent = {}, {}, {}

    def part(self, key, md, mats, parent=None, loc=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), uv="box",
             density=DENSITY):
        """A mesh part from MeshData md with materials mats, under parent (a key, or the
        root), at loc / rot (radians) in the parent's frame. uv: "box" (in the part's own
        frame at density), "fit" (0..1 over the part), or None."""
        name = "%s.%s" % (self.key, key)
        obj = geom.mesh_object(self.ctx, name, md.v, md.f, materials=list(mats), face_materials=md.m, uv=None)
        obj.parent = self.root if parent is None else self.objs[parent]
        obj.location = tuple(loc)
        obj.rotation_euler = tuple(rot)
        self.objs[key] = obj
        self.parent[key] = parent
        self.local[key] = Matrix.Translation(Vector(loc)) @ Euler(rot).to_matrix().to_4x4()
        if uv == "box":
            geom.box_uv(obj, density, None, matrix=Matrix.Identity(4))
        elif uv == "fit":
            geom.fit_uv(obj)
        return obj

    def set_rot(self, key, rot):
        """Re-pose a part (radians)."""
        obj = self.objs[key]
        obj.rotation_euler = tuple(rot)
        loc = obj.location.copy()
        self.local[key] = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4()

    def world(self, key):
        """The part's matrix in the root's frame."""
        m = Matrix.Identity(4)
        k = key
        chain = []
        while k is not None:
            chain.append(self.local[k])
            k = self.parent[k]
        for lm in reversed(chain):
            m = m @ lm
        return m

    def to_part(self, key, p):
        """A root-frame point p in part key's frame."""
        return self.world(key).inverted() @ Vector(p)

    def faces(self):
        return sum(len(o.data.polygons) for o in self.objs.values())


# ----------------------------------------------------------------------------- solver


def two_bone(S, T, L1, L2, pole, swing):
    """Aim a two-bone limb from joint S at target T (both in the limb parent's frame).

    pole: where the middle joint points. swing: -1 for an arm (the lower bone swings to
    local -Y, its joint turns by -bend about X), +1 for a leg. Returns (rotation Matrix of
    the upper bone in the parent's frame, bend angle >= 0, the reached point)."""
    S, T, pole = Vector(S), Vector(T), Vector(pole)
    a = T - S
    d = a.length
    d = min(max(d, abs(L1 - L2) + 1e-4), L1 + L2 - 1e-4)
    a = a.normalized() if a.length > 1e-9 else Vector((0.0, 0.0, -1.0))
    c1 = (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)
    a1 = math.acos(max(-1.0, min(1.0, c1)))
    q = pole - a * pole.dot(a)
    if q.length < 1e-6:
        q = a.orthogonal()
    q.normalize()
    u = a * math.cos(a1) + q * math.sin(a1)
    E = S + u * L1
    Tn = S + a * d
    w = Tn - E
    w = w - u * w.dot(u)
    if w.length < 1e-6:
        w = -q
    w.normalize()
    cb = (L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2)
    bend = math.pi - math.acos(max(-1.0, min(1.0, cb)))
    Z = -u
    Y = -w if swing < 0 else w
    X = Y.cross(Z)
    R = Matrix((X, Y, Z)).transposed()
    return R, bend, Tn


# ----------------------------------------------------------------------------- the body


class Build:
    """Body proportions. s scales lengths (1.0 is about 1.76 m tall); w scales widths."""

    def __init__(self, s=1.0, w=1.0, shoulders=1.0, hips=1.0, head=1.0, limbs=1.1, belly=0.0):
        self.s, self.w = s, w
        self.thigh, self.shin = 0.44 * s, 0.42 * s
        self.upper, self.fore, self.hand = 0.29 * s, 0.25 * s, 0.095 * s
        self.waist_z, self.torso_h = 0.12 * s, 0.42 * s
        self.neck_h = 0.075 * s
        self.sh_w = 0.19 * w * shoulders
        self.chest_d = 0.11 * w
        self.waist_w = 0.145 * w * (1 + belly)
        self.belly = belly
        self.hip_w = 0.165 * w * hips
        self.hip_d = 0.11 * w
        self.head = head
        self.limb = limbs * w
        self.hip_x = 0.088 * w * hips

    @property
    def stand_hip_z(self):
        return ANKLE_H + self.thigh + self.shin - 0.012


def torso_vf(b):
    w, d, ww, h = b.sh_w, b.chest_d, b.waist_w, b.torso_h
    bl = b.belly
    rings = [(-0.02, ww * 0.98, d * 0.88, 0.0, 0.0),
             (h * 0.28, ww * 1.02, d * (0.95 + bl), 0.0, -0.006 - bl * 0.05),
             (h * 0.62, w * 0.93, d, 0.0, -0.01),
             (h * 0.86, w, d * 0.9, 0.0, 0.0),
             (h, w * 0.6, d * 0.66, 0.0, 0.008)]
    return lathe(rings, 8, 0.5)


def hips_vf(b):
    hw, hd, ww = b.hip_w, b.hip_d, b.waist_w
    rings = [(-0.105 * b.s, hw * 0.6, hd * 0.72, 0.0, 0.0),
             (-0.05 * b.s, hw * 0.95, hd * 0.98, 0.0, 0.006),
             (0.05 * b.s, hw, hd, 0.0, 0.01),
             (b.waist_z + 0.01, ww * 0.99, b.chest_d * 0.88, 0.0, 0.0)]
    return lathe(rings, 8, 0.5)


def thigh_vf(b, L=None):
    L = L or b.thigh
    t = b.limb
    rings = [(-L - 0.01, 0.05 * t, 0.054 * t), (-L * 0.55, 0.066 * t, 0.07 * t, 0.0, -0.004),
             (-0.03, 0.079 * t, 0.083 * t), (0.05, 0.066 * t, 0.07 * t)]
    return lathe(rings, 6, 0.0)


def shin_vf(b, L=None):
    L = L or b.shin
    t = b.limb
    rings = [(-L - 0.005, 0.036 * t, 0.038 * t), (-L * 0.7, 0.042 * t, 0.046 * t, 0.0, 0.004),
             (-L * 0.3, 0.05 * t, 0.058 * t, 0.0, 0.01), (0.02, 0.05 * t, 0.054 * t)]
    return lathe(rings, 6, 0.0)


def upper_arm_vf(b, L=None, sleeve=1.0):
    L = L or b.upper
    t = b.limb * sleeve
    rings = [(-L - 0.01, 0.036 * t, 0.038 * t), (-L * 0.5, 0.043 * t, 0.046 * t),
             (-0.04, 0.05 * t, 0.052 * t), (0.035, 0.045 * t, 0.05 * t)]
    return lathe(rings, 6, 0.0)


def forearm_vf(b, L=None, sleeve=1.0):
    L = L or b.fore
    t = b.limb * sleeve
    rings = [(-L - 0.004, 0.026 * t, 0.022 * t), (-L * 0.62, 0.032 * t, 0.03 * t),
             (-0.02, 0.036 * t, 0.034 * t), (0.025, 0.033 * t, 0.031 * t)]
    return lathe(rings, 6, 0.0)


def hand_vf(b, side):
    """A mitten hand along -Z, palm toward the body (thickness along X), with a thumb."""
    L = b.hand
    md = MeshData()
    md.add(lathe([(-L, 0.011, 0.026, 0.0, -0.004), (-L * 0.72, 0.019, 0.043, 0.0, -0.002),
                  (-L * 0.3, 0.021, 0.042), (0.005, 0.017, 0.03)], 6, 0.0))
    md.add(box_vf(-0.012, 0.012, -0.055, -0.028, -L * 0.62, -L * 0.22, top=(0.9, 0.7), shift=(0.0, 0.006)),
           xform=Matrix.Translation((-side * 0.006, 0.0, 0.0)))
    return md


def foot_vf(b, toe=1.0):
    """A shoe along -Y from the ankle: the upper (material 0) and its sole (material 1)."""
    s = b.s
    md = MeshData()
    up = lathe([(0.0, 0.04, 0.033, 0.0, -0.045), (0.05 * s, 0.047, 0.042, 0.0, -0.035),
                (0.15 * s * toe, 0.049, 0.03, 0.0, -0.05), (0.215 * s * toe, 0.038, 0.017, 0.0, -0.06)], 6, 0.0)
    md.add(along_y(up, y0=0.055 * s), 0)
    md.add(box_vf(-0.048, 0.048, -0.178 * s * toe, 0.06 * s, -ANKLE_H, -ANKLE_H + 0.014, top=(1.0, 0.98)), 1)
    return md


def head_vf(b):
    k = b.head
    rings = [(-0.004 * k, 0.04 * k, 0.045 * k, 0.0, -0.028 * k),
             (0.035 * k, 0.073 * k, 0.082 * k, 0.0, -0.012 * k),
             (0.1 * k, 0.09 * k, 0.1 * k, 0.0, 0.0),
             (0.17 * k, 0.087 * k, 0.098 * k, 0.0, 0.006 * k),
             (0.215 * k, 0.065 * k, 0.075 * k, 0.0, 0.012 * k),
             (0.236 * k, 0.03 * k, 0.034 * k, 0.0, 0.012 * k)]
    return lathe(rings, 8, 0.0)


def neck_vf(b):
    return lathe([(-0.03, 0.05 * b.w, 0.048 * b.w), (b.neck_h + 0.02, 0.043 * b.w, 0.045 * b.w)], 6, 0.0)


HAIR_STYLES = ("short", "bob", "bun", "buzz", "ponytail", "none")


def hair_vf(b, style):
    """Hair blocks over the head (head-local), by style."""
    k = b.head
    md = MeshData()
    if style == "none":
        return md
    if style == "buzz":
        md.add(lathe([(0.12 * k, 0.093 * k, 0.103 * k, 0.0, 0.014 * k), (0.2 * k, 0.078 * k, 0.088 * k, 0.0, 0.012 * k),
                      (0.243 * k, 0.034 * k, 0.038 * k, 0.0, 0.012 * k)], 8, 0.0, bottom=False))
        return md
    if style == "bob":
        # the cap comes down over the forehead as a fringe; a chin-length block round the
        # back and sides, open at the face
        cap = [(0.128 * k, 0.1 * k, 0.11 * k, 0.0, 0.0), (0.175 * k, 0.102 * k, 0.114 * k, 0.0, 0.004 * k),
               (0.225 * k, 0.078 * k, 0.088 * k, 0.0, 0.01 * k), (0.252 * k, 0.04 * k, 0.044 * k, 0.0, 0.012 * k)]
        md.add(lathe(cap, 8, 0.0, bottom=False))
        md.add(lathe([(0.0, 0.1 * k, 0.1 * k, 0.0, 0.03 * k), (0.15 * k, 0.106 * k, 0.11 * k, 0.0, 0.01 * k)], 8, 0.0,
                     keep=lambda c, n: c.y > -0.05 * k))
        return md
    cap = [(0.085 * k, 0.098 * k, 0.1 * k, 0.0, 0.024 * k), (0.165 * k, 0.1 * k, 0.112 * k, 0.0, 0.004 * k),
           (0.222 * k, 0.078 * k, 0.088 * k, 0.0, 0.01 * k), (0.252 * k, 0.04 * k, 0.044 * k, 0.0, 0.012 * k)]
    md.add(lathe(cap, 8, 0.0, bottom=False))
    if style == "bob":
        pass
    elif style == "bun":
        md.add(lathe([(0.0, 0.03, 0.03), (0.03, 0.05, 0.05), (0.07, 0.045, 0.045), (0.09, 0.02, 0.02)], 6, 0.0),
               xform=Matrix.Translation((0.0, 0.085 * k, 0.2 * k)) @ Matrix.Rotation(math.radians(-55), 4, "X"))
    elif style == "ponytail":
        md.add(lathe([(-0.16, 0.012, 0.014), (-0.08, 0.03, 0.03), (0.0, 0.025, 0.025)], 6, 0.0),
               xform=Matrix.Translation((0.0, 0.112 * k, 0.16 * k)) @ Matrix.Rotation(math.radians(18), 4, "X"))
    return md


class Look:
    """The materials a body wears: skin, face, hair, top (torso), sleeve (upper arms),
    cuff (forearms: the top's or skin), bottom (hips and legs), shin (or bottom), shoe, sole."""

    def __init__(self, **kw):
        self.__dict__.update(kw)


def _face_uv(obj, head_k):
    """Planar UVs for the face faces (material 1): the face canvas seen from the front."""
    me = obj.data
    layer = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    sx = FACE_SPAN_X * head_k
    z0, z1 = FACE_SPAN_Z[0] * head_k, FACE_SPAN_Z[1] * head_k
    for p in me.polygons:
        if p.material_index != 1:
            continue
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            layer.data[li].uv = ((co.x + sx) / (2 * sx), (co.z - z0) / (z1 - z0))


def body(fig, b, look, pose):
    """Build and pose a whole body into fig. pose keys (degrees, root frame):

    hip: (x, y, z) of the hips' pivot (the hip joints' centre). hips, spine, neck, head:
    (x, y, z) rotations. arm_l / arm_r and leg_l / leg_r: ("ik", target, pole) with the
    wrist or ankle target in the root's frame and a pole direction in the limb parent's
    frame, or ("fk", (x, y, z) upper rotation, bend). hand_l / hand_r: hand rotations.
    toe_out: degrees each foot turns out. foot_l / foot_r: extra (x, y, z) foot rotation in
    the root frame. sleeves: "long" | "short"; trousers: "long" | "shorts".
    """
    R = rad
    hip = pose.get("hip", (0.0, 0.0, b.stand_hip_z))
    fig.part("hips", MeshData().add(hips_vf(b)), [look.bottom], None, hip, R(pose.get("hips", (0, 0, 0))))
    fig.part("torso", MeshData().add(torso_vf(b)), [look.top], "hips", (0.0, 0.0, b.waist_z),
             R(pose.get("spine", (0, 0, 0))))
    fig.part("neck", MeshData().add(neck_vf(b)), [look.skin], "torso", (0.0, -0.005, b.torso_h - 0.015),
             R(pose.get("neck", (0, 0, 0))))
    hd = MeshData().add(head_vf(b))
    # face faces: the front pair of each band below the hairline
    for i, f in enumerate(hd.f):
        n = _normal(hd.v, f)
        c = _center(hd.v, f)
        if n.y < -0.5 and c.z < 0.2 * b.head:
            hd.m[i] = 1
    # ears and a nose: they make a profile read
    k = b.head
    for sx in (1, -1) if pose.get("hair", "short") not in ("bob",) else ():
        hd.add(box_vf(-0.012, 0.012, -0.022, 0.018, 0.075 * k, 0.13 * k, top=(0.8, 0.8)),
               xform=Matrix.Translation((sx * 0.092 * k, 0.012 * k, 0.0)), mat=0)
    hd.add(box_vf(-0.011, 0.011, -0.012, 0.012, 0.07 * k, 0.118 * k, top=(0.5, 0.4), shift=(0.0, 0.004)),
           xform=Matrix.Translation((0.0, -0.103 * k, 0.0)), mat=0)
    head = fig.part("head", hd, [look.skin, look.face], "neck", (0.0, 0.0, b.neck_h),
                    R(pose.get("head", (0, 0, 0))))
    _face_uv(head, b.head)
    hair = hair_vf(b, pose.get("hair", "short"))
    if hair.faces:
        fig.part("hair", hair, [look.hair], "head")

    sleeve_long = pose.get("sleeves", "long") == "long"
    for side, s in (("l", 1.0), ("r", -1.0)):
        sh = Vector((s * (b.sh_w - 0.035), 0.0, b.torso_h * 0.86))
        spec = pose.get("arm_" + side, ("fk", (0.0, -s * 6.0, 0.0), 12.0))
        if spec[0] == "ik":
            T = fig.to_part("torso", spec[1])
            Rm, bend, _ = two_bone(sh, T, b.upper, b.fore, Vector(spec[2]), -1)
            urot = Rm.to_euler("XYZ")
        else:
            urot = Euler(R(spec[1]), "XYZ")
            bend = math.radians(spec[2])
        fig.part("upper_arm_" + side, MeshData().add(upper_arm_vf(b, sleeve=1.08)), [look.sleeve], "torso", sh,
                 tuple(urot))
        fig.part("forearm_" + side, MeshData().add(forearm_vf(b, sleeve=1.05 if sleeve_long else 1.0)),
                 [look.cuff if sleeve_long else look.skin], "upper_arm_" + side, (0.0, 0.0, -b.upper), (-bend, 0.0, 0.0))
        fig.part("hand_" + side, hand_vf(b, s), [look.skin], "forearm_" + side, (0.0, 0.0, -b.fore),
                 R(pose.get("hand_" + side, (0, 0, 0))))

    for side, s in (("l", 1.0), ("r", -1.0)):
        hj = Vector((s * b.hip_x, 0.0, 0.0))
        spec = pose.get("leg_" + side, ("ik", (s * 0.1, -0.02, ANKLE_H), (s * 0.12, -1.0, 0.0)))
        if spec[0] == "ik":
            T = fig.to_part("hips", spec[1])
            Rm, bend, _ = two_bone(hj, T, b.thigh, b.shin, Vector(spec[2]), +1)
            urot = Rm.to_euler("XYZ")
        else:
            urot = Euler(R(spec[1]), "XYZ")
            bend = math.radians(spec[2])
        fig.part("thigh_" + side, MeshData().add(thigh_vf(b)), [look.bottom], "hips", hj, tuple(urot))
        fig.part("shin_" + side, MeshData().add(shin_vf(b)), [look.shin], "thigh_" + side, (0.0, 0.0, -b.thigh),
                 (bend, 0.0, 0.0))
        # level the foot in the root's frame, turned out a little
        W = fig.world("shin_" + side).to_3x3()
        toe = math.radians(pose.get("toe_out", 8.0)) * s
        extra = Euler(R(pose.get("foot_" + side, (0, 0, 0))), "XYZ").to_matrix()
        D = Matrix.Rotation(toe, 3, "Z") @ extra
        frot = (W.inverted() @ D).to_euler("XYZ")
        fig.part("foot_" + side, foot_vf(b), [look.shoe, look.sole], "shin_" + side, (0.0, 0.0, -b.shin),
                 tuple(frot))
    return fig


def wrist_world(fig, side):
    """Root-frame position of a wrist (to check a solve)."""
    return fig.world("hand_" + side).translation.copy()


def lowest_z(fig, keys=None):
    """The lowest vertex of the figure's parts (root frame), from its own matrices."""
    lo = 1e9
    for k, o in fig.objs.items():
        if keys is not None and k not in keys:
            continue
        m = fig.world(k)
        for v in o.data.vertices:
            lo = min(lo, (m @ v.co).z)
    return lo


def pixel_size_ok(canvas):
    return canvas.w <= pixel.MAX_SIZE and canvas.h <= pixel.MAX_SIZE
