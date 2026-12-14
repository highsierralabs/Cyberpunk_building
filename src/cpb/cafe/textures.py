"""The coffee shop's pixel textures, drawn with `core.pixel`, and the materials that wear
them. `mat(ctx, key)` makes (or returns) the material `cafe.<key>`; every image is
`cafe.<key>` too and is sampled Closest by the kit's image nodes.

Each entry of REGISTRY: key -> (draw function, kind, options). Kinds: "surface" (a
Principled surface), "metal", "emit" (a glowing picture), "alpha" (a cut-out decal that
glows a little), "plain" (a flat colour, for parts too small to show a texel).
"""
import numpy as np

from cpb.core import materials, palette
from cpb.core.pixel import Canvas


def _rng(seed):
    return np.random.default_rng(seed)


def _jit(c, rng, amt=0.06):
    r, g, b = palette.srgb(c)
    f = 1.0 + amt * (2 * rng.random() - 1)
    return (min(1.0, r * f), min(1.0, g * f), min(1.0, b * f))


# ----------------------------------------------------------------------------- architecture


def floor():
    """Cream and walnut checker tiles with dark grout, chips and worn patches."""
    rng = _rng(1)
    c = Canvas(64, 64, "#241a14")
    for ty in range(8):
        for tx in range(8):
            base = "#cbb48c" if (tx + ty) % 2 == 0 else "#3e2c22"
            c.rect(tx * 8, ty * 8, 7, 7, _jit(base, rng, 0.07))
    c.noise(0.07, seed=2)
    for _ in range(14):
        x, y = int(rng.integers(64)), int(rng.integers(64))
        c.pixel(x, y, "#6a5440")
    c.dither("#1c140f", 0.10, seed=3, region=(0, 0, 64, 64))
    c.rect(17, 41, 3, 2, "#8a7458")
    return c


def brick():
    """Old red brick, staggered, with soot along the top and a ghost of white paint."""
    rng = _rng(4)
    c = Canvas(64, 64, "#2a201d")
    tones = ["#7a3b2a", "#6a3224", "#86452e", "#5e2e22", "#72402c"]
    for row in range(16):
        off = 4 if row % 2 else 0
        for k in range(-1, 9):
            c.rect(k * 8 + off, row * 4, 7, 3, _jit(tones[int(rng.integers(len(tones)))], rng, 0.05))
    c.noise(0.10, seed=5)
    c.dither("#cfc4b0", 0.10, seed=6, region=(6, 22, 26, 16))
    c.dither("#140f0d", 0.18, seed=7, region=(0, 0, 64, 6))
    c.dither("#3a2a22", 0.12, seed=8, region=(40, 40, 24, 24))
    return c


def subway():
    """Cream subway tiles with grey grout, a little crazing."""
    rng = _rng(9)
    c = Canvas(64, 64, "#8c8274")
    for row in range(16):
        off = 4 if row % 2 else 0
        for k in range(-1, 9):
            c.rect(k * 8 + off, row * 4, 7, 3, _jit("#e4dac6", rng, 0.04))
            c.rect(k * 8 + off, row * 4, 7, 1, _jit("#f2ead8", rng, 0.03))
    c.noise(0.04, seed=10)
    c.dither("#b8ab92", 0.06, seed=11)
    return c


def plaster():
    """Deep teal plaster, mottled, with a few hairline cracks and a drip stain."""
    c = Canvas(64, 64, "#2c5254").noise(0.10, seed=12)
    c.dither("#244446", 0.25, seed=13)
    c.dither("#3a6466", 0.08, seed=14)
    c.line(10, 0, 14, 9, "#1c3436").line(14, 9, 13, 16, "#1c3436")
    c.line(48, 30, 52, 38, "#1c3436")
    c.rect(30, 0, 1, 22, "#223c3e")
    return c


def wainscot():
    """Vertical tongue-and-groove boards in warm wood under a moulded rail."""
    rng = _rng(15)
    c = Canvas(64, 32, "#3a2214")
    for k in range(8):
        col = _jit("#7a4a2a", rng, 0.08)
        c.rect(k * 8 + 1, 3, 7, 29, col)
        for _ in range(3):
            x = k * 8 + 2 + int(rng.integers(5))
            c.rect(x, 3 + int(rng.integers(10)), 1, 8 + int(rng.integers(10)), _jit("#5e361e", rng, 0.05))
    c.rect(0, 0, 64, 3, "#4a2c1a").rect(0, 1, 64, 1, "#8a5a36")
    c.noise(0.06, seed=16)
    return c


