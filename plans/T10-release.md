---
id: T10-release
title: Release - files, README, build page
status: done
depends_on: [T09]
owns: [plans/T10-release.md, README.md, docs/BUILD.md, docs/screenshots/**, docs/release/**]
reads: [architecture.md, AGENTS.md, tools/**, docs/RUN_LOG.md]
updated: 2026-12-14
---

# T10: Release

## 1. Purpose

What someone finds when they open the repository: the released `.blend`, the stills and the
loop in `docs/release/`, a README that shows the scene (the hero first, then the range of
shots, the loop), and a build page that says how it was made, what was checked and what was
not, every known limit, and what it cost.

## 2. Context and orientation

- The templates `assets/readme-template.md` and `assets/build-doc-template.md` from the
  skill's folder, and the model README the operator chose
  (`Platonic_solids_viewer/README.md` with its `docs/BUILD.md`), read before this plan's
  brief is written.
- The release files are produced by `tools/release-build.mjs` after the last product change
  and checked by `tools/release-check.mjs`.
- "Build cost" sections hold "Filled in at the closeout." until the orchestrator writes them.
- No licence file: the operator has not chosen one.

## 3. Scope

Owned: the paths in the frontmatter. Non-goals: product changes.

## 4. Interfaces

Consumes the tools of T08.

## 5. Plan of work

**M1. Release files** (run by the orchestrator, after the last product change: the repair
batch of review round 1). `node tools/release-build.mjs docs/release` at the shots' own
settings: the `.blend`, seven stills at 3840x2160 and 256 samples, the loop frames at
1080p and 64 samples into `renders/release_frames` (not tracked, with its stamp), the loop
MP4 and the phone copy; frames 1, 145 and 289 kept in `docs/release/frames/` and tracked
(about 8 MB), because `release-loop` measures the seam on them. Then
`node scripts/gcg-evidence.mjs run release-check`. About 20 minutes of stills and 80 of
loop. Proof: `release-check` passes 4 of 4 under the runner.

**M2. README and build page** (the executor), from the skill's templates
(`assets/readme-template.md`, `assets/build-doc-template.md`) and the model the operator
chose (`../Platonic_solids_viewer/README.md` and its `docs/BUILD.md`), adapted to a scene
file instead of a web page: the way in is the release folder and "open
`docs/release/cyberpunk_building.blend` in Blender 5.2, choose a camera, render"; the lead
picture is the hero; a grid of the other shots; what it is, by what a person gets; "How to
use it" says how to look through each camera and render, where the stills and videos are, and
how to play the phone copy; "Good to know" names the few limits a user meets first (render
time on the CPU, Cycles only, the file's size); "Under the hood" one paragraph. Every number
is read from the release files. `docs/BUILD.md`: the stack with versions, how to rebuild,
what was checked and by whom (the gate's cases, the release check, the planted faults, the
stranger's pass, the review round and its confirmation, R9's looks in the live Blender),
every known limit (from the run log, the plans' Surprises, `docs/verification/planted-faults.md`
and the triage limits the orchestrator gives), and "Build cost: Filled in at the closeout."

**M3. Rebuilding with Blender and ffmpeg alone (R8, review round 1 item 2).**
`docs/BUILD.md` gives a Node-free path: the Blender command lines that build the file and
render the stills and loop frames (`src/build.py`, `tools/render_shots.py`, read their
arguments from the code) and the exact ffmpeg command lines that `tools/encode-loop.mjs`
runs for both videos. Proof, recorded in Progress: the Blender commands run here (build, one
still at small size, three loop frames at small size), and the two ffmpeg commands, run on
the release frames into a scratch folder, give files that `release-check`'s `release-loop`
and `release-phone` pass.

**M4. Pictures.** `docs/screenshots/`: the stills as JPEG at 1920 px wide (the lead hero, and
each other shot), and a short moving picture of the loop (a few seconds, small enough for a
README: an animated WebP or GIF made with ffmpeg from the release MP4). Every picture looked at.

## 6. Validation and acceptance

- `node tools/release-check.mjs docs/release` passes 4 of 4, through the evidence runner.
- `node scripts/gate.mjs` passes with the files in place.
- Every link and picture in README.md and docs/BUILD.md resolves; no line claims what no
  check or look showed; no home-folder path, machine name or account name in any file.

## 7. Idempotence and recovery

The release build can be run again; it overwrites `docs/release/`.

## 8. Progress

Executor started 2026-12-13 19:41 (local), while the orchestrator renders M1 into
`docs/release/` (started 19:40). Failed repairs to any behaviour: 0.

- [x] 19:41 Read the brief, AGENTS.md, architecture.md §1 and §6 (and §2 to §10 for the
      stack and the order), this plan, the two templates, the model README and build page,
      the run log, `docs/verification/planted-faults.md`, every plan's Surprises, T08's and
      T09's Progress and Outcomes, the repair batch's Progress lines, the latest gate's
      output (receipt 20261214T033840562Z-gate-a88a7d), `src/build.py`,
      `src/cpb/shots/__init__.py`, `core/render.py`, and the T08 tools.
- [x] 19:45 Two headless probes (`.tmp/T10/probe_keys.py`, `probe_ops.py`, no GPU): the
      keymaps are empty in background mode, so shortcuts are not verified and the README
      names menus only, read from Blender 5.2.2 itself: View > Cameras > "Set Active Object
      as Camera" (`VIEW3D_MT_view_cameras`, `view3d.object_as_camera`), Render > "Render
      Image" (`TOPBAR_MT_render`), Preferences > System > "Cycles Render Devices"
      (`USERPREF_PT_system_cycles_devices`, context `system`).
- [x] 19:50 M2 drafted: `README.md` and `docs/BUILD.md`, picture paths in place
      (`docs/screenshots/<shot>.jpg` for the seven stills, `docs/screenshots/loop.webp`).
      Release-dependent facts held as marked tokens in BUILD.md, to fill after M1 and remove:
      RELEASE-TIMES, R8-PROOF, RELEASE-CHECK, LOOKED-RELEASE, R9-RELEASE, PHONE-REPORT,
      CONFIRMATION. README sizes still to confirm against the release files (the `.blend`,
      32,602,881 bytes, was written at 19:40 and is read now). Scripts for M3
      (`.tmp/T10/r8_blender.sh`, `r8_ffmpeg.sh`) and M4 (`.tmp/T10/m4_pictures.sh`) written,
      not run: M3 and M4 wait for the orchestrator's message that M1 is complete.
- [x] 19:52 Interim status handed to the orchestrator; waited.
- [x] 21:28 Resumed on the orchestrator's message (M1 complete 21:24; release-check PASS 4 of
      4, receipt 20261214T052542858Z-release-check-2793c0; R9 at the release done 21:27;
      confirmation round 2 answered 19:44). GPU idle at 21:29 (1 %, 1.2 GB used).
- [x] 21:29 M3, Blender steps 1 to 3 as BUILD.md writes them, into `.tmp/T10/r8/`
      (`sh .tmp/T10/r8_blender.sh`), every exit 0, CUDA:
      `blender -b --factory-startup --python-exit-code 1 -P src/build.py -- --out .tmp/T10/r8/cyberpunk_building.blend`
      -> 901 objects, 8 modules, saved 32.6 MB in 3.7 s;
      `blender -b --factory-startup -Y .tmp/T10/r8/cyberpunk_building.blend --python-exit-code 1 -P tools/render_shots.py -- --out .tmp/T10/r8/stills --format jpg --shots cafe --res 480x270 --samples 16`
      -> cafe.jpg in 2.3 s;
      `blender -b --factory-startup -Y .tmp/T10/r8/cyberpunk_building.blend --python-exit-code 1 -P tools/render_shots.py -- --loop --out .tmp/T10/r8/loop --frames 1-3 --res 480x270`
      -> frames 1-3 at 64 samples, 2.6, 1.3, 1.3 s. Looked at `stills/cafe.jpg` (NEKO NOIR
      whole, warm window, OPEN neon, umbrella walker, rain) and `loop/frame_0003.png` (the
      loop's street-level frame: koi, banner, ODORU, NEKO NOIR, stair, ZUZU, steam).
- [x] 21:29-21:30 M3, ffmpeg steps 4 and 5 as written, on `renders/release_frames` into
      `.tmp/T10/r8/` (`sh .tmp/T10/r8_ffmpeg.sh`): both exit 0, nothing printed at `-v error`;
      ffprobe `-count_frames` 288 and 1440. Loop 27,916,831 bytes, SHA-256 ff28a189...dd00,
      identical to `docs/release/cyberpunk_building_loop.mp4`. Phone copy 45,387,306 bytes,
      not identical to the release's 45,360,245; a second run of step 5 (45,389,853) and a run
      of `node tools/encode-loop.mjs --frames renders/release_frames --out none --phone
      .tmp/T10/r8/phone_node.mp4` (45,382,359, "1440 frames decoded" in 29.6 s) differ from
      each other too (Surprises).
- [x] 21:31 M3 proof: `.tmp/T10/r8/rel/` = copies of the release's `.blend`, `stills/` and
      `frames/` plus the two videos from step 4 and step 5 (second run);
      `node tools/release-check.mjs .tmp/T10/r8/rel` exit 0 in 23 s, PASS 4 of 4:
      release-loop "288 frames, 12.00 s, 1920x1080, 24/1 fps, h264 yuv420p, 27.9 MB; decoded
      frame 145 vs 1: 0.0986; frame 289 vs 1: 0.000025; frame 145 vs 1: 0.1025 at 1920x1080";
      release-phone "H.264 Main level 4.1, yuv420p, faststart, 1440 frames, 60.00 s, 1920x1080
      24/1 fps, no audio, 45.4 MB; decoded passes: first frames within 0.0037 of frame 1,
      middles at least 0.0984 from it"; release-file and release-stills as on the release.
- [x] 21:33 M4 stills: `sh .tmp/T10/m4_pictures.sh stills 2` -> `docs/screenshots/<shot>.jpg`,
      1920x1080 (`scale=1920:1080:flags=area`, `-q:v 2`): hero 291,255 bytes, cafe 279,622,
      stairway 288,708, holograms 331,751, street 228,426, roof 179,684, alley 215,066. Each
      looked at (Outcomes).
- [x] 21:35 M4 moving picture: `sh .tmp/T10/m4_pictures.sh webp 60 12 12` (2 min 25 s) ->
      960x540, 12 fps, 144 frames (ffprobe `-count_frames`), loop count 0 (forever, read from
      the ANIM chunk), 4,376,734 bytes; copied to `docs/screenshots/loop.webp` (identical).
      Frames 0, 72 and 143 extracted with ffmpeg and looked at. Its own wrap
      (`node .tmp/T10/webp_wrap.mjs`, 480x270): frame 143 -> 0 0.0183, ordinary steps 0.0125
      to 0.0202, frame 72 vs 0 0.0974.
- [x] 21:36 Tokens filled in BUILD.md from the orchestrator's message and these runs; round 2's
      five limits and the phone encode's non-reproducibility added to Known limits; README's
      numbers set from the release files (`.blend` 32,602,881 bytes; stills 1,043,981 to
      1,564,432; loop 27,916,831; phone 45,360,245) and the release's render times. PHONE-REPORT
      left as the marked line "(Waiting on the operator's report from their Android phone.)".
- [x] 21:37 `node scripts/gate.mjs` (once, outside the runner): GATE PASS in 64.9 s, 21 of 21,
      no qualification (loop-seam 0.00001 / 0.1022; dark-with-accents 0.099, 2.3 %).
- [x] 21:39 `node .tmp/T10/links.mjs .`: 22 links and pictures in README.md and docs/BUILD.md,
      0 broken (files, folders and `#known-limits`). Scan of README.md, docs/BUILD.md and this
      plan for the account name, a home-folder path, a drive path, the machine's name (read
      from `hostname`) and tailnet names: none. Non-ASCII in the docs: only "é" and "§".
      No Blender, ffmpeg or Node process of this task left (the live Blender and the MCP
      servers are not this task's).
- [x] 2026-12-14 Revised for T12 (going public, MIT, the operator's direction): README's
      License section names the MIT License and links `LICENSE`; BUILD.md's "tracked in this
      private repository" now reads "tracked in this repository". Neither mentions the
      showcase film (the operator: "Leave it out of the README and build.md"). Nothing else
      in either file changed; the release files are untouched.

## 9. Surprises and discoveries

- **The phone copy's encode is not byte-reproducible.** The same frames through the same
  ffmpeg arguments (the five-input concat filter, x264 Main, VBV 6M/12M) gave four different
  files: the release's 45,360,245 bytes, two runs of BUILD.md's step 5 (45,387,306 and
  45,389,853) and one of `encode-loop.mjs` itself (45,382,359), all passing
  `release-phone`. The loop file (one input, no concat) came out byte-identical to the
  release. Cause not established (inferred: threading in the concat filter graph or the
  encoder). So a byte comparison cannot prove the phone copy's arguments; `release-phone`
  does. Recorded in BUILD.md's limits.
- Blender's keymaps are empty in a headless (`-b`) process, so keyboard shortcuts cannot be
  checked there; menu and operator names can (`bpy.types.<Menu>`, `op.get_rna_type().name`,
  `bl_ui/space_*.py`).
- ffmpeg 9.0.2 decodes animated WebP (`webp_anim`), so a WebP's frames can be extracted and
  measured with the tools' own helpers (`videoFrames`).

## 10. Decision log

- 2026-12-13, M2: the README's "What it does" heading is "What it is" (the brief's word, and
  a scene file does nothing); the grid carries a bold caption under each still, since the
  brief asks for what each shows; the way in is the `.blend` and its menus, no keyboard
  shortcut (none could be verified headless).
- 2026-12-13, M4: the moving picture is an animated WebP rather than a GIF (a GIF's 256
  colours would likely band the dark fog: inferred, a GIF was not tried; `ffmpeg -encoders`
  lists `libwebp_anim`), and the whole 12 s loop at a reduced frame rate is tried first, so
  that the picture itself repeats without a jump; a shorter excerpt would jump at its own
  repeat and misstate the loop. The first try (quality 60, 12 fps, 960x540, 144 frames) came
  to 4.38 MB, under the brief's 6 MB, and was kept.
- 2026-12-13, M4: the 1920 px stills are an exact half of 3840x2160 with an area (box) scale,
  so texels stay square; JPEG through ffmpeg's encoder at `-q:v 2` (its scale, not a 0-100
  quality; the brief's "about 90" read as high quality), 180 to 332 kB each.
- 2026-12-13: the Build cost sections keep the one line "Filled in at the closeout." (the
  template's placeholder; the orchestrator writes the figures).

## 11. Contract change requests

## 12. Outcomes and retrospective

Done 2026-12-13 21:41 (M2 to M4; M1 the orchestrator's).

Acceptance (§6):
- `release-check` on `docs/release`: PASS 4 of 4 under the evidence runner, the
  orchestrator's receipt 20261214T052542858Z-release-check-2793c0 (not re-run on
  `docs/release` by T10; T10's own run was on the scratch R8 folder, 4 of 4).
- `node scripts/gate.mjs` with the files in place: GATE PASS, 21 of 21, 64.9 s (21:37).
- Every link and picture resolves (22, 0 broken); no home-folder path, machine name or
  account name in the three files; every number in README.md and docs/BUILD.md is read from
  the release files, the run log, the plans, the receipts, the orchestrator's message or a run
  of this task.

Made: `README.md`; `docs/BUILD.md`; `docs/screenshots/` with seven JPEGs at 1920x1080
(180 to 332 kB, 1.81 MB together) and `loop.webp` (the whole loop, 960x540, 12 fps,
4.38 MB). The Node-free path (R8, review round 1 item 2) written in BUILD.md and shown.

Looked at (each picture opened):
- `hero.jpg`: the whole building across the wet road; HOSHIKO's upper half over the parapet
  with red beacons, KOIKOI koi, the pink vertical banner, ODORU and its dancer, the NEW! can
  over NEKO NOIR, the warm café, the stair to both galleries, ZUZU and the ramen bowl, steam
  from three vents, lamp cones, rain; HEIWA-SO cut by the stair person (known).
- `cafe.jpg`: NEKO NOIR whole, the barista at the espresso machine, a customer in yellow at
  the bar, another behind the pole's poster, the menu board (first letters hidden), OPEN,
  string lights, the TODAY board, the umbrella walker's cyan rim, the cat by the door, a
  bicycle in the corner.
- `stairway.jpg`: the stair from its foot to both galleries, doors 101 to 103 and more above,
  HEIWA-SO whole, ZUZU, the vending machine, scooter and lamp.
- `holograms.jpg`: koi and KOIKOI square-on, the can (NEW!), ODORU and the dancer, NEKO NOIR,
  the banner's edge, rain streaks.
- `street.jpg`: low over the road, the café and stair receding to the lamp, puddle
  reflections, splash crowns, the bicycle and the cat; the right half dark road (known).
- `roof.jpg`: the billboard whole (face, HOSHIKO LINK), beacons, the water tank, string
  lights, plants, the plume against the sky.
- `alley.jpg`: KIRA and AQUA vending machines, capsule machines, VOID shutter, scooter,
  hydrant, NEWS box, lanterns, cone, steam; the traffic mirror a dark disc (known).
- `loop.webp` frames 0, 72, 143 and the R8 still and loop frame (Progress).

Not verified:
- The README as GitHub renders it (the grid table with `<br>` captions, the animated WebP):
  not viewed in a browser here; the links resolve on disk.
- The Node-free path at full size and on another machine; only small renders and the two
  encodes ran here.
- The phone copy on the operator's phone (R10): BUILD.md carries the marked waiting line.
- The JPEG quality of the README pictures as a 0-100 number (ffmpeg's `-q:v 2` was used).
- Byte-identity of a re-encoded phone copy: it is not reproducible (Surprises).

Defects found outside this task's paths: none. The phone encode's non-reproducibility is a
property of the encoder run, not a defect in `tools/`; it is recorded as a limit.
