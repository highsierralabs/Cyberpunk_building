---
id: T03-stairway
title: The stairway, the galleries and the apartment doors
status: draft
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

## 9. Surprises and discoveries

## 10. Decision log

## 11. Contract change requests

## 12. Outcomes and retrospective
