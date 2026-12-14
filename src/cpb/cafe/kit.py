"""The coffee shop's own building blocks: a mesh batch (many small parts, several materials,
one object), world-scaled box UVs that respect each face's own texture size, straight
tubes, and the neon tubes traced from a bitmap.

Every object a batch makes has its origin at the centre of its parts, so the checks that
read an object's position (`cafe-structure` counts objects inside the room) see where it
really is.
"""
import math

import numpy as np
from mathutils import Vector

from cpb.core import geom, materials, pixel

DENSITY = pixel.TEXEL_DENSITY
_BOX_FACES = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def _rz(p, c, a):
    """Point p turned by angle a (radians) about the vertical through c."""
    if not a:
        return p
    ca, sa = math.cos(a), math.sin(a)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca, p[2])


class Batch:
    """Parts gathered into one mesh: boxes, prisms, quads and tubes, each with a material.

    Coordinates are world coordinates. `obj(ctx, name)` makes the object (origin at the
    parts' centre), flat shaded, with box UVs at `density` texels a metre.
    """

    def __init__(self):
        self.v, self.f, self.fm, self.mats = [], [], [], []

    def _mi(self, m):
        for i, x in enumerate(self.mats):
            if x == m:
                return i
        self.mats.append(m)
        return len(self.mats) - 1

    def poly(self, verts, faces, m):
        """Raw vertices (world) and faces (indices into verts)."""
        base, mi = len(self.v), self._mi(m)
        self.v.extend(tuple(float(c) for c in p) for p in verts)
        for f in faces:
            self.f.append(tuple(base + i for i in f))
            self.fm.append(mi)
        return self

    def box(self, size, center, m, rz=0.0, pivot=None):
        """A box of size (sx, sy, sz) centred at center, turned rz about pivot (default its centre)."""
        sx, sy, sz = (s / 2.0 for s in size)
        cx, cy, cz = center
        v = [(cx - sx, cy - sy, cz - sz), (cx + sx, cy - sy, cz - sz), (cx + sx, cy + sy, cz - sz),
             (cx - sx, cy + sy, cz - sz), (cx - sx, cy - sy, cz + sz), (cx + sx, cy - sy, cz + sz),
             (cx + sx, cy + sy, cz + sz), (cx - sx, cy + sy, cz + sz)]
        pv = pivot or center
        v = [_rz(p, pv, rz) for p in v]
        return self.poly(v, _BOX_FACES, m)

    def span(self, x0, x1, y0, y1, z0, z1, m):
        """A box between two corners."""
        return self.box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m)

    def prism(self, r, h, base, m, sides=6, r_top=None, rz=0.0, caps=True):
        """An n-sided prism standing on base (x, y, z); r_top tapers it."""
        rt = r if r_top is None else r_top
        bx, by, bz = base
        v, f = [], []
        for ring, (rr, zz) in enumerate(((r, bz), (rt, bz + h))):
            for i in range(sides):
                a = 2 * math.pi * i / sides + rz
                v.append((bx + rr * math.cos(a), by + rr * math.sin(a), zz))
        for i in range(sides):
            j = (i + 1) % sides
            f.append((i, j, sides + j, sides + i))
        if caps:
            f.append(tuple(reversed(range(sides))))
            f.append(tuple(range(sides, 2 * sides)))
        return self.poly(v, f, m)

    def tube(self, p0, p1, r, m, sides=4, caps=False, extend=0.0):
        """A straight tube of `sides` sides from p0 to p1, grown by `extend` at both ends."""
        a, b = Vector(p0), Vector(p1)
        d = b - a
        if d.length < 1e-9:
            return self
        t = d.normalized()
        a, b = a - t * extend, b + t * extend
        n1 = t.orthogonal().normalized()
        n2 = t.cross(n1).normalized()
        v = []
        for c in (a, b):
            for k in range(sides):
                ang = 2 * math.pi * (k + 0.5) / sides
                v.append(tuple(c + (n1 * math.cos(ang) + n2 * math.sin(ang)) * r))
        f = [(k, (k + 1) % sides, sides + (k + 1) % sides, sides + k) for k in range(sides)]
        if caps:
            f.append(tuple(reversed(range(sides))))
            f.append(tuple(range(sides, 2 * sides)))
        return self.poly(v, f, m)

    def path(self, pts, r, m, sides=4):
        """Straight tubes along a polyline."""
        for p, q in zip(pts, pts[1:]):
            self.tube(p, q, r, m, sides)
        return self

    def quad(self, corners, m):
        """One four-sided face (counter-clockwise seen from its front)."""
        return self.poly(corners, [(0, 1, 2, 3)], m)

    @property
    def faces(self):
        return len(self.f)

    def obj(self, ctx, name, density=DENSITY):
        """The batch as one object named ctx.name(name), origin at the parts' centre."""
        if not self.v:
            raise ValueError("empty batch %s" % name)
        arr = np.array(self.v)
        c = (arr.min(axis=0) + arr.max(axis=0)) / 2
        local = [tuple(p) for p in (arr - c)]
        o = geom.mesh_object(ctx, name, local, self.f, location=tuple(c), uv=None,
                             materials=self.mats, face_materials=self.fm)
        box_uv_multi(o, tuple(c), density)
        return o


