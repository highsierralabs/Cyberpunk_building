"""The life at each apartment door: a doormat, shoes, an umbrella stand, potted plants,
delivery boxes, laundry on the railing and under the canopy, a stool, a scooter, a
security gate. Every door gets its own set (by its number), so each reads as someone's.

Everything stands on the gallery's walkway in front of the kerb (y -0.2 .. -0.65), or hangs
from the railing (y about -1.41), leaving the walkway between clear.
"""
import math

from cpb.core import layout as L, materials as cm

from . import textures as T
from .facade import DOOR_W, FRAME
from .gallery import CANOPY_Z, KERB, RAIL_Y
from .mesh import Mesh

FRONT = L.GALLERIES[0].y1 - KERB[0]   # the kerb's street face: clutter stands in front of it

# per door: (mat word, shoe pairs, umbrellas ('stand' n | 'lean'), plants, boxes, railing laundry, extras)
PLANS = {
    "101": ("HI", 2, ("stand", 2), 2, 1, "towel", ("scooter", "tarp")),
    "102": ("", 2, None, 3, 0, "shirt", ("hanging_pot",)),
    "103": ("HOME", 3, ("lean", 1), 1, 2, None, ("stool",)),
    "201": ("", 2, ("stand", 3), 3, 0, None, ("laundry_pole",)),
    "202": ("OK", 1, None, 1, 1, "towel", ("gate", "bag")),
    "203": ("YO", 2, ("stand", 1), 2, 0, "towel", ("washer", "blind")),
}


class _Mats:
    """Small shared prop materials, made on first use."""

    def __init__(self, ctx, rnd):
        self.ctx, self.rnd, self.cache = ctx, rnd, {}

    def get(self, key, make, roughness=0.7, metallic=0.0, alpha=False):
        if key not in self.cache:
            self.cache[key] = cm.pixel_surface(self.ctx.name(key), T.img(key, make()), roughness=roughness,
                                               metallic=metallic, alpha=alpha)
        return self.cache[key]

    def cloth(self, i):
        return self.get("cloth%d" % i, lambda: T.cloth(self.rnd, ("stripes", "check", "plain", "dots")[i % 4]), 0.9)

    def leaf(self, i):
        return self.get("leaf%d" % i, lambda: T.leaf(self.rnd), 0.6)

    def pot(self, i):
        return self.get("pot%d" % i, lambda: T.pot(self.rnd), 0.7)

    def shoe(self, i):
        cols = ["#1c1c22", "#d8d8dc", "#7a1f2a", "#2d4a6e", "#c9a227", "#4a4a2a"]
        return self.get("shoe%d" % i, lambda: T.rubber(self.rnd, cols[i % len(cols)]), 0.6)

    def card(self, i):
        return self.get("card%d" % i, lambda: T.cardboard(self.rnd), 0.9)

    def shirt(self, i):
        kinds = ("tshirt", "towel", "trousers", "tshirt", "dress")
        return self.get("laundry%d" % i, lambda: T.shirt(self.rnd, kinds[i % len(kinds)]), 0.9, alpha=True)


def _plant(m, x, y, z, rnd, pot_mat, leaf_mat):
    r = rnd.uniform(0.09, 0.15)
    h = rnd.uniform(0.16, 0.3)
    m.prism((x, y, z), r * 0.8, h, 6, radius_top=r, mat=pot_mat)
    top = z + h
    kind = rnd.choice(["bush", "blades", "palm"])
    if kind == "bush":
        m.prism((x, y, top - 0.02), r * 1.1, rnd.uniform(0.15, 0.28), 6, radius_top=r * 0.5, mat=leaf_mat,
                rot=rnd.uniform(0, 1))
        n, ln, spread = 4, 0.25, 0.5
    elif kind == "blades":
        n, ln, spread = 6, rnd.uniform(0.35, 0.6), 0.25
    else:
        n, ln, spread = 5, rnd.uniform(0.4, 0.7), 0.9
    for k in range(n):
        a = 2 * math.pi * k / n + rnd.uniform(-0.3, 0.3)
        s = spread * rnd.uniform(0.6, 1.2)
        m.prism((x, y, top - 0.02), 0.035, ln, 3, radius_top=0.0, mat=leaf_mat,
                axis=(math.cos(a) * s, math.sin(a) * s, 1.0))
    return top


def _umbrella(m, base, tilt, mat_cloth, mat_dark):
    x, y, z = base
    tx, ty = tilt
    ax = (tx, ty, -1.0)
    top = (x - tx * 0.6, y - ty * 0.6, z + 0.6)
    m.prism(top, 0.05, 0.62, 6, radius_top=0.0, mat=mat_cloth, axis=ax)
    hx, hy, hz = top
    m.tube([(hx, hy, hz), (hx - tx * 0.22, hy - ty * 0.22, hz + 0.22), (hx - tx * 0.22 + 0.05, hy, hz + 0.27),
            (hx - tx * 0.22 + 0.08, hy, hz + 0.22)], 0.012, 4, mat_dark)


