"""Render shot cameras of a built .blend (run by tools/render-stills.mjs and render-loop.mjs).

  blender -b -Y <file.blend> --python-exit-code 1 -P tools/render_shots.py -- \
      --out DIR [--shots a,b | --loop] [--frames A-B] [--res WxH] [--samples N] [--format jpg|png]
      [--skip-existing 1]

Finds cameras by their `cpb_shot` tag (see src/cpb/shots). Stills: each named shot (all
stills when --shots is not given) at its own `cpb_res` and `cpb_samples` unless --res or
--samples says otherwise, written as <out>/<shot>.jpg (JPEG quality 95) or .png. Loop: the
`loop` camera at frames A..B, written as <out>/frame_NNNN.png (--skip-existing keeps frames
already there, to resume a long render). Cycles through
`cpb.core.render.configure` (CUDA, or the CPU fallback it prints), denoised,
`use_animated_seed = False`. Prints one line per picture with its time, and the device.
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

import bpy  # noqa: E402

JPEG_QUALITY = 95


def _args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opt = {"out": None, "shots": None, "loop": False, "frames": None, "res": None, "samples": None,
           "format": "jpg", "skip-existing": None}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--loop":
            opt["loop"] = True
            i += 1
        elif a.startswith("--") and a[2:] in opt:
            opt[a[2:]] = argv[i + 1]
            i += 2
        else:
            raise SystemExit("[render] unknown argument %r" % a)
    if not opt["out"]:
        raise SystemExit("[render] --out DIR is required")
    return opt


def shot_cameras():
    """{shot name: camera object} of every camera tagged cpb_shot."""
    return {o["cpb_shot"]: o for o in bpy.data.objects if o.type == "CAMERA" and "cpb_shot" in o.keys()}


def _res(cam, override):
    if override:
        w, h = (int(v) for v in override.lower().split("x"))
        return w, h
    r = cam.get("cpb_res")
    return (int(r[0]), int(r[1])) if r else (1920, 1080)


def _samples(cam, override):
    if override:
        return int(override)
    return int(cam.get("cpb_samples", 64))


def _setup(sc, cam, res, samples):
    from cpb.core import render
    info = render.configure(sc, samples=samples, resolution=res)
    sc.camera = cam
    return info


def _write(sc, path, fmt):
    s = sc.render.image_settings
    if fmt == "jpg":
        s.file_format = "JPEG"
        s.color_mode = "RGB"
        s.quality = JPEG_QUALITY
    else:
        s.file_format = "PNG"
        s.color_mode = "RGB"
        s.color_depth = "8"
        s.compression = 15
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def render_stills(opt):
    sc = bpy.context.scene
    cams = shot_cameras()
    names = [n for n in (opt["shots"].split(",") if opt["shots"] else
                         [n for n, c in cams.items() if c.get("cpb_kind") == "still"]) if n]
    missing = [n for n in names if n not in cams]
    if missing:
        raise SystemExit("[render] no camera tagged cpb_shot=%s (cameras: %s)" % (", ".join(missing), ", ".join(sorted(cams))))
    os.makedirs(opt["out"], exist_ok=True)
    sc.frame_set(1)
    for n in names:
        cam = cams[n]
        res, samples = _res(cam, opt["res"]), _samples(cam, opt["samples"])
        info = _setup(sc, cam, res, samples)
        path = os.path.join(os.path.abspath(opt["out"]), "%s.%s" % (n, opt["format"]))
        t0 = time.time()
        _write(sc, path, opt["format"])
        print("[render] still %s %dx%d samples=%d device=%s seconds=%.1f -> %s"
              % (n, res[0], res[1], samples, info["device"], time.time() - t0, os.path.basename(path)))


def render_loop(opt):
    sc = bpy.context.scene
    cams = shot_cameras()
    if "loop" not in cams:
        raise SystemExit("[render] no camera tagged cpb_shot=loop")
    cam = cams["loop"]
    a, b = (1, 288)
    if opt["frames"]:
        try:
            a, b = (int(v) for v in opt["frames"].split("-"))
        except ValueError:
            raise SystemExit("[render] --frames takes A-B, not %r" % opt["frames"])
        if a > b:
            raise SystemExit("[render] --frames %s is reversed: the first frame must not be after the last" % opt["frames"])
    res, samples = _res(cam, opt["res"]), _samples(cam, opt["samples"])
    info = _setup(sc, cam, res, samples)
    sc.render.use_persistent_data = True
    os.makedirs(opt["out"], exist_ok=True)
    t_all = time.time()
    for f in range(a, b + 1):
        sc.frame_set(f)
        path = os.path.join(os.path.abspath(opt["out"]), "frame_%04d.png" % f)
        if opt["skip-existing"] and os.path.exists(path) and os.path.getsize(path) > 0:
            print("[render] frame %d kept (already rendered)" % f)
            continue
        t0 = time.time()
        _write(sc, path, "png")
        print("[render] frame %d %dx%d samples=%d device=%s seconds=%.1f" % (f, res[0], res[1], samples, info["device"],
                                                                           time.time() - t0))
    n = b - a + 1
    print("[render] loop frames %d-%d: %d frames in %.1f s (%.2f s a frame)" % (a, b, n, time.time() - t_all,
                                                                              (time.time() - t_all) / max(n, 1)))


def main():
    opt = _args()
    if opt["format"] not in ("jpg", "png"):
        raise SystemExit("[render] --format is jpg or png")
    if opt["loop"]:
        render_loop(opt)
    else:
        render_stills(opt)


if __name__ == "__main__":
    main()
