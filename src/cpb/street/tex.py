"""street.tex: the street's pixel textures, drawn with `core.pixel` canvases.

Ground textures are world-scaled at 32 texels a metre (core.pixel.TEXEL_DENSITY): on a top
face, canvas column c is x = c / 32 and canvas row r is y = -r / 32 (both modulo the
texture's size). Props use their own densities. Every function returns a Canvas (or a
pair: colour and emission) and never touches Blender; `street.mats` makes the images.
"""
import numpy as np

from cpb.core import font, pixel

C = pixel.color

GRAFFITI_WORDS = ("NEKO", "R3X", "VOID", "OHM", "ZER0", "K9", "DRIFT", "GLITCH", "RAT", "HEX", "MOTH")
SPRAY = ("#a8487e", "#3a8e96", "#a89640", "#a8a8b0", "#6a4aa8", "#a85a3a", "#4a9a5a")


# ----------------------------------------------------------------------------- helpers


def blocky_noise(h, w, cell, rng):
    """A (h, w) field in 0..1 of random values held over cell x cell texel blocks."""
    gh, gw = -(-h // cell), -(-w // cell)
    g = rng.random((gh, gw)).astype(np.float32)
    return np.kron(g, np.ones((cell, cell), np.float32))[:h, :w]


def blotch(c, rng, amount=0.25, cell=4, region=None):
    """Darken/lighten in blocky patches: brightness x (1 - amount .. 1 + amount/3)."""
    x, y, w, h = region or (0, 0, c.w, c.h)
    x0, y0, x1, y1 = c._clip(x, y, w, h)
    if x1 <= x0 or y1 <= y0:
        return c
    n = blocky_noise(y1 - y0, x1 - x0, cell, rng)
    f = 1.0 - amount + n * (amount * 4 / 3)
    c.a[y0:y1, x0:x1, :3] = np.clip(c.a[y0:y1, x0:x1, :3] * f[..., None], 0, 1)
    return c


def darken(c, x, y, w, h, k):
    """Multiply a rectangle's colour by k."""
    x0, y0, x1, y1 = c._clip(x, y, w, h)
    if x1 > x0 and y1 > y0:
        c.a[y0:y1, x0:x1, :3] *= k
    return c


def streak(c, rng, x, y, length, col="#000000", alpha=0.35, width=1):
    """A water/rust streak running down from (x, y), fading."""
    for i in range(length):
        a = alpha * (1 - i / max(1, length))
        if rng.random() < 0.85:
            c.rect(x + (1 if rng.random() < 0.1 else 0), y + i, width, 1, C(col, a))
    return c


def crack(c, rng, x, y, steps, col="#15161b"):
    """A random-walk crack from (x, y)."""
    dx, dy = rng.choice([-1, 1]), rng.choice([-1, 1])
    for _ in range(steps):
        c.pixel(x, y, col)
        if rng.random() < 0.5:
            x += dx
        else:
            y += dy
        if rng.random() < 0.15:
            dx = -dx if rng.random() < 0.5 else dx
            dy = -dy if rng.random() < 0.5 else dy
    return c


def spray_text(c, rng, s, x, y, scale=1, col=None, fade=0.8):
    """Graffiti: a tag with a dark outline and a drip or two, faded into the surface."""
    col = col or SPRAY[int(rng.integers(len(SPRAY)))]
    tw, th = pixel.text_size(s, scale=scale)
    t = pixel.Canvas(tw + 4, th + 12, (0.0, 0.0, 0.0, 0.0))
    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1)):
        t.text(s, 2 + ox, 2 + oy, "#0a0a0e", scale=scale)
    t.text(s, 2, 2, col, scale=scale)
    for _ in range(int(rng.integers(1, 4))):
        dx = 2 + int(rng.integers(0, max(1, tw)))
        for i in range(int(rng.integers(2, 7))):
            t.pixel(dx, 2 + th + i, col)
    t.a[..., 3] *= fade
    t.a[..., 3] *= (0.75 + 0.25 * rng.random(t.a.shape[:2])).astype(np.float32)
    c.stamp(t, x - 2, y - 2)
    return c


def scribble(c, rng, x, y, w, h, col=None, strokes=4):
    """A quick scrawl of joined strokes in one colour."""
    col = col or SPRAY[int(rng.integers(len(SPRAY)))]
    px, py = x + int(rng.integers(0, w)), y + int(rng.integers(0, h))
    for _ in range(strokes):
        nx, ny = x + int(rng.integers(0, w)), y + int(rng.integers(0, h))
        c.line(px, py, nx, ny, col)
        px, py = nx, ny
    return c


def kana(rng, n):
    return "".join(font.KANA_CHARS[int(rng.integers(len(font.KANA_CHARS)))] for _ in range(n))


# ----------------------------------------------------------------------------- ground


