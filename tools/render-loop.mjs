// Render loop frames: node tools/render-loop.mjs [--blend FILE] [--frames a-b] [--res WxH]
//   [--samples N] [--out DIR]
//
// Renders the loop camera (cpb_shot "loop") of a built .blend at frames a..b (default
// 1-288; ask for 1-289 to keep the frame the seam is measured on) as DIR/frame_NNNN.png, at
// the camera's own resolution and samples unless --res or --samples overrides them. One
// Blender process renders every frame, with persistent data. Defaults: --blend
// build/cyberpunk_building.blend, --out renders/loop.
import { existsSync } from 'node:fs';
import { blenderScript, parseArgs, secs, tail } from '../scripts/lib/blender.mjs';
import { argPath, frameRange, repoPath } from './lib.mjs';

const o = parseArgs(process.argv.slice(2), ['--blend', '--frames', '--res', '--samples', '--out']);
const blend = o.blend ? argPath(o.blend) : repoPath('build', 'cyberpunk_building.blend');
const out = o.out ? argPath(o.out) : repoPath('renders', 'loop');
if (!existsSync(blend)) {
  console.log(`[render-loop] no ${blend}: build it first (node scripts/build.mjs)`);
  process.exit(2);
}
const [a, b] = frameRange(o.frames);
const args = ['--loop', '--out', out, '--frames', `${a}-${b}`];
if (o.res) args.push('--res', o.res);
if (o.samples) args.push('--samples', o.samples);
const quiet = b - a > 12;
const r = await blenderScript(repoPath('tools', 'render_shots.py'), args, {
  blend, noScripts: true, prefix: '[render-loop] ', echo: quiet ? false : true,
});
const summary = r.out.split(/\r?\n/).filter((l) => l.startsWith('[render] loop frames') || l.startsWith('[render] device') || l.startsWith('[render] CPU'));
if (quiet) for (const l of summary) console.log('[render-loop] ' + l);
if (r.code !== 0) {
  console.log(tail(r.out, 15));
  console.log(`[render-loop] FAILED after ${secs(r.ms)}`);
  process.exit(1);
}
console.log(`[render-loop] done in ${secs(r.ms)} -> ${out}`);
