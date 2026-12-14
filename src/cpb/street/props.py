"""street.props: the city's leftovers on the sidewalks, each one object tagged cpb_prop with
its kind (read by `street-dressing`): vending machines, bicycles, scooters, bins and bags,
a hydrant, bollards, crates, cones, a delivery cart, a newspaper box, a ticket kiosk,
capsule-toy machines, litter.

Builders make a `kit.Mesh` in the prop's own frame (base at z 0, front toward -Y); `PLACES`
says where each goes: (kind, builder, x, y, heading, args). Every footprint stays out of
`kit.keep_clear_boxes()` (the stair's footprint, the cafe front, the anchors, the camera
lane), which tests/street checks.
"""
import math

import bpy

from cpb.core import layout

from . import kit, mats, tex
from .kit import Mesh

ZS, ZR = layout.SIDEWALK_Z, layout.STREET_Z


# ----------------------------------------------------------------------------- materials


def _m(ctx):
    """The props' shared materials, made once."""
    S, F = mats.surf, mats.flat
    return {
        "steel": S(ctx, "prop_steel", lambda: tex.paint("#4a4f58", 91, grime=0.3, scratches=8), roughness=0.45,
                   metallic=0.7),
        "rubber": F(ctx, "rubber", "#0c0d10", roughness=0.7),
        "chrome": F(ctx, "chrome", "#9aa0a8", roughness=0.25, metallic=1.0),
        "seat": F(ctx, "seat", "#141418", roughness=0.5),
        "basket": S(ctx, "basket", lambda: _grid_canvas("#5a5e66"), roughness=0.5, metallic=0.6, alpha=True),
        "bag": S(ctx, "bag", lambda: tex.bag(92), roughness=0.22),
        "bag_blue": S(ctx, "bag_blue", lambda: _tint(tex.bag(93), (0.5, 0.7, 1.6)), roughness=0.25),
        "bin_green": S(ctx, "bin_green", lambda: tex.ribbed("#2f4a3a", 94), roughness=0.55),
        "bin_grey": S(ctx, "bin_grey", lambda: tex.ribbed("#4a4c55", 95), roughness=0.55),
        "bin_blue": S(ctx, "bin_blue", lambda: tex.ribbed("#24406a", 96), roughness=0.55),
        "hydrant": S(ctx, "hydrant", lambda: tex.paint("#8a1f24", 97, grime=0.35, scratches=10), roughness=0.5,
                     metallic=0.3),
        "bollard": S(ctx, "bollard", lambda: tex.bands([(0, 6, "#14151a"), (6, 9, "#d8d8d0"), (9, 12, "#14151a"),
                                                        (12, 32, "#3a3e46")], 8, 32, 98), roughness=0.45, metallic=0.4),
        "cone": S(ctx, "cone", lambda: tex.bands([(0, 10, "#ff6a1a"), (10, 17, "#d8d8d0"), (17, 30, "#ff6a1a"),
                                                  (30, 32, "#111114")], 8, 32, 99), roughness=0.5),
        "crate_wood": S(ctx, "crate_wood", lambda: tex.crate("wood", 100), roughness=0.85),
        "crate_a": S(ctx, "crate_a", lambda: tex.crate("plastic", 101), roughness=0.55),
        "crate_b": S(ctx, "crate_b", lambda: tex.crate("plastic", 102), roughness=0.55),
        "box": S(ctx, "parcel", lambda: tex.cardboard(103), roughness=0.9),
        "news": S(ctx, "news_front", lambda: tex.screen_front("news", 104), roughness=0.4),
        "ticket": S(ctx, "ticket_front", lambda: tex.screen_front("ticket", 105), roughness=0.35, strength=3.0),
        "pay": S(ctx, "pay_front", lambda: tex.screen_front("pay", 106), roughness=0.35, strength=2.5),
        "body_dark": S(ctx, "body_dark", lambda: tex.paint("#2a2e36", 107, grime=0.3, scratches=8, stickers=3),
                       roughness=0.5, metallic=0.4),
        "body_white": S(ctx, "body_white", lambda: tex.paint("#c8ccd2", 108, grime=0.35, scratches=6, stickers=4),
                        roughness=0.45, metallic=0.2),
        "body_red": S(ctx, "body_red", lambda: tex.paint("#7a1a2a", 109, grime=0.3, scratches=6, stickers=2),
                      roughness=0.45, metallic=0.2),
        "body_navy": S(ctx, "body_navy", lambda: tex.paint("#243a6a", 110, grime=0.3, scratches=6, stickers=3),
                       roughness=0.45, metallic=0.2),
        "mint": S(ctx, "scooter_mint", lambda: tex.paint("#4a9a8a", 111, grime=0.1, scratches=6), roughness=0.35,
                  metallic=0.2),
        "plum": S(ctx, "scooter_plum", lambda: tex.paint("#5a2a5a", 112, grime=0.1, scratches=6), roughness=0.35,
                  metallic=0.2),
        "frame_red": F(ctx, "frame_red", "#8a2030", roughness=0.35, metallic=0.5),
        "frame_teal": F(ctx, "frame_teal", "#1f6a6a", roughness=0.35, metallic=0.5),
        "frame_black": F(ctx, "frame_black", "#1a1c20", roughness=0.35, metallic=0.5),
        "frame_cream": F(ctx, "frame_cream", "#c8b890", roughness=0.35, metallic=0.4),
        "lens": mats.glow(ctx, "tail_light", "#ff2a3a", 3.0),
        "head": mats.glow(ctx, "head_light", "#fff2d8", 2.0),
        "capsule": S(ctx, "capsule_front", _capsule_canvas, roughness=0.3, strength=1.5),
        "lantern": S(ctx, "lantern", _lantern_canvas, roughness=0.6, strength=2.5),
        "pot": S(ctx, "planter", lambda: tex.paint("#6a3a2a", 114, grime=0.35, scratches=2), roughness=0.8),
        "leaf": S(ctx, "leaves", _leaf_canvas, roughness=0.7),
        "litter": S(ctx, "litter", _litter_canvas, roughness=0.6, alpha=True),
        "cabinet": S(ctx, "cabinet", lambda: tex.paint("#5a6a5e", 113, grime=0.3, scratches=8, stickers=5),
                     roughness=0.5, metallic=0.3),
        "cabinet_front": S(ctx, "cabinet_front", _cabinet_canvas, roughness=0.5, metallic=0.3),
        "orange": F(ctx, "post_orange", "#d0601a", roughness=0.45),
        "mirror": F(ctx, "mirror", "#c8ccd0", roughness=0.2, metallic=1.0),  # T09 (P-19): was 0.04
        "road_sign": S(ctx, "road_sign", _road_sign_canvas, roughness=0.35),
        "plate": S(ctx, "sign_plate", lambda: _plate_canvas(), roughness=0.4),
    }


