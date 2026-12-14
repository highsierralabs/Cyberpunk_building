"""The hologram advertisements as pixel-art sprite sheets, drawn with numpy.

Each `*_sheet()` returns a `Sheet`: the `core.pixel.SpriteSheet`, the play order
(`sequence`, indices into the sheet), `hold` (loop frames per sprite frame; len(sequence) *
hold divides the loop, 288) and `glitch` (the sheet frames that are glitches, for the
brightness dips). Pure numpy; only `SpriteSheet.to_image` needs Blender.

Colours are display (sRGB) values. Fills are translucent and outlines bright, so a
hologram reads as light with the night behind it, not as a pasted picture.
"""
import math
from dataclasses import dataclass, field

import numpy as np

from cpb.core import anim, font, pixel
from . import draw as D
from .names import KANA, NAMES, say

CYAN = "#5ff8ff"
CYAN_HI = "#c8ffff"
CYAN_DEEP = "#1aa6c8"
PINK = "#ff4fd8"
PINK_HI = "#ffd0f4"
MAGENTA = "#c43cff"
ORANGE = "#ff7a2a"
RED = "#ff3a3a"
WHITE = "#f4f8ff"
YELLOW = "#ffe35a"
GOLD = "#ffc83a"


@dataclass
class Sheet:
    sheet: pixel.SpriteSheet
    sequence: list
    hold: int
    glitch: list = field(default_factory=list)

    @property
    def frames(self):
        return self.sheet.frames

    def check(self):
        n = len(self.sequence) * self.hold
        assert n and anim.LOOP_FRAMES % n == 0, "sequence * hold = %d does not divide the loop" % n
        assert all(0 <= s < self.frames for s in self.sequence)
        return self


def _c(col, a):
    return pixel.color(col, alpha=a)


def _lap_with_glitch(lap, laps, glitch_lap, at, glitch_frames):
    """laps repetitions of lap; in lap `glitch_lap` the entries from `at` are replaced by the
    glitch frames."""
    seq = []
    for k in range(laps):
        cyc = list(lap)
        if k == glitch_lap:
            for j, g in enumerate(glitch_frames):
                cyc[at + j] = g
        seq += cyc
    return seq


# ----------------------------------------------------------------------------- koi


def _fish(c, phase, cx, cy, rx, ry, direction, length, scale, body, patches, patch_col, fin_col, eye_col,
          wiggles=3):
    """A koi seen from above swimming round an ellipse; drawn on its own layer, edged."""
    layer = pixel.Canvas(c.w, c.h, (0, 0, 0, 0))
    K = 14
    a0 = direction * 2 * math.pi * phase
    pts, nrm = [], []
    for k in range(K + 1):
        a = a0 - direction * k * length
        p = np.array([cx + rx * math.cos(a), cy + ry * math.sin(a)])
        d = np.array([-rx * math.sin(a), ry * math.cos(a)]) * direction
        d /= np.linalg.norm(d) + 1e-9
        n = np.array([-d[1], d[0]])
        sway = 2.4 * scale * math.sin(2 * math.pi * wiggles * phase - k * 0.55) * (k / K) ** 1.3
        pts.append(p + n * sway)
        nrm.append(n)
    radii = [scale * r for r in (3.4, 4.2, 4.5, 4.5, 4.3, 4.0, 3.6, 3.2, 2.8, 2.3, 1.9, 1.5, 1.2, 1.0, 0.9)]
    # pectoral fins
    for s in (1, -1):
        p = pts[3] + nrm[3] * s * (radii[3] + 1.6 * scale)
        d = pts[2] - pts[4]
        ang = math.atan2(d[1], d[0]) + s * 0.9
        D.put(layer, D.ellipse_mask(layer, p[0], p[1], 2.6 * scale, 1.2 * scale, ang), _c(fin_col, 0.65))
    # tail fin
    d = pts[K] - pts[K - 1]
    d /= np.linalg.norm(d) + 1e-9
    n = np.array([-d[1], d[0]])
    flap = math.sin(2 * math.pi * wiggles * phase - K * 0.55) * 1.2 * scale
    t = pts[K]
    tail = [tuple(t), tuple(t + d * 5.5 * scale + n * (3.6 * scale + flap)), tuple(t + d * 3.2 * scale),
            tuple(t + d * 5.5 * scale - n * (3.6 * scale - flap))]
    D.put(layer, D.poly_mask(layer, tail), _c(fin_col, 0.7))
    # body, tail first
    for k in range(K, -1, -1):
        p = pts[k]
        D.put(layer, D.disc_mask(layer, p[0], p[1], radii[k]), _c(body, 0.9))
    for k in patches:
        p = pts[k] + nrm[k] * 0.6 * scale * (1 if k % 2 else -1)
        D.put(layer, D.disc_mask(layer, p[0], p[1], radii[k] * 0.78), _c(patch_col, 0.95))
    D.edge(layer, _c(CYAN_HI, 1.0))
    # eyes
    for s in (1, -1):
        e = pts[0] + nrm[0] * s * 1.9 * scale
        layer.pixel(int(e[0]), int(e[1]), eye_col)
    D.layer_over(c, layer)
    return c


