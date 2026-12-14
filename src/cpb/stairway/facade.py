"""The facade face behind the galleries (core.layout.GALLERY_ZONE, x 0.3 .. 7.6, z 4.0 .. 10.2):
a wall with openings, three apartments a gallery (a steel door in a frame, set back in its
opening, and a small barred kitchen window lit from inside), door lights, intercoms,
utility meters and a conduit. Every door is closed: nothing is built behind it.
"""
import bpy

from cpb.core import layout as L, materials as cm
from cpb.core.scene import tag

from . import textures as T
from .gallery import kerb_top
from .lights import lens_material, point_light
from .mesh import Mesh

WALL_Y = (0.0, L.FACADE_DEPTH)
DOOR_W, DOOR_H = 0.9, 2.1
FRAME = 0.06
DOOR_Y = 0.10          # the leaf's street face, set back in its opening
WIN_W, WIN_H, WIN_SILL = 0.8, 0.6, 1.15
UNITS = 3
DOOR_IN, WIN_IN = 0.62, 1.80   # door and window centres from the apartment's outer edge
INTERCOM_OFF = 0.61            # intercom centre from the door's centre, on the lock side

# one entry a door: (light colour, light kind) where kind is steady / blink / dead / buzz
DOOR_LIGHTS = {
    "101": ("#ffb36b", "steady"), "102": ("#d8ecff", "buzz"), "103": ("#ffb36b", "blink"),
    "201": ("#ffd29a", "steady"), "202": ("#bfffd8", "steady"), "203": ("#ffb36b", "dead"),
}
AIRCON = ("101", "103", "202")   # apartments with an air-conditioner over the kitchen window
WINDOW_KINDS = {"101": "warm", "102": "blue", "103": "dim", "201": "warm", "202": "warm", "203": "blue"}


def units(g):
    """The apartments of gallery g: [{"number", "door_x" (centre), "win_x", "sill_z", "z0"}]."""
    w = (g.x1 - g.x0) / UNITS
    out = []
    for k in range(UNITS):
        ux0 = g.x0 + w * k
        mirrored = k == 1
        dx = ux0 + w - DOOR_IN if mirrored else ux0 + DOOR_IN
        wx = ux0 + w - WIN_IN if mirrored else ux0 + WIN_IN
        out.append({"number": "%d0%d" % (g.level + 1, k + 1), "door_x": dx, "win_x": wx,
                    "z0": kerb_top(g), "mirrored": mirrored, "unit": (ux0, ux0 + w)})
    return out


def _wall_boxes(x0, x1, z0, z1, holes):
    """Boxes covering the rectangle x0..x1 by z0..z1 less the holes [(x0, x1, z0, z1)]."""
    xs = sorted({x0, x1} | {h[0] for h in holes} | {h[1] for h in holes})
    xs = [x for x in xs if x0 <= x <= x1]
    out = []
    for a, b in zip(xs, xs[1:]):
        if b - a < 1e-6:
            continue
        cut = sorted((h[2], h[3]) for h in holes if h[0] < b - 1e-6 and h[1] > a + 1e-6)
        z = z0
        for c0, c1 in cut:
            if c0 > z + 1e-6:
                out.append((a, b, z, c0))
            z = max(z, c1)
        if z1 > z + 1e-6:
            out.append((a, b, z, z1))
    return out


def wall(ctx, name, x0, x1, z0, z1, holes, material, uv_origin, M):
    """A wall slab in the facade plane (y 0 .. 0.4) with rectangular holes; the holes'
    reveals wear the frame steel's neighbour, the wall's own texture."""
    m = Mesh()
    for a, b, c, d in _wall_boxes(x0, x1, z0, z1, holes):
        m.box(a, b, WALL_Y[0], WALL_Y[1], c, d, 0, skip=("back",))
    return m.make(ctx, name, [material], uv_offset=(-uv_origin[0], 0.0, -uv_origin[1]))


