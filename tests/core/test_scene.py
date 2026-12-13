"""core.scene: registry, collections, Ctx, tags, seeds, wipe and setup."""
import json

import bpy
from cpb.core import anim, scene as S


def test_registry_order():
    assert S.MODULES == ("atmos", "street", "building", "cafe", "stairway", "signs", "figures", "shots")
    assert S.collection_name("cafe") == "CPB_cafe" and S.KIT_PREFIXES == ("core",)


def test_ctx_names_links_and_seeds():
    ctx = S.make_ctx("cafe")
    assert ctx.collection.name == "CPB_cafe" and ctx.collection.name in bpy.context.scene.collection.children
    assert ctx.name("counter") == "cafe.counter" and ctx.name("cafe.counter") == "cafe.counter"
    o = bpy.data.objects.new("cafe.x", None)
    bpy.context.scene.collection.objects.link(o)
    ctx.link(o)
    assert list(o.users_collection) == [ctx.collection] and ctx.objects() == [o]
    a = S.make_ctx("cafe").rng.random()
    b = S.make_ctx("cafe").rng.random()
    c = S.make_ctx("street").rng.random()
    assert a == b and a != c
    assert ctx.child_rng("menu").random() == S.seeded("cafe.menu").random()
    assert S.np_seeded("x").random() == S.np_seeded("x").random()
    assert S.module_collection("cafe") == ctx.collection
    assert repr(ctx) == "Ctx(cafe)" and S.Ctx("signs", options={"atmos": True}).options["atmos"]
    assert S.prefix_of("cafe.counter") == "cafe" and S.prefix_of("plain") is None


def test_tags():
    o = bpy.data.objects.new("street.vm", None)
    bpy.context.scene.collection.objects.link(o)
    assert S.tag(o, "cpb_prop", "vending_machine") is o
    S.tag(o, "cpb_neon")
    assert S.tag_value(o, "cpb_prop") == "vending_machine" and S.tag_value(o, "cpb_door") is None
    assert S.tagged("cpb_prop") == [o] and S.tagged("cpb_prop", "bin") == []
    S.tag(o, "cpb_door", 1)
    for bad in (("cpb_nope", 1), ("cpb_door", "1"), ("cpb_door", True), ("cpb_figure", "")):
        try:
            S.tag(o, *bad)
            raise AssertionError("bad tag accepted: %r" % (bad,))
        except (KeyError, TypeError):
            pass
    need = {"cpb_neon", "cpb_hologram", "cpb_figure", "cpb_fog", "cpb_rain", "cpb_step", "cpb_door", "cpb_gallery",
            "cpb_prop", "cpb_shot", "cpb_glass", "cpb_module_light", "cpb_slot", "cpb_part", "cpb_instancer"}
    assert need <= set(S.TAGS)
    for k, (kind, doc) in S.TAGS.items():
        assert kind in (bool, int, str) and "Read by" in doc, k


def test_wipe_and_setup():
    sc = bpy.context.scene
    S.make_ctx("street")
    me = bpy.data.meshes.new("street.m")
    o = bpy.data.objects.new("street.o", me)
    S.module_collection("street").objects.link(o)
    bpy.data.materials.new("street.mat")
    txt = bpy.data.texts.new("keep_me")
    sc["cpb_build"] = json.dumps({"present": ["street"]})
    assert S.modules_present(sc) == ["street"] and S.build_info(sc)["present"] == ["street"]
    S.wipe(sc)
    assert len(bpy.data.objects) == 0 and len(bpy.data.collections) == 0 and len(bpy.data.meshes) == 0
    assert "street.mat" not in bpy.data.materials and "keep_me" in bpy.data.texts
    assert S.build_info(sc) == {} and sc.world is None
    bpy.data.texts.remove(txt)
    S.setup_scene(sc)
    assert sc.frame_start == anim.FRAME_START and sc.frame_end == anim.FRAME_END and sc.render.fps == anim.FPS
    assert sc.world is not None and sc.world.name == "core.world"
    sc["cpb_build"] = "not json"
    assert S.build_info(sc) == {}
