from desk import *
import base64
from review import audit
a=audit()
def pic(n):
    return '<img src="data:image/png;base64,'+base64.b64encode(Path(n+'.png').read_bytes()).decode()+'">'
def shape(g,color):
    poly=footprint(g)
    path=' '.join(f'{y-120:.1f},{x-5130:.1f}' for x,y in poly.exterior.coords)
    return f'<polygon points="{path}" fill="{color}"/>'
svg='<svg viewBox="-62 -102 1610 880" width="100%" style="display:block">'
svg+=shape(parts['desk'][0],'#e6c4a2')
svg+='<rect x="152" y="50" width="928" height="76" fill="none" stroke="#8b6045" stroke-width="3" stroke-dasharray="10 8"/>'
for k,i,col in [('pad',0,'#b6977c'),('input',0,'#384847'),('mouse',0,'#fffff9'),('main',0,'#837467'),('right',0,'#837467'),('main',6,'#162728'),('right',6,'#162728'),('port',0,'#344843')]:
    svg+=shape(parts[k][i],col)
svg+='''<g stroke="#3f6960" stroke-width="3" fill="none"><path d="M0 0v-65M1500 0v-65M0 -44h1500M-40 0h39M-40 700h39M-25 0v700"/><path d="M692 0v734" stroke-dasharray="9 9" opacity=".64"/></g>
<circle cx="93" cy="340" r="77" fill="#ac6938"/><circle cx="1210" cy="540" r="33" fill="#364745"/>
<g font-size="31" font-family="Arial" fill="#203e37" text-anchor="middle">
<text x="750" y="-59">1 500</text><text transform="translate(-34 350) rotate(-90)">700</text>
<text x="692" y="266">27″</text><text x="1160" y="336" transform="rotate(30 1160 336)">23,8″  /  30°</text>
<text x="933" y="247">Ø62</text><text x="692" y="496" fill="white">326 × 141</text>
<text x="692" y="760">Ось кресла</text></g></svg>'''
def start(n,title,small):
    return f'<section><header><span>КВ 26 &nbsp; / &nbsp; КАБИНЕТ &nbsp; · &nbsp; ВЕРСИЯ 08</span><span>{small} &nbsp; &nbsp; {n} / 02</span></header><h1>{title}</h1>'