def build(ctx, M):
    """The gallery facade. Returns {"doors": [door objects], "units": {level: units}}."""
    out = {"doors": [], "units": {}, "windows": []}
    rnd = ctx.child_rng("facade")
    zone = L.GALLERY_ZONE
    levels = L.GALLERIES
    for g in levels:
        us = units(g)
        out["units"][g.level] = us
        z_lo = zone.z0 if g.level == 0 else g.z - 0.2
        z_hi = levels[g.level + 1].z - 0.2 if g.level + 1 < len(levels) else zone.z1
        holes = []
        for u in us:
            dx, z0 = u["door_x"], u["z0"]
            holes.append((dx - DOOR_W / 2 - FRAME, dx + DOOR_W / 2 + FRAME, z0, z0 + DOOR_H + FRAME))
            wz = g.z + WIN_SILL
            holes.append((u["win_x"] - WIN_W / 2, u["win_x"] + WIN_W / 2, wz, wz + WIN_H))
        uv0 = (zone.x0, g.z - 0.2)
        rel = [(h[0] - uv0[0], h[1] - uv0[0], h[2] - uv0[1], h[3] - uv0[1]) for h in holes]
        # the floor's mark, stencilled big over a window that has no air-conditioner
        su = next(u for u in us if u["number"] not in AIRCON)
        mark = "%dF" % (g.level + 1)
        tw = 2 * (len(mark) * 6 - 1)
        col = int(round((su["win_x"] - uv0[0]) * 32)) - tw // 2
        row = 96 - int(round((g.z + WIN_SILL + WIN_H + 0.6 - uv0[1]) * 32))
        tex = T.gallery_wall(g.level, rel, stencil=(mark, col, row))
        wmat = cm.pixel_surface(ctx.name("wall_g%d" % g.level), T.img("wall_g%d" % g.level, tex), roughness=0.85)
        wall(ctx, "wall_g%d" % g.level, zone.x0, zone.x1, z_lo, z_hi, holes, wmat, uv0, M)
        for u in us:
            out["doors"].append(_door(ctx, M, g, u, rnd))
            out["windows"].append(_window(ctx, M, g, u, rnd))
        _fittings(ctx, M, g, us, rnd)
    return out


