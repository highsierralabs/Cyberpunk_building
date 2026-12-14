"""The pieces signs are made of: a slot's local frame, the backing boxes and their pixel
textures, brackets, neon glyph tubes, hologram panels, projectors and light cones.

A slot's frame: u along the slot's `right`, v up (+Z), w along its normal (toward the
viewer). `Frame.p(u, v, w)` is a world point. Boxes made with `Frame.box` turn with the
slot, their local x along u, local y into the wall (-w), local z up.
"""
import math

import bpy
import numpy as np
from mathutils import Vector

from cpb.core import anim, geom, materials, pixel, scene
from . import strokes
from .names import say

TEX_DENSITY = 32
"""Texels a metre on the backing boxes and hardware (architecture.md §5)."""


class Frame:
    """The local frame of a sign: origin, right (u), up (v) and normal (w)."""

    def __init__(self, center, normal, right=None):
        self.o = Vector(center)
        self.n = Vector(normal).normalized()
        if right is None:
            right = (-self.n.y, self.n.x, 0.0) if (abs(self.n.x) + abs(self.n.y)) > 1e-9 else (1.0, 0.0, 0.0)
        self.r = Vector(right).normalized()
        self.up = Vector((0.0, 0.0, 1.0))
        self.rot_z = math.atan2(self.r.y, self.r.x)

    @classmethod
    def of(cls, slot):
        return cls(slot.center, slot.normal, slot.right)

    def p(self, u, v, w=0.0):
        """The world point at (u, v, w)."""
        return self.o + self.r * u + self.up * v + self.n * w

    def box(self, ctx, name, size, at, material, uv="box"):
        """A box of (width along u, depth along w, height) centred at local `at`."""
        return geom.box(ctx, name, (size[0], size[1], size[2]), tuple(self.p(*at)), material,
                        rotation=(0.0, 0.0, self.rot_z), uv=uv, density=TEX_DENSITY)


# ----------------------------------------------------------------------------- textures

_TEX = {}


def backing_texture(ctx, kind="steel"):
    """A 64 x 64 pixel texture (2 m at 32 texels a metre) for a sign's box: painted metal
    with panel seams, rivets along them, rust streaks and grime. kinds: steel (dark
    blue-grey), lacquer (dark red), black."""
    key = "backing_" + kind
    if key in _TEX and _TEX[key].name in bpy.data.images:
        return _TEX[key]
    base, rim, streak = {"steel": ("#181c26", "#262b36", "#3a2418"),
                         "lacquer": ("#2a0c12", "#3a141a", "#140808"),
                         "black": ("#0e0f14", "#1a1c24", "#2a1a12")}[kind]
    rng = ctx.child_rng(key)
    c = pixel.Canvas(64, 64, base).noise(0.16, seed=rng.randrange(1 << 16))
    for y in (0, 21, 42):
        c.rect(0, y, 64, 1, rim).rect(0, y + 1, 64, 1, "#08090c")
        for x in range(3, 64, 10):
            c.pixel(x, y + 3, "#3a404c")
    c.rect(31, 0, 1, 64, "#08090c")
    for _ in range(6):
        x = rng.randrange(64)
        y0 = rng.randrange(50)
        for y in range(y0, min(64, y0 + rng.randrange(6, 18))):
            c.pixel(x, y, streak)
            if rng.random() < 0.35:
                c.pixel(x + 1, y, streak)
    c.dither("#08090c", 0.14, seed=rng.randrange(1 << 16), region=(0, 50, 64, 14))
    c.dither(rim, 0.05, seed=rng.randrange(1 << 16))
    im = c.to_image(ctx.name("tex_" + key))
    _TEX[key] = im
    return im


def backing_material(ctx, kind="steel"):
    return materials.pixel_surface(ctx.name("backing_" + kind), backing_texture(ctx, kind), roughness=0.55,
                                   metallic=0.4)


def steel(ctx):
    return materials.metal(color="#2a2f38", roughness=0.45)


def dark(ctx):
    return materials.plain(ctx.name("dark_plastic"), "#101218", roughness=0.6)


def cone_texture(ctx):
    """16 x 16 Non-Color mask for the light cones: a few rays (columns of different
    strength) fading in pixel steps from the projector (bottom row, v 0) to nothing at the
    image (top row, v 1)."""
    name = ctx.name("tex_cone_rays")
    im = bpy.data.images.get(name)
    if im is not None:
        return im
    rng = ctx.child_rng("cone_rays")
    g = pixel.Canvas(16, 16, (0, 0, 0, 1))
    rays = [rng.choice([0.0, 0.1, 0.25, 0.25, 0.5, 1.0]) for _ in range(16)]
    for y in range(16):
        # row 0 is the top of the image = v 1 (the image end)
        fade = (y / 15.0) ** 1.6
        g.a[y, :, :3] = (np.array(rays, np.float32) * 0.7 + 0.3 * (y / 15.0))[:, None] * fade
    return g.to_image(name, data=True)


