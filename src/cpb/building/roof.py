"""The roof: slab, parapet and coping, water tanks on legs, the stair hut, an antenna mast
with a blinking warning light, television aerials, satellite dishes, vents and fans,
planters, washing, string lights, junk. The roof billboard's footprint (T05) stays clear."""
import math

import bpy

from cpb.core import anim, geom, layout as L, materials, palette, render, scene

from . import plan, tex
from .clutter import chair, crates, dish_mb, plant_pots
from .mesh import MB

RZ = plan.ROOF_Z


def slab_and_parapet(ctx, S):
    B = L.BUILDING
    t = plan.PARAPET_T
    top = plan.PARAPET_TOP
    mb = MB()
    mb.box(B.x0, B.x1, B.y0, B.y1, RZ - 0.2, RZ, 0, skip=("bottom",))
    mb.emit(ctx, "roof_slab", [S["roof"]])
    mb = MB()
    mb.box(B.x0, B.x1, 0.0, t, RZ, top, 0)
    mb.box(B.x0, B.x1, B.y1 - t, B.y1, RZ, top, 0)
    mb.box(B.x0, B.x0 + t, t, B.y1 - t, RZ, top, 0)
    mb.box(B.x1 - t, B.x1, t, B.y1 - t, RZ, top, 0)
    mb.emit(ctx, "parapet", [S["panel"]], z_ref=RZ - 0.2)
    mb = MB()
    mb.box(B.x0 - 0.04, B.x1, -0.04, t + 0.04, top, top + 0.08, 0)
    mb.box(B.x0 - 0.04, B.x1, B.y1 - t - 0.04, B.y1 + 0.04, top, top + 0.08, 0)
    mb.box(B.x0 - 0.04, B.x0 + t + 0.04, t + 0.04, B.y1 - t - 0.04, top, top + 0.08, 0)
    mb.box(B.x1 - t - 0.04, B.x1, t + 0.04, B.y1 - t - 0.04, top, top + 0.08, 0)
    mb.emit(ctx, "coping", [S["coping"]])


def _tank(ctx, S, name, x, y, r, leg_h, tank_h, mat_key, ladder=True):
    mb = MB()  # 0 legs (rusty), 1 tank, 2 roof cone, 3 hoops/ladder (steel)
    z_plat = RZ + leg_h
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        lx, ly = x + r * 0.8 * math.cos(a), y + r * 0.8 * math.sin(a)
        mb.box(lx - 0.08, lx + 0.08, ly - 0.08, ly + 0.08, RZ, z_plat, 0)
    for k in range(4):
        a0 = math.pi / 4 + k * math.pi / 2
        a1 = a0 + math.pi / 2
        p0 = (x + r * 0.8 * math.cos(a0), y + r * 0.8 * math.sin(a0))
        p1 = (x + r * 0.8 * math.cos(a1), y + r * 0.8 * math.sin(a1))
        mb.tube([(p0[0], p0[1], RZ + 0.15), (p1[0], p1[1], z_plat - 0.1)], 0.02, 3, 0)
        mb.tube([(p0[0], p0[1], z_plat - 0.1), (p1[0], p1[1], RZ + 0.15)], 0.02, 3, 0)
    mb.box(x - r * 0.95, x + r * 0.95, y - r * 0.95, y + r * 0.95, z_plat, z_plat + 0.12, 0)
    mb.prism(x, y, z_plat + 0.12, r, tank_h, 10, 1)
    mb.prism(x, y, z_plat + 0.12 + tank_h, r * 1.05, 0.6 * r, 10, 2, r_top=0.08)
    mb.prism(x, y, z_plat + 0.12 + tank_h + 0.6 * r, 0.06, 0.25, 4, 3)
    if ladder:
        ly = y - r - 0.12
        lx = x + 0.25
        top = z_plat + 0.12 + tank_h + 0.1
        for dx in (-0.18, 0.18):
            mb.box(lx + dx - 0.02, lx + dx + 0.02, ly - 0.02, ly + 0.02, RZ, top, 3)
        z = RZ + 0.3
        while z < top - 0.1:
            mb.box(lx - 0.18, lx + 0.18, ly - 0.015, ly + 0.015, z, z + 0.03, 3)
            z += 0.3
    # an overflow pipe down the side
    mb.tube([(x - r - 0.05, y, z_plat + tank_h - 0.2), (x - r - 0.15, y, z_plat + tank_h - 0.4),
             (x - r - 0.15, y, RZ + 0.05)], 0.05, 4, 3)
    return mb.emit(ctx, name, [S["rusty"], S[mat_key], S["corrugated"], S["steel"]])


