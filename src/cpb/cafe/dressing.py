"""The small things that tell the shop's stories: an old TV on a wall bracket flickering a
cartoon, a neon of invented glyphs on the back wall, the kitchen's EXIT sign and an
extinguisher, sacks of beans by the kitchen door, raincoats on hooks by the entrance, a
yellow wet-floor sign on a rainy night, the cat's bowl beside its empty bed (the cat is
outside by the door), napkins and sugar on the window bar."""
import math

from cpb.core import anim, font, geom, materials, scene
from cpb.core.pixel import Canvas

from . import places as P
from .furniture import MACHINE_X, _leaf
from .kit import Batch, neon_batch
from .textures import mat

I = P.INNER
KANA_SEED = 7
TV_AT = (I.x0 + 0.42, 1.75, 2.75)
TV_HEADING = 55.0
"""The TV faces into the room and toward the window (layout heading, degrees)."""


def _own(ctx, key, draw, kind="surface", strength=1.0):
    import bpy
    name = ctx.name(key)
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    img = draw().to_image(name)
    if kind == "emit":
        return materials.emissive_backdrop(name, img, strength)
    return materials.pixel_surface(name, img, roughness=0.6)


def _tv_screen():
    c = Canvas(32, 24, "#2a6bff")
    c.gradient("#3a8aff", "#ff7ab0", region=(0, 0, 32, 16)).rect(0, 16, 32, 8, "#1a2a1a")
    c.rect(10, 9, 10, 8, "#f0f0f0").rect(11, 6, 3, 3, "#f0f0f0").rect(16, 6, 3, 3, "#f0f0f0")
    c.pixel(13, 11, "#141414").pixel(17, 11, "#141414").rect(14, 13, 2, 1, "#ff5a8a")
    for y in range(0, 24, 2):
        c.rect(0, y, 32, 1, (0.0, 0.0, 0.0, 0.25))
    return c


def _exit():
    return Canvas(24, 9, "#0a3a1a").text("EXIT", 1, 1, "#39ff7a")


def _burlap():
    c = Canvas(32, 32, "#8a6a42").noise(0.15, seed=61)
    for y in range(0, 32, 2):
        c.dither("#6a5032", 0.3, region=(0, y, 32, 1))
    return c.text("BEAN", 4, 12, "#2a1a10")


def _wet_floor():
    c = Canvas(20, 28, "#f0c020").rect(0, 0, 20, 28, "#141414", outline=True)
    c.rect(8, 3, 3, 3, "#141414").line(9, 6, 8, 11, "#141414").line(8, 11, 5, 15, "#141414")
    c.line(8, 11, 12, 14, "#141414").line(9, 8, 13, 7, "#141414").rect(3, 16, 14, 1, "#141414")
    return c.text("WET", 2, 19, "#141414")


