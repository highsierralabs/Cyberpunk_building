"""The shop's neon: its invented name NEKO NOIR with a cat's-head mark in the `cafe_name`
slot (pink, cyan and yellow tubes traced from the pixel font; the last letter stutters
over the loop), the raceway that carries it, and two neon signs hung inside the windows:
OPEN in a red frame and a steaming cup."""
from cpb.core import font, geom, materials, scene

from . import places as P
from .kit import Batch, neon_batch
from .textures import CAT_HEAD, mat

NAME = "NEKO NOIR"
FLICKER_LETTER = len(NAME) - 1
"""Index in NAME of the letter that stutters (the R)."""
PITCH = 0.068
TUBE_R = 0.016
FLICKER_SEED = 2087
SIGN_Y = P.SIGN.center[1] - 0.02

CUP = ["#..#..#.....", ".#..#..#....", "#..#..#.....", "............", "#########...",
       "#.......####", "#.......#..#", "#.......####", ".#.....#....", "..#####....."]
"""The window's cup (rows 0-2 its steam), 12 x 10 cells."""


def _cells(text):
    """[(x offset in cells, rows, kind)] for the mark and each letter; and the width."""
    out, x = [("mark", CAT_HEAD, 0)], 9 + 4
    for i, ch in enumerate(text):
        if ch == " ":
            x += 4
            continue
        out.append((i, font.glyph(ch), x))
        x += font.GLYPH_W + 2
    return out, x - 2


def letter_materials(ctx):
    """The four neon materials of the name: NEKO, NOIR, the mark, the stuttering letter."""
    return {
        "pink": materials.neon("neon_pink", 24.0),
        "cyan": materials.neon("neon_cyan", 20.0),
        "mark": materials.neon("neon_yellow", 16.0),
        "flicker": materials.neon_flicker(ctx.name("neon_flicker"), "neon_cyan", FLICKER_SEED, kind="stutter",
                                          strength=20.0, off=0.02),
    }


def build(ctx):
    """Make the name sign and the window neons. Returns the objects."""
    t = lambda k: mat(ctx, k)  # noqa: E731
    out = []
    ms = letter_materials(ctx)
    cells, width = _cells(NAME)
    cx, _, cz = P.SIGN.center
    x0 = cx - width * PITCH / 2 + PITCH / 2
    ztop = cz + 3 * PITCH
    space = NAME.index(" ")
    for idx, rows, off in cells:
        if idx == "mark":
            m, name = ms["mark"], "sign_mark"
        else:
            m = ms["flicker"] if idx == FLICKER_LETTER else (ms["pink"] if idx < space else ms["cyan"])
            name = "sign_letter_%d_%s" % (idx, NAME[idx])
        b = neon_batch(rows, (x0 + off * PITCH, SIGN_Y, ztop), PITCH, TUBE_R, m)
        o = b.obj(ctx, name, density=64)
        scene.tag(o, "cpb_neon")
        scene.tag(o, "cpb_slot", "cafe_name")
        o["cafe_letter"] = "mark" if idx == "mark" else NAME[idx]
        out.append(o)
    # the raceway behind each word, its transformer and conduit
    r = Batch()
    st = t("steel")
    spans, start = [(0, 9)], cells[1][2]
    for word in NAME.split(" "):
        spans.append((start, start + len(word) * (font.GLYPH_W + 2) - 2))
        start += len(word) * (font.GLYPH_W + 2) + 4
    for a, b in spans:
        xa, xb = x0 + (a - 0.5) * PITCH - 0.04, x0 + (b - 0.5) * PITCH + 0.04
        r.span(xa, xb, SIGN_Y + 0.025, SIGN_Y + 0.06, cz - 0.09, cz + 0.05, st)
    r.span(P.SIGN.center[0] + P.SIGN.size[0] / 2 - 0.25, P.SIGN.center[0] + P.SIGN.size[0] / 2 - 0.05,
           SIGN_Y + 0.0, SIGN_Y + 0.06, cz - 0.3, cz - 0.16, st)
    r.tube((P.SIGN.center[0] + P.SIGN.size[0] / 2 - 0.15, SIGN_Y + 0.04, cz - 0.16),
           (P.SIGN.center[0] + P.SIGN.size[0] / 2 - 0.15, SIGN_Y + 0.04, P.BAY.z1 - 0.01), 0.015, t("black"))
    out.append(r.obj(ctx, "sign_raceway"))
    out += _window_neons(ctx, t)
    out += _blade(ctx, t)
    return out


