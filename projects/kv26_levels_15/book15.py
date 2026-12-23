import csv,json,html
from pathlib import Path
R=Path(__file__).resolve().parent
with open(R/'points.csv',encoding='utf-8-sig') as f: head,*rows=csv.reader(f,delimiter=';')
rep={p['code']:p for p in json.loads((R/'report.json').read_text())}
assert len(rows)==len(rep)==90
out="""<!doctype html><html lang="ru"><meta charset="utf-8"><title>Квартира 26 · Высоты розеток и выключателей</title><style>
@page{size:297mm 210mm;margin:0}*{box-sizing:border-box}body{background:#dedfd9;color:#1c332f;margin:0;font:15px/1.35 Arial,sans-serif}
section{position:relative;width:297mm;height:209.7mm;background:#fdfcf8;margin:24px auto;padding:9mm 11mm;break-after:page}
header,footer{display:flex;justify-content:space-between;letter-spacing:1.45px;font-size:11px;text-transform:uppercase;color:#455c56}
header{border-bottom:1px solid #b9c6bd;padding-bottom:10px}footer{position:absolute;bottom:8mm;left:11mm;right:11mm;border-top:1px solid #b9c6bd;padding-top:10px}
h1{font:normal 36px/1.1 Georgia;margin:17px 0 18px;letter-spacing:-.6px}main{display:grid;grid-template-columns:1fr 307px;gap:26px}img{width:100%;display:block}aside{background:#ebefe9;align-self:start}
aside img{height:355px;object-fit:cover}aside p{margin:12px 15px;font-size:14px}aside h3{margin:12px 15px 0;font-size:16px}b{font-weight:bold}table{border-collapse:collapse;width:100%;font:13px/1.2 Arial;font-variant-numeric:tabular-nums}td,th{text-align:left;border-bottom:1px solid #dde3dd;padding:2.45px 5px}th{font-weight:normal;color:white;background:#33574e;font-size:12px;height:29px}td:nth-child(1){font-weight:bold}td:nth-child(4),td:nth-child(5),th:nth-child(4),th:nth-child(5){text-align:right}td:nth-child(5){font-weight:bold;color:#136554}td:last-child{font-size:11px;padding-left:12px}
tr.reserve td{color:#86482c;background:#fbf1e6}td:nth-child(4){color:#5a6361}.intro{display:grid;grid-template-columns:1fr 1fr 1fr;gap:18px}figure{margin:0}figure img{height:330px;object-fit:cover}figure p{margin:5px 0;font-size:14px}figure h3{margin:13px 0 4px}article{margin-top:18px;background:#e9eee7;padding:14px 17px;font-size:14px;line-height:1.42}
a{color:#19554b}.caption{font-size:13px;margin-top:12px;color:#4b5f59}strong{color:#944b2a}
@media print{section{margin:0}}@media screen and (max-width:900px){section{width:100%;height:auto;padding:16px}main,.intro{display:block}figure{margin-bottom:20px}footer{position:static;margin-top:24px}header,footer{gap:20px;font-size:10px}article{margin-bottom:20px}table{font-size:11px}td,th,td:last-child{font-size:10px;padding:4px 2px}aside{margin-top:20px;padding-bottom:8px}h1{font-size:28px}figure img{height:auto}}
</style><body>"""
def start(i,title):
 return f'<section><header><b>КВАРТИРА 26　 /　 ВАРИАНТ 15</b><span>Электрика　 ·　 {i:02} / 06</span></header><h1>{title}</h1>'
end='<footer>Archicad 29　 /　 Эскиз для согласования<span>Высота оси от чистого пола　 ·　 мм</span></footer></section>'
out+=start(1,'Высоты розеток и выключателей')+'<div class="intro">'
for pic,title,text in [('entrance','У входа　·　400 / 955 / 1450','Нижняя розетка, выключатель и домофон на одной вертикали. Панель сценариев слева выровнена с клавишами.'),('laundry','Постирочная　·　955','Розетки стиральной и сушильной машин, уборки и базы робота на одной высоте с выключателями. Шаг соседних механизмов в группах 71 мм.'),('night','Спальня　·　775 / 885','Над обеими тумбами одинаковые пары. Клавиши совпадают по высоте с блоками под зеркалом. Вилки ниже клавиш.')]:
 out+=f'<figure><img src="after/{pic}.png"><h3>{title}</h3><p>{text}</p></figure>'