def _tint(c, k):
    c.a[..., :3] = (c.a[..., :3] * k).clip(0, 1)
    return c


def _grid_canvas(col):
    c = tex.pixel.Canvas(16, 16, (0, 0, 0, 0))
    for i in range(0, 16, 3):
        c.rect(i, 0, 1, 16, col).rect(0, i, 16, 1, col)
    return c


def _capsule_canvas():
    """32 x 48: a capsule-toy machine's front: a clear globe of capsules, a lit title card,
    the crank and the chute. (colour, emission)"""
    import numpy as np
    rng = np.random.default_rng(121)
    c = tex.pixel.Canvas(32, 48, "#d83a6a").noise(0.08, seed=121)
    e = tex.pixel.Canvas(32, 48, "#000000")
    c.rect(3, 3, 26, 22, "#1a2030")
    caps = ("#ff2ec4", "#19f6ff", "#ffe14a", "#39ff7a", "#ff7a1a", "#e8f4ff")
    for _ in range(26):
        x, y = int(rng.integers(4, 26)), int(rng.integers(10, 22))
        col = caps[int(rng.integers(len(caps)))]
        c.rect(x, y, 3, 3, col).pixel(x, y, "#ffffff")
    c.rect(3, 3, 26, 22, "#9ab0c0", outline=True)
    c.rect(4, 27, 24, 7, "#f0f0e0")
    c.text(tex.kana(rng, 4), 5, 27, "#d83a6a")
    e.rect(4, 27, 24, 7, "#c8c8b0")
    e.text(tex.kana(rng, 4), 5, 27, "#000000")
    c.rect(12, 36, 8, 8, "#c8c8cc").rect(15, 37, 2, 6, "#5a5a60")
    c.rect(4, 38, 6, 6, "#14141a")
    return c, e


def _cabinet_canvas():
    """32 x 48 cabinet doors: louvres, a yellow warning plate, flyers and tags."""
    import numpy as np
    rng = np.random.default_rng(131)
    c = tex.pixel.Canvas(32, 48, "#5a6a5e").noise(0.1, seed=131)
    c.rect(15, 2, 1, 44, "#2a322c")
    for y in range(4, 14, 2):
        c.rect(3, y, 10, 1, "#2a322c").rect(18, y, 10, 1, "#2a322c")
    c.rect(4, 18, 9, 7, "#c9b030").rect(7, 19, 3, 4, "#14151a")
    c.rect(19, 18, 9, 14, "#d8d4c0").text(tex.kana(rng, 1), 21, 20, "#1a1a1a")
    tex.spray_text(c, rng, "OHM", 3, 34, fade=0.8)
    tex.blotch(c, rng, 0.25, cell=4)
    c.dither("#1a1c1a", 0.4, seed=132, region=(0, 42, 32, 6))
    return c


def _road_sign_canvas():
    """32 x 32 round sign: blue disc, white rim, a white arrow."""
    c = tex.pixel.Canvas(32, 32, "#d8d8dc")
    import numpy as np
    yy, xx = np.mgrid[0:32, 0:32]
    r = np.hypot(xx - 15.5, yy - 15.5)
    c.a[r < 13.5, :3] = tex.C("#1f4ab0")[:3]
    c.rect(14, 8, 4, 14, "#e8e8ec")
    for k in range(6):
        c.rect(15 - k, 8 + k, 2 + 2 * k, 1, "#e8e8ec")
    c.noise(0.08, seed=133)
    return c


