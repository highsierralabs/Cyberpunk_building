"""stairway (T03): the stair bay. The residents' entrance on the ground floor, the exterior
steel stair from the sidewalk to two galleries, the galleries with their railings and the
facade behind them with three lived-in apartment doors each.

`build(ctx)` builds into `CPB_stairway`; every object, material and image is named
`stairway.<name>`. Tags: treads and landings `cpb_step`, doors `cpb_door` (level), gallery
slabs `cpb_gallery` (level), lights `cpb_module_light`, bicycles `cpb_prop`.
"""
from . import entrance, extras, facade, gallery, life, mats, stair


def build(ctx):
    M = mats.M(ctx)
    s = stair.build(ctx, M)
    g = gallery.build(ctx, M)
    f = facade.build(ctx, M)
    entrance.build(ctx, M)
    life.build(ctx, M, f)
    extras.build(ctx, M)
    stair.lamps(ctx, s["lamps"], M)
    return {"stair": s, "gallery": g, "facade": f}
