"""T05: neon signs and hologram advertisements in the layout's sign slots.

`build(ctx)` fills every `core.layout.SIGN_SLOTS` entry whose module is "signs":

- vertical_banner: a tall blade of invented glyphs in pink tubes at the building's right
  corner, a cyan tube round it; one glyph dead, one stuttering.
- facade_holo: a koi pond hologram floating before the upper facade, a ticker crawl under
  it, a projector on an arm and its light cone.
- street_holo: a rotating drink can hologram on a pole over the sidewalk.
- roof_billboard: a billboard on legs; a hologram face that smiles and winks, neon
  lettering, a neon frame, catwalk lamps.
- stair_side, neighbour_left (with a dancing figure hologram), neighbour_right (with a
  ramen bowl hologram), opposite_wall_1, opposite_wall_2: neon on walls.

Neon objects carry `cpb_neon` and `cpb_slot`; holograms `cpb_hologram` and `cpb_slot`.
Every name is invented (`names.py`).
"""
import math

import bpy

from cpb.core import geom, layout, materials, palette, pixel, scene
from . import names, parts, sprites, strokes
from .parts import Frame

NEON_STRENGTH = 9.0
"""Emission strength of the glyph tubes (tuned against architecture.md §5's darkness)."""
FRAME_STRENGTH = 6.0
"""Emission strength of the outline tubes."""
HOLO_STRENGTH = 1.8
BEAM_ENERGY = 60.0
"""Watts of the spot light along a projector's beam (the koi's is twice this)."""
"""Emission strength of the hologram panels."""


def _slot(name):
    s = layout.SIGN_SLOTS[name]
    assert s.module == "signs", name
    return s


# ----------------------------------------------------------------------------- slots


def vertical_banner(ctx):
    slot = _slot("vertical_banner")
    fr = Frame.of(slot)
    w, h = slot.size
    fr.box(ctx, "banner_box", (w, 0.28, h), (0.0, 0.0, -0.14), parts.backing_material(ctx, "steel"))
    for s, v in (("top", h / 2 + 0.06), ("bottom", -h / 2 - 0.06)):
        fr.box(ctx, "banner_cap_" + s, (w + 0.12, 0.36, 0.12), (0.0, v, -0.14), parts.steel(ctx))
    parts.neon_loop(ctx, fr, slot.name, "banner_frame", -w / 2 + 0.08, -h / 2 + 0.1, w / 2 - 0.08, h / 2 - 0.1, 0.04,
                    0.024, "neon_cyan", FRAME_STRENGTH, chamfer=0.12, flicker=("surge", 3))
    glyphs = names.KANA["banner"]
    cell = 0.15
    parts.neon_glyphs(ctx, fr, slot.name, "banner", glyphs, (0.0, h / 2 - 0.28), cell, 0.07, 0.032, "neon_pink",
                      NEON_STRENGTH, flick={0: ("stutter", 13), 1: ("stutter", 11), 3: ("dead", 23), 4: ("buzz", 5),
                                            5: ("stutter", 17)}, vertical=True,
                      gap=1.5, back_w=0.0)
    parts.transformer(ctx, fr, "banner", (0.0, h / 2 + 0.27, -0.14), size=(0.5, 0.3, 0.3))
    parts.cable(ctx, "banner_cable_0", fr.p(0.25, h / 2 + 0.3, -0.14), (8.06, -0.36, slot.center[2] + h / 2 + 0.15), 0.12)
    parts.cable(ctx, "banner_cable_1", fr.p(-0.25, h / 2 + 0.2, -0.2), (7.9, -0.02, slot.center[2] + h / 2 - 0.6), 0.3)
    # a mast at the corner and arms from the blade's back to it
    mast = (8.06, -0.36)
    geom.box(ctx, "banner_mast", (0.12, 0.12, h + 0.4), (mast[0], mast[1], slot.center[2]), parts.steel(ctx))
    for v in (h / 2 - 0.5, 0.0, -h / 2 + 0.5):
        for u in (-0.35, 0.35):
            a = fr.p(u, v, -0.28)
            b = (mast[0], mast[1], a.z)
            parts.bracket_arm(ctx, "banner_arm_%+.0f_%+.0f" % (u * 10, v), a, b, 0.035)


