# Planted faults on the output paths

One fault for each output path of `architecture.md` §6, planted on 2026-12-13 between 17:40
and 18:03 by an agent that wrote none of the checks, in copies of commit 6d96d05's source
outside the build folder (one copy and one full gate run a fault) and in copies of a scratch
release. Each fault was chosen to leave the state looking right and the result wrong. The
unchanged copies passed first: the gate in 112.0 s (three runs at a time on one GPU, so
slower than the 64 s of a lone run), `release-check` 4 of 4.

| Path | Fault planted | Cases that failed (first run) | First run | After the gaps were closed |
|---|---|---|---|---|
| File as opened (R1) | `shots`: `resolution_percentage = 50`, so the hero renders 1920x1080 from a 3840x2160 file | none | gap | caught: `release-file` "renders 3840x2160 at 50%, 256 samples, not 3840x2160 at 100%"; unit test `shots.test_render_settings_present` |
| Café as seen (R2) | `cafe/lights.py`: the warm lights kept, warm and above 0 W, but `visible_diffuse` and `visible_glossy` off: the interior goes dark and the sidewalk spill goes | none (`cafe-window-warm` rose to 1.39: the window region is lit by its own dressing) | gap | caught: `cafe-structure` "0 warm lights inside that light surfaces < 2 (13 warm, 13 of them hidden from render or from diffuse/glossy rays)" |
| Stair and doors (R2) | `stairway/gallery.py`: gallery 1's walkway built 0.6 m below its level | unit test `stairway.test_doors_on_every_gallery`; `stair-reaches-galleries` passed | caught (unit test only) | |
| Neon (R3) | `core/materials.py` `neon()`: the emission colour link removed, every tube renders white | none (`dark-with-accents` 2.0 %, the holograms and windows give the colour) | gap | caught: `neon-present` "coloured neon (saturation >= 0.6) in 0 slots < 5" (product: 63 of 76 tubes coloured, 9 slots) |
| Holograms (R3) | `core/materials.py` `hologram()`: the keyed frame index linked to the Floor node's unused input, so every panel is frozen on sprite frame 0 | none | gap | caught: `holo-animated` "frame index does not reach the sprite sheet's Vector" (a state check that follows the links the nodes really read) |
| Fog and rain (R3) | `atmos/params.py`: haze and ground-fog densities times 1e-3 (a units slip) | none | gap | caught: `atmosphere-present` "density 0.00007 < 0.005" (product: haze 0.018, ground fog 0.065) |
| Pixel sampling (R4) | `building/mats.py`: every canvas box-blurred before packing (27 images; still Closest, still within size) | none | gap | named in §6 as resting on inspection: the effect is subtle at night, and only a comparison of each packed image with its drawn canvas would catch it |
| Geometry (R4) | `street`: a Geometry Nodes Subdivision Surface (level 2) on every street prop | `low-poly` (bicycle 4,640 faces > 3,000, and 5 more); unit test `street.test_flat_and_within_face_budgets` | caught | |
| Figures (R5) | `figures/kit.py`: every part `hide_render`, the roots still at their anchors | none | gap | caught: `figures-placed` "barista: 26 of 26 meshes hidden from render or camera" (rerun by the orchestrator at 18:15 on its own copy: same) |
| Stills (R6) | `stills/cafe.jpg` darkened to a tenth (mean luma 0.016, p99 0.082) | none (the not-black floor is mean 0.004, p99 0.05) | gap | caught: `release-stills` "cafe.jpg is too dark (luma mean 0.0164, p99 0.082; at least 0.04 and 0.3)" (darkest real still: roof, 0.077 and 0.620) |
| Loop seam (R7) | `shots`: a push-in keyed on the camera's lens at frames 1 and 288, no closing key | `loop-seam`: frame 289 differs from frame 1 by 0.08111 > 0.002 | caught | |
| Video file (R7) | re-encoded with 289 frames a loop (an off-by-one: frame 1 shown twice at every seam; phone copy 1,445 frames) | none (`release-loop` and `release-phone` read the duration with a 1 s tolerance) | gap | caught: `release-loop` "289 decoded frames, not 288"; `release-phone` "1445 decoded frames, not 1440" (rerun by the orchestrator: same) |

The eight gaps were closed between 18:04 and 18:13 by tightening existing cases (no new case
id), in T00's `tests/checks/` and T08's `tools/` and `tests/shots/`; the plans' Progress says
what changed. Each re-planted fault fails its case, and the unchanged tree's gate passes
(66.1 s, receipt 20261214T021402086Z-gate-f5b0f5).

What the run also showed about the checks (limits, unless closed above):

- `release-loop` measures the seam on the kept PNG frames, never on the MP4 itself (the
  exact frame counts now catch a repeated frame; a re-ordered one would still pass).
- `cafe-window-warm` measures mostly the storefront's own glowing dressing (bulbs, signs),
  not the interior's light: the interior is held by `cafe-structure`'s light count.
- `neon-present` counts a tube's emission colour only when it is a plain value, not a texture
  (the product has none from a texture).
- `stair-reaches-galleries` pools the heights of all treads and landings regardless of
  where they stand, so a flight moved sideways would pass (read from the code, not planted).
- `low-poly` catches a subdivision only by modifier type or name, or when it crosses the
  face budget; a level-1 subdivision on a small object would pass it (inferred).
- The shots unit tests read the loop camera object's animation only, not the camera data's.
- The built file carries 9 images with no users (505 packed, 496 after a resave): harmless.
