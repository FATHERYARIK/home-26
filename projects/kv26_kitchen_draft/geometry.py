"""Перепланировка кв. 26, вариант 01: кабинет 2 м, расширенная кухня.

Исходное состояние зафиксировано в ../kv26_bendery/BASELINE.json.
Перегородка кухня/кабинет сдвинута на 460 мм в бывшую столовую, без проёма.
Вход в кабинет из прихожей; окно и кухонные короба сохраняются на месте.
Все координаты в мм. Толщина кухонных перегородок около 105 мм — со слов владельца.
Другие допущения исходной квартиры сохранены, это проектное предложение.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from shapely.geometry import Polygon, box
from shapely.ops import unary_union

Pt = tuple[float, float]

CEILING = 2600  # высота помещений (до потолка), со слов владельца
SLAB = 220  # толщина плит перекрытия (допущение)
STORY_HEIGHT = CEILING + SLAB


def lerp_x(p: Pt, q: Pt, y: float) -> float:
    """X на прямой p–q при заданном Y."""
    return p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])


def lerp_y(p: Pt, q: Pt, x: float) -> float:
    """Y на прямой p–q при заданном X."""
    return p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0])


# ---------------------------------------------------------------- толщины стен (фото)

PARTITION_SHIFT_MM = 460  # до правого края проёма окна кабинета (x=6980)

T_FACADE = 545  # главный фасад
T_END = 505  # торцевая наружная стена жилой
T_BEARING = 490  # непрерывная толстая стена, без уступа между столовой и прихожей
T_RIGHT = 500  # правая стена кухни и прихожей
T_LIVING_N = 200  # над жилой и между жилой и коридором
T_CORRIDOR = 150  # стены коридора (левая и верхняя)
T_DINING_KITCHEN = 105  # примерно как в ванной, по уточнению владельца
T_DINING_N = T_DINING_KITCHEN - (4280 - 4260)  # 85; общая грань прихожей
T_WET = 150  # санузлы — прихожая
T_ENTRY = 150  # входная стена
T_ENTRY_W = 300  # стена слева от тамбура входа
T_WET_PART = 105  # допущение: сумма двух перегородок 210 мм поделена поровну

# ---------------------------------------------------------------- координаты граней

X_BEAR = 4630  # левая грань несущей стены = правая грань жилой (4,63)
X_B2 = X_BEAR + T_BEARING  # 5120: общая левая грань столовой, прихожей и уборной
X_RIGHT = X_B2 + 6030  # 11150: правая грань прихожей (6,03)
X_DINING_LEFT = X_B2  # без расчётного уступа, как на БТИ
X_KITCHEN_RIGHT = X_DINING_LEFT + 2320 + T_DINING_KITCHEN + 3640
KITCHEN_X_OFFSET = X_KITCHEN_RIGHT - X_RIGHT  # 35, отдельная неподписанная привязка
T_RIGHT_KITCHEN = T_RIGHT - KITCHEN_X_OFFSET  # 465, наружный контур не сдвигается

LIVING_TOP = ((0, 4500), (4630, 4480))  # 4,50 слева, 4,48 справа
EXISTING_KITCHEN_LEFT = ((X_KITCHEN_RIGHT - 3640, 0), (X_KITCHEN_RIGHT - 3620, 4260))
KITCHEN_LEFT = tuple((x - PARTITION_SHIFT_MM, y) for x, y in EXISTING_KITCHEN_LEFT)
DINING_RIGHT = (
    (X_DINING_LEFT + 2320 - PARTITION_SHIFT_MM, 0),
    (X_DINING_LEFT + 2340 - PARTITION_SHIFT_MM, 4280),
)  # ширины столовой по БТИ; разница толщины на концах <0,1 мм из-за скосов
Y_HALL = 4280 + T_DINING_N  # 4365: низ прихожей (столовая 4,28 + стена)
Y_WET = Y_HALL + 1420  # верх прихожей слева (1,42)
Y_WC = Y_WET + T_WET  # низ уборной и ванной
Y_SHAFT = Y_WC + 1470  # верх уборной (1,47) = низ вентблока
Y_BATH_TOP = Y_WC + 1870  # верх ванной (1,87)
Y_STEP = Y_WET + 2040  # верх уступа прихожей (2,04)
Y_ENTRY = Y_HALL + 4210  # входная стена изнутри (4,21)
Y_TOP = Y_BATH_TOP + 295  # наружная грань над ванной и вентблоком
X_WET_E = X_B2 + 3950  # 9070: грань ванной стены со стороны прихожей (3,95)
X_NARROW = X_RIGHT - 1330  # 9820: левая грань тамбура входа (1,33)
WC_RIGHT = ((X_B2 + 1110, Y_WC), (X_B2 + 1120, Y_SHAFT))  # 1,11 внизу, 1,12 вверху
BATH_LEFT = ((WC_RIGHT[0][0] + T_WET_PART, Y_WC), (WC_RIGHT[1][0] + T_WET_PART, Y_SHAFT))
X_BATH_R = X_WET_E - T_WET_PART  # 8965: правая грань ванной
X_NOTCH = BATH_LEFT[1][0] + 1400  # 7745: уступ ванной (1,40; 1,22 до правой грани)


def y_living(x: float) -> float:
    return lerp_y(*LIVING_TOP, x)


def y_corr_bottom(x: float) -> float:
    return y_living(x) + T_LIVING_N


def y_corr_top(x: float) -> float:
    return y_corr_bottom(x) + 1950  # 1,95 слева и справа


X_CORR_L_BOTTOM = X_BEAR - 1400  # 3230 (1,40)
X_CORR_L_TOP = X_BEAR - 1390  # 3240 (1,39)
CORRIDOR_LEFT = (
    (X_CORR_L_BOTTOM, y_corr_bottom(X_CORR_L_BOTTOM)),
    (X_CORR_L_TOP, y_corr_top(X_CORR_L_TOP)),
)


def x_kitchen(y: float) -> float:
    return lerp_x(*KITCHEN_LEFT, y)


# Короба на кухне: верх 1,01 × 0,29, низ 1,53 × 0,33, правые грани на одной линии.
X_DUCT_R = 9050 + KITCHEN_X_OFFSET  # короба сохраняют положение относительно кухни
DUCTS = {
    "duct_top": ("Короб воздуховода 1010×290", (X_DUCT_R - 1010, 4260 - 290, X_DUCT_R, 4260)),
    "duct_bottom": ("Короб воздуховода у пола", (EXISTING_KITCHEN_LEFT[0][0], 0, X_DUCT_R, 330)),
}
SHAFT = ("Вентблок", (X_B2, Y_SHAFT, X_NOTCH, Y_TOP))
# Кухня открыта в прихожую; короб не меняется. Правый простенок экранирует гарнитур.
KITCHEN_SCREEN_START = 10360
KITCHEN_OPENING_START = X_DUCT_R
KITCHEN_FLUSH_Y = DUCTS["duct_top"][1][1]  # 3970 — кухонная грань воздуховода
KITCHEN_PARTITION_T = 105

# Диагональ на БТИ — только у верхнего короба (снизу-слева вверх-вправо) и вентблока
# (сверху-слева вниз-вправо); у нижнего короба её нет.
DIAGONALS = {"duct_top": "up", "shaft": "down"}

# ---------------------------------------------------------------- помещения

ROOMS: dict[str, dict] = {
    "26-32": {
        "name": "Прихожая",
        "area": 13.8,
        "poly": [
            (X_B2, Y_HALL),
            (X_RIGHT, Y_HALL),
            (X_RIGHT, Y_ENTRY),
            (X_NARROW, Y_ENTRY),
            (X_NARROW, Y_STEP),
            (X_WET_E, Y_STEP),
            (X_WET_E, Y_WET),
            (X_B2, Y_WET),
        ],
    },
    "26-33": {
        "name": "Кухня",
        "area": 14.7,
        "poly": [
            (x_kitchen(330), 330),
            (X_DUCT_R, 330),
            (X_DUCT_R, 0),
            (X_KITCHEN_RIGHT, 0),
            (X_KITCHEN_RIGHT, 4260),
            (X_DUCT_R, 4260),
            (X_DUCT_R, 3970),
            (X_DUCT_R - 1010, 3970),
            (X_DUCT_R - 1010, 4260),
            KITCHEN_LEFT[1],
        ],
    },
    "26-34": {
        "name": "Столовая",
        "area": 10.0,
        "poly": [(X_DINING_LEFT, 0), DINING_RIGHT[0], DINING_RIGHT[1], (X_DINING_LEFT, 4280)],
    },
    "26-35": {
        "name": "Жилая комната",
        "area": 20.8,
        "poly": [(0, 0), (4630, 0), LIVING_TOP[1], LIVING_TOP[0]],
    },
    "36": {
        "name": "Коридор",
        "area": 2.7,
        "poly": [
            CORRIDOR_LEFT[0],
            (X_BEAR, y_corr_bottom(X_BEAR)),
            (X_BEAR, y_corr_top(X_BEAR)),
            CORRIDOR_LEFT[1],
        ],
    },
    "37": {
        "name": "Уборная",
        "area": 1.6,
        "poly": [(X_B2, Y_WC), WC_RIGHT[0], WC_RIGHT[1], (X_B2, Y_SHAFT)],
    },
    "38": {
        "name": "Ванная",
        "area": 4.3,
        "poly": [
            BATH_LEFT[0],
            (X_BATH_R, Y_WC),
            (X_BATH_R, Y_BATH_TOP),
            (X_NOTCH, Y_BATH_TOP),
            (X_NOTCH, Y_SHAFT),
            BATH_LEFT[1],
        ],
    },
}
# Проектные площади вычисляются по фактическим полигонам варианта.
# Короба остаются на исходных координатах; расширение кухни не расширяет короба.
for room in ROOMS.values():
    room["baseline_area"] = room["area"]
kitchen_outline = Polygon(
    [
        KITCHEN_LEFT[0],
        (X_KITCHEN_RIGHT, 0),
        (X_KITCHEN_RIGHT, 4260),
        (KITCHEN_SCREEN_START, 4260),
        (KITCHEN_SCREEN_START, Y_HALL),
        (KITCHEN_OPENING_START, Y_HALL),
        (KITCHEN_OPENING_START, KITCHEN_FLUSH_Y),
        (x_kitchen(KITCHEN_FLUSH_Y), KITCHEN_FLUSH_Y),
    ]
)
kitchen_clear = kitchen_outline.difference(unary_union([box(*rect) for _, rect in DUCTS.values()]))
assert kitchen_clear.geom_type == "Polygon" and not kitchen_clear.interiors
ROOMS["26-33"]["poly"] = list(kitchen_clear.exterior.coords)[:-1]
# Ниша прихожей слева от сохранённого короба; со стороны кухни — ровная грань.
hall_niche = Polygon([
    (x_kitchen(KITCHEN_FLUSH_Y + KITCHEN_PARTITION_T), KITCHEN_FLUSH_Y + KITCHEN_PARTITION_T),
    (X_DUCT_R - 1010, KITCHEN_FLUSH_Y + KITCHEN_PARTITION_T),
    (X_DUCT_R - 1010, Y_HALL),
    (x_kitchen(Y_HALL), Y_HALL),
])
hall_clear = Polygon(ROOMS["26-32"]["poly"]).union(hall_niche)
ROOMS["26-32"]["poly"] = list(hall_clear.exterior.coords)[:-1]
ROOMS["26-34"]["name"] = "Кабинет"
for room in ROOMS.values():
    room["area"] = round(Polygon(room["poly"]).area / 1e6, 1)

BALCONY_AREA = 3.1
BTI_FLAT_AREA = 67.9
BTI_TOTAL_AREA = 68.8
FLAT_AREA = round(sum(Polygon(r["poly"]).area / 1e6 for r in ROOMS.values()), 1)
TOTAL_AREA = round(sum(Polygon(r["poly"]).area / 1e6 for r in ROOMS.values()) + BALCONY_AREA * 0.3, 1)

# Наружный контур стен (с участками стен, уходящими за пределы квартиры, — до линий обрыва).
X_FACADE_END = 12650  # обрыв фасадной стены справа (фото)
Y_BREAK_TOP = 9150  # обрывы стен у входа (фото)
Y_BREAK_BEAR = 8500  # обрыв несущей стены над вентблоком (фото)
Y_BREAK_LEFT = 5550  # обрыв торцевой стены (фото)
X_CORR_OUT_B = X_CORR_L_BOTTOM - T_CORRIDOR
X_CORR_OUT_T = X_CORR_L_TOP - T_CORRIDOR
OUTLINE: list[Pt] = [
    (-T_END, -T_FACADE),
    (X_FACADE_END, -T_FACADE),
    (X_FACADE_END, 0),
    (X_RIGHT + T_RIGHT, 0),
    (X_RIGHT + T_RIGHT, Y_BREAK_TOP),
    (X_RIGHT, Y_BREAK_TOP),
    (X_RIGHT, Y_ENTRY + T_ENTRY),
    (X_NARROW, Y_ENTRY + T_ENTRY),
    (X_NARROW, Y_BREAK_TOP),
    (X_NARROW - T_ENTRY_W, Y_BREAK_TOP),
    (X_NARROW - T_ENTRY_W, Y_TOP),
    (X_B2, Y_TOP),
    (X_B2, Y_BREAK_BEAR),
    (X_BEAR, Y_BREAK_BEAR),
    (X_BEAR, y_corr_top(X_BEAR) + T_CORRIDOR),
    (X_CORR_OUT_T, y_corr_top(X_CORR_L_TOP) + T_CORRIDOR),
    (X_CORR_OUT_B, y_living(X_CORR_OUT_B) + T_LIVING_N),
    (0, y_living(0) + T_LIVING_N),
    (0, Y_BREAK_LEFT),
    (-T_END, Y_BREAK_LEFT),
]

# Балкон 2,35 × 1,30, правый край — по грани несущей стены (фото).
BALCONY: list[Pt] = [
    (X_BEAR - 2350, -T_FACADE),
    (X_BEAR - 2350, -T_FACADE - 1300),
    (X_BEAR, -T_FACADE - 1300),
    (X_BEAR, -T_FACADE),
]
BALCONY_SLAB = 150
BALCONY_RAIL = 1000
BALCONY_RAIL_T = 100

# ---------------------------------------------------------------- стены

Kind = Literal["bearing", "partition"]


@dataclass
class Wall:
    """Стена задаётся гранью p1→p2; тело стены — слева от направления p1→p2.

    far — противоположная грань: число (толщина) или прямая (две точки), до которой стена
    доходит; если расстояние на концах разное, стена трапециевидная.
    """

    key: str
    name: str
    p1: Pt
    p2: Pt
    far: float | tuple[Pt, Pt]
    kind: Kind = "partition"


def _wc_x(y: float) -> float:
    return lerp_x(*WC_RIGHT, y)


def _corr_x(y: float) -> float:
    return lerp_x(*CORRIDOR_LEFT, y)


# Стыки: стена, упирающаяся в другую, кончается на её грани — Archicad строит сопряжение,
# стены одного материала сливаются в одно тело.
WALLS: list[Wall] = [
    Wall(
        "facade",
        "Наружная стена, главный фасад",
        (X_FACADE_END, 0),
        (-T_END, 0),
        T_FACADE,
        "bearing",
    ),
    Wall("end", "Наружная стена, торец", (0, 0), (0, Y_BREAK_LEFT), T_END, "bearing"),
    Wall(
        "living_n",
        "Стена над жилой и между жилой и коридором",
        LIVING_TOP[0],
        LIVING_TOP[1],
        T_LIVING_N,
        "bearing",
    ),
    Wall(
        "corr_w",
        "Стена коридора левая",
        CORRIDOR_LEFT[0],
        (_corr_x(y_corr_top(X_CORR_L_TOP) + T_CORRIDOR), y_corr_top(X_CORR_L_TOP) + T_CORRIDOR),
        T_CORRIDOR,
    ),
    Wall(
        "corr_n",
        "Стена коридора верхняя",
        (X_CORR_OUT_T, y_corr_top(X_CORR_OUT_T)),
        (X_BEAR, y_corr_top(X_BEAR)),
        T_CORRIDOR,
    ),
    Wall(
        "bear",
        "Непрерывная толстая стена",
        (X_BEAR, Y_BREAK_BEAR),
        (X_BEAR, 0),
        T_BEARING,
        "bearing",
    ),
    Wall(
        "dining_n",
        "Стена столовая — прихожая",
        (X_DINING_LEFT, 4280),
        (KITCHEN_LEFT[1][0], 4280),
        T_DINING_N,
    ),
    Wall(
        "kitchen_n",
        "Правый простенок кухни — экран гарнитура",
        (KITCHEN_SCREEN_START, 4260),
        (X_KITCHEN_RIGHT, 4260),
        KITCHEN_PARTITION_T,
    ),
    Wall(
        "kitchen_n_left",
        "Кухонная грань вровень с воздуховодом; ниша в прихожей",
        (x_kitchen(KITCHEN_FLUSH_Y), KITCHEN_FLUSH_Y),
        (X_DUCT_R - 1010, KITCHEN_FLUSH_Y),
        KITCHEN_PARTITION_T,
    ),
    Wall(
        "kitchen_n_duct",
        "Сохранённая перегородка за воздуховодом",
        (X_DUCT_R - 1010, 4260),
        (X_DUCT_R, 4260),
        KITCHEN_PARTITION_T,
    ),
    Wall(
        "dining_kitchen",
        "Перегородка столовая — кухня",
        (lerp_x(*DINING_RIGHT, 4280), 4280),
        DINING_RIGHT[0],
        KITCHEN_LEFT,
    ),
    Wall(
        "right",
        "Стена правая (кухня, прихожая)",
        (X_RIGHT, Y_BREAK_TOP),
        (X_RIGHT, 4260),
        T_RIGHT,
        "bearing",
    ),
    Wall(
        "right_kitchen",
        "Правая наружная стена кухни",
        (X_KITCHEN_RIGHT, 4260),
        (X_KITCHEN_RIGHT, 0),
        T_RIGHT_KITCHEN,
        "bearing",
    ),
    Wall("wet_s", "Стена санузлы — прихожая", (X_B2, Y_WET), (X_WET_E, Y_WET), T_WET),
    Wall("wc_bath", "Перегородка уборная — ванная", WC_RIGHT[1], WC_RIGHT[0], BATH_LEFT),
    Wall("bath_e", "Перегородка ванная — прихожая", (X_WET_E, Y_WC), (X_WET_E, Y_TOP), T_WET_PART),
    Wall(
        "bath_n",
        "Стена над ванной",
        (X_NOTCH, Y_BATH_TOP),
        (X_BATH_R, Y_BATH_TOP),
        Y_TOP - Y_BATH_TOP,
        "bearing",
    ),
    Wall(
        "hall_n",
        "Стена над уступом прихожей",
        (X_WET_E, Y_STEP),
        (X_NARROW - T_ENTRY_W, Y_STEP),
        Y_TOP - Y_STEP,
        "bearing",
    ),
    Wall(
        "entry_w",
        "Стена слева от тамбура входа",
        (X_NARROW, Y_STEP),
        (X_NARROW, Y_BREAK_TOP),
        T_ENTRY_W,
        "bearing",
    ),
    Wall("entry", "Входная стена", (X_NARROW, Y_ENTRY), (X_RIGHT, Y_ENTRY), T_ENTRY, "bearing"),
]

# ---------------------------------------------------------------- проёмы

Side = Literal["low", "high"]


@dataclass
class Door:
    """Дверь/проём в стене wall. a..b — проём вдоль оси стены (X для горизонтальной стены,
    Y для вертикальной); hinge — петли со стороны a ('low') или b ('high'); swing — сторона
    стены, куда открывается полотно: 'low' — к меньшим Y (X), 'high' — к большим."""

    mark: str
    name: str
    wall: str
    a: float
    b: float
    hinge: Side = "low"
    swing: Side = "low"
    part: str = "Однопольная Дверь"
    height: float = 2100
    leaf: bool = True
    swing_to: str = ""


# Привязки — по засечкам проёмов на фото БТИ (отсчёт от ближайших граней помещений).
DOORS = [
    Door(
        "Д1",
        "Входная",
        "entry",
        10100,
        10985,
        "high",
        "high",
        "Металлическая Дверь",
        swing_to="наружу (на площадку)",
    ),
    Door("Д2", "Уборная", "wet_s", 5230, 5915, "low", "low", swing_to="в прихожую"),
    Door("Д3", "Ванная", "wet_s", 6835, 7525, "high", "low", swing_to="в прихожую"),
    Door("Д5", "Жилая", "living_n", 3495, 4290, "high", "low", swing_to="в комнату"),
    Door(
        "Д6",
        "Балконная",
        "facade",
        3200,
        4290,
        "high",
        "high",
        "Однопольная Дверь",
        height=2300,
        swing_to="в комнату",
    ),
    Door(
        "П1",
        "Коридор — прихожая",
        "bear",
        y_corr_bottom(X_BEAR),
        Y_WET - 40,
        part="Простой Проем Двери",
        leaf=False,
    ),
    Door(
        "Д7",
        "Кабинет",
        "dining_n",
        DINING_RIGHT[1][0] - 1000,
        DINING_RIGHT[1][0] - 200,
        "high",
        "low",
        swing_to="в кабинет",
    ),
]


@dataclass
class Window:
    mark: str
    room: str
    wall: str
    a: float
    b: float
    sill: float = 800
    height: float = 1500
    part: str = "Окно"


WINDOWS = [
    Window("ОК1", "Жилая, торец", "end", 600, 1720),
    Window("ОК2", "Жилая", "facade", 940, 2040),
    Window("ОК3", "Столовая", "facade", 5905, 6980),
    Window("ОК4", "Кухня", "facade", 9735, 10635)  # по уточнению владельца: 550 мм до правой стены; видимый символ 900 мм,
]
# Остекление на фото — в средней трети наружной стены, ≈250 мм от наружной грани.
WINDOW_FRAME_FROM_OUTSIDE = 250

# ---------------------------------------------------------------- размеры

# Размеры внутри помещений по БТИ:
# (p1, p2, смещение размерной линии; + — влево от направления p1→p2).
_c0, _c1 = CORRIDOR_LEFT
DIMS: list[tuple[Pt, Pt, float]] = [
    # жилая 26-35
    ((0, 0), (4630, 0), 300),
    (LIVING_TOP[0], LIVING_TOP[1], -300),
    ((0, 0), LIVING_TOP[0], -300),
    ((4630, 0), LIVING_TOP[1], 300),
    # столовая 26-34
    ((X_DINING_LEFT, 0), DINING_RIGHT[0], 300),
    ((X_DINING_LEFT, 4280), DINING_RIGHT[1], -300),
    ((X_DINING_LEFT, 0), (X_DINING_LEFT, 4280), -300),
    # кухня 26-33
    ((KITCHEN_SCREEN_START, 4260), (X_KITCHEN_RIGHT, 4260), -400),
    ((KITCHEN_OPENING_START, Y_HALL), (KITCHEN_SCREEN_START, Y_HALL), -250),
    ((x_kitchen(KITCHEN_FLUSH_Y), KITCHEN_FLUSH_Y), (X_DUCT_R - 1010, KITCHEN_FLUSH_Y), -250),
    (KITCHEN_LEFT[0], (X_KITCHEN_RIGHT, 0), 1100),
    ((X_KITCHEN_RIGHT, 0), (X_KITCHEN_RIGHT, 4260), 300),
    ((X_DUCT_R - 1010, 3970), (X_DUCT_R, 3970), -250),
    ((X_DUCT_R, 3970), (X_DUCT_R, 4260), -250),
    ((DUCTS["duct_bottom"][1][0], 330), (X_DUCT_R, 330), 250),
    ((X_DUCT_R, 0), (X_DUCT_R, 330), -250),
    ((X_DUCT_R, 0), (X_KITCHEN_RIGHT, 0), 250),
    # прихожая 26-32
    ((X_B2, Y_HALL), (X_RIGHT, Y_HALL), 250),
    ((8200, Y_HALL), (8200, Y_WET), 0),  # 1,42 — правее дуг дверей Д2, Д3
    ((X_B2, Y_WET), (X_WET_E, Y_WET), -800),  # 3,95 — ниже дуг дверей
    ((X_WET_E, Y_WET), (X_WET_E, Y_STEP), -250),
    ((X_WET_E, Y_STEP), (X_NARROW, Y_STEP), -250),
    ((X_NARROW, Y_STEP), (X_NARROW, Y_ENTRY), -250),
    ((X_NARROW, Y_ENTRY), (X_RIGHT, Y_ENTRY), -250),
    ((X_RIGHT, Y_HALL), (X_RIGHT, Y_ENTRY), 250),
    # коридор 36
    (_c0, (X_BEAR, y_corr_bottom(X_BEAR)), 250),
    (_c1, (X_BEAR, y_corr_top(X_BEAR)), -250),
    (_c0, _c1, -250),
    ((X_BEAR, y_corr_bottom(X_BEAR)), (X_BEAR, y_corr_top(X_BEAR)), 250),
    # уборная 37
    ((X_B2, Y_WC), WC_RIGHT[0], 250),
    ((X_B2, Y_SHAFT), WC_RIGHT[1], -250),
    (WC_RIGHT[0], WC_RIGHT[1], 170),
    # ванная 38
    (BATH_LEFT[0], (X_BATH_R, Y_WC), 250),
    (BATH_LEFT[1], (X_NOTCH, Y_SHAFT), -250),
    ((X_NOTCH, Y_BATH_TOP), (X_BATH_R, Y_BATH_TOP), -250),
    ((X_NOTCH, Y_SHAFT), (X_NOTCH, Y_BATH_TOP), -250),
    (BATH_LEFT[0], BATH_LEFT[1], -250),
    ((X_BATH_R, Y_WC), (X_BATH_R, Y_BATH_TOP), 250),
    # балкон
    (BALCONY[1], BALCONY[2], 250),
    (BALCONY[2], BALCONY[3], 300),
]

# ---------------------------------------------------------------- подписи помещений

# Центр блока «номер в рамке / название / площадь» — примерно там, где подпись на БТИ.
TAGS: dict[str, Pt] = {
    "26-32": (10110, 6700),
    "26-33": (9330, 2300),
    "26-34": (X_DINING_LEFT + 1000, 2300),
    "26-35": (2315, 2300),
    "36": (3935, 5660),
    "37": (5600, 6735),
    "38": (7650, 6735),
    "": (3455, -1195),  # балкон
}
SCALE = 50  # масштаб плана; высоты текста — в мм на бумаге
TAG_TEXT = {"big": (2.5, 2.0), "small": (1.8, 1.6)}  # (номер и название, площадь)
