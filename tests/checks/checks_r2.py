"""R2, the building as asked: `cafe-structure`, `cafe-window-warm`, `stair-reaches-galleries`."""
import bpy
import numpy as np

from cpb.core import layout, palette
from cpb_checks import check, failed, module_objects, passed, project, world_faces

GLASS_AREA_MIN = 12.0
INTERIOR_OBJECTS_MIN = 10
WARM_LIGHTS_MIN = 2
WINDOW_BRIGHTER = 1.3
WINDOW_LUM_MIN = 0.05
WINDOW_WARM = 1.15
STEP_GAP_MAX = 0.25
TRANSMISSION_MIN = 0.5
"""A pane's Principled BSDF transmits at least this much (Transmission Weight), unless the
pane's surface is a Glass BSDF (review round 1, item 14: an opaque storefront passed)."""


def _surface_shaders(mat):
    """The shader nodes that feed the material's active output's Surface, through Mix and
    Add Shader nodes."""
    nt = mat.node_tree if mat is not None else None
    if nt is None:
        return []
    outs = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"]
    out = next((n for n in outs if n.is_active_output), outs[0] if outs else None)
    if out is None or not out.inputs["Surface"].is_linked:
        return []
    found, todo, seen = [], [out.inputs["Surface"].links[0].from_node], set()
    while todo:
        n = todo.pop()
        if n.name in seen:
            continue
        seen.add(n.name)
        found.append(n)
        if n.type in ("MIX_SHADER", "ADD_SHADER"):
            todo += [lk.from_node for s in n.inputs if s.type == "SHADER" for lk in s.links]
    return found


def pane_transmits(mat):
    """None when the material is clear glass: its surface reaches a Glass BSDF, or a
    Principled BSDF with an unlinked Transmission Weight of at least TRANSMISSION_MIN, and it
    emits nothing (an Emission node or a Principled emission above 0 would light the pane
    from within, not let the room through). Otherwise why not."""
    if mat is None:
        return "no material"
    shaders = _surface_shaders(mat)
    if not shaders:
        return "%s has no surface shader" % mat.name
    emit = []
    clear = False
    for n in shaders:
        if n.type == "BSDF_GLASS":
            clear = True
        elif n.type == "BSDF_PRINCIPLED":
            tw = n.inputs["Transmission Weight"]
            if not tw.is_linked and tw.default_value >= TRANSMISSION_MIN:
                clear = True
            es, ec = n.inputs["Emission Strength"], n.inputs["Emission Color"]
            if (es.is_linked or es.default_value > 0.0) and (ec.is_linked or max(ec.default_value[:3]) > 0.0):
                emit.append(n.name)
        elif n.type == "EMISSION":
            s = n.inputs["Strength"]
            if s.is_linked or s.default_value > 0.0:
                emit.append(n.name)
    if emit:
        return "%s emits (%s)" % (mat.name, ", ".join(emit))
    if not clear:
        return "%s does not transmit (no Glass BSDF, no Principled transmission of at least %.1f)" % (
            mat.name, TRANSMISSION_MIN)
    return None


@check("cafe-structure", req="R2", needs=("cafe",))
def cafe_structure(env):
    """The café has panes of glass (tagged cpb_glass) facing the street over at least
    GLASS_AREA_MIN m2, each pane's every material clear glass (`pane_transmits`), at least
    INTERIOR_OBJECTS_MIN objects inside its room, a counter (cpb_part=counter), and at least
    WARM_LIGHTS_MIN warm lights inside that light the room: energy above 0, rendered (not
    hide_render) and visible to diffuse and glossy rays (a light with those off lights no
    surface; planted-fault run 2026-12-13)."""
    objs = module_objects("cafe")
    area = 0.0
    opaque = []
    for o in objs:
        if o.get("cpb_glass"):
            area += sum(a for n, c, a in world_faces(o) if n.y <= -0.9)
            mats = [s.material for s in o.material_slots] or [None]
            opaque += ["%s: %s" % (o.name, why) for why in (pane_transmits(m) for m in mats) if why]
    room = layout.CAFE_ROOM
    interior = [o for o in objs if room.contains(tuple(o.matrix_world.translation), 0.05)
                and o.matrix_world.translation.y > layout.FACADE_DEPTH]
    counter = [o for o in objs if o.get("cpb_part") == "counter"]
    warm = [o for o in objs if o.type == "LIGHT" and room.contains(tuple(o.matrix_world.translation), 0.2)
            and o.data.energy > 0 and palette.is_warm(tuple(o.data.color))]
    lights = [o for o in warm if not o.hide_render and o.visible_diffuse and o.visible_glossy]
    issues = []
    if area < GLASS_AREA_MIN:
        issues.append("street-facing glass %.1f m2 < %.0f" % (area, GLASS_AREA_MIN))
    if opaque:
        issues.append("%d panes are not clear glass, e.g. %s" % (len(opaque), opaque[0]))
    if len(interior) < INTERIOR_OBJECTS_MIN:
        issues.append("%d objects inside the room < %d" % (len(interior), INTERIOR_OBJECTS_MIN))
    if not counter:
        issues.append("no counter (cpb_part=counter)")
    if len(lights) < WARM_LIGHTS_MIN:
        issues.append("%d warm lights inside that light surfaces < %d (%d warm, %d of them hidden from render or "
                      "from diffuse/glossy rays)" % (len(lights), WARM_LIGHTS_MIN, len(warm), len(warm) - len(lights)))
    if issues:
        return failed("; ".join(issues))
    return passed("glass %.1f m2, every pane clear glass, %d interior objects, counter, %d warm lights inside that "
                  "render and light diffuse and glossy surfaces" % (area, len(interior), len(lights)))


