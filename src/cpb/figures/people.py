"""The six people at their anchors: who they are, what they wear and hold, how they sit or
stand, and their small looping motions.

Furniture under them is T02's and T03's, built to the same anchors; the props a person
rests on it (the laptop, cups) assume the heights below. Every motion is a periodic
keyframe curve from `core.anim` on a part's rotation: no walking, no armature.
"""
import math

from mathutils import Euler, Matrix, Vector

from cpb.core import anim, palette
from . import kit
from . import textures as tx
from .kit import ANKLE_H, Build, Figure, Look, MeshData, rad

BAR_TOP_Z = 1.06
"""Assumed top of the café's window bar (T02) above the floor: the laptop and cups stand on it."""
TABLE_TOP_Z = 0.74
"""Assumed top of the café's table (T02)."""
FOOTREST_Z = 0.29
"""Assumed top of a bar stool's foot ring (T02: radius 0.15 round the stool's post at z 0.28):
the window customers' shoes rest on it."""


# ----------------------------------------------------------------------------- helpers


def look(fig, seed, skin, hair, top, top_kind, bottom, bottom_kind, shoe, sole="#3a3a40", sleeve=None,
         cuff=None, shin=None, accent=None, glasses=None, beard=None, eyes="#140f14", top_rough=None):
    """The materials of one person, named `figures.<anchor>.<part>`."""
    c = fig.ctx
    k = fig.key
    m = {}
    m["skin"] = kit.surface(c, k + ".skin", tx.skin(skin, seed), roughness=0.6)
    m["face"] = kit.surface(c, k + ".face", tx.face(skin, hair, seed, eyes=eyes, glasses=glasses, beard=beard),
                            roughness=0.6)
    m["hair"] = kit.surface(c, k + ".hair", tx.hair(hair, seed + 3), roughness=0.55)
    m["top"] = kit.surface(c, k + ".top", tx.fabric(top, top_kind, seed + 5, accent=accent),
                           roughness=top_rough if top_rough is not None else (0.35 if top_kind == "raincoat" else 0.85))
    m["bottom"] = kit.surface(c, k + ".bottom", tx.fabric(bottom, bottom_kind, seed + 7), roughness=0.85)
    m["shoe"] = kit.surface(c, k + ".shoe", tx.plain_tile(shoe, seed + 9, 0.08), roughness=0.5)
    m["sole"] = kit.surface(c, k + ".sole", tx.plain_tile(sole, seed + 11, 0.04), roughness=0.7)
    lk = Look(skin=m["skin"], face=m["face"], hair=m["hair"], top=m["top"],
              sleeve=sleeve or m["top"], cuff=cuff or sleeve or m["top"], bottom=m["bottom"],
              shin=shin or m["bottom"], shoe=m["shoe"], sole=m["sole"])
    lk.mats = m
    return lk


def attach(fig, key, md, mats, parent, M, uv="box", density=kit.DENSITY):
    """A part placed by its root-frame matrix M, parented to parent (a key or None)."""
    P = fig.world(parent) if parent is not None else Matrix.Identity(4)
    loc, q, _ = (P.inverted() @ M).decompose()
    return fig.part(key, md, mats, parent, tuple(loc), tuple(q.to_euler("XYZ")), uv=uv, density=density)


def hand_point(fig, side, along=0.05, across=0.0):
    """A point in the root frame: down the hand by `along`, then `across` toward the
    body's midline (root X)."""
    s = 1.0 if side == "l" else -1.0
    return fig.world("hand_" + side) @ Vector((0.0, 0.0, -along)) + Vector((-s * across, 0.0, 0.0))


def solve_arm(fig, b, side, target, pole):
    s = 1.0 if side == "l" else -1.0
    sh = Vector((s * (b.sh_w - 0.035), 0.0, b.torso_h * 0.86))
    T = fig.to_part("torso", target)
    R, bend, _ = kit.two_bone(sh, T, b.upper, b.fore, Vector(pole), -1)
    return R, bend


def set_arm(fig, side, R, bend, compat=None):
    eu = R.to_euler("XYZ", compat) if compat is not None else R.to_euler("XYZ")
    fig.set_rot("upper_arm_" + side, tuple(eu))
    fig.set_rot("forearm_" + side, (-bend, 0.0, 0.0))
    return eu


def hand_rot_for(fig, side, D, compat=None):
    """The hand's local rotation that gives it root-frame rotation D (3x3)."""
    F = fig.world("forearm_" + side).to_3x3()
    M = F.inverted() @ D
    return M.to_euler("XYZ", compat) if compat is not None else M.to_euler("XYZ")


def keys(obj, index, pairs):
    """Smooth periodic keys (offset, radians) on obj.rotation_euler[index]."""
    return anim.smooth(obj, "rotation_euler", pairs, index=index)


def sway(obj, index, amp_deg, cycles, phase=0.0, prop="rotation_euler"):
    """A sine wobble of amp_deg about the current value, `cycles` times a loop."""
    base = getattr(obj, prop)[index]
    return anim.wave(obj, prop, base, math.radians(amp_deg), cycles=cycles, index=index, phase_offset=phase)


def breathe(fig, amp=0.7, cycles=3, phase=0.0):
    """Breathing: the chest rocks a little, the shoulders with it."""
    sway(fig.objs["torso"], 0, amp, cycles, phase)


def head_look(fig, pairs_x, pairs_z):
    """Key the head's nod (x) and turn (z): lists of (offset, degrees) added to the pose."""
    h = fig.objs["head"]
    bx, bz = h.rotation_euler[0], h.rotation_euler[2]
    if pairs_x:
        keys(h, 0, [(o, bx + math.radians(d)) for o, d in pairs_x])
    if pairs_z:
        keys(h, 2, [(o, bz + math.radians(d)) for o, d in pairs_z])


