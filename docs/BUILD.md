# Cyberpunk Building: how it was built and checked

The [README](../README.md) shows what the scene is and how to use it. This page holds the
detail behind it: the stack and the commands, how to make everything again with Blender and
ffmpeg alone, what was checked and what was not, every known limit, and what the build cost.
The design is [architecture.md](../architecture.md); how to work on the code is
[AGENTS.md](../AGENTS.md); the work was split into the plans in [plans/](../plans/README.md);
the record of how the build was run, hour by hour, is [RUN_LOG.md](RUN_LOG.md).

## How it was built

**What ships** is a Blender file, JPEG stills and two MP4 videos. The file needs Blender 5.2
and its Cycles renderer, nothing else: it runs no Python when opened and carries every
texture packed inside it.

**What made it.** Of these, only Blender with Cycles is needed to use the release; the rest
are development tools that do not ship:

| Piece | Version (as each printed it here) | What it does |
|---|---|---|
| Blender | 5.2.2 LTS | Runs the scene scripts headless, renders, and opens the file for the checks |
| Cycles | Blender's own, on the GPU through CUDA | Every render. OptiX failed to compile on this machine's driver in a neighbouring build, so CUDA is used |
| Python and numpy | 3.13.13 and 2.3.4, bundled with Blender | The scene code in `src/` and the in-Blender tests; nothing is installed into Blender's Python |
| ffmpeg and ffprobe | 9.0.2 | Encode the loop and its phone copy; read the release files back for the checks |
| Node | v24.14.1 (`>=24.14.1 <25`, `stack.json`) | The gate, the per-task check, the plan check, the render and release tools; no npm package |
| git | 2.56.0 | Version control under the workspace's governance hooks |

Blender's path is read from `stack.json` (or the `BLENDER` environment variable); it need not
be on `PATH`. The commands, from the repository's root:

```
node scripts/build.mjs                        # the scene from an empty file -> build/cyberpunk_building.blend (about 6 s)
node scripts/test.mjs --module core           # one module's in-Blender unit tests (core: 54, under a second)
node scripts/gate.mjs                         # the gate below (about 70 s)
node tools/render-stills.mjs --shot cafe --res 1920x1080 --samples 64   # one still, smaller (about 18 s)
node tools/release-build.mjs docs/release     # the .blend, seven stills, 289 loop frames, both videos (about 1 h 45 min)
node tools/release-check.mjs docs/release     # the four release cases below (about 25 s)
```

`release-build` at the cameras' own settings renders the seven stills at 3840x2160 with 256
samples and the 289 loop frames at 1920x1080 with 64 samples, keeps the frames in
`renders/release_frames/` (not tracked) and frames 1, 145 and 289 in `docs/release/frames/`,
and encodes the two videos. The release took 6,266.7 s (1 h 44 min) on 2026-12-13, 19:40 to
21:24, on the GPU through CUDA: the build 6.3 s; the seven stills 1,429.6 s in all (roof
111.0 s, hero 167.0, holograms 197.4, street 224.6, stairway 227.7, alley 235.9, café 263.3);
the 289 loop frames 4,786.5 s, 16.56 s a frame; the loop encoded in 10.9 s and the phone copy
in 29.4 s. Its seam on the rendered frames: frame 289 against frame 1, 0.000025; frame 145
against frame 1, 0.1025 (at 1920x1080). The released files in `docs/release/` were made this
way by the orchestrating agent after the last product change and the gate that passed on it,
and are tracked in this private repository; nothing is published anywhere else.

### With Blender and ffmpeg alone

Everything above can be made without Node. These are the command lines the Node tools run
(read from `scripts/lib/blender.mjs`, `tools/release-build.mjs` and `tools/encode-loop.mjs`),
for a POSIX shell (they were run in Git Bash on Windows), from the repository's root.
`blender` stands for Blender 5.2's executable.

1. Build the file from an empty scene (about 6 s):

   ```
   blender -b --factory-startup --python-exit-code 1 -P src/build.py -- --out build/cyberpunk_building.blend
   ```

2. Render the seven stills, each at its camera's own settings (3840x2160, 256 samples,
   JPEG quality 95), as `renders/stills/<shot>.jpg`. `-Y` opens the file without allowing
   scripts, as a person opening it would; `--shots hero,cafe` renders only those, and
   `--res WxH` and `--samples N` override the cameras' settings:

   ```
   blender -b --factory-startup -Y build/cyberpunk_building.blend --python-exit-code 1 -P tools/render_shots.py -- --out renders/stills --format jpg
   ```