def tanks(ctx, S):
    x, y, r = plan.TANK_A
    _tank(ctx, S, "tank_a", x, y, r, 2.4, 2.1, "tank_wood")
    x, y, r = plan.TANK_B
    _tank(ctx, S, "tank_b", x, y, r, 1.1, 1.7, "corrugated", ladder=False)


def stair_hut(ctx, S):
    h = plan.HUT
    mb = MB()
    mb.box(h.x0, h.x1, h.y0, h.y1, h.z0, h.z1, 0, skip=("bottom",))
    mb.box(h.x0 - 0.1, h.x1 + 0.1, h.y0 - 0.1, h.y1 + 0.1, h.z1, h.z1 + 0.12, 1)
    hut = mb.emit(ctx, "stair_hut", [S["brick"], S["coping"]], z_ref=RZ)
    img = tex.hut_door(33).to_image(ctx.name("hut_door"))
    dm = materials.pixel_surface(ctx.name("hut_door"), img, roughness=0.6)
    dx = (h.x0 + h.x1) / 2 - 0.5
    geom.panel(ctx, "hut_door", (0.95, 2.05), (dx, h.y0 - 0.01, RZ + 1.04), (0.0, -1.0, 0.0), dm)
    lm = MB()  # a caged bulkhead lamp over the door
    lm.box(dx - 0.1, dx + 0.1, h.y0 - 0.12, h.y0, RZ + 2.25, RZ + 2.4, 1)
    lm.box(dx - 0.07, dx + 0.07, h.y0 - 0.1, h.y0 - 0.02, RZ + 2.17, RZ + 2.25, 0)
    lm.emit(ctx, "hut_lamp", [S["bulb"], S["steel"]], uv=None)
    vm = MB()
    vm.prism(h.x1 - 0.6, h.y1 - 0.6, h.z1 + 0.12, 0.12, 0.9, 6, 0)
    vm.prism(h.x1 - 0.6, h.y1 - 0.6, h.z1 + 1.02, 0.26, 0.14, 6, 0, r_top=0.05)
    dish_mb(vm, h.x0 + 0.6, h.y0 + 0.5, h.z1 + 0.7, 0.45, 1, 0, face=(-0.3, -1.0), tilt=0.55)
    vm.tube([(h.x0 + 0.6, h.y0 + 0.5, h.z1 + 0.7), (h.x0 + 0.65, h.y0 + 0.55, h.z1 + 0.12)], 0.03, 4, 0)
    vm.emit(ctx, "hut_top", [S["steel"], S["dish"]])
    return hut


