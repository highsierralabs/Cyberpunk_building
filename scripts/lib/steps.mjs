// The members the gate and the per-task check share. Each returns
// {id, outcome: 'pass'|'fail'|'skip', note, ms, qualifications: [], ...extra}.
import { existsSync, readFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { ROOT, blenderScript, rel, run, secs, tail } from './blender.mjs';

export const MODULES = ['atmos', 'street', 'building', 'cafe', 'stairway', 'signs', 'figures', 'shots'];

function member(id, outcome, note, ms, extra = {}) {
  return { id, outcome, note, ms, qualifications: [], ...extra };
}

export async function plansCheck() {
  const r = await run(process.execPath, [join(ROOT, 'scripts', 'plans-check.mjs'), '--unowned'], { echo: false });
  const ok = r.code === 0;
  return member('plans-check', ok ? 'pass' : 'fail', ok ? 'every plan parses, every file has one owner' : tail(r.out, 8), r.ms);
}

export async function pyCompile(paths, id = 'py-compile') {
  const existing = paths.filter((p) => existsSync(p));
  const r = await blenderScript(join(ROOT, 'scripts', 'py_compile_all.py'), existing, { echo: false });
  const m = r.out.match(/\[compile\] (\d+) files, (\d+) errors/);
  const errs = r.out.split(/\r?\n/).filter((l) => l.startsWith('[compile] ERROR')).slice(0, 5).join('; ');
  const ok = r.code === 0 && m;
  return member(id, ok ? 'pass' : 'fail', m ? `${m[1]} files, ${m[2]} errors${errs ? ': ' + errs : ''}` : tail(r.out, 8), r.ms);
}

export async function unitTests(module, resultPath, extra = []) {
  const args = ['--result', resultPath, ...extra];
  if (module) args.push('--module', module);
  const r = await blenderScript(join(ROOT, 'tests', 'run_tests.py'), args, { echo: false });
  let res = { cases: [] };
  try { res = JSON.parse(readFileSync(resultPath, 'utf8')); } catch { /* reported below */ }
  const n = (o) => res.cases.filter((c) => c.outcome === o).length;
  const fails = res.cases.filter((c) => c.outcome === 'fail').map((c) => c.id);
  const ok = r.code === 0 && res.cases.length > 0;
  const note = res.cases.length
    ? `${n('pass')} passed, ${n('fail')} failed, ${n('skip')} skipped${fails.length ? ': ' + fails.slice(0, 5).join(', ') : ''}`
    : (r.code === 0 ? 'no tests found' : tail(r.out, 8));
  const out = member('unit-tests', ok ? 'pass' : (r.code === 0 ? 'skip' : 'fail'), note, r.ms);
  for (const c of res.cases.filter((c) => c.outcome === 'skip')) out.qualifications.push(`unit test ${c.id} skipped: ${c.note}`);
  if (!res.cases.length && r.code === 0) out.qualifications.push(`no unit tests for ${module ?? 'any module'}`);
  return out;
}

export async function build(outPath, args = []) {
  mkdirSync(join(outPath, '..'), { recursive: true });
  const r = await blenderScript(join(ROOT, 'src', 'build.py'), ['--out', outPath, ...args], { echo: false });
  const lines = r.out.split(/\r?\n/).filter((l) => l.startsWith('[build] '));
  const missing = [];
  const present = [];
  for (const l of lines) {
    const m = l.match(/^\[build\] (\w+): (not present|\d+ objects)/);
    if (m && MODULES.includes(m[1])) (m[2] === 'not present' ? missing : present).push(m[1]);
  }
  const ok = r.code === 0 && existsSync(outPath);
  const total = lines.find((l) => l.startsWith('[build] total')) ?? '';
  return member('build', ok ? 'pass' : 'fail', ok ? `${total.replace('[build] total: ', '')} -> ${rel(outPath)}` : tail(r.out, 12), r.ms,
    { present, missing, lines });
}

export async function sceneChecks(blend, resultPath, { module = 'all', outdir, ids } = {}) {
  const args = ['--result', resultPath, '--module', module, '--outdir', outdir ?? join(ROOT, '.tmp', 'checks')];
  if (ids) args.push('--ids', ids);
  const r = await blenderScript(join(ROOT, 'tests', 'checks', 'run_checks.py'), args, { blend, noScripts: true, echo: false });
  let res = null;
  try { res = JSON.parse(readFileSync(resultPath, 'utf8')); } catch { /* below */ }
  if (!res) return { ok: false, ms: r.ms, cases: [], device: 'unknown', error: tail(r.out, 15) };
  return { ok: r.code === 0, ms: r.ms, cases: res.cases, device: res.device, error: '' };
}

let PREFIX = '[gate]';
export function setPrefix(p) {
  PREFIX = p;
}

export function printMember(m, width = 16) {
  const tag = m.outcome.toUpperCase().padEnd(4);
  console.log(`${PREFIX} ${m.id.padEnd(width)} ${tag} ${secs(m.ms).padStart(7)}  ${m.note.split('\n')[0]}`);
  if (m.outcome === 'fail' && m.note.includes('\n')) for (const l of m.note.split('\n').slice(1)) console.log('         ' + l);
}

export function printCase(c) {
  console.log(`${PREFIX}   ${c.outcome.toUpperCase().padEnd(4)} ${c.id.padEnd(24)} ${c.note}`);
}
