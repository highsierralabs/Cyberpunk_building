// Render the stills: node tools/render-stills.mjs [--blend FILE] [--shot a[,b]] [--res WxH]
//   [--samples N] [--out DIR] [--format jpg|png]
//
// Renders every still camera (cpb_shot, cpb_kind "still") of a built .blend, or the named
// ones, each at its own resolution and samples (custom properties cpb_res, cpb_samples)
// unless --res or --samples overrides them, to DIR/<shot>.jpg (JPEG quality 95) or .png.
// The file is opened without allowing scripts, as the operator would. Defaults: --blend
// build/cyberpunk_building.blend (run `node scripts/build.mjs` first), --out renders/stills.
import { existsSync } from 'node:fs';
import { blenderScript, parseArgs, secs, tail } from '../scripts/lib/blender.mjs';
import { argPath, repoPath } from './lib.mjs';

const o = parseArgs(process.argv.slice(2), ['--blend', '--shot', '--res', '--samples', '--out', '--format']);
const blend = o.blend ? argPath(o.blend) : repoPath('build', 'cyberpunk_building.blend');
const out = o.out ? argPath(o.out) : repoPath('renders', 'stills');
if (!existsSync(blend)) {
  console.log(`[render-stills] no ${blend}: build it first (node scripts/build.mjs)`);
  process.exit(2);
}
const args = ['--out', out, '--format', o.format ?? 'jpg'];
if (o.shot) args.push('--shots', o.shot);
if (o.res) args.push('--res', o.res);
if (o.samples) args.push('--samples', o.samples);
const r = await blenderScript(repoPath('tools', 'render_shots.py'), args, { blend, noScripts: true, prefix: '[render-stills] ' });
if (r.code !== 0) {
  console.log(tail(r.out, 15));
  console.log(`[render-stills] FAILED after ${secs(r.ms)}`);
  process.exit(1);
}
console.log(`[render-stills] done in ${secs(r.ms)} -> ${out}`);
