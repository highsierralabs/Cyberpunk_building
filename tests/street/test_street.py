"""The street (T04): names and tags, the prop kinds, vents at the layout, keep-clear zones
and sign slots left clear, periodic animation, pixel images, flat low-poly budgets."""
import bpy
from mathutils import Vector

from cpb import street
from cpb.core import anim, layout, pixel
from cpb.core.scene import make_ctx

PROP_KINDS = ("vending_machine", "bicycle", "scooter", "bin", "trash_bag", "steam_vent", "hydrant", "bollard",
              "crate", "cone", "cart", "newspaper_box", "kiosk", "street_lamp", "pole", "sneakers")
PROP_MIN = {"vending_machine": 2, "bicycle": 3, "bin": 3, "steam_vent": 3, "trash_bag": 2, "bollard": 4}
FLAT_KINDS = ("steam_vent", "manhole", "drain", "litter")
FACES_OBJECT_MAX = 3000
FACES_STREET_MAX = 40000
WALL_PARTS = ("neighbour_left", "neighbour_right", "opposite_wall")


def _build():
    ctx = make_ctx("street")
    street.build(ctx)
    bpy.context.view_layer.update()
    return ctx


def _objs(ctx):
    return list(ctx.collection.all_objects)


def _face_boxes(o):
    """(lo, hi, material) of each face of a mesh object, in world space."""
    mw = o.matrix_world
    me = o.data
    out = []
    for p in me.polygons:
        pts = [mw @ me.vertices[i].co for i in p.vertices]
        lo = tuple(min(v[k] for v in pts) for k in range(3))
        hi = tuple(max(v[k] for v in pts) for k in range(3))
        mat = me.materials[p.material_index] if len(me.materials) else None
        nrm = (mw.to_3x3() @ p.normal).normalized()
        out.append((lo, hi, mat, nrm))
    return out


def _overlaps(lo, hi, b, margin=0.0):
    return (min(hi[0], b.x1) - max(lo[0], b.x0) > margin and min(hi[1], b.y1) - max(lo[1], b.y0) > margin
            and min(hi[2], b.z1) - max(lo[2], b.z0) > margin)


def test_named_and_tagged_in_its_collection():
    ctx = _build()
    objs = _objs(ctx)
    assert len(objs) > 60
    for o in objs:
        assert o.name.startswith("street."), o.name
        assert [c.name for c in o.users_collection] == ["CPB_street"], o.name
    for pool in (bpy.data.materials, bpy.data.images):
        for d in pool:
            if getattr(d, "type", "") in {"RENDER_RESULT", "COMPOSITING"}:
                continue
            assert d.name.split(".", 1)[0] in ("street", "core"), d.name
    parts = {}
    for o in objs:
        if "cpb_part" in o.keys():
            parts[o["cpb_part"]] = parts.get(o["cpb_part"], 0) + 1
    for p in WALL_PARTS + ("sidewalk", "road"):
        assert parts.get(p), "no %s" % p
    assert parts.get("cable", 0) >= 10, parts
    wet = [o for o in objs if any(m and m.get("cpb_wet") for m in getattr(o.data, "materials", []))]
    assert {o.get("cpb_part") for o in wet} >= {"sidewalk", "road"}


def test_every_prop_kind_present():
    ctx = _build()
    kinds = {}
    for o in _objs(ctx):
        if "cpb_prop" in o.keys():
            kinds[o["cpb_prop"]] = kinds.get(o["cpb_prop"], 0) + 1
    missing = [k for k in PROP_KINDS if not kinds.get(k)]
    assert not missing, "missing prop kinds %s" % missing
    for k, n in PROP_MIN.items():
        assert kinds[k] >= n, "%d %s < %d" % (kinds[k], k, n)
    lights = [o for o in _objs(ctx) if o.type == "LIGHT" and o.get("cpb_module_light") == "lamp"]
    assert len(lights) >= 2


def test_vents_at_the_layout_positions():
    ctx = _build()
    for i, p in enumerate(layout.STEAM_VENTS):
        o = bpy.data.objects.get("street.vent_%d" % i)
        assert o is not None, "no street.vent_%d" % i
        assert o.get("cpb_prop") == "steam_vent"
        assert (o.matrix_world.translation - Vector(p)).length < 1e-4, (i, tuple(o.location), p)


