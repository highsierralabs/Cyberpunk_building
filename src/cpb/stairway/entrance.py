"""The stair bay's ground floor (core.layout.BAYS["stair"]): the residents' entrance.

The wall in the facade plane (x 0.3 .. 7.6, z 0 .. 4.0) with a glazed lobby door under the
`stair_side` sign slot (its rectangle, x 3.1 .. 5.7, z 3.1 .. 3.6, is left plain: T05 fills
it), a lit lobby behind the glass, a buzzer panel and a backlit house number, a bank of
battered mailboxes, a steel service door, a side window, a bicycle rail with two bicycles,
a flickering fluorescent tube under the gallery, and odds and ends under the stair.
"""
import math

import bpy
from mathutils import Euler, Matrix, Vector

from cpb.core import anim, layout as L, materials as cm, palette, pixel
from cpb.core.scene import tag

from . import textures as T
from .facade import wall
from .lights import lens_material, point_light
from .mesh import Mesh

WALL_X = (L.BAYS["stair"].x0, L.BAYS["stair"].x1)
WALL_Z = (0.0, L.BAYS["stair"].z1)
LOBBY = (3.75, 5.05, 0.0, 2.9)            # the lobby door's opening
UTILITY = (0.55, 1.40, 0.0, 2.0)          # the service door's opening
SIDE_WIN = (6.10, 7.10, 1.50, 2.30)       # a barred window behind the bicycles
MAILBOXES = (1.75, 3.35, 0.85, 2.05)      # x0, x1, z0, z1 on the wall
TUBE = ((3.85, 4.95), -0.76, 3.89)        # the fluorescent tube: x span, y, z
TUBE_COLOR = "#dff4ff"
TUBE_SEED = 7310


def build(ctx, M):
    out = {}
    rnd = ctx.child_rng("entrance")
    holes = [LOBBY, UTILITY, SIDE_WIN]
    rel = [(h[0] - WALL_X[0], h[1] - WALL_X[0], h[2], h[3]) for h in holes]
    wmat = cm.pixel_surface(ctx.name("wall_ground"), T.img("wall_ground", T.ground_wall(rel)), roughness=0.85)
    out["wall"] = wall(ctx, "wall_ground", WALL_X[0], WALL_X[1], WALL_Z[0], WALL_Z[1], holes, wmat,
                       (WALL_X[0], 0.0), M)
    _lobby(ctx, M, rnd)
    _service_door(ctx, M)
    _side_window(ctx, M, rnd)
    _mailboxes(ctx, M)
    _tube(ctx, M)
    _bikes(ctx, M)
    _under_stair(ctx, M, rnd)
    _bin_and_plant(ctx, M, rnd)
    return out


def _bin_and_plant(ctx, M, rnd):
    """The residents' wheelie bin between the mailboxes and the lobby door, and a big potted
    palm by the service door."""
    m = Mesh()
    bx, by = 3.5, -0.55
    m.prism((bx, by, 0.06), 0.27, 0.86, 8, radius_top=0.3, mat=0, rot=0.39)
    m.prism((bx, by, 0.92), 0.32, 0.06, 8, mat=0, rot=0.39)
    for dx in (-0.18, 0.18):
        m.ring((bx + dx, by + 0.22, 0.06), 0.06, "x", 6, 0.02, 3, 1)
    green = _panel_mat(ctx, "bin", T.C(8, 8, "#2f5a3a").dither("#1e3a26", 0.3, seed=181).dither("#8a8a7a", 0.06,
                                                                                                 seed=182), 0.6)
    o = m.make(ctx, "bin", [green, M["steel_grey"]], origin=(bx, by, 0.0), density=64)
    tag(o, "cpb_prop", "bin")
    p = Mesh()
    px, py = 1.58, -0.4
    p.prism((px, py, 0.0), 0.18, 0.42, 8, radius_top=0.23, mat=0)
    for k in range(7):
        a = 2 * math.pi * k / 7 + rnd.uniform(-0.3, 0.3)
        s = rnd.uniform(0.5, 1.0)
        p.prism((px, py, 0.4), 0.05, rnd.uniform(0.6, 0.95), 3, radius_top=0.0, mat=1,
                axis=(math.cos(a) * s, math.sin(a) * s * 0.6, 1.0))
    pot = _panel_mat(ctx, "big_pot", T.pot(rnd), 0.7)
    leaf = _panel_mat(ctx, "big_leaf", T.leaf(rnd), 0.6)
    p.make(ctx, "palm", [pot, leaf], density=64)


