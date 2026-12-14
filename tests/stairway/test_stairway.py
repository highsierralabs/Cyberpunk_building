"""stairway (T03): the stair climbs from the sidewalk to each gallery at a walkable rise,
every gallery has its doors, the stair person has a tread under them, the module keeps to
its names, its footprint and the sign slot over the entrance, its animation is periodic,
its images are Closest and its meshes within the face budgets."""
import bpy
from mathutils import Vector

from cpb.core import anim, layout as L, pixel
from cpb.core.scene import make_ctx

RISE = (0.15, 0.22)
FACES_PER_OBJECT = 3000
FACES_MODULE = 60000


def _build():
    import cpb.stairway as st
    ctx = make_ctx("stairway")
    st.build(ctx)
    bpy.context.view_layer.update()
    return ctx


def _tops(o):
    """[(z, centre Vector, (xmin, xmax, ymin, ymax))] of an object's upward faces, world."""
    mw = o.matrix_world
    out = []
    for p in o.data.polygons:
        n = (mw.to_3x3() @ p.normal).normalized()
        if n.z > 0.9 and p.area > 0.005:
            vs = [mw @ o.data.vertices[i].co for i in p.vertices]
            out.append((sum(v.z for v in vs) / len(vs), mw @ p.center,
                        (min(v.x for v in vs), max(v.x for v in vs), min(v.y for v in vs), max(v.y for v in vs))))
    return out


def test_names_and_collection():
    ctx = _build()
    objs = ctx.objects()
    assert len(objs) > 40
    for o in bpy.data.objects:
        if o.name.startswith("stairway."):
            assert o.users_collection and all(c == ctx.collection for c in o.users_collection), o.name
    for o in objs:
        assert o.name.startswith("stairway."), o.name
    for m in bpy.data.materials:
        assert m.name.startswith(("stairway.", "core.")), m.name
    for im in bpy.data.images:
        if im.type not in {"RENDER_RESULT", "COMPOSITING"}:
            assert im.name.startswith(("stairway.", "core.")), im.name
    for pool in (bpy.data.lights, bpy.data.actions, bpy.data.node_groups):
        for d in pool:
            assert d.name.startswith(("stairway.", "core.")), d.name


def test_flights_ascend_at_a_walkable_rise():
    _build()
    flights = sorted((o for o in bpy.data.objects if o.get("stairway_flight")), key=lambda o: o["stairway_flight"])
    assert len(flights) == len(L.STAIR.flights)
    for o, fl in zip(flights, L.STAIR.flights):
        zs = sorted({round(t[0], 4) for t in _tops(o)})
        xs = [x for z, x in sorted((round(t[0], 4), t[1].x) for t in _tops(o))]
        assert len(zs) == fl.risers - 1, (o.name, len(zs))
        assert all(b > a for a, b in zip(xs, xs[1:])), "%s: treads do not climb along the run" % o.name
        chain = [fl.start[2]] + zs + [fl.end[2]]
        for a, b in zip(chain, chain[1:]):
            assert RISE[0] <= b - a <= RISE[1], "%s: a rise of %.3f m at z %.2f" % (o.name, b - a, a)
    # the chain: the sidewalk, then each gallery's level in turn
    assert abs(L.STAIR.flights[0].start[2] - L.SIDEWALK_Z) < 1e-6
    for fl, g in zip(L.STAIR.flights, L.GALLERIES):
        assert abs(fl.end[2] - g.z) < 1e-6
    steps = [o for o in bpy.data.objects if o.get("cpb_step")]
    for g in L.GALLERIES:
        assert any(abs(t[0] - g.z) < 0.01 for o in steps for t in _tops(o)), "no landing at gallery %d" % g.level


def test_doors_on_every_gallery():
    _build()
    for g in L.GALLERIES:
        slabs = [o for o in bpy.data.objects if o.get("cpb_gallery") == g.level and "cpb_gallery" in o.keys()]
        assert len(slabs) == 1, "gallery %d slab" % g.level
        assert any(abs(t[0] - g.z) < 0.01 for t in _tops(slabs[0]))
        doors = [o for o in bpy.data.objects if "cpb_door" in o.keys() and o["cpb_door"] == g.level]
        assert len(doors) >= g.door_min, "gallery %d: %d doors" % (g.level, len(doors))
        for d in doors:
            lo = min((d.matrix_world @ Vector(c)).z for c in d.bound_box)
            assert abs(lo - g.z) <= 0.3 and -0.4 <= d.matrix_world.translation.y <= 0.6, d.name
            assert L.GALLERY_ZONE.x0 <= d.matrix_world.translation.x <= L.GALLERY_ZONE.x1, d.name


