# AGENTS.md: how to work on Cyberpunk Building

Cyberpunk Building is a night street scene generated in Blender 5.2 by the Python package in
`src/cpb/`: one apartment building with a coffee shop and an exterior stairway, neon,
holograms, rain and fog, pixel textures on low-poly forms. It ships as a `.blend`, stills and
a seamless loop video. The design lives in `architecture.md` and is not repeated here: read
§1 (what is promised), §3 (the module map and its rules) and §4 (the contracts) before a
first change, and the row of §8 for your task.

Evidence tags: `[O]` observed in this build on this machine; `[N]` observed in the
neighbouring build `banana_animation` (Blender 5.2.2, Cycles) and not yet re-run here;
`[W]` from a source listed at the end; `[I]` inferred, not tested; `[M]` from memory.

## 1. Start here

### Commands

Blender is not on `PATH`. Its path is in `stack.json`; the Node scripts find it there.
From the Bash tool, `B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"`.

Working now:

```
node scripts/plans-check.mjs --unowned         # every plan parses; every file has one owner
"$B" --version                                  # Blender 5.2.2 LTS  [O]
"$B" -b --factory-startup -P <script.py> -- <args>   # run a script headless  [O]
ffmpeg -version ; ffprobe -version              # 9.0.2  [O]
```

Built by T00; each run by the orchestrator on 2026-12-13 after T00 `[O]`:

```
node scripts/gate.mjs                    # the gate (architecture.md §6); fails while a module is missing
node scripts/gate.mjs --allow-missing    # passes with missing modules, listed as qualifications (10.4 s with none present)
node scripts/check-task.mjs T02          # per-task check: compile, the module's tests, a build of core + the module,
                                         #   the checks that need only it, a preview .tmp/T02/check.png (look at it)
node scripts/build.mjs [--only cafe] [--skip x] [--out build/x.blend]   # headless build -> build/cyberpunk_building.blend
node scripts/harness.mjs --only cafe --view cafe --out .tmp/T02/cafe.png [--res 960x540] [--samples 32] [--atmos] [--frame N]
                                         # one module on the neutral stage (1.5 s render at 960x540, 32 samples)
node scripts/harness.mjs --only none --view test_wall --out .tmp/x.png  # the stage alone
node scripts/test.mjs --module core      # in-Blender unit tests (54 pass for core, 0.7 s); --module <m> for yours
node scripts/gcg-evidence.mjs status     # the evidence harness (orchestrator only)
```

`--view` names (`core.layout.MODULE_VIEWS`): `hero`, `building`, `roof`, `cafe`,
`cafe_close`, `stairway`, `street`, `signs`, `figures`, `atmos`, `shots`, `test_wall`.
`--atmos` adds the `atmos` module and drops the stage's own brighter light (the stage is lit
brighter than the night so a module alone is readable).

Built by T08 (arguments as each tool's usage line gives them; corrected 2026-12-13 after review round 1, item 5) `[O]`:

```
node tools/render-stills.mjs [--blend FILE] [--shot hero,cafe] [--res WxH] [--samples N] [--out DIR] [--format jpg|png]
                                          # stills (default: every still at its own settings, build/cyberpunk_building.blend -> renders/stills)
node tools/render-loop.mjs [--blend FILE] [--frames a-b] [--res WxH] [--samples N] [--out DIR]
                                          # loop frames as PNG (default 1-288 -> renders/loop; ask 1-289 for the seam frame)
node tools/encode-loop.mjs [--frames DIR] [--out FILE|none] [--phone FILE|none]   # the loop MP4 and the phone copy
node tools/loop-seam.mjs [DIR]           # seam on DIR/frame_0001, 0145 and 0289.png (default renders/loop)
node tools/release-build.mjs <dir> [--frames-dir DIR] [--still-res WxH] [--still-samples N] [--loop-res WxH] [--loop-samples N]
                                          # .blend, stills, loop and phone copy into <dir>; frames into --frames-dir
                                          #   (default renders/release_frames), 1, 145 and 289 also kept in <dir>/frames
node tools/release-build.mjs <dir> --skip-build --resume   # continue an interrupted loop render with the same .blend
node tools/release-check.mjs <dir>        # release-file, release-stills, release-loop, release-phone
```

A full release build at the shots' own samples: about 20 minutes of stills, 80 minutes of loop
(64 samples, 16 to 17 s a frame) and 30 s of encoding `[O: T08, estimated from measured frames]`.

Live Blender (orchestrator only), through the MCP's `execute_blender_code`:
`exec(open(r"<repo>\scripts\mcp_rebuild.py").read(), {"CPB_ROOT": r"<repo>", "CPB_OPTIONS": {"view": "hero"}})`
rebuilds the scene from the scripts into the open session (options `only`, `skip`, `view`,
`frame`); it leaves Blender's preferences alone `[O]`.

### Who edits this file

The orchestrator. An agent that learns something the next agent needs writes it under
Surprises in its plan and says so in its report; the orchestrator carries it here.

### Source of truth, highest first

1. The operator's instruction in the session.
2. `architecture.md` for the design; the contract files in `src/cpb/core/` for interfaces.
   If the two disagree, stop and report it.
3. Blender's own behaviour at 5.2.2, read by running it (`bpy` introspection, a headless
   probe) over any snippet from memory or the web.
