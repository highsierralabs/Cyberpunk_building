"""Rain, splashes and drips, all moved by Geometry Nodes from the Scene Time frame, all
exactly periodic over the loop (`gn.loop_time`).

- `atmos.rain` (tagged `cpb_rain`): thin streak quads, seeded, in a column RAIN_H tall over
  the street and sidewalk in front of the building. Each streak falls
  `floored_mod(zc - Z0 - s, H) + Z0` with s = frame-in-loop * RAIN_WRAPS * H / LOOP_FRAMES,
  slanted a little by the wind; RAIN_WRAPS is odd (see `params`). Streaks are hidden
  where something shelters them (the stair, the umbrella: `params.RAIN_SHELTERS`) and
  within `params.RAIN_NEAR` of the active camera.
- `atmos.splashes` (tagged `cpb_instancer`): small crowns on the sidewalk and the road that
  open and vanish, each on its own period (a divisor of the loop) and phase.
- `atmos.drips` (tagged `cpb_instancer`): drops that swell under the café awning's front
  edge (`core.layout.AWNING_EDGE`), fall under gravity and stretch, and splash on the
  sidewalk below (their splashes are in `atmos.drip_splashes`), timed to land: on its last
  falling frame a drop's tip is on the sidewalk (`drip_fall`).
"""
import math

import bpy
import numpy as np

from cpb.core import anim, layout, palette
from cpb.core.scene import tag

from . import gn, params

RAIN_EMISSION = 0.035
RAIN_ALPHA = 0.45
SPLASH_EMISSION = 0.2
DRIP_EMISSION = 0.3
DRIP_LEN, DRIP_W = 0.055, 0.016
"""A hanging drop's length and width (m)."""
DRIP_STRETCH = 7.0
"""A falling drop is (1 + DRIP_STRETCH * t) times its length after t seconds of fall."""


# ----------------------------------------------------------------------------- materials


def _attr_node(nt, name):
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_type = "GEOMETRY"
    a.attribute_name = name
    return a


def water_material(name, color="#b8c8e8", emission=0.12, alpha=0.45, fade_attr=None):
    """Water streaks and splashes: a glossy, half-transparent pale surface with a faint glow
    of its own, so a drop reads against the dark and flashes where a light catches it.
    fade_attr: a point attribute (0..1) that scales its opacity (splashes, drips)."""
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    L = nt.links
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.name = "cpb_bsdf"
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    b.inputs["Base Color"].default_value = palette.rgba(color)
    b.inputs["Roughness"].default_value = 0.18
    b.inputs["IOR"].default_value = 1.33
    b.inputs["Emission Color"].default_value = palette.rgba(color)
    b.inputs["Emission Strength"].default_value = emission
    if fade_attr is None:
        b.inputs["Alpha"].default_value = alpha
    else:
        a = _attr_node(nt, fade_attr)
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.use_clamp = True
        mul.inputs[1].default_value = alpha
        L.new(a.outputs["Fac"], mul.inputs[0])
        L.new(mul.outputs[0], b.inputs["Alpha"])
    L.new(b.outputs[0], out.inputs["Surface"])
    m.diffuse_color = palette.rgba(color, 0.4)
    return m


# ----------------------------------------------------------------------------- rain


def _streaks(rng, n):
    """(verts (4n, 3), faces (n, 4), zc (4n,)) of n streak quads at random places."""
    x = rng.uniform(*params.RAIN_X, n)
    y = rng.uniform(*params.RAIN_Y, n)
    z = rng.uniform(params.RAIN_Z0, params.RAIN_Z0 + params.RAIN_H, n)
    ln = rng.uniform(*params.RAIN_LEN, n)
    wd = params.RAIN_WIDTH * rng.uniform(0.75, 1.3, n)
    yaw = rng.uniform(-0.35, 0.35, n)
    d = np.array([params.RAIN_WIND, 0.0, -1.0])
    d = d / np.linalg.norm(d)
    # facing roughly the street (-Y), turned a little about Z
    face = np.stack([np.sin(yaw), -np.cos(yaw), np.zeros(n)], axis=1)
    perp = np.cross(np.broadcast_to(d, (n, 3)), face)
    perp /= np.linalg.norm(perp, axis=1, keepdims=True)
    c = np.stack([x, y, z], axis=1)
    hl = (ln / 2)[:, None] * d[None, :]
    hw = (wd / 2)[:, None] * perp
    v = np.empty((n, 4, 3))
    v[:, 0] = c - hl - hw
    v[:, 1] = c - hl + hw
    v[:, 2] = c + hl + hw
    v[:, 3] = c + hl - hw
    faces = np.arange(4 * n).reshape(n, 4)
    return v.reshape(-1, 3), faces, np.repeat(c, 4, axis=0)


