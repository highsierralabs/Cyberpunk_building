"""The coffee shop's light: pendant lamps over the counter and the tables, wall sconces over
the banquette, a string of festoon bulbs along the window, the back bar's strip, a soft
warm fill from the ceiling, the pastry case's own lamp, and the warm spill under the awning
onto the sidewalk. Every light is tagged `cpb_module_light` (`interior`, or `window` for the
spill outside)."""
import bpy

from cpb.core import geom, palette, render, scene

from . import places as P
from .kit import Batch
from .textures import bulb, mat

I = P.INNER
PENDANTS = ((-6.0, 6.35, 2.2), (-4.5, 6.35, 2.25), (-3.0, 6.35, 2.2), (-4.2, 3.4, 2.05),
            (P.TABLE_CENTER[0], P.TABLE_CENTER[1], 2.0))
"""Where each pendant's bulb hangs (x, y, z)."""
SCONCES = ((I.x0 + 0.2, 3.0, 1.75), (I.x0 + 0.2, 4.5, 1.75))
FESTOON_POSTS = (-7.35, -5.63, -3.87, -2.3)
FESTOON_Y, FESTOON_Z, FESTOON_SAG = 0.52, 2.78, 0.16


def light(ctx, name, kind, loc, energy, color, size=(0.1, 0.1), radius=0.05, target=None, what="interior"):
    """A light named cafe.<name>, tagged cpb_module_light=what. AREA lights point at target
    (default straight down)."""
    ld = bpy.data.lights.new(ctx.name(name), kind)
    ld.energy = float(energy)
    ld.color = palette.linear(color)
    if kind == "AREA":
        ld.shape = "RECTANGLE"
        ld.size, ld.size_y = size
    else:
        ld.shadow_soft_size = radius
    o = bpy.data.objects.new(ctx.name(name), ld)
    ctx.link(o)
    o.location = loc
    if kind in ("AREA", "SPOT"):
        render.look_at(o, target or (loc[0], loc[1], loc[2] - 1.0))
    # seen through the glass, a light is a transmission ray: keep the lamps' shapes to
    # their own glowing bulbs (observed: a 0.3 m festoon light showed as a white disc)
    o.visible_transmission = False
    scene.tag(o, "cpb_module_light", what)
    return o


