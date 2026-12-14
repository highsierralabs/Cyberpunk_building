"""The stairway's pixel textures, drawn with `core.pixel.Canvas` and made into packed images
named `stairway.<name>`. Each function returns a Canvas; `img(name, canvas)` makes the image.

Densities: architecture (walls, slabs) at 32 texels a metre; steel (treads, landings,
stringers, rails) at 64; doors and small props span their faces once (fit) or use 64.
"""
from cpb.core import font, pixel

C = pixel.Canvas


def img(name, canvas, data=False):
    return canvas.to_image("stairway." + name, data=data)


def _rng(name):
    from cpb.core.scene import seeded
    return seeded("stairway.tex." + name)


def _streaks(c, rnd, n, col, top=0, length=(6, 30), width=(1, 2)):
    for _ in range(n):
        x = rnd.randrange(c.w)
        w = rnd.randint(*width)
        ln = rnd.randint(*length)
        c.rect(x, top, w, ln, col)
    return c


def _blots(c, rnd, n, col, size=(2, 6)):
    for _ in range(n):
        w, h = rnd.randint(*size), rnd.randint(*size)
        c.rect(rnd.randrange(c.w), rnd.randrange(c.h), w, h, col)
    return c


# ----------------------------------------------------------------------------- steel


def tread():
    """16 x 64: a tread's top, u along the run (16 texels = 0.25 m), v across the lane
    (64 = 1 m). Diamond plate in dark steel, a worn yellow nosing at u 0..2 (the edge the
    climber meets), rust at the ends."""
    rnd = _rng("tread")
    c = C(16, 64, "#2b2f36")
    for y in range(64):
        for x in range(3, 16):
            if (x + 2 * y) % 6 == 0 and y % 3 != 2:
                c.pixel(x, y, "#4a505a")
    c.rect(0, 0, 3, 64, "#c9a227")
    c.dither("#3a3226", 0.35, seed=4, region=(0, 0, 3, 64))
    for y in range(0, 64, 9):
        c.rect(0, y, 3, 2, "#1a1b1f")
    c.rect(15, 0, 1, 64, "#1a1c21")
    c.dither("#6a3a22", 0.5, seed=5, region=(0, 0, 16, 5))
    c.dither("#6a3a22", 0.5, seed=6, region=(0, 59, 16, 5))
    c.dither("#8a4a26", 0.12, seed=7, region=(3, 5, 12, 54))
    c.noise(0.12, seed=8)
    _blots(c, rnd, 3, (0.05, 0.05, 0.06, 0.6), (1, 3))
    return c


def plate():
    """32 x 32: landing checker plate at 64 a metre (0.5 m), worn, a rusty seam."""
    c = C(32, 32, "#2a2e35")
    for y in range(32):
        for x in range(32):
            if (x + 2 * y) % 6 == 0 and y % 3 != 2:
                c.pixel(x, y, "#4a505a")
    c.rect(0, 31, 32, 1, "#17181c")
    c.rect(31, 0, 1, 32, "#17181c")
    c.dither("#7a4426", 0.18, seed=12)
    c.dither("#111215", 0.08, seed=13)
    c.noise(0.12, seed=14)
    return c


def steel(base="#5e2a20", name="steel"):
    """32 x 32: painted steel (oxide red by default) with chips, rust blooms and grime."""
    rnd = _rng(name)
    c = C(32, 32, base)
    c.noise(0.10, seed=21)
    for _ in range(14):
        x, y = rnd.randrange(32), rnd.randrange(32)
        c.rect(x, y, rnd.randint(1, 3), rnd.randint(1, 2), "#8a4a26")
        c.pixel(x + 1, y + 1, "#3a2018")
    for _ in range(6):
        c.rect(rnd.randrange(32), rnd.randrange(32), 1, 1, "#b07a52")
    _streaks(c, rnd, 5, (0.06, 0.05, 0.05, 0.5), 0, (4, 14), (1, 1))
    return c


def mesh_wire():
    """16 x 16 with alpha: a diamond wire mesh (8 texel cells) for the railings' infill."""
    c = C(16, 16, (0.0, 0.0, 0.0, 0.0))
    for i in range(16):
        c.pixel(i, i, "#5a6068")
        c.pixel(15 - i, i, "#5a6068")
        c.pixel((i + 8) % 16, i, "#4a5058")
        c.pixel((23 - i) % 16, i, "#4a5058")
    return c


def corrugated():
    """32 x 32: a corrugated steel sheet, ribs every 4 texels, rust running down."""
    rnd = _rng("corr")
    c = C(32, 32, "#4a5058")
    for x in range(0, 32, 4):
        c.rect(x, 0, 1, 32, "#6a727c")
        c.rect(x + 2, 0, 1, 32, "#2e3238")
    _streaks(c, rnd, 8, "#6a3a22", 0, (6, 24), (1, 2))
    c.dither("#1a1c20", 0.1, seed=31)
    c.noise(0.1, seed=32)
    return c


