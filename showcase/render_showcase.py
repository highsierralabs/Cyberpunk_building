"""Showcase video (T11): a slow camera move through each of the seven stills, rendered headless.

  blender -b -Y docs/release/cyberpunk_building.blend --python-exit-code 1 \
      -P showcase/render_showcase.py -- --out DIR [--shots a,b] [--res WxH] [--samples N]
      [--step N] [--first N] [--poses 0,0.5,1] [--check] [--skip-existing 1]

One camera, `showcase.cam`, is posed frame by frame from `SHOTS` (no keyframes are written
into the file, and the file is never saved). Each shot is a still's own framing with a
slow move around it: the still's pose falls half way through the move, except the last
shot, which opens on the coffee shop shot's own last second, pose for pose (so the dissolve
between them joins two identical pictures), then pulls back and lands on the hero still
exactly.

Shots overlap by `DISSOLVE` frames on one timeline, so the scene's frame (rain, holograms,
figures) runs on through every dissolve; frames are written as
<out>/<shot>/frame_NNNN.png, NNNN the timeline frame. `--step N` renders every Nth frame
(a preview), `--poses` renders the given fractions of each shot as <out>/<shot>_<i>.png,
`--check` renders nothing and prints each shot's clip range and anything within 0.5 m of
the camera.

A camera behind the far sidewalk (y below -11.36) sees past the opposite wall through its
clip start, as the hero and holograms stills do (src/cpb/shots): the clip start is set on
every frame to just past the farthest point of the wall's face and the far sidewalk's
props that falls inside the frame (the same sample points as tests/shots).
"""
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

import bpy  # noqa: E402
from mathutils import Euler, Vector  # noqa: E402

FPS = 24
DISSOLVE = 24
"""Frames two neighbouring shots overlap (a one-second dissolve)."""
SENSOR_WIDTH = 36.0
FAR_SIDEWALK_PROPS_Y = -11.66
BEHIND_Y = FAR_SIDEWALK_PROPS_Y + 0.3
"""A camera at a lower y than this may have the far side in front of it."""
CLIP_MARGIN = 0.15
CLIP_MIN = 0.1
NEAR = 0.5
"""--check reports geometry nearer the camera than this (metres)."""


def _stills():
    from cpb import shots
    return {s.name: s for s in shots.STILLS}


def smoothstep(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3.0 - 2.0 * x)


def drift(t):
    """Mostly even motion that eases a little at both ends (it runs through the dissolves)."""
    return 0.6 * t + 0.4 * smoothstep(t)


def land(t):
    """Starts gently, travels, and settles to a stop (the last shot)."""
    return smoothstep(max(0.0, t) ** 0.75)


def look(loc, target):
    d = Vector(target) - Vector(loc)
    e = d.to_track_quat("-Z", "Y").to_euler()
    return Vector((e.x, e.y, e.z))


def lerp(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b))


def lens_lerp(a, b, u):
    """Interpolate the field of view (1/lens), not the focal length."""
    return 1.0 / (1.0 / a + (1.0 / b - 1.0 / a) * u)


class Pose:
    def __init__(self, loc, euler, lens, shift):
        self.loc = Vector(loc)
        self.euler = Vector(euler)
        self.lens = float(lens)
        self.shift = tuple(shift)


class ShotMove:
    """A shot: `frames` long, posed by `pose(i)` for i in 0..frames-1."""

    def __init__(self, name, frames, note, pose_fn):
        self.name = name
        self.frames = int(frames)
        self.note = note
        self._pose = pose_fn

    def pose(self, i):
        return self._pose(i / max(1, self.frames - 1))


def _push(still, dist, ease=drift):
    """Dolly along the line of sight from -dist/2 to +dist/2 about the still's place."""
    d = (Vector(still.target) - Vector(still.location)).normalized()

    def f(t):
        u = ease(t)
        loc = Vector(still.location) + d * (dist * (u - 0.5))
        return Pose(loc, still.euler(), still.lens, still.shift)
    return f


def _truck(still, dist, ease=drift):
    """Slide sideways (to the camera's right for dist > 0), keeping the aim's direction."""
    d = Vector(still.target) - Vector(still.location)
    right = Vector((d.y, -d.x, 0.0)).normalized()

    def f(t):
        u = ease(t)
        off = right * (dist * (u - 0.5))
        return Pose(Vector(still.location) + off, still.euler(), still.lens, still.shift)
    return f