def _door(ctx, M, g, u, rnd):
    num, dx, z0 = u["number"], u["door_x"], u["z0"]
    paint = T.DOOR_PAINTS[rnd.randrange(len(T.DOOR_PAINTS))]
    tex = T.door(num, paint, rnd, stickers=rnd.randint(1, 5), notice=rnd.random() < 0.35, wear=rnd.uniform(0.1, 0.5))
    if u["mirrored"]:
        tex.flip_x()
        # the number reads the right way round: redraw it
        s = num
        from cpb.core import pixel
        tw, th = pixel.text_size(s)
        tex.rect(16 - tw // 2 - 2, 2, tw + 4, th + 2, "#a8862a")
        tex.text(s, 16 - tw // 2, 3, "#1a1206")
    dmat = cm.pixel_surface(ctx.name("door_" + num), T.img("door_" + num, tex), roughness=0.5, metallic=0.3)
    m = Mesh()
    x0, x1 = dx - DOOR_W / 2, dx + DOOR_W / 2
    m.box(x0, x1, DOOR_Y, DOOR_Y + 0.05, z0, z0 + DOOR_H, 1, rects={"front": (0.0, 0.0, 1.0, 1.0)},
          mats={"front": 0})
    # lever handle and peephole, on the street face
    hs = -1 if u["mirrored"] else 1
    hx = dx + hs * (DOOR_W / 2 - 0.14)
    m.box(hx - 0.07 if hs > 0 else hx - 0.03, hx + 0.03 if hs > 0 else hx + 0.07, DOOR_Y - 0.05, DOOR_Y - 0.03,
          z0 + 1.0, z0 + 1.03, 2)
    m.box(hx - 0.015, hx + 0.015, DOOR_Y - 0.04, DOOR_Y, z0 + 0.97, z0 + 1.06, 2)
    m.prism((dx, DOOR_Y, z0 + 1.52), 0.014, 0.015, 6, mat=2, axis=(0, -1, 0))
    o = m.make(ctx, "door_" + num, [dmat, M["door_side"], M["steel_grey"]], origin=(dx, DOOR_Y, z0), density=64)
    tag(o, "cpb_door", g.level)
    o["stairway_door"] = num
    # the frame, proud of the wall
    f = Mesh()
    f.box(x0 - FRAME, x0, -0.03, DOOR_Y + 0.05, z0, z0 + DOOR_H + FRAME, 0)
    f.box(x1, x1 + FRAME, -0.03, DOOR_Y + 0.05, z0, z0 + DOOR_H + FRAME, 0)
    f.box(x0, x1, -0.03, DOOR_Y + 0.05, z0 + DOOR_H, z0 + DOOR_H + FRAME, 0)
    # door light: a bulkhead over the frame, its lens facing down and out
    color, kind = DOOR_LIGHTS.get(num, ("#ffb36b", "steady"))
    lz = z0 + DOOR_H + FRAME + 0.12
    f.box(dx - 0.12, dx + 0.12, -0.12, 0.0, lz, lz + 0.1, 0)
    lens = lens_material(ctx, "door_" + num, color, kind, seed=int(num) * 7)
    f.box(dx - 0.1, dx + 0.1, -0.13, -0.02, lz - 0.02, lz, 1, rects={"bottom": (0, 0, 1, 1), "front": (0, 0, 1, 0.3)})
    f.make(ctx, "doorframe_" + num, [M["frame"], lens], density=64)
    point_light(ctx, "doorlight_" + num, (dx, -0.28, lz - 0.08), color, 14.0 if kind != "dead" else 0.0, kind,
           seed=int(num) * 7)
    # the intercom by the lock side
    ix = dx + hs * INTERCOM_OFF
    imat = cm.pixel_surface(ctx.name("intercom_" + num), T.img("intercom_" + num, T.intercom(rnd)), roughness=0.5)
    im = Mesh()
    im.box(ix - 0.06, ix + 0.06, -0.035, 0.0, z0 + 1.25, z0 + 1.43, 0, rects={"front": (0, 0, 1, 1)})
    im.make(ctx, "intercom_" + num, [imat], density=64)
    return o


def _window(ctx, M, g, u, rnd):
    num, wx = u["number"], u["win_x"]
    wz = g.z + WIN_SILL
    kind = WINDOW_KINDS.get(num, "warm")
    strength = {"warm": 2.2, "blue": 1.6, "dim": 0.8, "dark": 0.3}[kind]
    im = T.img("window_" + num, T.window_glow(kind, rnd))
    gmat = cm.emissive_backdrop(ctx.name("window_" + num), im, strength=strength)
    m = Mesh()
    x0, x1 = wx - WIN_W / 2, wx + WIN_W / 2
    m.face([(x0, 0.22, wz), (x1, 0.22, wz), (x1, 0.22, wz + WIN_H), (x0, 0.22, wz + WIN_H)], (0, 0, 1, 1), 1)
    # sill, frame and bars
    m.box(x0 - 0.05, x1 + 0.05, -0.07, 0.22, wz - 0.05, wz, 0)
    m.box(x0, x1, 0.18, 0.22, wz + WIN_H - 0.04, wz + WIN_H, 0)
    for k in range(5):
        bx = x0 + 0.08 + k * (WIN_W - 0.16) / 4
        m.box(bx - 0.01, bx + 0.01, -0.06, -0.04, wz, wz + WIN_H + 0.04, 0)
    m.box(x0 - 0.03, x1 + 0.03, -0.065, -0.035, wz + 0.25, wz + 0.28, 0)
    m.box(x0 - 0.03, x1 + 0.03, -0.065, -0.035, wz + WIN_H + 0.02, wz + WIN_H + 0.05, 0)
    o = m.make(ctx, "window_" + num, [M["frame"], gmat], density=64)
    return o


def _fittings(ctx, M, g, us, rnd):
    """Utility meters between the apartments, a cable conduit under the ceiling, a pipe."""
    m = Mesh()
    # one meter cabinet a gallery, between the first two apartments' windows (the only
    # boundary with room: the second and third apartments' doors stand close together)
    meters = [us[1]["unit"][0]]
    ceil = g.z + (2.62 if g.level == 0 else 2.6)
    for mx in meters:
        m.box(mx - 0.2, mx + 0.2, -0.16, 0.0, g.z + 1.05, g.z + 1.65, 0,
              rects={"front": (0, 0, 1, 1)})
        m.tube([(mx + 0.12, -0.08, g.z + 1.65), (mx + 0.12, -0.08, ceil)], 0.02, 4, 1)
    m.tube([(L.GALLERY_ZONE.x0 + 0.05, -0.06, ceil), (L.GALLERY_ZONE.x1 - 0.2, -0.06, ceil)], 0.03, 4, 1)
    meter_mat = cm.pixel_surface(ctx.name("meter_g%d" % g.level), T.img("meter_g%d" % g.level, T.meter(rnd)),
                                 roughness=0.5, metallic=0.2)
    # made once: a second `T.img` of the same name would replace the image under the first material
    ac_mat = bpy.data.materials.get(ctx.name("aircon")) or cm.pixel_surface(
        ctx.name("aircon"), T.img("aircon", T.aircon()), roughness=0.5, metallic=0.2)
    for u in us:
        if u["number"] not in AIRCON:
            continue
        ax, az = u["win_x"], g.z + WIN_SILL + WIN_H + 0.2
        m.box(ax - 0.36, ax + 0.36, -0.3, -0.02, az, az + 0.36, 2, rects={"front": (0, 0, 1, 1)},
              mats={"top": 1, "bottom": 1, "left": 1, "right": 1, "back": 1})
        for bx in (ax - 0.3, ax + 0.3):
            m.box(bx - 0.015, bx + 0.015, -0.32, 0.0, az - 0.04, az, 1)
        # the drain hose, hanging loose and dripping on the walkway
        hx = ax + 0.28
        m.tube([(hx, -0.2, az), (hx + 0.03, -0.24, az - 0.15), (hx + 0.01, -0.3, az - 0.42)], 0.012, 4, 1)
    m.make(ctx, "fittings_g%d" % g.level, [meter_mat, M["steel_grey"], ac_mat], density=64)