# ----------------------------------------------------------------------------- concrete


def slab_top(seed=0):
    """64 x 64 at 32 a metre: the gallery walkway: worn square tiles of 8 texels (25 cm)
    with dark grout, stained, a few cracked and patched, wet dark patches."""
    rnd = _rng("slab%d" % seed)
    c = C(64, 64, "#4a4a4c")
    for ty in range(8):
        for tx in range(8):
            v = rnd.choice(["#4e4c4a", "#46474a", "#524f4a", "#3e4044", "#4a4a4c"])
            c.rect(tx * 8 + 1, ty * 8 + 1, 7, 7, v)
            if rnd.random() < 0.08:
                c.line(tx * 8 + 2, ty * 8 + 2, tx * 8 + 6, ty * 8 + 6, "#2a2b2e")
            if rnd.random() < 0.05:
                c.rect(tx * 8 + 1, ty * 8 + 1, 7, 7, "#5a5852")
    c.dither("#2a2b2e", 0.08, seed=41 + seed)
    _blots(c, rnd, 6, (0.12, 0.12, 0.14, 0.55), (4, 10))
    c.noise(0.08, seed=42 + seed)
    return c


def puddles(seed=0):
    """64 x 64 Non-Color mask for the walkway (white: standing water). With the walkway's
    world UVs, canvas rows 32 .. 48 lie along the gallery's open front, where the rain
    reaches; rows 0 .. 32 are under cover, nearly dry."""
    rnd = _rng("puddles%d" % seed)
    c = C(64, 64, "#000000")
    for _ in range(7):
        x, y = rnd.randrange(64), rnd.randint(34, 45)
        w, h = rnd.randint(5, 14), rnd.randint(2, 5)
        c.rect(x, y, w, h, "#ffffff")
        c.rect(x + 1, y - 1, w - 2, 1, "#ffffff")
        c.rect(x + 2, y + h, w - 3, 1, "#ffffff")
        c.rect(x - 64, y, w, h, "#ffffff")
    c.dither("#9a9a9a", 0.25, seed=91 + seed, region=(0, 44, 64, 5))
    for _ in range(3):
        x, y = rnd.randrange(60), rnd.randint(4, 30)
        c.rect(x, y, rnd.randint(2, 4), rnd.randint(1, 2), "#8a8a8a")
    return c


def concrete(seed=0, base="#3c3f47"):
    """64 x 64 at 32 a metre: cast concrete with formwork lines and drip streaks."""
    rnd = _rng("conc%d" % seed)
    c = C(64, 64, base)
    c.noise(0.12, seed=51 + seed)
    for y in (0, 21, 42):
        c.rect(0, y, 64, 1, "#2e3138")
    for x in (0, 32):
        c.rect(x, 0, 1, 64, "#33363d")
    _streaks(c, rnd, 14, (0.08, 0.08, 0.09, 0.55), 0, (8, 40), (1, 2))
    _streaks(c, rnd, 3, (0.30, 0.18, 0.10, 0.5), 0, (6, 20), (1, 1))
    c.dither("#26282e", 0.06, seed=52 + seed)
    return c


def fascia():
    """64 x 16 at 32 a metre: the gallery's front edge band: painted concrete, a chipped
    yellow-and-black hazard stripe low, a drip groove, stains."""
    rnd = _rng("fascia")
    c = C(64, 16, "#55585e")
    c.noise(0.1, seed=61)
    for x in range(0, 64, 8):
        c.rect(x, 12, 4, 3, "#b89a2a")
        c.rect(x + 4, 12, 4, 3, "#1c1c20")
    c.rect(0, 15, 64, 1, "#1a1b1f")
    c.rect(0, 0, 64, 1, "#6a6e76")
    _streaks(c, rnd, 10, (0.08, 0.08, 0.09, 0.6), 1, (3, 12), (1, 1))
    c.dither("#2a2c30", 0.12, seed=62, region=(0, 11, 64, 5))
    return c


# ----------------------------------------------------------------------------- walls


def _tiles(c, x, y, w, h, cols, rnd, size=2):
    for ty in range(y, y + h, size):
        for tx in range(x, x + w, size):
            c.rect(tx, ty, size, size, rnd.choice(cols))
    c.dither("#1e2024", 0.15, seed=rnd.randrange(999), region=(x, y, w, h))