def _plate_canvas():
    import numpy as np
    rng = np.random.default_rng(134)
    c = tex.pixel.Canvas(32, 16, "#e8e8ec")
    c.rect(0, 0, 32, 16, "#1f4ab0", outline=True)
    c.text(tex.kana(rng, 4), 3, 4, "#1f4ab0")
    return c


def _lantern_canvas():
    """16 x 32 paper lantern: red paper with ribs and a black glyph. (colour, emission)"""
    import numpy as np
    rng = np.random.default_rng(141)
    c = tex.pixel.Canvas(16, 32, "#c8281e").noise(0.1, seed=141)
    e = tex.pixel.Canvas(16, 32, "#ff5a2a")
    for y in range(0, 32, 4):
        c.rect(0, y, 16, 1, "#7a1410")
        e.rect(0, y, 16, 1, "#3a0a06")
    g = tex.kana(rng, 2)
    c.vtext(g, 5, 8, "#14100e")
    e.vtext(g, 5, 8, "#000000")
    return c, e


def _leaf_canvas():
    """16 x 16 leaves: dark greens with lighter veins."""
    c = tex.pixel.Canvas(16, 16, "#1f3a22").noise(0.25, seed=142, mono=False)
    c.dither("#3a6a34", 0.25, seed=143)
    c.dither("#0e1a10", 0.2, seed=144)
    return c


def _litter_canvas():
    """64 x 16 atlas of four litter sprites with alpha: a crumpled flyer, a flattened can,
    butts, a receipt."""
    c = tex.pixel.Canvas(64, 16, (0, 0, 0, 0))
    c.rect(2, 3, 11, 9, "#b8b0a0").rect(4, 5, 7, 1, "#5a5048").rect(4, 8, 5, 1, "#5a5048").rect(9, 3, 4, 3, "#ff2ec4")
    c.rect(19, 5, 10, 6, "#c83030").rect(21, 6, 6, 1, "#e8e8e8").rect(19, 5, 2, 6, "#9aa0a8")
    for x, y in ((34, 4), (38, 9), (43, 6), (40, 12)):
        c.rect(x, y, 3, 1, "#d8d0c0").pixel(x + 3, y, "#c87a3a")
    c.rect(51, 1, 6, 14, "#e0e0d8")
    for y in range(3, 14, 2):
        c.rect(52, y, 4, 1, "#8a8a88")
    return c


# ----------------------------------------------------------------------------- builders


def vending_machine(ctx, M, theme):
    front = mats.surf(ctx, "vending_%s" % theme, lambda: tex.vending_front(theme, 41 + len(theme)),
                      roughness=0.3, strength=4.5)
    body = {"cyan": M["body_white"], "pink": M["body_red"], "yellow": M["body_navy"]}[theme]
    m = Mesh()
    m.box((1.0, 0.75, 0.06), (0, 0, 0.03), M["body_dark"])
    m.box((1.0, 0.75, 1.8), (0, 0, 0.06 + 0.9), body)
    m.box((1.04, 0.79, 0.06), (0, 0, 1.89), M["body_dark"])
    m.panel((0.92, 1.72), (0, -0.377, 0.98), (0, -1, 0), front)
    return m, front


def recycle_bin(ctx, M):
    m = Mesh()
    m.box((0.55, 0.4, 0.85), (0, 0, 0.425), M["bin_blue"])
    m.box((0.58, 0.43, 0.04), (0, 0, 0.87), M["body_dark"])
    for dx in (-0.13, 0.13):
        m.prism(0.07, 0.01, (dx, 0, 0.89), M["rubber"], sides=6)
    return m


def wheelie_bin(ctx, M, color):
    m = Mesh()
    mat = M["bin_" + color]
    m.prism(0.34, 0.95, (0, 0, 0.06), mat, sides=4, radius_top=0.4, phase=0.5)
    m.box((0.6, 0.66, 0.05), (0, -0.02, 1.0), mat, rot=(0.08, 0, 0))
    m.box((0.5, 0.05, 0.06), (0, 0.33, 0.9), M["rubber"])
    for dx in (-0.2, 0.2):
        m.prism(0.08, 0.05, (dx, 0.28, 0.08), M["rubber"], sides=8, rot=(0, math.pi / 2, 0))
    return m


def can_bin(ctx, M):
    m = Mesh()
    m.prism(0.26, 0.82, (0, 0, 0), M["bin_grey"], sides=8)
    m.prism(0.28, 0.08, (0, 0, 0.82), M["steel"], sides=8, radius_top=0.2)
    m.box((0.12, 0.02, 0.12), (0, -0.27, 0.6), M["body_white"])
    return m


