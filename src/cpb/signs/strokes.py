"""Glyph strokes for neon: the 5 x 7 bitmap glyphs of `core.font` turned into line segments
between cell centres, and those segments into low-poly tube meshes.

A glyph's strokes: horizontal runs of on-cells, vertical runs, diagonal links between
on-cells that touch only at a corner (so a '/' reads as one slanted tube and the top of an
'A' rounds off), and a short dot for a cell with no neighbour. Cell (col, row), row 0 the
top. Pure Python except `tube_mesh`, which uses mathutils.
"""
from cpb.core import font


def _on(rows, c, r):
    return 0 <= r < len(rows) and 0 <= c < len(rows[0]) and rows[r][c] == "#"


def glyph_segments(ch):
    """[((c0, r0), (c1, r1)), ...] stroke segments of a character in cell coordinates."""
    rows = font.glyph(ch)
    h, w = len(rows), len(rows[0])
    segs = []
    linked = set()
    # horizontal runs
    for r in range(h):
        c = 0
        while c < w:
            if _on(rows, c, r):
                c1 = c
                while _on(rows, c1 + 1, r):
                    c1 += 1
                if c1 > c:
                    segs.append(((c, r), (c1, r)))
                    linked.update((k, r) for k in range(c, c1 + 1))
                c = c1 + 1
            else:
                c += 1
    # vertical runs
    for c in range(w):
        r = 0
        while r < h:
            if _on(rows, c, r):
                r1 = r
                while _on(rows, c, r1 + 1):
                    r1 += 1
                if r1 > r:
                    segs.append(((c, r), (c, r1)))
                    linked.update((c, k) for k in range(r, r1 + 1))
                r = r1 + 1
            else:
                r += 1
    # diagonal links where two cells touch only at a corner; chained into runs
    for d in (1, -1):
        done = set()
        for r in range(h):
            for c in range(w):
                if (c, r) in done or not _on(rows, c, r):
                    continue
                run = [(c, r)]
                cc, rr = c, r
                while (_on(rows, cc + d, rr + 1) and not _on(rows, cc + d, rr) and not _on(rows, cc, rr + 1)):
                    cc, rr = cc + d, rr + 1
                    run.append((cc, rr))
                if len(run) > 1:
                    segs.append((run[0], run[-1]))
                    done.update(run)
                    linked.update(run)
    # lone cells: a short dot
    for r in range(h):
        for c in range(w):
            if _on(rows, c, r) and (c, r) not in linked:
                segs.append(((c - 0.3, r), (c + 0.3, r)))
    return segs


def tube_mesh(segments, radius, normal, sides=6, extend=None):
    """Vertices and faces of a tube along every segment (world or local 3D points, given as
    pairs), its cross-section square to the segment, oriented by the sign's normal so the
    facets line up across a sign. Each tube is extended by `extend` (default radius) at both
    ends so joints close. Returns (verts, faces)."""
    import math
    from mathutils import Vector
    N = Vector(normal).normalized()
    ext = radius if extend is None else extend
    verts, faces = [], []
    for a, b in segments:
        A, B = Vector(a), Vector(b)
        t = B - A
        if t.length < 1e-9:
            continue
        t.normalize()
        A, B = A - t * ext, B + t * ext
        n1 = N - t * N.dot(t)
        if n1.length < 1e-6:
            n1 = t.orthogonal()
        n1.normalize()
        n2 = t.cross(n1).normalized()
        base = len(verts)
        for P in (A, B):
            for k in range(sides):
                ang = 2 * math.pi * (k + 0.5) / sides
                verts.append(tuple(P + (n1 * math.cos(ang) + n2 * math.sin(ang)) * radius))
        for k in range(sides):
            i0, i1 = base + k, base + (k + 1) % sides
            faces.append((i0, i1, i1 + sides, i0 + sides))
        faces.append(tuple(base + k for k in reversed(range(sides))))
        faces.append(tuple(base + sides + k for k in range(sides)))
    return verts, faces


def faces_per_segment(sides=6):
    """Faces one tube segment makes."""
    return sides + 2
