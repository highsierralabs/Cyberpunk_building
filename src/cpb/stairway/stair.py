"""The exterior steel stair (core.layout.STAIR): treads, landings, cut stringers, posts,
railings and the landing lamps; and the railing builder the galleries share.

Material indices in the frame and railing meshes: 0 painted steel, 1 grey steel, 2 wire mesh.
"""
import math

from cpb.core import layout as L
from cpb.core.scene import tag

from .mesh import Mesh

RAIL_H = 1.05
POST = 0.05
LANE0, LANE1 = L.STAIR.lane_y0, L.STAIR.lane_y1
OUT_Y = LANE0 - 0.025          # the outer railing's line, over the outer stringer
IN_Y = LANE1 + 0.025           # the inner railing's line
POST_Y = LANE0 - 0.075         # the support posts, just outside the outer stringer
STRINGER_T = 0.05
NOSING = 0.02
TREAD_T = 0.04
INNER_RAIL_END_X = 4.2
"""Flight 1's inner rail ends under gallery 0's front edge; the gallery's railing guards above."""


def tread_boxes(flight):
    """[(x0, x1, z_top)] of a flight's treads, from the layout."""
    return [flight.tread(i) for i in range(1, flight.risers)]


def rail_run(m, p0, p1, z0, z1, posts=True, infill=True, spacing=1.2, h=RAIL_H, end_posts=(True, True),
             mid=True):
    """A railing from p0 (x, y) at base height z0 to p1 at z1 (a sloped run when they
    differ): vertical posts, a top rail, a mid rail and a wire-mesh infill."""
    (x0, y0), (x1, y1) = p0, p1
    length = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(round(length / spacing)))
    if posts:
        for k in range(n + 1):
            if (k == 0 and not end_posts[0]) or (k == n and not end_posts[1]):
                continue
            t = k / n
            x, y, z = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t
            m.box(x - POST / 2, x + POST / 2, y - POST / 2, y + POST / 2, z, z + h, 0)
    m.tube([(x0, y0, z0 + h + 0.02), (x1, y1, z1 + h + 0.02)], 0.03, 4, 1)
    if mid:
        m.tube([(x0, y0, z0 + 0.08), (x1, y1, z1 + 0.08)], 0.018, 4, 0)
    if infill:
        a, b = 0.1, h - 0.06
        m.face([(x0, y0, z0 + a), (x1, y1, z1 + a), (x1, y1, z1 + b), (x0, y0, z0 + b)], None, 2)
    return m


def _stringer(m, fl, y0, y1):
    """A cut stringer: the flight's step profile on top, a straight sloped edge below, from
    the foot to the landing; a solid plate between y0 and y1."""
    xs, _, zs = fl.start
    run, rise, n = fl.run, fl.rise, fl.risers
    xe = xs + run * (n - 1)
    ze = zs + rise * n
    k = rise / run
    D = 0.32
    seat = TREAD_T  # the teeth stop under the treads
    pts = [(xs, zs)]
    for i in range(1, n):
        a = xs + run * (i - 1)
        z = zs + rise * i - seat
        pts.append((a, z))
        pts.append((a + run, z))
    pts.append((xe, ze - seat))
    pts.append((xe, ze - rise - D))
    pts.append((xs + D / k, zs))
    # pts run clockwise seen from the street (-Y): reversed for the street face
    m.face([(x, y0, z) for x, z in reversed(pts)], None, 0)
    m.face([(x, y1, z) for x, z in pts], None, 0)
    for i in range(len(pts)):
        (ax, az), (bx, bz) = pts[i], pts[(i + 1) % len(pts)]
        m.face([(ax, y0, az), (bx, y0, bz), (bx, y1, bz), (ax, y1, az)], None, 0)


def _nosing_line(fl):
    """(x0, z0), (x1, z1): the line through the treads' front edges, from the foot to the top."""
    xs, _, zs = fl.start
    xe = xs + fl.run * (fl.risers - 1)
    return (xs, zs + fl.rise), (xe, zs + fl.rise * fl.risers)


