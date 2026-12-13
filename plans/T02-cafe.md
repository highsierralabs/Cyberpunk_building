---
id: T02-cafe
title: The coffee shop
status: draft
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

## 9. Surprises and discoveries

## 10. Decision log

## 11. Contract change requests

## 12. Outcomes and retrospective
