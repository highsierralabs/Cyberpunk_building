"""T01, the building: what `cpb.building.build` promises (plans/T01-building.md §6).

Each test builds the module into a fresh scene (the runner wipes it before each test).
"""
import bpy
import numpy as np

from cpb.core import anim, layout as L, materials, pixel, scene as S

MARGIN = 0.005
OBJ_FACES_MAX = 3000
MODULE_FACES_MAX = 60000
"""The building's share of the scene's 400,000 faces (architecture.md §5)."""


def _build():
    import cpb.building as B
    from cpb.building import plan
    ctx = S.make_ctx("building")
    made = B.build(ctx)
    bpy.context.view_layer.update()
    return ctx, made, plan


def _face_boxes(o):
    """(name, lo, hi) world bounds of every face of a mesh object."""
    me = o.data
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    mw = np.array(o.matrix_world)
    w = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
    out = []
    for p in me.polygons:
        v = w[list(p.vertices)]
        out.append((v.min(axis=0), v.max(axis=0)))
    return out


def _hits(objs, box, margin=MARGIN):
    """Objects with a face reaching more than margin into box."""
    lo = np.array([box.x0, box.y0, box.z0]) + margin
    hi = np.array([box.x1, box.y1, box.z1]) - margin
    bad = []
    for o in objs:
        if o.type != "MESH":
            continue
        for flo, fhi in _face_boxes(o):
            if np.all(fhi >= lo) and np.all(flo <= hi):
                bad.append(o.name)
                break
    return bad


def test_names_and_collection():
    ctx, made, plan = _build()
    objs = ctx.objects()
    assert len(objs) > 100, len(objs)
    for o in objs:
        assert o.name.startswith("building."), o.name
        assert [c.name for c in o.users_collection] == ["CPB_building"], (o.name, o.users_collection)
        for slot in getattr(o, "material_slots", []):
            m = slot.material
            assert m is not None and S.prefix_of(m.name) in ("building", "core"), (o.name, m)
    for im in bpy.data.images:
        if im.type == "IMAGE":
            assert S.prefix_of(im.name) in ("building", "core"), im.name
    for a in bpy.data.actions:
        assert S.prefix_of(a.name) == "building", a.name


def test_other_tasks_zones_empty():
    """Nothing in the café bay, the stair bay's ground floor, the gallery zone, the
    storefront, the awning or the café room."""
    ctx, made, plan = _build()
    objs = ctx.objects()
    for name, box in plan.keep_out().items():
        bad = _hits(objs, box)
        assert not bad, "%s holds building geometry: %s" % (name, bad[:6])


def test_sign_slots_clear():
    """Every other module's slot volume (and the wall behind the air and blade slots) is
    free of building geometry; no opening, balcony or AC unit on the plain walls."""
    ctx, made, plan = _build()
    objs = ctx.objects()
    vols = plan.slot_volumes()
    assert set(vols) == {n for n, s in L.SIGN_SLOTS.items() if s.module != "building"}
    assert vols["facade_holo"].y1 > -0.01 and vols["vertical_banner"].y1 > -0.01
    for name, box in vols.items():
        bad = _hits(objs, box)
        assert not bad, "slot %s holds building geometry: %s" % (name, bad[:6])
    bad = _hits(objs, plan.BILLBOARD_FRONT_LOW)
    assert not bad, "tall roof clutter in front of the billboard: %s" % bad[:6]
    plain = plan.plain_rects()
    assert plain, "the facade hologram's wall is not kept plain"
    for (a, b, c, d) in plain:
        for o in plan.OPENINGS:
            assert o.x1 <= a or o.x0 >= b or o.z1 <= c or o.z0 >= d, (o.name, (a, b, c, d))
        for bl in plan.BALCONIES:
            assert bl.x1 <= a or bl.x0 >= b or bl.z + 1.1 <= c or bl.z - 0.2 >= d, bl.name
        for ac in plan.AC_UNITS:
            hw = ac.size[0] / 2
            assert ac.x + hw <= a or ac.x - hw >= b or ac.z_top <= c or ac.z_top - ac.size[1] >= d, ac.name


def test_openings_fit_the_facade():
    """Openings lie inside the owned facade of their floor, below the next floor, apart."""
    from cpb.building import plan
    for o in plan.OPENINGS:
        z0, z1 = plan.band(o.floor)
        assert z0 < o.z0 and o.z1 < min(z1, plan.CORNICE_Z0) - 0.1, o.name
        assert any(a + 0.2 <= o.x0 and o.x1 <= b - 0.2 for a, b in plan.segments(o.floor)), o.name
    for i, a in enumerate(plan.OPENINGS):
        for b in plan.OPENINGS[i + 1:]:
            apart = a.floor != b.floor or a.x1 + 0.2 <= b.x0 or b.x1 + 0.2 <= a.x0
            assert apart, (a.name, b.name)
    floors = {o.floor for o in plan.OPENINGS if o.glazed}
    assert floors == set(plan.FLOORS)
    kinds = {o.kind for o in plan.OPENINGS}
    assert {"window", "wide", "narrow", "door", "blocked", "boarded"} <= kinds, kinds


