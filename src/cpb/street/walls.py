"""street.walls: the neighbours pressed close on both sides and the dark opposite wall.

Each wall face is a grid of storey-high bays, each bay one quad wearing one of a few bay
pictures (`tex.bay`, `tex.shopfront`): windows dark or lit, a shuttered ground floor with
graffiti. A bay whose rectangle meets a sign slot (T05) wears the 'plain' picture and gets
no detail in front of it. Details are low-poly geometry: drainpipes, air-conditioners,
shutter housings, meter boxes, a door canopy with its lamp, posters, roof tanks.
"""
import math

import bpy

from cpb.core import geom, layout

from . import kit, mats, tex
from .kit import Mesh

D = kit.DENSITY
NL, NR = layout.NEIGHBOURS["left"], layout.NEIGHBOURS["right"]
OW = layout.STREET["opposite_wall"]
SLOTS = kit.slot_boxes()


def _bay_hits_slot(x0, x1, y, z0, z1):
    lo, hi = (min(x0, x1), y - 0.05, z0), (max(x0, x1), y + 0.05, z1)
    return bool(kit.clear_of(lo, hi, SLOTS))


def _bay_mats(ctx, prefix, style, bw, kinds, ground_h, floor_h, seed, words):
    """Materials for a wall: {kind: material}, plus 'ground_<i>' shopfronts."""
    w = int(round(bw * D))
    out = {}
    for i, k in enumerate(kinds):
        out[k] = mats.surf(ctx, "%s_%s" % (prefix, k),
                           (lambda k=k, i=i: tex.bay(style, k, w, int(round(floor_h * D)), seed + i)),
                           roughness=0.82, strength=1.6)
        out[k]["cpb_street_plain"] = (k == "plain")
    for g in range(3):
        out["ground_%d" % g] = mats.surf(
            ctx, "%s_ground_%d" % (prefix, g),
            (lambda g=g: tex.shopfront(style, w, int(round(ground_h * D)), seed + 20 + g,
                                       words=(words[g % len(words)],), shop="shutter")),
            roughness=0.8, strength=1.6)
    out["ground_open"] = mats.surf(ctx, "%s_ground_open" % prefix,
                                   lambda: tex.open_shop(style, w, int(round(ground_h * D)), seed + 25),
                                   roughness=0.6, strength=1.3)
    out["ground_plain"] = mats.surf(ctx, "%s_ground_plain" % prefix,
                                    lambda: tex.bay(style, "plain", w, int(round(ground_h * D)), seed + 30)[0],
                                    roughness=0.82)
    out["ground_plain"]["cpb_street_plain"] = True
    out["parapet"] = mats.surf(ctx, "%s_parapet" % prefix,
                               lambda: tex.bay(style, "plain", w, 48, seed + 40)[0], roughness=0.85)
    return out


def _face(m, x0, x1, y, z0, z1, mat, normal_y=-1):
    """One bay quad in the plane y, facing -Y (normal_y -1) or +Y, fit UVs."""
    if normal_y < 0:
        m.quad([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], mat)
    else:
        m.quad([(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)], mat)