def _flyer(c, rnd, x, y, w=None, h=None):
    w = w or rnd.randint(6, 10)
    h = h or rnd.randint(8, 12)
    paper = rnd.choice(["#c8c2b0", "#d8b84a", "#c86a7a", "#7ab0c8", "#e0e0d8"])
    c.rect(x, y, w, h, paper)
    ink = "#1a1a22"
    for r in range(y + 2, y + h - 1, 2):
        c.rect(x + 1, r, rnd.randint(2, w - 2), 1, ink)
    if rnd.random() < 0.5:
        c.rect(x + 1, y + 1, w - 2, 3, rnd.choice(["#ff2ec4", "#2a6bff", "#ff2a3a", "#39ff7a"]))
    c.dither("#5a5650", 0.2, seed=rnd.randrange(999), region=(x, y, w, h))


def _tag(c, rnd, x, y, col, n=6):
    """A scrawled graffiti tag: a few connected strokes."""
    px, py = x, y
    for _ in range(n):
        qx, qy = px + rnd.randint(1, 4), y + rnd.randint(-3, 3)
        c.line(px, py, qx, qy, col)
        px, py = qx, qy
    c.line(x, y + 4, px, y + 4, col)


def gallery_wall(level, openings, stencil=None):
    """256 x 96 at 32 a metre (8 m x 3 m, u from x 0.3, v from the gallery's floor - 0.2):
    a band of small worn tiles to 1 m, painted render above with grime and drip streaks,
    flyers and stickers, a few tags. `openings` [(x0, x1, z0, z1)] in metres from the
    texture's origin are left plain (doors and windows cover them). stencil: (text, column,
    row) of a big stencilled floor mark, painted last and worn."""
    rnd = _rng("gwall%d" % level)
    base = ["#8c9a92", "#7e8c86"][level % 2]
    c = C(256, 96, base)
    c.noise(0.035, seed=71 + level)
    tile_cols = [["#3f6a6a", "#4a7272", "#355e60", "#5a7a76"], ["#6a5a4a", "#7a6a56", "#5a4c40", "#806e5a"]][level % 2]
    _tiles(c, 0, 64, 256, 32, tile_cols, rnd)
    c.rect(0, 63, 256, 1, "#2a2c30")
    for _ in range(5):
        w, h = rnd.randint(12, 40), rnd.randint(6, 18)
        c.rect(rnd.randrange(250), rnd.randrange(40, 70), w, h, (0.25, 0.27, 0.24, 0.18))
    _streaks(c, rnd, 22, (0.12, 0.13, 0.14, 0.4), 0, (8, 44), (1, 2))
    for _ in range(4):
        x, y = rnd.randrange(250), rnd.randrange(8, 50)
        c.line(x, y, x + rnd.randint(-4, 4), y + rnd.randint(4, 10), "#4a524c")
    # grime near the floor and under the ceiling
    c.dither("#202226", 0.35, seed=73 + level, region=(0, 90, 256, 6))
    c.dither("#202226", 0.25, seed=74 + level, region=(0, 0, 256, 5))

    def clear(px, py, w, h):
        for x0, x1, z0, z1 in openings:
            a0, a1 = int(x0 * 32) - 2, int(x1 * 32) + 2
            b0, b1 = 96 - int(z1 * 32) - 2, 96 - int(z0 * 32) + 2
            if px < a1 and px + w > a0 and py < b1 and py + h > b0:
                return False
        return True

    n, tries = 0, 0
    while n < 7 and tries < 200:
        tries += 1
        x, y = rnd.randrange(250), rnd.randrange(20, 56)
        if clear(x, y, 10, 12):
            _flyer(c, rnd, x, y)
            n += 1
    n, tries = 0, 0
    while n < 3 and tries < 200:
        tries += 1
        x, y = rnd.randrange(240), rnd.randrange(52, 74)
        if clear(x, y - 4, 16, 10):
            _tag(c, rnd, x, y, rnd.choice(["#c83a8a", "#3ac8c8", "#e0e0e0", "#c8a83a"]))
            n += 1
    for _ in range(12):
        x, y = rnd.randrange(254), rnd.randrange(30, 70)
        if clear(x, y, 3, 3):
            c.rect(x, y, rnd.randint(2, 3), 2, rnd.choice(["#ff2ec4", "#19f6ff", "#ffe14a", "#e8f4ff", "#ff2a3a"]))
    if stencil:
        text, col, row = stencil
        w, h = pixel.text_size(text, scale=2)
        c.rect(col - 2, row - 2, w + 4, h + 4, base)
        c.text(text, col, row, "#d8b84a", scale=2)
        c.dither(base, 0.18, seed=75 + level, region=(col - 2, row - 2, w + 4, h + 4))
    return c