def shell(rings, sides=8, phase=0.5, keep=None, bottom=False, top=False):
    return MeshData().add(kit.lathe(rings, sides, phase, bottom=bottom, top=top, keep=keep))


def face_fit_uv(obj, mat_index, axes=(0, 2), flip_u=False):
    """Fit UVs 0..1 over the faces of one material, along two local axes."""
    me = obj.data
    layer = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    polys = [p for p in me.polygons if p.material_index == mat_index]
    vs = {me.loops[li].vertex_index for p in polys for li in p.loop_indices}
    a0 = [me.vertices[i].co[axes[0]] for i in vs]
    a1 = [me.vertices[i].co[axes[1]] for i in vs]
    lo0, hi0, lo1, hi1 = min(a0), max(a0), min(a1), max(a1)
    for p in polys:
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            u = (co[axes[0]] - lo0) / max(hi0 - lo0, 1e-9)
            v = (co[axes[1]] - lo1) / max(hi1 - lo1, 1e-9)
            layer.data[li].uv = ((1.0 - u) if flip_u else u, v)


def cup_md(r=0.036, h=0.095, mug=True):
    """A cup: body (mat 0), the coffee (mat 1), a handle (mat 0) for a mug."""
    md = MeshData()
    md.add(kit.lathe([(0.0, r * 0.82, r * 0.82), (h, r, r)], 8, 0.0, bottom=True, top=False))
    md.add(kit.lathe([(h - 0.012, r * 0.95, r * 0.95), (h - 0.011, r * 0.95, r * 0.95)], 8, 0.0, bottom=False,
                     top=True), 1)
    if mug:
        md.add(kit.box_vf(r - 0.004, r + 0.03, -0.007, 0.007, h * 0.74, h * 0.86))
        md.add(kit.box_vf(r + 0.018, r + 0.03, -0.007, 0.007, h * 0.2, h * 0.86))
        md.add(kit.box_vf(r - 0.004, r + 0.03, -0.007, 0.007, h * 0.2, h * 0.32))
    return md


def cup_mats(fig, kind="mug"):
    c = fig.ctx
    body = kit.surface(c, "cup_" + kind, tx.cup_tile("cloth_white", "#7a4a2a" if kind == "paper" else "#2f5a5a"),
                       roughness=0.35)
    coffee = kit.surface(c, "coffee", tx.plain_tile("#2a160c", 5, 0.05, 8), roughness=0.15)
    return [body, coffee]


# ----------------------------------------------------------------------------- the barista


def barista(ctx):
    fig = Figure(ctx, "barista")
    b = Build(s=0.96, w=0.95, shoulders=0.96, hips=1.06)
    lk = look(fig, 101, "skin_3", "#2c1a12", "cloth_black", "tee", "#23252d", "denim", "#2a1d18",
              sole="#1a1412")
    pose = {
        "spine": (5, 0, 0), "neck": (4, 0, 0), "head": (12, 0, 4), "hair": "bun", "sleeves": "short",
        "arm_r": ("ik", (-0.21, -0.13, 1.17), (-0.8, 0.5, -1.0)),
        "arm_l": ("ik", (0.2, -0.13, 1.1), (0.8, 0.5, -1.0)),
        "hand_l": (0, 0, -70), "toe_out": 10,
        "leg_l": ("ik", (0.11, 0.0, ANKLE_H), (0.12, -1.0, 0.0)),
        "leg_r": ("ik", (-0.1, -0.04, ANKLE_H), (-0.12, -1.0, 0.0)),
    }
    kit.body(fig, b, lk, pose)
    c = ctx
    # rolled sleeves: a cuff ring round each upper arm
    cuff = kit.surface(c, "barista.cuff", tx.fabric("cloth_black", "tee", 77), roughness=0.85)
    for side in ("l", "r"):
        fig.part("cuff_" + side, shell([(-b.upper * 0.55, 0.05, 0.053), (-b.upper * 0.42, 0.052, 0.055)], 6, 0.0,
                                       bottom=False, top=False), [cuff], "upper_arm_" + side)
    # the apron: a bib on the chest, a skirt to the knee, strings and a neck strap
    bib = kit.surface(c, "barista.apron_bib", tx.apron_bib(), roughness=0.9)
    skirt = kit.surface(c, "barista.apron_skirt", tx.apron_skirt(), roughness=0.9)
    strap = kit.surface(c, "barista.strap", tx.plain_tile("#3a2a20", 3, 0.05, 8), roughness=0.8)
    h = b.torso_h
    front = lambda cen, n: n.y < -0.6  # noqa: E731
    bo = fig.part("apron_bib", shell([(0.0, b.waist_w * 1.07, b.chest_d * 0.97), (h * 0.28, b.waist_w * 1.1, b.chest_d * 1.04, 0, -0.008),
                                      (h * 0.64, b.sh_w * 0.98, b.chest_d * 1.08, 0, -0.012)], 8, 0.5, keep=front),
                  [bib], "torso", uv="fit")
    so = fig.part("apron_skirt", shell([(-0.5, 0.21, 0.15, 0, -0.025), (-0.22, 0.2, 0.14, 0, -0.015),
                                        (0.02, b.hip_w * 1.08, b.hip_d * 1.08, 0, 0.004),
                                        (0.15, b.waist_w * 1.08, b.chest_d * 0.98)], 8, 0.5,
                                       keep=lambda cen, n: n.y < -0.35), [skirt], "hips", uv="fit")
    del bo, so
    fig.part("apron_strings", shell([(0.1, b.waist_w * 1.1, b.chest_d * 0.99), (0.125, b.waist_w * 1.1, b.chest_d * 0.99)],
                                    8, 0.5), [strap], "hips")
    for sx in (1, -1):
        p0 = Vector((sx * 0.07, -b.chest_d * 1.05, h * 0.64))
        p1 = Vector((sx * 0.06, -0.02, h + 0.03))
        p2 = Vector((0.0, 0.05, h + 0.05))
        fig.part("apron_strap_%d" % (sx > 0), MeshData().add(kit.tube_vf([p0, p1, p2], 0.008, 4)), [strap], "torso")
    # her right hand on the espresso machine's group handle (T02's machine stands on the
    # counter in front of her); a steel milk jug in her left
    steel = kit.surface(c, "steel_light", tx.plain_tile("#9aa3ad", 13, 0.1), roughness=0.3, metallic=0.4)
    jug = MeshData()
    jug.add(kit.lathe([(0.0, 0.04, 0.04), (0.07, 0.045, 0.045), (0.11, 0.036, 0.036)], 8, 0.0, top=False))
    jug.add(kit.box_vf(-0.012, 0.012, -0.05, -0.03, 0.09, 0.115, top=(0.6, 1.0), shift=(0.0, -0.012)))
    jug.add(kit.box_vf(0.04, 0.05, -0.007, 0.007, 0.02, 0.09))
    cp = hand_point(fig, "l", 0.05, 0.055)
    attach(fig, "milk_jug", jug, [steel], "hand_l",
           Matrix.Translation(cp - Vector((0.0, 0.0, 0.06))) @ Matrix.Rotation(math.radians(90), 4, "Z"))
    # a tea towel over the left shoulder
    towel = kit.surface(c, "barista.towel", tx.cup_tile("#b8b0a0", "#2f5a5a"), roughness=0.9)
    tx0, d = b.sh_w * 0.62, b.chest_d
    tw = MeshData()
    tw.add(kit.box_vf(tx0 - 0.04, tx0 + 0.04, -d * 1.16, -d * 1.12, h * 0.6, h * 0.99, top=(1.0, 1.0), shift=(0.0, 0.0)))
    tw.add(kit.box_vf(tx0 - 0.04, tx0 + 0.04, -d * 1.16, d * 0.95, h * 0.975, h * 1.0))
    tw.add(kit.box_vf(tx0 - 0.04, tx0 + 0.04, d * 0.92, d * 0.97, h * 0.52, h * 0.99))
    fig.part("towel", tw, [towel], "torso")
    # motion: breathing; a look up from the machine toward the window and back
    breathe(fig, 0.6, 3)
    head_look(fig, [(0, 0), (120, 0), (140, -10), (200, -10), (222, 0)], [(0, 0), (120, 0), (140, -14), (200, -14),
                                                                          (222, 0)])
    sway(fig.objs["hand_r"], 0, 3.0, 6)
    return fig


