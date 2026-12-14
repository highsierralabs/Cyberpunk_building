"""The night: a near-black blue world with a faint city skyglow low in the sky and a few
dim clouds catching it, and a dim, cold moon. The world is `atmos.world`; the moon is a sun
lamp `atmos.moon` (tagged `cpb_module_light = "moon"`)."""
import math

import bpy

from cpb.core import palette, render
from cpb.core.materials import sock
from cpb.core.scene import tag

ZENITH = "#020309"
HORIZON = "#17152c"
"""The skyglow at the horizon: violet-blue, the city's light on the cloud base."""
CLOUD = "#2b2547"
MOON_COLOR = "#9db4ff"
MOON_ENERGY = 0.16
"""W/m^2: a moonlit night, enough to model the facades' edges and the rain."""


def build_world(ctx):
    name = ctx.name("world")
    w = bpy.data.worlds.get(name) or bpy.data.worlds.new(name)
    nt = w.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_WORLD":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    L = nt.links
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sep.inputs["Vector"])
    # height in the sky: 1 at the horizon, 0 high up (a glow that hugs the rooftops)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value = 0.55
    mr.inputs["From Max"].default_value = -0.02
    mr.inputs["To Min"].default_value = 0.0
    mr.inputs["To Max"].default_value = 1.0
    L.new(sep.outputs["Z"], mr.inputs["Value"])
    # clouds: a broad noise on the direction, lit only where the glow is
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.2
    noise.inputs["Detail"].default_value = 3.0
    noise.inputs["Roughness"].default_value = 0.55
    L.new(tc.outputs["Generated"], noise.inputs["Vector"])
    cl = nt.nodes.new("ShaderNodeMapRange")
    cl.inputs["From Min"].default_value = 0.45
    cl.inputs["From Max"].default_value = 0.72
    L.new(noise.outputs["Fac"], cl.inputs["Value"])
    sky = nt.nodes.new("ShaderNodeMix")
    sky.data_type = "RGBA"
    L.new(mr.outputs["Result"], sock(sky.inputs, "Factor_Float"))
    sock(sky.inputs, "A_Color").default_value = palette.rgba(ZENITH)
    sock(sky.inputs, "B_Color").default_value = palette.rgba(HORIZON)
    # cloud amount, strongest in the glow band
    cf = nt.nodes.new("ShaderNodeMath")
    cf.operation = "MULTIPLY"
    L.new(cl.outputs["Result"], cf.inputs[0])
    cg = nt.nodes.new("ShaderNodeMath")
    cg.operation = "MULTIPLY_ADD"
    cg.inputs[1].default_value = 0.7
    cg.inputs[2].default_value = 0.3
    L.new(mr.outputs["Result"], cg.inputs[0])
    L.new(cg.outputs[0], cf.inputs[1])
    clouds = nt.nodes.new("ShaderNodeMix")
    clouds.data_type = "RGBA"
    clouds.blend_type = "SCREEN"
    L.new(cf.outputs[0], sock(clouds.inputs, "Factor_Float"))
    L.new(sock(sky.outputs, "Result_Color"), sock(clouds.inputs, "A_Color"))
    sock(clouds.inputs, "B_Color").default_value = palette.rgba(CLOUD)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.0
    L.new(sock(clouds.outputs, "Result_Color"), bg.inputs["Color"])
    L.new(bg.outputs["Background"], out.inputs["Surface"])
    w.color = palette.linear(ZENITH)
    ctx.scene.world = w
    return w


def build_moon(ctx):
    name = ctx.name("moon")
    lt = bpy.data.lights.new(name, "SUN")
    lt.energy = MOON_ENERGY
    lt.color = palette.linear(MOON_COLOR)
    lt.angle = math.radians(0.8)
    o = bpy.data.objects.new(name, lt)
    ctx.link(o)
    # high, from the front left: it rims the left of every box and the falling rain
    o.location = (-30.0, -40.0, 45.0)
    render.look_at(o, (0.0, 0.0, 0.0))
    # the moon does not light the fog: a moonlit haze is a grey veil over the whole frame;
    # the fog is lit by the neon, the windows and the lamps, which is where the halos are
    o.visible_volume_scatter = False
    tag(o, "cpb_module_light", "moon")
    return o


def build(ctx):
    return build_world(ctx), build_moon(ctx)
