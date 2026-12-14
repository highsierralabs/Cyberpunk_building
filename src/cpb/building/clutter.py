"""What hangs on the facade: balconies and their clutter, air-conditioners with drip
stains, downpipes, conduits and cable bundles, posters and tags on the ground-floor piers."""
import math

from cpb.core import geom, layout as L, materials

from . import plan, tex
from .mesh import MB

FL = L.FLOOR_LEVELS


# ----------------------------------------------------------------------------- small props

def plant_pots(mb, x0, x1, y, z, rng, mi_pot, mi_leaf, n=None):
    n = n or rng.randint(2, 4)
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n + rng.uniform(-0.08, 0.08)
        r = rng.uniform(0.12, 0.2)
        h = rng.uniform(0.2, 0.35)
        mb.prism(x, y, z, r, h, 6, mi_pot, r_top=r * 1.15)
        tall = rng.random() < 0.4
        lh = rng.uniform(0.5, 0.9) if tall else rng.uniform(0.2, 0.4)
        mb.prism(x, y, z + h, r * 1.3, lh * 0.6, 5, mi_leaf, r_top=r * 1.6, rot=rng.uniform(0, 1))
        mb.prism(x, y, z + h + lh * 0.6, r * 1.6, lh * 0.4, 5, mi_leaf, r_top=r * 0.4, rot=rng.uniform(0, 1))


def chair(mb, x, y, z, mi, turn=0.0):
    s, h = 0.42, 0.45
    mb.box(x - s / 2, x + s / 2, y - s / 2, y + s / 2, z + h - 0.04, z + h, mi)
    mb.box(x - s / 2, x + s / 2, y + s / 2 - 0.04, y + s / 2, z + h, z + h + 0.42, mi)
    for lx in (x - s / 2, x + s / 2 - 0.04):
        for ly in (y - s / 2, y + s / 2 - 0.04):
            mb.box(lx, lx + 0.04, ly, ly + 0.04, z, z + h - 0.04, mi)


def crates(mb, x, y, z, rng, mi):
    h = 0.0
    for k in range(rng.randint(2, 3)):
        s = rng.uniform(0.35, 0.5)
        dx = rng.uniform(-0.05, 0.05)
        mb.box(x - s / 2 + dx, x + s / 2 + dx, y - s / 2, y + s / 2, z + h, z + h + s * 0.8, mi)
        h += s * 0.8


def bicycle(mb, x, y, z, mi):
    """A bicycle standing along X: wheels as low-poly rings, a frame of tubes."""
    r = 0.33
    for cx in (x - 0.5, x + 0.5):
        pts = [(cx + r * math.cos(2 * math.pi * k / 10), y, z + r + r * math.sin(2 * math.pi * k / 10))
               for k in range(11)]
        mb.tube(pts, 0.022, 3, mi, caps=False)
    hz = z + r
    seat = (x - 0.15, y, hz + 0.5)
    bar = (x + 0.38, y, hz + 0.55)
    crank = (x, y, hz)
    mb.tube([(x - 0.5, y, hz), crank, seat, (x - 0.5, y, hz)], 0.02, 3, mi, caps=False)
    mb.tube([crank, (x + 0.35, y, hz + 0.45), (x + 0.5, y, hz)], 0.02, 3, mi, caps=False)
    mb.tube([seat, (x + 0.35, y, hz + 0.45), bar], 0.02, 3, mi, caps=False)
    mb.box(seat[0] - 0.1, seat[0] + 0.08, y - 0.05, y + 0.05, seat[2], seat[2] + 0.04, mi)
    mb.box(bar[0] - 0.02, bar[0] + 0.02, y - 0.25, y + 0.25, bar[2], bar[2] + 0.03, mi)


