"""The furnished room: the counter with the espresso machine, grinder, pastry case and till;
the back bar with its shelves, jars, mugs, menu board and drinks fridge; the window bar and
its stools; the banquette, tables and chairs; plants, a bookshelf, the cat's bed and an
umbrella stand. Seats under the figure anchors carry `cafe_seat` (the anchor's name) and
the parts the checks look for carry `cpb_part` (counter, window_bar, table)."""
import math

from cpb.core import geom, materials, scene

from . import places as P
from .kit import Batch
from .textures import mat

I = P.INNER
PROP_DENSITY = 64
"""Texels a metre on small props (architecture.md §5 lets props use their own)."""


def build(ctx):
    """Make the furniture and the props on it. Returns the objects."""
    t = lambda k: mat(ctx, k)  # noqa: E731
    out = []
    out += _counter(ctx, t)
    out += _machine(ctx, t)
    out += _pastry_case(ctx, t)
    out += _counter_props(ctx, t)
    out += _back_bar(ctx, t)
    out += _window_bar(ctx, t)
    out += _seating(ctx, t)
    out += _plants(ctx, t)
    out += _corner(ctx, t)
    return out


# ----------------------------------------------------------------------------- the counter


def _counter(ctx, t):
    c = P.COUNTER
    b = Batch()
    b.span(c.x0, c.x1, c.y0, c.y1, 0.1, 0.95, t("slats"))
    b.span(c.x0 + 0.04, c.x1 - 0.04, c.y0 + 0.05, c.y1, 0.0, 0.1, t("black"))
    b.span(c.x0 - 0.06, c.x1 + 0.06, c.y0 - 0.08, c.y1, 0.95, c.z1, t("stone"))
    # a brass foot rail on posts along the front
    br = t("brass")
    b.tube((c.x0 + 0.1, c.y0 - 0.12, 0.2), (c.x1 - 0.1, c.y0 - 0.12, 0.2), 0.018, br, sides=6)
    for x in (c.x0 + 0.2, (c.x0 + c.x1) / 2, c.x1 - 0.2):
        b.tube((x, c.y0 - 0.12, 0.2), (x, c.y0, 0.2), 0.012, br)
    o = b.obj(ctx, "counter")
    scene.tag(o, "cpb_part", "counter")
    # the barista's side: a shelf under the top, bins and milk jugs
    s = Batch()
    s.span(c.x0, c.x1, c.y1, c.y1 + 0.02, 0.0, 0.95, t("wood_dark"))
    out = [o, s.obj(ctx, "counter_back")]
    return out


MACHINE_X = -5.0
"""Where the espresso machine stands on the counter (dressing.py's steam rises from it)."""


def _machine(ctx, t):
    """The espresso machine on the counter at the barista's right hand (x -5.0, she stands at
    -4.5; T09 moved it half a metre so it no longer hides her from the street, P-06): its
    maker's panel faces the street, its group heads face the barista."""
    x, y0, z0 = MACHINE_X, P.COUNTER.y0 - 0.04, P.COUNTER.z1
    m = Batch()
    red, ch = t("machine"), t("chrome")
    m.span(x - 0.38, x + 0.38, y0, y0 + 0.3, z0, z0 + 0.38, red)
    m.span(x - 0.4, x + 0.4, y0 - 0.01, y0 + 0.32, z0 + 0.38, z0 + 0.41, ch)
    m.span(x - 0.36, x + 0.36, y0 + 0.3, y0 + 0.44, z0, z0 + 0.04, ch)
    for gx in (x - 0.18, x + 0.18):
        m.prism(0.05, 0.08, (gx, y0 + 0.36, z0 + 0.2), ch, sides=6)
        m.tube((gx, y0 + 0.36, z0 + 0.17), (gx, y0 + 0.5, z0 + 0.15), 0.016, t("black"))
        m.prism(0.035, 0.07, (gx, y0 + 0.37, z0 + 0.045), t("ceramic"), sides=6, r_top=0.04)
    m.tube((x + 0.33, y0 + 0.31, z0 + 0.3), (x + 0.36, y0 + 0.4, z0 + 0.06), 0.008, ch)
    m.tube((x - 0.33, y0 + 0.31, z0 + 0.3), (x - 0.36, y0 + 0.4, z0 + 0.06), 0.008, ch)
    # cups warming on top
    for k in range(5):
        m.prism(0.035, 0.06, (x - 0.28 + k * 0.14, y0 + 0.16, z0 + 0.41), t("ceramic"), sides=6, r_top=0.042)
    o = m.obj(ctx, "espresso_machine", density=PROP_DENSITY)
    front = geom.panel(ctx, "espresso_panel", (0.7, 0.34), (x, y0 - 0.004, z0 + 0.19), (0.0, -1.0, 0.0), red)
    # the grinder beside it
    g = Batch()
    gx = -3.82
    g.span(gx - 0.1, gx + 0.1, y0 + 0.05, y0 + 0.3, z0, z0 + 0.05, ch)
    g.span(gx - 0.08, gx + 0.08, y0 + 0.08, y0 + 0.28, z0 + 0.05, z0 + 0.34, t("black"))
    g.prism(0.06, 0.18, (gx, y0 + 0.18, z0 + 0.34), t("jar"), sides=6, r_top=0.11)
    g.prism(0.11, 0.02, (gx, y0 + 0.18, z0 + 0.52), t("black"), sides=6)
    g.span(gx - 0.03, gx + 0.03, y0 + 0.28, y0 + 0.36, z0 + 0.1, z0 + 0.16, ch)
    return [o, front, g.obj(ctx, "grinder", density=PROP_DENSITY)]