def build(ctx):
    """Make the stories. Returns the objects."""
    t = lambda k: mat(ctx, k)  # noqa: E731
    out = []
    # the TV on its bracket, its screen surging like an old set
    x, y, z = TV_AT
    rz = math.radians(TV_HEADING)
    tv = Batch()
    tv.box((0.52, 0.42, 0.4), (x, y, z), t("screen_back"), rz=rz)
    tv.box((0.3, 0.2, 0.3), (x - 0.15 * math.sin(rz), y + 0.15 * math.cos(rz), z - 0.02), t("screen_back"), rz=rz)
    tv.tube((I.x0, y + 0.1, z - 0.3), (x, y + 0.05, z - 0.21), 0.02, t("steel"))
    tv.span(I.x0, I.x0 + 0.03, y - 0.05, y + 0.25, z - 0.4, z - 0.15, t("steel"))
    tv.span(x - 0.18, x + 0.18, y - 0.2, y + 0.2, z - 0.23, z - 0.2, t("steel"))
    for s in (-1, 1):
        tv.tube((x, y + 0.05, z + 0.2), (x + s * 0.18, y + 0.1, z + 0.48), 0.005, t("chrome"), sides=3)
    out.append(tv.obj(ctx, "tv", density=64))
    scr_m = _own(ctx, "tv_screen", _tv_screen, "emit", 1.6)
    if anim.curve_for(materials.emission_socket(scr_m), "default_value") is None:
        anim.flicker(materials.emission_socket(scr_m), "default_value", 31, kind="surge", on=1.6)
    f = (math.sin(rz), -math.cos(rz), 0.0)
    out.append(geom.panel(ctx, "tv_screen", (0.4, 0.3), (x + f[0] * 0.211, y + f[1] * 0.211, z + 0.02), f, scr_m))
    # a neon of invented glyphs on the plaster above the right shelves
    p = 0.036
    glyphs = font.kana(4, KANA_SEED)
    mag = materials.neon("neon_magenta", 16.0)
    nb = Batch()
    ox = -2.25 - (4 * 7 - 2) * p / 2
    for k, ch in enumerate(glyphs):
        neon_batch(font.glyph(ch), (ox + k * 7 * p, I.y1 - 0.06, 3.2), p, 0.009, mag, batch=nb)
    no = nb.obj(ctx, "neon_glyphs", density=64)
    scene.tag(no, "cpb_neon")
    out.append(no)
    # the EXIT sign over the kitchen door, the extinguisher, sacks of beans
    out.append(geom.panel(ctx, "exit_sign", (0.36, 0.135), (-0.95, I.y1 - 0.09, 2.36), (0.0, -1.0, 0.0),
                          _own(ctx, "exit", _exit, "emit", 2.0)))
    b = Batch()
    b.span(-1.15, -0.75, I.y1 - 0.085, I.y1, 2.27, 2.45, t("screen_back"))
    b.prism(0.07, 0.42, (I.x1 - 0.1, 8.1, 0.45), t("syrup_b"), sides=8)
    b.prism(0.025, 0.08, (I.x1 - 0.1, 8.1, 0.87), t("black"), sides=4)
    b.span(I.x1 - 0.03, I.x1, 8.04, 8.16, 0.6, 0.8, t("steel"))
    sk = _own(ctx, "burlap", _burlap)
    b.box((0.55, 0.36, 0.26), (-0.95, 7.55, 0.13), sk, rz=0.12)
    b.box((0.55, 0.36, 0.26), (-0.98, 7.5, 0.39), sk, rz=-0.2)
    b.box((0.5, 0.34, 0.24), (-1.3, 7.95, 0.12), sk, rz=1.4)
    out.append(b.obj(ctx, "kitchen_corner", density=64))
    # raincoats on hooks by the door, a wet-floor sign, the cat's bowl, the bar's napkins
    c = Batch()
    c.span(I.x1 - 0.03, I.x1, 2.0, 2.9, 1.78, 1.84, t("wood_dark"))
    for k, (yy, col) in enumerate(((2.2, "mug_c"), (2.6, "mug_a"))):
        c.span(I.x1 - 0.1, I.x1 - 0.02, yy - 0.01, yy + 0.01, 1.76, 1.8, t("brass"))
        c.prism(0.16, 0.78, (I.x1 - 0.14, yy, 0.98), t(col), sides=5, r_top=0.09)
        c.prism(0.08, 0.1, (I.x1 - 0.14, yy, 1.66), t(col), sides=5, r_top=0.05)
    wf = _own(ctx, "wet_floor", _wet_floor)
    for s in (-1, 1):
        c.poly([(-1.95, 1.0 + s * 0.02, 0.0), (-1.65, 1.0 + s * 0.02, 0.0), (-1.68, 1.0 + s * 0.13, 0.62),
                (-1.92, 1.0 + s * 0.13, 0.62)], [(0, 1, 2, 3)], wf)
    c.prism(0.075, 0.04, (-0.62, 1.95, 0.0), t("steel"), sides=8, r_top=0.085)
    c.prism(0.065, 0.005, (-0.62, 1.95, 0.035), t("beans"), sides=8)
    for x in (-6.45, -3.9):
        c.span(x - 0.06, x + 0.06, 0.55, 0.62, P.BAR.z1, P.BAR.z1 + 0.11, t("chrome"))
        c.span(x - 0.05, x + 0.05, 0.56, 0.61, P.BAR.z1 + 0.11, P.BAR.z1 + 0.14, t("paper"))
        c.prism(0.03, 0.08, (x + 0.12, 0.58, P.BAR.z1), t("jar"), sides=6)
    out.append(c.obj(ctx, "entrance_things", density=64))
    out += _up_high(ctx, t)
    out += _stickers(ctx)
    out += _steam(ctx)
    return out