def _blade_canvas():
    from cpb.core.pixel import Canvas
    c = Canvas(24, 40, "#f0e0c0").rect(0, 0, 24, 40, "#1a1410", outline=True)
    c.rect(1, 1, 22, 38, "#8a1a1a", outline=True)
    for r, row in enumerate(CAT_HEAD):
        for k, ch in enumerate(row):
            if ch == "#":
                c.rect(3 + k * 2, 4 + r * 2, 2, 2, "#1a1410")
    c.rect(6, 21, 10, 7, "#8a1a1a").rect(16, 22, 3, 4, "#8a1a1a", outline=True)
    c.pixel(8, 19, "#8a8a8a").pixel(11, 18, "#8a8a8a").pixel(14, 19, "#8a8a8a")
    return c.text("24H", 3, 30, "#1a1410")


def _blade(ctx, t):
    """A lit blade sign on a bracket from the right jamb, over the cat's corner: the mark,
    a cup and 24H on both faces."""
    import bpy
    name = ctx.name("blade")
    m = bpy.data.materials.get(name) or materials.emissive_backdrop(name, _blade_canvas().to_image(name), 1.8)
    x, y0, y1, z0, z1 = -0.42, -0.78, -0.22, 2.12, 3.0 - 0.06
    b = Batch()
    st = t("steel")
    b.span(x - 0.04, x + 0.04, y0 - 0.03, y1 + 0.03, z0 - 0.03, z0, st)
    b.span(x - 0.04, x + 0.04, y0 - 0.03, y1 + 0.03, z1, z1 + 0.03, st)
    b.span(x - 0.04, x + 0.04, y0 - 0.03, y0, z0, z1, st)
    b.span(x - 0.04, x + 0.04, y1, y1 + 0.03, z0, z1, st)
    b.span(x - 0.025, x + 0.025, y0 + 0.01, y1 - 0.01, z0 + 0.01, z1 - 0.01, t("black"))
    b.tube((x, -0.04, z1 + 0.1), (x, y0 - 0.06, z1 + 0.1), 0.014, st)
    b.span(x - 0.05, x + 0.05, -0.05, -0.03, z1 - 0.05, z1 + 0.16, st)
    for yy in (y0 + 0.05, y1 - 0.05):
        b.tube((x, yy, z1 + 0.03), (x, yy, z1 + 0.1), 0.004, t("chrome"), sides=3)
    out = [b.obj(ctx, "blade_sign", density=64)]
    w, h = y1 - y0 - 0.02, z1 - z0 - 0.02
    c = ((y0 + y1) / 2, (z0 + z1) / 2)
    out.append(geom.panel(ctx, "blade_face_l", (w, h), (x - 0.027, c[0], c[1]), (-1.0, 0.0, 0.0), m))
    out.append(geom.panel(ctx, "blade_face_r", (w, h), (x + 0.027, c[0], c[1]), (1.0, 0.0, 0.0), m))
    return out


def _window_neons(ctx, t):
    out = []
    xs = P.MULLION_X
    # OPEN in red inside the left pane, near its left edge, in a red frame, hung on chains
    # (T09, P-26: in the pane left of the door it covered the menu board from the street)
    p = 0.032
    w = 4 * font.GLYPH_W + 3 * 2
    cx, cz, y = xs[0] + 0.05 + (w + 3) * p / 2, 1.95, 0.14
    ox = cx - (w - 1) * p / 2
    red = materials.neon("neon_red", 18.0)
    b = Batch()
    x = 0
    for ch in "OPEN":
        neon_batch(font.glyph(ch), (ox + x * p, y, cz + 3 * p), p, 0.009, red, batch=b)
        x += font.GLYPH_W + 2
    fx0, fx1, fz0, fz1 = ox - 2 * p, ox + (w + 1) * p, cz - 5 * p, cz + 5 * p
    b.path([(fx0, y, fz0), (fx1, y, fz0), (fx1, y, fz1), (fx0, y, fz1), (fx0, y, fz0)], 0.009, red)
    o = b.obj(ctx, "neon_open", density=64)
    scene.tag(o, "cpb_neon")
    out.append(o)
    # the steaming cup inside the middle pane
    cyan, white = materials.neon("neon_cyan", 14.0), materials.neon("neon_white", 10.0)
    p = 0.034
    ccx, ccz = (xs[1] + xs[2]) / 2, 1.95
    ox, oz = ccx - 5.5 * p, ccz + 4.5 * p
    c = Batch()
    neon_batch(CUP[:3], (ox + 1 * p, y, oz), p, 0.009, white, batch=c)
    neon_batch(CUP[4:], (ox, y, oz - 4 * p), p, 0.01, cyan, batch=c)
    o = c.obj(ctx, "neon_cup", density=64)
    scene.tag(o, "cpb_neon")
    out.append(o)
    # chains from the transom bar to each sign's top corners
    ch = Batch()
    for (a, top) in ((fx0, fz1), (fx1, fz1), (ox, oz + 0.02), (ox + 11 * p, oz + 0.02)):
        ch.tube((a, y, top), (a, y, 2.4), 0.003, t("chrome"), sides=3)
    out.append(ch.obj(ctx, "neon_chains", density=64))
    return out
