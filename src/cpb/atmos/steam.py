"""Steam: card puffs (pixel-drawn, sampled Closest) that rise, swell, drift with the wind
and fade, from each street vent (`core.layout.STEAM_VENTS`) and from a rooftop exhaust
stack that this module stands on the roof (`params.ROOF_EXHAUST`).

Why the layout's positions and not T04's `street.vent_<n>` objects: `atmos` builds first
in the registry order (core.scene.MODULES), so no street object exists yet when it runs;
the layout is the shared authority both modules read.

Each puff is a quad facing the street with a random roll and one of four puff drawings.
Geometry Nodes move it from point attributes (atmos_c centre, atmos_ph phase, atmos_per
period, atmos_rise, atmos_grow, atmos_drift) on the loop clock (`gn.loop_time`), and store
atmos_fade for the material: exactly periodic. Objects `atmos.steam` and
`atmos.roof_steam` (tagged `cpb_instancer`), the stack `atmos.exhaust_stack`.
"""
import math

import bpy
import numpy as np

from cpb.core import geom, layout, materials, palette, pixel
from cpb.core.materials import sock
from cpb.core.scene import tag

from . import gn, params

PUFF = 64
"""Texels a side of one puff drawing; the atlas holds 2 x 2 of them (128 x 128). A puff
grows to about 2 m, so a texel is at most about 3 cm: the architecture's density."""
OPACITY = 0.6
"""How much of a puff's own light it shows (its alpha times this)."""
OCCLUSION = 0.3
"""How much of what is behind a puff it hides, per unit of opacity: steam scatters light on
more than it blocks, so a puff over a bright window brightens it rather than smudging it."""
EMISSION = 0.08
"""Steam's own faint glow (the city's light caught in it), beside what the lights give it."""
TRANSLUCENT = 0.8
"""Share of the lit part that is light passing through (steam glows when backlit)."""
BACKLIT_GAIN = 1.4
"""Translucency colour gain: forward scattering makes backlit steam brighter than its albedo."""


ALPHA_STEPS = 8.0
"""Alpha levels in a puff drawing (the dither breaks the edge between two levels)."""