def grill(mb, x, y, z, mi):
    mb.prism(x, y, z + 0.55, 0.25, 0.18, 8, mi, r_top=0.28)
    for k in range(3):
        a = 2 * math.pi * k / 3
        mb.tube([(x + 0.22 * math.cos(a), y + 0.22 * math.sin(a), z), (x + 0.15 * math.cos(a), y + 0.15 * math.sin(a),
                                                                         z + 0.56)], 0.015, 3, mi)


def dish_mb(mb, x, y, z, r, mi, mi_arm, face=(0.0, -1.0), tilt=0.5):
    """A satellite dish on a short arm, its bowl facing `face` (xy) tilted up."""
    fx, fy = face
    n = math.hypot(fx, fy) or 1.0
    fx, fy = fx / n, fy / n
    depth = r * 0.35
    ring, rim = [], []
    cx, cy, cz = x, y, z
    # a shallow cone opening toward the face direction (tilted up by `tilt`)
    ax = (fx * math.cos(tilt), fy * math.cos(tilt), math.sin(tilt))
    up = (0.0, 0.0, 1.0)
    side = (ax[1] * up[2] - ax[2] * up[1], ax[2] * up[0] - ax[0] * up[2], ax[0] * up[1] - ax[1] * up[0])
    sl = math.sqrt(sum(c * c for c in side)) or 1.0
    side = tuple(c / sl for c in side)
    upv = (side[1] * ax[2] - side[2] * ax[1], side[2] * ax[0] - side[0] * ax[2], side[0] * ax[1] - side[1] * ax[0])
    base = len(mb.v)
    sides = 8
    for k in range(sides):
        a = 2 * math.pi * k / sides
        p = [(cx, cy, cz)[i] + ax[i] * depth + (side[i] * math.cos(a) + upv[i] * math.sin(a)) * r for i in range(3)]
        mb.v.append(tuple(p))
    mb.v.append((cx, cy, cz))
    apex = base + sides
    for k in range(sides):
        j = (k + 1) % sides
        mb.f.append((base + j, base + k, apex))
        mb.m.append(mi)
    mb.f.append(tuple(base + k for k in range(sides)))
    mb.m.append(mi)
    lnb = (cx + ax[0] * r * 1.1, cy + ax[1] * r * 1.1, cz + ax[2] * r * 1.1)
    mb.tube([(cx + ax[0] * depth - upv[0] * r * 0.9, cy + ax[1] * depth - upv[1] * r * 0.9,
              cz + ax[2] * depth - upv[2] * r * 0.9), lnb], 0.012, 3, mi_arm)
    mb.cbox(lnb, (0.05, 0.05, 0.05), mi_arm)
    mb.tube([(cx, cy, cz), (cx - fx * 0.15, cy - fy * 0.15, cz - 0.25)], 0.02, 4, mi_arm)


# ----------------------------------------------------------------------------- balconies

