---
id: T07-atmosphere
title: Atmosphere - night, fog, rain, steam, the look
status: draft
depends_on: [T00]
owns: [plans/T07-atmosphere.md, src/cpb/atmos/**, tests/atmos/**]
reads: [architecture.md, AGENTS.md, src/cpb/core/**]
updated: 2026-12-13
---

# T07: Atmosphere

## 1. Purpose

The dark and brooding night that holds the scene together. A near-black sky with a faint
cloud glow from the city beyond; a cold, dim moon or skyglow fill; layered fog that thickens
with distance and height and catches the neon in halos; rain falling in streaks across the
frame, splashing on the sidewalk and the awning, dripping from edges; steam rising from the
street vents and a rooftop exhaust; and the look: AgX colour, a bloom that makes the neon
bleed, a slight colour grade toward teal and magenta, a vignette, a little chromatic
aberration at the edges.

## 2. Context and orientation

- `architecture.md` §1 (R3, R7), §3, §5 (darkness target), §6 (`atmosphere-present`,
  `dark-with-accents`), and the prototypes `.tmp/proto/proto_look.py` (fog cube, compositor
  bloom) and `proto_loop.py` (GN rain with exact periodicity).
- Rain must be exactly periodic over the loop: falling distance per loop a whole multiple of
  its column height, positions from a seeded random, Geometry Nodes with the Scene Time node.
- Steam rises from the street's vents (`street.vent_*` objects from T04, if present in the
  scene; otherwise from vent positions this task can take from `core.layout`; record which).
- The compositor and the view transform are this task's; resolution and samples are T08's.

## 3. Scope

Owned: `src/cpb/atmos/**`, `tests/atmos/**`, this plan. Non-goals: a sky with a city
skyline; lightning; thunder.

## 4. Interfaces

Consumes `core.layout` (the street's extent, the camera region), `core.materials`,
`core.anim`, `core.render`. Provides `build(ctx)` into `CPB_atmos`, setting the world and
the compositor; names prefixed `atmos.`; the fog object(s) carry `cpb_fog = True`, the rain
`cpb_rain = True` (the checks read them).

## 5. Plan of work

**M1. Night, fog and the look.** World, fill light, fog volumes (a ground layer and a
general haze; density tuned so the building stays legible), the compositor and colour. The
riskiest point is fog that halos the neon without greying the whole frame. Proof: harness
render of `--view hero` with a stand-in emissive bar in the harness scratch.

**M2. Rain and water.** GN rain streaks, splashes on the ground plane band, drips from named
edges (awning edge from `core.layout` or the café's, recorded), all periodic. Proof: renders
at frames 1, 145 and 289; frame 289 matches frame 1.

**M3. Steam.** Volumetric or card steam from the vents and the roof exhaust, periodic.
Proof: renders at two frames.

## 6. Validation and acceptance

- `node scripts/check-task.mjs T07` exits 0; `atmosphere-present` passes on a build of
  `core` + `atmos`.
- `tests/atmos/`: fog and rain present; rain positions at frame 289 equal those at frame 1;
  the compositor node group set; no Python driver.
- Harness renders looked at, at two frames.

Human checks: brooding, not murky; the neon blooms in the fog; the rain reads.

## 7. Idempotence and recovery

`build(ctx)` builds from nothing; scratch in `.tmp/T07/`.

## 8. Progress

## 9. Surprises and discoveries

## 10. Decision log

## 11. Contract change requests

## 12. Outcomes and retrospective