def _gallery():
    c = Canvas(48, 16, (0.0, 0.0, 0.0, 0.0))
    for k, (bg, fg) in enumerate((("#e0b030", "#141414"), ("#1f2a4a", "#ff2ec4"), ("#2f4a3a", "#e8d8b0"))):
        x = k * 16 + 1
        c.rect(x, 1, 14, 14, "#4a2c1a").rect(x + 1, 2, 12, 12, bg)
        if k == 0:
            c.rect(x + 4, 7, 6, 5, fg).pixel(x + 4, 6, fg).pixel(x + 9, 6, fg)
        elif k == 1:
            for j in range(5):
                c.rect(x + 2 + j * 2, 13 - (3 + (j * 7) % 6), 2, 3 + (j * 7) % 6, fg)
        else:
            c.rect(x + 6, 5, 1, 8, fg).rect(x + 4, 6, 2, 2, "#5a9a4a").rect(x + 7, 8, 2, 2, "#5a9a4a")
    return c


def _sticker():
    c = Canvas(16, 24, (0.0, 0.0, 0.0, 0.0))
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
            if d < 8:
                c.pixel(x, y, "#e8e8e0" if d < 6.5 else "#d02030")
    c.rect(5, 6, 6, 3, "#141414").rect(3, 5, 3, 1, "#141414").rect(10, 5, 3, 1, "#141414")
    c.line(3, 3, 12, 12, "#d02030").line(4, 3, 13, 12, "#d02030")
    c.rect(0, 17, 16, 7, "#2a6bff").text("W", 0, 17, "#e8f4ff").text("I", 5, 17, "#e8f4ff")
    return c


def _up_high(ctx, t):
    """A high shelf on the left wall (trailing plants, jars, a radio, books) and three small
    framed pictures over the bookshelf on the right wall."""
    rng = ctx.child_rng("up_high")
    b = Batch()
    x0, z = I.x0, 2.7
    b.span(x0, x0 + 0.26, 2.5, 5.3, z, z + 0.04, t("wood_dark"))
    for y in (2.7, 4.0, 5.1):
        b.span(x0, x0 + 0.02, y - 0.02, y + 0.02, z - 0.2, z, t("steel"))
        b.tube((x0 + 0.02, y, z - 0.18), (x0 + 0.22, y, z - 0.01), 0.008, t("steel"))
    y = 2.6
    while y < 5.15:
        pick = rng.random()
        if pick < 0.35:
            b.prism(0.08, 0.12, (x0 + 0.13, y + 0.08, z + 0.04), t("terracotta"), sides=6, r_top=0.09)
            for k in range(6):
                a = k * 1.05
                _leaf(b, (x0 + 0.13 + 0.06 * math.cos(a), y + 0.08 + 0.06 * math.sin(a), z + 0.14),
                      (0.1 * math.cos(a), 0.1 * math.sin(a), -0.25 - 0.25 * rng.random()), 0.035, t("leaf"))
            y += 0.22
        elif pick < 0.6:
            b.prism(0.055, 0.2, (x0 + 0.13, y + 0.06, z + 0.04), t("jar"), sides=6)
            y += 0.15
        elif pick < 0.8:
            b.span(x0 + 0.03, x0 + 0.24, y, y + 0.22, z + 0.04, z + 0.27, t("books"))
            y += 0.26
        else:
            b.span(x0 + 0.04, x0 + 0.22, y, y + 0.34, z + 0.04, z + 0.22, t("wood"))
            b.span(x0 + 0.221, x0 + 0.225, y + 0.03, y + 0.2, z + 0.07, z + 0.19, t("cream"))
            b.tube((x0 + 0.13, y + 0.3, z + 0.22), (x0 + 0.13, y + 0.32, z + 0.45), 0.004, t("chrome"), sides=3)
            y += 0.4
    out = [b.obj(ctx, "high_shelf", density=64)]
    out.append(geom.panel(ctx, "gallery", (1.2, 0.4), (I.x1 - 0.006, 5.4, 2.55), (-1.0, 0.0, 0.0),
                          _own_alpha(ctx, "gallery", _gallery)))
    return out