def build(ctx, M):
    """The stair. Returns {"steps": [objects], "lamps": [(x, y, z)]}."""
    out = {"steps": [], "lamps": []}
    # ---- treads, one mesh a flight, tagged cpb_step
    for fi, fl in enumerate(L.STAIR.flights):
        t = Mesh()
        for x0, x1, z in tread_boxes(fl):
            t.box(x0 - NOSING, x1, LANE0 - 0.03, LANE1 + 0.03, z - TREAD_T, z, 0,
                  rects={"top": (0.0, 0.0, 1.0, 1.0), "front": (0.0, 0.0, 1.0, 1.0 / 64),
                         "left": (0.0, 0.0, 3.0 / 16, 1.0), "right": (0.5, 0.0, 1.0, 0.1),
                         "back": (0.0, 0.0, 1.0, 1.0 / 64)},
                  mats={"bottom": 1})
        o = t.make(ctx, "flight%d_treads" % (fi + 1), [M["tread"], M["plate"]], density=64)
        tag(o, "cpb_step", True)
        o["stairway_flight"] = fi + 1
        out["steps"].append(o)
    # ---- landings, tagged cpb_step
    for li, b in enumerate(L.STAIR.landings):
        g = Mesh()
        g.box(b.x0, b.x1, b.y0 - 0.03, b.y1 + 0.03, b.z1 - 0.06, b.z1, 0, mats={"top": 1})
        g.box(b.x0, b.x1, b.y0 - 0.03, b.y0 + 0.03, b.z0, b.z1 - 0.06, 0)
        g.box(b.x0, b.x1, b.y1 - 0.03, b.y1 + 0.03, b.z0, b.z1 - 0.06, 0)
        o = g.make(ctx, "landing%d" % li, [M["steel"], M["plate"]], density=64)
        tag(o, "cpb_step", True)
        out["steps"].append(o)
    # ---- frame: stringers, posts, braces
    f = Mesh()
    for fl in L.STAIR.flights:
        _stringer(f, fl, LANE0 - STRINGER_T, LANE0)
        _stringer(f, fl, LANE1, LANE1 + STRINGER_T)
    l0, l0b, l1 = L.STAIR.landings
    support = [(l0.x0, l0.z0), (l0.x1 - 0.025, l0.z0), (l0b.x0 + 0.025, l0b.z0), (l0b.x1, l0b.z0),
               (l1.x0, l1.z0), (l1.x1 - 0.025, l1.z0)]
    for x, ztop in support:
        f.box(x - 0.03, x + 0.03, POST_Y - 0.025, POST_Y + 0.025, 0.0, ztop, 0)
        f.box(x - 0.08, x + 0.08, POST_Y - 0.08, POST_Y + 0.08, 0.0, 0.02, 1)
    # a mid post under flight 1 on each side, and knee braces
    fl1 = L.STAIR.flights[0]
    xm = 3.5
    zb = fl1.start[2] + (xm - fl1.start[0]) * fl1.rise / fl1.run - 0.32  # the stringer's lower edge
    for y in (POST_Y, LANE1 + STRINGER_T + 0.025):
        f.box(xm - 0.03, xm + 0.03, y - 0.025, y + 0.025, 0.0, zb + 0.02, 0)
        f.box(xm - 0.08, xm + 0.08, y - 0.08, y + 0.08, 0.0, 0.02, 1)
    # ties between the tall posts of landing 1 and landing 0
    for z in (2.0, 4.0 - 0.1):
        f.tube([(l1.x0, POST_Y, z), (l1.x1 - 0.025, POST_Y, z)], 0.02, 4, 0)
    f.tube([(l1.x0, POST_Y, 0.3), (l1.x1 - 0.025, POST_Y, 3.8)], 0.018, 4, 0)
    f.tube([(l1.x1 - 0.025, POST_Y, 0.3), (l1.x0, POST_Y, 3.8)], 0.018, 4, 0)
    f.tube([(l0b.x0 + 0.025, POST_Y, 0.4), (l0b.x1, POST_Y, 3.8)], 0.018, 4, 0)
    out["frame"] = f.make(ctx, "frame", [M["steel"], M["steel_grey"]], density=64)
    # ---- railings
    r = Mesh()
    for fi, fl in enumerate(L.STAIR.flights):
        (ax, az), (bx, bz) = _nosing_line(fl)
        k = fl.rise / fl.run
        ax += 0.03
        az += 0.03 * k - 0.03
        bz -= 0.03
        rail_run(r, (ax, OUT_Y), (bx, OUT_Y), az, bz, spacing=1.0)
        # a newel post at the foot, down to the ground or the landing it starts from
        for y in (OUT_Y, IN_Y):
            r.box(ax - POST / 2, ax + POST / 2, y - POST / 2, y + POST / 2, fl.start[2], az + RAIL_H, 0)
        if fi == 0:
            # the inner rail stops where it meets the gallery's front edge above it
            xi = INNER_RAIL_END_X
            rail_run(r, (ax, IN_Y), (xi, IN_Y), az, az + (xi - ax) * k, spacing=1.0)
        else:
            rail_run(r, (ax, IN_Y), (bx, IN_Y), az, bz, spacing=1.2, infill=False)
    # landing railings (outer edges and ends); the galleries' ends join them
    rail_run(r, (l0.x0, OUT_Y), (l0.x1 - 0.025, OUT_Y), l0.z1, l0.z1, end_posts=(False, True))
    rail_run(r, (l0.x1 - 0.025, OUT_Y), (l0.x1 - 0.025, LANE1), l0.z1, l0.z1, end_posts=(False, True))
    rail_run(r, (l0b.x0 + 0.025, OUT_Y), (l0b.x1, OUT_Y), l0b.z1, l0b.z1, end_posts=(True, False))
    rail_run(r, (l0b.x0 + 0.025, OUT_Y), (l0b.x0 + 0.025, LANE1), l0b.z1, l0b.z1, end_posts=(False, True))
    rail_run(r, (l1.x0, OUT_Y), (l1.x1 - 0.025, OUT_Y), l1.z1, l1.z1, end_posts=(False, True))
    rail_run(r, (l1.x1 - 0.025, OUT_Y), (l1.x1 - 0.025, LANE1), l1.z1, l1.z1, end_posts=(False, True))
    out["rails"] = r.make(ctx, "stair_rails", [M["steel"], M["steel_grey"], M["wire"]], density=64)
    # ---- lamp poles at the landings
    p = Mesh()
    for (x, ztop) in ((l0.x1 - 0.025, l0.z1), (l0b.x0 + 0.025, l0b.z1), (l1.x1 - 0.025, l1.z1)):
        top = ztop + 2.35
        p.box(x - 0.025, x + 0.025, OUT_Y - 0.025, OUT_Y + 0.025, ztop + RAIL_H, top, 0)
        hx = x + (0.22 if x < 3 else -0.22)
        p.tube([(x, OUT_Y, top - 0.05), (hx, OUT_Y + 0.25, top - 0.05)], 0.02, 4, 0)
        out["lamps"].append((hx, OUT_Y + 0.25, top - 0.12))
    out["poles"] = p.make(ctx, "lamp_poles", [M["steel"]], density=64)
    return out


