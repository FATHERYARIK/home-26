from rev import *
import base64, csv


def image(key):
    return (
        "data:image/png;base64," + base64.b64encode((root / (key + ".png")).read_bytes()).decode()
    )


pages = []


def sheet(h, tag, photos, notes):
    photos = "".join(
        f'<figure><img src="{image(k)}"><figcaption>{t}</figcaption></figure>' for k, t in photos
    )
    pages.append(
        f'<section><header><b>КВАРТИРА 26　　 /　　 ИНТЕРЬЕР 07</b><span>{tag}</span><b>0{len(pages) + 1}</b></header><h1>{h}</h1><div class="row">{photos}</div><div class="row">'
        + "".join(f"<div><h2>{a}</h2><p>{b}</p></div>" for a, b in notes)
        + "</div></section>"
    )


sheet(
    "От шкафа вытяжки до окна",
    "Кухня　 /　Верхний ряд",
    [
        ("kitchen", "01　Вид на весь узел"),
        ("joint", "02　Переход к экрану"),
        ("shelf", "03　Секция без фасада"),
    ],
    [
        (
            "Закрытый стык",
            "Между торцом экрана и верхним шкафом было 311 мм. Теперь здесь белая съёмная вставка 149 мм и фасад 153 мм. Оставшиеся 9 мм делятся на зазоры 3, 4 и 2 мм. Верхние планки сходятся на одной отметке.",
        ),
        (
            "Глубина имеет значение",
            "Узкий вкладыш смещён к вытяжке. Внутри 119 × 290 мм в плане. Можно поставить небольшие стаканы или чашки без ручек. Проверьте петлю, доступ рукой и крышку чайника. Не крепить к котлу и газовым трубам.",
        ),
        (
            "Сервис в приоритете",
            "Нужна возможность снять вставку и вкладыш со стороны кухни. Согласовать доступ к счётчику, кранам и оборудованию до заказа. Если разрешён только пустой участок перед котлом, исключить вкладыш и согласовать съёмную облицовку отдельно.",
        ),
    ],
)
sheet(
    "Под котлом и у подоконника",
    "Кухня　 /　Две позиции одной тележки",
    [
        ("cart", "01　Временно у торца"),
        ("window", "02　Парковка у окна"),
        ("inside", "03　Сняты нижние экраны"),
    ],
    [
        (
            "Сервировка",
            "Размер модуля на колёсах 360 × 460 мм, верх на высоте 756 мм. Два съёмных лотка и нижняя полка под салфетки, подносы или корзину. Для работы развернуть открытой стороной к себе. Не использовать как ступеньку или место для горячей техники.",
        ),
        (
            "Свободный доступ",
            "Подоконник по модели на высоте 810 мм. Разница с верхом тележки 54 мм. Перемещение вдоль окна проверено без вещей сверху. На месте проверить выступ подоконника, радиатор, шторы, створку и тормоза колёс. Перед коллектором не оставлять.",
        ),
        (
            "Экраны",
            "Верх и нижние щиты снимаются независимо. Между ними белые рейки скрывают подводы. Облицовка условная. Проёмы между рейками не подтверждают достаточную вентиляцию. Пока сервис не разрешил закрывать оборудование, оставить его открытым.",
        ),
    ],
)
link = "https://www.panlight.md/ru/interernoe-osveshenie/trekovaja-magnitnaja-sistema-slim/magnitnaia-sina-48-v-2-m-dlia-natiaznogo-potolka-cernaia-ultra-slim-pl-2mt26sf-bk.html"
sheet(
    "Чёрный трек и световые линии",
    "Потолок　 /　Одинаковый ракурс слева и по центру",
    [
        ("track", "01　При установленном полотне"),
        ("frame", "02　Полотно скрыто"),
        ("detail", "03　Опоры и адаптер"),
    ],
    [
        (
            "Несущая часть",
            "В модели опоры доходят до плиты на отметке 2600 мм. На опорах расположен профиль со светильниками. Полотно на отметке 2540 мм примыкает к боковым кромкам. Под подвесами у кровати отдельные платформы.",
        ),
        (
            "Запас по высоте",
            f'Для примерки взят габарит <a href="{link}">PANLIGHT PL-2MT26SF-BK</a> 60 × 42 мм для натяжного потолка. Из 60 мм опуска остаётся 18 мм. Проверить перепад плиты, монтажную деталь, ввод кабеля и торцевые элементы на реальном образце.',
        ),
        (
            "Световые линии",
            "Для 11 групп белых линий показан отдельный каркас, внешняя ширина 84 мм, рассеиватель 60 мм. Это проектные размеры. Профиль, сопряжение в углу и совместимость с полотном подбирает изготовитель. В ванной и уборной чёрных треков нет.",
        ),
    ],
)
sheet(
    "Кабинет, спальня и доступ к котлу",
    "Виды　 /　Согласование до монтажа",
    [
        ("office", "01　Кабинет"),
        ("bed", "02　Спальня"),
        ("service", "03　Техническая зона открыта"),
    ],
    [
        (
            "Свет",
            "Сохранены координаты и направления источников из версии Э06. Уточнить драйверы, способ регулирования, место доступной ревизии и совместимость модулей с шиной. После выбора оптики пересчитать освещённость и проверить блики.",
        ),
        (
            "До натяжки",
            "Сверить размеры и фактическое основание. Опоры в модели показывают принцип. Материал, шаг, нагрузку, крепёж, закладные и раскрой полотна утверждает исполнитель. Не сверлить по этой схеме и не прятать блоки питания без доступа.",
        ),
        (
            "До изготовления кухни",
            "Проверить модификацию Innovita по шильдику и требуемые отступы по её инструкции. Сервис проверяет вентиляцию, нагрев, возможность снять корпус и доступ к дымоходу. 8 пар труб показаны для примерки. Полная обвязка и реальная газовая линия требуют обмера.",
        ),
    ],
)