def ceiling():
    """Dark stained planks, nail heads."""
    rng = _rng(17)
    c = Canvas(64, 64, "#171009")
    for k in range(8):
        c.rect(0, k * 8 + 1, 64, 7, _jit("#2c1e14", rng, 0.10))
    c.noise(0.12, seed=18)
    for k in range(8):
        for x in (6, 38):
            c.pixel(x + k % 3, k * 8 + 4, "#4a3a2e")
    return c


def wood():
    """Furniture wood: warm grain."""
    rng = _rng(19)
    c = Canvas(32, 32, "#7a4a2a")
    for y in range(32):
        if rng.random() < 0.35:
            c.rect(0, y, 32, 1, _jit("#6a3e22", rng, 0.08))
    c.noise(0.07, seed=20)
    c.rect(9, 12, 2, 1, "#4a2a16").rect(22, 25, 2, 1, "#4a2a16")
    return c


def wood_dark():
    """Dark walnut."""
    rng = _rng(21)
    c = Canvas(32, 32, "#3a2416")
    for y in range(32):
        if rng.random() < 0.3:
            c.rect(0, y, 32, 1, _jit("#2a180e", rng, 0.08))
    return c.noise(0.06, seed=22)


def slats():
    """Counter front: vertical fluted slats, a dark toe line."""
    c = Canvas(64, 32, "#2a160c")
    for k in range(16):
        c.rect(k * 4, 0, 3, 32, "#7a4426" if k % 2 else "#6a3a20")
        c.rect(k * 4, 0, 1, 32, "#8e5530")
    return c.noise(0.05, seed=23)


def stone():
    """Counter top: dark terrazzo."""
    c = Canvas(32, 32, "#26262a").noise(0.08, seed=24)
    c.dither("#5a5654", 0.05, seed=25).dither("#9a9286", 0.015, seed=26).dither("#7a4a3a", 0.01, seed=27)
    return c


def steel():
    """Dark painted steel: scratches, rust freckles."""
    c = Canvas(32, 32, "#232830").noise(0.12, seed=28)
    c.line(3, 5, 12, 7, "#3a4250").line(18, 20, 27, 19, "#3a4250")
    c.dither("#5a3220", 0.05, seed=29).dither("#141820", 0.10, seed=30)
    return c


def chrome():
    """Polished metal with a bright band."""
    c = Canvas(16, 16, "#8a929a")
    c.rect(0, 4, 16, 3, "#d0d6dc").rect(0, 11, 16, 1, "#5a6068")
    return c.noise(0.04, seed=31)


def fascia():
    """The sign band: navy enamel, rivet rows, rust tears and grime."""
    rng = _rng(32)
    c = Canvas(64, 32, "#121826").noise(0.10, seed=33)
    for x in range(2, 64, 8):
        for y in (2, 29):
            c.pixel(x, y, "#4a5468")
            if rng.random() < 0.5:
                c.rect(x, y + 1, 1, 2 + int(rng.integers(6)), "#3a2218")
    c.dither("#0a0d14", 0.2, seed=34, region=(0, 24, 64, 8))
    c.rect(0, 15, 64, 1, "#1c2436")
    return c


def awning():
    """Teal and cream canvas stripes, dirty and rain-stained, stitched seams."""
    rng = _rng(35)
    c = Canvas(64, 64, "#000000")
    for k in range(8):
        col = "#1c4c4e" if k % 2 == 0 else "#b4a486"
        c.rect(k * 8, 0, 8, 64, _jit(col, rng, 0.04))
        c.rect(k * 8, 0, 1, 64, "#122e30")
    c.noise(0.10, seed=36)
    for _ in range(18):
        x = int(rng.integers(64))
        c.rect(x, int(rng.integers(40)), 1, 6 + int(rng.integers(20)), (0.12, 0.12, 0.10, 0.5))
    c.dither("#0e1414", 0.15, seed=37, region=(0, 48, 64, 16))
    return c


def leather():
    """Oxblood leather, tufted, worn highlights."""
    c = Canvas(32, 32, "#5e1a20").noise(0.10, seed=38)
    for x in (0, 16):
        for y in (0, 16):
            c.pixel(x + 8, y + 8, "#2a0a0e")
            c.line(x + 4, y + 4, x + 8, y + 8, "#4a1218")
    c.dither("#8a3a3a", 0.05, seed=39)
    return c


