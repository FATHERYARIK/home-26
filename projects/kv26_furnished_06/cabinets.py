"""Dimensioned front elevation and carcass study sourced from the saved kitchen groups."""

import itertools
import json
from html import escape
from pathlib import Path

from modules import EDGES, WIDTHS, verify

root = Path(__file__).parent
items = json.loads((root / "furniture.json").read_text())["items"]
audit = json.loads((root / "audit.json").read_text())
verify(items)
assert tuple(audit["modules"]["from_entry_mm"]) == WIDTHS
xs = [4290 - i for i in EDGES]
centres = [(a + b) / 2 for a, b in itertools.pairwise(xs)]
ink = "#302d28"
muted = "#77695b"
pine = "#1b625c"
rust = "#994820"
steel = "#aaa9a4"
wood = "#c49b76"
white = "#f7f5ef"
e = []
put = e.append


def line(x, y, a, b, col=ink, w=4, dash=""):
    put(
        f'<path d="M{x} {y}L{a} {b}" fill="none" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash or "none"}"/>'
    )


def box(x, y, w, h, fill, stroke=ink, sw=3, r=0):
    put(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    )

    if fill == wood and w > 50 and h > 55:
        for k in range(14, int(w) - 4, 19):
            line(x + k, y + 3, x + k, y + h - 3, "#b78e69", 1.6)


def label(x, y, t, n=48, c=ink, weight=400, anchor="middle"):
    put(
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-weight="{weight}" font-size="{n}" fill="{c}">{escape(str(t))}</text>'
    )


def row(a, b, y, t, col=pine):
    line(a, y, b, y, col, 3)
    for x in (a, b):
        line(x - 14, y + 18, x + 14, y - 18, col)
    label((a + b) / 2, y - 24, t, 55, col, 600)


def dim(x, z0, z1):
    a, b = 2540 - z1, 2540 - z0
    line(x, a, x, b, pine, 3)
    for y in (a, b):
        line(x - 20, y, x + 20, y, pine, 3)
    put(f'<g transform="translate({x - 20} {(a + b) / 2}) rotate(-90)">')
    label(0, 0, z1 - z0, 50, pine, 600)
    put("</g>")


