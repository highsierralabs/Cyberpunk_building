"""street.kit: a mesh accumulator (many parts, one object, a material slot per part kind,
UVs per face), the keep-clear zones the street leaves for its siblings, and small helpers.

Parts are added in the object's own frame. `emit` turns the object by `heading` (degrees
about +Z, 0 = the prop's front faces the street, -Y) and places it at `location`. Box UVs
are computed in the unturned frame, so a prop's texture follows the prop; for the ground
and the walls (built at the origin, unturned) they are world-scaled and line up.
"""
import math

import numpy as np
from mathutils import Vector

from cpb.core import geom, layout, materials, pixel
from cpb.core import scene as cscene

DENSITY = pixel.TEXEL_DENSITY

# ----------------------------------------------------------------------------- keep clear

CAFE_FRONT = layout.Box(-7.7, -0.2, -1.9, 0.5, -0.2, 4.4)
"""The cafe's storefront, its first metre of sidewalk, the awning and its drip line at
y -1.6 (with a margin): T02's chalk board and door plant stand here, T07 drips here."""
STREET_HOLO_FOOT = layout.Box(-5.1, -3.9, -3.6, -2.4, -0.2, 7.0)
"""Under the `street_holo` slot by the curb: room for T05's pole."""
CAMERA_LANE = layout.Box(-5.5, 5.5, -13.0, -4.1, -0.4, 3.0)
"""The road between the module views' low cameras (cafe, stairway, street, figures, hero):
nothing taller than the ground there except the given steam vents and a flush manhole."""
ANCHOR_CLEAR = {"umbrella_walker": 0.9, "cat": 0.45}
"""Radius kept free around the sidewalk figure anchors (T06)."""


def keep_clear_boxes():
    """[(name, Box)] the street's props keep out of (their footprints, at any height)."""
    out = [("stair_footprint", layout.STAIR_FOOTPRINT), ("cafe_front", CAFE_FRONT),
           ("street_holo_foot", STREET_HOLO_FOOT), ("camera_lane", CAMERA_LANE)]
    for name, r in ANCHOR_CLEAR.items():
        x, y, z = layout.FIGURE_ANCHORS[name].pos
        out.append(("anchor_" + name, layout.Box(x - r, x + r, y - r, y + r, z - 0.2, z + 2.2)))
    return out


def slot_boxes(depth=0.3):
    """[(name, Box)] around every sign slot on the street's walls and in its air (T05)."""
    return [(k, s.bounds(depth)) for k, s in layout.SIGN_SLOTS.items()]


def clear_of(lo, hi, boxes, margin=0.0):
    """Names of the boxes an AABB (lo, hi) overlaps."""
    a = layout.Box(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])
    return [n for n, b in boxes if a.overlaps(b, margin)]


# ----------------------------------------------------------------------------- transforms


def rot_z(p, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return (p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2])


def rot_xyz(p, r):
    """Rotate p by Euler angles r (radians, XYZ order, as Blender's)."""
    x, y, z = p
    rx, ry, rz = r
    c, s = math.cos(rx), math.sin(rx)
    y, z = y * c - z * s, y * s + z * c
    c, s = math.cos(ry), math.sin(ry)
    x, z = x * c + z * s, -x * s + z * c
    c, s = math.cos(rz), math.sin(rz)
    x, y = x * c - y * s, x * s + y * c
    return (x, y, z)


def add3(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


# ----------------------------------------------------------------------------- the accumulator

_BOX_FACES = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
FIT = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))


