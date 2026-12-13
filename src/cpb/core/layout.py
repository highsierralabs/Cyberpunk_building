"""The frozen layout: where every part of the street is. The authority for positions.

Frame (metres). X runs along the street, increasing to the right as seen from the street.
Y runs into the building: the facade's outer face is the plane y = 0, the street is at
negative y. Z is up; the sidewalk's top is z = 0, the road's top z = -0.15.

Headings (`FigureAnchor.heading`, degrees) turn counter-clockwise about +Z from facing the
street (-Y): 0 faces the street, 90 faces +X (walking to the right), -90 faces -X, 180
faces into the building. `facing(heading)` gives the unit vector.

Every slot and anchor names the module that fills it. A module reads this file and never
writes it; a change goes through a contract change request to T00's owner.

Pure Python, no Blender: importable by Node-side tools and unit tests alike.
"""
from dataclasses import dataclass, field
import math

# ----------------------------------------------------------------------------- primitives


@dataclass(frozen=True)
class Box:
    """An axis-aligned box: x0 <= x <= x1, y0 <= y <= y1, z0 <= z <= z1."""
    x0: float
    x1: float
    y0: float
    y1: float
    z0: float
    z1: float

    @property
    def center(self):
        """(x, y, z) of the box's centre."""
        return ((self.x0 + self.x1) / 2, (self.y0 + self.y1) / 2, (self.z0 + self.z1) / 2)

    @property
    def size(self):
        """(sx, sy, sz)."""
        return (self.x1 - self.x0, self.y1 - self.y0, self.z1 - self.z0)

    def contains(self, p, margin=0.0):
        """True when point p = (x, y, z) is inside, grown by margin on every side."""
        x, y, z = p
        m = margin
        return (self.x0 - m <= x <= self.x1 + m and self.y0 - m <= y <= self.y1 + m
                and self.z0 - m <= z <= self.z1 + m)

    def contains_xy(self, p, margin=0.0):
        """True when (x, y) of p is inside the box's footprint, grown by margin."""
        x, y = p[0], p[1]
        m = margin
        return self.x0 - m <= x <= self.x1 + m and self.y0 - m <= y <= self.y1 + m

    def overlaps(self, other, margin=0.0):
        """True when two boxes overlap by more than margin on every axis."""
        return (min(self.x1, other.x1) - max(self.x0, other.x0) > margin
                and min(self.y1, other.y1) - max(self.y0, other.y0) > margin
                and min(self.z1, other.z1) - max(self.z0, other.z0) > margin)