def tex_size(mat, default=(32, 32)):
    """(w, h) of a material's pixel texture, or default for a plain material."""
    return materials.texture_size(mat) or default


def box_uv_multi(obj, location, density=DENSITY):
    """World-scaled box UVs (as `core.geom.box_uv`), each face scaled by the texture size of
    its own material, for an object placed at location with no rotation."""
    me = obj.data
    nl, npo = len(me.loops), len(me.polygons)
    if nl == 0:
        return obj
    sizes = np.array([tex_size(m) for m in me.materials] or [(32, 32)], dtype=np.float64)
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    wco = co.reshape(-1, 3) + np.array(location)
    lv = np.empty(nl, dtype=np.int64)
    me.loops.foreach_get("vertex_index", lv)
    pn = np.empty(npo * 3)
    me.polygons.foreach_get("normal", pn)
    tot = np.empty(npo, dtype=np.int64)
    me.polygons.foreach_get("loop_total", tot)
    mi = np.empty(npo, dtype=np.int64)
    me.polygons.foreach_get("material_index", mi)
    rep = np.repeat(np.arange(npo), tot)
    n = pn.reshape(-1, 3)[rep]
    sz = sizes[np.clip(mi, 0, len(sizes) - 1)][rep]
    p = wco[lv]
    ax = np.argmax(np.abs(n), axis=1)
    sgn = np.sign(n[np.arange(nl), ax])
    sgn[sgn == 0] = 1.0
    u = np.where(ax == 0, sgn * p[:, 1], np.where(ax == 1, -sgn * p[:, 0], p[:, 0]))
    v = np.where(ax == 2, sgn * p[:, 1], p[:, 2])
    uv = np.stack([u * density / sz[:, 0], v * density / sz[:, 1]], axis=1).astype(np.float32)
    layer = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    layer.data.foreach_set("uv", uv.ravel())
    return obj


# ----------------------------------------------------------------------------- neon


def bitmap_segments(rows):
    """Segments joining the on-cells of a bitmap (rows of '#'/'.', row 0 the top): runs
    along rows and columns, and diagonal steps where no orthogonal path joins two cells.
    Returns [((c0, r0), (c1, r1))] in cell coordinates; lone cells come back as zero-length
    segments."""
    on = {(c, r) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch == "#"}
    segs, used = [], set()
    for (c, r) in sorted(on):
        if (c + 1, r) in on and (c - 1, r) not in on:
            e = c
            while (e + 1, r) in on:
                e += 1
            segs.append(((c, r), (e, r)))
            used.update((k, r) for k in range(c, e + 1))
        if (c, r + 1) in on and (c, r - 1) not in on:
            e = r
            while (c, e + 1) in on:
                e += 1
            segs.append(((c, r), (c, e)))
            used.update((c, k) for k in range(r, e + 1))
    for (c, r) in sorted(on):
        for dc in (1, -1):
            q = (c + dc, r + 1)
            if q in on and (c + dc, r) not in on and (c, r + 1) not in on:
                segs.append(((c, r), q))
                used.update(((c, r), q))
    for cell in sorted(on - used):
        segs.append((cell, cell))
    return segs


def neon_batch(rows, origin, pitch, radius, mat, right=(1.0, 0.0, 0.0), up=(0.0, 0.0, 1.0), batch=None):
    """Neon tubes tracing a bitmap: cell (c, r) sits at origin + right*c*pitch - up*r*pitch
    (origin is the top-left cell). Returns the batch."""
    b = batch or Batch()
    O, R, U = Vector(origin), Vector(right), Vector(up)
    for (c0, r0), (c1, r1) in bitmap_segments(rows):
        p0 = O + R * (c0 * pitch) - U * (r0 * pitch)
        p1 = O + R * (c1 * pitch) - U * (r1 * pitch)
        if (c0, r0) == (c1, r1):
            p0, p1 = p0 - R * radius, p0 + R * radius
        b.tube(tuple(p0), tuple(p1), radius, mat, sides=4, extend=radius)
    return b