def _inside(g, x, y, z, box):
    """1 where (x, y, z) is inside a layout.Box, else 0 (GN field)."""
    t = g.math("MULTIPLY", g.math("GREATER_THAN", x, box.x0), g.math("LESS_THAN", x, box.x1))
    t = g.math("MULTIPLY", t, g.math("MULTIPLY", g.math("GREATER_THAN", y, box.y0), g.math("LESS_THAN", y, box.y1)))
    return g.math("MULTIPLY", t, g.math("MULTIPLY", g.math("GREATER_THAN", z, box.z0), g.math("LESS_THAN", z, box.z1)))


def _rain_graph(ctx):
    """Each streak's centre c (point attribute atmos_c) falls to
    zn = floored_mod(cz - Z0 - s, H) + Z0, drifting -RAIN_WIND x (zn - cz) along X; a streak
    whose centre is in a shelter (params.RAIN_SHELTERS) collapses to its centre (invisible)."""
    g = gn.Graph(ctx.name("rain_fall"))
    geo, out = g.io()
    shift = params.RAIN_WRAPS * params.RAIN_H / anim.LOOP_FRAMES
    p = gn.loop_time(g)                                   # 0 .. 287, exact
    s = g.math("MULTIPLY", p, shift)
    c = g.attr("atmos_c", "FLOAT_VECTOR")
    cx, cy, cz = g.sep(c)
    u = g.math("SUBTRACT", g.math("SUBTRACT", cz, params.RAIN_Z0), s)
    zn = g.math("ADD", g.math("FLOORED_MODULO", u, params.RAIN_H), params.RAIN_Z0)
    dz = g.math("SUBTRACT", zn, cz)
    dx = g.math("MULTIPLY", dz, -params.RAIN_WIND)
    xn = g.math("ADD", cx, dx)
    hidden = 0.0
    for box in params.RAIN_SHELTERS:
        hidden = g.math("MAXIMUM", hidden, _inside(g, xn, cy, zn, box))
    # a streak right in front of the lens would be a huge blurred bar: none nearer than
    # RAIN_NEAR to the active camera (whichever camera renders; periodic as the camera is)
    near = g.math("LESS_THAN", g.vmath("DISTANCE", g.xyz(xn, cy, zn), g.camera_location()), params.RAIN_NEAR)
    hidden = g.math("MAXIMUM", hidden, near)
    keep = g.math("SUBTRACT", 1.0, hidden)
    rel = g.vmath("SUBTRACT", g.position(), c)
    # new position = c + (dx, 0, dz) + rel * keep
    off = g.vmath("ADD", g.xyz(dx, 0.0, dz), g.vmath("SCALE", rel, scale=g.math("SUBTRACT", keep, 1.0)))
    geo = g.set_position(geo, offset=off)
    g.links.new(geo, out.inputs[0])
    return g


def build_rain(ctx):
    rng = ctx.child_rng("rain")
    nrng = np.random.default_rng(rng.randrange(1 << 30))
    v, f, c = _streaks(nrng, params.RAIN_COUNT)
    mat = water_material(ctx.name("rain"), emission=RAIN_EMISSION, alpha=RAIN_ALPHA)
    o = params.scatter_mesh(ctx, "rain", v, f, {"atmos_c": c}, mat)
    gn.modifier(o, _rain_graph(ctx), "rain_fall")
    o.visible_shadow = False
    tag(o, "cpb_rain", True)
    return o


# ----------------------------------------------------------------------------- splashes


CROWN_SPIKES = 7


def _crowns(rng, centres, size):
    """A crown of CROWN_SPIKES thin spikes (triangles) at each centre, splayed outward:
    (verts, faces, centre per vert). T09 (P-17): four tall spikes read as "V" marks from the
    street camera; seven lower ones read as a splash's crown."""
    n = len(centres)
    k = CROWN_SPIKES
    step = 2 * math.pi / k
    ang = rng.uniform(0, step, n)[:, None] + np.arange(k)[None, :] * step
    r = size * rng.uniform(0.7, 1.3, (n, 1)) * np.ones((1, k))
    h = size * 0.85 * rng.uniform(0.7, 1.3, (n, 1)) * np.ones((1, k))
    w = size * 0.18
    c = np.repeat(centres[:, None, :], k, axis=1)
    cs, sn = np.cos(ang), np.sin(ang)
    tip = c + np.stack([cs * r, sn * r, h], axis=2)
    b0 = c + np.stack([-sn * w, cs * w, np.zeros_like(r)], axis=2)
    b1 = c + np.stack([sn * w, -cs * w, np.zeros_like(r)], axis=2)
    v = np.stack([b0, b1, tip], axis=2).reshape(-1, 3)
    faces = np.arange(len(v)).reshape(-1, 3)
    cv = np.repeat(centres, k * 3, axis=0)
    return v, faces, cv


