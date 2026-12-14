"""figures (T06): a figure at each anchor, facing its heading; within the face budget; flat
and unmodified; pixel textures sampled Closest; names and collection; motion periodic and
in place; seated people on their seats and standing ones on their floor."""
import math

import bpy
from mathutils import Vector

import cpb.figures as figures
from cpb.core import anim, layout, pixel
from cpb.core.scene import make_ctx

FACES_MAX = 3000
FACES_MIN = 40
POS_TOL = 0.3
HEADING_TOL = 15.0
WANDER_MAX = 0.5
"""No part may move further than this over the loop: a cup lifted to the mouth travels about
0.4 m; walking across the frame would be metres."""
SEAT_TOL = 0.05
FLOOR_TOL = 0.025
SAMPLES = (1, 37, 100, 145, 211, 288)


def _build():
    ctx = make_ctx("figures")
    figs = figures.build(ctx)
    bpy.context.view_layer.update()
    return ctx, figs


def _roots():
    return {o["cpb_figure"]: o for o in bpy.data.objects if "cpb_figure" in o.keys()}


def _tree(o):
    out = [o]
    for c in o.children:
        out += _tree(c)
    return out


def _faces(o):
    return sum(len(x.data.polygons) for x in _tree(o) if x.type == "MESH")


def _lowest(o):
    mw = o.matrix_world
    return min((mw @ v.co).z for v in o.data.vertices)


def test_a_figure_at_every_anchor_facing_its_heading():
    _build()
    roots = _roots()
    assert set(roots) == set(layout.FIGURE_ANCHORS), sorted(roots)
    for name, a in layout.FIGURE_ANCHORS.items():
        r = roots[name]
        p = r.matrix_world.translation
        d = math.hypot(p.x - a.pos[0], p.y - a.pos[1])
        assert d <= POS_TOL and abs(p.z - a.pos[2]) <= 0.5, "%s is %.2f m from its anchor" % (name, d)
        fwd = r.matrix_world.to_3x3() @ Vector((0.0, -1.0, 0.0))
        ang = math.degrees(fwd.angle(Vector(layout.facing(a.heading))))
        assert ang <= HEADING_TOL, "%s faces %.1f degrees off its heading" % (name, ang)
        assert r.name.startswith("figures.") and _faces(r) >= FACES_MIN


def test_every_figure_within_the_face_budget():
    _build()
    for name, r in _roots().items():
        n = _faces(r)
        assert FACES_MIN <= n <= FACES_MAX, "%s has %d faces" % (name, n)
        for x in _tree(r):
            if x.type == "MESH":
                assert len(x.data.polygons) <= FACES_MAX


def test_flat_shaded_and_unmodified():
    ctx, _ = _build()
    meshes = [o for o in ctx.collection.all_objects if o.type == "MESH"]
    assert meshes
    for o in meshes:
        assert not any(p.use_smooth for p in o.data.polygons), "%s has smooth faces" % o.name
        assert not len(o.modifiers), "%s has modifiers" % o.name


def test_pixel_textures_closest_small_and_named():
    ctx, _ = _build()
    objs = list(ctx.collection.all_objects)
    assert all(o.name.startswith("figures.") for o in objs)
    assert all(list(o.users_collection) == [ctx.collection] for o in objs)
    mats = {m for o in objs if o.type == "MESH" for m in o.data.materials if m}
    n_img = 0
    for m in mats:
        assert m.name.startswith("figures."), m.name
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE":
                n_img += 1
                assert n.interpolation == pixel.INTERPOLATION, "%s samples %s" % (m.name, n.interpolation)
                assert n.image is not None and n.image.name.startswith("figures.")
                assert max(n.image.size) <= pixel.MAX_SIZE
    assert n_img >= 20, "only %d image nodes: the figures should wear pixel textures" % n_img


def test_motion_is_periodic_and_present():
    ctx, _ = _build()
    moving = set()
    curves = 0
    for o in ctx.collection.all_objects:
        for fc in anim.fcurves(o):
            curves += 1
            assert any(m.type == "CYCLES" for m in fc.modifiers), "%s %s has no Cycles modifier" % (o.name, fc.data_path)
            for f in SAMPLES:
                assert abs(fc.evaluate(f) - fc.evaluate(f + anim.LOOP_FRAMES)) < 1e-5, "%s %s[%d] not periodic" % (
                    o.name, fc.data_path, fc.array_index)
            vals = [fc.evaluate(f) for f in range(1, anim.LOOP_FRAMES + 1, 3)]
            assert max(vals) - min(vals) > 1e-4, "%s %s does not move" % (o.name, fc.data_path)
            moving.add(o.name.split(".")[1])
        assert not anim.drivers(o), "%s has drivers" % o.name
    assert moving == set(layout.FIGURE_ANCHORS), "no motion on: %s" % sorted(set(layout.FIGURE_ANCHORS) - moving)
    assert curves >= 20


def test_motion_stays_in_place():
    ctx, _ = _build()
    sc = bpy.context.scene
    roots = _roots()
    for r in roots.values():
        assert not anim.fcurves(r), "%s's root is animated" % r.name
    parts = [o for o in ctx.collection.all_objects if o.type == "MESH"]
    first = {}
    for f in (1, 73, 145, 217, 289):
        sc.frame_set(f)
        for o in parts:
            p = o.matrix_world.translation.copy()
            if o.name not in first:
                first[o.name] = p
            assert (p - first[o.name]).length <= WANDER_MAX, "%s moves %.2f m" % (o.name, (p - first[o.name]).length)
    sc.frame_set(1)


def test_seated_on_their_seats_standing_on_their_floor():
    _build()
    ob = bpy.data.objects
    for name, a in layout.FIGURE_ANCHORS.items():
        if name == "cat":
            lo = min(_lowest(o) for o in _tree(ob["figures.cat"]) if o.type == "MESH")
            assert abs(lo - a.pos[2]) <= FLOOR_TOL, "the cat floats %.3f" % (lo - a.pos[2])
            continue
        hips = ob["figures.%s.hips" % name]
        if a.seat_height > 0:
            seat = a.pos[2] + a.seat_height
            assert abs(hips.matrix_world.translation.z - (seat + 0.09)) <= SEAT_TOL, (
                "%s's hips at %.2f, seat at %.2f" % (name, hips.matrix_world.translation.z, seat))
            assert abs(_lowest(hips) - seat) <= SEAT_TOL, "%s does not sit on the seat" % name
        else:
            feet = [_lowest(ob["figures.%s.foot_%s" % (name, s)]) for s in ("l", "r")]
            lo = min(feet)
            assert abs(lo - a.pos[2]) <= FLOOR_TOL, "%s's lowest foot is %.3f off its floor" % (name, lo - a.pos[2])
            if name == "stair_person":
                rise = layout.STAIR.flights[0].rise
                assert abs(max(feet) - (a.pos[2] + rise)) <= FLOOR_TOL, "the upper foot is not on the next tread"
