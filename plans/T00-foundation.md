---
id: T00-foundation
title: Foundation - the kit, the contracts, the build, the checks, the gate
status: draft
depends_on: []
owns: [plans/T00-foundation.md, stack.json, scripts/**, src/build.py, src/harness.py,
       src/cpb/__init__.py, src/cpb/core/**, tests/run_tests.py, tests/core/**,
       tests/checks/**]
reads: [architecture.md, AGENTS.md]
updated: 2026-12-13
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
  frame and the massing as starting values; this task writes them into `layout.py`, which is
  then the authority.
- Blender runs headless: `blender -b --factory-startup -P <script> -- <args>`. The path is
  in `stack.json` (`blender.candidates`, or the `BLENDER` environment variable first).
- All scene code is Python inside Blender (3.13, numpy 2.3.4, no pip). All tooling is Node
  24 with no dependencies.
- The prototypes in `.tmp/proto/` (`proto_look.py`, `proto_loop.py`, `probe_anim.py`) show
  working code for pixel images, the hologram sprite sheet, keyframed loops, GN rain, the
  compositor node group and the CUDA setup at Blender 5.2.2. Read them; do not import them.

## 3. Scope

Owned: the paths in the frontmatter. Read-only: everything else. `scripts/plans-check.mjs`
and `scripts/gcg-evidence.mjs` were copied from the skill and are not edited.

Not this task: any module's content (`building` ... `shots`). The build and the harness must
run, and the checks must report, with any of the modules missing.

## 4. Interfaces

Provides every contract of `architecture.md` §4, in these files:

- `src/cpb/core/layout.py`: the coordinate frame, the building box, `FLOOR_LEVELS`,
  `BAYS` (`cafe`, `stair`) as boxes, `GALLERIES` (level, x range, depth), `STAIR` (foot
  point on the sidewalk, gallery landing points), `STREET` bands (sidewalk, curb, street,
  opposite wall), `NEIGHBOURS`, `SIGN_SLOTS` (at least: `cafe_name` over the storefront,
  owned by `cafe`; `vertical_banner` at the building's right corner; `facade_holo` on the
  upper facade; `street_holo` over the sidewalk; `roof_billboard`; `stair_side`;
  `neighbour_left`, `neighbour_right`; `opposite_wall` x 2), `FIGURE_ANCHORS` (`barista`,
  `customer_window_1`, `customer_window_2`, `customer_table`, `stair_person`,
  `umbrella_walker`, `cat`), and `MODULE_VIEWS` (a camera for each module and `hero`). Each
  slot and anchor names the module that fills it.
- `src/cpb/core/palette.py`, `pixel.py`, `materials.py`, `geom.py`, `anim.py`, `scene.py`,
  `render.py` as §4 describes. Every function a module will call has a docstring and a unit
  test.
- `src/build.py`: `--out <path>`, `--only a,b`, `--skip a,b`; prints one line per module
  (`[build] cafe: 412 objects, 0.8 s` or `[build] cafe: not present`), then the totals.
- `src/harness.py`: `--only <module>`, `--view <name>` (from `MODULE_VIEWS`), `--out`,
  `--res WxH`, `--samples N`, `--atmos` (adds the `atmos` module if present), `--frame N`.
- `tests/run_tests.py`: `--module <name>` or all; runs `tests/<module>/test_*.py` functions
  named `test_*` inside Blender, each in a fresh scene where needed; writes JSON
  (`{"cases":[{"id","outcome","note"}]}`) to a path given by `--result`; exits 1 on a
  failure.
- `tests/checks/`: the scene checks of `architecture.md` §6 for R1 to R5 and R8, run on a
  saved `.blend` in a fresh Blender (`file-reopens`, `cameras-render`, `cafe-structure`,
  `cafe-window-warm`, `stair-reaches-galleries`, `neon-present`, `holo-animated`,
  `atmosphere-present`, `dark-with-accents`, `pixel-textures`, `low-poly`, `street-dressing`,
  `figures-placed`, `rebuild-from-source`). Each check declares the modules it needs; with a
  module not present it reports `skip` with the reason. The picture checks render through
  cameras named in the layout's shot list (`core.layout.SHOT_NAMES`, filled by `shots`), and
  through `MODULE_VIEWS["hero"]` until the shots exist. T08 adds `loop-seam` and the shot
  checks in its own `tests/shots/`; the checks framework must let a module's test folder
  contribute scene checks.
- `scripts/`: `lib/blender.mjs` (find Blender, run a script, capture output), `build.mjs`,
  `harness.mjs`, `test.mjs`, `check-task.mjs <Tnn>` (py-compile the plan's owned Python, run
  its module's tests, build core plus that module, run the checks that need only that
  module, render one harness preview to `.tmp/<Tnn>/check.png`, print each step and exit 0
  or 1), and `gate.mjs`.
- `scripts/gate.mjs`: the members in `architecture.md` §6, printed one line each with its
  time, then `GATE PASS` or `GATE FAIL`. Every line that qualifies a pass (a CPU fallback, a
  skipped case, a module not present) is printed under the result. A module not present
  makes the gate fail unless `--allow-missing` is given, which passes with the
  qualification printed. When started by the evidence runner (`GCG_RUN_ID` and `GCG_RESULT`
  in its environment) it writes its cases to `GCG_RESULT` in the `gcg-result/1` form, a
  case per scene check and per member, plain ids; a margin a check always uses is its method
  and is not reported as a qualification. It takes `GCG_RUN_ID` out of the environment of
  the processes it starts.

## 5. Plan of work

**M1. Kit, layout and the pixel look.** `core` with layout, palette, pixel canvas and its
bitmap font (at least A-Z, 0-9, a few symbols, and a set of invented katakana-like glyphs
for signs), materials, geom, anim, scene, render. Proof: unit tests in `tests/core/` pass;
`harness.py --only none --view hero` renders the neutral stage with a test wall that wears a
pixel texture, and the PNG shows hard-edged texels.

**M2. The build and the harness.** `build.py` and `harness.py` with the registry, collection
rules and naming prefixes, `--only/--skip`, image packing, and a run with every module
missing. Proof: `node scripts/build.mjs` writes `build/cyberpunk_building.blend` and lists
every module as not present; a toy module placed in `.tmp/` (not in the tree) and loaded
with a test-only import path appears in the build and its own collection.

**M3. Checks and the gate.** The runner, the scene checks with module dependencies, the
per-task check and the gate, inside the check budget (`architecture.md` §6: at most three
cases a commitment, gate at most ten minutes). For each check case, make it fail once on a
broken copy (a toy scene with a Linear-interpolated image, a smooth face, a Python driver,
an unpacked image, an object outside its collection, a black camera) and record the table
under Progress. Proof: `node scripts/gate.mjs --allow-missing` passes over the tree as it
is, with the missing modules printed as qualifications; `node scripts/gate.mjs` fails
saying which modules are missing.

## 6. Validation and acceptance

- `node scripts/plans-check.mjs --unowned` prints OK.
- `node scripts/test.mjs --module core` passes, every public function of `core` covered.
- `node scripts/build.mjs` and `node scripts/harness.mjs --only none --view hero --out
  .tmp/T00/hero.png` run; the PNG shows the stage and the pixel test wall (looked at).
- `node scripts/gate.mjs --allow-missing` prints `GATE PASS` with the missing modules
  listed; without the flag it prints `GATE FAIL` and names them.
- Each scene check case has been seen to fail on a fault built for it (table in Progress).
- The gate's run time printed, under ten minutes.

Human checks: the pixel test wall, close up, reads as pixels.

## 7. Idempotence and recovery

Everything writes into `build/` or `.tmp/` and can be deleted. A build always starts from
an empty scene (`--factory-startup`).

## 8. Progress

- [ ] M1
- [ ] M2
- [ ] M3

## 9. Surprises and discoveries

## 10. Decision log

## 11. Contract change requests

## 12. Outcomes and retrospective
