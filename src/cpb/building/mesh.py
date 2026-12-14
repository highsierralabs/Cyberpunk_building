"""Mesh accumulation for the building: many boxes, quads and prisms gathered into one object
with several materials, world-scaled box UVs per material (each material's own texture
size), and walls with window openings cut as a grid of cells.

Vertices are given in world coordinates; `emit` moves the object's origin to the centre of
its bounding box and keeps the geometry where it was.
"""
import math

import numpy as np
from mathutils import Vector

from cpb.core import geom, materials, pixel

FRONT, BACK, LEFT, RIGHT, BOTTOM, TOP = "front", "back", "left", "right", "bottom", "top"


class MB:
    """A mesh being built: verts, faces and a material slot per face."""

    def __init__(self):
        self.v = []
        self.f = []
        self.m = []

    def __len__(self):
        return len(self.f)

    def quad(self, pts, mi=0):
        """A face from 3 or more world points (counter-clockwise seen from its front)."""
        base = len(self.v)
        self.v.extend(tuple(float(c) for c in p) for p in pts)
        self.f.append(tuple(range(base, base + len(pts))))
        self.m.append(mi)
        return self

    def box(self, x0, x1, y0, y1, z0, z1, mi=0, skip=()):
        """An axis-aligned box; skip names faces to leave out (front = -Y, back = +Y,
        left = -X, right = +X, bottom, top)."""
        if x1 < x0:
            x0, x1 = x1, x0
        if y1 < y0:
            y0, y1 = y1, y0
        if z1 < z0:
            z0, z1 = z1, z0
        P = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        faces = {BOTTOM: (0, 3, 2, 1), TOP: (4, 5, 6, 7), FRONT: (0, 1, 5, 4), RIGHT: (1, 2, 6, 5),
                 BACK: (2, 3, 7, 6), LEFT: (3, 0, 4, 7)}
        base = len(self.v)
        self.v.extend(P)
        for k, f in faces.items():
            if k in skip:
                continue
            self.f.append(tuple(base + i for i in f))
            self.m.append(mi)
        return self

    def cbox(self, c, s, mi=0, skip=()):
        """A box from centre (x, y, z) and size (sx, sy, sz)."""
        return self.box(c[0] - s[0] / 2, c[0] + s[0] / 2, c[1] - s[1] / 2, c[1] + s[1] / 2,
                        c[2] - s[2] / 2, c[2] + s[2] / 2, mi, skip)

    def prism(self, cx, cy, z0, r, h, sides=8, mi=0, r_top=None, caps=True, rot=0.0):
        """An upright n-sided prism (r_top tapers it; 0 makes a cone)."""
        rt = r if r_top is None else r_top
        base = len(self.v)
        for k in range(sides):
            a = rot + 2 * math.pi * k / sides
            self.v.append((cx + r * math.cos(a), cy + r * math.sin(a), z0))
        for k in range(sides):
            a = rot + 2 * math.pi * k / sides
            self.v.append((cx + rt * math.cos(a), cy + rt * math.sin(a), z0 + h))
        for k in range(sides):
            j = (k + 1) % sides
            self.f.append((base + k, base + j, base + sides + j, base + sides + k))
            self.m.append(mi)
        if caps:
            self.f.append(tuple(base + k for k in reversed(range(sides))))
            self.m.append(mi)
            if rt > 1e-6:
                self.f.append(tuple(base + sides + k for k in range(sides)))
                self.m.append(mi)
        return self

    def tube(self, pts, r, sides=4, mi=0, caps=True):
        """A tube along a polyline of world points (parallel-transported rings)."""
        P = [Vector(p) for p in pts]
        tang = []
        for i in range(len(P)):
            if i == 0:
                t = P[1] - P[0]
            elif i == len(P) - 1:
                t = P[-1] - P[-2]
            else:
                t = (P[i + 1] - P[i]).normalized() + (P[i] - P[i - 1]).normalized()
                if t.length < 1e-9:
                    t = P[i + 1] - P[i]
            tang.append(t.normalized())
        ref = Vector((0, 0, 1)) if abs(tang[0].dot(Vector((0, 0, 1)))) < 0.9 else Vector((0, 1, 0))
        n1 = (ref - tang[0] * ref.dot(tang[0])).normalized()
        base = len(self.v)
        for i, (p, t) in enumerate(zip(P, tang)):
            if i > 0:
                n1 = n1 - t * n1.dot(t)
                if n1.length < 1e-9:
                    n1 = t.orthogonal()
                n1.normalize()
            n2 = t.cross(n1).normalized()
            for k in range(sides):
                a = 2 * math.pi * (k + 0.5) / sides
                self.v.append(tuple(p + (n1 * math.cos(a) + n2 * math.sin(a)) * r))
        for i in range(len(P) - 1):
            for k in range(sides):
                a, b = base + i * sides + k, base + i * sides + (k + 1) % sides
                self.f.append((a, b, b + sides, a + sides))
                self.m.append(mi)
        if caps:
            self.f.append(tuple(base + k for k in reversed(range(sides))))
            self.m.append(mi)
            last = base + (len(P) - 1) * sides
            self.f.append(tuple(range(last, last + sides)))
            self.m.append(mi)
        return self

    def merge(self, other, mi_map=None):
        """Append another MB (material indices remapped through mi_map)."""
        base = len(self.v)
        self.v.extend(other.v)
        for f, m in zip(other.f, other.m):
            self.f.append(tuple(base + i for i in f))
            self.m.append(mi_map[m] if mi_map else m)
        return self

    def emit(self, ctx, name, mats, uv="box", z_ref=0.0, density=pixel.TEXEL_DENSITY):
        """The object (in the module's collection), origin at its bounds' centre."""
        if not self.f:
            return None
        V = np.array(self.v, dtype=np.float64)
        c = (V.min(axis=0) + V.max(axis=0)) / 2
        local = [tuple(p - c) for p in V]
        obj = geom.mesh_object(ctx, name, local, self.f, materials=list(mats), face_materials=self.m,
                               location=tuple(c), uv=None)
        if uv == "box":
            box_uv_multi(obj, tuple(c), z_ref=z_ref, density=density)
        return obj


