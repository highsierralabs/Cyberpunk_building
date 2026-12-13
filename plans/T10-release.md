---
id: T10-release
title: Release - files, README, build page
status: draft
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

**M1. Release files.** Render and copy into `docs/release/`. Proof: `release-check.mjs`
passes.

**M2. README and build page, with pictures.** From the release files only; every picture
looked at. Proof: links and pictures resolve; no line claims what no check or look showed.

## 6. Validation and acceptance

- `node tools/release-check.mjs` passes on `docs/release/`.
- `node scripts/gate.mjs` passes with the files in place.

## 7. Idempotence and recovery

The release build can be run again; it overwrites `docs/release/`.

## 8. Progress

## 9. Surprises and discoveries

## 10. Decision log

## 11. Contract change requests

## 12. Outcomes and retrospective
