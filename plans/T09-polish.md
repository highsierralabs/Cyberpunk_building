---
id: T09-polish
title: Polish
status: done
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

Kept from the first picture onward by the orchestrator (source: the executor's report or
the still named).

- P-01 (T05 report) Holograms are flat panels: at a grazing angle they thin to a line, and
  seen from behind the picture is mirrored. Check from every still's camera.
- P-02 (T05 report) The ticker crawl jumps 4 texels a step, cutting letters mid-glyph; an
  LED-ticker read. Decide whether a 1-texel step reads better.
- P-03 (T05 report) The `stair_side` sign is mostly hidden behind the stair from the hero
  view (where the layout puts it).
- P-04 (T05 report) The layout's `hero` view cuts off the top of the vertical banner and
  leaves out the roof billboard (`.tmp/T05/hero_neon9_big.png`). For T08's hero framing.
- P-05 (T06 report) In the `cafe` view the umbrella walker (anchor x -5.5) stands in front
  of customer_window_1 (x -6.0) and hides them (`.tmp/T06/j5_cafe.png`). Camera or anchor.
- P-06 (T06 report) The barista is hidden below the neck by the espresso machine from the
  street; only her head shows.
- P-07 (T06 report) Limbs are plain tapered shapes, hands mittens; plain in close-ups. The
  clear umbrella reads dark against the night sky. At hero distance people read only by
  their glowing accents.
- P-08 (T03 report) From street height the treads and yellow nosings are hidden behind the
  stringers; the lamp poles look spindly; the mesh infill may shimmer at 1080p; gallery
  undersides plain; laundry flat panels; mailbox labels squiggles.
- P-09 (T07 report) The roof plume is faint from the street and mostly hidden behind T01's
  stair hut in the roof view. Rain is grey-white, picking up neon colour only near a sign.
  The stair bay stays a little hazy.
- P-10 (T02 report) From street level the awning reads as a dark band (stripes only from
  above); anything on its front edge above z 3.13 hides the sign's lower half from the
  cafe view. The R of the sign stutters only once a loop. White paint specks on the brick
  up close. Upper back wall and ceiling very dark. Espresso steam faint.
- P-12 (T01 report) At night the facade's forms (balconies, AC units, cornice) read only near
  lit windows; they need fill from atmos or spill from signs and the street lamp. Most roof
  clutter is hidden by the cornice line from the street. Dishes read as plain discs. The
  faint "HOTEL" ghost mural behind the koi hologram may compete with it
  (`building.mural_0`). The 8 m facade textures repeat on a wide still.
- P-13 (T04 report) Street-level props read very dark in the hero; lamp and vending light
  may need raising. Puddle edges are 10 cm pixels, chunky in the street view. Road texture
  repeats every 8 m; centre dashes jagged at the street view's feet. Neighbour windows all
  one size (a regular grid). The right neighbour's side face above the eaves (x 8, z 20.1
  to 22.5) is a big flat dark plane.
- P-14 (orchestrator, live Blender look of the full scene at 16:32, kept outside the build
  as `r9/2026-12-13_1632_wave1_hero_live.png`) The building's facade between windows is
  black, so the building as a form barely reads behind its signs; the café's warm interior
  and the stair are dim at hero distance; the bottom 15% of the frame (wet street) is near
  black. Signs and holograms dominate.
- P-15 (orchestrator, T08 stills `cafe` and `holograms`) Confirms P-10: the NEKO NOIR sign's
  bottom row is hidden by the awning's front lip from below; it reads "NFKO NOTR". Raise the
  sign or lower the lip, and look from the cafe, holograms and hero cameras.
- P-16 (T08 report) The billboard (z 21 to 24.2) is behind the parapet (z 20.1): the hero
  shows only its upper half. Raising it about 1 m would show it whole.
- P-17 (T08 report, `street` still) Rain splash sprites read as "V" marks; an orange smear
  of café light on the near road; puddle reflections faint.
- P-18 (T08 report, `roof` still) The roof deck is black; the plume faint (with P-09).
- P-19 (orchestrator, `hero` and `alley` stills) The red octagonal sign at the left kerb is
  an empty ring with no face; the alley's steam at left is a large hard-edged dithered sheet.
- P-20 (T08 report) In the `stairway` still the stair person covers the end of HEIWA-SO; in
  the `cafe` still customer 1 is only a dark shape beside a lit laptop.
- P-21 (T08 report) The saved file renders on the CPU (no device set). Decide whether the
  build sets `scene.cycles.device = 'GPU'` and what Blender does with it when no GPU is set up
  in preferences; say it in docs/BUILD.md either way.