def sidewalk(seed=1):
    """256 x 128 (8 m x 4 m): 0.5 m concrete pavers with dark joints, cracks, stains, gum,
    a few replaced tiles, a yellow tactile strip at y -2.95 .. -2.65, a dirt line at the curb."""
    rng = np.random.default_rng(seed)
    c = pixel.Canvas(256, 128, "#4b4f59")
    for ty in range(0, 128, 16):
        for tx in range(0, 256, 16):
            k = 0.85 + 0.25 * rng.random()
            col = tuple(v * k for v in C("#4b4f59")[:3])
            if rng.random() < 0.07:
                col = C("#5a5a52")[:3]
            c.rect(tx, ty, 16, 16, col)
    c.noise(0.12, seed=seed)
    blotch(c, rng, 0.3, cell=4)
    for t in range(0, 256, 16):
        c.rect(t, 0, 1, 128, "#24262d")
    for t in range(0, 128, 16):
        c.rect(0, t, 256, 1, "#24262d")
    for _ in range(14):
        crack(c, rng, int(rng.integers(256)), int(rng.integers(128)), int(rng.integers(8, 24)))
    for _ in range(10):  # stains
        x, y = int(rng.integers(256)), int(rng.integers(128))
        w, h = int(rng.integers(4, 14)), int(rng.integers(3, 9))
        c.dither("#1f2027", 0.55, seed=int(rng.integers(1000000)), region=(x, y, w, h))
    for _ in range(60):  # gum
        c.pixel(int(rng.integers(256)), int(rng.integers(128)), "#7a7c84")
    # tactile strip (rows 85..94 -> y -2.94 .. -2.66)
    c.rect(0, 85, 256, 10, "#7d6d2a")
    for x in range(1, 256, 3):
        for y in range(86, 94, 3):
            c.pixel(x, y, "#a48f3a")
    blotch(c, rng, 0.3, cell=3, region=(0, 85, 256, 10))
    c.rect(0, 85, 256, 1, "#24262d").rect(0, 94, 256, 1, "#24262d")
    # dirt line at the curb (rows 108..111 -> y -3.38 .. -3.5)
    c.dither("#1b1c22", 0.5, region=(0, 106, 256, 6))
    return c


def curb():
    """64 x 32: granite curb blocks 1 m long, speckled, chipped, worn paint flecks."""
    rng = np.random.default_rng(7)
    c = pixel.Canvas(64, 32, "#62636a").noise(0.2, seed=7, mono=False)
    c.dither("#3a3b42", 0.2, seed=8)
    c.dither("#8a8b90", 0.08, seed=9)
    for x in (0, 32):
        c.rect(x, 0, 1, 32, "#24252b")
    for _ in range(5):
        crack(c, rng, int(rng.integers(64)), int(rng.integers(32)), 6)
    c.dither("#8a7a2a", 0.25, seed=10, region=(40, 0, 18, 32))
    blotch(c, rng, 0.25, cell=4)
    return c


def gutter():
    """64 x 16: the concrete gutter channel, dark and stained, with a seam."""
    rng = np.random.default_rng(12)
    c = pixel.Canvas(64, 16, "#35373e").noise(0.2, seed=12)
    blotch(c, rng, 0.35, cell=4)
    c.rect(0, 0, 64, 1, "#1c1d22")
    for x in range(0, 64, 16):
        c.rect(x, 0, 1, 16, "#1f2026")
    c.dither("#4a3a2a", 0.15, seed=13)
    return c


def road(seed=3):
    """256 x 256 (8 m x 8 m) asphalt: aggregate, tar-sealed cracks, a patch, the faded
    centre dashes (y -7.73 .. -7.87, 2 m on 2 m off) and edge lines (y -4.3, -11.2)."""
    rng = np.random.default_rng(seed)
    c = pixel.Canvas(256, 256, "#24262d").noise(0.22, seed=seed)
    blotch(c, rng, 0.3, cell=8)
    c.dither("#3c3e46", 0.08, seed=seed + 1)
    c.dither("#141519", 0.10, seed=seed + 2)
    # patches
    for _ in range(3):
        x, y = int(rng.integers(0, 220)), int(rng.integers(0, 220))
        w, h = int(rng.integers(20, 50)), int(rng.integers(14, 36))
        c.rect(x, y, w, h, "#1b1c22")
        c.noise(0.18, seed=int(rng.integers(1000000)), region=(x, y, w, h))
        c.rect(x, y, w, h, "#121317", outline=True)
    # tar seams
    for _ in range(9):
        crack(c, rng, int(rng.integers(256)), int(rng.integers(256)), int(rng.integers(20, 60)), "#0e0f12")

    def paint(rows, cols):
        for r in rows:
            for col in cols:
                c.pixel(col, r % 256, "#9a9ca2")
        lo, hi = min(rows), max(rows)
        c.dither("#2a2c33", 0.15, seed=int(rng.integers(1000000)), region=(min(cols), lo % 256, len(cols), hi - lo + 1))

    for x0 in (0, 128):
        paint(range(247, 252), range(x0 + 4, x0 + 64))
    paint(range(138, 141), range(0, 256))
    paint(range(102, 105), range(0, 256))
    return c


PUDDLE = {"x0": -12.8, "y0": -14.5, "w": 25.6, "h": 16.0, "px": (256, 160)}
"""The puddle mask's world mapping: column c is x = x0 + c / 10, row r is y = y0 + h - r / 10
(10 texels a metre), repeating beyond. The ground materials read it by world position."""