def _pulse_graph(ctx, name, kind):
    """Splashes ('splash': grow fast, fade, vanish) and drips ('drip': hang and swell, then
    fall, stretching). Reads point attributes atmos_c (centre), atmos_ph (phase, frames),
    atmos_per (period, frames), and for drips atmos_tf (fall frames: the drop lets go at
    per - tf and is last seen falling tf - 1 frames later) and atmos_g (its acceleration,
    m/s^2, from `drip_fall`)."""
    g = gn.Graph(ctx.name(name))
    geo, out = g.io()
    c = g.attr("atmos_c", "FLOAT_VECTOR")
    tau = gn.loop_time(g, g.attr("atmos_ph"), g.attr("atmos_per"))   # integer frames
    rel = g.vmath("SUBTRACT", g.position(), c)
    if kind == "splash":
        t = g.math("DIVIDE", tau, g.attr("atmos_per"))
        grow = g.map_range(t, 0.0, 0.18, 0.25, 1.0)
        alive = g.math("LESS_THAN", t, 0.42)
        scale = g.math("MULTIPLY", grow, alive)
        fade = g.math("MULTIPLY", alive, g.map_range(t, 0.08, 0.42, 1.0, 0.0))
        off = g.vmath("SCALE", rel, scale=g.math("SUBTRACT", scale, 1.0))
    else:
        per, tf = g.attr("atmos_per"), g.attr("atmos_tf")
        start = g.math("SUBTRACT", per, tf)                 # frame it lets go
        fall = g.math("MAXIMUM", g.math("SUBTRACT", tau, start), 0.0)
        ts = g.math("DIVIDE", fall, float(anim.FPS))         # seconds falling
        dz = g.math("MULTIPLY", g.math("MULTIPLY", ts, ts), g.math("MULTIPLY", g.attr("atmos_g"), -0.5))
        swell = g.map_range(tau, 0.0, start, 0.35, 1.0)      # hangs and grows
        stretch = g.math("MULTIPLY_ADD", ts, DRIP_STRETCH, 1.0)   # longer as it speeds up
        rx, ry, rz = g.sep(rel)
        loc = g.xyz(g.math("MULTIPLY", rx, swell), g.math("MULTIPLY", ry, swell),
                    g.math("MULTIPLY", g.math("MULTIPLY", rz, swell), stretch))
        off = g.vmath("ADD", g.vmath("SUBTRACT", loc, rel), g.xyz(0.0, 0.0, dz))
        fade = g.map_range(tau, 0.0, 6.0, 0.3, 1.0)
    geo = g.set_position(geo, offset=off)
    geo = g.store(geo, "atmos_fade", fade)
    g.links.new(geo, out.inputs[0])
    return g


def _periods(rng, n, choices):
    per = rng.choice(np.array(choices, dtype=np.float64), n)
    ph = np.floor(rng.uniform(0, 1, n) * per)
    return per, ph


def build_splashes(ctx):
    rng = np.random.default_rng(ctx.child_rng("splashes").randrange(1 << 30))
    n = params.SPLASH_COUNT
    # 35% on the sidewalk (outside the awning and galleries), 65% on the road
    ns = int(n * 0.35)
    sx = rng.uniform(-20.0, 20.0, ns)
    sy = rng.uniform(layout.STREET["sidewalk"].y0 + 0.1, -1.8, ns)
    # not under the stair and its galleries
    under = (sx > layout.STAIR_FOOTPRINT.x0) & (sx < layout.STAIR_FOOTPRINT.x1) & (sy > layout.STAIR_FOOTPRINT.y0)
    sy[under] = rng.uniform(layout.STREET["sidewalk"].y0 + 0.1, layout.STAIR_FOOTPRINT.y0 - 0.05, int(under.sum()))
    sz = np.full(ns, layout.SIDEWALK_Z + 0.004)
    nr = n - ns
    rx = rng.uniform(-22.0, 22.0, nr)
    ry = rng.uniform(layout.STREET["road"].y0 + 0.2, layout.STREET["gutter"].y1, nr)
    rz = np.full(nr, layout.STREET_Z + 0.004)
    centres = np.concatenate([np.stack([sx, sy, sz], 1), np.stack([rx, ry, rz], 1)])
    v, f, cv = _crowns(rng, centres, 0.036)
    per, ph = _periods(rng, n, params.SPLASH_PERIODS)
    k = len(v) // n
    mat = water_material(ctx.name("splash"), emission=SPLASH_EMISSION, alpha=0.8, fade_attr="atmos_fade")
    o = params.scatter_mesh(ctx, "splashes", v, f, {"atmos_c": cv, "atmos_ph": np.repeat(ph, k),
                                                     "atmos_per": np.repeat(per, k)}, mat)
    gn.modifier(o, _pulse_graph(ctx, "splash_pulse", "splash"), "splash_pulse")
    o.visible_shadow = False
    tag(o, "cpb_instancer", True)
    return o