# ----------------------------------------------------------------------------- window bar


def _seated_legs(b, ankle_l, ankle_r):
    return {"leg_l": ("ik", ankle_l, (0.15, -1.0, 0.5)), "leg_r": ("ik", ankle_r, (-0.15, -1.0, 0.5))}


def customer_laptop(ctx):
    fig = Figure(ctx, "customer_window_1")
    a = fig.anchor
    b = Build(s=1.0, w=1.05, shoulders=1.05)
    lk = look(fig, 202, "skin_4", "#2a1e1a", "cloth_red", "flannel", "cloth_denim", "denim", "#d8d8dc",
              sole="#9a9aa0", accent="cloth_black", glasses="#0e0e12")
    hz = a.seat_height + 0.09
    pose = {"hip": (0.0, 0.02, hz), "spine": (11, 0, 0), "neck": (6, 0, 0), "head": (10, 0, 0), "hair": "short",
            "arm_l": ("ik", (0.1, -0.45, BAR_TOP_Z + 0.045), (0.8, 0.4, -0.6)),
            "arm_r": ("ik", (-0.1, -0.45, BAR_TOP_Z + 0.045), (-0.8, 0.4, -0.6)),
            "hand_l": (0, 0, -80), "hand_r": (0, 0, 80), "toe_out": 6}
    pose.update(_seated_legs(b, (0.1, -0.1, FOOTREST_Z + ANKLE_H), (-0.12, -0.15, FOOTREST_Z + ANKLE_H - 0.02)))
    kit.body(fig, b, lk, pose)
    c = ctx
    # a dark tee under the open flannel: a strip down the chest
    tee = kit.surface(c, "customer_window_1.tee", tx.fabric("cloth_black", "tee", 88), roughness=0.85)
    fig.part("tee", shell([(0.02, 0.07, b.chest_d * 1.0, 0, -0.004), (b.torso_h * 0.62, 0.075, b.chest_d * 1.06, 0, -0.012),
                           (b.torso_h * 0.9, 0.06, b.chest_d * 0.96, 0, -0.004)], 8, 0.5,
                          keep=lambda cen, n: n.y < -0.9), [tee], "torso")
    # the laptop on the bar
    lid_m = kit.surface(c, "laptop_lid", tx.laptop_lid(), roughness=0.4, metallic=0.6)
    scr = kit.surface(c, "laptop_screen", tx.laptop_screen(), roughness=0.3, emission=tx.laptop_screen(),
                      strength=3.0)
    deck = kit.surface(c, "laptop_deck", tx.laptop_keys(), roughness=0.5)
    base = MeshData().add(kit.box_vf(-0.155, 0.155, -0.105, 0.105, 0.0, 0.016))
    for p in range(len(base.f)):
        base.m[p] = 1 if kit._normal(base.v, base.f[p]).z > 0.9 else 0
    shell_m = kit.surface(c, "laptop_shell", tx.plain_tile("#6c7280", 15, 0.05), 0.4, metallic=0.6)
    bo = attach(fig, "laptop_base", base, [shell_m, deck], None, Matrix.Translation((0.0, -0.55, BAR_TOP_Z)), uv="box")
    face_fit_uv(bo, 1, axes=(0, 1))
    lid = MeshData().add(kit.box_vf(-0.155, 0.155, -0.004, 0.004, 0.0, 0.205))
    for p in range(len(lid.f)):
        n = kit._normal(lid.v, lid.f[p])
        lid.m[p] = 2 if n.y > 0.9 else (1 if n.y < -0.9 else 0)
    hinge = Matrix.Translation((0.0, -0.655, BAR_TOP_Z + 0.016)) @ Matrix.Rotation(math.radians(14), 4, "X")
    lo = attach(fig, "laptop_lid", lid, [shell_m,
                                         lid_m, scr], None, hinge)
    face_fit_uv(lo, 1, axes=(0, 2), flip_u=True)
    face_fit_uv(lo, 2, axes=(0, 2))
    attach(fig, "cup", cup_md(), cup_mats(fig, "mug"), None,
           Matrix.Translation((0.27, -0.52, BAR_TOP_Z)) @ Matrix.Rotation(math.radians(150), 4, "Z"))
    # headphones round the neck, their cups glowing cyan at the rim
    hp_m = kit.surface(c, "headphones", tx.plain_tile("#1a1a20", 27, 0.05, 8), roughness=0.4)
    led = kit.glow(c, "customer_window_1.led", "neon_cyan", 6.0)
    zc = b.torso_h * 0.99
    hm = MeshData().add(kit.tube_vf([(-0.088, -0.03, zc - 0.005), (-0.075, 0.045, zc + 0.01), (0.0, 0.075, zc + 0.02),
                                     (0.075, 0.045, zc + 0.01), (0.088, -0.03, zc - 0.005)], 0.011, 4))
    for sx in (1, -1):
        cup = Matrix.Translation((sx * 0.08, -0.06, zc - 0.012)) @ Matrix.Rotation(math.radians(90 + sx * 20), 4, "Y")
        hm.add(kit.lathe([(-0.014, 0.034, 0.034), (0.014, 0.036, 0.036)], 8, 0.0), 0, xform=cup)
        hm.add(kit.lathe([(0.014, 0.037, 0.037), (0.018, 0.037, 0.037)], 8, 0.0), 1, xform=cup)
    fig.part("headphones", hm, [hp_m, led], "torso")
    # motion: typing hands, breathing, a look up at the rain now and then
    breathe(fig, 0.6, 3, 0.3)
    sway(fig.objs["hand_l"], 0, 4.0, 12)
    sway(fig.objs["hand_r"], 0, 4.0, 12, 0.37)
    head_look(fig, [(0, 0), (150, 0), (170, -12), (230, -12), (250, 0)], [(0, 0), (150, 0), (170, 8), (230, 8),
                                                                          (250, 0)])
    return fig


