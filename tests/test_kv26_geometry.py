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
def test_room_area_matches_declared_geometry(num):
    r = g.ROOMS[num]
    assert round(Polygon(r["poly"]).area / 1e6, 1) == r.get("model_area", r["area"])


def test_equal_kitchen_partitions_and_explicit_bti_conflict():
    target = thickness(WALLS["kitchen_n"])[0]
    assert thickness(WALLS["dining_kitchen"]) == pytest.approx((target, target), abs=0.01)
    differences = {
        num for num, r in g.ROOMS.items() if round(Polygon(r["poly"]).area / 1e6, 1) != r["area"]
    }
    assert differences == {"26-34"}
    assert g.ROOMS["26-34"]["area"] == 10.0  # исходный БТИ не переписывается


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
