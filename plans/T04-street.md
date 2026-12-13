---
id: T04-street
title: The street - ground, neighbours, cables, props
status: draft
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

## 7. Idempotence and recovery

`build(ctx)` builds from nothing; scratch in `.tmp/T04/`.

## 8. Progress

## 9. Surprises and discoveries

## 10. Decision log

## 11. Contract change requests

## 12. Outcomes and retrospective