def customer_cup(ctx):
    fig = Figure(ctx, "customer_window_2")
    a = fig.anchor
    b = Build(s=0.93, w=0.92, shoulders=0.95, hips=1.1)
    lk = look(fig, 303, "skin_1", "#8a2a1a", "cloth_yellow", "raincoat", "cloth_black", "tee", "#1a1a20",
              sole="#0e0e12", eyes="#1f3a2a")
    hz = a.seat_height + 0.085
    rest_r = Vector((-0.11, -0.4, BAR_TOP_Z + 0.07))
    pose = {"hip": (0.0, 0.02, hz), "spine": (3, 0, 0), "neck": (-2, 0, 0), "head": (-3, 0, -10), "hair": "bob",
            "arm_l": ("ik", (0.13, -0.4, BAR_TOP_Z + 0.04), (0.9, 0.3, -0.5)),
            "arm_r": ("ik", rest_r, (-0.9, 0.3, -0.7)),
            "hand_l": (0, 0, -85), "toe_out": 4}
    pose.update(_seated_legs(b, (0.07, -0.11, FOOTREST_Z + ANKLE_H), (-0.1, -0.08, FOOTREST_Z + ANKLE_H)))
    kit.body(fig, b, lk, pose)
    c = ctx
    # the raincoat's hood down on her back, its collar, and its hem over the hips
    coat = lk.mats["top"]
    fig.part("hood_down", shell([(b.torso_h * 0.78, 0.13, 0.09, 0, 0.06), (b.torso_h * 0.98, 0.15, 0.1, 0, 0.075),
                                 (b.torso_h * 1.1, 0.11, 0.07, 0, 0.08)], 8, 0.5, keep=lambda cen, n: n.y > -0.2,
                                top=True), [coat], "torso")
    fig.part("collar", shell([(b.torso_h * 0.94, 0.085, 0.08, 0, 0.0), (b.torso_h * 1.06, 0.075, 0.07, 0, 0.004)],
                             8, 0.5), [coat], "torso")
    fig.part("coat_hem", shell([(-0.12, b.hip_w * 1.12, b.hip_d * 1.2, 0, 0.0), (0.05, b.hip_w * 1.1, b.hip_d * 1.15),
                                (0.16, b.waist_w * 1.1, b.chest_d * 1.02)], 8, 0.5), [coat], "hips")
    # toggles down the raincoat
    tog = kit.surface(c, "customer_window_2.toggle", tx.plain_tile("#3a2418", 29, 0.06, 8), roughness=0.6)
    tg = MeshData()
    for zf in (0.3, 0.52, 0.74):
        tg.add(kit.box_vf(-0.022, 0.022, -b.chest_d * 1.04 - 0.014, -b.chest_d * 1.0 - 0.006, b.torso_h * zf,
                          b.torso_h * zf + 0.014))
    fig.part("toggles", tg, [tog], "torso")
    # the mug in her right hand, rested on the bar, lifted to drink once a loop
    cp = hand_point(fig, "r", 0.045, 0.05)
    attach(fig, "mug", cup_md(0.04, 0.1), cup_mats(fig, "mug"), "hand_r",
           Matrix.Translation((cp.x, cp.y, BAR_TOP_Z)) @ Matrix.Rotation(math.radians(-90), 4, "Z"))
    ua, fa, hd = fig.objs["upper_arm_r"], fig.objs["forearm_r"], fig.objs["hand_r"]
    rest_u, rest_bend, rest_h = ua.rotation_euler.copy(), -fa.rotation_euler[0], hd.rotation_euler.copy()
    D = fig.world("hand_r").to_3x3()
    head_w = fig.world("head").translation
    lift = Vector((head_w.x - 0.015, head_w.y - 0.2, head_w.z + 0.04))
    R, bend = solve_arm(fig, b, "r", lift, (-0.35, -0.3, -1.0))
    lift_u = set_arm(fig, "r", R, bend, compat=rest_u)
    lift_h = hand_rot_for(fig, "r", Matrix.Rotation(math.radians(-22), 3, "X") @ D, compat=rest_h)
    lift_h = lift_h.copy()
    set_arm(fig, "r", Euler(rest_u).to_matrix(), rest_bend, compat=rest_u)
    fig.set_rot("hand_r", tuple(rest_h))
    tl = [(0, "r"), (80, "r"), (112, "l"), (150, "l"), (182, "r")]

    def val(which, rest, up):
        return rest if which == "r" else up
    for i in range(3):
        keys(ua, i, [(o, val(w, rest_u[i], lift_u[i])) for o, w in tl])
        keys(hd, i, [(o, val(w, rest_h[i], lift_h[i])) for o, w in tl])
    keys(fa, 0, [(o, val(w, -rest_bend, -bend)) for o, w in tl])
    # she looks out at the rain, then down into the mug as she drinks
    head_look(fig, [(0, 0), (80, 0), (112, 10), (150, 10), (182, 0)], [(0, 0), (80, 0), (112, 10), (150, 10),
                                                                       (182, 0), (230, -8), (262, -8)])
    breathe(fig, 0.6, 3, 0.6)
    del c
    return fig