PUDDLES = (
    # (x, y, rx, ry) metres: where the neon should lie mirrored
    (-4.2, -5.6, 1.6, 0.7), (-1.2, -6.6, 1.1, 0.5), (1.6, -5.2, 1.3, 0.55), (3.6, -6.9, 0.9, 0.4),
    (-2.6, -8.4, 1.0, 0.4), (5.8, -5.0, 1.2, 0.45), (-7.4, -7.6, 1.3, 0.5), (8.4, -7.8, 1.0, 0.4),
    (0.2, -9.9, 1.4, 0.45), (-9.6, -9.8, 1.2, 0.5), (10.2, -10.2, 1.0, 0.4), (-10.5, -5.0, 0.8, 0.35),
    # sidewalk dips
    (-1.6, -3.0, 0.6, 0.3), (3.4, -3.1, 0.8, 0.25), (-10.8, -1.9, 0.9, 0.4), (10.6, -2.2, 0.8, 0.35),
    (-6.6, -2.9, 0.45, 0.2), (6.8, -3.2, 0.5, 0.2), (-12.0, -12.3, 0.8, 0.3), (9.0, -12.0, 0.6, 0.3),
)


def puddle_mask(seed=5):
    """256 x 160 Non-Color mask (white wet): a damp base everywhere, the gutter running
    wet, and pixel-edged puddles (PUDDLES), world-mapped by PUDDLE."""
    rng = np.random.default_rng(seed)
    W, H = PUDDLE["px"]
    base = 0.30 + 0.16 * blocky_noise(H, W, 3, rng) + 0.06 * rng.random((H, W)).astype(np.float32)
    ys = PUDDLE["y0"] + PUDDLE["h"] - (np.arange(H) + 0.5) / 10.0
    xs = PUDDLE["x0"] + (np.arange(W) + 0.5) / 10.0
    X, Y = np.meshgrid(xs, ys)
    # the gutter (y -4.1 .. -3.7) runs wet; the road's edge beside it is wetter
    base = np.where((Y > -4.15) & (Y < -3.65), 0.92, base)
    base = np.where((Y > -4.8) & (Y <= -4.15), np.maximum(base, 0.55), base)
    jitter = blocky_noise(H, W, 2, rng) * 0.35
    for (px, py, rx, ry) in PUDDLES:
        for ox in (-PUDDLE["w"], 0.0, PUDDLE["w"]):
            d = ((X - px - ox) / rx) ** 2 + ((Y - py) / ry) ** 2
            base = np.where(d + jitter < 1.0, 1.0, base)
            base = np.where((d + jitter >= 1.0) & (d + jitter < 1.35), np.maximum(base, 0.72), base)
    c = pixel.Canvas(W, H)
    c.a[..., 0] = c.a[..., 1] = c.a[..., 2] = np.clip(base, 0, 1)
    c.a[..., 3] = 1.0
    return c


def manhole():
    """32 x 32 cast-iron cover seen from above (fit to the disc): rim, rings, cross grid,
    and an invented utility mark."""
    c = pixel.Canvas(32, 32, "#2a2b30")
    yy, xx = np.mgrid[0:32, 0:32]
    r = np.hypot(xx - 15.5, yy - 15.5)
    c.a[(r > 14) & (r < 16), :3] = C("#3c3d44")[:3]
    c.a[(r > 9.5) & (r < 10.5), :3] = C("#3c3d44")[:3]
    grid = ((xx + yy) % 4 == 0) | ((xx - yy) % 4 == 0)
    c.a[(r < 9.5) & grid, :3] = C("#383940")[:3]
    c.text("W", 13, 12, "#45464e")
    c.dither("#4a3424", 0.12, seed=21)
    c.noise(0.15, seed=21)
    return c


def grate(glow=True):
    """32 x 32 vent grate: slots between bars; the emission picture lights the slots dim
    orange from below (steam vents run warm). Returns (colour, emission)."""
    c = pixel.Canvas(32, 32, "#3a3c44")
    e = pixel.Canvas(32, 32, "#000000")
    for y in range(3, 29, 4):
        c.rect(3, y, 26, 2, "#07080a")
        if glow:
            e.rect(3, y, 26, 2, "#ff7a2a")
            e.dither("#000000", 0.45, seed=y, region=(3, y, 26, 2))
    c.rect(0, 0, 32, 32, "#24252b", outline=True)
    c.rect(1, 1, 30, 30, "#4a4c54", outline=True)
    c.dither("#5a3a22", 0.18, seed=22)
    c.noise(0.15, seed=22)
    return c, e


# ----------------------------------------------------------------------------- walls