def _pastry_case(ctx, t):
    c = P.COUNTER
    x0, x1, y0, y1, z0, z1 = c.x0 + 0.1, c.x0 + 1.3, c.y0 - 0.02, c.y1 - 0.02, c.z1, c.z1 + 0.46
    f = Batch()
    st = t("chrome")
    f.span(x0, x1, y0, y1, z0, z0 + 0.06, t("wood_dark"))
    f.span(x0, x1, y0, y1, z1 - 0.03, z1, st)
    for x in (x0, x1 - 0.025):
        for y in (y0, y1 - 0.025):
            f.span(x, x + 0.025, y, y + 0.025, z0, z1, st)
    f.span(x0 + 0.03, x1 - 0.03, y0 + 0.05, y1 - 0.03, z0 + 0.22, z0 + 0.235, st)
    # pastries on two levels: croissants, doughnuts, cake, macarons
    for lvl, zz in enumerate((z0 + 0.06, z0 + 0.235)):
        for k in range(6):
            px = x0 + 0.12 + k * 0.18
            py = (y0 + y1) / 2
            kind = (k + lvl) % 4
            if kind == 0:
                f.prism(0.06, 0.04, (px, py, zz), t("croissant"), sides=5, r_top=0.03, rz=0.3)
            elif kind == 1:
                f.prism(0.055, 0.03, (px - 0.04, py, zz), t("donut_pink" if lvl else "donut_choc"), sides=6)
                f.prism(0.055, 0.03, (px + 0.05, py + 0.04, zz), t("donut_pink"), sides=6)
            elif kind == 2:
                f.prism(0.08, 0.08, (px, py, zz), t("cake"), sides=6)
                f.prism(0.082, 0.015, (px, py, zz + 0.08), t("donut_pink"), sides=6)
            else:
                for j in range(3):
                    f.prism(0.025, 0.025, (px - 0.05 + j * 0.05, py - 0.03, zz), t("macaron_a" if j % 2 else "macaron_b"), sides=6)
    out = [f.obj(ctx, "pastry_case", density=PROP_DENSITY)]
    g = materials.glass(ctx.name("case_glass"), tint="#f4f8f8", roughness=0.04)
    out.append(geom.box(ctx, "pastry_glass", (x1 - x0 - 0.02, y1 - y0 - 0.02, z1 - z0 - 0.09),
                        ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + 0.06 + z1 - 0.03) / 2), g, uv=None))
    return out