def front(opened):
    e.clear()
    put("""<svg xmlns="http://www.w3.org/2000/svg" viewBox="-250 -440 4800 3420">
    """)
    box(0, 0, 4290, 2540, "#f1ece4")
    box(1240, 988, 2400, 652, "#eee5d9", "none")
    box(3640, 0, 650, 2540, "#ded3c6", "none")
    box(0, 12, 40, 2528, wood)
    keys = [
        "tower",
        "fridge",
        "fridge-front",
        "fridge-unit",
        "oven",
        "microwave",
        "dishwasher",
        "dish-door",
        "plinth-dw",
        "sink",
        "waste",
        "worktop",
        "dry-base",
        "dryer-front",
        "dry-rack",
        "dry-tray",
        "dry-plates",
        "dry-cups",
        "prep",
        "prep-window",
        "tap",
        "wet-tools",
        "wet-rack",
        "wet-tray",
        "wet-soap",
        "hood",
        "hob",
        "kettle",
        "screen",
        "board-upright",
        "board-stand",
        "bread-bin",
        "kettle-light",
        "boiler",
        "meter",
        "wet-filter",
        "wet-refill",
    ]
    keys += [k for k in items if k.startswith("upper-")]
    palette = {
        "kitchen-oak": wood,
        "plinth": "#584b40",
        "silk": white,
        "graphite": "#393a38",
        "screen": "#1e2224",
        "glass-black": "#2a3031",
        "white": "#f8faf9",
        "metal": steel,
        "iron": "#737979",
        "dark": "#3b3c39",
        "sage": "#869b80",
        "porcelain": "#fbf9f2",
        "clay": "#b07c55",
    }
    parts = []
    for key in keys:
        for p in items[key]["parts"]:
            x, y, z, w, d, h = p["q"]
            if opened:
                if key in ("screen", "screen-base", "fridge-front", "dryer-front", "dish-door"):
                    continue
                if key.startswith("upper-") and x == 10778 and z == 1593:
                    continue
                if key in ("tower", "fridge") and x == 10520 and 100 <= z < 2452 and d > 30:
                    continue
                if key in ("dry-base", "prep", "prep-window", "waste") and x == 10530:
                    continue
                if key == "waste":
                    continue
            if not opened and key in ("meter", "boiler", "wet-filter", "wet-refill"):
                continue
            if key == "worktop" or key == "hob":
                continue
            parts.append((x, key, p))
    for _, key, p in sorted(parts, key=lambda r: -r[0]):
        x, y, z, w, d, h = p["q"]
        if key == "sink" and z >= 678 and not opened:
            continue
        box(
            4290 - y - d,
            2540 - z - h,
            d,
            h,
            palette.get(p["mat"], "#e3d8ca"),
            ink if d >= 15 else "#49453e",
            min(3, d / 3, h / 3),
            min(6, d / 3, h / 3) if p["form"] == "rounded" else 0,
        )
    box(1240, 1640, 2400, 32, "#fffdfa")
    box(2887, 1632, 306, 8, "#171e1e")
    if opened:
        # Steel appliance doors hidden by the furniture fronts on the closed view.
        box(69.5, 650, 541, 1772, "#d4ded9")
        line(69.5, 1700, 610.5, 1700, muted, 6)
        box(1241, 1672, 448, 725, "#b8c2c0")
        box(1260, 1700, 410, 63, "#46514e")

        for i, t in enumerate(
            ["Холодильник", "Духовка", "ПММ 448", "Фильтр", "Сушка", "Ящик", "Ящик"]
        ):
            if i not in (0, 2):
                continue
            label(centres[i], 1200 if i == 0 else 2050, t, 46, pine, 600)
        for i in (2, 3, 4):
            centre = centres[i]
            label(centre, 535, "414" if i != 4 else "564", 48, pine, 600)
        label(3040, 530, "Вытяжка", 46, pine, 600)
        label(3040, 590, "598", 48, pine, 600)
        label(4120, 620, "Котёл", 50, rust, 600)
        label(4120, 688, "условно", 44, rust)
        label(3490, 510, "Открыто", 46, pine, 500)
    else:
        for x, name in zip(centres[2:], ["Посуда", "Стаканы", "Запасы", "Вытяжка", "Открыто"]):
            label(x, 531, name, 49, pine, 500)
        for x, name in zip(centres[2:], ["ПММ", "Сортировка", "Сушка", "Посуда", "Хлеб"]):
            label(x, 1897, name, 46, "#342416", 600)
        for x, name in zip(centres[4:], ["Ящик", "Кастрюли", "Ящик"]):
            label(x, 2265, name, 46, "#342416", 600)
        label(340, 1190, "Холодильник", 49, "#342416", 600)
        label(340, 2105, "Морозилка", 49, "#342416", 600)
        label(940, 1440, "СВЧ", 48, white, 600)
        label(940, 1970, "Духовка", 48, white, 600)
        label(3970, 515, "Экран", 52, "#342416", 600)
        label(3970, 580, "котла", 52, "#342416", 600)
    for a in xs:
        line(a, -283, a, -7, muted, 2)
        line(a, 2540, a, 2660, muted, 2)
    for a, b, w in zip(xs, xs[1:], WIDTHS):
        row(a, b, -84, w)
    row(40, 1240, -258, "1200")
    row(1240, 3640, -258, "2400")
    row(3640, 4290, -84, "650", rust)
    line(4290, -160, 4290, 0, rust, 2)
    line(20, -5, -52, -135, rust, 3)
    label(-47, -165, "40", 49, rust, 600)
    line(0, 2540, 4290, 2540, ink, 8)
    for i, (x, t) in enumerate(
        zip(centres, ["Холод", "Пенал", "ПММ", "Мойка", "Сушка", "Плита", "Чайник"])
    ):
        label(x, 2640, "0" + str(i + 1), 48, pine, 600)
        label(x, 2712, t, 46, ink, 500)
    label(3965, 2640, "Доступ", 46, rust, 600)
    label(3965, 2712, "к котлу", 46, rust)
    row(0, 4290, 2895, "4290  ·  стена по модели")
    dim(-130, 0, 2540)
    dim(4450, 0, 900)
    dim(4450, 900, 1552)
    dim(4450, 1552, 2540)
    line(1240, 1640, 4462, 1640, muted, 2, "12 16")
    line(3640, 988, 4462, 988, muted, 2, "12 16")
    put("</svg>")
    return "".join(e)