def facade_holo(ctx):
    slot = _slot("facade_holo")
    fr = Frame.of(slot)
    wall_w = -(abs(slot.center[1]) - 0.0)  # the facade plane y = 0 in w
    koi_size = (4.0, 4.0 * 56 / 72)
    crawl_size = (3.6, 3.6 * 9 / 40)
    crawl_v = -slot.size[1] / 2 + crawl_size[1] / 2
    koi_v = crawl_v + crawl_size[1] / 2 + 0.05 + koi_size[1] / 2
    koi = sprites.koi_sheet()
    parts.hologram(ctx, fr, slot.name, "koi", koi, koi_size, (0.0, koi_v, 0.0), HOLO_STRENGTH, opacity=0.85, seed=101)
    crawl = sprites.crawl_sheet()
    parts.hologram(ctx, fr, slot.name, "crawl", crawl, crawl_size, (0.0, crawl_v, 0.05), HOLO_STRENGTH * 1.2,
                   opacity=0.95, scanlines=9, seed=102)
    # projector on an arm from the wall, under the crawl
    pv = -slot.size[1] / 2 - 0.25
    box, lens = parts.projector(ctx, fr, "koi", (0.0, pv, -0.35), sprites.CYAN, facing="up", size=(0.6, 0.34, 0.24))
    for u in (-0.2, 0.2):
        parts.bracket_arm(ctx, "koi_arm_%+d" % int(u * 10), fr.p(u, pv - 0.08, wall_w), fr.p(u, pv - 0.08, -0.35), 0.03)
    parts.light_cone(ctx, fr, "koi", lens, (0.0, koi_v, 0.0), koi_size, sprites.CYAN, strength=1.4, opacity=0.10,
                     light_energy=BEAM_ENERGY * 2.0)


def street_holo(ctx):
    slot = _slot("street_holo")
    fr = Frame.of(slot)
    x, y, z = slot.center
    # T09 (P-24): a lower pole with a small projector head, and the can floating higher over
    # its light cone, so from the hero, the loop, the holograms and the café cameras the
    # head stays under NEKO NOIR's letters and the can over them (it used to sit on the "N")
    top = 3.0
    can_bottom = 3.65
    geom.box(ctx, "pole_base", (0.32, 0.32, 0.08), (x, y, layout.SIDEWALK_Z + 0.04), parts.steel(ctx))
    geom.prism(ctx, "pole", 0.065, top, (x, y, layout.SIDEWALK_Z), parts.steel(ctx), sides=6)
    geom.box(ctx, "pole_junction", (0.2, 0.14, 0.32), (x, y - 0.1, 1.3), parts.backing_material(ctx, "steel"))
    poster = materials.pixel_surface(ctx.name("pole_poster"), _pole_poster().to_image(ctx.name("tex_pole_poster")),
                                     roughness=0.4)
    geom.panel(ctx, "pole_poster", (0.3, 0.45), (x, y - 0.07, 1.95), (0.0, -1.0, 0.0), poster, uv="fit")
    size = (2.2, 2.2)
    pv = top - z + 0.06
    box, lens = parts.projector(ctx, fr, "can", (0.0, pv, 0.0), sprites.CYAN, facing="up", size=(0.32, 0.32, 0.12))
    hv = can_bottom - z + size[1] / 2
    can = sprites.can_sheet()
    parts.hologram(ctx, fr, slot.name, "can", can, size, (0.0, hv, 0.0), HOLO_STRENGTH * 1.1, opacity=0.88, seed=103)
    parts.light_cone(ctx, fr, "can", lens, (0.0, hv, 0.0), size, sprites.CYAN, strength=1.2, opacity=0.10,
                     light_energy=BEAM_ENERGY)
    # a neon ring round the projector's head
    ring = [fr.p(0.24 * math.cos(a), pv + 0.04, 0.24 * math.sin(a)) for a in (k * math.pi / 4 for k in range(9))]
    c0 = ring[0]
    verts, faces = strokes.tube_mesh([(ring[k] - c0, ring[k + 1] - c0) for k in range(8)], 0.018, (0, 0, 1))
    o = geom.mesh_object(ctx, "neon_can_ring", verts, faces, materials.neon("neon_cyan", FRAME_STRENGTH),
                         location=tuple(c0), uv=None)
    scene.tag(o, "cpb_neon", True)
    scene.tag(o, "cpb_slot", slot.name)


