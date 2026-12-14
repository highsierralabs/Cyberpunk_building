"""T05 signs: every slot filled, neon and holograms tagged, animated and periodic, pixel
images Closest and in size, face budgets, names prefixed, and no real brand name."""
import re

import bpy
from mathutils import Vector

from cpb.core import anim, layout, materials, pixel, scene

FACES_PER_OBJECT_MAX = 3000
MODULE_FACES_MAX = 40000
HOLO_MIN = 4
NEON_SLOTS_MIN = 7

DENY = (
    "COCACOLA", "COKE", "PEPSI", "SPRITE", "FANTA", "REDBULL", "MONSTERENERGY", "ASAHI", "KIRIN", "SAPPORO",
    "SUNTORY", "NISSIN", "CUPNOODLE", "SONY", "PANASONIC", "TOSHIBA", "HITACHI", "SAMSUNG", "NINTENDO", "SEGA",
    "TOYOTA", "HONDA", "NISSAN", "YAMAHA", "CASIO", "SEIKO", "CANON", "NIKON", "FUJIFILM", "SHISEIDO", "UNIQLO",
    "STARBUCKS", "MCDONALD", "KFC", "LAWSON", "FAMILYMART", "SEVENELEVEN", "7ELEVEN", "ICHIRAN", "IPPUDO",
    "NIKE", "ADIDAS", "ATARI", "TDK", "PIONEER", "ARASAKA", "MILITECH", "KANG TAO", "TYRELL", "WEYLAND",
    "BLADERUNNER", "NICONICO", "LINE", "GOOGLE", "APPLE", "AMAZON", "NETFLIX", "TESLA",
)
"""Real brands (and well-known fictional trademarks) that no sign may show. Matched on
whole words of the shown strings, and as substrings of their letters run together, except
LINE and APPLE, which are ordinary words and checked as whole words only."""
WORD_ONLY = {"LINE", "APPLE", "SPRITE"}


def _build():
    import cpb.signs as signs
    ctx = scene.make_ctx("signs")
    signs.build(ctx)
    return ctx


def _mats(o):
    return [s.material for s in o.material_slots if s.material]


def _world_verts(o):
    mw = o.matrix_world
    return [mw @ v.co for v in o.data.vertices]


def test_every_slot_filled_in_front_of_its_wall():
    ctx = _build()
    bpy.context.view_layer.update()
    for name, slot in layout.slots_for("signs").items():
        tagged = [o for o in ctx.objects()
                  if o.get("cpb_slot") == name and (o.get("cpb_neon") or o.get("cpb_hologram"))]
        assert tagged, "slot %s is empty" % name
        box = slot.bounds(depth=1.0)
        n = Vector(slot.normal)
        c = Vector(slot.center)
        for o in tagged:
            for p in _world_verts(o):
                assert box.contains(tuple(p), margin=0.35), "%s reaches %s, outside slot %s" % (o.name, tuple(p), name)
                if slot.mount != "pole":
                    assert (p - c).dot(n) >= -0.06, "%s is behind the wall of slot %s" % (o.name, name)
    assert "cafe_name" not in {o.get("cpb_slot") for o in ctx.objects()}


def test_neon_in_slots_and_flicker_periodic():
    ctx = _build()
    neon = [o for o in ctx.objects() if o.get("cpb_neon") and any(materials.is_emissive(m) for m in _mats(o))]
    slots = {o["cpb_slot"] for o in neon}
    assert len(slots) >= NEON_SLOTS_MIN, sorted(slots)
    flick = {}
    # every tagged tube, lit or not at frame 1 (`is_emissive` reads the current strength, so
    # a glyph that is dead at frame 1 is not counted above)
    for o in [o for o in ctx.objects() if o.get("cpb_neon")]:
        for m in _mats(o):
            s = materials.emission_socket(m)
            if anim.curve_for(s, "default_value") is not None:
                flick[m.name] = s
    assert len(flick) >= 6, sorted(flick)
    patterns = set()
    for name, s in flick.items():
        assert anim.is_periodic(s, "default_value"), name
        vals = tuple(round(anim.evaluate(s, "default_value", f), 3) for f in range(1, anim.LOOP_FRAMES + 1))
        assert len(set(vals)) >= 2, "%s does not change" % name
        patterns.add(vals)
    assert len(patterns) == len(flick), "two neon flicker alike"
    # one glyph mostly dead, one that stutters
    off = [n for n, s in flick.items()
           if sum(anim.evaluate(s, "default_value", f) < 1.0 for f in range(1, 289)) > 200]
    assert off, "no dead glyph"


