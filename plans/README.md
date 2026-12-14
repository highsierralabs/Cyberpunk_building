---
owns: [architecture.md, AGENTS.md, CLAUDE.md, docs/GOVERNANCE.md, docs/RUN_LOG.md,
       .gitattributes, .gitignore, .githooks/**, plans/README.md,
       .gcg/contract.json, .gcg/open-items.json, docs/verification/**]
---

# Plans

One plan per task of `architecture.md` §8. The frontmatter above is RUN's: the files that
belong to the run and to no task, edited and committed only by the orchestrator (`RUN: `
subjects). Status lives in each plan's frontmatter, not here.

| Plan | Delivers | Needs |
|---|---|---|
| [T00-foundation](T00-foundation.md) | The shared kit and contracts (`cpb.core`), the build and the dev harness, the test runner, the scene checks, the gate and the per-task check | none |
| [T01-building](T01-building.md) | The building's envelope: facade with windows and room backdrops, side walls, balconies, air-conditioners, pipes, roof | T00 |
| [T02-cafe](T02-cafe.md) | The coffee shop: storefront with large panes, awning, its sign, the furnished warm interior | T00 |
| [T03-stairway](T03-stairway.md) | The residents' entrance, the exterior stair, the galleries and the apartment doors | T00 |
| [T04-street](T04-street.md) | Sidewalk, wet street, neighbours, cables, street lamp and props | T00 |
| [T05-signs](T05-signs.md) | Neon signs and animated hologram advertisements | T00 |
| [T06-figures](T06-figures.md) | Low-poly people at the anchors, and a cat | T00 |
| [T07-atmosphere](T07-atmosphere.md) | World, moonlight, fog, rain, drips, steam, the compositor look | T00 |
| [T08-shots](T08-shots.md) | Cameras for the stills and the loop, the render and encode tools, the shot checks | T01 to T07 |
| [T09-polish](T09-polish.md) | The polish pass from the stills, in the live Blender | T08 |
| [T10-release](T10-release.md) | The release files, README, build page, screenshots | T09 |
| [T11-showcase](T11-showcase.md) | After the release, at the operator's request (2026-12-14): a showcase film of the seven stills as slow camera moves with dissolves, over rain, traffic and the café's murmur | T10 |
| [T12-public-release](T12-public-release.md) | After the release, at the operator's request (2026-12-14): the MIT licence, the history checked, the repository made public | T10, T11 |

Order: `T00 -> T01 .. T07 (in parallel) -> T08 -> stranger's pass -> T09 -> review ->
repairs -> confirmation -> T10`; then `T11`, then `T12`.

## The working loop for a module task (T01 to T07)

1. Write in your own folder, `src/cpb/<module>/`, with `build(ctx)` as the entry point.
2. Look at it alone: `node scripts/harness.mjs --only <module> --view <view> --out
   .tmp/<task>/<name>.png`, then open the PNG and look. Add `--atmos` to see it in the
   night's light once `atmos` exists.
3. Test it: `tests/<module>/test_*.py`, run by `node scripts/test.mjs --module <module>`.
4. Before reporting: `node scripts/check-task.mjs <task id>` exits 0.

Headless Blender only. The live Blender belongs to the orchestrator.