def _pole_poster():
    """A small paper ad for the drink, pasted on the hologram's pole: 16 x 24."""
    from . import draw as D
    c = pixel.Canvas(16, 24, "#c43cff").noise(0.12, seed=3)
    c.rect(0, 0, 16, 3, "#ffe35a").rect(0, 21, 16, 3, "#ffe35a")
    D.put(c, D.ellipse_mask(c, 8, 12, 3.5, 6), (0.85, 0.88, 0.95, 1.0))
    c.rect(5, 9, 7, 5, "#ff4fd8")
    c.text("Q", 1, 14, "#f4f8ff")
    c.dither("#2a1030", 0.18, seed=9)
    return c


def _board_canvas(ctx):
    """The billboard's printed face behind the neon: night sky, a ringed planet, stars."""
    rng = ctx.child_rng("board")
    c = pixel.Canvas(128, 52, "#120a2a").gradient("#1a0c3a", "#06060e")
    c.dither("#2a1450", 0.3, region=(0, 0, 128, 20))
    for _ in range(40):
        c.pixel(rng.randrange(128), rng.randrange(40), rng.choice(["#f0f0ff", "#a0c0ff", "#ffd0f0"]))
    from . import draw as D
    D.put(c, D.disc_mask(c, 119, 45, 8), (0.24, 0.1, 0.42, 1.0))
    D.put(c, D.disc_mask(c, 116, 42, 4), (0.36, 0.16, 0.6, 1.0))
    D.put(c, D.ring_mask(c, 119, 46, 14, 3, 1.0) & ~(D.disc_mask(c, 119, 45, 8) & (D._grid(c)[1] < 46)),
          (0.9, 0.5, 0.9, 1.0))
    c.rect(0, 48, 128, 4, "#0a0a12").rect(0, 47, 128, 1, "#ff4fd8")
    return c