def build(ctx):
    """Make the lamps and the lights. Returns the objects."""
    t = lambda k: mat(ctx, k)  # noqa: E731
    out = []
    bm = bulb(ctx)
    lamps = Batch()
    for k, (x, y, z) in enumerate(PENDANTS):
        shade = t("shade_green") if k < 3 else t("shade_amber")
        lamps.prism(0.2, 0.2, (x, y, z - 0.02), shade, sides=8, r_top=0.06, caps=False)
        lamps.prism(0.065, 0.03, (x, y, z + 0.18), t("brass"), sides=8)
        lamps.tube((x, y, z + 0.2), (x, y, I.z1), 0.006, t("cord"), sides=3)
        lamps.prism(0.035, 0.07, (x, y, z - 0.02), bm, sides=6, r_top=0.02)
        out.append(light(ctx, "pendant_%d" % k, "POINT", (x, y, z), 70.0 if k < 3 else 55.0, "warm_lamp", radius=0.04))
    for k, (x, y, z) in enumerate(SCONCES):
        lamps.span(I.x0, I.x0 + 0.02, y - 0.06, y + 0.06, z - 0.12, z + 0.04, t("brass"))
        lamps.tube((I.x0 + 0.02, y, z - 0.05), (x, y, z - 0.05), 0.008, t("brass"))
        lamps.prism(0.08, 0.14, (x, y, z - 0.06), t("shade_amber"), sides=6, r_top=0.05, caps=False)
        lamps.prism(0.03, 0.06, (x, y, z - 0.04), bm, sides=6, r_top=0.02)
        out.append(light(ctx, "sconce_%d" % k, "POINT", (x, y, z), 18.0, "warm_amber", radius=0.04))
    out.insert(0, lamps.obj(ctx, "lamps", density=64))
    # the festoon string: swags between posts, a bulb every 0.3 m
    fs = Batch()
    pts = []
    for a, b in zip(FESTOON_POSTS, FESTOON_POSTS[1:]):
        seg = geom.catenary((a, FESTOON_Y, FESTOON_Z), (b, FESTOON_Y, FESTOON_Z), FESTOON_SAG, segments=8)
        pts += seg if not pts else seg[1:]
    fs.path(pts, 0.005, t("cord"), sides=3)
    for k in range(len(pts) - 1):
        p, q = pts[k], pts[k + 1]
        mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2 - 0.02)
        fs.prism(0.028, 0.055, (mid[0], mid[1], mid[2] - 0.055), bm, sides=6, r_top=0.018)
    out.append(fs.obj(ctx, "festoon", density=64))
    # a second string zig-zagging under the ceiling over the seats, hooked to the beams
    cs = Batch()
    hooks = [(-7.1 if k % 2 == 0 else -1.6, 1.3 + k * 1.05, I.z1 - 0.24) for k in range(5)]
    pts = []
    for a, b in zip(hooks, hooks[1:]):
        seg = geom.catenary(a, b, 0.3, segments=12)
        pts += seg if not pts else seg[1:]
    cs.path(pts, 0.005, t("cord"), sides=3)
    for k in range(0, len(pts) - 1):
        p, q = pts[k], pts[k + 1]
        cs.prism(0.026, 0.05, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2 - 0.07), bm, sides=6,
                 r_top=0.016)
    out.append(cs.obj(ctx, "ceiling_string", density=64))
    for k, x in enumerate((-6.5, -4.75, -3.1)):
        out.append(light(ctx, "festoon_%d" % k, "POINT", (x, FESTOON_Y, FESTOON_Z - FESTOON_SAG - 0.1), 14.0,
                         "#ffc890", radius=0.03))
    # the back bar's strip under the shelves, the ceiling's warm fill, the pastry case's lamp
    out.append(light(ctx, "backbar_strip", "AREA", (-4.4, I.y1 - 0.25, 1.28), 45.0, "warm_cream", size=(5.6, 0.12)))
    out.append(light(ctx, "fill", "AREA", ((I.x0 + I.x1) / 2, 4.4, I.z1 - 0.3), 110.0, "warm_amber", size=(6.4, 7.6)))
    c = P.COUNTER
    out.append(light(ctx, "pastry_lamp", "AREA", (c.x0 + 0.7, (c.y0 + c.y1) / 2 - 0.02, c.z1 + 0.42), 14.0,
                     "warm_cream", size=(1.1, 0.35)))
    # T09 (P-23): soft lamps just inside the glass, high, that light the window-bar customers'
    # faces and the table customer from the street side, and a spot on the espresso machine,
    # so the people and the counter read from the street (the room's other lamps light them
    # from above and behind). They point into the room, not at the wall round the window.
    for k, (x, tx) in enumerate(((-6.0, -6.0), (-3.2, -3.2))):
        out.append(light(ctx, "face_%d" % k, "AREA", (x, 0.35, 2.05), 160.0 if k == 0 else 40.0, "#ffcf9a",
                         size=(0.4, 0.4), target=(tx, 1.3, 1.35)))
    out.append(light(ctx, "face_table", "AREA", (-1.6, 2.6, 2.4), 60.0, "#ffcf9a", size=(0.4, 0.4),
                     target=(P.anchor("customer_table").pos[0], P.anchor("customer_table").pos[1], 1.1)))
    out.append(light(ctx, "face_barista", "AREA", (-4.4, 5.5, 2.25), 110.0, "#ffcf9a", size=(0.4, 0.4),
                     target=(P.anchor("barista").pos[0], P.anchor("barista").pos[1], 1.45)))
    ms = light(ctx, "machine_spot", "SPOT", (-5.0, 4.6, 2.3), 120.0, "#ffdcb0", radius=0.12,
               target=(-5.0, 6.3, 1.2))
    ms.data.spot_size = 0.52
    ms.data.spot_blend = 0.7
    out.append(ms)
    # the warm spill onto the sidewalk under the awning
    sf = P.STOREFRONT
    out.append(light(ctx, "spill", "AREA", ((sf.x0 + sf.x1) / 2, -0.75, 2.95), 140.0, "warm_lamp",
                     size=(sf.x1 - sf.x0, 1.1), target=((sf.x0 + sf.x1) / 2, -1.6, 0.0), what="window"))
    # and the window's glow on the awning's underside
    out.append(light(ctx, "awning_glow", "AREA", ((sf.x0 + sf.x1) / 2, -0.25, 2.3), 70.0, "warm_lamp",
                     size=(sf.x1 - sf.x0, 0.3), target=((sf.x0 + sf.x1) / 2, -1.3, 3.25), what="window"))
    return out