def ceramic():
    """Off-white glazed ceramic."""
    return Canvas(16, 16, "#e6ded2").noise(0.05, seed=40).rect(0, 2, 16, 1, "#f6f0e6")


def leaf():
    """Leaf green with paler veins."""
    c = Canvas(16, 16, "#2c6436").noise(0.15, seed=41)
    c.line(0, 15, 15, 0, "#5a9a4a").line(0, 7, 7, 0, "#4a8a40").line(8, 15, 15, 8, "#4a8a40")
    return c.dither("#1a4224", 0.15, seed=42)


def terracotta():
    """Terracotta pot, a paler rim band."""
    c = Canvas(16, 16, "#9a4e2c").noise(0.10, seed=43)
    return c.rect(0, 0, 16, 3, "#b4673c").dither("#6a3420", 0.1, seed=44)


def jar():
    """A glass jar of coffee beans under a steel lid (64 texels a metre on props: a jar
    0.25 m tall shows the whole picture)."""
    c = Canvas(16, 32, "#9aaaa2")
    c.rect(0, 0, 16, 4, "#5a6068").rect(0, 4, 16, 1, "#2a2e34")
    c.rect(0, 10, 16, 22, "#3a2214").dither("#5a361e", 0.35, seed=45, region=(0, 10, 16, 22))
    c.rect(4, 15, 8, 6, "#e6d6b0").rect(5, 17, 6, 1, "#3a2214")
    return c.noise(0.05, seed=46)


def books():
    """Book spines, many colours."""
    rng = _rng(47)
    c = Canvas(32, 32, "#1a1410")
    x = 0
    cols = ["#6a1f24", "#1f2a4a", "#2f4a3a", "#c9a227", "#4a4c55", "#7a4a2a", "#d8d8dc", "#2d4a6e"]
    while x < 32:
        w = 2 + int(rng.integers(3))
        top = int(rng.integers(6))
        c.rect(x, top, w - 1, 32 - top, cols[int(rng.integers(len(cols)))])
        c.rect(x, top + 4, w - 1, 1, "#e6d6a0")
        x += w
    return c.noise(0.06, seed=48)


def fabric():
    """Mustard wool cushion."""
    return Canvas(16, 16, "#a8822a").noise(0.12, seed=49).dither("#7a5e1e", 0.2, seed=50)


# ----------------------------------------------------------------------------- pictures


def rug():
    """A worn kilim: border bands, a central lozenge, fringe-dark ends."""
    c = Canvas(64, 40, "#5a1a1c")
    c.rect(0, 0, 64, 40, "#2a1a2a", outline=True).rect(1, 1, 62, 38, "#c9a227", outline=True)
    c.rect(3, 3, 58, 34, "#1f2a4a", outline=True)
    for k in range(0, 64, 6):
        c.rect(k + 4, 5, 2, 2, "#c9a227").rect(k + 4, 33, 2, 2, "#c9a227")
    for r in range(12):
        c.rect(32 - r * 2, 20 - r, r * 4, 1, "#1f2a4a" if r % 3 else "#c9a227")
        c.rect(32 - r * 2, 20 + r, r * 4, 1, "#1f2a4a" if r % 3 else "#c9a227")
    c.rect(28, 18, 8, 4, "#e6d6b0")
    c.noise(0.12, seed=51).dither("#2a0e10", 0.12, seed=52)
    return c


MENU_LINES = [("ESPRESSO", "3.0"), ("LATTE", "4.5"), ("NEKO MOCHA", "5.0"), ("YUZU TONIC", "4.0"),
              ("MATCHA", "4.5"), ("RAMEN BOWL", "8.0")]


def menu():
    """The pixel menu board: a header, six drinks and bowls with prices, a cup icon."""
    c = Canvas(128, 72, "#0c1014")
    c.rect(0, 0, 128, 72, "#3a2a1a", outline=True).rect(1, 1, 126, 70, "#5a3a22", outline=True)
    c.text("NEKO NOIR", 20, 4, "neon_yellow")
    c.rect(4, 13, 120, 1, "#3a4048")
    for i, (item, price) in enumerate(MENU_LINES):
        y = 16 + i * 9
        c.text(item, 5, y, "warm_cream")
        c.text(price, 123 - 17, y, "neon_cyan")
        c.dither("#4a5058", 0.5, region=(5 + len(item) * 6 + 1, y + 5, 100 - len(item) * 6 - 4, 1))
    # a cup with steam, top right
    c.rect(104, 4, 9, 6, "warm_cream").rect(113, 5, 2, 3, "warm_cream", outline=True)
    c.pixel(106, 2, "#8a8a8a").pixel(108, 1, "#8a8a8a").pixel(110, 2, "#8a8a8a")
    return c


