"""The building's pixel textures, drawn with `core.pixel.Canvas` (no Blender needed).

Architecture is drawn at the texel density (32 texels a metre): a facade band texture of
256 x 96 is 8 m x 3 m, one floor high, its bottom row on the floor's slab line.
"""
import numpy as np

from cpb.core import font, palette, pixel
from cpb.core.pixel import Canvas


def rgb(c):
    return np.array(pixel.color(c)[:3], np.float32)


def shade(c, k):
    r, g, b = pixel.color(c)[:3]
    return (min(1.0, r * k), min(1.0, g * k), min(1.0, b * k))


def blend(cv, x0, y0, x1, y1, c, alpha):
    """Blend colour c over a clipped region with alpha (scalar or an array of the region's shape)."""
    x0, y0 = max(0, int(x0)), max(0, int(y0))
    x1, y1 = min(cv.w, int(x1)), min(cv.h, int(y1))
    if x1 <= x0 or y1 <= y0:
        return cv
    reg = cv.a[y0:y1, x0:x1, :3]
    a = np.asarray(alpha, np.float32)
    if a.ndim == 2:
        a = a[..., None]
    reg[...] = reg * (1 - a) + rgb(c) * a
    return cv


def streaks(cv, rng, n, c="stain", alpha=0.45, top=(0, 10), length=(10, 60), width=(1, 3), region=None):
    """Grime streaks running down from near the top of a region, fading as they go."""
    rx, ry, rw, rh = region or (0, 0, cv.w, cv.h)
    for _ in range(n):
        x = rx + int(rng.integers(0, max(1, rw)))
        y = ry + int(rng.integers(top[0], max(top[0] + 1, top[1])))
        ln = int(rng.integers(length[0], max(length[0] + 1, length[1])))
        w = int(rng.integers(width[0], width[1] + 1))
        a0 = alpha * (0.6 + 0.4 * rng.random())
        for k in range(ln):
            yy = y + k
            if yy >= ry + rh:
                break
            fade = a0 * (1 - k / ln) ** 1.3
            jit = 1 if rng.random() < 0.08 else 0
            blend(cv, x + jit, yy, x + jit + w, yy + 1, c, fade)
    return cv


def speckle(cv, rng, c, density, region=None):
    """Random single texels of a colour."""
    return cv.dither(c, density, seed=int(rng.integers(1 << 30)), region=region)


def mottle(cv, rng, amount=0.12, cell=4):
    """Low-frequency brightness variation in blocks of `cell` texels."""
    h, w = cv.h, cv.w
    gh, gw = h // cell + 1, w // cell + 1
    f = 1.0 + amount * (2 * rng.random((gh, gw)).astype(np.float32) - 1)
    f = np.repeat(np.repeat(f, cell, 0), cell, 1)[:h, :w]
    cv.a[..., :3] = np.clip(cv.a[..., :3] * f[..., None], 0, 1)
    return cv


def crack(cv, rng, x, y, steps, c="stain"):
    """A random-walk crack line."""
    for _ in range(steps):
        cv.pixel(x, y, c)
        x += int(rng.integers(-1, 2))
        y += 1 if rng.random() < 0.7 else 0
        if rng.random() < 0.3:
            x += int(rng.choice((-1, 1)))
    return cv


# ----------------------------------------------------------------------------- facade bands

def _slab_band(cv, rng, base):
    """The floor's slab line at the bottom of a band texture: 11 rows (0.34 m)."""
    h = cv.h
    cv.rect(0, h - 11, cv.w, 11, shade(base, 0.85))
    cv.rect(0, h - 11, cv.w, 1, shade(base, 0.55))
    cv.rect(0, h - 1, cv.w, 1, shade(base, 0.6))
    cv.noise(0.12, seed=int(rng.integers(1 << 30)), region=(0, h - 11, cv.w, 11))
    streaks(cv, rng, 22, "stain", 0.5, top=(h - 10, h - 9), length=(3, 10), region=(0, h - 11, cv.w, 11))
    for x in range(int(rng.integers(0, 20)), cv.w, 64):
        cv.rect(x, h - 7, 2, 2, shade(base, 0.5))
    return cv