def _wall(ctx, name, x0, x1, y, height, ground_h, floor_h, bw, style, seed, words, normal_y=-1, kinds=None,
          weights=None, open_bays=()):
    """A wall face of bays; returns (Mesh, [(x0, x1, z0, z1, kind)])."""
    rng = ctx.child_rng(name)
    kinds = kinds or ("dark", "warm", "tv", "blinds", "mixed", "boarded", "plain")
    M = _bay_mats(ctx, name, style, bw, kinds, ground_h, floor_h, seed, words)
    choices = [k for k in kinds if k != "plain"]
    weights = weights or {"dark": 5, "warm": 3, "tv": 1, "blinds": 1, "mixed": 1, "boarded": 1}
    pool = [k for k in choices for _ in range(weights.get(k, 1))]
    deck = []
    m = Mesh()
    bays = []
    n = int(round((x1 - x0) / bw))
    levels = [(0.0, ground_h)]
    z = ground_h
    while z + floor_h <= height + 1e-6:
        levels.append((z, z + floor_h))
        z += floor_h
    top = z
    for i in range(n):
        bx0, bx1 = x0 + i * bw, x0 + (i + 1) * bw
        for li, (z0, z1) in enumerate(levels):
            hit = _bay_hits_slot(bx0, bx1, y, z0, z1)
            if li == 0:
                kind = "ground_plain" if hit else ("ground_open" if i in open_bays else "ground_%d" % ((i + seed) % 3))
            else:
                if not deck:  # a shuffled deck keeps the mix at the weights on every wall
                    deck = list(pool)
                    rng.shuffle(deck)
                kind = "plain" if hit else deck.pop()
            _face(m, bx0, bx1, y, z0, z1, M[kind], normal_y)
            bays.append((bx0, bx1, z0, z1, kind))
        if height - top > 0.3:
            _face(m, bx0, bx1, y, top, height, M["parapet"], normal_y)
    return m, bays, M


def _body(m, x0, x1, y_face, depth, height, mat, ends=(True, True)):
    """The wall's top and end faces behind its face (box UVs on a plain picture)."""
    yb = y_face + depth
    lo_y, hi_y = min(y_face, yb), max(y_face, yb)
    m.quad([(x0, lo_y, height), (x1, lo_y, height), (x1, hi_y, height), (x0, hi_y, height)], mat, uv=None)
    if ends[0]:
        m.quad([(x0, hi_y, 0.0), (x0, lo_y, 0.0), (x0, lo_y, height), (x0, hi_y, height)], mat, uv=None)
    if ends[1]:
        m.quad([(x1, lo_y, 0.0), (x1, hi_y, 0.0), (x1, hi_y, height), (x1, lo_y, height)], mat, uv=None)


def _cornice(m, x0, x1, y, z, mat, out=-1):
    m.box_minmax((x0 - 0.05, y + out * 0.25 if out < 0 else y, z - 0.18),
                 (x1 + 0.05, y if out < 0 else y + 0.25, z + 0.06), mat)


def _clear(lo, hi):
    return not kit.clear_of(lo, hi, SLOTS)


