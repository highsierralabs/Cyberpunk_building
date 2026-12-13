---
id: T05-signs
title: Neon signs and hologram advertisements
status: draft
depends_on: [T00]
owns: [plans/T05-signs.md, src/cpb/signs/**, tests/signs/**]
reads: [architecture.md, AGENTS.md, src/cpb/core/**]
updated: 2026-12-13
---

# T05: Neon and holograms

## 1. Purpose

The cyberpunk in the picture. Neon: a tall vertical banner sign down the building's corner
in invented katakana-like glyphs, signs on the neighbours and the far wall, a sign by the
stair, tubes that buzz and flicker (one letter dead, one stuttering). Holograms: animated
advertisements that float in the air and on the facade, drawn as pixel-art sprite sheets
with scanlines and a glitch now and then: a koi that swims in a loop, a face that smiles and
winks, a rotating can of an invented drink, a ramen bowl with rising steam, a scrolling text
crawl, a dancing figure. A rooftop billboard. Every name is invented; no real brand.

## 2. Context and orientation

- `architecture.md` §1 (R3), §3, §4, §5 (sprite sheets up to 2048 x 256).
- `core.layout.SIGN_SLOTS`: every slot not owned by `cafe` is this task's. Each slot gives a
  rectangle, its wall normal and a mount type; fill each with a sign or a hologram.
- `core.materials.neon` and `core.materials.hologram` give the shared look: use them, with
  this task's textures and timings. Spill: neon lights its wall through emission in Cycles;
  add a small area light only where a sign must colour something it cannot reach.
- Animation: sprite frames and flicker by `core.anim`, periodic over the loop; a hologram's
  frame index must change over the loop (`holo-animated`).

## 3. Scope

Owned: `src/cpb/signs/**`, `tests/signs/**`, this plan. Non-goals: the café's own sign
(T02); sky billboards or flying ads (no background city).

## 4. Interfaces

Consumes `core.layout.SIGN_SLOTS`, `core.pixel` (glyph font, sprite drawing),
`core.materials` (`neon`, `hologram`), `core.geom` (tubes along glyph strokes, frames,
brackets, projector boxes), `core.anim`. Provides `build(ctx)` into `CPB_signs`; names
prefixed `signs.`; each hologram object carries a custom property `cpb_hologram = True` and
each neon sign `cpb_neon = True` (the checks read them).

## 5. Plan of work

**M1. One neon sign, one hologram, end to end.** The vertical banner (glyph strokes turned
into low-poly tubes with a backing box and brackets) and the koi hologram (sprite sheet, a
projector box, scanlines, a glitch window), both animated and periodic. The riskiest point
is a hologram that reads as light in the air, not a pasted picture. Proof: harness render of
`--view signs` at two frames.

**M2. Fill the slots.** Every slot filled; four to six holograms of different kinds; neon
on the neighbours, the far wall and by the stair; flicker patterns that differ. Proof:
harness renders, wide.

**M3. Tune.** Strengths and sizes against the darkness target (§5): signs bright but not
blowing out the frame. Proof: render with `--atmos` if present.

## 6. Validation and acceptance

- `node scripts/check-task.mjs T05` exits 0; `neon-present` and `holo-animated` pass on a
  build of `core` + `signs`.
- `tests/signs/`: every non-café slot filled; at least four holograms, each with a frame
  index that differs between two frames and repeats after the loop; flicker periodic; no
  text from a list of real brand names (a short deny-list in the test); images Closest;
  face budgets.
- Harness renders looked at at two frames.

Human checks: do the holograms look like light in rain, and is the neon legible as signs?

## 7. Idempotence and recovery

`build(ctx)` builds from nothing; scratch in `.tmp/T05/`.

## 8. Progress

## 9. Surprises and discoveries

## 10. Decision log

## 11. Contract change requests

## 12. Outcomes and retrospective