def mast(ctx, S):
    """A lattice antenna mast with crossbars and a blinking red light on top."""
    x, y = plan.MAST
    top = RZ + 6.2
    mb = MB()
    r = 0.22
    legs = [(x + r * math.cos(a), y + r * math.sin(a)) for a in (0.3, 0.3 + 2.094, 0.3 + 4.189)]
    for lx, ly in legs:
        mb.tube([(lx, ly, RZ), (x + (lx - x) * 0.3, y + (ly - y) * 0.3, top)], 0.025, 3, 0)
    z = RZ + 0.3
    k = 0
    while z < top - 0.5:
        f = 1 - (z - RZ) / (top - RZ) * 0.7
        a, b = legs[k % 3], legs[(k + 1) % 3]
        mb.tube([(x + (a[0] - x) * f, y + (a[1] - y) * f, z), (x + (b[0] - x) * f, y + (b[1] - y) * f, z + 0.4)],
                0.012, 3, 0, caps=False)
        z += 0.4
        k += 1
    for zz, w in ((top - 0.6, 0.9), (top - 1.4, 1.3), (top - 2.4, 0.7)):
        mb.tube([(x - w / 2, y, zz), (x + w / 2, y, zz)], 0.015, 3, 0)
        for s in (-1, 1):
            mb.tube([(x + s * w / 2, y, zz - 0.35), (x + s * w / 2, y, zz + 0.35)], 0.012, 3, 0)
    mb.box(x - 0.15, x + 0.15, y - 0.15, y + 0.15, RZ + 2.0, RZ + 2.6, 0)
    m = mb.emit(ctx, "mast", [S["steel"]])
    red = materials.neon("#ff2a3a", 25.0, name=ctx.name("warning_light"))
    anim.flicker(materials.emission_socket(red), "default_value", 7, kind="blink", on=25.0, off=0.3)
    lm = MB()
    lm.cbox((x, y, top + 0.06), (0.1, 0.1, 0.12), 0)
    light = lm.emit(ctx, "warning_light", [red], uv=None)
    light["building_anim"] = "blink"
    return m, light


def aerials(ctx, S):
    """Television aerials (fishbones) on poles."""
    mb = MB()
    for (x, y, h, n) in ((2.3, 1.0, 2.6, 6), (-6.9, 10.9, 3.2, 8), (3.6, 11.2, 2.4, 5), (6.6, 10.9, 2.0, 5)):
        mb.tube([(x, y, RZ), (x, y, RZ + h)], 0.025, 4, 0)
        mb.tube([(x - 0.6, y, RZ + h - 0.1), (x + 0.6, y, RZ + h - 0.1)], 0.012, 3, 0)
        for k in range(n):
            xx = x - 0.55 + 1.1 * k / max(1, n - 1)
            w = 0.5 - 0.3 * k / max(1, n - 1)
            mb.tube([(xx, y - w / 2, RZ + h - 0.1), (xx, y + w / 2, RZ + h - 0.1)], 0.008, 3, 0, caps=False)
        for dz in (0.5, 1.2):
            mb.tube([(x, y, RZ + h - dz), (x + 0.45, y - 0.3, RZ + 0.02)], 0.006, 3, 1, caps=False)
    mb.emit(ctx, "aerials", [S["steel"], S["cable"]])


def dishes(ctx, S):
    mb = MB()
    for (x, y, z, r, face, tilt) in ((3.2, 0.45, plan.PARAPET_TOP + 0.35, 0.38, (0.15, -1.0), 0.5),
                                     (6.25, 0.45, plan.PARAPET_TOP + 0.4, 0.45, (-0.2, -1.0), 0.45),
                                     (-7.45, 6.2, plan.PARAPET_TOP + 0.3, 0.42, (-1.0, -0.4), 0.5),
                                     (-4.0, 11.4, plan.PARAPET_TOP + 0.3, 0.55, (0.1, 1.0), 0.6)):
        dish_mb(mb, x, y, z, r, 0, 1, face=face, tilt=tilt)
        mb.box(x - 0.05, x + 0.05, y - 0.05, y + 0.05, RZ, z - 0.2, 1)
    mb.emit(ctx, "dishes", [S["dish"], S["steel"]])


