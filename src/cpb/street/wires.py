"""street.wires: two concrete utility poles at the curb, the cables sagging between poles,
walls and the opposite wall (catenaries as low-poly tubes, each tagged cpb_part = cable),
a pair of sneakers hung on one, and the street lamps on the poles with their lights (the
left one sputters over the loop).

The layout's CABLE_ANCHORS are suggestions: the third starts 1.2 m further right so it
clears the `vertical_banner` slot, and the fourth (along the facades) is replaced by the
pole-to-pole run at y -3.25, which clears the galleries, the stair and the
`neighbour_left` slot (Decision log).
"""
import math

import bpy

from cpb.core import anim, geom, layout

from . import kit, mats, tex
from .kit import Mesh

POLES = {"left": (-12.0, -3.25), "right": (12.0, -3.25)}
POLE_H = 10.5
ARM_Z = 9.8


def cable_runs():
    """[(name, p0, p1, sag, radius)] of every cable."""
    A = layout.CABLE_ANCHORS
    L, R = POLES["left"], POLES["right"]
    runs = [
        ("x0", A[0][0], A[0][1], 1.0, 0.016),
        ("x1", A[1][0], A[1][1], 1.3, 0.02),
        ("x2", (A[2][0][0] + 1.2, A[2][0][1], A[2][0][2]), A[2][1], 1.0, 0.016),
        ("run_a", (L[0], L[1] + 0.5, ARM_Z), (R[0], R[1] + 0.5, ARM_Z), 1.4, 0.018),
        ("run_b", (L[0], L[1] - 0.5, ARM_Z), (R[0], R[1] - 0.5, ARM_Z), 1.75, 0.018),
        ("run_c", (L[0] + 0.15, L[1], 9.3), (R[0] - 0.15, R[1], 9.3), 1.5, 0.028),
        ("drop_l1", (L[0], L[1] + 0.2, 9.5), (-15.5, layout.NEIGHBOURS["left"].y0, 11.0), 0.35, 0.012),
        ("drop_l2", (L[0], L[1] + 0.2, 8.9), (-16.8, layout.NEIGHBOURS["left"].y0, 6.2), 0.3, 0.012),
        ("drop_r1", (R[0], R[1] + 0.2, 9.5), (15.2, layout.NEIGHBOURS["right"].y0, 12.0), 0.3, 0.012),
        ("drop_r2", (R[0], R[1] + 0.2, 8.9), (19.0, layout.NEIGHBOURS["right"].y0, 7.4), 0.3, 0.012),
        ("cross_l", (L[0], L[1] - 0.2, 9.6), (-14.0, layout.OPPOSITE_WALL_Y, 9.0), 1.0, 0.016),
        ("cross_r", (R[0], R[1] - 0.2, 9.6), (12.0, layout.OPPOSITE_WALL_Y, 8.5), 1.0, 0.016),
        ("out_l", (L[0], L[1], ARM_Z), (-26.0, L[1], 10.2), 1.2, 0.02),
        ("out_r", (R[0], R[1], ARM_Z), (26.0, R[1], 10.2), 1.2, 0.02),
    ]
    return runs


def build(ctx):
    rubber = mats.flat(ctx, "cable", "#0b0c10", roughness=0.45)
    for name, p0, p1, sag, r in cable_runs():
        m = Mesh()
        m.tube(geom.catenary(p0, p1, sag, segments=16), r, rubber, sides=4)
        o = m.emit(ctx, "cable_" + name)
        kit.tag(o, "cpb_part", "cable")
    _sneakers(ctx)
    for side, (x, y) in POLES.items():
        _pole(ctx, side, x, y)
    _lamp(ctx, "left", POLES["left"], sputter=True)
    _lamp(ctx, "right", POLES["right"], sputter=False)


def _pole(ctx, side, x, y):
    conc = mats.surf(ctx, "pole", lambda: tex.concrete_pole(71), roughness=0.85)
    metal = mats.surf(ctx, "pole_metal", lambda: tex.paint("#3c4048", 72, grime=0.3), roughness=0.5, metallic=0.6)
    white = mats.flat(ctx, "insulator", "#b8bcc0", roughness=0.3)
    post = mats.surf(ctx, "posters", tex.posters, roughness=0.75)
    band = mats.surf(ctx, "pole_band", lambda: tex.bands([(0, 16, "#c9b030"), (16, 32, "#14151a")], 8, 32, 73),
                     roughness=0.6)
    m = Mesh()
    m.prism(0.17, POLE_H, (0, 0, 0), conc, sides=8, radius_top=0.12)
    m.prism(0.175, 1.0, (0, 0, 0.6), band, sides=8, radius_top=0.172, caps=False)
    # cross arms along Y with insulators
    for z in (ARM_Z, 9.25):
        m.box((0.12, 1.5, 0.1), (0, 0, z - 0.05), metal)
        for dy in (-0.6, -0.2, 0.2, 0.6):
            m.prism(0.035, 0.12, (0, dy, z), white, sides=6)
    # a transformer drum and a junction box, step bolts
    s = 1 if side == "left" else -1
    m.prism(0.28, 0.9, (s * 0.45, 0.0, 7.2), metal, sides=8)
    m.box((0.1, 0.1, 0.5), (s * 0.2, 0.0, 7.8), metal)
    m.box((0.32, 0.22, 0.45), (0.0, -0.26, 3.2), metal)
    for k in range(10):
        z = 2.4 + k * 0.45
        a = math.radians(90 if k % 2 else -90)
        m.box((0.28, 0.03, 0.03), (0.15 * math.cos(a) + 0.0, 0.0, z), metal, rot=(0, 0, a))
    # flyers stapled round it at eye level
    for k, a in enumerate((-100, -60, 170)):
        nrm = (math.sin(math.radians(a)), -math.cos(math.radians(a)), 0.0)
        pi = (k + (0 if side == "left" else 2)) % 4
        uv = ((pi / 4, 0.0), ((pi + 1) / 4, 0.0), ((pi + 1) / 4, 1.0), (pi / 4, 1.0))
        c = (nrm[0] * 0.185, nrm[1] * 0.185, 1.55 + 0.1 * k)
        m.panel((0.22, 0.42), c, nrm, post, uv=uv)
    o = m.emit(ctx, "pole_" + side, location=(x, y, 0.0))
    return kit.tag(o, "cpb_prop", "pole")


