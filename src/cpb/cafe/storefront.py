"""The storefront: kick plate, jambs, steel mullions and rails, the big panes and the
transom lights (tagged `cpb_glass`), the door with its pull, glass, bell and hanging OPEN
card, the lettering on the glass, the sign band above, and the striped awning whose front
edge stays on `layout.AWNING_EDGE` (T07 hangs its drips there)."""
import math

from cpb.core import geom, materials, scene

from . import places as P
from .kit import Batch
from .textures import mat

SF = P.STOREFRONT
B = P.BAY
GT = 0.012
"""Glass thickness."""


def _pane(ctx, name, x0, x1, z0, z1, y=P.GLASS_Y):
    g = materials.glass(ctx.name("glass"), tint="#eef4f2", roughness=0.02, ior=1.52)
    o = geom.box(ctx, name, (x1 - x0, GT, z1 - z0), ((x0 + x1) / 2, y, (z0 + z1) / 2), g, uv=None)
    scene.tag(o, "cpb_glass")
    return o


def build(ctx):
    """Make the storefront, the sign band and the awning. Returns the objects."""
    t = lambda k: mat(ctx, k)  # noqa: E731
    out = []
    fr = Batch()
    st = t("steel")
    # kick plate, jambs between the piers and the frame, bottom rail, transom bar, head
    fr.span(B.x0, B.x1, -0.05, 0.2, -0.15, SF.z0, st)
    fr.span(B.x0, SF.x0, -0.05, 0.25, 0.0, SF.z1, st)
    fr.span(SF.x1, B.x1, -0.05, 0.25, 0.0, SF.z1, st)
    fr.span(SF.x0, SF.x1, -0.05, 0.08, SF.z0, P.SILL_Z, st)
    fr.span(SF.x0, SF.x1, -0.05, 0.08, P.TRANSOM_Z[0], P.TRANSOM_Z[1], st)
    fr.span(SF.x0, SF.x1, -0.05, 0.08, P.HEAD_Z, SF.z1, st)
    for x in P.MULLION_X:
        fr.span(x - 0.03, x + 0.03, -0.05, 0.08, SF.z0, SF.z1, st)
    # a sill ledge inside under the panes
    fr.span(SF.x0, P.DOOR_X[0] - 0.03, 0.08, 0.3, P.SILL_Z - 0.02, P.SILL_Z + 0.02, t("wood_dark"))
    out.append(fr.obj(ctx, "storefront_frame"))
    # panes: three big ones left of the door, a narrow one right of it, transom lights above
    xs = P.MULLION_X
    k = 0
    for x0, x1 in zip(xs, xs[1:]):
        lo = 0.03
        if (x0, x1) != P.DOOR_X:
            out.append(_pane(ctx, "pane_%d" % k, x0 + lo, x1 - lo, P.SILL_Z, P.TRANSOM_Z[0]))
        out.append(_pane(ctx, "transom_%d" % k, x0 + lo, x1 - lo, P.TRANSOM_Z[1], P.HEAD_Z))
        k += 1
    out += _door(ctx, t)
    out += _lettering(ctx, t)
    # the sign band (fascia) over the storefront, up to the slab edge
    out.append(geom.box_from(ctx, "fascia", _box(B.x0, B.x1, -0.02, 0.25, SF.z1, B.z1), t("fascia")))
    out += _awning(ctx, t)
    return out


def _door(ctx, t):
    out = []
    x0, x1 = P.DOOR_X[0] + 0.03, P.DOOR_X[1] - 0.03
    z0, z1 = SF.z0 + 0.02, P.DOOR_TOP - 0.01
    d = Batch()
    wd = t("wood_dark")
    d.span(x0, x0 + 0.09, -0.03, 0.05, z0, z1, wd)
    d.span(x1 - 0.09, x1, -0.03, 0.05, z0, z1, wd)
    d.span(x0, x1, -0.03, 0.05, z1 - 0.1, z1, wd)
    d.span(x0, x1, -0.03, 0.05, z0, z0 + 0.32, wd)
    d.span(x0 + 0.02, x1 - 0.02, -0.035, -0.03, z0 + 0.03, z0 + 0.22, t("chrome"))
    # the pull outside, the push plate inside, the closer arm, the bell
    br = t("brass")
    d.span(x1 - 0.16, x1 - 0.13, -0.11, -0.08, 0.85, 1.35, br)
    d.span(x1 - 0.16, x1 - 0.13, -0.08, -0.03, 0.88, 0.91, br)
    d.span(x1 - 0.16, x1 - 0.13, -0.08, -0.03, 1.29, 1.32, br)
    d.span(x1 - 0.2, x1 - 0.1, 0.05, 0.06, 1.0, 1.3, br)
    d.span(x0 + 0.05, x0 + 0.45, 0.06, 0.12, z1 - 0.08, z1 - 0.02, t("steel"))
    d.prism(0.045, 0.06, (x0 + 0.55, 0.12, z1 - 0.1), br, sides=6, r_top=0.015)
    out.append(d.obj(ctx, "door"))
    out.append(_pane(ctx, "door_glass", x0 + 0.09, x1 - 0.09, z0 + 0.32, z1 - 0.1, y=0.01))
    # the OPEN card on a string, inside the glass, and its hook
    cx = (x0 + x1) / 2
    out.append(geom.panel(ctx, "open_card", (0.3, 0.12), (cx, 0.03, 1.72), (0.0, -1.0, 0.0), t("open_card")))
    s = Batch()
    s.path([(cx - 0.12, 0.03, 1.78), (cx, 0.03, 1.92), (cx + 0.12, 0.03, 1.78)], 0.003, t("cord"), sides=3)
    s.box((0.02, 0.02, 0.02), (cx, 0.035, 1.93), br)
    out.append(s.obj(ctx, "open_card_string"))
    return out