closed = front(False)
opened = front(True)
style = """*{box-sizing:border-box}body{margin:0;color:#302d28;background:#e9e6df;font:4mm/1.35 Arial,sans-serif}
section{width:420mm;height:297mm;padding:11mm 13mm;background:#fffdf8;margin:7mm auto;position:relative}
header,footer,nav{display:flex;justify-content:space-between;align-items:center}
header{font-size:3.4mm;color:#1b625c;letter-spacing:.45mm;border-bottom:.3mm solid #b4b7ad;padding-bottom:3mm}
footer{border-top:.3mm solid #b4b7ad;padding-top:3mm;position:absolute;bottom:10mm;left:13mm;right:13mm;color:#675c4c;font-size:3.5mm}
h1{font:normal 9.2mm Georgia,serif;margin:4mm 0 1mm;letter-spacing:-.25mm}
h2{font-size:4.5mm;color:#1b625c;margin:5mm 0 1.5mm}
p{margin:0 0 3mm}.split{display:grid;grid-template-columns:320mm 1fr;gap:6mm;align-items:center}
svg{width:100%;display:block;font-family:Arial,sans-serif}
aside{font-size:3.85mm;border-left:.3mm solid #cbc5bc;padding-left:5mm}
a{color:#185d58;text-underline-offset:.7mm}
table{width:100%;border-collapse:collapse;margin:6mm 0 4mm}th{text-align:left;color:#1b625c;font-size:3.7mm}
th,td{border-bottom:.3mm solid #d5d0c8;padding:3.1mm 3mm;vertical-align:top}td:first-child{font-weight:bold;color:#1b625c}
td:nth-child(2){font-weight:bold}tr:nth-child(even){background:#f4f1ea}
.col{display:grid;gap:6mm;grid-template-columns:1fr 1fr 1fr}.col div{background:#f2eee5;padding:4mm}
.col h2{margin-top:0}.bar{display:flex;gap:.8mm;margin:5mm 0 2mm}
.bar span{display:block;background:#eadfd2;padding:2.4mm 0;text-align:center}
.bar span:nth-child(3){background:#1b625c;color:white}
nav{max-width:1100px;margin:15px auto;justify-content:center;gap:8px}
button{font:15px Arial;padding:11px 16px;cursor:pointer;border:1px solid #c3b5a3;border-radius:30px;background:#fffdf8}
button.on{background:#1b625c;color:white}
@page{size:420mm 297mm;margin:0}
@media print{nav{display:none}section{display:block!important;margin:0;break-after:page}section:last-of-type{break-after:auto}body{background:white;print-color-adjust:exact}}
@media screen{section{margin:0 auto 16px;width:min(100%,1400px);height:auto;padding:24px;font-size:15px}.split{grid-template-columns:minmax(0,1fr) 232px;gap:16px}footer{position:static;margin-top:15px}aside{font-size:14px}}
@media screen and (max-width:920px){section{padding:12px}.split,.col{display:block}aside{border:0;padding:0}h1{font-size:27px}header,footer{font-size:10px;letter-spacing:0}.col div{margin-bottom:8px}.schedule{overflow:auto}table{min-width:970px}nav{flex-wrap:wrap}button{font-size:13px;padding:9px} .bar{font-size:11px} svg{min-width:740px}.drawing{overflow:auto}}"""