def koi_frame(c, i, n=24):
    ph = i / n
    # lily pads, still
    for (x, y, r, notch) in ((12, 45, 6, 0.6), (61, 11, 5, 2.4), (58, 47, 3.5, 4.0)):
        m = D.disc_mask(c, x, y, r)
        m &= ~D.poly_mask(c, [(x, y), (x + 8 * math.cos(notch - 0.35), y + 8 * math.sin(notch - 0.35)),
                              (x + 8 * math.cos(notch + 0.35), y + 8 * math.sin(notch + 0.35))])
        D.put(c, m, _c("#3affc0", 0.32))
        D.put(c, D.ring_mask(c, x, y, r, r, 1.0) & m, _c("#7affd8", 0.55))
    # ripples, expanding twice a lap
    for k, (x, y) in enumerate(((22, 14), (50, 42), (40, 26))):
        t = (2 * ph + k / 3.0) % 1.0
        r = 2 + 15 * t
        D.put(c, D.ring_mask(c, x, y, r, r * 0.55, 1.0), _c(CYAN, 0.55 * (1 - t)))
    # a gold koi on the inside track, the other way round, and the big kohaku outside
    _fish(c, ph + 0.3, 36, 28, 13, 9, -1, 0.17, 0.8, "#ffe07a", (3, 4, 8, 9), "#2a3050", CYAN, "#0a2040")
    _fish(c, ph, 36, 28, 24, 16.5, 1, 0.1, 1.3, WHITE, (1, 2, 5, 6, 7, 10, 11), ORANGE, CYAN, "#0a3a5a")
    D.corners(c, _c(CYAN, 0.8), 6, 0)
    return c


def koi_sheet():
    n = 24
    sh = pixel.SpriteSheet(72, 56, n + 2)
    for i in range(n):
        koi_frame(sh.frame(i), i, n)
    for j, src in enumerate((10, 11)):
        sh.frame(n + j).stamp(D.glitch(sh.frame(src), seed=40 + j), 0, 0, use_alpha=False)
    seq = _lap_with_glitch(list(range(n)), 3, 1, 10, [n, n + 1])
    return Sheet(sh, seq, 4, [n, n + 1]).check()


# ----------------------------------------------------------------------------- face

FACE_NEUTRAL, FACE_BLINK, FACE_SMILE, FACE_WINK, FACE_TALK, FACE_GLITCH, FACE_GRIN = range(7)


def _eye(c, x, y, state):
    if state == "open":
        D.put(c, D.ellipse_mask(c, x, y, 2.6, 3.1), _c(WHITE, 1.0))
        D.put(c, D.disc_mask(c, x + 0.3, y + 0.4, 1.6), _c("#2a2a8a", 1.0))
        c.pixel(int(x - 1), int(y - 2), WHITE)
    elif state == "closed":
        for dx in range(-3, 3):
            c.pixel(int(x + dx), int(y + (1 if abs(dx + 0.5) > 2 else 0)), PINK_HI)
    elif state == "happy":
        for dx in range(-3, 3):
            c.pixel(int(x + dx), int(y - (2 - abs(dx + 0.5)) * 0.9 + 1), PINK_HI)


def _mouth(c, state):
    x, y = 24, 36
    if state == "flat":
        for dx in range(-3, 3):
            c.pixel(x + dx, y, PINK)
    elif state == "smile":
        for dx in range(-4, 4):
            c.pixel(x + dx, int(y + 1 - (abs(dx + 0.5) > 2.5)), PINK)
    elif state == "grin":
        m = D.ellipse_mask(c, x, y, 4.6, 3.0) & (D._grid(c)[1] > y)
        D.put(c, m, _c("#5a0a3a", 1.0))
        D.put(c, D.ellipse_mask(c, x, y + 2.0, 2.2, 1.0) & m, _c(PINK, 1.0))
        for dx in range(-4, 5):
            c.pixel(x + dx - 1, y, WHITE)
    elif state == "talk":
        D.put(c, D.ellipse_mask(c, x - 0.5, y + 0.5, 2.0, 1.8), _c("#5a0a3a", 1.0))
        D.put(c, D.ring_mask(c, x - 0.5, y + 0.5, 2.0, 1.8, 0.9), _c(PINK, 1.0))


