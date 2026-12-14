"""cafe (T02): its promises to the checks and to its siblings: names and place, the glass
facing the street, the seats and parts under the figure anchors, the clear spots on the
sidewalk, the warm lights, the neon name and its flicker, pixel images, face budgets."""
import math

import bpy
from mathutils import Vector

from cpb import cafe
from cpb.cafe import places as P
from cpb.core import anim, geom, layout, materials, palette, pixel
from cpb.core.scene import make_ctx

FACES_MAX = 3000
FACES_MODULE_MAX = 60000
GLASS_MIN = 12.0
MARGIN = 0.03


def _build():
    ctx = make_ctx("cafe")
    cafe.build(ctx)
    bpy.context.view_layer.update()
    return ctx, list(ctx.collection.all_objects)


def _bounds(o):
    if o.type == "MESH":
        return geom.world_bounds(o)
    p = o.matrix_world.translation
    return Vector(p), Vector(p)


def _inside(lo, hi, box, m=MARGIN):
    return (box.x0 - m <= lo.x and hi.x <= box.x1 + m and box.y0 - m <= lo.y and hi.y <= box.y1 + m
            and box.z0 - m <= lo.z and hi.z <= box.z1 + m)


def test_names_and_collection():
    ctx, objs = _build()
    assert len(objs) >= 60, "only %d objects" % len(objs)
    bad = [o.name for o in objs if not o.name.startswith("cafe.") or o.users_collection[0] != ctx.collection
           or len(o.users_collection) != 1]
    assert not bad, "outside CPB_cafe or unprefixed: %s" % bad[:5]
    for pool in (bpy.data.materials, bpy.data.images):
        bad = [d.name for d in pool if d.name.split(".", 1)[0] not in ("cafe", "core")
               and getattr(d, "type", "") not in ("RENDER_RESULT", "COMPOSITING")]
        assert not bad, "unprefixed data: %s" % bad[:5]


def test_everything_in_its_place():
    """Every object lies in the bay, the awning, the sign's slot or the frontage strip."""
    _, objs = _build()
    out = []
    for o in objs:
        lo, hi = _bounds(o)
        if not any(_inside(lo, hi, z) for z in P.ZONES):
            out.append("%s %s..%s" % (o.name, tuple(round(v, 2) for v in lo), tuple(round(v, 2) for v in hi)))
    assert not out, "outside the cafe's zones: %s" % out[:4]
    # the awning's front edge is the layout's AWNING_EDGE (T07 drips from it): its lowest,
    # outermost vertices are the edge's two ends, and nothing of the cafe hangs below it there
    aw = [o for o in objs if o.name == "cafe.awning"][0]
    front = [aw.matrix_world @ v.co for v in aw.data.vertices]
    ey = min(p.y for p in front)
    front = list({(round(p.x, 4), round(p.y, 4), round(p.z, 4)): p for p in front if abs(p.y - ey) < 1e-4}.values())
    lowest = sorted(front, key=lambda p: (round(p.z, 4), p.x))[:2]
    for p, e in zip(sorted(lowest, key=lambda p: p.x), P.AWNING_EDGE):
        assert (p - Vector(e)).length < 1e-4, (tuple(p), e)
    for o in objs:
        if o.type == "MESH":
            for v in o.data.vertices:
                w = o.matrix_world @ v.co
                assert not (abs(w.y - ey) < 0.02 and 2.0 < w.z < P.AWNING_EDGE[0][2] - 1e-4), "%s under the edge" % o.name


def test_glass_faces_the_street():
    _, objs = _build()
    panes = [o for o in objs if o.get("cpb_glass")]
    area = 0.0
    for o in panes:
        lo, hi = _bounds(o)
        assert _inside(lo, hi, P.STOREFRONT, 0.0), "%s outside the storefront" % o.name
        mw = o.matrix_world
        for p in o.data.polygons:
            n = (mw.to_3x3() @ p.normal).normalized()
            if n.y <= -0.9:
                area += p.area
    assert area >= GLASS_MIN, "street-facing glass %.1f m2" % area


def test_parts_and_seats_at_the_anchors():
    _, objs = _build()
    parts = {}
    for o in objs:
        if o.get("cpb_part"):
            parts.setdefault(o["cpb_part"], []).append(o)
    assert set(parts) >= {"counter", "window_bar", "table"}, sorted(parts)
    # the counter's front at y ~ 6.2, the barista behind it, inside its length
    b = P.anchor("barista").pos
    lo, hi = _bounds(parts["counter"][0])
    assert abs(lo.y - 6.12) < 0.1 and hi.y < b[1] - 0.08 and lo.x < b[0] < hi.x
    # the window bar in front of both window customers, above their seats
    lo, hi = _bounds(parts["window_bar"][0])
    for k in ("customer_window_1", "customer_window_2"):
        a = P.anchor(k)
        assert lo.x < a.pos[0] < hi.x and 0.3 < a.pos[1] - hi.y < 0.6 and hi.z > a.seat_height + 0.2, k
    # a table within reach along the table customer's facing
    a = P.anchor("customer_table")
    f = layout.facing(a.heading)
    reach = Vector((a.pos[0] + f[0] * 0.55, a.pos[1] + f[1] * 0.55))
    assert any((Vector(((l.x + h.x) / 2, (l.y + h.y) / 2)) - reach).length < 0.15
               for l, h in (_bounds(t) for t in parts["table"])), "no table in front of the customer"
    # a seat under each sitting anchor, its top at the seat height
    seats = {o["cafe_seat"]: o for o in objs if o.get("cafe_seat")}
    assert set(seats) == set(P.SEATS), sorted(seats)
    for k, o in seats.items():
        a = P.anchor(k)
        inv = o.matrix_world.inverted()
        start = inv @ Vector((a.pos[0], a.pos[1], a.pos[2] + a.seat_height + 0.3))
        hit, loc, _, _ = o.ray_cast(start, Vector((0.0, 0.0, -1.0)))
        top = (o.matrix_world @ loc).z if hit else None
        assert hit and abs(top - a.pos[2] - a.seat_height) < 0.03, "%s seat top %s" % (k, top)


