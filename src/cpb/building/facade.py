"""The envelope and the facade: ground-floor frame, the upper facade with its openings,
belt courses, cornice, side and back walls; window frames, glass, room backdrops,
curtains and blinds, with a few windows animated over the loop."""
from cpb.core import anim, geom, layout as L, materials, scene

from . import plan, rooms, tex
from .clutter import _stain_length, plant_pots
from .mesh import MB, clip_segments, wall

BARRED = ("f1a", "f1c", "f2c", "f3a", "f3c")
"""Windows with security bars."""
FLOWER_BOXES = ("f1b", "f4f", "f5c")
"""Windows with a flower box on the sill."""

CRACKED = ("f1c", "f4f")
"""Windows with a cracked pane taped over."""
POLES = {"f3f": -1.0, "f2c": -1.0}
"""Windows with a laundry pole poking out (direction along x: -1 to the left)."""

FACADE_MATS = {1: ("tile", "panel"), 2: ("tile", "panel"), 3: ("plaster", "panel"), 4: ("plaster", "panel"),
               5: ("plaster", "panel")}


def ground_frame(ctx, S):
    """Corner piers, the middle pier and the slab edge over the café bay (T01's frame)."""
    mb = MB()
    for name, b in L.PIERS.items():
        mb.box(b.x0, b.x1, b.y0, b.y1, b.z0, b.z1, 0)
    pier = mb.emit(ctx, "piers", [S["pier"]])
    mb = MB()  # a kick plate at the foot and a capital under the slab edge, front only
    for name, b in L.PIERS.items():
        mb.box(b.x0, b.x1, b.y0 - 0.04, b.y0, 0.0, 0.32, 0)
        mb.box(b.x0, b.x1, b.y0 - 0.035, b.y0, 3.84, L.SLAB_EDGE.z0, 1)
    mb.emit(ctx, "pier_trim", [S["rusty"], S["slab"]])
    se = L.SLAB_EDGE
    gz = L.GALLERY_ZONE
    mb = MB()
    for x0, x1 in clip_segments(se.x0, se.x1, [(gz.x0, gz.x1)]):
        mb.box(x0, x1, se.y0, se.y1, se.z0, se.z1, 0)
    slab = mb.emit(ctx, "slab_edge", [S["slab"]], z_ref=se.z0)
    # the first-floor slab over the ground floor, behind the facade
    mb = MB()
    mb.box(L.BUILDING.x0 + 0.4, L.BUILDING.x1 - 0.4, L.FACADE_DEPTH, L.BUILDING.y1 - 0.4, se.z0, L.FLOOR_LEVELS[1],
           0)
    mb.emit(ctx, "floor_1_slab", [S["slab"]])
    return pier, slab


def envelope(ctx, S):
    """Side walls, back wall and the upper facade with its openings."""
    B = L.BUILDING
    mb = MB()
    mb.box(B.x0, B.x0 + 0.4, L.FACADE_DEPTH, B.y1, 0.0, B.z1, 0, skip=("bottom",))
    mb.box(B.x1 - 0.4, B.x1, L.FACADE_DEPTH, B.y1, 0.0, B.z1, 0, skip=("bottom",))
    mb.box(B.x0 + 0.4, B.x1 - 0.4, B.y1 - 0.4, B.y1, 0.0, B.z1, 0, skip=("bottom",))
    mb.emit(ctx, "side_walls", [S["side"]])
    plain = plan.plain_rects()
    walls = []
    for f in plan.FLOORS:
        z0, z1 = plan.band(f)
        segs = plan.segments(f)
        if len(segs) == 1:
            split = L.GALLERY_ZONE.x0
            segs = [(segs[0][0], split, (True, False)), (split, segs[0][1], (False, True))]
        else:
            segs = [(a, b, (True, True)) for a, b in segs]
        for i, (sx0, sx1, ends) in enumerate(segs):
            holes = [o.rect for o in plan.OPENINGS if o.floor == f and sx0 < o.x < sx1]
            fills = []
            for (a, b, c, d) in plain:
                if a < sx1 and b > sx0 and c < z1 and d > z0:
                    fills.append((max(a, sx0), min(b, sx1), max(c, z0), min(d, z1)))
            mb = MB()
            wall(mb, sx0, sx1, z0, z1, holes, fills, y0=0.0, depth=L.FACADE_DEPTH, reveal=plan.REVEAL, ends=ends)
            key = FACADE_MATS[f][0 if sx1 <= L.GALLERY_ZONE.x0 + 1e-6 else 1]
            walls.append(mb.emit(ctx, "facade_f%d_%s" % (f, "left" if i == 0 else "right"), [S[key]],
                                 z_ref=L.FLOOR_LEVELS[f]))
    # the painted ghost sign over the hologram's wall, flush in the wall's gap
    for k, (a, b, c, d) in enumerate(plain):
        img = tex.mural(909 + k).to_image(ctx.name("mural_%d" % k))
        mat = materials.pixel_surface(ctx.name("mural_%d" % k), img, roughness=0.9)
        geom.panel(ctx, "mural_%d" % k, (b - a, d - c), ((a + b) / 2, 0.0, (c + d) / 2), (0.0, -1.0, 0.0), mat)
    return walls


