// The release check: node tools/release-check.mjs <dir> [--frames DIR]
//
// Reads the release files in <dir> (AGENTS.md §5a's names) and reports four cases
// (architecture.md §6):
//   release-file   cyberpunk_building.blend opens in a fresh Blender without allowing
//                  scripts; every image packed with pixels, no external path or library, no
//                  driver that needs Python; every shot camera the source names is there;
//                  the scene camera is the hero and the scene renders 3840x2160 at 100%;
//                  at most 60 MB.
//   release-stills stills/<shot>.jpg: six to eight, each still the source names present and
//                  no other, the hero 3840x2160, each at most 12 MB, none too dark (luma mean
//                  and p99 at 480x270 at least STILL_MEAN_MIN and STILL_P99_MIN), all
//                  different (compared at 480x270, the gate's threshold).
//   release-loop   cyberpunk_building_loop.mp4 (ffprobe): exactly 288 decoded frames (one
//                  loop: frame 289 is frame 1 again), 10 to 15 s, 1920x1080, 24 fps, H.264,
//                  yuv420p, no audio, at most 60 MB; and the seam on the rendered frames 1,
//                  145 and 289 when they are kept (--frames DIR, else <dir>/frames, else
//                  renders/release_frames); if none are found it says so. The seam of the
//                  video itself is held by the frame count (no repeated frame at the wrap).
//                  The video is decoded too (frames 1 and 145 at 480x270): frame 145 must
//                  differ from frame 1 by at least MID_MIN, so a frozen video fails.
//   release-phone  cyberpunk_building_loop_phone.mp4: H.264 Main, level at most 4.1,
//                  yuv420p, faststart (moov before mdat), exactly 1440 decoded frames (five
//                  loops) and 60 s within half a frame, 1920x1080 at 24 fps, no audio, at most
//                  50 MB. Decoded at 480x270: the first frame of each of the five passes
//                  matches frame 1 within PASS_MATCH_MAX and the middle frame of each pass
//                  differs from frame 1 by at least MID_MIN, so a copy that freezes or slips
//                  after its first pass fails.
// Prints each case. Under the evidence runner (GCG_RUN_ID and GCG_RESULT set) writes the
// four cases in the gcg-result/1 form. Exits 1 on a fail; outside the runner also on a skip
// (a case that could not run).
import { existsSync, readdirSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { blenderScript, findBlender, parseArgs, run } from '../scripts/lib/blender.mjs';
import {
  DIFFERENT_MEAN, MID_MIN, STILL_MEAN_MIN, STILL_P99_MIN, argPath, countFrames, fps, haveFfmpeg, isFaststart, lumaStats,
  meanAbsDiff, pixels, probe, repoPath, runnerResultFile, seamOf, sh, videoFrames, writeResult,
} from './lib.mjs';

const resultFile = runnerResultFile();
const o = parseArgs(process.argv.slice(2), ['--frames']);
if (!o._[0]) {
  console.log('usage: node tools/release-check.mjs <dir> [--frames DIR]');
  process.exit(2);
}
const dir = argPath(o._[0]);
const MB = 1e6;
const LIMITS = { blend: 60 * MB, still: 12 * MB, loop: 60 * MB, phone: 50 * MB };
const HERO = [3840, 2160];
const STILLS = [6, 8];
const LOOP_S = [10, 15];
const LOOP_FRAMES = 288;
const PHONE_LOOPS = 5;
const PHONE_S = 60;
const FPS = 24;
const PHONE_TOL_S = 0.5 / FPS;
// planted-fault run 2026-12-13: a loop encoded with 289 frames (frame 1 shown twice at each
// wrap) passed at 12.04 s, and its phone copy at 60.21 s inside the old 1 s tolerance
const CMP = [480, 270];
// The first frame of each phone pass against frame 1, decoded at 480x270 (review round 1,
// item 13): the encoder's noise measured 0.0036 to 0.0039 (T08's frames encoded by
// encode-loop, 2026-12-13); one frame later (frame 289 against 288) differs by 0.015. A pass
// that starts on another frame, or a frozen picture, lands above this.
const PASS_MATCH_MAX = 0.008;
const ffOk = haveFfmpeg();
let blender = null;
try { blender = findBlender(); } catch { blender = null; }

const cases = [];
function report(id, outcome, note, qualifications = []) {
  if (outcome === 'skip') qualifications = [note];
  cases.push({ id, outcome, note, qualifications });
  console.log(`[release-check] ${outcome.toUpperCase().padEnd(4)} ${id.padEnd(15)} ${note}`);
  if (outcome !== 'skip') for (const q of qualifications) console.log(`[release-check]      qualified: ${q}`);
}

// the shots the source names
let names = null;
let loopName = 'loop';
if (blender) {
  const r = await blenderScript(repoPath('tools', 'shot_names.py'), [], { echo: false });
  const m = r.out.match(/\[shots\] (\S+) loop=(\S+)/);
  if (m) { names = m[1].split(','); loopName = m[2]; }
}

// release-file
{
  const blend = join(dir, 'cyberpunk_building.blend');
  if (!blender) report('release-file', 'skip', 'Blender not found (stack.json, BLENDER)');
  else if (!existsSync(blend)) report('release-file', 'fail', `no ${blend}`);
  else {
    const r = await blenderScript(repoPath('tools', 'release_file_check.py'), [], { blend, noScripts: true, echo: false });
    const m = r.out.match(/\[release-file\] (\{.*\})/);
    if (!m) report('release-file', 'fail', `the file did not open or the check did not run (exit ${r.code})`);
    else {
      const f = JSON.parse(m[1]);
      const size = statSync(blend).size;
      const issues = [];
      if (f.autoexec_fail) issues.push('Blender blocked a script when the file opened');
      if (f.not_packed.length) issues.push(`images not packed: ${f.not_packed.join(', ')}`);
      if (f.no_pixels.length) issues.push(`images without pixels: ${f.no_pixels.join(', ')}`);
      if (f.external_paths) issues.push(`${f.external_paths} external paths`);
      if (f.libraries) issues.push(`${f.libraries} linked libraries`);
      if (f.python_drivers.length) issues.push(`drivers that need Python: ${f.python_drivers.join(', ')}`);
      if (f.missing_shots.length) issues.push(`shot cameras missing: ${f.missing_shots.join(', ')}`);
      if (size > LIMITS.blend) issues.push(`${(size / MB).toFixed(1)} MB > 60 MB`);
      // what Render gives in the opened file: the hero, at its size, at 100% (planted-fault run 2026-12-13)
      const rs = f.render ?? {};
      const renders = `renders ${rs.x}x${rs.y} at ${rs.percentage}%, ${rs.samples} samples`;
      if (f.scene_camera_shot !== 'hero') issues.push(`scene camera ${f.scene_camera} is not the hero`);
      if (rs.x !== HERO[0] || rs.y !== HERO[1] || rs.percentage !== 100) issues.push(`${renders}, not ${HERO.join('x')} at 100%`);
      if (issues.length) report('release-file', 'fail', issues.join('; '));
      else report('release-file', 'pass', `opens without scripts; ${f.images} images packed; cameras ${f.shots.join(', ')}; `
        + `scene camera ${f.scene_camera} (hero), ${renders}; ${(size / MB).toFixed(1)} MB`);
    }
  }
}

// release-stills
{
  const sdir = join(dir, 'stills');
  if (!ffOk) report('release-stills', 'skip', 'ffmpeg or ffprobe not found on PATH');
  else if (!names) report('release-stills', 'skip', 'the shot names could not be read from the source (Blender not found or failed)');
  else if (!existsSync(sdir)) report('release-stills', 'fail', `no folder ${sdir}`);
  else {
    const jpgs = readdirSync(sdir).filter((f) => /\.jpe?g$/i.test(f)).sort();
    const have = jpgs.map((f) => f.replace(/\.jpe?g$/i, ''));
    const issues = [];
    if (jpgs.length < STILLS[0] || jpgs.length > STILLS[1]) issues.push(`${jpgs.length} stills, not ${STILLS[0]} to ${STILLS[1]}`);
    const missing = names.filter((n) => !have.includes(n));
    const extra = have.filter((n) => !names.includes(n));
    if (missing.length) issues.push(`missing: ${missing.join(', ')}`);
    if (extra.length) issues.push(`not a shot: ${extra.join(', ')}`);
    const pics = {};
    const sizes = [];
    let darkest = Infinity;
    let darkestP99 = Infinity;
    for (const f of jpgs) {
      const p = join(sdir, f);
      const n = f.replace(/\.jpe?g$/i, '');
      const st = probe(p)?.streams?.[0];
      if (!st) { issues.push(`${f} does not read as a picture`); continue; }
      sizes.push(`${n} ${st.width}x${st.height}`);
      if (n === 'hero' && (st.width !== HERO[0] || st.height !== HERO[1])) issues.push(`hero is ${st.width}x${st.height}, not ${HERO.join('x')}`);
      const bytes = statSync(p).size;
      if (bytes > LIMITS.still) issues.push(`${f} is ${(bytes / MB).toFixed(1)} MB > 12 MB`);
      const px = pixels(p, { w: CMP[0], h: CMP[1] });
      const l = lumaStats(px);
      if (l.mean < STILL_MEAN_MIN || l.p99 < STILL_P99_MIN) {
        issues.push(`${f} is too dark (luma mean ${l.mean.toFixed(4)}, p99 ${l.p99.toFixed(3)}; at least ${STILL_MEAN_MIN} and ${STILL_P99_MIN})`);
      }
      darkest = Math.min(darkest, l.mean);
      darkestP99 = Math.min(darkestP99, l.p99);
      pics[n] = px;
    }
    const keys = Object.keys(pics);
    let minDiff = Infinity;
    for (let i = 0; i < keys.length; i++) {
      for (let j = i + 1; j < keys.length; j++) {
        const d = meanAbsDiff(pics[keys[i]], pics[keys[j]]);
        minDiff = Math.min(minDiff, d);
        if (d < DIFFERENT_MEAN) issues.push(`${keys[i]} and ${keys[j]} are the same picture (${d.toFixed(4)})`);
      }
    }
    if (issues.length) report('release-stills', 'fail', issues.join('; '));
    else report('release-stills', 'pass', `${jpgs.length} stills (${sizes.join(', ')}); none too dark (lowest luma mean `
      + `${darkest.toFixed(3)}, lowest p99 ${darkestP99.toFixed(3)}; floors ${STILL_MEAN_MIN}, ${STILL_P99_MIN}); least difference ${minDiff.toFixed(3)}`);
  }
}

function videoFacts(file) {
  const p = probe(file);
  if (!p) return null;
  const v = p.streams.find((s) => s.codec_type === 'video');
  const a = p.streams.filter((s) => s.codec_type === 'audio');
  return { v, audio: a.length, duration: Number(p.format?.duration ?? v?.duration ?? 0), size: statSync(file).size };
}

// release-loop
{
  const file = join(dir, 'cyberpunk_building_loop.mp4');
  if (!ffOk) report('release-loop', 'skip', 'ffmpeg or ffprobe not found on PATH');
  else if (!existsSync(file)) report('release-loop', 'fail', `no ${file}`);
  else {
    const f = videoFacts(file);
    const issues = [];
    const quals = [];
    if (!f?.v) issues.push('no video stream');
    else {
      if (f.duration < LOOP_S[0] || f.duration > LOOP_S[1]) issues.push(`${f.duration.toFixed(2)} s, not ${LOOP_S[0]} to ${LOOP_S[1]}`);
      if (f.v.width !== 1920 || f.v.height !== 1080) issues.push(`${f.v.width}x${f.v.height}, not 1920x1080`);
      if (Math.abs(fps(f.v) - FPS) > 1e-6) issues.push(`${f.v.r_frame_rate} fps, not ${FPS}`);
      if (f.v.codec_name !== 'h264') issues.push(`codec ${f.v.codec_name}, not h264`);
      if (f.v.pix_fmt !== 'yuv420p') issues.push(`pixel format ${f.v.pix_fmt}, not yuv420p`);
      if (f.audio) issues.push(`${f.audio} audio streams`);
      if (f.size > LIMITS.loop) issues.push(`${(f.size / MB).toFixed(1)} MB > 60 MB`);
      f.frames = countFrames(file);
      if (f.frames !== LOOP_FRAMES) issues.push(`${f.frames} decoded frames, not ${LOOP_FRAMES} (one loop)`);
      // the video itself moves: decoded frame 145 against frame 1
      try {
        const [a, m] = videoFrames(file, [0, LOOP_FRAMES / 2], { w: CMP[0], h: CMP[1] });
        f.move = meanAbsDiff(a, m);
        if (f.move < MID_MIN) issues.push(`decoded frame ${LOOP_FRAMES / 2 + 1} differs from frame 1 by only ${f.move.toFixed(4)} < ${MID_MIN} (a frozen video)`);
      } catch (e) {
        issues.push(`frames 1 and ${LOOP_FRAMES / 2 + 1} could not be decoded: ${e.message}`);
      }
    }
    const tried = [o.frames ? argPath(o.frames) : null, join(dir, 'frames'), repoPath('renders', 'release_frames')].filter(Boolean);
    let seam = null;
    let seamDir = null;
    for (const d of tried) {
      seam = seamOf(d);
      if (seam) { seamDir = d; break; }
    }
    if (seam && !seam.ok) issues.push(`seam: ${seam.note}`);
    if (!seam) quals.push(`seam not measured: frames 1, 145 and 289 not found in ${tried.join(' or ')}; only the video's encoding was read`);
    else if (seam.w !== 1920 || seam.h !== 1080) quals.push(`seam measured on ${seam.w}x${seam.h} frames, not the release's 1080p`);
    const facts = f?.v ? `${f.frames} frames, ${f.duration.toFixed(2)} s, ${f.v.width}x${f.v.height}, ${f.v.r_frame_rate} fps, ${f.v.codec_name} ${f.v.pix_fmt}, ${(f.size / MB).toFixed(1)} MB`
      + `${f.move !== undefined ? `; decoded frame 145 vs 1: ${f.move.toFixed(4)} (at least ${MID_MIN})` : ''}` : '';
    if (issues.length) report('release-loop', 'fail', issues.join('; '));
    else report('release-loop', 'pass', `${facts}${seam ? `; ${seam.note} (${seamDir})` : ''}`, quals);
  }
}

// release-phone
{
  const file = join(dir, 'cyberpunk_building_loop_phone.mp4');
  if (!ffOk) report('release-phone', 'skip', 'ffmpeg or ffprobe not found on PATH');
  else if (!existsSync(file)) report('release-phone', 'fail', `no ${file}`);
  else {
    const f = videoFacts(file);
    const issues = [];
    if (!f?.v) issues.push('no video stream');
    else {
      if (f.v.codec_name !== 'h264') issues.push(`codec ${f.v.codec_name}, not h264`);
      if (f.v.profile !== 'Main') issues.push(`profile ${f.v.profile}, not Main`);
      if (!(Number(f.v.level) > 0 && Number(f.v.level) <= 41)) issues.push(`level ${f.v.level}, not at most 4.1`);
      if (f.v.pix_fmt !== 'yuv420p') issues.push(`pixel format ${f.v.pix_fmt}, not yuv420p`);
      if (!isFaststart(file)) issues.push('not faststart (moov after mdat)');
      f.frames = countFrames(file);
      if (f.frames !== LOOP_FRAMES * PHONE_LOOPS) issues.push(`${f.frames} decoded frames, not ${LOOP_FRAMES * PHONE_LOOPS} (five loops)`);
      if (Math.abs(f.duration - PHONE_S) > PHONE_TOL_S) issues.push(`${f.duration.toFixed(3)} s, not ${PHONE_S} s within half a frame (five loops)`);
      if (f.v.width !== 1920 || f.v.height !== 1080) issues.push(`${f.v.width}x${f.v.height}, not 1920x1080`);
      if (Math.abs(fps(f.v) - FPS) > 1e-6) issues.push(`${f.v.r_frame_rate} fps, not ${FPS}`);
      if (f.audio) issues.push(`${f.audio} audio streams`);
      if (f.size > LIMITS.phone) issues.push(`${(f.size / MB).toFixed(1)} MB > 50 MB`);
      // the five passes play: each starts on frame 1 and moves by its middle
      const idx = [];
      for (let k = 0; k < PHONE_LOOPS; k++) idx.push(k * LOOP_FRAMES, k * LOOP_FRAMES + LOOP_FRAMES / 2);
      try {
        const fr = videoFrames(file, idx, { w: CMP[0], h: CMP[1] });
        f.firsts = [];
        f.middles = [];
        for (let k = 0; k < PHONE_LOOPS; k++) {
          const first = meanAbsDiff(fr[0], fr[2 * k]);
          const mid = meanAbsDiff(fr[0], fr[2 * k + 1]);
          f.firsts.push(first);
          f.middles.push(mid);
          if (first > PASS_MATCH_MAX) issues.push(`pass ${k + 1} starts on a frame ${first.toFixed(4)} from frame 1 (more than ${PASS_MATCH_MAX})`);
          if (mid < MID_MIN) issues.push(`pass ${k + 1}'s middle frame differs from frame 1 by only ${mid.toFixed(4)} < ${MID_MIN} (frozen)`);
        }
      } catch (e) {
        issues.push(`the passes' first and middle frames could not be decoded: ${e.message}`);
      }
    }
    if (issues.length) report('release-phone', 'fail', issues.join('; '));
    else report('release-phone', 'pass', `H.264 ${f.v.profile} level ${(Number(f.v.level) / 10).toFixed(1)}, ${f.v.pix_fmt}, faststart, `
      + `${f.frames} frames, ${f.duration.toFixed(2)} s, ${f.v.width}x${f.v.height} ${f.v.r_frame_rate} fps, no audio, ${(f.size / MB).toFixed(1)} MB; `
      + `decoded passes: first frames within ${Math.max(...f.firsts).toFixed(4)} of frame 1 (at most ${PASS_MATCH_MAX}), `
      + `middles at least ${Math.min(...f.middles).toFixed(4)} from it (at least ${MID_MIN})`);
  }
}

const nFail = cases.filter((c) => c.outcome === 'fail').length;
const nSkip = cases.filter((c) => c.outcome === 'skip').length;
console.log(`[release-check] ${nFail ? 'FAIL' : (nSkip ? 'INCOMPLETE' : 'PASS')}: ${cases.length - nFail - nSkip} pass, ${nFail} fail, ${nSkip} skip`);

if (resultFile) {
  let blenderVersion = 'not found';
  if (blender) {
    const v = await run(blender, ['-b', '--factory-startup', '--version'], { echo: false });
    blenderVersion = v.out.match(/Blender (\d+\.\d+\.\d+)/)?.[1] ?? 'unknown';
  }
  const ff = ffOk ? (sh('ffmpeg', ['-version']).out.toString().match(/ffmpeg version (\d+(?:\.\d+)*)/)?.[1] ?? 'unknown') : 'not found';
  writeResult(resultFile, { blender: blenderVersion, ffmpeg: ff, platform: process.platform, node: process.version, mode: 'release' }, cases);
}
process.exit(nFail || (nSkip && !resultFile) ? 1 : 0);