def roof_billboard(ctx):
    slot = _slot("roof_billboard")
    fr = Frame.of(slot)
    w, h = slot.size
    cz = slot.center[2]
    roof = layout.ROOF_Z
    fr.box(ctx, "board_box", (w + 0.2, 0.3, h + 0.2), (0.0, 0.0, -0.2), parts.backing_material(ctx, "black"))
    img = _board_canvas(ctx).to_image(ctx.name("tex_board"))
    face = materials.pixel_surface(ctx.name("board_face"), img, roughness=0.6, emission_image=img,
                                   emission_strength=0.6)
    geom.panel(ctx, "board_face", (w, h), tuple(fr.p(0.0, 0.0, -0.045)), tuple(fr.n), face, uv="fit")
    # legs, struts and braces down to the roof
    bottom = cz - h / 2 - 0.1
    for k, u in enumerate((-3.5, -1.2, 1.2, 3.5)):
        lz = (bottom + roof) / 2
        geom.box(ctx, "board_leg_%d" % k, (0.16, 0.16, bottom - roof), tuple(fr.p(u, lz - cz, -0.2)), parts.steel(ctx))
        parts.bracket_arm(ctx, "board_strut_%d" % k, fr.p(u, roof - cz, -1.7), fr.p(u, cz - 0.3 - cz, -0.3), 0.06)
        geom.box(ctx, "board_foot_%d" % k, (0.36, 0.36, 0.06), tuple(fr.p(u, roof + 0.03 - cz, -0.2)), parts.steel(ctx))
    for zz in (roof + 0.6, bottom - 0.15):
        parts.bracket_arm(ctx, "board_brace_%.0f" % (zz * 10), fr.p(-3.5, zz - cz, -0.2), fr.p(3.5, zz - cz, -0.2),
                          0.04)
    lo_v, hi_v = roof + 0.6 - cz, bottom - 0.15 - cz
    parts.bracket_arm(ctx, "board_cross_l", fr.p(-3.5, lo_v, -0.2), fr.p(-1.2, hi_v, -0.2), 0.035)
    parts.bracket_arm(ctx, "board_cross_r", fr.p(3.5, lo_v, -0.2), fr.p(1.2, hi_v, -0.2), 0.035)
    # catwalk with lamps throwing light up the face
    cv = bottom - cz - 0.05
    fr.box(ctx, "board_catwalk", (w, 0.7, 0.06), (0.0, cv, 0.3), parts.steel(ctx))
    lamp_mat = materials.neon("warm_cream", 6.0)
    for k, u in enumerate((-3.0, -1.0, 1.0, 3.0)):
        parts.bracket_arm(ctx, "board_lamp_arm_%d" % k, fr.p(u, cv, 0.25), fr.p(u, cv + 0.2, 0.7), 0.02)
        fr.box(ctx, "board_lamp_%d" % k, (0.3, 0.16, 0.12), (u, cv + 0.25, 0.72), parts.steel(ctx))
        geom.panel(ctx, "board_lamp_%d_glow" % k, (0.26, 0.12), tuple(fr.p(u, cv + 0.312, 0.72)), (0.0, 0.0, 1.0),
                   lamp_mat, uv=None, up=tuple(-fr.n))
        li = bpy.data.lights.new(ctx.name("board_lamp_%d" % k), "SPOT")
        li.energy = 220.0
        li.color = palette.linear("warm_cream")
        li.spot_size = math.radians(70)
        li.spot_blend = 0.6
        li.shadow_soft_size = 0.1
        lo = bpy.data.objects.new(ctx.name("board_lamp_%d_light" % k), li)
        ctx.link(lo)
        lo.location = tuple(fr.p(u, cv + 0.4, 0.72))
        target = fr.p(u * 0.9, 0.6, -0.05)
        d = target - lo.location
        lo.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        scene.tag(lo, "cpb_module_light", "sign_spill")
    # the face, floating before the left of the board, fed by two projectors on the catwalk
    fsz = (2.9, 2.9)
    fu = -w / 2 + fsz[0] / 2 + 0.35
    parts.hologram(ctx, fr, slot.name, "face", sprites.face_sheet(), fsz, (fu, 0.05, 0.45), HOLO_STRENGTH * 1.3,
                   opacity=0.9, seed=104)
    for k, du in enumerate((-0.6, 0.6)):
        box, lens = parts.projector(ctx, fr, "face_%d" % k, (fu + du, cv + 0.14, 0.45), sprites.PINK, facing="up",
                                    size=(0.34, 0.3, 0.22))
        if k == 0:
            parts.light_cone(ctx, fr, "face", lens, (fu, 0.05, 0.45), fsz, sprites.PINK, strength=1.2, opacity=0.08,
                                 light_energy=BEAM_ENERGY * 1.5)
    # neon lettering on the right, and a frame round the whole board
    cell = 0.085
    word = names.NAMES["face"]
    tw = ((len(word) - 1) * 6 + 4) * cell
    right0, right1 = fu + fsz[0] / 2 + 0.2, w / 2 - 0.25
    u0 = (right0 + right1) / 2 - tw / 2
    parts.neon_glyphs(ctx, fr, slot.name, "board_word", word, (u0, 1.05), cell, 0.04, 0.026, "neon_pink",
                      NEON_STRENGTH, flick={4: ("buzz", 31)}, back_w=-0.045)
    tag = names.NAMES["face_tag"] + " " + names.KANA["face"]
    c2 = 0.06
    t2 = ((len(tag) - 1) * 6 + 4) * c2
    parts.neon_glyphs(ctx, fr, slot.name, "board_tag", tag, ((right0 + right1) / 2 - t2 / 2, 0.15), c2, 0.04, 0.018,
                      lambda k: "neon_cyan" if k < 4 else "neon_white", NEON_STRENGTH * 0.9, back_w=-0.045)
    parts.neon_line(ctx, fr, slot.name, "board_rule", [(right0 + 0.1, -0.45), (right1 - 0.1, -0.45)], 0.04, 0.018,
                    "neon_yellow", FRAME_STRENGTH)
    parts.neon_loop(ctx, fr, slot.name, "board_frame", -w / 2 + 0.06, -h / 2 + 0.06, w / 2 - 0.06, h / 2 - 0.06, 0.03,
                    0.03, "neon_cyan", FRAME_STRENGTH, chamfer=0.2, flicker=("buzz", 37))
    # red beacons on the top corners, a ladder up the left leg
    for k, u in enumerate((-w / 2 - 0.05, w / 2 + 0.05)):
        fr.box(ctx, "board_beacon_post_%d" % k, (0.05, 0.05, 0.3), (u, h / 2 + 0.25, -0.2), parts.steel(ctx))
        b = geom.box(ctx, "board_beacon_%d" % k, (0.12, 0.12, 0.12), tuple(fr.p(u, h / 2 + 0.44, -0.2)),
                     materials.neon_flicker(ctx.name("beacon"), "neon_red", 7, kind="blink", strength=25.0),
                     rotation=(0.0, 0.0, fr.rot_z), uv=None)
        b.visible_shadow = False
    lu = -3.5 + 0.45
    rails = []
    for du in (-0.2, 0.2):
        a, b = fr.p(lu + du, roof - cz, -0.32), fr.p(lu + du, cv, -0.32)
        rails.append(((a + b) / 2, (fr.r, fr.n, fr.up), (0.02, 0.02, (b - a).length / 2)))
    nr = int((cv - (roof - cz)) / 0.3)
    for i in range(1, nr):
        c = fr.p(lu, roof - cz + i * 0.3, -0.32)
        rails.append((c, (fr.r, fr.n, fr.up), (0.2, 0.015, 0.015)))
    verts, faces = parts.oriented_boxes(rails, rails[0][0])
    geom.mesh_object(ctx, "board_ladder", verts, faces, parts.steel(ctx), location=tuple(rails[0][0]), uv=None)
    parts.transformer(ctx, fr, "board", (2.6, cv + 0.2, -0.55), size=(0.6, 0.4, 0.4))
    parts.cable(ctx, "board_cable_0", fr.p(2.3, cv + 0.3, -0.55), fr.p(1.6, -0.9, -0.36), 0.25)
    parts.cable(ctx, "board_cable_1", fr.p(2.9, cv + 0.1, -0.55), fr.p(3.4, roof - cz + 0.05, -0.9), 0.1)


