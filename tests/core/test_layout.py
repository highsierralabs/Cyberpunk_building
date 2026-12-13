"""core.layout: the frozen layout is consistent with itself and with architecture.md §3."""
import math

from cpb.core import layout as L
from cpb.core import scene


def test_floor_levels_and_building():
    assert L.FLOOR_LEVELS == (0.0, 4.2, 7.2, 10.2, 13.2, 16.2)
    assert abs(L.EAVES_Z - 19.2) < 1e-9 and L.ROOF_Z == L.EAVES_Z
    assert L.BUILDING.size == (16.0, 12.0, 19.2)
    assert L.floor_of(0.1) == 0 and L.floor_of(4.2) == 1 and L.floor_of(18.0) == 5


def test_box_helpers():
    b = L.Box(0, 2, 0, 4, 0, 6)
    assert b.center == (1, 2, 3) and b.size == (2, 4, 6)
    assert b.contains((1, 1, 1)) and not b.contains((3, 1, 1)) and b.contains((2.05, 1, 1), margin=0.1)
    assert b.contains_xy((1, 3, 99))
    assert b.overlaps(L.Box(1, 3, 1, 5, 1, 7)) and not b.overlaps(L.Box(2, 3, 0, 4, 0, 6))


def test_bays_inside_building_and_disjoint():
    cafe, stair = L.BAYS["cafe"], L.BAYS["stair"]
    assert cafe.x1 <= L.PIERS["middle"].x0 and stair.x0 >= L.PIERS["middle"].x1
    assert L.BUILDING.x0 <= cafe.x0 and stair.x1 <= L.BUILDING.x1
    assert not cafe.overlaps(stair)
    assert L.STOREFRONT.x0 >= cafe.x0 and L.STOREFRONT.x1 <= cafe.x1
    assert L.CAFE_ROOM.y1 - L.STOREFRONT.y0 >= 8.9


def test_stair_flights_rise_and_run():
    for fl in L.STAIR.flights:
        assert 0.15 <= fl.rise <= 0.22, fl.rise
        assert 0.24 <= fl.run <= 0.32, fl.run
        last = fl.tread(fl.risers - 1)
        assert abs(last[2] + fl.rise - fl.end[2]) < 1e-6
    assert L.STAIR.flights[0].start[2] == L.SIDEWALK_Z
    # each gallery level is reached by a flight's end and has a landing there
    for g in L.GALLERIES:
        assert any(abs(fl.end[2] - g.z) < 1e-6 for fl in L.STAIR.flights)
        assert any(abs(b.z1 - g.z) < 1e-6 for b in L.STAIR.landings)
    for p in L.STAIR.gallery_landings:
        assert any(b.contains(p, 1e-6) for b in L.STAIR.landings)
    assert abs(L.STAIR.width - 1.0) < 1e-9 and L.STAIR.foot == L.STAIR.flights[0].start
    try:
        L.STAIR.flights[0].tread(0)
        raise AssertionError("tread 0 accepted")
    except IndexError:
        pass


def test_flight_two_clears_flight_one():
    f1, f2 = L.STAIR.flights
    for t in range(1, f2.risers):
        x0, x1, z2 = f2.tread(t)
        xm = (x0 + x1) / 2
        z1 = max([f1.tread(i)[2] for i in range(1, f1.risers) if f1.tread(i)[0] <= xm <= f1.tread(i)[1]] or [0.0])
        assert z2 - z1 >= 2.0, (t, z2, z1)


def test_galleries_and_zone():
    assert [g.level for g in L.GALLERIES] == [0, 1]
    for g in L.GALLERIES:
        assert g.y0 == -1.5 and g.y1 == 0.0 and g.door_min >= 3
        assert L.GALLERY_ZONE.contains((g.x0 + 0.1, -0.5, g.z + 0.1))
        assert g.box.z1 == g.z
    assert L.GALLERY_ZONE.z1 == L.FLOOR_LEVELS[3]
    assert L.STAIR_FOOTPRINT.contains_xy(L.STAIR.foot)


def test_street_bands_are_contiguous():
    s = L.STREET
    assert s["sidewalk"].y1 == 0.0 and s["sidewalk"].y0 == s["curb"].y1
    assert s["curb"].y0 == s["gutter"].y1 and s["gutter"].y0 == s["road"].y1
    assert s["road"].y0 == s["far_sidewalk"].y1 and s["far_sidewalk"].y0 == L.OPPOSITE_WALL_Y
    assert s["road"].z1 == L.STREET_Z and s["sidewalk"].z1 == L.SIDEWALK_Z
    assert L.NEIGHBOURS["left"].x1 == L.BUILDING.x0 and L.NEIGHBOURS["right"].x0 == L.BUILDING.x1
    assert len(L.CABLE_ANCHORS) >= 3 and len(L.STEAM_VENTS) >= 2
    assert L.AWNING_EDGE[0][2] == L.AWNING.z0 and L.AWNING_EDGE[0][1] == L.AWNING.y0