4. This file.
5. Your plan.

### Never

- Write a path your plan does not own (its frontmatter `owns`). Report a defect elsewhere.
- Write code for a task that has no plan.
- Change `src/cpb/core/**`, `scripts/**` or `stack.json` from any task but T00 (after T00,
  only by a contract change request).
- Run a git command that writes (`add`, `commit`, `stash`, `reset`, `restore`, `checkout`,
  `clean`). The orchestrator commits.
- Drive the live Blender through the MCP during a parallel wave. Parallel tasks use headless
  Blender only.
- Download an asset, use an asset library or a paid generator (the MCP's `generate_*`,
  `search_assets`, `import_asset`), or load an image file from outside the repository.
- Use a real brand, logo or trademark. Every name and advertisement is invented.
- Write a Python driver that is not a simple expression (it needs the user to allow scripts).
- Leave a Blender, ffmpeg or Node process running.

### This machine

- Windows 10, PowerShell 5.1 and Git Bash. In the Bash tool use forward slashes; heredocs
  mangle backslashes and quotes here, so write scripts with the Write tool, then run them.
- `core.autocrlf=true` machine-wide; `.gitattributes` pins LF and marks `.blend`, pictures
  and video binary.
- GPU: one RTX 4070 SUPER, 12 GB. Cycles uses CUDA; OptiX fails to compile on this driver
  `[N]`. Cycles prints `WARNING HIPEW initialization failed` at start: harmless `[O]`.
- Other sessions may run Blender or the GPU at the same time; a render's time is evidence
  only on an idle machine.
- Scratch goes in `.tmp/<task id>/` (ignored). Build output in `build/` (ignored).

## 2. How this run is governed

This build is run autonomously by an orchestrator under the `go-claude-go` skill. The rows
under "What is agreed" in `architecture.md` (§7) change only with the operator's approval.
An agent that finds one of them has to change records the evidence in its plan, sets the
plan `blocked`, and reports to the orchestrator first thing; it does not decide it.
Everything else (how a part is built, numbers in §5, approaches) is decided by the agent
and logged in its plan's Decision log. The run's record is `docs/RUN_LOG.md`, written only
by the orchestrator.

## 3. Blender 5.2 as observed here

### Running

- Headless: `blender -b --factory-startup -P script.py -- args`. Arguments after `--` are
  the script's (`sys.argv[sys.argv.index("--") + 1:]`) `[O]`.
- Device: `bpy.context.preferences.addons["cycles"].preferences.compute_device_type =
  "CUDA"`, `get_devices()`, set `use` on the CUDA devices, `scene.cycles.device = "GPU"`.
  Preferences are not stored in the `.blend`: set them in every headless run `[O]`, `[N]`.
  `core.render.configure` does it (T00).
- Render engine identifiers are `CYCLES`, `BLENDER_EEVEE`, `BLENDER_WORKBENCH`; there is no
  `BLENDER_EEVEE_NEXT` `[O]`. The enum read from `bl_rna` under-reports; assign inside
  `try/except TypeError` `[O]`.
- Speed: the look prototype (fog volume, glass, emission, 1,500 rain quads, bloom) rendered
  in 3.3 s at 960x540 with 64 samples `[O]`.

### Stale advice