3. Render the loop frames 1 to 289 at the loop camera's settings (1920x1080, 64 samples) as
   `renders/loop/frame_0001.png` and on. Frame 289 is not part of the video: it is frame 1
   again, kept to measure the seam. Add `--skip-existing 1` to resume an interrupted render:

   ```
   blender -b --factory-startup -Y build/cyberpunk_building.blend --python-exit-code 1 -P tools/render_shots.py -- --loop --out renders/loop --frames 1-289
   ```

   Both render commands set Cycles to the GPU through CUDA for that run and print
   `[render] CPU fallback` with the reason when there is none.

4. Encode the loop (288 frames, 12 s; `-t 12` stops before frame 289):

   ```
   ffmpeg -y -v error -framerate 24 -t 12 -start_number 1 -i renders/loop/frame_%04d.png \
     -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv" \
     -frames:v 288 -an -c:v libx264 -pix_fmt yuv420p -r 24 -g 48 \
     -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
     -preset slow -crf 16 -maxrate 30M -bufsize 60M -movflags +faststart \
     renders/cyberpunk_building_loop.mp4
   ```

5. Encode the phone copy: the same frames given five times and joined by the concat filter
   (1440 frames, 60 s), H.264 Main at level 4.1. Five inputs, not `-stream_loop 4`: on an
   image sequence `-stream_loop` was seen to drop a frame at each repeat from the second on.

   ```
   ffmpeg -y -v error \
     -framerate 24 -t 12 -start_number 1 -i renders/loop/frame_%04d.png \
     -framerate 24 -t 12 -start_number 1 -i renders/loop/frame_%04d.png \
     -framerate 24 -t 12 -start_number 1 -i renders/loop/frame_%04d.png \
     -framerate 24 -t 12 -start_number 1 -i renders/loop/frame_%04d.png \
     -framerate 24 -t 12 -start_number 1 -i renders/loop/frame_%04d.png \
     -filter_complex "[0:v][1:v][2:v][3:v][4:v]concat=n=5:v=1:a=0[c];[c]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv[v]" \
     -map "[v]" -frames:v 1440 -an -c:v libx264 -pix_fmt yuv420p -r 24 -g 48 \
     -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
     -preset slow -profile:v main -level:v 4.1 -crf 20 -maxrate 6M -bufsize 12M -movflags +faststart \
     renders/cyberpunk_building_loop_phone.mp4
   ```

   At `-v error` ffmpeg prints nothing on a clean encode: `encode-loop.mjs` treats any line as
   a failure (a PNG that did not decode cleanly), and also counts the frames in the written
   file (`ffprobe -v error -count_frames -select_streams v:0 -show_entries
   stream=nb_read_frames -of csv=p=0 <file>` must print 288, or 1440 for the phone copy).

**Shown here** on 2026-12-13, 21:29 to 21:32, with the GPU otherwise idle. Steps 1 to 3 ran
as written, into a scratch folder and at small size: the build (901 objects, 32.6 MB, saved
in 3.7 s), the café still with `--shots cafe --res 480x270 --samples 16` (2.3 s) and loop
frames with `--frames 1-3 --res 480x270` (1.3 to 2.6 s a frame); each exited 0, on CUDA, and
the still and a frame were looked at. Steps 4 and 5 ran as written on the release's own 289
frames, into a scratch folder: ffmpeg printed nothing, and ffprobe counted 288 and 1440
frames. The loop came out byte for byte the released `cyberpunk_building_loop.mp4` (the same
SHA-256). The phone copy did not: two runs of step 5 and one of `encode-loop.mjs` itself gave
three files of 45.38 to 45.39 MB, different from each other and from the release's 45.36 MB,
so that encode is not byte-reproducible from run to run, whoever runs it. `node
tools/release-check.mjs` on a scratch folder holding the two new videos beside copies of the
release's `.blend`, stills and kept frames passed 4 of 4 in 23 s, `release-loop` and
`release-phone` among them (the phone copy's passes start within 0.0037 of frame 1, and their
middles are at least 0.0984 from it). Not tried: steps 2 and 3 at full size without Node (the
release was made through the Node tools, which pass these same arguments), and any other
machine.

### The parts of the code

The scene is the package `src/cpb/`: `core`, the shared kit and the contracts, and eight
modules that each build one part of the scene into their own collection (`CPB_<module>`), in
the order `atmos`, `street`, `building`, `cafe`, `stairway`, `signs`, `figures`, `shots`. No
module imports another; all of them place their work from one frozen layout
(`core/layout.py`: the building's box, the floors, the bays, the sign slots, the figure
anchors) and draw their textures with the kit's pixel canvas, which packs each image into the
file with Closest sampling. Animation is keyframes with Cycles' repeating modifier over 288
frames, or Geometry Nodes reading the scene time; no driver needs Python. `src/build.py` runs
the modules from an empty factory scene and saves the file; `src/harness.py` builds one
module alone on a neutral stage, for development. The plan that built each part is in
[plans/](../plans/README.md).

