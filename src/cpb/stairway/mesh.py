"""A mesh accumulator for the stairway: many boxes, quads, prisms and tubes gathered into
one object, each face with world-scaled box UVs (as `core.geom.box_uv` computes them) or
its own UV rectangle, and its own material index.

Coordinates are world coordinates; `make` puts the object's origin where it is told and
moves the vertices so they stay where they were given.
"""
import math

from mathutils import Matrix, Vector

from cpb.core import geom, materials as cmat, pixel

# box faces as (key, corner indices) with the corners numbered as in core.geom:
# 0 (x0,y0,z0) 1 (x1,y0,z0) 2 (x1,y1,z0) 3 (x0,y1,z0) 4..7 the same at z1
_BOX = (("bottom", (0, 3, 2, 1)), ("top", (4, 5, 6, 7)), ("front", (0, 1, 5, 4)),
        ("right", (1, 2, 6, 5)), ("back", (2, 3, 7, 6)), ("left", (3, 0, 4, 7)))


def _newell(pts):
    n = Vector((0.0, 0.0, 0.0))
    for i, p in enumerate(pts):
        q = pts[(i + 1) % len(pts)]
        n.x += (p.y - q.y) * (p.z + q.z)
        n.y += (p.z - q.z) * (p.x + q.x)
        n.z += (p.x - q.x) * (p.y + q.y)
    return n.normalized() if n.length > 1e-12 else Vector((0.0, 0.0, 1.0))


