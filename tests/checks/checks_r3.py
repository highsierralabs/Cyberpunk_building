"""R3, neon, holograms and a brooding night: `neon-present`, `holo-animated`,
`atmosphere-present`, `dark-with-accents`."""
import bpy
import numpy as np

from cpb.core import anim, layout, materials
from cpb_checks import check, failed, luminance, module_objects, passed, world_points

NEON_SLOTS_MIN = 5
NEON_SATURATION_MIN = 0.6
"""A neon tube counts when its emission colour's saturation ((max - min) / max of the linear
RGB) is at least this. The product's coloured tubes measure 0.93 to 0.99; its white tubes
(HEIWA-SO, the ramen kana, two billboard tags, the cafe's cup) measure 0.19 and do not count
(planted-fault run 2026-12-13: every tube white passed the old case)."""
HOLO_MIN = 3
FOG_DENSITY_MIN = 0.005
"""A fog volume's density at its densest (the Principled Volume's Density, or the constant
factor of the Multiply that feeds it) must be at least this. The product: haze 0.018, ground
fog 0.065 (planted-fault run 2026-12-13: densities a thousand times smaller passed)."""
UNARY_MATH = {"SQRT", "INVERSE_SQRT", "ABSOLUTE", "EXPONENT", "SIGN", "ROUND", "FLOOR", "CEIL", "TRUNC", "FRACT",
              "SINE", "COSINE", "TANGENT", "ARCSINE", "ARCCOSINE", "ARCTANGENT", "SINH", "COSH", "TANH",
              "RADIANS", "DEGREES"}
TERNARY_MATH = {"MULTIPLY_ADD", "COMPARE", "SMOOTH_MIN", "SMOOTH_MAX", "WRAP"}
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


def _saturation(c):
    mx, mn = max(c[:3]), min(c[:3])
    return (mx - mn) / mx if mx > 1e-9 else 0.0


def _emission_saturation(mat):
    """The highest saturation of the material's emission colours (Emission nodes, and
    Principled BSDFs with an emission strength), unlinked colours only; 0.0 when none."""
    best = 0.0
    if mat is None or mat.node_tree is None:
        return best
    for n in mat.node_tree.nodes:
        if n.type == "EMISSION":
            c = n.inputs["Color"]
        elif n.type == "BSDF_PRINCIPLED" and (n.inputs["Emission Strength"].is_linked
                                               or n.inputs["Emission Strength"].default_value > 0.5):
            c = n.inputs["Emission Color"]
        else:
            continue
        if not c.is_linked:
            best = max(best, _saturation(c.default_value))
    return best


@check("neon-present", req="R3", needs=("signs",))
def neon_present(env):
    """Coloured neon (cpb_neon objects with an emissive material whose emission colour has a
    saturation of at least NEON_SATURATION_MIN) fills at least NEON_SLOTS_MIN of the layout's
    sign slots (their cpb_slot), and at least one neon flickers (its emission is keyed and
    changes over the loop)."""
    neon = [o for o in bpy.data.objects if o.get("cpb_neon") and any(materials.is_emissive(m) for m in _mats(o))]
    coloured = [o for o in neon if any(materials.is_emissive(m) and _emission_saturation(m) >= NEON_SATURATION_MIN
                                       for m in _mats(o))]
    slots = {o.get("cpb_slot") for o in coloured if o.get("cpb_slot") in layout.SIGN_SLOTS}
    flick = [o for o in neon if any(_animated_emission(m) for m in _mats(o))]
    issues = []
    if len(slots) < NEON_SLOTS_MIN:
        issues.append("coloured neon (saturation >= %.1f) in %d slots < %d (%s); %d of %d emissive tubes coloured"
                      % (NEON_SATURATION_MIN, len(slots), NEON_SLOTS_MIN, ", ".join(sorted(slots)) or "none",
                         len(coloured), len(neon)))
    if not flick:
        issues.append("no neon flickers")
    if issues:
        return failed("; ".join(issues))
    return passed("%d neon objects, %d of them coloured (saturation >= %.1f), in %d slots; %d flickering"
                  % (len(neon), len(coloured), NEON_SATURATION_MIN, len(slots), len(flick)))