def drip_points(rng):
    """Where the awning drips: x along AWNING_EDGE at irregular spacing; returns (x array, y, z)."""
    (x0, y, z), (x1, _, _) = layout.AWNING_EDGE
    xs, x = [], x0 + 0.08
    while x < x1 - 0.05:
        xs.append(x)
        x += rng.uniform(*params.DRIP_SPACING)
    return np.array(xs), y - 0.012, z - 0.03


def drip_fall(top_z, ground_z=layout.SIDEWALK_Z, length=DRIP_LEN):
    """(tf, acc) for a drop hanging from top_z: it falls on tf - 1 frames (the whole frames
    nearest its fall time under params.G), and acc (m/s^2, within a few per cent of G) puts
    its stretched tip exactly on ground_z on the last of them, so it reaches the sidewalk
    the frame before its splash starts."""
    half = length / 2
    cz = top_z - half
    # tip after t seconds: cz - half * (1 + DRIP_STRETCH * t) - G t^2 / 2 = ground_z
    a, b, c = 0.5 * params.G, half * DRIP_STRETCH, half - (cz - ground_z)
    t_g = (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)
    n = max(1, int(round(t_g * anim.FPS)))
    ts = n / float(anim.FPS)
    acc = 2.0 * (cz - half * (1.0 + DRIP_STRETCH * ts) - ground_z) / (ts * ts)
    return n + 1, acc


def build_drips(ctx):
    rng = np.random.default_rng(ctx.child_rng("drips").randrange(1 << 30))
    xs, y, z = drip_points(rng)
    n = len(xs)
    nf, acc = drip_fall(z)
    tf = np.full(n, nf)
    per, ph = _periods(rng, n, params.DRIP_PERIODS)
    # a drop: a thin diamond (two triangles in one quad), hanging under its point
    L, W = DRIP_LEN, DRIP_W
    c = np.stack([xs, np.full(n, y), np.full(n, z - L / 2)], axis=1)
    v = np.empty((n, 4, 3))
    v[:, 0] = c + [0, 0, L / 2]
    v[:, 1] = c + [W / 2, 0, -L / 6]
    v[:, 2] = c + [0, 0, -L / 2]
    v[:, 3] = c + [-W / 2, 0, -L / 6]
    faces = np.arange(4 * n).reshape(n, 4)
    mat = water_material(ctx.name("drip"), emission=DRIP_EMISSION, alpha=0.85, fade_attr="atmos_fade")
    attrs = {"atmos_c": np.repeat(c, 4, axis=0), "atmos_ph": np.repeat(ph, 4), "atmos_per": np.repeat(per, 4),
             "atmos_tf": np.repeat(tf, 4), "atmos_g": np.full(4 * n, acc)}
    o = params.scatter_mesh(ctx, "drips", v.reshape(-1, 3), faces, attrs, mat)
    gn.modifier(o, _pulse_graph(ctx, "drip_fall", "drip"), "drip_fall")
    o.visible_shadow = False
    tag(o, "cpb_instancer", True)
    # their splashes, landing when they do (t = 0 of the splash is the drop's landing)
    ground = np.stack([xs, np.full(n, y), np.full(n, layout.SIDEWALK_Z + 0.004)], axis=1)
    sv, sf, scv = _crowns(rng, ground, 0.05)
    k = len(sv) // n
    smat = water_material(ctx.name("splash"), emission=SPLASH_EMISSION, alpha=0.8, fade_attr="atmos_fade")
    s = params.scatter_mesh(ctx, "drip_splashes", sv, sf, {"atmos_c": scv, "atmos_ph": np.repeat(ph, k),
                                                           "atmos_per": np.repeat(per, k)}, smat)
    gn.modifier(s, _Wrap(ctx.name("splash_pulse")), "splash_pulse")
    s.visible_shadow = False
    tag(s, "cpb_instancer", True)
    return o, s


class _Wrap:
    """An existing node group, shaped like a `gn.Graph` for `gn.modifier`."""

    def __init__(self, name):
        self.ng = bpy.data.node_groups[name]


def build(ctx):
    rain = build_rain(ctx)
    splashes = build_splashes(ctx)
    drips, drip_splashes = build_drips(ctx)
    return rain, splashes, drips, drip_splashes