def build(ctx, M, facade_out):
    """Dress every door. facade_out: what `facade.build` returned (the doors' units)."""
    rnd = ctx.child_rng("life")
    mats = _Mats(ctx, rnd)
    for g in L.GALLERIES:
        for u in facade_out["units"][g.level]:
            _door_life(ctx, M, mats, g, u)
    _flower_boxes(ctx, M, mats, rnd)


def _flower_boxes(ctx, M, mats, rnd):
    """Flower boxes hooked inside the top gallery's railing, the plants showing over it."""
    g = L.GALLERIES[-1]
    m = Mesh()
    slots = [M["steel_grey"], mats.pot(1), mats.leaf(0), mats.leaf(1), mats.leaf(2)]
    for x in (1.45, 2.95):
        top = g.z + 1.07
        m.box(x - 0.35, x + 0.35, RAIL_Y + 0.04, RAIL_Y + 0.2, top - 0.22, top - 0.02, 1)
        for hx in (x - 0.25, x + 0.25):
            m.box(hx - 0.01, hx + 0.01, RAIL_Y - 0.02, RAIL_Y + 0.2, top - 0.02, top + 0.06, 0)
        for k in range(4):
            _plant_tuft(m, x - 0.27 + k * 0.18, RAIL_Y + 0.12, top - 0.04, rnd, 2 + k % 3)
    m.make(ctx, "flower_boxes", slots, density=64)


def _plant_tuft(m, x, y, z, rnd, leaf):
    for k in range(5):
        a = 2 * math.pi * k / 5 + rnd.uniform(-0.4, 0.4)
        s = rnd.uniform(0.3, 0.8)
        m.prism((x, y, z), 0.03, rnd.uniform(0.2, 0.38), 3, radius_top=0.0, mat=leaf,
                axis=(math.cos(a) * s, math.sin(a) * s, 1.0))


