---
id: T10-release
title: Release - files, README, build page
status: ready
depends_on: [T09]
owns: [plans/T10-release.md, README.md, docs/BUILD.md, docs/screenshots/**, docs/release/**]
reads: [architecture.md, AGENTS.md, tools/**, docs/RUN_LOG.md]
updated: 2026-12-13
---

# T10: Release

## 1. Purpose

What someone finds when they open the repository: the released `.blend`, the stills and the
loop in `docs/release/`, a README that shows the scene (the hero first, then the range of
shots, the loop), and a build page that says how it was made, what was checked and what was
not, every known limit, and what it cost.

## 2. Context and orientation

- The templates `assets/readme-template.md` and `assets/build-doc-template.md` from the
  skill's folder, and the model README the operator chose
  (`Platonic_solids_viewer/README.md` with its `docs/BUILD.md`), read before this plan's
  brief is written.
- The release files are produced by `tools/release-build.mjs` after the last product change
  and checked by `tools/release-check.mjs`.
- "Build cost" sections hold "Filled in at the closeout." until the orchestrator writes them.
- No licence file: the operator has not chosen one.

## 3. Scope

Owned: the paths in the frontmatter. Non-goals: product changes.

## 4. Interfaces

Consumes the tools of T08.

## 5. Plan of work

**M1. Release files** (run by the orchestrator, after the last product change: the repair
batch of review round 1). `node tools/release-build.mjs docs/release` at the shots' own
settings: the `.blend`, seven stills at 3840x2160 and 256 samples, the loop frames at
1080p and 64 samples into `renders/release_frames` (not tracked, with its stamp), the loop
MP4 and the phone copy; frames 1, 145 and 289 kept in `docs/release/frames/` and tracked
(about 8 MB), because `release-loop` measures the seam on them. Then
`node scripts/gcg-evidence.mjs run release-check`. About 20 minutes of stills and 80 of
loop. Proof: `release-check` passes 4 of 4 under the runner.

**M2. README and build page** (the executor), from the skill's templates
(`assets/readme-template.md`, `assets/build-doc-template.md`) and the model the operator
chose (`../Platonic_solids_viewer/README.md` and its `docs/BUILD.md`), adapted to a scene
file instead of a web page: the way in is the release folder and "open
`docs/release/cyberpunk_building.blend` in Blender 5.2, choose a camera, render"; the lead
picture is the hero; a grid of the other shots; what it is, by what a person gets; "How to
use it" says how to look through each camera and render, where the stills and videos are, and
how to play the phone copy; "Good to know" names the few limits a user meets first (render
time on the CPU, Cycles only, the file's size); "Under the hood" one paragraph. Every number
is read from the release files. `docs/BUILD.md`: the stack with versions, how to rebuild,
what was checked and by whom (the gate's cases, the release check, the planted faults, the
stranger's pass, the review round and its confirmation, R9's looks in the live Blender),
every known limit (from the run log, the plans' Surprises, `docs/verification/planted-faults.md`
and the triage limits the orchestrator gives), and "Build cost: Filled in at the closeout."

**M3. Rebuilding with Blender and ffmpeg alone (R8, review round 1 item 2).**
`docs/BUILD.md` gives a Node-free path: the Blender command lines that build the file and
render the stills and loop frames (`src/build.py`, `tools/render_shots.py`, read their
arguments from the code) and the exact ffmpeg command lines that `tools/encode-loop.mjs`
runs for both videos. Proof, recorded in Progress: the Blender commands run here (build, one
still at small size, three loop frames at small size), and the two ffmpeg commands, run on
the release frames into a scratch folder, give files that `release-check`'s `release-loop`
and `release-phone` pass.

**M4. Pictures.** `docs/screenshots/`: the stills as JPEG at 1920 px wide (the lead hero, and
each other shot), and a short moving picture of the loop (a few seconds, small enough for a
README: an animated WebP or GIF made with ffmpeg from the release MP4). Every picture looked at.

## 6. Validation and acceptance

- `node tools/release-check.mjs docs/release` passes 4 of 4, through the evidence runner.
- `node scripts/gate.mjs` passes with the files in place.
- Every link and picture in README.md and docs/BUILD.md resolves; no line claims what no
  check or look showed; no home-folder path, machine name or account name in any file.

## 7. Idempotence and recovery

The release build can be run again; it overwrites `docs/release/`.

## 8. Progress

## 9. Surprises and discoveries

## 10. Decision log

## 11. Contract change requests

## 12. Outcomes and retrospective