def trash_bag(ctx, M, rng, blue=False):
    m = Mesh()
    mat = M["bag_blue" if blue else "bag"]
    n = 7
    rings = ((0.0, 0.24), (0.18, 0.31), (0.36, 0.24), (0.48, 0.1))
    v = []
    for z, r in rings:
        for i in range(n):
            a = 2 * math.pi * i / n
            rr = r * (0.8 + 0.4 * rng.random())
            v.append((rr * math.cos(a), rr * math.sin(a) * 0.85, z + 0.05 * rng.random()))
    f = []
    for k in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            f.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    f.append(tuple(reversed(range(n))))
    top = (len(rings) - 1) * n
    f.append(tuple(range(top, top + n)))
    m.add(v, f, mat)
    m.prism(0.04, 0.1, (0.0, 0.0, 0.5), mat, sides=4, radius_top=0.07)
    return m


def bicycle(ctx, M, frame, basket=True, roll=0.0):
    m = Mesh()
    fr = M[frame]
    R, F = (-0.52, 0.0, 0.33), (0.52, 0.0, 0.33)
    BB, S, H, HB = (-0.04, 0.0, 0.3), (-0.2, 0.0, 0.82), (0.36, 0.0, 0.86), (0.42, 0.0, 0.66)
    for c in (R, F):
        m.ring(c, 0.32, 0.024, M["rubber"], axis="y", segments=12, sides=4)
        m.ring(c, 0.27, 0.01, M["chrome"], axis="y", segments=10, sides=3)
        for a in (0.0, math.pi / 2):
            m.box((0.54, 0.008, 0.012), c, M["chrome"], rot=(0, a, 0))
            m.box((0.54, 0.008, 0.012), c, M["chrome"], rot=(0, a + math.pi / 4, 0))
    for a, b in ((BB, S), (S, H), (BB, HB), (R, BB), (R, S), (HB, F), (HB, H)):
        m.tube([a, b], 0.018, fr, sides=4, caps=False)
    m.tube([H, (0.32, 0.0, 0.98), (0.25, -0.24, 0.98)], 0.012, M["chrome"], sides=4)
    m.tube([(0.32, 0.0, 0.98), (0.25, 0.24, 0.98)], 0.012, M["chrome"], sides=4)
    m.tube([S, (-0.21, 0.0, 0.9)], 0.012, M["chrome"], sides=4)
    m.box((0.24, 0.12, 0.05), (-0.22, 0.0, 0.93), M["seat"])
    m.box((0.18, 0.05, 0.05), BB, M["steel"])
    m.box((0.38, 0.12, 0.02), (-0.55, 0.0, 0.62), fr)  # rear carrier
    m.box((0.36, 0.12, 0.02), (-0.5, 0.0, 0.62), M["chrome"])
    m.box((0.05, 0.03, 0.03), (-0.72, 0.0, 0.62), M["lens"])
    if basket:
        m.box((0.34, 0.3, 0.22), (0.62, 0.0, 0.9), M["basket"])
    if roll:
        m.v = [kit.rot_xyz(p, (roll, 0.0, 0.0)) for p in m.v]
    return m


def scooter(ctx, M, paint):
    """A step-through motor scooter with a top box, along local X (front +X)."""
    m = Mesh()
    P = M[paint]
    for x in (-0.55, 0.6):
        m.ring((x, 0, 0.2), 0.17, 0.05, M["rubber"], axis="y", segments=10, sides=4)
        m.prism(0.1, 0.1, (x, 0.05, 0.2), M["chrome"], sides=8, rot=(math.pi / 2, 0, 0))
    m.box((0.62, 0.34, 0.08), (0.08, 0, 0.27), P)                                   # floor board
    # the rear body: a wedge, low at the floor, high under the seat, tucked over the wheel
    rb = [(-0.25, -0.2, 0.22), (-0.95, -0.17, 0.42), (-0.95, -0.17, 0.62), (-0.25, -0.2, 0.62),
          (-0.25, 0.2, 0.22), (-0.95, 0.17, 0.42), (-0.95, 0.17, 0.62), (-0.25, 0.2, 0.62)]
    m.add(rb, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], P)
    m.box((0.62, 0.3, 0.1), (-0.58, 0, 0.67), M["seat"])                            # seat
    m.box((0.1, 0.44, 0.66), (0.42, 0, 0.6), P, rot=(0, -0.22, 0))                   # leg shield
    m.box((0.34, 0.2, 0.06), (0.62, 0, 0.42), P, rot=(0, 0.25, 0))                   # front fender
    m.tube([(0.47, 0, 0.92), (0.6, 0, 0.3)], 0.03, P, sides=4)                      # steering column
    m.tube([(0.6, 0, 0.3), (0.6, 0, 0.2)], 0.02, M["chrome"], sides=4)
    m.tube([(0.44, -0.3, 0.98), (0.47, 0, 0.94), (0.44, 0.3, 0.98)], 0.015, M["chrome"], sides=4)
    m.box((0.16, 0.24, 0.13), (0.53, 0, 0.94), P)
    m.box((0.02, 0.12, 0.08), (0.615, 0, 0.94), M["head"])
    for sy in (-0.3, 0.3):
        m.tube([(0.44, sy * 0.6, 0.98), (0.4, sy, 1.18)], 0.008, M["chrome"], sides=3)
        m.box((0.03, 0.08, 0.06), (0.4, sy, 1.2), M["chrome"])
    m.box((0.03, 0.14, 0.05), (-0.96, 0, 0.52), M["lens"])
    m.box((0.34, 0.32, 0.26), (-0.8, 0, 0.85), M["body_dark"])                     # top box
    return m


