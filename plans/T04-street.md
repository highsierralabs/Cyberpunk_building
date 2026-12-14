---
id: T04-street
title: The street - ground, neighbours, cables, props
status: done
depends_on: [T00]
owns: [plans/T04-street.md, src/cpb/street/**, tests/street/**]
reads: [architecture.md, AGENTS.md, src/cpb/core/**]
updated: 2026-12-13
---

# T04: The street

## 1. Purpose

The world the building stands in, dense with the city's leftovers. A sidewalk of cracked
pixel tiles with a curb and a gutter; a slice of wet asphalt with puddles that mirror the
neon, faded lane markings, a manhole and steam vents; the walls of the neighbouring buildings
pressed close on both sides with their own drainpipes, shutters, posters and graffiti; a dark
wall band on the far side with a few lit windows (something for glass and puddles to
reflect); overhead cables sagging between poles and walls, with a pair of sneakers hung on
one; a street lamp; and props: a glowing vending machine, bicycles and a scooter, bins and
trash bags, a fire hydrant, bollards, crates, a parked delivery cart, cones, a newspaper box,
a phone booth or ticket kiosk.

## 2. Context and orientation

- `architecture.md` §1 (R3, R5), §3 (street bands, neighbours), §4, §5.
- The ground's wet look (puddles: low roughness, ripples) is this task's, through
  `core.materials.wet_ground`; rain itself and steam plumes are T07's (name the vent
  positions where T07 can find them: `street.vent_*` objects, recorded in Decision log).
- Sign slots on the neighbours and the opposite wall are T05's: leave their rectangles clear.
- The `umbrella_walker` and `cat` anchors are on the sidewalk (T06): keep their spots free.
- The stair's foot (T03) and the café's chalk board and door plant (T02) also stand on the
  sidewalk; keep clear of the stair's footprint and the storefront's first metre.

## 3. Scope

Owned: `src/cpb/street/**`, `tests/street/**`, this plan. Non-goals: a background city
(no towers, no flying traffic), cars driving.

## 4. Interfaces

Consumes `core.layout` (street bands, neighbours, opposite wall, sign slots, anchors, stair
footprint), `core.pixel`, `core.materials`, `core.geom`, `core.anim` (the vending machine's
flicker, a sputtering lamp, puddle ripples periodic over the loop). Provides `build(ctx)`
into `CPB_street`; names prefixed `street.`; vent objects named `street.vent_<n>`.

## 5. Plan of work

**M1. Ground and the wet look.** Sidewalk tiles, curb, gutter, asphalt, markings, manhole,
vents, puddles; the riskiest point is puddles that mirror the neon at the camera's low
angle. Proof: harness render at `--view street` with an emissive test bar placed in the
harness scratch (not in the tree), reflected in a puddle.

**M2. Neighbours and the far side.** Neighbour walls with details; the opposite wall band
with a few windows lit. Proof: harness render `--view hero`.

**M3. Cables, lamp and props.** Poles, sagging cables (catenary polylines as low-poly
tubes), the street lamp and its light, and the props. Proof: harness renders; the prop list
in the tests.

## 6. Validation and acceptance

- `node scripts/check-task.mjs T04` exits 0; `street-dressing` passes on a build of `core` +
  `street`.
- `tests/street/`: each named prop kind present (vending machine, bicycle, bin, steam vent,
  and the rest the plan lists); sign-slot rectangles and anchor spots clear; animation
  periodic; images Closest; face budgets.
- Harness renders looked at.

Human checks: dense without being a jumble; the puddles mirror.

### Evidence (2026-12-13, runs made by T04)

- `node scripts/check-task.mjs T04` -> `T04 PASS in 27.9 s`: py-compile 9 files; unit-tests 8
  passed; build 104 objects; scene checks 5 pass (`file-reopens` 127 images packed, 0
  drivers; `pixel-textures` 125 image nodes Closest; `low-poly` 91 meshes flat, 14,968
  faces; `street-dressing` 66 props of 27 kinds, 14 cables, both neighbours;
  `rebuild-from-source` pass); preview `.tmp/T04/check.png`.
- `node scripts/test.mjs --module street` -> 8 passed: names and collection, `cpb_part`
  walls/sidewalk/road and >= 10 cables, wet ground on sidewalk and road; all 16 named prop
  kinds (vending_machine, bicycle, scooter, bin, trash_bag, steam_vent, hydrant, bollard,
  crate, cone, cart, newspaper_box, kiosk, street_lamp, pole, sneakers) with minimum
  counts; vents at `STEAM_VENTS` within 0.1 mm; prop footprints and each litter quad out of
  the keep-clear boxes; no face of a non-wall object in a sign slot's box, wall faces there
  plain; every F-curve cyclic and equal at f and f + 288, none constant, no drivers; every
  image node Closest, images within 256 (sheets within 2048 x 256); no modifier, no smooth
  face, <= 3000 faces an object, <= 40,000 in the street.
- `node scripts/plans-check.mjs --unowned` -> OK.
- The planted-fault table under Progress: each test failed on its fault.

### What was looked at (harness PNGs opened and viewed)

- Wide: `.tmp/T04/final_hero.png` (stage light) and `final_hero_atmos2.png` (with T07's
  `atmos` as it stood at 16:27): neighbours framing the empty centre, poles and lamps at the
  frame edges, cables and the sneakers across the middle, the vending machines, the open
  shop and door lamps lit at street level, lamp cones in the fog, three steam plumes from
  the vents. `final_street.png`, `street_atmos.png` (the `street` view): bollards, the
  bicycle, the right neighbour's ground floor, rain splashes on the road.
- Puddles: `street_bar.png` (emissive test bars from the scratch harness `.tmp/T04/bar.py`,
  not in the tree): a yellow test bar mirrored sharp in the near puddle; `ripple3_f1.png`:
  the left neighbour's vending machine and posters mirrored in a road puddle at a low
  camera, ripples as small broken highlights in the puddles only; frames 1 and 3 equal,
  frame 4 differs (mean 0.0021).
- Close: `close_left2.png` (vending machines, capsule machines, bicycles, cabinet, bins and
  bags, crates, mirror, pole with flyers, scooter, tactile strip, litter), `close_right.png`,
  `open_shop2.png`, `plants.png`, `lanterns.png`, `scooter.png`, `nl_upper.png` (window frames,
  bars, planters, fire escape, wire bundles; the plain wall behind `neighbour_left`),
  `reverse.png` (the opposite wall: panels, a few lit windows, shutters, graffiti, the road
  vent glowing), `cafe_massing2.png` and `stair_massing.png` (the siblings' views with the
  layout's ghosts: nothing of the street's in the storefront, the stair or the anchors; the
  sidewalk vent and the bicycle by the middle pier are the cafe view's only street props).

## 7. Idempotence and recovery

`build(ctx)` builds from nothing; scratch in `.tmp/T04/`.

## 8. Progress

- [x] 2026-12-13 15:45 (PST) started; read the brief, AGENTS.md, architecture §1-6, core kit.
Times below are approximate (clock read at 15:45, 16:04, 16:11, 16:20, 16:24 and 16:28).

- [x] ~16:00 M1-M3 first pass: `kit` (mesh accumulator, keep-clear zones), `tex`, `mats`,
  `ground`, `walls`, `wires`, `props`; first harness render at `hero`.
- [x] ~16:05 tests/street (8 functions) pass; `check-task T04` PASS (6767 faces).
- [x] ~16:08 window frames, sills, bars, planters; door canopies with lamps and point lights;
  right neighbour balconies; left neighbour fire escape; cabinet, traffic mirror, sign pole.
- [x] ~16:10 face budget: `neighbour_right` reached 3009 faces and `opposite_wall` 4455 once
  details were added; details now go in their own objects, split at 2400 faces
  (`kit.emit_split`).
- [x] ~16:11 bay pictures drawn from a shuffled deck (the random draw had put seven TV-lit
  windows on the right neighbour); poles moved in to x -12 / 12, lamp arms turned 32 degrees
  toward the centre so both lamp heads are in the hero frame.
- [x] ~16:14 planted faults: each of the 8 tests fails on its own fault and only there
  (table below).
- [x] ~16:18 puddle ripples. Failed repairs to "ripples visible": 1 (a Bump node on a
  Closest-sampled height map gave no visible effect); the second approach, world-space ring
  normals, works; limited to the puddles (mask 0.7 to 1) after it first showed rings over
  all the damp asphalt.
- [x] ~16:22 an open corner shop (lit shelves, frame, a cool spill light) on the right
  neighbour's first ground bay; the bollard in front of the cafe removed (it stood in the
  `cafe` view's foreground).
- [x] ~16:26 satellite dishes and wire bundles on the neighbours; door lamps 14 -> 30 W,
  vending spill 60 -> 80 W; paper lanterns at a left-neighbour door; potted plants at the
  right neighbour's door.
- [x] 16:28 final `check-task T04` PASS; 14,968 faces in the street; 104 objects.
- Failed repairs to any behaviour: 1 (ripples, above). No behaviour reached two.

### Planted faults (scratch copies in `.tmp/T04/faults/<id>/street`, run by `.tmp/T04/faults.py`)

| Fault (one replacement in a copy) | Test that failed (and only it) | Its message |
|---|---|---|
| `opposite_wall` emitted without its `cpb_part` tag | `test_named_and_tagged_in_its_collection` | no opposite_wall |
| the delivery cart's row removed from `PLACES` | `test_every_prop_kind_present` | missing prop kinds ['cart'] |
| vent objects placed 0.5 m off `STEAM_VENTS` | `test_vents_at_the_layout_positions` | (0, (-9.0, -6.0, -0.15), (-9.5, -6.0, -0.15)) |
| a bollard moved to y -2.0 (into the stair footprint) | `test_props_keep_out_of_the_siblings_spots` | street.bollard_2 in ['stair_footprint'] |
| bays ignore the sign slots (`hit = False`) | `test_sign_slots_left_clear` | street.nl_details_0 (street.leaf) in slot neighbour_left; ... |
| the lamp's energy keyed by hand, no Cycles modifier | `test_animation_is_periodic` | ('street.lamp_left', 'energy') |
| pixel surfaces sampled Linear | `test_images_pixel_sampled_and_small` | ('street.ac_body', 'cpb_tex') |
| details emitted unsplit (`max_faces=24000`) | `test_flat_and_within_face_budgets` | ('street.ow_details_0', 4383) |

## 9. Surprises and discoveries

- A Bump node fed by a Closest-sampled height texture shows nothing useful: the height is
  flat inside each texel, so the bump's finite difference sees no slope except on texel
  edges. For pixel ripples, sample world-space normals instead (a Normal Map node, space
  World, Non-Color sprite sheet): the tilt is constant per texel and reads as pixel rings.
- `core.materials.wet_ground` reads its puddle mask on the default UVs. To keep puddles where
  they were placed whatever a ground piece's UVs, `street.mats.wet` re-plugs the mask node's
  vector to the world position through a Mapping node (`tex.PUDDLE`: 10 texels a metre,
  x -12.8 .. 12.8, y -14.5 .. 1.5, repeating beyond).
- Python's `random.Random` draw for the bay pictures happened to cluster one kind on one wall
  (7 of 24 TV-lit). A shuffled deck at the weights fixes the mix on every wall.
- With a low camera, a mirror puddle shows high objects only very near the camera (the
  reflection point of a 4 m high sign seen from 0.45 m is about 1.3 m in front of the lens);
  puddles are placed in the road between the low views' cameras and the building for that.

## 10. Decision log

| Id | Decision | Why |
|---|---|---|
| D1 | One object per prop, built from parts in a `kit.Mesh` accumulator with a material per part and per-face UVs | One tagged object per prop for `street-dressing`; many cheap parts; local box UVs so a prop's texture follows it |
| D2 | `CABLE_ANCHORS[2]` starts 1.2 m right, at (9.2, -0.3, 13.0) | The suggested start (8.0, -0.3, 13.0) runs through the `vertical_banner` slot's box (x 7.29 .. 8.61, z 10.6 .. 18.6) |
| D3 | `CABLE_ANCHORS[3]` (along the facades, y 0.5 .. -0.3, z 8 .. 9) replaced by three pole-to-pole runs at y -2.75 .. -3.75, z 8.3 .. 9.8 | The suggested line lies inside the facade (y 0.1 at x 0), crosses gallery 1's railing zone and the `neighbour_left` slot (z 4.5 .. 9.5 at x -10.5) |
| D4 | Two concrete utility poles at the curb (x -12 and 12, y -3.25) carry the cable runs, service drops to the neighbours, cables across to the opposite wall, and the two street lamps on arms | Japanese-street cable clutter without anchoring anything to T01's facade; lamp heads in the hero frame |
| D5 | Vents `street.vent_0..2` at `STEAM_VENTS` exactly, origin at the vent point, tagged steam_vent; grates glow dim orange from below | T07 reads the objects; the glow marks them in the dark |
| D6 | Neighbour and opposite-wall faces are grids of storey-high bays (4.5 m, 4.0 m) with fit-UV bay pictures; a bay whose rectangle meets a sign slot wears a plain picture and gets no detail | Leaves T05's rectangles plain by construction; the test checks faces in slot boxes |
| D7 | Keep-clear zones (`kit.keep_clear_boxes`): the stair footprint; the cafe front x -7.7 .. -0.2, y -1.9 .. 0.5 (storefront, its first metre, awning drip line at -1.6); 0.9 m round the umbrella walker, 0.45 m round the cat; under `street_holo` (x -5.1 .. -3.9, y -3.6 .. -2.4) for T05's pole; the road between the low views' cameras (x -5.5 .. 5.5) | The siblings' spots and the cameras' lanes; checked per prop footprint and per litter quad |
| D8 | Puddle ripples: 8-frame world-normal sprite sheet, 1 m tile, held 4 frames (9 cycles a loop, odd) | Periodic by `core.anim.stepped`; odd so frame 145 differs from frame 1 (AGENTS.md "Animation and the loop") |
| D9 | Lights: two spot lamps (left sputters, kind "stutter", 2200 W; right steady, 1400 W), a soft area light in front of each vending machine (60 W), a 14 W point light under each neighbour door lamp; all tagged `cpb_module_light = lamp` | Pools of light on the wet ground for the puddles to mirror; the left lamp's light and glow share one seed so they sputter together |
| D10 | The opposite wall's windows: 9 dark, 2 warm, 1 tv, 1 blinds, 2 boarded per 15 bays; the neighbours' 5 dark, 3 warm, 1 tv, 1 blinds, 1 mixed, 1 boarded per 12 | "A few lit windows" across the street; the neighbours lived in but dark |

## 11. Contract change requests

None. `CABLE_ANCHORS` are suggestions by their docstring; the two departures are D2 and D3.

## 12. Outcomes and retrospective

Done: the street module builds 104 objects (91 meshes, 14,968 faces; 13 lights) in about
1.5 s: sidewalk, curb, gutter and road with world-placed pixel puddles that mirror (wet
ground through `core.materials.wet_ground`, ripples in the puddles over the loop), the
neighbours (brick left with a fire escape, tile right with balconies and an open shop) and
the opposite wall with a few lit windows, two poles with 14 cables, sneakers on one, two
street lamps (the left one sputters), and 66 props of 27 kinds.

Not verified: the street together with T01's building (the cables `x0` and `x1` end in its
facade at (-8, 0.2, 11.5) and (-2, 0, 19); a balcony or air-conditioner of T01's there would
meet them); T05's real signs mirrored in the puddles (only test bars); the darkness target
and the seam with every module; full-resolution renders; render time on an idle GPU.

Weak or unfinished, for the polish list:
- Under the `atmos` light the street-level props read very dark in the hero; the door
  lamps, vending spill and lamp pools may need raising once signs and the cafe are in.
- Puddle edges are 10 cm pixels (the mask is 10 texels a metre over 25.6 m x 16 m): chunky
  at the `street` view's distance; a finer mask would cut the area it covers.
- The road texture repeats every 8 m; the centre dashes read as a jagged pixel line at the
  `street` view's feet.
- The neighbours' windows are all one size, so the upper floors read as a regular grid.
- The right neighbour's side face above the building's eaves is a large flat dark plane
  until T01's roof clutter stands in front of it.
- The scooters and bicycles are blocky at close range (deliberately low-poly).