def box_uv_multi(obj, location, z_ref=0.0, density=pixel.TEXEL_DENSITY):
    """World-scaled box projection with each face scaled by its own material's texture
    size; v measured from z_ref, so a texture's bottom row sits on z_ref."""
    me = obj.data
    sizes = []
    for m in me.materials:
        sizes.append(materials.texture_size(m) or geom.DEFAULT_TEXEL_PX)
    if not sizes:
        sizes = [geom.DEFAULT_TEXEL_PX]
    sizes = np.array(sizes, dtype=np.float64)
    nv, nl, npo = len(me.vertices), len(me.loops), len(me.polygons)
    if nl == 0:
        return obj
    co = np.empty(nv * 3)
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
    tw = sizes[np.clip(mi, 0, len(sizes) - 1)][rep, 0]
    th = sizes[np.clip(mi, 0, len(sizes) - 1)][rep, 1]
    p = wco[lv]
    ax = np.argmax(np.abs(n), axis=1)
    sgn = np.sign(n[np.arange(nl), ax])
    sgn[sgn == 0] = 1.0
    u = np.where(ax == 0, sgn * p[:, 1], np.where(ax == 1, -sgn * p[:, 0], p[:, 0]))
    v = np.where(ax == 2, sgn * p[:, 1], p[:, 2] - z_ref)
    uv = np.stack([u * density / tw, v * density / th], axis=1).astype(np.float32)
    layer = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    layer.data.foreach_set("uv", uv.ravel())
    return obj


def wall(mb, x0, x1, z0, z1, holes=(), fills=(), y0=0.0, depth=0.4, reveal=0.24, mi=0, ends=True):
    """A wall slab x0..x1, z0..z1, front face at y0 (facing -Y), with rectangular openings.

    holes: (hx0, hx1, hz0, hz1) openings with reveals `reveal` deep; fills: rectangles left
    open with no reveal (another object fills them flush). The front is a grid of cells
    between every edge; a cell inside a hole or fill is left out.
    """
    rects = [tuple(h) for h in holes] + [tuple(f) for f in fills]
    xs = {x0, x1}
    zs = {z0, z1}
    for (a, b, c, d) in rects:
        xs.update(v for v in (a, b) if x0 <= v <= x1)
        zs.update(v for v in (c, d) if z0 <= v <= z1)
    xs, zs = sorted(xs), sorted(zs)
    yb = y0 + depth
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            xa, xb, za, zb = xs[i], xs[i + 1], zs[j], zs[j + 1]
            if xb - xa < 1e-6 or zb - za < 1e-6:
                continue
            cx, cz = (xa + xb) / 2, (za + zb) / 2
            if any(r[0] < cx < r[1] and r[2] < cz < r[3] for r in rects):
                continue
            mb.quad([(xa, y0, za), (xb, y0, za), (xb, y0, zb), (xa, y0, zb)], mi)
    for (a, b, c, d) in holes:
        r = reveal
        mb.quad([(a, y0, c), (a, y0 + r, c), (a, y0 + r, d), (a, y0, d)], mi)          # left jamb, faces +X
        mb.quad([(b, y0, c), (b, y0, d), (b, y0 + r, d), (b, y0 + r, c)], mi)          # right jamb, faces -X
        mb.quad([(a, y0, c), (b, y0, c), (b, y0 + r, c), (a, y0 + r, c)], mi)          # sill, faces +Z
        mb.quad([(a, y0, d), (a, y0 + r, d), (b, y0 + r, d), (b, y0, d)], mi)          # head, faces -Z
    e0, e1 = (ends, ends) if isinstance(ends, bool) else ends
    if e0:
        mb.quad([(x0, yb, z0), (x0, y0, z0), (x0, y0, z1), (x0, yb, z1)], mi)          # faces -X
    if e1:
        mb.quad([(x1, y0, z0), (x1, yb, z0), (x1, yb, z1), (x1, y0, z1)], mi)          # faces +X
    return mb


def clip_segments(x0, x1, blocked):
    """The parts of [x0, x1] outside every blocked interval (a, b)."""
    segs = [(x0, x1)]
    for a, b in blocked:
        out = []
        for s0, s1 in segs:
            if b <= s0 or a >= s1:
                out.append((s0, s1))
                continue
            if a > s0:
                out.append((s0, a))
            if b < s1:
                out.append((b, s1))
        segs = out
    return [s for s in segs if s[1] - s[0] > 0.05]
