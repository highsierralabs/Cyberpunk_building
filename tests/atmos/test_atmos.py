"""atmos (T07): tags and names, exact periodicity of every moving part, where the rain and
steam are, the compositor and colour, no drivers."""
import bpy
import numpy as np

from cpb.core import anim, layout, scene as S


def _build():
    import cpb.atmos as A
    ctx = S.make_ctx("atmos")
    A.build(ctx)
    return ctx


def _points(obj, frame):
    sc = bpy.context.scene
    sc.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    try:
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
    finally:
        ev.to_mesh_clear()
    return co.reshape(-1, 3) + np.array(obj.matrix_world.translation)


def _base(obj):
    co = np.empty(len(obj.data.vertices) * 3)
    obj.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def test_names_tags_collection():
    ctx = _build()
    objs = ctx.objects()
    assert objs and all(o.name.startswith("atmos.") for o in objs), [o.name for o in objs if not o.name.startswith("atmos.")]
    assert all(o.users_collection[0] == ctx.collection and len(o.users_collection) == 1 for o in objs)
    for pool in (bpy.data.materials, bpy.data.node_groups, bpy.data.images, bpy.data.worlds):
        mine = [x.name for x in pool if not x.name.startswith(("atmos.", "core."))
                and getattr(x, "type", "") not in {"RENDER_RESULT", "COMPOSITING"}]
        assert not mine, mine
    fog = S.tagged("cpb_fog")
    assert len(fog) == 2
    for o in fog:
        out = next(n for n in o.material_slots[0].material.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
        assert out.inputs["Volume"].is_linked
    assert [o.name for o in S.tagged("cpb_rain")] == ["atmos.rain"]
    assert {o.name for o in S.tagged("cpb_instancer")} == {"atmos.splashes", "atmos.drips", "atmos.drip_splashes",
                                                           "atmos.steam", "atmos.roof_steam"}
    moon = S.tagged("cpb_module_light", "moon")
    assert len(moon) == 1 and moon[0].type == "LIGHT" and moon[0].data.type == "SUN"
    assert bpy.context.scene.world.name == "atmos.world"


def test_rain_exactly_periodic_odd_wraps():
    from cpb.atmos import params as P
    _build()
    rain = bpy.data.objects["atmos.rain"]
    assert P.RAIN_WRAPS % 2 == 1
    p1, p8, pm, pe = (_points(rain, f) for f in (1, 8, anim.FRAME_START + anim.LOOP_FRAMES // 2, 1 + anim.LOOP_FRAMES))
    assert len(p1) >= 4 * 1000
    assert np.abs(p1 - pe).max() <= 1e-5, np.abs(p1 - pe).max()
    assert np.abs(p1 - p8).mean() > 1.0
    # mid-loop: every streak half a column from where it was (odd wraps), so frame 145 != frame 1
    dz = np.abs(p1.reshape(-1, 4, 3).mean(axis=1)[:, 2] - pm.reshape(-1, 4, 3).mean(axis=1)[:, 2])
    assert np.allclose(np.minimum(dz, P.RAIN_H - dz), P.RAIN_H / 2, atol=1e-3), (dz.min(), dz.max())
    # still within its column, and nothing ever under the awning or the galleries
    sheltered = 0
    for f in (1, 50, 145, 230):
        p = _points(rain, f)
        assert p[:, 2].min() >= P.RAIN_Z0 - 0.4 and p[:, 2].max() <= P.RAIN_Z0 + P.RAIN_H + 0.4
        assert p[:, 1].max() < layout.AWNING_EDGE[0][1] and p[:, 1].max() < layout.GALLERIES[0].y0
        q = p.reshape(-1, 4, 3)
        mid, ext = q.mean(axis=1), np.ptp(q, axis=1).max(axis=1)
        # the shelters as the layout has them (independent of params): under the stair's
        # flights, in its lane; under the umbrella at the walker's anchor
        ux, uy, uz = layout.FIGURE_ANCHORS["umbrella_walker"].pos
        stair = layout.Box(layout.STAIR.flights[0].start[0], layout.STAIR.flights[0].end[0], layout.STAIR.lane_y0,
                           layout.STAIR.lane_y1, layout.SIDEWALK_Z, layout.FLOOR_LEVELS[1] - 0.3)
        umbrella = layout.Box(ux - 0.4, ux + 0.4, uy - 0.4, uy + 0.4, uz, uz + 1.9)
        for box in (stair, umbrella):
            inside = np.array([box.contains(m, margin=-0.02) for m in mid])
            sheltered += int(inside.sum())
            assert ext[inside].max(initial=0.0) < 1e-4, (f, box, ext[inside].max())
    assert sheltered > 20, sheltered


def test_scattered_parts_periodic_and_moving():
    _build()
    for name in ("atmos.splashes", "atmos.drips", "atmos.drip_splashes", "atmos.steam", "atmos.roof_steam"):
        o = bpy.data.objects[name]
        p1, pe = _points(o, 1), _points(o, 1 + anim.LOOP_FRAMES)
        assert len(p1) == len(pe) and len(p1) > 0
        assert np.abs(p1 - pe).max() <= 1e-5, (name, np.abs(p1 - pe).max())
        moved = max(np.abs(p1 - _points(o, f)).max() for f in (5, 13, 61))
        assert moved > 0.01, (name, moved)
        # every period divides the loop but not half of it: mid-loop differs from frame 1
        mid = np.abs(p1 - _points(o, anim.FRAME_START + anim.LOOP_FRAMES // 2)).max(axis=1)
        assert (mid > 1e-3).mean() > 0.5, (name, (mid > 1e-3).mean())


def test_drips_hang_from_the_awning_edge_and_land_on_the_sidewalk():
    _build()
    o = bpy.data.objects["atmos.drips"]
    (x0, ey, ez), (x1, _, _) = layout.AWNING_EDGE
    b = _base(o)
    assert b[:, 0].min() >= x0 and b[:, 0].max() <= x1
    assert np.abs(b[:, 1] - ey).max() < 0.05 and b[:, 2].max() <= ez + 1e-6
    low = min(_points(o, f)[:, 2].min() for f in range(1, 49))
    assert layout.SIDEWALK_Z - 0.1 <= low <= 1.0, low


def test_steam_rises_from_the_vents_and_the_roof_stack():
    from cpb.atmos import params as P
    _build()
    st = bpy.data.objects["atmos.steam"]
    c = np.empty(len(st.data.vertices) * 3)
    st.data.attributes["atmos_c"].data.foreach_get("vector", c)
    c = c.reshape(-1, 3)
    for v in layout.STEAM_VENTS:
        d = np.hypot(c[:, 0] - v[0], c[:, 1] - v[1])
        assert (d < 0.6).sum() >= 4 * 6, v
    assert len(c) == 4 * P.STEAM_CARDS * len(layout.STEAM_VENTS)
    stack = bpy.data.objects["atmos.exhaust_stack"]
    x, y, z = P.ROOF_EXHAUST
    assert layout.BUILDING.contains_xy((x, y), margin=-1.0) and abs(z - layout.ROOF_Z) < 1e-6
    bill = layout.SIGN_SLOTS["roof_billboard"].bounds(depth=0.5)
    assert not bill.contains_xy((x, y), margin=1.0)
    assert abs(stack.location.z - z) < 1e-4
    top = _points(bpy.data.objects["atmos.roof_steam"], 60)[:, 2]
    assert top.max() > layout.EAVES_Z + 3.0 and top.max() < layout.ROOF_CLUTTER_MAX_Z + 6.0


def test_compositor_and_view_transform():
    _build()
    sc = bpy.context.scene
    ng = sc.compositing_node_group
    assert ng is not None and ng.name == "atmos.look"
    kinds = {n.bl_idname: n for n in ng.nodes}
    g = kinds["CompositorNodeGlare"]
    assert g.inputs["Type"].default_value == "Bloom" and g.inputs["Strength"].default_value > 0
    assert kinds["CompositorNodeLensdist"].inputs["Dispersion"].default_value > 0
    out = kinds["NodeGroupOutput"]
    assert out.inputs[0].is_linked
    # the output is reached from the render layers through the whole chain
    seen, todo = set(), [out]
    while todo:
        n = todo.pop()
        if n.name in seen:
            continue
        seen.add(n.name)
        todo += [lk.from_node for s in n.inputs for lk in s.links]
    reached = {ng.nodes[s].bl_idname for s in seen}
    for k in ("CompositorNodeRLayers", "CompositorNodeGlare", "CompositorNodeLensdist", "CompositorNodeHueSat",
              "CompositorNodeImageCoordinates"):
        assert k in reached, k
    assert sc.view_settings.view_transform == "AgX" and sc.render.use_compositing


def test_world_is_dark_with_a_glow_low_down():
    from cpb.atmos import sky
    from cpb.core import palette
    _build()
    lum = lambda c: 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    z, h = palette.linear(sky.ZENITH), palette.linear(sky.HORIZON)
    assert lum(z) < 0.002 and lum(z) < lum(h) < 0.03
    assert bpy.data.objects["atmos.moon"].data.energy < 0.5


def test_no_drivers_anywhere():
    _build()
    pools = (bpy.data.objects, bpy.data.materials, bpy.data.node_groups, bpy.data.worlds, bpy.data.scenes,
             bpy.data.lights, bpy.data.meshes)
    n = 0
    for pool in pools:
        for idb in pool:
            ad = getattr(idb, "animation_data", None)
            if ad is not None:
                n += len(ad.drivers)
        for idb in pool:
            nt = getattr(idb, "node_tree", None)
            ad = getattr(nt, "animation_data", None) if nt is not None else None
            if ad is not None:
                n += len(ad.drivers)
    assert n == 0, n
