"""Room backdrops seen through the windows: a flat pixel picture of the back of a room,
drawn a short way behind the glass and glowing by itself. Also the curtains and blinds
hung just behind the glass.

A backdrop canvas covers the opening grown by MARGIN on each side (more above, because the
street looks up into the rooms), at ROOM_DENSITY texels a metre. Heights are in metres
above the room's floor; the ceiling is at CEILING.
"""
import numpy as np

from cpb.core import font, pixel
from cpb.core.pixel import Canvas

from . import plan, tex

ROOM_DENSITY = 30
CEILING = 2.7
MARGIN = {"side": 0.45, "top": 0.95, "bottom": 0.35}

STATES = ("warm", "dim", "tv", "dark", "blinds", "neon", "grow", "fluoro")
"""The look of a window's room. Animated windows add `tv_flicker` and `switch`."""

STRENGTH = {"fluoro": 2.6, "warm": 3.2, "dim": 2.0, "tv": 2.6, "dark": 1.0, "blinds": 2.6, "neon": 3.0, "grow": 2.6}

_PAL = {
    # wall top, wall bottom, ceiling, light colour, accent
    "warm": ("#d89858", "#8a5630", "#4a3020", "#fff2c8", "#7a3a20"),
    "dim": ("#6a3c22", "#3a2216", "#24160e", "#ffb060", "#4a2a1a"),
    "tv": ("#1c2c5a", "#0e1430", "#0a0e20", "#bfe8ff", "#2a4a8a"),
    "dark": ("#1a1d26", "#0c0e14", "#08090d", "#3a4256", "#232633"),
    "blinds": ("#d0904c", "#8a5630", "#4a3020", "#fff0c0", "#7a3a20"),
    "neon": ("#3a1248", "#1c0a28", "#14081c", "#ff5ad8", "#19f6ff"),
    "fluoro": ("#a8bca4", "#5a6a5c", "#2e3630", "#eafff0", "#46564a"),
    "grow": ("#2a1440", "#140a24", "#0e0818", "#d070ff", "#39ff7a"),
}


def canvas_size(w, h, sill, kind):
    """(px w, px h, (x0, y0, x1, y1) of the opening in the canvas, z_bottom, z_top)."""
    mb = 0.05 if kind == "door" else MARGIN["bottom"]
    zb = max(0.0, sill - mb)
    zt = sill + h + MARGIN["top"]
    W = w + 2 * MARGIN["side"]
    pw = min(pixel.MAX_SIZE, max(16, int(round(W * ROOM_DENSITY))))
    ph = min(pixel.MAX_SIZE, max(16, int(round((zt - zb) * ROOM_DENSITY))))
    sx, sz = pw / W, ph / (zt - zb)
    win = (int(round(MARGIN["side"] * sx)), int(round((zt - sill - h) * sz)),
           int(round((MARGIN["side"] + w) * sx)), int(round((zt - sill) * sz)))
    return pw, ph, win, zb, zt


def backdrop_rect(o):
    """The backdrop of a glazed opening o as (x0, x1, z0, z1) on the facade, in metres."""
    pw, ph, win, zb, zt = canvas_size(o.w, o.h, o.sill, o.kind)
    half = o.w / 2 + MARGIN["side"]
    base = plan.FL[o.floor]
    return (o.x - half, o.x + half, base + zb, base + zt)


def backdrop_depths(openings=None):
    """{opening name: y} for every glazed opening's backdrop: plan.BACKDROP_Y, pushed back
    by plan.BACKDROP_STEP for each layer needed so that no two backdrops whose rectangles
    overlap share a depth (the first in plan order stays in front)."""
    openings = [o for o in (plan.OPENINGS if openings is None else openings) if o.glazed]
    rects, layer = {}, {}
    for o in openings:
        r = rects[o.name] = backdrop_rect(o)
        taken = {layer[n] for n, q in rects.items()
                 if n != o.name and n in layer and r[0] < q[1] and q[0] < r[1] and r[2] < q[3] and q[2] < r[3]}
        k = 0
        while k in taken:
            k += 1
        layer[o.name] = k
    return {n: plan.BACKDROP_Y + k * plan.BACKDROP_STEP for n, k in layer.items()}


