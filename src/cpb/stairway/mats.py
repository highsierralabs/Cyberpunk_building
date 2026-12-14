"""The stairway's materials, made once per build: `M(ctx)` returns a dict by short name.
Each wears a pixel texture from `textures` (Closest, packed). Names `stairway.<name>`."""
from cpb.core import materials as cm

from . import textures as T


def _surf(ctx, name, canvas, roughness=0.8, metallic=0.0, alpha=False):
    im = T.img(name, canvas)
    return cm.pixel_surface(ctx.name(name), im, roughness=roughness, metallic=metallic, alpha=alpha)


def _metal(ctx, name, canvas, roughness=0.45):
    return cm.metal(ctx.name(name), image=T.img(name, canvas), roughness=roughness)


def M(ctx):
    """Every shared material of the module, by short name."""
    m = {}
    m["tread"] = _metal(ctx, "tread", T.tread(), 0.5)
    m["plate"] = _metal(ctx, "plate", T.plate(), 0.5)
    m["steel"] = _surf(ctx, "steel", T.steel(), 0.55, 0.3)
    m["steel_grey"] = _surf(ctx, "steel_grey", T.steel("#3e444c", "steel_grey"), 0.5, 0.4)
    m["wire"] = _surf(ctx, "wire", T.mesh_wire(), 0.5, 0.5, alpha=True)
    m["corrugated"] = _surf(ctx, "corrugated", T.corrugated(), 0.5, 0.4)
    for k in (0, 1):
        # the walkway: wet along its open front, where rain blows in under the slab above
        m["slab_top%d" % k] = cm.wet_ground(ctx.name("slab_top%d" % k), T.img("slab_top%d" % k, T.slab_top(k)),
                                           T.img("puddles%d" % k, T.puddles(k), data=True),
                                           roughness_dry=0.65, roughness_wet=0.04, wet_darken=0.6)
    m["concrete"] = _surf(ctx, "concrete", T.concrete(0), 0.85)
    m["concrete_dark"] = _surf(ctx, "concrete_dark", T.concrete(1, "#2c2e35"), 0.9)
    m["fascia"] = _surf(ctx, "fascia", T.fascia(), 0.7)
    m["frame"] = _surf(ctx, "frame", T.frame(), 0.5, 0.4)
    m["cable"] = _surf(ctx, "cable", T.C(4, 4, "#101114").dither("#2a2c30", 0.3, seed=3), 0.35)
    for k in range(4):
        m["sticker%d" % k] = _surf(ctx, "sticker%d" % k, T.sticker_sheet(T._rng("sticker%d" % k)), 0.4)
    m["door_side"] = _surf(ctx, "door_side", T.door_side(), 0.5, 0.4)
    return m
