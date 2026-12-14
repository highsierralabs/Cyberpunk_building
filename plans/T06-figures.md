---
id: T06-figures
title: Low-poly people and a cat
status: done
depends_on: [T00]
owns: [plans/T06-figures.md, src/cpb/figures/**, tests/figures/**]
reads: [architecture.md, AGENTS.md, src/cpb/core/**]
updated: 2026-12-13
---

# T06: Figures

## 1. Purpose

People who make the street lived in, in the same low-poly, pixel-textured style as
everything else: a barista behind the counter pulling a shot, two customers at the window
bar (one with a laptop, one with a cup, looking out at the rain), one at a table, someone on
the stair or gallery (climbing with a bag, or leaning on the railing with a cigarette glow),
and a passer-by in a coat under a clear umbrella on the sidewalk. And a cat. Posed, with
small looping motion at most: breathing, a hand lifting a cup, a head turning, the umbrella
bobbing, the cat's tail.

## 2. Context and orientation

- `architecture.md` §1 (R5), §3, §4. Each figure stands at its anchor in
  `core.layout.FIGURE_ANCHORS` (position, heading, pose name); the furniture and stair
  under them are T02's and T03's, built to the same anchors.
- Style: faceted, faceless (or a few pixels for a face), clothes and skin as pixel textures
  from `core.palette` ranges; silhouettes that read against warm light.
- Motion is periodic over the loop by `core.anim` (keyframes on object or bone-less part
  transforms; no armature needed). No walking across the frame.

## 3. Scope

Owned: `src/cpb/figures/**`, `tests/figures/**`, this plan. Non-goals: rigged characters,
walk cycles, crowds.

## 4. Interfaces

Consumes `core.layout.FIGURE_ANCHORS`, `core.pixel`, `core.materials`, `core.geom`,
`core.anim`. Provides `build(ctx)` into `CPB_figures`; names prefixed `figures.`; each
figure's root object carries `cpb_figure = "<anchor name>"` (the checks read it).

## 5. Plan of work

**M1. A figure kit and one figure.** A parametric body from prisms and tapered boxes
(head, neck, torso, hips, upper and lower arms and legs, hands, feet), clothes as shell
pieces (coat, apron, hood, cap), hair blocks; posed by joint angles. The barista first. The
riskiest point is a figure that looks intended rather than crude. Proof: harness render
`--view figures` close.

**M2. Everyone.** The other figures with their props (cup, laptop, bag, umbrella with
translucent canopy and rain beads), and the cat. Proof: harness render of each anchor's
view.

**M3. Motion.** Small periodic motions. Proof: tests (periodic); renders at two frames.

## 6. Validation and acceptance

- `node scripts/check-task.mjs T06` exits 0; `figures-placed` passes on a build of `core` +
  `figures`.
- `tests/figures/`: a figure at each anchor within 0.3 m, heading within 15 degrees;
  motion periodic; images Closest; at most 3,000 faces a figure.
- Harness renders looked at, close and at the hero's distance.

Human checks: do they look intended, in style with the scene?

### Acceptance evidence (2026-12-13, 16:19)

- `node scripts/check-task.mjs T06`: PASS in 18.6 s, exit 0. py-compile 6 files; unit tests
  7 passed; build 163 objects; scene checks 5 of 5 pass: `file-reopens` (82 images packed,
  0 drivers), `pixel-textures` (81 image nodes Closest, 81 images within size), `low-poly`
  (156 meshes flat, 3,991 faces in all), `figures-placed` ("7 figures, each at its
  anchor"), `rebuild-from-source`; preview `.tmp/T06/check.png` looked at (all seven seen).
- `node scripts/test.mjs --module figures`: 7 passed (1.7 s). Each figure's root within
  0.3 m of its anchor and within 15 degrees of its heading; at most 3,000 faces a figure;
  flat, no modifiers; image nodes Closest, at most 256 px, names `figures.`; every F-curve
  has a Cycles modifier, repeats after 288 frames and moves; every figure moves; roots not
  animated and no part travels more than 0.5 m; seated hips at seat + 0.09 (within 0.05),
  standing soles on their floor (within 0.025), the stair person's upper foot on the next
  tread.
- Faces a figure (`.tmp/T06/stats.py`): barista 539, customer_window_1 525,
  customer_window_2 502, customer_table 529, stair_person 501, umbrella_walker 1,169 (596 of
  them the umbrella with its rain beads), cat 226.

Planted faults (`node .tmp/T06/faults.mjs`: each planted in a scratch copy of `src/cpb` and
`tests/figures` under `.tmp/T06/tree`, never in the tree; run 2026-12-13 16:19):

| Fault planted in the copy | Test that failed | Its message |
|---|---|---|
| every root moved 0.5 m along X | `test_a_figure_at_every_anchor_facing_its_heading` | barista is 0.50 m from its anchor |
| every root turned 30 degrees more | `test_a_figure_at_every_anchor_facing_its_heading` | barista faces 30.0 degrees off its heading |
| the cat's body lathed with 800 sides | `test_every_figure_within_the_face_budget` | cat has 3394 faces |
| one smooth face on every part | `test_flat_shaded_and_unmodified` | figures.barista.hips has smooth faces |
| image nodes set to Linear | `test_pixel_textures_closest_small_and_named` | figures.laptop_screen samples Linear |
| the Cycles modifier removed from every sway | `test_motion_is_periodic_and_present` | figures.barista.torso rotation_euler has no Cycles modifier |
| every root keyed to walk 3 m (periodic keys) | `test_motion_stays_in_place` | figures.barista's root is animated |
| the laptop customer's hips 0.2 m higher | `test_seated_on_their_seats_standing_on_their_floor` | customer_window_1's hips at 1.04, seat at 0.75 |

Each fault failed exactly one test; the other six passed in each run.

### What was looked at

Harness renders opened and looked at (all under `.tmp/T06/`):

- Wide: `w2_figures.png`, `w2_hero.png` (at the hero's distance the people are 40 to 80 px
  tall at 960 x 540 and read as silhouettes plus their glowing accents: the umbrella's cyan
  shaft is the strongest), `w2_cafe_close.png`, `w2_stairway.png`, `check.png`,
  `a1_figures.png` (with `--atmos`: at night with no café or sign light only the accents
  read; the café's light does the rest, below).
- Close, one figure each: `c1_*` to `c4_*` (barista, both window customers, the table
  customer, the stair person, the walker, the cat). Faces read (eyes, brows, nose, mouth in
  pixels), clothes read as cloth (flannel, denim, raincoat, knit, cargo, a canvas apron with
  its cup mark and pocket), props read (laptop with the sticker and lit code, mugs, the
  phone, the grocery bag with leek and baguette, the clear umbrella with rain beads).
- Motion at frame 130: `f130b_window2.png` (the mug at her mouth, elbow down),
  `f130b_walker.png` (head turned to the street), `f130_cat.png`.
- With the siblings' modules as they stood at 16:15 (read only, their code not touched):
  `j5_cafe.png` (`cafe` view, cafe + figures: the window customers and the cat in place, the
  walker in front of the storefront), `j3_c1.png`, `j3_c2.png`, `j3_table.png` (on T02's
  stools, bar and chair: feet on the stools' foot rings, laptop and mugs on the bar top,
  cup and croissant on the table), `j2_barista_back.png` (hands at the machine's group
  handle), `j4_stair.png` (stairway + figures: feet on treads 12 and 13 between the
  railings), `j4_street.png`, `j5_figures.png` (cafe, stairway, street, figures together).

## 7. Idempotence and recovery

`build(ctx)` builds from nothing; scratch in `.tmp/T06/`.

## 8. Progress

Started 2026-12-13 15:45 (local clock). Failed repairs to any behaviour: 0.

- [x] 2026-12-13 16:00 M1 figure kit (`kit.py`: ring-lathed parts, pivots at joints, a
  parented chain under a root empty, two-bone solver for arms and legs, feet levelled, face
  texture on the head's front faces) and the barista. Seen: `.tmp/T06/c1_barista.png`.
- [x] 2026-12-13 16:05 M2 all six people and the cat with their props (`people.py`,
  `cat.py`, `textures.py`). Seen: `c1_*.png`, `c2_*.png`, `w2_*.png`.
- [x] 2026-12-13 16:08 M3 motion: breathing, typing hands, a mug lifted to the mouth and
  back, heads turning, the umbrella bobbing, the cat's tail, head and ear. Seen at frame
  130: `f130b_window2.png` (mug at the mouth), `f130b_walker.png` (head turned).
- [x] 2026-12-13 16:12 tests (7) pass; each failed once on its planted fault (table in §6);
  `node scripts/check-task.mjs T06` PASS.
- [x] 2026-12-13 16:17 polish: details (towel, headphones with lit rims, toggles, a watch,
  belt, buttons, a shoulder bag, a backpack), props and feet fitted to T02's furniture as
  built at 16:10, limbs 10% thicker. Closing evidence above, rerun at 16:19.

## 9. Surprises and discoveries

- `core.anim.wave` writes 8 keys a cycle, so `cycles` must divide 36 (1, 2, 3, 4, 6, 9,
  12, 18, 36); 8 cycles raised `cycles * keys_per_cycle = 64 does not divide the loop`.
- `obj.parent = p` from Python leaves `matrix_parent_inverse` at identity, so a child's
  `location` and `rotation_euler` are in its parent's frame. The kit keeps its own matrices
  (`Figure.world`) to pose and place props without a depsgraph update.
- A clear plastic sheet reads better as a Transparent BSDF mixed with a Glossy than as
  Principled transmission (which refracts like thick glass on a one-sided canopy).
- One harness render of `--only cafe,figures` failed once and passed on the immediate retry
  with nothing changed (16:13); likely T02's files mid-write. Not reproduced.

## 10. Decision log

- D1. A figure is a root empty at its anchor (tagged `cpb_figure`, turned to the heading)
  with its parts parented beneath: no armature (A3), and the check reads the root.
- D2. Bodies are lathed from elliptical rings: 8 sides for torso, hips and head, 6 for
  limbs, with pivots at the joints; hands and feet placed by a two-bone solver, feet
  levelled in the root frame. About 500 faces a person, far under the 3,000 budget; the
  budget went to props and details instead of rounder limbs, to keep the faceted look.
- D3. 64 texels a metre on figures (architecture is 32; §5 lets props use their own), so
  cloth shows a few dozen texels across a torso and a face is 16 texels wide.
- D4. Faces: a 16 x 16 canvas projected from the front onto the head's front faces
  (between the hairline and the chin), skin elsewhere; ears and a nose as small boxes so a
  profile reads.
- D5. The umbrella walker stands still, weight on one leg, reading a phone under the
  umbrella, rather than stepping in place: it reads as intended in a still and in the
  loop. The anchor's pose name `walk_umbrella` is kept.
- D6. Emissive accents on the people (LED umbrella shaft, collar piping, the stair
  person's visor and drawstring tips, headphone rims, phone and laptop screens, a watch, the
  cat's eyes) so they read at night against a dark street. They fill no sign slot and are
  not tagged `cpb_neon`.
- D7. Props resting on T02's furniture use T02's numbers as built at 16:10
  (`src/cpb/cafe/places.py`, `furniture.py`): window bar top z 1.06 at y 0.45 to 0.95, table
  top 0.74 centred 0.55 m along the anchor's facing (radius 0.34), stool foot ring at z 0.28
  of radius 0.15, counter top 1.0 at y 6.2 to 6.62, the espresso machine's group handles
  ending near (x -4.68 / -4.32, y 6.66, z 1.15). Constants in `people.py`: `BAR_TOP_Z`,
  `TABLE_TOP_Z`, `FOOTREST_Z`. The barista's own portafilter was dropped for the machine's.
- D8. `WANDER_MAX` in the tests is 0.5 m: 0.35 failed on the legitimate mug lift (the hand
  travels 0.36 m). It is the test's own number, not one of the plan's acceptance values;
  roots are separately required to be unanimated.
- D9. The window customers' feet rest on the stools' foot rings, tucked back, rather than
  dangling forward.

## 11. Contract change requests

None.

## 12. Outcomes and retrospective

Done: `src/cpb/figures/` (`kit.py`, `textures.py`, `people.py`, `cat.py`, `__init__.py`)
builds six people and a cat at the seven anchors, 163 objects, 3,991 faces, 82 packed
pixel images, every motion periodic over the loop; `tests/figures/test_figures.py` (7
tests, each shown failing on a planted fault); `node scripts/check-task.mjs T06` exits 0.

Not verified: the figures under the final scene's light at full quality (only harness
renders, the siblings' modules as they stood at 16:15); the live Blender look (the
orchestrator's); the motion played as video (only F-curves sampled and stills at frames 1
and 130); how the people read in the 4K hero still.

Weak or open, for the polish list:

- At the hero's distance the people are small and read mostly by their accents.
- From the street the barista is hidden behind T02's espresso machine below the neck; only
  her head shows over it (the machine stands at her anchor's x by T02's design).
- In the `cafe` view the umbrella walker (anchor x -5.5) stands in front of
  customer_window_1 (x -6.0) and hides them; a matter for the shot or the anchor (layout).
- Limbs are plain tapered prisms and hands are mittens: fine at the shots' distances,
  plain up close.
- The clear umbrella reads dark against the night sky; it depends on the scene's light and
  the rain around it.
- Props placed on furniture rely on T02's numbers at 16:10 (D7); if T02 moves the bar, the
  table, the stool ring or the machine, the laptop, mugs, feet and the barista's hand must
  follow.