def _panel_mat(ctx, name, canvas, roughness=0.6, metallic=0.0):
    return cm.pixel_surface(ctx.name(name), T.img(name, canvas), roughness=roughness, metallic=metallic)


def _lobby(ctx, M, rnd):
    x0, x1, z0, z1 = LOBBY
    xm = (x0 + x1) / 2
    # the door frame: jambs, a transom bar, a centre mullion, the two leaves' rails
    f = Mesh()
    fy0, fy1 = 0.12, 0.2
    f.box(x0, x0 + 0.07, fy0, fy1, z0, z1, 0)
    f.box(x1 - 0.07, x1, fy0, fy1, z0, z1, 0)
    f.box(x0, x1, fy0, fy1, 2.38, 2.46, 0)
    f.box(x0, x1, fy0, fy1, z1 - 0.06, z1, 0)
    f.box(xm - 0.03, xm + 0.03, fy0 - 0.01, fy1, z0, 2.38, 0)
    for a, b in ((x0 + 0.07, xm - 0.03), (xm + 0.03, x1 - 0.07)):
        f.box(a, b, fy0 + 0.01, fy1 - 0.01, 0.0, 0.32, 1)          # kick plate
        f.box(a, b, fy0 + 0.01, fy1 - 0.01, 2.3, 2.38, 0)          # top rail
        f.box(a, b, fy0 + 0.01, fy1 - 0.01, 1.0, 1.06, 0)          # push bar rail
    for hx in (xm - 0.1, xm + 0.1):
        f.box(hx - 0.015, hx + 0.015, fy0 - 0.06, fy0 - 0.01, 0.9, 1.25, 1)   # pull handles
    f.make(ctx, "lobby_door_frame", [M["frame"], M["steel_grey"]], density=64)
    # glass (shared kit glass), tagged
    g = Mesh()
    for a, b in ((x0 + 0.07, xm - 0.03), (xm + 0.03, x1 - 0.07)):
        g.face([(a, 0.16, 0.32), (b, 0.16, 0.32), (b, 0.16, 2.3), (a, 0.16, 2.3)], None, 0)
    g.face([(x0 + 0.07, 0.16, 2.46), (x1 - 0.07, 0.16, 2.46), (x1 - 0.07, 0.16, z1 - 0.06),
            (x0 + 0.07, 0.16, z1 - 0.06)], None, 0)
    go = g.make(ctx, "lobby_glass", [cm.glass(ctx.name("wired_glass"), tint="#cfe0e4", roughness=0.12)])
    tag(go, "cpb_glass", True)
    # the lobby room behind: floor, ceiling, side walls, the lit back (a pixel picture)
    r = Mesh()
    d = 1.8
    r.box(x0, x1, 0.4, d, -0.02, 0.0, 0)
    r.box(x0, x1, 0.4, d, z1, z1 + 0.05, 0)
    r.box(x0 - 0.05, x0, 0.4, d, 0.0, z1, 0)
    r.box(x1, x1 + 0.05, 0.4, d, 0.0, z1, 0)
    r.face([(x0, d, 0.0), (x1, d, 0.0), (x1, d, z1), (x0, d, z1)], (0, 0, 1, 1), 1)
    back = cm.emissive_backdrop(ctx.name("lobby"), T.img("lobby", T.lobby()), strength=1.4)
    r.make(ctx, "lobby_room", [M["concrete"], back])
    ld = bpy.data.lights.new(ctx.name("lobby_light"), "AREA")
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y = 1.0, 0.2
    ld.energy = 45.0
    ld.color = palette.linear("#d8ecff")
    lo = bpy.data.objects.new(ctx.name("lobby_light"), ld)
    ctx.link(lo)
    lo.location = (xm, 1.0, z1 - 0.05)
    tag(lo, "cpb_module_light", "interior")
    # buzzer panel and the backlit house number
    b = Mesh()
    b.box(5.2, 5.44, -0.04, 0.0, 1.12, 1.6, 0, rects={"front": (0, 0, 1, 1)})
    b.make(ctx, "buzzer", [_panel_mat(ctx, "buzzer", T.buzzer(), 0.4, 0.3)], density=64)
    num = pixel.Canvas(16, 12, "#14365a")
    num.text("17", 3, 3, "#e8f4ff")
    num.rect(0, 0, 16, 12, "#7ab0d8", outline=True)
    n = Mesh()
    n.box(3.28, 3.6, -0.05, 0.0, 2.12, 2.36, 0, rects={"front": (0, 0, 1, 1)})
    n.make(ctx, "house_number", [cm.emissive_backdrop(ctx.name("house_number"), T.img("house_number", num), 3.0)],
           density=64)
    # a worn mat at the door
    mt = Mesh()
    mt.box(x0 + 0.1, x1 - 0.1, -0.75, -0.05, 0.0, 0.012, 0, rects={"top": (0, 0, 1, 1)})
    mt.make(ctx, "lobby_mat", [_panel_mat(ctx, "lobby_mat", T.mat_design(rnd, "WELCOME"[:4]), 0.9)])