def _zoom(still, lens_a, lens_b, tilt_a, tilt_b, ease=drift):
    """Stand still; zoom from lens_a to lens_b while the aim point rises from tilt_a to
    tilt_b metres about the still's target."""
    def f(t):
        u = ease(t)
        tgt = Vector(still.target) + Vector((0.0, 0.0, tilt_a + (tilt_b - tilt_a) * u))
        return Pose(still.location, look(still.location, tgt), lens_lerp(lens_a, lens_b, u), still.shift)
    return f


def _orbit(still, deg_a, deg_b, ease=drift):
    """Circle the still's target about the vertical from deg_a to deg_b (positive turns
    counter-clockwise seen from above), aiming at the target throughout."""
    p = Vector(still.target)
    r = Vector(still.location) - p

    def f(t):
        a = math.radians(deg_a + (deg_b - deg_a) * ease(t))
        c, s = math.cos(a), math.sin(a)
        loc = p + Vector((r.x * c - r.y * s, r.x * s + r.y * c, r.z))
        return Pose(loc, look(loc, p), still.lens, still.shift)
    return f


def _crane(still, rise, advance, aim_rise, ease=drift):
    """Rise by `rise` metres and move `advance` metres toward the target (both centred on
    the still), the aim point rising by `aim_rise`."""
    d = Vector(still.target) - Vector(still.location)
    fwd = Vector((d.x, d.y, 0.0)).normalized()

    def f(t):
        u = ease(t) - 0.5
        loc = Vector(still.location) + Vector((0.0, 0.0, rise * u)) + fwd * (advance * u)
        tgt = Vector(still.target) + Vector((0.0, 0.0, aim_rise * u))
        return Pose(loc, look(loc, tgt), still.lens, still.shift)
    return f


def _pull(lead, lead_frames, end, motion_frames, frames, coast=24.0):
    """The first lead_frames poses are lead(k), k = 0..lead_frames-1; then pull back from
    lead's last pose to the still `end` exactly over motion_frames, and hold on end for the
    rest. While the pull-back gathers speed, lead's own move runs on and slows to a stop
    (time constant `coast` frames), so the camera's speed carries through the join."""
    last = lead_frames - 1
    e1 = Vector(end.euler())

    def f(t):
        i = t * (frames - 1)
        k = int(round(i))
        if k <= last:
            return lead(k)
        s = i - last
        start = lead(last + coast * (1.0 - math.exp(-s / coast)))
        tm = min(1.0, max(0.0, s / max(1, motion_frames - 1)))
        u = land(tm)
        loc = Vector(lerp(start.loc, end.location, u))
        eul = Vector(lerp(start.euler, e1, u))
        shift = lerp(start.shift, end.shift, u)
        return Pose(loc, eul, lens_lerp(start.lens, end.lens, u), shift)
    return f


SHOT_FRAMES = 156
"""6.5 s a shot."""
HERO_LEAD = DISSOLVE
"""The coffee shop shot's last second, under their dissolve."""
HERO_MOTION = 144
"""6 s of pull-back."""
HERO_HOLD_OUT = 138
"""Frames after the pull-back's last travelling frame. With the frame it arrives on, 140
frames (5.83 s) on the hero still; the film's 0.8 s fade-out takes the last of them, so the
scene holds 5 s in full (the operator's direction, 2026-12-14)."""
HERO_FRAMES = HERO_LEAD + HERO_MOTION + HERO_HOLD_OUT
"""12.75 s."""


def shots():
    st = _stills()
    cafe = _orbit(st["cafe"], -4.0, 4.0)

    # The hero shot opens on the coffee-shop shot's last DISSOLVE poses, frame for frame, so
    # their dissolve joins two identical pictures; the pull-back starts where the coffee-shop
    # shot ends. (Starting it at the dissolve's middle left the two shots 10 px and more
    # apart while both were on screen: NEKO NOIR showed twice.)
    def cafe_tail(k):
        return cafe((SHOT_FRAMES - DISSOLVE + k) / (SHOT_FRAMES - 1))
    return [
        ShotMove("alley", SHOT_FRAMES, "push in 1.0 m toward the vending machines through the steam",
                 _push(st["alley"], 1.0)),
        ShotMove("street", SHOT_FRAMES, "low across the wet road, sliding 1.4 m to the right",
                 _truck(st["street"], 1.4)),
        ShotMove("holograms", SHOT_FRAMES, "long lens from behind the far wall: zoom 27 -> 34 mm while tilting up the facade",
                 _zoom(st["holograms"], 27.0, 34.0, -0.6, 0.6)),
        ShotMove("roof", SHOT_FRAMES, "circling left round the roof deck, 10 degrees",
                 _orbit(st["roof"], 5.0, -5.0)),
        ShotMove("stairway", SHOT_FRAMES, "crane up 1.0 m beside the stair, the aim rising to the galleries",
                 _crane(st["stairway"], 1.0, 0.8, 1.2)),
        ShotMove("cafe", SHOT_FRAMES, "circling right round the coffee shop's window, 8 degrees",
                 cafe),
        ShotMove("hero", HERO_FRAMES, "the coffee shop shot's last second, then pull back across the road to the hero, widening 24 -> 14 mm, and hold 5 s",
                 _pull(cafe_tail, HERO_LEAD, st["hero"], HERO_MOTION, HERO_FRAMES)),
    ]


