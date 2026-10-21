"""Сборка модели кв. 26 (ул. Московская, 30, г. Бендеры) в открытом Archicad 29.

Скрипт полностью воспроизводит модель: удаляет все элементы проекта и строит заново
этаж, стены (с перекосами по БТИ — трапециевидные), короба и вентблок, перекрытия, балкон,
зоны (помещения), двери, проёмы, окна. Геометрия и допущения — в geometry.py.

Требуется: Archicad 29 с открытым kv26_replanning.pln и аддоном Tapir ≥ 1.7.2.
Запуск:  uv run python projects/kv26_replanning/build.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))

import geometry as g
from ac import AC

M = 0.001  # мм → м

# Атрибуты шаблона Archicad 29 RUS. Владелец подтвердил гипсокартоновые перегородки.
# Материалы остальных стен/вентблока остаются допущением, а не результатом обмера.
MATERIAL = {
    "bearing": "Кирпич - Конструкционный",
    "partition": "Гипсокартон",
    "duct": "Гипсокартон",
    "shaft": "Кирпич - Конструкционный",
    "slab": "Железобетон - Сборный",
}
LAYER = {
    "bearing": "Конструктив - Несущие Элементы",
    "partition": "Интерьер - Перегородки",
    "duct": "Интерьер - Перегородки",
    "shaft": "Конструктив - Несущие Элементы",
    "slab": "Конструктив - Несущие Элементы",
    "ceiling": "КВ26 - Потолок (скрыть для 3D)",
    "zone": "Элементы Модели - Зоны",
    "annotation": "Аннотации - Общий",
    "dimension": "Размеры - Общий",
    "hotspot": "2D Черчение - Узловые Точки",
    "tag": "Аннотации - Тексты",
}
PLAN_VIEW = {"dimensionStyle": "Миллиметры", "drawingScale": g.SCALE}


def plan_view(ac: AC) -> dict:
    """Вид «Планы Этажей → 0 Этаж кв. 26» в карте видов."""

    def walk(item, inside=False):
        if inside and item.get("type") == "StoryItem":
            return item["navigatorItemId"]
        for c in item.get("children", []):
            found = walk(c["navigatorItem"], inside or item.get("name") == "Планы Этажей")
            if found:
                return found
        return None

    tree = ac.tapir("GetNavigatorItemTree", {"navigatorMapId": "PublicViewMap"})
    return walk(tree["navigatorItemTree"])


ZONE_CATEGORY = "Жилье и Отдых"
GENERAL_HEIGHT = "General_Height"  # встроенное свойство: у зоны — её высота


# ---------------------------------------------------------------- геометрия стен


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def frame(w: g.Wall):
    """Единичное направление d и левая нормаль n (в сторону тела стены)."""
    dx, dy = sub(w.p2, w.p1)
    length = math.hypot(dx, dy)
    d = (dx / length, dy / length)
    return d, (-d[1], d[0]), length


def thickness(w: g.Wall) -> tuple[float, float]:
    """Толщина стены на концах p1 и p2 (по нормали к грани)."""
    if isinstance(w.far, (int, float)):
        return float(w.far), float(w.far)
    _, n, _ = frame(w)
    a, b = w.far
    e = sub(b, a)
    return tuple(cross(sub(a, p), e) / cross(n, e) for p in (w.p1, w.p2))


def quad(w: g.Wall) -> list[g.Pt]:
    _, n, _ = frame(w)
    t1, t2 = thickness(w)
    return [
        w.p1,
        w.p2,
        (w.p2[0] + n[0] * t2, w.p2[1] + n[1] * t2),
        (w.p1[0] + n[0] * t1, w.p1[1] + n[1] * t1),
    ]


def offset_along(w: g.Wall, a: float, b: float) -> tuple[float, float]:
    """Центр проёма a..b (по X для горизонтальной стены, по Y для вертикальной) →
    расстояние от начала стены вдоль её оси и ширина проёма вдоль оси."""
    d, _, _ = frame(w)
    horizontal = abs(d[0]) >= abs(d[1])
    axis = 0 if horizontal else 1
    c = (a + b) / 2
    s = (c - w.p1[axis]) / d[axis]
    return s, abs(b - a) / abs(d[axis])


def door_flags(w: g.Wall, hinge: str, swing: str) -> dict:
    """oSide/reflected Archicad по стороне открывания и петлям.

    Проверено вживую (AC29, Tapir 1.7.2): у стены с линией привязки «Outside» тело слева;
    oSide=False — полотно открывается в сторону линии привязки (−n), oSide=True — в сторону
    тела (+n); петли у начала стены, когда oSide == reflected."""
    d, n, _ = frame(w)
    horizontal = abs(d[0]) >= abs(d[1])
    n_comp = n[1] if horizontal else n[0]
    d_comp = d[0] if horizontal else d[1]
    o_side = (n_comp > 0) == (swing == "high")
    hinge_at_start = (hinge == "low") == (d_comp > 0)
    reflected = o_side if hinge_at_start else not o_side
    return {"oSide": o_side, "reflected": reflected}


def pt(p: g.Pt) -> dict:
    return {"x": round(p[0] * M, 6), "y": round(p[1] * M, 6)}


def poly(points) -> list[dict]:
    return [pt(p) for p in points]


# ---------------------------------------------------------------- Archicad


class Builder:
    def __init__(self, ac: AC) -> None:
        self.ac = ac
        self.attr: dict[str, dict[str, dict]] = {}
        self.ids: dict[str, dict] = {}

    def attribute(self, kind: str, name: str) -> dict:
        if kind not in self.attr:
            res = self.ac.tapir("GetAttributesByType", {"attributeType": kind})["attributes"]
            self.attr[kind] = {a["name"].strip(): a for a in res}
        return self.attr[kind][name]

    def layer_index(self, key: str) -> int:
        return self.attribute("Layer", LAYER[key])["index"]

    def material(self, key: str) -> dict:
        return self.attribute("BuildingMaterial", MATERIAL[key])["attributeId"]

    # -- подготовка

    def clear(self) -> None:
        # Элементы на скрытых слоях не видны API (views.py скрывает потолок) — показываем.
        self.ac.tapir(
            "CreateLayers",
            {
                "layerDataArray": [{"name": LAYER["ceiling"], "isHidden": False}],
                "overwriteExisting": True,
            },
        )
        # GetAllElements не отдаёт 2D-элементы (линии, размеры, точки) — добираем по типам.
        els = self.ac.api("GetAllElements")["elements"]
        for t in ("Dimension", "Hotspot", "Line", "PolyLine", "Text", "Label", "Hatch"):
            els += self.ac.tapir("GetElementsByType", {"elementType": t})["elements"]
        els = list({e["elementId"]["guid"]: e for e in els}.values())
        if els:
            self.ac.tapir("DeleteElements", {"elements": els})
        print(f"удалено элементов: {len(els)}")

    def setup(self) -> None:
        self.ac.tapir(
            "SetStories",
            {
                "stories": [
                    {
                        "index": 0,
                        "name": "Этаж кв. 26",
                        "level": 0,
                        "height": g.STORY_HEIGHT * M,
                        "dispOnSections": True,
                    }
                ]
            },
        )
        self.ac.tapir(
            "CreateLayers",
            {"layerDataArray": [{"name": LAYER["ceiling"]}], "overwriteExisting": True},
        )
        self.attr.pop("Layer", None)

    def view(self) -> None:
        """План: размеры в мм, масштаб 1:50 (мельче шрифт размеров и подписей)."""
        view = plan_view(self.ac)
        self.ac.tapir(
            "SetViewSettings",
            {
                "navigatorItemIdsWithViewSettings": [
                    {"navigatorItemId": view, "viewSettings": PLAN_VIEW}
                ]
            },
        )
        self.ac.tapir("ChangeWindow", {"navigatorItemId": view})

    def set_layer(self, elements: list[dict], key: str) -> None:
        idx = self.layer_index(key)
        self.ac.tapir(
            "SetDetailsOfElements",
            {
                "elementsWithDetails": [
                    {"elementId": e, "details": {"layerIndex": idx}} for e in elements
                ]
            },
        )

    # -- стены

    def wall_data(self, p1, p2, t: float, material: str, height: float = g.CEILING) -> dict:
        return {
            "begCoordinate": pt(p1),
            "endCoordinate": pt(p2),
            "thickness": t * M,
            "structureType": "Basic",
            "buildingMaterialId": self.material(material),
            "referenceLineLocation": "Outside",
            "height": height * M,
            "floorIndex": 0,
            "zCoordinate": 0,
        }

    def walls(self) -> None:
        data = [self.wall_data(w.p1, w.p2, thickness(w)[0], w.kind) for w in g.WALLS]
        res = self.ac.tapir("CreateWalls", {"wallsData": data})["elements"]
        for w, r in zip(g.WALLS, res, strict=True):
            self.ids[w.key] = r["elementId"]

        trapezoids = []
        for w in g.WALLS:
            t1, t2 = thickness(w)
            if abs(t1 - t2) > 0.05:
                trapezoids.append((w, t1, t2))
        if trapezoids:
            self.ac.tapir(
                "ModifyWalls",
                {
                    "wallsWithDetails": [
                        {"elementId": self.ids[w.key], "geometryType": "Trapezoid"}
                        for w, _, _ in trapezoids
                    ]
                },
            )
            self.ac.tapir(
                "SetDetailsOfElements",
                {
                    "elementsWithDetails": [
                        {
                            "elementId": self.ids[w.key],
                            "details": {
                                "typeSpecificDetails": {
                                    "begThickness": t1 * M,
                                    "endThickness": t2 * M,
                                }
                            },
                        }
                        for w, t1, t2 in trapezoids
                    ]
                },
            )
        for kind in ("bearing", "partition"):
            self.set_layer([self.ids[w.key] for w in g.WALLS if w.kind == kind], kind)
        print(f"стен: {len(g.WALLS)}, из них трапециевидных: {len(trapezoids)}")

    def solids(self) -> None:
        """Короба и вентблок — стены-тела по длинной стороне прямоугольника."""
        items = [(key, name, rect, "duct") for key, (name, rect) in g.DUCTS.items()]
        items.append(("shaft", g.SHAFT[0], g.SHAFT[1], "shaft"))
        data = []
        for _, _, (x1, y1, x2, y2), mat in items:
            if x2 - x1 >= y2 - y1:  # вдоль X, тело сверху (слева от направления +X)
                data.append(self.wall_data((x1, y1), (x2, y1), y2 - y1, mat))
            else:  # вдоль Y, тело слева (−X) → идём вверх по правой грани
                data.append(self.wall_data((x2, y1), (x2, y2), x2 - x1, mat))
        res = self.ac.tapir("CreateWalls", {"wallsData": data})["elements"]
        for (key, *_), r in zip(items, res, strict=True):
            self.ids[key] = r["elementId"]
        self.set_layer([self.ids[k] for k in g.DUCTS], "duct")
        self.set_layer([self.ids["shaft"]], "shaft")

        # Диагонали — как на плане БТИ (условное обозначение шахты/короба).
        lines = []
        for key, _, (x1, y1, x2, y2), _ in items:
            if key not in g.DIAGONALS:
                continue
            a, b = ((x1, y1), (x2, y2)) if g.DIAGONALS[key] == "up" else ((x1, y2), (x2, y1))
            lines.append({"begCoordinate": pt(a), "endCoordinate": pt(b)})
        for ln in lines:
            ln["layerIndex"] = self.layer_index("annotation")
            ln["floorInd"] = 0
        self.ac.tapir("CreateLineElements", {"linesData": lines})

    # -- перекрытия и балкон

    def slabs(self) -> None:
        mat = self.material("slab")
        base = {"structureType": "Basic", "buildingMaterialId": mat, "floorIndex": 0}
        floor = {
            **base,
            "level": 0,
            "thickness": g.SLAB * M,
            "referencePlaneLocation": "Top",
            "polygonCoordinates": poly(g.OUTLINE),
        }
        ceiling = {
            **base,
            "level": g.CEILING * M,
            "thickness": g.SLAB * M,
            "referencePlaneLocation": "Bottom",
            "polygonCoordinates": poly(g.OUTLINE),
        }
        balcony = {
            **base,
            "level": 0,
            "thickness": g.BALCONY_SLAB * M,
            "referencePlaneLocation": "Top",
            "polygonCoordinates": poly(g.BALCONY),
        }
        res = self.ac.tapir("CreateSlabs", {"slabsData": [floor, ceiling, balcony]})["elements"]
        self.ids["floor"], self.ids["ceiling"], self.ids["balcony"] = (r["elementId"] for r in res)
        self.set_layer([self.ids["floor"], self.ids["balcony"]], "slab")
        self.set_layer([self.ids["ceiling"]], "ceiling")

        (x1, y1), (_, y2), (x2, _) = g.BALCONY[0], g.BALCONY[1], g.BALCONY[2]
        rails = [  # ограждение балкона, тело внутрь балкона
            ((x1, y1), (x1, y2)),
            ((x1, y2), (x2, y2)),
            ((x2, y2), (x2, y1)),
        ]
        data = [
            self.wall_data(p1, p2, g.BALCONY_RAIL_T, "bearing", g.BALCONY_RAIL) for p1, p2 in rails
        ]
        res = self.ac.tapir("CreateWalls", {"wallsData": data})["elements"]
        self.set_layer([r["elementId"] for r in res], "bearing")

    # -- зоны

    def zones(self) -> None:
        cat = self.attribute("ZoneCategory", ZONE_CATEGORY)["attributeId"]
        data = []
        for num, r in g.ROOMS.items():
            xs = [p[0] for p in r["poly"]]
            ys = [p[1] for p in r["poly"]]
            data.append(
                {
                    "name": r["name"],
                    "numberStr": num,
                    "categoryAttributeId": cat,
                    "floorIndex": 0,
                    "stampPosition": pt(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)),
                    "geometry": {"polygonCoordinates": poly(r["poly"])},
                }
            )
        data.append(
            {
                "name": "Балкон",
                "numberStr": "",
                "categoryAttributeId": cat,
                "floorIndex": 0,
                "stampPosition": pt((3455, -1210)),
                "geometry": {"polygonCoordinates": poly(g.BALCONY)},
            }
        )
        res = self.ac.tapir("CreateZones", {"zonesData": data})["elements"]
        zones = [r["elementId"] for r in res]
        self.set_layer(zones, "zone")
        prop = self.ac.api(
            "GetPropertyIds",
            {"properties": [{"type": "BuiltIn", "nonLocalizedName": GENERAL_HEIGHT}]},
        )["properties"][0]["propertyId"]
        value = {"type": "length", "status": "normal", "value": g.CEILING * M}
        self.ac.api(
            "SetPropertyValuesOfElements",
            {
                "elementPropertyValues": [
                    {"elementId": z, "propertyId": prop, "propertyValue": value} for z in zones
                ]
            },
        )
        self.ac.tapir("UpdateZones", {})
        print(f"зон: {len(res)}")

    def tags(self) -> None:
        """Подписи помещений в стиле подачи: номер в рамке, название, площадь по БТИ.

        Штампы зон Archicad на плане не отображаются (проверено вживую, причина не найдена),
        а метка зоны выводит площадь в единицах стиля размеров (мм²) — поэтому тексты."""
        layer = self.layer_index("tag")
        data = []
        for num, (x, y) in g.TAGS.items():
            room = g.ROOMS.get(num, {"name": "Балкон", "area": g.BALCONY_AREA})
            h, ha = g.TAG_TEXT["big" if num.startswith("26") else "small"]
            step = h * g.SCALE * 1.7  # мм модели между строками
            area = f"{room['area']:.1f}".replace(".", ",") + " м²"
            lines = [(num, h, True), (room["name"], h, False), (area, ha, False)]
            if not num:
                lines = lines[1:]
            for i, (text, height, framed) in enumerate(lines):
                style = {
                    "height": height,
                    "anchor": "MiddleMiddle",
                    "justification": "Center",
                    "fontName": "Arial",
                    "penIndex": 1,
                }
                if framed:
                    style |= {"usedContour": True, "contourOffset": 0.8, "contourPenIndex": 1}
                data.append(
                    {
                        "coordinate": {"x": x * M, "y": (y + step * (1 - i)) * M, "z": 0},
                        "text": text,
                        "style": style,
                        "floorIndex": 0,
                        "layerIndex": layer,
                    }
                )
        res = self.ac.tapir("CreateTexts", {"textsData": data})["elements"]
        print(f"подписей помещений: {len(g.TAGS)} ({len(res)} строк)")

    # -- проёмы

    def doors(self) -> None:
        walls = {w.key: w for w in g.WALLS}
        data = []
        for dr in g.DOORS:
            w = walls[dr.wall]
            s, width = offset_along(w, dr.a, dr.b)
            item = {
                "ownerWallId": self.ids[dr.wall],
                "centerOffset": s * M,
                "width": width * M,
                "height": dr.height * M,
                "sillHeight": 0,
                "libraryPartName": dr.part,
            }
            if dr.leaf:
                item |= door_flags(w, dr.hinge, dr.swing)
            data.append(item)
        res = self.ac.tapir("CreateDoors", {"doorsData": data})["elements"]
        for dr, r in zip(g.DOORS, res, strict=True):
            self.ids[dr.mark] = r["elementId"]
        exterior = [dr for dr in g.DOORS if walls[dr.wall].key in ("facade", "end")]
        self.ac.tapir(
            "ModifyDoors",
            {
                "doorsWithDetails": [
                    {"elementId": self.ids[dr.mark], **self.reveal(walls[dr.wall])}
                    for dr in exterior
                ]
            },
        )
        print(f"дверей и проёмов: {len(res)}")

    def windows(self) -> None:
        walls = {w.key: w for w in g.WALLS}
        data = []
        for win in g.WINDOWS:
            w = walls[win.wall]
            s, width = offset_along(w, win.a, win.b)
            data.append(
                {
                    "ownerWallId": self.ids[win.wall],
                    "centerOffset": s * M,
                    "width": width * M,
                    "height": win.height * M,
                    "sillHeight": win.sill * M,
                    "libraryPartName": win.part,
                    # Внутренняя сторона окна — к помещению, т. е. к линии привязки (−n).
                    "oSide": False,
                }
            )
        res = self.ac.tapir("CreateWindows", {"windowsData": data})["elements"]
        for win, r in zip(g.WINDOWS, res, strict=True):
            self.ids[win.mark] = r["elementId"]
        self.ac.tapir(
            "ModifyWindows",
            {
                "windowsWithDetails": [
                    {"elementId": self.ids[win.mark], **self.reveal(walls[win.wall])}
                    for win in g.WINDOWS
                ]
            },
        )
        print(f"окон: {len(res)}")

    @staticmethod
    def reveal(w: g.Wall) -> dict:
        """Рама в наружной четверти: отступ плоскости рамы от грани помещения (линии
        привязки) — проверено вживую, revealDepthOffset отсчитывается от неё."""
        return {
            "reveal": True,
            "revealDepthOffset": (thickness(w)[0] - g.WINDOW_FRAME_FROM_OUTSIDE) * M,
        }

    # -- размеры

    def dimensions(self) -> None:
        """Размеры строятся по опорным точкам (hotspot) в точных координатах БТИ: так
        размер не зависит от того, как Archicad нумерует вершины стен."""
        points = sorted({p for p1, p2, _ in g.DIMS for p in (p1, p2)})
        res = self.ac.tapir(
            "CreateHotspots",
            {
                "hotspotsData": [
                    {"position": pt(p), "floorInd": 0, "layerIndex": self.layer_index("hotspot")}
                    for p in points
                ]
            },
        )["elements"]
        hot = {p: r["elementId"] for p, r in zip(points, res, strict=True)}
        data = []
        for p1, p2, off in g.DIMS:
            dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            length = math.hypot(dx, dy)
            d = (dx / length, dy / length)
            ref = (p1[0] - d[1] * off, p1[1] + d[0] * off)
            data.append(
                {
                    "referencePoint": pt(ref),
                    "direction": {"x": d[0], "y": d[1]},
                    "floorIndex": 0,
                    "witnessPoints": [{"elementId": hot[p1]}, {"elementId": hot[p2]}],
                }
            )
        dims = self.ac.tapir("CreateAssociativeDimensions", {"dimensionsData": data})["elements"]
        self.set_layer([r["elementId"] for r in dims], "dimension")
        print(f"размеров: {len(dims)}")


def main() -> None:
    ac = AC()
    if (
        Path(ac.tapir("GetProjectInfo")["projectPath"]).resolve()
        != (HERE / "kv26_replanning.pln").resolve()
    ):
        raise RuntimeError("Откройте копию перепланировки; исходный проект менять запрещено")
    b = Builder(ac)
    ac.tapir("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    b.clear()
    b.setup()
    b.walls()
    b.solids()
    b.slabs()
    b.zones()
    b.doors()
    b.windows()
    b.dimensions()
    b.tags()
    b.view()
    ac.tapir("SaveProject")
    print("проект сохранён")


if __name__ == "__main__":
    main()