def _reads(sock):
    """False when sock is an input its node ignores: a muted node, or a Math node input past
    the ones its operation uses (FLOOR reads input 0 only)."""
    n = sock.node
    if n.mute:
        return False
    if n.type == "MATH":
        idx = list(n.inputs).index(sock)
        used = 1 if n.operation in UNARY_MATH else 3 if n.operation in TERNARY_MATH else 2
        return idx < used
    return sock.enabled


def _index_reaches_texture(out_sock, limit=40):
    """True when a chain of links from the frame index's output, through inputs their nodes
    read, ends at an image texture node's Vector input (so the index moves the sprite)."""
    seen, todo = set(), [out_sock]
    while todo and len(seen) < limit:
        s = todo.pop()
        for ln in s.links:
            if ln.is_muted or not _reads(ln.to_socket):
                continue
            n = ln.to_node
            if n.type == "TEX_IMAGE" and ln.to_socket.name == "Vector":
                return True
            if n.name in seen:
                continue
            seen.add(n.name)
            todo.extend(o for o in n.outputs if o.is_linked)
    return False


@check("holo-animated", req="R3", needs=("signs",))
def holo_animated(env):
    """At least HOLO_MIN holograms (cpb_hologram); each has a material whose frame index
    (`cpb_frame`) takes at least two values over the loop, repeats after it, and reaches the
    sprite sheet: a chain of links through inputs their nodes read ends at the image node's
    Vector (planted-fault run 2026-12-13: an index linked into the Floor node's unused input
    froze every hologram and passed)."""
    holos = [o for o in bpy.data.objects if o.get("cpb_hologram")]
    issues = []
    good = 0
    for o in holos:
        socks = [materials.frame_socket(m) for m in _mats(o)]
        socks = [s for s in socks if s is not None]
        if not socks:
            issues.append("%s has no frame index" % o.name)
            continue
        if not _index_reaches_texture(socks[0]):
            issues.append("%s: frame index does not reach the sprite sheet's Vector" % o.name)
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
    return passed("%d holograms, each frame index animated, periodic and linked through to its sprite sheet" % good)


def _has_volume(o):
    for m in _mats(o):
        out = next((n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"), None) if m.node_tree else None
        if out is not None and out.inputs["Volume"].is_linked:
            return True
    return False


def _fog_density(o):
    """The densest density of the object's Principled Volume: its Density value, or, when a
    Multiply feeds it, the product of the Multiply's constant inputs (the linked factor is a
    0..1 mask). None when it cannot be read."""
    best = None
    for m in _mats(o):
        for n in (m.node_tree.nodes if m.node_tree else []):
            if n.type != "PRINCIPLED_VOLUME":
                continue
            d = n.inputs["Density"]
            if not d.is_linked:
                v = float(d.default_value)
            else:
                src = d.links[0].from_node
                if src.type != "MATH" or src.operation != "MULTIPLY":
                    continue
                consts = [float(i.default_value) for i in list(src.inputs)[:2] if not i.is_linked]
                if not consts:
                    continue
                v = 1.0
                for c in consts:
                    v *= c
            best = v if best is None else max(best, v)
    return best


@check("atmosphere-present", req="R3", needs=("atmos",))
def atmosphere_present(env):
    """A fog volume (cpb_fog, a material with a volume), each fog volume at least
    FOG_DENSITY_MIN dense at its densest, rain (cpb_rain) whose evaluated geometry at frame
    289 equals frame 1 and has moved 7 frames on, and (with `street` present) a wet ground
    material (`materials.wet_ground`) on the street."""
    issues, quals = [], []
    fog = [o for o in bpy.data.objects if o.get("cpb_fog") and _has_volume(o)]
    if not fog:
        issues.append("no fog volume (cpb_fog with a volume material)")
    dens = {}
    for o in fog:
        d = dens[o.name] = _fog_density(o)
        if d is None:
            issues.append("%s: density not readable (no Principled Volume with a value or a Multiply by a constant)"
                          % o.name)
        elif d < FOG_DENSITY_MIN:
            issues.append("%s: density %.5f < %.3f" % (o.name, d, FOG_DENSITY_MIN))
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
    return passed("%d fog volumes (densest density %s, floor %.3f), %d rain objects periodic"
                  % (len(fog), ", ".join("%s %.3f" % (k, v) for k, v in sorted(dens.items())), FOG_DENSITY_MIN,
                     len(rain)), quals)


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