def test_sign_slots():
    need = {"cafe_name", "vertical_banner", "facade_holo", "street_holo", "roof_billboard", "stair_side",
            "neighbour_left", "neighbour_right", "opposite_wall_1", "opposite_wall_2"}
    assert need <= set(L.SIGN_SLOTS)
    for k, s in L.SIGN_SLOTS.items():
        assert s.name == k and s.module in scene.MODULES, k
        assert abs(math.sqrt(sum(c * c for c in s.normal)) - 1.0) < 1e-6, k
        assert s.mount in {"fascia", "wall", "blade", "air", "pole", "roof"}, k
        assert len(s.corners()) == 4 and s.bounds().contains(s.center)
    assert set(L.slots_for("cafe")) == {"cafe_name"}
    assert "cafe_name" not in L.slots_for("signs")
    r = L.SIGN_SLOTS["cafe_name"].right
    assert abs(r[0] - 1.0) < 1e-9


def test_figure_anchors():
    need = {"barista", "customer_window_1", "customer_window_2", "customer_table", "stair_person",
            "umbrella_walker", "cat"}
    assert need == set(L.FIGURE_ANCHORS)
    for k, a in L.FIGURE_ANCHORS.items():
        assert a.module == "figures" and a.support in scene.MODULES, k
    cafe_room = L.CAFE_ROOM
    for k in ("barista", "customer_window_1", "customer_window_2", "customer_table"):
        assert cafe_room.contains(L.FIGURE_ANCHORS[k].pos), k
        assert L.FIGURE_ANCHORS[k].support == "cafe"
    sp = L.FIGURE_ANCHORS["stair_person"]
    x0, x1, z = L.STAIR.flights[0].tread(12)
    assert x0 <= sp.pos[0] <= x1 and abs(sp.pos[2] - z) < 1e-6
    assert L.STREET["sidewalk"].contains_xy(L.FIGURE_ANCHORS["umbrella_walker"].pos)
    assert set(L.anchors_supported_by("cafe")) >= {"barista", "customer_table"}
    fx, fy, _ = L.facing(0)
    assert abs(fx) < 1e-9 and abs(fy + 1) < 1e-9
    fx, fy, _ = L.facing(90)
    assert abs(fx - 1) < 1e-9 and abs(fy) < 1e-9


def test_module_views():
    need = {"hero", "building", "roof", "cafe", "stairway", "street", "signs", "figures", "atmos"}
    assert need <= set(L.MODULE_VIEWS)
    for m in scene.MODULES:
        assert m in L.MODULE_VIEWS, m
    for k, v in L.MODULE_VIEWS.items():
        assert 8.0 <= v.lens <= 100.0, k
        assert v.location != v.target, k
        # every view stands in the street, in front of the facade
        assert v.location[1] < 0.0, k


def test_dataclasses_by_name():
    s = L.SignSlot("x", "signs", (0.0, -0.1, 2.0), (0.0, -1.0, 0.0), (2.0, 1.0), "wall")
    a = L.FigureAnchor("y", "figures", (0.0, -1.0, 0.0), 90.0, "stand", "street")
    v = L.View((0.0, -5.0, 1.0), (0.0, 0.0, 1.0), 35.0)
    g = L.Gallery(level=2, z=10.2, x0=0.0, x1=1.0, y0=-1.0, y1=0.0)
    f = L.Flight(start=(0.0, 0.0, 0.0), end=(-2.5, 0.0, 2.0), risers=11)
    st = L.Stair(lane_y0=-1.0, lane_y1=0.0, flights=(f,), landings=(), foot=f.start, gallery_landings=())
    assert s.right == (1.0, 0.0, 0.0) and a.seat_height == 0.0 and v.shift == (0.0, 0.0)
    assert g.door_min == 3 and f.direction == -1.0 and abs(f.tread(1)[1]) < 1e-9 and st.width == 1.0
    try:
        s.size = (1.0, 1.0)
        raise AssertionError("a frozen slot was changed")
    except Exception as ex:
        assert type(ex).__name__ == "FrozenInstanceError"


def test_no_shot_list_in_layout():
    # the checks find the stills' cameras by tag; layout holds no list of shot names
    assert not hasattr(L, "SHOT_NAMES")