def _star(c, x, y, col, big=False):
    c.pixel(x, y, col)
    for k in (1, 2) if big else (1,):
        for dx, dy in ((k, 0), (-k, 0), (0, k), (0, -k)):
            c.pixel(x + dx, y + dy, col)


def face_frame(c, state):
    # shoulders and neck
    D.put(c, D.poly_mask(c, [(8, 48), (12, 42), (20, 39), (28, 39), (36, 42), (40, 48)]), _c(CYAN_DEEP, 0.6))
    D.put(c, D.poly_mask(c, [(20, 36), (28, 36), (27, 42), (21, 42)]), _c(CYAN, 0.35))
    # face
    D.put(c, D.ellipse_mask(c, 24, 26, 12.5, 14.5), _c("#7ae8ff", 0.55))
    D.edge(c, _c(CYAN_HI, 1.0))
    # hair: a cap and bangs, long at the sides
    hair = D.ellipse_mask(c, 24, 18, 15.5, 11) & (D._grid(c)[1] < 22)
    hair |= D.poly_mask(c, [(9, 18), (14, 20), (12, 40), (7, 38)])
    hair |= D.poly_mask(c, [(39, 18), (34, 20), (36, 40), (41, 38)])
    bangs = D.poly_mask(c, [(10, 18), (14, 24), (17, 19), (21, 25), (24, 19), (28, 25), (31, 19), (35, 24), (38, 18)])
    D.put(c, hair | bangs, _c(PINK, 0.85))
    D.put(c, D.line_mask(c, 15, 12, 22, 9, 1.2), _c(PINK_HI, 1.0))
    eyes = {FACE_NEUTRAL: ("open", "open"), FACE_BLINK: ("closed", "closed"), FACE_SMILE: ("happy", "happy"),
            FACE_WINK: ("open", "happy"), FACE_TALK: ("open", "open"), FACE_GRIN: ("happy", "happy")}[state]
    mouth = {FACE_NEUTRAL: "flat", FACE_BLINK: "flat", FACE_SMILE: "smile", FACE_WINK: "grin", FACE_TALK: "talk",
             FACE_GRIN: "grin"}[state]
    _eye(c, 18, 28, eyes[0])
    _eye(c, 30, 28, eyes[1])
    _mouth(c, mouth)
    if state in (FACE_SMILE, FACE_GRIN, FACE_WINK):
        for x in (14, 34):
            D.put(c, D.ellipse_mask(c, x, 32.5, 2.5, 1.2), _c("#ff6ab0", 0.6))
    if state == FACE_WINK:
        _star(c, 38, 25, YELLOW, big=True)
        _star(c, 42, 19, WHITE)
    if state == FACE_GRIN:
        _star(c, 6, 10, YELLOW)
        _star(c, 41, 8, WHITE, big=True)
    D.corners(c, _c(CYAN, 0.8), 5, 0)
    return c


def face_sheet():
    sh = pixel.SpriteSheet(48, 48, 7)
    for s in (FACE_NEUTRAL, FACE_BLINK, FACE_SMILE, FACE_WINK, FACE_TALK, FACE_GRIN):
        face_frame(sh.frame(s), s)
    sh.frame(FACE_GLITCH).stamp(D.glitch(sh.frame(FACE_NEUTRAL), seed=7, strength=1.3), 0, 0, use_alpha=False)
    N, B, S, W, T, G, R = range(7)
    seq = [N, N, N, N, N, B, N, N, T, N, T, N, T, N, N, N,
           S, R, R, R, R, R, W, W, R, R, R, S, N, N, N, B,
           N, N, N, N, G, N, N, N, T, N, T, N, S, S, N, N]
    return Sheet(sh, seq, 6, [G]).check()


# ----------------------------------------------------------------------------- can


