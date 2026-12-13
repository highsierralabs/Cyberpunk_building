"""The scene-check framework: a registry of checks over a built, saved .blend, each a case
that passes, fails or skips, and the helpers they share.

A check is a function `fn(env) -> Outcome`, registered with

    @check("cafe-structure", req="R2", needs=("cafe",))
    def cafe_structure(env): ...

needs: modules that must be present (else the case is skipped, saying which). needs_any:
skip only when no module at all is present. kind: "state" (reads the scene's data) or
"picture" (renders). scope: "module" (meaningful with one module built: the per-task
check runs it) or "scene" (only the whole scene: the gate runs it).

A module's test folder contributes checks with a file `tests/<module>/checks_*.py` that
imports this module (`from cpb_checks import check, passed, failed`); the runner finds it.
"""
import os
from dataclasses import dataclass, field

import bpy
import numpy as np
from mathutils import Vector

CHECKS = {}


@dataclass
class Check:
    id: str
    req: str
    fn: object
    needs: tuple = ()
    needs_any: bool = False
    kind: str = "state"
    scope: str = "module"
    doc: str = ""


@dataclass
class Outcome:
    outcome: str
    note: str = ""
    qualifications: list = field(default_factory=list)


def check(cid, req, needs=(), needs_any=False, kind="state", scope="module"):
    """Register a check function under a plain case id."""
    def deco(fn):
        if cid in CHECKS:
            raise ValueError("check %s registered twice" % cid)
        CHECKS[cid] = Check(cid, req, fn, tuple(needs), needs_any, kind, scope, (fn.__doc__ or "").strip())
        return fn
    return deco


def passed(note="", qualifications=()):
    return Outcome("pass", note, list(qualifications))


def failed(note):
    return Outcome("fail", note)


def skipped(note):
    return Outcome("skip", note, [note])


class Env:
    """What a check sees: the repository root, an output folder for pictures, the render
    size and samples, the modules present, the build record, a render cache, and the
    qualifications the environment adds (a CPU fallback)."""

    def __init__(self, root, outdir, res=(480, 270), samples=16):
        from cpb.core import scene as cscene
        self.root = root
        self.outdir = outdir
        self.res = res
        self.samples = samples
        self.info = cscene.build_info(bpy.context.scene)
        self.present = list(self.info.get("present", []))
        self.missing = list(self.info.get("missing", []))
        self.cache = {}
        self.device = None
        self.env_qualifications = []

    # -- pictures
    def ensure_render_setup(self):
        from cpb.core import render
        if self.device is None:
            sc = bpy.context.scene
            info = render.configure(sc, samples=self.samples, resolution=self.res)
            self.device = info["device"]
            if info.get("fallback"):
                self.env_qualifications.append("rendered on the CPU: %s" % info.get("reason", ""))

    def render(self, key, camera, frame=1):
        """Render camera at a frame once per key at the check size (saved as
        <outdir>/<key>.png); return the (h, w, 4) display array, row 0 the top."""
        from cpb.core import render
        if key in self.cache:
            return self.cache[key]
        self.ensure_render_setup()
        path = os.path.join(self.outdir, "%s.png" % key)
        render.render_camera(camera, path, bpy.context.scene, frame=frame)
        bpy.context.scene.frame_set(1)
        arr = read_png(path)
        self.cache[key] = arr
        return arr

    def view_camera(self, view_name):
        """A temporary camera (not tagged, removed at exit) at a layout view."""
        from cpb.core import layout, render
        name = "checks.view_%s" % view_name
        cam = bpy.data.objects.get(name)
        if cam is None:
            cam = render.camera_from_view(name, layout.MODULE_VIEWS[view_name])
        return cam

    def shot_camera(self, shot, fallback_view):
        """The camera tagged cpb_shot == shot, else a temporary camera at the layout view;
        returns (camera, qualification or None)."""
        for o in bpy.data.objects:
            if o.type == "CAMERA" and o.get("cpb_shot") == shot:
                return o, None
        return self.view_camera(fallback_view), "no camera tagged cpb_shot=%s: the layout's %s view was used" % (shot, fallback_view)


