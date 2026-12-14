"""The building's program: where every opening, balcony, air-conditioner, pipe and roof
part is, and the zones the building keeps clear. Pure Python, read by the builders and the
tests alike.

Floors are numbered as `core.layout.FLOOR_LEVELS`: 1 is the first floor (slab top 4.2) ..
5 the top floor (16.2 .. 19.2). Heights of an opening (`sill`, `h`) are above its floor's
slab top.
"""
from dataclasses import dataclass

from cpb.core import layout as L

FL = L.FLOOR_LEVELS
FLOORS = (1, 2, 3, 4, 5)
WALL_Z0 = L.SLAB_EDGE.z1
"""The upper facade starts on top of the slab edge (4.35)."""
CORNICE_Z0 = 18.85
REVEAL = 0.24
GLASS_Y = 0.17
BACKDROP_Y = 0.78
BACKDROP_STEP = 0.015
"""Room backdrops whose pictures overlap (each is wider and taller than its opening) are
set this much apart in depth, one behind the other, so no two share a plane
(`rooms.backdrop_depths`)."""
BALCONY_DECK = 0.16
"""A balcony's slab sits on its floor's level: its deck is this much above it, so the slab
never hangs below the floor line (the gallery zone ends at 10.2)."""
KEEP_MARGIN = 0.15
"""How far the building keeps clear of another module's zone or slot."""


def band(f):
    """(z0, z1) of floor f's facade band."""
    z0 = WALL_Z0 if f == 1 else FL[f]
    z1 = L.EAVES_Z if f == 5 else FL[f] + L.UPPER_FLOOR_H
    return z0, z1


def segments(f):
    """The x extents of floor f's facade the building owns (the gallery zone is T03's)."""
    gz = L.GALLERY_ZONE
    if FL[f] < gz.z1 - 1e-6:
        return [(L.BUILDING.x0, gz.x0), (gz.x1, L.BUILDING.x1)]
    return [(L.BUILDING.x0, L.BUILDING.x1)]


@dataclass(frozen=True)
class Opening:
    """A window or door in the facade. kind: window, wide, narrow, door, blocked, boarded."""
    name: str
    floor: int
    x: float
    w: float
    kind: str = "window"
    sill: float = 0.95
    h: float = 1.5
    balcony: str = ""

    @property
    def x0(self):
        return self.x - self.w / 2

    @property
    def x1(self):
        return self.x + self.w / 2

    @property
    def z0(self):
        return FL[self.floor] + self.sill

    @property
    def z1(self):
        return self.z0 + self.h

    @property
    def rect(self):
        return (self.x0, self.x1, self.z0, self.z1)

    @property
    def glazed(self):
        return self.kind not in ("blocked", "boarded")


def _door(name, floor, x, balcony, w=0.9):
    return Opening(name, floor, x, w, "door", sill=BALCONY_DECK + 0.03, h=2.1, balcony=balcony)


OPENINGS = (
    # floor 1, over the coffee shop
    Opening("f1a", 1, -6.3, 1.4),
    Opening("f1b", 1, -4.0, 2.2, "wide"),
    Opening("f1c", 1, -1.6, 1.1),
    # floor 2
    _door("f2a", 2, -6.05, "b2"),
    Opening("f2b", 2, -4.85, 1.0, balcony="b2"),
    Opening("f2c", 2, -2.6, 1.4),
    Opening("f2d", 2, -0.8, 0.6, "narrow", sill=1.5, h=0.8),
    # floor 3: the hologram's wall keeps x -6.65 .. -1.35 plain
    Opening("f3a", 3, -7.2, 0.6, "narrow", sill=1.0, h=1.3),
    Opening("f3b", 3, -0.75, 0.7, "narrow", sill=1.1, h=1.2),
    Opening("f3c", 3, 1.4, 1.4),
    _door("f3d", 3, 3.3, "b3"),
    Opening("f3e", 3, 4.55, 1.1, balcony="b3"),
    Opening("f3f", 3, 6.55, 1.1),
    # floor 4
    Opening("f4a", 4, -7.2, 0.6, "blocked", sill=1.0, h=1.3),
    Opening("f4b", 4, -0.75, 0.7, "narrow", sill=0.9, h=1.2),
    _door("f4c", 4, 1.05, "b4"),
    Opening("f4d", 4, 2.25, 0.9, balcony="b4"),
    Opening("f4e", 4, 4.4, 2.0, "wide"),
    Opening("f4f", 4, 6.55, 1.1),
    # floor 5, under the cornice
    _door("f5a", 5, -6.6, "b5"),
    Opening("f5b", 5, -5.35, 1.0, balcony="b5"),
    Opening("f5c", 5, -3.4, 1.4),
    Opening("f5d", 5, -1.2, 1.8, "wide"),
    Opening("f5e", 5, 1.2, 1.2),
    Opening("f5f", 5, 3.2, 1.2, "boarded"),
    _door("f5g", 5, 5.0, "b6"),
    Opening("f5h", 5, 6.2, 1.0, balcony="b6"),
)


@dataclass(frozen=True)
class Balcony:
    name: str
    floor: int
    x: float
    w: float
    depth: float = 1.05
    clutter: tuple = ()

    @property
    def x0(self):
        return self.x - self.w / 2

    @property
    def x1(self):
        return self.x + self.w / 2

    @property
    def z(self):
        """The deck's top; the slab spans z - BALCONY_DECK .. z."""
        return FL[self.floor] + BALCONY_DECK