def _counter_props(ctx, t):
    c = P.COUNTER
    z = c.z1
    b = Batch()
    # the till and its customer display, a tip jar, cup stacks, syrups, a napkin box
    rx = -2.75
    b.span(rx - 0.22, rx + 0.22, c.y0 + 0.1, c.y0 + 0.46, z, z + 0.1, t("screen_back"))
    b.span(rx - 0.04, rx + 0.04, c.y0 + 0.25, c.y0 + 0.3, z + 0.1, z + 0.3, t("steel"))
    b.span(rx - 0.15, rx + 0.15, c.y0 + 0.22, c.y0 + 0.27, z + 0.28, z + 0.5, t("screen_back"))
    b.prism(0.06, 0.16, (rx - 0.42, c.y0 + 0.1, z), t("jar"), sides=6)
    for k in range(3):
        b.prism(0.04, 0.3 - k * 0.06, (-3.3 + k * 0.1, c.y0 + 0.35, z), t("ceramic"), sides=6, r_top=0.046)
    for k, s in enumerate(("syrup_a", "syrup_b", "syrup_c", "syrup_a")):
        bx = -3.7 - k * 0.09
        b.prism(0.03, 0.24, (bx, c.y0 + 0.38, z), t(s), sides=5)
        b.prism(0.01, 0.06, (bx, c.y0 + 0.38, z + 0.24), t("black"), sides=4)
    b.span(-4.3, -4.15, c.y0 + 0.1, c.y0 + 0.2, z, z + 0.12, t("steel"))
    b.prism(0.045, 0.13, (-3.55, c.y0 + 0.5, z), t("chrome"), sides=6, r_top=0.038)
    # a beckoning cat figurine on the counter's end, paw up
    cx = c.x1 - 0.15
    b.span(cx - 0.06, cx + 0.06, c.y0 + 0.08, c.y0 + 0.18, z, z + 0.12, t("cream"))
    b.span(cx - 0.05, cx + 0.05, c.y0 + 0.08, c.y0 + 0.17, z + 0.12, z + 0.21, t("cream"))
    b.span(cx + 0.05, cx + 0.08, c.y0 + 0.1, c.y0 + 0.13, z + 0.12, z + 0.22, t("cream"))
    for ex in (-0.035, 0.035):
        b.prism(0.02, 0.03, (cx + ex, c.y0 + 0.125, z + 0.21), t("cream"), sides=3, r_top=0.0)
    b.span(cx - 0.03, cx + 0.03, c.y0 + 0.075, c.y0 + 0.08, z + 0.05, z + 0.09, t("donut_choc"))
    o = b.obj(ctx, "counter_props", density=PROP_DENSITY)
    scr = geom.panel(ctx, "till_screen", (0.26, 0.19), (rx, c.y0 + 0.215, z + 0.39), (0.0, -1.0, 0.0), t("register"))
    return [o, scr]


# ----------------------------------------------------------------------------- the back bar


