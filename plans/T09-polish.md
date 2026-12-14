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

## 9. Surprises and discoveries

## 10. Decision log

## 11. Contract change requests

## 12. Outcomes and retrospective