def _label():
    L = pixel.Canvas(64, 22, MAGENTA)
    L.rect(0, 0, 64, 2, YELLOW).rect(0, 20, 64, 2, YELLOW)
    L.dither("#e070ff", 0.25, region=(0, 2, 64, 18))
    L.text(say(NAMES["drink"]), 3, 7, WHITE)
    L.rect(2, 15, 30, 1, CYAN_HI)
    bolt = [(38, 3), (46, 3), (42, 10), (47, 10), (37, 20), (40, 12), (35, 12)]
    D.put(L, D.poly_mask(L, bolt), _c(YELLOW, 1.0))
    L.text(say(KANA["drink"][:2]), 49, 3, WHITE)
    L.text(say(KANA["drink"][2:]), 52, 12, CYAN_HI)
    return L


def can_frame(c, i, n, label):
    rot = 2 * math.pi * i / n
    cx, top, bot, r = 24, 11, 40, 9.5
    lt, lb = 14, 36
    # pedestal rings
    D.put(c, D.ring_mask(c, cx, 44, 16, 3.2, 1.0), _c(CYAN, 0.7))
    D.put(c, D.ring_mask(c, cx, 44, 10, 2.0, 1.0), _c(CYAN, 0.45))
    # sparkles behind
    orbit = []
    for k in range(4):
        a = rot * 1.0 + k * math.pi / 2
        orbit.append((cx + 17 * math.cos(a), 26 + 5 * math.sin(a), math.sin(a)))
    for x, y, s in orbit:
        if s < 0:
            _star(c, int(x), int(y), _c(CYAN, 0.5))
    # the body, column by column
    lab = label.a
    for x in range(int(cx - r), int(cx + r) + 1):
        xn = (x + 0.5 - cx) / r
        if abs(xn) >= 1:
            continue
        th = math.asin(xn)
        u = int(((th + rot) / (2 * math.pi)) * lab.shape[1]) % lab.shape[1]
        shade = 0.42 + 0.58 * math.cos(th)
        if -0.62 < xn < -0.38:
            shade = min(1.25, shade + 0.35)
        for y in range(top, bot + 1):
            if lt <= y < lb:
                col = lab[y - lt, u, :3] * shade
            else:
                col = np.array(pixel.color("#c8d4e0")[:3]) * shade
            c.a[y, x] = (min(col[0], 1), min(col[1], 1), min(col[2], 1), 0.92)
    # top and bottom rims
    D.put(c, D.ellipse_mask(c, cx, top, r, 2.4), _c("#9aa8b8", 0.95))
    D.put(c, D.ring_mask(c, cx, top, r, 2.4, 1.0), _c(WHITE, 1.0))
    D.put(c, D.ellipse_mask(c, cx + 2.5 * math.cos(rot), top + 0.6 * math.sin(rot), 1.6, 0.8), _c("#5a6878", 1.0))
    D.put(c, D.ring_mask(c, cx, bot, r, 2.0, 1.0) & (D._grid(c)[1] > bot), _c(WHITE, 0.9))
    # sparkles in front
    for x, y, s in orbit:
        if s >= 0:
            _star(c, int(x), int(y), YELLOW if s > 0.7 else CYAN_HI, big=s > 0.7)
    # NEW! blinks
    if (i // 6) % 2 == 0:
        c.text(say(NAMES["drink_tag"]), 13, 1, YELLOW)
    D.corners(c, _c(CYAN, 0.8), 5, 0)
    return c


def can_sheet():
    n = 24
    sh = pixel.SpriteSheet(48, 48, n + 1)
    label = _label()
    for i in range(n):
        can_frame(sh.frame(i), i, n, label)
    sh.frame(n).stamp(D.glitch(sh.frame(5), seed=21), 0, 0, use_alpha=False)
    seq = _lap_with_glitch(list(range(n)), 4, 2, 17, [n])
    return Sheet(sh, seq, 3, [n]).check()


# ----------------------------------------------------------------------------- ramen


def ramen_frame(c, i, n):
    ph = i / n
    yy = D._grid(c)[1]
    # steam: three wisps rising, broken into puffs that climb
    for k, x0 in enumerate((16, 24, 32)):
        for s in range(0, 24):
            y = 24 - s
            t = (s / 24.0 - ph + k * 0.33) % 1.0
            if t > 0.55:
                continue
            x = x0 + 2.4 * math.sin(2 * math.pi * (s / 13.0 - ph) + k * 2.0)
            a = 0.75 * (1 - s / 26.0)
            D.put(c, D.disc_mask(c, x, y, 1.0 + s / 18.0), _c(WHITE, a * 0.7))
    # chopsticks
    D.put(c, D.line_mask(c, 6, 10, 25, 29, 1.3), _c("#e8b070", 1.0))
    D.put(c, D.line_mask(c, 9, 8, 28, 28, 1.3), _c("#d89a58", 1.0))
    # nori standing at the back
    D.put(c, D.poly_mask(c, [(32, 19), (39, 21), (37, 30), (31, 29)]), _c("#2a6a4a", 0.95))
    # bowl body (lower half), band and foot
    body = D.ellipse_mask(c, 24, 30, 18, 14) & (yy > 30)
    D.put(c, body, _c(RED, 0.88))
    D.put(c, body & (yy > 34) & (yy < 37.5), _c(WHITE, 0.9))
    for x in range(8, 41, 4):
        D.put(c, body & D.poly_mask(c, [(x, 34), (x + 2, 37.5), (x + 4, 34)]), _c(RED, 0.95))
    D.put(c, D.poly_mask(c, [(17, 43), (31, 43), (29, 46), (19, 46)]), _c("#c82a3a", 0.95))
    D.edge(c, _c(PINK_HI, 1.0))
    # broth, noodles, toppings
    D.put(c, D.ellipse_mask(c, 24, 30, 16.5, 3.4), _c("#ffb04a", 0.95))
    for k in range(3):
        for x in range(10, 39):
            y = 29 + k + 0.8 * math.sin(x * 0.9 + k * 1.7 + ph * 2 * math.pi)
            c.pixel(x, int(y), YELLOW)
    D.put(c, D.ellipse_mask(c, 16, 29, 3.4, 2.2), _c(WHITE, 1.0))
    D.put(c, D.disc_mask(c, 16.5, 29, 1.3), _c("#ffb020", 1.0))
    D.put(c, D.ellipse_mask(c, 29, 29.5, 2.8, 1.8), _c(WHITE, 1.0))
    D.put(c, D.ring_mask(c, 29, 29.5, 1.8, 1.1, 0.8), _c("#ff5aa8", 1.0))
    for (x, y) in ((21, 28), (23, 31), (33, 30), (20, 31), (26, 27)):
        c.pixel(x, y, "#5aff7a")
    D.put(c, D.ring_mask(c, 24, 30, 18, 4.0, 1.0), _c(PINK_HI, 1.0))
    D.corners(c, _c(CYAN, 0.8), 5, 0)
    return c


def ramen_sheet():
    n = 12
    sh = pixel.SpriteSheet(48, 48, n + 1)
    for i in range(n):
        ramen_frame(sh.frame(i), i, n)
    sh.frame(n).stamp(D.glitch(sh.frame(4), seed=93), 0, 0, use_alpha=False)
    seq = _lap_with_glitch(list(range(n)), 6, 4, 7, [n])
    return Sheet(sh, seq, 4, [n]).check()


# ----------------------------------------------------------------------------- dancer


def dancer_frame(c, i, n):
    t = i / n
    beat = math.sin(2 * math.pi * 2 * t)
    sway = 2.2 * math.sin(2 * math.pi * t)
    bounce = 1.2 * abs(math.sin(2 * math.pi * 2 * t))
    hip = np.array([16 + sway, 23 + bounce])
    neck = np.array([16 + sway * 0.4, 12 + bounce])
    head = neck + np.array([0.6 * sway * 0.3, -4.2])
    sh_l, sh_r = neck + np.array([-3, 1]), neck + np.array([3, 1])

    def limb(base, a1, l1, a2, l2):
        j = base + l1 * np.array([math.cos(a1), math.sin(a1)])
        e = j + l2 * np.array([math.cos(a1 + a2), math.sin(a1 + a2)])
        return j, e

    up = -math.pi / 2
    el_l, ha_l = limb(sh_l, up - 0.9 + 0.9 * math.sin(2 * math.pi * t), 5, -0.9 + 0.6 * beat, 5)
    el_r, ha_r = limb(sh_r, up + 0.9 + 1.4 * math.sin(2 * math.pi * t + math.pi), 5, 0.8 - 0.5 * beat, 5)
    kn_l, ft_l = limb(hip + np.array([-1.5, 0]), math.pi / 2 + 0.35 + 0.25 * beat, 7, -0.3 - 0.35 * beat, 7)
    kn_r, ft_r = limb(hip + np.array([1.5, 0]), math.pi / 2 - 0.35 + 0.25 * beat, 7, 0.3 + 0.35 * beat, 7)
    # floor: a spotlight and a ring that pulses on the beat
    D.put(c, D.ellipse_mask(c, 16, 37.5, 11, 2.2), _c(CYAN, 0.3))
    pr = 6 + 8 * ((2 * t) % 1.0)
    D.put(c, D.ring_mask(c, 16, 37.5, pr, pr * 0.22, 1.0), _c(CYAN, 0.7 * (1 - (2 * t) % 1.0)))
    body = pixel.Canvas(c.w, c.h, (0, 0, 0, 0))
    col = _c(PINK, 0.9)
    for a, b, w in ((hip, neck, 4.2), (sh_l, el_l, 2.4), (el_l, ha_l, 2.0), (sh_r, el_r, 2.4), (el_r, ha_r, 2.0),
                    (hip + (-1.5, 0), kn_l, 2.8), (kn_l, ft_l, 2.4), (hip + (1.5, 0), kn_r, 2.8), (kn_r, ft_r, 2.4),
                    (sh_l, sh_r, 2.0)):
        D.put(body, D.line_mask(body, a[0], a[1], b[0], b[1], w), col)
    D.put(body, D.disc_mask(body, head[0], head[1], 3.2), col)
    tail = head + np.array([-3.5 - 1.5 * beat, 1.0])
    D.put(body, D.line_mask(body, head[0] - 2, head[1] - 1, tail[0], tail[1], 2.0), _c(MAGENTA, 0.9))
    D.put(body, D.poly_mask(body, [tuple(hip + (-4, -1)), tuple(hip + (4, -1)), tuple(hip + (5.5, 4)),
                                   tuple(hip + (-5.5, 4))]), _c(MAGENTA, 0.85))
    D.edge(body, _c(PINK_HI, 1.0))
    D.layer_over(c, body)
    D.corners(c, _c(CYAN, 0.8), 4, 0)
    return c


def dancer_sheet():
    n = 16
    sh = pixel.SpriteSheet(32, 40, n + 1)
    for i in range(n):
        dancer_frame(sh.frame(i), i, n)
    sh.frame(n).stamp(D.glitch(sh.frame(3), seed=64), 0, 0, use_alpha=False)
    seq = _lap_with_glitch(list(range(n)), 6, 3, 9, [n])
    return Sheet(sh, seq, 3, [n]).check()


# ----------------------------------------------------------------------------- crawl


def crawl_message():
    """The crawl's text, padded with spaces to a multiple of 8 glyphs (so it scrolls a
    whole number of texels a frame)."""
    msg = NAMES["koi"] + " " + KANA["crawl"] + " OPEN LATE 2F "
    while len(msg) % 8:
        msg += " "
    return msg


def crawl_sheet(frames=None, fw=40):
    """The ticker crawl. T09 (P-02): by default one frame per glyph, so the text steps a
    whole glyph at a time like an LED ticker (it stepped 4 texels, cutting letters mid-glyph;
    a 1- or 2-texel step needs a sheet wider than pixel.SHEET_MAX). Same speed as before:
    32 glyphs a loop."""
    msg = say(crawl_message())
    if frames is None:
        frames = len(msg)
    adv = font.GLYPH_W + 1
    period = len(msg) * adv
    step = period // frames
    assert step * frames == period, "crawl period %d does not split into %d frames" % (period, frames)
    strip = pixel.Canvas(period * 2 + fw, 9, (0, 0, 0, 0))
    for rep in range(3):
        x = rep * period
        for k, ch in enumerate(msg):
            col = PINK if ord(ch) >= font.KANA_BASE else YELLOW
            strip.text(ch, x + k * adv, 1, col)
    for x in range(0, strip.w, 2):
        strip.pixel(x, 0, _c(CYAN, 0.55))
        strip.pixel(x + 1, 8, _c(CYAN, 0.55))
    sh = pixel.SpriteSheet(fw, 9, frames)
    for i in range(frames):
        sh.frame(i).stamp(strip.a[:, i * step:i * step + fw], 0, 0, use_alpha=False)
    return Sheet(sh, list(range(frames)), anim.LOOP_FRAMES // frames, []).check()


SHEETS = {
    "koi": koi_sheet,
    "face": face_sheet,
    "can": can_sheet,
    "ramen": ramen_sheet,
    "dancer": dancer_sheet,
    "crawl": crawl_sheet,
}
"""Every hologram sheet maker, by kind."""
