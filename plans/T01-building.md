---
id: T01-building
title: The building - envelope, facade, windows, roof
status: draft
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

## 9. Surprises and discoveries

## 10. Decision log

## 11. Contract change requests

## 12. Outcomes and retrospective
