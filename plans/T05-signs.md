---
id: T05-signs
title: Neon signs and hologram advertisements
status: done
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

Evidence (2026-12-13, final code):

- `node scripts/check-task.mjs T05`: PASS in 23.2 s. py-compile 7 files; unit tests 8
  pass; build 193 objects; scene checks 6 pass: `file-reopens` (12 images packed, 0
  drivers), `neon-present` (64 neon objects in 8 slots, 12 flickering), `holo-animated` (6
  holograms, each animated and periodic), `pixel-textures` (14 image nodes Closest, 12
  images within size), `low-poly` (184 meshes flat, 5,070 faces in all),
  `rebuild-from-source`; preview `.tmp/T05/check.png` opened: every slot on the hero side
  shows its sign.
- `node scripts/test.mjs --module signs`: 8 passed, 0 failed. The deny-list holds 58 real
  brand names (and well-known fictional trademarks).
- Renders looked at (`.tmp/T05/`, harness, 960 x 540 unless noted): `signs_f1b.png` (wide,
  frame 1), `koi_close2.png` (frame 1) and `koi_f60.png` (frame 60): the koi has moved
  round the pond and the crawl has scrolled from KOIKOI to LOUNGE; `koi_f140.png` (frame
  140, `--atmos`): the glitch frame (rows shifted, colour split) with the crawl at OPEN;
  `can_close2.png`, `ramen_close2.png` (frame 40), `board_close.png` (frame 140, the wink),
  `banner_close.png`, `dancer_f10.png` / `dancer_f20.png` (two poses), `opposite.png`
  (reverse view of the far wall, frame 30), `roof_f1.png` and `roof_all.png` (roof view),
  `hero_all.png`, `hero_all2.png`, `hero_neon9_big.png` (hero with the siblings' modules
  and `--atmos`), `street_all.png` (HEIWA-SO 3 mirrored in a puddle).
- Seam (signs alone): frame 289 equals frame 1 (mean difference 0.000000).

## 7. Idempotence and recovery

`build(ctx)` builds from nothing; scratch in `.tmp/T05/`.

## 8. Progress

- [x] 2026-12-13 15:45 started (executor T05, wave 1). Read the brief, AGENTS.md,
  architecture.md, this plan and the kit.
- [x] 2026-12-13 M1: vertical banner (glyph strokes from `core.font` bent into 6-sided
  tubes, backing box, caps, mast and arms, cyan frame tube) and the koi hologram (72 x 56
  sprite frames, 24 swim frames + 2 glitch frames, projector on an arm, light cone). Seen
  at frames 1, 60 and 140 (the glitch) in close harness renders.
- [x] 2026-12-13 M2: every one of the nine slots filled. Holograms (6): koi + ticker crawl
  (facade_holo), rotating drink can on a pole (street_holo), smiling and winking face
  (roof_billboard), dancing figure (neighbour_left), ramen bowl with rising steam
  (neighbour_right). Neon in 7 slots (+ a ring on the street pole): banner, billboard
  lettering and frame, residents' sign, club, ramen shop, karaoke, hotel; 12 flickering
  tubes with different seeded patterns (dead, stutter, buzz, surge, blink). Hardware:
  standoff clips, transformers with conduits, billboard legs, struts, braces, catwalk,
  ladder, lamps with spot lights, red blinking beacons, pole poster.
- [x] 2026-12-13 tests: 8 in `tests/signs/test_signs.py`, all pass (5.4 s). Each shown
  failing on a planted fault in a scratch copy (`.tmp/T05/faults.py`, see the table below).
- [x] 2026-12-13 `node scripts/check-task.mjs T05` PASS (first run 19.5 s: 6 scene cases
  pass, `neon-present` 63 neon objects in 7 slots, 12 flickering; `holo-animated` 6).
- [x] 2026-12-13 polish: sprite fills composited with straight alpha (translucent fills
  had been darkened toward black twice); power cables from the transformers; a spot light
  along each projector beam (`beam_light`, lights rain and fog in the beam).
- [x] 2026-12-13 M3, darkness: hero view at 480 x 270, 16 samples, with `--atmos` and the
  siblings' modules as they stood at 16:0x (building, cafe, stairway, street, figures;
  work in progress, so the numbers move with them). `.tmp/T05/lum.py` on the PNGs:

  | Build | median luminance | bright saturated share | clipped |
  |---|---|---|---|
  | without signs (two runs) | 0.0775, 0.0772 | 1.88%, 1.87% | 0.10% |
  | signs, tubes 14 / outlines 9, beam spots 100 W, lamps on | 0.1081 | 2.42% | 0.15% |
  | same, beam spots off | 0.1056 | 2.42% | 0.14% |
  | same, beam spots and lamps off (two runs) | 0.1067, 0.1065 | 2.41%, 2.40% | 0.15% |
  | same, also holograms at 0 | 0.1031 | 2.04% | 0.14% |
  | same, but neon at 0 (holograms on) | 0.0815 | 2.03% | 0.10% |
  | signs, tubes 9 / outlines 6, beam spots 60 W, lamps on (kept) | 0.0994 | 2.65% | 0.11% |

  "clipped": share of pixels with a channel at 0.98 or more.

  The neon's light scattered by the fog is most of what the signs add to the median;
  strength 9 lowers the median and raises the saturated share (less clipped to white).
- [x] 2026-12-13 seam, signs alone (signs view, 480 x 270, 16 samples): |frame 1 - frame
  289| mean 0.000000, |frame 1 - frame 145| mean 0.003253 (`.tmp/T05/diff.py`).
- [x] 2026-12-13 final `node scripts/check-task.mjs T05` PASS in 23.2 s (below, Validation).
- Failed repairs to any behaviour: 0.

