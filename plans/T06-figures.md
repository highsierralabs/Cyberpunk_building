---
id: T06-figures
title: Low-poly people and a cat
status: draft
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

## 7. Idempotence and recovery

`build(ctx)` builds from nothing; scratch in `.tmp/T06/`.

## 8. Progress

## 9. Surprises and discoveries

## 10. Decision log

## 11. Contract change requests

## 12. Outcomes and retrospective
