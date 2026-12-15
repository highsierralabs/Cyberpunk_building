// The showcase video (T11): seven slow camera moves through the stills, joined by dissolves,
// over a continuous bed of rain, light traffic and the coffee shop's murmur.
//
//   node showcase/showcase.mjs render [--samples N] [--res WxH] [--shots a,b] [--out DIR] [--blend FILE]
//       frames of every shot as PNG (default renders/showcase, 32 samples at 1920x1080);
//       resumes: frames already there are kept
//   node showcase/showcase.mjs audio [--out FILE]
//       the sound bed from showcase/audio (default showcase/out/ambience.wav)
//   node showcase/showcase.mjs assemble [--frames DIR] [--audio FILE] [--out FILE]
//       the film: dissolves, a fade in and out, H.264 and AAC (default
//       showcase/out/cyberpunk_building_showcase.mp4)
//   node showcase/showcase.mjs check [FILE]
//       the film's streams, length, loudness, continuity of sound and pictures
//
// The shots, their order and their lengths are in showcase/render_showcase.py, which writes
// them to <frames>/timeline.json; everything here reads that file.
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { findBlender, parseArgs } from '../scripts/lib/blender.mjs';
import {
  argPath, countFrames, fps, isFaststart, lumaStats, meanAbsDiff, probe, repoPath, sh, videoFrames,
} from '../tools/lib.mjs';

const [cmd, ...rest] = process.argv.slice(2);
const o = parseArgs(rest, ['--samples', '--res', '--shots', '--out', '--blend', '--frames', '--audio']);
const FRAMES = o.frames ? argPath(o.frames) : repoPath('renders', 'showcase');
const OUT_DIR = repoPath('showcase', 'out');
const AUDIO_DIR = repoPath('showcase', 'audio');
const FILM = repoPath('showcase', 'out', 'cyberpunk_building_showcase.mp4');

/** Loudness of the finished sound (integrated, LUFS) and its ceiling (true peak, dBTP). */
const TARGET_LUFS = -19;
const TRUE_PEAK_MAX = -1.0;
/** Fades of the film: in from black, out to black at the end (seconds). */
const FADE_IN = 1.0;
const FADE_OUT = 0.8;
const AUDIO_FADE_IN = 1.5;
const AUDIO_FADE_OUT = 1.7;

/** The three layers: a source, where to start in it, filters, and the loudness the layer
 *  sits at when its envelope is at 0 dB. The coffee shop is heard from the street through
 *  glass: low-passed. The rain recording (45 s, made to loop, level from end to end) is
 *  shorter than the film from its start, so it loops. */
const LAYERS = [
  { id: 'rain', file: 'rain-loopable-3.ogg', start: 1.0, filters: 'highpass=f=90', lufs: -24, loop: true },
  { id: 'traffic', file: 'urban-street-rainy-afternoon_20-80s.flac', start: 0.0, filters: 'highpass=f=60', lufs: -30 },
  { id: 'cafe', file: 'restaurant-ambience.ogg', start: 30.0, filters: 'highpass=f=150,lowpass=f=1600', lufs: -27 },
];
/** Each layer's level (dB) while a shot is on screen alone; a level changes across the
 *  dissolve into the next shot. A pair [a, b] moves from a to b while the shot plays. */
const LEVELS = {
  rain: { alley: 0, street: 0, holograms: 0, roof: 0, stairway: 0, cafe: 0, hero: 0 },
  traffic: { alley: -2, street: 2, holograms: 0, roof: -7, stairway: 0, cafe: -3, hero: [-3, 0] },
  cafe: { alley: -15, street: -8, holograms: -18, roof: -26, stairway: -11, cafe: 0, hero: [0, -12] },
};

function timeline() {
  const f = join(FRAMES, 'timeline.json');
  if (!existsSync(f)) {
    console.log(`[showcase] no ${f}: render first (node showcase/showcase.mjs render)`);
    process.exit(2);
  }
  const t = JSON.parse(readFileSync(f, 'utf8'));
  const last = t.shots[t.shots.length - 1];
  t.total = last.start + last.frames - 1;
  t.seconds = t.total / t.fps;
  return t;
}

function ffmpeg(args) {
  const r = sh('ffmpeg', ['-hide_banner', '-nostdin', ...args]);
  if (r.code !== 0) {
    console.log(r.err.trim().split('\n').slice(-12).join('\n'));
    throw new Error('ffmpeg failed');
  }
  return r.err;
}