Planted faults (scratch copies under `.tmp/T05/fault/`, removed after; each run failed
exactly the one test named; run again on the final code with the same result):

| Test | Fault planted | Result |
|---|---|---|
| every_slot_filled_in_front_of_its_wall | `build` skips opposite_wall_2 | caught: slot opposite_wall_2 is empty |
| neon_in_slots_and_flicker_periodic | the dead banner glyph made "buzz" | caught: no dead glyph |
| holograms_animated_periodic_and_distinct | the shimmer keys not written | caught: holo_koi shimmer not periodic |
| images_closest_and_within_size | the cone's image node set Linear | caught: cone_5ff8ff cpb_tex |
| face_budgets_and_flat | glyph tubes marked smooth | caught: neon_banner_00 smooth |
| names_prefixed_and_in_collection | billboard image named `board_tex` | caught: board_tex |
| no_real_brand_names | the drink named PEPSI | caught: 'PEPSI' shows PEPSI |
| sheets_fit_the_loop | dancer frames drawn in pairs | caught: dancer: two frames alike |
- [x] 2026-12-13 review round 1 (repair executor), item 6: `parts.cone_material` is made
  once per colour, strength and opacity (all three in its name). Built file: five cones, four
  materials; the can and ramen cones now strength 1.2 (they had the koi's 1.4), the dancer's
  opacity 0.10 (it had the face's 0.08).

## 9. Surprises and discoveries

- `core.materials.is_emissive` reads a socket's current `default_value`, not its
  animation: a neon glyph whose flicker pattern is off at frame 1 (the "dead" glyph,
  strength 0.42) is not counted as emissive by `neon-present`. Harmless here (every slot
  has other lit tubes), but a slot whose only neon starts a loop dark would not count. The
  unit test counts tagged tubes for flicker instead.
- The light cone as a uniform faint sheet read as a solid teal glass box in front of the
  hologram; a ray texture (16 x 16, columns of different strength, fading to nothing at
  the image) reads as beams.
- Hologram emission at strength 3 went pastel under AgX (orange koi read salmon); 1.8 keeps
  the colours.

## 10. Decision log

- D1 (2026-12-13) Glyph strokes: horizontal and vertical runs of on-cells, diagonal links
  only where two cells touch at a corner alone, a short dot for a lone cell; one mesh
  object per glyph (so each glyph can flicker on its own), 8 faces a stroke.
- D2 Holograms are flat panels from `core.materials.hologram` (one material each); their
  Emission strength is also keyed (`anim.write_pattern`): a small shimmer every 6 frames
  and a surge/dip stutter while a glitch frame shows. Glitch frames are drawn into the
  sheets (rows shifted, red and blue pulled apart, noise rows), one glitch per loop.
- D3 Strengths: glyph tubes 9 (was 14), outline tubes 6 (was 9), holograms 1.8 (face
  2.3), light cones 1.2 to 1.4 at opacity 0.08 to 0.10, beam spots 60 W (koi 120 W,
  dancer and ramen 30 W). Chosen by eye in harness renders with and without `--atmos`,
  then lowered for the darkness measurements in Progress; the hero darkness check itself
  is the gate's on the whole scene.
- D4 Billboard lamps are four spot lights (220 W, warm) and each projector has a spot
  along its beam, all tagged `cpb_module_light = sign_spill`; no other spill light: tube
  emission lights the walls in Cycles. Measured: these lights move the hero median by
  about 0.002 (0.1081 with beams at 100 W and lamps, 0.1056 to 0.1067 without), against
  0.025 for the neon.
- D5 Names: KOIKOI LOUNGE, QUAZZ (drink), HOSHIKO LINK, ZUZU (ramen), ODORU (club),
  HEIWA-SO 3 (residents), KARAOKE 24H, HOTEL, plus invented glyphs; all in `names.py`.

## 11. Contract change requests

None.

## 12. Outcomes and retrospective

Done. `cpb.signs` fills all nine of its slots: 64 neon tube objects in 8 slots (12 of them
flicker, each with its own pattern: one glyph dead, two stuttering, buzz, surge, a blinking
arrow), 6 animated holograms (koi pond, ticker crawl, rotating drink can, smiling and
winking face, dancing figure, ramen bowl with steam), each with a glitch once a loop, a
projector and a ray-textured light cone with a spot along the beam; billboard on legs with
catwalk lamps, ladder and red beacons; standoffs, transformers, conduits and cables on the
wall signs. 5,070 faces, 193 objects, 12 packed images (6 sprite sheets up to 1920 x 56).

Seen with the siblings' modules and `--atmos` (their code as it stood mid-wave): the neon
reads as signs and glows in the fog; the holograms read as light, with rain in front.

Not verified: the whole-scene `dark-with-accents` and `loop-seam` gate cases (they need
the final scene; my own measurements are in Progress, on siblings' work in progress);
how the holograms look from the shots' final cameras (T08); EEVEE (not promised).

Weak or unfinished, for the polish list:

- The holograms are flat panels: from a grazing angle they thin to a line and their back
  shows the picture mirrored.
- The ticker crawl steps 4 texels a frame at 4 steps a second, so letters are cut
  mid-glyph between steps; it reads as an LED ticker, not a smooth scroll.
- The residents' sign (stair_side) is mostly hidden behind the stair from the hero view,
  as the layout places it; it shows from the street view.
- The hero view (the layout's) cuts the top of the vertical banner and leaves the
  billboard out; the roof view shows the billboard.
- The neon's light in the fog is most of what the signs add to the hero median (0.077 to
  0.099 at the kept strengths); if the final scene runs over 0.12, `NEON_STRENGTH` in
  `src/cpb/signs/__init__.py` is the lever.