def poster(kind):
    """Three invented posters: a synth night, a sleeping cat, a coffee advert."""
    c = Canvas(32, 48, "#101010")
    if kind == 0:
        c.gradient("#2a0a3a", "#ff5a3a", region=(1, 1, 30, 30))
        for r in range(8):
            c.rect(16 - (8 - r) * 1 - r, 8 + r, 2 * (8 + r % 3), 1, "#ffd24a" if r % 2 == 0 else "#ff9a3a")
        for k in range(0, 30, 4):
            c.line(16, 22, k + 1, 30, "#ff2ec4")
        c.rect(1, 31, 30, 16, "#14081e")
        c.text("SYNTH", 2, 33, "neon_cyan").text("FRI", 9, 41, "neon_pink")
    elif kind == 1:
        c.fill("#e0b030")
        c.rect(6, 22, 20, 10, "#141414").rect(8, 16, 8, 7, "#141414")
        c.pixel(8, 15, "#141414").pixel(15, 15, "#141414").rect(24, 26, 6, 2, "#141414")
        c.text("ZZZ", 18, 6, "#141414")
        c.rect(0, 36, 32, 12, "#141414").text("NAPS", 4, 39, "#e0b030")
    else:
        c.fill("#e6d6b0")
        c.rect(8, 14, 14, 12, "#8a1a1a").rect(22, 16, 3, 6, "#8a1a1a", outline=True)
        c.rect(6, 26, 18, 2, "#3a2214")
        c.line(12, 6, 13, 11, "#8a8a8a").line(16, 5, 17, 11, "#8a8a8a")
        c.text("DRINK", 2, 32, "#8a1a1a").text("DARK", 5, 40, "#3a2214")
    c.rect(0, 0, 32, 48, "#d8d0c0", outline=True)
    return c.noise(0.06, seed=53 + kind)


def decal():
    """Gold-leaf lettering for the glass (cut out: transparent around the letters)."""
    c = Canvas(128, 12, (0.0, 0.0, 0.0, 0.0))
    c.text("COFFEE * TEA * RAMEN", 3, 2, "#e8b850")
    c.rect(0, 11, 128, 1, (0.91, 0.72, 0.31, 1.0))
    return c


def hours():
    """The door's lettering: a cat's head and the hours of a night cafe."""
    c = Canvas(48, 28, (0.0, 0.0, 0.0, 0.0))
    for r, row in enumerate(CAT_HEAD):
        for k, ch in enumerate(row):
            if ch == "#":
                c.pixel(19 + k, 1 + r, "#e8b850")
    c.text("OPEN", 12, 10, "#e8b850").text("18-06", 9, 19, "#e8d8b0")
    return c


def open_card():
    """The hanging card on the door: OPEN in red on cream."""
    c = Canvas(28, 11, "#e8dcc0").rect(0, 0, 28, 11, "#8a1a1a", outline=True)
    return c.text("OPEN", 3, 2, "#b0141a")


def chalk():
    """The sidewalk board: chalk on slate in a wood frame."""
    c = Canvas(32, 48, "#4a2c1a")
    c.rect(2, 2, 28, 44, "#1a2420").dither("#2c3632", 0.2, seed=56, region=(2, 2, 28, 44))
    c.text("TODAY", 2 + 1, 4, "#ffe14a")
    c.text("LATTE", 3, 14, "#e8e8e0").text("4.5", 12, 22, "#ff9ad0")
    c.text("MOCHA", 3, 31, "#e8e8e0")
    c.rect(6, 40, 6, 4, "#e8e8e0", outline=True).pixel(13, 41, "#e8e8e0")
    c.pixel(20, 41, "#e8e8e0").pixel(24, 41, "#e8e8e0").rect(20, 42, 5, 2, "#e8e8e0")
    return c