def _own_alpha(ctx, key, draw):
    import bpy
    name = ctx.name(key)
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    return materials.pixel_surface(name, draw().to_image(name), roughness=0.5, alpha=True)


def _stickers(ctx):
    """Stickers on the narrow pane right of the door: no drones, and the wifi."""
    y = P.GLASS_Y - 0.006 - 0.003
    x = (P.MULLION_X[4] + P.MULLION_X[5]) / 2
    return [geom.panel(ctx, "stickers", (0.2, 0.3), (x, y, 1.25), (0.0, -1.0, 0.0),
                       _own_alpha(ctx, "stickers", _sticker))]


STEAM_PERIOD = 96
"""Frames a puff of steam takes to rise and vanish (three puffs a loop each)."""


def _steam_canvas():
    """A wisp: a wavering column of white texels, thinning upward, with gaps."""
    c = Canvas(16, 24, (0.0, 0.0, 0.0, 0.0))
    for y in range(24):
        w = 4 + int(2.5 * math.sin(y * 0.45) + 2)
        cx = 8 + int(2 * math.sin(y * 0.3))
        x0 = max(0, cx - w // 2)
        c.a[y, x0:x0 + w, :3] = 0.95
        c.a[y, x0:x0 + w, 3] = 0.75 - 0.02 * (23 - y)
    c.dither((0.0, 0.0, 0.0, 0.0), 0.15, seed=71)
    return c


def _steam(ctx):
    """Three puffs of steam rising from the cups on the espresso machine, each swelling and
    vanishing over STEAM_PERIOD frames (scale 0 when it starts again, so no jump): per-frame
    keyed location and scale through `core.anim.write_pattern`, periodic over the loop."""
    import bpy
    name = ctx.name("steam")
    m = bpy.data.materials.get(name)
    if m is None:
        m = materials.pixel_surface(name, _steam_canvas().to_image(name), roughness=0.9, alpha=True)
    out = []
    z0, z1 = P.COUNTER.z1 + 0.5, P.COUNTER.z1 + 0.95
    mx = MACHINE_X
    for k, (x, off) in enumerate(((mx - 0.18, 0), (mx + 0.08, 32), (mx + 0.3, 64))):
        o = geom.panel(ctx, "steam_%d" % k, (0.16, 0.24), (x, P.COUNTER.y0 + 0.12, z0), (0.0, -1.0, 0.0), m)
        u = [((i - off) % STEAM_PERIOD) / STEAM_PERIOD for i in range(anim.LOOP_FRAMES)]
        anim.write_pattern(o, "location", [round(z0 + (z1 - z0) * v, 5) for v in u], index=2)
        sc = [round(math.sin(math.pi * v), 5) for v in u]
        for ax in range(3):
            anim.write_pattern(o, "scale", sc, index=ax)
        out.append(o)
    return out