| Advice you may remember | Reality at Blender 5.2.2 |
|---|---|
| `action.fcurves` | Gone: `'Action' object has no attribute 'fcurves'`. Use `act.layers[0].strips[0].channelbag(id.animation_data.action_slot).fcurves` `[O]`; `core.anim` wraps it |
| `scene.use_nodes = True` and `scene.node_tree` for the compositor | `scene.use_nodes` is deprecated (removal in 6.0). Make a `CompositorNodeTree` node group, set `scene.compositing_node_group` to it, give it an `Image` output socket and end in a `NodeGroupOutput` `[O]` |
| `glare.glare_type = "BLOOM"` | The Glare node's options are input sockets: `glare.inputs["Type"].default_value = "Bloom"`, and `Threshold`, `Strength`, `Size`, `Quality` likewise `[O]` |
| `material.use_nodes = True` | Deprecated (removal in 6.0); a new material already has a node tree with a Principled BSDF `[O]` |
| Find a node by its name (`nodes["Principled BSDF"]`) | Names are localised: find by type, `next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")` |
| Random Value node `outputs[1]` for a float | One output, named `Value`; index it by name `[O]` |
| Principled BSDF `Transmission`, `Emission` | `Transmission Weight`, `Emission Color`, `Emission Strength` `[O]` |
| `BLENDER_EEVEE_NEXT` | `BLENDER_EEVEE` `[O]` |

### Observed by T00

- A generated image whose pixels were never written does not pack: `pack()` does nothing,
  silently `[O: T00]`. Make images with `core.pixel.Canvas.to_image`; `core.runner` packs
  every image at the end of a build.
- The Mix node's sockets share names across data types (`A`, `B`, `Result` for float,
  vector and colour); by name you get the float one. Use identifiers (`A_Color`, `B_Color`,
  `Result_Color`, `Factor_Float`) through `core.materials.sock` `[O: T00]`.
- `Object.matrix_world` is stale until the depsgraph updates; `core.geom` computes the
  matrix itself for UVs `[O: T00]`.
- A Python error in a `-P` script fails the process only with `--python-exit-code 1`; the
  kit's runners pass it `[O: T00]`.
- `src/` reads no file at all: the `rebuild-from-source` check fails on `open(`,
  `images.load` and the like anywhere in `src/` `[O: T00]`. Tools in `tools/` may read
  render output; scene code may not.
- The checks find things by tags (`core.scene.TAGS`, set with `core.scene.tag(obj, key,
  value)`): `cpb_neon`, `cpb_hologram`, `cpb_figure`, `cpb_fog`, `cpb_rain`, `cpb_step`,
  `cpb_door`, `cpb_gallery`, `cpb_prop` (with a kind), `cpb_shot`, `cpb_glass`,
  `cpb_module_light`, `cpb_slot`, `cpb_part`, `cpb_instancer`. Read the docstrings in
  `scene.py` for which check reads each. An untagged thing is invisible to the checks.

### Observed in wave 1

- `Canvas.to_image(name)` replaces an image of the same name; a material made earlier keeps
  pointing at the removed image and renders pink. Make each material and its image once
  `[O: T03]`.
- `core.materials.is_emissive` reads a socket's current value, not its animation: a neon
  tube that starts the loop dark is not counted by `neon-present` `[O: T05]`.
- Hologram emission much above 2 turns pastel under AgX; about 1.8 keeps the colours. A
  uniform faint light cone reads as a solid glass box; a ray texture fixes it `[O: T05]`.
- `core.anim.wave` puts 8 keys in a cycle, so its `cycles` must divide 36 `[O: T06]`.
- `obj.parent = p` from Python leaves `matrix_parent_inverse` at identity: the child's
  location and rotation are in the parent's frame `[O: T06]`.
- For a one-sided clear sheet (an umbrella), Transparent mixed with Glossy reads better than
  Principled transmission `[O: T06]`.
- In Cycles 5.2.2 lights are hidden from camera rays but visible to rays through glass: a
  small point light renders as a white disc through a pane. Set `visible_transmission =
  False` on lights behind glass `[O: T02]`.
- The harness stage's ground is at z -0.27, so anything below z 0 shows in harness renders
  that the street's sidewalk hides in the full scene `[O: T02]`.
- `core.render.configure` resets `view_settings.look` to None; the whole grade lives in the
  compositor (`atmos.look`) `[O: T07]`.