def hydrant(ctx, M):
    m = Mesh()
    H = M["hydrant"]
    m.prism(0.17, 0.06, (0, 0, 0), H, sides=8)
    m.prism(0.12, 0.5, (0, 0, 0.06), H, sides=8)
    m.prism(0.15, 0.05, (0, 0, 0.5), H, sides=8)
    m.prism(0.12, 0.12, (0, 0, 0.55), H, sides=8, radius_top=0.05)
    m.prism(0.03, 0.04, (0, 0, 0.67), H, sides=5)
    for a in (0.0, math.pi):
        m.prism(0.05, 0.1, (0.1 * math.cos(a), 0, 0.36), H, sides=6, rot=(0, math.pi / 2 * (1 if a == 0 else -1), 0))
    m.prism(0.065, 0.1, (0, -0.1, 0.33), H, sides=6, rot=(math.pi / 2, 0, 0))
    return m


def bollard(ctx, M):
    m = Mesh()
    m.prism(0.08, 0.82, (0, 0, 0), M["bollard"], sides=8)
    m.prism(0.085, 0.06, (0, 0, 0.82), M["steel"], sides=8, radius_top=0.04)
    return m


def cone(ctx, M, fallen=False):
    m = Mesh()
    m.box((0.36, 0.36, 0.035), (0, 0, 0.0175), M["cone"])
    m.prism(0.15, 0.66, (0, 0, 0.035), M["cone"], sides=8, radius_top=0.03)
    if fallen:
        m.v = [kit.add3(kit.rot_xyz(p, (0.0, math.pi / 2 - 0.25, 0.0)), (0.0, 0.0, 0.17)) for p in m.v]
    return m


def crate_stack(ctx, M, rng, n):
    m = Mesh()
    z = 0.0
    for k in range(n):
        kind = rng.choice(("crate_wood", "crate_a", "crate_b"))
        h = 0.3 if kind != "crate_wood" else 0.36
        m.box((0.52, 0.36, h), (rng.uniform(-0.04, 0.04), rng.uniform(-0.03, 0.03), z + h / 2), M[kind],
              rot=(0, 0, rng.uniform(-0.12, 0.12)))
        z += h
    return m


def cart(ctx, M, rng):
    """A parked delivery hand cart loaded with parcels and a strap."""
    m = Mesh()
    m.box((1.0, 0.6, 0.05), (0, 0, 0.24), M["steel"])
    for x in (-0.38, 0.38):
        for y in (-0.24, 0.24):
            m.prism(0.09, 0.05, (x, y + (0.025 if y < 0 else -0.025), 0.1), M["rubber"], sides=8,
                    rot=(math.pi / 2, 0, 0))
            m.box((0.04, 0.04, 0.12), (x, y, 0.17), M["steel"])
    m.tube([(-0.5, -0.27, 0.26), (-0.55, -0.27, 1.05), (-0.55, 0.27, 1.05), (-0.5, 0.27, 0.26)], 0.018,
           M["chrome"], sides=4)
    z = 0.265
    for k, (w, d, h) in enumerate(((0.6, 0.5, 0.35), (0.45, 0.4, 0.3), (0.3, 0.3, 0.22))):
        m.box((w, d, h), (rng.uniform(-0.08, 0.1), rng.uniform(-0.05, 0.05), z + h / 2), M["box"],
              rot=(0, 0, rng.uniform(-0.2, 0.2)))
        z += h
    m.tube([(0.0, -0.3, 0.26), (0.0, -0.3, z), (0.0, 0.3, z), (0.0, 0.3, 0.26)], 0.012, M["frame_red"], sides=3)
    return m


def news_box(ctx, M):
    m = Mesh()
    m.box((0.08, 0.08, 0.5), (0, 0, 0.25), M["steel"])
    m.box((0.52, 0.45, 0.75), (0, 0, 0.5 + 0.375), M["body_navy"])
    m.box((0.56, 0.49, 0.04), (0, 0, 1.27), M["body_navy"])
    m.panel((0.48, 0.7), (0, -0.227, 0.875), (0, -1, 0), M["news"])
    return m


def ticket_kiosk(ctx, M):
    m = Mesh()
    m.box((0.7, 0.5, 1.55), (0, 0, 0.775), M["body_dark"])
    m.box((0.8, 0.62, 0.06), (0, -0.04, 1.6), M["steel"], rot=(-0.12, 0, 0))
    m.panel((0.6, 0.9), (0, -0.252, 0.95), (0, -1, 0), M["ticket"])
    return m


def pay_station(ctx, M):
    m = Mesh()
    m.box((0.12, 0.12, 0.9), (0, 0, 0.45), M["steel"])
    m.box((0.34, 0.24, 0.5), (0, 0, 1.15), M["body_dark"])
    m.panel((0.3, 0.45), (0, -0.122, 1.15), (0, -1, 0), M["pay"])
    return m


