// Encode the loop: node tools/encode-loop.mjs [--frames DIR] [--out FILE] [--phone FILE]
//   [--count N] [--crf N] [--fps N]
//
// From DIR/frame_0001.png .. frame_<N>.png (N = 288, one loop; a frame 289 beside them is
// left out, it is frame 1 again):
//   --out   the loop: H.264, yuv420p, 24 fps, no audio, +faststart (architecture.md §5:
//           at most 60 MB), default renders/cyberpunk_building_loop.mp4;
//   --phone the phone copy (R10): the same frames played five times in a row (60 s), H.264
//           Main profile, level 4.1, yuv420p, +faststart, no audio, its rate held so the
//           file stays under 50 MB; default renders/cyberpunk_building_loop_phone.mp4.
// Either can be turned off with --out none or --phone none. Both are encoded from the PNG
// frames (the phone copy is not a re-encode of the loop file), the five passes joined by the
// concat filter. Both convert RGB to YUV with the BT.709 matrix and say so in the stream
// (a player that is not told assumes BT.709 for HD, while ffmpeg converts with BT.601 by
// default), with a keyframe every two seconds (the stranger's pass, 2026-12-13, found the
// loop file with two keyframes in 288 frames and an untagged matrix). An encode fails when
// ffmpeg prints any diagnostic (it exits 0 after a PNG it could not decode, with a frame lost
// or repeated) and unless ffprobe decodes exactly the expected frames from the written file.
import { existsSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { parseArgs, secs } from '../scripts/lib/blender.mjs';
import { argPath, countFrames, haveFfmpeg, repoPath, sh } from './lib.mjs';

const o = parseArgs(process.argv.slice(2), ['--frames', '--out', '--phone', '--count', '--crf', '--fps']);
const frames = o.frames ? argPath(o.frames) : repoPath('renders', 'loop');
const count = Number(o.count ?? 288);
const rate = Number(o.fps ?? 24);
const crf = String(o.crf ?? 16);
const outFile = o.out === 'none' ? null : (o.out ? argPath(o.out) : repoPath('renders', 'cyberpunk_building_loop.mp4'));
const phoneFile = o.phone === 'none' ? null : (o.phone ? argPath(o.phone) : repoPath('renders', 'cyberpunk_building_loop_phone.mp4'));
const PHONE_LOOPS = 5;

if (!haveFfmpeg()) {
  console.log('[encode] ffmpeg or ffprobe not found on PATH');
  process.exit(2);
}
const missing = [];
for (let f = 1; f <= count; f++) {
  const p = join(frames, `frame_${String(f).padStart(4, '0')}.png`);
  if (!existsSync(p)) missing.push(f);
}
if (missing.length) {
  console.log(`[encode] ${missing.length} of ${count} frames missing in ${frames} (first: ${missing[0]})`);
  process.exit(1);
}
// One pass over frames 1..count: -t stops the image sequence before frame count + 1 (frame
// 289, which is frame 1 again, is left out).
const input = ['-framerate', String(rate), '-t', String(count / rate), '-start_number', '1', '-i', join(frames, 'frame_%04d.png')];

function encode(label, file, extra, loops = 1) {
  const t0 = Date.now();
  // Several loops: the same sequence given as `loops` inputs joined by the concat filter.
  // (`-stream_loop` on an image sequence was observed to drop a frame at the second and each
  // later wrap, so each repeat started one frame earlier: a skip at the seam.)
  const inputs = [];
  for (let i = 0; i < loops; i++) inputs.push(...input);
  // setparams: the PNGs carry an sRGB transfer tag, which would otherwise pass through.
  const toYuv = 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,'
    + 'setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv';
  const join5 = loops > 1
    ? ['-filter_complex', `${Array.from({ length: loops }, (_, i) => `[${i}:v]`).join('')}concat=n=${loops}:v=1:a=0[c];[c]${toYuv}[v]`, '-map', '[v]']
    : ['-vf', toYuv];
  const args = ['-y', '-v', 'error', ...inputs, ...join5, '-frames:v', String(count * loops), '-an',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', String(rate), '-g', String(rate * 2),
    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', ...extra, '-movflags', '+faststart', file];
  const r = sh('ffmpeg', args);
  if (r.code !== 0) {
    console.log(`[encode] ${label} FAILED: ${r.err.trim().split('\n').slice(-3).join(' | ')}`);
    return false;
  }
  // -v error prints only errors: any line is a frame that did not decode cleanly
  const diag = r.err.trim().split(/\r?\n/).filter((l) => l.trim());
  if (diag.length) {
    console.log(`[encode] ${label} FAILED: ffmpeg exited 0 but printed ${diag.length} diagnostic line(s): `
      + `${diag.slice(0, 3).join(' | ')}${diag.length > 3 ? ' | ...' : ''}`);
    return false;
  }
  const want = count * loops;
  const got = countFrames(file);
  if (got !== want) {
    console.log(`[encode] ${label} FAILED: ffprobe decodes ${got ?? 'no'} frames from ${file}, not ${want}`);
    return false;
  }
  console.log(`[encode] ${label}: ${file} (${(statSync(file).size / 1e6).toFixed(2)} MB, ${got} frames decoded) in ${secs(Date.now() - t0)}`);
  return true;
}

let ok = true;
if (outFile) {
  ok = encode('loop', outFile, ['-preset', 'slow', '-crf', crf, '-maxrate', '30M', '-bufsize', '60M']) && ok;
}
if (phoneFile) {
  ok = encode('phone', phoneFile, ['-preset', 'slow', '-profile:v', 'main', '-level:v', '4.1', '-crf', '20',
    '-maxrate', '6M', '-bufsize', '12M'], PHONE_LOOPS) && ok;
}
process.exit(ok ? 0 : 1);