BALCONIES = (
    Balcony("b2", 2, -5.45, 2.7, clutter=("laundry", "plants", "chair")),
    Balcony("b3", 3, 3.9, 2.8, clutter=("bike", "ac", "crates")),
    Balcony("b4", 4, 1.6, 2.4, clutter=("plants", "laundry", "lantern")),
    Balcony("b5", 5, -5.9, 2.6, clutter=("ac", "grill", "plants", "dish")),
    Balcony("b6", 5, 5.6, 2.6, clutter=("laundry", "crates", "chair", "lantern")),
)


BALCONY_BULBS = ("b2", "b3", "b5")
"""Balconies with a bare bulb on the wall over the door."""


@dataclass(frozen=True)
class ACUnit:
    """A wall air-conditioner under a window: centre x, top z, size (w, h, d)."""
    name: str
    x: float
    z_top: float
    size: tuple = (0.8, 0.5, 0.55)


def _under(o, dx=0.0, size=(0.8, 0.5, 0.55)):
    return ACUnit("ac_" + o.name, o.x + dx, o.z0 - 0.12, size)


_BY = {o.name: o for o in OPENINGS}
AC_UNITS = (
    _under(_BY["f1a"]),
    _under(_BY["f1c"], 0.05, (0.7, 0.45, 0.5)),
    _under(_BY["f2c"], -0.2),
    _under(_BY["f3c"], 0.15),
    _under(_BY["f3f"]),
    _under(_BY["f4b"], 0.0, (0.6, 0.4, 0.45)),
    _under(_BY["f4e"], -0.5),
    _under(_BY["f5c"], 0.2),
    _under(_BY["f5e"], -0.1, (0.7, 0.45, 0.5)),
)

PIPE_Y = -0.2
DOWNPIPES = (
    ("downpipe_left", [(-7.82, PIPE_Y, CORNICE_Z0 - 0.05), (-7.82, PIPE_Y, 0.12)]),
    ("downpipe_mid", [(0.17, PIPE_Y, CORNICE_Z0 - 0.05), (0.17, PIPE_Y, 0.12)]),
    ("downpipe_right", [(6.9, PIPE_Y, CORNICE_Z0 - 0.05), (6.9, PIPE_Y, 10.5), (7.15, PIPE_Y, 10.33),
                        (7.8, PIPE_Y, 10.33), (7.8, PIPE_Y, 0.12)]),
)

# ----------------------------------------------------------------------------- the roof

ROOF_Z = L.ROOF_Z
PARAPET_T = 0.25
PARAPET_TOP = ROOF_Z + L.PARAPET_H
BILLBOARD_KEEP = L.Box(-7.3, 1.3, 1.8, 4.2, ROOF_Z + 0.01, L.ROOF_CLUTTER_MAX_Z)
"""The roof billboard's footprint and legs (T05): the building puts nothing here."""
BILLBOARD_FRONT_LOW = L.Box(-7.3, 1.3, PARAPET_T, 1.8, PARAPET_TOP + 0.25, L.ROOF_CLUTTER_MAX_Z)
"""In front of the billboard nothing rises over the parapet much, so it is seen."""

TANK_A = (5.0, 2.15, 1.15)   # x, y, radius: wood water tank on tall legs, front right, seen from the street
TANK_B = (-4.6, 8.8, 0.95)   # metal tank, back left
HUT = L.Box(2.0, 5.2, 7.6, 10.6, ROOF_Z, ROOF_Z + 2.7)
MAST = (7.0, 1.0)


# ----------------------------------------------------------------------------- keep-clear

def plain_rects():
    """Facade rectangles (x0, x1, z0, z1) other modules' slots need plain, grown by the
    margin: slots that face the street from the building's upper facade."""
    out = []
    for s in L.SIGN_SLOTS.values():
        if s.module == "building":
            continue
        cx, cy, cz = s.center
        if s.normal[1] < -0.99 and -1.2 < cy <= 0.1 and L.BUILDING.x0 < cx < L.BUILDING.x1 and cz > WALL_Z0:
            hw, hh = s.size[0] / 2, s.size[1] / 2
            out.append((cx - hw - KEEP_MARGIN, cx + hw + KEEP_MARGIN, cz - hh - KEEP_MARGIN, cz + hh + KEEP_MARGIN))
    return out


def slot_volumes():
    """Every other module's sign slot as a box the building keeps out of: the slot's
    bounds grown 0.3 m along its normal, and for slots in front of the facade the space
    back to the wall."""
    out = {}
    for name, s in L.SIGN_SLOTS.items():
        if s.module == "building":
            continue
        b = s.bounds(0.3)
        if (s.mount in ("air", "blade") and s.normal[1] < -0.5 and s.center[1] <= 0.1
                and L.BUILDING.x0 - 1 < s.center[0] < L.BUILDING.x1 + 1):
            b = L.Box(b.x0, b.x1, b.y0, max(b.y1, -0.005), b.z0, b.z1)
        out[name] = b
    if "roof_billboard" in out:
        out["roof_billboard"] = BILLBOARD_KEEP
    return out


def keep_out():
    """Zones of other tasks where the building builds nothing (name to Box)."""
    return {"cafe_bay": L.BAYS["cafe"], "stair_bay": L.BAYS["stair"], "gallery_zone": L.GALLERY_ZONE,
            "storefront": L.STOREFRONT, "awning": L.AWNING, "cafe_room": L.CAFE_ROOM}