def capsule_bank(ctx, M):
    """Capsule-toy machines two by two on a stand."""
    m = Mesh()
    m.box((1.0, 0.5, 0.25), (0, 0, 0.125), M["steel"])
    for i in range(2):
        for j in range(2):
            x, z = -0.25 + 0.5 * i, 0.25 + 0.72 * j
            m.box((0.46, 0.45, 0.7), (x, 0, z + 0.35), M["body_red"])
            m.panel((0.42, 0.66), (x, -0.227, z + 0.35), (0, -1, 0), M["capsule"])
    return m


def cabinet(ctx, M):
    """A utility cabinet on a plinth: louvres, a warning plate, stickers."""
    m = Mesh()
    m.box((0.95, 0.5, 0.12), (0, 0, 0.06), M["steel"])
    m.box((0.9, 0.45, 1.25), (0, 0, 0.745), M["cabinet"])
    m.box((0.96, 0.51, 0.05), (0, 0, 1.39), M["cabinet"])
    m.panel((0.86, 1.18), (0, -0.226, 0.75), (0, -1, 0), M["cabinet_front"])
    return m


def traffic_mirror(ctx, M):
    """A convex traffic mirror on an orange post (the mirror faces -Y)."""
    m = Mesh()
    m.prism(0.045, 2.6, (0, 0, 0), M["orange"], sides=6)
    m.tube([(0, 0, 2.45), (0, -0.12, 2.6)], 0.03, M["orange"], sides=4)
    n = 10
    ring = [(0.36 * math.cos(2 * math.pi * k / n), -0.16, 2.6 + 0.36 * math.sin(2 * math.pi * k / n)) for k in range(n)]
    m.tube(ring + [ring[0]], 0.035, M["orange"], sides=4, caps=False, closed=True)
    face = [(p[0] * 0.95, -0.17, 2.6 + (p[2] - 2.6) * 0.95) for p in ring]
    # T09 (P-19): a faceted convex face (a fan to a centre pushed out), not a flat disc, so
    # it shows pieces of the lit street instead of reflecting the dark wall behind the camera
    c = (0.0, -0.27, 2.6)
    for k in range(n):
        m.polygon([face[k], face[(k + 1) % n], c], M["mirror"])
    m.polygon([(p[0], -0.15, p[2]) for p in reversed(face)], M["orange"])
    return m


def sign_pole(ctx, M):
    """A grey post with a round blue arrow sign and a small plate (invented, no text)."""
    m = Mesh()
    m.prism(0.04, 2.7, (0, 0, 0), M["steel"], sides=6)
    n = 12
    disc = [(0.3 * math.cos(2 * math.pi * k / n), -0.05, 2.35 + 0.3 * math.sin(2 * math.pi * k / n)) for k in range(n)]
    uvs = [(0.5 + 0.5 * math.cos(2 * math.pi * k / n), 0.5 + 0.5 * math.sin(2 * math.pi * k / n)) for k in range(n)]
    m.polygon(disc, M["road_sign"], uvs)
    m.polygon([(p[0], -0.04, p[2]) for p in reversed(disc)], M["steel"])
    m.panel((0.4, 0.18), (0, -0.05, 1.9), (0, -1, 0), M["plate"])
    return m


def lantern(ctx, M):
    """A paper lantern hung from a bracket (the bracket's foot at the wall, z 0 = its hook),
    glowing warm red with glyphs."""
    m = Mesh()
    m.tube([(0, 0.25, 0.25), (0, 0.25, 0.0), (0, -0.05, 0.0)], 0.012, M["steel"], sides=3)
    m.tube([(0, -0.05, 0.0), (0, -0.05, -0.08)], 0.006, M["steel"], sides=3, caps=False)
    m.prism(0.15, 0.1, (0, -0.05, -0.33), M["lantern"], sides=8, radius_top=0.2)
    m.prism(0.2, 0.1, (0, -0.05, -0.23), M["lantern"], sides=8, radius_top=0.15)
    m.prism(0.1, 0.04, (0, -0.05, -0.37), M["seat"], sides=8)
    m.prism(0.1, 0.04, (0, -0.05, -0.12), M["seat"], sides=8)
    return m


def potted_plants(ctx, M, rng, n):
    """A cluster of pots by a door: tapered pots, faceted leaf heads."""
    m = Mesh()
    for k in range(n):
        x = (k - (n - 1) / 2) * 0.38 + rng.uniform(-0.05, 0.05)
        y = rng.uniform(-0.06, 0.06)
        r = rng.uniform(0.13, 0.19)
        h = rng.uniform(0.25, 0.42)
        m.prism(r * 0.8, h, (x, y, 0.0), M["pot"], sides=6, radius_top=r)
        lh = rng.uniform(0.3, 0.8)
        m.prism(r * 1.3, lh * 0.6, (x, y, h), M["leaf"], sides=5, radius_top=r * 1.6, phase=rng.random())
        m.prism(r * 1.6, lh * 0.4, (x, y, h + lh * 0.6), M["leaf"], sides=5, radius_top=0.02, phase=rng.random())
    return m