html='''<!doctype html><meta charset=utf-8><title>Кабинет · КВ 26</title>
<style>@page{size:1400px 990px;margin:0}*{box-sizing:border-box}body{margin:0;background:#deddd6;font:19px/1.38 Arial;color:#233c36}section{width:1400px;height:990px;background:#fbf9f3;padding:44px 54px;break-after:page}header{display:flex;justify-content:space-between;font-size:15px;letter-spacing:1.6px;border-bottom:1px solid #adb9ac;padding-bottom:12px}h1{font:52px/1.05 Georgia;margin:24px 0 28px}main{display:grid;grid-template-columns:825px 1fr;gap:34px}img{width:100%;display:block}main img{height:565px;object-fit:cover}h2{font-size:23px;margin:0 0 7px}p{margin:0 0 20px}aside{border-top:2px solid #ba8456;padding-top:14px}footer{margin-top:22px;padding:17px 0 0;border-top:1px solid #adb9ac;display:grid;grid-template-columns:1fr 1fr 1fr;gap:32px;font-size:17px}b{display:block;margin-bottom:5px;color:#905731}a{color:inherit;text-underline-offset:3px}small{font-size:16px;color:#516862}.pair{display:flex;gap:16px;margin-top:15px}.pair img{width:404px;height:255px;object-fit:cover}.pair img:first-child{object-fit:contain;background:#eceae2}svg{height:351px}.pair img{height:191px}section+section aside{font-size:18px}section+section p{margin-bottom:13px}section+section footer{font-size:16px;margin-top:16px}section+section h1{margin-bottom:22px}</style>'''
html+=start('01','Два экрана за одним столом','РАБОЧИЙ СВЕТ')
html+=f'''<main><div>{pic("work")}<small>Визуализация. Экраны показаны выключенными, проводка условно опущена.</small></div>
<aside><h2>Основной 27″</h2><p>Кресло, клавиатура и экран стоят по одной оси. От расчётного положения глаз до центра экрана около 85 см. Верх экрана на высоте 1 200 мм от пола.</p>
<h2>Справа · Full HD</h2><p>Для примерки взят монитор 23,8″ с поворотной стойкой. В портретном режиме это 1 080 × 1 920. Разворот к креслу на 30° позволяет читать сообщения и документы сбоку.</p>
<h2>Что важно при посадке</h2><p>Правый экран выше основного на 128 мм. Часто читаемый текст лучше держать в середине экрана. Для долгой работы справа разверни кресло целиком. Высоту стоек настрой под себя.</p>
<small><a href="https://www.ccohs.ca/oshanswers/ergonomics/office/monitor_positioning.html">Положение экранов · CCOHS</a> &nbsp; / &nbsp; <a href="https://www.osha.gov/etools/computer-workstations/components/monitors">OSHA</a></small></aside></main>
<footer><div><b>Пример из Кишинёва</b><a href="https://ultra.md/product/27-dell-dell-pro-27-plus-qhd-monitor-p2725d">Dell P2725D</a> · 27″, QHD<br><a href="https://ultra.md/product/23-8-dell-p2425h">Dell P2425H</a> · 23,8″, Full HD, Pivot<br>Модели выбраны для проверки габаритов.</div>
<div><b>Клавиатура и мышь</b>До края стола перед клавиатурой 149 мм. Справа на коврике остаётся 205 мм. Полноразмерная клавиатура потребует больше места.</div>
<div><b>Подставки</b>Между ближайшими кромками экранов около 17 мм. Для поворота на 90° сначала отодвинь правый монитор от соседнего и подними по инструкции производителя.</div></footer></section>'''
html+=start('02','Стол, подключения и свет','РАЗМЕРЫ В ММ')
html+=f'''<main><div>{svg}<small>Вид сверху. Пунктиром показаны ось кресла и кабельный лоток под столешницей.</small>
<div class="pair">{pic('front')}{pic('late')}</div><small>Слева вид из Archicad. Справа визуализация режима «Поздняя работа».</small></div>
<aside><h2>Стол 1 500 × 700 × 760</h2><p>Толщина 40. Отверстие под кабели Ø62 с центром в 931 от левого торца и 166 от заднего края. Эти координаты нужно сверить с выбранными стойками и втулкой до сверления.</p>
<h2>Под столом</h2><p>На высоте 420 от пола расположены блоки O03 и O04 с семью розетками для компьютера, экранов и периферии. Рядом O05 с двумя портами RJ45. Разъёмы мониторов должны оставаться доступны.</p>
<h2>Слева от экрана</h2><p>O06 на высоте 900 — две розетки и USB-C. Выше по той же оси расположен O07 на высоте 1 220. Световую панель на мониторе регулирует отдельная ручка справа на столе.</p>
<h2>Окно и отражения</h2><p>При ярком солнце опусти штору до подоконника и проверь оба экрана с кресла. По геометрии даже нижняя часть окна может быть видна в отражении.</p></aside></main>
<footer><div><b>Рабочий свет</b>Расчётная средняя освещённость участка 740 × 370 около {round(a['light']['desk']['avg'][1])} лк. Для бумаги и мелких деталей оставь рабочий режим.</div><div><b>Поздняя работа</b>На том же участке около {round(a['light']['desk']['avg'][6])} лк. Оба значения ориентировочные. Фактический результат стоит измерить после монтажа.</div><div><b>Перед заказом</b>Проверь диагональ второго экрана, ход стоек, вылет ножек, крепление лампы и подключение двух дисплеев к компьютеру.</div></footer></section>'''
Path('office.html').write_text(html)