- `atmos` builds first, so no other module's objects exist when it runs: steam rises from
  `layout.STEAM_VENTS`, drips hang from `layout.AWNING_EDGE` `[O: T07]`.
- Rain within 1.4 m of the active camera is culled through the Active Camera node, which
  re-evaluates when `scene.camera` changes; `atmos` sets `transparent_max_bounces` to at
  least 32 (rain, steam cards and holograms stack transparent layers) `[O: T07]`.
- Python's `open(p, "w")` writes CRLF on this machine: pass `newline=""` or `"\n"`.
  `.gitattributes` normalizes on commit, but scripts that hash files see the difference
  `[O: T02]`.
- A Bump node fed by a Closest-sampled height map shows nothing (the height is flat inside
  each texel); world-space normals through a Normal Map node set to World space work
  `[O: T04]`.
- `core.materials.wet_ground` reads its puddle mask on UVs; `street` maps it by world
  position so puddles stay where they were placed `[O: T04]`.
- A seeded `random.Random` draw can clump (seven TV windows on one wall); draw from a
  shuffled deck to keep a mix at its weights `[O: T04]`.
- Transmissive glass blocks a backdrop's glow from lighting sills and balconies outside;
  window panes have `visible_shadow = False` `[O: T01]`.
- `--extra-modules` appends to `cpb.__path__`, so it cannot shadow a module already in the
  tree: fault runs use full scratch copies of `src/` and `tests/` `[O: T01]`.
- `SLAB_EDGE` (T01) and `GALLERY_ZONE` (T03) overlap at z 4.0 to 4.35 across x 0.3 to 7.6;
  T01 builds no slab edge across the gallery zone and T03 hides the band with a kerb
  `[O: T01, T03]`.

### Observed by T08

- The street is 13 m wide: from inside it the whole building needs an 11 mm lens. The hero,
  holograms and loop cameras stand behind the opposite wall (y -19, -20, -17) and see past it
  through their clip start (7.9, 9.6, 6.2 m); `tests/shots` checks every point of the wall
  face and far-side props in each such frame is clipped. Fog still renders through them `[O: T08]`.
- The billboard (z 21 to 24.2) sits behind the parapet (z 20.1): from the street only its upper
  half shows; the roof still shows it whole `[O: T08]`.
- ffmpeg's `-stream_loop 4` over a PNG sequence drops a frame at each repeat from the second
  on, and the file still probes as 1440 frames. `encode-loop` joins five inputs with the
  concat filter instead `[O: T08]`.
- The build saves `scene.cycles.device = 'GPU'` (since review round 1; before, CPU): a Blender
  with a compute device set in its preferences uses it, one without renders on the CPU `[O]`.
- Two builds of the same source are not byte-identical (the .blend hashes differ), so
  `release-build --resume` refuses after a rebuild: resume only with `--skip-build` `[O: repair 1]`.
- `cafe-window-warm` had a thin margin after T08 (1.37 against 1.30); polish raised it to 1.60 `[O: T08, T09]`.
- Hero still, 3840x2160 at 256 samples: 159.9 s; loop frames at 1080p: 16 to 17 s at 64
  samples, 28 to 29 s at 128, and 128 looked the same as 64 on a 1:1 crop `[O: T08]`.

### Observed in polish (T09)

- A broad fill light lights the rain far more than the walls (the rain turned into a blue
  curtain). Cycles light linking to the module's own collection lights only that module and
  passes `rebuild-from-source`; an exclusion collection would fail it `[O: T09]`.
- An area light the fog can see draws a lit box in the haze: set `visible_volume_scatter =
  False` on fills `[O: T09]`.
- `dark-with-accents` now passes with a thin margin (median luminance 0.110 against 0.12, after
  polish lit the facade): more light on the hero can fail it. `cafe-window-warm` has room
  again (1.60 against 1.30) `[O: T09, gate 19:06]`.
- `CollectionObject` has no `.object` attribute `[O: T09]`.
- A file saved with `scene.cycles.device = 'GPU'` opened in a Blender whose preferences have no
  compute device (`--factory-startup`: `compute_device_type` NONE) renders, on the CPU; no error
  `[O: orchestrator, 2026-12-13 19:12]`.

### Animation and the loop