def build(ctx):
    metal = mats.surf(ctx, "wall_metal", lambda: tex.paint("#3a3e46", 61, grime=0.35, scratches=10),
                      roughness=0.5, metallic=0.6)
    rust = mats.surf(ctx, "pipe_rust", lambda: tex.paint("#4a3a30", 62, grime=0.4, scratches=4),
                     roughness=0.6, metallic=0.4)
    ac = mats.surf(ctx, "ac_front", lambda: tex.ac_front(63), roughness=0.6, metallic=0.3)
    acb = mats.surf(ctx, "ac_body", lambda: tex.paint("#7e8288", 64, grime=0.3, scratches=3), roughness=0.6)
    post = mats.surf(ctx, "posters", tex.posters, roughness=0.75)
    concrete = mats.surf(ctx, "roof_concrete", lambda: tex.bay("stucco", "plain", 64, 64, 65)[0], roughness=0.9)

    # ---- left neighbour: old dark brick, 3 storeys over a shuttered ground floor
    m, bays, ML = _wall(ctx, "nl", NL.x0, NL.x1, NL.y0, NL.z1, 4.5, 3.0, 4.5, "brick", 100,
                        ("NEKO", "VOID", "R3X", "OHM"))
    _body(m, NL.x0, NL.x1, NL.y0, 2.5, NL.z1, ML["parapet"], ends=(True, False))
    _cornice(m, NL.x0, NL.x1, NL.y0, NL.z1, metal)
    kit.tag(m.emit(ctx, "neighbour_left"), "cpb_part", "neighbour_left")
    d = Mesh()
    _details(ctx, d, bays, NL.y0, -1, metal, rust, ac, acb, post, seed=1)
    _windows3d(ctx, d, bays, NL.y0, -1, metal, concrete, seed=1)
    _doors(ctx, d, bays, NL.y0, -1, metal, "nl")
    _fire_escape(d, NL.x0 + 4.5, NL.x0 + 9.0, NL.y0, [b for b in bays if b[0] == NL.x0 + 4.5], metal)
    kit.emit_split(ctx, d, "nl_details")
    _roof_clutter(ctx, "nl_roof", (-16.0, NL.y0 + 1.6, NL.z1), metal, rust, concrete)

    # ---- right neighbour: grey-green tile, taller, standing forward
    m, bays, MR = _wall(ctx, "nr", NR.x0, NR.x1, NR.y0, NR.z1, 4.5, 3.0, 4.5, "tile", 200,
                        ("ZER0", "MOTH", "DRIFT", "HEX"), open_bays=(0,),
                        # T09 (P-13): more dark windows, so the lit ones stop reading as a grid
                        weights={"dark": 8, "warm": 3, "tv": 1, "blinds": 2, "mixed": 1, "boarded": 1})
    # the return at x 8 (y -0.3 .. 0) and the side above the building's eaves
    side = MR["parapet"]
    m.quad([(NR.x0, NR.y0 + 0.3, 0.0), (NR.x0, NR.y0, 0.0), (NR.x0, NR.y0, NR.z1), (NR.x0, NR.y0 + 0.3, NR.z1)],
           side, uv=None)
    eaves = layout.EAVES_Z + layout.PARAPET_H
    m.quad([(NR.x0, NR.y1, eaves), (NR.x0, NR.y0 + 0.3, eaves), (NR.x0, NR.y0 + 0.3, NR.z1),
            (NR.x0, NR.y1, NR.z1)], side, uv=None)
    _body(m, NR.x0, NR.x1, NR.y0, NR.y1 - NR.y0, NR.z1, MR["parapet"], ends=(False, True))
    _cornice(m, NR.x0, NR.x1, NR.y0, NR.z1, metal)
    kit.tag(m.emit(ctx, "neighbour_right"), "cpb_part", "neighbour_right")
    d = Mesh()
    _details(ctx, d, bays, NR.y0, -1, metal, rust, ac, acb, post, seed=2)
    _windows3d(ctx, d, bays, NR.y0, -1, metal, concrete, seed=2)
    _doors(ctx, d, bays, NR.y0, -1, metal, "nr")
    _balconies(ctx, d, bays, NR.y0, metal, acb, seed=2)
    kit.emit_split(ctx, d, "nr_details")
    _roof_clutter(ctx, "nr_roof", (15.5, NR.y0 + 2.5, NR.z1), metal, rust, concrete)

    # ---- the opposite wall: precast panels, a few lit windows, facing +Y
    m, bays, MO = _wall(ctx, "ow", OW.x0, OW.x1, OW.y1, OW.z1, 4.0, 3.0, 4.0, "panel", 300,
                        ("HEX", "RAT", "GLITCH", "K9"), normal_y=+1,
                        weights={"dark": 9, "warm": 2, "tv": 1, "blinds": 1, "mixed": 0, "boarded": 2})
    _body(m, OW.x0, OW.x1, OW.y1, -1.0, OW.z1, MO["parapet"], ends=(False, False))
    _cornice(m, OW.x0, OW.x1, OW.y1, OW.z1, metal, out=+1)
    kit.tag(m.emit(ctx, "opposite_wall"), "cpb_part", "opposite_wall")
    d = Mesh()
    _details(ctx, d, bays, OW.y1, +1, metal, rust, ac, acb, post, seed=3, sparse=True)
    _windows3d(ctx, d, bays, OW.y1, +1, metal, concrete, seed=3)
    kit.emit_split(ctx, d, "ow_details")