# ----------------------------------------------------------------------------- the table


def customer_table(ctx):
    fig = Figure(ctx, "customer_table")
    a = fig.anchor
    b = Build(s=1.0, w=1.02, shoulders=1.02, belly=0.08)
    lk = look(fig, 404, "skin_2", "#2a1a12", "cloth_grey", "hoodie", "cloth_olive", "cargo", "steel_dark",
              sole="#8a8a90", beard="#3a281c")
    hz = a.seat_height + 0.09
    pose = {"hip": (0.0, 0.03, hz), "spine": (13, 0, 0), "neck": (8, 0, 0), "head": (16, 0, 0), "hair": "buzz",
            "arm_l": ("ik", (0.06, -0.36, TABLE_TOP_Z + 0.11), (1.0, 0.2, -0.5)),
            "arm_r": ("ik", (-0.06, -0.36, TABLE_TOP_Z + 0.11), (-1.0, 0.2, -0.5)),
            "hand_l": (-30, 0, -40), "hand_r": (-30, 0, 40), "toe_out": 12,
            "leg_l": ("ik", (0.17, -0.34, ANKLE_H), (0.15, -1.0, 0.3)),
            "leg_r": ("ik", (-0.17, -0.3, ANKLE_H), (-0.15, -1.0, 0.3))}
    kit.body(fig, b, lk, pose)
    c = ctx
    # a knit beanie with a folded cuff, the hoodie's hood lying on the shoulders
    beanie = kit.surface(c, "customer_table.beanie", tx.fabric("cloth_navy", "knit", 45), roughness=0.9)
    k = b.head
    fig.part("beanie", shell([(0.105 * k, 0.1 * k, 0.11 * k, 0, 0.008), (0.2 * k, 0.095 * k, 0.106 * k, 0, 0.01),
                              (0.25 * k, 0.062 * k, 0.07 * k, 0, 0.012), (0.272 * k, 0.022, 0.024, 0, 0.012)], 8, 0.0,
                             top=True), [beanie], "head")
    fig.part("beanie_cuff", shell([(0.095 * k, 0.106 * k, 0.116 * k, 0, 0.008), (0.14 * k, 0.106 * k, 0.116 * k, 0, 0.008)],
                                  8, 0.0), [beanie], "head")
    hood = lk.mats["top"]
    fig.part("hood_down", shell([(b.torso_h * 0.8, 0.14, 0.1, 0, 0.05), (b.torso_h * 1.0, 0.16, 0.11, 0, 0.06),
                                 (b.torso_h * 1.12, 0.12, 0.08, 0, 0.07)], 8, 0.5, keep=lambda cen, n: n.y > -0.3,
                                top=True), [hood], "torso")
    # a phone between his hands, its screen toward his face
    scr = kit.surface(c, "phone_screen_a", tx.phone_screen("neon_cyan"), roughness=0.3,
                      emission=tx.phone_screen("neon_cyan"), strength=2.5)
    shell_m = kit.surface(c, "phone_case", tx.plain_tile("#202430", 17, 0.05, 8), roughness=0.4)
    ph = MeshData().add(kit.box_vf(-0.036, 0.036, -0.075, 0.075, -0.005, 0.005))
    for p in range(len(ph.f)):
        ph.m[p] = 1 if kit._normal(ph.v, ph.f[p]).z > 0.9 else 0
    mid = (kit.wrist_world(fig, "l") + kit.wrist_world(fig, "r")) / 2
    po = attach(fig, "phone", ph, [shell_m, scr], None,
                Matrix.Translation(mid + Vector((0.0, -0.06, -0.01))) @ Matrix.Rotation(math.radians(-62), 4, "X"))
    face_fit_uv(po, 1, axes=(0, 1))
    # on the table: his cup and a croissant on a plate
    attach(fig, "cup", cup_md(0.04, 0.09, mug=False), cup_mats(fig, "paper"), None,
           Matrix.Translation((0.22, -0.5, TABLE_TOP_Z)))
    plate = kit.surface(c, "plate", tx.plain_tile("cloth_white", 19, 0.03, 8), roughness=0.3)
    pastry = kit.surface(c, "croissant", tx.cup_tile("#c8823a", "#8a4a1a"), roughness=0.7)
    attach(fig, "plate", MeshData().add(kit.lathe([(0.0, 0.06, 0.06), (0.012, 0.085, 0.085)], 10, 0.0)), [plate], None,
           Matrix.Translation((-0.2, -0.56, TABLE_TOP_Z)))
    cr = MeshData()
    pts = [(-0.065, 0.035, 0.0), (-0.045, -0.002, 0.0), (0.0, -0.02, 0.0), (0.045, -0.002, 0.0), (0.065, 0.035, 0.0)]
    cr.add(kit.tube_vf(pts, [0.007, 0.016, 0.022, 0.016, 0.007], 6))
    attach(fig, "croissant", cr, [pastry], None, Matrix.Translation((-0.2, -0.56, TABLE_TOP_Z + 0.03)))
    # a wristwatch on the left wrist, its face lit
    band = kit.surface(c, "watch_band", tx.plain_tile("#202024", 31, 0.05, 8), roughness=0.4)
    wglow = kit.glow(c, "customer_table.watch", "neon_green", 3.0)
    wm = MeshData().add(kit.lathe([(-b.fore + 0.02, 0.034, 0.03), (-b.fore + 0.045, 0.036, 0.032)], 6, 0.0), 0)
    wm.add(kit.box_vf(-0.012, 0.012, -0.012, 0.012, -b.fore + 0.024, -b.fore + 0.042), 1,
           xform=Matrix.Translation((0.032, 0.0, 0.0)))
    fig.part("watch", wm, [band, wglow], "forearm_l")
    # motion: thumbs scrolling, breathing, the head nodding along
    breathe(fig, 0.8, 3, 0.1)
    sway(fig.objs["hand_r"], 0, 6.0, 6)
    head_look(fig, [(0, 0), (60, 4), (110, 0), (200, -6), (240, 0)], None)
    return fig