def _lettering(ctx, t):
    out = []
    y = P.GLASS_Y - GT / 2 - 0.003
    # gold-leaf words low across the middle pane, the hours and the cat's head on the door
    xm = (P.MULLION_X[1] + P.MULLION_X[2]) / 2
    out.append(geom.panel(ctx, "decal_words", (1.6, 0.15), (xm, y, 0.55), (0.0, -1.0, 0.0), t("decal")))
    xd = sum(P.DOOR_X) / 2
    out.append(geom.panel(ctx, "decal_hours", (0.48, 0.28), (xd, 0.0, 1.3), (0.0, -1.0, 0.0), t("hours")))
    # the shop's name in invented glyphs across two transom lights
    xs = P.MULLION_X
    zt = (P.TRANSOM_Z[1] + P.HEAD_Z) / 2
    # (T09, P-26: over the two left lights, not the middle and right ones: from the café
    # camera the right one hung across the menu board behind it)
    for k, tk in ((0, 1), (1, 2)):
        out.append(geom.panel(ctx, "decal_transom_%d" % tk, (1.2, 0.3), ((xs[k] + xs[k + 1]) / 2, y, zt),
                              (0.0, -1.0, 0.0), t("kana_gold_%d" % tk)))
    # rain drops beaded on the outside of the big panes and the door's glass
    spans = [(xs[k], xs[k + 1], P.SILL_Z, P.TRANSOM_Z[0]) for k in (0, 1, 2, 4)]
    spans.append((P.DOOR_X[0] + 0.12, P.DOOR_X[1] - 0.12, SF.z0 + 0.36, P.DOOR_TOP - 0.13))
    for k, (x0, x1, z0, z1) in enumerate(spans):
        yy = y - 0.002 if k < 4 else -0.002
        out.append(geom.panel(ctx, "drops_%d" % k, (x1 - x0 - 0.06, z1 - z0), ((x0 + x1) / 2, yy, (z0 + z1) / 2),
                              (0.0, -1.0, 0.0), t("drops")))
    # little plants and a cat statue on the sill inside the left panes
    s = Batch()
    rng = ctx.child_rng("sill")
    for x in (-7.15, -6.75, -6.1, -5.25, -4.55):
        h = 0.06 + rng.random() * 0.05
        s.prism(0.05, h, (x, 0.2, P.SILL_Z + 0.02), t("terracotta"), sides=6, r_top=0.06)
        for j in range(5):
            a = j * 1.26 + rng.random()
            s.prism(0.012, 0.07 + rng.random() * 0.08, (x + 0.02 * math.cos(a), 0.2 + 0.02 * math.sin(a),
                                                       P.SILL_Z + 0.02 + h), t("leaf"), sides=4, r_top=0.004)
    s.span(-3.6, -3.5, 0.16, 0.24, P.SILL_Z + 0.02, P.SILL_Z + 0.14, t("black"))
    s.span(-3.6, -3.52, 0.16, 0.22, P.SILL_Z + 0.14, P.SILL_Z + 0.2, t("black"))
    s.prism(0.012, 0.03, (-3.58, 0.19, P.SILL_Z + 0.2), t("black"), sides=3, r_top=0.0)
    s.prism(0.012, 0.03, (-3.54, 0.19, P.SILL_Z + 0.2), t("black"), sides=3, r_top=0.0)
    s.tube((-3.5, 0.2, P.SILL_Z + 0.04), (-3.44, 0.22, P.SILL_Z + 0.12), 0.008, t("black"))
    out.append(s.obj(ctx, "sill_things", density=64))
    return out


def _awning(ctx, t):
    out = []
    a, e = P.AWNING, P.AWNING_EDGE
    x0, x1 = e[0][0], e[1][0]
    yf, zf = e[0][1], e[0][2]
    yb, zb = a.y1, a.z1
    th, fh = 0.03, 0.0
    c = Batch()
    # the canvas slopes from the facade down to AWNING_EDGE; no valance below or face above
    # it: from the cafe view a taller front hides the sign's lower half (observed, fh 0.16)
    zt = zf + fh
    v = [(x0, yf, zf), (x1, yf, zf), (x1, yb, zb), (x0, yb, zb),
         (x0, yf, zt + th), (x1, yf, zt + th), (x1, yb, zb + th), (x0, yb, zb + th)]
    c.poly(v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], t("awning"))
    # side cheeks hanging under the slope's ends
    for x in (x0, x1):
        c.poly([(x, yb, zb), (x, yf, zf), (x, yb, zb - 0.32)], [(0, 1, 2)], t("awning"))
    out.append(c.obj(ctx, "awning"))
    f = Batch()
    st = t("steel")
    for x in (x0 + 0.05, -5.63, -3.87, -2.1, x1 - 0.05):
        f.tube((x, -0.03, zb - 0.06), (x, yf + 0.04, zf - 0.025), 0.018, st)
        f.tube((x, -0.03, zb - 0.38), (x, yf * 0.55, zb - 0.06 - (zb - zf) * 0.55), 0.012, st)
        f.span(x - 0.05, x + 0.05, -0.04, -0.02, zb - 0.42, zb - 0.02, st)
    f.tube((x0, yf + 0.06, zf - 0.025), (x1, yf + 0.06, zf - 0.025), 0.022, st)
    out.append(f.obj(ctx, "awning_frame"))
    return out


def _box(x0, x1, y0, y1, z0, z1):
    from cpb.core.layout import Box
    return Box(x0, x1, y0, y1, z0, z1)