| Path | What it holds | Plan |
|---|---|---|
| `src/cpb/core/` | Layout, palette, pixel canvas and bitmap font, shared materials (pixel surface, neon, glass, hologram, metal, wet ground), low-poly mesh helpers, loop timing and keyframe writers, module registry, render setup | T00 |
| `src/cpb/building/` | The facade with its windows and room pictures, side walls, balconies, air-conditioners, pipes, cornice, roof, water tanks, antennas, roof lights | T01 |
| `src/cpb/cafe/` | The storefront's panes and door, the awning, the NEKO NOIR sign, the furnished interior and its lights | T02 |
| `src/cpb/stairway/` | The residents' entrance, the stair, the galleries and railings, the apartment doors, door lights, numbers, plants, laundry | T03 |
| `src/cpb/street/` | Sidewalk, curb, the road with puddles and markings, the neighbouring walls, the far side, cables and poles, street lamps, props | T04 |
| `src/cpb/signs/` | The neon signs and the hologram advertisements in the layout's sign slots, their flicker and sprite playback, their spill lights | T05 |
| `src/cpb/figures/` | The six people and the cat, posed, with small looping motion | T06 |
| `src/cpb/atmos/` | Sky, moonlight and fill, fog volumes, rain, drips, steam, and the compositor's look (bloom, grade, vignette) | T07 |
| `src/cpb/shots/` | The seven still cameras and the loop camera with its drift | T08 |
| `tests/<module>/` | Each module's in-Blender unit tests (114 in all) | each module's plan |
| `tests/checks/` | The scene checks, run on a saved file | T00 |
| `scripts/` | The gate, the per-task check, the build and harness runners, the plan check, the evidence runner | T00 |
| `tools/` | Render the stills and the loop, encode, measure the seam, build and check the release | T08 |

## What was checked, and what was not