- P-22 (stranger's pass, 18:06 to 18:16, on a candidate from 6d96d05; its words are condensed
  here) **Weakest still: `roof`.** The roof clutter (tank, antennas, dishes, string lights) is
  almost black; only the billboard reads; after a gamma lift the content is there, so the
  light and grade hide it.
- P-23 (stranger) **Weakest part: the café's interior and customers.** In the `cafe` still
  and a straight-on render only the barista could be identified; no customer was found; the
  counter and espresso machine are dim shapes (the machine not found at all). Glass
  reflections, rain and the lamp post in front obscure the rest. At hero scale the café
  interior is a dark rectangle behind rain.
- P-24 (stranger) The NEKO NOIR "N" is struck through: the sign post's cyan cap crosses it in
  `cafe`, and the purple can hologram's base and bracket sit on it in `hero` and the loop.
- P-25 (stranger) HEIWA-SO is never legible as a word: "HEIWA-SC" (stairway), "HEIWA-S1 3"
  (street), "HEIWA- 17 3" / "HETWA-" in the loop; the S dark in every sampled loop frame,
  the right end hidden by a stair post and a red "3".
- P-26 (stranger) The red OPEN neon in the window covers the menu board ("LATTE ... NEKO
  MOCHA") in `cafe` and straight on.
- P-27 (stranger, with P-19) The alley steam is a dithered mosaic blob with a hard
  diamond-pattern edge (`alley`, left): reads as pixel noise, not steam.
- P-28 (stranger) The loop camera frames the building from the ground floor to about the
  fourth row: the roof, HOSHIKO and the top of the vertical neon are cropped, so the loop
  never shows the roof. Decide whether a wider loop frame keeps the street's life readable.
- P-29 (stranger) The stair person is a dark silhouette found only after a brightness lift;
  the umbrella walker's canopy is almost invisible (a coat with a neon pole); in the hero the
  left and right neighbouring walls drop into black.
- P-30 (stranger) Flicker is subtle: lit-pixel counts in sign regions vary only 6 to 8 %;
  only HEIWA's letters drop out. Consider one or two signs with a clearer flicker.
- Note for every change: `cafe-window-warm` passes with a thin margin (1.37 against 1.30).
- P-11 (orchestrator, `.tmp/T07/z_hero_f145.png`) The lower third of the hero (street level:
  café, entrance, props) is dark and small compared with the signs above; the café's warm
  interior barely reads at hero distance. The hero's composition is T08's first job.

## 6. Validation and acceptance

- `node scripts/gate.mjs` passes after the pass.
- Before and after stills of every shot, looked at.

## 7. Idempotence and recovery

Each change is in the scripts; a rebuild reproduces it.

## 8. Progress

- [x] 2026-12-13 18:19 start (clock read at start). Before stills in `.tmp/T09/before`
  (1920x1080, 32 samples, every shot), looked at full frame.
- [x] P-22, P-18, P-09 (roof). `src/cpb/building/roof.py`: new `lights(ctx)`, eight lamps
  tagged `cpb_module_light=lamp`: the hut's bulkhead lamp and two warm fills along the string
  lights, a bulb by the pigeon coop, a red point light on the mast that blinks with the
  warning lamp (same `core.anim.flicker` seed 7), a cold security flood on the front parapet
  aimed at the deck and hut, a warm flood under the tank, and a cold area back light behind
  the roof with `visible_volume_scatter = False` (in the fog it drew a blue pillar). The
  `roof` shot (`src/cpb/shots/__init__.py`) moved up and in, (7.5, -12, 26) lens 22 to
  (8, -11.5, 29) lens 25, aimed (0.3, 5, 21): from z 26 the parapet hid the whole deck.
  Still `roof`: before, tank, dishes and antennas near black, only the billboard read; after,
  the wet deck, tank and ladder, hut, chairs, planters, dishes, string lights and the lit
  plume read.
- [x] P-23, P-06, P-26, P-15 (café). `src/cpb/cafe/lights.py`: five lamps just inside the
  glass and over the counter (`face_0`, `face_1` on the window-bar customers, `face_table`,
  `face_barista`, a `machine_spot` on the espresso machine), pointing into the room, not at
  the wall. `src/cpb/cafe/furniture.py`: the espresso machine moved from x -4.5 (straight in
  front of the barista) to `MACHINE_X = -5.0`, at her right hand; the syrups to x -3.7..-3.97
  and the steel box to x -4.3 to make room; `dressing.py`'s steam rises from `MACHINE_X`.
  `src/cpb/cafe/sign.py`: the OPEN neon moved to the left end of the left pane (it covered
  the menu board from the street) and the cup neon to the middle pane. The `cafe` shot moved
  from (-2, -7.6, 1.35) lens 23 to (-2.5, -7.0, 2.65) lens 24 aimed (-3.9, 1.5, 1.7): from
  1.35 m the awning's lip hid NEKO NOIR's bottom row ("NFKO NOTR") and the barista stood
  exactly behind the second window customer; from 2.65 m the lip clears the letters and
  the hologram pole's head stays under them. Still `cafe`: barista, both window customers
  (laptop, cup), the espresso machine, OPEN, NEKO NOIR and the menu all read.
- [x] P-14, P-12, P-11 (hero, facade). `src/cpb/building/roof.py` `facade_fill`: a broad
  dim cold area light low across the road aimed up the facade, with Cycles light linking
  (`light_linking.receiver_collection = CPB_building`), so it lights only the building's
  own objects: the facade, balconies, AC units, belts and cornice read as a building; the
  rain (lit by an unlinked fill it became a blue curtain), fog, street and café keep their
  light. Still `hero`: the building's form now reads behind its signs.
- [x] P-24 (the can hologram on NEKO NOIR's "N"). `src/cpb/signs/__init__.py` `street_holo`:
  pole top 3.1 to 3.0, a smaller projector head (0.32 x 0.32 x 0.12), the can 2.4 to 2.2 m
  floating with its bottom at z 3.65 over its light cone, neon ring radius 0.34 to 0.24.
  From the hero, loop, holograms and café cameras the head projects under the letters and
  the can over them (computed, then seen in `hero`, `holograms`, `cafe`). A first try (a
  taller pole, 3.6) crossed the "E" from the holograms camera and was undone.
- [x] P-25 (HEIWA-SO). `src/cpb/signs/names.py` "HEIWA-SO 3" to "HEIWA-SO";
  `signs/__init__.py` `stair_side` letters 0.042 to 0.034 m a cell, set from the box's left
  end. Still `stairway`: "HEIWA-SO" whole (was "HEIWA-SC"). In `hero` the stair person still
  stands in front of "SO" (the figure anchor, frozen, projects onto the sign's middle).
- [x] P-29 (umbrella). `src/cpb/figures/people.py` `umbrella_walker`: a glowing rim (the
  shaft's neon material) round the clear canopy's edge. Stills `cafe`, `street`: the
  umbrella reads as an umbrella.
- [x] P-27, P-19 (alley). `src/cpb/atmos/steam.py`: puff drawings in 8 alpha steps
  (`ALPHA_STEPS`, was 4): the near puff is a soft pixel cloud, not a diamond-edged blob.
  `src/cpb/street/props.py` `traffic_mirror`: a faceted convex face (a fan to a centre
  0.1 m out) in place of the flat disc that mirrored the dark wall behind the camera.
- [x] P-13, P-29 (neighbours black in the hero). `src/cpb/street/walls.py` `neighbour_fill`
  (called last in `street.build`): the same kind of linked cold fill, receiver collection
  `CPB_street`, 700 W (1200 W tried live: the neighbours rivalled the building). Still
  `hero`: the neighbours' walls read faintly, the building stays the brightest form.
- [x] P-29 (stair person). `src/cpb/figures/people.py` `stair_person`: hoodie #16161c to
  mustard #9a7424; `src/cpb/stairway/stair.py` `lamps`: a warm point light
  `light_flight_spill` over the first flight. Live look through `shots.stairway` at 60 mm:
  a person in a hooded mustard top climbing; loop frames 1 and 145: a yellow figure on the
  stair at phone size.
- [x] P-17 (splashes as "V" marks). `src/cpb/atmos/rain.py` `_crowns`: 7 lower spikes
  (`CROWN_SPIKES`, was 4 tall ones). Still `street`: small crowns.
- [x] P-30 (flicker). `src/cpb/signs/__init__.py`: the vertical banner's glyphs 0 and 5
  stutter (seeds 13, 17) beside 1 (stutter), 3 (dead) and 4 (buzz); ZUZU's "U" (3) stutters
  (seed 63) beside its "U" (1). Not measured on rendered frames.
- [x] P-26 again. From the raised café camera the gold kana decal on the right transom
  light hung across the menu board. `src/cpb/cafe/storefront.py`: the two transom decals
  moved to the two left transom lights. Live look through `shots.cafe`: the menu board reads
  whole (NEKO NOIR, ESPRESSO, LATTE, NEKO MOCHA, YUZU TONIC, MATCHA and prices), crossed only
  by the festoon bulbs.
- [x] P-02 (ticker). `src/cpb/signs/sprites.py` `crawl_sheet`: one sheet frame per glyph
  (32 frames, each held 9 loop frames) in place of 48 frames of 4 texels, so the crawl
  steps a whole glyph at a time at the same speed (32 glyphs a loop); a 1- or 2-texel step
  needs a sheet of 7680 or 3840 texels, over `pixel.SHEET_MAX`. Loop frames 73 and 217:
  "OUNGE", "ATE 2F", no letter cut.
- [x] P-19 (traffic mirror), second attempt: mirror roughness 0.04 to 0.2
  (`src/cpb/street/props.py`, the `mirror` material, used only by the traffic mirror).
  Still `alley`: one facet shows a soft blue-grey reflection, the rest stays dark. Two
  attempts; left there (it reads as a mirror with a reflection, not as an empty ring, but
  not much more).
- [x] P-28 (loop framing): decided to keep the street-level frame; see the Decision log.
  Loop frames 1, 73, 145, 217 rendered at 16 samples (`.tmp/T09/loop`) and looked at,
  1 and 145 also at 960x540.
- [x] P-13 (the right neighbour's lit windows in a regular grid). `src/cpb/street/walls.py`:
  the right neighbour's bay deck weights dark 8, warm 3, tv 1, blinds 2, mixed 1,
  boarded 1 (the default was dark 5, warm 3, the rest 1). Still `hero`: scattered lit
  windows, no grid.
- [x] 19:05 acceptance, on the final source. `node scripts/gate.mjs`: GATE PASS in 64.5 s;
  plans-check PASS; unit tests 114 passed, 0 failed; `file-reopens` 505 images packed, no
  external path; `rebuild-from-source` 901 objects in their modules' collections;
  `low-poly` 40,308 faces; `pixel-textures` 523 image nodes Closest; `neon-present` 75
  neon objects in 8 slots, 16 flickering (13 before); `holo-animated` 6 holograms;
  `cafe-window-warm` window 0.254 vs wall 0.159 (ratio 1.60; 1.37 before, threshold 1.30);
  `dark-with-accents` median luminance 0.110 (0.084 at this pass's first gate; limit
  0.12), accents 2.5%; `loop-seam` 289 vs 1 0.00000, 145 vs 1 0.1020. After stills of all
  seven shots in `.tmp/T09/after` (1920x1080, 32 samples) from a build of that same
  source, each looked at (full frame, and as a contact sheet `.tmp/T09/after_sheet.png`);
  loop frames 1, 73, 145, 217 at 16 samples in `.tmp/T09/loop_after` (rendered before the
  last change, the right neighbour's window mix, which the loop camera barely sees), 73
  and 217 looked at at 960x540.
- Failed repairs: P-24 one (the taller pole, undone, then solved); P-19 two attempts, left.
- [x] 19:06 stop (clock read before the report): 47 minutes of work.

## 9. Surprises and discoveries

- A broad fill in front of the building lights the rain streaks far more than the walls:
  at 900 W the facade barely lifted while the rain became a blue curtain. Cycles light
  linking (`light_linking.receiver_collection`) keeps a fill off the rain; it works on
  CUDA in 5.2.2 and survives the save (the gate's fresh-process checks pass) `[O: T09]`.
- An area light that the fog sees draws its own beam as a lit box in the haze; set
  `visible_volume_scatter = False` on fills (as `atmos.moon` does) `[O: T09]`.
- `CollectionObject` (an item of `collection.collection_objects`) has no `.object`, and
  `collection_objects` takes no string key `[O: T09]`.
- On this machine a Bash heredoc that fed a Python edit script failed to match a line
  holding `*` and `+` that a plain Edit matched; the earlier heredoc edits matched. Use the
  Edit tool for source edits `[O: T09]`.
- The café still's people overlap along one line of sight: from x -1 to -2 on the road's
  edge the barista (-4.5, 6.8) stands exactly behind the cup customer (-3.2, 1.35); from
  x -3 the laptop customer is behind the hologram pole. x -2.5 separates all four, with
  the espresso machine moved off the barista (figure anchors are `core.layout`'s) `[O: T09]`.

## 10. Decision log

- 2026-12-13, P-28: the loop keeps its street-level frame (lens 19, ground floor to about
  the fifth row). To show the roof billboard whole from y -17 the frame would need about a
  15 mm lens with the street cut or the whole building shrunk to the hero's scale; at
  960x540 (the phone) that makes the café's people and the stair person a few pixels high.
  The hero still shows the whole building and its roof; the loop is the street's life
  (rain, holograms, flicker, the café, the stair). The facade fill now makes the building
  read as a form in the loop too.
- 2026-12-13, light linking for the fills: Cycles light linking (a light's
  `light_linking.receiver_collection` set to its own module's `CPB_<module>` collection)
  lights only that module's objects. Chosen over an exclusion collection holding the rain,
  because `rebuild-from-source` requires every object in exactly one `CPB_` collection, and
  over a brighter moon (0.16 to 0.4 W/m^2 tried live: no visible change on the facade).
- 2026-12-13, P-24: the street hologram's pole stands in front of NEKO NOIR's middle, so
  from any camera south of it the pole projects onto the sign. A pole whose top projects
  under the letters (3.0 m) and a can floating over them (bottom 3.65 m) clears the letters
  from the hero, loop, holograms and café cameras; the café camera had to rise to 2.65 m
  for the head to clear (computed: the head's top projects at 3.44 m on the sign plane,
  the letters start at 3.45 m). Moving the pole sideways was ruled out: it is the slot's
  centre (`core.layout.SIGN_SLOTS`), and no x keeps it in the word gap from the loop's
  whole drift.
- 2026-12-13, P-16 (billboard half hidden in the hero): not done. The billboard's height is
  the `roof_billboard` slot in `core.layout` (centre z 22.6, 3.2 m tall); raising it by a
  metre moves it out of its slot, a contract change. A higher hero camera barely helps
  (the parapet is 19 m away from it and 3 m in front of the billboard).

## 11. Contract change requests

None. Nothing in `src/cpb/core/**`, `scripts/**`, `tools/**` or `tests/**` was changed, and
no unit test's expected value was updated (no module test pinned a number this pass moved).
A contract change would be needed for P-16 (the `roof_billboard` slot's height in
`core.layout`); not requested, recorded in the Decision log.

## 12. Outcomes and retrospective

Done (each in Progress with its still): P-22, P-18, P-09 in part (roof lit, plume lit; the
rain's colour untouched); P-23, P-06, P-26, P-15, P-24, P-05, P-20 (café: every person, the
machine, OPEN, the menu, the whole sign); P-14, P-12 in part, P-11 in part (the facade's
form; the neighbours; the street level is lifted only by what the fills give it); P-25
(HEIWA-SO whole in `stairway`); P-29 (umbrella rim, stair person); P-27 and P-19 in part
(steam softer; the mirror only a little better); P-17 in part (splash crowns); P-30
(more stuttering glyphs, not measured); P-02 (glyph-step ticker); P-13 in part (window mix);
P-28 decided (kept).

Left, and why:
- P-16 (billboard half hidden in the hero): needs the `roof_billboard` slot moved, a
  contract change (Decision log).
- P-21 (the saved file renders on the CPU): a render-settings and `docs/BUILD.md` matter,
  not polish's (this task owns no doc and may change no device setting); for the
  orchestrator.
- P-19's traffic mirror: two attempts, reads as a mostly dark convex mirror; left.
- HEIWA-SO in `hero` and `holograms`: the stair person's anchor (frozen, `core.layout`)
  stands in front of the sign's right half from those cameras; the stairway still reads it.
- Not reached: P-01 (grazing-angle holograms), P-03, P-04 (T08's hero framing), P-07
  (limbs), P-08 (stair treads, lamp poles, laundry), P-10 (awning from street level, brick
  specks), P-12 (dishes as discs: they already have a feed arm; the "HOTEL" ghost, facade
  repeat), P-13 (puddle edges, road repeat, the right neighbour's side face), P-17 (the
  café's orange smear on the road, faint puddles), P-09 (rain colour).

What looks weakest now: the hero's top (the billboard's lower half behind the parapet,
P-16) and its far right and left edges, which are still mostly dark wall and rain; in the
`street` still the right half is an empty dark road; the `alley` traffic mirror; in the
`cafe` still the festoon bulbs cross the menu board's middle and the laptop customer is
partly behind the pole's poster.

Margins the next change must mind: `dark-with-accents` median 0.110 against 0.12 (it was
0.084): any further light on the hero, especially the fills, can fail it.
`cafe-window-warm` 1.60 against 1.30 (more room than before).

Not verified: the extra flicker's visibility in moving frames (only stills and single loop
frames were looked at); the loop's seam beyond the gate's measure; anything at 4K or 256
samples (all judging at 1920x1080, 32 samples, loop frames at 16).
