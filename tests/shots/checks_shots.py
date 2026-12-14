"""R7, the seamless loop: `loop-seam`, contributed by shots (T08) to the gate's scene checks."""
import bpy
import numpy as np

from cpb.core import anim
from cpb_checks import check, failed, passed

SEAM_MAX = 0.002
"""Frame 289 against frame 1: mean absolute difference at most this (0-1 scale,
architecture.md §5)."""
MID_MIN = 10 * SEAM_MAX
"""Frame 145 against frame 1: at least this, so the loop is seen to move."""


@check("loop-seam", req="R7", needs=("shots",), kind="picture", scope="scene")
def loop_seam(env):
    """Renders the loop camera (cpb_shot=loop) at frames 1, 145 and 289 at the check size:
    frame 289 must match frame 1 within SEAM_MAX (mean absolute difference of RGB, display
    values) and frame 145 must differ from frame 1 by at least MID_MIN."""
    cams = [o for o in bpy.data.objects if o.type == "CAMERA" and o.get("cpb_shot") == "loop"]
    if len(cams) != 1:
        return failed("%d cameras tagged cpb_shot=loop, not 1" % len(cams))
    cam = cams[0]
    start, mid, end = anim.FRAME_START, anim.FRAME_START + anim.LOOP_FRAMES // 2, anim.FRAME_START + anim.LOOP_FRAMES
    a = env.render("loop_f%d" % start, cam, frame=start)[..., :3]
    m = env.render("loop_f%d" % mid, cam, frame=mid)[..., :3]
    e = env.render("loop_f%d" % end, cam, frame=end)[..., :3]
    seam = float(np.abs(a - e).mean())
    move = float(np.abs(a - m).mean())
    issues = []
    if seam > SEAM_MAX:
        issues.append("frame %d differs from frame %d by %.5f > %.3f" % (end, start, seam, SEAM_MAX))
    if move < MID_MIN:
        issues.append("frame %d differs from frame %d by only %.4f < %.3f" % (mid, start, move, MID_MIN))
    if issues:
        return failed("; ".join(issues))
    return passed("frame %d vs %d: %.5f; frame %d vs %d: %.4f" % (end, start, seam, mid, start, move))