def _details(ctx, m, bays, y, out, metal, rust, ac, acb, post, seed, sparse=False):
    """Drainpipes, air-conditioners under some windows, shutter housings, meters, posters,
    a door canopy, all kept off the sign slots. out: -1 the wall faces -Y, +1 it faces +Y."""
    rng = ctx.child_rng("details_%d" % seed)
    xs = sorted({b[0] for b in bays} | {b[1] for b in bays})
    top = max(b[3] for b in bays)
    # drainpipes at some bay joints
    for i, x in enumerate(xs[1:-1]):
        if i % 2 and not sparse:
            continue
        px = x + 0.25
        yy = y + out * 0.12
        lo, hi = (px - 0.1, yy - 0.1, 0.0), (px + 0.1, yy + 0.1, top + 1.0)
        if not _clear(lo, hi):
            continue
        m.tube([(px, yy, top + 0.9), (px, yy, 0.35), (px, yy + out * 0.25, 0.08)], 0.06, rust, sides=6)
        m.box_minmax((px - 0.18, yy - 0.18, top + 0.85), (px + 0.18, yy + 0.18, top + 1.05), rust)
        for zb in range(2, int(top), 3):
            m.box_minmax((px - 0.09, min(y, yy) - 0.02, zb), (px + 0.09, max(y, yy) + 0.02, zb + 0.06), metal)
    for (x0, x1, z0, z1, kind) in bays:
        if "plain" in kind:
            continue
        w = x1 - x0
        if kind.startswith("ground"):
            # shutter housing over the drawn shutter (tex.shopfront: 8 % .. 70 % of the bay)
            sx0, sx1 = (x0 + 0.08 * w, x0 + 0.70 * w) if out < 0 else (x1 - 0.70 * w, x1 - 0.08 * w)
            zt = z1 - 0.22 * (z1 - z0)
            m.box_minmax((sx0 - 0.05, min(y, y + out * 0.28), zt - 0.02), (sx1 + 0.05, max(y, y + out * 0.28), zt + 0.3),
                         metal)
            if kind == "ground_open":  # the shop window's frame, mullion and sill
                hp = int(round((z1 - z0) * D))  # as tex.open_shop draws it
                sy = int(hp * 0.22)
                wz0, wz1 = z0 + 6 / D, z1 - (sy + int((hp - sy) * 0.3)) / D
                for xx in (sx0, (sx0 + sx1) / 2, sx1):
                    m.box_minmax((xx - 0.04, min(y, y + out * 0.07), wz0), (xx + 0.04, max(y, y + out * 0.07), wz1),
                                 metal)
                m.box_minmax((sx0 - 0.04, min(y, y + out * 0.07), wz1 - 0.04), (sx1 + 0.04, max(y, y + out * 0.07), wz1 + 0.04),
                             metal)
                m.box_minmax((sx0 - 0.06, min(y, y + out * 0.16), wz0 - 0.06), (sx1 + 0.06, max(y, y + out * 0.16), wz0),
                             metal)
            # meter boxes and conduit beside the door
            if rng.random() < 0.7:
                mx = (x0 + 0.86 * w) if out < 0 else (x1 - 0.86 * w)
                for k in range(rng.randint(2, 3)):
                    bz = 1.4 + k * 0.42
                    m.box_minmax((mx - 0.16, min(y, y + out * 0.14), bz), (mx + 0.16, max(y, y + out * 0.14), bz + 0.36),
                                 acb)
                m.tube([(mx, y + out * 0.05, 1.4 + 0.42 * 3), (mx, y + out * 0.05, z1 - 0.2),
                        (mx + 0.8, y + out * 0.05, z1 - 0.2)], 0.025, metal, sides=4)
            # posters pasted beside the shutter
            if not sparse:
                for k in range(rng.randint(1, 3)):
                    pi = rng.randrange(4)
                    pw, ph = 0.5, 1.0
                    cx = (x0 + 0.76 * w + k * 0.12) if out < 0 else (x1 - 0.76 * w - k * 0.12)
                    cz = 1.6 + rng.random() * 0.4
                    uv = ((pi / 4, 0.0), ((pi + 1) / 4, 0.0), ((pi + 1) / 4, 1.0), (pi / 4, 1.0))
                    m.panel((pw, ph), (cx, y + out * (0.01 + 0.004 * k), cz), (0, out, 0), post, uv=uv)
            continue
        # air-conditioners under some windows
        if rng.random() < (0.25 if sparse else 0.45):
            ax = x0 + (0.25 if rng.random() < 0.5 else 0.75) * w
            az = z0 + 0.18
            lo = (ax - 0.45, min(y, y + out * 0.42), az - 0.2)
            hi = (ax + 0.45, max(y, y + out * 0.42), az + 0.6)
            if _clear(lo, hi):
                yc = y + out * 0.2
                m.box((0.8, 0.34, 0.56), (ax, yc, az + 0.28), acb)
                m.panel((0.78, 0.54), (ax, y + out * 0.372, az + 0.28), (0, out, 0), ac)
                for dx in (-0.3, 0.3):
                    m.box((0.04, 0.4, 0.04), (ax + dx, yc, az - 0.02), metal)
                m.tube([(ax + 0.35, y + out * 0.3, az), (ax + 0.35, y + out * 0.3, az - 0.6)], 0.012, rust, sides=4)
        # a satellite dish on a bracket now and then
        if not sparse and rng.random() < 0.18:
            dx = x0 + (0.5 + rng.uniform(-0.08, 0.08)) * w
            dz = z1 - 0.55
            lo, hi = (dx - 0.4, min(y, y + out * 0.7), dz - 0.45), (dx + 0.4, max(y, y + out * 0.7), dz + 0.45)
            if _clear(lo, hi):
                m.box_minmax((dx - 0.03, min(y, y + out * 0.35), dz - 0.03), (dx + 0.03, max(y, y + out * 0.35), dz + 0.03),
                             metal)
                m.prism(0.34, 0.12, (dx, y + out * 0.38, dz), acb, sides=10, radius_top=0.06,
                        rot=(math.radians(-90 + 20) * -out, 0.0, rng.uniform(-0.4, 0.4)))
                m.tube([(dx, y + out * 0.45, dz), (dx, y + out * 0.62, dz + 0.05)], 0.012, metal, sides=3)
    # bundles of wire slung along the face under some floor bands, bay by bay
    if not sparse:
        for (x0, x1, z0, z1, kind) in bays:
            if "plain" in kind or kind.startswith("ground") or rng.random() < 0.45:
                continue
            zc = z1 - 0.12
            for k, (sag, rr) in enumerate(((0.18, 0.018), (0.26, 0.012))):
                p0, p1 = (x0 + 0.05, y + out * (0.06 + 0.03 * k), zc), (x1 - 0.05, y + out * (0.06 + 0.03 * k), zc)
                pts = geom.catenary(p0, p1, sag, segments=8)
                lo = tuple(min(q[i] for q in pts) - rr for i in range(3))
                hi = tuple(max(q[i] for q in pts) + rr for i in range(3))
                if _clear(lo, hi):
                    m.tube(pts, rr, rust if k else metal, sides=3)