LAMP_COLOR = "#ffb36b"
LAMP_ENERGY = 45.0


def lamps(ctx, heads, M=None):
    """A caged bulkhead lamp at each landing's pole head, its lens glowing, a warm point
    light under it. The lamp over landing 0b buzzes now and then."""
    from cpb.core import materials as cm
    from .lights import lens_material, point_light
    for i, (x, y, z) in enumerate(heads):
        kind = "buzz" if i == 1 else "steady"
        lens = lens_material(ctx, "landing%d" % i, "#ffe2b8", kind, seed=300 + i, strength=9.0)
        h = Mesh()
        h.box(x - 0.11, x + 0.11, y - 0.08, y + 0.08, z + 0.02, z + 0.1, 0)
        h.box(x - 0.09, x + 0.09, y - 0.07, y + 0.07, z - 0.06, z + 0.02, 1, rects={"bottom": (0, 0, 1, 1)})
        for dx in (-0.095, 0.095):
            h.box(x + dx - 0.006, x + dx + 0.006, y - 0.075, y + 0.075, z - 0.08, z + 0.02, 0)
        grey = cm.metal("stairway.lamp_housing", "steel_dark", 0.5) if M is None else M["steel_grey"]
        h.make(ctx, "lamp_landing%d" % i, [grey, lens], density=64)
        point_light(ctx, "light_landing%d" % i, (x, y, z - 0.25), LAMP_COLOR, LAMP_ENERGY, kind, seed=300 + i,
                    radius=0.08)
    # T09 (P-29): the landing lamps' warm spill over the first flight, where the person on the
    # stairs stands (from the stairway camera they were a silhouette found only after a
    # brightness lift)
    point_light(ctx, "light_flight_spill", (3.4, -2.6, 4.1), "#ffe2c0", 40.0, "steady", seed=399, radius=0.1)
