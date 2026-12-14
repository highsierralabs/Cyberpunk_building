"""Pixel textures for the figures: skin, faces, hair, cloth, and the props' small pictures.
Drawn with `core.pixel.Canvas` from `core.palette` (skin and cloth ranges, the neon set);
small (16 to 64 texels a side) and sampled Closest, so a texel reads as a pixel up close.
"""
from cpb.core import palette, pixel

Canvas = pixel.Canvas


def tone(c, f, add=0.0):
    """An sRGB colour (palette name, hex or tuple) scaled by f, plus add, clamped."""
    rgb = palette.srgb(c) if isinstance(c, str) else tuple(c[:3])
    return tuple(max(0.0, min(1.0, v * f + add)) for v in rgb)


def mix(a, b, t):
    ca = palette.srgb(a) if isinstance(a, str) else tuple(a[:3])
    cb = palette.srgb(b) if isinstance(b, str) else tuple(b[:3])
    return tuple(x + (y - x) * t for x, y in zip(ca, cb))


def skin(c, seed):
    """16 x 16 skin: a slight mottle and a few warmer texels."""
    cv = Canvas(16, 16, c).noise(0.05, seed=seed)
    cv.dither(tone(c, 0.93), 0.12, seed=seed + 1)
    cv.dither(mix(c, "#e07a6a", 0.18), 0.05, seed=seed + 2)
    return cv


def face(c, hair, seed, eyes="#140f14", glasses=None, blush=True, beard=None, mouth=0.72):
    """16 x 16 face seen from the front (u across the head, v up): brows, eyes, the shade
    under the nose, a mouth, cheeks; optional glasses and stubble."""
    cv = Canvas(16, 16, c).noise(0.04, seed=seed)
    dark = tone(c, mouth)
    # forehead shade under the hairline and the eye sockets
    cv.rect(2, 4, 12, 1, tone(c, 0.9))
    cv.rect(3, 7, 3, 2, tone(c, 0.86)).rect(10, 7, 3, 2, tone(c, 0.86))
    # brows
    cv.rect(3, 6, 3, 1, tone(hair, 0.8)).rect(10, 6, 3, 1, tone(hair, 0.8))
    # eyes: one dark texel and a catch-light
    cv.pixel(4, 8, eyes).pixel(11, 8, eyes)
    cv.pixel(5, 8, tone(eyes, 1.0, 0.25)).pixel(10, 8, tone(eyes, 1.0, 0.25))
    # nose shade and nostrils
    cv.rect(7, 9, 2, 2, tone(c, 0.9)).pixel(7, 11, tone(c, 0.75)).pixel(8, 11, tone(c, 0.75))
    # mouth
    cv.rect(6, 12, 4, 1, dark).pixel(5, 12, tone(c, 0.85)).pixel(10, 12, tone(c, 0.85))
    cv.rect(6, 13, 4, 1, tone(c, 1.05))
    if blush:
        cv.pixel(3, 10, mix(c, "#d0605a", 0.25)).pixel(12, 10, mix(c, "#d0605a", 0.25))
    if beard:
        cv.dither(beard, 0.3, seed=seed + 5, region=(3, 12, 10, 4))
        cv.dither(beard, 0.5, seed=seed + 6, region=(5, 14, 6, 2))
        cv.rect(6, 12, 4, 1, dark)
    if glasses:
        g = glasses
        cv.rect(2, 7, 5, 3, g, outline=True).rect(9, 7, 5, 3, g, outline=True).rect(7, 8, 2, 1, g)
        cv.pixel(4, 8, eyes).pixel(11, 8, eyes)
    return cv


def hair(c, seed, streak=0.78, shine=1.25):
    """16 x 16 hair: dark streaks down it and a few lit texels near the top."""
    cv = Canvas(16, 16, c).noise(0.06, seed=seed)
    rng = _rng(seed)
    for _ in range(9):
        x = int(rng.integers(0, 16))
        y0 = int(rng.integers(0, 8))
        cv.rect(x, y0, 1, int(rng.integers(5, 14)), tone(c, streak))
    cv.dither(tone(c, shine, 0.04), 0.18, seed=seed + 3, region=(0, 0, 16, 5))
    return cv


def _rng(seed):
    import numpy as np
    return np.random.default_rng(seed)