def test_tread_under_the_stair_person():
    _build()
    a = L.FIGURE_ANCHORS["stair_person"]
    assert a.support == "stairway"
    under = []
    for o in bpy.data.objects:
        if o.get("cpb_step"):
            for z, c, (x0, x1, y0, y1) in _tops(o):
                if x0 <= a.pos[0] <= x1 and y0 <= a.pos[1] <= y1 and abs(z - a.pos[2]) <= 0.05:
                    under.append(o.name)
    assert under, "no tread or landing under %s" % (a.pos,)


def _all_points(o):
    mw = o.matrix_world
    pts = [mw @ v.co for v in o.data.vertices]
    pts += [mw @ p.center for p in o.data.polygons]
    return pts


def test_inside_footprint_and_sign_slot_clear():
    ctx = _build()
    zones = [L.STAIR_FOOTPRINT, L.BAYS["stair"], L.GALLERY_ZONE]
    s = L.SIGN_SLOTS["stair_side"]
    b = s.bounds(0.3)
    slot = L.Box(b.x0, b.x1, b.y0, -0.001, b.z0, b.z1)
    for o in ctx.objects():
        if o.type != "MESH":
            continue
        for p in _all_points(o):
            assert any(z.contains(tuple(p), 0.06) for z in zones), "%s has a point at %s outside" % (o.name, tuple(p))
            if o.name != "stairway.wall_ground":
                assert not slot.contains(tuple(p)), "%s in the stair_side sign slot at %s" % (o.name, tuple(p))


def test_animation_periodic_and_alive():
    ctx = _build()
    curves = 0
    lights = [o.data for o in ctx.objects() if o.type == "LIGHT"]
    trees = [m.node_tree for m in bpy.data.materials if m.name.startswith("stairway.") and m.node_tree]
    for idb in lights + trees:
        for fc in anim.fcurves(idb):
            curves += 1
            assert any(m.type == "CYCLES" for m in fc.modifiers), "%s %s" % (idb.name, fc.data_path)
            for f in (1, 37, 100, 145, 211, 288):
                assert abs(fc.evaluate(f) - fc.evaluate(f + anim.LOOP_FRAMES)) < 1e-6, (idb.name, fc.data_path, f)
            assert anim.drivers(idb) == []
    assert curves >= 6
    tube = bpy.data.lights[ctx.name("tube_light")]
    vals = {round(anim.fcurve(tube, "energy").evaluate(f), 3) for f in range(1, anim.LOOP_FRAMES + 1)}
    assert len(vals) >= 2, "the fluorescent tube does not flicker"
    blink = [l for l in lights if anim.fcurve(l, "energy") is not None
             and len({round(anim.fcurve(l, "energy").evaluate(f), 3) for f in range(1, 289)}) >= 2
             and "doorlight" in l.name]
    assert blink, "no door light blinks"
    assert len([o for o in ctx.objects() if o.type == "LIGHT" and o.get("cpb_module_light")]) >= 8


def test_images_closest_and_within_size():
    _build()
    n = 0
    for m in bpy.data.materials:
        if not m.name.startswith("stairway.") or not m.node_tree:
            continue
        for node in m.node_tree.nodes:
            if node.type == "TEX_IMAGE":
                n += 1
                assert node.interpolation == pixel.INTERPOLATION, (m.name, node.name)
                assert node.image is not None and node.image.packed_file is not None, (m.name, node.name)
                assert max(node.image.size) <= pixel.MAX_SIZE, node.image.name
    assert n >= 30


def test_face_budgets_and_flat():
    ctx = _build()
    total = 0
    for o in ctx.objects():
        if o.type != "MESH":
            continue
        assert not o.modifiers, o.name
        assert not any(p.use_smooth for p in o.data.polygons), o.name
        nf = len(o.data.polygons)
        assert nf <= FACES_PER_OBJECT, "%s: %d faces" % (o.name, nf)
        total += nf
    assert total <= FACES_MODULE, total
