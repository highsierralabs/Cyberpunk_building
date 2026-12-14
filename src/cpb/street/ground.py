"""street.ground: sidewalk, curb, gutter, road with its markings and puddles, the far
sidewalk, a manhole, storm drains and the steam vents (`street.vent_<n>` at
`layout.STEAM_VENTS`, tagged cpb_prop = steam_vent; T07 puts steam above them)."""
import math

from cpb.core import layout

from . import kit, mats, tex
from .kit import Mesh

X0, X1 = layout.STREET["sidewalk"].x0, layout.STREET["sidewalk"].x1
SW = layout.STREET["sidewalk"]
CURB = layout.STREET["curb"]
GUT = layout.STREET["gutter"]
ROAD = layout.STREET["road"]
FAR = layout.STREET["far_sidewalk"]
ZS, ZR = layout.SIDEWALK_Z, layout.STREET_Z


def _top(m, x0, x1, y0, y1, z, mat):
    m.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, uv=None)


def _face_y(m, x0, x1, y, z0, z1, mat, facing=-1):
    if facing < 0:
        m.quad([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], mat, uv=None)
    else:
        m.quad([(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)], mat, uv=None)


def build(ctx):
    sw = mats.wet(ctx, "sidewalk", tex.sidewalk, rough_dry=0.55)
    curb = mats.wet(ctx, "curb", tex.curb, rough_dry=0.45)
    gut = mats.wet(ctx, "gutter", tex.gutter, rough_dry=0.4)
    road = mats.wet(ctx, "road", tex.road, rough_dry=0.5)

    # the near sidewalk, its curb; the left neighbour stands back to y 0.5
    m = Mesh()
    _top(m, X0, X1, SW.y0, SW.y1, ZS, sw)
    _top(m, X0, layout.NEIGHBOURS["left"].x1, SW.y1, layout.NEIGHBOURS["left"].y0, ZS, sw)
    _top(m, X0, X1, CURB.y0, CURB.y1, ZS, curb)
    _face_y(m, X0, X1, CURB.y0, ZR, ZS, curb, -1)
    kit.tag(m.emit(ctx, "sidewalk"), "cpb_part", "sidewalk")

    # gutter and road
    r = Mesh()
    _top(r, X0, X1, GUT.y0, GUT.y1, ZR, gut)
    _top(r, X0, X1, ROAD.y0, ROAD.y1, ZR, road)
    kit.tag(r.emit(ctx, "road"), "cpb_part", "road")

    # far side: its curb face and sidewalk up to the opposite wall
    f = Mesh()
    _face_y(f, X0, X1, FAR.y1, ZR, ZS, curb, +1)
    _top(f, X0, X1, FAR.y1 - 0.2, FAR.y1, ZS, curb)
    _top(f, X0, X1, FAR.y0, FAR.y1 - 0.2, ZS, sw)
    kit.tag(f.emit(ctx, "far_sidewalk"), "cpb_part", "sidewalk")

    _manhole(ctx, (6.6, -7.2, ZR))
    _manhole(ctx, (-14.5, -8.6, ZR), "manhole_b")
    for i, x in enumerate((-6.6, 6.2, -15.0, 16.5)):
        _drain(ctx, "drain_%d" % i, (x, (GUT.y0 + GUT.y1) / 2, ZR))
    for i, p in enumerate(layout.STEAM_VENTS):
        _vent(ctx, i, p)


def _manhole(ctx, pos, name="manhole"):
    mat = mats.surf(ctx, "manhole", tex.manhole, roughness=0.35, metallic=0.6)
    m = Mesh()
    n = 14
    pts, uvs = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        pts.append((0.36 * math.cos(a), 0.36 * math.sin(a), 0.004))
        uvs.append((0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a)))
    m.polygon(pts, mat, uvs)
    o = m.emit(ctx, name, location=pos)
    return kit.tag(o, "cpb_prop", "manhole")


def _drain(ctx, name, pos):
    mat =mats.surf(ctx, "drain", lambda: tex.grate(glow=False)[0], roughness=0.4, metallic=0.7)
    m = Mesh()
    m.quad([(-0.35, -0.16, 0.003), (0.35, -0.16, 0.003), (0.35, 0.16, 0.003), (-0.35, 0.16, 0.003)], mat)
    return kit.tag(m.emit(ctx, name, location=pos), "cpb_prop", "drain")


def _vent(ctx, i, pos):
    """A steam vent: a raised cast frame and a grate glowing dim orange from below."""
    grate = mats.surf(ctx, "vent_grate", lambda: tex.grate(glow=True), roughness=0.4, metallic=0.6, strength=1.6)
    frame = mats.surf(ctx, "vent_frame", lambda: tex.paint("#2e3036", 51, grime=0.35, scratches=8),
                      roughness=0.45, metallic=0.7)
    on_road = pos[2] < ZS - 0.05
    w, d = (1.0, 0.7) if on_road else (0.8, 0.5)
    m = Mesh()
    h = 0.035
    t = 0.07
    for (x0, x1, y0, y1) in ((-w / 2, w / 2, -d / 2, -d / 2 + t), (-w / 2, w / 2, d / 2 - t, d / 2),
                             (-w / 2, -w / 2 + t, -d / 2 + t, d / 2 - t), (w / 2 - t, w / 2, -d / 2 + t, d / 2 - t)):
        m.box_minmax((x0, y0, -0.01), (x1, y1, h), frame)
    m.quad([(-w / 2 + t, -d / 2 + t, h - 0.012), (w / 2 - t, -d / 2 + t, h - 0.012),
            (w / 2 - t, d / 2 - t, h - 0.012), (-w / 2 + t, d / 2 - t, h - 0.012)], grate)
    heading = (0.0, 90.0, 12.0)[i % 3]
    o = m.emit(ctx, "vent_%d" % i, location=pos, heading=heading)
    return kit.tag(o, "cpb_prop", "steam_vent")