def _back_bar(ctx, t):
    out = []
    y1 = I.y1
    b = Batch()
    b.span(-7.35, -1.5, y1 - 0.55, y1, 0.0, 0.9, t("wood"))
    b.span(-7.38, -1.47, y1 - 0.6, y1, 0.9, 0.95, t("stone"))
    b.span(-7.35, -1.5, y1 - 0.56, y1 - 0.55, 0.05, 0.85, t("wood_dark"))
    for x in (-6.4, -5.3, -4.2, -3.1):
        b.span(x - 0.005, x + 0.005, y1 - 0.565, y1 - 0.55, 0.08, 0.82, t("black"))
    # the shelving: a tall unit left, floating shelves under the menu, shelves right
    for z in (1.35, 1.85, 2.35, 2.85, 3.35):
        b.span(-7.4, -6.0, y1 - 0.32, y1, z, z + 0.04, t("wood_dark"))
    for x in (-7.42, -6.0):
        b.span(x, x + 0.04, y1 - 0.32, y1, 0.95, 3.4, t("wood_dark"))
    for z in (1.3, 1.7):
        b.span(-5.7, -3.1, y1 - 0.25, y1, z, z + 0.04, t("wood_dark"))
    for z in (1.4, 1.9, 2.4):
        b.span(-2.95, -1.55, y1 - 0.3, y1, z, z + 0.04, t("wood_dark"))
    out.append(b.obj(ctx, "back_bar"))
    # the fridge of cold drinks under the right end, glowing cool white
    fr = Batch()
    fr.span(-2.45, -1.6, y1 - 0.58, y1 - 0.56, 0.08, 0.86, t("steel"))
    out.append(fr.obj(ctx, "fridge_frame"))
    fz = geom.panel(ctx, "fridge_glow", (0.78, 0.7), (-2.025, y1 - 0.585, 0.47), (0.0, -1.0, 0.0),
                    _fridge(ctx))
    out.append(fz)
    # things on the shelves: jars of beans, mugs, books, small plants, bottles
    s = Batch()
    rng = ctx.child_rng("shelves")
    for z in (1.39, 1.89, 2.39, 2.89):
        x = -7.32
        while x < -6.1:
            pick = rng.random()
            if pick < 0.5:
                s.prism(0.065, 0.25 if z < 2.8 else 0.2, (x + 0.07, y1 - 0.16, z), t("jar"), sides=6)
                x += 0.17
            elif pick < 0.75:
                s.span(x, x + 0.22, y1 - 0.26, y1 - 0.04, z, z + 0.26 + rng.random() * 0.06, t("books"))
                x += 0.25
            else:
                s.prism(0.07, 0.11, (x + 0.08, y1 - 0.16, z), t("terracotta"), sides=6, r_top=0.085)
                for k in range(4):
                    a = k * math.pi / 2 + 0.4
                    _leaf(s, (x + 0.08, y1 - 0.16, z + 0.1), (math.cos(a) * 0.12, math.sin(a) * 0.08, 0.14), 0.05,
                          t("leaf"))
                x += 0.19
    for z in (1.34, 1.74):
        for k in range(9):
            mx = -5.6 + k * 0.28
            s.prism(0.045, 0.1, (mx, y1 - 0.12, z), t(("mug_a", "mug_b", "mug_c", "ceramic")[(k + int(z * 10)) % 4]),
                    sides=6)
            s.span(mx + 0.045, mx + 0.07, y1 - 0.13, y1 - 0.11, z + 0.02, z + 0.08, t("ceramic"))
    for z in (1.44, 1.94, 2.44):
        x = -2.9
        while x < -1.65:
            if rng.random() < 0.55:
                s.prism(0.06, 0.22, (x + 0.06, y1 - 0.15, z), t("jar"), sides=6)
                x += 0.15
            else:
                s.prism(0.028, 0.28, (x + 0.04, y1 - 0.15, z), t(("syrup_a", "syrup_b", "syrup_c")[int(rng.random() * 3)]),
                        sides=5)
                s.prism(0.012, 0.06, (x + 0.04, y1 - 0.15, z + 0.28), t("black"), sides=4)
                x += 0.1
    # a trailing plant on the top right shelf
    s.prism(0.08, 0.12, (-1.8, y1 - 0.15, 2.44), t("terracotta"), sides=6, r_top=0.09)
    for k in range(7):
        _leaf(s, (-1.8 + (k - 3) * 0.03, y1 - 0.2, 2.5), (0.04 * (k - 3), -0.05, -0.18 - 0.05 * (k % 3)), 0.04, t("leaf"))
    out.append(s.obj(ctx, "shelf_things", density=PROP_DENSITY))
    # the menu board in its frame
    mx, mz, mw, mh = -4.4, 2.75, 2.6, 2.6 * 72 / 128
    fb = Batch()
    fb.span(mx - mw / 2 - 0.06, mx + mw / 2 + 0.06, y1 - 0.05, y1, mz - mh / 2 - 0.06, mz + mh / 2 + 0.06, t("wood_dark"))
    out.append(fb.obj(ctx, "menu_frame"))
    out.append(geom.panel(ctx, "menu_board", (mw, mh), (mx, y1 - 0.055, mz), (0.0, -1.0, 0.0), t("menu")))
    return out


def _fridge(ctx):
    import bpy
    name = ctx.name("fridge")
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    from cpb.core.pixel import Canvas
    c = Canvas(32, 28, "#d8f0ff")
    cols = ["#2a6bff", "#ff2a3a", "#39ff7a", "#ffe14a", "#ff7a1a", "#e8f4ff"]
    for row, y in enumerate((3, 15)):
        c.rect(0, y + 9, 32, 1, "#8aa0b0")
        for k in range(8):
            c.rect(1 + k * 4, y + 1, 3, 8, cols[(k + row * 3) % len(cols)]).rect(2 + k * 4, y, 1, 1, "#e8e8e8")
    c.rect(0, 0, 32, 28, "#5a6a78", outline=True)
    return materials.emissive_backdrop(name, c.to_image(name), strength=1.4)


