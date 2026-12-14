# Cyberpunk Building: architecture

A night street in a rain-soaked cyberpunk city, built in Blender: one apartment building in
its street, with a cozy coffee shop behind large pane windows on the left of its ground floor
and an exterior stairway on the right climbing to galleries of closed apartment doors. Neon
signs and animated hologram advertisements, fog, rain and a wet street make it dark and
brooding; every surface wears low-resolution pixel textures on low-poly forms. The scene is
generated entirely by Python scripts in this repository, built and looked at in the
operator's live Blender through the Blender MCP, and delivered as a `.blend` file, a set of
finished stills and a seamless loop video.

Status: approved by the operator, 2026-12-13, tag cyberpunk-building-design-1, with the
operator's rider applied (R10, phone playback of the loop).

Evidence tags: `[O]` observed in this build on this machine; `[N]` observed in a
neighbouring build on this machine (`banana_animation`, Blender 5.2.2, Cycles); `[W]` from a
web source in `AGENTS.md` Sources; `[I]` inferred, not tested; `[M]` from memory.

## 1. Overview

### What the user gets

- **A Blender scene file** (`cyberpunk_building.blend`) that opens in Blender 5.2 and holds
  the whole night street: the building, its street, its people, its signs, the weather, the
  cameras and the render settings. Rendering any camera gives that shot.
- **The building.** An apartment building of six storeys. Left of the ground floor: a cozy
  coffee shop behind large pane windows, furnished and lit warm inside (counter, espresso
  machine, menu board, pendant lamps, stools and tables, shelves, plants), seen from the
  street. Right: an exterior metal stairway rising from the sidewalk to galleries lined with
  apartment doors (closed; nothing behind them is modelled). Above: windows with glimpses of
  rooms, air-conditioners, pipes, balconies, a cluttered roof with water tanks and antennas.
- **The cyberpunk dressing.** Neon signs on the building and the street, some flickering;
  animated hologram advertisements in the air and on the facade; a dark, brooding night of
  rain, fog, steam and a wet street that mirrors the neon.
- **The street around it.** Sidewalk and a slice of wet street with puddles, the walls of the
  neighbouring buildings, overhead cables, and props: a vending machine, bicycles, bins and
  bags, steam vents, and more.
- **People.** Low-poly figures: a barista and two or three customers in the coffee shop,
  someone on the stairs, a passer-by with an umbrella. Posed, some with a small looping
  motion.
- **The look.** Pixel textures (each surface's texture is a small image drawn without
  smoothing, so its texels show as pixels) on low-poly, faceted geometry.
- **Finished stills.** Six to eight renders from set cameras: a 4K hero shot of the whole
  building, the coffee-shop window, the stairway, the holograms, and more.
- **A seamless loop.** A 10 to 15 second 1080p video: flickering neon, animated holograms,
  rain, a slow camera drift; played on repeat it shows no jump.
- **The loop on a phone.** A phone-ready copy of the loop, in the private repository, that
  plays on the operator's Android phone and shows the seamless repeat without a loop setting.
- **The means to make it again.** The scripts that build the scene and render the stills and
  the loop, in this repository, needing only Blender 5.2 and ffmpeg.

### Requirements

