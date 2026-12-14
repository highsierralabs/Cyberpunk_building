// Build the release into a folder: node tools/release-build.mjs <dir> [--frames-dir DIR]
//   [--still-res WxH] [--still-samples N] [--loop-res WxH] [--loop-samples N]
//   [--skip-build] [--skip-stills] [--skip-loop] [--resume]
//
// 1. builds the scene from the scripts into <dir>/cyberpunk_building.blend (images packed);
// 2. renders every still at its own settings to <dir>/stills/<shot>.jpg (JPEG quality 95);
// 3. renders the loop camera's frames 1..289 to --frames-dir (default renders/release_frames,
//    not tracked; 289 is kept for the seam), --resume keeps frames already there;
// 4. encodes <dir>/cyberpunk_building_loop.mp4 and <dir>/cyberpunk_building_loop_phone.mp4;
// 5. prints the seam measured on the frames and keeps frames 1, 145 and 289 in <dir>/frames/,
//    where release-check reads the seam.
// The file names are AGENTS.md §5a's. --still-* and --loop-* override the cameras' own
// settings, for a quick scratch release (a release at those settings is not the release).
// Then: node tools/release-check.mjs <dir>.
import { copyFileSync, existsSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { blenderScript, parseArgs, run, secs, tail } from '../scripts/lib/blender.mjs';
import { argPath, repoPath, seamOf } from './lib.mjs';

const o = parseArgs(process.argv.slice(2), ['--frames-dir', '--still-res', '--still-samples', '--loop-res', '--loop-samples'],
  ['--skip-build', '--skip-stills', '--skip-loop', '--resume']);
if (!o._[0]) {
  console.log('usage: node tools/release-build.mjs <dir> [--frames-dir DIR] [--still-res WxH] [--still-samples N] '
    + '[--loop-res WxH] [--loop-samples N] [--skip-build] [--skip-stills] [--skip-loop] [--resume]');
  process.exit(2);
}
const dir = argPath(o._[0]);
const frames = o['frames-dir'] ? argPath(o['frames-dir']) : repoPath('renders', 'release_frames');
const blend = join(dir, 'cyberpunk_building.blend');
mkdirSync(dir, { recursive: true });
const t0 = Date.now();
const step = (s) => console.log(`[release-build] ${s}`);
const fail = (s, r) => {
  if (r) console.log(tail(r.out, 15));
  step(`FAILED at ${s} after ${secs(Date.now() - t0)}`);
  process.exit(1);
};

if (!o['skip-build']) {
  const r = await blenderScript(repoPath('src', 'build.py'), ['--out', blend], { echo: false });
  if (r.code !== 0 || !existsSync(blend)) fail('build', r);
  const saved = r.out.split(/\r?\n/).find((l) => l.startsWith('[build] saved')) ?? '';
  step(`build: ${saved.replace('[build] ', '')} (${secs(r.ms)})`);
} else if (!existsSync(blend)) fail(`--skip-build: no ${blend}`);

if (!o['skip-stills']) {
  const args = ['--out', join(dir, 'stills'), '--format', 'jpg'];
  if (o['still-res']) args.push('--res', o['still-res']);
  if (o['still-samples']) args.push('--samples', o['still-samples']);
  const r = await blenderScript(repoPath('tools', 'render_shots.py'), args, { blend, noScripts: true, prefix: '[release-build] ' });
  if (r.code !== 0) fail('stills', r);
  step(`stills: ${secs(r.ms)}`);
}

if (!o['skip-loop']) {
  const args = ['--loop', '--out', frames, '--frames', '1-289'];
  if (o['loop-res']) args.push('--res', o['loop-res']);
  if (o['loop-samples']) args.push('--samples', o['loop-samples']);
  if (o.resume) args.push('--skip-existing', '1');
  const r = await blenderScript(repoPath('tools', 'render_shots.py'), args, { blend, noScripts: true, echo: false });
  const sum = r.out.split(/\r?\n/).find((l) => l.startsWith('[render] loop frames')) ?? '';
  if (r.code !== 0) fail('loop frames', r);
  step(`loop frames: ${sum.replace('[render] ', '')} -> ${frames}`);
  const e = await run(process.execPath, [repoPath('tools', 'encode-loop.mjs'), '--frames', frames,
    '--out', join(dir, 'cyberpunk_building_loop.mp4'), '--phone', join(dir, 'cyberpunk_building_loop_phone.mp4')], { echo: 'all' });
  if (e.code !== 0) fail('encode', e);
  const s = seamOf(frames);
  step(s ? `seam: ${s.ok ? 'PASS' : 'FAIL'}: ${s.note}` : 'seam: frames 1, 145, 289 not found');
  mkdirSync(join(dir, 'frames'), { recursive: true });
  for (const n of [1, 145, 289]) {
    const f = `frame_${String(n).padStart(4, '0')}.png`;
    copyFileSync(join(frames, f), join(dir, 'frames', f));
  }
  step(`frames 1, 145 and 289 kept beside the release in ${join(dir, 'frames')} (release-check measures the seam on them)`);
}
step(`done in ${secs(Date.now() - t0)} -> ${dir}`);
step(`next: node tools/release-check.mjs ${o._[0]}`);