# ----------------------------------------------------------------------------- the window bar


def _stool(ctx, t, name, x, y, seat):
    b = Batch()
    b.prism(0.2, 0.03, (x, y, 0.0), t("black"), sides=8)
    b.prism(0.025, seat - 0.07, (x, y, 0.03), t("chrome"), sides=6)
    pts = [(x + 0.15 * math.cos(a), y + 0.15 * math.sin(a), 0.28)
           for a in [k * math.pi / 3 for k in range(7)]]
    b.path(pts, 0.01, t("chrome"))
    b.prism(0.06, 0.04, (x, y, seat - 0.09), t("chrome"), sides=6)
    b.prism(0.17, 0.05, (x, y, seat - 0.05), t("leather"), sides=8)
    return b.obj(ctx, name, density=PROP_DENSITY)


def _window_bar(ctx, t):
    out = []
    bar = P.BAR
    b = Batch()
    b.span(bar.x0, bar.x1, bar.y0, bar.y1, bar.z0, bar.z1, t("wood"))
    for x in (bar.x0 + 0.2, -5.6, -4.0, bar.x1 - 0.2):
        b.span(x - 0.02, x + 0.02, bar.y0 + 0.02, bar.y0 + 0.08, 0.0, bar.z0, t("steel"))
        b.span(x - 0.02, x + 0.02, bar.y0 + 0.02, bar.y1 - 0.06, bar.z0 - 0.04, bar.z0, t("steel"))
    o = b.obj(ctx, "window_bar")
    scene.tag(o, "cpb_part", "window_bar")
    out.append(o)
    for name, a in sorted(P.SEATS.items()):
        if a.name.startswith("customer_window"):
            s = _stool(ctx, t, "stool_" + name, a.pos[0], a.pos[1], a.seat_height)
            s["cafe_seat"] = name
            out.append(s)
    for k, x in enumerate((-6.95, -4.6)):
        out.append(_stool(ctx, t, "stool_spare_%d" % k, x, 1.35, 0.75))
    # on the bar at the empty places: a cup, an open book, a little cactus, sugar
    p = Batch()
    z = bar.z1
    p.prism(0.04, 0.08, (-6.95, 0.78, z), t("ceramic"), sides=6, r_top=0.045)
    p.prism(0.07, 0.01, (-6.95, 0.78, z), t("ceramic"), sides=6)
    p.span(-4.78, -4.42, 0.62, 0.86, z, z + 0.02, t("paper"))
    p.span(-4.61, -4.59, 0.62, 0.86, z + 0.02, z + 0.025, t("black"))
    p.prism(0.04, 0.06, (-5.3, 0.6, z), t("terracotta"), sides=6)
    p.prism(0.025, 0.09, (-5.3, 0.6, z + 0.06), t("leaf"), sides=5, r_top=0.018)
    p.prism(0.025, 0.08, (-2.75, 0.6, z), t("chrome"), sides=6)
    out.append(p.obj(ctx, "bar_things", density=PROP_DENSITY))
    return out


# ----------------------------------------------------------------------------- seating


def _chair(ctx, t, name, x, y, heading, seat=0.45):
    """A bistro chair whose sitter faces `heading` (layout degrees); the seat's centre at x, y."""
    b = Batch()
    rz = math.radians(heading)
    c = (x, y, 0.0)
    wd = t("wood_dark")
    for dx in (-0.17, 0.17):
        for dy in (-0.17, 0.17):
            b.box((0.03, 0.03, seat - 0.04), (x + dx, y + dy, (seat - 0.04) / 2), wd, rz=rz, pivot=c)
    b.box((0.42, 0.42, 0.04), (x, y, seat - 0.02), t("wood"), rz=rz, pivot=c)
    for dx in (-0.17, 0.17):
        b.box((0.03, 0.03, 0.42), (x + dx, y + 0.19, seat + 0.21), wd, rz=rz, pivot=c)
    b.box((0.4, 0.03, 0.12), (x, y + 0.19, seat + 0.36), t("wood"), rz=rz, pivot=c)
    b.box((0.36, 0.02, 0.03), (x, y, 0.18), wd, rz=rz, pivot=c)
    return b.obj(ctx, name, density=PROP_DENSITY)


