---
id: T12-public-release
title: Public release - the MIT licence, and the repository made public
status: done
depends_on: [T10, T11]
owns: [plans/T12-public-release.md, LICENSE]
reads: [architecture.md, AGENTS.md, README.md, docs/BUILD.md, docs/GOVERNANCE.md, .githooks/**]
updated: 2026-12-14
---

# T12: Public release

## 1. Purpose

The operator, 2026-12-14, after the showcase film (T11): "Let's go ahead and commit only the
scripts and credits. Leave it out of the README and build.md. Go ahead and let's make this
public. MIT license." Asked before the push, the operator also chose to commit the showcase's
three sound files, and to publish the history as it is (section 9).

## 3. Scope

Owned: `LICENSE` (the MIT text, as in the workspace's other public builds, copyright 2026
Kris E. Granholm) and this plan. Changed under their owners' plans: the README's licence
line and BUILD.md's "private repository" (T10's; neither mentions the showcase film), the
build's file-browser fix (T00's), the credits' licence note (T11's), and the profile,
`AGENTS.md`, `architecture.md` A6, the run log and the plan index (RUN's).

Not done: GitHub Pages (nothing here is a web page), a new release tag (the release is
still v1.0.0; the showcase and the licence are later commits on `main`), branch protection
(not asked for).

## 5. Plan of work

- M1. Before anything is published: scan every blob and commit message in the history for
  the account name, the machine name, home-folder paths, tailnet names and credentials
  (`.tmp/T12/scan_history.mjs`, reading the names at run time).
- M2. `LICENSE`; the licence named in the README; the documents that say "private" brought
  up to date.
- M3. The gate; the commits by path; the push (the `pre-push` hook scans the text files).
- M4. The repository made public (`gh repo edit --visibility public`), then read back:
  visibility, the licence GitHub detects, the files a visitor sees.

## 6. Validation and acceptance

- The history scan reports nothing but what section 9 lists, and the operator decided that.
- `node scripts/gate.mjs` passes; `plans-check --unowned` OK.
- The `pre-push` hook passes on the push.
- After M4: `gh repo view` reports PUBLIC and the MIT licence.

## 8. Progress

- [x] 2026-12-14 M1: 272 blobs and 45 commits scanned. One finding (section 9); the only
  identity in the history is the repository's noreply address. The operator chose to
  publish as is; T00 now keeps the path out of future builds.
- [x] 2026-12-14 M2: `LICENSE` copied byte for byte from `Platonic_solids_viewer/LICENSE`
  (same MD5); the README, BUILD.md, the profile, `AGENTS.md`, `architecture.md` and the run
  log revised.
- [x] 2026-12-14 M3: `node scripts/gate.mjs` GATE PASS in 64.7 s (21 cases);
  `plans-check --unowned` OK (13 plans). Six commits by path, f0a9c7e to f1e6171, none
  with attribution, every subject at most 72 characters; the sound files went in as
  binary. `public-safety.sh HEAD` passed, and the `pre-push` hook passed on
  `git push origin main` (186299a..f1e6171).
- [x] 2026-12-14 M4: `gh repo edit --visibility public`. Read back with `gh repo view`:
  PUBLIC, licence `mit`. Read anonymously (no token): the API gives `"private": false`,
  `"spdx_id": "MIT"`; README.md, LICENSE, `showcase/audio/CREDITS.md` and a release still
  answer 200 from raw.githubusercontent.com; the showcase film's path answers 404.

## 9. Surprises and discoveries

- The released `docs/release/cyberpunk_building.blend` (v1.0.0, in the history since the
  release) holds one home-folder path with the account name: the Shading workspace's file
  browser folder, `C:\Users\<account>\Documents`, which factory startup sets and the file
  keeps (T00, Surprises 15). The kit's `public-safety.sh` runs `git grep -I`, which skips
  binary files, so the push of the release passed it. Removing it from the history would
  mean rewriting pushed history (baseline rule) and the v1.0.0 tag; the operator chose to
  publish as is, 2026-12-14.

## 10. Decision log

| When | Decision | Why |
|---|---|---|
| 2026-12-14 | The film stays out of git; the scripts, the credits and the sound files go in | The operator: scripts and credits only (the film is 68 MB and can be rebuilt); the sound files on the operator's answer, so a clone can rebuild it |
| 2026-12-14 | The sound files' licence stated in their CREDITS.md, not in the README | The operator asked that the README leave the showcase out; the note sits beside the files it is about |
| 2026-12-14 | `.ogg`, `.flac`, `.wav`, `.mp3` marked binary; the film's path ignored | So the sound is never converted, and the film cannot be added by accident |

## 12. Outcomes and retrospective

https://github.com/highsierralabs/Cyberpunk_building is public under the MIT licence since
2026-12-14, with its whole history: the design, the plans, the run log, the release files
of v1.0.0 and, since this task, the showcase's scripts, sound and credits (the film itself
is not tracked). Nothing deploys from it.

Known and accepted: the released v1.0.0 `.blend` holds one home-folder path with the
account name (section 9). Future builds do not (T00-D16).

For the workspace: the kit's `public-safety.sh` skips binary files, so a path inside a
`.blend`, a picture's metadata or any other binary is not scanned before a push. A
repository that publishes binaries needs another scan for them; this one used
`.tmp/T12/scan_history.mjs` (not tracked).
