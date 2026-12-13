"""Rebuild the scene inside a running Blender (the operator's live session, through the
Blender MCP's execute_blender_code), from the scripts on disk.

The orchestrator sends this file's text to be exec'd, with the repository's root given one
of three ways (first found wins):

    exec(open(PATH).read(), {"CPB_ROOT": ROOT, "CPB_OPTIONS": {"only": ["cafe"]}})
    a CPB_ROOT environment variable in that Blender
    __file__ (when run as `blender -P scripts/mcp_rebuild.py`)

CPB_OPTIONS (all optional): "only": [modules], "skip": [modules], "view": a
core.layout.MODULE_VIEWS name for a preview camera `preview.camera` (in `CPB_preview`, set
as the scene camera; not part of the delivered build), "frame": the frame to show.

It puts `<root>/src` on sys.path, forgets every loaded `cpb` module so the files are read
again, empties the open scene (objects, collections, materials, images, node groups,
worlds; text blocks are kept), and runs the build there. It does not touch Blender's
preferences (no GPU device change) and does not save the file. It prints the build's lines
and leaves the record in `CPB_REBUILD_RESULT` (a dict) in the exec namespace.
"""
import os
import sys

import bpy


def _root():
    g = globals()
    if g.get("CPB_ROOT"):
        return os.path.abspath(g["CPB_ROOT"])
    if os.environ.get("CPB_ROOT"):
        return os.path.abspath(os.environ["CPB_ROOT"])
    f = g.get("__file__")
    if f:
        return os.path.dirname(os.path.dirname(os.path.abspath(f)))
    raise RuntimeError("mcp_rebuild: give CPB_ROOT (the repository root) in the exec globals")


def rebuild(root, options=None):
    """Reload cpb from root/src and rebuild into the current scene; return the record."""
    options = dict(options or {})
    src = os.path.join(root, "src")
    if src not in sys.path:
        sys.path.insert(0, src)
    for k in [k for k in sys.modules if k == "cpb" or k.startswith("cpb.")]:
        del sys.modules[k]
    from cpb.core import layout, render, runner, scene as cscene
    sc = bpy.context.scene
    cscene.wipe(sc)
    cscene.setup_scene(sc)
    render.configure(sc, samples=64, resolution=(1920, 1080), set_device=False)
    rec = runner.run(sc, only=options.get("only"), skip=options.get("skip"),
                     log=lambda s: print(s.replace("[build]", "[rebuild]")))
    view = options.get("view")
    if view:
        col = cscene.module_collection("preview", sc)
        cam = render.camera_from_view("preview.camera", layout.MODULE_VIEWS[view], col, sc)
        sc.camera = cam
    else:
        shots = [o for o in sc.objects if o.type == "CAMERA" and o.get("cpb_shot") == "hero"]
        if shots:
            sc.camera = shots[0]
    sc.frame_set(int(options.get("frame", 1)))
    print("[rebuild] done: %d objects, present %s, not present %s"
          % (len(sc.objects), ", ".join(rec["present"]) or "none", ", ".join(rec["missing"]) or "none"))
    return rec


CPB_REBUILD_RESULT = rebuild(_root(), globals().get("CPB_OPTIONS"))