class Mesh:
    """Faces gathered for one object. Each face keeps: its corner points (world), a UV
    spec (None for world box UVs, or a rect (u0, v0, u1, v1) mapped over the face's own
    extent as seen from its front), and a material index."""

    def __init__(self, xf=None):
        self.verts = []
        self.faces = []
        self.rects = []
        self.mats = []
        self.xf = xf

    # -- primitives
    def face(self, pts, rect=None, mat=0):
        """One polygon from world points (counter-clockwise seen from its front)."""
        P = [Vector(p) for p in pts]
        if self.xf is not None:
            P = [self.xf @ p for p in P]
        base = len(self.verts)
        self.verts.extend(P)
        self.faces.append(tuple(range(base, base + len(P))))
        self.rects.append(rect)
        self.mats.append(mat)
        return self

    def box(self, x0, x1, y0, y1, z0, z1, mat=0, rects=None, skip=(), mats=None):
        """An axis-aligned box. rects: {face key: rect} for faces with their own UV rect;
        skip: face keys to leave out ('bottom', 'top', 'front', 'right', 'back', 'left');
        mats: {face key: material index}."""
        c = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        rects = rects or {}
        mats = mats or {}
        for key, idx in _BOX:
            if key in skip:
                continue
            self.face([c[i] for i in idx], rects.get(key), mats.get(key, mat))
        return self

    def cbox(self, center, size, mat=0, rects=None, skip=(), mats=None):
        """A box by centre and size."""
        x, y, z = center
        sx, sy, sz = (s / 2.0 for s in size)
        return self.box(x - sx, x + sx, y - sy, y + sy, z - sz, z + sz, mat, rects, skip, mats)

    def obox(self, center, size, rot_z=0.0, rot_x=0.0, rot_y=0.0, mat=0, rect=None):
        """A box by centre and size turned by Euler angles (radians, XYZ): for props."""
        from mathutils import Euler
        m = Matrix.Translation(Vector(center)) @ Euler((rot_x, rot_y, rot_z)).to_matrix().to_4x4()
        sx, sy, sz = (s / 2.0 for s in size)
        c = [m @ Vector(v) for v in ((-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
                                    (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz))]
        for _key, idx in _BOX:
            self.face([c[i] for i in idx], rect, mat)
        return self

    def prism(self, base, radius, height, sides=6, radius_top=None, mat=0, axis=None, caps=True, rot=0.0):
        """An n-sided prism standing on base (its base centre), along +Z, or along `axis`
        (a direction vector; its length is ignored)."""
        rt = radius if radius_top is None else radius_top
        b = Vector(base)
        if axis is None:
            ax = Vector((0.0, 0.0, 1.0))
        else:
            ax = Vector(axis).normalized()
        ref = Vector((1.0, 0.0, 0.0)) if abs(ax.x) < 0.9 else Vector((0.0, 1.0, 0.0))
        e1 = (ref - ax * ref.dot(ax)).normalized()
        e2 = ax.cross(e1).normalized()
        lo, hi = [], []
        for i in range(sides):
            a = rot + 2 * math.pi * i / sides
            d = e1 * math.cos(a) + e2 * math.sin(a)
            lo.append(b + d * radius)
            hi.append(b + ax * height + d * rt)
        for i in range(sides):
            j = (i + 1) % sides
            if rt > 1e-6:
                self.face([lo[i], lo[j], hi[j], hi[i]], None, mat)
            else:
                self.face([lo[i], lo[j], b + ax * height], None, mat)
        if caps:
            self.face(list(reversed(lo)), None, mat)
            if rt > 1e-6:
                self.face(hi, None, mat)
        return self

    def tube(self, points, radius, sides=4, mat=0, caps=True):
        """A low-poly tube along a polyline (parallel transport, as core.geom.tube)."""
        P = [Vector(p) for p in points]
        T = []
        for i in range(len(P)):
            if i == 0:
                t = P[1] - P[0]
            elif i == len(P) - 1:
                t = P[-1] - P[-2]
            else:
                t = (P[i + 1] - P[i]).normalized() + (P[i] - P[i - 1]).normalized()
                if t.length < 1e-9:
                    t = P[i + 1] - P[i]
            T.append(t.normalized())
        ref = Vector((0, 0, 1)) if abs(T[0].dot(Vector((0, 0, 1)))) < 0.9 else Vector((0, 1, 0))
        n1 = (ref - T[0] * ref.dot(T[0])).normalized()
        rings = []
        for i, (p, t) in enumerate(zip(P, T)):
            if i > 0:
                n1 = n1 - t * n1.dot(t)
                if n1.length < 1e-9:
                    n1 = t.orthogonal()
                n1.normalize()
            n2 = t.cross(n1).normalized()
            rings.append([p + (n1 * math.cos(2 * math.pi * (k + 0.5) / sides)
                               + n2 * math.sin(2 * math.pi * (k + 0.5) / sides)) * radius for k in range(sides)])
        for i in range(len(P) - 1):
            for k in range(sides):
                k2 = (k + 1) % sides
                self.face([rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]], None, mat)
        if caps:
            self.face(list(reversed(rings[0])), None, mat)
            self.face(rings[-1], None, mat)
        return self

    def ring(self, center, radius, normal_axis="y", segments=10, thickness=0.02, sides=3, mat=0):
        """A wheel rim: a closed tube on a circle in the plane normal to x or y."""
        cx, cy, cz = center
        pts = []
        for i in range(segments + 1):
            a = 2 * math.pi * i / segments
            if normal_axis == "y":
                pts.append((cx + radius * math.cos(a), cy, cz + radius * math.sin(a)))
            else:
                pts.append((cx, cy + radius * math.cos(a), cz + radius * math.sin(a)))
        return self.tube(pts, thickness, sides, mat, caps=False)

    # -- output
    def __len__(self):
        return len(self.faces)

    def make(self, target, name, mats, origin=(0.0, 0.0, 0.0), density=pixel.TEXEL_DENSITY,
             uv_offset=(0.0, 0.0, 0.0)):
        """The object: faces of material index i wear mats[i]. World-UV faces use the
        material's texture size at `density` texels a metre, from world positions shifted
        by uv_offset; rect faces span their rect. Origin at `origin`."""
        o = Vector(origin)
        verts = [tuple(v - o) for v in self.verts]
        mats = list(mats)
        obj = geom.mesh_object(target, name, verts, self.faces, None, location=tuple(o), uv=None,
                               materials=mats, face_materials=list(self.mats))
        sizes = []
        for m in mats:
            sizes.append(cmat.texture_size(m) or geom.DEFAULT_TEXEL_PX)
        off = Vector(uv_offset)
        uv = []
        for f, rect, mi in zip(self.faces, self.rects, self.mats):
            P = [self.verts[i] for i in f]
            n = _newell(P)
            if rect is None:
                tw, th = sizes[mi]
                ax = max(range(3), key=lambda k: abs(n[k]))
                sgn = 1.0 if n[ax] >= 0 else -1.0
                for p in P:
                    q = p + off
                    if ax == 0:
                        u, v = sgn * q.y, q.z
                    elif ax == 1:
                        u, v = -sgn * q.x, q.z
                    else:
                        u, v = q.x, sgn * q.y
                    uv.append((u * density / tw, v * density / th))
            else:
                u0, v0, u1, v1 = rect
                # the face's own frame seen from its front: right = up x n, up = +Z (or +Y)
                up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((0, 1, 0))
                right = up.cross(n).normalized()
                up = n.cross(right).normalized()
                us = [p.dot(right) for p in P]
                vs = [p.dot(up) for p in P]
                a0, a1 = min(us), max(us)
                b0, b1 = min(vs), max(vs)
                for uu, vv in zip(us, vs):
                    s = (uu - a0) / (a1 - a0) if a1 - a0 > 1e-9 else 0.0
                    t = (vv - b0) / (b1 - b0) if b1 - b0 > 1e-9 else 0.0
                    uv.append((u0 + (u1 - u0) * s, v0 + (v1 - v0) * t))
        me = obj.data
        layer = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
        flat = []
        for u, v in uv:
            flat.extend((u, v))
        if len(flat) == len(me.loops) * 2:
            layer.data.foreach_set("uv", flat)
        return obj
