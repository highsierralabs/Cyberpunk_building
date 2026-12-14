---
id: T00-foundation
title: Foundation - the kit, the contracts, the build, the checks, the gate
status: done
depends_on: []
owns: [plans/T00-foundation.md, stack.json, scripts/**, src/build.py, src/harness.py,
       src/cpb/__init__.py, src/cpb/core/**, tests/run_tests.py, tests/core/**,
       tests/checks/**]
reads: [architecture.md, AGENTS.md]
updated: 2026-12-14
---

# T00: Foundation

## 1. Purpose

Nothing a viewer sees yet, but everything the seven module tasks stand on: a shared kit that
makes pixel textures, low-poly meshes, the build's materials and periodic animation the same
way everywhere; the frozen layout that tells every module where its part of the street is; a
build that turns the modules into one `.blend`; a harness that shows one module alone; and
the checks and gate that say whether the scene keeps its promises (`architecture.md` §1 and
§6).

## 2. Context and orientation

- Read `architecture.md` §1, §3, §4, §5, §6 and `AGENTS.md` first. §3 gives the coordinate
  frame and the massing as starting values; this task wrote them into `layout.py`, which is
  now the authority.
- Blender runs headless: `blender -b --factory-startup -P <script> -- <args>`. The path is
  in `stack.json` (`blender.candidates`, or the `BLENDER` environment variable first).
- All scene code is Python inside Blender (3.13, numpy 2.3.4, no pip). All tooling is Node
  24 with no dependencies.
- The prototypes in `.tmp/proto/` show working code at Blender 5.2.2; the kit was written
  from them, not imported.

## 3. Scope

Owned: the paths in the frontmatter. Read-only: everything else. `scripts/plans-check.mjs`
and `scripts/gcg-evidence.mjs` were copied from the skill and are not edited.

Not this task: any module's content (`building` ... `shots`). The build and the harness run,
and the checks report, with any of the modules missing.

## 4. Interfaces (as built; the contract files are the authority)

**`src/cpb/core/`** (every public function and class has a docstring and is named in a
`tests/core` test; `test_coverage.py` enforces both):

- `layout.py` (pure Python): `Box`, `SignSlot`, `FigureAnchor`, `View`, `Gallery`, `Flight`,
  `Stair` (frozen dataclasses); `FLOOR_LEVELS` (0, 4.2, 7.2, 10.2, 13.2, 16.2), `EAVES_Z`
  19.2, `BUILDING`, `FACADE_DEPTH` 0.4, `PIERS` (left, middle, right), `SLAB_EDGE`, `BAYS`
  (`cafe`, `stair`), `STOREFRONT`, `CAFE_ROOM`, `AWNING`, `AWNING_EDGE` (where drips hang),
  `GALLERY_ZONE` (stairway's facade face and galleries, z 4.0 to 10.2), `GALLERIES` (levels
  0 and 1), `STAIR` (two flights in a 1 m lane y -2.5..-1.5, rise 0.2, run 0.25, three
  landings, `foot`, `gallery_landings`), `STAIR_FOOTPRINT` (sidewalk area kept clear by
  street), `STREET` bands (sidewalk, curb, gutter, road, far_sidewalk, opposite_wall),
  `NEIGHBOURS`, `CABLE_ANCHORS`, `STEAM_VENTS`, `SIGN_SLOTS` (10 slots, each with its
  module), `FIGURE_ANCHORS` (7, each with pose, `support` module and `seat_height`),
  `MODULE_VIEWS` (hero, building, roof, cafe, cafe_close, stairway, street, signs, figures,
  atmos, shots, test_wall), `facing(heading)`, `slots_for(module)`,
  `anchors_supported_by(module)`, `floor_of(z)`. No list of shot names: the checks find
  cameras by the `cpb_shot` tag.
- `palette.py`: `COLORS` (sRGB hex), `NEON_SET`, `SKIN_RANGE`, `CLOTH_RANGE`, `hex_of`,
  `srgb` (for canvases), `linear` and `rgba` (for sockets and lights), `to_linear`,
  `to_srgb`, `mix`, `is_warm`.
- `font.py`: 5 x 7 glyphs for A-Z, 0-9, 22 symbols, and 28 invented katakana-like glyphs at
  U+E000 onward (`KANA_CHARS`, `kana(n, seed)`), `glyph`, `has_glyph`.
- `pixel.py`: `TEXEL_DENSITY` 32, `MAX_SIZE` 256, `SHEET_MAX` (2048, 256), `INTERPOLATION`
  "Closest"; `Canvas(w, h, fill)` with `fill`, `rect` (also outline, alpha blend), `pixel`,
  `line`, `gradient`, `noise`, `dither` (Bayer or seeded), `stamp`, `text`, `vtext`,
  `flip_x`, `copy`, `to_image(name, data=False, sprite_sheet=False)` (rows flipped, packed,
  refuses over-size); `SpriteSheet(fw, fh, frames)` with `frame(i)` views and `to_image`;
  `text_size`, `texels_for`, `color`.
- `materials.py` (get-or-create by name; a second call returns the first material):
  `pixel_surface`, `plain`, `neon` (shared `core.neon.<hex>.<strength>` without a name),
  `neon_flicker`, `glass` (shared `core.glass`), `metal` (shared `core.metal.<hex>`),
  `wet_ground` (marks `cpb_wet`), `emissive_backdrop`, `hologram(name, image, frames,
  hold=3, sequence=None, ...)` (frame index in Value node `cpb_frame`, CONSTANT keys + Cycles
  modifier; `len(sequence) * hold` must divide 288); helpers `image_node` (Closest),
  `texture_size`, `emission_socket`, `frame_socket`, `is_emissive`, `sock`.
- `geom.py`: `box`, `box_from`, `prism` (tapers to a cone), `extrude`, `tube` (parallel
  transport), `panel`, `slot_panel`, `mesh_object`, `catenary`, `box_uv`, `fit_uv`,
  `set_flat`, `face_count`, `world_bounds`. Names get the module prefix from the `Ctx`;
  every mesh is flat; box UVs are world-scaled at the texel density from the material's
  `cpb_tex` image size.
- `anim.py`: `FPS` 24, `LOOP_FRAMES` 288, `FRAME_START` 1, `FRAME_END` 288, `phase`,
  `loop_frame`, `divides`, `periods`; writers `stepped`, `write_pattern`, `smooth`, `wave`,
  `flicker` (each adds the Cycles modifier and a closing key at 289); `flicker_pattern`
  (steady, buzz, stutter, dead, blink, surge); readers `fcurves`, `fcurve`, `curve_for`,
  `evaluate`, `is_periodic`, `drivers` (Blender 5 layered actions).
- `scene.py`: `MODULES` (registry order), `TAGS` (the vocabulary, each with the check that
  reads it), `tag`, `tag_value`, `tagged`, `Ctx` / `make_ctx` (scene, module, collection,
  prefix, `rng`, `np_rng`, options; `name`, `link`, `child_rng`, `objects`),
  `module_collection`, `collection_name`, `prefix_of`, `seeded`, `np_seeded`, `wipe`,
  `setup_scene` (loop frames, fps, a dark `core.world`), `build_info`, `modules_present`.
- `render.py`: `configure(scene, engine, samples, resolution, ..., set_device=True)` (Cycles,
  AgX, `use_animated_seed = False`, CUDA or a printed CPU fallback; `CPB_FORCE_CPU=1` forces
  the fallback), `use_gpu`, `last_device`, `camera_from_view`, `look_at`, `render_camera`,
  `luminance`.
- `runner.py`: `run(scene, only, skip)` (the build loop; prints a line per module; packs every
  image; stores `scene["cpb_build"]`), `fresh`, `pack_images`, `add_module_path` (test-only
  toy modules), `reload_cpb`.
- `stage.py`: the harness's neutral stage (`CPB_stage`, `stage.` names), the pixel test wall,
  and a translucent massing ghost of the whole layout (`--massing`).

**Tags** (`core.scene.TAGS`): `cpb_neon`, `cpb_slot`, `cpb_hologram`, `cpb_figure`,
`cpb_fog`, `cpb_rain`, `cpb_instancer`, `cpb_step`, `cpb_door` (gallery level),
`cpb_gallery`, `cpb_prop` (kind), `cpb_part` (kind: neighbour_left, neighbour_right,
opposite_wall, cable, sidewalk, road, counter, window_bar, table), `cpb_shot`, `cpb_glass`,
`cpb_module_light`.

**Entry points:** `src/build.py` (`--out`, `--only a,b|none`, `--skip`, `--extra-modules`),
`src/harness.py` (`--only`, `--view`, `--out`, `--res`, `--samples`, `--atmos`, `--frame`,
`--cam "x,y,z;tx,ty,tz;lens"`, `--massing`, `--save`, `--extra-modules`),
`tests/run_tests.py` (`--module`, `--result`; each test in a wiped scene; `unittest.SkipTest`
skips), `tests/checks/run_checks.py` (`--result`, `--module X|all`, `--ids`, `--outdir`,
`--res`, `--samples`, `--root`), `scripts/mcp_rebuild.py` (exec'd in the live Blender with
`CPB_ROOT` and optional `CPB_OPTIONS` in its globals).

**Scene checks** (`tests/checks/checks_r*.py`, framework `cpb_checks.py`): `file-reopens`,
`cameras-render` (R1); `cafe-structure`, `cafe-window-warm`, `stair-reaches-galleries` (R2);
`neon-present`, `holo-animated`, `atmosphere-present`, `dark-with-accents` (R3);
`pixel-textures`, `low-poly` (R4); `street-dressing`, `figures-placed` (R5);
`rebuild-from-source` (R8). A module contributes checks with `tests/<module>/checks_*.py`
that import `cpb_checks` and register with `@check(...)`; `Env.render(key, camera, frame)`
renders at check size.

**Scripts:** `lib/blender.mjs`, `lib/steps.mjs`, `build.mjs`, `harness.mjs`, `test.mjs`,
`check-task.mjs <Tnn>`, `gate.mjs [--allow-missing]`, `py_compile_all.py`,
`mcp_rebuild.py`.

## 5. Plan of work

**M1. Kit, layout and the pixel look.** Done; see Progress.

**M2. The build and the harness.** Done; see Progress.

**M3. Checks and the gate.** Done; see Progress and the fault table.

## 6. Validation and acceptance

All run by this task on 2026-12-13, outputs abridged:

- `node scripts/plans-check.mjs --unowned` -> `OK`.
- `node scripts/test.mjs --module core` -> `[test] 54 passed, 0 failed, 0 skipped in 0.7 s`;
  `test_coverage.py` passes, so every public function and class of `core` has a docstring
  and is named in a test.
- `node scripts/build.mjs` -> eight `[build] <module>: not present` lines, `[build] total: 0
  objects, 0 modules present, 8 not present`, `saved build\cyberpunk_building.blend (0.5 MB)`.
- `node scripts/harness.mjs --only none --view hero --out .tmp/T00/hero.png` -> rendered on
  CUDA in 1.5 s; looked at (see Outcomes). `--view test_wall` (close) looked at: hard-edged
  texels.
- `node scripts/gate.mjs --allow-missing` -> `GATE PASS in 10.3 s (budget 600 s)`, then "The
  pass is qualified:" with `modules not present: atmos, street, building, cafe, stairway,
  signs, figures, shots` and each skipped case with its reason.
- `node scripts/gate.mjs` -> `[gate] modules-present FAIL  not present: atmos, street,
  building, cafe, stairway, signs, figures, shots` and `GATE FAIL in 10.4 s (budget 600 s):
  modules-present`.
- `node scripts/gate.mjs --extra-modules .tmp/T00/toy` (eight toy modules in scratch, not the
  tree) -> `14 cases: 14 pass, 0 fail, 0 skip; device CUDA`, `GATE PASS in 13.8 s`, qualified
  by the toy path.
- `node scripts/check-task.mjs T00` -> `T00 PASS in 13.3 s`.
- Each scene check case seen to fail on a fault built for it: the table below.

Human check: the pixel test wall, close up, reads as pixels (looked at, Outcomes).

### Fault table

Each fault was planted in a copy of the good toy build (`.tmp/T00/faults/<fault>.blend`, by
`.tmp/T00/faults/inject.py`) and the one case built for it run on that copy. Control: the
unchanged copy passed 14 of 14.

| Case | Fault | Seen to fail | What the case said |
|---|---|---|---|
| file-reopens | an image unpacked to an outside file | yes | image street.pavers is not packed (source FILE); 1 external file paths |
| file-reopens | a Python driver (`__import__('math').sin(frame)`) | yes | driver on location needs Python; Blender blocked a script when the file opened |
| cameras-render | a black camera (clipped to nothing, black world) | yes | shot_cafe is black (mean 0.0003, p99 0.004) |
| cafe-structure | the panes' `cpb_glass` tags removed | yes | street-facing glass 0.0 m2 < 12 |
| cafe-window-warm | the café's lamps cold blue and dim | yes | window luminance 0.153 against the wall's 0.147 |
| stair-reaches-galleries | treads 10 to 12 of flight 1 removed | yes | gallery 0: a rise of 0.80 m at z 1.80 |
| neon-present | the shared neon materials at strength 0 | yes | neon in 1 slots < 5 |
| holo-animated | the holograms' frame index animation cleared | yes | 0 animated holograms < 3 |
| atmosphere-present | rain speed off by 7 % (no longer whole wraps a loop) | yes | frame 289 differs from frame 1 by 14.4 m |
| dark-with-accents | world strength 40 | yes | median luminance 0.184 > 0.12 |
| pixel-textures | one image node set to Linear | yes | material street.pavers: cpb_tex samples Linear |
| low-poly | smooth-shaded faces on one object | yes | street.bin has smooth-shaded faces |
| low-poly | a Subdivision modifier | yes | building.upper has a SUBSURF modifier |
| street-dressing | the vending machine removed | yes | 0 vending_machine < 1 |
| figures-placed | the barista moved 1 m | yes | barista is 1.00 m across from its anchor |
| rebuild-from-source | an object `Cube` in the scene's root collection | yes | object Cube is in Scene Collection |
| rebuild-from-source | `import urllib.request` in a scratch copy of `src/` (`--root`) | yes | source reads the network or an outside file at src/cpb/core/palette.py:125 |

Gate-level behaviour also seen: without `--allow-missing` the gate fails naming the missing
modules; with `CPB_FORCE_CPU=1`, `cameras-render` passed with `qualified: rendered on the
CPU: CPB_FORCE_CPU=1`; under `GCG_RUN_ID` and `GCG_RESULT` the gate wrote a `gcg-result/1`
file (environment blender 5.2.2, device CUDA, platform, node, mode; 19 cases with plain ids)
and a toy module built by it saw `GCG_RUN_ID=None GCG_RESULT=None`; a check file in a
module's test folder (`tests/shots/checks_demo.py` in a scratch copy of the tree) was found
and run.

## 7. Idempotence and recovery

Everything writes into `build/` or `.tmp/` and can be deleted. A build always starts from
an empty scene (`--factory-startup`, then `scene.wipe`). The gate deletes and rewrites
`.tmp/gate/` and `build/gate/`; the per-task check writes only `.tmp/<Tnn>/`.

## 8. Progress

- [x] 2026-12-13 15:00 Read AGENTS.md, architecture.md, this plan, the prototypes and the
  module plans T01 to T08. Probed Blender 5.2.2 (`.tmp/T00/probe.py`): packing, colour
  spaces, `blend_paths`, layered-action F-curves, Cycles modifier period, `sys.exit` code.
- [x] 2026-12-13 15:15 M1: `core` (layout, palette, font, pixel, materials, geom, anim,
  scene, render, runner, stage). Views framed against a massing render of the layout and
  adjusted (hero, building). Test wall rendered close: hard-edged texels.
- [x] 2026-12-13 15:20 M2: `src/build.py`, `src/harness.py`, `scripts/build.mjs`,
  `harness.mjs`; a build with every module missing; toy modules on an extra path appear in
  the build and their own collections (`tests/core/test_runner.py`, and the eight toys in
  `.tmp/T00/toy/`).
- [x] 2026-12-13 15:30 M3: runner, the 14 checks, `check-task.mjs`, `gate.mjs`; every case
  seen to fail on its fault (table above); gate under ten minutes (10.3 s on the tree,
  13.8 s on the toy scene).
- [x] 2026-12-13 15:32 `scripts/mcp_rebuild.py` tested headless by `.tmp/T00/mcp_sim.py`,
  which execs its text with `CPB_ROOT` in the globals as the MCP would, into a Blender holding
  a stray object, a user text block and a stale `cpb` import: the stale module was replaced,
  the stray object removed, the text kept, eight toy modules built, the preview camera set,
  Cycles preferences untouched (`compute_device_type` stayed `NONE`). Run as `-P` with no
  toys it reported all eight modules not present.
- Repairs (each fixed at the first attempt, none repeated): six unit tests wrong or
  over-strict on the first run (UV span over all faces, float32 location, camera matrix
  before depsgraph update, an unedited generated image not packing, emission threshold,
  street bands overlapping); the rain check compared mid-loop (fixed, see Surprises);
  `read_png` moved out of `src/` so the source scan stays strict; a test that assumed no
  module exists rewritten to swap the registry. Failed repairs to one behaviour: 0.
- [x] 2026-12-13 18:13 Five scene cases tightened after the planted-fault run 2026-12-13 (each
  fault had passed the whole gate; no new case id; each now fails on its fault, the tree's gate
  passes in 71.5 s):
  - `cafe-structure` (checks_r2.py): a warm light counts only if rendered and visible to
    diffuse and glossy rays (fault: café lights with diffuse/glossy off; product 13 counted).
  - `neon-present` (checks_r3.py): a tube counts only if its emission colour's saturation is
    at least 0.6 (fault: every tube white; product 63 of 76 coloured, 0.93 to 0.99, in 9 slots).
  - `holo-animated` (checks_r3.py): the frame index must reach the image node's Vector through
    inputs their nodes read (fault: index linked into the Floor node's unused input).
  - `atmosphere-present` (checks_r3.py): each fog volume's densest density at least 0.005
    (fault: densities a thousand times smaller; product haze 0.018, ground fog 0.065).
  - `figures-placed` (checks_r5.py): every mesh under a figure root rendered and seen by the
    camera (fault: every figure part hide_render; product 156 meshes).
- [x] 2026-12-13 review round 1 (repair executor), items 9 and 14-16:
  - item 9: `src/build.py` prints the absolute path when `os.path.relpath` raises (another
    Windows drive). A build to a drive letter substituted for a scratch folder (removed after)
    printed "saved Q:\x.blend" and exited 0.
  - items 14-16: each check failed on a fault planted in a scratch copy of `src/` and
    `tests/` outside the tree, and passed on the tree in the gate below; the HEAD version of
    each check passed the same fault.

    | check | fault | HEAD check | new check |
    |---|---|---|---|
    | `cafe-structure` (C20) | the panes' Transmission Weight 0 | PASS | FAIL: 10 panes are not clear glass, e.g. cafe.pane_0 |
    | `file-reopens` (C21) | `CPB_signs` hide_render | PASS | FAIL: CPB_signs hidden from render |
    | `file-reopens` (C21) | `CPB_figures` excluded in the view layer | | FAIL: CPB_figures excluded in view layer ViewLayer |
    | `rebuild-from-source` (C22) | `np.load("heights.npy")` in `street/__init__.py` | PASS | FAIL: src/cpb/street/__init__.py:20 |

    The widened scan caught 17 of 17 sample reads (numpy's readers, `from numpy import load`,
    `Path.read_text`/`read_bytes`/`open`, `import os, socket`, urllib, `requests.request`,
    `socket.create_connection`, `__import__("socket")`) and matches nothing in `src/` or
    `tools/` (`socket` alone is a node socket there, so only the module's functions count).
  - gate: node scripts/gate.mjs GATE PASS in 66.3 s: 114 unit tests pass, 15 scene checks pass (dark-with-accents median 0.099 against 0.12, accents 2.3%; cafe-window-warm 0.254 against 0.159; loop-seam 0.00001 and 0.1022).
- [x] 2026-12-14 After the release, before going public (operator's direction): a scan of
  every blob in the history found the account name once, in the released `.blend`:
  `C:\Users\<account>\Documents`, the folder of the Shading workspace's file browser, which
  factory startup sets (Surprises 15). `src/build.py` now points every file browser at the
  file's own folder before saving (T00-D16). Evidence: a build to `.tmp/T12/check.blend`
  holds neither the account name, the machine name nor a `C:\Users\` path (0, 0, 0); the
  released file still holds one of each, as before (left as released, by the operator's
  choice); reopened, the new file's browser folder reads `//`. Gate below.

## 9. Surprises and discoveries

For the orchestrator to carry into AGENTS.md where useful:

1. **A generated image whose pixels were never written does not pack**: `im.pack()` leaves
   `packed_file` None and `source` GENERATED, silently [O]. After a pixel write it packs and
   `source` becomes FILE. `runner.pack_images` touches such an image first.
2. **The Cycles modifier's period is last key minus first key** [O]: keys at 1..20 repeat
   every 19 frames. A loop needs a closing key at frame 289 equal to frame 1; every
   `core.anim` writer adds it.
3. **The Mix node's sockets share names across data types** (`A`, `B`, `Result` for float,
   vector and colour); by name you get the float one. Use identifiers (`A_Color`,
   `B_Color`, `Result_Color`, `Factor_Float`): `materials.sock` [O].
4. **`Object.matrix_world` is stale until a depsgraph update** [O]; `geom` computes the
   matrix itself for box UVs (no `view_layer.update()` per object, which would be slow).
5. `--python-exit-code 1` is what makes a Python error fail Blender's process;
   `sys.exit(3)` in a `-P` script exits Blender with 3 [O]. Every runner uses both.
6. **Rain that falls an even number of column heights a loop is back in place at frame
   145** (the toy rain fell 4 heights a loop) [O]. `atmosphere-present` compares frame 1
   with frame 8 for motion. T07 and T08: `loop-seam`'s "frame 145 differs from frame 1"
   rests on everything else in the picture; an odd number of rain wraps a loop helps it.
7. **The Bash heredoc mangled `\\n` in a Python replace script** so the replacement silently
   did not match [O]; the Edit tool was used instead (AGENTS.md already warns).
8. **R3 has four cases** in `architecture.md` §6 (`neon-present`, `holo-animated`,
   `atmosphere-present`, `dark-with-accents`), one over the three-per-commitment budget. All
   four are kept because §6, T05's and T07's plans and the brief name each; the orchestrator
   decides in the evidence contract whether one is mapped elsewhere or dropped.
9. **Seventeen faults were planted** (fourteen cases, plus the second faults this plan's M3
   names: a Python driver, a Subdivision modifier, a source read), against §6's "twelve at
   most" planted faults. Nine of the twelve output paths of §6 are T00's; stills, the seam
   and the video file are T08's.
10. **T08's plan says `tests/shots/` contributes `cameras-render`**; that case is already in
    `tests/checks/checks_r1.py` (as this task's brief asked), and a second registration of
    the same id raises. T08 should contribute `loop-seam` (and its shot checks) only.
11. The harness stage is lit brighter than the night (a 30 kW area key 25 m away, a dim blue
    world) so one module alone is readable; with `--atmos` the stage's world and lights are
    left out and atmos's are used.
12. `mcp_rebuild.py` does not touch Cycles' device preferences: in the operator's Blender
    they would persist when Blender saves its preferences. The live session renders on
    whatever device the operator has set.
13. `src/` reads no file at all (`rebuild-from-source` scans for `open(`, `images.load` and
    the like), so the PNG reader the checks need is in `tests/checks/cpb_checks.py`, not in
    `core.render`.
14. The plan's §4 mentioned `core.layout.SHOT_NAMES`; per the brief there is none
    (`test_no_shot_list_in_layout`), and the checks find shots by `cpb_shot`.
15. **A file saved from factory startup carries the user's Documents folder** [O,
    2026-12-14]: the Shading workspace has a file browser whose `params.directory` factory
    startup sets to it, and the file keeps it. The field is a fixed buffer saved whole:
    writing `//` over it left `Users\<account>\Documents` behind the terminator, so it is
    first overwritten with a longer neutral string. The kit's `pre-push` scan did not report
    the path in the `.blend` when the release was pushed.

## 10. Decision log

| Id | Decision | Why |
|---|---|---|
| T00-D1 | The street's far side is a 1.5 m far sidewalk with the opposite wall's face at y = -13 (§3 had the wall "beyond" y = -11.5); road y -11.5..-4.1, gutter -4.1..-3.7, curb -3.7..-3.5 | The hero camera needs distance: on the far sidewalk (y -12.6) a 16 m wide, 24 m tall building and its sidewalk fit a 16:9 frame at 11.5 mm with a 0.19 lens shift (verticals kept). Seen in the massing render |
| T00-D2 | Piers 0.4 m at the corners and 0.6 m between the bays; bays are the spans between them; slab edge z 4.0..4.35; storefront x -7.4..-0.5 up to z 3.05; awning z 3.1..3.35, 1.6 m deep; café sign band z 3.4..3.95 | Gives T01 a frame, T02 a storefront and a sign band that do not overlap (tested) |
| T00-D3 | The stair is two flights in a 1 m lane in front of the galleries (y -2.5..-1.5), both rising to +X, the second above the first; rise 0.2 m, run 0.25 m; landings at the right end of gallery 0, its left end, and on gallery 1 | A switchback in one lane would put the second flight on the first's head; this way every point of flight 2 is at least 2 m above flight 1 (tested), it reads from the street, and the galleries stay clear for the doors |
| T00-D4 | Figure anchors: `pos` is the floor point under the pelvis, `seat_height` the seat's top for sitting poses, `support` the module that builds the floor or seat; heading 0 faces the street, counter-clockwise | One convention for T02, T03, T04 (who build under the figures) and T06 |
| T00-D5 | `vertical_banner` at z 10.6..18.6 on the right corner, angled 37 degrees toward the street; `facade_holo` floats 0.7 m in front of the café side's upper facade | Clears gallery 1 and its railing; faces the hero camera |
| T00-D6 | No list of shot names in `layout`; cameras are found by `cpb_shot` | The brief; T08 owns the shots |
| T00-D7 | Check thresholds: not black = mean luma >= 0.004 and p99 >= 0.05; different = mean abs difference >= 0.01; dark = median luma <= 0.12 (display values) and >= 1 % of pixels with max channel >= 0.5 and saturation >= 0.5; café window luma >= 1.3 x the wall bands left, right and below, and >= 0.05, red >= 1.15 x blue; glass >= 12 m2 facing the street; >= 10 interior objects; >= 2 warm lights; neon in >= 5 slots with >= 1 flickering; >= 3 holograms; rain seam <= 0.1 mm and moved >= 1 mm 7 frames on; step rise <= 0.25 m; props: vending machine 1, bicycles 2, bin 1, steam vent 1; cables >= 3; figures within 0.3 m across and 0.5 m up, >= 40 faces | §5's numbers where it has them (median 0.12, 1 %), T02's (12 m2), T03's (rise), T05's slot list; the rest set so the toy scene passes and each planted fault fails. Each is a module constant in its check file |
| T00-D8 | The café's "wall around" its window is the bands to the left, right and below, not above | Above the storefront is the café's own neon sign, which would make the wall brighter than the window |
| T00-D9 | The module-boundary rules (objects in their module's collection, prefixed names) are part of `rebuild-from-source`, not a case of their own | They say the file is made only by the modules' build (R8) and the budget has no room for a fifteenth case |
| T00-D10 | `file-reopens` also fails on an image node without an image (renders pink) and on a text registered to run on load | Both break R1's "opens and renders as delivered" without a missing file |
| T00-D11 | Canvases hold sRGB-encoded values and images are sRGB; `data=True` makes a Non-Color mask | Colours drawn as in a paint program; masks stay linear |
| T00-D12 | `setup_scene` gives every build a near-black `core.world` until atmos sets its own | A build without atmos was lit by Blender's grey default world |
| T00-D13 | The gate's cases: one per member (plans-check, py-compile, unit-tests, build, modules-present) and one per scene check, plain ids; `scripts/` is byte-compiled too | The brief's result form; `mcp_rebuild.py` and `py_compile_all.py` are Python too |
| T00-D14 | `check-task` builds nothing for T00 and the whole scene for T08; module tasks build core plus their module and run the checks of scope "module" whose needs are only that module | `cameras-render` and `dark-with-accents` judge the whole scene, so only the gate (and T08) run them |
| T00-D15 | Toy modules and planted faults live in `.tmp/T00/`; `--extra-modules DIR` (build, harness, tests, gate, check-task) adds a directory to `cpb.__path__` for them, and the gate prints it as a qualification | The checks had to be seen passing on a whole scene and failing on each fault without writing any module's paths |
| T00-D16 | (2026-12-14) `src/build.py` points every file browser at `//` before saving, overwriting the whole field first | A saved file must not carry a home-folder path (AGENTS.md §6); the repository goes public. The released v1.0.0 file is not rebuilt: the operator chose to publish it as released |

## 11. Contract change requests

None.

## 12. Outcomes and retrospective

Delivered: the kit and contracts in `src/cpb/core/` (11 modules), the build and the dev
harness, the unit test runner and 54 core tests, the scene-check framework with its 14
cases, the per-task check, the gate (with `--allow-missing`, qualification lines and the
`gcg-result/1` file), and `scripts/mcp_rebuild.py`.

Looked at (PNG files opened):

- `.tmp/T00/hero.png` (`--only none --view hero`): the dark-blue stage, the ground, and the
  pixel test wall at the facade's base right of centre, small at that distance.
- `.tmp/T00/test_wall_close.png` (`--view test_wall`): the alphabet, digits, symbols and the
  invented glyphs in single-texel strokes; every texel a hard-edged square with no blur
  between texels; the one-texel checker at the top crisp. Reads as pixels.
- `.tmp/T00/hero_massing.png` and the nine-view sheet `.tmp/T00/views_sheet.png`
  (`--massing`): every view frames its part: the facade up to the roof billboard, the roof,
  the storefront with its awning and sign band, the stair flights and both galleries, the
  street from low down, the slots, the figure markers.
- `.tmp/T00/toy_hero.png` (eight toy modules with atmos, hero view): rain streaks, fog, the
  neon slots glowing, three sprite holograms showing their frame, the warm café behind glass,
  the stair and galleries: the kit's neon, hologram, glass, wet-ground, fog and rain paths
  render together.
- `.tmp/T00/trials/T02/check.png` (the per-task preview on the toy café): the storefront
  framed, the warm room through the panes.

Not verified:

- `mcp_rebuild.py` in the live Blender through the MCP (the orchestrator's; it was run
  headless only, as the brief asked).
- The checks on real module content: only on toy modules. Thresholds (T00-D7) may need a
  decision-log change when the real scene arrives; none may be loosened silently.
- Render times and the ten-minute gate on the full real scene (10.3 s on the tree today,
  13.8 s on the toy scene).
- The evidence runner itself reading the gate's result file (no contract exists yet); the
  file was checked against the runner's reader rules by reading its source.
- The CPU fallback path only by forcing it (`CPB_FORCE_CPU=1`); no machine without CUDA was
  tried.