def belts_and_cornice(ctx, S):
    """Belt courses at each floor line (broken at doors and plain walls) and the cornice."""
    plain = plan.plain_rects()
    mb = MB()
    for f in (2, 3, 4, 5):
        z = L.FLOOR_LEVELS[f]
        blocked = [(o.x0 - 0.05, o.x1 + 0.05) for o in plan.OPENINGS if o.floor == f and o.kind == "door"]
        blocked += [(a, b) for (a, b, c, d) in plain if c < z + 0.2 and d > z]
        blocked += [(v.x0, v.x1) for v in plan.slot_volumes().values()
                    if v.z0 < z + 0.2 and v.z1 > z and v.y0 < 0.0 and v.y1 > -0.1]
        for sx0, sx1 in plan.segments(f):
            for a, b in clip_segments(sx0, sx1, blocked):
                mb.box(a, b, -0.09, 0.0, z, z + 0.18, 0)
    mb.emit(ctx, "belts", [S["slab"]], z_ref=0.0)
    B = L.BUILDING
    c0 = plan.CORNICE_Z0
    mb = MB()
    mb.box(B.x0 - 0.15, B.x1, -0.22, 0.0, c0, c0 + 0.2, 0)
    mb.box(B.x0 - 0.3, B.x1, -0.5, 0.0, c0 + 0.2, c0 + 0.62, 0)
    mb.box(B.x0 - 0.34, B.x1, -0.56, 0.0, c0 + 0.62, c0 + 0.72, 0)
    mb.emit(ctx, "cornice", [S["cornice"]], z_ref=c0 - 0.06)


def _frames(mb, o, rng):
    """Frame members and sill of one opening into mb (material 0 frame, 1 sill)."""
    g = plan.GLASS_Y
    t, d = 0.06, 0.05
    x0, x1, z0, z1 = o.rect
    mb.box(x0, x0 + t, g - d, g + d, z0, z1, 0)
    mb.box(x1 - t, x1, g - d, g + d, z0, z1, 0)
    mb.box(x0, x1, g - d, g + d, z0, z0 + t, 0)
    mb.box(x0, x1, g - d, g + d, z1 - t, z1, 0)
    if o.kind == "wide":
        for k in (1, 2):
            xm = x0 + (x1 - x0) * k / 3
            mb.box(xm - 0.03, xm + 0.03, g - d, g + d, z0, z1, 0)
        mb.box(x0, x1, g - d, g + d, z1 - 0.45, z1 - 0.41, 0)
    elif o.kind == "door":
        mb.box(x0, x1, g - d, g + d, z0 + 0.95, z0 + 1.02, 0)
    elif o.w >= 1.05:
        xm = (x0 + x1) / 2
        mb.box(xm - 0.03, xm + 0.03, g - d, g + d, z0, z1, 0)
        if rng.random() < 0.5:
            mb.box(x0, x1, g - d, g + d, z1 - 0.4, z1 - 0.36, 0)
    if o.kind != "door":
        mb.box(x0 - 0.08, x1 + 0.08, -0.1, 0.06, z0 - 0.07, z0, 1)
    if o.floor <= 2 and o.kind != "door":
        mb.box(x0 - 0.1, x1 + 0.1, -0.05, 0.0, z1, z1 + 0.14, 1)


def _assign_states(rng):
    """A state for every glazed opening: a fixed mix, shuffled by the seed."""
    glazed = [o for o in plan.OPENINGS if o.glazed]
    mix = (["warm"] * 6 + ["fluoro"] + ["dim"] * 3 + ["tv"] * 4 + ["dark"] * 4 + ["blinds"] * 3 + ["neon"] * 2 + ["grow"]
           + ["switch"])
    mix = (mix + ["warm", "dark"] * 10)[:len(glazed)]
    rng.shuffle(mix)
    states = {o.name: s for o, s in zip(glazed, mix)}
    # two of the television rooms flicker; the rest hold still
    tvs = [n for n, s in states.items() if s == "tv"]
    anim_tv = set(tvs[:2])
    return states, anim_tv