def _table(ctx, t, name, x, y, r=P.TABLE_R, top=P.TABLE_TOP, square=False):
    b = Batch()
    if square:
        b.span(x - r, x + r, y - r, y + r, top - 0.04, top, t("wood"))
    else:
        b.prism(r, 0.04, (x, y, top - 0.04), t("wood"), sides=8, rz=math.pi / 8)
    b.prism(0.03, top - 0.04, (x, y, 0.02), t("black"), sides=6)
    b.prism(0.22, 0.02, (x, y, 0.0), t("black"), sides=6)
    return b.obj(ctx, name, density=PROP_DENSITY)


def _seating(ctx, t):
    out = []
    # the customer's table and chair (the anchor is the chair's seat)
    a = P.anchor("customer_table")
    tx, ty = P.TABLE_CENTER
    tb = _table(ctx, t, "table_customer", tx, ty)
    scene.tag(tb, "cpb_part", "table")
    out.append(tb)
    ch = _chair(ctx, t, "chair_customer", a.pos[0], a.pos[1], a.heading, a.seat_height)
    ch["cafe_seat"] = "customer_table"
    out.append(ch)
    fx, fy = tx - a.pos[0], ty - a.pos[1]
    out.append(_chair(ctx, t, "chair_customer_opposite", tx + fx * 0.95, ty + fy * 0.95, a.heading + 180.0))
    # the middle table on the rug, two chairs
    mt = _table(ctx, t, "table_middle", -4.2, 3.4)
    scene.tag(mt, "cpb_part", "table")
    out += [mt, _chair(ctx, t, "chair_middle_0", -4.75, 3.45, 90.0), _chair(ctx, t, "chair_middle_1", -3.65, 3.3, -90.0)]
    # the banquette on the left wall, two square tables and chairs facing it
    bq = Batch()
    x0 = I.x0 + 0.03
    bq.span(x0, x0 + 0.5, 2.3, 5.2, 0.0, 0.32, t("wood_dark"))
    bq.span(x0, x0 + 0.52, 2.3, 5.2, 0.32, 0.45, t("leather"))
    bq.span(x0, x0 + 0.14, 2.3, 5.2, 0.45, 1.05, t("leather"))
    for y in (2.3, 5.2 - 0.04):
        bq.span(x0, x0 + 0.55, y, y + 0.04, 0.0, 0.7, t("wood_dark"))
    for k in range(4):
        bq.span(x0 + 0.14, x0 + 0.26, 2.45 + k * 0.7, 2.95 + k * 0.7, 0.45, 0.8, t("fabric"))
    out.append(bq.obj(ctx, "banquette"))
    for k, y in enumerate((3.0, 4.5)):
        st = _table(ctx, t, "table_banquette_%d" % k, -6.55, y, r=0.3, square=True)
        scene.tag(st, "cpb_part", "table")
        out += [st, _chair(ctx, t, "chair_banquette_%d" % k, -5.95, y, -90.0)]
    # cups and a book on the tables
    p = Batch()
    for (x, y, z) in ((-4.3, 3.45, 0.74), (-4.05, 3.3, 0.74), (-6.6, 3.05, 0.74), (-6.5, 4.4, 0.74), (tx, ty, 0.74)):
        p.prism(0.06, 0.008, (x, y, z), t("ceramic"), sides=6)
        # an open cup (no cap: a top cap would lid the coffee), the coffee 6 mm under the rim
        p.prism(0.035, 0.075, (x, y, z + 0.008), t("ceramic"), sides=6, r_top=0.042, caps=False)
        p.prism(0.04, 0.002, (x, y, z + 0.075), t("coffee"), sides=6)
    p.span(-6.62, -6.38, 4.55, 4.72, 0.74, 0.77, t("books"))
    p.prism(0.05, 0.12, (-4.2, 3.4, 0.74), t("jar"), sides=6)
    out.append(p.obj(ctx, "table_things", density=PROP_DENSITY))
    return out


# ----------------------------------------------------------------------------- plants and corners


def _leaf(b, base, d, w, m):
    """A diamond leaf from base along d (a vector), half-width w, as one quad."""
    bx, by, bz = base
    dx, dy, dz = d
    L = math.sqrt(dx * dx + dy * dy) or 1.0
    sx, sy = -dy / L * w, dx / L * w
    mid = (bx + dx * 0.5, by + dy * 0.5, bz + dz * 0.5)
    b.quad([(bx, by, bz), (mid[0] + sx, mid[1] + sy, mid[2]), (bx + dx, by + dy, bz + dz),
            (mid[0] - sx, mid[1] - sy, mid[2])], m)