@dataclass(frozen=True)
class SignSlot:
    """A rectangle for a sign or hologram, filled by `module`.

    center: the rectangle's centre (x, y, z). normal: the unit direction the sign's face
    looks toward (its viewers are on that side). size: (width, height) in metres, width
    along `right` (horizontal, normal x up), height along +Z. mount: how it is held:
    "fascia" (flat on a band of the facade), "wall" (flat on a wall), "blade" (projecting
    from a wall on brackets), "air" (a hologram floating in front of a wall, projector on
    the wall), "pole" (a hologram or sign over the sidewalk on a pole or hung from cables),
    "roof" (a frame standing on the roof).
    """
    name: str
    module: str
    center: tuple
    normal: tuple
    size: tuple
    mount: str
    note: str = ""

    @property
    def right(self):
        """Unit vector along the sign's width: the normal turned -90 degrees about Z."""
        nx, ny, _ = self.normal
        return (-ny, nx, 0.0) if (nx or ny) else (1.0, 0.0, 0.0)

    def corners(self):
        """The four corners, counter-clockwise seen from the front (viewer side)."""
        cx, cy, cz = self.center
        rx, ry, _ = self.right
        hw, hh = self.size[0] / 2, self.size[1] / 2
        return [(cx - rx * hw, cy - ry * hw, cz - hh), (cx + rx * hw, cy + ry * hw, cz - hh),
                (cx + rx * hw, cy + ry * hw, cz + hh), (cx - rx * hw, cy - ry * hw, cz + hh)]

    def bounds(self, depth=0.3):
        """An axis-aligned Box around the rectangle, grown by depth along the normal both ways."""
        pts = self.corners()
        nx, ny, nz = self.normal
        pts += [(x + nx * depth, y + ny * depth, z + nz * depth) for x, y, z in pts]
        pts += [(x - nx * depth, y - ny * depth, z - nz * depth) for x, y, z in pts[:4]]
        xs, ys, zs = zip(*pts)
        return Box(min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


@dataclass(frozen=True)
class FigureAnchor:
    """Where a figure stands or sits, filled by `module` (always "figures").

    pos: the point on the supporting surface under the figure's pelvis (feet on it when
    standing). heading: degrees, see the module docstring. pose: a pose name for T06.
    seat_height: the seat's top above pos for a sitting pose (0 when standing): the module
    named in `support` builds the seat or the floor there.
    """
    name: str
    module: str
    pos: tuple
    heading: float
    pose: str
    support: str
    seat_height: float = 0.0
    note: str = ""


@dataclass(frozen=True)
class View:
    """A camera for the dev harness: location, target point, focal length (mm, 36 mm
    sensor width) and lens shift (fractions of the frame), and what it frames."""
    location: tuple
    target: tuple
    lens: float
    shift: tuple = (0.0, 0.0)
    note: str = ""


@dataclass(frozen=True)
class Gallery:
    """An access gallery in front of the stair bay's facade.

    level: index (0 first floor). z: the top of its walkway. x0..x1: its extent along the
    facade. y0..y1: its depth (y0 = -depth, y1 = 0, the facade). door_min: the fewest
    apartment doors it carries.
    """
    level: int
    z: float
    x0: float
    x1: float
    y0: float
    y1: float
    door_min: int = 3

    @property
    def box(self):
        """The walkway's top as a thin box (0.2 m slab under z)."""
        return Box(self.x0, self.x1, self.y0, self.y1, self.z - 0.2, self.z)


@dataclass(frozen=True)
class Flight:
    """One straight flight of the exterior stair, rising along +X or -X.

    start: the foot of the first riser (x, y, z) on the lane's centre line. risers: how
    many risers; rise = (end z - start z) / risers, run = |end x - start x| / (risers - 1).
    The first tread is at start z + rise and spans [start x, start x + run] (in the
    direction of travel); the last riser lands on the landing at end.
    """
    start: tuple
    end: tuple
    risers: int

    @property
    def rise(self):
        return (self.end[2] - self.start[2]) / self.risers

    @property
    def run(self):
        return abs(self.end[0] - self.start[0]) / (self.risers - 1)

    @property
    def direction(self):
        return 1.0 if self.end[0] >= self.start[0] else -1.0

    def tread(self, i):
        """Tread i (1 .. risers - 1): (x_from, x_to, top z), x_from < x_to."""
        if not 1 <= i <= self.risers - 1:
            raise IndexError("tread %d of %d" % (i, self.risers - 1))
        d, x0 = self.direction, self.start[0]
        a, b = x0 + d * self.run * (i - 1), x0 + d * self.run * i
        return (min(a, b), max(a, b), self.start[2] + self.rise * i)


@dataclass(frozen=True)
class Stair:
    """The exterior stair: a lane in front of the galleries, its flights and landings."""
    lane_y0: float
    lane_y1: float
    flights: tuple
    landings: tuple
    foot: tuple
    gallery_landings: tuple

    @property
    def width(self):
        return self.lane_y1 - self.lane_y0


# ----------------------------------------------------------------------------- massing

GROUND_FLOOR_H = 4.2
UPPER_FLOOR_H = 3.0
UPPER_FLOORS = 5
FLOOR_LEVELS = tuple([0.0] + [GROUND_FLOOR_H + UPPER_FLOOR_H * i for i in range(UPPER_FLOORS)])
"""Top of each floor's slab: (0.0, 4.2, 7.2, 10.2, 13.2, 16.2)."""
EAVES_Z = GROUND_FLOOR_H + UPPER_FLOOR_H * UPPER_FLOORS  # 19.2
ROOF_Z = EAVES_Z
PARAPET_H = 0.9
ROOF_CLUTTER_MAX_Z = 26.0
"""Nothing on the roof (tanks, antennas, billboard) rises above this."""

BUILDING = Box(-8.0, 8.0, 0.0, 12.0, 0.0, EAVES_Z)
"""The building's envelope: facade at y = 0, back at y = 12, eaves at 19.2."""
FACADE_DEPTH = 0.4
"""The facade wall's thickness: its outer face y = 0, inner face y = 0.4."""

PIERS = {
    "left": Box(-8.0, -7.6, -0.1, FACADE_DEPTH, 0.0, GROUND_FLOOR_H),
    "middle": Box(-0.3, 0.3, -0.1, FACADE_DEPTH, 0.0, GROUND_FLOOR_H),
    "right": Box(7.6, 8.0, -0.1, FACADE_DEPTH, 0.0, GROUND_FLOOR_H),
}
"""The ground floor's frame (T01): corner piers and the pier between the bays."""
SLAB_EDGE = Box(-8.0, 8.0, -0.15, FACADE_DEPTH, 4.0, 4.35)
"""The band over the ground floor at the first-floor slab (T01)."""

BAYS = {
    "cafe": Box(-7.6, -0.3, 0.0, 9.0, 0.0, 4.0),
    "stair": Box(0.3, 7.6, -3.5, 9.0, 0.0, 4.0),
}
"""The ground floor's two bays. `cafe` (T02): everything inside, the storefront in the facade
plane and the room 9 m deep. `stair` (T03): the residents' entrance (inside, y >= 0) and the
sidewalk strip in front of it under the galleries and the stair (y < 0)."""

STOREFRONT = Box(-7.4, -0.5, -0.05, 0.25, 0.1, 3.05)
"""The café's glazed front (T02): panes, mullions and door between the piers."""
CAFE_ROOM = Box(-7.6, -0.3, FACADE_DEPTH, 9.0, 0.0, 4.0)
"""The café's room behind the storefront (T02)."""
AWNING = Box(-7.5, -0.4, -1.6, 0.0, 3.1, 3.35)
"""The café's awning (T02), sloping from z 3.35 at the facade to 3.1 at the front edge."""
AWNING_EDGE = ((-7.5, -1.6, 3.1), (-0.4, -1.6, 3.1))
"""The awning's front edge, where rain drips (T07 hangs its drips from it)."""

GALLERY_ZONE = Box(0.3, 7.6, -1.5, FACADE_DEPTH, 4.0, 10.2)
"""The stair bay's facade face behind the galleries and the galleries themselves, first and
second floor (T03): T01 builds nothing here."""

GALLERIES = (
    Gallery(level=0, z=FLOOR_LEVELS[1], x0=0.3, x1=7.6, y0=-1.5, y1=0.0),
    Gallery(level=1, z=FLOOR_LEVELS[2], x0=0.3, x1=7.6, y0=-1.5, y1=0.0),
)

_LANE = (-2.5, -1.5)
_LANE_Y = (_LANE[0] + _LANE[1]) / 2
STAIR = Stair(
    lane_y0=_LANE[0],
    lane_y1=_LANE[1],
    flights=(
        # from the sidewalk at x = 1.0 up to landing 0 at the right end of gallery 0
        Flight(start=(1.0, _LANE_Y, 0.0), end=(6.0, _LANE_Y, FLOOR_LEVELS[1]), risers=21),
        # from landing 0b at the left end of gallery 0 up to landing 1 on gallery 1
        Flight(start=(1.4, _LANE_Y, FLOOR_LEVELS[1]), end=(4.9, _LANE_Y, FLOOR_LEVELS[2]), risers=15),
    ),
    landings=(
        Box(6.0, 7.6, _LANE[0], _LANE[1], FLOOR_LEVELS[1] - 0.2, FLOOR_LEVELS[1]),
        Box(0.3, 1.4, _LANE[0], _LANE[1], FLOOR_LEVELS[1] - 0.2, FLOOR_LEVELS[1]),
        Box(4.9, 6.4, _LANE[0], _LANE[1], FLOOR_LEVELS[2] - 0.2, FLOOR_LEVELS[2]),
    ),
    foot=(1.0, _LANE_Y, 0.0),
    gallery_landings=((6.8, _LANE_Y, FLOOR_LEVELS[1]), (5.65, _LANE_Y, FLOOR_LEVELS[2])),
)
"""The exterior stair (T03): a 1 m lane in front of the galleries (y -2.5 .. -1.5). Flight 1
rises to +X from the sidewalk to landing 0 (z 4.2), which joins gallery 0; flight 2 rises to
+X from landing 0b at gallery 0's left end, above flight 1, to landing 1 (z 7.2) on gallery
1. Rise 0.2 m, run 0.25 m."""
STAIR_FOOTPRINT = Box(0.3, 7.6, -2.6, 0.0, 0.0, 10.2)
"""Sidewalk area the stair, its posts and the galleries' supports stand on: T04 keeps props
out (the stair bay's own bicycle parking is T03's)."""

# ----------------------------------------------------------------------------- street

STREET = {
    "sidewalk": Box(-26.0, 26.0, -3.5, 0.0, -0.15, 0.0),
    "curb": Box(-26.0, 26.0, -3.7, -3.5, -0.15, 0.0),
    "gutter": Box(-26.0, 26.0, -4.1, -3.7, -0.17, -0.15),
    "road": Box(-26.0, 26.0, -11.5, -4.1, -0.3, -0.15),
    "far_sidewalk": Box(-26.0, 26.0, -13.0, -11.5, -0.15, 0.0),
    "opposite_wall": Box(-26.0, 26.0, -14.0, -13.0, -0.15, 16.0),
}
"""The street's bands (T04), along X from -26 to 26. The far side is a 1.5 m sidewalk and a
dark wall (its face at y = -13, facing +Y) with a few lit windows."""
STREET_Z = -0.15
SIDEWALK_Z = 0.0
OPPOSITE_WALL_Y = -13.0

NEIGHBOURS = {
    "left": Box(-26.0, -8.0, 0.5, 12.0, 0.0, 15.0),
    "right": Box(8.0, 26.0, -0.3, 12.0, 0.0, 22.5),
}
"""The neighbouring buildings (T04): their street faces at y = 0.5 (left, set back) and
y = -0.3 (right, standing forward). Only their faces and a little depth are built."""

CABLE_ANCHORS = (
    ((-8.0, 0.2, 11.5), (-6.0, -13.0, 9.5)),
    ((-2.0, 0.0, 19.0), (1.0, -13.0, 12.5)),
    ((8.0, -0.3, 13.0), (5.0, -13.0, 10.0)),
    ((-12.0, 0.5, 8.0), (12.0, -0.3, 9.0)),
)
"""Suggested end points for the overhead cables (T04 may add more): three crossing the
street, one along the facades. T04 sags them."""

STEAM_VENTS = ((-9.5, -6.0, STREET_Z), (3.0, -8.5, STREET_Z), (-3.0, -2.8, SIDEWALK_Z))
"""Default steam vent positions (T04 places `street.vent_<n>` objects here; T07 reads the
objects if present, else these)."""

# ----------------------------------------------------------------------------- signs

SIGN_SLOTS = {
    s.name: s for s in (
        SignSlot("cafe_name", "cafe", (-3.9, -0.08, 3.68), (0.0, -1.0, 0.0), (5.4, 0.55), "fascia",
                 "the café's own neon name over the storefront, above the awning"),
        SignSlot("vertical_banner", "signs", (7.95, -0.95, 14.6), (-0.6, -0.8, 0.0), (1.2, 8.0), "blade",
                 "a tall vertical banner of katakana-like glyphs at the building's right corner"),
        SignSlot("facade_holo", "signs", (-4.0, -0.7, 13.0), (0.0, -1.0, 0.0), (5.0, 4.0), "air",
                 "a hologram floating in front of the upper facade; its wall rectangle is kept plain"),
        SignSlot("street_holo", "signs", (-4.5, -3.0, 4.6), (0.0, -1.0, 0.0), (2.6, 2.6), "pole",
                 "a hologram over the sidewalk by the curb"),
        SignSlot("roof_billboard", "signs", (-3.0, 3.0, 22.6), (0.0, -1.0, 0.0), (8.0, 3.2), "roof",
                 "a billboard on legs on the roof"),
        SignSlot("stair_side", "signs", (4.4, -0.05, 3.35), (0.0, -1.0, 0.0), (2.6, 0.5), "wall",
                 "a sign over the residents' entrance, seen through the stair"),
        SignSlot("neighbour_left", "signs", (-10.5, 0.45, 7.0), (0.0, -1.0, 0.0), (1.4, 5.0), "wall",
                 "a vertical sign on the left neighbour's face"),
        SignSlot("neighbour_right", "signs", (11.0, -0.35, 5.5), (0.0, -1.0, 0.0), (3.2, 1.4), "wall",
                 "a sign on the right neighbour's face"),
        SignSlot("opposite_wall_1", "signs", (-6.0, -12.95, 4.0), (0.0, 1.0, 0.0), (3.0, 1.2), "wall",
                 "a sign on the far wall, seen in reflections and reverse shots"),
        SignSlot("opposite_wall_2", "signs", (7.0, -12.95, 6.0), (0.0, 1.0, 0.0), (1.2, 3.6), "wall",
                 "a vertical sign on the far wall"),
    )
}
"""Every rectangle a sign or hologram fills. Each names its module; building, stairway and
street leave each rectangle's wall area plain."""

# ----------------------------------------------------------------------------- figures

FIGURE_ANCHORS = {
    a.name: a for a in (
        FigureAnchor("barista", "figures", (-4.5, 6.8, 0.0), 0.0, "barista_pull_shot", "cafe",
                     note="behind the counter (T02 puts the counter's front at y ~ 6.2)"),
        FigureAnchor("customer_window_1", "figures", (-6.0, 1.35, 0.0), 0.0, "sit_bar_laptop", "cafe",
                     seat_height=0.75, note="on a stool at the window bar, facing the street"),
        FigureAnchor("customer_window_2", "figures", (-3.2, 1.35, 0.0), 10.0, "sit_bar_cup", "cafe",
                     seat_height=0.75, note="on a stool at the window bar, looking out"),
        FigureAnchor("customer_table", "figures", (-2.0, 4.2, 0.0), 45.0, "sit_table", "cafe",
                     seat_height=0.45, note="on a chair, the table in front (along facing)"),
        FigureAnchor("stair_person", "figures", (3.875, _LANE_Y, 2.4), 90.0, "climb_bag", "stairway",
                     note="on tread 12 of flight 1, climbing to the right"),
        FigureAnchor("umbrella_walker", "figures", (-5.5, -2.4, 0.0), 90.0, "walk_umbrella", "street",
                     note="on the sidewalk in front of the café, outside the awning"),
        FigureAnchor("cat", "figures", (-0.9, -0.6, 0.0), -30.0, "cat_sit", "street",
                     note="under the awning by the café door"),
    )
}
"""Where the people stand or sit (T06), and who builds what is under them."""

# ----------------------------------------------------------------------------- views

MODULE_VIEWS = {
    "hero": View((0.0, -12.6, 1.6), (0.0, 0.0, 1.6), 11.5, (0.0, 0.19),
                 "the whole building and its street from the far sidewalk, verticals kept"),
    "building": View((0.0, -12.6, 6.0), (0.0, 0.0, 6.0), 15.0, (0.0, 0.21),
                     "the facade above the ground floor, as from a window across the street"),
    "roof": View((2.0, -12.0, 24.0), (-0.5, 5.0, 20.5), 22.0, (0.0, 0.0),
                 "the roof from a window across the street"),
    "cafe": View((-3.9, -7.5, 1.6), (-3.9, 0.0, 1.6), 24.0, (0.0, 0.03),
                 "the coffee shop's storefront and its room through the panes"),
    "cafe_close": View((-2.2, -2.4, 1.45), (-4.2, 3.0, 1.2), 26.0, (0.0, 0.0),
                       "close to the glass, into the room"),
    "stairway": View((4.2, -10.5, 2.0), (4.2, 0.0, 2.0), 19.0, (0.0, 0.15),
                     "the stair bay, the stair and both galleries with their doors"),
    "street": View((-3.0, -9.5, 0.45), (2.0, -2.0, 1.0), 20.0, (0.0, 0.0),
                   "low across the road and the puddles toward the sidewalk"),
    "signs": View((0.0, -12.6, 1.6), (0.0, 0.0, 1.6), 11.5, (0.0, 0.19),
                  "every sign slot on the building and its neighbours' faces"),
    "figures": View((-1.2, -8.5, 1.7), (-1.2, 1.0, 1.5), 20.0, (0.0, 0.0),
                    "the café's people, the stair person, the walker and the cat"),
    "atmos": View((0.0, -12.6, 1.2), (0.0, 0.0, 1.2), 14.0, (0.0, 0.15),
                  "the street's depth for fog and rain"),
    "shots": View((0.0, -12.6, 1.6), (0.0, 0.0, 1.6), 11.5, (0.0, 0.19),
                  "same as hero: the shots module brings its own cameras"),
    "test_wall": View((2.0, -3.4, 1.5), (2.0, 0.0, 1.5), 50.0, (0.0, 0.0),
                      "the harness's pixel test wall, close"),
}
"""A camera for each module and for the whole (`hero`), for the dev harness. The checks
find the stills' cameras by their `cpb_shot` tag, not here."""


def facing(heading):
    """Unit (x, y, 0) a figure with this heading (degrees) faces."""
    h = math.radians(heading)
    return (math.sin(h), -math.cos(h), 0.0)


def slots_for(module):
    """The sign slots a module fills, by name."""
    return {k: s for k, s in SIGN_SLOTS.items() if s.module == module}


def anchors_supported_by(module):
    """The figure anchors whose floor or seat a module builds, by name."""
    return {k: a for k, a in FIGURE_ANCHORS.items() if a.support == module}


def floor_of(z):
    """The index of the floor whose slab top is at or below z (0 ground .. 5)."""
    idx = 0
    for i, lv in enumerate(FLOOR_LEVELS):
        if z >= lv - 1e-6:
            idx = i
    return idx
