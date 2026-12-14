"""The atmosphere's numbers in one place, and a fast mesh maker for the scattered parts.

Rain falls through a column RAIN_H metres tall, starting at RAIN_Z0; in one loop it falls
RAIN_WRAPS column heights. RAIN_WRAPS is odd, so at mid-loop (frame 145) every drop is half
a column away from where it was at frame 1, and the seam check sees the difference; at frame
289 it has fallen a whole number of columns and is exactly back.
"""
import numpy as np

import bpy

from cpb.core import anim, geom, layout

# ----------------------------------------------------------------------------- rain
RAIN_Z0 = layout.STREET_Z - 0.35
RAIN_H = 24.0
RAIN_WRAPS = 5
"""Odd. 5 columns of 24 m in 12 s: 10 m/s, about a real raindrop's speed."""
RAIN_SPEED = RAIN_WRAPS * RAIN_H / (anim.LOOP_FRAMES / anim.FPS)  # m/s
RAIN_WIND = 0.12
"""Metres to +X per metre fallen: a slight slant."""
RAIN_COUNT = 16000
RAIN_X = (-22.0, 22.0)
RAIN_Y = (-12.0, -1.75)
"""In front of the building, outside the awning (y >= -1.6) and the galleries (y >= -1.5)."""
_UMB = layout.FIGURE_ANCHORS["umbrella_walker"].pos
RAIN_SHELTERS = (
    layout.Box(layout.STAIR_FOOTPRINT.x0, layout.STAIR_FOOTPRINT.x1, layout.STAIR.lane_y0 - 0.1, 0.5,
               -1.0, layout.FLOOR_LEVELS[2] + 0.2),
    layout.Box(_UMB[0] - 0.6, _UMB[0] + 0.6, _UMB[1] - 0.6, _UMB[1] + 0.6, -1.0, _UMB[2] + 2.15),
)
"""Where no rain falls: the stair lane under its flights and landings (up to gallery 1), and
under the passer-by's umbrella (T06's walker at its layout anchor; an umbrella about 1.2 m
across at about 2 m). A streak whose centre enters one collapses."""
RAIN_NEAR = 1.4
"""Metres: streaks nearer the active camera than this are hidden (no blurred bars on the lens)."""
STEAM_NEAR = (1.0, 3.0)
"""Metres from the active camera over which a steam puff fades in (none on the lens)."""
RAIN_LEN = (0.32, 0.62)
RAIN_WIDTH = 0.011

# ----------------------------------------------------------------------------- splashes
SPLASH_PERIODS = (32, 32, 96)
"""Frames. Each divides the loop (288 = 2^5 x 9) but not half of it (144), so at mid-loop
every splash is half a period from where it was at frame 1: the seam check's mid-loop frame
differs. The divisors of 288 that do not divide 144 are 32, 96 and 288."""
SPLASH_COUNT = 1400

# ----------------------------------------------------------------------------- drips
DRIP_PERIODS = (32, 32, 96)
"""As SPLASH_PERIODS; each longer than a drop's fall (19 frames)."""
DRIP_SPACING = (0.22, 0.5)
G = 9.81

# ----------------------------------------------------------------------------- steam
STEAM_PERIOD = 96
"""Frames a puff takes to rise and fade (4 s); divides the loop, not half of it."""
STEAM_CARDS = 11
ROOF_EXHAUST = (6.5, 9.5, layout.ROOF_Z)
"""Where the roof exhaust stack stands (atmos builds the stack): the back right of the roof.
Chosen against T01's roof as built on 2026-12-13 (a 1.5 m square here is clear of every
loose part of its roof meshes: the stair hut ends at x 5.3, the vents at y 8.3, the aerials
start at y 10.6) and clear of the roof billboard slot (x -7 .. 1); its plume shows above
the eaves."""
ROOF_STACK_H = 1.7
ROOF_PERIOD = 96

# ----------------------------------------------------------------------------- fog
HAZE_BOX = layout.Box(-34.0, 34.0, -17.0, 14.0, layout.STREET_Z - 0.5, 34.0)
GROUND_FOG_BOX = layout.Box(-34.0, 34.0, -17.0, 13.0, layout.STREET_Z - 0.5, 3.4)
HAZE_DENSITY = 0.018
GROUND_FOG_DENSITY = 0.065
GROUND_FOG_TOP = 2.6


def scatter_mesh(ctx, name, verts, faces, attrs=None, material=None, uvs=None):
    """A mesh object from numpy arrays: verts (n, 3), faces (m, k) of vertex indices (all
    faces the same size), point attributes {name: (n,) or (n, 3) array}, optional per-loop
    uvs (m * k, 2). Flat shaded, linked into ctx's collection, at the origin."""
    nm = ctx.name(name)
    me = bpy.data.meshes.new(nm)
    verts = np.ascontiguousarray(verts, dtype=np.float32)
    faces = np.ascontiguousarray(faces, dtype=np.int32)
    nv, (nf, k) = len(verts), faces.shape
    me.vertices.add(nv)
    me.vertices.foreach_set("co", verts.ravel())
    me.loops.add(nf * k)
    me.loops.foreach_set("vertex_index", faces.ravel())
    me.polygons.add(nf)
    me.polygons.foreach_set("loop_start", np.arange(0, nf * k, k, dtype=np.int32))
    me.update(calc_edges=True)
    me.validate(clean_customdata=False)
    geom.set_flat(me)
    for an, arr in (attrs or {}).items():
        arr = np.asarray(arr, dtype=np.float32)
        if arr.ndim == 1:
            a = me.attributes.new(an, "FLOAT", "POINT")
            a.data.foreach_set("value", arr)
        else:
            a = me.attributes.new(an, "FLOAT_VECTOR", "POINT")
            a.data.foreach_set("vector", arr.ravel())
    if uvs is not None:
        layer = me.uv_layers.new(name="UVMap")
        layer.data.foreach_set("uv", np.ascontiguousarray(uvs, dtype=np.float32).ravel())
    if material is not None:
        me.materials.append(material)
    obj = bpy.data.objects.new(nm, me)
    ctx.link(obj)
    return obj