def _lamp(ctx, side, pole, sputter):
    """A lamp arm off the pole over the road, its head glowing, and its spot light."""
    x, y = pole
    metal = mats.surf(ctx, "pole_metal", lambda: tex.paint("#3c4048", 72, grime=0.3), roughness=0.5, metallic=0.6)
    color = "#ffb36b" if side == "left" else "#cfe6ff"
    strength = 14.0 if side == "left" else 10.0
    seed = 4401 if side == "left" else 4402
    if sputter:
        head = bpy.data.materials.get(ctx.name("lamp_%s_glow" % side)) or _flicker_neon(ctx, side, color, strength, seed)
    else:
        head = mats.glow(ctx, "lamp_%s_glow" % side, color, strength)
    m = Mesh()
    z0 = 7.4
    reach = 2.2
    pts = [(0.0, -0.15, z0), (0.0, -0.8, z0 + 0.35), (0.0, -1.6, z0 + 0.45), (0.0, -reach, z0 + 0.4)]
    m.tube(pts, 0.05, metal, sides=6)
    m.tube([(0.0, -0.1, z0 - 0.6), (0.0, -0.9, z0 + 0.34)], 0.03, metal, sides=4)
    hx, hy, hz = 0.0, -reach - 0.3, z0 + 0.32
    m.box((0.32, 0.7, 0.12), (hx, hy, hz), metal)
    m.box((0.36, 0.74, 0.03), (hx, hy, hz + 0.075), metal)
    m.panel((0.26, 0.6), (hx, hy, hz - 0.062), (0, 0, -1), head, uv=None)
    heading = 32.0 if side == "left" else -32.0
    o = m.emit(ctx, "lamp_" + side, location=(x, y, 0.0), heading=heading)
    kit.tag(o, "cpb_prop", "street_lamp")
    ld = bpy.data.lights.new(ctx.name("lamp_%s" % side), "SPOT")
    ld.energy = 2200.0 if side == "left" else 1400.0
    ld.color = mats.lin(color)
    ld.spot_size = math.radians(130)
    ld.spot_blend = 0.6
    ld.shadow_soft_size = 0.25
    lo = bpy.data.objects.new(ctx.name("lamp_%s_light" % side), ld)
    ctx.link(lo)
    lx, ly, _ = kit.rot_z((hx, hy, 0.0), heading)
    lo.location = (x + lx, y + ly, hz - 0.1)
    kit.tag(lo, "cpb_module_light", "lamp")
    if sputter:
        anim.flicker(ld, "energy", seed, kind="stutter", on=ld.energy, off=ld.energy * 0.03)
    return o


def _flicker_neon(ctx, side, color, strength, seed):
    from cpb.core import materials as M
    return M.neon_flicker(ctx.name("lamp_%s_glow" % side), color, seed, kind="stutter", strength=strength)


def _sneakers(ctx):
    """A pair of sneakers hung by their laces over the pole-to-pole cable run_c."""
    run = next(r for r in cable_runs() if r[0] == "run_c")
    _, p0, p1, sag, _ = run
    t = (-3.0 - p0[0]) / (p1[0] - p0[0])
    px = p0[0] + (p1[0] - p0[0]) * t
    py = p0[1] + (p1[1] - p0[1]) * t
    pz = p0[2] + (p1[2] - p0[2]) * t - sag * 4 * t * (1 - t)
    cloth = mats.surf(ctx, "sneaker", lambda: tex.cloth_white(81), roughness=0.7)
    lace = mats.flat(ctx, "lace", "#d8d8dc", roughness=0.8)
    sole = mats.flat(ctx, "sole", "#e8e8ea", roughness=0.6)
    m = Mesh()
    for k, (dx, drop, yaw) in enumerate(((-0.07, 0.42, 0.3), (0.08, 0.55, -0.5))):
        top = (dx * 0.3, 0.0, 0.0)
        hang = (dx, 0.0, -drop)
        m.tube([top, hang], 0.006, lace, sides=3, caps=False)
        # the shoe hangs heel up, toe down
        cx, cz = dx, -drop - 0.12
        rot = (1.25 + 0.2 * k, 0.0, yaw)
        m.box((0.1, 0.27, 0.1), (cx, 0.0, cz), cloth, rot=rot)
        off = kit.rot_xyz((0.0, 0.0, -0.06), rot)
        m.box((0.11, 0.29, 0.03), (cx + off[0], off[1], cz + off[2]), sole, rot=rot)
    o = m.emit(ctx, "sneakers", location=(px, py, pz - 0.03))
    return kit.tag(o, "cpb_prop", "sneakers")
