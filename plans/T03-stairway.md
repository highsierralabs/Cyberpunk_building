---
id: T03-stairway
title: The stairway, the galleries and the apartment doors
status: done
depends_on: [T00]
owns: [plans/T03-stairway.md, src/cpb/stairway/**, tests/stairway/**]
reads: [architecture.md, AGENTS.md, src/cpb/core/**]
updated: 2026-12-13
---

# T03: The stairway

## 1. Purpose

The right half of the ground floor and what climbs above it: the residents' entrance
(a lobby door with a buzzer panel, a bank of battered mailboxes, a bicycle rack, a flickering
fluorescent tube), and an exterior steel stair rising from the sidewalk to galleries with
the apartment doors, as on a city walk-up. Each door is closed and not enterable, but each is
someone's: a number, a peephole, a door light, an intercom, a doormat, an umbrella stand,
shoes, a potted plant, a delivery box, laundry on the railing, stickers. Mesh railings, drip
edges, a lamp at each landing.

## 2. Context and orientation

- `architecture.md` §1 (R2), §3, §4. The stair bay's ground floor, the stair, the galleries
  (`core.layout.GALLERIES`, `STAIR`) and the facade face behind the galleries (the gallery
  zone) are this task's. The building's frame and the rest of the facade are T01's.
- `stair_person` in `core.layout.FIGURE_ANCHORS` is a person on the stair or a gallery,
  placed by T06: the stair at that point must be walkable (a step or landing under the
  anchor). `stair_side` sign slot is T05's.

## 3. Scope

Owned: `src/cpb/stairway/**`, `tests/stairway/**`, this plan. Non-goals: anything behind a
door; the building's upper facade; signs.

## 4. Interfaces

Consumes `core.layout` (stair bay, stair foot and landings, galleries, gallery zone,
anchors), `core.pixel`, `core.materials`, `core.geom`, `core.anim` (a flickering tube, a
door light that blinks). Provides `build(ctx)` into `CPB_stairway`; names prefixed
`stairway.`.

## 5. Plan of work

**M1. The stair and the galleries.** Stringers, treads, landings, the galleries' slabs and
railings, from the sidewalk foot to each gallery level, at believable rise and run. The
riskiest part is that it reads clearly as a stair leading up to the doors from the street
camera. Proof: harness render of `--view stairway` and `--view hero`.

**M2. Doors and life.** The gallery-zone facade with the apartment doors (at least three a
gallery), door lights, numbers, and the per-door clutter; the entrance at the foot. Proof:
harness renders close and wide.

**M3. Light and motion.** Landing lamps, door lights (one blinking over the loop), the
entrance's fluorescent tube flickering, all periodic. Proof: tests; render at two frames.

## 6. Validation and acceptance

- `node scripts/check-task.mjs T03` exits 0; `stair-reaches-galleries` passes on a build of
  `core` + `stairway`.
- `tests/stairway/`: steps ascend monotonically from the sidewalk to each gallery level with
  rise 0.15 to 0.22 m; at least three doors a gallery; a step or landing under the
  `stair_person` anchor; animation periodic; images Closest; face budgets.
- Harness renders looked at.

Human checks: does it read as a stair up to closed apartment doors, and do the doors look
lived behind?

## 7. Idempotence and recovery

`build(ctx)` builds from nothing; scratch in `.tmp/T03/`.

## 8. Progress

- [x] 2026-12-13 15:45 started (executor T03, wave 1); read the brief, AGENTS.md,
  architecture.md, the kit, the R2/R4 checks.
- [x] 2026-12-13 ~16:00 M1: treads (one mesh a flight, tagged `cpb_step`), landings
  (`cpb_step`), cut stringers, posts and braces, railings, gallery slabs (`cpb_gallery`) with
  downstand, drip edge and kerb, gallery railings open at the landings, canopy over gallery
  1 with gutter and downpipe. Harness `--view stairway`, `--view hero` looked at.
- [x] 2026-12-13 ~16:05 M2: gallery facade walls with openings, three apartments a gallery
  (doors 101-103, 201-203, `cpb_door` = level), barred kitchen windows lit from inside,
  intercoms, meter cabinets, conduit; per-door life; the ground-floor entrance (lobby door
  and lit lobby, buzzer, house number, mailboxes, service door, side window, bicycles,
  fluorescent tube, clutter under the stair).
- [x] 2026-12-13 ~16:10 M3: landing lamps (3), door lights (6: steady, buzz, blink, dead),
  tube (stutter), mailbox bulb, lobby light; all periodic (tests).
- [x] 2026-12-13 ~16:15 polish: air-conditioners, laundry pole with shirts on hangers,
  flower boxes, washer, tarp and bamboo blind on the railings, stencilled floor marks,
  cable runs, stickers on the stringer and posts, wet walkway puddles, bin and palm.
- [x] 2026-12-13 16:19 acceptance run (below). Failed repairs to any behaviour: 0 (one
  defect found and fixed once: the air-conditioner material lost its image, see Surprises).

### Acceptance evidence (2026-12-13)

`node scripts/check-task.mjs T03` (last run 16:19, after the final edit, exit 0):

```
py-compile       PASS  12 files, 0 errors
unit-tests       PASS  8 passed, 0 failed, 0 skipped
build            PASS  84 objects, 1 modules present -> .tmp/T03/check.blend
scene-checks     PASS  5 cases: 5 pass, 0 fail, 0 skip
  PASS file-reopens             107 images packed, 0 drivers all simple, no external path
  PASS stair-reaches-galleries  43 tread/landing tops; every gallery reached and has its doors
  PASS pixel-textures           107 image nodes Closest, 107 images within size
  PASS low-poly                 72 meshes flat, 4795 faces in all
  PASS rebuild-from-source      built from factory settings by the build; 84 objects in their modules' collections; source clean
preview          PASS  .tmp/T03/check.png (view stairway)
T03 PASS in 19.9 s
```

Unit tests (`tests/stairway/test_stairway.py`), each shown failing on a fault planted in a
scratch copy of the tree (`.tmp/T03/faults.py`, the copy's own `run_tests.py`):

| Test | Planted fault | Result |
|---|---|---|
| `test_names_and_collection` | an unprefixed material `rusty` | FAIL: `rusty` |
| `test_flights_ascend_at_a_walkable_rise` | tread 7 of each flight left out | FAIL: flight 1 has 19 tread tops |
| `test_doors_on_every_gallery` | `UNITS = 2` | FAIL: gallery 0: 2 doors |
| `test_tread_under_the_stair_person` | tread 12 of flight 1 left out | FAIL: no tread under (3.875, -2.0, 2.4) |
| `test_inside_footprint_and_sign_slot_clear` | house number moved to z 3.2 | FAIL: `stairway.house_number` in the `stair_side` slot |
| `test_animation_periodic_and_alive` | the tube light's Cycles modifier removed | FAIL: `stairway.tube_light energy` |
| `test_images_closest_and_within_size` | the tread image sampled Linear | FAIL: `stairway.tread` |
| `test_face_budgets_and_flat` | one smooth face on the frame | FAIL: `stairway.frame` |

Renders looked at (all in `.tmp/T03/`): `s1.png`, `s2.png`, `s3.png`, `check.png` (harness
`--view stairway`, stage light): the stair reads at once as a steel walk-up: the oxide-red cut
stringers show every step's profile, two flights climb diagonally past the galleries, the
galleries' grey fascias and mesh railings make two horizontal bands, six coloured doors with
brass numbers, lit windows and clutter sit behind them. `hero1.png` (`--view hero`): the bay
fills the right half of the building's width; the canopy, the lamp poles and the laundry
read at that distance. Close views: `close1.png` (gallery 0, doors 102/103: numbers,
peephole, notice, stickers, intercom, plants, towel on the railing), `close_g1b.png`
(gallery 1: the gated door 202, 203, shirts on hangers, air-conditioner, meter),
`ground1.png` (the entrance: mailboxes, lobby door with the lit lobby behind the glass,
buzzer, bin, bicycles, stickers on the stringer). Night (scratch `.tmp/T03/night.py`: stage
ground only, near-black world, a faint moon, the module's own lamps): `night_stair2.png`,
`night_f70.png` (frame 70: door 103's light in its off phase), `night_street.png` (low,
from the far kerb), `night_g0b.png` (gallery 0 through flight 2): a dark bay where the
landing lamps, door lights, kitchen windows, the lobby and the tube are the only light.

## 9. Surprises and discoveries

- **`Canvas.to_image` replaces an image of the same name, and a material already made with
  the old image is left pointing at nothing (it renders pink).** Seen here: the
  air-conditioner material was asked for once per gallery; the get-or-create factory
  returned the first material while the second `to_image("stairway.aircon")` removed its
  image. Make a material and its image once (check `bpy.data.materials.get` first).
  `test_images_closest_and_within_size` now asserts every image node has a packed image.
  Worth carrying to AGENTS.md.
- **`SLAB_EDGE` (T01) overlaps `GALLERY_ZONE` (T03)** in z 4.0 .. 4.35 across the stair
  bay (x 0.3 .. 7.6, y -0.15 .. 0.4). `layout.py` gives the band to T01 and the zone to T03,
  and T01's plan says it builds nothing in the zone. Built to work either way: gallery 0's
  slab soffit is at 3.97 (3 cm under the band's bottom, so no coplanar faces), and a kerb
  along the wall (y -0.2 .. 0, z 4.2 .. 4.37) sits just outside the band's exposed top and
  front, so the band is hidden whether T01 builds it there or not. The doors' sills are the
  kerb's top (gallery z + 0.17). Not a defect; recorded for the orchestrator's integration look.
- **Flight 2 runs in the lane directly beside gallery 0's front edge**, so its inner
  stringer (y -1.5 .. -1.45) would cut through a railing on the slab's edge. The galleries'
  railings stand at y -1.41 instead, so the stringers pass just outside them; flight 1's inner
  railing ends at x 4.2, where it meets the underside of gallery 0's fascia, and the
  gallery's own railing guards the top of the flight. The top treads of each flight and their
  inner stringer pass 3 cm into the next gallery's downstand (bolted to it, as it were).
- The stair's cut stringers hide the treads from a camera at street height; the step profile
  (the saw-tooth) is what makes it read as a stair from the street, with the treads'
  undersides seen from below for the upper steps.

## 10. Decision log

| Id | Decision | Why |
|---|---|---|
| T03-D1 | Geometry gathered per part into one mesh object by a small accumulator (`stairway/mesh.py`): boxes, quads, prisms, tubes, each face with world box UVs (the same projection as `core.geom.box_uv`) or its own UV rectangle | One object per flight, per door, per door's clutter (84 objects in all) and exact UVs where they matter: each tread's top spans its texture once, so the yellow nosing lies on every tread's front edge whatever the flight's start x |
| T03-D2 | Cut (saw-tooth) stringers, open risers, diamond-plate treads with a worn yellow nosing; oxide-red paint on stair and railings against greenish walls | The step profile reads from the street; the open risers let the entrance show through; red against green is the strongest contrast the palette allows without neon |
| T03-D3 | Door sill on a 0.17 m kerb (door bottom = gallery z + 0.17, inside the check's 0.3) | Consistent with `SLAB_EDGE`'s top (4.35) on gallery 0, and the same on gallery 1 |
| T03-D4 | Densities: 32 texels a metre on walls and slabs (each gallery wall one 256 x 96 image, the ground wall one 256 x 128, so nothing repeats and flyers avoid the openings); 64 on steel and props; doors (32 x 72) and panels span their faces once | Inside §5 (16 to 64); detail where the eye goes |
| T03-D5 | The walkways use `core.materials.wet_ground` with a puddle mask along the open front | Door lights and lamps reflect on the gallery floors in the rain |
| T03-D6 | Lights: 3 landing lamps (landing 0b's buzzes), 6 door lights (101, 201, 202 steady; 102 buzz; 103 blink, 60 frames on in every 96; 203 dead), the entrance tube (stutter), a mailbox bulb, the lobby light. Each flickering lens keyed with the same pattern as its light | The plan's "one blinking" plus variety that reads as lived in; every pattern divides the loop |
| T03-D7 | One meter cabinet a gallery (at the boundary between apartments 1 and 2) | Doors 2 and 3 of each gallery stand 0.22 m apart: no room for a second |
| T03-D8 | Planted faults run in a scratch copy of `src/` and `tests/` with the copy's own `run_tests.py` | The tree is never touched; each test is seen failing on its fault |

## 11. Contract change requests

None.

## 12. Outcomes and retrospective

Done 2026-12-13 (about 35 minutes of wall time from 15:45). `src/cpb/stairway/` builds the
stair bay into `CPB_stairway`: 84 objects, 72 meshes, 4,795 faces, 107 packed Closest
images, 12 lights, every animation periodic. Files: `__init__.py` (the order), `mesh.py`
(the accumulator), `textures.py` (every pixel image), `mats.py` (shared materials),
`stair.py` (treads, landings, stringers, posts, railings, landing lamps), `gallery.py`
(slabs, kerbs, railings, canopy), `facade.py` (walls, doors, windows, door lights,
fittings), `lights.py`, `life.py` (each door's clutter, laundry, flower boxes),
`entrance.py` (the ground floor), `extras.py` (cables, stickers). Tests: 8 in
`tests/stairway/test_stairway.py`, each seen failing on a planted fault.

Not verified:
- How it looks under T07's atmosphere (world, moon, fog, rain) and the compositor: the
  lamp energies (landing 45 W, door 14 W, tube 55 W, lobby 45 W) were judged on a scratch
  night stage only (`.tmp/T03/night.py`).
- The seams with the siblings, which the harness does not build: T01's slab edge band and
  piers (see Surprises), T04's sidewalk under the posts, T05's `stair_side` sign over the
  lobby door, T06's figure on tread 12. Each is built to the layout's numbers; none is seen.
- The loop's seam as rendered (the tests prove each F-curve periodic; no frame 1 / 289
  render was compared), the 4K hero, and the render-time cost of the alpha mesh infill.

For the polish list (weak or unfinished to my eye):
- From the street camera the treads' tops are hidden behind the cut stringers; the yellow
  nosings show only from above. The stair reads by its saw-tooth profile and the treads'
  undersides.
- The landing lamp poles look spindly; the lamp heads are small at the hero's distance.
- The diamond mesh infill (12.5 cm cells) may shimmer at 1080p in the loop.
- The gallery soffits are plain dark concrete; the laundry is single flat panels; the
  mailbox labels are squiggles, not names.