/** Integrated loudness and true peak of a file's sound (whole, or `filters` applied;
 *  `loop` repeats the file). */
function loudness(file, { ss, t, filters, loop } = {}) {
  const args = [];
  if (loop) args.push('-stream_loop', '-1');
  if (ss !== undefined) args.push('-ss', String(ss));
  if (t !== undefined) args.push('-t', String(t));
  args.push('-i', file, '-af', [filters, 'ebur128=framelog=quiet:peak=true'].filter(Boolean).join(','), '-f', 'null', '-');
  const err = ffmpeg(args);
  const sum = err.slice(err.lastIndexOf('Summary:'));
  const I = Number.parseFloat(/I:\s+(-?[\d.]+) LUFS/.exec(sum)?.[1]);
  const tp = Number.parseFloat(/True peak:\s+Peak:\s+(-?[\d.]+|-inf) dBFS/.exec(sum)?.[1]);
  return { I, tp };
}

/** Piecewise-linear dB envelope as an ffmpeg volume expression (gain, of t in seconds). */
function envelopeExpr(points) {
  let e = String(points[points.length - 1][1]);
  for (let i = points.length - 2; i >= 0; i--) {
    const [t0, d0] = points[i];
    const [t1, d1] = points[i + 1];
    const seg = t1 > t0 ? `${d0}+(${d1 - d0})*(t-${t0})/${(t1 - t0).toFixed(4)}` : `${d1}`;
    e = `if(lt(t,${t1.toFixed(4)}),${seg},${e})`;
  }
  return `pow(10,(${e})/20)`;
}

/** The envelope points of a layer over the timeline: held while a shot plays alone,
 *  ramped across each dissolve. */
function envelope(levels, tl) {
  const pts = [];
  const D = tl.dissolve / tl.fps;
  tl.shots.forEach((s, k) => {
    const a = (s.start - 1) / tl.fps + (k > 0 ? D : 0);
    const b = (s.start - 1 + s.frames) / tl.fps - (k < tl.shots.length - 1 ? D : 0);
    const l = levels[s.name];
    const [la, lb] = Array.isArray(l) ? l : [l, l];
    pts.push([a, la], [b, lb]);
  });
  pts[0][0] = 0;
  pts[pts.length - 1][0] = tl.seconds;
  return pts;
}

async function render() {
  const blend = o.blend ? argPath(o.blend) : repoPath('docs', 'release', 'cyberpunk_building.blend');
  const out = o.out ? argPath(o.out) : FRAMES;
  const args = ['-b', '--factory-startup', '-Y', blend, '--python-exit-code', '1', '-P',
    repoPath('showcase', 'render_showcase.py'), '--', '--out', out, '--samples', o.samples ?? '32',
    '--res', o.res ?? '1920x1080', '--skip-existing', '1'];
  if (o.shots) args.push('--shots', o.shots);
  const code = await new Promise((done) => {
    const c = spawn(findBlender(), args, { windowsHide: true });
    let buf = '';
    const on = (d) => {
      buf += d.toString();
      let i;
      while ((i = buf.indexOf('\n')) >= 0) {
        const line = buf.slice(0, i).replace(/\r$/, '');
        buf = buf.slice(i + 1);
        if (/^\[showcase\]|Traceback|Error:/.test(line)) console.log(line);
      }
    };
    c.stdout.on('data', on);
    c.stderr.on('data', on);
    c.on('close', (k) => done(k ?? 1));
  });
  if (code !== 0) {
    console.log(`[showcase] render FAILED (exit ${code})`);
    process.exit(1);
  }
}