def _tv_pattern(seed):
    """A television's light over the loop: levels held for a few frames each, the last
    hold at the first's level so the seam shows no step."""
    import random
    r = random.Random(seed)
    levels = (0.45, 0.6, 0.8, 1.0, 1.15, 1.3, 0.7)
    out = []
    first = 1.0
    while len(out) < anim.LOOP_FRAMES:
        out.extend([r.choice(levels)] * r.randint(4, 26))
    out = out[:anim.LOOP_FRAMES]
    out[:12] = [first] * 12
    out[-12:] = [first] * 12
    return out


def _fluoro_pattern(seed):
    """A failing tube light: bursts of stutter, steady at the seam."""
    p = anim.flicker_pattern(seed, "stutter", on=1.0, off=0.12)
    p[:10] = [1.0] * 10
    p[-10:] = [1.0] * 10
    return p


def _switch_pattern():
    """A room whose light goes off for a while and comes back, away from the seam."""
    return [1.0 if (i < 96 or i >= 200) else 0.04 for i in range(anim.LOOP_FRAMES)]


def _laundry_pole(ctx, S, o, side):
    """A pole wedged in a window, poking out over the street with washing on hangers."""
    x0 = o.x0 + 0.08 if side < 0 else o.x1 - 0.08
    a = (x0, 0.1, o.z1 - 0.08)
    b = (x0 + side * 0.75, -1.15, o.z1 + 0.12)
    mb = MB()
    mb.tube([a, b], 0.022, 4, 0)
    mb.emit(ctx, "pole_" + o.name, [S["wood"]])
    for k in range(3):
        t = 0.35 + 0.28 * k
        px, py, pz = (a[i] + (b[i] - a[i]) * t for i in range(3))
        nm = ctx.name("wash_%s_%d" % (o.name, k))
        img = tex.laundry(700 + plan.OPENINGS.index(o) * 3 + k, 16, 22).to_image(nm)
        mat = materials.pixel_surface(nm, img, roughness=0.9, alpha=True)
        geom.panel(ctx, "wash_%s_%d" % (o.name, k), (0.42, 0.58), (px, py, pz - 0.3), (0.0, -1.0, 0.0), mat)


