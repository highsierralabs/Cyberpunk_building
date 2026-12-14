---
id: T02-cafe
title: The coffee shop
status: done
depends_on: [T00]
owns: [plans/T02-cafe.md, src/cpb/cafe/**, tests/cafe/**]
reads: [architecture.md, AGENTS.md, src/cpb/core/**]
updated: 2026-12-13
---

# T02: The coffee shop

## 1. Purpose

The warm heart of the picture: a small, cozy coffee shop on the left of the ground floor,
seen through large pane windows from the rainy street. Inside, warm light: a long counter
with an espresso machine and a grinder, a glowing pixel menu board, pendant lamps, shelves
of cups, jars and plants, a pastry case, a window bar with stools facing the street, a couple
of small tables, a rug, a cat bed, posters, a register. Outside: a storefront of steel
mullions and big panes, a door with a handle and a hanging OPEN sign, an awning with rain
dripping from its edge, the shop's own neon name sign in the `cafe_name` slot, window decals,
a chalk board on the sidewalk, a potted plant at the door.

## 2. Context and orientation

- `architecture.md` §1 (R2), §3, §4, §5. The coffee-shop bay in `core.layout.BAYS["cafe"]`
  is entirely this task's: its floor, walls, ceiling, storefront and everything inside.
- People are `figures` (T06): they stand at `core.layout.FIGURE_ANCHORS` (`barista`,
  `customer_window_1`, `customer_window_2`, `customer_table`). Put the counter, the window
  bar and a table where those anchors expect them: a barista stands behind the counter, two
  customers sit at the window bar, one at a table. Do not place a figure.
- The `cafe_name` sign slot is filled here, with `core.materials.neon` and an invented name.
- The interior's light is this task's (warm area and point lights, the menu board's glow).

## 3. Scope

Owned: `src/cpb/cafe/**`, `tests/cafe/**`, this plan. Non-goals: other storefronts, the
building's frame (T01), figures (T06), rain (T07: the awning's drips may be left to T07 by
naming an edge in the plan's Decision log; if so, say which).

## 4. Interfaces

Consumes `core.layout` (the bay, the `cafe_name` slot, the figure anchors), `core.pixel`
(menu board text, posters, decals, tile floor), `core.materials` (`glass` for the panes,
`neon`, `pixel_surface`, `emissive_backdrop`), `core.geom`, `core.anim` (a flickering
letter in the sign, steam from the espresso machine as a looping card if wanted). Provides
`build(ctx)` into `CPB_cafe`; names prefixed `cafe.`.

## 5. Plan of work

**M1. The storefront and the light through it.** Floor, walls, ceiling, the panes and
mullions, the door, the awning, the interior lights. The riskiest point is the read through
the glass from the street at night: the room must glow warm and readable through glass that
also reflects the street. Proof: harness render of `--view cafe` from the street shows the
room through the panes.

**M2. Furnishing.** Counter, espresso machine, grinder, cups, shelves, pastry case, pendant
lamps, menu board (pixel text), window bar and stools, tables, plants, rug, posters,
register; placed to match the figure anchors. Proof: harness render close and wide.

**M3. Its sign and dressing.** The `cafe_name` neon sign (one letter flickering over the
loop), decals, the OPEN sign, the sidewalk chalk board, the door plant. Proof: harness
renders; tests.

## 6. Validation and acceptance

- `node scripts/check-task.mjs T02` exits 0; `cafe-structure` and `cafe-window-warm` pass on
  a build of `core` + `cafe`.
- `tests/cafe/`: everything inside the bay or the storefront's depth; glass panes facing the
  street with a total area of at least 12 m2; counter, window bar and a table within reach of
  their anchors; every image Closest; face budgets.
- Harness renders looked at, from the street and close to the glass.

Human checks: is it cozy? Warm, inviting, readable through the glass.

## 7. Idempotence and recovery

`build(ctx)` builds from nothing; scratch in `.tmp/T02/`.

## 8. Progress

- [x] 2026-12-13 15:45 (PST) started; read the wave brief, AGENTS.md, architecture.md §1-§6,
  the kit (`core/*.py`) and the checks `cafe-structure`, `cafe-window-warm`, `pixel-textures`,
  `low-poly`, `rebuild-from-source`, `neon-present`.
- [x] 2026-12-13 16:05 M1, M2, M3 first pass: the module `src/cpb/cafe/` (`kit`, `textures`,
  `places`, `room`, `storefront`, `furniture`, `lights`, `sign`, `outside`), 8 tests in
  `tests/cafe/test_cafe.py`. `node scripts/check-task.mjs T02` PASS (17.1 s): cafe-structure
  "glass 17.3 m2, 64 interior objects, counter, 13 warm lights"; cafe-window-warm "window
  0.145 vs wall 0.010; red 0.240, blue 0.051". Failed repairs so far: 0.
- [x] 2026-12-13 16:15 polish: lights hidden from transmission rays (S1), awning kept thin
  (S4), `dressing.py` (TV, glyph neon, EXIT, extinguisher, sacks, raincoats, wet-floor sign,
  cat bowl, napkins, high shelf, framed pictures, stickers, steam), ceiling string lights,
  transom glyphs, rain beads on the glass, sill plants, blade sign, cat mark with ears; fill
  110 W (was 260) so the pendants make pools. Planted-fault table below.
- [x] 2026-12-13 16:25 acceptance run (evidence in §8a). Failed repairs to any behaviour: 0.

### 8a. Acceptance evidence (2026-12-13, this machine)

`node scripts/check-task.mjs T02` exit 0 (20.0 s):

```
py-compile   PASS 12 files, 0 errors
unit-tests   PASS 8 passed, 0 failed, 0 skipped
build        PASS 128 objects, 1 modules present -> .tmp/T02/check.blend
scene-checks PASS 6 cases: 6 pass
  file-reopens        47 images packed, 0 drivers all simple, no external path
  cafe-structure      glass 17.3 m2, 76 interior objects, counter, 13 warm lights
  pixel-textures      52 image nodes Closest, 47 images within size
  low-poly            113 meshes flat, 5421 faces in all
  rebuild-from-source built from factory settings; 128 objects in their modules' collections; source clean
  cafe-window-warm    window 0.145 vs wall 0.025; red 0.222, blue 0.069
preview      PASS .tmp/T02/check.png (view cafe)
```

`node scripts/test.mjs --module core`: 54 passed (the import rule sees `cafe` importing only
`cpb.core` and itself).

Tests (`tests/cafe/test_cafe.py`), each shown failing once on a fault planted in a scratch
copy of `src/` and `tests/` (`.tmp/T02/faults.py`; the tree untouched):

| Test | Planted fault (scratch) | Result |
|---|---|---|
| `test_names_and_collection` | materials named without `cafe.` | FAIL "unprefixed data: ['awning', 'beans', ...]" |
| `test_everything_in_its_place` | chalk board moved to y -1.4 | FAIL "outside the cafe's zones: cafe.chalk_board_face ..." |
| `test_glass_faces_the_street` | panes not tagged `cpb_glass` | FAIL "street-facing glass 0.0 m2" |
| `test_parts_and_seats_at_the_anchors` | counter front moved to y 5.6 | FAIL (counter front assertion) |
| `test_figures_have_room_and_sidewalk_spots_are_clear` | door plant moved to (-1.0, -0.5) | FAIL "cafe.door_plant is on the cat's spot" |
| `test_warm_lights_inside` | every light coloured neon blue | FAIL "0 warm lights inside" |
| `test_neon_name_in_its_slot_one_letter_flickers_everything_loops` | the R's flicker kind "steady" | FAIL (flicker assertion) |
| same, second half | a steam card keyed off-loop at frame 300 | FAIL "location" (not periodic) |
| `test_images_closest_within_size_and_faces_in_budget` | one image node Linear | FAIL "cafe.awning" |

Harness renders looked at (`.tmp/T02/`, 960x540, 32 samples, stage light):

- Wide, `--view cafe` (`cafe_v11.png`, `cafe_f145.png`): the NEKO NOIR neon (cat mark yellow,
  NEKO pink, NOIR cyan) over a thin striped awning; through three big panes and a sidelight
  a warm brick room: festoon bulbs along the window, gold glyphs on the transoms, the pixel
  menu board, OPEN and cup neons in the windows, the counter with the red espresso machine,
  stools at the window bar, the banquette, posters and the TV on the left wall; chalk board
  and spiky door plant on the sidewalk, the lit blade sign right of the door; the drops on
  the glass faint at this distance. Through the check's night render
  (`checks/cafe_window.png`, no stage light): a warm window and the neon in a black street.
- Close, `--view cafe_close` (`close_final.png`): texels read as pixels on brick, checker
  floor, posters (SYNTH FRI, NAPS, DRINK DARK), menu text, the OKTA machine; rain beads and
  short runs on the glass; string lights across the ceiling; the wet-floor sign and the
  hours decal on the door.
- Counter close (`machine_f40.png`, frame 40): machine, cups on top, syrups, grinder, pastry
  case, steam wisps rising (faint, as meant). Sign close at frame 57 (`sign_f57.png`): the R
  dimmed in its stutter; at frame 1 it is lit.
- With `--massing` (`close_massing.png`, `counter_massing.png`): the figure ghosts stand on
  the stools, the chair and behind the counter; the barista's ghost behind the machine.
- `--view hero` (`hero_final.png`): the shop is a small warm box low left, as expected with
  no building around it.
- [x] 2026-12-13 review round 1 (repair executor), item 7: the table cups are open
  (`caps=False`; a top cap at 0.823 had lidded the coffee at 0.817), and the coffee's radius
  0.03 -> 0.04 so it fills the cup at its level (the cup is 0.041 there). In the built file
  `cafe.table_things` has no ceramic face over the coffee. Close render
  `.tmp/R1/after/cups_close.png`: dark coffee inside open white cups on their saucers.

## 9. Surprises and discoveries

- **S1. Lights show through glass.** A point light's sphere and an area light's rectangle
  are not seen by camera rays (`visible_camera` is False by default at 5.2.2) but are seen
  by transmission rays: through the panes a 0.3 m festoon light rendered as a white disc
  and the ceiling fill as a bright band in the transoms (observed, `cafe_v1.png`). Setting
  the light object's `visible_transmission = False` removed them; the lamps' own emissive
  bulbs carry the look. Worth carrying to AGENTS.md for anyone lighting behind glass.
- **S2. The harness stage has no sidewalk.** Its ground is at z -0.27, so the floor slab's
  front edge and anything under z 0 show in harness renders (seen as a checker strip under
  the kick plate, `kick.png`). The kick plate now reaches z -0.15; T04's sidewalk hides it in
  the whole scene.
- **S3. Python text writes on this machine.** `open(p, "w")` in the PATH Python writes CRLF;
  use `newline=""` (or the Write/Edit tools) to keep LF.
- **S4. The sign's sightline.** From the cafe view (camera z 1.6, 7.5 m out) a ray to the
  sign's lowest tube crosses y -1.6 at about z 3.09: anything on the awning's front above
  about z 3.13 hides NEKO NOIR's lower half (a 0.16 m striped front face did, `cafe_v2.png`).

## 10. Decision log

- **D1. Drips: T07 hangs them from `layout.AWNING_EDGE`.** The awning's canvas slopes from
  z 3.35 at the facade to exactly that edge (x -7.5 .. -0.4, y -1.6, z 3.1); nothing of the
  café hangs below it within 2 cm of y -1.6 (tested); its front bar sits 6 cm inboard.
- **D2. No valance, no front face** on the awning (S4); stripes read on its top from above
  and faintly underneath, lit by a warm `awning_glow` area light (the window's light).
- **D3. The door at x -2.1 .. -1.1**, right of centre, with a 0.6 m sidelight, so the cat's
  anchor (-0.9, -0.6) sits by it; three 1.7 m panes left of it; transom lights over all.
- **D4. Sidewalk things in `places.FRONTAGE`** (the storefront's first metre, under the
  awning: chalk board, door plant, door mat, the spill and glow lights), which T04's plan
  keeps clear. Every object lies in `places.ZONES` (room with its slab, the storefront's
  depth, the awning, the frontage, the sign's slot), tested.
- **D5. The seams with T06**: counter body y 6.2 .. 6.62 (top from 6.12), barista at 6.8;
  the espresso machine at x -4.5 in front of the barista, its maker's panel to the street;
  window bar top z 1.06 over y 0.45 .. 0.95, stools with seat tops at 0.75 under both window
  anchors; the chair under `customer_table` (seat 0.45, turned to its heading) with a table
  0.55 m along the facing. Seats carry the custom property `cafe_seat` = anchor name.
- **D6. Name: NEKO NOIR** (invented), with a cat's-head mark; NEKO and NOIR on the kit's
  shared neons, the R its own `cafe.neon_flicker` (kind stutter, seed 2087: one burst of
  dim frames, 54 .. 72). Letters are neon tubes traced from the 5 x 7 font
  (`kit.bitmap_segments`).
- **D7. Only storefront panes and the door's glass are `cpb_glass`**; the pastry case's
  glass is its own `cafe.case_glass`, untagged, so `cafe-structure` reads the storefront.
- **D8. Props at 64 texels a metre** (architecture §5 allows props their own); the shell at
  the kit's 32. Batches use per-face texture sizes (`kit.box_uv_multi`).
- **D9. Light**: 5 pendants (70 / 55 W), 2 sconces, 3 festoon points, the back bar strip, a
  110 W ceiling fill and the pastry lamp inside (13 warm, `interior`); the spill and the
  awning glow outside (`window`). Every light `visible_transmission = False` (S1).
- **D10. Moving things**: the R's flicker, the TV's surge (`anim.flicker`, kind surge) and
  three steam cards keyed per frame (`anim.write_pattern`, scale 0 when a puff restarts):
  all periodic over the loop, tested.
- **D11. Glass IOR 1.52** (window glass) for a little more of the street's reflection.

## 11. Contract change requests

None.

## 12. Outcomes and retrospective

Done: the coffee shop bay, storefront, awning, the NEKO NOIR sign with its stuttering R,
the furnished interior and its light, the sidewalk board and plant; 128 objects, 5,421
faces, 47 packed pixel images (all Closest, at most 256 a side). Acceptance passed (§8a).

Not verified: how it looks in the whole scene (T01's piers and slab edge, T04's sidewalk,
T06's figures at the anchors, T07's fog, rain and drips, the glass reflecting the street):
the harness builds core + cafe only. The figures' fit is checked by geometry (seat tops,
torso boxes clear) and by the massing ghosts, not by their meshes. Render cost in the whole
scene not timed.

Weak or unfinished, for the polish list: the awning reads as a dark band from street level
(stripes only from above); the R stutters in one burst a loop (one more burst would read
better in the loop); brick's "old paint" dither reads as white specks up close; the upper
back wall and ceiling beyond the string lights are very dark; steam is faint.
