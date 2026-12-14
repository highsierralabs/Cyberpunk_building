---
id: T07-atmosphere
title: Atmosphere - night, fog, rain, steam, the look
status: done
depends_on: [T00]
owns: [plans/T07-atmosphere.md, src/cpb/atmos/**, tests/atmos/**]
reads: [architecture.md, AGENTS.md, src/cpb/core/**]
updated: 2026-12-13
---

# T07: Atmosphere

## 1. Purpose

The dark and brooding night that holds the scene together. A near-black sky with a faint
cloud glow from the city beyond; a cold, dim moon or skyglow fill; layered fog that thickens
with distance and height and catches the neon in halos; rain falling in streaks across the
frame, splashing on the sidewalk and the awning, dripping from edges; steam rising from the
street vents and a rooftop exhaust; and the look: AgX colour, a bloom that makes the neon
bleed, a slight colour grade toward teal and magenta, a vignette, a little chromatic
aberration at the edges.

## 2. Context and orientation

- `architecture.md` §1 (R3, R7), §3, §5 (darkness target), §6 (`atmosphere-present`,
  `dark-with-accents`), and the prototypes `.tmp/proto/proto_look.py` (fog cube, compositor
  bloom) and `proto_loop.py` (GN rain with exact periodicity).
- Rain must be exactly periodic over the loop: falling distance per loop a whole multiple of
  its column height, positions from a seeded random, Geometry Nodes with the Scene Time node.
- Steam rises from the street's vents (`street.vent_*` objects from T04, if present in the
  scene; otherwise from vent positions this task can take from `core.layout`; record which).
- The compositor and the view transform are this task's; resolution and samples are T08's.

## 3. Scope

Owned: `src/cpb/atmos/**`, `tests/atmos/**`, this plan. Non-goals: a sky with a city
skyline; lightning; thunder.

## 4. Interfaces

Consumes `core.layout` (the street's extent, the camera region), `core.materials`,
`core.anim`, `core.render`. Provides `build(ctx)` into `CPB_atmos`, setting the world and
the compositor; names prefixed `atmos.`; the fog object(s) carry `cpb_fog = True`, the rain
`cpb_rain = True` (the checks read them).

## 5. Plan of work

**M1. Night, fog and the look.** World, fill light, fog volumes (a ground layer and a
general haze; density tuned so the building stays legible), the compositor and colour. The
riskiest point is fog that halos the neon without greying the whole frame. Proof: harness
render of `--view hero` with a stand-in emissive bar in the harness scratch.

**M2. Rain and water.** GN rain streaks, splashes on the ground plane band, drips from named
edges (awning edge from `core.layout` or the café's, recorded), all periodic. Proof: renders
at frames 1, 145 and 289; frame 289 matches frame 1.

**M3. Steam.** Volumetric or card steam from the vents and the roof exhaust, periodic.
Proof: renders at two frames.

## 6. Validation and acceptance

- `node scripts/check-task.mjs T07` exits 0; `atmosphere-present` passes on a build of
  `core` + `atmos`.
- `tests/atmos/`: fog and rain present; rain positions at frame 289 equal those at frame 1;
  the compositor node group set; no Python driver.
- Harness renders looked at, at two frames.

Human checks: brooding, not murky; the neon blooms in the fog; the rain reads.

## 7. Idempotence and recovery

`build(ctx)` builds from nothing; scratch in `.tmp/T07/`.

## 8. Progress

Started 2026-12-13 15:45 (local). Failed repairs to any behaviour: 0 (one test assertion was
wrong twice in different ways; see Surprises; no behaviour needed a second repair).

- [x] 2026-12-13 15:47 Read the brief, AGENTS.md, architecture.md §1-§6, core, the
      prototypes; probed Blender 5.2.2's compositor and GN node APIs headless
      (`.tmp/T07/probe_comp.py`, `probe_cam.py`).
- [x] 2026-12-13 15:55 M1-M3 written: `src/cpb/atmos/` = `__init__` (build order sky, fog,
      rain, steam, look), `gn` (node-graph builder and the loop clock), `params` (every number,
      the fast mesh maker), `sky` (world, moon), `fog`, `rain` (rain, splashes, drips),
      `steam` (vent and roof puffs, the exhaust stack), `look` (AgX, compositor).
- [x] 2026-12-13 15:57 First check-task: PASS, `atmosphere-present` PASS on core + atmos.
- [x] 2026-12-13 16:00 Tests `tests/atmos/test_atmos.py` (8 functions), all pass; each shown
      failing on a planted fault in a scratch copy (table below).
- [x] 2026-12-13 16:05 Looked with a scratch stand-in scene (`.tmp/T07/standin/`, a dark
      facade, a warm window, neon bars, a wet road; not in the tree) and, once the siblings
      had `build()`, with core + atmos + every sibling as it stood (`.tmp/T07/look.py`).
      Tuned: rain glow down (0.12 -> 0.035), steam made additive-leaning (was a dark smudge
      over the café window), moon kept out of the fog (was a grey veil), fog density up for
      halos then trimmed at street level (café view), grade and bloom up a little.
- [x] 2026-12-13 16:08 Rain shelters (stair lane, umbrella) and a near-camera cull for rain
      and steam (a streak beside the lens was a huge blurred bar in close views).
- [x] 2026-12-13 16:12 Roof exhaust stack moved to a spot clear of T01's roof as built
      (it overlapped T01's stair hut by 0.25 m at the first position).
- [x] 2026-12-13 16:16 Periods chosen to differ at mid-loop (32, 96: divide 288, not 144).
- [x] 2026-12-13 16:20 Acceptance run (below). Status done.
- [x] 2026-12-13 16:23 Small fix (polish list item): the sidewalk vent's plume by the café made
      smaller (size 0.5, rise 2.6 m, grow 1.3) than the road vents'; stairway view looked at
      again (`z_stairway.png`: the café's right side clear, the stair bay's haze kept). Tests 8
      passed; check-task re-run PASS.

### Acceptance evidence (2026-12-13)

- `node scripts/check-task.mjs T07`: PASS in 18.9 s. py-compile 9 files 0 errors; unit tests
  8 passed; build 12 objects; scene checks 5 pass 0 fail 0 skip: `file-reopens` (2 images
  packed, 0 drivers), `atmosphere-present` ("2 fog volumes, 1 rain objects periodic";
  qualification: wet ground not checked, street not present), `pixel-textures`, `low-poly`,
  `rebuild-from-source`.
- `node scripts/test.mjs --module atmos`: 8 passed, 0 failed.
- Seam, atmos alone (harness `--only atmos --atmos --view atmos`, 960x540, 32 samples):
  frame 289 vs frame 1 mean |d| 0.000002 (max 0.0039); frame 145 vs frame 1 mean 0.0086.
- Seam, core + atmos + all six siblings as of 16:15 (scratch, hero view, 480x270, 16 samples):
  289 vs 1 mean 0.00064; 145 vs 1 mean 0.0173. The 0.00064 is not atmos's (atmos alone is
  0.000002); it is inside the §5 target (0.002).
- Darkness, same full build, hero view at gate size 480x270: median luminance 0.0998 (target
  <= 0.12), bright saturated share 2.64% (target >= 1%). At 960x540: 0.0975, 2.54% (frame
  145).

### Planted faults (each in a scratch copy under `.tmp/T07/fault/`, never the tree)

`python .tmp/T07/faults.py`, clean copy first: 8 passed.

| Fault planted | Test that failed |
|---|---|
| ground fog not tagged `cpb_fog` | `test_names_tags_collection` |
| even rain wraps (4) | `test_rain_exactly_periodic_odd_wraps` |
| no shelter under the stair (box moved away) | `test_rain_exactly_periodic_odd_wraps` |
| a splash period that does not divide the loop (25, 35) | `test_scattered_parts_periodic_and_moving` |
| splash periods that repeat at mid-loop (48) | `test_scattered_parts_periodic_and_moving` |
| drips start 0.5 m above the awning edge | `test_drips_hang_from_the_awning_edge_and_land_on_the_sidewalk` |
| steam a metre off its vents | `test_steam_rises_from_the_vents_and_the_roof_stack` |
| glare type Fog Glow, not Bloom | `test_compositor_and_view_transform` |
| a bright horizon (#8080a0) | `test_world_is_dark_with_a_glow_low_down` |
| a driver on the moon's energy | `test_no_drivers_anywhere` |

### What was looked at (PNGs in `.tmp/T07/`)

- Wide: `h_hero.png` (harness hero, atmos alone: rain over the dark, steam wisps from two
  vents and the roof, splashes as specks); `m4_atmos_f1/f145/f289.png` (harness atmos view);
  `c3_hero.png`, `z_hero_f145.png` (full build: brooding, neon reads, rain reads over the dark
  facade, street lamps throw visible cones into the haze, lower street not murky);
  `c4_stairway.png`, `c5_stairway.png` (vent steam drifts over the café's right side; a little
  hazy on the left), `c4_street.png` (low view: puddles mirror the neon, splash crowns read as
  pixel sparkles, pixel-dithered steam over the awning), `c5_roof.png` (sky navy with dim
  clouds, roof plume a faint wisp behind T01's stair hut).
- Close: `d3_cafe_close.png` (crisp; no streak on the lens), `d1_awning.png`,
  `d4_edge.png` (a few falling drops at the awning edge, steam puffs as dithered pixel
  smoke), `d1_signclose.png` (streaks catch the vertical banner's light; fog glow round it),
  `b8_fog.png` vs `b8_nofog.png` and `b9_fog.png` (what the fog adds: wider glow round the
  yellow and cyan bars, no grey veil).
- `check.png` (check-task preview): lit by the harness stage's bright key (no `--atmos` flag
  there), so the rain reads as a bright blue blizzard; the night itself is darker.
- [x] 2026-12-13 review round 1 (repair executor), item 8: `rain.drip_fall` gives each drop
  19 fall frames (18 of them falling, the nearest whole frames to its fall under G) and an
  acceleration of 10.21 m/s^2 (1.04 G, per point in `atmos_g`) so its stretched tip is on the
  sidewalk on its last falling frame, the frame before its splash starts; before, it stopped
  0.42 m up. Built file: every drop's lowest tip over frames 1-288 is 0.0000 m (20 drops).
  Periods and phases unchanged; the atmos tests (periodic over 288 frames, moving) pass.

## 9. Surprises and discoveries

- `atmos` builds first in `core.scene.MODULES`, so T04's `street.vent_<n>` objects never exist
  when it runs: steam reads `core.layout.STEAM_VENTS`. T04 placed its vents exactly there
  (`street.vent_0..2` at the layout's three positions, observed 16:10).
- Rain falling through the open stair and through the walker's umbrella read wrong; a streak a
  few decimetres from a camera inside the rain is a huge blurred bar. Both fixed in the GN
  graph: shelter boxes and a near-camera cull from the Active Camera node
  (`GeometryNodeInputActiveCamera` -> `GeometryNodeObjectInfo`, transform space ORIGINAL).
  Observed that the cull follows `scene.camera` changes without a frame change
  (`.tmp/T07/probe_camdep.py`: 74 streaks hidden with no camera, 76 at hero, 93 with a
  camera in the rain, back to 76).
- Transparent-mix steam over a bright window darkens it (a dirty smudge): a translucent BSDF
  passes less than the window gives. Steam is now Transparent dimmed by 0.3 x opacity, plus
  the lit colour scaled by opacity, plus a faint glow: it brightens what is behind it.
- A sun lamp in a volume greys the whole frame; with `visible_volume_scatter = False` on the
  moon, the haze is lit only by neon, windows and lamps, and stays dark elsewhere.
- Periods: something whose period divides 144 is back in place at mid-loop. The divisors of
  288 that do not divide 144 are 32, 96 and 288; splashes, drips and steam use 32 and 96.
- `core.render.configure` (called by the harness and the checks after the build) resets
  `view_settings.look` to None, so the look is done entirely in the compositor; AgX is set
  by both.
- Test-writing slips (not behaviour repairs): the image-prefix check first caught Blender's
  own `Render Result` and `Viewer Node` images; a float32 location compared with `==`.

## 10. Decision log

| When | Decision | Why |
|---|---|---|
| 15:50 | Every moving part runs on one clock, `floored_mod(frame - 1 + phase, period)` in GN with integer phases and periods dividing the loop | Integers are exact in float32, so frame 289 equals frame 1 exactly, by construction (seam 0.000002 measured) |
| 15:50 | Rain is a Python-built mesh of streak quads moved by a small GN graph (not GN-random points) | Seeded numpy gives full control of shape and placement; the GN graph is tiny; `atmosphere-present` reads evaluated vertices directly |
| 15:50 | 16,000 streaks, column 24 m, 5 wraps a loop (10 m/s), slant 0.12 | Odd wraps for the mid-loop check; 10 m/s is a raindrop's speed; count judged by eye on the hero |
| 15:52 | Card steam with pixel-drawn puffs (Closest), not volumetric | Cheap, exactly periodic, and in the pixel look; volumes left for the fog |
| 15:52 | Fog static (no animation) | Nothing for the seam to catch; the loop's motion comes from rain, steam and signs |
| 15:53 | Atmos builds a small exhaust stack (`atmos.exhaust_stack`, cap and collar) for the roof plume | Steam from nothing looks wrong; the stack is the steam's source, like the moon is the light's. Placed at (6.5, 9.5) against T01's roof as built (16:12) |
| 15:54 | `scene.cycles.transparent_max_bounces` raised to at least 32 | Rain, steam cards and holograms stack transparent layers; at 8 a ray can run out and go dark. A render setting, but one the atmosphere needs; T08 may raise it further |
| 16:02 | Moon kept out of the fog (`visible_volume_scatter = False`) | Halos without a grey veil (see Surprises) |
| 16:08 | Final numbers: haze 0.018, ground fog 0.065 thinning to 0 at 2.6 m, anisotropy 0.45; bloom threshold 0.9, strength 0.7, size 0.62; saturation 1.18; dispersion 0.012; vignette to 0.58 at the corners; rain glow 0.035 | By eye on the full build (hero, café, stairway, street, roof) and the darkness numbers (median 0.10, accents 2.6% at gate size) |
| 16:16 | Periods 32 and 96 (and 96 for the roof) | They differ at mid-loop (see Surprises) |

## 11. Contract change requests

None.

## 12. Outcomes and retrospective

Delivered `src/cpb/atmos/` (8 files) and `tests/atmos/test_atmos.py` (8 tests): the world and
moon, two fog volumes, rain with shelters and a camera cull, splashes, awning drips with
timed splashes, steam from the three street vents and a roof stack, and the look (AgX,
bloom, teal/magenta grade, saturation, chromatic aberration, vignette). Everything that moves
is exactly periodic; no driver. `check-task T07` passes; `atmosphere-present` passes.

Not verified:
- The full scene at full quality (4K, 256 samples) and the loop video: T08's.
- `dark-with-accents` and the seam check as the gate runs them (scope "scene"): measured
  here only with a scratch script on the siblings' work in progress at 16:15.
- Drips are small; seen as a few falling drops in a close view, not singled out in a wide one.
- Atmos alone moves the mid-loop frame by 0.0086 (mean, 960x540). If the gate's seam check
  wants frame 145 at least ten times the 0.002 margin (0.02) from frame 1, rain and steam
  alone will not give that; the full build without camera drift gave 0.0173. The loop
  camera's drift (T08) is what carries it.

Weak or unfinished (for the polish list):
- The stair bay reads a little hazy in the stairway view (the haze lit by the gallery lamps);
  judge it on the stills.
- The roof plume is faint from the street; most of it hides behind T01's stair hut in the
  roof view.
- Rain is mostly grey-white; it catches neon colour only close to a sign.
- The stack's position depends on T01's roof as built at 16:12; if T01 moves its stair hut,
  vents or aerials, check `.tmp/T07/overlap2.py` again.