def _door_life(ctx, M, mats, g, u):
    num = u["number"]
    rnd = ctx.child_rng("life." + num)
    word, pairs, umb, plants, boxes, laundry, extras = PLANS.get(num, ("", 1, None, 1, 0, None, ()))
    dx, wx = u["door_x"], u["win_x"]
    sdir = 1.0 if wx > dx else -1.0
    z = g.z
    y0 = FRONT
    # material slots of this door's mesh
    slots = [M["steel_grey"]]

    def slot(mat):
        if mat not in slots:
            slots.append(mat)
        return slots.index(mat)

    m = Mesh()
    # the doormat
    mat_m = cm.pixel_surface(ctx.name("mat_" + num), T.img("mat_" + num, T.mat_design(rnd, word)), roughness=0.95)
    m.box(dx - 0.3, dx + 0.3, y0 - 0.42, y0 - 0.04, z, z + 0.015, slot(mat_m), rects={"top": (0, 0, 1, 1)})
    # shoes, in pairs beside the mat on the side away from the window, toes to the wall
    sx = dx - sdir * (DOOR_W / 2 + 0.02)
    for p in range(pairs):
        sm = slot(mats.shoe(rnd.randrange(6)))
        rz = rnd.uniform(-0.3, 0.3)
        px, py = (sx, y0 - 0.17 - p * 0.29) if p < 2 else (dx + 0.12, y0 - 0.25)
        for side in (-0.06, 0.06):
            m.obox((px + side, py + rnd.uniform(-0.02, 0.02), z + (0.04 if p < 2 else 0.055)), (0.1, 0.26, 0.08),
                   rot_z=rz + rnd.uniform(-0.1, 0.1), mat=sm, rect=(0, 0, 1, 1))
    # along the wall from the door's lock side: the umbrella stand, boxes, plants, packed so
    # nothing overlaps and nothing passes the apartment's far edge
    far = u["unit"][1] if sdir > 0 else u["unit"][0]
    cursor = [dx + sdir * (DOOR_W / 2 + FRAME + 0.04)]

    def place(width):
        c = cursor[0] + sdir * width / 2
        if sdir * (cursor[0] + sdir * width - far) > -0.05:
            return None
        cursor[0] += sdir * (width + 0.03)
        return c

    if umb:
        kind, n = umb
        dark = slot(M["steel_grey"])
        if kind == "stand":
            ex_ = place(0.26)
            if ex_ is not None:
                stand = slot(mats.pot(4 + (int(num) % 3)))
                m.prism((ex_, y0 - 0.16, z), 0.12, 0.42, 8, mat=stand, caps=True)
                for k in range(n):
                    a = k * 2.1
                    _umbrella(m, (ex_ + math.cos(a) * 0.04, y0 - 0.16 + math.sin(a) * 0.04, z + 0.05),
                              (math.cos(a) * 0.12, math.sin(a) * 0.12), slot(mats.cloth(rnd.randrange(8))), dark)
        else:
            ex_ = place(0.12)
            if ex_ is not None:
                _umbrella(m, (ex_, y0 - 0.05, z), (0.0, 0.32), slot(mats.cloth(rnd.randrange(8))), dark)
    if "washer" in extras:
        wx_ = place(0.62)
        if wx_ is not None:
            wm = slot(mats.get("washer", T.washer, 0.4, 0.1))
            m.box(wx_ - 0.3, wx_ + 0.3, y0 - 0.62, y0 - 0.02, z + 0.03, z + 0.86, wm,
                  rects={k: (0, 0, 1, 1) for k in ("front", "back", "left", "right", "top")})
            m.box(wx_ - 0.28, wx_ + 0.28, y0 - 0.6, y0 - 0.04, z, z + 0.03, slot(M["steel_grey"]))
            m.tube([(wx_ + 0.2, y0 - 0.02, z + 0.5), (wx_ + 0.22, -0.05, z + 0.4), (wx_ + 0.3, -0.05, z + 0.17)],
                   0.015, 4, slot(M["cable"]))
    if boxes:
        bx = place(0.46)
        bz = z
        for k in range(boxes if bx is not None else 0):
            s3 = (rnd.uniform(0.3, 0.42) * (1 - 0.2 * k), rnd.uniform(0.25, 0.33), rnd.uniform(0.18, 0.28))
            m.obox((bx, y0 - 0.2, bz + s3[2] / 2), s3, rot_z=rnd.uniform(-0.25, 0.25), mat=slot(mats.card(k % 2)),
                   rect=(0, 0, 1, 1))
            bz += s3[2]
    for k in range(plants):
        px = place(0.3)
        if px is None:
            break
        _plant(m, px, y0 - 0.17 - (k % 2) * 0.1, z, rnd, slot(mats.pot(rnd.randrange(4))), slot(mats.leaf(k % 3)))
    # laundry draped over the railing in front of the door
    if laundry:
        cl = slot(mats.cloth(rnd.randrange(8)))
        lx = dx + rnd.uniform(-0.3, 0.3)
        top = z + 1.07 + 0.04
        w = 0.55 if laundry == "towel" else 0.5
        dn = 0.55 if laundry == "towel" else 0.45
        m.face([(lx - w / 2, RAIL_Y - 0.04, top - dn), (lx + w / 2, RAIL_Y - 0.04, top - dn),
                (lx + w / 2, RAIL_Y - 0.04, top), (lx - w / 2, RAIL_Y - 0.04, top)], (0, 0, 1, 1), cl)
        m.face([(lx + w / 2, RAIL_Y + 0.04, top - dn * 0.7), (lx - w / 2, RAIL_Y + 0.04, top - dn * 0.7),
                (lx - w / 2, RAIL_Y + 0.04, top), (lx + w / 2, RAIL_Y + 0.04, top)], (0, 0, 1, 0.7), cl)
        m.face([(lx - w / 2, RAIL_Y - 0.04, top), (lx + w / 2, RAIL_Y - 0.04, top),
                (lx + w / 2, RAIL_Y + 0.04, top), (lx - w / 2, RAIL_Y + 0.04, top)], (0, 0.95, 1, 1), cl)
    for ex in extras:
        if ex == "hanging_pot":
            hx = dx - sdir * 0.6
            m.box(hx - 0.25, hx + 0.25, RAIL_Y + 0.03, RAIL_Y + 0.2, z + 0.85, z + 1.05, slot(mats.pot(2)))
            for k in range(3):
                _plant(m, hx - 0.15 + k * 0.15, RAIL_Y + 0.12, z + 1.0, rnd, slot(mats.pot(2)), slot(mats.leaf(k)))
        elif ex == "stool":
            sxx = wx + sdir * 0.05
            sy = y0 - 0.55
            for ddx, ddy in ((-0.12, -0.12), (0.12, -0.12), (0.12, 0.12), (-0.12, 0.12)):
                m.tube([(sxx + ddx, sy + ddy, z), (sxx + ddx * 0.7, sy + ddy * 0.7, z + 0.42)], 0.015, 4,
                       slot(M["steel_grey"]))
            m.prism((sxx, sy, z + 0.42), 0.16, 0.04, 8, mat=slot(mats.pot(3)))
            m.prism((sxx + 0.04, sy, z + 0.46), 0.05, 0.02, 6, radius_top=0.06, mat=slot(M["steel_grey"]))
        elif ex == "gate":
            gx0, gx1 = dx - DOOR_W / 2 - FRAME, dx + DOOR_W / 2 + FRAME
            gm = slot(M["steel_grey"])
            gy0, gy1 = -0.08, -0.05
            for x in (gx0, gx1 - 0.03):
                m.box(x, x + 0.03, gy0, gy1, z + KERB[1], z + KERB[1] + 2.2, gm)
            for zz in (z + KERB[1] + 0.05, z + KERB[1] + 1.1, z + KERB[1] + 2.17):
                m.box(gx0, gx1, gy0, gy1, zz, zz + 0.03, gm)
            nb = 9
            for k in range(1, nb):
                bx = gx0 + (gx1 - gx0) * k / nb
                m.box(bx - 0.008, bx + 0.008, gy0 + 0.005, gy1 - 0.005, z + KERB[1] + 0.05, z + KERB[1] + 2.2, gm)
            m.box(dx + 0.3, dx + 0.36, gy0 - 0.03, gy0, z + KERB[1] + 1.0, z + KERB[1] + 1.12, slot(M["steel"]))
        elif ex == "bag":
            bxx = dx - sdir * (DOOR_W / 2 + 0.25)
            bag = slot(mats.get("binbag", lambda: T.C(8, 8, "#15161b").dither("#2a2c34", 0.3, seed=7), 0.3))
            m.prism((bxx, y0 - 0.5, z), 0.17, 0.32, 6, radius_top=0.07, mat=bag)
            m.prism((bxx, y0 - 0.5, z + 0.32), 0.07, 0.08, 4, radius_top=0.02, mat=bag)
        elif ex == "scooter":
            scx, scy = wx + sdir * 0.1, y0 - 0.5
            red = slot(mats.shoe(2))
            m.cbox((scx, scy, z + 0.08), (0.6, 0.12, 0.03), red)
            m.ring((scx - 0.3, scy, z + 0.06), 0.06, "y", 6, 0.02, 3, slot(M["steel_grey"]))
            m.ring((scx + 0.3, scy, z + 0.06), 0.06, "y", 6, 0.02, 3, slot(M["steel_grey"]))
            m.tube([(scx + 0.3, scy, z + 0.08), (scx + 0.26, scy, z + 0.75)], 0.015, 4, red)
            m.tube([(scx + 0.26, scy - 0.18, z + 0.75), (scx + 0.26, scy + 0.18, z + 0.75)], 0.015, 4, red)
        elif ex in ("tarp", "blind"):
            # a privacy screen tied inside the railing in front of the window
            tm = slot(mats.get(ex, getattr(T, ex), 0.7 if ex == "tarp" else 0.85))
            x0_, x1_ = sorted((wx - 0.55, wx + 0.55))
            sy_ = RAIL_Y + 0.035
            top_ = z + 1.05 if ex == "tarp" else z + 1.0
            m.face([(x0_, sy_, z + 0.08), (x1_, sy_, z + 0.08), (x1_, sy_, top_), (x0_, sy_, top_)], None, tm)
            if ex == "blind":
                m.tube([(x0_, sy_ - 0.02, top_ + 0.03), (x1_, sy_ - 0.02, top_ + 0.03)], 0.03, 6, tm)
        elif ex == "laundry_pole":
            _laundry_pole(ctx, M, mats, g, rnd)
    o = m.make(ctx, "life_" + num, slots, density=64)
    o["stairway_life"] = num