def _wall_box(ctx, fr, key, size, at_uv, kind="steel"):
    """A backing box flat on the wall: its back on the wall plane (w = -0.05), `size` (w,
    depth, h). Returns the w of its front face."""
    depth = size[1]
    fr.box(ctx, key, size, (at_uv[0], at_uv[1], -0.05 + depth / 2), parts.backing_material(ctx, kind))
    return -0.05 + depth


def _text_width(text, cell):
    return ((len(text) - 1) * 6 + 4) * cell


def stair_side(ctx):
    slot = _slot("stair_side")
    fr = Frame.of(slot)
    w, h = slot.size
    front = _wall_box(ctx, fr, "stair_box", (w, 0.08, h), (0.0, 0.0), "black")
    text = names.NAMES["residents"]
    # T09 (P-25): smaller letters set from the box's left end, so the stair's rail and the
    # person on the stairs, in front of its right end, no longer cut the word
    cell = 0.034
    parts.neon_glyphs(ctx, fr, slot.name, "stair", text, (-w / 2 + 0.12, 3.5 * cell), cell, front + 0.025,
                      0.011, lambda k: "neon_red" if text[k] == "3" else "neon_white", NEON_STRENGTH * 0.8,
                      flick={4: ("stutter", 41)}, back_w=front)
    parts.transformer(ctx, fr, "stair", (w / 2 + 0.2, 0.0, -0.05 + 0.08), size=(0.2, 0.14, 0.22), conduit_to=-1.0)
    parts.cable(ctx, "stair_cable", fr.p(w / 2 + 0.1, 0.06, 0.03), fr.p(w / 2 - 0.02, 0.12, front - 0.01), 0.05, 0.008)
    for s in (-1, 1):
        fr.box(ctx, "stair_bolt_%+d" % s, (0.04, 0.03, 0.04), (s * (w / 2 - 0.06), 0.0, front + 0.015),
               parts.steel(ctx))


