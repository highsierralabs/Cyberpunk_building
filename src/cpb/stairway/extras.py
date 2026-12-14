"""Odds and ends that make the stair bay lived in: sagging cable runs under the first
gallery and a cable bundle down the wall with its junction box, stickers bombed on the
stair's lower stringer and posts."""
from cpb.core import geom, layout as L

from .mesh import Mesh
from .stair import LANE0, POST_Y, STRINGER_T


def build(ctx, M):
    m = Mesh()
    g0 = L.GALLERIES[0]
    soffit = g0.z - 0.23 - 0.02
    # three cables hung from hooks under the first gallery, sagging between them
    hooks = [0.45, 2.8, 5.15, 7.45]
    for k, (y, sag) in enumerate(((-1.22, 0.16), (-1.15, 0.22), (-1.08, 0.12))):
        for a, b in zip(hooks, hooks[1:]):
            m.tube(geom.catenary((a, y, soffit), (b, y, soffit), sag + 0.03 * ((k + int(a)) % 3), 8), 0.012, 3, 0,
                   caps=False)
    for h in hooks:
        m.box(h - 0.02, h + 0.02, -1.26, -1.04, soffit, soffit + 0.02, 1)
    # a bundle down the wall at the bay's left end, from the canopy to a junction box
    for k, dx in enumerate((0.0, 0.035, 0.07)):
        x = 0.4 + dx
        m.tube([(x, -0.04 - 0.01 * k, 9.9), (x, -0.04 - 0.01 * k, 2.95)], 0.013, 3, 0, caps=False)
    m.box(0.33, 0.55, -0.12, 0.0, 2.55, 2.95, 1)
    m.tube([(0.44, -0.06, 2.55), (0.46, -0.08, 2.2), (0.6, -0.05, 2.1)], 0.013, 3, 0, caps=False)
    # straps holding the bundle
    for z in (3.5, 5.0, 6.5, 8.0, 9.5):
        m.box(0.37, 0.5, -0.075, 0.0, z, z + 0.03, 1)
    o = m.make(ctx, "cables", [M["cable"], M["steel_grey"]], density=64)
    # stickers on the lower stringer of flight 1 and on the posts, where people pass
    s = Mesh()
    fl = L.STAIR.flights[0]
    k_ = fl.rise / fl.run
    y = LANE0 - STRINGER_T - 0.002
    spots = [(1.55, 0.0, 0.13, 0.1), (1.8, 0.12, 0.1, 0.1), (2.15, 0.08, 0.16, 0.12), (2.4, 0.2, 0.1, 0.1),
             (2.9, 0.05, 0.12, 0.12), (3.75, 0.15, 0.1, 0.08)]
    for i, (x, dz, w, h) in enumerate(spots):
        zc = (x - fl.start[0]) * k_ - 0.19 + dz * 0.4   # inside the stringer's solid band
        s.face([(x - w / 2, y, zc - h / 2), (x + w / 2, y, zc - h / 2), (x + w / 2, y, zc + h / 2),
                (x - w / 2, y, zc + h / 2)], (0, 0, 1, 1), i % 4)
    py = POST_Y - 0.027
    for i, (x, z) in enumerate(((3.5, 1.2), (3.5, 1.35), (6.0, 1.5), (0.325, 1.1), (4.9, 1.4))):
        s.face([(x - 0.025, py, z), (x + 0.025, py, z), (x + 0.025, py, z + 0.07), (x - 0.025, py, z + 0.07)],
               (0, 0, 1, 1), (i + 1) % 4)
    s.make(ctx, "stickers", [M["sticker%d" % k] for k in range(4)], density=64)
    return o
