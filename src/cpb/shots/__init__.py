"""shots (T08): the cameras of the stills and the loop.

`build(ctx)` makes, into `CPB_shots`, one camera `shots.<name>` for each entry of `STILLS`
and the loop camera `shots.loop`, each tagged `cpb_shot = "<name>"` (the checks and the
render tools find them by that tag), with its render settings as custom properties:

- `cpb_kind`: "still" or "loop";
- `cpb_res`: [width, height] in pixels;
- `cpb_samples`: Cycles samples (denoised);
- `cpb_note`: what the shot is for.

The loop camera drifts on a slow closed path, keyed with `core.anim` (Bezier keys with the
Cycles modifier and a closing key at frame 289; no driver), so frame 289 renders as frame 1.
The scene camera is set to the hero.

Some cameras stand behind the opposite wall (y < -13) and see past it with their clip
start: the street is 13 m wide, too narrow to frame a 24 m building whole from inside it.
Their clip start puts the first visible plane just in front of the far sidewalk's props, so
nothing is cut in half. Camera rays only: reflections and light still see the wall.
"""
import math

import bpy
from mathutils import Vector

from cpb.core import anim, scene as cscene

STILL_RES = (3840, 2160)
STILL_SAMPLES = 256
"""Planned samples for a 4K still (architecture.md §5); `samples` in a shot overrides."""
LOOP_RES = (1920, 1080)
LOOP_SAMPLES = 64
"""Samples of a loop frame at 1080p, chosen from the timings in plans/T08-shots.md."""
SENSOR_WIDTH = 36.0


class Shot:
    """A camera: location, aim (a target point, or Euler degrees), lens (mm on a 36 mm
    sensor), lens shift (x, y), clip start (m), resolution, samples, note."""

    def __init__(self, name, location, target=None, rotation=None, lens=24.0, shift=(0.0, 0.0), clip=0.1,
                 res=STILL_RES, samples=STILL_SAMPLES, note=""):
        self.name = name
        self.location = tuple(location)
        self.target = tuple(target) if target is not None else None
        self.rotation = tuple(rotation) if rotation is not None else None
        self.lens = float(lens)
        self.shift = tuple(shift)
        self.clip = float(clip)
        self.res = tuple(res)
        self.samples = int(samples)
        self.note = note

    def euler(self):
        """The camera's rotation (radians, XYZ)."""
        if self.rotation is not None:
            return tuple(math.radians(a) for a in self.rotation)
        d = Vector(self.target) - Vector(self.location)
        e = d.to_track_quat("-Z", "Y").to_euler()
        return (e.x, e.y, e.z)


STILLS = (
    Shot("hero", (-1.5, -19.0, 1.8), rotation=(90.0, 0.0, -3.0), lens=14.0, shift=(0.0, 0.19), clip=7.9,
         note="the whole building and its street from across the road, low, verticals kept, the roof mast "
              "and its warning light inside the top edge; behind the opposite wall's plane, clipped past "
              "the far sidewalk"),
    Shot("cafe", (-2.5, -7.0, 2.65), target=(-3.9, 1.5, 1.7), lens=24.0,
         note="the coffee shop's window and its people from the road's edge: the umbrella walker left of "
              "the window customers (P-05), the street hologram's pole and a parked bicycle framing it; "
              "high enough that the awning's lip clears NEKO NOIR's bottom row and the pole's cap sits "
              "above it, and placed so no customer stands behind the pole or in front of the barista "
              "(T09, P-15, P-23, P-24)"),
    Shot("stairway", (-0.8, -9.0, 1.7), target=(4.0, -1.0, 4.0), lens=17.0,
         note="the stair climbing to the right across the stair bay to both galleries and their doors, "
              "from its foot on the sidewalk"),
    Shot("holograms", (-3.0, -20.0, 2.0), target=(-4.3, -1.5, 8.6), lens=30.0, clip=9.6,
         note="a long lens through the rain: the drink-can hologram, the koi over the facade and the "
              "dancer on the left neighbour, stacked; behind the opposite wall's plane, clipped"),
    Shot("street", (-6.5, -8.6, 0.2), target=(2.4, -2.3, 1.5), lens=18.0, shift=(0.0, 0.05),
         note="low across the wet road along the street, the café and the stair receding to the lamp"),
    Shot("roof", (8.0, -11.5, 29.0), target=(0.3, 5.0, 21.0), lens=25.0,
         note="the billboard, water tank and antenna against the sky, from a high window across the street; "
              "high enough to see over the parapet onto the lit deck (T09, P-18, P-22)"),
    Shot("alley", (-7.6, -7.2, 1.3), target=(-12.2, 0.0, 1.1), lens=24.0, shift=(0.0, 0.04),
         note="a side detail: steam from the road vent, the vending machines, scooter, hydrant and news box"),
)

