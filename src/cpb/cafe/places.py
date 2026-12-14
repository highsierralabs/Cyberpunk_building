"""Where the coffee shop's parts go, derived from `core.layout` (the authority). Pure
Python: the tests read these too.

The bay (`layout.BAYS["cafe"]`) holds the room and the storefront; the awning and the sign
hang in front of it; the chalk board and the door plant stand in the storefront's first
metre of sidewalk (`FRONTAGE`), which T04 keeps free for them.
"""
from cpb.core import layout as L

BAY = L.BAYS["cafe"]
ROOM = L.CAFE_ROOM
STOREFRONT = L.STOREFRONT
AWNING = L.AWNING
AWNING_EDGE = L.AWNING_EDGE
SIGN = L.SIGN_SLOTS["cafe_name"]

WALL = 0.15
"""Thickness of the room's side, back and ceiling shells."""
INNER = L.Box(BAY.x0 + WALL, BAY.x1 - WALL, 0.25, BAY.y1 - WALL, 0.0, BAY.z1 - WALL)
"""The room's inner faces: x -7.45 .. -0.45, back wall y 8.85, ceiling z 3.85."""

FRONTAGE = L.Box(BAY.x0, BAY.x1, -1.0, 0.0, 0.0, AWNING.z0)
"""The storefront's first metre of sidewalk, up to the awning: the chalk board, the door
plant, the door mat and the lights that spill onto the sidewalk."""
FRONT = L.Box(BAY.x0, BAY.x1, -0.15, 0.3, -0.15, BAY.z1)
"""The storefront's depth across the bay: kick plate (down to the road's level, hidden by
the sidewalk), frame, panes, door, sign band and the name sign's tubes."""
ROOM_ZONE = L.Box(BAY.x0, BAY.x1, BAY.y0, BAY.y1, -0.15, BAY.z1)
"""The bay with the floor's slab under it."""
AWNING_ZONE = L.Box(AWNING.x0, AWNING.x1, AWNING.y0, AWNING.y1, 2.9, AWNING.z1 + 0.05)
"""The awning, its cheeks, arms and wall brackets."""
ZONES = (ROOM_ZONE, FRONT, AWNING_ZONE, FRONTAGE, SIGN.bounds(0.3))
"""Everything the module builds lies in one of these (tests/cafe)."""

GLASS_Y = 0.02
"""The panes' mid-plane (inside the storefront's depth, y -0.05 .. 0.25)."""
MULLION_X = (-7.4, -5.63, -3.87, -2.1, -1.1, -0.5)
"""Vertical frame members, left to right; the door is between -2.1 and -1.1."""
DOOR_X = (-2.1, -1.1)
DOOR_TOP = 2.4
SILL_Z = STOREFRONT.z0 + 0.08
"""Top of the bottom rail (the panes start here)."""
TRANSOM_Z = (2.4, 2.48)
HEAD_Z = STOREFRONT.z1 - 0.06
"""Underside of the head rail (the transom panes end here)."""

COUNTER = L.Box(-6.8, -2.2, 6.2, 6.62, 0.0, 1.0)
"""The counter's body: its front at y 6.2 (the barista stands behind it at y 6.8)."""
BAR = L.Box(-7.35, -2.45, 0.45, 0.95, 1.02, 1.06)
"""The window bar's top board, facing the street."""

_C = L.FIGURE_ANCHORS["customer_table"]
_F = L.facing(_C.heading)
TABLE_CENTER = (_C.pos[0] + _F[0] * 0.55, _C.pos[1] + _F[1] * 0.55)
TABLE_R = 0.34
TABLE_TOP = 0.74

SEATS = {k: a for k, a in L.FIGURE_ANCHORS.items() if a.support == "cafe" and a.seat_height > 0}
"""The figure anchors that sit on a seat this module builds (stools, the chair)."""

KEEP_CLEAR = {"cat": 0.4, "umbrella_walker": 0.6}
"""Sidewalk anchors (radius in metres) nothing of the café stands on."""


def anchor(name):
    """A figure anchor of the layout."""
    return L.FIGURE_ANCHORS[name]