def neighbour_left(ctx):
    slot = _slot("neighbour_left")
    fr = Frame.of(slot)
    w, h = slot.size
    top = h / 2
    box_h = 3.55
    bv = top - box_h / 2
    front = _wall_box(ctx, fr, "club_box", (w, 0.16, box_h), (0.0, bv), "black")
    cell, gap = 0.085, 1.2
    parts.neon_glyphs(ctx, fr, slot.name, "club", names.NAMES["club"], (0.0, top - 0.18), cell, front + 0.04, 0.022,
                      "neon_cyan", NEON_STRENGTH, flick={2: ("buzz", 51)}, vertical=True, gap=gap, back_w=front)
    parts.transformer(ctx, fr, "club", (w / 2 + 0.3, top - 0.4, -0.05 + 0.1), size=(0.3, 0.2, 0.36),
                      conduit_to=-h / 2 - 0.8)
    parts.cable(ctx, "club_cable", fr.p(w / 2 + 0.2, top - 0.3, 0.05), fr.p(w / 2 - 0.05, top - 0.05, front - 0.02), 0.12)
    parts.neon_loop(ctx, fr, slot.name, "club_frame", -w / 2 + 0.07, bv - box_h / 2 + 0.07, w / 2 - 0.07,
                    bv + box_h / 2 - 0.07, front + 0.03, 0.02, "neon_magenta", FRAME_STRENGTH, chamfer=0.1,
                    flicker=("surge", 53))
    # the dancer below, projected from a box on the wall
    dsz = (1.1, 1.1 * 40 / 32)
    dv = bv - box_h / 2 - 0.08 - dsz[1] / 2
    parts.hologram(ctx, fr, slot.name, "dancer", sprites.dancer_sheet(), dsz, (0.0, dv, 0.4), HOLO_STRENGTH,
                   opacity=0.9, seed=105)
    pv = dv - dsz[1] / 2 - 0.16
    box, lens = parts.projector(ctx, fr, "dancer", (0.0, pv, 0.2), sprites.PINK, facing="up", size=(0.36, 0.34, 0.18))
    parts.bracket_arm(ctx, "dancer_arm", fr.p(0.0, pv - 0.05, -0.05), fr.p(0.0, pv - 0.05, 0.05), 0.03)
    parts.light_cone(ctx, fr, "dancer", lens, (0.0, dv, 0.4), dsz, sprites.PINK, strength=1.2, opacity=0.10,
                     light_energy=BEAM_ENERGY * 0.5)


def neighbour_right(ctx):
    slot = _slot("neighbour_right")
    fr = Frame.of(slot)
    w, h = slot.size
    bu, bw = -0.45, 2.2
    front = _wall_box(ctx, fr, "ramen_box", (bw, 0.14, 1.2), (bu, 0.0), "lacquer")
    word = names.NAMES["ramen"]
    cell = 0.09
    parts.neon_glyphs(ctx, fr, slot.name, "ramen", word, (bu - _text_width(word, cell) / 2, 0.39), cell, front + 0.04,
                      0.024, "neon_yellow", NEON_STRENGTH, flick={1: ("stutter", 61), 3: ("stutter", 63)}, back_w=front)
    sub = names.KANA["ramen"]
    c2 = 0.045
    parts.neon_glyphs(ctx, fr, slot.name, "ramen_kana", sub, (bu - _text_width(sub, c2) / 2, -0.24), c2, front + 0.03,
                      0.012, "neon_white", NEON_STRENGTH * 0.8, back_w=front)
    parts.transformer(ctx, fr, "ramen", (bu - bw / 2 - 0.25, 0.3, -0.05 + 0.1), size=(0.26, 0.2, 0.32), conduit_to=-2.0)
    parts.cable(ctx, "ramen_cable", fr.p(bu - bw / 2 - 0.15, 0.35, 0.05), fr.p(bu - bw / 2 + 0.03, 0.45, front - 0.02),
                0.1)
    rsz = (1.05, 1.05)
    ru = bu + bw / 2 + 0.1 + rsz[0] / 2
    parts.hologram(ctx, fr, slot.name, "ramen", sprites.ramen_sheet(), rsz, (ru, 0.08, 0.3), HOLO_STRENGTH,
                   opacity=0.9, seed=106)
    pv = 0.08 - rsz[1] / 2 - 0.14
    box, lens = parts.projector(ctx, fr, "ramen", (ru, pv, 0.12), sprites.CYAN, facing="up", size=(0.3, 0.32, 0.16))
    parts.light_cone(ctx, fr, "ramen", lens, (ru, 0.08, 0.3), rsz, sprites.CYAN, strength=1.2, opacity=0.10,
                     light_energy=BEAM_ENERGY * 0.5)


