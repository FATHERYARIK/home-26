"""Export a self-contained kitchen review with matched Archicad viewpoints."""

from base64 import b64encode
from pathlib import Path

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
section:nth-of-type(2) img{object-position:50% 36%}section:nth-of-type(3) img{object-position:50% 82%}figcaption{margin:.65em 0 0;font-size:1rem;font-weight:600}
aside{margin-top:1.4em;background:#eae3d9;padding:14px 20px;border-left:3px solid #997054;font-size:.94rem}
[hidden]{display:none} @media(max-width:690px){section{grid-template-columns:1fr;gap:1.3em}img{aspect-ratio:1}header{font-size:10px}button{font-size:14px;padding:9px 12px}}
@page{size:A4 landscape;margin:0}
@media print{main{max-width:none;padding:10mm 13mm}body{font-size:11pt;-webkit-print-color-adjust:exact}nav{display:none}section[hidden]{display:grid}section+section{break-before:page;padding-top:10mm;row-gap:4mm}img{height:116mm}h1{font-size:27pt}aside{font-size:11pt}}
</style>
<main><header><span>Квартира 26　/　Кухня</span><span>Интерьер 05</span></header>
<h1>Микроволновка на уровне столешницы</h1>
<p>Открываешь дверцу влево, берёшь миску двумя руками и ставишь её справа. Между пеналом и мойкой свободно 44 см. На правом виде показана миска диаметром 22 см.</p>
<nav>"""
tabs = ["СВЧ", "Вход", "Сортировка", "Техника", "Котёл", "Кухня"]
page += (
    "".join(
        f'<button aria-pressed="{str(i == 0).lower()}">{t}</button>' for i, t in enumerate(tabs)
    )
    + "</nav>"
)
pairs = [
    (
        ("soup_closed", "Нижний край СВЧ в 92 см от пола"),
        ("soup_open", "Место для миски с правой стороны"),
    ),
    (
        ("entry_closed", "Холодильник за простенком, слева от пенала"),
        ("clearance", "Вид сверху при открытии обеих дверец"),
    ),
    (
        ("sink_closed", "Мойка и встроенная посудомойка"),
        ("sink_open", "Два контейнера и открытая посудомойка"),
    ),
    (("counter", "Белые фасады в одну линию"), ("hob_detail", "Индукционная панель и духовка")),
    (("boiler_closed", "Съёмные панели под дуб"), ("boiler_open", "Тот же ракурс без панелей")),
    (("kitchen", "От входа в кухню"), ("window", "Окно, стол и ТВ")),
]
titles = [
    "",
    "Холодильник и проход",
    "Мойка и сортировка",
    "Рабочая зона",
    "Как скрыт котёл",
    "Кухня со стороны входа",
]
notes = [
    "",
    "Холодильник смещён в прихожую сразу за перегородку толщиной 75 мм. Между пеналом и краем прохода 138,5 см. При открытой на 90° СВЧ остаётся около 90 см до выступа у дивана. Холодильник открывается к зеркалу. Перенос потребует проверки розетки и вентиляции.",
    "Слева от мойки выдвигается секция шириной 40 см с двумя контейнерами. Справа открывается посудомойка шириной 60 см. Под чашей остаётся место для сифона. Открывание показано схематично.",
    "Столешница 270 × 62 см, высота 90 см. Для нарезки между мойкой и индукцией остаётся 96 см. У вытяжки собственный свет. Перед открыванием духовки задвиньте табурет. Ниши, вырезы и вентиляцию нужно сверить с выбранной техникой.",
    "В Archicad выберите комбинацию слоёв «КВ26 • 05 • Котёл без экрана». Боковые панели и торец снимаются отдельно. Труба видна над окном.",
    "",
]
for i, pair in enumerate(pairs):
    page += "<section" + (" hidden" if i else "") + ">"
    if i:
        page += f'<h2 style="grid-column:1/-1;margin:0;font:normal 1.9em Georgia,serif">{titles[i]}</h2>'
    for name, caption in pair:
        encoded = b64encode((here / (name + ".png")).read_bytes()).decode()
        page += f'<figure><img alt="{caption}" src="data:image/png;base64,{encoded}"><figcaption>{caption}</figcaption></figure>'
    if notes[i]:
        page += f'<div style="grid-column:1/-1">{notes[i]}</div>'
    page += "</section>"
page += """
<aside><strong>До заказа мебели.</strong> У котла показан декоративный экран без полок, дна и крышки. Труба остаётся открытой. По паспорту установленной модели со специалистом по газовому оборудованию нужно проверить допустимость экрана, материал, зазоры, вентиляцию и доступ к кранам и счётчику. Оттенок дуба выбирайте по образцу рядом с плиткой пола.</aside></main>
<script>
const tabs=[...document.querySelectorAll("button")], panels=document.querySelectorAll("section");
tabs.forEach((b,i)=>b.onclick=()=>tabs.forEach((t,j)=>{t.setAttribute("aria-pressed",i===j);panels[j].hidden=i!==j}));
</script></html>"""
(here / "kitchen.html").write_text(page)