def cone_material(ctx, color, strength=1.6, opacity=0.14):
    """A faint emissive sheet of rays that fades along its V (0 at the projector, 1 at the
    image): the light-cone hint from a projector to its hologram. Pixel-stepped (Closest).
    Made once for each colour, strength and opacity: the name carries all three, so a cone
    never takes another projector's material."""
    name = ctx.name("cone_%s_s%.3f_o%.3f" % (color.strip("#"), float(strength), float(opacity)))
    m = bpy.data.materials.get(name)
    if m:
        return m
    img = cone_texture(ctx)
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    tex = materials.image_node(nt, img)
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.use_clamp = True
    mul.inputs[1].default_value = opacity
    nt.links.new(tex.outputs["Color"], mul.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = materials._lin(color)
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mul.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    m.diffuse_color = materials._lin(color)[:3] + (0.2,)
    return m


_BOX_FACES = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def oriented_boxes(boxes, origin):
    """Vertices and faces of many small boxes in one mesh. boxes: [(centre, (X, Y, Z) unit
    axes, (hx, hy, hz) half sizes)], world; verts are made relative to origin."""
    verts, faces = [], []
    O = Vector(origin)
    for c, (X, Y, Z), (hx, hy, hz) in boxes:
        base = len(verts)
        C = Vector(c) - O
        for sz in (-1, 1):
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                verts.append(tuple(C + X * (sx * hx) + Y * (sy * hy) + Z * (sz * hz)))
        faces += [tuple(base + i for i in f) for f in _BOX_FACES]
    return verts, faces


def clips_object(ctx, fr, name, points_uv, back_w, front_w, size=0.03):
    """Standoffs: one small dark block from the backing (back_w) to each tube point (u, v),
    as one object."""
    if not points_uv:
        return None
    d = (front_w - back_w) / 2
    boxes = [(fr.p(u, v, (back_w + front_w) / 2), (fr.r, fr.up, fr.n), (size / 2, size / 2, d)) for u, v in points_uv]
    origin = boxes[0][0]
    verts, faces = oriented_boxes(boxes, origin)
    return geom.mesh_object(ctx, name, verts, faces, dark(ctx), location=tuple(origin), uv=None)


def transformer(ctx, fr, key, at, size=(0.36, 0.2, 0.26), conduit_to=None):
    """A neon transformer box at local `at` with a conduit pipe down to local v
    `conduit_to` (on the wall), if given."""
    fr.box(ctx, "xfmr_%s" % key, size, at, backing_material(ctx, "steel"))
    fr.box(ctx, "xfmr_%s_lid" % key, (size[0] + 0.03, size[1] + 0.03, 0.03), (at[0], at[1] + size[2] / 2, at[2]),
           steel(ctx))
    if conduit_to is not None:
        a = fr.p(at[0] + size[0] * 0.3, at[1] - size[2] / 2, at[2])
        b = fr.p(at[0] + size[0] * 0.3, conduit_to, at[2])
        geom.tube(ctx, "xfmr_%s_conduit" % key, [tuple(a), tuple(b)], 0.018, steel(ctx), sides=4, uv="box")


# ----------------------------------------------------------------------------- neon


def neon_glyphs(ctx, fr, slot, key, text, origin, cell, w, radius, color, strength=14.0, flick=None,
                vertical=False, gap=2, sides=6, back_w=None):
    """Bend a string into neon tubes, one object per glyph, tagged cpb_neon and cpb_slot.

    origin (u, v): the text block's top-left (horizontal) or top-centre (vertical). cell:
    metres per font cell. w: the tubes' distance along the normal. color: a palette name
    or a callable (index -> colour). flick: {glyph index: (kind, seed)} for glyphs that
    flicker (`core.anim` kinds), others burn steady. back_w: the backing's front (w); when
    given, each glyph gets standoff clips from it to its longer strokes. Returns the
    objects."""
    say(text)
    flick = flick or {}
    objs = []
    adv = 6
    u0, v0 = origin
    clip_pts = []
    for k, ch in enumerate(text):
        segs = strokes.glyph_segments(ch) if ch != " " else []
        if not segs:
            continue
        if vertical:
            ou, ov = u0 - 2.0 * cell, v0 - k * (7 + gap) * cell
        else:
            ou, ov = u0 + k * adv * cell, v0
        pts = [((fr.p(ou + a[0] * cell, ov - a[1] * cell, w)), (fr.p(ou + b[0] * cell, ov - b[1] * cell, w)))
               for a, b in segs]
        centre = fr.p(ou + 2.0 * cell, ov - 3.0 * cell, w)
        local = [(a - centre, b - centre) for a, b in pts]
        verts, faces = strokes.tube_mesh(local, radius, fr.n, sides=sides)
        col = color(k) if callable(color) else color
        if k in flick:
            kind, seed = flick[k]
            mat = materials.neon_flicker(ctx.name("neon_%s_%d" % (key, k)), col, seed, kind=kind, strength=strength)
        else:
            mat = materials.neon(col, strength)
        o = geom.mesh_object(ctx, "neon_%s_%02d" % (key, k), verts, faces, mat, location=tuple(centre), uv=None)
        scene.tag(o, "cpb_neon", True)
        scene.tag(o, "cpb_slot", slot)
        objs.append(o)
        if back_w is not None:
            for a, b in segs:
                if abs(a[0] - b[0]) + abs(a[1] - b[1]) >= 2:
                    clip_pts.append((ou + (a[0] + b[0]) / 2 * cell, ov - (a[1] + b[1]) / 2 * cell))
    if back_w is not None and clip_pts:
        clips_object(ctx, fr, "neon_%s_clips" % key, clip_pts, back_w, w - radius, size=max(0.018, radius * 1.3))
    return objs


def neon_loop(ctx, fr, slot, key, u0, v0, u1, v1, w, radius, color, strength=10.0, chamfer=0.06, flicker=None):
    """A neon tube round a rectangle (u0, v0)-(u1, v1), corners chamfered; one object."""
    c = chamfer
    ring = [(u0 + c, v0), (u1 - c, v0), (u1, v0 + c), (u1, v1 - c), (u1 - c, v1), (u0 + c, v1), (u0, v1 - c),
            (u0, v0 + c)]
    pts = [fr.p(u, v, w) for u, v in ring]
    centre = fr.p((u0 + u1) / 2, (v0 + v1) / 2, w)
    segs = [(pts[i] - centre, pts[(i + 1) % len(pts)] - centre) for i in range(len(pts))]
    verts, faces = strokes.tube_mesh(segs, radius, fr.n, sides=6, extend=radius * 0.5)
    if flicker:
        kind, seed = flicker
        mat = materials.neon_flicker(ctx.name("neon_%s" % key), color, seed, kind=kind, strength=strength)
    else:
        mat = materials.neon(color, strength)
    o = geom.mesh_object(ctx, "neon_%s" % key, verts, faces, mat, location=tuple(centre), uv=None)
    scene.tag(o, "cpb_neon", True)
    scene.tag(o, "cpb_slot", slot)
    return o


def neon_line(ctx, fr, slot, key, points_uv, w, radius, color, strength=10.0, flicker=None):
    """A neon tube along a polyline of (u, v) points; one object."""
    pts = [fr.p(u, v, w) for u, v in points_uv]
    centre = pts[0]
    segs = [(pts[i] - centre, pts[i + 1] - centre) for i in range(len(pts) - 1)]
    verts, faces = strokes.tube_mesh(segs, radius, fr.n, sides=6, extend=radius * 0.5)
    if flicker:
        kind, seed = flicker
        mat = materials.neon_flicker(ctx.name("neon_%s" % key), color, seed, kind=kind, strength=strength)
    else:
        mat = materials.neon(color, strength)
    o = geom.mesh_object(ctx, "neon_%s" % key, verts, faces, mat, location=tuple(centre), uv=None)
    scene.tag(o, "cpb_neon", True)
    scene.tag(o, "cpb_slot", slot)
    return o


# ----------------------------------------------------------------------------- holograms


def shimmer_pattern(sheet, strength, seed, depth=0.12):
    """Per-frame emission strength for a hologram: slow small steps (a shimmer), and a
    stutter of dips and surges while a glitch frame shows. A list of LOOP_FRAMES values."""
    import random
    rnd = random.Random(seed)
    levels = [1.0 - depth, 1.0 - depth / 2, 1.0]
    pat = []
    cur = 1.0
    for f in range(anim.LOOP_FRAMES):
        if f % 6 == 0:
            cur = rnd.choice(levels)
        pat.append(strength * cur)
    for j, s in enumerate(sheet.sequence):
        if s in sheet.glitch:
            for k in range(sheet.hold):
                f = j * sheet.hold + k
                pat[f] = strength * (1.45 if k % 2 == 0 else 0.25)
    return pat


def hologram(ctx, fr, slot, key, sheet, size, at, strength=3.0, opacity=0.85, scanlines=None, seed=1):
    """A hologram panel: the sheet played by `core.materials.hologram`, its strength
    shimmering and stuttering on glitch frames, tagged cpb_hologram and cpb_slot. size (w,
    h) in metres, at (u, v, w) its centre. Returns the panel."""
    img = sheet.sheet.to_image(ctx.name("sheet_" + key))
    rows = sheet.sheet.fh
    mat = materials.hologram(ctx.name("holo_" + key), img, sheet.frames, hold=sheet.hold, sequence=sheet.sequence,
                             strength=strength, scanlines=rows / 2.0 if scanlines is None else scanlines,
                             opacity=opacity)
    anim.write_pattern(materials.emission_socket(mat), "default_value", shimmer_pattern(sheet, strength, seed))
    o = geom.panel(ctx, "holo_" + key, size, tuple(fr.p(*at)), tuple(fr.n), mat, uv="fit")
    o.visible_shadow = False
    scene.tag(o, "cpb_hologram", True)
    scene.tag(o, "cpb_slot", slot)
    return o


def projector(ctx, fr, key, at, color, facing="up", size=(0.42, 0.3, 0.2), lens_strength=12.0):
    """A projector box with a glowing lens, at local `at` (its centre). facing: "up" (lens
    on the top face) or "out" (lens on the front face, toward the normal). Returns (box,
    lens world centre)."""
    b = fr.box(ctx, "proj_%s" % key, size, at, backing_material(ctx, "black"))
    su, sw, sv = size
    lens_mat = materials.neon(color, lens_strength)
    if facing == "up":
        c = fr.p(at[0], at[1] + sv / 2 + 0.006, at[2])
        lens = geom.panel(ctx, "proj_%s_lens" % key, (su * 0.55, sw * 0.5), tuple(c), (0.0, 0.0, 1.0), lens_mat,
                          uv=None, up=tuple(-fr.n))
    else:
        c = fr.p(at[0], at[1], at[2] + sw / 2 + 0.006)
        lens = geom.panel(ctx, "proj_%s_lens" % key, (su * 0.55, sv * 0.5), tuple(c), tuple(fr.n), lens_mat, uv=None)
    lens.visible_shadow = False
    # a short hood over the lens
    return b, c


def light_cone(ctx, fr, key, apex, panel_at, panel_size, color, strength=1.6, opacity=0.14, light_energy=0.0):
    """The light-cone hint: four faint sheets from a small square at the projector's lens
    (world point apex) to the edges of the hologram panel (centre local panel_at); with
    light_energy > 0 also a spot light along the beam (`beam_light`)."""
    hw, hh = panel_size[0] / 2, panel_size[1] / 2
    pu, pv, pw = panel_at
    far = [fr.p(pu + su * hw, pv + sv * hh, pw) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    s = 0.06
    A = Vector(apex)
    near = [A - fr.r * s, A + fr.r * s, A + fr.r * s, A - fr.r * s]
    near = [near[0] - fr.n * s, near[1] - fr.n * s, near[2] + fr.n * s, near[3] + fr.n * s]
    verts = [tuple(v - A) for v in near + far]
    faces = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = geom.mesh_object(ctx, "cone_%s" % key, verts, faces, cone_material(ctx, color, strength, opacity),
                         location=tuple(A), uv=None)
    me = o.data
    layer = me.uv_layers.new(name="UVMap")
    uv = []
    for f in me.polygons:
        for j, li in enumerate(f.loop_indices):
            vi = me.loops[li].vertex_index
            uv += [1.0 if j in (1, 2) else 0.0, 0.0 if vi < 4 else 1.0]
    layer.data.foreach_set("uv", uv)
    o.visible_shadow = False
    if light_energy > 0:
        beam_light(ctx, key, A, fr.p(pu, pv, pw), far, color, light_energy)
    return o


def beam_light(ctx, key, apex, target, corners, color, energy):
    """A spot light at a projector's lens aimed at its image, its cone just wide enough for
    the image: it lights the rain and the fog in the beam. Tagged sign_spill."""
    A, T = Vector(apex), Vector(target)
    d = (T - A).normalized()
    half = max(d.angle((Vector(c) - A).normalized()) for c in corners)
    li = bpy.data.lights.new(ctx.name("beam_%s" % key), "SPOT")
    li.energy = energy
    li.color = materials._lin(color)[:3]
    li.spot_size = min(math.radians(170), 2 * half * 1.05)
    li.spot_blend = 0.5
    li.shadow_soft_size = 0.05
    lo = bpy.data.objects.new(ctx.name("beam_%s" % key), li)
    ctx.link(lo)
    lo.location = tuple(A + d * 0.02)
    lo.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    scene.tag(lo, "cpb_module_light", "sign_spill")
    return lo


def cable(ctx, name, a, b, sag=0.15, radius=0.012):
    """A sagging black power cable from world point a to b."""
    pts = geom.catenary(tuple(a), tuple(b), sag, segments=8)
    return geom.tube(ctx, name, pts, radius, dark(ctx), sides=4, uv=None)


def bracket_arm(ctx, name, a, b, thickness=0.05):
    """A square steel bar from world point a to world point b."""
    return geom.tube(ctx, name, [tuple(a), tuple(b)], thickness, steel(ctx), sides=4, uv="box")