def fabric(base, kind, seed, accent=None):
    """32 x 32 cloth, tileable, by kind: tee, knit, flannel, denim, coat, raincoat, cargo,
    hoodie, apron, wool. accent: a second colour some kinds use (plaid lines, piping)."""
    cv = Canvas(32, 32, base)
    dark, light = tone(base, 0.72), tone(base, 1.22, 0.02)
    if kind == "tee":
        cv.noise(0.07, seed=seed).dither(dark, 0.06, seed=seed + 1)
    elif kind == "knit":
        for y in range(0, 32, 2):
            cv.rect(0, y, 32, 1, tone(base, 0.86))
        for x in range(0, 32, 4):
            cv.rect(x, 0, 1, 32, tone(base, 0.92))
        cv.noise(0.05, seed=seed)
    elif kind == "flannel":
        acc = accent or "cloth_black"
        for k in range(0, 32, 16):
            cv.rect(0, k + 2, 32, 4, tone(acc, 1.0))
            cv.rect(k + 2, 0, 4, 32, tone(acc, 1.0))
            cv.rect(0, k + 10, 32, 1, light).rect(k + 10, 0, 1, 32, light)
        for k in range(0, 32, 16):
            cv.rect(k + 2, k + 2, 4, 4, tone(acc, 0.6))
        cv.noise(0.06, seed=seed)
    elif kind == "denim":
        for y in range(32):
            for x in range(32):
                if (x + y) % 4 == 0:
                    cv.pixel(x, y, dark)
        cv.noise(0.08, seed=seed).dither(light, 0.05, seed=seed + 2)
        cv.rect(15, 0, 1, 32, tone(base, 0.6))
    elif kind == "coat":
        cv.noise(0.06, seed=seed).dither(dark, 0.08, seed=seed + 1)
        cv.rect(0, 15, 32, 1, tone(base, 0.62))
        if accent:
            cv.rect(30, 0, 1, 32, accent)
    elif kind == "raincoat":
        cv.noise(0.05, seed=seed)
        cv.dither(light, 0.07, seed=seed + 1)
        for x in range(3, 32, 8):
            cv.rect(x, 0, 1, 32, tone(base, 0.82))
        cv.rect(0, 20, 32, 1, tone(base, 0.7))
    elif kind == "cargo":
        cv.noise(0.08, seed=seed).dither(dark, 0.1, seed=seed + 1)
        cv.rect(6, 10, 12, 10, tone(base, 0.8), outline=True).rect(6, 10, 12, 2, tone(base, 0.75))
    elif kind == "hoodie":
        cv.noise(0.06, seed=seed).dither(light, 0.05, seed=seed + 1)
        if accent:
            cv.rect(0, 30, 32, 1, accent)
    elif kind == "wool":
        cv.dither(light, 0.25).dither(dark, 0.2, seed=seed).noise(0.06, seed=seed + 2)
    else:
        raise ValueError("unknown fabric %r" % kind)
    return cv


def plain_tile(c, seed, amount=0.06, size=16):
    """A small mottled single-colour tile (shoes, soles, props)."""
    return Canvas(size, size, c).noise(amount, seed=seed)


def apron_bib():
    """16 x 16 apron bib: canvas brown, stitched edge, a little cup mark in cream."""
    base = "#5b4636"
    cv = Canvas(16, 16, base).noise(0.07, seed=41)
    cv.rect(0, 0, 16, 16, tone(base, 0.7), outline=True)
    cv.rect(6, 5, 5, 4, "warm_cream").rect(11, 6, 1, 2, "warm_cream").rect(5, 9, 7, 1, "warm_cream")
    cv.pixel(7, 3, "warm_cream").pixel(9, 2, "warm_cream").pixel(8, 4, "warm_cream")
    return cv


def apron_skirt():
    """32 x 32 apron skirt: a stitched pocket with a pen in it, stains, a hem."""
    base = "#5b4636"
    cv = Canvas(32, 32, base).noise(0.07, seed=43)
    cv.rect(0, 29, 32, 3, tone(base, 0.75))
    cv.rect(5, 6, 22, 9, tone(base, 0.85)).rect(5, 6, 22, 9, tone(base, 0.65), outline=True)
    cv.rect(15, 6, 1, 9, tone(base, 0.65))
    cv.rect(9, 2, 1, 5, "steel").rect(9, 1, 1, 1, "cloth_white")
    cv.dither("#2a1c14", 0.35, seed=44, region=(18, 19, 6, 4))
    cv.dither("#2a1c14", 0.3, seed=45, region=(4, 22, 4, 3))
    return cv


def laptop_screen():
    """32 x 20 screen: a dark editor with lines of code in cyan, pink and white."""
    cv = Canvas(32, 20, "#0a1020")
    cv.rect(0, 0, 32, 2, "#1d2a44")
    cv.pixel(1, 0, "neon_red").pixel(3, 0, "neon_yellow").pixel(5, 0, "neon_green")
    rng = _rng(7)
    cols = ["neon_cyan", "neon_pink", "neon_white", "neon_green", "neon_cyan"]
    y = 3
    while y < 19:
        ind = int(rng.integers(0, 4)) * 2
        x = 2 + ind
        for _ in range(int(rng.integers(1, 4))):
            w = int(rng.integers(2, 8))
            cv.rect(x, y, w, 1, cols[int(rng.integers(0, len(cols)))])
            x += w + 1
        y += 2
    cv.rect(0, 0, 32, 20, "#2a3a5a", outline=True)
    return cv