class Mesh:
    """Parts collected into one object: vertices, faces, a material per face, and per-face
    UVs (explicit, or None for a box projection at DENSITY over the material's texture)."""

    def __init__(self):
        self.v = []
        self.f = []
        self.fm = []
        self.fuv = []
        self.mats = []

    def slot(self, mat):
        for i, m in enumerate(self.mats):
            if m == mat:
                return i
        self.mats.append(mat)
        return len(self.mats) - 1

    def add(self, verts, faces, mat, uvs=None):
        base = len(self.v)
        self.v.extend(tuple(float(c) for c in p) for p in verts)
        s = self.slot(mat)
        for i, f in enumerate(faces):
            self.f.append(tuple(base + k for k in f))
            self.fm.append(s)
            self.fuv.append(None if uvs is None else uvs[i])
        return self

    # -- primitives (all in the object's frame)
    def box(self, size, center, mat, rot=None, front_uv=None):
        """A box; rot (radians XYZ) turns it about its centre. front_uv: explicit UVs for
        the -Y face (e.g. FIT, or a sub-rectangle of an atlas)."""
        sx, sy, sz = (s / 2.0 for s in size)
        v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
             (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
        if rot:
            v = [rot_xyz(p, rot) for p in v]
        v = [add3(p, center) for p in v]
        uvs = None
        if front_uv is not None:
            uvs = [None] * 6
            uvs[2] = tuple(front_uv)
        return self.add(v, _BOX_FACES, mat, uvs)

    def box_minmax(self, lo, hi, mat, **kw):
        size = (hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])
        c = ((hi[0] + lo[0]) / 2, (hi[1] + lo[1]) / 2, (hi[2] + lo[2]) / 2)
        return self.box(size, c, mat, **kw)

    def prism(self, radius, height, base, mat, sides=6, radius_top=None, rot=None, caps=True, phase=0.0):
        """An n-sided prism standing on base (its base centre), up along +Z before rot."""
        rt = radius if radius_top is None else radius_top
        v, f = [], []
        for ring, (r, z) in enumerate(((radius, 0.0), (rt, height))):
            for i in range(sides):
                a = 2 * math.pi * (i + phase) / sides
                v.append((r * math.cos(a), r * math.sin(a), z))
        for i in range(sides):
            j = (i + 1) % sides
            f.append((i, j, sides + j, sides + i))
        if caps:
            f.append(tuple(reversed(range(sides))))
            f.append(tuple(range(sides, 2 * sides)))
        if rot:
            v = [rot_xyz(p, rot) for p in v]
        v = [add3(p, base) for p in v]
        return self.add(v, f, mat)

    def tube(self, points, radius, mat, sides=4, caps=True, closed=False):
        """A low-poly tube along a polyline (parallel-transported rings, no twist)."""
        P = [Vector(p) for p in points]
        if closed and (P[0] - P[-1]).length < 1e-9:
            P = P[:-1]
        n = len(P)
        tangents = []
        for i in range(n):
            if closed:
                t = (P[(i + 1) % n] - P[i]).normalized() + (P[i] - P[i - 1]).normalized()
            elif i == 0:
                t = P[1] - P[0]
            elif i == n - 1:
                t = P[-1] - P[-2]
            else:
                t = (P[i + 1] - P[i]).normalized() + (P[i] - P[i - 1]).normalized()
            if t.length < 1e-9:
                t = P[(i + 1) % n] - P[i]
            tangents.append(t.normalized())
        ref = Vector((0, 0, 1)) if abs(tangents[0].dot(Vector((0, 0, 1)))) < 0.9 else Vector((0, 1, 0))
        n1 = (ref - tangents[0] * ref.dot(tangents[0])).normalized()
        v, f = [], []
        for i, (p, t) in enumerate(zip(P, tangents)):
            if i > 0:
                n1 = n1 - t * n1.dot(t)
                if n1.length < 1e-9:
                    n1 = t.orthogonal()
                n1.normalize()
            n2 = t.cross(n1).normalized()
            for k in range(sides):
                a = 2 * math.pi * (k + 0.5) / sides
                v.append(tuple(p + (n1 * math.cos(a) + n2 * math.sin(a)) * radius))
        segs = n if closed else n - 1
        for i in range(segs):
            i2 = (i + 1) % n
            for k in range(sides):
                a, b = i * sides + k, i * sides + (k + 1) % sides
                c, d = i2 * sides + (k + 1) % sides, i2 * sides + k
                f.append((a, b, c, d))
        if caps and not closed:
            f.append(tuple(reversed(range(sides))))
            last = (n - 1) * sides
            f.append(tuple(range(last, last + sides)))
        return self.add(v, f, mat)

    def ring(self, center, radius, tube_r, mat, axis="x", segments=10, sides=4):
        """A closed ring (a wheel's tyre) around `axis` through center."""
        pts = []
        for i in range(segments):
            a = 2 * math.pi * i / segments
            c, s = radius * math.cos(a), radius * math.sin(a)
            if axis == "x":
                p = (0.0, c, s)
            elif axis == "y":
                p = (c, 0.0, s)
            else:
                p = (c, s, 0.0)
            pts.append(add3(p, center))
        return self.tube(pts, tube_r, mat, sides=sides, caps=False, closed=True)

    def quad(self, corners, mat, uv=FIT):
        """One face from four corners (counter-clockwise seen from the front)."""
        return self.add(corners, [(0, 1, 2, 3)], mat, [tuple(uv)] if uv is not None else None)

    def panel(self, size, center, normal, mat, uv=FIT):
        """A quad of size (w, h) centred at center facing a horizontal normal (or up)."""
        nx, ny, nz = normal
        if abs(nz) > 0.9:
            right, up = Vector((1, 0, 0)), Vector((0, 1 if nz > 0 else -1, 0))
        else:
            right = Vector((-ny, nx, 0)).normalized()
            up = Vector((0, 0, 1))
        hw, hh = size[0] / 2, size[1] / 2
        c = Vector(center)
        pts = [tuple(c - right * hw - up * hh), tuple(c + right * hw - up * hh),
               tuple(c + right * hw + up * hh), tuple(c - right * hw + up * hh)]
        return self.quad(pts, mat, uv)

    def polygon(self, points, mat, uvs=None):
        """One n-gon face (counter-clockwise seen from its front)."""
        return self.add(points, [tuple(range(len(points)))], mat, [uvs] if uvs is not None else None)

    def extend(self, other, offset=(0.0, 0.0, 0.0), heading=0.0):
        """Copy another Mesh's parts in, turned by heading and moved by offset."""
        base = len(self.v)
        self.v.extend(add3(rot_z(p, heading), offset) for p in other.v)
        for f, m, uv in zip(other.f, other.fm, other.fuv):
            self.f.append(tuple(base + k for k in f))
            self.fm.append(self.slot(other.mats[m]))
            self.fuv.append(uv)
        return self

    # -- output
    def uvs(self, density=DENSITY):
        """Per-loop UVs (n_loops x 2), the faces in order."""
        V = np.array(self.v, np.float64)
        sizes = [materials.texture_size(m) or geom.DEFAULT_TEXEL_PX for m in self.mats]
        out = []
        for f, m, uv in zip(self.f, self.fm, self.fuv):
            if uv is not None:
                out.extend(uv)
                continue
            p = V[list(f)]
            nrm = np.zeros(3)
            for i in range(len(f)):  # Newell's normal
                a, b = p[i], p[(i + 1) % len(f)]
                nrm += np.array([(a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]),
                                 (a[0] - b[0]) * (a[1] + b[1])])
            ax = int(np.argmax(np.abs(nrm)))
            sg = 1.0 if nrm[ax] >= 0 else -1.0
            tw, th = sizes[m]
            for q in p:
                if ax == 0:
                    u, v = sg * q[1], q[2]
                elif ax == 1:
                    u, v = -sg * q[0], q[2]
                else:
                    u, v = q[0], sg * q[1]
                out.append((u * density / tw, v * density / th))
        return out

    def emit(self, ctx, name, location=(0.0, 0.0, 0.0), heading=0.0, density=DENSITY):
        """The object: turned by heading, placed at location, in ctx's collection."""
        if not self.f:
            raise ValueError("street.kit.Mesh %s has no faces" % name)
        uv = self.uvs(density)
        verts = [rot_z(p, heading) for p in self.v] if heading else self.v
        obj = geom.mesh_object(ctx, name, verts, self.f, materials=self.mats, face_materials=self.fm,
                               location=location, uv=None)
        me = obj.data
        if len(me.polygons) != len(self.f) or len(me.loops) != len(uv):
            raise RuntimeError("%s: %d faces / %d loops made of %d / %d" % (obj.name, len(me.polygons),
                                                                           len(me.loops), len(self.f), len(uv)))
        if len(self.mats) > 1:
            me.polygons.foreach_set("material_index", list(self.fm))
        layer = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
        layer.data.foreach_set("uv", np.array(uv, np.float32).ravel())
        return obj


def emit_split(ctx, mesh, name, max_faces=2400, **kw):
    """Emit a Mesh as one or more objects of at most max_faces faces each (`<name>_<i>`),
    cutting between parts' faces in order. Returns the objects."""
    if len(mesh.f) <= max_faces:
        return [mesh.emit(ctx, name + "_0", **kw)]
    out = []
    for i, start in enumerate(range(0, len(mesh.f), max_faces)):
        part = Mesh()
        faces = mesh.f[start:start + max_faces]
        used = sorted({k for f in faces for k in f})
        remap = {k: j for j, k in enumerate(used)}
        part.v = [mesh.v[k] for k in used]
        part.mats = list(mesh.mats)
        part.f = [tuple(remap[k] for k in f) for f in faces]
        part.fm = mesh.fm[start:start + max_faces]
        part.fuv = mesh.fuv[start:start + max_faces]
        out.append(part.emit(ctx, "%s_%d" % (name, i), **kw))
    return out


def tag(obj, key, value=True):
    return cscene.tag(obj, key, value)