function audio() {
  const tl = timeline();
  const out = o.out ? argPath(o.out) : join(OUT_DIR, 'ambience.wav');
  mkdirSync(dirname(out), { recursive: true });
  const dur = tl.seconds;
  const inputs = [];
  const chains = [];
  LAYERS.forEach((L, i) => {
    const file = join(AUDIO_DIR, L.file);
    const m = loudness(file, { ss: L.start, t: dur, filters: L.filters, loop: L.loop });
    const gain = L.lufs - m.I;
    const env = envelopeExpr(envelope(LEVELS[L.id], tl));
    console.log(`[showcase] ${L.id}: ${L.file} from ${L.start} s, ${m.I.toFixed(1)} LUFS as cut -> gain ${gain.toFixed(1)} dB`);
    inputs.push(...(L.loop ? ['-stream_loop', '-1'] : []), '-ss', String(L.start), '-t', String(dur), '-i', file);
    chains.push(`[${i}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,asetpts=PTS-STARTPTS,`
      + `${L.filters},volume=${gain.toFixed(2)}dB,volume='${env}':eval=frame[${L.id}]`);
  });
  const pre = join(OUT_DIR, 'ambience_premix.wav');
  const mix = `${chains.join(';\n')};\n${LAYERS.map((L) => `[${L.id}]`).join('')}amix=inputs=${LAYERS.length}:normalize=0:duration=longest[mix]`;
  writeFileSync(join(OUT_DIR, 'ambience_mix.txt'), mix);
  ffmpeg(['-y', ...inputs, '-/filter_complex', join(OUT_DIR, 'ambience_mix.txt'), '-map', '[mix]', '-t', String(dur),
    '-c:a', 'pcm_f32le', pre]);
  const m = loudness(pre);
  const g = TARGET_LUFS - m.I;
  ffmpeg(['-y', '-i', pre, '-af',
    `volume=${g.toFixed(2)}dB,alimiter=limit=${(10 ** ((TRUE_PEAK_MAX - 0.5) / 20)).toFixed(3)}:level=disabled,`
    + `afade=t=in:d=${AUDIO_FADE_IN},afade=t=out:st=${(dur - AUDIO_FADE_OUT).toFixed(3)}:d=${AUDIO_FADE_OUT}`,
    '-t', String(dur), '-c:a', 'pcm_s24le', '-ar', '48000', out]);
  const f = loudness(out);
  console.log(`[showcase] mix ${m.I.toFixed(1)} LUFS -> ${f.I.toFixed(1)} LUFS, true peak ${f.tp} dBTP, ${dur.toFixed(2)} s -> ${out}`);
}

function assemble() {
  const tl = timeline();
  const snd = o.audio ? argPath(o.audio) : join(OUT_DIR, 'ambience.wav');
  const out = o.out ? argPath(o.out) : FILM;
  if (!existsSync(snd)) {
    console.log(`[showcase] no ${snd}: run audio first`);
    process.exit(2);
  }
  const missing = [];
  for (const s of tl.shots) {
    for (let f = s.start; f < s.start + s.frames; f++) {
      if (!existsSync(join(FRAMES, s.name, `frame_${String(f).padStart(4, '0')}.png`))) missing.push(`${s.name} ${f}`);
    }
  }
  if (missing.length) {
    console.log(`[showcase] ${missing.length} frames missing, first ${missing.slice(0, 5).join(', ')}: render first`);
    process.exit(2);
  }
  mkdirSync(dirname(out), { recursive: true });
  const inputs = [];
  const g = [];
  const D = tl.dissolve / tl.fps;
  tl.shots.forEach((s, i) => {
    inputs.push('-framerate', String(tl.fps), '-start_number', String(s.start), '-i',
      join(FRAMES, s.name, 'frame_%04d.png'));
    g.push(`[${i}:v]format=rgb24,setpts=PTS-STARTPTS,settb=1/${tl.fps}[v${i}]`);
  });
  let last = 'v0';
  for (let i = 1; i < tl.shots.length; i++) {
    const off = (tl.shots[i].start - 1) / tl.fps;
    g.push(`[${last}][v${i}]xfade=transition=fade:duration=${D}:offset=${off.toFixed(4)}[x${i}]`);
    last = `x${i}`;
  }
  g.push(`[${last}]fade=t=in:st=0:d=${FADE_IN},fade=t=out:st=${(tl.seconds - FADE_OUT).toFixed(4)}:d=${FADE_OUT},`
    + 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,'
    + 'setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv[v]');
  const graph = join(OUT_DIR, 'film_graph.txt');
  writeFileSync(graph, g.join(';\n'));
  const a = tl.shots.length;
  const t0 = Date.now();
  ffmpeg(['-y', ...inputs, '-i', snd, '-/filter_complex', graph, '-map', '[v]', '-map', `${a}:a`,
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-profile:v', 'high', '-level:v', '4.1',
    '-pix_fmt', 'yuv420p', '-r', String(tl.fps), '-g', String(tl.fps * 2), '-maxrate', '30M', '-bufsize', '60M',
    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
    '-t', tl.seconds.toFixed(4), '-movflags', '+faststart', out]);
  console.log(`[showcase] film ${tl.total} frames, ${tl.seconds.toFixed(2)} s, encoded in ${((Date.now() - t0) / 1000).toFixed(0)} s -> ${out}`);
}