| Id | Requirement (a commitment, in the user's terms) | Verified by (§6) |
|---|---|---|
| R1 | **Opens and renders as delivered.** `cyberpunk_building.blend` opens in Blender 5.2 with no missing files and without having to allow Python scripts; choosing any of its cameras and rendering gives that shot. Unacceptable: pink missing-texture surfaces, a black render, a picture that changes when scripts are allowed | gate, release check |
| R2 | **The building as asked.** A multi-storey apartment building; on the left of its ground floor a cozy coffee shop behind large pane windows, furnished and warmly lit, its interior visible from the street; on the right a stairway rising from the sidewalk to galleries with apartment doors that are closed and not enterable | gate, inspection |
| R3 | **Neon, holograms and a brooding night.** Neon signs and animated hologram advertisements on the building and the street; night, rain, fog and a wet street that reflects the light; the picture dark overall, with neon and warm interior light as its bright accents | gate, inspection |
| R4 | **Pixel textures on low-poly forms.** Surfaces carry low-resolution textures drawn without smoothing, so their texels read as pixels in a close shot; geometry is faceted and simple: no subdivision, no smooth shading | gate, inspection |
| R5 | **A dense street with people.** The building stands in its street (sidewalk, wet street slice, neighbouring walls, overhead cables) dressed with props, at least a vending machine, bicycles, bins and steam vents; and low-poly people: a barista and two or three customers in the coffee shop, someone on the stairs, a passer-by with an umbrella | gate, inspection |
| R6 | **Finished stills.** Six to eight renders from set cameras, among them a 4K hero shot of the whole building, the coffee-shop window, the stairway and the holograms | release check, inspection |
| R7 | **A seamless loop.** A 10 to 15 second 1080p video of the street at night with flickering neon, animated holograms, rain and a slow camera drift, which plays on repeat with no visible jump at the seam. Unacceptable: a pop, a skip or a change of light at the seam; rain or a hologram that stops | gate, release check, inspection |
| R8 | **Rebuildable from this repository.** Its scripts rebuild the `.blend` and render the stills and the loop with Blender 5.2 and ffmpeg alone: no downloaded assets, no paid generators, no outside image files | gate, release check |
| R9 | **Made with the Blender MCP.** The scene is built and looked at in the operator's live Blender through the Blender MCP during the build, and the released file is opened there and every camera looked at before the release | recorded inspection |
| R10 | **Plays on the operator's phone.** A phone-ready copy of the loop video, delivered in the private repository, plays on the operator's Android phone: it starts without stalling, plays smoothly, and runs the loop several times in a row so the seamless repeat shows without a loop setting. Unacceptable: a file the phone will not open, stutter, a visible jump at a repeat | release check, the operator's report |

"Beautiful" is the intent behind all of these, not a requirement a check can decide: it is
judged by eye, in a recorded inspection of every still by the orchestrator and, at the
release, by the operator.

### Non-goals and gaps

Left out (the operator's answers, or the cautious default):

- No background city: no distant towers, no flying traffic, no sky full of signs. The
  opposite side of the street exists only as dark walls with a few lights, so that glass and
  puddles have something to reflect.
- No web viewer, no game-engine export (glTF, FBX), no real-time version.
- No enterable or modelled apartment interiors: apartment doors are closed; upper windows show
  flat backdrops of rooms.
- No rigged or walking characters: figures are posed, with small looping motion at most.
- No downloaded assets, no asset libraries, no paid 3D or image generators (the MCP add-on's
  generators and libraries stay off).
- No real brands, logos or trademarks: every name and advertisement is invented.
- No sound.
- The file is made for Cycles. How it looks in EEVEE or Workbench is not promised.

Known gaps (cannot be verified here, or known to be limited):

- **Beauty** rests on inspection: the orchestrator's recorded look at every still, and the
  operator's at the release.
- **One machine.** Rendered and timed on one RTX 4070 SUPER with CUDA; render times elsewhere
  are unknown. Only Blender 5.2.2 LTS is tried.
- **Phone playback** (R10) cannot be tried on this machine: it rests on the operator's own
  report from their Android phone, handed the release file through the private repository.
  The release check reads the file's encoding; whether it plays well is the operator's word.
  If the operator has not reported by the closeout, R10 is named there as unverified.
- **Seam at full quality.** The seam is measured at low resolution in the gate and on the
  full-quality frames at the release; denoising can differ slightly from frame to frame, so
  "no visible jump" is finally an inspection of the video.
- **Pixel look in the loop** is limited by video compression at 1080p: texels smaller than a
  few screen pixels blur in the MP4.

## 2. Tech stack

Language: Python 3.13 as bundled in Blender (the scene and its checks); JavaScript on Node 24
for the gate and tooling. No package is installed into Blender's Python and no npm package
is used.

| Piece | Choice | Version | Why |
|---|---|---|---|
| 3D application | Blender | 5.2.2 LTS (`blender --version` printed `Blender 5.2.2 LTS`) `[O]` | The brief names the Blender MCP; LTS and already installed |
| Renderer | Cycles on the GPU, CUDA | Blender's | The prototype rendered fog, glass, emission and bloom in 3.3 s at 960x540, 64 samples; EEVEE took 25.2 s for the same scene and drew the café glass opaque `[O]`. OptiX fails to compile on this driver `[N]` |
| Scene code | Python with `bpy`, `bmesh`, `numpy` | Python 3.13.13, numpy 2.3.4 (printed by Blender) `[O]` | Everything is generated: reproducible, reviewable, and the pixel textures are drawn with numpy |
| Live session | Blender MCP (`mcp-for-blender` via `uvx`), its add-on in Blender 5.2 | add-on protocol 19, `up_to_date: true` `[O]` | The brief; used to build and look at the scene in the operator's Blender |
| Video | ffmpeg | 9.0.2 `[O]` | Encodes the loop frames to H.264 MP4; `ffprobe` reads it back |
| Tooling | Node | v24.14.1 `[O]` | The gate, the per-task check, the plan check and the evidence runner; no dependencies |
| Version control | git with the workspace's governance hooks | 2.56.0 `[O]` | The baseline |

Prototype commands and what they printed (scratch, `.tmp/proto/`, 2026-12-13):

```
blender -b --factory-startup -P proto_look.py -- --engine CYCLES --out cycles.png --samples 64
[proto] engine=CYCLES res=960x540 samples=64 seconds=3.3
blender -b --factory-startup -P proto_look.py -- --engine BLENDER_EEVEE --out eevee.png --samples 64
[proto] engine=BLENDER_EEVEE res=960x540 samples=64 seconds=25.2
blender -b --factory-startup -P proto_loop.py -- <dir>        (N = 24 frames, 320x180, 16 samples)
[loop] |f1-f25| mean=0.000071
[loop] |f1-f49| mean=0.000091
[loop] |f1-f13| mean=0.046159
[loop] drivers 0
```

The look prototype's `.blend` was then opened in the live Blender through the MCP and viewed
through its camera with a rendered `look` (16 samples, 1.5 s) `[O]`.

## 3. System design

### The central idea

**One layout, many builders, one scene.** A frozen layout module (`src/cpb/core/layout.py`)
fixes where everything is: the building's footprint and floor levels, the coffee-shop bay,
the stair bay and its galleries, the sign slots, the figure anchors, the street's bands. Each
part of the scene is a Python module with one entry point, `build(ctx)`, that reads the
layout and the shared kit in `core`, and creates its objects in its own collection. A build
script runs the modules in a fixed order into an empty scene and saves the `.blend`. Nothing
is hand-placed in Blender: a change is a change to a script, and the scene is rebuilt.

### Coordinates and massing (starting values; the layout file is the authority)

Metres. X runs along the street, increasing to the right as seen from the street; Y runs
into the building, the facade in the plane `y = 0` and the street at negative Y; Z is up,
with the sidewalk's top at `z = 0`.

- Building: `x` from -8 to 8, `y` from 0 to 12. Ground floor 4.2 m high, five upper floors of
  3.0 m (eaves at 19.2 m), roof clutter above.
- Coffee-shop bay: the ground floor from `x = -8` to `x = 0`, its storefront in the facade
  plane, its room 9 m deep.
- Stair bay: `x` from 0 to 8. Its ground floor holds the residents' entrance (mailboxes, a
  lobby door, bicycle parking). An exterior stair climbs from the sidewalk to a gallery at the
  first floor (`z = 4.2`) and on to a second gallery (`z = 7.2`); the galleries project 1.5 m
  over the sidewalk and carry the apartment doors.
- Sidewalk: `y` from -3.5 to 0. Street: `y` from -11.5 to -3.5, its surface 0.15 m below the
  sidewalk. The opposite side of the street is a dark wall band beyond.
- Neighbours: wall faces beside the building (`x < -8` and `x > 8`).

### Modules

| Module | Builds | Owner |
|---|---|---|
| `core` | The contracts and the shared kit: `layout` (the frame above, slots, anchors), `palette`, `pixel` (a numpy pixel canvas with drawing primitives and a bitmap glyph font, made into packed images with Closest sampling), `materials` (the shared material factory: pixel surface, neon, glass, hologram, metal, wet ground), `geom` (low-poly mesh helpers with world-scaled UVs and flat shading), `anim` (loop timing and periodic keyframe helpers), `scene` (module registry, collections, naming, seeded random), `render` (device and colour setup) | T00 |
| `building` | The envelope above the ground floor and the ground floor's frame: facade with windows and room backdrops, side walls, balconies, air-conditioners, pipes, cornice, roof, water tanks, antennas | T01 |
| `cafe` | Everything in the coffee-shop bay: storefront with large panes and door, awning, its own name sign, the furnished interior and its lights | T02 |
| `stairway` | The stair bay: residents' entrance, the stair, the galleries and railings, the facade face behind the galleries with the apartment doors, door lights, numbers, plants, laundry | T03 |
| `street` | Sidewalk, curb, street with puddles and markings, neighbouring walls, the opposite wall band, overhead cables and poles, street lamp, and the props | T04 |
| `signs` | Neon signs and hologram advertisements in the layout's sign slots, their animation (flicker, sprite-sheet playback, glitch) and their spill lights | T05 |
| `figures` | The low-poly people at the layout's anchors, with small looping motion, and a cat | T06 |
| `atmos` | World, moon and fill light, fog volumes, rain, drips and steam, and the look: view transform, the compositor (bloom, grade, vignette) | T07 |
| `shots` | The cameras for the stills and the loop, the loop camera's drift, and the render and encode pipeline in `tools/` | T08 |

### Dependency rules

- Every module may import `cpb.core`. No module imports another module except through
  `core`. Checked by the gate (`tests/core/test_imports.py` reads every module's imports).
- Only `core` defines shared materials; a module's own materials are named with its prefix.
- Each module writes only into its own collection (`CPB_<module>`), and names its objects,
  materials, images and node groups `<module>.<name>`. The scene checks fail on an object
  outside its module's collection or a name without a prefix.
- Lights belong to what they light: the coffee shop's lamps to `cafe`, a sign's spill light
  to `signs`, the street lamp to `street`, the moon and fill to `atmos`.

### One cycle of a build

1. `src/build.py` starts in an empty scene (`blender -b --factory-startup -P src/build.py`).
2. `core.render` and `core.scene` set units, frame range (the loop), and the collections.
3. Each module in the registry order runs `build(ctx)`: `atmos`, `street`, `building`, `cafe`,
   `stairway`, `signs`, `figures`, `shots`. A module may be left out with `--only` or
   `--skip`, and the build still runs: the dev harness depends on that.
4. Images are packed; the file is saved as `build/cyberpunk_building.blend`.
5. Tools in `tools/` render cameras from that file (headless) and encode the loop.

The same build runs inside the live Blender: `scripts/mcp_rebuild.py` is the code the
orchestrator sends through the MCP's `execute_blender_code`, which reloads `cpb` and runs the
build into the open session for looking and polishing.

### The dev harness

`blender -b --factory-startup -P src/harness.py -- --only cafe --view cafe --out .tmp/T02/x.png`
builds `core`, a neutral stage (ground, dim light, the atmosphere if asked for) and one
module, places a preset camera from the layout's module views, and renders a preview. A task
is seen on its own without any sibling's code.

### Animation without Python

Every animation is periodic over the loop (`core.anim.LOOP_FRAMES`) and needs no Python to
play: keyframes with a Cycles F-modifier, or Geometry Nodes reading the scene time. Drivers
are allowed only when Blender evaluates them as simple expressions (no script execution when
the file is opened). The prototype showed the method `[O]`: frame 25 of a 24-frame loop
rendered as frame 1 (mean difference 0.000071) while frame 13 differed (0.046).

## 4. Contracts

Frozen when T00 is done; changed afterwards only by a contract change request (`AGENTS.md`,
"Plan files").

| File | Shape |
|---|---|
| `src/cpb/core/layout.py` | Constants and frozen dataclasses: the building box, floor levels, the bays (each an axis-aligned box), the gallery levels and depths, the stair's start and end points, the street bands, `SIGN_SLOTS` (name to a rectangle with an anchor point, a facing normal and a size), `FIGURE_ANCHORS` (name to a position, a heading and a pose name), `MODULE_VIEWS` (name to a camera position, target and lens for the harness) |
| `src/cpb/core/palette.py` | Named colours (sRGB hex and linear tuples): the night base, neon set, warm interior, concrete, metal, skin and cloth ranges |
| `src/cpb/core/pixel.py` | `Canvas(w, h)`: numpy RGBA drawing (fill, rect, line, noise, dither, stamp, text with the bitmap font) and `to_image(name)`, which makes a packed image; every texture node made by the kit uses Closest interpolation. The texel density constant |
| `src/cpb/core/materials.py` | Get-or-create factories: `pixel_surface`, `neon`, `glass`, `hologram` (a sprite sheet played by a keyframed frame index), `metal`, `wet_ground`, `emissive_backdrop` |
| `src/cpb/core/geom.py` | Low-poly mesh builders that return objects already linked into a given collection: boxes, prisms, extruded polygons, tubes along polylines, panels; world-scaled box UVs at the texel density; flat shading |
| `src/cpb/core/anim.py` | `FPS`, `LOOP_FRAMES`, `phase(frame)`, periodic keyframe writers (stepped and smooth, with the Cycles modifier), seeded flicker patterns, and a reader for an ID's F-curves under Blender 5's layered actions |
| `src/cpb/core/scene.py` | `MODULES` (the registry and its order), `Ctx` (the scene, the module's collection, its seeded random, its name prefix), `module_collection(name)` |
| `src/cpb/core/render.py` | `configure(scene, engine, samples, resolution)`: Cycles, GPU via CUDA with a CPU fallback that says so, colour management |
| `tests/run_tests.py` | The in-Blender test runner: discovers `tests/<module>/test_*.py`, runs `test_*` functions, writes a JSON result |
| `tests/checks/` | Scene checks over a built `.blend`, by name, each reporting a case (the cases are listed in §6) |

## 5. Quality and budgets

Starting values: the build may move any of them, with a decision-log entry.

| Area | Target |
|---|---|
| Texel density | about 32 texels per metre on architecture (16 to 64 allowed); props and signs may use their own |
| Texture size | at most 256 px a side; sprite sheets at most 2048 x 256; every image node Closest |
| Low poly | no Subdivision or Multiresolution modifier; no smooth-shaded face; at most 3,000 faces an object; at most 400,000 evaluated faces in the scene, rain and other instancers aside |
| Stills | 3840 x 2160, Cycles 256 samples with denoising, at most 6 minutes each on this machine |
| Loop | 1920 x 1080, 24 fps, 288 frames (12 s), at most 60 s a frame, H.264 `yuv420p` |
| Phone copy | the same frames, the loop played five times (60 s), H.264 Main profile, level at most 4.1, `yuv420p`, `+faststart`, at most 50 MB, no audio track |
| Seam | mean absolute difference between frame 289 and frame 1 at most 0.002 (0-1 scale) at gate resolution; frame 145 against frame 1 at least ten times that |
| Darkness | hero shot: median luminance at most 0.12; at least 1% of pixels bright and saturated (the neon) |
| Build | a full headless build in at most 3 minutes |
| Files | `.blend` at most 60 MB; each still at most 12 MB (JPEG quality 95); the loop at most 60 MB |
| Gate | at most 10 minutes on this machine |

## 6. Verification

The checks read four kinds of thing: the program's state (the scene's data in a built
`.blend`), pictures (renders of that file, read back as pixels), files (the release files'
bytes, sizes, dimensions, durations), and a person's eyes (a recorded inspection). Each row
says which, and what it leaves unshown.

| Req | Check | Reads | Environment | Leaves unshown | Evidence (harness) |
|---|---|---|---|---|---|
| R1 | `file-reopens`: a fresh Blender process opens the built `.blend` without allowing scripts, finds no missing or unpacked image and no driver that needs Python; `cameras-render`: renders every camera at 480x270, 16 samples; each picture is not black and differs from the others | state; pictures | headless Blender 5.2.2, CUDA | how it looks; the GUI path (covered by R9's look in the live Blender) | gate case, receipt |
| R2 | `cafe-structure` (panes of glass facing the street over a stated area, interior objects, warm lights), `cafe-window-warm` (the café camera's window region is warm and brighter than the wall around it), `stair-reaches-galleries` (steps ascend from the sidewalk to each gallery level; doors on each gallery) | state; pictures | headless | whether it is cozy: inspection of the café still | gate cases, receipt; coziness by inspection |
| R3 | `neon-present` (emissive sign objects in at least N slots), `holo-animated` (each hologram's frame index differs between two frames), `atmosphere-present` (fog volume, rain geometry with periodic motion, wet ground material), `dark-with-accents` (hero render at gate size: median luminance and bright-saturated share inside the §5 targets) | state; pictures | headless | mood: inspection of the stills | gate cases, receipt |
| R4 | `pixel-textures` (every image node Closest, every image within the size target), `low-poly` (no subdivision modifier, no smooth face, face budgets) | state | headless | that the pixels read at the shots' distance, and a texture softened between drawing and packing (a planted blur passed both cases, 2026-12-13): inspection of a close still | gate cases, receipt |
| R5 | `street-dressing` (neighbours, cables, each named prop kind present), `figures-placed` (a figure at every anchor: barista, two or three customers, stair, umbrella) | state | headless | whether figures look right: inspection | gate cases, receipt |
| R6 | `release-stills`: six to eight files, 3840x2160 for the hero, each named shot present, each not black and different from the others | files; pictures | the release files | beauty: the orchestrator's inspection of every still, then the operator's | release check, receipt |
| R7 | `loop-seam` (gate size: frame 289 against frame 1, frame 145 against frame 1, the §5 margins); `release-loop` (`ffprobe`: duration 10 to 15 s, 1920x1080, 24 fps, H.264; the full-quality frame 289 against frame 1 within the margin) | pictures; files | headless; the release files | the seam by eye: the orchestrator watches it repeat | gate case and release check, receipts |
| R8 | `rebuild-from-source` (the gate builds from an empty scene; no external file path in the `.blend`; no network or outside-file read in `src/` and `tools/`) | state; source | headless | another machine: not tried | gate case, receipt |
| R9 | The orchestrator's MCP sessions: the run log records each build looked at in the live Blender, and at the release the released file opened there and every camera looked at, with the pictures kept outside the build | a person's look | the operator's live Blender | no receipt | manual |
| R10 | `release-phone` (`ffprobe`: H.264 Main, level, `yuv420p`, `faststart`, duration about five loops, size); then the operator plays the file on their Android phone and reports | files; a person's report | the release file; the operator's phone | everything but the encoding until the operator reports | release check, receipt; observation (`record`, then `record --report`) |

Check budget (full mode, `limits.md` of the skill): at most three cases for each commitment,
a gate of at most ten minutes, one planted fault on each output path and twelve at most.
The output paths: the file as opened (R1), the café as seen (R2), the stair and doors (R2),
neon (R3), holograms (R3), fog and rain (R3), pixel sampling (R4), geometry (R4), figures
(R5), stills (R6), the loop seam (R7), the video file (R7).

Requirements with no receipt: R9 (manual). "Beautiful" and the inspections named in the
rows above have none either.

**The gate:** `node scripts/gate.mjs`. It runs the plan check (`--unowned`), byte-compiles
`src/`, `tests/` and `tools/` with Blender's Python, runs the unit tests, builds the scene
from nothing, runs the scene checks on the saved file in a fresh process, renders every
camera and the seam frames at gate size and runs the picture checks. It prints each member's
result and any line that qualifies a pass (a CPU fallback, a skipped case).

**Release checks** (outside the gate, run at the release on the files in `docs/release/`):

- `node tools/release-check.mjs`: `release-file` (the released `.blend` opens, is packed and
  has every camera), `release-stills`, `release-loop`, `release-phone`.
- The operator's report of the phone copy playing on their Android phone (R10).
- The orchestrator's recorded inspection: every still at full size, the loop watched
  repeating, and R9's look in the live Blender.

## 7. What is agreed

Approved by the operator on 2026-12-13 (tag `cyberpunk-building-design-1`), with their rider
"include Phone playback of of the loop videe as a deliverable" applied as R10 and the bullet
"The loop on a phone". The rows below change only with the operator's approval. Everything else in this file is a starting value: the build may change it and
records why in the decision log (§9).

| Id | Agreed | Where |
|---|---|---|
| A1 | The user gets what the bold headings of §1 "What the user gets" name; the detail under each is a starting value | §1 |
| A2 | Requirements R1 to R10 as worded in §1. The numbers and methods in §5 and §6 are targets, not part of this row | §1 |
| A3 | The non-goals stay non-goals: no background city or flying traffic, no web viewer or game-engine export, no modelled apartment interiors, no rigged or walking characters, no downloaded assets or paid generators, no real brands, no sound | §1 |
| A4 | Blender 5.2 with Cycles; the whole scene generated by the Python scripts in this repository | §2 |
| A5 | One frozen layout and one script module per part of the scene, each building into its own collection | §3 |
| A6 | Delivery: a private GitHub repository, pushed at milestones and at the release; nothing made public. Changed by the operator after the release, 2026-12-14: the repository is public under the MIT licence (D-11) | answers |
| A7 | Full mode. Review: Codex Astra (`gpt-6.2-astra`), one round on the product and one confirmation of its repairs, with one more repair and confirmation held for a blocker; every pass counted. Ceiling: none named | answers |

## 8. Task decomposition

| Task | Plan | Owns | Needs |
|---|---|---|---|
| T00 | `plans/T00-foundation.md` | `stack.json`, `scripts/**`, `src/build.py`, `src/harness.py`, `src/cpb/__init__.py`, `src/cpb/core/**`, `tests/run_tests.py`, `tests/core/**`, `tests/checks/**` | none |
| T01 | `plans/T01-building.md` | `src/cpb/building/**`, `tests/building/**` | T00 |
| T02 | `plans/T02-cafe.md` | `src/cpb/cafe/**`, `tests/cafe/**` | T00 |
| T03 | `plans/T03-stairway.md` | `src/cpb/stairway/**`, `tests/stairway/**` | T00 |
| T04 | `plans/T04-street.md` | `src/cpb/street/**`, `tests/street/**` | T00 |
| T05 | `plans/T05-signs.md` | `src/cpb/signs/**`, `tests/signs/**` | T00 |
| T06 | `plans/T06-figures.md` | `src/cpb/figures/**`, `tests/figures/**` | T00 |
| T07 | `plans/T07-atmosphere.md` | `src/cpb/atmos/**`, `tests/atmos/**` | T00 |
| T08 | `plans/T08-shots.md` | `src/cpb/shots/**`, `tests/shots/**`, `tools/**` | T01 to T07 |
| T09 | `plans/T09-polish.md` | its plan only | T08 |
| T10 | `plans/T10-release.md` | `README.md`, `docs/BUILD.md`, `docs/screenshots/**`, `docs/release/**` | T09 |

Each plan also owns its own plan file. RUN owns the design files, the run log, the
governance files, the plan index and the evidence contract (`plans/README.md`).

Order: `T00 -> T01 .. T07 (in parallel) -> T08 -> stranger's pass -> T09 -> review round ->
repairs -> confirmation -> T10`.

T01 to T07 can run at the same time because each writes only its own folder and its own
collection, all read the frozen layout, and each is seen through the dev harness with no
sibling's code. They use headless Blender only: the live Blender is one shared session, and
only a serial task (T08, T09) or the orchestrator drives it through the MCP.

## 9. Decision log

| Id | Decision | Why |
|---|---|---|
| D-01 | Cycles, not EEVEE | Prototype: Cycles 3.3 s against EEVEE 25.2 s for the same 960x540 frame, and EEVEE drew the café glass opaque without extra settings `[O]`. Cycles also gives neon light that bounces and true reflections in puddles and glass |
| D-02 | The scene is generated by scripts; the MCP is the live window and the polishing tool | A script-built scene can be rebuilt, reviewed, checked and built in parallel; the live Blender is a single session, so parallel work goes headless and the orchestrator (and the serial tasks) build and look through the MCP. Rejected: modelling by hand through the MCP alone, which cannot be rebuilt, split or checked |
| D-03 | Animation by keyframes with Cycles modifiers and by Geometry Nodes scene time; no Python drivers | A Python driver needs the user to allow scripts when the file is opened (R1). The prototype shows exact periodicity without drivers `[O]` |
| D-04 | Pixel textures drawn by numpy at build time, packed into the file | No outside image files (R8); full control of the pixel look; the `.blend` stays self-contained (R1) |
| D-05 | Stills shipped as JPEG at quality 95, the loop as H.264 | 4K PNG renders of this kind run to tens of megabytes each, too heavy for the repository; the stills' masters can be rendered again from the file |
| D-06 | The tooling in Node with no dependencies, the scene and its tests in Blender's own Python | Nothing to install; the plan check and the evidence runner are Node already. Rejected: pytest, which is not in Blender's Python, and installing into Blender's Python |
| D-07 | "Use large mode" read as the skill's full mode | The skill has two modes, small and full |
| D-08 | The MCP add-on updated and Blender started by the orchestrator | The operator's answer 4 |
| D-10 | (2026-12-13, at the approval) The phone copy is the loop five times over in one H.264 Main-profile file with `faststart` | The operator's rider asks for phone playback as a deliverable; Android's players do not loop a file by default, so five repeats show the seam; Main profile and `faststart` are the widely playable, quick-starting form. The operator hands it to their phone from the private repository |
| D-09 | A loop of 288 frames (12 s at 24 fps) | Inside the 10 to 15 s asked for; divisible by 2, 3, 4, 6, 8, 9, 12, 16, 18, 24, 32, 36, 48, 72 and 96, so flicker and sprite timings divide it evenly |
| D-11 | (2026-12-14, after the release) The repository made public under the MIT licence; the showcase film (T11) is not tracked, its scripts, sound and credits are | The operator's decision, which changes A6. The history was published as it is, one home-folder path in the released `.blend` included, by the operator's choice (`plans/T12-public-release.md`). The showcase is a separate film the operator asked for after the release; A3's "no sound" is about the scene and the loop, which have none |

## 10. Open risks

| Risk | Mitigation |
|---|---|
| The loop takes hours to render (288 frames at 1080p) | Render it once, at the release, after the last product change; time a sample of frames at T08 and set samples to fit §5; low-resolution checks before then |
| Figures look crude | A consistent faceted, faceless style; figures read mostly as silhouettes against warm light; the stranger's pass and polish judge them; a stated limit if they stay weak |
| Dense but unreadable: too much clutter, or neon drowning the forms | Polish from the stills at both a wide and a close shot; the darkness target keeps neon as accents |
| Seven headless Blenders at once crowd the GPU | Previews at low resolution and samples; the orchestrator staggers renders if a task reports GPU memory errors |
| Blender 5 API changes catch agents out (layered actions, compositor node groups, menu sockets) | `AGENTS.md` "Stale advice" table, and helpers in `core` that hide them |
| The seam check flakes on GPU noise | A margin, not equality: §5's figure is thirty times the prototype's seam and a fortieth of its mid-loop difference |
| The live Blender closes or the MCP drops | Nothing lives only in the session: the scene is rebuilt from the scripts; the orchestrator restarts Blender |
