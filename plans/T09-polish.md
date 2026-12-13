---
id: T09-polish
title: Polish
status: draft
depends_on: [T08]
owns: [plans/T09-polish.md]
reads: [architecture.md, AGENTS.md, src/**, tools/**]
updated: 2026-12-13
---

# T09: Polish

## 1. Purpose

Make it beautiful as a person meets it: the stills and the loop. One pass, alone, after the
stranger's pass and before the review round, from the list below, kept since the first
picture.

## 2. Context and orientation

- The skill's polish rules (in the orchestrator's brief): owns no path but this plan; in
  any module it may change numbers, colours, lighting, materials, layout of props, textures,
  motion timing, framing and wording; it changes no commitment, no contract, no check's
  threshold.
- About an hour: a floor of 45 minutes of work, a deadline of 90.
- Works through the live Blender with the MCP (the only agent driving it during this task)
  and the headless renders; the scripts stay the only source.

## 3. Scope

Every module's numbers and looks; no new feature; no contract change.

## 4. Interfaces

None new.

## 5. Plan of work

From the list, weakest state first; then what a person sees first (the hero); then the
rest. Stills kept before and after each change, at full frame and close.

**The list** (each item with the still or the steps that show it):

- (kept from the first picture onward by the orchestrator)

## 6. Validation and acceptance

- `node scripts/gate.mjs` passes after the pass.
- Before and after stills of every shot, looked at.

## 7. Idempotence and recovery

Each change is in the scripts; a rebuild reproduces it.

## 8. Progress

## 9. Surprises and discoveries

## 10. Decision log

## 11. Contract change requests

## 12. Outcomes and retrospective