def windows(ctx, S):
    """Frames, sills, glass, backdrops, curtains and blinds for every opening."""
    rng = ctx.child_rng("windows")
    states, anim_tv = _assign_states(rng)
    depth = rooms.backdrop_depths()
    frame_keys = ("frame_a", "frame_b", "frame_c")
    made = {"backdrops": [], "animated": []}
    for f in plan.FLOORS:
        fm = MB()
        gm = MB()
        for o in [o for o in plan.OPENINGS if o.floor == f]:
            x0, x1, z0, z1 = o.rect
            if o.kind == "blocked":
                fm.box(x0, x1, 0.08, 0.3, z0, z1, 2)
                fm.box(x0 - 0.08, x1 + 0.08, -0.1, 0.06, z0 - 0.07, z0, 1)
                continue
            if o.kind == "boarded":
                img = tex.plywood(77).to_image(ctx.name("boards"))
                mat = materials.pixel_surface(ctx.name("boards"), img, roughness=0.9)
                geom.panel(ctx, "boards_" + o.name, (o.w + 0.12, o.h + 0.1), (o.x, -0.02, (z0 + z1) / 2),
                           (0.0, -1.0, 0.0), mat)
                fm.box(x0 - 0.08, x1 + 0.08, -0.1, 0.06, z0 - 0.07, z0, 1)
                geom.panel(ctx, "boards_back_" + o.name, (o.w, o.h), (o.x, plan.GLASS_Y, (z0 + z1) / 2),
                           (0.0, -1.0, 0.0), S["black"], uv=None)
                continue
            sub = MB()
            _frames(sub, o, rng)
            fm.merge(sub)
            if o.name in BARRED:
                bars = MB()
                n = max(3, int(o.w / 0.14))
                for k in range(n + 1):
                    x = x0 + 0.04 + (o.w - 0.08) * k / n
                    bars.box(x - 0.012, x + 0.012, -0.13, -0.106, z0 - 0.02, z1 + 0.05, 0)
                for z in (z0 + 0.25, z1 - 0.25):
                    bars.box(x0 - 0.02, x1 + 0.02, -0.14, -0.1, z, z + 0.03, 0)
                for x in (x0 - 0.02, x1 - 0.02):
                    bars.box(x, x + 0.04, -0.14, 0.0, z0 + 0.25, z0 + 0.28, 0)
                bars.emit(ctx, "bars_" + o.name, [S["rusty"]])
            if o.name in FLOWER_BOXES:
                fb = MB()
                fb.box(x0 - 0.02, x1 + 0.02, -0.34, -0.1, z0, z0 + 0.18, 0)
                plant_pots(fb, x0 + 0.05, x1 - 0.05, -0.22, z0 + 0.1, rng, 1, 2, n=max(2, int(o.w / 0.4)))
                fb.emit(ctx, "flowerbox_" + o.name, [S["crate"], S["pot"], S["foliage"]])
            if o.kind != "door":
                ln = min(1.0, _stain_length(x0, x1, z0 - 0.08))
                if ln > 0.25:
                    nm = ctx.name("sill_stain_" + o.name)
                    simg = tex.sill_stain(400 + plan.OPENINGS.index(o)).to_image(nm)
                    smat = materials.pixel_surface(nm, simg, roughness=0.5, alpha=True)
                    geom.panel(ctx, "sill_stain_" + o.name, (o.w + 0.1, ln), (o.x, -0.004, z0 - 0.08 - ln / 2),
                               (0.0, -1.0, 0.0), smat)
            gm.quad([(x0, plan.GLASS_Y, z0), (x1, plan.GLASS_Y, z0), (x1, plan.GLASS_Y, z1),
                     (x0, plan.GLASS_Y, z1)], 0)
            state = states[o.name]
            look = "warm" if state == "switch" else state
            seed = 1000 + plan.OPENINGS.index(o) * 17
            cv = rooms.draw(look, o.w, o.h, o.sill, o.kind, seed)
            pw, ph, win, zb, zt = rooms.canvas_size(o.w, o.h, o.sill, o.kind)
            img = cv.to_image(ctx.name("room_" + o.name))
            strength = rooms.STRENGTH[look]
            mat = materials.emissive_backdrop(ctx.name("room_" + o.name), img, strength)
            base = L.FLOOR_LEVELS[f]
            wdt = o.w + 2 * rooms.MARGIN["side"]
            bd = geom.panel(ctx, "room_" + o.name, (wdt, zt - zb), (o.x, depth[o.name], base + (zb + zt) / 2),
                            (0.0, -1.0, 0.0), mat)
            bd["building_window"] = state
            made["backdrops"].append(bd)
            sock = materials.emission_socket(mat)
            if o.name in anim_tv:
                anim.write_pattern(sock, "default_value", [strength * v for v in _tv_pattern(seed)])
                bd["building_anim"] = "tv_flicker"
                made["animated"].append(bd)
            elif state == "switch":
                anim.write_pattern(sock, "default_value", [strength * v for v in _switch_pattern()])
                bd["building_anim"] = "switch"
                made["animated"].append(bd)
            elif state == "fluoro":
                anim.write_pattern(sock, "default_value", [strength * v for v in _fluoro_pattern(seed)])
                bd["building_anim"] = "fluoro"
                made["animated"].append(bd)
            if o.name in CRACKED:
                nm = ctx.name("crack_" + o.name)
                cimg = tex.cracked_glass(600 + plan.OPENINGS.index(o)).to_image(nm)
                cm = materials.pixel_surface(nm, cimg, roughness=0.4, alpha=True)
                geom.panel(ctx, "crack_" + o.name, (o.w - 0.12, o.h - 0.12), (o.x, plan.GLASS_Y - 0.006, (z0 + z1) / 2),
                           (0.0, -1.0, 0.0), cm)
            if o.name in POLES:
                _laundry_pole(ctx, S, o, POLES[o.name])
            # curtains or blinds just behind the glass
            cw, chh = max(8, int(o.w * 24)), max(8, int(o.h * 24))
            hang = None
            if look == "blinds":
                hang = rooms.blinds(seed + 1, cw, chh)
                k = 0.5
            elif look in ("warm", "dim", "neon", "tv", "dark") and rng.random() < 0.45:
                hang = rooms.curtain(seed + 2, cw, chh, look)
                k = 0.25 if look in ("warm", "dim", "neon") else 0.05
            if hang is not None:
                nm = ctx.name("hang_" + o.name)
                himg = hang.to_image(nm)
                hm = materials.pixel_surface(nm, himg, roughness=0.9, emission_image=himg,
                                             emission_strength=k * strength, alpha=True)
                geom.panel(ctx, "hang_" + o.name, (o.w - 0.1, o.h - 0.1), (o.x, plan.GLASS_Y + 0.12, (z0 + z1) / 2),
                           (0.0, -1.0, 0.0), hm)
        fk = frame_keys[(f + 1) % 3]
        fm.emit(ctx, "frames_f%d" % f, [S[fk], S["sill"], S["brick"]])
        glass = gm.emit(ctx, "glass_f%d" % f, [S["glass"]], uv=None)
        if glass is not None:
            scene.tag(glass, "cpb_glass")
            # the rooms' glow spills out through the panes onto sills, bars and balconies
            if hasattr(glass, "visible_shadow"):
                glass.visible_shadow = False
    return made
