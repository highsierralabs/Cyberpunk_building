// The loop's seam on rendered frames: node tools/loop-seam.mjs [DIR]
//
// Reads DIR/frame_0001.png, frame_0145.png and frame_0289.png (default renders/loop; render
// them with `node tools/render-loop.mjs --frames 1-289`), prints the mean absolute
// difference of frame 289 against frame 1 (the seam: at most 0.002, architecture.md §5) and
// of frame 145 against frame 1 (the loop moves: at least ten times that), and exits 0 when
// both hold, 1 when one does not, 2 when the frames are not there.
import { argPath, haveFfmpeg, repoPath, seamOf } from './lib.mjs';

const dir = process.argv[2] ? argPath(process.argv[2]) : repoPath('renders', 'loop');
if (!haveFfmpeg()) {
  console.log('[loop-seam] ffmpeg not found on PATH');
  process.exit(2);
}
const s = seamOf(dir);
if (!s) {
  console.log(`[loop-seam] frames 1, 145 and 289 are not all in ${dir}`);
  process.exit(2);
}
console.log(`[loop-seam] seam (289 vs 1): ${s.seam.toFixed(6)}`);
console.log(`[loop-seam] mid  (145 vs 1): ${s.mid.toFixed(6)}`);
console.log(`[loop-seam] ${s.ok ? 'PASS' : 'FAIL'}: ${s.note}`);
process.exit(s.ok ? 0 : 1);
