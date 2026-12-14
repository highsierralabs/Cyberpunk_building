// Shared helpers of the T08 tools: ffmpeg and ffprobe, pictures read back as pixels, the
// seam measure, MP4 box order, and the gcg-result/1 writer. No dependencies; Blender is
// found and run through scripts/lib/blender.mjs.
import { spawnSync } from 'node:child_process';
import { closeSync, existsSync, openSync, readSync, statSync, writeFileSync } from 'node:fs';
import { isAbsolute, join, resolve } from 'node:path';
import { ROOT, childEnv } from '../scripts/lib/blender.mjs';

export { ROOT };

/** The seam margins of architecture.md §5 (mean absolute difference, 0-1 scale). */
export const SEAM_MAX = 0.002;
export const MID_MIN = 10 * SEAM_MAX;
/** A picture is black when its mean luminance or its 99th percentile is below these
 *  (the same numbers as the gate's cameras-render). */
export const NOT_BLACK_MEAN = 0.004;
export const NOT_BLACK_P99 = 0.05;
export const DIFFERENT_MEAN = 0.01;
/** A release still is too dark below these (Rec. 709 luma at 480x270, 0-1 scale). The real
 *  stills' lowest are about twice these (the roof: mean 0.079, p99 0.620 at 4K); a still ten
 *  times darker than the café's passed the black floor above (planted-fault run 2026-12-13). */
export const STILL_MEAN_MIN = 0.04;
export const STILL_P99_MIN = 0.3;

/** A path given on the command line: absolute, or relative to the current directory. */
export function argPath(p) {
  return isAbsolute(p) ? p : resolve(process.cwd(), p);
}

/** A path relative to the repository. */
export function repoPath(...parts) {
  return join(ROOT, ...parts);
}

/** Run a program synchronously; {code, out, err}. */
export function sh(exe, args, { input, maxBuffer = 1 << 30 } = {}) {
  const r = spawnSync(exe, args, { env: childEnv(), windowsHide: true, maxBuffer, input });
  if (r.error) return { code: 127, out: Buffer.alloc(0), err: String(r.error) };
  return { code: r.status ?? 1, out: r.stdout, err: r.stderr ? r.stderr.toString() : '' };
}

export function haveFfmpeg() {
  return sh('ffmpeg', ['-version']).code === 0 && sh('ffprobe', ['-version']).code === 0;
}

/** ffprobe's JSON for a media file (format and streams), or null. */
export function probe(file) {
  const r = sh('ffprobe', ['-v', 'error', '-show_format', '-show_streams', '-of', 'json', file]);
  if (r.code !== 0) return null;
  try { return JSON.parse(r.out.toString()); } catch { return null; }
}

/** The number of frames ffprobe decodes from a video's first video stream (-count_frames),
 *  or null when it cannot be read. */
export function countFrames(file) {
  const r = sh('ffprobe', ['-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
    'stream=nb_read_frames', '-of', 'csv=p=0', file]);
  if (r.code !== 0) return null;
  const n = Number.parseInt(r.out.toString().trim(), 10);
  return Number.isFinite(n) ? n : null;
}

/** A picture (PNG, JPEG, or a frame of a video) as RGB bytes, scaled to w x h when given;
 *  {w, h, data: Uint8Array}. */
export function pixels(file, { w, h, frame } = {}) {
  const args = ['-v', 'error'];
  args.push('-i', file);
  const vf = [];
  if (frame !== undefined) vf.push(`select=eq(n\\,${frame})`);
  if (w && h) vf.push(`scale=${w}:${h}:flags=area`);
  if (vf.length) args.push('-vf', vf.join(','));
  args.push('-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-');
  const r = sh('ffmpeg', args);
  if (r.code !== 0) throw new Error(`ffmpeg could not read ${file}: ${r.err.trim().split('\n').pop()}`);
  let W = w;
  let H = h;
  if (!W || !H) {
    const p = probe(file);
    const s = p?.streams?.find((x) => x.codec_type === 'video');
    W = s?.width;
    H = s?.height;
  }
  if (r.out.length !== W * H * 3) throw new Error(`${file}: ${r.out.length} bytes, not ${W}x${H} RGB`);
  return { w: W, h: H, data: new Uint8Array(r.out.buffer, r.out.byteOffset, r.out.length) };
}

/** Frames of a video by index (0 is the first), decoded in one pass and scaled to w x h:
 *  [{w, h, data}] in the order of `indices`. Decodes the stream up to the last index only. */