def machine():
    """The espresso machine's front: red enamel, two gauges, its invented maker's name."""
    c = Canvas(64, 32, "#8a161a").noise(0.06, seed=57)
    c.rect(0, 0, 64, 3, "#c8ced4").rect(0, 29, 64, 3, "#c8ced4")
    for gx in (10, 46):
        c.rect(gx - 4, 6, 9, 9, "#c8ced4").rect(gx - 3, 7, 7, 7, "#f0ece0")
        c.line(gx, 10, gx + 2, 8, "#b0141a").pixel(gx, 10, "#141414")
    c.text("OKTA", 21, 8, "#e0e4e8")
    for k, col in enumerate(("#39ff7a", "#ffb36b", "#ffb36b", "#2a6bff")):
        c.rect(14 + k * 10, 21, 4, 3, col)
    return c


def register():
    """The till's screen: an order in cyan."""
    c = Canvas(32, 24, "#06181c")
    c.text("LATTE", 2, 2, "#5ae6f0").text("4.50", 2, 12, "#ffe14a")
    return c.rect(28, 12, 2, 7, "#5ae6f0")


def staff_door():
    """The kitchen door: green paint, a kick plate, a STAFF plate."""
    c = Canvas(32, 64, "#1e3a2e").noise(0.08, seed=58)
    c.rect(1, 1, 30, 62, "#16281f", outline=True).rect(2, 52, 28, 10, "#6a7078")
    c.rect(6, 31, 20, 7, "#c8b890").rect(8, 34, 16, 1, "#1e1e1e")
    return c


def porthole():
    """The kitchen's light through the door's round window: warm, with a shape moving."""
    c = Canvas(16, 16, "#ffb36b")
    c.rect(3, 6, 10, 10, "#c86a2a").rect(5, 3, 6, 4, "#e08a40")
    return c


def kana_gold(seed):
    """Gold-leaf glyphs (the invented script) for a transom light, cut out."""
    from cpb.core import font
    c = Canvas(48, 12, (0.0, 0.0, 0.0, 0.0))
    c.text(font.kana(4, seed), 1, 2, "#e8b850", spacing=5)
    c.rect(0, 11, 48, 1, (0.91, 0.72, 0.31, 1.0)).rect(0, 0, 48, 1, (0.91, 0.72, 0.31, 1.0))
    return c


def drops():
    """Rain beaded on glass: sparse small bright texels, a few with a faint run below
    (128 x 160 over a 1.7 x 2.2 m pane: about 1.3 cm a texel)."""
    rng = _rng(81)
    c = Canvas(128, 160, (0.0, 0.0, 0.0, 0.0))
    for _ in range(90):
        x, y = int(rng.integers(128)), int(rng.integers(160))
        c.a[y, x] = (0.78, 0.84, 0.9, 0.45)
        if rng.random() < 0.3:
            n = 2 + int(rng.integers(6))
            c.a[y + 1:y + 1 + n, x] = (0.7, 0.76, 0.82, 0.18)
    return c


def doormat():
    """Coir mat with a black border and the shop's name."""
    c = Canvas(32, 20, "#6a4a28").noise(0.18, seed=59)
    c.rect(0, 0, 32, 20, "#1a1410", outline=True).rect(1, 1, 30, 18, "#1a1410", outline=True)
    return c.text("NEKO", 4, 7, "#1a1410")


CAT_HEAD = [".#.....#.", "#.#...#.#", "#..###..#", "#.......#", "#.#...#.#", "#...#...#", ".#######."]
"""The shop's mark, a cat's head (9 x 7 cells): drawn on the glass and traced in neon."""


# ----------------------------------------------------------------------------- registry

