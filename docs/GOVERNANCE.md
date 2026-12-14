# Repository governance

This repository follows the git governance baseline, version 1.1
(https://github.com/highsierralabs/Git_Governance/blob/main/BASELINE.md). Its thirteen
rules and its rules for parallel work apply as written. This page records the settings
it leaves open and anything this repository adds. A repository that runs parallel work
on task branches adds three rows: worktree location, task branch names, and whether
task branches are pushed.

| Setting | Value |
|---|---|
| Branch cycle | Direct commits on `main` |
| Who commits, and when | During the first build, up to tag `cyberpunk-building-v1.0.0`: the orchestrating agent commits each finished unit on its own, at the operator's standing request (the go-claude-go run). During a parallel wave only the orchestrator commits. After the release: only when the operator asks. The standing request ended with the release, 2026-12-13: from the closeout on, commits and pushes are made only when the operator asks |
| Commit unit | One finished plan milestone or task |
| Id scheme | The subject opens with what the commit belongs to: `T05: ` or `T05 M2: ` for a plan's work, `RUN: ` for the run's own files (the design, the run log, the governance files; listed in `plans/README.md`). Enforced by `commit-msg` |
| Attribution | Off |
| Tag scheme | `cyberpunk-building-design-<n>` for the approved design and each approved revision of it; `cyberpunk-building-vX.Y.Z` for releases. Annotated, never moved |
| Line endings | LF-normalized (`* text=auto eol=lf`); Blender files, pictures, video and sound marked `binary` |
| Gate command | `node scripts/gate.mjs`, which includes `node scripts/plans-check.mjs --unowned`. Before the foundation task has built the gate: `node scripts/plans-check.mjs --unowned` alone |
| Who pushes, and when | During the first build, the orchestrator, at milestones and at the release, as the operator approved in the opening answers (the brief: "set up a private remote repo"). After the release: only when the operator asks |
| A push publishes | Yes. The repository is public under the MIT licence since 2026-12-14, by the operator's decision (`plans/T12-public-release.md`); nothing deploys from it |
| Gate-then-amend | Off |
| Parallel work | Shared tree. Each plan's `owns` list is its set of paths; the orchestrator holds RUN's |

## Hooks

The hooks live in `.githooks/` and are switched on once per clone:

    git config core.hooksPath .githooks

They validate only. They never stage, write or commit.

## Additions

- Every change goes through the plan that owns its path (`plans/`, one owner per path,
  checked by `node scripts/plans-check.mjs --unowned`).
- The design in `architecture.md` changes only as its "What is agreed" section says.
- The hooks are kit 1.1 (since 2026-12-14), whose public-safety scan reads binary files
  too. `.githooks/safety-allow` allows one file, `docs/release/cyberpunk_building.blend`:
  the released v1.0.0 file holds one home-folder path (the Shading workspace's file browser
  folder, which factory startup sets), and the operator chose to publish the history as it
  is rather than rewrite it (`plans/T12-public-release.md`). The build no longer writes it
  (T00-D16); a new release of the file should drop the allow line.
- The live Blender session that the Blender MCP drives is a shared resource: only the
  orchestrator, or one agent it names at a time, drives it. Parallel work uses headless
  Blender.