- Every animation is periodic over `core.anim.LOOP_FRAMES` (288 frames at 24 fps), so that
  frame 289 renders as frame 1. Use keyframes with a Cycles F-modifier, or Geometry Nodes
  with the Scene Time node. A keyframed node socket (`socket.keyframe_insert(
  "default_value", frame=f)`) animates a material `[O]`.
- Drivers only as simple expressions: `driver.is_simple_expression` is `True` for
  `frame * 0.1` and `sin(frame*0.1) + floor(frame/4)`, `False` for anything calling
  `__import__` `[O]`. The gate fails on a driver that is not simple.
- With `scene.cycles.use_animated_seed = False`, frame 25 of a 24-frame loop rendered within
  0.000071 (mean, 0-1) of frame 1 and frame 13 differed by 0.046 `[O]`.
- The Cycles F-modifier repeats with a period of last key minus first key: a loop needs a
  closing key at frame 289 equal to frame 1. Every `core.anim` writer adds it; hand-written
  keyframes must too `[O: T00]`.
- Something that moves an even number of whole periods per loop is back in place at frame
  145, half way. For rain, prefer an odd number of wraps per loop, so the mid-loop frame
  differs from frame 1 (the seam check compares them) `[O: T00]`.

### The pixel look

- Every image texture node uses `interpolation = "Closest"`. Images are made by
  `core.pixel.Canvas.to_image`, which packs them: the file must carry them (R1, R8).
- numpy row 0 is the top of a canvas; Blender's `image.pixels` starts at the bottom row:
  flip before `foreach_set` (the kit does) `[O]`.
- Flat shading everywhere; no Subdivision or Multiresolution modifier.

### The Blender MCP

- The live Blender is a single session on this desktop, started at 14:22 on 2026-12-13 with
  the add-on at protocol 19 (`up_to_date: true`) `[O]`. Only the orchestrator, or the one
  serial task it names (T08, T09), drives it.
- `execute_blender_code` runs Python in it; `look` renders through a camera (`mode=camera`,
  `shading=rendered`, 16 samples) `[O]`. Opening a `.blend` there with
  `bpy.ops.wm.open_mainfile` works `[O]`.
- The add-on's libraries and generators are all off; leave them off.

## 4. Plan files

### When a plan is required

- Every task in `architecture.md` §8 has a plan, written before its first line of code.
- After that, any change that spans several files, has more than one reasonable approach,
  or touches a contract, ownership or the gate gets a plan (a new one or a revision).
- Skip it only for a small fix inside a module you own that an existing check proves; note
  the fix under Progress in that module's plan.

### Where plans live

`plans/T##-slug.md`; `plans/README.md` is the index and holds RUN's `owns` list. Plans are
never moved, renamed or deleted.

### What a plan contains

A plan is self-contained (an agent with only the plan, this file, `architecture.md` and the
contracts can do the task) and living (kept current as the work goes). Frontmatter:

```yaml
---
id: T02-cafe
title: The coffee shop
status: ready        # draft | ready | in-progress | blocked | done | abandoned
depends_on: [T00]
owns: [plans/T02-cafe.md, src/cpb/cafe/**, tests/cafe/**]
reads: [architecture.md, AGENTS.md, src/cpb/core/**]
updated: 2026-12-13
---
```

Headings, in order: Purpose; Context and orientation; Scope; Interfaces; Plan of work
(milestones `M1`...); Validation and acceptance (ending with human checks); Idempotence and
recovery; Progress (dated checkboxes, and the count of failed repairs to any behaviour);
Surprises and discoveries; Decision log; Contract change requests; Outcomes and
retrospective. A short task leaves out headings it has nothing to say under.

### Status

| Status | Meaning |
|---|---|
| `draft` | Being written. No code yet |
| `ready` | Checked by the orchestrator against `architecture.md` and the contracts. May be executed |
| `in-progress` | Being executed. A `done` plan returns here if a defect is found in its paths |
| `blocked` | Waiting on a contract change, a dependency, or a decision that is the operator's. The reason is in Progress |
| `done` | Acceptance has run, evidence is in the plan, Outcomes is written |
| `abandoned` | Stopped on purpose, with the reason in Outcomes |

Status lives only in the plan's frontmatter. Bump `updated` with every change.

### Keeping a plan alive