def _service_door(ctx, M):
    x0, x1, z0, z1 = UTILITY
    d = Mesh()
    d.box(x0 + 0.04, x1 - 0.04, 0.1, 0.15, z0, z1 - 0.04, 1, rects={"front": (0, 0, 1, 1)}, mats={"front": 0})
    d.box(x0, x0 + 0.04, -0.02, 0.15, z0, z1, 1)
    d.box(x1 - 0.04, x1, -0.02, 0.15, z0, z1, 1)
    d.box(x0, x1, -0.02, 0.15, z1 - 0.04, z1, 1)
    d.box(x1 - 0.16, x1 - 0.1, 0.06, 0.1, 1.0, 1.12, 2)        # hasp and padlock
    d.make(ctx, "service_door", [_panel_mat(ctx, "service_door", T.utility_door(), 0.5, 0.3), M["frame"],
                                 M["steel_grey"]], density=64)


def _side_window(ctx, M, rnd):
    x0, x1, z0, z1 = SIDE_WIN
    w = Mesh()
    w.face([(x0, 0.25, z0), (x1, 0.25, z0), (x1, 0.25, z1), (x0, 0.25, z1)], (0, 0, 1, 1), 1)
    w.box(x0 - 0.05, x1 + 0.05, -0.08, 0.25, z0 - 0.05, z0, 0)
    for k in range(7):
        bx = x0 + 0.07 + k * (x1 - x0 - 0.14) / 6
        w.box(bx - 0.012, bx + 0.012, -0.07, -0.045, z0, z1, 0)
    for z in (z0 + 0.25, z0 + 0.55, z1 - 0.02):
        w.box(x0 - 0.03, x1 + 0.03, -0.075, -0.04, z, z + 0.03, 0)
    glow = cm.emissive_backdrop(ctx.name("side_window"), T.img("side_window", T.window_glow("dim", rnd)), 1.0)
    w.make(ctx, "side_window", [M["frame"], glow], density=64)