def timeline(moves):
    """[(move, first timeline frame)], frames from 1, each shot starting DISSOLVE frames
    before the one before it ends."""
    out, f = [], 1
    for m in moves:
        out.append((m, f))
        f += m.frames - DISSOLVE
    return out


def _far_side_samples():
    """The sample points of tests/shots (the wall's face at y -12.75, the far sidewalk's
    props from y -13 to -11.66), the wall's face sampled every 0.2 m up to 24 m: a camera
    that tilts up meets the wall between the test's coarser heights (a wedge of wall showed
    at the top of the holograms shot with heights 0, 2, 4, 8 m)."""
    import numpy as np
    pts = []
    for i in range(105):
        x = -26.0 + i * 0.5
        pts += [(x, -12.75, 0.2 * k) for k in range(121)]
        pts += [(x, y, z) for y in (-13.0, -12.3, FAR_SIDEWALK_PROPS_Y) for z in (0.0, 0.9, 1.9)]
    return np.array(pts, dtype=np.float64)


FAR = None


def clip_for(pose, aspect):
    """The clip start for a pose: CLIP_MIN, or past every far-side sample point inside the
    frame for a camera behind the far sidewalk."""
    import numpy as np
    global FAR
    if pose.loc.y >= BEHIND_Y:
        return CLIP_MIN
    if FAR is None:
        FAR = _far_side_samples()
    rot = np.array(Euler(pose.euler, "XYZ").to_matrix())
    q = (FAR - np.array(pose.loc)) @ rot
    depth = -q[:, 2]
    front = depth > 0.0
    if not front.any():
        return CLIP_MIN
    q, depth = q[front], depth[front]
    hw = SENSOR_WIDTH / 2.0 / pose.lens
    hh = hw / aspect
    sx, sy = pose.shift[0] * 2 * hw, pose.shift[1] * 2 * hw
    inside = (np.abs(q[:, 0] / depth - sx) <= hw * 1.02) & (np.abs(q[:, 1] / depth - sy) <= hh * 1.02)
    if not inside.any():
        return CLIP_MIN
    return max(CLIP_MIN, float(depth[inside].max()) + CLIP_MARGIN)


def apply(cam, pose, aspect):
    cam.location = pose.loc
    cam.rotation_euler = Euler(pose.euler, "XYZ")
    cam.data.lens = pose.lens
    cam.data.shift_x, cam.data.shift_y = pose.shift
    cam.data.clip_start = clip_for(pose, aspect)


def make_camera(sc):
    data = bpy.data.cameras.new("showcase.cam")
    data.sensor_width = SENSOR_WIDTH
    data.sensor_fit = "HORIZONTAL"
    data.clip_end = 400.0
    cam = bpy.data.objects.new("showcase.cam", data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return cam


def _args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opt = {"out": None, "shots": None, "res": "1920x1080", "samples": "64", "step": "1", "poses": None,
           "check": False, "skip-existing": None, "first": None}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--check":
            opt["check"] = True
            i += 1
        elif a.startswith("--") and a[2:] in opt:
            opt[a[2:]] = argv[i + 1]
            i += 2
        else:
            raise SystemExit("[showcase] unknown argument %r" % a)
    if not opt["out"] and not opt["check"]:
        raise SystemExit("[showcase] --out DIR is required")
    return opt


def _render(sc, path):
    s = sc.render.image_settings
    s.file_format = "PNG"
    s.color_mode = "RGB"
    s.color_depth = "8"
    s.compression = 15
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def check(sc, cam, plan, aspect):
    dg = bpy.context.evaluated_depsgraph_get()
    dirs = [Vector(d).normalized() for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1),
                                              (1, 1, 1), (1, 1, -1), (1, -1, 1), (1, -1, -1), (-1, 1, 1),
                                              (-1, 1, -1), (-1, -1, 1), (-1, -1, -1))]
    for m, start in plan:
        clips, near = [], {}
        for i in range(0, m.frames, 6):
            pose = m.pose(i)
            clips.append(clip_for(pose, aspect))
            sc.frame_set(start + i)
            for d in dirs:
                hit, loc, _n, _idx, obj, _mx = sc.ray_cast(dg, pose.loc, d, distance=NEAR)
                if hit and obj is not None and not obj.name.startswith(("atmos.rain", "atmos.fog", "atmos.steam")):
                    near[obj.name] = min(near.get(obj.name, 9.0), (loc - pose.loc).length)
        a, b = m.pose(0), m.pose(m.frames - 1)
        print("[showcase] check %-9s frames %d-%d  loc %s -> %s  lens %.1f -> %.1f  clip %.2f..%.2f  near: %s" % (
            m.name, start, start + m.frames - 1, tuple(round(v, 2) for v in a.loc), tuple(round(v, 2) for v in b.loc),
            a.lens, b.lens, min(clips), max(clips),
            ", ".join("%s %.2f m" % kv for kv in sorted(near.items(), key=lambda kv: kv[1])) or "none"))


