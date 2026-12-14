"""street.mats: the street's materials, get-or-create by name (`street.<key>`), made from
`street.tex` canvases through the kit's factories. The wet ground reads the one puddle
mask by world position (not by UV), so puddles lie where `tex.PUDDLES` puts them on every
ground piece, whatever its UVs."""
import bpy

from cpb.core import anim, materials as M, palette

from . import tex


def _get(ctx, key):
    return bpy.data.materials.get(ctx.name(key))


def surf(ctx, key, draw, roughness=0.8, metallic=0.0, strength=0.0, alpha=False):
    """A pixel surface from draw() (a Canvas, or (colour, emission or None))."""
    m = _get(ctx, key)
    if m:
        return m
    name = ctx.name(key)
    out = draw()
    col, em = out if isinstance(out, tuple) else (out, None)
    img = col.to_image(name)
    emi = em.to_image(name + "_emit") if em is not None else None
    return M.pixel_surface(name, img, roughness=roughness, metallic=metallic, emission_image=emi,
                           emission_strength=strength if emi is not None else 0.0, alpha=alpha)


def flat(ctx, key, color, roughness=0.6, metallic=0.0):
    """A plain colour (small parts: tyres, cables, bolts)."""
    return _get(ctx, key) or M.plain(ctx.name(key), color, roughness, metallic)


def glow(ctx, key, color, strength=8.0):
    """A module-owned emission (lamp heads, LEDs)."""
    return _get(ctx, key) or M.neon(color, strength, name=ctx.name(key))


def puddle_image(ctx):
    name = ctx.name("puddles")
    return bpy.data.images.get(name) or tex.puddle_mask().to_image(name, data=True)


def wet(ctx, key, draw, rough_dry=0.5, rough_wet=0.02, darken=0.45, ripples=True):
    """Wet ground (`core.materials.wet_ground`) whose puddle mask is read at the world
    position through `tex.PUDDLE`."""
    m = _get(ctx, key)
    if m:
        return m
    name = ctx.name(key)
    img = draw().to_image(name)
    m = M.wet_ground(name, img, puddle_image(ctx), rough_dry, rough_wet, darken)
    nt = m.node_tree
    pn = nt.nodes.get("cpb_puddles")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    geo.location = (-900, -300)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.vector_type = "POINT"
    mp.location = (-650, -300)
    P = tex.PUDDLE
    mp.inputs["Location"].default_value = (-P["x0"] / P["w"], -P["y0"] / P["h"], 0.0)
    mp.inputs["Scale"].default_value = (1.0 / P["w"], 1.0 / P["h"], 1.0)
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], pn.inputs["Vector"])
    if ripples:
        _ripples(ctx, m, geo, pn)
    return m


RIPPLE_FRAMES = 8
RIPPLE_HOLD = 4
RIPPLE_TILE = 1.0
"""Ripples: an 8-frame sprite sheet of ring normals over a 1 m tile, each frame held 4 loop
frames (a 32-frame cycle, 9 times a loop: odd, so frame 145 differs from frame 1), tilting
the wet ground's normal in the puddles."""


def ripple_image(ctx):
    name = ctx.name("ripples")
    im = bpy.data.images.get(name)
    if im is None:
        im = tex.ripple_normals(RIPPLE_FRAMES).to_image(name, data=True, sprite_sheet=True)
        im["cpb_frames"] = RIPPLE_FRAMES
    return im


def _ripples(ctx, m, geo, mask_node):
    """Rings spreading in the puddles: a stepped sprite-sheet frame index (core.anim, so
    the loop repeats exactly) picks the frame of world-space normals, applied with the
    puddle mask as strength."""
    nt = m.node_tree
    L = nt.links
    bsdf = nt.nodes.get(M.NODE_BSDF)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.vector_type = "POINT"
    mp.inputs["Scale"].default_value = (1.0 / RIPPLE_TILE, 1.0 / RIPPLE_TILE, 1.0)
    L.new(geo.outputs["Position"], mp.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    L.new(mp.outputs["Vector"], sep.inputs["Vector"])
    fx = nt.nodes.new("ShaderNodeMath")
    fx.operation = "FRACT"
    L.new(sep.outputs["X"], fx.inputs[0])
    val = nt.nodes.new("ShaderNodeValue")
    val.name = "street_ripple_frame"
    val.label = "ripple frame"
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    L.new(fx.outputs[0], add.inputs[0])
    L.new(val.outputs[0], add.inputs[1])
    div = nt.nodes.new("ShaderNodeMath")
    div.operation = "DIVIDE"
    div.inputs[1].default_value = float(RIPPLE_FRAMES)
    L.new(add.outputs[0], div.inputs[0])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    L.new(div.outputs[0], comb.inputs["X"])
    L.new(sep.outputs["Y"], comb.inputs["Y"])
    t = M.image_node(nt, ripple_image(ctx), name="street_ripples", location=(-400, -900))
    L.new(comb.outputs["Vector"], t.inputs["Vector"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.space = "WORLD"
    L.new(t.outputs["Color"], nm.inputs["Color"])
    only = nt.nodes.new("ShaderNodeMapRange")  # puddles only, not the damp asphalt
    only.clamp = True
    only.inputs["From Min"].default_value = 0.7
    only.inputs["From Max"].default_value = 1.0
    L.new(mask_node.outputs["Color"], only.inputs["Value"])
    L.new(only.outputs["Result"], nm.inputs["Strength"])
    L.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    anim.stepped(val.outputs[0], "default_value", [float(i) for i in range(RIPPLE_FRAMES)], hold=RIPPLE_HOLD)


def flicker_emission(mat, seed, kind="buzz", low=0.25):
    """Flicker a pixel surface's emission strength over the loop (Principled BSDF)."""
    b = mat.node_tree.nodes.get(M.NODE_BSDF)
    s = b.inputs["Emission Strength"]
    on = s.default_value
    anim.flicker(s, "default_value", seed, kind=kind, on=on, off=on * low)
    return mat


def lin(name):
    return palette.linear(name)