def ground_wall(openings):
    """256 x 128 at 32 a metre (8 m x 4 m from x 0.3, z 0): the residents' entrance wall:
    dark green-grey tiles to 1.2 m, grimy render above, layers of flyers, tags; the band
    z 3.0 .. 3.7 kept plain for the sign over the entrance."""
    rnd = _rng("gwall_ground")
    c = C(256, 128, "#5e6660")
    c.noise(0.08, seed=81)
    _tiles(c, 0, 90, 256, 38, ["#2f4a44", "#36524a", "#2a403c", "#3e5a52"], rnd, size=4)
    for x in range(0, 256, 4):
        c.rect(x, 90, 1, 38, (0.1, 0.12, 0.12, 0.5))
    c.rect(0, 89, 256, 1, "#1e2022")
    _streaks(c, rnd, 40, (0.1, 0.11, 0.12, 0.5), 0, (8, 50), (1, 2))
    c.dither("#1c1e20", 0.4, seed=82, region=(0, 120, 256, 8))

    def clear(px, py, w, h):
        if py < 128 - int(3.0 * 32) and py + h > 128 - int(3.75 * 32) and px + w > int(2.7 * 32) and px < int(5.5 * 32):
            return False
        for x0, x1, z0, z1 in openings:
            a0, a1 = int(x0 * 32) - 2, int(x1 * 32) + 2
            b0, b1 = 128 - int(z1 * 32) - 2, 128 - int(z0 * 32) + 2
            if px < a1 and px + w > a0 and py < b1 and py + h > b0:
                return False
        return True

    n, tries = 0, 0
    while n < 14 and tries < 400:
        tries += 1
        x, y = rnd.randrange(250), rnd.randrange(40, 86)
        if clear(x, y, 10, 12):
            _flyer(c, rnd, x, y)
            n += 1
    n, tries = 0, 0
    while n < 6 and tries < 300:
        tries += 1
        x, y = rnd.randrange(236), rnd.randrange(80, 112)
        if clear(x, y - 4, 18, 10):
            _tag(c, rnd, x, y, rnd.choice(["#d63aa0", "#30d0d8", "#e8e8e8", "#e0b030", "#8ad040"]), n=8)
            n += 1
    return c


# ----------------------------------------------------------------------------- doors


DOOR_PAINTS = ("#7a2a2a", "#2f5a5a", "#c8c0a8", "#26304a", "#4a5a2a", "#2a2a2e", "#8a5a2a", "#5a3a5a")