REGISTRY = {
    "floor": (floor, "surface", {"roughness": 0.42}),
    "brick": (brick, "surface", {"roughness": 0.85}),
    "subway": (subway, "surface", {"roughness": 0.22}),
    "plaster": (plaster, "surface", {"roughness": 0.8}),
    "wainscot": (wainscot, "surface", {"roughness": 0.55}),
    "ceiling": (ceiling, "surface", {"roughness": 0.8}),
    "wood": (wood, "surface", {"roughness": 0.55}),
    "wood_dark": (wood_dark, "surface", {"roughness": 0.5}),
    "slats": (slats, "surface", {"roughness": 0.5}),
    "stone": (stone, "surface", {"roughness": 0.25}),
    "steel": (steel, "metal", {"roughness": 0.45}),
    "chrome": (chrome, "metal", {"roughness": 0.15}),
    "fascia": (fascia, "surface", {"roughness": 0.5}),
    "awning": (awning, "surface", {"roughness": 0.7}),
    "leather": (leather, "surface", {"roughness": 0.4}),
    "ceramic": (ceramic, "surface", {"roughness": 0.25}),
    "leaf": (leaf, "surface", {"roughness": 0.6}),
    "terracotta": (terracotta, "surface", {"roughness": 0.8}),
    "jar": (jar, "surface", {"roughness": 0.2}),
    "books": (books, "surface", {"roughness": 0.7}),
    "fabric": (fabric, "surface", {"roughness": 0.9}),
    "rug": (rug, "surface", {"roughness": 0.95}),
    "menu": (menu, "emit", {"strength": 2.2}),
    "poster_0": (lambda: poster(0), "surface", {"roughness": 0.6}),
    "poster_1": (lambda: poster(1), "surface", {"roughness": 0.6}),
    "poster_2": (lambda: poster(2), "surface", {"roughness": 0.6}),
    "decal": (decal, "alpha", {"emission": 0.6}),
    "hours": (hours, "alpha", {"emission": 0.6}),
    "open_card": (open_card, "surface", {"roughness": 0.7}),
    "chalk": (chalk, "surface", {"roughness": 0.9}),
    "machine": (machine, "surface", {"roughness": 0.25}),
    "register": (register, "emit", {"strength": 1.6}),
    "staff_door": (staff_door, "surface", {"roughness": 0.6}),
    "porthole": (porthole, "emit", {"strength": 3.0}),
    "doormat": (doormat, "surface", {"roughness": 0.95}),
    "kana_gold_1": (lambda: kana_gold(2087), "alpha", {"emission": 0.6}),
    "kana_gold_2": (lambda: kana_gold(1999), "alpha", {"emission": 0.6}),
    "drops": (drops, "alpha", {"emission": 0.04}),
}

PLAIN = {
    "black": ("#141416", 0.5, 0.0),
    "cord": ("#0e0e10", 0.6, 0.0),
    "brass": ("#b08a3a", 0.3, 1.0),
    "shade_green": ("#1f4a36", 0.35, 0.0),
    "shade_amber": ("#a8641e", 0.35, 0.0),
    "cream": ("#e6d6b0", 0.6, 0.0),
    "coffee": ("#2a160c", 0.15, 0.0),
    "beans": ("#3a2214", 0.6, 0.0),
    "croissant": ("#c98a3a", 0.6, 0.0),
    "donut_pink": ("#e85a9a", 0.4, 0.0),
    "donut_choc": ("#4a2414", 0.4, 0.0),
    "cake": ("#f0dcc0", 0.6, 0.0),
    "macaron_a": ("#9ad8b0", 0.5, 0.0),
    "macaron_b": ("#e8a8c8", 0.5, 0.0),
    "syrup_a": ("#8a3a10", 0.15, 0.0),
    "syrup_b": ("#6a1020", 0.15, 0.0),
    "syrup_c": ("#2a5a1a", 0.15, 0.0),
    "mug_a": ("#2a4a6a", 0.3, 0.0),
    "mug_b": ("#c84a2a", 0.3, 0.0),
    "mug_c": ("#e0c040", 0.3, 0.0),
    "screen_back": ("#1a1c20", 0.4, 0.0),
    "cat_bed": ("#6a3a5a", 0.9, 0.0),
    "paper": ("#e8e0cc", 0.8, 0.0),
    "soil": ("#1e140e", 0.9, 0.0),
}


def mat(ctx, key):
    """The material `cafe.<key>` (made on first use, its image drawn and packed)."""
    import bpy
    name = ctx.name(key)
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    if key in PLAIN:
        col, rough, met = PLAIN[key]
        return materials.plain(name, col, roughness=rough, metallic=met)
    draw, kind, opt = REGISTRY[key]
    img = draw().to_image(name)
    if kind == "surface":
        return materials.pixel_surface(name, img, roughness=opt.get("roughness", 0.7))
    if kind == "metal":
        return materials.metal(name, image=img, roughness=opt.get("roughness", 0.35))
    if kind == "emit":
        return materials.emissive_backdrop(name, img, strength=opt.get("strength", 1.0))
    if kind == "alpha":
        return materials.pixel_surface(name, img, roughness=0.3, metallic=0.4, alpha=True,
                                       emission_image=img, emission_strength=opt.get("emission", 0.5))
    raise ValueError("unknown kind %r" % kind)


def bulb(ctx, key="bulb", color="#ffc890", strength=12.0):
    """A glowing bulb (a module material, not a sign's neon)."""
    import bpy
    name = ctx.name(key)
    m = bpy.data.materials.get(name)
    return m if m is not None else materials.neon(color, strength, name=name)