def vents(ctx, S):
    mb = MB()  # 0 steel, 1 ac body, 2 rusty
    for (x, y) in ((-1.4, 6.3), (0.6, 9.7), (-6.6, 5.6), (6.8, 8.0), (-2.9, 10.9)):
        mb.prism(x, y, RZ, 0.14, 0.65, 6, 2)
        mb.prism(x, y, RZ + 0.65, 0.3, 0.16, 6, 0, r_top=0.06)
    for (x, y, w, d) in ((-1.6, 9.2, 1.6, 1.1), (6.4, 6.3, 1.0, 1.2)):
        mb.box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, RZ, RZ + 0.85, 1)
        mb.prism(x, y, RZ + 0.85, min(w, d) * 0.4, 0.08, 8, 2)
        mb.box(x - w / 2 - 0.05, x - w / 2 + 0.05, y - 0.3, y + 0.3, RZ + 0.2, RZ + 0.6, 2)
    # duct from the fan to the hut wall
    mb.tube([(-0.8, 9.2, RZ + 0.5), (1.5, 9.2, RZ + 0.5), (2.0, 9.2, RZ + 0.5)], 0.12, 6, 0)
    mb.tube([(6.4, 5.7, RZ + 0.4), (6.4, 4.8, RZ + 0.4), (6.4, 4.6, RZ + 0.05)], 0.08, 6, 2)
    mb.emit(ctx, "vents", [S["steel"], S["ac_body"], S["rusty"]])


def garden_and_junk(ctx, S):
    rng = ctx.child_rng("roof_junk")
    mb = MB()  # 0 pot, 1 leaf, 2 crate, 3 plastic, 4 tarp, 5 rusty, 6 wood
    for y0 in (4.9, 6.1):
        mb.box(7.0, 7.7, y0, y0 + 1.0, RZ, RZ + 0.45, 6)
        plant_pots(mb, 7.05, 7.65, y0 + 0.5, RZ + 0.45, rng, 0, 1, n=2)
    plant_pots(mb, 2.2, 3.6, 6.9, RZ, rng, 0, 1, n=3)
    chair(mb, 4.6, 5.8, RZ, 3)
    chair(mb, -0.2, 7.4, RZ, 3)
    crates(mb, -6.8, 7.6, RZ, rng, 2)
    crates(mb, 1.9, 11.0, RZ, rng, 2)
    mb.box(-3.6, -2.4, 6.6, 7.4, RZ, RZ + 0.55, 4)            # a tarp over something
    mb.prism(-3.0, 7.0, RZ + 0.55, 0.45, 0.2, 6, 4, r_top=0.2)
    for k, (x, y) in enumerate(((-5.9, 10.9), (-5.6, 11.1))):
        mb.prism(x, y, RZ, 0.15, 1.0, 8, 5)                   # gas bottles
        mb.prism(x, y, RZ + 1.0, 0.15, 0.1, 8, 5, r_top=0.05)
    mb.emit(ctx, "roof_junk", [S["pot"], S["foliage"], S["crate"], S["plastic"], S["tarp"], S["rusty"], S["wood"]])
    # washing on a line at the back
    line = MB()
    for x in (-2.4, 1.4):
        line.box(x - 0.03, x + 0.03, 10.97, 11.03, RZ, RZ + 1.9, 1)
    line.tube([(-2.4, 11.0, RZ + 1.85), (-0.5, 11.0, RZ + 1.72), (1.4, 11.0, RZ + 1.85)], 0.008, 3, 0, caps=False)
    line.emit(ctx, "roof_line", [S["cable"], S["steel"]], uv=None)
    geom.panel(ctx, "roof_laundry", (3.4, 3.4 * 24 / 64), (-0.5, 11.0, RZ + 1.75 - 3.4 * 12 / 64 - 0.02),
               (0.0, -1.0, 0.0), S["laundry2"])
    # string lights from the hut to a pole by the planters
    sl = MB()  # 0 cable, 1 bulb, 2 steel
    pole = (7.35, 4.4)
    sl.box(pole[0] - 0.03, pole[0] + 0.03, pole[1] - 0.03, pole[1] + 0.03, RZ, RZ + 2.4, 2)  # on the deck
    for a, b in (((plan.HUT.x1, plan.HUT.y0, RZ + 2.4), (pole[0], pole[1], RZ + 2.35)),
                 ((plan.HUT.x0, plan.HUT.y0, RZ + 2.4), (2.3, 1.0, RZ + 2.3))):
        pts = geom.catenary(a, b, 0.35, 10)
        sl.tube(pts, 0.008, 3, 0, caps=False)
        for p in pts[1:-1]:
            sl.cbox((p[0], p[1], p[2] - 0.06), (0.06, 0.06, 0.08), 1)
    sl.emit(ctx, "string_lights", [S["cable"], S["bulb"], S["steel"]], uv=None)
    # cables from the mast over the parapet and down to the street side
    cb = MB()
    mx, my = plan.MAST
    for k in range(3):
        a = (mx - 0.1 * k, my - 0.1, RZ + 2.3)
        b = (6.2 - 0.25 * k, 0.12, plan.PARAPET_TOP + 0.1)
        cb.tube(geom.catenary(a, b, 0.3 + 0.1 * k, 8), 0.012, 3, 0, caps=False)
        c = (6.2 - 0.25 * k, -0.6, plan.PARAPET_TOP - 0.2)
        cb.tube([b, (b[0], -0.58, b[2] - 0.05), c, (c[0], -0.6, plan.CORNICE_Z0 + 0.1)], 0.012, 3, 0, caps=False)
    cb.emit(ctx, "mast_cables", [S["cable"]], uv=None)


