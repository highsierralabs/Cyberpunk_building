"""On the sidewalk, in the storefront's first metre (`places.FRONTAGE`): the chalk board
(an A-frame turned toward passers-by), the potted plant left of the door and the door's
mat. The cat's spot right of the door and the walker's path stay clear."""
import math

from cpb.core import geom, scene

from . import places as P
from .kit import Batch
from .textures import mat

CHALK_AT = (-3.3, -0.62)
PLANT_AT = (-2.5, -0.42)
MAT_AT = (sum(P.DOOR_X) / 2, -0.25)
LEAN = math.radians(13.0)
BOARD = (0.56, 0.86)


def build(ctx):
    """Make the sidewalk things. Returns the objects."""
    t = lambda k: mat(ctx, k)  # noqa: E731
    out = []
    x, y = CHALK_AT
    w, h = BOARD
    dy = math.sin(LEAN) * h / 2
    zc = math.cos(LEAN) * h / 2
    # the front board faces the street, leaning back; the rear board leans the other way
    out.append(geom.panel(ctx, "chalk_board_face", (w, h), (x, y - dy - 0.012, zc),
                          (0.0, -math.cos(LEAN), math.sin(LEAN)), t("chalk")))
    out.append(geom.panel(ctx, "chalk_board_back", (w, h), (x, y + dy + 0.012, zc),
                          (0.0, math.cos(LEAN), math.sin(LEAN)), t("chalk")))
    f = Batch()
    wd = t("wood_dark")
    for s in (-1.0, 1.0):
        yb = y + s * (2 * dy + 0.012)
        for xe in (x - w / 2 - 0.02, x + w / 2 + 0.02):
            f.tube((xe, yb, 0.0), (xe, y, 2 * zc + 0.03), 0.018, wd)
        f.tube((x - w / 2 - 0.02, yb * 0.5 + y * 0.5, zc * 2.0 - 0.02), (x + w / 2 + 0.02, yb * 0.5 + y * 0.5,
                                                                            zc * 2.0 - 0.02), 0.014, wd)
    f.tube((x - w / 2, y - dy, 0.25), (x - w / 2, y + dy, 0.25), 0.005, t("chrome"), sides=3)
    fo = f.obj(ctx, "chalk_board", density=64)
    scene.tag(fo, "cpb_prop", "chalk_board")
    out.append(fo)
    # the door plant: a tall glazed planter with spiky leaves
    px, py = PLANT_AT
    rng = ctx.child_rng("door_plant")
    b = Batch()
    b.prism(0.17, 0.5, (px, py, 0.0), t("steel"), sides=8, r_top=0.2)
    b.prism(0.19, 0.01, (px, py, 0.48), t("soil"), sides=8)
    for k in range(13):
        a = k * 2.399 + rng.random() * 0.3
        ln = 0.55 + rng.random() * 0.4
        tilt = 0.2 + rng.random() * 0.25
        base = (px + math.cos(a) * 0.05, py + math.sin(a) * 0.05, 0.49)
        d = (math.cos(a) * ln * tilt, math.sin(a) * ln * tilt, ln)
        sx, sy = -math.sin(a) * 0.05, math.cos(a) * 0.05
        mid = (base[0] + d[0] * 0.4, base[1] + d[1] * 0.4, base[2] + d[2] * 0.4)
        b.quad([base, (mid[0] + sx, mid[1] + sy, mid[2]), (base[0] + d[0], base[1] + d[1], base[2] + d[2]),
                (mid[0] - sx, mid[1] - sy, mid[2])], t("leaf"))
    po = b.obj(ctx, "door_plant", density=64)
    scene.tag(po, "cpb_prop", "plant")
    out.append(po)
    # the door mat
    out.append(geom.panel(ctx, "door_mat", (0.6, 0.38), (MAT_AT[0], MAT_AT[1], 0.006), (0.0, 0.0, 1.0),
                          t("doormat"), up=(0.0, 1.0, 0.0)))
    return out