def _roof_clutter(ctx, name, base, metal, rust, concrete):
    """A water tank on legs and an antenna mast on a neighbour's roof (seen against the
    sky from the low cameras)."""
    x, y, z = base
    m = Mesh()
    for dx in (-0.6, 0.6):
        for dy in (-0.6, 0.6):
            m.box((0.08, 0.08, 1.2), (x + dx, y + dy, z + 0.6), metal)
    m.box((1.5, 1.5, 0.08), (x, y, z + 1.22), metal)
    m.prism(0.85, 1.6, (x, y, z + 1.26), rust, sides=8, radius_top=0.8)
    m.prism(0.3, 0.2, (x, y, z + 2.86), rust, sides=8, radius_top=0.1)
    ax, ay = x + 2.2, y - 0.4
    m.tube([(ax, ay, z), (ax, ay, z + 4.5)], 0.04, metal, sides=4)
    for k, zz in enumerate((z + 3.2, z + 3.8, z + 4.3)):
        L = 0.9 - k * 0.2
        m.tube([(ax - L, ay, zz), (ax + L, ay, zz)], 0.02, metal, sides=4)
    m.box((1.2, 0.8, 0.6), (x - 1.8, y + 0.2, z + 0.3), concrete)
    o = m.emit(ctx, name)
    return kit.tag(o, "cpb_prop", "roof_clutter")