LOOP = Shot("loop", (-1.0, -17.0, 1.9), rotation=(90.0, 0.0, -2.0), lens=19.0, shift=(0.0, 0.17), clip=6.2,
            res=LOOP_RES, samples=LOOP_SAMPLES,
            note="the street at night for the 12 s loop; drifts on a slow ellipse; behind the opposite "
                 "wall's plane, clipped")

LOOP_DRIFT = {"x": 0.9, "y": 0.45, "z": 0.12, "pan_deg": 0.8}
"""The loop camera's drift: half-widths of its ellipse along x (metres, phase 0.25 so frame
1 and frame 145 are at opposite ends) and y, a vertical bob (twice a loop), and a pan of a
fraction of a degree that turns the camera back toward the building as it moves (against
the x drift). Clip plane: the camera's y plus its clip start stays in front of the far
sidewalk's props (y -11.66) at every frame: -17.45 + 6.2 = -11.25 on the axis."""
LOOP_KEYS_PER_CYCLE = 16


def shot_names():
    """The still shots' names, in order."""
    return [s.name for s in STILLS]


def make_camera(ctx, shot, kind):
    """A camera object `shots.<name>` in the module's collection, set from a Shot, tagged
    `cpb_shot` and given its render settings as custom properties."""
    cam = bpy.data.cameras.new(ctx.name(shot.name))
    cam.lens = shot.lens
    cam.sensor_width = SENSOR_WIDTH
    cam.sensor_fit = "HORIZONTAL"
    cam.shift_x, cam.shift_y = shot.shift
    cam.clip_start, cam.clip_end = shot.clip, 400.0
    obj = bpy.data.objects.new(ctx.name(shot.name), cam)
    ctx.link(obj)
    obj.location = shot.location
    obj.rotation_euler = shot.euler()
    cscene.tag(obj, "cpb_shot", shot.name)
    obj["cpb_kind"] = kind
    obj["cpb_res"] = list(shot.res)
    obj["cpb_samples"] = shot.samples
    obj["cpb_note"] = shot.note
    return obj


def animate_loop(obj, shot=LOOP, drift=None):
    """Key the loop camera's drift with core.anim (periodic, closing key at 289)."""
    d = dict(LOOP_DRIFT if drift is None else drift)
    x, y, z = shot.location
    rx, ry, rz = shot.euler()
    k = LOOP_KEYS_PER_CYCLE
    anim.wave(obj, "location", x, d["x"], cycles=1, index=0, phase_offset=0.25, keys_per_cycle=k)
    anim.wave(obj, "location", y, d["y"], cycles=1, index=1, phase_offset=0.0, keys_per_cycle=k)
    anim.wave(obj, "location", z, d["z"], cycles=2, index=2, phase_offset=0.0, keys_per_cycle=k)
    anim.wave(obj, "rotation_euler", rz, math.radians(d["pan_deg"]), cycles=1, index=2, phase_offset=0.25,
              keys_per_cycle=k)
    obj.rotation_euler = (rx, ry, obj.rotation_euler[2])
    return obj


def build(ctx):
    """Every still camera and the loop camera; the scene camera and the scene's resolution
    and samples are the hero's, so rendering the file as delivered gives the hero. The
    scene asks for the GPU (`cycles.device = "GPU"`): a Blender with a compute device in its
    preferences uses it, one without renders on the CPU (observed). Preferences are not
    touched (they are the machine's, set per run by `core.render.configure`)."""
    cams = [make_camera(ctx, s, "still") for s in STILLS]
    loop = make_camera(ctx, LOOP, "loop")
    animate_loop(loop)
    sc = ctx.scene
    sc.camera = cams[0]
    sc.render.resolution_x, sc.render.resolution_y = STILLS[0].res
    sc.render.resolution_percentage = 100
    if hasattr(sc, "cycles"):
        sc.cycles.samples = STILLS[0].samples
        sc.cycles.device = "GPU"
    return cams + [loop]
