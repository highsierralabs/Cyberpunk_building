"""The dev harness's neutral stage: a dark ground, a dim cool key and fill, a dark world;
optionally the pixel test wall and a ghost of the layout's massing (where every part of
the street goes), so one module can be seen alone. Everything is in `CPB_stage`, named
`stage.`; the stage is never part of the delivered build.
"""
import math

import bpy

from . import font, geom, layout, materials, palette, pixel, render
from .scene import make_ctx


def test_wall_canvas():
    """The test wall's 128 x 96 picture: one-texel checks, a colour ramp, text in every
    glyph of the font, the invented glyphs, and a frame: hard edges show at once."""
    c = pixel.Canvas(128, 96, "concrete_dark")
    for y in range(0, 16):
        for x in range(0, 128):
            if (x + y) % 2 == 0:
                c.pixel(x, y, "concrete_light")
    for i, name in enumerate(palette.NEON_SET):
        c.rect(2 + i * 13, 18, 12, 8, name)
    c.text("ABCDEFGHIJKLM", 2, 30, "neon_white")
    c.text("NOPQRSTUVWXYZ", 2, 40, "neon_white")
    c.text("0123456789.:!?", 2, 50, "neon_yellow")
    c.text(font.KANA_CHARS[:20], 2, 62, "neon_pink", spacing=1)
    c.text(font.KANA_CHARS[20:], 2, 72, "neon_cyan", spacing=1)
    c.dither("neon_blue", 0.25, region=(2, 84, 60, 10))
    c.dither("neon_green", 0.5, region=(64, 84, 62, 10))
    c.rect(0, 0, 128, 96, "neon_white", outline=True)
    return c


def build(sc=None, ground=True, lights=True, world=True, test_wall=False, massing=False):
    """Make the stage into CPB_stage. Returns the stage's Ctx."""
    sc = sc or bpy.context.scene
    ctx = make_ctx("stage", sc)
    if ground:
        g = pixel.Canvas(64, 64, "asphalt").noise(0.25, seed=11)
        mat = materials.pixel_surface("stage.ground", g.to_image("stage.ground"), roughness=0.55)
        geom.box(ctx, "ground", (80.0, 60.0, 0.2), (0.0, 0.0, layout.STREET_Z - 0.12), mat)
    if world:
        w = bpy.data.worlds.new("stage.world")
        bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs["Color"].default_value = palette.rgba("#1a2238")
        bg.inputs["Strength"].default_value = 1.0
        sc.world = w
    if lights:
        key = bpy.data.lights.new("stage.key", "AREA")
        key.energy = 30000.0
        key.size = 12.0
        key.color = palette.linear("#c8d4ff")
        ko = bpy.data.objects.new("stage.key", key)
        ctx.link(ko)
        ko.location = (-10.0, -16.0, 18.0)
        render.look_at(ko, (0.0, 2.0, 6.0))
        fill = bpy.data.lights.new("stage.fill", "AREA")
        fill.energy = 6000.0
        fill.size = 10.0
        fill.color = palette.linear("#ffd7b0")
        fo = bpy.data.objects.new("stage.fill", fill)
        ctx.link(fo)
        fo.location = (12.0, -10.0, 6.0)
        render.look_at(fo, (0.0, 0.0, 3.0))
    if test_wall:
        img = test_wall_canvas().to_image("stage.test_wall")
        mat = materials.pixel_surface("stage.test_wall", img, roughness=0.7, emission_image=img,
                                      emission_strength=0.6)
        # 128 x 96 texels at 32 a metre: 4 m x 3 m from x 0 and z 0, so the world-scaled
        # UVs show the picture exactly once
        geom.box(ctx, "test_wall", (4.0, 0.2, 3.0), (2.0, 0.1, 1.5), mat)
    if massing:
        _massing(ctx)
    return ctx


def _ghost(name, color, alpha=0.35):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = materials.plain(name, color, roughness=0.9)
    b = m.node_tree.nodes.get(materials.NODE_BSDF)
    b.inputs["Emission Color"].default_value = palette.rgba(color)
    b.inputs["Emission Strength"].default_value = 0.4
    b.inputs["Alpha"].default_value = alpha
    return m


def _massing(ctx):
    """Translucent boxes of the layout: building, bays, galleries, stair, slots, anchors."""
    L = layout
    geom.box_from(ctx, "m.building", L.Box(L.BUILDING.x0, L.BUILDING.x1, L.FACADE_DEPTH, L.BUILDING.y1,
                                           L.GROUND_FLOOR_H, L.EAVES_Z), _ghost("stage.m_build", "concrete_light", 0.6))
    for k, b in L.PIERS.items():
        geom.box_from(ctx, "m.pier_" + k, b, _ghost("stage.m_build", "concrete_light", 0.6))
    geom.box_from(ctx, "m.slab", L.SLAB_EDGE, _ghost("stage.m_build", "concrete_light", 0.6))
    geom.box_from(ctx, "m.cafe", L.CAFE_ROOM, _ghost("stage.m_cafe", "warm_lamp", 0.25))
    geom.box_from(ctx, "m.storefront", L.STOREFRONT, _ghost("stage.m_glass", "neon_white", 0.15))
    geom.box_from(ctx, "m.awning", L.AWNING, _ghost("stage.m_cafe", "warm_lamp", 0.25))
    for g in L.GALLERIES:
        geom.box_from(ctx, "m.gallery_%d" % g.level, g.box, _ghost("stage.m_stair", "steel", 0.6))
    for i, fl in enumerate(L.STAIR.flights):
        for t in range(1, fl.risers):
            x0, x1, z = fl.tread(t)
            geom.box_from(ctx, "m.f%d_t%02d" % (i, t), L.Box(x0, x1, L.STAIR.lane_y0, L.STAIR.lane_y1, z - 0.05, z),
                          _ghost("stage.m_stair", "steel", 0.6))
    for i, b in enumerate(L.STAIR.landings):
        geom.box_from(ctx, "m.landing_%d" % i, b, _ghost("stage.m_stair", "steel", 0.6))
    for k, b in L.STREET.items():
        if k in ("opposite_wall",):
            geom.box_from(ctx, "m.street_" + k, b, _ghost("stage.m_street", "concrete", 0.8))
        else:
            geom.box_from(ctx, "m.street_" + k, b, _ghost("stage.m_street", "concrete", 0.8))
    for k, b in L.NEIGHBOURS.items():
        geom.box_from(ctx, "m.neighbour_" + k, b, _ghost("stage.m_street", "concrete", 0.8))
    for k, s in L.SIGN_SLOTS.items():
        geom.slot_panel(ctx, "m.slot_" + k, s, _ghost("stage.m_slot", "neon_pink", 0.7), offset=0.02)
    for k, a in L.FIGURE_ANCHORS.items():
        h = 0.45 if k == "cat" else 1.7
        fx, fy, _ = L.facing(a.heading)
        o = geom.prism(ctx, "m.fig_" + k, 0.22 if k != "cat" else 0.15, h,
                       (a.pos[0], a.pos[1], a.pos[2] + a.seat_height * 0.0), _ghost("stage.m_fig", "neon_cyan", 0.8),
                       sides=6)
        o.rotation_euler = (0.0, 0.0, math.radians(a.heading))
        geom.box(ctx, "m.fignose_" + k, (0.08, 0.3, 0.08),
                 (a.pos[0] + fx * 0.3, a.pos[1] + fy * 0.3, a.pos[2] + h * 0.8), _ghost("stage.m_fig", "neon_cyan", 0.8),
                 rotation=(0.0, 0.0, math.radians(a.heading)))