Update Progress at every stop. Log surprises and decisions when they happen. If the plan
and the disk disagree, the disk wins and the plan is corrected. Once `ready`, run it
through; stop and report only for: a contract change you cannot work without; a change to
what is agreed; two failed repairs to the same behaviour (do not try a third of the same
kind); or the time your brief gave you running out.

### Deviations

- **Small course change:** amend the plan and add a Decision log entry.
- **Contract change needed:** do not work round it. File it under "Contract change
  requests" with the exact additive diff, set `blocked` if you cannot go on, and tell the
  orchestrator. T00's owner makes the edit.
- **A change to what is agreed:** do not decide it. Record the evidence, set `blocked`,
  report.
- **Defect in another task's paths:** do not edit it. Record it with evidence and report.
- **Acceptance:** never loosen a threshold to get a pass without a Decision log entry. A
  check is never relaxed to make the gate pass.

### Parallel tasks

1. Disjoint `owns` lists (`node scripts/plans-check.mjs` fails otherwise).
2. Shared files have one owner: T00 owns `core`, `scripts`, `stack.json`, the test runner
   and the scene checks; the orchestrator owns RUN's files.
3. Contracts freeze before parallel work starts.
4. One executor per plan.
5. Shared resources are the orchestrator's: the live Blender. Headless Blender processes
   are each task's own; scratch goes in `.tmp/<task id>/`.
6. Use the per-task check while siblings run; the whole gate is the orchestrator's.
7. No git command that writes.

### On completion

Run the acceptance list and paste short evidence into the plan; write Outcomes, including
what was not verified; set `status: done`; bump `updated`. Do not extend scope quietly.

## 5. Definition of done

Before a task is reported done, each from a run the agent made itself:

- The plan's acceptance list passes, with the evidence in the plan.
- `node scripts/check-task.mjs <id>` exits 0.
- The agent looked at its part in a harness render (a PNG it opened and viewed) and wrote
  down what it saw, at a wide and a close view.
- The report lists what ran and the result, what was looked at and seen, and what was not
  verified.

Never claim a check you did not run. A check proves only what it tested.

## 5a. Release file names

Fixed for the evidence contract (`.gcg/contract.json`): `docs/release/cyberpunk_building.blend`,
`docs/release/stills/<shot>.jpg`, `docs/release/cyberpunk_building_loop.mp4`,
`docs/release/cyberpunk_building_loop_phone.mp4`. `tools/release-check.mjs docs/release`
reports the cases `release-file`, `release-stills`, `release-loop`, `release-phone`.

## 6. Git

- Branch `main`, direct commits. Subjects open with the plan's id (`T02: ` or `T02 M2: `) or
  `RUN: `; ASCII only, at most 72 characters; no AI attribution (the hook refuses it).
- The orchestrator commits, by path, each finished unit; agents never write to git.
- The repository is public under the MIT licence since 2026-12-14 (`plans/T12-public-release.md`),
  so a push to `main` publishes; nothing deploys from it. Push only when the operator asks.
  The `pre-push` hook (kit 1.1) scans every tracked file, binary ones as bytes, for home
  paths, machine names and credentials: never write the account name, a home folder path
  or the machine's name in a tracked file (use paths relative to the repository). A `.blend`
  saved from factory startup carried the user's Documents folder until `src/build.py`
  cleared it (T00, Surprises 15); the released v1.0.0 file still holds that one path and is
  allowed in `.githooks/safety-allow` (`docs/GOVERNANCE.md`).
- Hooks: `git config core.hooksPath .githooks` in a fresh clone.
- Not tracked: `.tmp/`, `build/`, `out/`, `renders/`, `*.blend1`, `.gcg/runs/`,
  `.gcg/assessments/`, and the showcase film `showcase/cyberpunk_building_showcase.mp4`
  (`node showcase/showcase.mjs render`, `audio`, `assemble` rebuild it; T11).
- The rest: `docs/GOVERNANCE.md`.

## 7. Sources

Read for this build, 2026-12-13:

- Blender 5.2.2's own API, by introspection in headless probes (`.tmp/proto/probe_api.py`,
  `probe_anim.py`): engines, compositor node group, Glare sockets, layered actions,
  driver simple expressions.
- The Blender MCP's tool descriptions and `get_addon_status` output.

Carried over: `banana_animation/README.md` and `render.py` (CUDA works, OptiX fails; GPU
preferences set per run).