def test_face_budgets_and_flat():
    ctx, made, plan = _build()
    total = 0
    for o in ctx.objects():
        if o.type != "MESH":
            continue
        n = len(o.data.polygons)
        total += n
        assert n <= OBJ_FACES_MAX, (o.name, n)
        assert not any(p.use_smooth for p in o.data.polygons), o.name
        assert not any(m.type in {"SUBSURF", "MULTIRES"} for m in o.modifiers), o.name
    assert 3000 < total <= MODULE_FACES_MAX, total


def test_pixel_textures():
    """Every image node of the module's materials samples Closest; images within size;
    every architecture surface wears a texture."""
    ctx, made, plan = _build()
    mats = {s.material for o in ctx.objects() for s in o.material_slots if s.material}
    textured = 0
    for m in mats:
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE":
                assert n.interpolation == pixel.INTERPOLATION, (m.name, n.interpolation)
                w, h = n.image.size
                assert w <= pixel.MAX_SIZE and h <= pixel.MAX_SIZE, (n.image.name, w, h)
                textured += 1
    assert textured >= 40, textured
    for key in ("facade_f3_left", "facade_f3_right", "facade_f1_left", "piers", "slab_edge", "cornice",
                "roof_slab", "parapet", "side_walls"):
        o = bpy.data.objects[ctx.name(key)]
        assert materials.texture_size(o.data.materials[0]) is not None, key


def test_windows_states_and_animation():
    """At least three window states, glass tagged and facing the street, and at least one
    animated window whose light repeats over the loop and changes within it."""
    ctx, made, plan = _build()
    states = {o["building_window"] for o in made["backdrops"]}
    assert len(states) >= 3 and {"warm", "tv", "dark"} <= states, states
    assert len(made["backdrops"]) == sum(1 for o in plan.OPENINGS if o.glazed)
    glass = S.tagged("cpb_glass", objects=ctx.objects())
    assert len(glass) == len(plan.FLOORS)
    for g in glass:
        for p in g.data.polygons:
            assert p.normal.y < -0.99, g.name
    animated = made["animated"]
    assert len(animated) >= 2, len(animated)
    for o in animated:
        sock = materials.emission_socket(o.data.materials[0])
        assert anim.is_periodic(sock, "default_value"), o.name
        vals = [anim.evaluate(sock, "default_value", f) for f in range(1, anim.LOOP_FRAMES + 2)]
        assert abs(vals[0] - vals[-1]) < 1e-6, o.name
        assert abs(vals[0] - vals[-2]) < 1e-6, "a step at the seam: %s" % o.name
        assert max(vals) - min(vals) > 0.3, o.name
    blink = bpy.data.objects[ctx.name("warning_light")]
    assert anim.is_periodic(materials.emission_socket(blink.data.materials[0]), "default_value")


def test_ground_frame_and_roof():
    """The piers and slab edge are where the layout puts them; the roof's clutter stays
    under the height limit and the roof has its named parts."""
    ctx, made, plan = _build()
    piers = bpy.data.objects[ctx.name("piers")]
    from cpb.core import geom
    lo, hi = geom.world_bounds(piers)
    assert abs(lo.x - L.PIERS["left"].x0) < 1e-4 and abs(hi.x - L.PIERS["right"].x1) < 1e-4
    assert abs(hi.z - L.GROUND_FLOOR_H) < 1e-4 and abs(lo.y - L.PIERS["left"].y0) < 1e-4
    lo, hi = geom.world_bounds(bpy.data.objects[ctx.name("slab_edge")])
    assert abs(lo.z - L.SLAB_EDGE.z0) < 1e-4 and abs(hi.z - L.SLAB_EDGE.z1) < 1e-4
    for key in ("tank_a", "tank_b", "stair_hut", "mast", "aerials", "dishes", "vents", "parapet", "cornice"):
        assert ctx.name(key) in bpy.data.objects, key
    for o in ctx.objects():
        lo, hi = geom.world_bounds(o)
        assert hi.z <= L.ROOF_CLUTTER_MAX_Z, (o.name, hi.z)
        assert L.BUILDING.x0 - 0.4 <= lo.x and hi.x <= L.BUILDING.x1 + 1e-4, (o.name, lo.x, hi.x)
