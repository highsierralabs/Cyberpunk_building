"""The room's shell: floor, brick side walls with a wood wainscot, the back wall (tile below,
teal plaster above) with the kitchen door, the plank ceiling with beams and a duct, the rug
and the posters."""
from cpb.core import geom
from cpb.core.layout import Box

from . import places as P
from .kit import Batch
from .textures import mat

B = P.BAY
I = P.INNER


def build(ctx):
    """Make the shell. Returns the objects."""
    out = []
    t = lambda k: mat(ctx, k)  # noqa: E731
    out.append(geom.box_from(ctx, "floor", _box(B.x0, B.x1, 0.05, B.y1, -0.12, 0.0), t("floor")))
    walls = Batch()
    walls.span(B.x0, I.x0, I.y0, B.y1, 0.0, B.z1, t("brick"))
    walls.span(I.x1, B.x1, I.y0, B.y1, 0.0, B.z1, t("brick"))
    out.append(walls.obj(ctx, "walls"))
    back = Batch()
    back.span(I.x0, I.x1, I.y1, B.y1, 0.0, 2.2, t("subway"))
    back.span(I.x0, I.x1, I.y1, B.y1, 2.2, I.z1, t("plaster"))
    back.span(I.x0, I.x1, I.y1 - 0.03, I.y1, 2.18, 2.24, t("wood_dark"))
    out.append(back.obj(ctx, "back_wall"))
    out.append(geom.box_from(ctx, "ceiling", _box(B.x0, B.x1, I.y0, B.y1, I.z1, B.z1), t("ceiling")))
    # wainscot on both side walls, with its rail
    w = Batch()
    for x0, x1 in ((I.x0, I.x0 + 0.03), (I.x1 - 0.03, I.x1)):
        w.span(x0, x1, I.y0, I.y1, 0.0, 1.0, t("wainscot"))
        xr = (x0 - 0.01, x1 + 0.01)
        w.span(xr[0], xr[1], I.y0, I.y1, 1.0, 1.04, t("wood_dark"))
    out.append(w.obj(ctx, "wainscot"))
    # beams, a ventilation duct, conduit
    bm = Batch()
    for y in (2.0, 4.0, 6.0, 8.0):
        bm.span(I.x0, I.x1, y - 0.08, y + 0.08, I.z1 - 0.22, I.z1, t("wood_dark"))
    bm.span(-1.25, -0.85, 0.5, I.y1 - 0.05, 3.3, 3.62, t("steel"))
    for y in (1.2, 3.0, 5.0, 7.0):
        bm.span(-1.28, -0.82, y - 0.03, y + 0.03, 3.28, 3.64, t("chrome"))
    bm.path([(-7.3, 0.6, 3.82), (-7.3, 8.6, 3.82)], 0.02, t("steel"))
    out.append(bm.obj(ctx, "beams"))
    # the kitchen door in the back wall, its glowing porthole
    out.append(geom.panel(ctx, "staff_door", (0.75, 2.1), (-0.95, I.y1 - 0.012, 1.05), (0.0, -1.0, 0.0),
                          t("staff_door")))
    dp = Batch()
    dp.span(-1.38, -0.52, I.y1 - 0.05, I.y1, 2.1, 2.18, t("wood_dark"))
    dp.span(-1.38, -1.32, I.y1 - 0.05, I.y1, 0.0, 2.18, t("wood_dark"))
    dp.span(-0.58, -0.52, I.y1 - 0.05, I.y1, 0.0, 2.18, t("wood_dark"))
    for x0, x1, z0, z1 in ((-1.07, -0.83, 1.43, 1.46), (-1.07, -0.83, 1.67, 1.70),
                           (-1.07, -1.04, 1.43, 1.70), (-0.86, -0.83, 1.43, 1.70)):
        dp.span(x0, x1, I.y1 - 0.06, I.y1 - 0.01, z0, z1, t("chrome"))
    dp.span(-0.70, -0.62, I.y1 - 0.08, I.y1 - 0.01, 1.0, 1.06, t("chrome"))
    out.append(dp.obj(ctx, "staff_door_frame"))
    ph = geom.panel(ctx, "porthole", (0.18, 0.18), (-0.95, I.y1 - 0.05, 1.565), (0.0, -1.0, 0.0), t("porthole"))
    out.append(ph)
    # the rug under the middle table, posters on the side walls
    out.append(geom.panel(ctx, "rug", (2.6, 1.6), (-4.2, 3.4, 0.004), (0.0, 0.0, 1.0), t("rug"), up=(0.0, 1.0, 0.0)))
    for k, (x, y, z, nx) in enumerate(((I.x0 + 0.005, 3.75, 1.85, 1.0), (I.x0 + 0.005, 2.4, 2.0, 1.0),
                                       (I.x1 - 0.005, 3.6, 1.75, -1.0))):
        p = geom.panel(ctx, "poster_%d" % k, (0.6, 0.9), (x, y, z), (nx, 0.0, 0.0), t("poster_%d" % k))
        out.append(p)
    return out


def _box(x0, x1, y0, y1, z0, z1):
    return Box(x0, x1, y0, y1, z0, z1)