def draw(state, w, h, sill, kind, seed):
    """The backdrop canvas for an opening of w x h at sill height, in a given state."""
    rng = np.random.default_rng(seed)
    pw, ph, win, zb, zt = canvas_size(w, h, sill, kind)
    sz = ph / (zt - zb)
    sx = pw / (w + 2 * MARGIN["side"])

    def row(z):
        return int(round((zt - z) * sz))

    def col(x):  # x in metres from the canvas's left edge
        return int(round(x * sx))

    top, bot, ceil, light, acc = _PAL[state]
    cv = Canvas(pw, ph, bot)
    rc = row(CEILING)
    cv.gradient(top, bot, (0, max(0, rc), pw, ph - max(0, rc)))
    tex.mottle(cv, rng, 0.06, 3)
    if rc > 0:
        cv.rect(0, 0, pw, rc, ceil)
        cv.rect(0, rc, pw, 1, tex.shade(ceil, 0.6))
    # wallpaper stripes in some rooms
    if state in ("warm", "dim", "blinds") and rng.random() < 0.4:
        for x in range(int(rng.integers(0, 6)), pw, 6):
            tex.blend(cv, x, rc + 1, x + 1, ph, tex.shade(bot, 0.85), 0.5)
    cx = (win[0] + win[2]) // 2
    wx0, wx1 = win[0], win[2]

    def furniture(kind_, x0, x1):
        if kind_ == "shelf":
            y = row(1.85)
            cv.rect(x0, y, x1 - x0, 2, tex.shade(acc, 0.8))
            cv.rect(x0, row(1.35), x1 - x0, 2, tex.shade(acc, 0.8))
            for yy in (y, row(1.35)):
                x = x0
                while x < x1 - 1:
                    bw = int(rng.integers(1, 3))
                    bh = int(rng.integers(4, 8))
                    bc = ("#8a2a2a", "#2a4a8a", "#c8a040", "#3a6a3a", "#d8d0c0", "#5a3a6a")[int(rng.integers(0, 6))]
                    cv.rect(x, yy - bh, bw, bh, tex.shade(bc, 0.9 if state != "tv" else 0.5))
                    x += bw + (1 if rng.random() < 0.3 else 0)
        elif kind_ == "poster":
            pw_, ph_ = int(rng.integers(8, 14)), int(rng.integers(11, 17))
            p = tex.poster(int(rng.integers(1 << 30)), pw_, ph_)
            if state in ("tv", "dark", "neon", "grow"):
                p.a[..., :3] *= 0.45
            cv.stamp(p, x0 + max(0, (x1 - x0 - pw_) // 2), row(2.15))
        elif kind_ == "frames":
            for k in range(int(rng.integers(1, 4))):
                fx = x0 + int(rng.integers(0, max(1, x1 - x0 - 6)))
                fy = row(2.05) + int(rng.integers(0, 6))
                fw, fh = int(rng.integers(4, 8)), int(rng.integers(4, 7))
                cv.rect(fx, fy, fw, fh, "#2a1a10").rect(fx + 1, fy + 1, fw - 2, fh - 2,
                                                         tex.shade(("#6a8aa0", "#a08a5a", "#8a5a6a")[k % 3], 0.8))
        elif kind_ == "cabinets":
            y0, y1 = row(2.25), row(1.6)
            cv.rect(x0, y0, x1 - x0, y1 - y0, tex.shade(acc, 1.1))
            for x in range(x0, x1, 9):
                cv.rect(x, y0, 1, y1 - y0, tex.shade(acc, 0.6))
                cv.rect(x + 6, y1 - 4, 1, 2, "#d0c8b0")
            cv.rect(x0, row(1.0), x1 - x0, 2, tex.shade(acc, 0.7))
        elif kind_ == "wardrobe":
            y0 = row(2.1)
            cv.rect(x0, y0, x1 - x0, ph - y0, tex.shade(acc, 0.9))
            cv.rect((x0 + x1) // 2, y0, 1, ph - y0, tex.shade(acc, 0.5))
        elif kind_ == "fridge":
            y0 = row(1.75)
            cv.rect(x0, y0, x1 - x0, ph - y0, "#c8ccc8" if state != "tv" else "#5a6a8a")
            cv.rect(x0, row(1.2), x1 - x0, 1, "#7a7c7a")
            cv.stamp(tex.poster(int(rng.integers(1 << 30)), 5, 6), x0 + 1, y0 + 3)
        elif kind_ == "clock":
            y = row(2.35)
            cv.rect(x0, y, 5, 5, "#e8e0d0").pixel(x0 + 2, y + 1, "#202020").pixel(x0 + 2, y + 2, "#202020")
            cv.pixel(x0 + 3, y + 2, "#202020")
        elif kind_ == "plant":
            base = row(1.0 if kind != "door" else 0.5)
            cv.rect(x0, base - 4, 5, 4, "#8a4a2a")
            for k in range(14):
                lx = x0 + 2 + int(rng.integers(-4, 5))
                ly = base - 5 - int(rng.integers(0, 10))
                cv.pixel(lx, ly, ("#2f6a2a", "#3f8a34", "#1f4a1a")[k % 3] if state not in ("tv", "dark") else "#0c1a10")
        elif kind_ == "ac_unit":
            y = row(2.45)
            cv.rect(x0, y, 14, 5, "#d8d8d0").rect(x0, y + 4, 14, 1, "#8a8a84")

    # choose furniture for the left, middle and right of the view
    pool = ["shelf", "poster", "frames", "cabinets", "wardrobe", "fridge", "clock", "ac_unit"]
    rng.shuffle(pool)
    thirds = [(wx0 - 4, wx0 + (wx1 - wx0) // 3), (wx0 + (wx1 - wx0) // 3, wx1 - (wx1 - wx0) // 3),
              (wx1 - (wx1 - wx0) // 3, wx1 + 4)]
    for (a, b), k in zip(thirds, pool[:3]):
        if state == "dark" and rng.random() < 0.5:
            continue
        furniture(k, max(0, a), min(pw, b))
    if rng.random() < 0.5:
        furniture("plant", wx0 + 1 + int(rng.integers(0, max(1, wx1 - wx0 - 6))), 0)

    # the room's light
    lx = cx + int(rng.integers(-3, 4))
    if state == "fluoro":
        ly = row(2.5)
        cv.rect(lx - 9, ly, 19, 2, "#f4fff8").rect(lx - 10, ly - 1, 21, 1, "#5a6a5c")
        yy, xx = np.mgrid[0:ph, 0:pw]
        d = np.abs(yy - ly) / 1.0 + np.maximum(0, np.abs(xx - lx) - 9) * 0.8
        tex.blend(cv, 0, 0, pw, ph, light, np.clip(1 - d / (ph * 0.7), 0, 1) ** 2 * 0.5)
    elif state in ("warm", "dim", "blinds"):
        ly = row(2.35)
        if rc > 0:
            cv.rect(lx, rc, 1, max(0, ly - rc), "#20140c")
        yy, xx = np.mgrid[0:ph, 0:pw]
        d = np.sqrt(((xx - lx) / 1.0) ** 2 + ((yy - ly) / 1.3) ** 2)
        glow = np.clip(1.0 - d / (pw * 0.6), 0, 1) ** 2 * (0.55 if state != "dim" else 0.35)
        tex.blend(cv, 0, 0, pw, ph, light, glow)
        cv.rect(lx - 3, ly, 7, 2, tex.shade(acc, 0.7)).rect(lx - 4, ly + 2, 9, 2, tex.shade(acc, 0.9))
        cv.rect(lx - 1, ly + 4, 3, 1, light)
    elif state == "tv":
        yy, xx = np.mgrid[0:ph, 0:pw]
        tvx = cx + int(rng.integers(-6, 7))
        d = np.sqrt((xx - tvx) ** 2 + (yy - ph) ** 2)
        glow = np.clip(1.0 - d / (ph * 0.95), 0, 1) ** 1.5 * 0.75
        tex.blend(cv, 0, 0, pw, ph, light, glow)
        # someone on the sofa, lit from the front
        hx = cx + int(rng.integers(-5, 6))
        hy = row(1.25)
        cv.rect(hx - 2, hy, 5, 5, "#0a0c14").rect(hx - 5, hy + 5, 11, ph, "#0a0c14")
        cv.rect(0, row(0.95), pw, ph, "#141c38")
    elif state == "dark":
        cv.pixel(cx + int(rng.integers(-8, 8)), row(0.9), "#ff2020")
        if rng.random() < 0.5:
            tex.blend(cv, wx0, row(2.0), wx0 + 3, ph, "#3a4a7a", 0.4)
    elif state == "neon":
        word = font.kana(3, int(rng.integers(1 << 20)))
        tw, th = pixel.text_size(word)
        nx, ny = max(0, cx - tw // 2), row(2.25)
        cv.rect(nx - 2, ny - 2, tw + 4, th + 4, "#24081c")
        cv.text(word, nx, ny, light)
        yy, xx = np.mgrid[0:ph, 0:pw]
        d = np.sqrt((xx - cx) ** 2 + (yy - ny - 3) ** 2)
        tex.blend(cv, 0, 0, pw, ph, light, np.clip(1 - d / (pw * 0.5), 0, 1) ** 2 * 0.45)
        cv.rect(cx - 6, row(1.2), 12, 2, acc)
    elif state == "grow":
        for x in range(wx0, wx1, 4):
            cv.rect(x, row(2.4), 3, 1, "#f0c0ff")
        for k in range(30):
            gx = wx0 + int(rng.integers(0, max(1, wx1 - wx0)))
            gy = row(1.3) - int(rng.integers(0, 12))
            cv.pixel(gx, gy, ("#39ff7a", "#2ac860", "#1a8a40")[k % 3])
        cv.rect(0, row(1.3), pw, ph, "#160c20")

    # a silhouette at the window in some lit rooms
    if state in ("warm", "dim", "neon", "fluoro") and rng.random() < 0.3:
        sxp = wx0 + int(rng.integers(3, max(4, wx1 - wx0 - 3)))
        hy = row(1.75)
        sil = "#140c08" if state != "neon" else "#0c0410"
        cv.rect(sxp - 2, hy, 5, 6, sil).rect(sxp - 5, hy + 6, 11, ph, sil)
    tex.speckle(cv, rng, tex.shade(bot, 0.8), 0.03)
    return cv


def curtain(seed, w_px, h_px, state):
    """Curtains drawn to the sides with a gap: alpha cut-out."""
    rng = np.random.default_rng(seed)
    cols = ("#8a2a2a", "#c8b890", "#3a5a8a", "#6a4a7a", "#a87a3a", "#2a5a4a", "#d8d0c8")
    c = cols[int(rng.integers(0, len(cols)))]
    cv = Canvas(w_px, h_px, (0, 0, 0, 0))
    gap = rng.uniform(0.25, 0.6)
    left = int(w_px * (1 - gap) * rng.uniform(0.3, 0.7))
    right = int(w_px * (1 - gap)) - left
    for x0, x1 in ((0, left), (w_px - right, w_px)):
        if x1 - x0 < 1:
            continue
        cv.rect(x0, 0, x1 - x0, h_px, c)
        for x in range(x0, x1, 3):
            cv.rect(x, 0, 1, h_px, tex.shade(c, 0.7))
    cv.rect(0, 0, w_px, 2, tex.shade(c, 0.6))
    if state in ("tv", "dark"):
        cv.a[..., :3] *= 0.5
    return cv


def blinds(seed, w_px, h_px):
    """Venetian blinds: slats with gaps, a few bent or missing; alpha cut-out."""
    rng = np.random.default_rng(seed)
    cv = Canvas(w_px, h_px, (0, 0, 0, 0))
    c = ("#d8d0b8", "#b8b8b0", "#c8b088")[int(rng.integers(0, 3))]
    for y in range(0, h_px, 3):
        if rng.random() < 0.06:
            continue
        cv.rect(0, y, w_px, 2, c)
        if rng.random() < 0.15:
            x = int(rng.integers(0, max(1, w_px - 6)))
            cv.a[y + 1, x:x + int(rng.integers(3, 8)), 3] = 0.0
            cv.a[min(h_px - 1, y + 2), x:x + int(rng.integers(3, 8))] = (*pixel.color(c)[:3], 1.0)
    cv.rect(w_px // 3, 0, 1, h_px, tex.shade(c, 0.7))
    return cv