out+='''</div><article><b>Проверено 90 позиций.</b> У 42 изменилась высота, ещё у двух только положение вдоль стены. 64 позиции видны в интерьере. <strong>26 позиций требуют согласования</strong> и показаны в таблицах цветом. Отметка вывода техники обозначает потребителя. Место для подключения нужно выбрать по паспорту прибора.<br><a href="https://ednc.gov.md/wp-content/uploads/2025/06/NCM-G.01.02-2025.pdf#page=57">Молдова · NCM G.01.02:2025, пп. 15.36–15.37, 15.44, 15.49</a>　Розетки до 1000 мм, выключатели общего света от 800 до 1700 мм. Отметки 400 и 955 мм выбраны для этой квартиры.</article>'''+end
pages=[
('K','Кухня и гостиная','kitchen','Фартук и места отдыха','При столешнице 900 мм низ рамки K01 находится на 52 мм выше неё. Для чайника проверьте габарит угловой вилки. K09 расположен точно над K01.','K22 и K23 выше спинки на 125 мм по центру. В панели осталось 38 мм под механизмы. Сверить глубину до заказа.','Проверить на месте расстояние от выключателей и розеток до газовых труб, минимум 500 мм. Розетки над и под мойкой исключить.'),
('BL','Спальня и балкон','desk','Мебель задаёт высоту','B12 и B13 сдвинуты вместе на 24 мм от лампы. Между нижним краем рамки и столешницей остаётся 117 мм.','B07 оставлена на 650 мм. На высоте 400 мм розетка попадала на профиль ночного света.','B16, L01 и L02 требуют проверки откосов, отделки и условий на балконе. L01 привязана к нулю квартиры до уточнения отметки пола балкона.'),
('O','Кабинет','coffee','Кофе и рабочее место','O10 и O11 по сторонам кофемашины выровнены на 995 мм. Между корпусом и краями рамок оставлено около 49 мм с обеих сторон.','O03–O05 собраны под столом на 400 мм. O06 доступна над столом. Выше неё размещено управление светом O07.','O08 и O09 выровнены между консолью и телевизором. Проверить вилки и поворот сетевого кабеля после выбора техники.'),
('H','Прихожая','hall','Свободная стена у полок','H11 включает полки. Клавиши H14 стоят на той же высоте. Под ними розетки H12 для уборки. Термостат H13 остаётся вне витрины.','У входа H01, H02 и H03 на одной вертикали. H06 под сетевым узлом, выше на его оси предусмотрена отметка H05.','Размеры щита, домофона и сетевого бокса сверить по выбранному оборудованию. H07 обозначает внутренний звонок.'),
('CWA','Постирочная, ванная и уборная','bath','Управление снаружи','W01 и A01 на 955 мм со стороны прихожей. Термостаты находятся прямо над соответствующими выключателями на 1450 мм.','В постирочной проверить длину шнуров, одновременную нагрузку, монтажные рамки и доступ при открытых люках.','A05 и W04 остаются резервом. До проверки мокрых зон и защиты электриком для зарядки щёток предусмотрена B08 в спальне.')]
for i,(codes,title,pic,label,first,second,tip) in enumerate(pages,2):
 out+=start(i,title)+'<main><div><table><thead><tr><th>Код</th><th>Назначение</th><th>Устройство</th><th>Было</th><th>Стало</th><th>Статус</th></tr></thead><tbody>'
 for r in sorted((r for r in rows if r[0][0]in codes),key=lambda r:(codes.index(r[0][0]),r[0])):
    k=r[0];q=rep[k];cl='reserve' if q['reserve']else ''
    status='Согласовать' if cl else 'В модели'
    out+=f'<tr class="{cl}"><td>{k}</td><td>{html.escape(r[2])}</td><td>{html.escape(r[3])}</td><td>{q["old"]:g}</td><td>{q["h"]:g}</td><td>{status}</td></tr>'
 out+=f'</tbody></table><p class="caption">{tip}</p></div><aside><img src="after/{pic}.png"><h3>{label}</h3><p>{first}</p><p>{second}</p></aside></main>'+end
(R/'heights.html').write_text(out+'</body></html>')
