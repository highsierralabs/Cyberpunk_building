"""Lamps of the stairway: point lights tagged `cpb_module_light`, emissive lenses, and
their periodic flicker (`core.anim`), the lens and its light keyed alike."""
import bpy

from cpb.core import anim, materials as cm, palette
from cpb.core.scene import tag

from . import textures as T


def point_light(ctx, name, loc, color, energy, kind, seed, radius=0.06):
    ld = bpy.data.lights.new(ctx.name(name), "POINT")
    ld.color = palette.linear(color)
    ld.energy = energy if kind != "dead" else 0.0
    ld.shadow_soft_size = radius
    lo = bpy.data.objects.new(ctx.name(name), ld)
    ctx.link(lo)
    lo.location = loc
    tag(lo, "cpb_module_light", "lamp")
    if kind == "blink":
        anim.write_pattern(ld, "energy", blink_pattern(energy))
    elif kind in ("buzz", "stutter"):
        anim.flicker(ld, "energy", seed, kind=kind, on=energy, off=energy * 0.03)
    return lo


def blink_pattern(on, period=96, lit=60):
    """On for `lit` frames of every `period` (which divides the loop), nearly off for the rest:
    a door light on a failing timer."""
    return [on if (i % period) < lit else on * 0.02 for i in range(anim.LOOP_FRAMES)]


def lens_material(ctx, key, color, kind, seed, strength=6.0):
    """An emissive lens for a lamp, flickering like its light."""
    name = ctx.name("lens_" + key)
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    im = T.img("lens_" + key, T.lamp_lens(color))
    mat = cm.emissive_backdrop(name, im, strength=0.0 if kind == "dead" else strength)
    sock = cm.emission_socket(mat)
    if kind == "blink":
        anim.write_pattern(sock, "default_value", blink_pattern(strength))
    elif kind in ("buzz", "stutter"):
        anim.flicker(sock, "default_value", seed, kind=kind, on=strength, off=strength * 0.03)
    return mat