def _window_rects(x0, x1, z0, z1, out):
    """The two windows `tex.bay` draws in a bay, as (wx0, wx1, wz0, wz1) in metres."""
    w, h = int(round((x1 - x0) * D)), int(round((z1 - z0) * D))
    ww, wh, wy = min(38, w // 3), int(h * 0.5), int(h * 0.22)
    rects = []
    for px in (int(w * 0.25 - ww / 2), int(w * 0.75 - ww / 2)):
        if out < 0:
            a, b = x0 + px / D, x0 + (px + ww) / D
        else:
            a, b = x1 - (px + ww) / D, x1 - px / D
        rects.append((a, b, z1 - (wy + wh) / D, z1 - wy / D))
    return rects


def _windows3d(ctx, m, bays, y, out, metal, sill, seed):
    """Frames, sills and lintels round the drawn windows; security bars or a planter on
    some."""
    rng = ctx.child_rng("windows_%d" % seed)
    leaf = mats.flat(ctx, "leaf", "#1f3a22", roughness=0.8)
    for (x0, x1, z0, z1, kind) in bays:
        if kind.startswith("ground") or "plain" in kind:
            continue
        for (a, b, c, d) in _window_rects(x0, x1, z0, z1, out):
            yo = y + out * 0.03
            m.box_minmax((a - 0.08, min(y, y + out * 0.14), c - 0.09), (b + 0.08, max(y, y + out * 0.14), c - 0.03), sill)
            m.box_minmax((a - 0.05, min(y, yo + out * 0.03), d + 0.01), (b + 0.05, max(y, yo + out * 0.03), d + 0.07),
                         sill)
            for xx in (a - 0.035, b + 0.035):
                m.box_minmax((xx - 0.025, min(y, yo), c - 0.03), (xx + 0.025, max(y, yo), d + 0.01), metal)
            r = rng.random()
            if r < 0.18:
                for k in range(1, 6):
                    xx = a + (b - a) * k / 6
                    m.box_minmax((xx - 0.012, min(y, y + out * 0.1), c - 0.02), (xx + 0.012, max(y, y + out * 0.1), d),
                                 metal)
                m.box_minmax((a - 0.03, min(y, y + out * 0.11), c + 0.25), (b + 0.03, max(y, y + out * 0.11), c + 0.28),
                             metal)
            elif r < 0.32:
                yy = y + out * 0.2
                m.box_minmax((a, min(y, y + out * 0.3), c - 0.03), (b, max(y, y + out * 0.3), c + 0.14), metal)
                for k in range(3):
                    px = a + 0.15 + (b - a - 0.3) * k / 2
                    m.prism(0.1 + 0.03 * rng.random(), 0.18 + 0.1 * rng.random(), (px, yy, c + 0.12), leaf,
                            sides=5, radius_top=0.03)


def _doors(ctx, m, bays, y, out, metal, prefix):
    """A small canopy and a caged lamp over each shopfront's side door (`tex.shopfront`),
    with a dim warm point light."""
    glow = mats.glow(ctx, "door_lamp", "#ffcf8a", 6.0)
    for i, (x0, x1, z0, z1, kind) in enumerate(bays):
        if not kind.startswith("ground_") or kind == "ground_plain":
            continue
        w, h = int(round((x1 - x0) * D)), int(round((z1 - z0) * D))
        sx, sw = int(w * 0.08), int(w * 0.62)
        dx, dw = sx + sw + 8, max(14, int(w * 0.18))
        dy = h - int(h * 0.6)
        cx = x0 + (dx + dw / 2) / D if out < 0 else x1 - (dx + dw / 2) / D
        zt = z1 - dy / D
        cw = dw / D + 0.4
        m.box((cw, 0.6, 0.05), (cx, y + out * 0.3, zt + 0.32), metal, rot=(out * -0.12, 0.0, 0.0))
        for sgn in (-1, 1):
            m.tube([(cx + sgn * cw / 2.2, y, zt + 0.1), (cx + sgn * cw / 2.2, y + out * 0.55, zt + 0.3)], 0.012,
                   metal, sides=3)
        m.box((0.16, 0.12, 0.2), (cx, y + out * 0.08, zt + 0.12), metal)
        m.box((0.1, 0.02, 0.12), (cx, y + out * 0.141, zt + 0.12), glow)
        if kind == "ground_open":
            _shop_light(ctx, prefix, i, x0, x1, z0, z1, y, out)
        if abs(cx) > 22.0:
            continue
        ld = bpy.data.lights.new(ctx.name("%s_door_%d" % (prefix, i)), "POINT")
        ld.energy = 30.0
        ld.color = mats.lin("#ffc890")
        ld.shadow_soft_size = 0.1
        lo = bpy.data.objects.new(ctx.name("%s_door_%d" % (prefix, i)), ld)
        ctx.link(lo)
        lo.location = (cx, y + out * 0.3, zt + 0.08)
        kit.tag(lo, "cpb_module_light", "lamp")


def _balconies(ctx, m, bays, y, metal, clutter, seed):
    """Shallow balconies with railings on some upper bays of the right neighbour."""
    rng = ctx.child_rng("balconies_%d" % seed)
    pot = mats.flat(ctx, "pot", "#6a3a2a", roughness=0.8)
    leaf = mats.flat(ctx, "leaf", "#1f3a22", roughness=0.8)
    for (x0, x1, z0, z1, kind) in bays:
        if kind.startswith("ground") or "plain" in kind or z0 < 7.4 or rng.random() > 0.4:
            continue
        a, b = x0 + 0.5, x1 - 0.5
        lo, hi = (a, y - 0.9, z0 - 0.1), (b, y, z0 + 1.1)
        if not _clear(lo, hi):
            continue
        m.box_minmax((a, y - 0.9, z0 - 0.12), (b, y, z0 + 0.02), metal)
        posts = [a + (b - a) * k / 6 for k in range(7)]
        for px in posts:
            m.box_minmax((px - 0.02, y - 0.88, z0 + 0.02), (px + 0.02, y - 0.84, z0 + 1.0), metal)
        m.tube([(a, y, z0 + 1.0), (a, y - 0.86, z0 + 1.0), (b, y - 0.86, z0 + 1.0), (b, y, z0 + 1.0)], 0.025,
               metal, sides=4)
        m.tube([(a, y - 0.86, z0 + 0.5), (b, y - 0.86, z0 + 0.5)], 0.012, metal, sides=3)
        for k in range(rng.randint(1, 3)):
            px = rng.uniform(a + 0.3, b - 0.3)
            m.prism(0.14, 0.25, (px, y - 0.55, z0 + 0.02), pot, sides=6, radius_top=0.17)
            m.prism(0.2, 0.35, (px, y - 0.55, z0 + 0.27), leaf, sides=5, radius_top=0.04)
        if rng.random() < 0.6:
            m.box((0.5, 0.4, 0.45), (rng.uniform(a + 0.4, b - 0.4), y - 0.3, z0 + 0.25), clutter)


def _fire_escape(m, x0, x1, y, bays, metal):
    """A steel fire escape down one bay of the left neighbour: landings at each upper
    floor joined by ladders, the last one hung short of the sidewalk."""
    floors = sorted({b[2] for b in bays if b[2] > 0.0})
    a, b = x0 + 0.4, x1 - 0.4
    d = 0.95
    for i, z in enumerate(floors):
        zl = z - 0.1
        m.box_minmax((a, y - d, zl - 0.06), (b, y, zl), metal)
        for px in (a, (a + b) / 2, b):
            m.box_minmax((px - 0.02, y - d, zl), (px + 0.02, y - d + 0.04, zl + 0.95), metal)
        m.tube([(a, y, zl + 0.95), (a, y - d, zl + 0.95), (b, y - d, zl + 0.95), (b, y, zl + 0.95)], 0.02,
               metal, sides=4)
        m.tube([(a, y - d, zl + 0.5), (b, y - d, zl + 0.5)], 0.01, metal, sides=3)
        # a ladder from this landing down to the one below (or hung over the street)
        top = zl
        bot = floors[i - 1] - 0.1 if i > 0 else 2.6
        lx = a + 0.5 if i % 2 else b - 0.9
        for sx in (lx, lx + 0.4):
            m.tube([(sx, y - d + 0.25, top), (sx, y - d + 0.25 + (top - bot) * 0.2, bot)], 0.015, metal, sides=3)
        n = int((top - bot) / 0.3)
        for k in range(1, n):
            t = k / n
            zz = top + (bot - top) * t
            yy = y - d + 0.25 + (top - bot) * 0.2 * t
            m.tube([(lx, yy, zz), (lx + 0.4, yy, zz)], 0.01, metal, sides=3)


def _shop_light(ctx, prefix, i, x0, x1, z0, z1, y, out):
    """The open shop's window spills cool light over the sidewalk: a soft area light just
    outside the drawn window, facing the street."""
    w = x1 - x0
    sx0, sx1 = (x0 + 0.08 * w, x0 + 0.70 * w) if out < 0 else (x1 - 0.70 * w, x1 - 0.08 * w)
    ld = bpy.data.lights.new(ctx.name("%s_shop_%d" % (prefix, i)), "AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx1 - sx0
    ld.size_y = 1.6
    ld.energy = 90.0
    ld.color = mats.lin("#d8f0ff")
    lo = bpy.data.objects.new(ctx.name("%s_shop_%d" % (prefix, i)), ld)
    ctx.link(lo)
    lo.location = ((sx0 + sx1) / 2, y + out * 0.15, z0 + 1.6)
    lo.rotation_euler = (math.radians(-90 if out < 0 else 90), 0.0, 0.0)
    kit.tag(lo, "cpb_module_light", "lamp")
    return lo


def neighbour_fill(ctx):
    """T09 (P-13, P-29): a broad, dim, cold light low across the road aimed up the street's
    walls, linked (Cycles light linking, receiver collection CPB_street) to light only this
    module's objects, so the neighbours' walls read faintly beside the building instead of
    dropping into black; the rain and the fog are not lit by it."""
    from cpb.core import palette, render
    ld = bpy.data.lights.new(ctx.name("neighbour_fill"), "AREA")
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y = 34.0, 4.0
    ld.color = palette.linear("#a1b3ff")
    ld.energy = 700.0
    ld.spread = math.radians(70.0)
    lo = bpy.data.objects.new(ctx.name("neighbour_fill"), ld)
    ctx.link(lo)
    lo.location = (0.0, -11.0, 6.0)
    render.look_at(lo, (0.0, 0.0, 12.0))
    lo.visible_volume_scatter = False
    lo.light_linking.receiver_collection = ctx.collection
    kit.tag(lo, "cpb_module_light", "fill")
    return lo