def coop_and_tires(ctx, S):
    """A pigeon coop of scrap, a stack of old tyres, a ladder against the hut, a potted tree."""
    mb = MB()  # 0 wood, 1 mesh, 2 corrugated, 3 black, 4 steel, 5 pot, 6 leaf
    x0, x1, y0, y1 = -3.3, -1.7, 4.6, 5.7
    for x in (x0, x1 - 0.08):
        for y in (y0, y1 - 0.08):
            mb.box(x, x + 0.08, y, y + 0.08, RZ, RZ + 1.35, 0)
    mb.box(x0, x1, y0, y1, RZ + 0.35, RZ + 0.42, 0)
    mb.box(x0 + 0.02, x1 - 0.02, y0 + 0.08, y1 - 0.02, RZ + 0.42, RZ + 1.3, 0, skip=("front",))
    mb.quad([(x0, y0 + 0.04, RZ + 0.42), (x1, y0 + 0.04, RZ + 0.42), (x1, y0 + 0.04, RZ + 1.3),
             (x0, y0 + 0.04, RZ + 1.3)], 1)
    mb.quad([(x0 - 0.1, y0 - 0.15, RZ + 1.36), (x1 + 0.1, y0 - 0.15, RZ + 1.36), (x1 + 0.1, y1 + 0.1, RZ + 1.6),
             (x0 - 0.1, y1 + 0.1, RZ + 1.6)], 2)
    for k in range(4):
        mb.prism(1.55 + 0.04 * (k % 2), 6.0, RZ + 0.2 * k, 0.36, 0.19, 8, 3, r_top=0.36)
    h = plan.HUT
    for dy in (-0.2, 0.2):
        mb.tube([(h.x0 - 0.75, 8.4 + dy, RZ), (h.x0 - 0.02, 8.4 + dy, h.z1 - 0.1)], 0.025, 4, 4)
    for k in range(1, 9):
        t = k / 9
        x = h.x0 - 0.75 + 0.73 * t
        z = RZ + (h.z1 - 0.1 - RZ) * t
        mb.box(x - 0.015, x + 0.015, 8.2, 8.6, z - 0.015, z + 0.015, 4)
    mb.prism(5.9, 9.9, RZ, 0.35, 0.5, 6, 5, r_top=0.4)
    mb.prism(5.9, 9.9, RZ + 0.5, 0.05, 0.6, 4, 0)
    for k, (r, z) in enumerate(((0.7, 1.0), (0.55, 1.45), (0.35, 1.85))):
        mb.prism(5.9, 9.9, RZ + z, r, 0.55, 6, 6, r_top=0.05, rot=0.4 * k)
    mb.emit(ctx, "coop_and_junk", [S["wood"], S["railing_alpha"], S["corrugated"], S["black"], S["steel"], S["pot"],
                                    S["foliage"]], z_ref=RZ)


