# Cyberpunk Building

**Open [`docs/release/cyberpunk_building.blend`](docs/release/cyberpunk_building.blend) in
Blender 5.2, pick a camera, render.** The seven stills, the loop video and its phone copy are
beside it in [`docs/release/`](docs/release/).

A rain-soaked night street in a cyberpunk city: one six-storey apartment building, a cozy
coffee shop glowing behind large pane windows on the left of its ground floor, a metal
stairway on the right climbing to galleries of closed apartment doors, neon signs that
flicker, hologram advertisements that move, fog, steam and a wet road that mirrors it all.
Every surface wears a small pixel texture on a faceted, low-poly form, so up close it reads
like pixel art built in three dimensions. The whole scene, down to each texture, is made by
the Python scripts in this repository.

![The whole building across the wet street at night: the coffee shop's warm window on the left, the stair and its galleries on the right, neon and a koi hologram on the facade](docs/screenshots/hero.jpg)

| | |
|---|---|
| ![The coffee shop's window under the NEKO NOIR sign: the barista at the espresso machine, customers inside, an umbrella walker on the sidewalk and a cat by the door](docs/screenshots/cafe.jpg)<br>**Café.** NEKO NOIR's window from the road's edge: the barista and customers inside, the passer-by with an umbrella and the cat outside. | ![The exterior stair from its foot, climbing to two galleries of lit apartment doors under the HEIWA-SO sign](docs/screenshots/stairway.jpg)<br>**Stairway.** From its foot on the sidewalk to both galleries and their closed doors. |
| ![A long lens through the rain onto the drink-can hologram, the koi over the facade and the dancer on the neighbouring wall](docs/screenshots/holograms.jpg)<br>**Holograms.** A long lens through the rain: the drink can, the koi and the dancer stacked. | ![Low across the wet road, the café and the stair receding toward a street lamp in the fog](docs/screenshots/street.jpg)<br>**Street.** Low over the wet road, the café and the stair receding to the lamp. |
| ![The roof from a high window across the street: the HOSHIKO billboard, water tank, antenna and string lights against the night sky](docs/screenshots/roof.jpg)<br>**Roof.** The billboard, water tank and antenna from a high window across the street. | ![A side view of the sidewalk: vending machines, a scooter, a hydrant, a news box and steam rising from a road vent](docs/screenshots/alley.jpg)<br>**Alley.** Vending machines, a scooter, a hydrant and steam from a vent. |

## What it is

- **The building:** six storeys of apartments with lit windows that show rooms, balconies,
  air-conditioners and pipes, and a cluttered roof with water tanks, an antenna mast and a
  billboard.
- **The coffee shop:** NEKO NOIR, behind large panes on the left of the ground floor, warm
  inside: a counter, an espresso machine, a menu board, pendant and string lights, stools,
  tables, shelves and plants, with a barista and three customers.
- **The stairway:** on the right, an exterior metal stair from the sidewalk to two galleries
  of closed apartment doors, under the residents' HEIWA-SO sign.
- **Neon and holograms:** neon signs on the building and the street, some flickering or
  stuttering, and six animated hologram advertisements, among them a koi pond, a turning
  drink can, a dancer, a ramen bowl and a face on the roof billboard that smiles and winks.
  Every name and advertisement is invented.
- **The street and its people:** sidewalk, a wet road with puddles, the neighbouring walls,
  overhead cables, street lamps, and props: vending machines, bicycles, a scooter, bins and
  bags, steam vents, a hydrant, a news box and more. A passer-by with an umbrella, someone
  climbing the stair, and a cat. Rain, fog, steam and dripping awnings over all of it.
- **The pixel look:** each surface's texture is a small image (at most 256 pixels a side)
  drawn pixel by pixel and shown without smoothing, on flat-shaded low-poly geometry.
- **Seven 4K stills:** hero, café, stairway, holograms, street, roof and alley, each 3840x2160.
- **A 12-second seamless loop and a phone copy:** 1920x1080 at 24 fps, with flickering neon,
  moving holograms, rain and a slow camera drift, made to play on repeat with no jump; the
  phone copy is the loop five times in a row.
- **Made again from scripts:** the scripts in `src/` build the whole file from an empty scene
  in a few seconds, with Blender and ffmpeg alone; nothing downloaded, no image files.

## How to use it

![The loop: rain falling across the street at night, neon flickering, the holograms moving and the camera drifting slowly](docs/screenshots/loop.webp)

*The whole 12-second loop, at half its frame rate and 960 pixels wide (an animated WebP of
4.4 MB); like the video, it repeats without a jump.*

**Open and render.** Open `docs/release/cyberpunk_building.blend` in Blender 5.2. Nothing needs
to be allowed: the file runs no Python, and every texture is packed inside it. It opens on
the hero camera. To render another shot, select its camera (they are in the `CPB_shots`
collection), choose **View > Cameras > Set Active Object as Camera**, then **Render > Render
Image**.

| Camera | What it shows |
|---|---|
| `shots.hero` | The whole building and its street from across the road, low, with the verticals kept straight |
| `shots.cafe` | The coffee shop's window and its people, from the road's edge |
| `shots.stairway` | The stair climbing to both galleries and their doors, from its foot |
| `shots.holograms` | A long lens through the rain: the drink can, the koi and the dancer |
| `shots.street` | Low over the wet road, along the street to the lamp |
| `shots.roof` | The billboard, water tank and antenna, from a high window across the street |
| `shots.alley` | A side detail: vending machines, scooter, hydrant, steam from a vent |
| `shots.loop` | The loop's camera, drifting slowly on a small closed path over frames 1 to 288 |

**Render settings in the file:** Cycles, 3840x2160 at 100%, 256 samples, denoised, with the
night's grade, bloom and vignette in the compositor. The file asks for GPU Compute; Blender
uses the GPU only when one is turned on in **Edit > Preferences > System > Cycles Render
Devices**, and otherwise renders on the CPU, with no message. On the one machine it was made
on (an RTX 4070 SUPER through CUDA) each still took 111 to 263 seconds at these settings, the
hero 167. The loop camera is meant for 1920x1080 at 64 samples, about 17 seconds a frame
there; the scripts render it that way (see [docs/BUILD.md](docs/BUILD.md)).

**The released files**, in `docs/release/`:

| File | What it is |
|---|---|
| `cyberpunk_building.blend` | The scene, 32.6 MB with every texture packed |
| `stills/<camera>.jpg` | The seven stills, 3840x2160 JPEG, 1.0 to 1.6 MB each |
| `cyberpunk_building_loop.mp4` | The loop: 12 seconds, 1920x1080, 24 fps, H.264, no sound, 27.9 MB |
| `cyberpunk_building_loop_phone.mp4` | The phone copy: the same loop five times in a row (60 seconds), H.264 Main, made to start quickly, 45.4 MB |
| `frames/` | Loop frames 1, 145 and 289 as PNG, which the release check measures the seam on |

**On a phone:** open `cyberpunk_building_loop_phone.mp4` in the phone's video player. The file
holds five passes of the loop, so the seam goes by four times in one play with no loop
setting needed.

## Good to know

- It is made for Cycles. How it looks in EEVEE or Workbench is not promised.
- A render uses the GPU only when Blender's preferences have one turned on (above).
  Without one it renders on the CPU; how long that takes was not measured.
- It was built and rendered only with Blender 5.2.2 LTS, on one Windows machine with one RTX
  4070 SUPER. The phone copy was played on one Android phone, where it played well (the
  operator's report); no other phone was tried.
- The hero, holograms and loop cameras stand behind the far side of the street and look
  through its wall (the street is too narrow to frame the building from inside it). Move one
  of them and the wall can come into view.
- Every known limit is listed in [docs/BUILD.md](docs/BUILD.md#known-limits).

## Under the hood

Python run inside Blender 5.2 builds the scene from an empty file: one module for each part
(the building, the café, the stairway, the street, the signs, the people, the weather and the
cameras), all placed from one shared layout, each drawing its own pixel textures with numpy
and packing them into the file. Every animation is a set of keyframes that repeats every 288
frames, so frame 289 renders as frame 1 and the loop closes without any script. The
stack, the build commands, how to make it all again without Node, what was checked and by
whom, and the design are in [docs/BUILD.md](docs/BUILD.md), [architecture.md](architecture.md)
and the [run log](docs/RUN_LOG.md).

## Build cost

Built on 2026-12-13 by an autonomous run of the go-claude-go skill in Claude Code.

| | |
|---|---|
| Time | 8 h 36 min from the brief to these figures (22:35), 7 h 8 min of it active; the closeout's checks, the tag and the push came after |
| The operator's part | 4 questions answered and the design approved with one rider (a phone copy of the loop); after that, one report on the phone copy from their Android phone |
| Agents | Claude Opus 5.5 orchestrating, with 15 subagents (13 on Opus 5.5, 1 on Sonnet 5.5, 1 on Haiku 5.5); reviewed by Codex (`gpt-6.2-astra`) in 2 rounds |
| Output | 2.38 million output tokens over 1,893 API responses |
| Metered cost | $175 at API prices as Claude Code metered it: an estimate on a subscription, not a bill |

The breakdown by agent and by stage, and how to read these figures, is in
[docs/BUILD.md](docs/BUILD.md#build-cost).

## License

No licence has been chosen for this repository yet.
