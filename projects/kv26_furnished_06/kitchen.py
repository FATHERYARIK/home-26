"""Export a self-contained kitchen review with matched Archicad viewpoints."""

from base64 import b64encode
from pathlib import Path

from modules import TITLES, WIDTHS

here = Path(__file__).resolve().parent
page = """<!doctype html><html lang="ru"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Квартира 26 · Кухня</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f7f4ee;color:#332e26;font:16px/1.45 -apple-system,BlinkMacSystemFont,Arial,sans-serif}
main{margin:auto;max-width:1250px;padding:24px 4%}
header{border-bottom:1px solid #cfc5b6;padding-bottom:12px;display:flex;justify-content:space-between;color:#806047;text-transform:uppercase;font-size:.72rem;letter-spacing:.13em}
h1{font:normal clamp(2rem,4vw,3.3rem)/1.05 Georgia,serif;letter-spacing:-.04em;margin:.56em 0 .35em}
p{max-width:74ch;margin:0 0 1em}nav{display:flex;gap:5px;flex-wrap:wrap;margin:14px 0}
button{cursor:pointer;border-radius:22px;padding:10px 16px;border:1px solid #d5c9ba;font:inherit;font-size:.92rem;color:#3d3023;background:transparent}
button[aria-pressed=true]{background:#49372d;color:white;border-color:#49372d}
section{display:grid;grid-template-columns:1fr 1fr;gap:1.6vw}
figure{margin:0;min-width:0}img{display:block;width:100%;aspect-ratio:1.09;object-fit:cover;border-radius:4px}
section:nth-of-type(6) img,section:nth-of-type(7) img{object-position:50% 5%}section:nth-of-type(2) img{object-position:50% 36%}section:nth-of-type(5) img{object-position:50% 82%}figcaption{margin:.65em 0 0;font-size:1rem;font-weight:600}
aside{margin-top:1.4em;background:#eae3d9;padding:14px 20px;border-left:3px solid #997054;font-size:.94rem}
[hidden]{display:none} @media(max-width:690px){section{grid-template-columns:1fr;gap:1.3em}img{aspect-ratio:1}header{font-size:10px}button{font-size:14px;padding:9px 12px}}
@page{size:A4 landscape;margin:0}
@media print{main{max-width:none;padding:10mm 13mm}body{font-size:11pt;-webkit-print-color-adjust:exact}nav{display:none}section[hidden]{display:grid}section+section{break-before:page;padding-top:10mm;row-gap:4mm}img{height:116mm}h1{font-size:27pt}aside{font-size:11pt}}
 .run{grid-column:1/-1;display:flex;gap:2px;font-size:12px;color:#372b20}
.run div{display:flex;align-items:center;justify-content:center;text-align:center;flex-direction:column;background:#eee5d7;padding:7px 0}
.run div:nth-child(-n+2){background:#795b43;color:white}
.run b{font-size:15px;font-weight:600}
@media print{section:first-of-type img{height:110mm}.run{font-size:10pt}.run div{padding:4px 0}}
@media screen and (max-width:840px){.run{display:grid;grid-template-columns:repeat(2,1fr)}.run div{flex-direction:row;gap:8px}}
</style>
<main><header><span>Квартира 26　/　Кухня</span><span>Интерьер 06</span></header>
<h1>Кухня по секциям</h1>
<p>Два пенала по 60 см и пять секций под столешницей. Стыки белых дверец совпадают со стыками нижних фасадов. Между мойкой и плитой 79,2 см.</p>
<nav>"""
tabs = [
    "Кухня",
    "СВЧ",
    "Проход",
    "Нарезка",
    "Сортировка",
    "Котёл",
    "Над окном",
    "Чайник",
    "Сушка",
    "У мойки",
    "Доска",
    "Общий вид",
]
page += (
    "".join(
        f'<button aria-pressed="{str(i == 0).lower()}">{t}</button>' for i, t in enumerate(tabs)
    )
    + "</nav>"
)
pairs = [
    (
        ("cabinet_run", "Пеналы и столешница длиной 240 см"),
        ("kitchen_use", "Кухня с выдвинутой сушкой"),
    ),
    (
        ("soup_closed", "Нижняя кромка СВЧ на высоте 99,1 см"),
        ("soup_open", "Справа можно сразу поставить миску"),
    ),
    (("entry_open", "Холодильник и СВЧ открыты"), ("clearance", "Дверцы в плане, вид сверху")),
    (
        ("prep_clear", "Между плитой и мойкой 79,2 см"),
        ("prep_board", "Съёмная доска 39 × 40 см над мойкой"),
    ),
    (
        ("sink_closed", "Посудомойка и контейнеры за фасадами"),
        ("sink_open", "Слева посудомойка, под мойкой контейнеры"),
    ),
    (
        ("boiler_closed", "Белые съёмные панели только сверху"),
        ("boiler_open", "Доступ к котлу и счётчику"),
    ),
    (("panel", "Белая панель в цвет потолка"), ("panel_open", "Линия трубы за панелью")),
    (
        ("bread_open", "Хлебница в сухом ящике под чайником"),
        ("brew", "Чайник и свободный край у плиты"),
    ),
    (
        ("dry_closed", "Сушка за фасадом справа от мойки"),
        ("dry_open", "Выдвижная решётка с поддоном"),
    ),
    (
        ("tap_detail", "Фильтрованная вода слева, Fairy справа"),
        ("filter", "Вид внутрь тумбы за контейнерами"),
    ),
    (("wet_sink", "Чаша открыта"), ("wet_board", "За доской открыт канал для стока")),
    (("kitchen", "Вид от входа в кухню"), ("window", "Окно, обеденный стол и ТВ")),
]
titles = [
    "",
    "Куда поставить горячую миску",
    "Холодильник со стороны кухни",
    "Где готовить",
    "Мойка и сортировка",
    "Фасад котла до потолка",
    "Примыкание потолка над окном",
    "Чайник у окна",
    "Сушка в нижнем ряду",
    "Что остаётся под рукой",
    "Куда стекает вода",
    "Кухня-гостиная",
]
notes = [
    "",
    "Дверца открывается влево. Справа от СВЧ до мойки 51,5 см. В глубине у фартука стоит доска, перед ней есть площадка 38 × 50 см. На виде из Archicad показана миска диаметром 22 см. Уровень тарелки принят приблизительно 105 см. Высоту поддона, вентиляцию и зазоры сверить по выбранным приборам.",
    "Два пенала шириной по 60 см стоят до простенка. При закрытых фасадах ширина входа 135,5 см. При открытии холодильника на 90° до выступа напротив остаётся около 77 см. Проверить ход петель и выдвижение ящиков выбранной модели. Зеркало в прихожей снова шириной 140 см.",
    "Столешница 240 × 62 см, высота 90 см. Для нарезки остаётся 79,2 см. Если положить съёмную доску на мойку, от края стекла до дальнего края доски получится 116,2 см на двух уровнях. За доской остаётся 54 мм открытой чаши. Перед заказом проверить опоры и смеситель.",
    "Слева от мойки в проёме 45 см стоит посудомойка шириной 44,8 см. Сушка в нижнем ящике справа. Под мойкой два контейнера выдвигаются на 30 см, за ними остаётся место для подключения. Перед заказом подобрать сифон и проверить его совместимость с контейнерами.",
    "Под котлом нет нижнего шкафа. Съёмный экран только наверху. Чайник стоит на столешнице. Котёл, труба и счётчик остались на своих местах. В Archicad комбинация слоёв «КВ26 • 06 • Котёл без экрана» скрывает съёмные панели.",
    "В эскизе труба проходит вплотную к оконной стене. Короб длиной 155 см и сечением 14 × 14 см уходит за полотно на 6 см. Видимая часть — 8 см. Над проёмом остаётся всего 1 см. До заказа нужны два замера по самой выступающей муфте — от стены и от плиты перекрытия.",
    "Чайник 1,7 л стоит у окна, в 20,8 см от стекла плиты. Для наполнения снимите доску с мойки. В чаше чайник можно сдвинуть к себе и поднять мимо излива. До заказа проверьте ход крышки и место розетки.",
    "Справа от мойки в тумбе шириной 60 см верхний ящик выдвигается на 45 см. В модели на решётке стоят двенадцать тарелок и шесть чашек. Вода собирается в съёмном поддоне. При открытом ящике до стола 64 см. До изготовления проверить направляющие, проветривание и снятие поддона.",
    "Левый рычаг смесителя подаёт фильтрованную воду, правый регулирует обычную. Для Fairy справа есть дозатор на 300 мл. Под мойкой слева место для фильтра, справа лоток для запаса Fairy. Для замены картриджа снимается выдвижной блок. Сифон и подводки показаны только как свободное место.",
    "Лоток выступает над чашей на 34 мм. Доска опирается на боковые полосы столешницы и оставляет вдоль заднего края мойки зазор 54 мм. В эскизе носик дозатора и слив лотка находятся над этим зазором. Перед изготовлением проверить шаблоны, ход ручки и сток на образце.",
    "",
]
for i, pair in enumerate(pairs):
    page += "<section" + (" hidden" if i else "") + ">"
    if i:
        page += f'<h2 style="grid-column:1/-1;margin:0;font:normal 1.9em Georgia,serif">{titles[i]}</h2>'
    for name, caption in pair:
        encoded = b64encode((here / (name + ".png")).read_bytes()).decode()
        page += f'<figure><img alt="{caption}" src="data:image/png;base64,{encoded}"><figcaption>{caption}</figcaption></figure>'
    if i == 0:
        modules = list(zip(TITLES, WIDTHS, strict=True))
        assert sum(w for name, w in modules) == 3600
        page += '<div class="run" aria-label="Ширина модулей от входа к окну">'
        for name, w in modules:
            page += f'<div style="flex:{w}"><span>{name}</span><b>{w // 10} см</b></div>'
        page += "</div>"
    if notes[i]:
        page += f'<div style="grid-column:1/-1">{notes[i]}</div>'
    page += "</section>"
page += """
<aside><strong>До заказа мебели.</strong> У котла показан декоративный экран без полок, дна и крышки. Над окном показана съёмная панель. По паспорту установленной модели со специалистом по газовому оборудованию нужно проверить допустимость обеих панелей, материал, зазоры, вентиляцию и доступ к кранам, счётчику и соединениям трубы. Оттенок дуба выбирайте по образцу рядом с плиткой пола.</aside></main>
<script>
const tabs=[...document.querySelectorAll("button")], panels=document.querySelectorAll("section");
tabs.forEach((b,i)=>b.onclick=()=>tabs.forEach((t,j)=>{t.setAttribute("aria-pressed",i===j);panels[j].hidden=i!==j}));
if(location.hash==="#sink")tabs[9].click();
if(location.hash==="#board")tabs[10].click();
if(["#coffee","#kettle"].includes(location.hash))tabs[7].click();
if(location.hash==="#dry")tabs[8].click();
if(location.hash==="#window")tabs[6].click();
if(location.hash==="#boiler")tabs[5].click();
</script></html>"""
(here / "kitchen.html").write_text(page)
