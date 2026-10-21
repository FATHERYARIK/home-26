"""Геометрия кв. 26 без Archicad: площади по БТИ, стены заполняют контур, двери/окна в стенах."""

import sys
from pathlib import Path

import pytest
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).parents[1] / "projects" / "kv26_bendery"))

import geometry as g
from build import door_flags, offset_along, quad, thickness

WALLS = {w.key: w for w in g.WALLS}


@pytest.mark.parametrize("num", list(g.ROOMS))
def test_room_area_matches_bti(num):
    r = g.ROOMS[num]
    assert round(Polygon(r["poly"]).area / 1e6, 1) == r["area"]
    assert "model_area" not in r


def test_equal_kitchen_partitions_preserve_bti_dimensions():
    target = thickness(WALLS["kitchen_n"])[0]
    assert target == g.T_WET_PART == 105
    assert thickness(WALLS["dining_kitchen"]) == pytest.approx((target, target), abs=0.1)
    assert g.DINING_RIGHT[0][0] - g.X_DINING_LEFT == 2320
    assert g.DINING_RIGHT[1][0] - g.X_DINING_LEFT == 2340
    assert g.X_KITCHEN_RIGHT - g.KITCHEN_LEFT[0][0] == 3640
    assert g.X_KITCHEN_RIGHT - g.KITCHEN_LEFT[1][0] == 3620


def test_kitchen_outer_wall_retains_exterior_alignment():
    assert g.X_KITCHEN_RIGHT + g.T_RIGHT_KITCHEN == g.X_RIGHT + g.T_RIGHT
    assert g.X_RIGHT - g.X_B2 == 6030


def test_total_areas_match_bti():
    flat_area = sum(Polygon(r["poly"]).area / 1e6 for r in g.ROOMS.values())
    balcony_area = Polygon(g.BALCONY).area / 1e6
    assert round(flat_area, 1) == g.FLAT_AREA == 67.9
    assert round(balcony_area, 1) == g.BALCONY_AREA == 3.1
    assert round(flat_area + balcony_area * 0.3, 1) == g.TOTAL_AREA == 68.8


def test_bearing_wall_is_continuous_without_step_at_dining_hall_junction():
    wall = WALLS["bear"]
    assert wall.p1 == (g.X_BEAR, g.Y_BREAK_BEAR)
    assert wall.p2 == (g.X_BEAR, 0)
    assert thickness(wall) == (g.T_BEARING, g.T_BEARING)
    assert g.X_DINING_LEFT == g.ROOMS["26-32"]["poly"][0][0] == g.X_B2
    assert "bear_dining" not in WALLS


def test_walls_fill_outline_and_stay_out_of_rooms():
    rooms = unary_union([Polygon(r["poly"]) for r in g.ROOMS.values()])
    model = unary_union(
        [Polygon(quad(w)) for w in g.WALLS]
        + [box(*r) for _, r in g.DUCTS.values()]
        + [box(*g.SHAFT[1])]
    )
    target = Polygon(g.OUTLINE).difference(rooms)
    assert target.difference(model).area < 1_000  # мм², волосяные зазоры от округлений
    assert model.intersection(rooms).area < 1_000


def test_ducts_right_faces_aligned():
    assert len({r[2] for _, r in g.DUCTS.values()}) == 1


@pytest.mark.parametrize("item", g.DOORS + g.WINDOWS, ids=lambda i: i.mark)
def test_openings_inside_their_wall(item):
    w = WALLS[item.wall]
    s, width = offset_along(w, item.a, item.b)
    length = Polygon(quad(w)).length  # грубо: проём не длиннее стены
    assert 0 < s - width / 2 and s + width / 2 < length
    assert min(thickness(w)) > 0


def test_door_flags_match_live_check():
    # Стена вдоль +X, тело сверху: открывание вниз (к линии привязки), петли у начала.
    w = g.Wall("t", "t", (0, 0), (4000, 0), 200)
    assert door_flags(w, "low", "low") == {"oSide": False, "reflected": False}
    assert door_flags(w, "high", "low") == {"oSide": False, "reflected": True}
    assert door_flags(w, "high", "high") == {"oSide": True, "reflected": False}
    assert door_flags(w, "low", "high") == {"oSide": True, "reflected": True}