def _window(c, e, x, y, w, h, state, rng, frame="#2a2e36"):
    """A window into canvas c (and emission e): dark, warm, tv, blinds or boarded."""
    c.rect(x - 1, y - 1, w + 2, h + 2, frame)
    if state in ("warm", "tv", "blinds"):
        top, bot = {"warm": ("#ffcf8a", "#b06a30"), "tv": ("#7ab4ff", "#24407a"),
                    "blinds": ("#ffe2b0", "#c88a4a")}[state]
        c.gradient(top, bot, region=(x, y, w, h))
        e.gradient(top, bot, region=(x, y, w, h))
        if state == "blinds":
            for yy in range(y, y + h, 2):
                c.rect(x, yy, w, 1, "#3a2a1e")
                e.rect(x, yy, w, 1, "#000000")
        else:
            # silhouettes: a curtain edge, a shelf, a plant or a lamp
            cw = int(rng.integers(2, max(3, w // 3)))
            side = x if rng.random() < 0.5 else x + w - cw
            c.rect(side, y, cw, h, "#3a1e1a")
            e.rect(side, y, cw, h, "#1a0a06")
            if rng.random() < 0.6:
                px = x + int(rng.integers(cw, max(cw + 1, w - 6)))
                c.rect(px, y + h - 8, 5, 8, "#1a120e").rect(px - 1, y + h - 12, 7, 5, "#1c2a14")
                e.rect(px, y + h - 8, 5, 8, "#000000").rect(px - 1, y + h - 12, 7, 5, "#000000")
            if state == "tv":
                c.rect(x + 2, y + h - 4, w - 4, 4, "#0e1424")
                e.rect(x + 2, y + h - 4, w - 4, 4, "#000000")
    elif state == "boarded":
        c.rect(x, y, w, h, "#2e261e")
        for yy in range(y, y + h, 4):
            c.rect(x, yy, w, 1, "#16120e")
        c.noise(0.15, seed=int(rng.integers(1000000)), region=(x, y, w, h))
    else:
        c.gradient("#141a2a", "#080a12", region=(x, y, w, h))
        for i in range(min(w, h) // 2):  # a faint diagonal sheen
            c.pixel(x + 2 + i, y + h - 3 - i, "#1e2638")
    c.rect(x - 1, y + h + 1, w + 2, 1, "#6a6c72")  # sill
    streak(c, rng, x + int(rng.integers(0, w)), y + h + 2, int(rng.integers(4, 12)), "#0a0a0c", 0.4)
    return c, e


def masonry(style, w, h, rng):
    """A wall field: 'brick' (dark brick), 'tile' (small grey-green tiles), 'panel'
    (precast concrete panels), 'stucco'."""
    if style == "brick":
        c = pixel.Canvas(w, h, "#1b1a1f")
        for row, y in enumerate(range(0, h, 4)):
            off = 4 if row % 2 else 0
            for x in range(-off, w, 8):
                k = 0.75 + 0.4 * rng.random()
                col = tuple(v * k for v in C("#4a2a28")[:3])
                c.rect(x, y, 7, 3, col)
        c.noise(0.12, seed=int(rng.integers(1000000)))
    elif style == "tile":
        c = pixel.Canvas(w, h, "#2a3030")
        for y in range(0, h, 4):
            for x in range(0, w, 4):
                k = 0.85 + 0.25 * rng.random()
                c.rect(x, y, 3, 3, tuple(v * k for v in C("#4a5856")[:3]))
    elif style == "panel":
        c = pixel.Canvas(w, h, "#33363f").noise(0.1, seed=int(rng.integers(1000000)))
        for x in range(0, w, 32):
            c.rect(x, 0, 1, h, "#1e2026")
        for y in range(0, h, 32):
            c.rect(0, y, w, 1, "#1e2026")
    else:
        c = pixel.Canvas(w, h, "#3d3a40").noise(0.14, seed=int(rng.integers(1000000)))
    blotch(c, rng, 0.35, cell=6)
    for _ in range(int(w * h / 900)):
        streak(c, rng, int(rng.integers(w)), int(rng.integers(h // 2)), int(rng.integers(6, 30)), "#08080a", 0.3)
    return c


def bay(style, kind, w, h, seed):
    """One wall bay (w x h texels, one storey): kind 'dark', 'warm', 'tv', 'blinds',
    'mixed', 'plain' (no window: the wall behind a sign slot), 'boarded'. Returns (colour,
    emission or None)."""
    rng = np.random.default_rng(seed)
    c = masonry(style, w, h, rng)
    e = pixel.Canvas(w, h, "#000000")
    if kind == "plain":
        return c, None
    ww = min(38, w // 3)
    wh = int(h * 0.5)
    y = int(h * 0.22)
    xs = [int(w * 0.25 - ww / 2), int(w * 0.75 - ww / 2)]
    states = {"dark": ("dark", "dark"), "warm": ("warm", "dark"), "tv": ("dark", "tv"),
              "blinds": ("blinds", "dark"), "mixed": ("warm", "blinds"), "boarded": ("boarded", "dark")}[kind]
    lit = False
    for x, st in zip(xs, states):
        _window(c, e, x, y, ww, wh, st, rng)
        lit = lit or st in ("warm", "tv", "blinds")
    c.rect(0, h - 2, w, 2, "#1e1f24")  # floor band
    return c, (e if lit else None)


def shopfront(style, w, h, seed, words=("NEKO",), shop="shutter"):
    """A ground-floor bay (w x h texels): a rolling shutter covered in graffiti, a side
    door, posters' ghosts, grime at the foot. Returns (colour, emission or None)."""
    rng = np.random.default_rng(seed)
    c = masonry(style, w, h, rng)
    e = pixel.Canvas(w, h, "#000000")
    sx, sw = int(w * 0.08), int(w * 0.62)
    sy, sh = int(h * 0.22), h - int(h * 0.22)
    c.rect(sx - 2, sy - 6, sw + 4, 6, "#2a2e36")  # housing
    for y in range(sy, sy + sh, 2):
        c.rect(sx, y, sw, 1, "#5a606a").rect(sx, y + 1, sw, 1, "#3c414a")
    blotch(c, rng, 0.3, cell=4, region=(sx, sy, sw, sh))
    c.rect(sx, sy + sh - 3, sw, 3, "#2a2c32")
    c.rect(sx + sw // 2 - 3, sy + sh - 6, 6, 2, "#8a8c92")
    for i, wd in enumerate(words):
        sc = 2 if i == 0 and len(wd) <= 4 else 1
        tw, th = pixel.text_size(wd, scale=sc)
        tx = sx + 2 + int(rng.integers(0, max(1, sw - tw - 4)))
        ty = sy + 8 + int(rng.integers(0, max(1, sh // 2)))
        spray_text(c, rng, wd, tx, ty, scale=sc, fade=0.7 if sc == 2 else 0.85)
    for _ in range(int(rng.integers(3, 7))):  # small tags and scrawls, on the shutter and the wall
        if rng.random() < 0.5:
            wd = GRAFFITI_WORDS[int(rng.integers(len(GRAFFITI_WORDS)))]
            tw, th = pixel.text_size(wd)
            spray_text(c, rng, wd, int(rng.integers(0, max(1, w - tw))), int(rng.integers(sy - 10, h - 14)),
                       fade=0.6)
        else:
            scribble(c, rng, int(rng.integers(0, w - 16)), int(rng.integers(sy, h - 12)), 16, 8)
    c.dither("#0c0c10", 0.4, seed=int(rng.integers(1000000)), region=(0, h - 8, w, 8))
    # a side door with a small lit transom
    dx, dw = sx + sw + 8, max(14, int(w * 0.18))
    dy = h - int(h * 0.6)
    c.rect(dx - 1, dy - 1, dw + 2, h - dy + 1, "#1a1c22")
    c.rect(dx, dy + 5, dw, h - dy - 5, "#2c3a3e" if style != "brick" else "#3a2a22")
    c.rect(dx + dw - 4, dy + (h - dy) // 2, 2, 2, "#8a8c92")
    c.gradient("#ffd59a", "#a86a32", region=(dx, dy, dw, 4))
    e.gradient("#ffd59a", "#a86a32", region=(dx, dy, dw, 4))
    for _ in range(3):  # sticker scraps and poster ghosts
        px, py = int(rng.integers(0, w - 10)), int(rng.integers(sy, h - 20))
        c.rect(px, py, int(rng.integers(4, 10)), int(rng.integers(6, 14)),
               C(SPRAY[int(rng.integers(len(SPRAY)))], 0.35))
    return c, e


# ----------------------------------------------------------------------------- props


def posters(seed=31):
    """128 x 64 atlas of four 32 x 64 posters: gig flyers, a missing cat, a noodle bar, a
    sale (invented names and glyphs), torn and rained on. Poster i spans u i/4 .. (i+1)/4."""
    rng = np.random.default_rng(seed)
    c = pixel.Canvas(128, 64, "#000000")
    designs = (("#1a1030", "#ff2ec4", "VOLT", "LIVE"), ("#d8d4c0", "#1a1a1a", "LOST", "CAT"),
               ("#7a1f1f", "#ffe14a", "UDON", "24H"), ("#103030", "#19f6ff", "SALE", "-50"))
    for i, (bg, fg, a, b) in enumerate(designs):
        x = i * 32
        c.rect(x + 1, 1, 30, 62, bg)
        c.text(a, x + 3, 4, fg)
        c.text(kana(rng, 4), x + 3, 14, fg)
        if i == 1:
            c.rect(x + 8, 24, 16, 14, "#3a3a3a").rect(x + 9, 22, 3, 3, "#3a3a3a").rect(x + 20, 22, 3, 3, "#3a3a3a")
        else:
            for k in range(5):
                c.rect(x + 4 + k * 5, 26 + (k % 2) * 4, 4, 10, fg)
        c.text(b, x + 3, 44, fg)
        c.text(kana(rng, 3), x + 3, 54, fg if i != 1 else "#7a1f1f")
        c.noise(0.15, seed=i + seed, region=(x, 0, 32, 64))
        for _ in range(3):
            streak(c, rng, x + int(rng.integers(2, 30)), int(rng.integers(0, 30)), int(rng.integers(10, 30)), "#000000", 0.3)
        tear = int(rng.integers(4, 10))
        for k in range(tear):
            c.rect(x + 31 - k, 64 - tear + k, k + 1, 1, (0, 0, 0, 1))
    return c


def vending_front(theme="cyan", seed=41):
    """64 x 128 vending machine front: lit header, three shelves of cans and bottles on a
    lit back, price buttons, coin panel, the dark flap. Returns (colour, emission)."""
    rng = np.random.default_rng(seed)
    acc = {"cyan": "#19f6ff", "pink": "#ff2ec4", "yellow": "#ffe14a"}[theme]
    body = {"cyan": "#c8d0dc", "pink": "#8a1f3a", "yellow": "#2a3a6a"}[theme]
    c = pixel.Canvas(64, 128, body).noise(0.08, seed=seed)
    e = pixel.Canvas(64, 128, "#000000")
    c.rect(3, 3, 58, 12, "#101218")
    word = {"cyan": "AQUA", "pink": "KIRA", "yellow": "BOLT"}[theme]
    c.text(word, 6, 5, acc, scale=1)
    c.text(kana(rng, 3), 36, 5, "#e8f4ff")
    e.rect(3, 3, 58, 12, "#000000")
    e.text(word, 6, 5, acc, scale=1)
    e.text(kana(rng, 3), 36, 5, "#e8f4ff")
    # the display: back-lit white with shelves of drinks
    c.rect(4, 18, 56, 62, "#dfe8ee")
    e.rect(4, 18, 56, 62, "#9aa8b4")
    can_cols = ("#d61a2a", "#1a6aff", "#2ac060", "#ffe14a", "#ff7a1a", "#7a3ad0", "#e8e8e8", "#1a1a1a")
    for s, sy in enumerate((20, 40, 60)):
        for k in range(7):
            col = can_cols[int(rng.integers(len(can_cols)))]
            x = 6 + k * 8
            tall = rng.random() < 0.4
            h = 14 if tall else 11
            c.rect(x, sy + 16 - h, 6, h, col).rect(x + 1, sy + 16 - h + 2, 1, h - 4, "#ffffff")
            e.rect(x, sy + 16 - h, 6, h, tuple(v * 0.6 for v in C(col)[:3]))
            c.rect(x + 1, sy + 17, 4, 2, "#20242a")
            c.pixel(x + 2, sy + 17, "#ff3030" if rng.random() < 0.2 else "#30ff60")
            e.pixel(x + 2, sy + 17, "#ff3030" if rng.random() < 0.2 else "#30ff60")
        c.rect(4, sy + 16, 56, 1, "#7a8088")
    c.rect(4, 18, 56, 62, "#4a5058", outline=True)
    # coin panel and flap
    c.rect(44, 84, 14, 22, "#2a2e36")
    c.rect(47, 87, 3, 6, "#0a0a0c").rect(52, 87, 3, 3, acc)
    e.rect(52, 87, 3, 3, acc)
    c.rect(48, 96, 6, 2, "#9aa0a8")
    c.rect(6, 108, 52, 12, "#0c0d10").rect(6, 108, 52, 1, "#3a3e46")
    c.rect(6, 84, 34, 20, tuple(v * 0.8 for v in C(body)[:3]))
    c.text(kana(rng, 4), 8, 88, acc)
    c.rect(0, 0, 64, 128, "#202228", outline=True)
    blotch(c, rng, 0.2, cell=4, region=(0, 84, 64, 44))
    c.dither("#3a2a1a", 0.2, seed=seed + 1, region=(0, 118, 64, 10))
    return c, e


def paint(color, seed, w=32, h=32, grime=0.25, scratches=6, stickers=0):
    """A painted-metal or plastic body: colour, noise, grime toward the bottom, scratches,
    a few stickers."""
    rng = np.random.default_rng(seed)
    c = pixel.Canvas(w, h, color).noise(0.1, seed=seed)
    blotch(c, rng, grime, cell=4)
    c.dither("#101012", 0.35, seed=seed + 1, region=(0, h - h // 5, w, h // 5))
    for _ in range(scratches):
        x, y = int(rng.integers(w)), int(rng.integers(h))
        c.line(x, y, x + int(rng.integers(-4, 5)), y + int(rng.integers(-2, 3)), "#8a8c90")
    for _ in range(stickers):
        x, y = int(rng.integers(0, w - 6)), int(rng.integers(0, h - 6))
        c.rect(x, y, int(rng.integers(3, 7)), int(rng.integers(3, 6)), SPRAY[int(rng.integers(len(SPRAY)))])
    return c


def ribbed(color, seed, w=32, h=32, rib=4):
    """Plastic with vertical ribs (bins, crates)."""
    c = paint(color, seed, w, h, grime=0.3, scratches=3)
    for x in range(0, w, rib):
        c.rect(x, 0, 1, h, tuple(v * 0.6 for v in C(color)[:3]))
    c.rect(0, 0, w, 2, tuple(v * 1.2 for v in C(color)[:3]))
    return c


def crate(kind, seed):
    """32 x 32: 'wood' slats or a 'plastic' bottle crate's grid."""
    rng = np.random.default_rng(seed)
    if kind == "wood":
        c = pixel.Canvas(32, 32, "#6a4a2a")
        for y in range(0, 32, 8):
            c.rect(0, y, 32, 7, tuple(v * (0.8 + 0.3 * rng.random()) for v in C("#6a4a2a")[:3]))
            c.rect(0, y + 7, 32, 1, "#1a120a")
        c.noise(0.18, seed=seed)
        c.text("GRID", 6, 12, "#2a1a0e")
    else:
        col = ("#2a4aa0", "#a02a2a", "#d0a02a")[seed % 3]
        c = pixel.Canvas(32, 32, col).noise(0.1, seed=seed)
        for y in range(4, 28, 6):
            for x in range(3, 30, 6):
                c.rect(x, y, 4, 4, "#0a0a0e")
        c.rect(0, 0, 32, 3, tuple(v * 1.2 for v in C(col)[:3]))
    blotch(c, rng, 0.3, cell=4)
    return c


def bands(rows, w=8, h=32, seed=0):
    """A canvas of horizontal colour bands: rows is [(row_from, row_to, colour)] with row 0
    the top. For cones and bollards (local box UVs, z up the v axis)."""
    c = pixel.Canvas(w, h, rows[0][2])
    for r0, r1, col in rows:
        c.rect(0, r0, w, r1 - r0, col)
    c.noise(0.12, seed=seed)
    c.dither("#0a0a0c", 0.2, seed=seed + 1, region=(0, h - 4, w, 4))
    return c


def cardboard(seed):
    """32 x 32 parcel: brown board, tape, an invented courier mark and arrows."""
    rng = np.random.default_rng(seed)
    c = pixel.Canvas(32, 32, "#7a5a3a").noise(0.12, seed=seed)
    c.rect(14, 0, 4, 32, "#a8956a")
    c.text("GX", 3, 4, "#2a1e12")
    c.line(4, 22, 8, 18, "#2a1e12").line(8, 18, 12, 22, "#2a1e12").line(8, 18, 8, 28, "#2a1e12")
    c.dither("#3a2a1a", 0.15, seed=seed + 1)
    blotch(c, rng, 0.2, cell=4)
    return c


def screen_front(kind, seed):
    """32 x 48 machine fronts with a lit screen: 'news' (newspaper box), 'ticket' (kiosk),
    'pay' (parking pay station). Returns (colour, emission)."""
    rng = np.random.default_rng(seed)
    body = {"news": "#1f3a6a", "ticket": "#2a2e36", "pay": "#3a3a30"}[kind]
    c = pixel.Canvas(32, 48, body).noise(0.1, seed=seed)
    e = pixel.Canvas(32, 48, "#000000")
    if kind == "news":
        c.rect(3, 6, 26, 20, "#d8d4c4")
        c.text("NEWS", 4, 8, "#1a1a1a")
        c.rect(4, 17, 24, 1, "#1a1a1a").rect(4, 20, 18, 1, "#4a4a4a").rect(4, 23, 20, 1, "#4a4a4a")
        c.rect(3, 6, 26, 20, "#9ab0c0", outline=True)
        c.text(kana(rng, 3), 6, 30, "#ffe14a")
        c.rect(12, 40, 8, 2, "#8a8c92")
    else:
        scr = "#19f6ff" if kind == "ticket" else "#39ff7a"
        c.rect(4, 6, 24, 14, "#0a1420")
        c.text("TKT" if kind == "ticket" else "PAY", 6, 8, scr)
        c.text(kana(rng, 3), 6, 13, scr)
        e.text("TKT" if kind == "ticket" else "PAY", 6, 8, scr)
        e.text(kana(rng, 3), 6, 13, scr)
        e.rect(4, 6, 24, 14, "#0a2a3a" if kind == "ticket" else "#0a2a14", outline=True)
        for k in range(6):
            bx, by = 6 + (k % 3) * 7, 24 + (k // 3) * 6
            c.rect(bx, by, 5, 4, "#5a5e68")
            if k == 0:
                c.rect(bx, by, 5, 4, "#ff7a1a")
                e.rect(bx, by, 5, 4, "#ff7a1a")
        c.rect(10, 38, 12, 3, "#0a0a0c")
    blotch(c, rng, 0.2, cell=4)
    c.rect(0, 0, 32, 48, "#101216", outline=True)
    return c, e


def ac_front(seed):
    """32 x 24 air-conditioner front: the fan grille and vents, rust streaks."""
    rng = np.random.default_rng(seed)
    c = pixel.Canvas(32, 24, "#8a8e94").noise(0.1, seed=seed)
    yy, xx = np.mgrid[0:24, 0:32]
    r = np.hypot(xx - 20.5, yy - 11.5)
    c.a[(r < 9.5), :3] = C("#2a2c30")[:3]
    ring = (r < 9.5) & (((xx + yy) % 3) == 0)
    c.a[ring, :3] = C("#5a5e64")[:3]
    for y in range(4, 20, 3):
        c.rect(2, y, 7, 1, "#3a3c42")
    for _ in range(3):
        streak(c, rng, int(rng.integers(32)), 12, 10, "#5a3a22", 0.5)
    return c


def concrete_pole(seed):
    """32 x 64 (1 m x 2 m): a concrete utility pole: streaks, a number tag, staples."""
    rng = np.random.default_rng(seed)
    c = pixel.Canvas(32, 64, "#5c5e66").noise(0.15, seed=seed)
    blotch(c, rng, 0.25, cell=4)
    for _ in range(6):
        streak(c, rng, int(rng.integers(32)), int(rng.integers(0, 32)), int(rng.integers(10, 30)), "#2a2a2e", 0.35)
    for _ in range(20):
        c.pixel(int(rng.integers(32)), int(rng.integers(64)), "#9a9ca2")
    return c


def cloth_white(seed):
    """16 x 16 sneaker canvas: off-white with a stripe and a dark sole line."""
    c = pixel.Canvas(16, 16, "#c8c8cc").noise(0.1, seed=seed)
    c.rect(0, 12, 16, 4, "#2a2a2e").rect(3, 5, 10, 2, "#ff2ec4")
    c.dither("#6a6a70", 0.2, seed=seed + 1)
    return c


def bag(seed):
    """16 x 16 bin-bag plastic: near-black with sheen creases."""
    rng = np.random.default_rng(seed)
    c = pixel.Canvas(16, 16, "#0e1014")
    for _ in range(5):
        x, y = int(rng.integers(16)), int(rng.integers(16))
        c.line(x, y, x + int(rng.integers(-5, 6)), y + int(rng.integers(-3, 4)), "#3a4048")
    c.noise(0.2, seed=seed)
    return c


def ripple_normals(frames=8, size=64, sources=12, seed=17, slope=0.3):
    """World-space normals (Non-Color, 0.5 + 0.5 n) of rain rings on still water, for
    `frames` frames of a size x size tile side by side: each of `sources` drops spreads a
    two-texel ring (its inner edge tilted out, its outer edge tilted in) that grows and
    fades, the drops starting at staggered frames and wrapping at the tile's edges."""
    rng = np.random.default_rng(seed)
    c = pixel.Canvas(size * frames, size, (0.5, 0.5, 1.0, 1.0))
    drops = [(rng.random() * size, rng.random() * size, int(rng.integers(frames))) for _ in range(sources)]
    for f in range(frames):
        for (x, y, start) in drops:
            age = (f - start) % frames
            r = 1.5 + age * 1.7
            a = slope * max(0.0, 1.0 - age / frames)
            n = max(10, int(r * 8))
            for k in range(n):
                ang = 2 * np.pi * k / n
                ca, sa = np.cos(ang), np.sin(ang)
                for dr, sgn in ((0.0, 1.0), (1.0, -1.0)):
                    px = int(round(x + (r + dr) * ca)) % size
                    py = int(round(y + (r + dr) * sa)) % size
                    # canvas row 0 is the tile's far edge (+Y): flip the y component
                    nx, ny = sgn * a * ca, -sgn * a * sa
                    nz = (1.0 - nx * nx - ny * ny) ** 0.5
                    c.a[py, f * size + px, :3] = (0.5 + 0.5 * nx, 0.5 + 0.5 * ny, 0.5 + 0.5 * nz)
    return c


def open_shop(style, w, h, seed):
    """A ground-floor bay with the shutter rolled two-thirds up over a lit corner-shop window:
    fluorescent tube, shelves of goods, a counter with a till, the side door as on the closed
    fronts. Returns (colour, emission)."""
    rng = np.random.default_rng(seed)
    c, e = shopfront(style, w, h, seed, words=(), shop="shutter")
    sx, sw = int(w * 0.08), int(w * 0.62)
    sy = int(h * 0.22)
    wy0, wy1 = sy + int((h - sy) * 0.3), h - 6
    c.gradient("#a8c4cc", "#4a626a", region=(sx, wy0, sw, wy1 - wy0))
    e.gradient("#7a98a2", "#24363c", region=(sx, wy0, sw, wy1 - wy0))
    c.rect(sx, wy0 + 1, sw, 2, "#ffffff")
    e.rect(sx, wy0 + 1, sw, 2, "#ffffff")
    goods = ("#d61a2a", "#1a6aff", "#2ac060", "#ffe14a", "#ff7a1a", "#7a3ad0", "#e8e8e8", "#c87a3a")
    for row, yy in enumerate(range(wy0 + 7, wy1 - 16, 9)):
        c.rect(sx + 2, yy + 7, sw - 4, 1, "#5a6468")
        e.rect(sx + 2, yy + 7, sw - 4, 1, "#20282a")
        x = sx + 3
        while x < sx + sw - 6:
            gw = int(rng.integers(2, 5))
            gh = int(rng.integers(3, 7))
            col = goods[int(rng.integers(len(goods)))]
            c.rect(x, yy + 7 - gh, gw, gh, col)
            e.rect(x, yy + 7 - gh, gw, gh, tuple(v * 0.55 for v in C(col)[:3]))
            x += gw + 1
    cy = wy1 - 12
    c.rect(sx + 4, cy, sw - 8, 12, "#4a3a2e").rect(sx + 4, cy, sw - 8, 1, "#8a7a6a")
    e.rect(sx + 4, cy, sw - 8, 12, "#140e0a")
    c.rect(sx + sw - 20, cy - 6, 8, 6, "#2a2e36").rect(sx + sw - 19, cy - 5, 6, 2, "#39ff7a")
    e.rect(sx + sw - 19, cy - 5, 6, 2, "#39ff7a")
    c.rect(sx, wy0, sw, wy1 - wy0, "#3a4048", outline=True)
    c.rect(sx + sw // 2, wy0, 1, wy1 - wy0, "#3a4048")
    return c, e