def laptop_lid():
    """32 x 20 lid back: brushed grey with an invented sticker (a pink cat face) and a
    little round sticker."""
    cv = Canvas(32, 20, "#6c7280").noise(0.05, seed=9)
    for y in range(0, 20, 3):
        cv.rect(0, y, 32, 1, tone("#6c7280", 0.94))
    # cat-face sticker
    cv.rect(12, 7, 8, 6, "neon_pink").pixel(12, 6, "neon_pink").pixel(19, 6, "neon_pink")
    cv.pixel(14, 9, "#140f14").pixel(17, 9, "#140f14").rect(15, 11, 2, 1, "#140f14")
    cv.rect(4, 13, 3, 3, "neon_yellow").pixel(5, 14, "cloth_black")
    cv.rect(23, 3, 5, 2, "neon_cyan")
    return cv


def laptop_keys():
    """32 x 20 keyboard deck: key grid and a touchpad."""
    cv = Canvas(32, 20, "#4a4f5a")
    for y in range(2, 12, 2):
        for x in range(2, 30, 2):
            cv.pixel(x, y, "#1c1f26")
    cv.rect(11, 13, 10, 5, "#585e6a").rect(11, 13, 10, 5, "#33373f", outline=True)
    return cv


def phone_screen(hue="neon_cyan"):
    """8 x 16 phone screen: a feed of tiles in the neon set."""
    cv = Canvas(8, 16, "#0a0e1a")
    cv.rect(1, 1, 6, 4, hue).rect(1, 6, 6, 1, "neon_white").rect(1, 8, 4, 1, "neon_white")
    cv.rect(1, 10, 6, 4, "neon_pink").rect(1, 15, 6, 1, "#33405a")
    return cv


def grocery_bag():
    """32 x 32 kraft paper bag with an invented shop mark (a green leaf in a circle) and
    a band of glyph-like text."""
    base = "#a77b4f"
    cv = Canvas(32, 32, base).noise(0.08, seed=21)
    cv.rect(0, 0, 32, 3, tone(base, 0.82))
    for x in range(0, 32, 8):
        cv.rect(x, 0, 1, 32, tone(base, 0.9))
    cv.rect(10, 10, 12, 12, "#2f6a3a").rect(11, 11, 10, 10, base).rect(13, 13, 6, 6, "#2f6a3a")
    cv.rect(15, 12, 2, 8, base)
    cv.text("FRESH", 3, 24, "#2f6a3a")
    return cv


def cup_tile(base="cloth_white", band="#7a4a2a"):
    """16 x 16 cup: white with a band (a takeaway sleeve, or a mug's stripe)."""
    cv = Canvas(16, 16, base).noise(0.03, seed=31)
    cv.rect(0, 6, 16, 4, band).rect(0, 7, 16, 1, tone(band, 1.3))
    return cv


def cat_fur(seed):
    """32 x 32 ginger tabby: orange with darker stripes and a pale belly band."""
    base = mix("warm_amber", "warm_wood", 0.35)
    cv = Canvas(32, 32, base).noise(0.07, seed=seed)
    for y in range(1, 32, 5):
        cv.rect(0, y, 32, 2, tone(base, 0.62))
        cv.dither(tone(base, 0.62), 0.4, seed=seed + y, region=(0, y + 2, 32, 1))
    cv.dither(tone(base, 1.25, 0.05), 0.12, seed=seed + 1)
    return cv


def cat_face(seed):
    """16 x 16 cat face from the front: stripes on the brow, the eyes as slits, a pink
    nose, white muzzle. The eyes' glow is in `cat_eyes`."""
    base = mix("warm_amber", "warm_wood", 0.35)
    cv = Canvas(16, 16, base).noise(0.06, seed=seed)
    cv.rect(6, 1, 1, 4, tone(base, 0.6)).rect(9, 1, 1, 4, tone(base, 0.6)).rect(7, 2, 2, 2, tone(base, 0.65))
    cv.rect(3, 7, 3, 2, "#c8e04a").rect(10, 7, 3, 2, "#c8e04a")
    cv.rect(4, 7, 1, 2, "#0a0a08").rect(11, 7, 1, 2, "#0a0a08")
    cv.rect(5, 10, 6, 5, "#e8dcc8").rect(7, 10, 2, 1, "#d87a8a").pixel(7, 12, tone(base, 0.5)).pixel(8, 12, tone(base, 0.5))
    return cv


def cat_eyes():
    """16 x 16 emission mask of `cat_face`: the eyes glow (they catch the café's light)."""
    cv = Canvas(16, 16, "#000000")
    cv.rect(3, 7, 3, 2, "#9adc3a").rect(10, 7, 3, 2, "#9adc3a")
    cv.rect(4, 7, 1, 2, "#000000").rect(11, 7, 1, 2, "#000000")
    return cv