def opposite_wall_1(ctx):
    slot = _slot("opposite_wall_1")
    fr = Frame.of(slot)
    w, h = slot.size
    front = _wall_box(ctx, fr, "karaoke_box", (w, 0.12, h), (0.0, 0.0), "steel")
    word = names.NAMES["karaoke"]
    cell = 0.055
    parts.neon_glyphs(ctx, fr, slot.name, "karaoke", word, (-_text_width(word, cell) / 2 - 0.15, 0.22 + 3 * cell), cell,
                      front + 0.03, 0.016, "neon_magenta", NEON_STRENGTH, flick={5: ("buzz", 71)}, back_w=front)
    tag = names.NAMES["karaoke_tag"] + " " + names.KANA["karaoke"]
    c2 = 0.04
    parts.neon_glyphs(ctx, fr, slot.name, "karaoke_tag", tag, (-_text_width(tag, c2) / 2 - 0.15, -0.3 + 3 * c2), c2,
                      front + 0.03, 0.011, "neon_cyan", NEON_STRENGTH * 0.9, back_w=front)
    parts.transformer(ctx, fr, "karaoke", (0.0, h / 2 + 0.2, -0.05 + 0.1), size=(0.4, 0.2, 0.25))
    parts.cable(ctx, "karaoke_cable", fr.p(0.25, h / 2 + 0.15, 0.05), fr.p(0.9, h / 2 - 0.02, front - 0.02), 0.15)
    au = w / 2 - 0.32
    parts.neon_line(ctx, fr, slot.name, "karaoke_arrow", [(au - 0.12, 0.25), (au + 0.12, 0.0), (au - 0.12, -0.25)],
                    front + 0.03, 0.018, "neon_yellow", FRAME_STRENGTH, flicker=("blink", 73))


def opposite_wall_2(ctx):
    slot = _slot("opposite_wall_2")
    fr = Frame.of(slot)
    w, h = slot.size
    front = _wall_box(ctx, fr, "hotel_box", (w, 0.12, h), (0.0, 0.0), "steel")
    parts.neon_glyphs(ctx, fr, slot.name, "hotel", names.NAMES["hotel"], (0.0, h / 2 - 0.25), 0.075, front + 0.03, 0.02,
                      "neon_blue", NEON_STRENGTH, flick={3: ("buzz", 81)}, vertical=True, gap=1.5, back_w=front)
    parts.transformer(ctx, fr, "hotel", (0.0, h / 2 + 0.2, -0.05 + 0.1), size=(0.36, 0.2, 0.25))
    parts.cable(ctx, "hotel_cable", fr.p(-0.2, h / 2 + 0.15, 0.05), fr.p(-0.45, h / 2 - 0.02, front - 0.02), 0.08)
    parts.neon_loop(ctx, fr, slot.name, "hotel_frame", -w / 2 + 0.06, -h / 2 + 0.06, w / 2 - 0.06, h / 2 - 0.06,
                    front + 0.02, 0.018, "neon_red", FRAME_STRENGTH, chamfer=0.08)


BUILDERS = {
    "vertical_banner": vertical_banner,
    "facade_holo": facade_holo,
    "street_holo": street_holo,
    "roof_billboard": roof_billboard,
    "stair_side": stair_side,
    "neighbour_left": neighbour_left,
    "neighbour_right": neighbour_right,
    "opposite_wall_1": opposite_wall_1,
    "opposite_wall_2": opposite_wall_2,
}
"""One builder for each of this module's slots."""


def build(ctx):
    """Fill every sign slot of this module."""
    names.SHOWN.clear()
    parts._TEX.clear()
    for name in layout.slots_for("signs"):
        BUILDERS[name](ctx)
    return ctx
