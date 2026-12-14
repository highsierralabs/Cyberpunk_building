---
id: T01-building
title: The building - envelope, facade, windows, roof
status: done
depends_on: [T00]
owns: [plans/T01-building.md, src/cpb/building/**, tests/building/**]
reads: [architecture.md, AGENTS.md, src/cpb/core/**]
updated: 2026-12-13
---

# T01: The building

## 1. Purpose

The apartment building itself: a six-storey block that reads at once as a tired, lived-in
city tenement. Above the ground floor a facade of concrete panels and stained tile, rows of
windows with glimpses of rooms behind them (some lit warm, some cold blue with a screen's
flicker, some dark with blinds), balconies with clutter, air-conditioner boxes with drip
stains, pipes and conduits climbing the walls, a cornice, and a crowded roof with water
tanks, antennas, satellite dishes and a stair hut. It frames the coffee shop on the left and
the stairway on the right, and gives the signs their walls.

## 2. Context and orientation

- `architecture.md` §3 (massing), §4 (contracts), §5 (texel density, face budgets).
- The ground floor's bays belong to others: everything inside the coffee-shop bay to
  `cafe` (T02), the stair bay's ground floor, the galleries and the facade face behind the
  galleries (the gallery zone in `core.layout`) to `stairway` (T03). This task builds the
  ground floor's frame only: the corner piers, the pier between the bays, and the slab edge
  over them at the first-floor level.
- Sign slots on the building (`core.layout.SIGN_SLOTS`) are filled by `signs` (T05). Leave
  each slot's wall area plain (no window, no balcony across it) and, where a slot asks for a
  mount, nothing else in its rectangle.

## 3. Scope

Owned: `src/cpb/building/**`, `tests/building/**`, this plan. Not this task: signs, the stair
and galleries, the coffee shop, lights other than the room backdrops' own glow. Non-goals:
modelled room interiors (a window shows a flat pixel backdrop a short way behind the glass),
anything on the neighbouring buildings.

## 4. Interfaces

Consumes `core.layout` (building box, floor levels, bays, gallery zone, sign slots),
`core.pixel`, `core.materials`, `core.geom`, `core.anim` (for any window flicker: a TV glow,
a light switching), `core.scene.Ctx`. Provides `build(ctx)` in `src/cpb/building/__init__.py`
building into `CPB_building`; names prefixed `building.`.

## 5. Plan of work

**M1. Massing and facade.** The envelope with the window grid per floor (vary it: wide
windows, narrow ones, a blocked-up one), the gallery zone and sign slots left clear, the
ground-floor frame. Pixel textures for concrete panels, tile, stains (drawn at the texel
density). Proof: harness render of `--view building` and `--view hero`.

**M2. Windows with life.** Frames, glass, sills; a room backdrop behind each window drawn as a
pixel image (curtains, shelves, a lamp, a plant, a poster, a silhouette, a TV's glow) from a
seeded set; a pattern of lit, dim and dark; a few windows animated over the loop (a TV's
flicker, a light that switches once) by `core.anim`. Proof: harness render at night light
(`--atmos` if present, else the stage) shows varied windows.

**M3. Clutter.** Balconies with railings, laundry, plants, a bike; air-conditioners with
drip stains; pipes, conduits and cable bundles; the cornice; the roof (water tanks on legs,
antennas, satellite dishes, a stair hut, vents, a parapet). Proof: harness renders of
`--view roof` and `--view hero`; face budgets in the tests.

## 6. Validation and acceptance

- `node scripts/check-task.mjs T01` exits 0.
- `tests/building/` checks: everything in `CPB_building`, names prefixed; nothing inside the
  coffee-shop bay, the stair bay's ground floor or the gallery zone; every sign slot's
  rectangle free of building geometry in front of the wall; face budgets of §5; at least
  three window states and at least one animated window, periodic over the loop.
- Harness renders looked at, wide and close: the texels read as pixels; the facade reads as
  a lived-in tenement.

Human checks: whether the facade looks lived in rather than repeated.

## 7. Idempotence and recovery

`build(ctx)` builds from nothing each time; scratch in `.tmp/T01/`.

## 8. Progress

Started 2026-12-13 15:45 (PowerShell clock). Failed repairs to any behaviour: 0.

- [x] 2026-12-13 M1 massing and facade: ground frame (piers, slab edge outside the gallery
  zone, a slab behind it), side and back walls, five facade bands with 27 openings cut as a
  grid of cells with reveals (`mesh.wall`), three facade textures (tile floors 1-2, plaster
  3-5 left, concrete panels right), belt courses, a three-step cornice; the hologram's wall
  left plain with a flush, faint painted ghost sign. Renders `.tmp/T01/b2.png`, `h2.png`.
- [x] 2026-12-13 M2 windows with life: frames, mullions, sills, lintels, glass per floor
  (`cpb_glass`), a pixel room drawn per window (`rooms.draw`, 8 looks: warm, dim, tv, dark,
  blinds, neon, grow, fluoro), curtains and blinds just behind the glass, security bars on 5,
  flower boxes on 3, a boarded and a bricked-up opening, 2 cracked panes, 2 laundry poles;
  4 animated rooms (2 TV flicker, 1 light that goes off and on mid-loop, 1 failing tube),
  each steady at the seam. Night render `.tmp/T01/b_atmos2.png`.
- [x] 2026-12-13 M3 clutter: 5 balconies (rusty railings, plants, laundry, bike, chairs,
  crates, a grill, an AC, a dish, lanterns, 3 porch bulbs), 9 wall AC units with fan faces
  and drip stains, sill stains, 3 downpipes with hoppers and brackets, a gas line and meter,
  3 sagging cable runs and a vertical bundle, 3 wall dishes, posters, tags and a number plate
  on the piers, pier trim; the roof: slab, parapet and coping, a wood water tank on tall legs
  (seen over the cornice) and a metal one, the stair hut with door, lamp, vent and dish, a
  lattice mast with a blinking red light, 4 aerials, 4 dishes, vents and fans with a duct,
  planters, chairs, crates, a tarp heap, gas bottles, washing, string lights, cables over the
  parapet, a pigeon coop, tyres, a ladder, a potted tree. Renders `r6.png`, `h5.png`.
- [x] 2026-12-13 tests: 8 in `tests/building/test_building.py`, all pass; each shown failing
  on a planted fault in a scratch copy (table below).
- [x] 2026-12-13 `node scripts/check-task.mjs T01`: PASS (see Validation evidence).

### Validation evidence (2026-12-13)

- `node scripts/check-task.mjs T01` -> `T01 PASS`: py-compile 10 files; unit-tests 8 passed;
  build 1.0 s; scene checks file-reopens, pixel-textures, low-poly, rebuild-from-source pass;
  preview `.tmp/T01/check.png`.
- Module size (probe over `CPB_building`): 194 objects, 6,087 faces, largest object 561 faces
  (`building.cables`).
- Looked at, stage light: `building` view (b4.png: varied windows, balconies, AC units,
  pipes, cornice, the plain wall), `hero` (h5.png), `roof` (r6.png: tanks, hut, mast,
  aerials, dishes, coop, string lights, the billboard footprint empty), close views
  (c3.png tile and bars, c_upper.png neon room, curtains, blinds, AC, cables; c_f5.png
  plaster with brick spalls and cracks; c_pier2.png posters on the middle pier): texels read
  as hard pixels at close range.
- Looked at, night (`--atmos`): b_atmos2.png, r_atmos.png: the window pattern reads warm,
  blue, magenta, green against a black facade; the porch bulb and string lights read on the
  roof view. With the siblings' current code (`--only building,cafe,stairway,signs,street`):
  all_building.png, all_hero.png: the hologram sits on the plain wall, the blade banner at
  the corner clears the facade clutter, the galleries fill the gallery zone.

### Planted faults (each test failing once; scratch copies in `.tmp/T01/fault/`)

| Test | Fault planted | Failed with |
|---|---|---|
| test_names_and_collection | an unprefixed empty `stray` linked into `CPB_building` | `AssertionError: stray` |
| test_other_tasks_zones_empty | slab edge built full width (not clipped at the gallery zone) | `gallery_zone holds building geometry: ['building.slab_edge']` |
| test_sign_slots_clear | belt courses not broken at slot volumes | `slot vertical_banner holds building geometry: ['building.belts']` |
| test_openings_fit_the_facade | f1c moved to x -2.6 | `('f1b', 'f1c')` |
| test_face_budgets_and_flat | cornice shaded smooth | `building.cornice` |
| test_pixel_textures | pixel surfaces' image nodes set to Linear | `('building.dish', 'Linear')` (the first material met) |
| test_windows_states_and_animation | TV pattern's closing hold removed | `a step at the seam: building.room_f1c` |
| test_ground_frame_and_roof | mast 1 m taller | `('building.mast', 26.40...)` |

Each fault failed only its own test (`.tmp/T01/faults.py`).
- [x] 2026-12-13 review round 1 (repair executor), items 4 and 5:
  - item 4: `rooms.backdrop_depths` sets every pair of overlapping room backdrops apart by
    `plan.BACKDROP_STEP` (0.015 m), the first in plan order in front; `facade.windows` places
    each backdrop at its depth (one line there: facade.py is where backdrops are placed).
    25 backdrops, 10 pushed back (y 0.795 or 0.810; overlaps also reach across floors).
    In the built file no two overlapping backdrops are within 1 cm in depth
    (`building.room_f2a` y 0.810, `building.room_f2b` 0.780).
  - item 5: true: the string-light post started at RZ + 0.45 (19.65) over bare deck (a ray
    down beside it hits `building.roof_slab` at 19.200; the planters start at y 4.9). It now
    spans 19.20 to 21.60. Looked at `.tmp/R1/after/roof.png` and a crop: the grey post runs
    from the last bulb down to the deck beside the planters.

## 9. Surprises and discoveries

- `core.layout.SLAB_EDGE` (x -8..8) and `GALLERY_ZONE` (x 0.3..7.6) overlap in x 0.3..7.6,
  y -0.15..0.4, z 4.0..4.35: the layout gives the band to T01 and the zone says T01 builds
  nothing there. Resolved inside the module (D-T01-1); worth a note in the layout docstring.
- Transmissive glass stops a room backdrop's light from reaching the sills, bars and
  balconies outside (no caustics); the panes are set `visible_shadow = False` so the glow
  spills out [O: render b_atmos].
- Under `--atmos` as it stands (2026-12-13 16:15) the facade away from lit windows is close
  to black: its forms (balconies, AC units, cornice) read only near a lit window, a porch
  bulb, or a sign's spill. For the polish list.
- A balcony slab hung below its floor line enters the gallery zone at floor 3 (z 10.04 <
  10.2); found by `test_other_tasks_zones_empty`'s first draft. Balcony slabs now sit on the
  floor line.
- `--extra-modules` appends to `cpb.__path__`, so it cannot shadow a module of the tree: the
  planted faults run on full scratch copies of `src/` and the tests instead.
- The roof's clutter 3 m behind the parapet is hidden from the street at the `hero` and
  `building` views (sight line over the cornice); only what stands near the front edge on
  tall legs shows (D-T01-8).

## 10. Decision log

| Id | Decision | Why |
|---|---|---|
| D-T01-1 | The slab edge is built over the café bay and the piers only, not across the gallery zone | The zone is T03's; the gallery's own slab covers the stair bay at that level |
| D-T01-2 | Balcony slabs sit on the floor line (deck 0.16 m above it); balcony doors' sills at 0.19 | Keeps floor-3 balconies out of the gallery zone (top 10.2) |
| D-T01-3 | Each facade band's UVs start at its floor line (`box_uv_multi`, `z_ref`); per-material texture sizes in one object | The slab line drawn at a texture's bottom lands on the floor; many parts merge into few objects |
| D-T01-4 | One room picture per window (25), 30 texels a metre, 0.61 m behind the glass, margins 0.45 m at the sides, 0.95 m above, 0.35 m below | The street looks up into the rooms; the parallax shows the upper part of the room |
| D-T01-5 | Small emissive props (porch bulbs, lanterns, the hut lamp, string lights, the mast's warning light) are part of the building's dressing; the module makes no Blender light | The plan leaves lights to their owners; these are surfaces that glow, as the room backdrops do. Easy to drop: `plan.BALCONY_BULBS`, `"lantern"` in `plan.BALCONIES`, `roof.stair_hut`, `roof.garden_and_junk` |
| D-T01-6 | The plain wall behind `facade_holo` carries a faint painted ghost sign (`building.mural_0`), flush in a gap of the wall, nothing in front of it | Plain for the hologram but not blank; low contrast so the hologram reads |
| D-T01-7 | The module's face budget is 60,000 (tested); it uses about 6,100 | A share of the scene's 400,000 that leaves the street, signs and figures room |
| D-T01-8 | Water tank A stands near the front (y 2.15) on 2.4 m legs | Seen over the cornice from the street views |
| D-T01-9 | Animated rooms hold their first value over the first and last frames of the loop; the light that switches goes off at frame 97 and back on at 201 | No change of light at the seam (R7) |
| D-T01-10 | Keep-clear volumes: each other module's slot bounds grown 0.3 m along its normal; for `air` and `blade` mounts also back to the wall; the roof billboard's footprint and legs x -7.3..1.3, y 1.8..4.2, and nothing above the parapet + 0.25 m in front of it | What "plain" and "clear" mean in a test |

## 11. Contract change requests

None.

## 12. Outcomes and retrospective

The building is built by `cpb.building.build(ctx)` into `CPB_building` (194 objects, 6,087
faces, 1 s), passes its 8 tests and the per-task check, and was looked at wide and close,
under the stage light and at night, alone and with the siblings' current code.

Not verified: how the facade reads in the final stills under T07's finished light and T08's
cameras; the whole gate (the orchestrator's); render cost of the 25 emissive backdrops
behind glass in the full-quality loop.

Weak or unfinished, for the polish list: at the current night light the facade's forms are
nearly invisible away from lit windows; the roof's clutter is hidden from the street views
except the tank, mast and dishes on the front parapet; the satellite dishes read as plain
discs; the painted ghost sign may compete with the hologram (drop `building.mural_0` if so);
the facade bands' textures repeat every 8 m (broken up by stains and openings, still visible
on a wide still).