export function videoFrames(file, indices, { w = 480, h = 270 } = {}) {
  const want = [...new Set(indices)].sort((a, b) => a - b);
  const sel = want.map((n) => `eq(n\\,${n})`).join('+');
  const r = sh('ffmpeg', ['-v', 'error', '-i', file, '-vf', `select=${sel},scale=${w}:${h}:flags=area`,
    '-fps_mode', 'passthrough', '-frames:v', String(want.length), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']);
  if (r.code !== 0) throw new Error(`ffmpeg could not read ${file}: ${r.err.trim().split('\n').pop()}`);
  const size = w * h * 3;
  if (r.out.length !== size * want.length) {
    throw new Error(`${file}: ${r.out.length / size} of the frames ${want.join(', ')} decoded`);
  }
  const at = new Map(want.map((n, i) => [n, { w, h, data: new Uint8Array(r.out.buffer, r.out.byteOffset + i * size, size) }]));
  return indices.map((n) => at.get(n));
}

/** Mean absolute difference of two RGB pictures of the same size, 0-1 scale. */
export function meanAbsDiff(a, b) {
  if (a.w !== b.w || a.h !== b.h) throw new Error(`sizes differ: ${a.w}x${a.h} and ${b.w}x${b.h}`);
  let s = 0;
  const n = a.data.length;
  for (let i = 0; i < n; i++) s += Math.abs(a.data[i] - b.data[i]);
  return s / n / 255;
}

/** Mean and 99th percentile of Rec. 709 luma of an RGB picture, 0-1 scale. */
export function lumaStats(p) {
  const n = p.w * p.h;
  const hist = new Uint32Array(256);
  let s = 0;
  for (let i = 0; i < n; i++) {
    const y = 0.2126 * p.data[3 * i] + 0.7152 * p.data[3 * i + 1] + 0.0722 * p.data[3 * i + 2];
    s += y;
    hist[Math.min(255, Math.round(y))]++;
  }
  let acc = 0;
  let p99 = 0;
  for (let v = 0; v < 256; v++) {
    acc += hist[v];
    if (acc >= 0.99 * n) { p99 = v; break; }
  }
  return { mean: s / n / 255, p99: p99 / 255 };
}

/** The seam of a rendered loop: frames 1, 145 and 289 as PNGs in dir (frame_NNNN.png).
 *  {ok, seam, mid, note} or null when the frames are not there. */
export function seamOf(dir) {
  const f = (n) => join(dir, `frame_${String(n).padStart(4, '0')}.png`);
  if (![1, 145, 289].every((n) => existsSync(f(n)))) return null;
  const a = pixels(f(1));
  const seam = meanAbsDiff(a, pixels(f(289)));
  const mid = meanAbsDiff(a, pixels(f(145)));
  const ok = seam <= SEAM_MAX && mid >= MID_MIN;
  return { ok, seam, mid, w: a.w, h: a.h,
    note: `frame 289 vs 1: ${seam.toFixed(6)} (at most ${SEAM_MAX}); frame 145 vs 1: ${mid.toFixed(4)} (at least ${MID_MIN}) at ${a.w}x${a.h}` };
}

/** The top-level boxes of an MP4 file, in order: [{type, size}]. */
export function mp4Boxes(file) {
  const fd = openSync(file, 'r');
  const size = statSync(file).size;
  const out = [];
  try {
    let pos = 0;
    const hdr = Buffer.alloc(16);
    while (pos + 8 <= size && out.length < 64) {
      readSync(fd, hdr, 0, 16, pos);
      let len = hdr.readUInt32BE(0);
      const type = hdr.toString('latin1', 4, 8);
      if (len === 1) len = Number(hdr.readBigUInt64BE(8));
      else if (len === 0) len = size - pos;
      if (len < 8) break;
      out.push({ type, size: len });
      pos += len;
    }
  } finally {
    closeSync(fd);
  }
  return out;
}

/** True when the MP4's moov box comes before its mdat (it starts playing before it has
 *  all downloaded: ffmpeg's +faststart). */
export function isFaststart(file) {
  const t = mp4Boxes(file).map((b) => b.type);
  const m = t.indexOf('moov');
  const d = t.indexOf('mdat');
  return m >= 0 && d >= 0 && m < d;
}

/** Frame rate of a video stream as a number (from "24/1"). */
export function fps(stream) {
  const [a, b] = String(stream?.r_frame_rate ?? '0/1').split('/').map(Number);
  return b ? a / b : 0;
}

/** Under the evidence runner (GCG_RUN_ID and GCG_RESULT set) the result file; else null.
 *  Read once, at start; the variables are taken out of every child's environment. */
export function runnerResultFile() {
  const f = process.env.GCG_RUN_ID && process.env.GCG_RESULT ? process.env.GCG_RESULT : null;
  delete process.env.GCG_RUN_ID;
  delete process.env.GCG_RESULT;
  return f;
}

export function writeResult(file, environment, cases) {
  const out = {
    schema: 'gcg-result/1',
    environment,
    cases: cases.map((c) => ({ id: c.id, outcome: c.outcome, ...(c.qualifications?.length ? { qualifications: c.qualifications } : {}) })),
  };
  writeFileSync(file, JSON.stringify(out, null, 1));
}

/** The frame list of a range "a-b", a <= b (a reversed range would render nothing). */
export function frameRange(s, dflt = [1, 288]) {
  if (!s) return dflt;
  const m = String(s).match(/^(\d+)-(\d+)$/);
  if (!m) throw new Error(`--frames takes a-b, not ${s}`);
  const [a, b] = [Number(m[1]), Number(m[2])];
  if (a > b) throw new Error(`--frames ${s} is reversed: the first frame must not be after the last`);
  return [a, b];
}
