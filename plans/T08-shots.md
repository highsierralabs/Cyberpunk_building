---
id: T08-shots
title: Shots, the loop camera, rendering and integration
status: draft
depends_on: [T01, T02, T03, T04, T05, T06, T07]
owns: [plans/T08-shots.md, src/cpb/shots/**, tests/shots/**, tools/**]
reads: [architecture.md, AGENTS.md, src/cpb/core/**, src/cpb/**]
updated: 2026-12-13
---

# T08: Shots and integration

## 1. Purpose

The views a person gets: six to eight composed stills (a 4K hero of the whole building from
across the street at a low angle; the coffee-shop window with its people; the stairway up to
the doors; the holograms over the rain; a low shot across the puddles; the roof and its
billboard; a side detail of the vending machine, bikes and steam), and the loop camera with
its slow drift. And the means to make them: render tools for stills and loop frames, the
encode to MP4, the seam check, and the release build.

## 2. Context and orientation

- `architecture.md` §1 (R1, R6, R7, R10), §5 (resolutions, samples, times, file sizes, the
  phone copy), §6 (the shot checks: `cameras-render`, `loop-seam`, `release-stills`,
  `release-loop`, `release-phone`, `release-file`).
- This is the first task that sees the whole scene. It runs alone; it may drive the live
  Blender through the MCP to frame cameras, with the orchestrator's go-ahead, and must leave
  the scripts as the only source of the cameras.
- Defects found in other modules while framing are reported to the orchestrator, not fixed.

## 3. Scope

Owned: `src/cpb/shots/**`, `tests/shots/**`, `tools/**`, this plan. Non-goals: changing other
modules' content.

## 4. Interfaces

Consumes the whole scene and `core`. Provides `build(ctx)` into `CPB_shots` (cameras named
`shots.<name>`, the loop camera `shots.loop`, render settings per shot stored as custom
properties), each camera tagged `cpb_shot = "<name>"` with `core.scene.tag` (the checks find
the shots by that tag; there is no fixed list in `core.layout`), and in `tools/`: `render-stills.mjs` (all or `--shot`), `render-loop.mjs`
(`--frames a-b`, `--res`, `--samples`), `encode-loop.mjs` (ffmpeg, H.264 `yuv420p`; also the phone copy of R10: the loop five
times, H.264 Main, `+faststart`, no audio, as `architecture.md` §5 sets),
`loop-seam.mjs`, `release-build.mjs` (build, render, encode, copy into a target folder given
on the command line), `release-check.mjs docs/release` (cases `release-file`, `release-stills`, `release-loop`,
`release-phone`, written in the `gcg-result/1` form under the evidence runner as T00's gate
does; file names in `AGENTS.md` §5a). `tests/shots/` contributes the `loop-seam` case to
the gate's scene checks (`cameras-render` is already T00's, in `tests/checks/checks_r1.py`).

## 5. Plan of work

**M1. Cameras.** Frame each still and the loop camera's drift (periodic, slow, small).
Proof: renders of every camera at 960x540 looked at; tests.

**M2. Render times and samples.** Time a still at 4K and loop frames at 1080p on the idle
machine, set samples inside §5's times; record the times. Proof: the timing table in
Progress.

**M3. Tools and checks.** The render, encode, seam and release tools and checks, each case
shown failing once on a fault built for it. Proof: a loop rendered at low resolution and
encoded, `release-check.mjs` run on a scratch release folder.

## 6. Validation and acceptance

- `node scripts/check-task.mjs T08` exits 0; `node scripts/gate.mjs` passes over the whole
  scene.
- A low-resolution loop encoded and probed: 288 frames, 12 s, 24 fps; the seam check passes,
  and fails on a copy with a broken loop.
- Every still looked at at 960x540.

Human checks: are the compositions good, and does the loop drift feel slow and calm?

## 7. Idempotence and recovery

Renders go to `renders/` or a folder given on the command line (ignored); safe to repeat.

## 8. Progress

## 9. Surprises and discoveries

## 10. Decision log

## 11. Contract change requests

## 12. Outcomes and retrospective