def facade_tile(seed):
    """Small glazed tiles, faded teal, with missing ones and grime: 256 x 96."""
    rng = np.random.default_rng(seed)
    w, h = 256, 96
    cv = Canvas(w, h, "#202a2c")
    yy, xx = np.mgrid[0:h, 0:w]
    tx, ty = xx // 4, yy // 3
    tone = rng.normal(0, 0.06, (h // 3 + 1, w // 4 + 1)).astype(np.float32)
    base = rgb("#33494b")
    alt = rgb("#3e5650")
    pick = rng.random((h // 3 + 1, w // 4 + 1)) < 0.18
    col = np.where(pick[ty, tx][..., None], alt, base) * (1 + tone[ty, tx][..., None])
    grout = (xx % 4 == 3) | (yy % 3 == 2)
    cv.a[..., :3] = np.where(grout[..., None], rgb("#222b2d"), np.clip(col, 0, 1))
    # a highlight texel on each tile's top-left, glazed
    hl = (xx % 4 == 0) & (yy % 3 == 0) & (rng.random((h, w)) < 0.35)
    cv.a[hl, :3] = np.clip(cv.a[hl, :3] * 1.25, 0, 1)
    # missing tiles
    for _ in range(40):
        x, y = int(rng.integers(0, w // 4)) * 4, int(rng.integers(0, (h - 12) // 3)) * 3
        cv.rect(x, y, 4 * int(rng.integers(1, 4)), 3 * int(rng.integers(1, 3)), "#24211f")
        speckle(cv, rng, "#3a3530", 0.3, region=(x, y, 8, 6))
    streaks(cv, rng, 50, "#121518", 0.55, top=(0, 60), length=(8, 50))
    streaks(cv, rng, 10, "rust", 0.35, top=(0, 40), length=(10, 40), width=(1, 2))
    _slab_band(cv, rng, "concrete")
    return cv


def facade_plaster(seed):
    """Painted plaster, dusty plum, cracked and spalled to brick: 256 x 96."""
    rng = np.random.default_rng(seed)
    w, h = 256, 96
    cv = Canvas(w, h, "#43373f")
    mottle(cv, rng, 0.14, 6)
    cv.noise(0.06, seed=int(rng.integers(1 << 30)))
    # spalled patches showing brick
    br = brick(int(rng.integers(1 << 30)), 64, 32)
    for _ in range(7):
        pw, ph = int(rng.integers(8, 22)), int(rng.integers(5, 14))
        x, y = int(rng.integers(0, w - pw)), int(rng.integers(0, h - 12 - ph))
        yy, xx = np.mgrid[0:ph, 0:pw]
        m = ((xx - pw / 2) / (pw / 2)) ** 2 + ((yy - ph / 2) / (ph / 2)) ** 2 < 1 - 0.3 * rng.random((ph, pw))
        patch = br.a[:ph, :pw].copy()
        reg = cv.a[y:y + ph, x:x + pw]
        reg[m] = patch[m]
        edge = np.zeros_like(m)
        edge[1:, :] |= m[:-1, :] & ~m[1:, :]
        reg[edge, :3] = rgb("#5e5058")
    for _ in range(16):
        crack(cv, rng, int(rng.integers(0, w)), int(rng.integers(0, h - 30)), int(rng.integers(6, 26)), "#241c22")
    streaks(cv, rng, 45, "#17121a", 0.5, top=(0, 70), length=(10, 55), width=(1, 3))
    _slab_band(cv, rng, "concrete_dark")
    return cv


def facade_panel(seed):
    """Precast concrete panels 2 m wide with joints, bolts and streaks: 256 x 96."""
    rng = np.random.default_rng(seed)
    w, h = 256, 96
    cv = Canvas(w, h, "concrete")
    for i in range(4):
        cv.rect(i * 64, 0, 64, h, shade("concrete", 0.88 + 0.22 * rng.random()))
    mottle(cv, rng, 0.08, 5)
    cv.noise(0.07, seed=int(rng.integers(1 << 30)))
    for i in range(4):
        x = i * 64
        cv.rect(x, 0, 1, h, "#1c1e24")
        cv.rect(x + 1, 0, 1, h, shade("concrete", 1.15))
        for by in (6, 44, 78):
            cv.rect(x + 4, by, 2, 2, "#23252c").rect(x + 58, by, 2, 2, "#23252c")
    cv.rect(0, 46, w, 1, "#22242b")
    streaks(cv, rng, 40, "#15161b", 0.55, top=(0, 50), length=(10, 60), width=(1, 4))
    streaks(cv, rng, 8, "rust", 0.4, top=(2, 8), length=(10, 30), width=(1, 1))
    _slab_band(cv, rng, "concrete")
    return cv


def brick(seed, w=64, h=64, base="brick"):
    """Brick courses (8 x 3 texels a brick) with mortar."""
    rng = np.random.default_rng(seed)
    cv = Canvas(w, h, "mortar")
    yy, xx = np.mgrid[0:h, 0:w]
    row = yy // 3
    off = (row % 2) * 4
    bx = (xx + off) // 8
    tone = rng.normal(0, 0.12, (h // 3 + 1, w // 8 + 2)).astype(np.float32)
    col = rgb(base) * (1 + tone[row, bx][..., None])
    mortar = (yy % 3 == 2) | ((xx + off) % 8 == 7)
    cv.a[..., :3] = np.where(mortar[..., None], rgb("#221d1f"), np.clip(col, 0, 1))
    streaks(cv, rng, w // 4, "#140f10", 0.4, top=(0, h // 2), length=(6, h // 2))
    return cv


def side_wall(seed):
    """The building's side and back walls: dark brick with soot."""
    cv = brick(seed, 128, 96, "#4a2626")
    rng = np.random.default_rng(seed + 1)
    blend(cv, 0, 0, 128, 96, "#0d0b10", np.linspace(0.1, 0.45, 96)[:, None] * np.ones((1, 128)))
    return cv


def mural(seed):
    """A faded ghost sign painted long ago on the wall the hologram floats over: 160 x 128
    (5 m x 4 m), dark and low in contrast so the hologram reads in front."""
    rng = np.random.default_rng(seed)
    cv = facade_plaster(seed + 3).copy()
    big = Canvas(160, 128, "#43373f")
    big.stamp(cv.a[:96, :160], 0, 0, use_alpha=False)
    big.stamp(cv.a[:32, :160], 0, 96, use_alpha=False)
    ghost = Canvas(160, 128, (0, 0, 0, 0))
    ghost.rect(8, 10, 144, 108, (0.55, 0.42, 0.30, 1.0))
    ghost.rect(12, 14, 136, 100, (0.30, 0.20, 0.22, 1.0))
    ghost.text("HOTEL", 22, 22, (0.70, 0.62, 0.45), scale=4, spacing=1)
    ghost.text("KOBAYASHI", 22, 62, (0.62, 0.55, 0.42), scale=2)
    ghost.text("ROOMS BY THE HOUR", 22, 86, (0.62, 0.55, 0.42), scale=1)
    ghost.text(font.KANA_CHARS[3:9], 22, 100, (0.62, 0.55, 0.42), scale=1)
    fade = 0.13 * (rng.random((128, 160)) > 0.4)
    m = ghost.a[..., 3] > 0
    a = np.where(m, fade, 0.0).astype(np.float32)
    big.a[..., :3] = big.a[..., :3] * (1 - a[..., None]) + ghost.a[..., :3] * a[..., None]
    streaks(big, rng, 30, "#15111a", 0.5, top=(0, 40), length=(20, 90), width=(1, 3))
    # a fresh dark rectangle where the projector's bracket was fitted
    big.rect(74, 0, 12, 6, "#2a2228")
    return big


def slab_edge(seed):
    """The band over the ground floor: 256 x 16 (8 m x 0.5 m)."""
    rng = np.random.default_rng(seed)
    cv = Canvas(256, 16, "concrete_dark")
    cv.noise(0.1, seed=seed)
    cv.rect(0, 0, 256, 1, shade("concrete", 1.2))
    cv.rect(0, 2, 256, 1, "#1a1b20")
    cv.rect(0, 15, 256, 1, "#121317")
    streaks(cv, rng, 40, "#101116", 0.6, top=(3, 6), length=(3, 12))
    streaks(cv, rng, 10, "rust", 0.5, top=(3, 6), length=(4, 12), width=(1, 1))
    for x in range(10, 256, 40):
        cv.rect(x, 7, 2, 2, "steel_dark")
    return cv


def cornice(seed):
    """Cornice: a lip, dentils, soot: 64 x 32 (2 m x 1 m)."""
    rng = np.random.default_rng(seed)
    cv = Canvas(64, 32, "concrete_light")
    cv.noise(0.1, seed=seed)
    cv.rect(0, 0, 64, 2, shade("concrete_light", 1.2))
    cv.rect(0, 9, 64, 1, "#2a2c33")
    for x in range(0, 64, 6):
        cv.rect(x, 12, 4, 6, shade("concrete_light", 1.08)).rect(x + 4, 12, 2, 6, "#24262c")
    cv.rect(0, 18, 64, 1, "#24262c")
    streaks(cv, rng, 18, "#17181d", 0.6, top=(18, 20), length=(4, 13))
    return cv


def coping(seed):
    rng = np.random.default_rng(seed)
    cv = Canvas(64, 16, "concrete")
    cv.noise(0.12, seed=seed)
    for x in range(0, 64, 16):
        cv.rect(x, 0, 1, 16, "#1f2026")
    speckle(cv, rng, "#55585f", 0.08)
    return cv


def pier(seed):
    """Ground-floor piers: dark stone cladding, scuffed and grimy at the foot: 32 x 128."""
    rng = np.random.default_rng(seed)
    cv = Canvas(32, 128, "#2a2a31")
    for y in range(0, 128, 16):
        cv.rect(0, y, 32, 16, shade("#2a2a31", 0.85 + 0.3 * rng.random()))
        cv.rect(0, y, 32, 1, "#16161b")
    cv.rect(0, 0, 1, 128, "#16161b").rect(16, 0, 1, 128, "#16161b")
    cv.noise(0.1, seed=seed)
    speckle(cv, rng, "#46464f", 0.05)
    blend(cv, 0, 100, 32, 128, "#0e0d10", np.linspace(0.0, 0.6, 28)[:, None] * np.ones((1, 32)))
    streaks(cv, rng, 8, "#101014", 0.5, top=(0, 60), length=(10, 50))
    return cv


def roof(seed):
    """Tar membrane in strips with patches, gravel and puddle-dark hollows: 128 x 128.
    Returns (colour, roughness mask)."""
    rng = np.random.default_rng(seed)
    cv = Canvas(128, 128, "#1d1e22")
    for y in range(0, 128, 32):
        cv.rect(0, y, 128, 32, shade("#1d1e22", 0.85 + 0.3 * rng.random()))
        cv.rect(0, y, 128, 1, "#2c2d33")
    cv.noise(0.15, seed=seed)
    speckle(cv, rng, "#3b3c42", 0.06)
    speckle(cv, rng, "#101114", 0.06)
    for _ in range(9):
        pw, ph = int(rng.integers(8, 24)), int(rng.integers(6, 18))
        x, y = int(rng.integers(0, 128 - pw)), int(rng.integers(0, 128 - ph))
        cv.rect(x, y, pw, ph, shade("#26272c", 0.8 + 0.4 * rng.random()))
        cv.rect(x, y, pw, ph, "#141518", outline=True)
    mask = Canvas(128, 128, (0.15, 0.15, 0.15, 1))
    for _ in range(7):
        pw, ph = int(rng.integers(10, 30)), int(rng.integers(6, 18))
        x, y = int(rng.integers(0, 128 - pw)), int(rng.integers(0, 128 - ph))
        yy, xx = np.mgrid[0:ph, 0:pw]
        m = ((xx - pw / 2) / (pw / 2)) ** 2 + ((yy - ph / 2) / (ph / 2)) ** 2 < 1
        cv.a[y:y + ph, x:x + pw][m, :3] *= 0.55
        mask.a[y:y + ph, x:x + pw][m, :3] = 1.0
    return cv, mask


def metal(seed, base="steel_dark", rust=0.25, w=32, h=32):
    """Painted sheet metal, chipped and rust-streaked."""
    rng = np.random.default_rng(seed)
    cv = Canvas(w, h, base)
    cv.noise(0.12, seed=seed)
    speckle(cv, rng, "rust", rust * 0.2)
    streaks(cv, rng, int(w * rust), "rust", 0.5, top=(0, h // 3), length=(3, h // 2), width=(1, 1))
    return cv


def corrugated(seed, base="#4a4f57", w=64, h=64):
    rng = np.random.default_rng(seed)
    cv = Canvas(w, h, base)
    for x in range(0, w, 4):
        cv.rect(x, 0, 1, h, shade(base, 1.3)).rect(x + 2, 0, 1, h, shade(base, 0.6))
    cv.noise(0.1, seed=seed)
    streaks(cv, rng, 14, "rust", 0.55, top=(0, 10), length=(10, 50), width=(1, 2))
    streaks(cv, rng, 10, "#15161a", 0.5, top=(0, 30), length=(10, 40))
    return cv


def wood_tank(seed):
    """Water tank staves with iron hoops: 64 x 64 (2 m x 2 m)."""
    rng = np.random.default_rng(seed)
    cv = Canvas(64, 64, "#3b2a1f")
    for x in range(0, 64, 3):
        cv.rect(x, 0, 3, 64, shade("#3b2a1f", 0.75 + 0.5 * rng.random()))
        cv.rect(x, 0, 1, 64, "#1e150f")
    cv.noise(0.1, seed=seed)
    for y in (6, 22, 38, 54):
        cv.rect(0, y, 64, 2, "#26282c").rect(0, y + 2, 64, 1, "rust")
    streaks(cv, rng, 20, "#140e0a", 0.5, top=(0, 30), length=(6, 30))
    streaks(cv, rng, 10, "rust", 0.5, top=(8, 40), length=(4, 14), width=(1, 1))
    return cv


def ac_front(seed):
    """An air-conditioner's face: a fan grille, a vent block, a maker's plate: 32 x 20."""
    rng = np.random.default_rng(seed)
    body = ("#8a8a82", "#7c8489", "#9a9488", "#6c7070")[int(rng.integers(0, 4))]
    cv = Canvas(32, 20, body)
    cv.noise(0.08, seed=seed)
    cv.rect(0, 0, 32, 20, shade(body, 0.6), outline=True)
    cx, cy, r = 11, 10, 7
    yy, xx = np.mgrid[0:20, 0:32]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    cv.a[d < r, :3] = rgb("#1b1c1f")
    ring = (d < r) & ((yy % 2 == 0) | (np.abs(xx - cx) < 1))
    cv.a[ring, :3] = rgb(shade(body, 0.55))
    cv.a[d < 1.6, :3] = rgb(shade(body, 0.8))
    for y in range(3, 17, 2):
        cv.rect(21, y, 9, 1, shade(body, 0.45))
    cv.rect(22, 16, 6, 2, "#c8c0a8")
    streaks(cv, rng, 10, "rust", 0.5, top=(8, 18), length=(2, 6), width=(1, 1))
    return cv


def drip_stain(seed):
    """A dark stain running down the wall under an AC unit: 16 x 64 with alpha."""
    rng = np.random.default_rng(seed)
    cv = Canvas(16, 64, (0.06, 0.06, 0.07, 0.0))
    for k in range(5):
        x = int(rng.integers(2, 14))
        ln = int(rng.integers(20, 64))
        for y in range(ln):
            a = 0.75 * (1 - y / ln) ** 0.8
            xx = x + (1 if rng.random() < 0.1 else 0)
            for dx in range(int(rng.integers(1, 3))):
                if 0 <= xx + dx < 16:
                    cv.a[y, xx + dx, 3] = max(cv.a[y, xx + dx, 3], a)
    cv.a[0:3, 1:15, 3] = np.maximum(cv.a[0:3, 1:15, 3], 0.8)
    cv.a[0:3, 1:15, :3] = rgb("#2a1a12")
    return cv


def railing(seed):
    """Balcony railing: top rail, bars, a bottom rail; alpha cut-out: 64 x 32 (2 m x 1 m)."""
    rng = np.random.default_rng(seed)
    cv = Canvas(64, 32, (0, 0, 0, 0))
    base = ("#2c3238", "#38302c", "#2e3a34")[int(rng.integers(0, 3))]
    cv.rect(0, 0, 64, 2, base).rect(0, 28, 64, 2, base).rect(0, 10, 64, 1, base)
    for x in range(1, 64, 4):
        cv.rect(x, 2, 1, 26, base)
    m = cv.a[..., 3] > 0
    rust = (rng.random(m.shape) < 0.12) & m
    cv.a[rust, :3] = rgb("rust")
    return cv


def laundry(seed, w=64, h=24):
    """A line of washing: shirts, a towel, socks, trousers, pegs; alpha cut-out."""
    rng = np.random.default_rng(seed)
    cv = Canvas(w, h, (0, 0, 0, 0))
    x = 1
    cols = list(palette.CLOTH_RANGE) + ["#b8484a", "#d0c070", "#6aa0b0", "#c8c8c0"]
    while x < w - 6:
        kind = int(rng.integers(0, 4))
        c = cols[int(rng.integers(0, len(cols)))]
        if kind == 0:  # shirt
            cv.rect(x, 0, 12, 3, c).rect(x + 2, 3, 8, 11, c).rect(x + 5, 0, 2, 2, shade(c, 0.6))
            cv.rect(x + 2, 3, 1, 11, shade(c, 0.75))
            x += 14
        elif kind == 1:  # towel
            hh = int(rng.integers(10, 18))
            cv.rect(x, 0, 9, hh, c)
            for yy in range(2, hh, 4):
                cv.rect(x, yy, 9, 1, shade(c, 0.7))
            x += 11
        elif kind == 2:  # socks
            cv.rect(x, 0, 2, 6, c).rect(x, 5, 4, 2, c).rect(x + 5, 0, 2, 6, c).rect(x + 5, 5, 4, 2, c)
            x += 11
        else:  # trousers
            cv.rect(x, 0, 8, 6, c).rect(x, 6, 3, 14, c).rect(x + 5, 6, 3, 14, c)
            x += 10
        cv.rect(x - 3, 0, 1, 2, "#d8d0b0")
    cv.noise(0.08, seed=seed)
    return cv


def poster(seed, w=16, h=24):
    """A street poster with invented text, torn at a corner."""
    rng = np.random.default_rng(seed)
    bgs = ("#c8c0a0", "#d04a3a", "#3a6ac0", "#e0d040", "#2a2a2a", "#e0e0e0", "#c03a90")
    bg = bgs[int(rng.integers(0, len(bgs)))]
    ink = "#101010" if bg in ("#c8c0a0", "#e0d040", "#e0e0e0") else "#f0f0e8"
    cv = Canvas(w, h, bg)
    words = ("LOST", "CAT", "ROOM", "RENT", "LIVE", "NOW", "FIX", "SALE", "JOBS", "CASH", "CALL", "NOISE")
    word = words[int(rng.integers(0, len(words)))]
    cv.text(word[:3], 1, 2, ink)
    cv.text(font.kana(2, int(rng.integers(1 << 20))), 2, 11, ink)
    for y in range(h - 5, h - 1, 2):
        cv.rect(1, y, w - 2 - int(rng.integers(0, 5)), 1, ink)
    cv.noise(0.1, seed=seed)
    # torn corner
    for k in range(int(rng.integers(3, 7))):
        cv.a[h - 1 - k, w - 1 - int(rng.integers(0, 6)):w, 3] = 0.0
    streaks(cv, rng, 4, "#202020", 0.35, top=(0, 4), length=(6, h))
    return cv


def tag_graffiti(seed, w=64, h=20):
    """A spray-painted tag: invented letters with an outline; alpha cut-out."""
    rng = np.random.default_rng(seed)
    cv = Canvas(w, h, (0, 0, 0, 0))
    names = ("ZEKE", "RAT9", "NOVA", "KRUX", "OMNI", "VOLT", "MOTH")
    s = names[int(rng.integers(0, len(names)))]
    c = ("#e040a0", "#40e0e0", "#e0e040", "#f0f0f0", "#ff6020")[int(rng.integers(0, 5))]
    inner = Canvas(w, h, (0, 0, 0, 0))
    inner.text(s, 3, 3, c, scale=2, spacing=0)
    m = inner.a[..., 3] > 0
    out = np.zeros_like(m)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            out |= np.roll(np.roll(m, dy, 0), dx, 1)
    cv.a[out] = (0.05, 0.05, 0.08, 1.0)
    cv.a[m] = inner.a[m]
    drips = rng.random(w) < 0.15
    for x in np.nonzero(drips)[0]:
        col = np.nonzero(m[:, x])[0]
        if len(col):
            y = col.max()
            ln = int(rng.integers(1, 5))
            cv.a[y:y + ln, x] = (*pixel.color(c)[:3], 1.0)
    return cv


def plywood(seed):
    """Boards over a window, with a tag: 40 x 48."""
    rng = np.random.default_rng(seed)
    cv = Canvas(40, 48, "#6a5236")
    for y in range(0, 48, 12):
        cv.rect(0, y, 40, 12, shade("#6a5236", 0.7 + 0.4 * rng.random()))
        cv.rect(0, y, 40, 1, "#2a1e12")
    cv.noise(0.12, seed=seed)
    streaks(cv, rng, 14, "#20160e", 0.55, top=(0, 20), length=(6, 30))
    t = tag_graffiti(seed + 1, 40, 20)
    cv.stamp(t, 0, 14)
    return cv


def hut_door(seed):
    """The roof stair hut's steel door: 32 x 64 (1 m x 2 m)."""
    rng = np.random.default_rng(seed)
    cv = Canvas(32, 64, "paint_green")
    cv.noise(0.1, seed=seed)
    cv.rect(0, 0, 32, 64, "#141a16", outline=True)
    cv.rect(3, 4, 26, 24, shade("paint_green", 0.85), outline=True)
    cv.rect(3, 34, 26, 26, shade("paint_green", 0.85), outline=True)
    cv.rect(25, 30, 4, 3, "#a0a090")
    cv.text("ROOF", 5, 12, "#d8d0a0")
    cv.stamp(poster(seed + 2, 12, 16), 6, 40)
    streaks(cv, rng, 12, "rust", 0.5, top=(0, 50), length=(4, 20), width=(1, 1))
    return cv


def dish(seed):
    rng = np.random.default_rng(seed)
    cv = Canvas(16, 16, "#7e8288")
    cv.noise(0.08, seed=seed)
    speckle(cv, rng, "#6a6c70", 0.12)
    streaks(cv, rng, 4, "rust", 0.4, top=(0, 8), length=(2, 8), width=(1, 1))
    return cv


def wood(seed, base="warm_wood_dark"):
    rng = np.random.default_rng(seed)
    cv = Canvas(32, 32, base)
    for y in range(0, 32, 4):
        cv.rect(0, y, 32, 4, shade(base, 0.8 + 0.4 * rng.random()))
        cv.rect(0, y, 32, 1, shade(base, 0.5))
    cv.noise(0.1, seed=seed)
    return cv


def foliage(seed):
    """Leaves in a few greens: 16 x 16."""
    rng = np.random.default_rng(seed)
    cv = Canvas(16, 16, "#1f3a22")
    for c in ("#2f5a2a", "#3f7a34", "#1a2c1a", "#5a8a3a"):
        speckle(cv, rng, c, 0.25)
    return cv


def tarp(seed):
    rng = np.random.default_rng(seed)
    cv = Canvas(32, 32, "#2a4a7a")
    cv.noise(0.15, seed=seed)
    for _ in range(6):
        crack(cv, rng, int(rng.integers(0, 32)), 0, 30, "#1c3258")
    cv.rect(0, 0, 32, 32, "#1a2a48", outline=True)
    return cv


def sill_stain(seed, w=24, h=24):
    """Grime washed down the wall from a window sill: alpha streaks, 24 x 24."""
    rng = np.random.default_rng(seed)
    cv = Canvas(w, h, (0.05, 0.05, 0.06, 0.0))
    for _ in range(int(rng.integers(4, 9))):
        x = int(rng.integers(0, w))
        ln = int(rng.integers(h // 3, h))
        a0 = 0.35 + 0.35 * rng.random()
        for y in range(ln):
            cv.a[y, x, 3] = max(cv.a[y, x, 3], a0 * (1 - y / ln))
    cv.a[0:2, :, 3] = np.maximum(cv.a[0:2, :, 3], 0.5)
    return cv


def cracked_glass(seed, w=32, h=32):
    """Cracks radiating from a hit, taped over with an X of brown tape: alpha."""
    rng = np.random.default_rng(seed)
    cv = Canvas(w, h, (0, 0, 0, 0))
    cx, cy = int(rng.integers(w // 3, 2 * w // 3)), int(rng.integers(h // 3, 2 * h // 3))
    for k in range(7):
        a = rng.uniform(0, 2 * np.pi)
        ln = rng.uniform(w * 0.25, w * 0.7)
        x1, y1 = cx + int(np.cos(a) * ln), cy + int(np.sin(a) * ln)
        cv.line(cx, cy, x1, y1, (0.85, 0.9, 0.95, 0.85))
    for t in range(-w, w):
        for (x, y) in ((cx + t, cy + t), (cx + t, cy - t)):
            if 0 <= x < w and 0 <= y < h and abs(t) < w // 3:
                cv.rect(x, y, 2, 2, (0.55, 0.42, 0.25, 1.0))
    return cv


def pot(seed):
    """Terracotta: a rim band, chips and white salt bloom: 16 x 16."""
    rng = np.random.default_rng(seed)
    cv = Canvas(16, 16, "#8a4a2c")
    cv.noise(0.12, seed=seed)
    cv.rect(0, 0, 16, 3, "#9a5636").rect(0, 3, 16, 1, "#4a2616")
    speckle(cv, rng, "#c8b8a0", 0.06)
    speckle(cv, rng, "#3a1e10", 0.06)
    return cv


def number_plate(text="27"):
    """A blue enamel house-number plate: 16 x 11."""
    cv = Canvas(16, 11, "#1c3a8a")
    cv.rect(0, 0, 16, 11, "#e8e8e0", outline=True)
    tw, th = pixel.text_size(text)
    cv.text(text, (16 - tw) // 2, 2, "#f0f0e8")
    cv.pixel(2, 9, "rust").pixel(13, 1, "rust")
    return cv


def frame_paint(seed, base):
    rng = np.random.default_rng(seed)
    cv = Canvas(16, 16, base)
    cv.noise(0.1, seed=seed)
    speckle(cv, rng, shade(base, 1.4), 0.08)
    speckle(cv, rng, "rust", 0.05)
    return cv