def path(g):
    return "M" + "L".join(f"{x:.1f} {-y:.1f}" for x, y in g.exterior.coords) + "Z"


svg = ['<svg viewBox="-360 -9080 12000 9800" xmlns="http://www.w3.org/2000/svg">']
for g in surfaces.values():
    svg.append(f'<path d="{path(g)}" stroke="#586e67" stroke-width="65" fill="#faf9f6"/>')
for g in strips.values():
    svg.append(f'<path d="{path(g)}" fill="#d19545" stroke="#d19545" stroke-width="15"/>')
rows = []
with open(root / "tracks.csv", "w", encoding="utf-8-sig", newline="") as f:
    writer = csv.writer(f, delimiter=";")
    writer.writerow(
        [
            "Марка",
            "Помещение",
            "Ось X",
            "Ось Y",
            "Конец X",
            "Конец Y",
            "Длина мм",
            "Группы",
            "Центры X/Y",
        ]
    )
    for k, room, x, y, L, d, heads in tracks:
        g = rails[k]
        r = marks[k]
        label = base.layout.v.names[room].replace("Столовая", "Кабинет")
        if room == "26-33":
            label = "Кухня"
        if room == "26-35":
            label = "Спальня"
        codes = " / ".join(i[2] for i in r)
        writer.writerow(
            [
                k,
                label,
                x,
                y,
                x + (L if d == "X" else 0),
                y + (L if d == "Y" else 0),
                L,
                codes,
                " ".join(f"{u:g}/{v:g}" for u, v, t in r),
            ]
        )
        rows.append(f"<tr><td>{k}</td><td>{label}</td><td>{codes}</td><td>{L}</td></tr>")
        svg.append(f'<path d="{path(g)}" fill="#152221" stroke="#152221" stroke-width="25"/>')
        for u, v, _ in r:
            svg.append(f'<circle cx="{u}" cy="{-v}" r="87" fill="#131918"/>')
        tx = x + (225 if d == "Y" else L / 2)
        ty = y + (L / 2 if d == "Y" else 262)
        svg.append(
            f'<text x="{tx}" y="{-ty}" font-size="200" font-weight="bold" text-anchor="middle">{k}</text>'
        )
svg.append("</svg>")
pages.append(
    '<section><header><b>КВАРТИРА 26　　 /　　 ИНТЕРЬЕР 07</b><span>Потолок　 /　Вид с пола в ориентации плана</span><b>05</b></header><h1>Восемь шин · девять спотов</h1><div class="map"><div>'
    + "".join(svg)
    + "</div><aside><h2>Размеры в мм</h2><table><tr><th>Шина</th><th>Место</th><th>Свет</th><th>Длина</th></tr>"
    + "".join(rows)
    + """</table><p>Всего 7000 мм по осям. Это длина в модели до подбора токовводов, концевиков, стыков и раскроя.</p><p>Чёрным показаны шины и оси спотов. Золотистым выделены белые световые линии. Координаты начала и конца каждой шины приведены в tracks.csv.</p>
<h2>Как посмотреть в Archicad</h2><p>Выберите комбинации «КВ26 • 07 • Интерьер», «Каркас без полотна» и «Потолок сверху». Для кухни есть виды «Чашки», «Доступ к коллектору» и «Обслуживание котла».</p></aside></div></section>"""
)
pages.append((root/'section.html').read_text())
css = """*{box-sizing:border-box}body{background:#dfe5df;font:17px/1.4 Arial;color:#213c36;margin:0}section{background:#faf9f5;max-width:1510px;margin:16px auto;padding:40px}header{display:flex;justify-content:space-between;border-bottom:1px solid #789480;padding-bottom:12px;letter-spacing:.08em;font-size:15px}h1{font-size:37px;line-height:1.12;margin:20px 0 24px}h2{font-size:22px}a{color:#86502b}.row,.map{display:grid;grid-template-columns:repeat(3,1fr);gap:26px}.map{grid-template-columns:60% 1fr}.map svg{width:100%}figure{margin:0}img{width:100%;height:560px;object-fit:contain;background:#e4e5df}figcaption{font-weight:bold;margin-top:6px}table{border-collapse:collapse;width:100%;text-align:left}td,th{padding:8px;border-bottom:1px solid #ddd}th{background:#23453f;color:white}
@media screen and (max-width:850px){section{padding:16px}.row,.map{grid-template-columns:100%;gap:6px}h1{font-size:28px}header{font-size:11px}img{height:auto;max-height:66vh}table{font-size:13px}}
@page{size:A3 landscape;margin:0}@media print{section{width:420mm;max-width:none;height:296mm;padding:12mm;margin:0;break-after:page}section:last-child{break-after:auto}body{print-color-adjust:exact}}"""
(root / "details.html").write_text(
    '<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Квартира 26 · Узлы 07</title><style>'
    + css
    + "</style>"
    + "".join(pages)
    + "</html>"
)