def _laundry_pole(ctx, M, mats, g, rnd):
    """A pole hung under the canopy with shirts and towels on hangers."""
    x0, x1 = 0.7, 2.6
    y = -1.0
    z = CANOPY_Z[0] + (CANOPY_Z[1] - CANOPY_Z[0]) * (1 - (-y) / 1.65) - 0.45
    m = Mesh()
    m.tube([(x0, y, z), (x1, y, z)], 0.015, 4, 0)
    for x in (x0 + 0.05, x1 - 0.05):
        m.tube([(x, y, z), (x, y, z + 0.42)], 0.006, 3, 0)
    slots = [M["steel_grey"]]
    n = 5
    for k in range(n):
        sh = mats.shirt(k)
        if sh not in slots:
            slots.append(sh)
        cx = x0 + 0.2 + k * (x1 - x0 - 0.4) / (n - 1) + rnd.uniform(-0.05, 0.05)
        w, h = 0.4, 0.5
        yy = y + 0.012 * k
        ht = z - 0.08
        m.tube([(cx, y, z), (cx, y, ht + 0.03)], 0.004, 3, 0, caps=False)
        m.tube([(cx - w * 0.45, yy, ht - 0.02), (cx, yy, ht + 0.03), (cx + w * 0.45, yy, ht - 0.02)], 0.006, 3, 0)
        m.face([(cx - w / 2, yy, ht - h), (cx + w / 2, yy, ht - h), (cx + w / 2, yy, ht),
                (cx - w / 2, yy, ht)], (0, 0, 1, 1), slots.index(sh))
    m.make(ctx, "laundry_pole", slots, density=64)