def puff_atlas(seed):
    """A 64 x 64 canvas of four puffs: soft blobs in stepped alpha with a dithered rim."""
    c = pixel.Canvas(PUFF * 2, PUFF * 2, (0.86, 0.89, 0.95, 0.0))
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:PUFF, 0:PUFF].astype(np.float32) + 0.5
    bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16.0
    by = bayer[np.arange(PUFF)[:, None] % 4, np.arange(PUFF)[None, :] % 4]
    for k in range(4):
        d = np.zeros((PUFF, PUFF), np.float32)
        for _ in range(5):
            cx, cy = rng.uniform(0.31, 0.69) * PUFF, rng.uniform(0.34, 0.69) * PUFF
            r = rng.uniform(0.17, 0.3) * PUFF
            d = np.maximum(d, 1.0 - np.hypot(xx - cx, yy - cy) / r)
        d = np.clip(d, 0.0, 1.0)
        # alpha in ALPHA_STEPS steps, the edge between steps dithered: pixel-art smoke (T09,
        # P-27: four steps made a hard, diamond-patterned edge on a puff seen close)
        q = np.floor(d * ALPHA_STEPS + by * 0.999) / ALPHA_STEPS
        a = np.clip(q, 0.0, 1.0) * 0.9
        shade = 0.82 + 0.18 * np.clip(d * 1.4, 0, 1)
        ox, oy = (k % 2) * PUFF, (k // 2) * PUFF
        reg = c.a[oy:oy + PUFF, ox:ox + PUFF]
        reg[..., 0] = 0.80 * shade
        reg[..., 1] = 0.84 * shade
        reg[..., 2] = 0.92 * shade
        reg[..., 3] = a
    return c


def steam_material(ctx, image):
    """Additive-leaning steam: Transparent (dimmed by OCCLUSION x opacity) + the puff's lit
    colour (diffuse and translucent, scaled by opacity) + a faint glow (scaled by opacity).
    Opacity = texture alpha x the GN attribute atmos_fade x OPACITY."""
    name = ctx.name("steam")
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    L = nt.links

    def math(op, a, b, clamp=True):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if isinstance(v, bpy.types.NodeSocket):
                L.new(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return n.outputs[0]

    def scaled(color_sock, fac_sock, gain=1.0):
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        mx.clamp_result = False
        sock(mx.inputs, "Factor_Float").default_value = 1.0
        L.new(color_sock, sock(mx.inputs, "A_Color"))
        g = math("MULTIPLY", fac_sock, gain, clamp=False)
        L.new(g, sock(mx.inputs, "B_Color"))
        return sock(mx.outputs, "Result_Color")

    tex = materials.image_node(nt, image)
    fade = nt.nodes.new("ShaderNodeAttribute")
    fade.attribute_type = "GEOMETRY"
    fade.attribute_name = "atmos_fade"
    a = math("MULTIPLY", math("MULTIPLY", tex.outputs["Alpha"], fade.outputs["Fac"]), OPACITY)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    L.new(math("SUBTRACT", 1.0, math("MULTIPLY", a, OCCLUSION)), tr.inputs["Color"])
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    trl = nt.nodes.new("ShaderNodeBsdfTranslucent")
    L.new(scaled(tex.outputs["Color"], a), dif.inputs["Color"])
    L.new(scaled(tex.outputs["Color"], a, BACKLIT_GAIN), trl.inputs["Color"])
    lit = nt.nodes.new("ShaderNodeMixShader")
    lit.inputs[0].default_value = TRANSLUCENT
    L.new(dif.outputs[0], lit.inputs[1])
    L.new(trl.outputs[0], lit.inputs[2])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = palette.rgba("#8f98c0")
    L.new(math("MULTIPLY", a, EMISSION, clamp=False), em.inputs["Strength"])
    add1 = nt.nodes.new("ShaderNodeAddShader")
    L.new(tr.outputs[0], add1.inputs[0])
    L.new(lit.outputs[0], add1.inputs[1])
    add2 = nt.nodes.new("ShaderNodeAddShader")
    L.new(add1.outputs[0], add2.inputs[0])
    L.new(em.outputs[0], add2.inputs[1])
    L.new(add2.outputs[0], out.inputs["Surface"])
    m.diffuse_color = (0.8, 0.84, 0.92, 0.3)
    return m


def _rise_graph(ctx):
    g = gn.Graph(ctx.name("steam_rise"))
    geo, out = g.io()
    per = g.attr("atmos_per")
    t = g.math("DIVIDE", gn.loop_time(g, g.attr("atmos_ph"), per), per)    # 0 .. 1
    c = g.attr("atmos_c", "FLOAT_VECTOR")
    rel = g.vmath("SUBTRACT", g.position(), c)
    # rise eases out (fast at the vent, slowing as it cools); swell grows steadily
    ease = g.math("SUBTRACT", 1.0, g.math("POWER", g.math("SUBTRACT", 1.0, t), 1.7))
    rise = g.math("MULTIPLY", ease, g.attr("atmos_rise"))
    drift = g.math("MULTIPLY", g.math("MULTIPLY", t, t), g.attr("atmos_drift"))
    scale = g.math("MULTIPLY_ADD", t, g.attr("atmos_grow"), 1.0)
    lift = g.xyz(drift, g.math("MULTIPLY", drift, -0.25), rise)
    off = g.vmath("ADD", g.vmath("SCALE", rel, scale=g.math("SUBTRACT", scale, 1.0)), lift)
    fade = g.math("MINIMUM", g.map_range(t, 0.0, 0.12, 0.0, 1.0), g.map_range(t, 0.35, 1.0, 1.0, 0.0))
    # no puff on the lens: fade out near the active camera
    dist = g.vmath("DISTANCE", g.vmath("ADD", c, lift), g.camera_location())
    fade = g.math("MULTIPLY", fade, g.map_range(dist, params.STEAM_NEAR[0], params.STEAM_NEAR[1], 0.0, 1.0))
    geo = g.set_position(geo, offset=off)
    geo = g.store(geo, "atmos_fade", fade)
    g.links.new(geo, out.inputs[0])
    return g


def _cards(rng, sources):
    """Quads for puffs. sources: list of (centre (3,), count, period, size, rise, grow, drift).
    Returns verts, faces, uvs, attrs."""
    V, U, A = [], [], {k: [] for k in ("atmos_c", "atmos_ph", "atmos_per", "atmos_rise", "atmos_grow", "atmos_drift")}
    for centre, count, per, size, rise, grow, drift in sources:
        for i in range(count):
            ph = math.floor((i + rng.uniform(-0.3, 0.3)) * per / count) % per
            s = size * rng.uniform(0.8, 1.25)
            roll = rng.uniform(0, 2 * math.pi)
            cx = centre[0] + rng.uniform(-0.15, 0.15)
            cy = centre[1] + rng.uniform(-0.15, 0.15)
            cz = centre[2] + s * 0.35
            c = np.array([cx, cy, cz])
            cr, sr = math.cos(roll), math.sin(roll)
            for (dx, dz) in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)):
                rx, rz = (dx * cr - dz * sr) * s, (dx * sr + dz * cr) * s
                V.append((cx + rx, cy - 0.02 * i, cz + rz))
            k = int(rng.integers(0, 4))
            ox, oy = (k % 2) * 0.5, 0.5 - (k // 2) * 0.5
            U += [(ox, oy), (ox + 0.5, oy), (ox + 0.5, oy + 0.5), (ox, oy + 0.5)]
            for _ in range(4):
                A["atmos_c"].append(c)
                A["atmos_ph"].append(float(ph))
                A["atmos_per"].append(float(per))
                A["atmos_rise"].append(rise * rng.uniform(0.85, 1.15) if _ == 0 else A["atmos_rise"][-1])
                A["atmos_grow"].append(grow)
                A["atmos_drift"].append(drift)
    n = len(V) // 4
    attrs = {k: np.array(v, dtype=np.float32) for k, v in A.items()}
    return np.array(V), np.arange(4 * n).reshape(n, 4), np.array(U), attrs


def build_stack(ctx):
    """A low exhaust stack with a rain cap where the roof steam rises."""
    x, y, z = params.ROOF_EXHAUST
    img = pixel.Canvas(32, 32, "steel_dark").noise(0.25, seed=41)
    img.dither("rust", 0.35, seed=42, region=(0, 18, 32, 14)).rect(0, 4, 32, 2, "stain")
    mat = materials.metal(ctx.name("stack"), roughness=0.5, image=img.to_image(ctx.name("stack")))
    pipe = geom.prism(ctx, "exhaust_stack", 0.32, params.ROOF_STACK_H, (x, y, z), mat, sides=8)
    cap = geom.prism(ctx, "exhaust_cap", 0.55, 0.28, (x, y, z + params.ROOF_STACK_H + 0.18), mat, sides=8,
                     radius_top=0.0)
    collar = geom.prism(ctx, "exhaust_collar", 0.42, 0.18, (x, y, z), mat, sides=8)
    return pipe, cap, collar


def build(ctx):
    rng = np.random.default_rng(ctx.child_rng("steam").randrange(1 << 30))
    img = puff_atlas(int(rng.integers(0, 1 << 30))).to_image(ctx.name("puffs"))
    mat = steam_material(ctx, img)
    # road vents (in the street's slice) plume big; the sidewalk vent by the café stays small,
    # so it does not haze the storefront: (size, rise, grow, drift)
    shape = {True: (0.62, 3.2, 1.8, 0.8), False: (0.5, 2.6, 1.3, 0.6)}
    vents = [(np.array(p) + [0.0, 0.0, 0.02], params.STEAM_CARDS, params.STEAM_PERIOD)
             + shape[p[2] < layout.SIDEWALK_Z - 0.05] for p in layout.STEAM_VENTS]
    v, f, uv, attrs = _cards(rng, vents)
    uvs = uv  # one uv per vertex, loops in vertex order
    o = params.scatter_mesh(ctx, "steam", v, f, attrs, mat, uvs=uvs)
    g = _rise_graph(ctx)
    gn.modifier(o, g, "steam_rise")
    o.visible_shadow = False
    tag(o, "cpb_instancer", True)
    build_stack(ctx)
    x, y, z = params.ROOF_EXHAUST
    top = (x, y, z + params.ROOF_STACK_H + 0.05)
    rv, rf, ruv, rattrs = _cards(rng, [(np.array(top), 12, params.ROOF_PERIOD, 1.1, 6.5, 3.2, 2.2)])
    r = params.scatter_mesh(ctx, "roof_steam", rv, rf, rattrs, mat, uvs=ruv)
    gn.modifier(r, _Wrap(g.ng), "steam_rise")
    r.visible_shadow = False
    tag(r, "cpb_instancer", True)
    return o, r


class _Wrap:
    def __init__(self, ng):
        self.ng = ng