@check("cafe-window-warm", req="R2", needs=("cafe",), kind="picture")
def cafe_window_warm(env):
    """Through the café camera (cpb_shot=cafe, else the layout's cafe view), the storefront's
    region of the picture is warm (red over blue by WINDOW_WARM) and brighter (by
    WINDOW_BRIGHTER) than the bands of wall to its left, right and below."""
    cam, q = env.shot_camera("cafe", "cafe")
    a = env.render("cafe_window", cam)
    h, w = a.shape[:2]
    sf = layout.STOREFRONT
    corners = [(sf.x0, 0.0, sf.z0), (sf.x1, 0.0, sf.z0), (sf.x1, 0.0, sf.z1), (sf.x0, 0.0, sf.z1)]
    pts = project(cam, corners, (w, h))
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, x1 = int(max(0, min(xs))), int(min(w, max(xs)))
    y0, y1 = int(max(0, min(ys))), int(min(h, max(ys)))
    if x1 - x0 < 8 or y1 - y0 < 8:
        return failed("the storefront is not in the café camera's picture")
    bw, bh = max(2, (x1 - x0) // 6), max(2, (y1 - y0) // 6)
    win = a[y0:y1, x0:x1, :3]
    ring = [a[y0:y1, max(0, x0 - bw):x0, :3], a[y0:y1, x1:min(w, x1 + bw), :3], a[y1:min(h, y1 + bh), x0:x1, :3]]
    ring = np.concatenate([r.reshape(-1, 3) for r in ring if r.size])
    lum = lambda c: c[..., 0] * 0.2126 + c[..., 1] * 0.7152 + c[..., 2] * 0.0722  # noqa: E731
    lw, lr = float(lum(win).mean()), float(lum(ring).mean()) if ring.size else 0.0
    r, b = float(win[..., 0].mean()), float(win[..., 2].mean())
    issues = []
    if lw < WINDOW_LUM_MIN or lw < WINDOW_BRIGHTER * lr:
        issues.append("window luminance %.3f against the wall's %.3f" % (lw, lr))
    if r < WINDOW_WARM * b:
        issues.append("window not warm: red %.3f, blue %.3f" % (r, b))
    if issues:
        return failed("; ".join(issues))
    return passed("window %.3f vs wall %.3f; red %.3f, blue %.3f" % (lw, lr, r, b), [q] if q else [])


def _step_tops(objs):
    tops = []
    for o in objs:
        for n, c, a in world_faces(o):
            if n.z > 0.9 and a > 0.01:
                tops.append((c.z, c.x, c.y))
    return tops


@check("stair-reaches-galleries", req="R2", needs=("stairway",))
def stair_reaches_galleries(env):
    """Treads and landings (cpb_step) climb from the sidewalk to each gallery level with no
    rise over STEP_GAP_MAX, a tread or landing at each gallery's level near it, and at least
    `door_min` apartment doors (cpb_door = level) on each gallery, at its level and in the
    facade."""
    steps = [o for o in bpy.data.objects if o.get("cpb_step")]
    if not steps:
        return failed("no object tagged cpb_step")
    tops = _step_tops(steps)
    issues = []
    for g in layout.GALLERIES:
        zs = sorted({round(z, 3) for z, x, y in tops if z <= g.z + 0.05})
        if not zs or zs[0] > layout.SIDEWALK_Z + STEP_GAP_MAX:
            issues.append("no step near the sidewalk")
            break
        gaps = [(b - a, a) for a, b in zip(zs, zs[1:]) if b - a > STEP_GAP_MAX]
        if gaps:
            issues.append("gallery %d: a rise of %.2f m at z %.2f" % (g.level, gaps[0][0], gaps[0][1]))
        near = [t for t in tops if abs(t[0] - g.z) <= 0.05 and g.x0 - 0.6 <= t[1] <= g.x1 + 0.6
                and g.y0 - 1.6 <= t[2] <= g.y1 + 0.2]
        if not near:
            issues.append("gallery %d: no tread or landing at z %.1f beside it" % (g.level, g.z))
        doors = [o for o in bpy.data.objects if o.get("cpb_door") == g.level]
        ok = [d for d in doors if abs(_bottom(d) - g.z) <= 0.3 and -0.4 <= d.matrix_world.translation.y <= 0.6]
        if len(ok) < g.door_min:
            issues.append("gallery %d: %d doors at its level < %d" % (g.level, len(ok), g.door_min))
    if issues:
        return failed("; ".join(issues))
    return passed("%d tread/landing tops; every gallery reached and has its doors" % len(tops))


def _bottom(o):
    from cpb.core.geom import world_bounds
    return world_bounds(o)[0].z