def litter(ctx, M, rng, area, n):
    """n litter sprites scattered flat over area (x0, x1, y0, y1, z), avoiding keep-clear."""
    m = Mesh()
    x0, x1, y0, y1, z = area
    boxes = kit.keep_clear_boxes()
    placed = 0
    for _ in range(n * 4):
        if placed >= n:
            break
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if kit.clear_of((x - 0.2, y - 0.2, z), (x + 0.2, y + 0.2, z + 0.01), boxes):
            continue
        k = rng.randrange(4)
        s = rng.uniform(0.14, 0.24)
        a = rng.uniform(0, 2 * math.pi)
        pts = [kit.add3(kit.rot_z((dx * s, dy * s, 0.0), math.degrees(a)), (x, y, z + 0.004 + 0.0005 * (placed % 3)))
               for dx, dy in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))]
        uv = ((k / 4, 0.0), ((k + 1) / 4, 0.0), ((k + 1) / 4, 1.0), (k / 4, 1.0))
        m.quad(pts, M["litter"], uv)
        placed += 1
    return m


# ----------------------------------------------------------------------------- placement

NL_Y = layout.NEIGHBOURS["left"].y0
NR_Y = layout.NEIGHBOURS["right"].y0

PLACES = (
    # left of the building, against the left neighbour
    ("vending_machine", "vending:cyan", -10.25, NL_Y - 0.4, 0.0),
    ("vending_machine", "vending:pink", -11.3, NL_Y - 0.4, 0.0),
    ("bin", "recycle", -9.45, NL_Y - 0.25, 0.0),
    ("capsule_machine", "capsule", -12.33, NL_Y - 0.27, 0.0),
    ("cabinet", "cabinet", -16.3, NL_Y - 0.27, 0.0),
    ("lantern", "lantern:2.85", -13.75, NL_Y - 0.25, 0.0),
    ("lantern", "lantern:2.85", -12.72, NL_Y - 0.25, 0.0),
    ("traffic_mirror", "mirror", -16.0, -3.3, 35.0),
    ("bicycle", "bike:frame_teal:1:0.04", -14.1, NL_Y - 0.95, 88.0),
    ("bicycle", "bike:frame_cream:1:-0.05", -14.65, NL_Y - 0.97, 93.0),
    ("bicycle", "bike:frame_red:0:0.03", -15.2, NL_Y - 0.95, 90.0),
    ("bin", "wheelie:green", -17.1, NL_Y - 0.4, 0.0),
    ("bin", "wheelie:grey", -17.85, NL_Y - 0.42, 4.0),
    ("trash_bag", "bags:5", -17.4, NL_Y - 1.1, 0.0),
    ("crate", "crates:3", -18.75, NL_Y - 0.3, 6.0),
    ("crate", "crates:2", -19.35, NL_Y - 0.65, -10.0),
    ("scooter", "scooter:mint", -10.6, -2.95, 180.0),
    ("hydrant", "hydrant", -9.2, -3.15, 0.0),
    ("newspaper_box", "news", -8.55, -2.9, 10.0),
    ("bollard", "bollard", -7.25, -3.3, 0.0),
    # in front of the cafe, by the curb
    ("bicycle", "bike:frame_black:1:0.0", -1.2, -3.15, 0.0),
    # in front of the stair, the strip by the curb
    ("bollard", "bollard", 2.2, -3.3, 0.0),
    ("bollard", "bollard", 4.1, -3.3, 0.0),
    ("bollard", "bollard", 6.0, -3.3, 0.0),
    ("bin", "can", 7.25, -3.05, 0.0),
    # right of the building, along the right neighbour
    ("newspaper_box", "news", 8.6, NR_Y - 0.3, 0.0),
    ("plant", "plant:3", 10.9, NR_Y - 0.35, 0.0),
    ("plant", "plant:2", 12.5, NR_Y - 0.32, 30.0),
    ("cart", "cart", 10.0, -1.9, 75.0),
    ("scooter", "scooter:plum", 10.75, -3.0, 0.0),
    ("pay_station", "pay", 12.8, -3.3, 0.0),
    ("kiosk", "ticket", 14.35, NR_Y - 0.33, 0.0),
    ("vending_machine", "vending:yellow", 15.3, NR_Y - 0.4, 0.0),
    ("sign_pole", "signpole", 8.75, -3.3, 0.0),
    ("bin", "wheelie:blue", 17.2, NR_Y - 0.42, 0.0),
    ("bin", "wheelie:green", 18.05, NR_Y - 0.42, -4.0),
    ("trash_bag", "bags:4", 17.5, NR_Y - 1.1, 0.0),
    ("crate", "crates:4", 18.9, NR_Y - 0.3, 3.0),
    ("bicycle", "bike:frame_black:0:0.0", 15.6, -2.75, 180.0),
    ("cone", "cone", 9.1, -3.92, 0.0),
    ("cone", "cone:fallen", 9.75, -3.95, 70.0),
    ("cone", "cone", -10.35, -5.35, 0.0),
    ("cone", "cone", -8.7, -6.55, 0.0),
    # the far sidewalk (seen in reflections and reverse shots)
    ("vending_machine", "vending:cyan", -11.5, -12.6, 180.0),
    ("bin", "can", -9.3, -12.7, 0.0),
    ("bin", "wheelie:grey", 9.4, -12.55, 180.0),
    ("trash_bag", "bags:3", 10.3, -12.35, 0.0),
    ("bollard", "bollard", -7.0, -11.75, 0.0),
    ("bollard", "bollard", 7.0, -11.75, 0.0),
)
"""(kind tag, builder spec, x, y, heading). The prop's base stands on the sidewalk (z 0)
or, inside the road's bands, on the road (z -0.15)."""