def balconies(ctx, S):
    out = []
    for b in plan.BALCONIES:
        rng = ctx.child_rng("balcony_" + b.name)
        z = b.z
        d = b.depth
        mb = MB()   # 0 slab, 1 railing frame
        mb.box(b.x0, b.x1, -d, 0.0, z - 0.16, z, 0)
        mb.box(b.x0, b.x1, -d, -d + 0.05, z + 0.98, z + 1.04, 1)
        mb.box(b.x0, b.x0 + 0.05, -d, 0.0, z + 0.98, z + 1.04, 1)
        mb.box(b.x1 - 0.05, b.x1, -d, 0.0, z + 0.98, z + 1.04, 1)
        for x in (b.x0, b.x1 - 0.05):
            mb.box(x, x + 0.05, -d, -d + 0.05, z, z + 0.98, 1)
        out.append(mb.emit(ctx, "balcony_" + b.name, [S["slab"], S["railing"]], z_ref=z - 0.16))
        rail = MB()
        y = -d + 0.025
        rail.quad([(b.x0, y, z), (b.x1, y, z), (b.x1, y, z + 0.98), (b.x0, y, z + 0.98)], 0)
        for x in (b.x0 + 0.025, b.x1 - 0.025):
            rail.quad([(x, 0.0, z), (x, -d, z), (x, -d, z + 0.98), (x, 0.0, z + 0.98)], 0)
        rail.emit(ctx, "railing_" + b.name, [S["railing_alpha"]], z_ref=z)
        # clutter on the floor of the balcony
        cl = MB()  # 0 pot, 1 leaf, 2 plastic, 3 crate, 4 steel, 5 plastic green, 6 ac, 7 dish
        spots = [b.x0 + 0.35, b.x0 + b.w * 0.5, b.x1 - 0.35]
        rng.shuffle(spots)
        for item, x in zip([c for c in b.clutter if c not in ("laundry", "lantern", "dish")], spots):
            if item == "plants":
                plant_pots(cl, x - 0.4, x + 0.4, -d + 0.25, z, rng, 0, 1)
            elif item == "chair":
                chair(cl, x, -0.55, z, 5 if rng.random() < 0.5 else 2)
            elif item == "crates":
                crates(cl, x, -0.3, z, rng, 3)
            elif item == "bike":
                bicycle(cl, b.x0 + b.w * 0.5, -0.25, z, 4)
            elif item == "grill":
                grill(cl, x, -0.6, z, 4)
            elif item == "ac":
                cl.box(x - 0.4, x + 0.4, -0.55, -0.05, z, z + 0.55, 6)
        if "dish" in b.clutter:
            dish_mb(cl, b.x1 - 0.35, -d + 0.1, z + 1.25, 0.32, 7, 4, face=(0.2, -1.0), tilt=0.6)
            cl.tube([(b.x1 - 0.35, -d + 0.1, z + 1.25), (b.x1 - 0.3, -d + 0.03, z + 1.0)], 0.02, 4, 4)
        mats = [S["pot"], S["foliage"], S["plastic"], S["crate"], S["steel"], S["plastic_g"], S["ac_body"], S["dish"]]
        cl.emit(ctx, "clutter_" + b.name, mats)
        if "laundry" in b.clutter:
            lz = z + 1.85
            line = MB()
            line.tube([(b.x0 + 0.05, -0.55, lz), (b.x0 + b.w * 0.5, -0.55, lz - 0.06), (b.x1 - 0.05, -0.55, lz)],
                      0.008, 3, 0)
            for x in (b.x0 + 0.05, b.x1 - 0.05):
                line.tube([(x, -0.55, z + 1.0), (x, -0.55, lz + 0.05)], 0.018, 4, 0)
            line.emit(ctx, "line_" + b.name, [S["cable"]], uv=None)
            lw = b.w - 0.3
            mat = S["laundry"] if rng.random() < 0.5 else S["laundry2"]
            geom.panel(ctx, "laundry_" + b.name, (lw, lw * 24 / 64), (b.x, -0.55, lz - lw * 12 / 64 - 0.03),
                       (0.0, -1.0, 0.0), mat)
        if b.name in plan.BALCONY_BULBS:
            door = next(o for o in plan.OPENINGS if o.balcony == b.name and o.kind == "door")
            bm = MB()
            others = [o for o in plan.OPENINGS if o.floor == b.floor and o is not door]
            bx = next(x for x in (door.x0 - 0.2, door.x1 + 0.2, door.x)
                      if b.x0 + 0.1 <= x <= b.x1 - 0.1 and all(x < o.x0 - 0.12 or x > o.x1 + 0.12 for o in others))
            bz = door.z1 + 0.12
            bm.box(bx - 0.05, bx + 0.05, -0.06, 0.0, bz - 0.05, bz + 0.07, 1)
            bm.prism(bx, -0.1, bz - 0.12, 0.045, 0.11, 6, 0, r_top=0.03)
            bm.box(bx - 0.015, bx + 0.015, -0.1, -0.02, bz - 0.02, bz + 0.01, 1)
            bm.emit(ctx, "bulb_" + b.name, [S["porch"], S["steel"]], uv=None)
        if "lantern" in b.clutter:
            lm = MB()
            lx = b.x1 - 0.5
            lm.tube([(lx, 0.0, z + 2.55), (lx, -0.7, z + 2.55), (lx, -0.7, z + 2.3)], 0.01, 3, 1)
            lm.prism(lx, -0.7, z + 2.05, 0.12, 0.25, 6, 0, r_top=0.1)
            lm.emit(ctx, "lantern_" + b.name, [S["lantern"], S["cable"]], uv=None)
    return out