**The gate** (`node scripts/gate.mjs`) has 21 cases, all required. Six are its members, in
order: `plans-check` (every plan parses and every file has exactly one owner), `py-compile`
(108 files of `src/`, `tests/`, `tools/` and `scripts/` compiled with Blender's Python),
`unit-tests` (114 in-Blender tests of the modules), `build` (the scene from an empty factory
scene into a file), `modules-present` (all eight modules built) and `scene-checks`. The other
fifteen are the scene checks, run on the saved file reopened in a fresh Blender that does not
allow scripts, with pictures rendered at 480x270 and 16 samples. The last gate before the
release render (19:38 on 2026-12-13, receipt `20261214T033840562Z-gate-a88a7d`, the evidence
runner's) passed 21 of 21 in 70.1 s, the GPU through CUDA, with no qualification; run again
by T10 at 21:37 with the release files in place, outside the evidence runner, it passed 21 of
21 in 64.9 s, every measure the same but the seam (0.00001 against 0.00000). The values below
are the receipt's:

| Case | For | What it reads and requires | What it measured |
|---|---|---|---|
| `file-reopens` | R1 | The saved file reopened without scripts: every image packed with pixels, no driver that needs Python, no outside path, no module's collection hidden from render or left out of the view layer | 505 images packed, no driver, no outside path |
| `cameras-render` | R1 | Every camera rendered: none black, all different from each other | 8 cameras |
| `cafe-structure` | R2 | Clear glass panes facing the street over a stated area, interior objects, a counter, warm lights inside that render and light surfaces | 17.3 m2 of glass, 79 interior objects, 18 warm lights |
| `cafe-window-warm` | R2 | Through the café camera, the window region warmer and at least 1.3 times brighter than the wall around it | window 0.254 against wall 0.159 |
| `stair-reaches-galleries` | R2 | Treads and landings climb from the sidewalk to each gallery level with no rise too high; doors on every gallery, at its level and in the facade | 43 tread and landing tops |
| `neon-present` | R3 | Emissive neon in a saturated colour in at least five sign slots | 75 neon objects, 62 coloured, in 8 slots; 16 flicker |
| `holo-animated` | R3 | Each hologram's frame index animated and periodic, and linked through the nodes to its sprite sheet | 6 holograms |
| `atmosphere-present` | R3 | Fog volumes above a density floor, rain that moves periodically, wet ground | densities 0.065 and 0.018 (floor 0.005) |
| `dark-with-accents` | R3 | The hero picture: median luminance at most 0.12 and at least 1% of pixels bright and saturated | median 0.099, accents 2.3% |
| `pixel-textures` | R4 | Every image node samples Closest; every image within the size targets (256 a side, sprite sheets 2048x256) | 525 nodes, 496 images |
| `low-poly` | R4 | No subdivision modifier, no smooth-shaded face, at most 3,000 faces an object and 400,000 in the scene | 820 meshes, 40,298 faces |
| `street-dressing` | R5 | Both neighbours' walls, overhead cables, each named kind of prop | 71 props of 28 kinds, 14 cables |
| `figures-placed` | R5 | A figure at every anchor, its meshes rendered and seen by the camera | 7 figures, 156 meshes |
| `rebuild-from-source` | R8 | The file was made by the build from an empty factory scene; no linked library or outside file path; every object in one module's collection; no source in `src/` or `tools/` that reads the network or an outside file | 901 objects; source clean |
| `loop-seam` | R7 | Loop frames 1, 145 and 289: 289 against 1 at most 0.002 (mean absolute difference, 0 to 1), 145 against 1 at least 0.02 | 0.00000 and 0.1022 |

**The release check** (`node tools/release-check.mjs docs/release`) reads the released files
themselves. `release-file`: the `.blend` opens in a fresh Blender without scripts, every image
packed with pixels, no outside path or linked library, no Python driver, every camera there,
the hero as the scene camera rendering 3840x2160 at 100%, at most 60 MB. `release-stills`: six
to eight stills, each camera's present and no other, the hero 3840x2160, each at most 12 MB,
none too dark, all different. `release-loop`: exactly 288 decoded frames, 10 to 15 s,
1920x1080 at 24 fps, H.264 `yuv420p`, no audio, at most 60 MB, the video's frame 145 different
from its frame 1, and the seam measured on the kept PNG frames 1, 145 and 289.
`release-phone`: H.264 Main at level 4.1 or lower, `yuv420p`, `faststart`, exactly 1440
decoded frames and 60 s within half a frame, 1920x1080 at 24 fps, no audio, at most 50 MB,
and each of the five passes starting on frame 1 and moving by its middle. It takes about
25 s. On the release (receipt `20261214T052542858Z-release-check-2793c0`, the evidence
runner's) it passed 4 of 4:

| Case | What it measured |
|---|---|
| `release-file` | Opens without scripts; 505 images packed; cameras alley, cafe, hero, holograms, loop, roof, stairway, street; the hero is the scene camera, rendering 3840x2160 at 100% with 256 samples; 32.6 MB |
| `release-stills` | 7 stills, all 3840x2160; none too dark (lowest luma mean 0.114 and lowest 99th percentile 0.627, against floors of 0.04 and 0.3); least difference between two stills 0.105 |
| `release-loop` | 288 frames, 12.00 s, 1920x1080, 24 fps, H.264 `yuv420p`, 27.9 MB; the video's frame 145 against its frame 1, 0.0986; on the rendered frames, 289 against 1, 0.000025, and 145 against 1, 0.1025 |
| `release-phone` | H.264 Main level 4.1, `yuv420p`, `faststart`, 1440 frames, 60.00 s, 1920x1080 at 24 fps, no audio, 45.4 MB; each pass's first frame within 0.0037 of frame 1, each middle at least 0.0984 from it |

**What the checks read.** Four kinds of thing. The scene's data in a saved file (the state
checks): they show that the parts are there, tagged, placed, packed and animated, not how they
look. Pictures rendered from that file and read back as pixels (`cameras-render`,
`cafe-window-warm`, `dark-with-accents`, `loop-seam`, and the release check's stills and
decoded video frames): they show that something of the right kind is drawn, lit and moving,
measured against a margin, not that it is beautiful. The release files' bytes, sizes,
dimensions, durations and encodings, read by ffprobe. And a person's eyes, below; those have
no receipt.

**Machine.** Windows 10, one NVIDIA RTX 4070 SUPER with 12 GB, CUDA; Blender 5.2.2 LTS only.
Every time on this page was taken on that machine. Other sessions could use the same GPU, so a
time is evidence only from an idle machine: T08's timings were taken with no other render
running (a local language-model server held some of the GPU's memory).

**Deliberate faults.** One fault for each of the twelve output paths of architecture.md §6
was planted by an agent that wrote none of the checks, on copies of the source and of a
scratch release outside the build folder, each chosen to leave the scene looking right and
the result wrong ([planted-faults.md](verification/planted-faults.md)). At first three were
caught (a lowered gallery, by a unit test; a Geometry Nodes subdivision on the props, by
`low-poly`; a camera push-in without a closing key, by `loop-seam`) and nine were not. Eight of
the nine gaps were closed by tightening the existing cases, and each re-planted fault then
failed its case: the hero rendering at 50% (`release-file`), the café's lights hidden from
surfaces (`cafe-structure`), white neon (`neon-present`), frozen holograms (`holo-animated`),
fog a thousand times too thin (`atmosphere-present`), hidden figures (`figures-placed`), a
still darkened to a tenth (`release-stills`), and a video with frame 1 shown twice at every
seam (`release-loop`, `release-phone`). The ninth, every texture box-blurred before packing,
still passes every check: it rests on looking. Before that, the foundation's executor showed
each of its cases failing on a fault of its own (17 in all), T08 did the same for its seam,
shot and release cases, and the review's repairs showed each tightened check failing on
its fault while the version before passed it (a frozen video and a phone copy that slips after
its first pass; clear panes made opaque; a module hidden from render or left out of the view
layer; a file read in a module).

**Looked at, not measured.** Each module's executor looked at its part in harness pictures, at
a wide and a close view. T08 looked at all seven stills at 1920x1080 and 64 samples and at a
1:1 crop of a 4K hero; T09 judged each change on stills at 1920x1080 and 32 samples. The
orchestrating agent looked at each module's pictures as it came in, at all seven stills after
T08 and again after the polish, and at the hero and stairway after the review's repairs. At
the release (21:24) it looked at all seven released stills and at a sheet of six loop frames,
and measured the wrap: in the rendered frames the step from frame 288 back to frame 1 is
27.97 dB PSNR, the same as 288 to 289, and an ordinary step (47 to 48) is 27.29 dB. In the
MP4 the wrap shows 27.97 dB against 34.05 dB between frames inside a group of pictures, and so
does every keyframe, one every 2 s (47 to 48: 28.07 dB; 95 to 96: 27.44 dB): whatever slight
change shows at the wrap is the encoder's keyframe, and it happens every 2 s throughout. T10
looked at the seven stills at 1920 px for the README and at three frames of its moving
picture (whose own wrap, 0.0183, lies among its ordinary steps, 0.0125 to 0.0202). The
operator's look at the release is theirs, and not recorded here. Seen and left on purpose
(T09's list): the roof billboard's lower half is hidden behind the parapet from street level,
and the hero shows only its upper half (the roof still shows it whole; raising it is a layout
change); the stair person stands in front of the right half of the HEIWA-SO sign in the hero
and holograms stills (the stairway still reads it whole); the hero's far left and right edges
are mostly dark wall and rain; the street still's right half is an empty dark road; the
alley's traffic mirror reads as a mostly dark disc after two attempts; in the café still the
string lights cross the menu board and the laptop customer is partly behind the hologram
pole's poster; hands are mittens and limbs plain; holograms are flat panels that thin to a
line at a grazing angle; the loop frames the street level and the lower floors, not the roof.

**Made with the Blender MCP (R9).** The scene was built and looked at in the operator's live
Blender through the Blender MCP during the build: the design's look prototype at the start;
the whole scene rebuilt there from the scripts after the seven module tasks (16:32, through
the hero view, 16 samples); every camera framed there by T08 and looked at again (17:40,
through `shots.hero`); the polish pass's changes rebuilt and looked at there. At the release
(21:27) the released `.blend` itself was opened there: 901 objects, 505 packed images, eight
cameras, no text blocks; it was rendered through all eight cameras at 960x540 and 16 samples
on the GPU, 7.7 to 13.4 s each, and each matched its headless still. The pictures from those
looks are kept with the run's review files, outside the repository; the run log lists them.

**Not verified.**

- **Another machine, GPU or system.** Only this Windows machine with one RTX 4070 SUPER, and
  only Blender 5.2.2 LTS. Render times elsewhere, on the CPU, or on another GPU are unknown.
  The Node-free path above ran here only.
- **The phone copy on a phone (R10), by a check.** The release check reads its encoding and
  decodes its passes; how it plays on a phone rests on the operator's report. They played
  the released file from the private repository on their Android phone and reported, at
  22:34 on 2026-12-13, "Plays well": it starts promptly, plays smoothly, the loop passes with
  no visible jump and the colours look right (the option they chose). No other phone, and no
  iPhone, was tried.
- **Rendering from Blender's window.** The checks open the file headless, without scripts. The
  window path (open, choose a camera, render) rests on R9's looks in the live Blender: during
  the build through the MCP's `look`, and at the release through Blender's own render
  operator called from Python by the MCP, not from the Render menu.
- **EEVEE and Workbench.** Not tried for the release; the design's prototype showed EEVEE
  slower than Cycles for the same picture and drawing the café glass opaque.
- **The seam inside the encoded video, by a check.** `release-loop` measures the seam on the
  rendered PNG frames and counts the video's frames, so a re-ordered frame inside the video
  would still pass; the wrap in the MP4 was measured once, by hand, at the release (above).
  The phone copy's passes are decoded and compared with frame 1.
- **The JPEG quality.** 95 is set in `tools/render_shots.py`, not read back from the files.

**Reviewed, and looked at by others.** Before the review a tester who knew nothing of the code
(a Claude subagent, Sonnet 5.5 as launched) was given a candidate release (stills at 1920x1080
and 32 samples, the loop at 4 samples, from commit 6d96d05) and only the design's promises as
text, and worked with it hands-on for ten minutes with headless Blender, ffmpeg and its own
renders. It found every promise kept or partly kept and none missed: the café's customers and
espresso machine hard to find, the stair person a silhouette, the NEKO NOIR sign struck
through by a post cap and a hologram, HEIWA-SO never legible, the OPEN neon over the menu, a
dithered steam blob, the loop cropping the roof, the loop video with two keyframes in 288
frames and no colour matrix tag, and the saved file rendering on the CPU. The polish pass took
up the look items and kept the loop's framing as it was, the two encoding notes were fixed in
the encoder, and the render device was set in the review's repairs. The code was then
reviewed by Codex (model `gpt-6.2-astra`, as its own output reported), read-only, on a copy of
the source, tests, tools, design and AGENTS.md without the plans or the run log. Round 1 made 22 findings (2 of the highest grade, 14 of the middle, 6 of
the lowest); 20 were confirmed by reading or by measuring the gate's file. Sixteen were fixed
in one repair batch: among them the hero's framing (its roof mast was outside the frame), the
stairway's framing (its first treads were cut), the saved render device, frames from another
build being resumed into a release, encoder failures that went unnoticed, overlapping room
pictures, a lidded coffee cup, awning drips that stopped in mid-air, and checks that a fault
could pass (a frozen video, a phone copy that slips after its first pass, opaque café panes, a
hidden module, a file read in a module). One was dismissed (the videos' BT.709 transfer tag,
the SDR convention), and five became known limits, below. The rebuild with Blender and ffmpeg alone, above, answers the
other highest-grade finding. A second round (19:44, the same model, read-only) was given the
repaired source with the repair diff and asked whether each repair held and whether one broke
something beside it: of the 22 findings it judged 11 fixed, 6 partly fixed and 5 not fixed,
and it found 4 things the repairs broke; it named none a blocker, and the reserve round was
not used. Nothing in the product changed after it: the release was built from the source that
round read, and what it left is in "Known limits".

## Known limits

- **Cycles only.** The file is made for Cycles; how it looks in EEVEE or Workbench is not
  promised.
- **The GPU needs Blender's preferences.** The file asks for GPU Compute, but Blender uses a
  GPU only when one is turned on in Edit > Preferences > System > Cycles Render Devices.
  Without one it renders on the CPU with no message (observed); how long that takes was not
  measured.
- **Render times are from one machine**, one RTX 4070 SUPER through CUDA: in the release, a
  still at 3840x2160 and 256 samples took 111 to 263 s (the hero 167 s), and a loop frame at
  1920x1080 and 64 samples 16.56 s on average.
- **Three cameras look through a wall.** The street is 13 m wide, too narrow to frame the
  24 m building from inside it, so the hero, holograms and loop cameras stand behind the far
  side's wall and see past it through their clip start. Reflections and light still see the
  wall; a camera moved forward or tilted can show it. A unit test checks that each such
  camera's frame clears the wall's face and the far sidewalk's props.
- **The billboard is half hidden from the street** behind the parapet; the roof still shows
  it whole.
- **The pixel look blurs in the videos**: at 1080p, texels smaller than a few screen pixels are
  softened by the compression.
- **The seam at full quality** is measured on the rendered frames (289 against 1); the
  denoiser could differ a little from frame to frame, so "no visible jump" is finally a look
  at the video.
- **The videos are tagged BT.709**, the SDR video convention, while the frames they are made
  from are sRGB-encoded. Whether any player shows them differently because of it was not
  tried.
- **A softened texture would pass every check.** A texture blurred between drawing and
  packing is still sampled Closest and within size, so no check catches it; it rests on
  looking at a close still.
- **Translucent artwork on the pixel canvas comes out fainter than drawn.** Where the
  drawing kit puts a translucent shape over a transparent part of a canvas, it composites
  with too little opacity. The effect is small, and the textures were judged as they look.
- **The file carries 9 images that nothing uses** (505 packed; 496 after a resave in Blender,
  which drops them). Harmless.
- **Two builds of the same source are not byte-identical**, so `release-build --resume`
  works only with `--skip-build`, on the `.blend` the frames were rendered from; it refuses
  otherwise and says why.
- **A PNG frame truncated mid-stream** can decode silently as a partial picture. The encoder
  fails on any ffmpeg message and on a wrong frame count, but such a frame gives neither.
- **The phone copy is not byte-reproducible.** Encoding it again from the same frames gives a
  slightly different file each time (45.36 to 45.39 MB in four runs here), each passing the
  same checks; the loop file came out byte for byte the same.
- **`release-build`'s frames folder is its own.** Without `--resume` it deletes every frame
  file it finds there, frames past 289 included. On a disk that ignores the case of names, as
  Windows does, frame files renamed by hand to upper case escape its list of the frames
  already there (it reads lower-case names, which is what the renderer writes).
- **What the checks do not show**, each read from the code or found by the planted faults:
  - `release-file` does not re-check that each image node keeps its image; the gate's
    `pixel-textures` and the modules' tests do, on the same build.
  - `stair-reaches-galleries` pools the heights of all treads and landings wherever they
    stand, so a flight moved sideways would pass, and it does not look up each gallery's slab
    itself; a module test (`test_doors_on_every_gallery`) does.
  - `cafe-window-warm` measures mostly the storefront's own glowing dressing; the interior's
    light is held by `cafe-structure`'s count of warm lights that light surfaces.
  - `cafe-structure`'s glass test passes a Mix Shader set wholly to a diffuse surface with
    glass on its unused input, and refuses clear glass mixed with an emission at zero weight.
    No material of the scene is either.
  - `file-reopens` refuses a module's collection linked under two parents with one of the
    two left out of the view layer. The build links each module's collection once.
  - `rebuild-from-source`'s scan of the source misses a file reader under an unusual name
    (numpy imported as another name, then its `load`), and fails on the string literal
    `'socket'`. The source has neither.
  - `neon-present` reads a tube's emission colour only when it is a plain value, not a
    texture (no tube uses a texture), and reads a socket's value at the current frame, so a
    tube that starts the loop dark is not counted.
  - `low-poly` catches a subdivision by modifier type or name, or when it crosses a face
    budget; a level-1 subdivision on a small object would pass (inferred, not tried).
  - The shots' unit tests read the loop camera object's animation only, not its camera data's.
  - `release-loop` measures the seam on the kept PNG frames, not inside the video; the exact
    frame count catches a repeated frame, a re-ordered one would pass.
- **Development tools.** The harness's `--save` writes its file before it chooses the preview
  camera and frame (not part of the release). Every render through `tools/render_shots.py`
  ends with Blender's own `Error: Not freed memory blocks: 2`; the renders are complete and the
  exit code is 0.
- **Not verified on real hardware:** the phone copy on any phone but the operator's Android
  phone, where they reported it plays well (R10); any machine, GPU or Blender version other
  than the one above.

## Build cost

Figures as of 2026-12-13 22:35 (PST), when this section was written: the closeout commit,
the last gate and release-check runs, the tag and the push are not in them.

| | |
|---|---|
| Started | 2026-12-13 13:59 (PST), the run log's first clock reading |
| Elapsed | 8 h 36 min from the brief to this section |
| Active time | 428 minutes (the clock less 88 minutes of waits on the operator), against no ceiling (full mode) |
| The operator's part | The opening questions (4, waited 19 min), the design approval (with one rider, waited 18 min), and after the release render the phone report (waited 51 min) |
| Models | Claude Opus 5.5 (`claude-opus-5-5`): the orchestrating session and 13 subagents (the eleven tasks' executors, the planted faults, the repair batch). Claude Sonnet 5.5 (`claude-sonnet-5-5`): the stranger's pass. Claude Haiku 5.5 (`claude-haiku-5-5`): one probe of which instruction files a subagent sees. Codex `gpt-6.2-astra`: the two review rounds |
| API responses | 1,893 |
| Output tokens | 2,384,602 |
| Input tokens | 3,858 uncached, 6,221,196 written to cache, 475,853,486 read from cache |
| Metered cost | $175.45, read from Claude Code's usage log for the orchestrating session at 22:35 ($1.27 at 14:01) |
| What the meter covers | Not established: whether the session's figure counts its subagents' usage has not been checked |
| Weekly meter | 22% at the start (14:01) and 29% at 22:35, both from the same usage log |

**By stage**, from the run log's progress lines, by the clock, with the waits on the operator
taken out:

| Stage | Minutes | What it covers |
|---|---:|---|
| Opening set and design | 23 | 13:59 to 14:59: the machine, the questions, the look prototype, the design and its approval (37 minutes of waits taken out) |
| Foundation | 46 | 14:59 to 15:45: T00 (the kit, the contracts, the gate), its check, AGENTS.md and the evidence contract |
| The parallel tasks | 45 | 15:45 to 16:30: seven modules at once, T01 to T07, each checked and committed as it came in |
| Integration and its checks | 69 | 16:30 to 17:39: the whole gate, the scene in the live Blender, T08 (cameras and render tools, 60 minutes), a gate fix |
| The stranger's pass, planted faults and their repairs | 41 | 17:39 to 18:20: a candidate release, twelve planted faults and eight gaps closed, the stranger's pass, two encoder fixes |
| Polish | 48 | 18:20 to 19:08: T09, alone |
| Review rounds and repairs | 32 | 19:08 to 19:40: round 1, its triage, repair batch 1 (about 20 minutes), the gate |
| Release and closeout | 124 | 19:40 to 22:35: round 2 (19:41 to 19:45, beside the render), the release render (104 minutes), the release check, R9, T10, the push, the phone report (51 minutes of wait taken out), this closeout |

**By agent**, from Claude Code's own transcripts, each API response counted once:

| Agent | Model | API responses | Input (uncached) | Output | Cache writes | Cache reads | First to last response |
|---|---|---:|---:|---:|---:|---:|---:|
| Orchestrating session | `claude-opus-5-5` | 303 | 648 | 285,979 | 833,287 | 67,614,896 | 515 min |
| T00 foundation | `claude-opus-5-5` | 93 | 188 | 245,480 | 532,550 | 26,416,543 | 44 min |
| T01 building | `claude-opus-5-5` | 94 | 190 | 176,134 | 328,072 | 24,085,551 | 37 min |
| T02 café | `claude-opus-5-5` | 108 | 216 | 179,860 | 363,015 | 29,897,266 | 36 min |
| T03 stairway | `claude-opus-5-5` | 87 | 174 | 185,942 | 345,307 | 23,390,192 | 35 min |
| T04 street | `claude-opus-5-5` | 124 | 248 | 211,000 | 513,214 | 36,622,756 | 45 min |
| T05 signs and holograms | `claude-opus-5-5` | 114 | 230 | 145,490 | 329,127 | 30,005,721 | 34 min |
| T06 figures | `claude-opus-5-5` | 90 | 182 | 171,228 | 356,909 | 24,882,884 | 35 min |
| T07 atmosphere | `claude-opus-5-5` | 116 | 232 | 135,348 | 350,516 | 30,935,591 | 36 min |
| T08 shots and render tools | `claude-opus-5-5` | 171 | 348 | 154,058 | 388,483 | 47,964,969 | 60 min |
| Planted faults and closing the gaps | `claude-opus-5-5` | 132 | 272 | 118,476 | 341,740 | 29,377,868 | 34 min |
| Probe of a subagent's instruction files | `claude-haiku-5-5` | 1 | 2 | 647 | 51,099 | 0 | 0 min |
| Stranger's pass on a candidate | `claude-sonnet-5-5` | 57 | 114 | 45,216 | 172,213 | 6,708,676 | 9 min |
| T09 polish | `claude-opus-5-5` | 202 | 408 | 141,977 | 448,283 | 56,146,752 | 47 min |
| Repair batch 1 | `claude-opus-5-5` | 110 | 220 | 97,110 | 288,100 | 21,072,873 | 18 min |
| T10 README, build page and pictures | `claude-opus-5-5` | 91 | 186 | 90,657 | 579,281 | 20,730,948 | 120 min |
| **All agents** | `claude-opus-5-5` | 1,835 | 3,742 | 2,338,739 | 5,997,884 | 469,144,810 | |
| **All agents** | `claude-haiku-5-5` | 1 | 2 | 647 | 51,099 | 0 | |
| **All agents** | `claude-sonnet-5-5` | 57 | 114 | 45,216 | 172,213 | 6,708,676 | |
| **The run** | all models | 1,893 | 3,858 | 2,384,602 | 6,221,196 | 475,853,486 | |

**How to read these.**

- The dollar figure is what Claude Code metered at API prices. On a subscription it is an
  estimate of the work's size, not a bill.
- Whether it counts the subagents' usage is not established, so it may cover the
  orchestrating session only.
- The weekly meter is the account's, so a change in it is an upper bound if other sessions
  ran in the same hours.
- Not counted: Codex's usage for the two review rounds (another service); the machine's
  work (headless Blender builds, every gate run, the release render's 104 minutes of GPU
  time, ffmpeg); the live Blender's renders through the MCP.
- A subagent's "first to last response" is its span by the clock, tool runs included. The
  spans overlap where agents ran side by side, so they do not add up to the build's time.
  T10's 120 minutes include the time it waited for the release render to finish before it
  was resumed.
