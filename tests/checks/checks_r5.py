"""R5, a dense street with people: `street-dressing`, `figures-placed`."""
import math

import bpy

from cpb.core import layout
from cpb_checks import check, failed, passed

PROP_MIN = {"vending_machine": 1, "bicycle": 2, "bin": 1, "steam_vent": 1}
CABLES_MIN = 3
ANCHOR_XY_MAX = 0.3
ANCHOR_Z_MAX = 0.5
FIGURE_FACES_MIN = 40


@check("street-dressing", req="R5", needs=("street",))
def street_dressing(env):
    """Both neighbours' faces (cpb_part neighbour_left / neighbour_right), at least CABLES_MIN
    overhead cables (cpb_part=cable), and the props of PROP_MIN by kind (cpb_prop), from any
    module."""
    parts = {}
    props = {}
    for o in bpy.data.objects:
        if "cpb_part" in o.keys():
            parts[o["cpb_part"]] = parts.get(o["cpb_part"], 0) + 1
        if "cpb_prop" in o.keys():
            props[o["cpb_prop"]] = props.get(o["cpb_prop"], 0) + 1
    issues = []
    for side in ("neighbour_left", "neighbour_right"):
        if not parts.get(side):
            issues.append("no %s" % side)
    if parts.get("cable", 0) < CABLES_MIN:
        issues.append("%d cables < %d" % (parts.get("cable", 0), CABLES_MIN))
    for kind, n in PROP_MIN.items():
        if props.get(kind, 0) < n:
            issues.append("%d %s < %d" % (props.get(kind, 0), kind, n))
    if issues:
        return failed("; ".join(issues))
    return passed("%d props of %d kinds, %d cables, both neighbours" % (sum(props.values()), len(props), parts["cable"]))


def _faces(o):
    n = len(o.data.polygons) if o.type == "MESH" else 0
    return n + sum(_faces(c) for c in o.children)


@check("figures-placed", req="R5", needs=("figures",))
def figures_placed(env):
    """A figure (root tagged cpb_figure = anchor name) at every FIGURE_ANCHORS anchor, its
    root within ANCHOR_XY_MAX m across and ANCHOR_Z_MAX m up of the anchor, with at least
    FIGURE_FACES_MIN faces in it and its children, and every mesh under the root rendered
    and seen by the camera (not hide_render, visible_camera on; planted-fault run 2026-12-13)."""
    roots = {}
    for o in bpy.data.objects:
        if "cpb_figure" in o.keys():
            roots.setdefault(o["cpb_figure"], []).append(o)
    issues = []
    n_mesh = 0
    for name, cands in roots.items():
        meshes = [c for r in cands for c in r.children_recursive if c.type == "MESH"]
        n_mesh += len(meshes)
        hidden = [c.name for c in meshes if c.hide_render or not c.visible_camera]
        if hidden:
            issues.append("%s: %d of %d meshes hidden from render or camera (e.g. %s)"
                          % (name, len(hidden), len(meshes), hidden[0]))
    for name, a in layout.FIGURE_ANCHORS.items():
        cands = roots.get(name, [])
        if not cands:
            issues.append("no figure at %s" % name)
            continue
        o = cands[0]
        p = o.matrix_world.translation
        dxy = math.hypot(p.x - a.pos[0], p.y - a.pos[1])
        dz = abs(p.z - a.pos[2])
        if dxy > ANCHOR_XY_MAX or dz > ANCHOR_Z_MAX:
            issues.append("%s is %.2f m across, %.2f m up from its anchor" % (name, dxy, dz))
        if _faces(o) < FIGURE_FACES_MIN:
            issues.append("%s has %d faces < %d" % (name, _faces(o), FIGURE_FACES_MIN))
    extra = [k for k in roots if k not in layout.FIGURE_ANCHORS]
    if extra:
        issues.append("figures at unknown anchors: %s" % ", ".join(sorted(extra)))
    if issues:
        return failed("; ".join(issues))
    return passed("%d figures, each at its anchor; %d meshes under them, all rendered and seen by the camera"
                  % (len(layout.FIGURE_ANCHORS), n_mesh))