def test_holograms_animated_periodic_and_distinct():
    ctx = _build()
    holos = [o for o in ctx.objects() if o.get("cpb_hologram")]
    assert len(holos) >= HOLO_MIN, len(holos)
    sheets = set()
    for o in holos:
        m = _mats(o)[0]
        s = materials.frame_socket(m)
        assert s is not None, o.name
        fc = anim.curve_for(s, "default_value")
        assert fc is not None, o.name
        vals = [fc.evaluate(f) for f in range(1, anim.LOOP_FRAMES + 1)]
        assert len(set(vals)) >= 2, "%s frame index constant" % o.name
        for f in (1, 37, 100, 145, 211, 288):
            assert abs(fc.evaluate(f) - fc.evaluate(f + anim.LOOP_FRAMES)) < 1e-6, "%s not periodic" % o.name
        assert anim.is_periodic(materials.emission_socket(m), "default_value"), "%s shimmer not periodic" % o.name
        sheets.add(materials.texture_size(m) and m.node_tree.nodes[materials.NODE_TEX].image.name)
        assert o.visible_shadow is False
    assert len(sheets) >= HOLO_MIN, sheets


def test_images_closest_and_within_size():
    ctx = _build()
    seen = 0
    for o in ctx.objects():
        for m in _mats(o) if o.type == "MESH" else []:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE":
                    seen += 1
                    assert n.interpolation == "Closest", "%s %s" % (m.name, n.name)
                    w, h = n.image.size
                    lim = pixel.SHEET_MAX if n.image.get("cpb_sprite_sheet") else (pixel.MAX_SIZE, pixel.MAX_SIZE)
                    assert w <= lim[0] and h <= lim[1], "%s is %dx%d" % (n.image.name, w, h)
    assert seen >= 6


def test_face_budgets_and_flat():
    ctx = _build()
    total = 0
    for o in ctx.objects():
        if o.type != "MESH":
            continue
        n = len(o.data.polygons)
        assert n <= FACES_PER_OBJECT_MAX, "%s has %d faces" % (o.name, n)
        assert not any(p.use_smooth for p in o.data.polygons), "%s smooth" % o.name
        assert not any(m.type in {"SUBSURF", "MULTIRES"} for m in o.modifiers), o.name
        total += n
    assert total <= MODULE_FACES_MAX, total


def test_names_prefixed_and_in_collection():
    ctx = _build()
    col = scene.module_collection("signs")
    for o in ctx.objects():
        assert o.name.startswith("signs."), o.name
        assert list(o.users_collection) == [col], o.name
    for pool in (bpy.data.materials, bpy.data.images, bpy.data.lights, bpy.data.meshes):
        for d in pool:
            if getattr(d, "type", None) in {"RENDER_RESULT", "COMPOSITING"}:
                continue
            assert scene.prefix_of(d.name) in ("signs", "core"), d.name


def _letters(s):
    return re.sub(r"[^A-Z0-9 ]", "", s.upper())


def test_no_real_brand_names():
    ctx = _build()
    from cpb.signs import names
    words = names.latin_words()
    words += [o.name for o in ctx.objects()] + [m.name for m in bpy.data.materials] + [i.name for i in bpy.data.images]
    assert len(names.SHOWN) >= 10, names.SHOWN
    for w in words:
        up = _letters(w)
        run = up.replace(" ", "")
        tokens = set(up.split())
        for bad in DENY:
            b = bad.replace(" ", "")
            if bad in WORD_ONLY:
                assert bad not in tokens, "%r shows %s" % (w, bad)
            else:
                assert b not in run, "%r shows %s" % (w, bad)


def test_sheets_fit_the_loop():
    from cpb.signs import sprites
    for kind, make in sprites.SHEETS.items():
        sh = make()
        n = len(sh.sequence) * sh.hold
        assert n and anim.LOOP_FRAMES % n == 0, "%s: %d" % (kind, n)
        assert sh.sheet.canvas.w <= pixel.SHEET_MAX[0] and sh.sheet.canvas.h <= pixel.SHEET_MAX[1], kind
        assert set(sh.sequence) == set(range(sh.frames)), "%s: a frame never shows, or one is missing" % kind
        assert all(g in sh.sequence for g in sh.glitch), kind
        # every frame is drawn, and consecutive frames differ
        a = sh.sheet.canvas.a
        frames = [a[:, i * sh.sheet.fw:(i + 1) * sh.sheet.fw] for i in range(sh.frames)]
        assert all(f[..., 3].max() > 0 for f in frames), "%s: an empty frame" % kind
        assert all((frames[i] != frames[i + 1]).any() for i in range(sh.frames - 1)), "%s: two frames alike" % kind