def sheet(n, title, main):
    return f"""<section><header><span>КВ. 26　 /　 КУХНЯ　 ·　 ИНТЕРЬЕР 06</span><span>КИШИНЁВ　 /　 0{n} ИЗ 03</span></header><h1>{title}</h1>{main}<footer><span>Размеры в мм　 ·　 Вид от стола　 ·　 Вход слева, окно справа</span><span>{"А3　 /　 1∶15 при печати 100 %　 ·　 " if n < 3 else ""}Для расчёта стоимости. Перед раскроем нужен контрольный обмер.</span></footer></section>"""


one = sheet(
    1,
    "Кухня со стороны стола",
    f"""<div class="split"><div class="drawing">{closed}</div>
<aside><h2>Два пенала</h2><p>Оба по 600 мм. Добор у входа 40 мм оставлен для подгонки. Стыки холодильника зависят от петель прибора.</p>
<h2>Пять секций</h2><p>От пенала идут 450, 450, 600, 600 и 300 мм. Стыки совпадают, над чайником оставлено свободное место.</p>
<h2>Два уровня ящиков</h2><p>Справа от мойки у всех трёх тумб фасады высотой по 350 мм. Между ними профиль 25 мм.</p>
<h2>Плита и вытяжка</h2><p>Общая ось проходит в 1250 мм от оконной стены. Вытяжка шириной 598 мм над панелью 306 мм.</p>
<h2>У окна</h2><p>В зоне 650 мм только верхний съёмный экран. Под котлом оставлен доступ к сетям. Размеры экрана требуют обмера и согласования.</p></aside></div>""",
)
two = sheet(
    2,
    "Что находится за фасадами",
    f"""<div class="split"><div class="drawing">{opened}</div>
<aside><h2>Корпуса</h2><p>При боковинах 18 мм в модуле 450 мм между стенками остаётся 414 мм. Корпус верхних шкафов глубиной 330 мм, нижних 560 мм.</p>
<h2>03　Посудомойка</h2><p>Между пеналом и мойкой свободный проём 450 мм. Внутренних боковин у посудомойки нет.</p>
<h2>04　Под мойкой</h2><p>Выдвижной блок сортировки снят для обзора. Слева фильтр, справа запас Fairy. Сифон и шланги нужно подобрать.</p>
<h2>05　Сушка</h2><p>В тумбе 600 мм внутри 564 мм. В верхнем ящике решётка с поддоном, под ней отдельный ящик. При ходе 450 мм до стола 640 мм.</p>
<h2>07　У котла</h2><p>В верхнем ящике тумбы 300 мм предусмотрена съёмная хлебница 186 × 386 × 172 мм. Над чайником отдельный свет.</p></aside></div>""",
)
rows = [
    (
        "01",
        "Холодильник",
        "600",
        "584 × 723 / 1049 / 553",
        "Bosch KIN86VFE0. Ниша 564 × 590 × 1775, канал сзади 42 мм. Сверить деление дверец и живое сечение решёток.",
    ),
    (
        "02",
        "Духовка и СВЧ",
        "600",
        "594 × 235 / 1071",
        "Ниши 564 × 590 × 595 и 564 × 590 × 382. От пола до низа духовки 380, СВЧ 991. Полка между ними 16 мм.",
    ),
    (
        "03",
        "Посудомойка",
        "450",
        "446 × 725",
        "Bosch SPV2IKX10E. Проём 450, высота 868. Проверить вес фасада, ход двери и съёмный цоколь.",
    ),
    (
        "04",
        "Мойка",
        "450",
        "446 × 725",
        "Franke ANX 110-34. Мойка 370 × 430, ось в 685 мм от торца столешницы со стороны пеналов. Разметка по шаблону.",
    ),
    (
        "05",
        "Сушка и ящик",
        "600",
        "596 × 350　× 2",
        "Ориентир INOXA 5703EY-60PC. Проверить монтаж GRASS, высоту с тарелками, вентиляцию и снятие поддона.",
    ),
    (
        "06",
        "Индукция",
        "600",
        "596 × 350　× 2",
        "Bosch PIB375FB1E. Эскиз выреза 270 × 490. Ось в 1800 мм от начала столешницы. Над ней Bosch DFM064W54.",
    ),
    (
        "07",
        "У окна",
        "300",
        "296 × 350　× 2",
        "Чайник на столешнице, снизу два ящика. Проверить выемку хлебницы при выдвижении на 500 мм.",
    ),
]
table = "".join("<tr>" + "".join("<td>" + t + "</td>" for t in row) + "</tr>" for row in rows)
bar = "".join(
    f'<span style="flex:{w}">{k}<br><b>{w}</b></span>'
    for k, w in [("У СВЧ", 515), ("Чаша", 340), ("Нарезка", 792), ("Стекло", 306), ("У окна", 447)]
)
three = sheet(
    3,
    "Ведомость для мебельщика",
    f"""<p>Столешница 2400 × 620 × 32 на отметке 900. Габариты ниш указаны в порядке ширина × глубина × высота. Фасады указаны по ширине и высоте.</p>
<div class="bar">{bar}</div>
<div class="schedule"><table><colgroup><col style="width:5%"><col style="width:15%"><col style="width:9%"><col style="width:19%"><col></colgroup>
<tr><th>№</th><th>Назначение</th><th>Ширина</th><th>Дубовые фасады</th><th>Что учесть при расчёте</th></tr>{table}</table></div>
<div class="col"><div><h2>Белый верх</h2>Два фасада 446 × 855 и два 596 × 855. Между ними 4 мм. Низ лицевых панелей на отметке 1593, нижняя планка и вытяжка на 1552. До эскизного потолка сверху 12 мм.</div>
<div><h2>Корпуса и фурнитура</h2>В расчёте <a href="https://mobilier.md/materiale-placi/pal-melaminat/dsp_egger-ro/w960-sm-alb-clasic-2800x2070x18-eg-pal-melaminat.html">плита 18 мм</a>, <a href="https://sebas.md/shop/glisiere-sub-sertar-cu-tip-on-extragere-totala-blum/">направляющие 500 мм</a> для обычных ящиков и <a href="https://sebas.md/ru/shop/sushka-dlya-posudy-vydvizhnaya-pod-fasad-v-korpus-elitte-inoxa/">сушка на 600 мм</a>. Низ фасадов 115 мм, верх 840 мм. Профиль под столешницей 28 мм.</div>
<div><h2>До заказа</h2>Проверить стену на трёх высотах, углы, уровень пола, потолок и привязки сетей. Согласовать экран, вентиляцию и доступ к котлу со специалистом. Подтвердить артикулы до сверления.</div></div>
<h2>Привязки от стены у входа</h2><p>После добора секции начинаются на 40, 640, 1240, 1690, 2140, 2740 и 3340 мм. Столешница заканчивается на 3640 мм. Ось мойки — 1925 мм, ось плиты и вытяжки — 3040 мм. Положение чистовых стен и размеры торцевых панелей нужно сверить до заказа.</p>
<p>Фасады под дуб указаны по секциям. У пеналов через косую черту перечислены высоты снизу вверх. У секций 05–07 указаны ширина, высота и количество. Габариты профилей и зазоры предварительные.</p>""",
)

page = (
    """<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Квартира 26 · Развёртка кухни</title><style>"""
    + style
    + """</style><nav><button>Фасады</button><button>Внутри</button><button>Мебельщику</button></nav>"""
    + one
    + two
    + three
    + """<script>
const tabs = [...document.querySelectorAll("button")], pages = [...document.querySelectorAll("section")];
function show(n){tabs.forEach((t,i)=>{t.className=i===n?'on':'';t.setAttribute('aria-pressed',i===n);pages[i].hidden=i!==n})}
tabs.forEach((t,i)=>t.onclick=()=>show(i));show(0)
</script></html>"""
)
(root / "cabinets.html").write_text(page)