WALL_DISHES = ((-2.4, 17.75, 0.27, (0.2, -1.0)), (3.05, 14.95, 0.24, (-0.3, -1.0)), (-7.2, 9.1, 0.25, (0.4, -1.0)))
"""Small satellite dishes on wall arms beside windows: x, z, radius, facing."""


def wall_dishes(ctx, S):
    mb = MB()
    for (x, z, r, face) in WALL_DISHES:
        dish_mb(mb, x, -0.45, z, r, 0, 1, face=face, tilt=0.45)
        mb.box(x - 0.04, x + 0.04, -0.45, 0.0, z - 0.3, z - 0.24, 1)
        mb.box(x - 0.06, x + 0.06, -0.03, 0.0, z - 0.38, z - 0.16, 1)
        mb.tube([(x + 0.05, -0.45, z - 0.25), (x + 0.12, -0.05, z - 0.6), (x + 0.12, -0.05, z - 1.2)], 0.01, 3, 2,
                caps=False)
    return mb.emit(ctx, "wall_dishes", [S["dish"], S["steel"], S["cable"]])


# ----------------------------------------------------------------------------- AC units

def _stain_length(x0, x1, z_bottom):
    """How far a drip stain may run down the wall from z_bottom before it meets an opening,
    a plain wall, the gallery zone or the slab edge."""
    stops = [plan.WALL_Z0 + 0.02]
    for o in plan.OPENINGS:
        if o.x0 < x1 and o.x1 > x0 and o.z1 <= z_bottom + 1e-6:
            stops.append(o.z1 + 0.14)
    for (a, b, c, d) in plan.plain_rects():
        if a < x1 and b > x0 and d <= z_bottom + 1e-6:
            stops.append(d)
    gz = L.GALLERY_ZONE
    if gz.x0 < x1 and gz.x1 > x0:
        stops.append(gz.z1 + 0.2)
    for bl in plan.BALCONIES:
        if bl.x0 < x1 and bl.x1 > x0 and bl.z <= z_bottom:
            stops.append(bl.z + 0.2)
    top_stop = max(s for s in stops if s <= z_bottom)
    return max(0.0, min(1.8, z_bottom - top_stop))


def ac_units(ctx, S):
    out = []
    for i, a in enumerate(plan.AC_UNITS):
        rng = ctx.child_rng(a.name)
        w, h, d = a.size
        x0, x1 = a.x - w / 2, a.x + w / 2
        z1 = a.z_top
        z0 = z1 - h
        mb = MB()  # 0 body, 1 bracket
        mb.box(x0, x1, -d, -0.02, z0, z1, 0, skip=("front",))
        for x in (x0 + 0.08, x1 - 0.12):
            mb.box(x, x + 0.04, -d + 0.05, 0.0, z0 - 0.04, z0, 1)
            mb.tube([(x + 0.02, -0.01, z0 - 0.3), (x + 0.02, -d + 0.1, z0 - 0.03)], 0.015, 3, 1)
        drip_x = x1 - 0.08 if rng.random() < 0.5 else x0 + 0.08
        mb.tube([(drip_x, -d + 0.1, z0), (drip_x, -d + 0.1, z0 - 0.12), (drip_x, -0.08, z0 - 0.28)], 0.012, 3, 1)
        out.append(mb.emit(ctx, a.name, [S["ac_body"], S["rusty"]]))
        img = tex.ac_front(50 + i).to_image(ctx.name(a.name + "_face"))
        fm = materials.pixel_surface(ctx.name(a.name + "_face"), img, roughness=0.6)
        geom.panel(ctx, a.name + "_face", (w, h), (a.x, -d - 0.001, (z0 + z1) / 2), (0.0, -1.0, 0.0), fm)
        ln = _stain_length(x0, x1, z0 - 0.02)
        if ln > 0.2:
            simg = tex.drip_stain(70 + i).to_image(ctx.name(a.name + "_stain"))
            sm = materials.pixel_surface(ctx.name(a.name + "_stain"), simg, roughness=0.4, alpha=True)
            geom.panel(ctx, a.name + "_stain", (w * 0.7, ln), (drip_x if abs(drip_x - a.x) < w * 0.3 else a.x,
                                                                -0.006, z0 - 0.02 - ln / 2), (0.0, -1.0, 0.0), sm)
    return out