def test_props_keep_out_of_the_siblings_spots():
    """No prop footprint in the stair's footprint, the cafe front and awning drip line, the
    figure anchors' spots, the street holo's foot, or the low cameras' lane; litter quads
    one by one."""
    from cpb.street import kit
    ctx = _build()
    boxes = kit.keep_clear_boxes()
    bad = []
    for o in _objs(ctx):
        kind = o.get("cpb_prop")
        if not kind or o.type != "MESH":
            continue
        if kind == "litter":
            for lo, hi, _, _ in _face_boxes(o):
                hit = [n for n, b in boxes if _overlaps(lo, hi, b)]
                if hit:
                    bad.append("litter quad at %.1f,%.1f in %s" % (lo[0], lo[1], hit))
            continue
        if kind in FLAT_KINDS:
            continue
        lo = tuple(min(f[0][k] for f in _face_boxes(o)) for k in range(3))
        hi = tuple(max(f[1][k] for f in _face_boxes(o)) for k in range(3))
        hit = [n for n, b in boxes if _overlaps(lo, hi, b)]
        if hit:
            bad.append("%s in %s" % (o.name, hit))
    assert not bad, "; ".join(bad[:8])


def test_sign_slots_left_clear():
    """No face of anything but the walls in a sign slot's box; the walls' faces in a slot's
    rectangle wear a plain picture (no window, pipe or poster there)."""
    from cpb.street import kit
    ctx = _build()
    slots = kit.slot_boxes()
    bad = []
    for o in _objs(ctx):
        if o.type != "MESH":
            continue
        wall = o.get("cpb_part") in WALL_PARTS
        for lo, hi, mat, nrm in _face_boxes(o):
            for name, b in slots:
                if not _overlaps(lo, hi, b, margin=0.01):
                    continue
                s = layout.SIGN_SLOTS[name]
                facing_slot = nrm.dot(Vector(s.normal)) > 0.9
                if wall and facing_slot and mat is not None and mat.get("cpb_street_plain"):
                    continue
                if wall and not facing_slot:
                    continue
                bad.append("%s (%s) in slot %s" % (o.name, mat.name if mat else "-", name))
    assert not bad, "; ".join(sorted(set(bad))[:8])


def test_animation_is_periodic():
    """The sputtering lamp (light and glow) and the flickering vending machine repeat over
    the loop."""
    _build()
    curves = 0
    owners = [l for l in bpy.data.lights if l.name.startswith("street.")]
    owners += [m.node_tree for m in bpy.data.materials if m.name.startswith("street.") and m.node_tree]
    for idb in owners:
        for fc in anim.fcurves(idb):
            curves += 1
            assert any(m.type == "CYCLES" for m in fc.modifiers), (idb.name, fc.data_path)
            for f in (1, 40, 101, 145, 230, 288):
                assert abs(fc.evaluate(f) - fc.evaluate(f + anim.LOOP_FRAMES)) < 1e-6, (idb.name, fc.data_path, f)
            vals = {round(fc.evaluate(f), 4) for f in range(1, anim.LOOP_FRAMES + 1)}
            assert len(vals) > 1, "%s %s never changes" % (idb.name, fc.data_path)
    assert curves >= 3, curves
    for idb in owners:
        assert not anim.drivers(idb), idb.name


def test_images_pixel_sampled_and_small():
    _build()
    n = 0
    for m in bpy.data.materials:
        if not m.name.startswith("street.") or not m.node_tree:
            continue
        for node in m.node_tree.nodes:
            if node.type == "TEX_IMAGE":
                n += 1
                assert node.interpolation == pixel.INTERPOLATION, (m.name, node.name)
                assert node.image is not None and node.image.name.startswith("street.")
    assert n >= 30, n
    for im in bpy.data.images:
        if im.name.startswith("street."):
            lim = pixel.SHEET_MAX if im.get("cpb_sprite_sheet") else (pixel.MAX_SIZE, pixel.MAX_SIZE)
            assert im.size[0] <= lim[0] and im.size[1] <= lim[1], (im.name, tuple(im.size))


def test_flat_and_within_face_budgets():
    ctx = _build()
    total = 0
    for o in _objs(ctx):
        if o.type != "MESH":
            continue
        assert not o.modifiers, o.name
        assert not any(p.use_smooth for p in o.data.polygons), o.name
        n = len(o.data.polygons)
        assert n <= FACES_OBJECT_MAX, (o.name, n)
        total += n
    assert total <= FACES_STREET_MAX, total