def _light(ctx, name, kind, loc, color, energy, size=0.1, target=None, spot_deg=None, scatter=True):
    """A roof lamp `building.<name>`, tagged cpb_module_light=lamp (T09)."""
    ld = bpy.data.lights.new(ctx.name(name), kind)
    ld.color = palette.linear(color)
    ld.energy = energy
    if kind == "AREA":
        ld.size = size
    else:
        ld.shadow_soft_size = size
    if spot_deg is not None:
        ld.spot_size = math.radians(spot_deg)
        ld.spot_blend = 0.6
    lo = bpy.data.objects.new(ctx.name(name), ld)
    ctx.link(lo)
    lo.location = loc
    if target is not None:
        render.look_at(lo, target)
    lo.visible_volume_scatter = scatter
    scene.tag(lo, "cpb_module_light", "lamp")
    return lo


def lights(ctx):
    """Light the roof so its clutter reads (T09, P-22): the hut's bulkhead lamp and the string
    lights cast light, the mast's warning lamp blinks red on its lattice, a security flood on
    the front parapet lights the tank and the deck, and a cold back light (not in the fog)
    rims the tank, the hut, the mast and the plume against the sky."""
    h = plan.HUT
    dx = (h.x0 + h.x1) / 2 - 0.5
    _light(ctx, "roof_hut_lamp", "POINT", (dx, h.y0 - 0.35, RZ + 2.1), "#ffcf95", 60.0)
    _light(ctx, "roof_string_a", "POINT", ((h.x1 + 7.35) / 2, (h.y0 + 4.4) / 2, RZ + 1.9), "#ffda9e", 35.0, 0.3)
    _light(ctx, "roof_string_b", "POINT", ((h.x0 + 2.3) / 2, (h.y0 + 1.0) / 2, RZ + 1.9), "#ffda9e", 35.0, 0.3)
    _light(ctx, "roof_coop_bulb", "POINT", (-2.5, 4.3, RZ + 1.9), "#ffd49e", 45.0, 0.08)
    mx, my = plan.MAST
    red = _light(ctx, "roof_mast_red", "POINT", (mx, my - 0.2, RZ + 6.0), "#ff2a3a", 30.0)
    anim.flicker(red.data, "energy", 7, kind="blink", on=30.0, off=0.4)
    _light(ctx, "roof_flood", "SPOT", (7.4, 0.5, plan.PARAPET_TOP + 0.6), "#e1f2ff", 900.0, 0.15,
           target=(3.5, 6.0, RZ + 1.5), spot_deg=80.0)
    _light(ctx, "roof_flood_tank", "SPOT", (6.4, 0.45, plan.PARAPET_TOP + 0.25), "#ffdcad", 500.0, 0.1,
           target=(5.0, 2.2, RZ + 3.6), spot_deg=70.0)
    _light(ctx, "roof_rim", "AREA", (0.5, 13.5, 25.5), "#b3ccff", 2000.0, 6.0, target=(1.0, 4.0, RZ + 1.5),
           scatter=False)


def facade_fill(ctx):
    """A broad, dim, cold light from the street side, low across the road and aimed up the
    facade (the city's glow off the wet street), linked to light only this module's objects
    (Cycles light linking, receiver collection CPB_building): the facade's forms (balconies,
    AC units, belts, the cornice) read as a building behind its signs, while the rain, the
    fog, the street and the café window keep their own light (T09, P-12, P-14)."""
    lo = _light(ctx, "facade_fill", "AREA", (0.0, -11.0, 5.0), "#a1b3ff", 1100.0, 18.0, target=(0.0, 0.0, 14.0),
                scatter=False)
    lo.data.shape = "RECTANGLE"
    lo.data.size_y = 4.0
    lo.data.spread = math.radians(70.0)
    lo.light_linking.receiver_collection = ctx.collection
    scene.tag(lo, "cpb_module_light", "fill")
    return lo


def build_roof(ctx, S):
    slab_and_parapet(ctx, S)
    tanks(ctx, S)
    stair_hut(ctx, S)
    mast(ctx, S)
    aerials(ctx, S)
    dishes(ctx, S)
    vents(ctx, S)
    garden_and_junk(ctx, S)
    coop_and_tires(ctx, S)
    lights(ctx)
    facade_fill(ctx)