def _mailboxes(ctx, M):
    x0, x1, z0, z1 = MAILBOXES
    m = Mesh()
    m.box(x0, x1, -0.24, 0.0, z0, z1, 1, rects={"front": (0, 0, 1, 1)}, mats={"front": 0})
    m.box(x0 - 0.03, x1 + 0.03, -0.28, 0.0, z1, z1 + 0.04, 1)          # drip hood
    # the forced box's door hanging open (column 3, row 3 of the bank)
    cw, rh = (x1 - x0) / 4, (z1 - z0) / 4
    hx0, hz0 = x0 + cw * 2 + 0.03, z0 + rh * 0.5
    m.face([(hx0, -0.245, hz0), (hx0, -0.245 - 0.3, hz0), (hx0, -0.245 - 0.3, hz0 + rh * 0.8),
            (hx0, -0.245, hz0 + rh * 0.8)], None, 1)
    # flyers stuffed in the slots
    for k, (px, pz) in enumerate(((0.3, 3.6), (1.1, 2.6), (3.3, 1.6), (2.4, 3.5))):
        fx, fz = x0 + cw * px, z0 + rh * pz
        m.face([(fx, -0.26, fz), (fx + 0.12, -0.26, fz - 0.01), (fx + 0.12, -0.22, fz + 0.1),
                (fx, -0.22, fz + 0.11)], (0.0, 0.0, 0.2, 0.2), 0)
    m.make(ctx, "mailboxes", [_panel_mat(ctx, "mailboxes", T.mailboxes(), 0.45, 0.4), M["steel_grey"]], density=64)
    # a caged bulb over them, warm against the tube's cold light
    bx, bz = (x0 + x1) / 2, z1 + 0.42
    lens = lens_material(ctx, "mail_bulb", "#ffd29a", "steady", seed=0, strength=8.0)
    b = Mesh()
    b.box(bx - 0.07, bx + 0.07, -0.05, 0.0, bz - 0.07, bz + 0.07, 0)
    b.prism((bx, -0.05, bz), 0.045, 0.09, 6, mat=1, axis=(0, -1, 0))
    for k in range(4):
        a = k * math.pi / 2
        b.tube([(bx + 0.06 * math.cos(a), -0.05, bz + 0.06 * math.sin(a)),
                (bx + 0.06 * math.cos(a), -0.16, bz + 0.06 * math.sin(a))], 0.005, 3, 0)
    b.make(ctx, "mail_bulb", [M["steel_grey"], lens], density=64)
    point_light(ctx, "mail_bulb_light", (bx, -0.3, bz - 0.05), "#ffb36b", 9.0, "steady", seed=0, radius=0.04)


def _tube(ctx, M):
    (x0, x1), y, z = TUBE
    tm = cm.neon_flicker(ctx.name("tube"), TUBE_COLOR, TUBE_SEED, kind="stutter", strength=14.0, off=0.04)
    m = Mesh()
    m.box(x0 - 0.06, x1 + 0.06, y - 0.07, y + 0.07, z + 0.03, z + 0.08, 0)
    m.tube([(x0, y, z), (x1, y, z)], 0.022, 6, 1)
    for x in (x0 - 0.03, x1 + 0.03):
        m.box(x - 0.02, x + 0.02, y - 0.03, y + 0.03, z - 0.03, z + 0.03, 0)
    # the wire looping to the wall
    m.tube([(x1 + 0.06, y, z + 0.06), (x1 + 0.3, y + 0.3, z + 0.02), (x1 + 0.4, -0.02, z + 0.04)], 0.008, 3, 0)
    m.make(ctx, "tube", [M["steel_grey"], tm], density=64)
    ld = bpy.data.lights.new(ctx.name("tube_light"), "AREA")
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y = x1 - x0, 0.06
    ld.energy = 55.0
    ld.color = palette.linear(TUBE_COLOR)
    lo = bpy.data.objects.new(ctx.name("tube_light"), ld)
    ctx.link(lo)
    lo.location = ((x0 + x1) / 2, y, z - 0.04)
    tag(lo, "cpb_module_light", "lamp")
    anim.flicker(ld, "energy", TUBE_SEED, kind="stutter", on=55.0, off=55.0 * 0.04)