# ----------------------------------------------------------------------------- pipes and cables

def pipes(ctx, S):
    out = []
    for name, pts in plan.DOWNPIPES:
        mb = MB()  # 0 pipe, 1 bracket
        mb.tube(pts, 0.075, 6, 0)
        top = pts[0]
        mb.box(top[0] - 0.16, top[0] + 0.16, top[1] - 0.12, -0.02, top[2] - 0.05, top[2] + 0.2, 0)
        bot = pts[-1]
        mb.box(bot[0] - 0.09, bot[0] + 0.09, bot[1] - 0.22, bot[1] + 0.09, 0.0, 0.12, 0)
        for (a, b) in zip(pts[:-1], pts[1:]):
            if abs(a[0] - b[0]) < 1e-6 and abs(a[2] - b[2]) > 1.0:
                zz0, zz1 = sorted((a[2], b[2]))
                z = zz0 + 1.0
                while z < zz1 - 0.3:
                    wall_y = -0.1 if z < plan.WALL_Z0 else 0.0
                    mb.box(a[0] - 0.1, a[0] + 0.1, a[1] - 0.02, wall_y, z, z + 0.06, 1)
                    z += 1.9
        out.append(mb.emit(ctx, name, [S["pipe"], S["rusty"]]))
    # a gas line over the café's slab edge with its meter, and a conduit up the middle
    mb = MB()
    mb.tube([(-7.45, -0.07, plan.WALL_Z0 + 0.12), (-0.45, -0.07, plan.WALL_Z0 + 0.12),
             (-0.45, -0.07, plan.WALL_Z0 + 0.5)], 0.035, 4, 0)
    mb.box(-0.62, -0.28, -0.2, 0.0, plan.WALL_Z0 + 0.5, plan.WALL_Z0 + 0.85, 1)
    out.append(mb.emit(ctx, "gas_line", [S["gas"], S["ac_body"]]))
    return out


def _catenary(p0, p1, sag, n=8):
    return geom.catenary(p0, p1, sag, n)


CABLE_RUNS = (
    # spandrel over floor 1 (left), under balcony b2
    [((-7.55, -0.1, 6.98), (-3.2, -0.1, 6.98), 0.16), ((-3.2, -0.1, 6.98), (-0.25, -0.1, 6.95), 0.14)],
    # floor 3 to 4 spandrel, right
    [((0.45, -0.1, 12.95), (3.5, -0.1, 12.98), 0.2), ((3.5, -0.1, 12.98), (7.1, -0.1, 12.95), 0.24)],
    # floor 4 to 5 spandrel, left (over the hologram's wall)
    [((-7.6, -0.1, 15.95), (-3.9, -0.1, 15.92), 0.2), ((-3.9, -0.1, 15.92), (-0.3, -0.1, 15.95), 0.18)],
)


