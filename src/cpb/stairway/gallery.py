"""The galleries (core.layout.GALLERIES): concrete walkway slabs with a front downstand and
drip edge, a kerb along the wall, mesh railings (open where the landings join), the
canopy over the top gallery with its gutter and downpipe.
"""
from cpb.core import layout as L
from cpb.core.scene import tag

from .mesh import Mesh
from .stair import rail_run

SLAB_T = 0.23          # walkway slab (its soffit 3 cm under the slab edge band's, so they never fight)
DOWNSTAND = (0.18, 0.38)  # front beam: depth from the edge, height under the walkway
KERB = (0.2, 0.17)     # kerb along the wall: depth, height
RAIL_Y = -1.41         # gallery railing line, inside the edge so the stair's stringers pass outside it
CANOPY_Z = (9.92, 10.15)


def kerb_top(g):
    """The top of the kerb along the wall of gallery g: the doors' sills."""
    return g.z + KERB[1]


def build(ctx, M):
    """The galleries. Returns {"slabs": [objects by level]}."""
    out = {"slabs": []}
    landings = L.STAIR.landings
    for g in L.GALLERIES:
        m = Mesh()
        z0 = g.z - SLAB_T
        d, h = DOWNSTAND
        top = 1 + g.level  # slab_top0 / slab_top1
        m.box(g.x0, g.x1, g.y0 + d, g.y1, z0, g.z, 0, mats={"top": top, "bottom": 3}, skip=("back",))
        m.box(g.x0, g.x1, g.y0, g.y0 + d, g.z - h, g.z, 4, mats={"top": top, "bottom": 3})
        # drip edge: a steel angle along the front, a little proud and lower
        m.box(g.x0 - 0.02, g.x1 + 0.02, g.y0 - 0.025, g.y0, g.z - h - 0.05, g.z + 0.03, 5)
        # kerb along the wall
        m.box(g.x0, g.x1, g.y1 - KERB[0], g.y1, g.z, g.z + KERB[1], 3, mats={"top": 3})
        o = m.make(ctx, "gallery%d" % g.level, [M["concrete"], M["slab_top0"], M["slab_top1"], M["concrete_dark"],
                                                M["fascia"], M["steel_grey"]],
                   uv_offset=(-g.x0, 0.0, -(g.z - h)))
        tag(o, "cpb_gallery", g.level)
        out["slabs"].append(o)
        # railings along the front, open where a landing joins
        r = Mesh()
        joins = sorted((b.x0, b.x1) for b in landings if abs(b.z1 - g.z) < 0.05)
        x = g.x0 + 0.025
        spans = []
        for a, b in joins:
            if a - x > 0.1:
                spans.append((x, a))
            x = max(x, b)
        if g.x1 - 0.025 - x > 0.1:
            spans.append((x, g.x1 - 0.025))
        for a, b in spans:
            rail_run(r, (a, RAIL_Y), (b, RAIL_Y), g.z, g.z, spacing=1.15)
        # the ends, from the front railing (or the landing's) back to the wall
        for xe in (g.x0 + 0.025, g.x1 - 0.025):
            joined = any(a - 0.05 <= xe <= b + 0.05 for a, b in joins)
            y_start = L.STAIR.lane_y1 if joined else RAIL_Y
            rail_run(r, (xe, y_start), (xe, g.y1 - KERB[0] - 0.03), g.z, g.z, spacing=0.8,
                     end_posts=(not joined, True))
        out.setdefault("rails", []).append(
            r.make(ctx, "gallery%d_rails" % g.level, [M["steel"], M["steel_grey"], M["wire"]], density=64))
    # the canopy over the top gallery, sloping to a gutter at the front
    top = L.GALLERIES[-1]
    c = Mesh()
    zf, zb = CANOPY_Z
    y0 = top.y0 - 0.15
    x0, x1 = top.x0 - 0.05, top.x1 + 0.05
    c.face([(x0, y0, zf), (x1, y0, zf), (x1, top.y1, zb), (x0, top.y1, zb)], None, 0)
    c.face([(x0, top.y1, zb - 0.03), (x1, top.y1, zb - 0.03), (x1, y0, zf - 0.03), (x0, y0, zf - 0.03)], None, 0)
    c.face([(x0, y0, zf - 0.03), (x1, y0, zf - 0.03), (x1, y0, zf), (x0, y0, zf)], None, 1)
    # brackets under it
    for bx in (top.x0 + 0.3, (top.x0 + top.x1) / 2, top.x1 - 0.3):
        c.tube([(bx, top.y1, zb - 0.45), (bx, y0 + 0.1, zf - 0.04)], 0.02, 4, 1)
    # gutter and downpipe (against the wall at the right end, down to the sidewalk)
    c.box(x0, x1, y0 - 0.1, y0, zf - 0.1, zf - 0.02, 1, skip=("top",))
    px = top.x1 - 0.12
    c.tube([(px, y0 - 0.05, zf - 0.1), (px, -0.2, zf - 0.5), (px, -0.08, zf - 0.8), (px, -0.08, 0.15),
            (px, -0.25, 0.05)], 0.045, 6, 1)
    for z in (1.0, 3.5, 6.0, 8.8):
        c.box(px - 0.06, px + 0.06, -0.13, 0.0, z, z + 0.04, 1)
    out["canopy"] = c.make(ctx, "canopy", [M["corrugated"], M["steel_grey"]], density=32)
    return out