def main():
    opt = _args()
    sc = bpy.context.scene
    from cpb.core import render
    w, h = (int(v) for v in opt["res"].lower().split("x"))
    info = render.configure(sc, samples=int(opt["samples"]), resolution=(w, h))
    print("[showcase] device %s" % info.get("device"))
    sc.render.use_persistent_data = True
    aspect = w / h
    cam = make_camera(sc)
    moves = shots()
    if opt["shots"]:
        want = [n for n in opt["shots"].split(",") if n]
        bad = [n for n in want if n not in [m.name for m in moves]]
        if bad:
            raise SystemExit("[showcase] no shot %s (shots: %s)" % (", ".join(bad), ", ".join(m.name for m in moves)))
    else:
        want = [m.name for m in moves]
    plan = [(m, s) for m, s in timeline(moves) if m.name in want]
    last = timeline(moves)[-1]
    print("[showcase] timeline: %d frames (%.2f s) over %d shots" % (
        last[1] + last[0].frames - 1, (last[1] + last[0].frames - 1) / FPS, len(moves)))
    if opt["check"]:
        check(sc, cam, plan, aspect)
        return
    out = os.path.abspath(opt["out"])
    os.makedirs(out, exist_ok=True)
    import json
    with open(os.path.join(out, "timeline.json"), "w", newline="\n") as fh:
        json.dump({"fps": FPS, "dissolve": DISSOLVE, "res": [w, h], "samples": int(opt["samples"]),
                   "shots": [{"name": m.name, "start": s, "frames": m.frames, "note": m.note}
                             for m, s in timeline(moves)]}, fh, indent=1)
    t_all, n = time.time(), 0
    if opt["poses"]:
        fracs = [float(v) for v in opt["poses"].split(",")]
        for m, start in plan:
            for k, fr in enumerate(fracs):
                i = min(m.frames - 1, int(round(fr * (m.frames - 1))))
                sc.frame_set(start + i)
                apply(cam, m.pose(i), aspect)
                path = os.path.join(out, "%s_%d.png" % (m.name, k))
                t0 = time.time()
                _render(sc, path)
                n += 1
                print("[showcase] pose %s %.2f frame %d clip %.2f seconds=%.1f" % (
                    m.name, fr, start + i, cam.data.clip_start, time.time() - t0))
    else:
        step = max(1, int(opt["step"]))
        for m, start in plan:
            d = os.path.join(out, m.name)
            os.makedirs(d, exist_ok=True)
            count = min(m.frames, int(opt["first"])) if opt["first"] else m.frames
            for i in range(0, count, step):
                f = start + i
                path = os.path.join(d, "frame_%04d.png" % f)
                if opt["skip-existing"] and os.path.exists(path) and os.path.getsize(path) > 0:
                    continue
                sc.frame_set(f)
                apply(cam, m.pose(i), aspect)
                t0 = time.time()
                _render(sc, path)
                n += 1
                print("[showcase] frame %s %d %dx%d samples=%s clip=%.2f seconds=%.1f" % (
                    m.name, f, w, h, opt["samples"], cam.data.clip_start, time.time() - t0), flush=True)
    dt = time.time() - t_all
    print("[showcase] rendered %d pictures in %.1f s (%.2f s each)" % (n, dt, dt / max(1, n)))


if __name__ == "__main__":
    main()