def cables(ctx, S):
    out = []
    mb = MB()
    for k, run in enumerate(CABLE_RUNS):
        for j, (a, b, sag) in enumerate(run):
            for c in range(3):
                off = (0.0, -0.025 * c, -0.03 * c)
                pa = tuple(p + o for p, o in zip(a, off))
                pb = tuple(p + o for p, o in zip(b, off))
                mb.tube(_catenary(pa, pb, sag + 0.04 * c), 0.014 + 0.004 * (c % 2), 3, 0, caps=False)
            mb.box(a[0] - 0.05, a[0] + 0.05, a[1] - 0.04, 0.0, a[2] - 0.1, a[2] + 0.04, 1)
        last = run[-1][1]
        mb.box(last[0] - 0.05, last[0] + 0.05, last[1] - 0.04, 0.0, last[2] - 0.1, last[2] + 0.04, 1)
    # a vertical bundle down the middle beside the downpipe, clipped to the wall
    x = -0.2
    for c in range(3):
        mb.tube([(x - 0.03 * c, -0.07 - 0.02 * c, plan.CORNICE_Z0 - 0.05), (x - 0.03 * c, -0.07 - 0.02 * c, 4.5)],
                0.013, 3, 0, caps=False)
    z = 5.0
    while z < plan.CORNICE_Z0 - 0.3:
        mb.box(x - 0.1, x + 0.03, -0.13, 0.0, z, z + 0.05, 1)
        z += 1.5
    mb.box(x - 0.18, x + 0.12, -0.16, 0.0, 4.45, 4.85, 1)
    out.append(mb.emit(ctx, "cables", [S["cable"], S["steel"]]))
    return out


# ----------------------------------------------------------------------------- posters and tags

def street_level(ctx, S):
    """Posters, stickers and tags on the ground-floor piers and the slab edge."""
    rng = ctx.child_rng("posters")
    k = 0
    for name, b in L.PIERS.items():
        y = b.y0 - 0.004
        cx = (b.x0 + b.x1) / 2
        w = b.x1 - b.x0 - 0.06
        if name == "middle":
            cx, w = -0.08, 0.38
        z = 1.1 + rng.uniform(0, 0.3)
        for layer in range(2 if name != "middle" else 3):
            pw = min(w, rng.uniform(0.3, 0.5))
            ph = pw * 1.5
            img = tex.poster(900 + k, 16, 24).to_image(ctx.name("poster_%d" % k))
            mat = materials.pixel_surface(ctx.name("poster_%d" % k), img, roughness=0.8, alpha=True)
            geom.panel(ctx, "poster_%d" % k, (pw, ph), (cx + rng.uniform(-0.03, 0.03), y - 0.002 * layer, z),
                       (0.0, -1.0, 0.0), mat)
            z += ph * rng.uniform(0.55, 0.95)
            k += 1
        timg = tex.tag_graffiti(950 + k, 32, 16).to_image(ctx.name("tag_%s" % name))
        tm = materials.pixel_surface(ctx.name("tag_%s" % name), timg, roughness=0.6, alpha=True)
        geom.panel(ctx, "tag_%s" % name, (w, w * 0.5), (cx, y - 0.01, 0.55), (0.0, -1.0, 0.0), tm)
    b = L.PIERS["right"]
    pimg = tex.number_plate("27").to_image(ctx.name("number_plate"))
    pm = materials.pixel_surface(ctx.name("number_plate"), pimg, roughness=0.25)
    geom.panel(ctx, "number_plate", (0.32, 0.22), ((b.x0 + b.x1) / 2, b.y0 - 0.008, 2.95), (0.0, -1.0, 0.0), pm)
    se = L.SLAB_EDGE
    timg = tex.tag_graffiti(990, 64, 20).to_image(ctx.name("tag_slab"))
    tm = materials.pixel_surface(ctx.name("tag_slab"), timg, roughness=0.6, alpha=True)
    geom.panel(ctx, "tag_slab", (1.3, 0.32), (-7.0, se.y0 - 0.004, (se.z0 + se.z1) / 2), (0.0, -1.0, 0.0), tm)