function check() {
  const tl = timeline();
  const file = o._[0] ? argPath(o._[0]) : FILM;
  const res = [];
  const ok = (id, pass, note) => { res.push({ id, pass }); console.log(`[showcase] ${pass ? 'PASS' : 'FAIL'} ${id}: ${note}`); };
  const p = probe(file);
  if (!p) { console.log(`[showcase] cannot read ${file}`); process.exit(1); }
  const v = p.streams.find((s) => s.codec_type === 'video');
  const au = p.streams.find((s) => s.codec_type === 'audio');
  const [W, H] = tl.res;
  ok('video', v?.codec_name === 'h264' && v.width === W && v.height === H && v.pix_fmt === 'yuv420p'
    && Math.abs(fps(v) - tl.fps) < 1e-6 && v.color_primaries === 'bt709' && v.color_transfer === 'bt709',
    `${v?.codec_name} ${v?.profile} ${v?.width}x${v?.height} ${v?.pix_fmt} ${fps(v)} fps, ${v?.color_primaries}/${v?.color_transfer}/${v?.color_space}`);
  const n = countFrames(file);
  ok('frames', n === tl.total, `${n} frames, the timeline has ${tl.total} (${tl.seconds.toFixed(2)} s)`);
  ok('audio', au?.codec_name === 'aac' && Number(au.sample_rate) === 48000 && au.channels === 2
    && Math.abs(Number(au.duration) - tl.seconds) < 0.1,
  `${au?.codec_name} ${au?.sample_rate} Hz ${au?.channels} ch, ${Number(au?.duration).toFixed(2)} s`);
  ok('faststart', isFaststart(file), 'moov before mdat');
  const L = loudness(file);
  ok('loudness', Math.abs(L.I - TARGET_LUFS) <= 1.0 && L.tp <= TRUE_PEAK_MAX + 0.3,
    `${L.I.toFixed(1)} LUFS (target ${TARGET_LUFS}), true peak ${L.tp} dBTP (ceiling ${TRUE_PEAK_MAX})`);
  const err = ffmpeg(['-i', file, '-map', '0:a', '-af', 'silencedetect=noise=-50dB:d=0.3', '-f', 'null', '-']);
  const gaps = [...err.matchAll(/silence_start: (-?[\d.]+)/g)].map((m) => Number(m[1]))
    .filter((t) => t > AUDIO_FADE_IN && t < tl.seconds - AUDIO_FADE_OUT);
  ok('sound-continuous', gaps.length === 0, gaps.length ? `silence at ${gaps.join(', ')} s` : 'no silence of 0.3 s or more between the fades');
  // Pictures: the middle of each shot's solo part is lit and differs from the next shot's;
  // the middle of each dissolve differs from both shots on either side of it.
  const D = tl.dissolve;
  const mid = tl.shots.map((s, k) => (s.start - 1) + Math.round(((k ? D : 0) + s.frames - (k < tl.shots.length - 1 ? D : 0)) / 2));
  const dis = tl.shots.slice(1).map((s) => s.start - 1 + D / 2);
  const fr = videoFrames(file, [...mid, ...dis]);
  const M = fr.slice(0, mid.length);
  const X = fr.slice(mid.length);
  const lit = M.map((f) => lumaStats(f));
  ok('shots-lit', lit.every((s) => s.mean > 0.03 && s.p99 > 0.25),
    lit.map((s, k) => `${tl.shots[k].name} ${s.mean.toFixed(3)}/${s.p99.toFixed(2)}`).join(', '));
  const nd = M.slice(1).map((f, k) => meanAbsDiff(M[k], f));
  ok('shots-differ', nd.every((d) => d > 0.03), nd.map((d) => d.toFixed(3)).join(', '));
  const xd = X.map((f, k) => Math.min(meanAbsDiff(f, M[k]), meanAbsDiff(f, M[k + 1])));
  ok('dissolves', xd.every((d) => d > 0.01), `mid-dissolve vs nearer shot ${xd.map((d) => d.toFixed(3)).join(', ')}`);
  const fails = res.filter((r) => !r.pass).length;
  console.log(`[showcase] ${fails ? 'CHECK FAIL' : 'CHECK PASS'} ${res.length - fails}/${res.length} ${file}`);
  process.exit(fails ? 1 : 0);
}

if (cmd === 'render') await render();
else if (cmd === 'audio') audio();
else if (cmd === 'assemble') assemble();
else if (cmd === 'check') check();
else {
  console.log('usage: node showcase/showcase.mjs render|audio|assemble|check [options] (see the top of this file)');
  process.exit(2);
}