def test_figures_have_room_and_sidewalk_spots_are_clear():
    """No vertex or face centre of any object (the figure's own seat aside) lies in a
    figure's torso box; nothing below 1.8 m stands on the cat's or the walker's spot."""
    _, objs = _build()
    for k in ("barista", "customer_window_1", "customer_window_2", "customer_table"):
        a = P.anchor(k)
        c = Vector((a.pos[0], a.pos[1], a.pos[2] + (a.seat_height + 0.4 if a.seat_height else 1.2)))
        for o in objs:
            if o.type != "MESH" or o.get("cafe_seat") == k:
                continue
            mw = o.matrix_world
            pts = [mw @ v.co for v in o.data.vertices] + [mw @ p.center for p in o.data.polygons]
            hit = [p for p in pts if abs(p.x - c.x) < 0.15 and abs(p.y - c.y) < 0.15 and abs(p.z - c.z) < 0.3]
            assert not hit, "%s is in the %s's way" % (o.name, k)
    for k, r in P.KEEP_CLEAR.items():
        a = layout.FIGURE_ANCHORS[k]
        for o in objs:
            lo, hi = _bounds(o)
            if lo.z > 1.8:
                continue
            dx = max(lo.x - a.pos[0], 0.0, a.pos[0] - hi.x)
            dy = max(lo.y - a.pos[1], 0.0, a.pos[1] - hi.y)
            assert math.hypot(dx, dy) >= r, "%s is on the %s's spot" % (o.name, k)


def test_warm_lights_inside():
    _, objs = _build()
    lights = [o for o in objs if o.type == "LIGHT"]
    assert all(o.get("cpb_module_light") for o in lights)
    warm = [o for o in lights if P.ROOM.contains(tuple(o.matrix_world.translation), 0.2) and o.data.energy > 0
            and palette.is_warm(tuple(o.data.color))]
    assert len(warm) >= 6, "%d warm lights inside" % len(warm)


def test_neon_name_in_its_slot_one_letter_flickers_everything_loops():
    _, objs = _build()
    neon = [o for o in objs if o.get("cpb_slot") == "cafe_name"]
    assert len(neon) == len(cafe.sign.NAME.replace(" ", "")) + 1
    box = P.SIGN.bounds(0.3)
    flick = []
    for o in neon:
        assert o.get("cpb_neon") and any(materials.is_emissive(s.material) for s in o.material_slots), o.name
        lo, hi = _bounds(o)
        assert _inside(lo, hi, box, 0.0), o.name
        for s in o.material_slots:
            sock = materials.emission_socket(s.material)
            if sock is not None and anim.curve_for(sock, "default_value") is not None:
                flick.append((o, sock))
    assert len(flick) == 1, [o.name for o, _ in flick]
    o, sock = flick[0]
    assert o["cafe_letter"] == "R"
    vals = {round(anim.evaluate(sock, "default_value", f), 4) for f in range(anim.FRAME_START, anim.FRAME_END + 1)}
    assert len(vals) > 1 and anim.is_periodic(sock, "default_value")
    # and everything else that moves (the TV's surge, the steam) repeats over the loop
    ids = [o for o in objs] + [m.node_tree for m in bpy.data.materials if m.name.startswith("cafe.") and m.node_tree]
    curves = [fc for i in ids for fc in anim.fcurves(i)]
    assert len(curves) >= 10, len(curves)
    for fc in curves:
        for f in (1, 50, 145, 211, 288):
            assert abs(fc.evaluate(f) - fc.evaluate(f + anim.LOOP_FRAMES)) < 1e-6, fc.data_path


def test_images_closest_within_size_and_faces_in_budget():
    _, objs = _build()
    n = 0
    for m in bpy.data.materials:
        if not m.name.startswith("cafe.") or m.node_tree is None:
            continue
        for node in m.node_tree.nodes:
            if node.type == "TEX_IMAGE":
                n += 1
                assert node.interpolation == pixel.INTERPOLATION, m.name
                w, h = node.image.size
                assert w <= pixel.MAX_SIZE and h <= pixel.MAX_SIZE, node.image.name
    assert n >= 20
    total = 0
    for o in objs:
        if o.type != "MESH":
            continue
        assert not o.modifiers, o.name
        assert not any(p.use_smooth for p in o.data.polygons), o.name
        f = len(o.data.polygons)
        assert f <= FACES_MAX, "%s has %d faces" % (o.name, f)
        total += f
    assert total <= FACES_MODULE_MAX, total
