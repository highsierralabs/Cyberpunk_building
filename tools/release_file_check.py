"""The release file as the operator opens it (run by tools/release-check.mjs, case release-file).

  blender -b --factory-startup -Y <file.blend> --python-exit-code 1 -P tools/release_file_check.py

Opened without allowing scripts. Prints one line `[release-file] {json}` with: whether
Blender blocked a script, images (count, not packed, without pixels), external paths,
linked libraries, drivers that need Python, the shot cameras found and the ones the source
(`cpb.shots`) names that are missing, the scene camera (and its cpb_shot), and the scene's
render size, percentage and samples (what pressing Render in the opened file gives).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

import bpy  # noqa: E402


def main():
    from cpb import shots
    res = {"autoexec_fail": bool(getattr(bpy.app, "autoexec_fail", False))}
    imgs = [im for im in bpy.data.images if im.type not in {"RENDER_RESULT", "COMPOSITING"}]
    res["images"] = len(imgs)
    res["not_packed"] = [im.name for im in imgs if im.packed_file is None][:10]
    res["no_pixels"] = [im.name for im in imgs if im.packed_file is not None and (0 in tuple(im.size) or not im.has_data)][:10]
    res["external_paths"] = len([p for p in bpy.utils.blend_paths(absolute=False, packed=False, local=False) if p])
    res["libraries"] = len(bpy.data.libraries)
    bad = []
    pools = ("objects", "meshes", "materials", "node_groups", "worlds", "scenes", "cameras", "lights", "shape_keys")
    for attr in pools:
        for idb in getattr(bpy.data, attr):
            for owner in (idb, getattr(idb, "node_tree", None)):
                ad = getattr(owner, "animation_data", None) if owner is not None else None
                if ad is None:
                    continue
                for fc in ad.drivers:
                    if fc.driver.type == "SCRIPTED" and not fc.driver.is_simple_expression:
                        bad.append("%s %s" % (attr[:-1], idb.name))
    res["python_drivers"] = bad[:10]
    cams = {o["cpb_shot"]: o.name for o in bpy.data.objects if o.type == "CAMERA" and "cpb_shot" in o.keys()}
    expected = shots.shot_names() + [shots.LOOP.name]
    res["shots"] = sorted(cams)
    res["missing_shots"] = [n for n in expected if n not in cams]
    sc = bpy.context.scene
    res["scene_camera"] = sc.camera.name if sc.camera else None
    res["scene_camera_shot"] = sc.camera.get("cpb_shot") if sc.camera else None
    r = sc.render
    res["render"] = {"x": r.resolution_x, "y": r.resolution_y, "percentage": r.resolution_percentage,
                     "samples": int(sc.cycles.samples) if hasattr(sc, "cycles") else None}
    print("[release-file] " + json.dumps(res))


main()