# ----------------------------------------------------------------------------- helpers

def read_png(path):
    """A PNG as a float32 array (h, w, 4) in 0..1, row 0 the top, display values."""
    im = bpy.data.images.load(os.path.abspath(path), check_existing=False)
    try:
        w, h = im.size
        a = np.empty(w * h * 4, np.float32)
        im.pixels.foreach_get(a)
        return a.reshape(h, w, 4)[::-1].copy()
    finally:
        bpy.data.images.remove(im)


def luminance(arr):
    """Rec. 709 luma of display values."""
    return arr[..., 0] * 0.2126 + arr[..., 1] * 0.7152 + arr[..., 2] * 0.0722


def module_objects(module):
    col = bpy.data.collections.get("CPB_" + module)
    return list(col.all_objects) if col else []


def world_faces(obj, evaluated=True):
    """[(world normal, world centroid, area)] of an object's (evaluated) mesh faces."""
    out = []
    if obj.type != "MESH":
        return out
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg) if evaluated else obj
    me = ev.to_mesh() if evaluated else obj.data
    try:
        mw = obj.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        for p in me.polygons:
            n = (nm @ p.normal).normalized()
            c = mw @ p.center
            # area in world space
            vs = [mw @ me.vertices[i].co for i in p.vertices]
            a = 0.0
            for k in range(1, len(vs) - 1):
                a += (vs[k] - vs[0]).cross(vs[k + 1] - vs[0]).length / 2
            out.append((n, c, a))
    finally:
        if evaluated:
            ev.to_mesh_clear()
    return out


def world_points(obj, frame):
    """World positions of an object's evaluated vertices (and of its instances' origins)
    at a frame, as an (n, 3) array."""
    sc = bpy.context.scene
    sc.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    pts = []
    if obj.type == "MESH":
        me = ev.to_mesh()
        try:
            co = np.empty(len(me.vertices) * 3, np.float64)
            me.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3)
            mw = np.array(obj.matrix_world)
            pts.append(co @ mw[:3, :3].T + mw[:3, 3])
        finally:
            ev.to_mesh_clear()
    inst = [np.array(i.matrix_world.translation) for i in dg.object_instances
            if i.is_instance and i.parent and i.parent.original == obj]
    if inst:
        pts.append(np.array(inst))
    return np.concatenate(pts) if pts else np.zeros((0, 3))


def project(cam, points, res):
    """Image coordinates (x right, y down, in pixels) of world points through camera."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    out = []
    for p in points:
        v = world_to_camera_view(sc, cam, Vector(p))
        out.append((v.x * res[0], (1.0 - v.y) * res[1], v.z))
    return out


def all_ids_with_animation():
    """Every ID (and embedded node tree) that has animation data, as (label, id) pairs."""
    pools = ("objects", "meshes", "materials", "node_groups", "worlds", "scenes", "cameras", "lights",
             "shape_keys", "textures", "curves", "images", "collections", "particles")
    out = []
    for attr in pools:
        for idb in getattr(bpy.data, attr, []):
            if getattr(idb, "animation_data", None) is not None:
                out.append(("%s %s" % (attr[:-1], idb.name), idb))
            nt = getattr(idb, "node_tree", None)
            if nt is not None and nt.animation_data is not None:
                out.append(("%s %s node tree" % (attr[:-1], idb.name), nt))
    return out


def all_node_trees():
    """Every node tree: materials', worlds', lights' and node groups', as (label, tree)."""
    out = []
    for m in bpy.data.materials:
        if m.node_tree:
            out.append(("material " + m.name, m.node_tree))
    for w in bpy.data.worlds:
        if w.node_tree:
            out.append(("world " + w.name, w.node_tree))
    for l in bpy.data.lights:
        if getattr(l, "node_tree", None):
            out.append(("light " + l.name, l.node_tree))
    for g in bpy.data.node_groups:
        out.append(("node group " + g.name, g))
    return out
