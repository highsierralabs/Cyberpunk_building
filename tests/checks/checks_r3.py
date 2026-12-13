"""R3, neon, holograms and a brooding night: `neon-present`, `holo-animated`,
`atmosphere-present`, `dark-with-accents`."""
import bpy
import numpy as np

from cpb.core import anim, layout, materials
from cpb_checks import check, failed, luminance, module_objects, passed, world_points

NEON_SLOTS_MIN = 5
HOLO_MIN = 3
RAIN_SEAM_MAX = 1e-4
RAIN_MOVES_MIN = 1e-3
RAIN_PROBE_FRAMES = 7
"""Rain is compared 7 frames on, not at mid-loop: rain falling an even number of column
heights a loop is back where it started at frame 145, and is still moving."""
MEDIAN_LUM_MAX = 0.12
ACCENT_SHARE_MIN = 0.01
ACCENT_VALUE = 0.5
ACCENT_SATURATION = 0.5


def _mats(o):
    return [s.material for s in getattr(o, "material_slots", []) if s.material]


def _animated_emission(mat):
    s = materials.emission_socket(mat)
    if s is None:
        return False
    fc = anim.curve_for(s, "default_value")
    if fc is None:
        return False
    return len({round(fc.evaluate(f), 4) for f in range(anim.FRAME_START, anim.FRAME_END + 1)}) > 1


@check("neon-present", req="R3", needs=("signs",))
def neon_present(env):
    """Neon (cpb_neon objects with an emissive material) fills at least NEON_SLOTS_MIN of the
    layout's sign slots (their cpb_slot), and at least one neon flickers (its emission is
    keyed and changes over the loop)."""
    neon = [o for o in bpy.data.objects if o.get("cpb_neon") and any(materials.is_emissive(m) for m in _mats(o))]
    slots = {o.get("cpb_slot") for o in neon if o.get("cpb_slot") in layout.SIGN_SLOTS}
    flick = [o for o in neon if any(_animated_emission(m) for m in _mats(o))]
    issues = []
    if len(slots) < NEON_SLOTS_MIN:
        issues.append("neon in %d slots < %d (%s)" % (len(slots), NEON_SLOTS_MIN, ", ".join(sorted(slots)) or "none"))
    if not flick:
        issues.append("no neon flickers")
    if issues:
        return failed("; ".join(issues))
    return passed("%d neon objects in %d slots, %d flickering" % (len(neon), len(slots), len(flick)))


@check("holo-animated", req="R3", needs=("signs",))
def holo_animated(env):
    """At least HOLO_MIN holograms (cpb_hologram); each has a material whose frame index
    (`cpb_frame`) takes at least two values over the loop and repeats after it."""
    holos = [o for o in bpy.data.objects if o.get("cpb_hologram")]
    issues = []
    good = 0
    for o in holos:
        socks = [materials.frame_socket(m) for m in _mats(o)]
        socks = [s for s in socks if s is not None]
        if not socks:
            issues.append("%s has no frame index" % o.name)
            continue
        fc = anim.curve_for(socks[0], "default_value")
        if fc is None:
            issues.append("%s: frame index not animated" % o.name)
            continue
        vals = {fc.evaluate(f) for f in range(anim.FRAME_START, anim.FRAME_END + 1)}
        if len(vals) < 2:
            issues.append("%s: frame index constant" % o.name)
            continue
        if not all(abs(fc.evaluate(f) - fc.evaluate(f + anim.LOOP_FRAMES)) < 1e-6 for f in (1, 50, 144, 200, 288)):
            issues.append("%s: frame index does not repeat after the loop" % o.name)
            continue
        good += 1
    if good < HOLO_MIN:
        issues.insert(0, "%d animated holograms < %d" % (good, HOLO_MIN))
    if issues:
        return failed("; ".join(issues[:5]))
    return passed("%d holograms, each animated and periodic" % good)


def _has_volume(o):
    for m in _mats(o):
        out = next((n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"), None) if m.node_tree else None
        if out is not None and out.inputs["Volume"].is_linked:
            return True
    return False


@check("atmosphere-present", req="R3", needs=("atmos",))
def atmosphere_present(env):
    """A fog volume (cpb_fog, a material with a volume), rain (cpb_rain) whose evaluated
    geometry at frame 289 equals frame 1 and has moved 7 frames on, and (with `street`
    present) a wet ground material (`materials.wet_ground`) on the street."""
    issues, quals = [], []
    fog = [o for o in bpy.data.objects if o.get("cpb_fog") and _has_volume(o)]
    if not fog:
        issues.append("no fog volume (cpb_fog with a volume material)")
    rain = [o for o in bpy.data.objects if o.get("cpb_rain")]
    if not rain:
        issues.append("no rain (cpb_rain)")
    for r in rain:
        p1 = world_points(r, anim.FRAME_START)
        pm = world_points(r, anim.FRAME_START + RAIN_PROBE_FRAMES)
        pe = world_points(r, anim.FRAME_START + anim.LOOP_FRAMES)
        if len(p1) < 50 or p1.shape != pe.shape or p1.shape != pm.shape:
            issues.append("%s: %d points, or a count that changes over the loop" % (r.name, len(p1)))
            continue
        seam = float(np.abs(p1 - pe).max())
        moved = float(np.abs(p1 - pm).mean())
        if seam > RAIN_SEAM_MAX:
            issues.append("%s: frame 289 differs from frame 1 by %.4f m" % (r.name, seam))
        if moved < RAIN_MOVES_MIN:
            issues.append("%s: does not move (%.5f m 7 frames on)" % (r.name, moved))
    bpy.context.scene.frame_set(anim.FRAME_START)
    if "street" in env.present:
        wet = [o for o in module_objects("street") if any(m.get("cpb_wet") for m in _mats(o))]
        if not wet:
            issues.append("no wet ground material on the street")
    else:
        quals.append("wet ground not checked: street not present")
    if issues:
        return failed("; ".join(issues))
    return passed("%d fog volumes, %d rain objects periodic" % (len(fog), len(rain)), quals)


@check("dark-with-accents", req="R3", needs=("atmos", "signs"), kind="picture", scope="scene")
def dark_with_accents(env):
    """The hero picture (cpb_shot=hero, else the layout's hero view) at check size: median
    luminance at most MEDIAN_LUM_MAX and at least ACCENT_SHARE_MIN of its pixels bright and
    saturated (max channel >= ACCENT_VALUE, saturation >= ACCENT_SATURATION), display values."""
    cam, q = env.shot_camera("hero", "hero")
    a = env.render("shot_hero" if q is None else "shot_hero_view", cam)[..., :3]
    lum = luminance(a)
    med = float(np.median(lum))
    mx, mn = a.max(axis=2), a.min(axis=2)
    sat = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0.0)
    share = float(((mx >= ACCENT_VALUE) & (sat >= ACCENT_SATURATION)).mean())
    issues = []
    if med > MEDIAN_LUM_MAX:
        issues.append("median luminance %.3f > %.2f" % (med, MEDIAN_LUM_MAX))
    if share < ACCENT_SHARE_MIN:
        issues.append("bright saturated share %.4f < %.2f" % (share, ACCENT_SHARE_MIN))
    if issues:
        return failed("; ".join(issues))
    return passed("median luminance %.3f, accents %.1f%%" % (med, share * 100), [q] if q else [])