def door(number, paint, rnd, stickers=3, notice=False, wear=0.2):
    """32 x 72 (0.9 m x 2.1 m, spanning the door's front once): a painted steel door with
    two panels, a kick plate, a lever handle on the right, the peephole, a brass number
    plate, a mail slot, stickers and scuffs."""
    c = C(32, 72, paint)
    c.noise(0.06, seed=rnd.randrange(9999))
    dark = (0.0, 0.0, 0.0, 0.35)
    light = (1.0, 1.0, 1.0, 0.12)
    c.rect(0, 0, 32, 72, (0.05, 0.05, 0.06, 1.0), outline=True)
    c.rect(4, 6, 24, 24, dark, outline=True)
    c.rect(5, 7, 22, 22, light, outline=True)
    c.rect(4, 36, 24, 26, dark, outline=True)
    c.rect(5, 37, 22, 24, light, outline=True)
    c.rect(1, 63, 30, 8, "#6a6e74")
    c.rect(1, 63, 30, 1, "#8a8e94")
    c.dither("#3a3226", 0.3, seed=rnd.randrange(999), region=(1, 63, 30, 8))
    # lever handle and lock
    c.rect(25, 33, 2, 6, "#2a2a2c")
    c.rect(21, 34, 6, 2, "#b8b4a8")
    c.rect(25, 41, 2, 2, "#c8b070")
    # peephole: a dark lens in a bright ring
    c.rect(15, 15, 3, 3, "#b8b4a8")
    c.pixel(16, 16, "#05060a")
    # number plate
    s = str(number)
    tw, th = pixel.text_size(s)
    c.rect(16 - tw // 2 - 2, 2, tw + 4, th + 2, "#a8862a")
    c.text(s, 16 - tw // 2, 3, "#1a1206")
    # mail slot
    c.rect(10, 46, 12, 2, "#1a1a1c")
    c.rect(10, 45, 12, 1, "#9a9a9a")
    for _ in range(stickers):
        x, y = rnd.randrange(3, 26), rnd.randrange(30, 60)
        col = rnd.choice(["#ff2ec4", "#19f6ff", "#ffe14a", "#e8f4ff", "#39ff7a", "#ff7a1a"])
        w, h = rnd.randint(2, 4), rnd.randint(2, 4)
        c.rect(x, y, w, h, col)
        c.pixel(x + 1, y + 1, "#1a1a22")
    if notice:
        c.rect(7, 18, 10, 12, "#e8e4d8")
        for r in range(20, 29, 2):
            c.rect(8, r, rnd.randint(4, 8), 1, "#3a3a44")
        c.rect(7, 18, 2, 1, "#c8c070")
        c.rect(15, 18, 2, 1, "#c8c070")
    # scuffs and wear
    c.dither("#9a8a7a", wear * 0.3, seed=rnd.randrange(999), region=(1, 50, 30, 13))
    c.dither((0.05, 0.05, 0.05, 1.0), wear * 0.2, seed=rnd.randrange(999))
    return c


def door_side():
    """8 x 8: the door leaf's edges, dark steel."""
    return C(8, 8, "#202226").noise(0.1, seed=91)


def frame():
    """16 x 16: a door or window frame: dark painted steel with rust."""
    c = C(16, 16, "#2c2e33")
    c.dither("#6a3a22", 0.15, seed=95)
    c.noise(0.1, seed=96)
    return c


def window_glow(kind, rnd):
    """32 x 24: behind a small frosted window: 'warm' (a kitchen: a lamp's glow, bottles and
    a dish rack as shadows), 'blue' (a screen's light, a person's shadow), 'dim' (blinds,
    a faint glow) or 'dark'."""
    if kind == "warm":
        c = C(32, 24, "#ffb36b")
        c.gradient("#ffd29a", "#c8702a")
        for x in range(3, 29, 4):
            h = rnd.randint(4, 9)
            c.rect(x, 24 - h - 3, 2, h, "#5a3010")
            c.rect(x, 24 - h - 4, 1, 1, "#5a3010")
        c.rect(0, 21, 32, 3, "#3a2210")
        c.rect(20, 3, 9, 8, (0.35, 0.2, 0.1, 0.6))
    elif kind == "blue":
        c = C(32, 24, "#3a6aa8")
        c.gradient("#5a8ac8", "#1a2a5a")
        c.rect(10, 6, 9, 14, (0.06, 0.08, 0.16, 0.85))
        c.rect(12, 3, 5, 5, (0.06, 0.08, 0.16, 0.85))
        c.dither("#8ab0e8", 0.08, seed=rnd.randrange(999))
    elif kind == "dim":
        c = C(32, 24, "#6a4a30")
        for y in range(0, 24, 3):
            c.rect(0, y, 32, 1, "#2a1a10")
    else:
        c = C(32, 24, "#0a0c12")
        c.dither("#141822", 0.3, seed=rnd.randrange(999))
    # frosted glass: a mottled veil
    c.dither((0.9, 0.9, 0.95, 0.25), 0.2, seed=rnd.randrange(999))
    c.rect(0, 0, 32, 24, "#141518", outline=True)
    c.rect(15, 0, 2, 24, "#141518")
    return c


def mat_design(rnd, word):
    """24 x 16: a doormat (0.6 x 0.4 m): coir or rubber, a border, a word or a pattern."""
    base = rnd.choice(["#6a4a2a", "#2a2a2e", "#4a2a3a", "#2a3a4a", "#5a5a2a"])
    c = C(24, 16, base)
    c.noise(0.15, seed=rnd.randrange(999))
    c.rect(1, 1, 22, 14, rnd.choice(["#c8a86a", "#c84a4a", "#6ac8c8", "#e0e0d0"]), outline=True)
    if word:
        tw, th = pixel.text_size(word)
        c.text(word, 12 - tw // 2, 8 - th // 2, "#e0d8c0")
    else:
        for y in range(3, 13, 3):
            for x in range(3, 21, 3):
                c.pixel(x, y, "#e0d8c0")
    c.dither("#1a1a1a", 0.15, seed=rnd.randrange(999))
    return c


def intercom(rnd):
    """8 x 12: an intercom: a speaker grille, a call button, a name card."""
    c = C(8, 12, "#b8b8b0")
    c.noise(0.08, seed=rnd.randrange(999))
    for y in range(1, 5):
        c.rect(1, y * 1 + y // 2, 6, 1, "#3a3a3a")
    c.rect(2, 7, 4, 2, "#e8e4d8")
    c.rect(3, 9, 2, 2, "#ff8a2a")
    c.rect(0, 0, 8, 12, "#5a5a56", outline=True)
    return c


def aircon():
    """32 x 16 (0.7 x 0.35 m): an air-conditioner's front: a fan grille, slats, a name plate,
    rust runs from its feet."""
    rnd = _rng("aircon")
    c = C(32, 16, "#b8b8b0")
    c.noise(0.06, seed=141)
    c.rect(0, 0, 32, 16, "#6a6a66", outline=True)
    for y in range(3, 14, 2):
        c.rect(2, y, 15, 1, "#4a4a48")
    for y in range(2, 14):
        for x in range(19, 31):
            dx, dy = x - 24.5, y - 7.5
            r2 = dx * dx + dy * dy
            if r2 < 30:
                c.pixel(x, y, "#2a2a2a" if (x + y) % 2 else "#5a5a58")
    c.rect(3, 1, 6, 1, "#2a6bff")
    _streaks(c, rnd, 4, "#7a4a2a", 10, (2, 6), (1, 1))
    return c


def washer():
    """32 x 32 (0.6 x 0.6 m faces, fit): a top-loading washing machine left outside: an
    off-white cabinet, a control strip with a lit display, a detergent stain, rust at the foot."""
    rnd = _rng("washer")
    c = C(32, 32, "#d8d8d0")
    c.noise(0.05, seed=151)
    c.rect(0, 0, 32, 6, "#b8bcc0")
    c.rect(2, 2, 6, 2, "#39ff7a")
    for x in (12, 16, 20, 24):
        c.rect(x, 2, 2, 2, "#5a5e64")
    c.rect(0, 6, 32, 1, "#8a8e90")
    c.rect(0, 29, 32, 3, "#6a6e70")
    c.dither("#7a4a2a", 0.4, seed=152, region=(0, 27, 32, 5))
    c.rect(20, 14, 6, 8, (0.55, 0.65, 0.85, 0.35))
    _streaks(c, rnd, 3, (0.4, 0.4, 0.38, 0.4), 7, (3, 10), (1, 1))
    c.rect(0, 0, 32, 32, "#8a8e90", outline=True)
    return c


def blind():
    """32 x 32 (1 m, world UVs at 32 a metre): a bamboo roll blind, slats with the cords."""
    c = C(32, 32, "#a08850")
    for y in range(0, 32, 2):
        c.rect(0, y, 32, 1, "#7a6438")
    for x in (5, 26):
        c.rect(x, 0, 1, 32, "#3a2a18")
    c.noise(0.1, seed=161)
    c.dither("#5a4a2a", 0.08, seed=162)
    return c


def tarp():
    """32 x 32 (1 m): a blue plastic tarp, creased, its eyelets, faded and dirty."""
    rnd = _rng("tarp")
    c = C(32, 32, "#2a5aa8")
    for _ in range(6):
        x = rnd.randrange(32)
        c.line(x, 0, x + rnd.randint(-6, 6), 31, "#1e4a8a")
    c.dither("#4a7ac8", 0.08, seed=171)
    for x in range(2, 32, 8):
        c.rect(x, 1, 2, 2, "#c8c8c8")
    _streaks(c, rnd, 6, (0.1, 0.12, 0.14, 0.4), 0, (6, 26), (1, 2))
    return c


def meter(rnd):
    """16 x 24: a utility meter cabinet with a small window on the dials and warning stickers."""
    c = C(16, 24, "#7a7e84")
    c.noise(0.1, seed=rnd.randrange(999))
    c.rect(0, 0, 16, 24, "#3a3c40", outline=True)
    c.rect(3, 4, 10, 6, "#1a2428")
    c.rect(4, 5, 8, 2, "#8ad0a0")
    c.rect(4, 13, 8, 6, "#d8c020")
    c.text("!", 6, 12, "#1a1a1a")
    c.rect(13, 11, 2, 3, "#2a2a2a")
    c.dither("#6a3a22", 0.15, seed=rnd.randrange(999))
    return c


# ----------------------------------------------------------------------------- entrance


def mailboxes():
    """64 x 48 (1.6 x 1.2 m): a bank of 4 x 4 battered steel boxes, each with a number,
    a slot and a name label; dented, stickered, one forced open, flyers stuffed in."""
    rnd = _rng("mailboxes")
    c = C(64, 48, "#6a7078")
    c.noise(0.1, seed=101)
    for r in range(4):
        for k in range(4):
            x, y = k * 16, r * 12
            c.rect(x, y, 16, 12, "#2a2c30", outline=True)
            c.rect(x + 1, y + 1, 14, 1, "#8a9098")
            c.rect(x + 3, y + 3, 10, 1, "#141518")
            c.rect(x + 2, y + 6, 8, 4, "#e0dcd0")
            c.rect(x + 3, y + 7, rnd.randint(3, 6), 1, "#3a3a44")
            c.rect(x + 3, y + 9, rnd.randint(2, 5), 1, "#5a5a64")
            c.pixel(x + 12, y + 7, "#c8a03a")
            if rnd.random() < 0.3:
                c.rect(x + 4, y + 2, 8, 2, rnd.choice(["#d8b84a", "#c86a7a", "#e8e8e0"]))
            if rnd.random() < 0.3:
                c.rect(x + rnd.randrange(12), y + rnd.randrange(9), 2, 2, rnd.choice(["#ff2ec4", "#19f6ff", "#ffe14a"]))
    # the forced one: dark and bent open
    c.rect(33, 25, 14, 10, "#0c0d10")
    c.line(33, 25, 46, 34, "#8a9098")
    c.dither("#6a3a22", 0.12, seed=102)
    c.dither("#1a1a1e", 0.1, seed=103)
    return c


def buzzer():
    """12 x 24: the residents' buzzer panel: a lit display, a grid of call buttons, a grille."""
    c = C(12, 24, "#9a9ea4")
    c.noise(0.08, seed=111)
    c.rect(0, 0, 12, 24, "#3a3c40", outline=True)
    c.rect(2, 2, 8, 4, "#0a2a1a")
    c.rect(3, 3, 5, 1, "#39ff7a")
    for r in range(4):
        for k in range(3):
            c.rect(2 + k * 3, 8 + r * 3, 2, 2, "#2a2c30")
    c.pixel(5, 11, "#ff7a1a")
    for y in range(21, 23):
        c.rect(3, y, 6, 1, "#2a2a2a")
    return c


def lobby():
    """64 x 96 (1.3 m x 2.9 m behind the lobby door, emissive): a cold-lit lobby: a tiled
    floor in perspective, an inner stair going up, a notice board, a potted palm, a lift door."""
    rnd = _rng("lobby")
    c = C(64, 96, "#9aa8b0")
    c.gradient("#c8d8e0", "#7a8a94", (0, 0, 64, 60))
    for y in range(60, 96):
        for x in range(64):
            c.pixel(x, y, "#5a6266" if ((x // 6) + (y // 4)) % 2 else "#7a8288")
    c.rect(0, 59, 64, 1, "#2a3034")
    # the inner stair, rising to the right
    for i in range(8):
        c.rect(36 + i * 3, 52 - i * 5, 28 - i * 3, 5, "#6a7278")
        c.rect(36 + i * 3, 52 - i * 5, 28 - i * 3, 1, "#a8b4ba")
    # lift door
    c.rect(4, 22, 16, 38, "#8a9298")
    c.rect(11, 22, 1, 38, "#3a4246")
    c.rect(22, 30, 2, 3, "#ffb36b")
    # notice board
    c.rect(24, 14, 10, 12, "#6a4a2a")
    for _ in range(5):
        c.rect(25 + rnd.randrange(7), 15 + rnd.randrange(9), 3, 3, rnd.choice(["#e8e4d8", "#d8b84a", "#c86a7a"]))
    # potted palm
    c.rect(26, 52, 6, 8, "#5a3a2a")
    for k in range(6):
        c.line(29, 52, 23 + k * 2, 38 + (k % 3) * 2, "#2a5a32")
    # ceiling tube's glare
    c.rect(10, 1, 40, 2, "#f0fbff")
    return c


def utility_door():
    """32 x 72 (0.85 x 2.0 m): a grey steel service door with a hazard sign, a vent grille and
    a padlocked hasp."""
    rnd = _rng("utility")
    c = C(32, 72, "#5a6068")
    c.noise(0.08, seed=121)
    c.rect(0, 0, 32, 72, "#2a2c30", outline=True)
    c.rect(9, 10, 14, 12, "#e0c020")
    c.rect(10, 11, 12, 10, "#1a1a1a", outline=True)
    c.line(16, 12, 13, 17, "#1a1a1a")
    c.line(13, 17, 18, 17, "#1a1a1a")
    c.line(18, 17, 15, 20, "#1a1a1a")
    c.text("KEEP", 5, 26, "#e8e8e0")
    c.text("OUT", 8, 35, "#e8e8e0")
    for y in range(52, 64, 2):
        c.rect(6, y, 20, 1, "#2a2c30")
    c.rect(24, 36, 3, 5, "#b8b0a0")
    _streaks(c, rnd, 8, "#6a3a22", 0, (4, 20), (1, 1))
    return c


def cardboard(rnd):
    """16 x 16 at 64 a metre: cardboard with packing tape and a shipping label."""
    c = C(16, 16, "#a07a4a")
    c.noise(0.1, seed=rnd.randrange(999))
    c.rect(7, 0, 2, 16, "#c8b088")
    c.rect(2, 3, 5, 4, "#e8e4d8")
    c.rect(3, 4, 3, 1, "#2a2a2a")
    c.rect(3, 6, 2, 1, "#2a2a2a")
    return c


def cloth(rnd, kind):
    """16 x 16 cloth: 'stripes', 'check', 'plain' or 'dots', in a random cloth colour pair."""
    pairs = [("#c84a4a", "#e8e0d0"), ("#2a4a8a", "#d8d8dc"), ("#e0c040", "#3a3a3a"), ("#3a8a6a", "#d8e8d8"),
             ("#d86a9a", "#f0e0e8"), ("#4a4c55", "#8a8c95"), ("#e8e8e8", "#b8c8d8")]
    a, b = rnd.choice(pairs)
    c = C(16, 16, a)
    if kind == "stripes":
        for y in range(0, 16, 4):
            c.rect(0, y, 16, 2, b)
    elif kind == "check":
        for y in range(16):
            for x in range(16):
                if (x // 4 + y // 4) % 2:
                    c.pixel(x, y, b)
    elif kind == "dots":
        for y in range(1, 16, 4):
            for x in range(1 + (y // 4) % 2 * 2, 16, 4):
                c.pixel(x, y, b)
    c.noise(0.08, seed=rnd.randrange(999))
    return c


def shirt(rnd, kind=None):
    """16 x 20 with alpha: laundry on a hanger: a T-shirt, a towel, trousers or a dress,
    in a random cloth; transparent around it."""
    import numpy as np
    cl = cloth(rnd, rnd.choice(["stripes", "plain", "check", "dots"]))
    kind = kind or rnd.choice(["tshirt", "towel", "trousers", "dress"])
    mask = np.zeros((20, 16), bool)
    if kind == "tshirt":
        mask[1:6, 0:16] = True
        mask[5:19, 3:13] = True
        mask[1:3, 6:10] = False
        mask[5:7, 0:2] = False
        mask[5:7, 14:16] = False
    elif kind == "towel":
        mask[1:18, 1:15] = True
    elif kind == "trousers":
        mask[1:5, 3:13] = True
        mask[5:20, 3:8] = True
        mask[5:20, 9:13] = True
    else:
        for y in range(1, 20):
            half = 3 + (y * 5) // 19
            mask[y, 8 - half:8 + half] = True
        mask[1:3, 6:10] = False
    c = C(16, 20, (0.0, 0.0, 0.0, 0.0))
    tiled = np.concatenate([cl.a, cl.a[:4]], axis=0)
    c.a[mask] = tiled[mask]
    if kind == "towel":
        c.rect(1, 13, 14, 2, (1.0, 1.0, 1.0, 0.5))
    # a darker fold down the middle
    fold = mask.copy()
    fold[:, :7] = False
    fold[:, 9:] = False
    c.a[fold, :3] *= 0.82
    return c


def leaf(rnd):
    """16 x 16: leaves, mid and dark greens with a few yellow tips."""
    c = C(16, 16, "#2a5a32")
    c.dither("#3a7a3e", 0.4, seed=rnd.randrange(999))
    c.dither("#1a3a22", 0.25, seed=rnd.randrange(999))
    c.dither("#8a9a3a", 0.05, seed=rnd.randrange(999))
    return c


def pot(rnd):
    """8 x 8: a terracotta or plastic pot."""
    base = rnd.choice(["#8a4a2a", "#6a3a22", "#3a5a8a", "#c8c0b0", "#2a2a2e"])
    c = C(8, 8, base)
    c.rect(0, 0, 8, 2, (1.0, 1.0, 1.0, 0.15))
    c.noise(0.12, seed=rnd.randrange(999))
    return c


def rubber(rnd, base):
    """8 x 8: shoe or small-prop material: a colour with a pale sole line."""
    c = C(8, 8, base)
    c.rect(0, 6, 8, 2, "#d8d4c8")
    c.noise(0.1, seed=rnd.randrange(999))
    return c


def bike_paint(base):
    """8 x 8: bicycle frame paint with chips."""
    c = C(8, 8, base)
    c.dither("#1a1a1a", 0.15, seed=131)
    c.noise(0.1, seed=132)
    return c


def lamp_lens(col="#ffe2b8"):
    """8 x 8: a lamp's lens: bright, with the cage's bars across it (emissive)."""
    c = C(8, 8, col)
    for x in (2, 5):
        c.rect(x, 0, 1, 8, (0.1, 0.1, 0.1, 1.0))
    c.rect(0, 4, 8, 1, (0.1, 0.1, 0.1, 1.0))
    return c


def sticker_sheet(rnd):
    """16 x 16: a little square sticker or tag: an invented logo (a glyph in a colour)."""
    bg = rnd.choice(["#ff2ec4", "#19f6ff", "#ffe14a", "#e8f4ff", "#1c1c22", "#39ff7a"])
    fg = "#1c1c22" if bg != "#1c1c22" else "#ff2ec4"
    c = C(16, 16, bg)
    ch = rnd.choice(font.KANA_CHARS + "AXZ7")
    c.text(ch, 5, 4, fg)
    c.rect(0, 0, 16, 16, fg, outline=True)
    return c