def _z_at(y):
    return ZR if layout.STREET["far_sidewalk"].y1 < y < layout.STREET["curb"].y0 else ZS


def build(ctx):
    M = _m(ctx)
    rng = ctx.child_rng("props")
    counts = {}
    flick = 0
    for kind, spec, x, y, heading in PLACES:
        parts = spec.split(":")
        b = parts[0]
        light = None
        if b == "vending":
            mesh, front = vending_machine(ctx, M, parts[1])
            light = parts[1]
        elif b == "recycle":
            mesh = recycle_bin(ctx, M)
        elif b == "wheelie":
            mesh = wheelie_bin(ctx, M, parts[1])
        elif b == "can":
            mesh = can_bin(ctx, M)
        elif b == "capsule":
            mesh = capsule_bank(ctx, M)
        elif b == "bike":
            mesh = bicycle(ctx, M, parts[1], basket=parts[2] == "1", roll=float(parts[3]))
        elif b == "bags":
            mesh = Mesh()
            for k in range(int(parts[1])):
                bag = trash_bag(ctx, M, rng, blue=rng.random() < 0.25)
                ang = 2 * math.pi * k / int(parts[1]) + rng.uniform(-0.4, 0.4)
                rad = 0.0 if k == 0 else rng.uniform(0.3, 0.45)
                mesh.extend(bag, (rad * math.cos(ang), rad * math.sin(ang) * 0.7, 0.0 if k < 4 else 0.35),
                            rng.uniform(0, 360))
        elif b == "crates":
            mesh = crate_stack(ctx, M, rng, int(parts[1]))
        elif b == "scooter":
            mesh = scooter(ctx, M, parts[1])
        elif b == "hydrant":
            mesh = hydrant(ctx, M)
        elif b == "news":
            mesh = news_box(ctx, M)
        elif b == "bollard":
            mesh = bollard(ctx, M)
        elif b == "cart":
            mesh = cart(ctx, M, rng)
        elif b == "pay":
            mesh = pay_station(ctx, M)
        elif b == "ticket":
            mesh = ticket_kiosk(ctx, M)
        elif b == "cabinet":
            mesh = cabinet(ctx, M)
        elif b == "mirror":
            mesh = traffic_mirror(ctx, M)
        elif b == "signpole":
            mesh = sign_pole(ctx, M)
        elif b == "plant":
            mesh = potted_plants(ctx, M, rng, int(parts[1]))
        elif b == "lantern":
            mesh = lantern(ctx, M)
        elif b == "cone":
            mesh = cone(ctx, M, fallen=len(parts) > 1)
        else:
            raise ValueError("unknown prop builder %r" % b)
        n = counts.get(kind, 0)
        counts[kind] = n + 1
        z = _z_at(y) + (float(parts[1]) if b == "lantern" else 0.0)
        o = mesh.emit(ctx, "%s_%d" % (kind, n), location=(x, y, z), heading=heading)
        kit.tag(o, "cpb_prop", kind)
        if light:
            _vending_light(ctx, o, light, x, y, z, heading)
            if light == "pink" and flick == 0:
                mats.flicker_emission(front, 5150, kind="buzz", low=0.3)
                flick += 1
    lm = Mesh()
    for area, n in (((-20.0, 7.5, -3.4, 0.4, ZS), 34), ((8.2, 20.0, -3.4, -0.4, ZS), 18),
                    ((-12.0, 12.0, -4.08, -3.72, ZR), 10), ((-12.0, 12.0, -12.9, -11.6, ZS), 8)):
        lm.extend(litter(ctx, M, rng, area, n))
    kit.tag(lm.emit(ctx, "litter"), "cpb_prop", "litter")
    return counts


def _vending_light(ctx, obj, theme, x, y, z, heading):
    """A soft area light in front of a vending machine, so its glow lies on the wet ground."""
    col = {"cyan": "#cfefff", "pink": "#ffc8e8", "yellow": "#fff0c0"}[theme]
    ld = bpy.data.lights.new(ctx.name(obj.name.split(".", 1)[1] + "_glow"), "AREA")
    ld.energy = 80.0
    ld.size = 0.9
    ld.color = mats.lin(col)
    lo = bpy.data.objects.new(ctx.name(obj.name.split(".", 1)[1] + "_glow"), ld)
    ctx.link(lo)
    fx, fy, _ = kit.rot_z((0.0, -0.55, 0.0), heading)
    lo.location = (x + fx, y + fy, z + 1.0)
    # an area light shines along its -Z: turn it to face away from the machine
    lo.rotation_euler = (math.radians(-60), 0.0, math.radians(heading))
    kit.tag(lo, "cpb_module_light", "lamp")
    return lo