# ----------------------------------------------------------------------------- the stair


def stair_person(ctx):
    fig = Figure(ctx, "stair_person")
    b = Build(s=0.98, w=0.97)
    # T09 (P-29): a mustard hoodie (was near black, #16161c): on the dark stair the person read
    # only after a brightness lift
    lk = look(fig, 505, "skin_5", "#0e0c0e", "#9a7424", "hoodie", "cloth_olive", "cargo", "#141418",
              sole="#d8d8dc", accent="neon_cyan")
    rise = 0.2
    pose = {"hip": (0.0, -0.07, 0.86), "spine": (12, 0, 0), "neck": (-4, 0, 0), "head": (-6, 0, -12), "hair": "none",
            "arm_r": ("fk", (4, 6, 0), 8), "arm_l": ("fk", (-22, -10, 0), 28), "toe_out": 4,
            "leg_l": ("ik", (0.1, 0.06, ANKLE_H), (0.15, -1.0, 0.0)),
            "leg_r": ("ik", (-0.1, -0.19, rise + ANKLE_H), (-0.15, -1.0, 0.0))}
    kit.body(fig, b, lk, pose)
    c = ctx
    # the hood up, open at the face, and a cyan visor across the eyes
    hood = lk.mats["top"]
    k = b.head
    fig.part("hood", shell([(-0.01, 0.105, 0.11, 0, 0.03), (0.06, 0.118, 0.125, 0, 0.012), (0.16, 0.118, 0.128, 0, 0.004),
                            (0.24, 0.092, 0.1, 0, 0.012), (0.285, 0.04, 0.045, 0, 0.02)], 8, 0.0, top=True,
                           keep=lambda cen, n: not (n.y < -0.5 and -0.02 < cen.z < 0.215)), [hood], "head")
    visor = kit.glow(c, "stair_person.visor", "neon_cyan", 10.0)
    fig.part("visor", shell([(0.105 * k, 0.094 * k, 0.106 * k, 0, 0.0), (0.128 * k, 0.093 * k, 0.105 * k, 0, 0.0)], 8,
                            0.0, keep=lambda cen, n: n.y < -0.3), [visor], "head", uv=None)
    # hoodie drawstrings with glowing tips
    for sx in (1, -1):
        p0 = Vector((sx * 0.03, -b.chest_d * 0.98, b.torso_h * 0.98))
        p1 = Vector((sx * 0.035, -b.chest_d * 1.08, b.torso_h * 0.72))
        fig.part("string_%d" % (sx > 0), MeshData().add(kit.tube_vf([p0, p1], 0.005, 4)), [hood], "torso")
        fig.part("tip_%d" % (sx > 0), MeshData().add(kit.box_vf(-0.006, 0.006, -0.006, 0.006, -0.03, 0.0)),
                 [visor], "torso", tuple(p1), uv=None)
    # a backpack
    pack = kit.surface(c, "stair_person.pack", tx.fabric("#2a2f3a", "cargo", 51), roughness=0.8)
    fig.part("backpack", MeshData().add(kit.box_vf(-0.12, 0.12, 0.0, 0.1, 0.0, 0.3, top=(0.88, 0.75),
                                                   shift=(0.0, -0.012))),
             [pack], "torso", (0.0, b.chest_d * 0.82, b.torso_h * 0.22), (math.radians(-4), 0.0, 0.0))
    # a grocery bag in the right hand, a leek and a baguette sticking out of it
    bag_m = kit.surface(c, "grocery_bag", tx.grocery_bag(), roughness=0.9)
    leek = kit.surface(c, "leek", tx.cup_tile("#4a8a3a", "#d8e0b8"), roughness=0.7)
    bread = kit.surface(c, "baguette", tx.plain_tile("#c08a4a", 23, 0.1), roughness=0.8)
    hp = hand_point(fig, "r", 0.06)
    M = Matrix.Translation(hp) @ Matrix.Rotation(math.radians(90), 4, "Z")
    bag = MeshData()
    bag.add(kit.box_vf(-0.13, 0.13, -0.075, 0.075, -0.36, -0.05, top=(1.0, 0.92)), 0)
    bag.add(kit.tube_vf([(-0.08, 0.0, -0.06), (-0.04, 0.0, 0.02), (0.04, 0.0, 0.02), (0.08, 0.0, -0.06)], 0.006, 4), 0)
    bag.add(kit.tube_vf([(0.06, 0.02, -0.2), (0.08, 0.03, 0.06), (0.09, 0.035, 0.14)], 0.017, 6), 1)
    bag.add(kit.tube_vf([(-0.05, -0.02, -0.25), (-0.07, -0.03, 0.0), (-0.09, -0.035, 0.06)], 0.024, 6), 2)
    attach(fig, "grocery_bag", bag, [bag_m, leek, bread], "hand_r", M)
    # motion: heavy breathing after the climb, the bag swinging a little, a glance at the street
    breathe(fig, 1.4, 4)
    sway(fig.objs["hand_r"], 0, 5.0, 2)
    sway(fig.objs["upper_arm_r"], 0, 3.0, 2, 0.1)
    head_look(fig, None, [(0, 0), (70, 0), (95, -30), (180, -30), (205, 0)])
    return fig


