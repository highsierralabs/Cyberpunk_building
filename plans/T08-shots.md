---
id: T08-shots
title: Shots, the loop camera, rendering and integration
status: done
depends_on: [T01, T02, T03, T04, T05, T06, T07]
owns: [plans/T08-shots.md, src/cpb/shots/**, tests/shots/**, tools/**]
reads: [architecture.md, AGENTS.md, src/cpb/core/**, src/cpb/**]
updated: 2026-12-13
---

# T08: Shots and integration

## 1. Purpose

The views a person gets: six to eight composed stills (a 4K hero of the whole building from
across the street at a low angle; the coffee-shop window with its people; the stairway up to
the doors; the holograms over the rain; a low shot across the puddles; the roof and its
billboard; a side detail of the vending machine, bikes and steam), and the loop camera with
its slow drift. And the means to make them: render tools for stills and loop frames, the
encode to MP4, the seam check, and the release build.

## 2. Context and orientation

- `architecture.md` §1 (R1, R6, R7, R10), §5 (resolutions, samples, times, file sizes, the
  phone copy), §6 (the shot checks: `cameras-render`, `loop-seam`, `release-stills`,
  `release-loop`, `release-phone`, `release-file`).
- This is the first task that sees the whole scene. It runs alone; it may drive the live
  Blender through the MCP to frame cameras, with the orchestrator's go-ahead, and must leave
  the scripts as the only source of the cameras.
- Defects found in other modules while framing are reported to the orchestrator, not fixed.

## 3. Scope

Owned: `src/cpb/shots/**`, `tests/shots/**`, `tools/**`, this plan. Non-goals: changing other
modules' content.

## 4. Interfaces

Consumes the whole scene and `core`. Provides `build(ctx)` into `CPB_shots` (cameras named
`shots.<name>`, the loop camera `shots.loop`, render settings per shot stored as custom
properties), each camera tagged `cpb_shot = "<name>"` with `core.scene.tag` (the checks find
the shots by that tag; there is no fixed list in `core.layout`), and in `tools/`: `render-stills.mjs` (all or `--shot`), `render-loop.mjs`
(`--frames a-b`, `--res`, `--samples`), `encode-loop.mjs` (ffmpeg, H.264 `yuv420p`; also the phone copy of R10: the loop five
times, H.264 Main, `+faststart`, no audio, as `architecture.md` §5 sets),
`loop-seam.mjs`, `release-build.mjs` (build, render, encode, copy into a target folder given
on the command line), `release-check.mjs docs/release` (cases `release-file`, `release-stills`, `release-loop`,
`release-phone`, written in the `gcg-result/1` form under the evidence runner as T00's gate
does; file names in `AGENTS.md` §5a). `tests/shots/` contributes the `loop-seam` case to
the gate's scene checks (`cameras-render` is already T00's, in `tests/checks/checks_r1.py`).

As built:

- `src/cpb/shots/__init__.py`: `STILLS` (seven `Shot`s: hero, cafe, stairway, holograms,
  street, roof, alley), `LOOP`, `LOOP_DRIFT`, `shot_names()`, `make_camera`, `animate_loop`,
  `build(ctx)`. Custom properties on each camera: `cpb_kind` ("still" or "loop"), `cpb_res`
  ([w, h]), `cpb_samples`, `cpb_note`. `build` sets the scene camera, resolution and samples
  to the hero's (the file renders the hero as delivered) and leaves the device alone.
- `tools/render_shots.py` (Blender side of the two render tools), `tools/shot_names.py`,
  `tools/release_file_check.py`, `tools/lib.mjs` (ffmpeg/ffprobe, pixels read back through
  ffmpeg, the seam measure, MP4 box order, the `gcg-result/1` writer).
- Release folder layout written by `release-build.mjs <dir>` and read by `release-check.mjs
  <dir>`: `cyberpunk_building.blend`, `stills/<shot>.jpg`, `cyberpunk_building_loop.mp4`,
  `cyberpunk_building_loop_phone.mp4`. The loop's PNG frames (1..289) go to
  `renders/release_frames/` (not tracked); `release-check` reads the seam from
  `--frames DIR`, else `<dir>/frames/`, else `renders/release_frames/`, and says so when it
  finds none.

## 5. Plan of work

**M1. Cameras.** Frame each still and the loop camera's drift (periodic, slow, small).
Proof: renders of every camera at 960x540 looked at; tests.

**M2. Render times and samples.** Time a still at 4K and loop frames at 1080p on the idle
machine, set samples inside §5's times; record the times. Proof: the timing table in
Progress.

**M3. Tools and checks.** The render, encode, seam and release tools and checks, each case
shown failing once on a fault built for it. Proof: a loop rendered at low resolution and
encoded, `release-check.mjs` run on a scratch release folder.

## 6. Validation and acceptance

- `node scripts/check-task.mjs T08` exits 0; `node scripts/gate.mjs` passes over the whole
  scene.
- A low-resolution loop encoded and probed: 288 frames, 12 s, 24 fps; the seam check passes,
  and fails on a copy with a broken loop.
- Every still looked at at 960x540.

Human checks: are the compositions good, and does the loop drift feel slow and calm?

## 7. Idempotence and recovery

Renders go to `renders/` or a folder given on the command line (ignored); safe to repeat.
A long loop render resumes with `release-build.mjs <dir> --skip-build --skip-stills
--resume` (frames already on disk are kept).

## 8. Progress

Started 2026-12-13 16:33 (local). Failed repairs to any behaviour: 0 (the phone copy's
repeat was repaired once, and the repair held; the holograms camera's clip start once).

- [x] 16:33 Read AGENTS.md, architecture.md §1, §5, §6, this plan, T09's list, core
      (`layout`, `scene`, `anim`, `render`, `runner`), the checks and the gate's scripts.
- [x] 16:36 Live Blender (MCP): `scripts/mcp_rebuild.py` rebuilt the seven modules in 5.4 s;
      every camera was framed there through `look` (16 samples, rendered), then written into
      `src/cpb/shots/` and the scene rebuilt from the scripts (8 shots objects).
- [x] 16:48 Tools written; first headless build with shots: 886 objects, 31.8 MB.
- [x] 16:51 Timing (below); samples kept at 256 for the stills, 64 for the loop.
- [x] 16:55 `node scripts/check-task.mjs T08`: PASS in 40.6 s, 15 of 15 scene cases, the
      three picture checks on this module's cameras (no stand-in qualification).
- [x] 16:57 Every still rendered at 1920x1080, 64 samples (`.tmp/T08/stills1080/`), opened
      and looked at (What was looked at, below).
- [x] 16:58-17:26 Scratch release, full sizes and low samples:
      `node tools/release-build.mjs .tmp/T08/rel --frames-dir .tmp/T08/rel_frames
      --still-samples 16 --loop-samples 4`: build 6.0 s; seven 3840x2160 stills (24 to 33 s
      each at 16 samples); 289 loop frames at 1920x1080 in 1383.6 s (4.79 s a frame); loop
      33.48 MB (288 frames), phone 45.48 MB (1440 frames); seam PASS "frame 289 vs 1:
      0.000000; frame 145 vs 1: 0.1042 at 1920x1080". Re-run with `--skip-build --skip-stills
      --resume` (289 frames kept, re-encoded, frames 1, 145, 289 copied to `rel/frames/`).
- [x] 17:00 `shots.build` sets the scene's resolution and samples to the hero's; unit test
      added; the loop camera's lens shift raised 0.15 -> 0.17 at 17:15 (the koi touched the
      top edge on the scratch frames, `.tmp/T08/loop_sheet.png`; looked at again live).
- [x] 17:02-17:28 Each case shown failing on a fault built for it (table below).
- [x] 17:27 `node tools/release-check.mjs .tmp/T08/rel`: PASS, 4 of 4 (below); under the
      runner variables a `gcg-result/1` file with the four plain case ids, exit 0.
- [x] 17:28 The phone copy's repeats measured on decoded frames; the `-stream_loop` skip found
      and fixed (Surprises); re-encoded; release-check PASS again.
- [x] 17:30 `node scripts/gate.mjs`: GATE PASS in 64.7 s, no qualification.
- [x] 17:31 `node scripts/check-task.mjs T08`: PASS in 40.4 s.
- [x] 17:31 The live Blender holds the scene rebuilt from the final scripts with the hero as
      scene camera, frame 1; not saved; preferences untouched.
- [x] 18:13 Release checks and a unit test tightened after the planted-fault run 2026-12-13
      (each fault had passed; each now fails on it; an unchanged release with a current
      `.blend` passes 4 of 4):
      - `release-file`: the scene camera must be the hero and the file render 3840x2160 at
        100% (`release_file_check.py` reports size, percentage, samples). Fault: 50%. The
        scratch `.tmp/T08/rel` `.blend` (built 16:58, before 17:00) now fails: 1920x1080.
      - `test_render_settings_present`: `resolution_percentage == 100` (same fault).
      - `release-stills`: a still is too dark below luma mean 0.04 or p99 0.3 at 480x270
        (fault: café still x0.1, mean 0.016; real stills at least 0.077 and 0.620).
      - `release-loop`: exactly 288 decoded frames; `release-phone`: exactly 1440 and 60 s
        within half a frame, the 1 s tolerance dropped (fault: `encode-loop --count 289`,
        289 and 1445 frames). Counting frames adds about 10 s to the release check.
- [x] 18:30 (orchestrator, from the stranger's pass) `encode-loop`: both files converted to YUV
      with the BT.709 matrix and tagged BT.709 (matrix, primaries, transfer; the PNGs' sRGB
      transfer tag had passed through), a keyframe every 2 s in the loop file too (it had two in
      288 frames). Re-encoded from the candidate's frames: loop 288 frames, 33.4 MB; phone 1440
      frames, 45.5 MB, Main 4.1; `release-loop` and `release-phone` PASS.

### Acceptance evidence (2026-12-13)

- `node scripts/gate.mjs` (no `--allow-missing`), 17:29: plans-check PASS; py-compile 108
  files, 0 errors; unit-tests 114 passed; build 886 objects, 8 modules present; scene-checks
  15 cases, 15 pass, device CUDA, among them `cameras-render` "8 cameras rendered, none black,
  all different", `cafe-window-warm` "window 0.213 vs wall 0.156; red 0.285, blue 0.160",
  `dark-with-accents` "median luminance 0.083, accents 2.9%", `loop-seam` "frame 289 vs 1:
  0.00003; frame 145 vs 1: 0.1035". `GATE PASS in 64.7 s (budget 600 s)`, no qualification
  (the three picture checks use this module's cameras; no layout view stood in).
- `node scripts/check-task.mjs T08`: PASS in 40.4 s (py-compile 6 files; unit tests 5 passed;
  15 of 15 scene cases; preview).
- `node scripts/test.mjs --module shots`: 5 passed.
- `node tools/release-check.mjs .tmp/T08/rel` (scratch release, 16-sample stills, 4-sample
  loop): release-file PASS "opens without scripts; 505 images packed; cameras alley, cafe,
  hero, holograms, loop, roof, stairway, street; scene camera shots.hero; 31.8 MB";
  release-stills PASS "7 stills (all 3840x2160); none black; least difference 0.112";
  release-loop PASS "12.00 s, 1920x1080, 24/1 fps, h264 yuv420p, 33.5 MB; frame 289 vs 1:
  0.000000; frame 145 vs 1: 0.1042 at 1920x1080"; release-phone PASS "H.264 Main level 4.1,
  yuv420p, faststart, 60.00 s, 1920x1080 24/1 fps, no audio, 45.5 MB".
- `node tools/loop-seam.mjs` on the scratch frames: PASS (the release-build line above); on
  `.tmp/T08/seam_bad/`: FAIL, exit 1.

### Timing (this machine, 2026-12-13)

GPU: one RTX 4070 SUPER, CUDA. Before the runs `nvidia-smi` showed 0 % use; another
process (a local language-model server) held 6.4 GB of the 12 GB at 16:34 and 1.1 GB from
16:48; no other render ran during the timings.

| What | Resolution | Samples | Seconds | §5 limit |
|---|---|---|---|---|
| hero still | 3840x2160 | 256 | 159.9 | 360 a still |
| hero still | 1920x1080 | 64 | 15.3, 14.6 | |
| other stills (1080p, 64; x10.5 for 4K/256 as the hero scaled) | 1920x1080 | 64 | alley 18.7, cafe 18.4, holograms 15.7, roof 10.9, stairway 17.6, street 17.4 (4K/256 estimate 114 to 196) | 360 a still |
| loop frames 1-3 | 1920x1080 | 128 | 29.3, 28.0, 28.0 | 60 a frame |
| loop frames 1-3 | 1920x1080 | 64 | 17.4, 16.2, 16.1 | 60 a frame |
| loop frames 1-4 (pipeline proof) | 1920x1080 | 4 | 6.1, 4.5, 4.8, 4.8 | |

At 64 samples the full loop (289 frames) is about 80 minutes; at 128 about 2.3 hours.

### Faults built for each case (scratch copies under `.tmp/T08/`, never the tree)

| Case or test | Fault | Result |
|---|---|---|
| `loop-seam` (gate) | full scratch copy of `src/`, `tests/`, `scripts/` (`.tmp/T08/fault_seam/`) whose loop camera has its closing keys at 289 removed; built, then `run_checks.py --ids loop-seam` | FAIL: "frame 289 differs from frame 1 by 0.03386 > 0.002" |
| unit tests, same copy | `node .tmp/T08/fault_seam/scripts/test.mjs --module shots` | FAIL `test_loop_camera_periodic_with_closing_key_and_no_driver` (no key at 289), FAIL `test_drift_is_slow` (4.65 m/s at the wrap) |
| `test_clip_planes_clear_the_far_side` | the holograms camera at its first clip start, 8.6 (not built: the tree itself, before the fix) | FAIL: the wall's detail at (-9, -12.75, 8) inside the frame at depth 9.22 > 8.6; fixed at 9.6 |
| `loop-seam.mjs` | frames 1 and 145 of the scratch loop with frame 2 as frame 289 (`.tmp/T08/seam_bad/`) | FAIL, exit 1: "frame 289 vs 1: 0.014219 (at most 0.002)" |
| `release-file` | the scratch release's `.blend` with `shots.roof` removed and one image unpacked (`.tmp/T08/fault_file/`) | FAIL: "images not packed: atmos.puffs; 1 external paths; shot cameras missing: roof" |
| `release-stills` | `cafe.jpg` replaced by a black 3840x2160 JPEG (`.tmp/T08/fault_black/`) | FAIL: "cafe.jpg is black (mean 0.0000, p99 0.000)" |
| `release-stills` | `roof.jpg` removed (`.tmp/T08/fault_missing/`) | FAIL: "missing: roof" |
| `release-loop` | the scratch loop re-encoded at 30 fps (`.tmp/T08/fault_fps/`) | FAIL: "30/1 fps, not 24" |
| `release-phone` | the phone copy encoded with the High profile, one loop (`.tmp/T08/fault_profile/`) | FAIL: "profile High, not Main; 12.00 s, not 60 s (five loops)" |
| `release-phone` | the scratch phone copy remuxed without `+faststart` (`.tmp/T08/fault_faststart/`) | FAIL: "not faststart (moov after mdat)"; under the runner variables exit 1 and the fails in the result file |
| phone copy repeats (not a gate case; a measurement) | the first encoder (`-stream_loop`) | loops 3 to 5 started one, two, three frames early (Surprises); fixed, then every loop's first frame matched source frame 1 |
| skip path | `release-check` with ffmpeg taken off `PATH` | release-file PASS, the other three SKIP "ffmpeg or ffprobe not found on PATH"; exit 1 outside the runner; under `GCG_RUN_ID`/`GCG_RESULT` exit 0 and a `gcg-result/1` file with the three skips, each carrying its reason as a qualification |

### What was looked at

Framing in the live Blender (MCP `look`, rendered, 16 samples, 960 px wide), then every still
rendered headless from the built file at 1920x1080, 64 samples (`.tmp/T08/stills1080/*.png`),
opened and looked at:

- `hero.png`: the whole building from the far side, verticals straight; the billboard's lit
  upper half (HOSHIKO) above the parapet, the vertical banner whole, the koi, the can, the
  café's sign and warm window, the stair, steam from three vents, both street lamps throwing
  cones into the haze, the wet road mirroring the lights across the bottom tenth. The facade
  between windows is near black, so the building's silhouette barely separates from the right
  neighbour and the sky (P-14 stands; lighting, not framing). At 1:1 on the 4K render
  (`.tmp/T08/hero4k_crop.png`) the street level reads: walker, window customers, the bicycle,
  the stair person, doors 101 to 103.
- `cafe.png`: the storefront whole under NEKO NOIR, warm interior with string lights and the
  OPEN sign; the umbrella walker left of the window (cyan umbrella rim), customer 2 (orange)
  at the bar, customer 1 a dark shape by a lit laptop, the chalkboard, steam in front of the
  window, a bicycle in the right foreground, the vending machines at left. Rain streaks over
  all. The street hologram's pole crosses the left third and its base touches the top edge.
- `stairway.png`: from the left, the two flights climbing to the right, both galleries with
  lit doors (101, 102), yellow nosings on the upper treads, HEIWA-SO over the entrance, ZUZU
  and the ramen bowl on the neighbour, the lamp. The stair person is a dark figure on flight 1
  and hides the end of the HEIWA-SO sign.
- `holograms.png`: long lens: the koi hologram square-on and sharp, the can hologram (NEW!)
  over NEKO NOIR, ODORU and the dancing figure on the left neighbour, rain streaks lit across
  the frame, the vertical banner's edge at right.
- `street.png`: low along the road: the café and the stair receding to the right street lamp
  and its cone in the fog; puddles catch the neon faintly; rain splash sprites read as small
  "V" marks in the foreground; an orange smear of the café's light on the near road.
- `roof.png`: the billboard whole (face, HOSHIKO LINK), red beacons, string lights to the
  water tank, the antenna mast, all against the navy sky; the roof deck itself black; the
  roof plume a faint wisp at top right.
- `alley.png`: steam (pixel-dithered) from the road vent at left, the KIRA and AQUA vending
  machines and capsule machines lit, the scooter, hydrant and NEWS box, red lanterns, bicycles
  dim behind the pole, a cone in the foreground. Pixel textures read clearly at this distance.
- Loop camera at frames 1 and 145 in the live Blender: the street level and lower floors with
  the koi, banner, café, stair and ZUZU; frame 145 is 1.8 m to the left with the pan turned
  back toward the building.
- [x] 2026-12-13 review round 1 (repair executor), items 1-3 and 10-13:
  - item 1 (R6): hero lens 15 -> 14 mm, shift kept at 0.19. Projected on the built file
    (frame y, 0 bottom, 1 top): `building.warning_light` top 1.025 -> 0.967, `building.mast`
    1.022 -> 0.965; the near sidewalk edge 0.083 -> 0.089, the café 0.090 to 0.244; the frame
    only widens at the sides. Looked at `.tmp/R1/before/hero.png` and `.tmp/R1/after/hero.png`
    (1920x1080, 32 samples) and a crop of the top: the mast and its red light inside the top
    edge with about 35 px to spare; café, street, the stair's foot and every neon still in.
  - item 2: stairway lens 21 -> 17 mm, target z 4.5 -> 4.0. Flight 1's treads y -0.101 ->
    0.068 (bottom), the sidewalk under its foot -0.124 -> 0.034, door 201's top 1.003 -> 0.960,
    gallery 1's top 0.884. Looked at `.tmp/R1/after/stairway.png` and a brightened crop of the
    foot: the first treads and the sidewalk with its yellow edge line under them are in, both
    galleries with doors 101-103 and 201-203.
  - item 3: `shots.build` sets `scene.cycles.device = "GPU"`; read back from the saved build:
    `GPU`. Preferences untouched. This replaces the 17:00 decision and the "leaves the device
    alone" line under Interfaces (not edited here: Progress lines only).
  - item 10: `release-build` writes `release_stamp.json` beside the frames (SHA-256 of the
    .blend, `--loop-res` and `--loop-samples`, "camera" for the camera's own) and deletes old
    `frame_NNNN.png` on a run without `--resume`. `--resume` refused, saying why, on: frames
    with no stamp; a stamp with other samples; a stamp with another .blend hash; `--resume`
    without `--skip-build` while frames are there (two builds of the same source were not
    byte-identical, so a rebuild can never match); with a matching stamp it kept all 289
    frames and encoded (scratch run, 96x54 frames).
  - item 11: `encode-loop` fails when ffmpeg prints any line at `-v error`, and unless
    ffprobe `-count_frames` reads exactly the expected frames. Scratch frames: a PNG with 64
    flipped bytes (ffmpeg exit 0, 288 frames, "inflate returned error -3") fails on the
    diagnostic; an empty PNG (exit 0, no message, 99 frames) fails on the count; clean frames
    pass (288 and 1440). Not caught: a PNG truncated mid-stream decodes as a partial picture
    with no message.
  - item 12: a reversed range (`--frames 8-1`) is refused by `frameRange` (render-loop exits
    1) and by `render_shots.py` ("[render] --frames 8-1 is reversed", exit 1); nothing rendered.
  - item 13 (C17): `release-loop` decodes frames 1 and 145 of the MP4 at 480x270 (MID_MIN);
    `release-phone` decodes the first and middle frame of each of the five passes: first
    within PASS_MATCH_MAX 0.008 of frame 1 (encoder noise measured 0.0036 to 0.0039; one
    frame later is 0.015), middle at least MID_MIN from it. About 1.5 s for both files.

    | case | fault (scratch release folder) | old check | new check |
    |---|---|---|---|
    | release-loop | loop of frame 1 held 288 frames, real seam PNGs kept | PASS | FAIL: decoded frame 145 differs from frame 1 by only 0.0016 |
    | release-phone | first pass real, then frame 288 held to 1440 frames | PASS | FAIL: pass 2-5 start 0.0153 from frame 1, middles 0.0153 |
    | both | T08's frames encoded by today's encode-loop | | PASS: 0.1008; firsts within 0.0039, middles at least 0.1005 |

## 9. Surprises and discoveries

- The billboard (z 21.0 to 24.2, set back at y 3) stands behind a parapet whose top is at
  z 20.1: from any street-level camera the parapet hides its lower half. Seeing it whole over
  the parapet from the hero's distance needs a camera about 14 m up. The hero shows its lit
  upper half (the name) and the banner whole (P-04 answered within that); the `roof` still
  shows the billboard whole. Raising the billboard (the layout allows clutter to z 26) is a
  polish or layout question, not a camera one.
- The street is 13 m from facade to opposite wall: no camera inside it frames the whole
  building at a sane focal length. Cameras behind the wall with a clip start do (Decision log);
  Cycles' clip start is planar along the view axis, so a tilted camera's clip plane tilts with
  it: the holograms camera first saw a sliver of the wall's details in its top corner at clip
  8.6, found by the unit test, fixed at 9.6.
- `cafe-window-warm` passes with a thin margin on this camera: window 0.213 against the wall
  bands' 0.156 (ratio 1.37, threshold 1.30). Light added on the sidewalk, the piers or the
  street hologram's pole by the polish pass can tip it; re-run the gate after such a change.
- The saved file's `scene.cycles.device` is `CPU` (the build sets no device; `configure` sets
  the GPU per run). Opened in the operator's Blender, F12 renders on the CPU unless GPU Compute
  is chosen there: the framing and look are the same, the time is not. Left as is (device is
  the machine's); for the release notes.
- Rendering through `render_shots.py` prints `Error: Not freed memory blocks: 2` at exit on
  every run; the renders are complete and the exit code is 0 (Blender's own message).
- ffmpeg 9.0.2's `-stream_loop 4` on a PNG sequence drops a frame at the second and each later
  wrap: the phone copy had 1440 frames and 60.00 s, passed every encoding check, and yet its
  third, fourth and fifth loops started on source frames 288, 287 and about 286 (compared
  decoded frames against the PNGs, `.tmp/T08/phone_offset.mjs`): a skip at each repeat that
  no probe of the file shows. Fixed in `encode-loop.mjs`: five inputs, each limited to 12 s
  (`-t`, which also keeps frame 289 out), joined by the concat filter; every loop now starts
  on source frame 1 (difference 0.0090 to frame 1 against 0.0148 to frame 2, the encoder's
  own error). One repair of this behaviour.
- The seam step on the rendered 1080p frames (288 to 289, 0.0149 at 480x270) lies inside the
  ordinary frame-to-frame steps (0.0118 to 0.0179 for ten sampled pairs, `.tmp/T08/steps.mjs`);
  in the phone copy the step across a repeat is 0.0152.

## 10. Decision log

| When | Decision | Why |
|---|---|---|
| 16:40 | The hero, the holograms still and the loop camera stand behind the opposite wall's plane (y -19, -20, -17) and see past the wall with their clip start (7.9, 9.6, 6.2 m), which puts the first visible plane between the far sidewalk's props (y -11.66) and the road | The street is 13 m wide: from inside it a 24 m building plus its billboard needs a lens near 11 mm (the layout's hero view), which cuts the banner and leaves out the billboard (P-04) and makes the building small and bent at the edges. Clip start is a camera setting (no other module touched), affects camera rays only (reflections and light still see the wall) and Cycles starts the ray, and its volume stack, at the clip plane, so the fog still renders (seen in the renders). A unit test checks that every point of the wall's face and the far props inside each such frame is nearer than the clip start, at every sixth loop frame |
| 16:40 | The hero keeps verticals straight (level camera, lens shift 0.19, 15 mm) from 1.8 m | An architectural portrait of the whole building; a tilted low camera hid the billboard behind the parapet and cut the street level (tried in the live Blender) |
| 16:42 | Café camera from the road's edge at x -2.0, looking left across the storefront | P-05: from there the umbrella walker (x -5.5) projects left of the window customers (image x 0.26 against 0.37 and 0.56); the street hologram's pole and a parked bicycle frame the window; the whole storefront, its sign and wall bands on three sides stay in frame for `cafe-window-warm` |
| 16:44 | Seven stills: hero, cafe, stairway, holograms, street (low along the road), roof (billboard, tank, antenna), alley (vending machines, steam) | The four named in R6 plus three of the plan's choices; the reverse or high angle left out (the far side is dark walls, a non-goal) |
| 16:45 | The loop camera drifts on an ellipse (x +-0.9 m with phase 0.25, y +-0.45 m), bobs +-0.12 m twice a loop and pans +-0.8 degrees back toward the building; `core.anim.wave`, 16 Bezier keys a cycle, closing key at 289, Cycles modifier | Frames 1 and 145 are 1.8 m apart (opposite ends of the ellipse), so mid-loop differs (0.105 at gate size against the 0.02 margin); top speed 0.47 m/s; no driver |
| 16:52 | Samples: 256 for every still (the hero took 159.9 s at 4K), 64 for the loop (16.6 s a frame at 1080p) | Inside §5 (6 min a still, 60 s a frame). 128 for the loop (28.5 s a frame) looked the same at 1:1 on a crop of frame 1 (`.tmp/T08/crop64.png`, `crop128.png`); 64 halves the release's loop render to about 80 minutes |
| 16:57 | Every still is 3840x2160 (§5's still size), the loop 1920x1080, all 16:9 | §5. A 16:9 frame keeps every shot's framing at any 16:9 resolution, so rendering a camera from the file at the scene's settings gives that shot (R1) |
| 17:00 | `shots.build` sets the scene's resolution and samples to the hero's (3840x2160, 256); the device is left alone | Opening the file and rendering gives the hero as delivered (R1); the GPU is a preference of the machine, set per run by `core.render.configure`, never stored for the operator |
| 17:01 | `release-build` keeps loop frames 1, 145 and 289 beside the release (`<dir>/frames/`), where `release-check` measures the seam | The evidence contract's release inputs are `docs/release/**`: frames elsewhere would leave `release-loop` with a qualification ("seam not measured"), which the runner's policy does not permit. Three 1080p PNGs; the orchestrator may choose not to track them and accept that qualification instead |
| 17:01, revised 17:28 | The phone copy is encoded from the PNG frames, five 12 s passes joined by the concat filter (first `-stream_loop 4`, which skipped a frame at later repeats: Surprises); not a re-encode of the loop file; Main profile, level 4.1, CRF 20 capped at 6 Mbit/s (VBV 12 Mbit), GOP 2 s, `+faststart`, no audio. The loop file: CRF 16, preset slow, capped at 30 Mbit/s, `+faststart` | §5 sizes: 60 s at 6 Mbit/s is at most about 45 MB (< 50 MB); 12 s at 30 Mbit/s about 45 MB (< 60 MB). One generation of compression for each file |

## 11. Contract change requests

None.

### For the polish task (T09): what the stills show, outside this module

Each with the still that shows it (`.tmp/T08/stills1080/`):

- `hero.png`: the facade between windows is near black, so the building's form and its
  roofline barely separate from the right neighbour and the sky (P-14). A rim or skyglow
  behind the roofline, or fill on the facade, would give the silhouette.
- `hero.png`: the billboard's lower half (the face hologram) is behind the parapet from street
  level (Surprises). Raising it about a metre (clutter may reach z 26) would show it whole in
  the hero.
- `cafe.png`, `stairway.png`: people read only by their accents (P-07): customer 1 is a dark
  shape beside a lit laptop; the stair person is a dark figure and covers the end of the
  HEIWA-SO sign; the barista is not seen from the street (P-06).
- `street.png`: the rain splash sprites read as small "V" marks in a low foreground; the near
  road carries a broad orange smear of the café's light; the puddles mirror the neon only
  faintly at this height.
- `roof.png`: the roof deck and clutter are black except their silhouettes; the roof plume is
  a faint wisp (P-09).
- `cafe.png`: the street hologram's pole crosses the café still's left third (kept as a frame
  edge) and the hologram's base touches the top edge.
- Any light added near the storefront: `cafe-window-warm` has a thin margin (Surprises).

## 12. Outcomes and retrospective

Done 2026-12-13 17:33, about an hour after the start.

- Seven stills (hero, cafe, stairway, holograms, street, roof, alley) and the loop camera, all
  in `src/cpb/shots/`, framed in the live Blender and rebuilt from the scripts; the gate's
  picture checks now use them. P-04 answered as far as a camera can (banner whole, billboard's
  upper half; the roof still shows it whole); P-05 answered (walker left of both window
  customers); P-11 and P-14 answered by framing only in part: the hero must hold a 24 m
  building, so the street level is a band at the bottom (legible at 4K, 1:1) and gets its own
  stills and the loop; the darkness of the facade and street level is lighting, handed to T09.
- Tools: `render-stills`, `render-loop`, `encode-loop`, `loop-seam`, `release-build`,
  `release-check`, proven end to end on a scratch release at the release's sizes (low
  samples) with all four release cases passing, and each case failing on its fault.
- Release timing: seven stills at 4K/256 about 20 minutes (hero measured 160 s, the others
  estimated 114 to 196 s); the loop at 64 samples about 80 minutes for 289 frames; encode
  under 30 s.

Not verified:

- The full-quality loop: not rendered (the release's job). Its seam at full quality, and
  whether the denoiser flickers from frame to frame at 64 samples, are unknown until then;
  the low-sample loop's seam is 0.000000 and its seam step is an ordinary step.
- Stills other than the hero at 4K/256: their times are estimated from 1080p/64 renders.
- That the JPEGs are quality 95: set in `render_shots.py`, not read back from the files.
- Whether the drift feels slow and calm, and whether the compositions are good: human checks.
  Measured: top speed 0.47 m/s, pan 1.6 degrees end to end; the scratch frames 1, 73, 109, 145
  side by side show a shift of about 4 % of the frame width.
- The phone copy on the operator's phone (R10's report). Its size at full quality: the scratch
  copy, at the 6 Mbit/s cap, is 45.5 MB of the 50 MB allowed.
- Safari, EEVEE, other machines: not in scope.
