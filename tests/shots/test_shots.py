"""shots (T08): every camera tagged and named, its render settings present, the loop camera
periodic with its closing key and no driver, the clip planes clear of the far sidewalk."""
import math

import bpy

from cpb.core import anim, layout, scene as S

FAR_SIDEWALK_PROPS_Y = -11.66
"""The far sidewalk's props reach y -11.66 (bollards); a clip plane must lie nearer the
building than that, or it would cut one in half."""


def _build():
    import cpb.shots as SH
    ctx = S.make_ctx("shots")
    cams = SH.build(ctx)
    return SH, ctx, cams


def test_cameras_tagged_named_and_in_their_collection():
    SH, ctx, cams = _build()
    objs = ctx.objects()
    assert objs and all(o.type == "CAMERA" for o in objs), [o.name for o in objs]
    assert all(o.name == "shots." + o["cpb_shot"] for o in objs), [o.name for o in objs]
    assert all(o.data.name.startswith("shots.") for o in objs)
    assert all(len(o.users_collection) == 1 and o.users_collection[0] == ctx.collection for o in objs)
    stills = [o for o in objs if o["cpb_kind"] == "still"]
    assert 6 <= len(stills) <= 8, len(stills)
    names = {o["cpb_shot"] for o in objs}
    assert {"hero", "cafe", "stairway", "holograms", "loop"} <= names, names
    assert [o["cpb_shot"] for o in stills] == SH.shot_names()
    assert [o["cpb_shot"] for o in objs if o["cpb_kind"] == "loop"] == ["loop"]
    assert bpy.context.scene.camera.name == "shots.hero"
    assert {o.name for o in S.tagged("cpb_shot")} == {o.name for o in objs}


def test_render_settings_present():
    SH, ctx, cams = _build()
    for o in ctx.objects():
        res, samples = list(o["cpb_res"]), int(o["cpb_samples"])
        assert len(res) == 2 and all(int(v) > 0 for v in res), (o.name, res)
        assert samples > 0, o.name
        assert o["cpb_note"], o.name
    hero = bpy.data.objects["shots.hero"]
    assert list(hero["cpb_res"]) == [3840, 2160]
    loop = bpy.data.objects["shots.loop"]
    assert list(loop["cpb_res"]) == [1920, 1080]
    sc = bpy.context.scene
    assert (sc.render.resolution_x, sc.render.resolution_y) == (3840, 2160), "the file renders the hero as delivered"
    # planted-fault run 2026-12-13: a 50% preview setting left in passed every case
    assert sc.render.resolution_percentage == 100, ("the file renders at %d%%" % sc.render.resolution_percentage)
    assert sc.cycles.samples == int(hero["cpb_samples"])
    for o in ctx.objects():
        w, h = (int(v) for v in o["cpb_res"])
        assert abs(w / h - 16 / 9) < 1e-3, (o.name, "every shot is 16:9, so any 16:9 resolution keeps its framing")


def test_loop_camera_periodic_with_closing_key_and_no_driver():
    SH, ctx, cams = _build()
    loop = bpy.data.objects["shots.loop"]
    fcs = anim.fcurves(loop)
    paths = {(fc.data_path, fc.array_index) for fc in fcs}
    assert {("location", 0), ("location", 1), ("location", 2), ("rotation_euler", 2)} <= paths, paths
    end = anim.FRAME_START + anim.LOOP_FRAMES
    for fc in fcs:
        keys = {round(k.co.x): k.co.y for k in fc.keyframe_points}
        assert anim.FRAME_START in keys and end in keys, (fc.data_path, sorted(keys))
        assert abs(keys[anim.FRAME_START] - keys[end]) < 1e-9, fc.data_path
        assert any(m.type == "CYCLES" for m in fc.modifiers), fc.data_path
        for f in (1, 37, 100, 145, 211, 288):
            assert abs(fc.evaluate(f) - fc.evaluate(f + anim.LOOP_FRAMES)) < 1e-6, (fc.data_path, f)
    assert not anim.drivers(loop)
    assert all(not anim.fcurves(o) for o in ctx.objects() if o != loop), "only the loop camera moves"
    sc = bpy.context.scene
    sc.frame_set(1)
    p1 = loop.matrix_world.translation.copy()
    sc.frame_set(145)
    p145 = loop.matrix_world.translation.copy()
    sc.frame_set(289)
    p289 = loop.matrix_world.translation.copy()
    sc.frame_set(1)
    assert (p1 - p289).length < 1e-6
    assert (p1 - p145).length > 1.0, "the drift moves the camera across the loop"


def test_drift_is_slow():
    """At most 0.5 m/s and 2 degrees of pan over the loop: a calm drift."""
    SH, ctx, cams = _build()
    loop = bpy.data.objects["shots.loop"]
    sc = bpy.context.scene
    prev, top, rz = None, 0.0, []
    for f in range(1, anim.LOOP_FRAMES + 2):
        sc.frame_set(f)
        p = loop.matrix_world.translation.copy()
        rz.append(loop.rotation_euler[2])
        if prev is not None:
            top = max(top, (p - prev).length * anim.FPS)
        prev = p
    sc.frame_set(1)
    assert top <= 0.5, top
    assert math.degrees(max(rz) - min(rz)) <= 2.0


def _far_side_samples():
    """Points on the opposite wall's face (y -12.75, the front of its details) and through
    the far sidewalk's props (y -13 to -11.66, up to 1.9 m)."""
    pts = []
    for i in range(105):
        x = -26.0 + i * 0.5
        pts += [(x, -12.75, z) for z in (0.0, 2.0, 4.0, 8.0, 12.0, 16.0)]
        pts += [(x, y, z) for y in (-13.0, -12.3, FAR_SIDEWALK_PROPS_Y) for z in (0.0, 0.9, 1.9)]
    return pts


def test_clip_planes_clear_the_far_side():
    """A camera standing behind the opposite wall sees past it with its clip start: every
    point of the wall's face and of the far sidewalk's props that falls inside its frame is
    nearer than the clip start (so nothing there shows, and nothing is cut in half), at
    every sixth frame of the loop."""
    SH, ctx, cams = _build()
    sc = bpy.context.scene
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    pts = [Vector(p) for p in _far_side_samples()]
    behind = 0
    for o in ctx.objects():
        sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in o["cpb_res"])
        frames = range(1, anim.LOOP_FRAMES + 1, 6) if o["cpb_shot"] == "loop" else (1,)
        for f in frames:
            sc.frame_set(f)
            if o.matrix_world.translation.y >= layout.OPPOSITE_WALL_Y + 0.25:
                continue
            behind += 1
            for p in pts:
                v = world_to_camera_view(sc, o, p)
                if 0.0 <= v.x <= 1.0 and 0.0 <= v.y <= 1.0 and v.z > 0.0:
                    assert v.z < o.data.clip_start, (o.name, f, tuple(p), round(v.z, 2), o.data.clip_start)
    sc.frame_set(1)
    assert behind, "no camera stands behind the opposite wall: this test checks nothing"