# ----------------------------------------------------------------------------- the street


def umbrella_walker(ctx):
    fig = Figure(ctx, "umbrella_walker")
    b = Build(s=1.02, w=1.0, shoulders=1.04)
    coat_c = "#1d2233"
    lk = look(fig, 606, "skin_2", "#141016", coat_c, "coat", "#15161c", "tee", "#100e10", sole="#2a2a30",
              top_rough=0.42)
    pose = {"hips": (0, 3, 0), "spine": (2, -2, 0), "neck": (8, 0, 0), "head": (16, 0, 6), "hair": "short",
            "arm_r": ("ik", (-0.08, -0.31, 1.12), (-0.9, 0.5, -0.6)),
            "arm_l": ("ik", (0.07, -0.3, 1.1), (0.9, 0.5, -0.6)),
            "hand_l": (-20, 0, -60), "toe_out": 10,
            "leg_l": ("ik", (0.12, 0.04, ANKLE_H), (0.12, -1.0, 0.0)),
            "leg_r": ("ik", (-0.08, -0.14, ANKLE_H), (-0.12, -1.0, 0.0))}
    kit.body(fig, b, lk, pose)
    c = ctx
    coat = lk.mats["top"]
    # the long coat: skirt to the knee, a high collar with a pink piping
    fig.part("coat_skirt", shell([(-0.56, 0.24, 0.18, 0, 0.0), (-0.3, 0.215, 0.16, 0, 0.0),
                                  (0.0, b.hip_w * 1.14, b.hip_d * 1.2), (0.16, b.waist_w * 1.12, b.chest_d * 1.02)], 8, 0.5),
             [coat], "hips")
    fig.part("coat_body", shell([(0.0, b.waist_w * 1.1, b.chest_d * 1.0), (b.torso_h * 0.62, b.sh_w * 0.97, b.chest_d * 1.09, 0, -0.01),
                                 (b.torso_h * 0.86, b.sh_w * 1.06, b.chest_d * 1.0),
                                 (b.torso_h * 1.0, b.sh_w * 0.66, b.chest_d * 0.74)], 8, 0.5), [coat], "torso")
    fig.part("collar", shell([(b.torso_h * 0.95, 0.09, 0.085, 0, 0.005), (b.torso_h * 1.16, 0.095, 0.09, 0, 0.012)], 8, 0.5,
                             keep=lambda cen, n: n.y > -0.75), [coat], "torso")
    piping = kit.glow(c, "umbrella_walker.piping", "neon_pink", 4.0)
    fig.part("piping", shell([(b.torso_h * 1.155, 0.096, 0.091, 0, 0.012), (b.torso_h * 1.17, 0.096, 0.091, 0, 0.012)], 8,
                             0.5, keep=lambda cen, n: n.y > -0.75), [piping], "torso", uv=None)
    # a belt with a buckle, buttons down the front, a bag on a strap across the chest
    belt = kit.surface(c, "umbrella_walker.belt", tx.plain_tile("#0e0e12", 33, 0.05, 8), roughness=0.4)
    btn = kit.surface(c, "umbrella_walker.button", tx.plain_tile("#30353d", 34, 0.05, 8), roughness=0.3, metallic=0.5)
    fig.part("belt", shell([(0.1, b.waist_w * 1.16, b.chest_d * 1.06), (0.14, b.waist_w * 1.16, b.chest_d * 1.06)], 8, 0.5)
             .add(kit.box_vf(-0.025, 0.025, -b.chest_d * 1.04 - 0.012, -b.chest_d * 1.04, 0.105, 0.135), 1),
             [belt, btn], "hips")
    bt = MeshData()
    for sx in (1, -1):
        for zf in (0.28, 0.47, 0.66):
            bt.add(kit.octa_vf((sx * 0.05, -0.127, b.torso_h * zf), 0.011))
    fig.part("buttons", bt, [btn], "torso")
    bag_c = kit.surface(c, "umbrella_walker.bag", tx.fabric("#3a2a22", "coat", 35), roughness=0.5)
    h = b.torso_h
    bg = MeshData().add(kit.tube_vf([(-0.13, 0.01, h * 1.0), (-0.07, -0.135, h * 0.72), (0.1, -0.14, h * 0.22),
                                     (0.2, -0.04, -0.04)], 0.012, 4), 1)
    bg.add(kit.box_vf(0.2, 0.26, -0.13, 0.11, -0.3, -0.06, top=(1.0, 0.96)), 0)
    bg.add(kit.box_vf(0.255, 0.268, -0.13, 0.11, -0.16, -0.055), 1)
    fig.part("bag", bg, [bag_c, belt], "torso")
    # the phone in the left hand, lighting the face from below
    scr = kit.surface(c, "phone_screen_b", tx.phone_screen("neon_pink"), roughness=0.3,
                      emission=tx.phone_screen("neon_pink"), strength=2.5)
    case = kit.surface(c, "phone_case", tx.plain_tile("#202430", 17, 0.05, 8), roughness=0.4)
    ph = MeshData().add(kit.box_vf(-0.036, 0.036, -0.075, 0.075, -0.005, 0.005))
    for p in range(len(ph.f)):
        ph.m[p] = 1 if kit._normal(ph.v, ph.f[p]).z > 0.9 else 0
    hp = hand_point(fig, "l", 0.05, 0.02)
    po = attach(fig, "phone", ph, [case, scr], "hand_l",
                Matrix.Translation(hp + Vector((-0.02, 0.0, 0.015))) @ Matrix.Rotation(math.radians(-55), 4, "X"))
    face_fit_uv(po, 1, axes=(0, 1))
    # the clear umbrella: canopy, ribs, a glowing shaft, rain beads on the canopy
    plastic = kit.clear_plastic(c, "umbrella_canopy")
    rib = kit.surface(c, "umbrella_rib", tx.plain_tile("steel_dark", 25, 0.05, 8), roughness=0.4, metallic=1.0)
    shaft = kit.glow(c, "umbrella_walker.shaft", "neon_cyan", 7.0)
    grip = kit.surface(c, "umbrella_grip", tx.plain_tile("cloth_black", 26, 0.05, 8), roughness=0.5)
    water = water_mat(c)
    grip_p = hand_point(fig, "r", 0.05, 0.0)
    H = 0.74  # canopy base above the grip; the umbrella pivots at the grip, tilted back over the head
    um = MeshData()
    rings = [(0.0, 0.58, 0.58), (0.11, 0.48, 0.48), (0.2, 0.3, 0.3), (0.255, 0.07, 0.07), (0.262, 0.012, 0.012)]
    up = Matrix.Translation((0.0, 0.0, H))
    um.add(kit.lathe(rings, 8, 0.0, bottom=False, top=False), 0, xform=up)
    can_h = rings[-1][0]
    for k8 in range(8):
        ang = 2 * math.pi * k8 / 8
        pts = [(r[1] * math.cos(ang) * 1.005, r[2] * math.sin(ang) * 1.005, r[0] + 0.003) for r in rings[:4]]
        um.add(kit.tube_vf(pts, 0.004, 3), 1, xform=up)
    # T09 (P-29): a glowing rim round the canopy's edge, lit like the shaft, so the clear
    # canopy reads against the night (without it only the coat and the shaft showed)
    rim = [(rings[0][1] * 1.008 * math.cos(2 * math.pi * k / 8), rings[0][2] * 1.008 * math.sin(2 * math.pi * k / 8),
            0.0) for k in range(9)]
    um.add(kit.tube_vf(rim, 0.007, 3), 2, xform=up)
    um.add(kit.tube_vf([(0.0, 0.0, H + can_h + 0.06), (0.0, 0.0, 0.1)], 0.009, 6), 2)
    um.add(kit.tube_vf([(0.0, 0.0, 0.1), (0.0, 0.0, -0.06), (0.03, 0.0, -0.11), (0.06, 0.0, -0.08)], 0.016, 6), 3)
    rng = fig.ctx.child_rng("umbrella_beads")
    for _ in range(46):
        t = rng.random() ** 0.7
        ang = rng.random() * 2 * math.pi
        i = min(int(t * 3), 2)
        f = t * 3 - i
        r = rings[i][1] + (rings[i + 1][1] - rings[i][1]) * f
        z = rings[i][0] + (rings[i + 1][0] - rings[i][0]) * f
        um.add(kit.octa_vf((r * math.cos(ang) * 0.985, r * math.sin(ang) * 0.985, z + 0.006),
                           0.006 + 0.005 * rng.random()), 4, xform=up)
    for _ in range(10):
        ang = rng.random() * 2 * math.pi
        um.add(kit.octa_vf((0.58 * math.cos(ang), 0.58 * math.sin(ang), -0.012), 0.007), 4, xform=up)
    M = Matrix.Translation(grip_p) @ Matrix.Rotation(math.radians(-4), 4, "X")
    attach(fig, "umbrella", um, [plastic, rib, shaft, grip, water], "hand_r", M)
    # motion: the umbrella bobs with the arm, weight shifts, a look up from the phone
    sway(fig.objs["upper_arm_r"], 0, 2.0, 2)
    sway(fig.objs["hand_r"], 1, 2.5, 1, 0.25)
    sway(fig.objs["hips"], 1, 1.2, 1)
    breathe(fig, 0.6, 3, 0.45)
    head_look(fig, [(0, 0), (100, 0), (125, -16), (190, -16), (215, 0)], [(0, 0), (100, 0), (125, -22), (190, -22),
                                                                          (215, 0)])
    return fig


def water_mat(ctx):
    """Rain beads: clear water (Principled transmission, IOR 1.33, glossy)."""
    import bpy
    from cpb.core import materials
    name = ctx.name("water_bead")
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = materials.glass(name, tint="#eef6ff", roughness=0.02, ior=1.33)
    return m


PEOPLE = (barista, customer_laptop, customer_cup, customer_table, stair_person, umbrella_walker)


def build_all(ctx):
    return [f(ctx) for f in PEOPLE]


def palette_check():
    """Every palette name used here exists (for tests)."""
    for n in ("skin_1", "skin_2", "skin_3", "skin_4", "skin_5", "cloth_black", "cloth_red", "cloth_yellow",
              "cloth_grey", "cloth_olive", "cloth_navy", "cloth_denim"):
        palette.hex_of(n)
    return True
