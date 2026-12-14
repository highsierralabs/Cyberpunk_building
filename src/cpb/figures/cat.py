"""The cat: a ginger tabby sitting under the awning by the café door, tail curled round its
paws. Its eyes catch the light (a few emissive texels). Motion: the tail's tip flicks, the
head turns to watch the street, an ear twitches, it breathes.
"""
import math

from mathutils import Matrix

from cpb.core import anim
from . import kit
from . import textures as tx
from .kit import Figure, MeshData

FUR_DENSITY = 96
"""Texels a metre on the cat: its stripes come out a few centimetres apart."""


def _face_uv(obj, sx, z0, z1):
    me = obj.data
    layer = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        if p.material_index != 1:
            continue
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            layer.data[li].uv = ((co.x + sx) / (2 * sx), (co.z - z0) / (z1 - z0))


def build(ctx):
    fig = Figure(ctx, "cat")
    fur = kit.surface(ctx, "cat.fur", tx.cat_fur(61), roughness=0.85)
    face = kit.surface(ctx, "cat.face", tx.cat_face(62), roughness=0.7, emission=tx.cat_eyes(), strength=3.0)
    pale = kit.surface(ctx, "cat.chest", tx.plain_tile("#e8dcc8", 63, 0.06), roughness=0.85)
    pink = kit.surface(ctx, "cat.ear_inner", tx.plain_tile("#c8707a", 64, 0.05, 8), roughness=0.8)

    body_rings = [(0.0, 0.07, 0.1, 0.0, 0.035), (0.05, 0.085, 0.115, 0.0, 0.03), (0.11, 0.074, 0.094, 0.0, 0.01),
                  (0.17, 0.058, 0.068, 0.0, -0.012), (0.215, 0.046, 0.048, 0.0, -0.026)]
    body = MeshData().add(kit.lathe(body_rings, 8, 0.0))
    # haunches, folded hind legs, front legs and paws
    for sx in (1, -1):
        h = kit.along_y(kit.lathe([(0.0, 0.03, 0.03), (0.05, 0.046, 0.05), (0.11, 0.042, 0.045), (0.15, 0.02, 0.024)],
                                  6, 0.0), y0=0.13)
        body.add(h, xform=Matrix.Translation((sx * 0.062, 0.0, 0.048)))
        body.add(kit.box_vf(-0.018, 0.018, -0.035, 0.012, 0.0, 0.02, top=(0.8, 0.8)),
                 xform=Matrix.Translation((sx * 0.07, -0.02, 0.0)))
        body.add(kit.lathe([(0.0, 0.016, 0.018), (0.15, 0.02, 0.023)], 6, 0.0),
                 xform=Matrix.Translation((sx * 0.03, -0.068, 0.0)))
        body.add(kit.box_vf(-0.017, 0.017, -0.03, 0.01, 0.0, 0.018, top=(0.85, 0.8)),
                 xform=Matrix.Translation((sx * 0.03, -0.075, 0.0)))
    fig.part("body", body, [fur], None, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), density=FUR_DENSITY)
    fig.part("chest", MeshData().add(kit.lathe([(0.05, 0.088, 0.118, 0.0, 0.03), (0.11, 0.077, 0.098, 0.0, 0.01),
                                                (0.17, 0.061, 0.072, 0.0, -0.012), (0.205, 0.05, 0.054, 0.0, -0.022)],
                                               8, 0.0, bottom=False, top=False,
                                               keep=lambda c, n: n.y < -0.55)), [pale], "body")

    # the head, turned on a neck pivot, with a muzzle and ears
    hd = MeshData().add(kit.lathe([(-0.02, 0.03, 0.03, 0.0, 0.0), (0.01, 0.05, 0.046, 0.0, -0.004),
                                   (0.05, 0.054, 0.05, 0.0, -0.004), (0.08, 0.042, 0.04, 0.0, 0.0),
                                   (0.095, 0.02, 0.02, 0.0, 0.0)], 8, 0.0))
    for i, f in enumerate(hd.f):
        n = kit._normal(hd.v, f)
        c = kit._center(hd.v, f)
        if n.y < -0.5 and c.z < 0.082:
            hd.m[i] = 1
    hd.add(kit.box_vf(-0.022, 0.022, -0.066, -0.035, 0.008, 0.04, top=(0.8, 0.7), shift=(0.0, 0.004)), 2)
    head = fig.part("head", hd, [fur, face, pale], "body", (0.0, -0.028, 0.212), (0.0, 0.0, 0.0),
                    density=FUR_DENSITY)
    _face_uv(head, 0.046, -0.02, 0.09)
    for sx, key in ((1, "ear_l"), (-1, "ear_r")):
        ear = MeshData()
        ear.add(kit.lathe([(0.0, 0.02, 0.011), (0.046, 0.002, 0.002)], 4, 0.0, top=False), 0)
        ear.add(kit.lathe([(0.004, 0.012, 0.004, 0.0, -0.009), (0.034, 0.002, 0.002, 0.0, -0.009)], 4, 0.0,
                          top=False, bottom=False), 1)
        fig.part(key, ear, [fur, pink], "head", (sx * 0.03, 0.002, 0.068), (math.radians(-8), math.radians(-sx * 18), 0.0),
                 density=FUR_DENSITY)

    # the tail: six segments curling round the right side to the front paws
    parent = "body"
    loc = (0.0, 0.118, 0.022)
    turns = [(85, 0), (0, 34), (0, 36), (0, 36), (10, 30), (16, 22)]
    radius = 0.019
    for i, (rx, ry) in enumerate(turns):
        r1 = radius * (1 - 0.1 * (i + 1))
        seg = MeshData().add(kit.lathe([(-0.064, r1, r1), (0.004, radius * (1 - 0.1 * i), radius * (1 - 0.1 * i))], 6, 0.0))
        key = "tail_%d" % i
        fig.part(key, seg, [fur], parent, loc, (math.radians(rx), math.radians(ry), 0.0), density=FUR_DENSITY)
        parent, loc = key, (0.0, 0.0, -0.062)

    # motion
    anim_ = anim
    t4, t5 = fig.objs["tail_4"], fig.objs["tail_5"]
    anim_.wave(t4, "rotation_euler", t4.rotation_euler[1], math.radians(10), cycles=2, index=1)
    anim_.wave(t5, "rotation_euler", t5.rotation_euler[1], math.radians(18), cycles=2, index=1, phase_offset=0.12)
    anim_.wave(t5, "rotation_euler", t5.rotation_euler[0], math.radians(14), cycles=3, index=0, phase_offset=0.3)
    h = fig.objs["head"]
    anim_.smooth(h, "rotation_euler", [(0, 0.0), (40, 0.0), (58, math.radians(28)), (120, math.radians(28)),
                                       (140, math.radians(4)), (200, math.radians(-16)), (250, math.radians(-16)),
                                       (270, 0.0)], index=2)
    anim_.smooth(h, "rotation_euler", [(0, 0.0), (58, math.radians(-6)), (120, math.radians(-6)), (150, 0.0)], index=0)
    e = fig.objs["ear_l"]
    base = e.rotation_euler[1]
    anim_.smooth(e, "rotation_euler", [(0, base), (160, base), (163, base + math.radians(-25)), (168, base),
                                       (171, base + math.radians(-20)), (176, base)], index=1)
    b = fig.objs["body"]
    anim_.wave(b, "rotation_euler", 0.0, math.radians(1.0), cycles=4, index=0)
    return fig