def bicycle(m, x_rear, y, frame_mat, dark_mat, basket=False):
    """A low-poly bicycle along +X from x_rear (its rear axle), upright at y, into mesh m."""
    R = 0.32
    rh, fh = Vector((x_rear, y, R)), Vector((x_rear + 1.05, y, R))
    bb = Vector((x_rear + 0.42, y, 0.3))
    seat = Vector((x_rear + 0.3, y, 0.82))
    head_t = Vector((x_rear + 0.9, y, 0.86))
    head_b = Vector((x_rear + 0.93, y, 0.7))
    for c in (rh, fh):
        m.ring(tuple(c), R, "y", 12, 0.022, 3, dark_mat)
        m.ring(tuple(c), 0.05, "y", 6, 0.02, 3, dark_mat)
        for a in range(0, 360, 60):
            r = math.radians(a)
            m.tube([tuple(c), (c.x + math.cos(r) * (R - 0.02), y, c.z + math.sin(r) * (R - 0.02))], 0.004, 3,
                   dark_mat, caps=False)
    for a, b in ((bb, seat), (seat, head_t), (bb, head_b), (bb, rh), (seat, rh), (head_b, fh), (head_t, head_b)):
        m.tube([tuple(a), tuple(b)], 0.018, 4, frame_mat)
    m.tube([tuple(seat), (seat.x - 0.03, y, seat.z + 0.12)], 0.014, 4, dark_mat)
    m.cbox((seat.x - 0.04, y, seat.z + 0.15), (0.24, 0.1, 0.05), dark_mat)
    m.tube([tuple(head_t), (head_t.x - 0.03, y, head_t.z + 0.14)], 0.014, 4, dark_mat)
    m.tube([(head_t.x - 0.08, y - 0.26, head_t.z + 0.16), (head_t.x - 0.03, y, head_t.z + 0.14),
            (head_t.x - 0.08, y + 0.26, head_t.z + 0.16)], 0.012, 4, dark_mat)
    m.prism(tuple(bb), 0.09, 0.02, 8, mat=dark_mat, axis=(0, 1, 0))
    if basket:
        m.cbox((fh.x + 0.05, y, head_t.z + 0.02), (0.3, 0.3, 0.22), dark_mat)


def _bikes(ctx, M):
    rail = Mesh()
    rail.tube([(5.45, -0.14, 0.6), (7.35, -0.14, 0.6)], 0.022, 4, 0)
    for x in (5.5, 6.4, 7.3):
        rail.box(x - 0.025, x + 0.025, -0.16, 0.0, 0.5, 0.7, 0)
    rail.make(ctx, "bike_rail", [M["steel_grey"]], density=64)
    paints = [("#2a6a8a", 0.06, -0.42, 5.75, True), ("#a83a2a", -0.05, -0.85, 5.95, False)]
    for i, (paint, lean, y, xr, basket) in enumerate(paints):
        xf = Matrix.Translation(Vector((0, y, 0))) @ Euler((lean, 0, 0)).to_matrix().to_4x4() @ \
            Matrix.Translation(Vector((0, -y, 0)))
        m = Mesh(xf=xf)
        bicycle(m, xr, y, 0, 1, basket)
        frame = _panel_mat(ctx, "bike_paint%d" % i, T.bike_paint(paint), 0.4, 0.5)
        o = m.make(ctx, "bicycle%d" % i, [frame, M["steel_grey"]], origin=(xr + 0.5, y, 0.0), density=64)
        tag(o, "cpb_prop", "bicycle")


def _under_stair(ctx, M, rnd):
    """Crates, a broken chair and a sack under flight 1, where nobody walks."""
    m = Mesh()
    card = _panel_mat(ctx, "card_under", T.cardboard(rnd), 0.9)
    crates = [((4.55, -2.15, 0.2), (0.5, 0.4, 0.4), 0.1), ((4.6, -2.1, 0.55), (0.4, 0.32, 0.3), -0.2),
              ((5.15, -2.2, 0.17), (0.4, 0.36, 0.34), 0.35)]
    for c, s, rz in crates:
        m.obox(c, s, rot_z=rz, mat=0, rect=(0, 0, 1, 1))
    # a broken chair on its side
    cx, cy = 5.6, -1.95
    m.obox((cx, cy, 0.22), (0.42, 0.04, 0.42), rot_x=1.3, mat=1)
    for dx, dz in ((-0.18, 0.05), (0.18, 0.05)):
        m.tube([(cx + dx, cy - 0.1, dz), (cx + dx, cy + 0.3, dz + 0.1)], 0.015, 4, 1)
    m.make(ctx, "under_stair", [card, M["steel"]], density=64)