def _plant(b, t, x, y, z, height, r_pot, n_leaves, rng, spread=0.45):
    b.prism(r_pot, r_pot * 1.6, (x, y, z), t("terracotta"), sides=8, r_top=r_pot * 1.15)
    b.prism(r_pot * 1.1, 0.01, (x, y, z + r_pot * 1.5), t("soil"), sides=8)
    b.prism(0.015, height * 0.6, (x, y, z + r_pot * 1.5), t("leaf"), sides=4)
    for k in range(n_leaves):
        a = k * 2.399 + rng.random() * 0.4
        h = z + r_pot * 1.5 + height * (0.25 + 0.6 * k / max(1, n_leaves - 1))
        ln = spread * (0.6 + 0.4 * rng.random())
        _leaf(b, (x, y, h), (math.cos(a) * ln, math.sin(a) * ln, (rng.random() - 0.3) * 0.25), ln * 0.28, t("leaf"))


def _plants(ctx, t):
    rng = ctx.child_rng("plants")
    out = []
    for k, (x, y, h, r, n, sp) in enumerate(((I.x0 + 0.35, 5.6, 1.5, 0.2, 14, 0.45), (-0.85, 6.6, 1.1, 0.16, 10, 0.4))):
        b = Batch()
        _plant(b, t, x, y, 0.0, h, r, n, rng, sp)
        out.append(b.obj(ctx, "plant_floor_%d" % k, density=PROP_DENSITY))
    # hanging plants by the window on cords from the ceiling
    h = Batch()
    for x in (-7.0, -5.3):
        y, z = 0.62, 2.55
        h.prism(0.13, 0.16, (x, y, z), t("ceramic"), sides=6, r_top=0.15)
        for k in range(3):
            a = k * 2.094
            h.tube((x + 0.12 * math.cos(a), y + 0.12 * math.sin(a), z + 0.14), (x, y, I.z1 - 0.22), 0.004, t("cord"),
                   sides=3)
        for k in range(9):
            a = k * 0.7
            _leaf(h, (x + 0.1 * math.cos(a), y + 0.1 * math.sin(a), z + 0.12),
                  (0.12 * math.cos(a), 0.12 * math.sin(a), -0.3 - 0.1 * (k % 3)), 0.04, t("leaf"))
    out.append(h.obj(ctx, "plants_hanging", density=PROP_DENSITY))
    return out


def _corner(ctx, t):
    """By the door: an umbrella stand with two umbrellas, the cat's (empty) bed; on the
    right wall a narrow bookshelf."""
    b = Batch()
    b.prism(0.12, 0.45, (-0.75, 0.75, 0.0), t("steel"), sides=8)
    b.tube((-0.78, 0.74, 0.05), (-0.86, 0.7, 0.95), 0.025, t("black"), sides=5)
    b.tube((-0.72, 0.78, 0.05), (-0.66, 0.84, 0.88), 0.03, t("donut_pink"), sides=5)
    b.prism(0.03, 0.06, (-0.86, 0.7, 0.95), t("wood"), sides=4)
    b.prism(0.28, 0.12, (-0.95, 1.6, 0.0), t("cat_bed"), sides=8)
    b.prism(0.22, 0.07, (-0.95, 1.6, 0.0), t("fabric"), sides=8)
    b.prism(0.03, 0.03, (-0.7, 1.95, 0.0), t("donut_pink"), sides=4)
    sh = I.x1 - 0.32
    for z in (0.0, 0.5, 1.0, 1.5, 1.96):
        b.span(sh, I.x1, 4.9, 5.9, z, z + 0.04, t("wood"))
    for y in (4.9, 5.86):
        b.span(sh, I.x1, y, y + 0.04, 0.0, 2.0, t("wood"))
    for z in (0.04, 0.54, 1.04, 1.54):
        b.span(sh + 0.04, I.x1 - 0.02, 4.96, 5.6 + (z * 0.1), z, z + 0.32, t("books"))
    return [b.obj(ctx, "corner", density=PROP_DENSITY)]
