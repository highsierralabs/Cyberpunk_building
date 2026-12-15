---
id: T11-showcase
title: Showcase video - the seven stills as slow camera moves, with sound
status: done
depends_on: [T10]
owns: [plans/T11-showcase.md, showcase/**]
reads: [architecture.md, AGENTS.md, src/cpb/shots/**, src/cpb/core/**, tools/lib.mjs, scripts/lib/blender.mjs, docs/release/cyberpunk_building.blend]
updated: 2026-12-14
---

# T11: Showcase video

## 1. Purpose

The operator's request after the release, 2026-12-14, word for word:

> We made a video render of the scene. I want to take each of these stills and use them in a
> video sequence showcasing the build. I want to feature each of the 7 stills with it ending
> on the hero shot. Each of the shots from the stills should be 5-8 seconds, with some slight
> camera movement for each scene, slowly panning left or right, pulling out or zooming in, or
> circling left or right around an asset in the scene. The video should end on the hero shot
> with a pullback from the cafe, revealing the entire scene. I also want to add sound
> effects. The gentle sound of rain, some light traffic noises, the slight murmur of people
> in the cafe. The sound should play continuously over the video as each scene dissolves
> from one to the next. Look for free-to-use public sound files.

A 1080p film of about 41 s: seven shots joined by one-second dissolves, each a still's own
framing with a slow move around it, the last pulling back from the coffee shop to the hero,
over one continuous bed of rain, traffic and the café's murmur.

This is a new deliverable after the release, by the operator's instruction (AGENTS.md,
"Source of truth" 1). It changes nothing in the scene, the stills, the loop or anything
under "What is agreed" in `architecture.md`.

## 2. Context and orientation

- The scene is the released `docs/release/cyberpunk_building.blend`, opened headless and
  never saved. The stills' cameras are `src/cpb/shots.STILLS`; the moves are defined around
  them, so a still's framing falls half way through its shot.
- The hero and holograms cameras stand behind the opposite wall and see past it with their
  clip start (AGENTS.md, "Observed by T08"). A moving camera there gets its clip start set
  on every frame from the same far-side sample points as `tests/shots`.
- Every animation in the scene is periodic over 288 frames, so the film's 1,098-frame
  timeline runs the rain and holograms on through every dissolve without a seam.

## 3. Scope

Owned: `showcase/` (the render script, the driver, the sound sources and their credits,
the film) and this plan. Scratch in `.tmp/T11/`, frames in `renders/showcase/`, build
output in `showcase/out/` (all ignored). Non-goals: changes to the scene, the stills or the
loop; music; any paid or login-only sound source.

Not in this plan's paths: `README.md`, `docs/BUILD.md` and `docs/release/**` are T10's. A
mention of the film there is a revision of T10, made when the operator asks for it.

## 4. Interfaces

- `showcase/render_showcase.py`, run in headless Blender on the released file:
  `--out DIR [--shots a,b] [--res WxH] [--samples N] [--step N] [--first N] [--poses ...]
  [--check] [--skip-existing 1]`. Writes `<out>/<shot>/frame_NNNN.png` (NNNN the timeline
  frame) and `<out>/timeline.json` (fps, dissolve, the shots with their first frame and length).
- `showcase/showcase.mjs render | audio | assemble | check`, reading `timeline.json`.
- Sound sources in `showcase/audio/`, credited in `showcase/audio/CREDITS.md`.

## 5. Plan of work

- M1: the moves. One camera posed per frame (no keyframes written). Checked with `--check`
  (clip range, anything within 0.5 m of the camera) and contact sheets of each shot's first,
  middle and last frame.
- M2: the render: 1,128 frames at 1920x1080 (the seven shots, overlapping by the dissolves);
  1,140 since the hero shot grew to 204 frames (Decision log 16:55), 1,242 since it grew to
  306 (18:15).
- M3: the sound: three free recordings, each cut, filtered and given a level per shot that
  changes across the dissolves; mixed, normalized to -19 LUFS, faded in and out.
- M4: the film: dissolves (ffmpeg `xfade`), a one-second fade in from black and a 0.8 s fade
  out, H.264 High at CRF 17 with BT.709 tags, AAC 192 kb/s, `+faststart`.
- M5: checked, looked at, and kept as `showcase/cyberpunk_building_showcase.mp4` (not
  tracked, by the operator's decision of 2026-12-14: the scripts, the sound and the credits
  are committed, and `render`, `audio`, `assemble` rebuild the film).

The shots, in order (6.5 s each, the hero 12.75 s; dissolves of 1 s; film 45.75 s):

| Shot | Move |
|---|---|
| alley | push in 1.0 m toward the vending machines through the steam |
| street | low across the wet road, sliding 1.4 m to the right |
| holograms | long lens from behind the far wall: zoom 27 to 34 mm while tilting up the facade |
| roof | circling left round the roof deck, 10 degrees |
| stairway | crane up 1.0 m beside the stair, the aim rising to the galleries |
| cafe | circling right round the coffee shop's window, 8 degrees |
| hero | the café shot's own last second, pose for pose, under their dissolve; then pulled back across the road to the hero in 6 s, widening 24 to 14 mm, the café orbit coasting to a stop as it goes, and held 5.83 s: 5 s in full, then the film's 0.8 s fade-out |

## 6. Validation and acceptance

- `--check`: no geometry within 0.5 m of any camera except the street shot's road (0.35 m,
  the still's own height), the hero's pass through the opposite wall, which its clip
  start hides, and its pass out through the fog volumes' back face (Surprises).
- Contact sheets of every shot's start, middle and end at 640x360, looked at.
- `node showcase/showcase.mjs check showcase/cyberpunk_building_showcase.mp4` passes: H.264
  1920x1080 yuv420p at 24 fps with BT.709 tags; 1,098 frames; AAC 48 kHz stereo of the same
  length; `+faststart`; -19 +/- 1 LUFS with true peak at most -1 dBTP; no silence of 0.3 s
  between the fades; each shot's middle lit and different from the next; each dissolve's
  middle different from the shots on both sides.
- Frames of the film looked at: every shot's middle and every dissolve's middle.
- Human checks, the operator's: the film played on a phone and a desktop, with sound; the
  sound heard (nobody here can listen: the crows the traffic recording's page mentions, and
  whether speech can be made out in the restaurant murmur, are unchecked).

## 7. Idempotence and recovery

The render resumes: frames already written are kept (`--skip-existing 1`); delete
`renders/showcase/` to start over. `audio` and `assemble` rewrite their outputs.

## 8. Progress

- [x] 2026-12-14 09:05 Sound sources searched (a Sonnet subagent: CC0, CC BY or public domain
  only, no login), 16 candidates downloaded to `.tmp/audio_src/`; licences read again by
  the orchestrator on their pages, Commons files matched by SHA-1.
- [x] 2026-12-14 09:19 M1: moves written, `--check` run, contact sheet looked at: the
  holograms' last frame showed a wedge of the opposite wall at the top; the hero's first
  frame was cropped too tight. Both fixed (Decision log), sheet re-rendered and looked at.
- [x] 2026-12-14 09:25 Samples chosen (Decision log); M2 render started, 32 samples.
- [x] 2026-12-14 09:32 M3: sound bed built, -19.1 LUFS; the first rain file replaced
  (Surprises); the café envelope traced on a test tone.
- [x] 2026-12-14 12:35 M2: 1,128 frames in 11,356 s (10.07 s each, 3 h 9 min).
- [x] 2026-12-14 12:39 M4: sound bed rebuilt (-19.1 LUFS, -5.3 dBTP); film assembled in 20 s.
- [x] 2026-12-14 12:40 M5, first film: `check` 9/9. Frames looked at (each shot's start,
  middle and end; each dissolve's middle; the fades): the café→hero dissolve showed NEKO
  NOIR twice (Surprises). The pull-back changed (Decision log 12:45); `--check` and six
  preview poses looked at; the hero shot alone rendered again, 192 frames in 1,964 s.
- [x] 2026-12-14 13:17 M5, second film: `check` 9/9 (below). The dissolve looked at again at
  frames 786, 796, 804 and 812: one sign; a faint ghost only in its last few frames, as the
  pull-back starts. The pull-back looked at every 24 frames to the fade.
- [x] 2026-12-14 13:20 `plans-check --unowned` OK (12 plans); `node scripts/gate.mjs` PASS
  (21 cases, 70.5 s). No Blender, ffmpeg or Node process of this task left running.
- [x] 2026-12-14 (afternoon) The operator watched the film on a large TV: "There is still a double
  frame at the pullback transition in the hero shot. Maybe just one or two frames."
- [x] 2026-12-14 16:50 Measured (`.tmp/T11/dissolve_probe.mjs`): no repeated frame (Surprises);
  the ghost is the pull-back starting at the dissolve's middle. The hero shot now opens on the
  café shot's last 24 poses (Decision log 16:55); poses checked headless (difference 0 over
  the dissolve, last pose the hero still exactly); `--check` as before.
- [x] 2026-12-14 17:31 The hero shot rendered again, 204 frames in 2,107 s; the old frames and
  film kept in `.tmp/T11/` for comparison. Over the dissolve the new hero frames are the
  café's: frames 801 to 816 identical (difference 0.0000), 793 to 800 within 0.0005 (about
  50 scattered pixels a frame, the render's noise in a fresh session).
- [x] 2026-12-14 17:33 Sound bed made again for 41.5 s (-19.1 LUFS, -5.2 dBTP); film assembled;
  `check` 9/9 (below). The film's change from frame to frame through the dissolve stays at
  0.007 (rain only) and rises from frame 816 as the pull-back starts (0.009, 0.017, 0.024,
  0.028, ...). Looked at: frames 800 to 824 of both films side by side, and the sign at 1:1
  on frame 810, where the old film shows the whole sign, the cat and the menu doubled and the
  new one a single picture; the pull-back every 24 frames to the fade.

- [x] 2026-12-14 18:10 The operator: "The ghosting is gone. Let's make the hero shot a hold a
  little longer after the pullback. Have it hold the scene for 5 seconds after the pullback
  finishes." The hold grows from 38 to 140 frames (Decision log 18:15); the arrival frame,
  the hold and the time in full before the fade read back headless (hero frame 166, timeline
  959; 5.83 s held, 5.03 s before the fade). The rain recording, 45 s, now loops (Decision
  log 18:15); the looped layer measured (`.tmp/T11/loop_probe.mjs`): 45.75 s, the second pass
  the file's own start (difference 1.2e-7), no dip in level and no step at the loop point
  (0.009 against up to 0.107 in the rain before it).
- [x] 2026-12-14 18:37 The 102 new frames of the hold rendered in 920 s (the hero's first 204
  frames are unchanged and kept); the second film kept as `.tmp/T11/showcase_v3.mp4`.
- [x] 2026-12-14 18:40 Sound bed made again for 45.75 s (-19.1 LUFS, -5.0 dBTP); film
  assembled; `check` 9/9 (below). The film's change from frame to frame falls to the rain's
  0.007 by frame 957, stays there through the hold with no step where the two renders meet
  (frames 996 to 997: 0.0085, 0.0071), and rises a little in the fade from frame 1080.
  Looked at: the arrival, both sides of 996/997, the middle and end of the hold, and the fade.

Failed repairs to any behaviour: 1 (the café→hero dissolve's double image; this is the
second repair).

## 9. Surprises and discoveries

- The clip-plane sample points of `tests/shots` sample the opposite wall at heights 0, 2, 4,
  8, 12 and 16 m. A camera behind the wall that tilts up meets the wall at the top of its
  frame between two of those heights: at the end of the holograms tilt (pitch 21 degrees up)
  the wall at 5.6 m lay 8.13 m deep against a clip start of 7.91 and showed as a dark wedge.
  The showcase samples the wall every 0.2 m up to 24 m. The still cameras do not tilt that
  far, and `tests/shots` passes for them; it would not catch a tilted camera.
- "Rain in the Gutter Loop" (CC0, the subagent's first choice) carries steady tones at 369,
  521 and 926 Hz, 9 to 14 dB over the noise around them (averaged spectrum,
  `.tmp/T11/tones.py`), likely the gutter ringing. Replaced by "Rain (loopable)" file 3
  (CC0), which has none; the mix then has no tone more than 8 dB over its neighbourhood.
- The first film passed all nine checks, yet its café→hero dissolve showed NEKO NOIR twice,
  one sign about 100 px above the other at 1080p, because the two shots framed it from different
  heights. The checks only ask that a dissolve differ from its neighbours; it took looking
  at the frames to see it.
- In the hero shot the mean luma dips by about 2.3 of 255 on alternate frames for a third of
  a second (frames 119 to 127 of the first render). That is the left street lamp sputtering
  (`street/wires.py`, `sputter=True`), scene animation the release loop has too, not noise.
- Both fog volumes (`atmos.haze`, `atmos.ground_fog`) end at y -17. The pull-back leaves them
  at its frame 108 or so; the hero still stands outside them, and Cycles renders the fog
  from there as before (AGENTS.md, "Observed by T08"). `--check` lists them as near the
  camera for that reason.
- The 12:45 repair matched the two shots at one frame only, the dissolve's middle, where
  the pull-back began. In the second half of the dissolve the café picture was still on
  screen (44% falling to 4%) while the pull-back moved away from it: at frames 809 to 812,
  with the café at 20 to 30%, the two pictures were 6 to 10 px apart at 960 wide (12 to 20
  px at 1080p). That is what showed on a large TV. It was not a repeated frame: the film's
  change from frame to frame rises smoothly from 0.006 to 0.04 through the dissolve, with
  no step near zero. The 13:17 look saw "a faint ghost only in its last few frames" and
  let it pass; it should have been measured then.

## 10. Decision log

| When | Decision | Why |
|---|---|---|
| 09:10 | The shot order alley, street, holograms, roof, stairway, café, hero | From the ground up to the roof and down again, the café last so its shot leads straight into the pull-back that starts at its window |
| 09:10 | 6.5 s a shot, the hero 8 s, 1 s dissolves | Inside the 5 to 8 s asked for, counted with or without the dissolves (each shot is on screen alone for 4.5 to 6.5 s) |
| 09:10 | Moves posed per frame in Python, not keyframed | Nothing written into the file, and the clip start can follow the pose |
| 09:10 | The still's own framing half way through each move | "Take each of these stills": each shot passes through its still; the hero lands on it exactly |
| 09:19 | Clip start from far-side samples every 0.2 m in height | The wedge (Surprises) |
| 09:19 | The pull-back starts at (-3.0, -6.2, 2.3) aiming at (-3.95, 0, 2.4) | From (-3.2, -5.4, 2.0) NEKO NOIR was cut by the frame's top |
| 09:25 | 32 samples, denoised (the loop used 64) | At 1080p, 32 against 64: PSNR 38.8 to 40.6 dB and SSIM 0.972 to 0.977 on three frames, no difference seen at 1:1 on two crops; temporal noise (mean second difference over 10 moving frames) 0.00837 against 0.00805, 4% more, most of it rain. 10.7 s a frame against 18: about 3.4 hours instead of 5.6 |
| 09:30 | Sounds: rain CC0 (OpenGameArt), traffic CC0 (Commons), restaurant public domain (Commons) | No attribution needed with any of them, so the film and the files can be passed on as they are; CC BY candidates were kept as fallbacks, share-alike, non-commercial and login-only sources rejected |
| 09:30 | The traffic recording cut to 60 s (seconds 20 to 80) | The 30-minute original is 91 MB; the subagent's level measure found 3 to 4 passing-car-like events and no level more than 13 dB over the median in that minute |
| 09:31 | The café murmur low-passed at 1.6 kHz and given a level per shot | The shop is heard from the street through glass; loudest on the café and the start of the pull-back, faint on the roof |
| 09:31 | Loudness -19 LUFS, true peak at most -1 dBTP | A quiet ambience for a phone or a desktop, not a loud one; no music, so no reason to push it |
| 12:45 | The pull-back starts from the café shot's pose at the middle of their dissolve (timeline frame 805), holds there for the dissolve's first 12 frames, travels 144 frames and holds 36 (replaces the 09:19 start) | In the first film the café→hero dissolve showed two NEKO NOIR signs, one above the other, for most of a second (Surprises). Starting from the café's own pose makes that dissolve a match; the café orbit moves 0.4 degrees either side of the middle, about 10 px. Only the hero shot was rendered again |
| 16:55 | The hero shot opens on the café shot's last 24 poses, frame for frame, and pulls back only after their dissolve; 204 frames (24 + 144 of travel + 36 held), the film 41.5 s. While the pull-back gathers speed the café orbit runs on and slows to a stop (time constant 24 frames). The pull-back's easing is unchanged (replaces 12:45) | Two renders of the same pose at the same scene frame are the same picture (frame 805 of both: difference 0.0000), so the dissolve can show no double image at all. The travel keeps its 6 s, so the pull-back moves as it did in the film the operator watched; the 0.5 s more needs the sound bed made again for the new length. The coast keeps the orbit's turn from stopping dead at the join |
| 18:15 | The hero shot holds 138 frames after its last travelling frame (306 frames in all, the film 45.75 s): with the frame it arrives on, 140 frames on the hero still, 5.03 s in full before the film's 0.8 s fade-out | The operator asked for the scene held 5 s after the pull-back finishes; counting the fade-out into the 5 s would have left 4.2 s in full. The poses of the first 204 frames do not change, so only the hold is rendered |
| 18:15 | The rain layer loops (`-stream_loop -1`), still entered 1 s in | The recording is 45 s, the film 45.75 s from 1 s in. It is made to loop and its level is flat from end to end (-26 to -27 dB RMS in 0.1 s windows at both ends); started at 0 s it would still be 0.75 s short |

## 11. Outcomes and retrospective

`showcase/cyberpunk_building_showcase.mp4`: 45.75 s, 1920x1080 at 24 fps, 75,582,219 bytes;
seven shots in the order of the table in section 5, joined by 1 s dissolves, ending held on
the hero; one continuous sound bed of rain, traffic and the café's murmur, credited in
`showcase/audio/CREDITS.md`. The operator listened and found the sound good (2026-12-14).
The film is not tracked (ignored in `.gitignore`); the README and BUILD.md do not mention
it, by the operator's direction.

`node showcase/showcase.mjs check showcase/cyberpunk_building_showcase.mp4`, 18:40 (the fourth
film: the second repair of the café→hero dissolve, which the operator saw gone, and the
hero held 5 s):

```
PASS video: h264 High 1920x1080 yuv420p 24 fps, bt709/bt709/bt709
PASS frames: 1098 frames, the timeline has 1098 (45.75 s)
PASS audio: aac 48000 Hz 2 ch, 45.75 s
PASS faststart: moov before mdat
PASS loudness: -19.3 LUFS (target -19), true peak -5 dBTP (ceiling -1)
PASS sound-continuous: no silence of 0.3 s or more between the fades
PASS shots-lit: alley 0.208/0.82, street 0.150/0.64, holograms 0.139/0.69, roof 0.103/0.65, stairway 0.147/0.64, cafe 0.198/0.80, hero 0.120/0.65
PASS shots-differ: 0.129, 0.134, 0.117, 0.130, 0.151, 0.157
PASS dissolves: mid-dissolve vs nearer shot 0.084, 0.078, 0.074, 0.079, 0.087, 0.063
CHECK PASS 9/9
```

Not verified here: playback on a phone; any player but ffmpeg's own decoder. The sound by
ear is the operator's check, reported good. The scene, the stills, the loop and the release files are unchanged;
`.gitattributes` (RUN's) gained `*.ogg`, `*.flac`, `*.wav` and `*.mp3` as binary.

What worked: posing the camera per frame in Python, with the clip start following the pose,
kept the released file untouched and made a re-render of one shot cheap. What the checks
missed: a dissolve between two framings of the same subject, twice. The first repair was
checked at the dissolve's middle only, where it matched by construction; the double image
was in the frames either side. Next time, measure every frame of a dissolve between two
moving cameras (the two renders against each other, `.tmp/T11/dissolve_probe.mjs`), not only
its middle, and do not let "a faint ghost" pass a look unmeasured. Where two shots share a
subject, join them on identical poses instead of a dissolve between two moves.
