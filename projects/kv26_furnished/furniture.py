"""Test furniture layout, metres; same parts feed Archicad and the web viewer."""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE),str(ROOT/'tools')]
import geometry as g
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

C={'oak':'#b79570','cream':'#e9e3d7','sage':'#a6b39b','linen':'#c5c4ad','dark':'#303d3c','white':'#f7f5ed','stone':'#c9c5b9','metal':'#9aa7a6','blue':'#335468','clay':'#bf8f73','sand':'#dbcdad'}
items=[]
def item(id,name,room,kind,x,y,w,d,h,block=True,notes='',footprints=None):
    obj=dict(id=id,name=name,room=room,kind=kind,x=x,y=y,w=w,d=d,h=h,block=block,notes=notes,parts=[],footprints=footprints or [[[x,y],[x+w,y],[x+w,y+d],[x,y+d]]])
    items.append(obj);return obj

def part(o,x,y,z,w,d,h,color='cream',shape='box'):
    o['parts'].append(dict(x=round(x,4),y=round(y,4),z=round(z,4),w=round(w,4),d=round(d,4),h=round(h,4),color=C.get(color,color),shape=shape))

def legs(o,w,d,h=.72):
    for x in [.05,w-.09]:
        for y in [.05,d-.09]:part(o,x,y,0,.04,.04,h,'dark')

def cabinet(id,name,room,x,y,w,d,h=2.4,color='cream',front='south'):
    o=item(id,name,room,'cabinet',x,y,w,d,h)
    part(o,0,0,.08,w,d,h-.08,color)
    n=max(1,round((w if front=='south' else d)/.45))
    for i in range(n):
        if front=='south':
            a=w/n;part(o,i*a+.008,-.008,.12,a-.016,.025,h-.15,color);part(o,(i+.86)*a,-.034,h*.5,.012,.018,.16,'dark')
        else:
            a=d/n;part(o,-.008,i*a+.008,.12,.025,a-.016,h-.15,color);part(o,-.033,(i+.86)*a,h*.5,.018,.012,.16,'dark')
    if front=='east':
        for p in o['parts']:p['x']=round(w-p['x']-p['w'],4)
    return o

def desk(id,name,room,x,y,w,d,front='north'):
    o=item(id,name,room,'desk',x,y,w,d,.76);legs(o,w,d);part(o,0,0,.72,w,d,.04,'oak')
    return o

def chair(id,room,x,y,w=.48,d=.5,front='south'):
    o=item(id,'Стул' if room=='26-33' else 'Рабочее кресло',room,'chair',x,y,w,d,.85)
    legs(o,w,d,.43);part(o,0,0,.43,w,d,.09,'linen','rounded');part(o,.02,d-.07,.52,w-.04,.07,.33,'sage','rounded')
    if front=='north':
        for p in o['parts']:p.update(x=round(w-p['x']-p['w'],4),y=round(d-p['y']-p['d'],4))
    if front in ('east','west'):
        for p in o['parts']:
            px,py,pw,pd=p['x'],p['y'],p['w'],p['d']
            p.update(x=round(d-py-pd if front=='east' else py,4),y=round(px if front=='east' else w-px-pw,4),w=pd,d=pw)
        o['w'],o['d']=d,w;o['footprints']=[[[x,y],[x+d,y],[x+d,y+w],[x,y+w]]]
    return o

# Kitchen: right wall, continuous base units, eye-level storage, service access.
for id,name,y,length,kind in [
 ('prep-window','Поверхность рядом с оконным пеналом',.66,.29,'prep'),('sink','Мойка',.95,.6,'sink'),
 ('dishwasher','Встроенная посудомойка',1.55,.6,'dishwasher'),('prep','Зона подготовки 600 мм',2.15,.6,'prep'),
 ('oven','Духовой шкаф и варочная панель',2.75,.6,'oven')]:
    o=cabinet(id,name,'26-33',10.605,y,.56,length,.88,'sage','west');o['kind']=kind
    o['parts']=[p for p in o['parts'] if not (p['color']==C['dark'] and p['h']==.16)]
    part(o,-.026,.02,.82,.012,length-.04,.012,'dark')
    part(o,-.02,-.006,.88,.6,length+.012,.035,'stone')
    if kind=='sink':
        part(o,.12,.09,.916,.37,.42,.012,'metal','rounded');part(o,.15,.12,.924,.31,.36,.008,'dark','rounded')
        part(o,.47,.27,.92,.025,.025,.25,'metal');part(o,.37,.27,1.145,.12,.025,.025,'metal')
    if kind=='dishwasher':part(o,-.027,.1,.64,.018,.4,.022,'metal')
    if kind=='oven':
        part(o,-.032,.06,.27,.02,.48,.39,'dark');part(o,-.052,.1,.59,.02,.4,.025,'metal')
        part(o,.06,.04,.918,.48,.52,.015,'dark')
        for a in [.16,.42]:
            for b in [.16,.44]:part(o,a-.065,b-.065,.934,.13,.13,.005,'metal','round')
fridge=cabinet('fridge','Холодильник в прямой композиции кухни','26-33',10.485,3.35,.65,.7,2.15,'cream','west')
# One uninterrupted plane of flat upper fronts, with no exposed louvres or notches.
for id,y,d in [('upper-window',.66,.29),('upper-a',1.55,.6),('upper-b',2.15,.6)]:
    o=item(id,'Прямой верхний фасад от 1480 мм до потолка','26-33','upper',10.845,y,.33,d,1.12,False,'Ровный фасад в одной плоскости. Техническая зона за верхом съёмная; доступ и внутренние детали предварительные.')
    part(o,0,0,1.48,.33,d,.92,'cream')
    part(o,-.020,.002,1.48,.020,d-.004,1.12,'cream')
    part(o,-.016,.04,1.477,.009,d-.08,.003,'#fff1d6','light')
o=item('fridge-upper','Прямая антресоль над холодильником до потолка','26-33','upper',10.485,3.35,.65,.7,.43,False,'Ровный фасад без вырезов. Короб вытяжки проходит позади торца пенала, вентиляция холодильника уточняется по модели.')
part(o,0,0,2.17,.65,.7,.23,'cream');part(o,-.025,.002,2.17,.025,.696,.43,'cream')
o=item('hood-upper','Прямой фасад со встроенной вытяжкой','26-33','upper',10.845,2.75,.33,.6,1.12,False,'Съёмный прямой фасад до потолка. Вытяжка встроена снизу.')
part(o,-.020,.002,1.48,.020,.596,1.12,'cream')
for y in [0,.582]:part(o,0,y,1.48,.33,.018,.92,'cream')
o=item('hood','Встроенная вытяжка под шкафом','26-33','hood',10.86,2.80,.27,.50,.035,False)
part(o,0,0,1.445,.27,.50,.035,'metal');part(o,.11,.13,1.48,.15,.24,.90,'cream')
# Confirmed by owner: the corner BETWEEN WINDOW AND RIGHT-HAND KITCHEN RUN.
o=item('boiler','Котёл у стены в углу между окном и гарнитуром','26-33','boiler',10.855,.04,.32,.58,.95,False,'Положение подтверждено владельцем. Задняя грань в эскизе в 10 мм от правой стены; реальная модель и монтажные зазоры не обмерены.')
part(o,0,0,1.22,.32,.58,.95,'white','rounded');part(o,-.015,.15,1.40,.015,.26,.12,'dark')
o=item('boiler-cabinet','Прямой пенал котла в углу от пола до потолка','26-33','cabinet',10.825,.01,.358,.64,2.6,True,'Пенал между окном и гарнитуром: фронт не перекрывает окно, фасад в общей плоскости верхних шкафов, глубина 358 мм. Фасады съёмные, скрытые зоны сзади открыты. Требования монтажа и вентиляции проверяются по реальному котлу.')
o['specification']={'service_access':'removable_fronts','engineering_verified':False,'owner_location':'corner_between_window_and_kitchen'}
for y in [0,.628]:part(o,.020,y,0,.075,.012,2.6,'cream')
for z,h in [(.08,.80),(.89,1.29),(2.19,.19)]:part(o,0,.012,z,.020,.616,h,'cream')
# The wall cornice conceals the technical passage at the upper corner.
part(o,0,.23,2.38,.020,.398,.22,'cream')
part(o,.001,.012,.02,.018,.616,.04,'dark')
o=item('boiler-gas-pipe','Газовая труба справа от котла у окна — условное место','26-33','gas-pipe',11.12,.012,.022,.022,1.65,False,'Тесное положение со слов владельца: справа при взгляде на котёл. Показан условный вертикальный участок; диаметр, подключение и зазоры не обмерены.')
part(o,0,0,.55,.022,.022,1.65,'metal','round')
o=item('meter','Прямой сервисный фасад счётчика до потолка','26-33','meter',10.845,.96,.33,.59,1.12,False,'Положение существующей сервисной зоны сохранено. Съёмный фасад; требования вентиляции и доступа уточняются по оборудованию.')
for y in [0,.572]:part(o,0,y,1.48,.33,.018,.92,'cream')
part(o,-.020,.002,1.48,.020,.586,1.12,'cream')
# Exhaust route follows the rear boundary beyond the refrigerator instead of cutting its front.
for id,x,y,w,d in [('duct-east',11.005,2.85,.18,1.41),('duct-cross',8.91,4.055,2.275,.205),('duct-link',8.91,3.97,.175,.15)]:
    o=item(id,'Пристенный потолочный короб вытяжки — эскиз','26-33','duct',x,y,w,d,.18,False,'Отдельная трасса вытяжки к существующему коробу у прихожей; инженерные параметры предварительные.')
    part(o,0,0,2.42,w,d,.18,'cream')
# Confirmed route: along the TOP OF THE FACADE WALL, above the window, to the TV shaft.
o=item('boiler-flue','Труба котла вдоль верха стены над окном к воздуховоду за ТВ','26-33','flue',8.69,.08,2.365,.31,.40,False,'Трасса у стены, от углового котла к коробу за ТВ. Канал, соединения и зазоры предварительные; не монтажная схема.')
o['connection']={'duct':'duct_bottom','point':[8.75,.27,2.49],'destination_confirmed_by_owner':True,'channel_verified':False}
part(o,2.245,.19,2.16,.12,.12,.40,'metal','round')
part(o,2.245,.06,2.43,.12,.19,.12,'metal','frontRound')
part(o,0,0,2.43,2.365,.12,.12,'metal','pipeX')
part(o,0,.06,2.43,.12,.13,.12,'metal','frontRound')
for x,y in [(2.245,.19),(2.245,0),(0,0)]:part(o,x,y,2.43,.12,.12,.12,'metal','sphere')
o=item('boiler-flue-cover','Пристенный потолочный короб над кухонным окном','26-33','duct',9.075,0,1.75,.24,.22,False,'Белый полый съёмный короб идёт по верху фасадной стены, от пенала до грани воздуховода за ТВ. Оба конца открыты для прохода трубы. Материал, ревизии и зазоры не назначены.')
o['specification']={'material':'unspecified','removable_sections':True,'engineering_verified':False,'covers':'boiler-flue','wall_aligned':True}
for i in range(3):part(o,i*(1.75/3)+.001,0,2.38,1.75/3-.002,.24,.012,'white')
part(o,0,.228,2.38,1.75,.012,.22,'white')

# TV on the duct near facade. 77-inch screen overhangs duct width, not the window.
o=item('tv','Телевизор 77″','26-33','tv',7.4625,.35,1.705,.065,.96,False,'Условное крепление к коробу: основание и допустимую нагрузку проверить.')
part(o,0,0,.79,1.705,.065,.96,'dark','rounded');part(o,.018,.066,.81,1.669,.008,.924,'blue')
o=item('media','Низкая тумба под ТВ','26-33','media',7.47,.4,1.68,.32,.32)
part(o,0,0,.08,1.68,.32,.24,'oak');part(o,.84,-.006,.1,.008,.012,.19,'dark')
o=item('sofa','Угловой диван 1800 × 2300','26-33','sofa',7.22,1.55,1.8,2.3,.83,footprints=[[[7.22,2.95],[9.02,2.95],[9.02,3.85],[7.22,3.85]],[[7.22,1.55],[8.07,1.55],[8.07,2.95],[7.22,2.95]]])
part(o,0,1.4,.12,1.8,.9,.27,'linen','rounded');part(o,0,0,.12,.85,1.4,.27,'linen','rounded')
for x,w in [(.14,.72),(.89,.76)]:part(o,x,1.45,.39,w,.63,.16,'linen','rounded')
part(o,.13,.07,.39,.59,1.38,.16,'linen','rounded');part(o,.07,2.12,.42,1.65,.18,.41,'sage','rounded')
part(o,0,.04,.39,.13,2.12,.28,'sage','rounded');part(o,1.67,1.42,.39,.13,.75,.28,'sage','rounded')
for x in [.25,1.1]:part(o,x,1.95,.55,.36,.13,.28,'sand','rounded')
o=desk('dining','Обеденный стол 550 × 1400 вдоль кухни','26-33',9.2,.85,.55,1.4);o['kind']='table';o['parts']=[p for p in o['parts'] if p['z']==.72];part(o,.08,.54,0,.18,.32,.72,'oak')
for id,y in [('dining-chair-north',1.06),('dining-chair-south',1.68)]:
    o=item(id,'Низкое сиденье со стороны кухни — под столом','26-33','stool',9.50,y,.35,.35,.46)
    legs(o,.35,.35,.39);part(o,0,0,.39,.35,.35,.07,'linen','rounded')

# Hall niche: depth only 290 mm, so shallow storage rather than a 600-mm wardrobe.
o=cabinet('hall-niche','Полноразмерный шкаф с дверцами 2000 × 750','26-32',9.07,5.80,.75,2.,2.6,'oak','east')
o['notes']='Закрытый шкаф от пола до потолка с четырьмя дверцами. Открытые декоративные полки остаются в небольшой нише у кухни.'
o=item('mirror-hall','Большое зеркало — видно из коридора','26-32','mirror',11.095,4.75,.045,1.4,2.0,False)
part(o,0,0,.2,.045,1.4,2.,'oak');part(o,-.008,.035,.235,.012,1.33,1.93,'metal')
# Everyday arrival zone on the east wall, opposite the built-in wardrobe.
o=item('hall-shoes','Обувница напротив шкафа 1200 × 290 мм','26-32','cabinet',10.85,6.42,.29,1.2,.81,notes='Неглубокая обувница с откидными фасадами; напротив шкафа остаётся около метра прохода.')
o['name']='Обувница у входа: открытые полки и сиденье 1200 мм'
o['notes']='Три открытых уровня для обуви, легко протирать; сверху мягкое сиденье. Крючки для курток сохранены над ней.'
for y in [0,1.175]:part(o,0,y,.08,.29,.025,.64,'oak')
for z in [.10,.32,.54]:part(o,0,0,z,.29,1.2,.025,'oak')
for y in [.10,.46,.82]:
    for z in [.125,.345]:
        for dy in [0,.12]:
            part(o,.035,y+dy,z,.21,.085,.065,'cream' if z<.2 else 'dark','rounded')
part(o,-.01,-.005,.70,.30,1.21,.04,'oak');part(o,-.01,-.005,.74,.30,1.21,.07,'linen','rounded')
o=item('hall-coats','Панель для повседневных курток и полка','26-32','coatrack',10.91,6.42,.23,1.2,1.30,False,'Настенная панель над обувницей с четырьмя крючками и верхней полкой. Ежедневные куртки доступны сразу у входа; зеркало сохранено рядом.')
part(o,.19,0,.98,.04,1.2,1.27,'oak')
for y in [.12,.42,.72,1.02]:
    part(o,.13,y,1.78,.065,.022,.018,'dark')
    part(o,.13,y,1.78,.018,.022,.055,'dark')
part(o,0,0,2.18,.23,1.2,.03,'oak')
# Two schematic jackets hang over the cabinet, clear of the walking route.
for y,color in [(.18,'sage'),(.72,'clay')]:
    part(o,.045,y,1.10,.14,.28,.60,color,'rounded')
    for sleeve in [y-.055,y+.275]:part(o,.07,sleeve,1.28,.10,.065,.36,color,'rounded')
    part(o,.035,y+.135,1.12,.008,.01,.51,'metal')

o=item('hall-bench','Открытый стеллаж в выемке прихожей — нижние полки','26-32','shelving',7.16,4.09,.86,.32,1.245)
o['notes']='Небольшая выемка от переноса кухонной стены: открытые полки от пола, без дверец, подушки и глухого цоколя. Большой шкаф у входа остаётся закрытым.'
for x in [0,.835]:part(o,x,0,.08,.025,.32,1.165,'oak')
for z in [.10,.48,.85,1.22]:part(o,0,0,z,.86,.32,.025,'oak')
for j,color in enumerate(['cream','blue','clay','sand']):part(o,.08+j*.055,.05,.125,.04,.20,.25+(j%2)*.025,color)
part(o,.55,.06,.505,.15,.15,.19,'clay','round')
part(o,.12,.05,.875,.25,.20,.035,'cream');part(o,.14,.05,.91,.23,.20,.035,'blue')
# Corridor laundry stack at far end: no narrowing along bedroom-to-hall passage.
o=item('laundry','Стиральная и сушильная машины в колонне','36','laundry',3.28,5.91,.65,.68,1.8)
for z in [.08,.94]:
    part(o,0,0,z,.65,.68,.82,'white','rounded');part(o,.1,-.018,z+.17,.45,.028,.45,'dark','frontRound');part(o,.15,-.035,z+.22,.35,.02,.35,'metal','frontRound');part(o,.05,-.02,z+.69,.55,.025,.06,'stone')
part(o,0,0,.9,.65,.68,.04,'oak')
cabinet('laundry-tower','Высокий хозяйственный шкаф','36',3.92,5.94,.7,.68,2.4,'cream')

# Office: desk along the west wall, separate lounge / console corner.
desk('office-desk','Стол вдоль боковой стены 1400 × 600','26-34',5.20,.55,.6,1.4)
chair('office-chair','26-34',5.98,.98,.58,.58,front='west')
o=item('office-monitor','Монитор на столе вдоль стены','26-34','monitor',5.28,.96,.08,.56,.46,False)
part(o,0,.24,.76,.08,.08,.12,'dark');part(o,0,0,.88,.06,.56,.34,'dark','rounded');part(o,.061,.014,.9,.007,.532,.31,'blue')
o=cabinet('office-bookcase','Низкий стеллаж кабинета','26-34',5.20,3.05,.32,.5,1.45,'oak','east')
o=item('office-shelf','Полка над рабочим столом','26-34','upper',5.18,.72,.24,1.05,.08,False);part(o,0,0,1.75,.24,1.05,.04,'oak')
o=item('office-pouf','Пуфик для отдыха и игры','26-34','pouf',6.29,2.65,.65,.65,.45)
part(o,.03,.03,.04,.59,.59,.12,'oak','rounded');part(o,0,0,.16,.65,.65,.29,'sage','rounded')
o=item('office-tv','Телевизор кабинета 43″','26-34','tv',5.18,2.10,.065,.95,.55,False)
part(o,0,0,1.1,.065,.95,.55,'dark','rounded');part(o,.066,.018,1.12,.008,.914,.51,'blue')
o=cabinet('office-media','Тумба под ТВ кабинета','26-34',5.20,2.10,.32,.9,.48,'cream','east')
o=item('office-console','Игровая приставка','26-34','console',5.26,2.35,.22,.34,.1,False)
part(o,0,0,.49,.22,.34,.07,'dark','rounded');part(o,.02,.03,.56,.18,.28,.018,'white','rounded')
part(o,.03,.06,.58,.14,.09,.035,'dark','rounded')

# Bedroom. Headboard east, clear balcony door and northern wardrobe approach.
o=item('bed','Кровать 1800 × 2000','26-35','bed',2.35,1.15,2.2,1.8,.93)
part(o,.03,.02,.1,2.12,1.76,.23,'oak');part(o,.04,.025,.33,2.04,1.75,.22,'white','rounded')
part(o,.04,.04,.55,1.48,1.72,.055,'linen','rounded');part(o,.08,.04,.605,.52,1.72,.035,'sage')
part(o,2.12,-.02,.15,.08,1.84,.78,'oak','rounded')
for y in [.13,.98]:part(o,1.57,y,.55,.44,.68,.14,'cream','rounded')
# Overall bed envelope is exactly 1800 × 2000 mm, including the schematic frame.
xmin=min(p['x'] for p in o['parts']);xmax=max(p['x']+p['w'] for p in o['parts'])
ymin=min(p['y'] for p in o['parts']);ymax=max(p['y']+p['d'] for p in o['parts'])
for p in o['parts']:
    p['x']=round((p['x']-xmin)*2.0/(xmax-xmin),4);p['w']=round(p['w']*2.0/(xmax-xmin),4)
    p['y']=round((p['y']-ymin)*1.8/(ymax-ymin),4);p['d']=round(p['d']*1.8/(ymax-ymin),4)
o['footprints']=[[[o['x'],o['y']],[o['x']+2.0,o['y']],[o['x']+2.0,o['y']+1.8],[o['x'],o['y']+1.8]]]
o['w']=2.0
o['name']='Кровать — габарит 1800 × 2000 мм'
cabinet('bedroom-wardrobe','Шкаф напротив балкона 2750 × 600','26-35',.15,3.84,2.75,.6,2.4,'cream')
# One shallow stepped composition along the headboard wall, clear of the balcony leaf.
o=item('bedside','Низкая тумбочка справа от кровати','26-35','cabinet',4.32,1.05,.30,.32,.525)
part(o,.018,0,.08,.282,.32,.42,'cream');part(o,0,.008,.12,.018,.304,.36,'cream');part(o,-.001,.08,.40,.003,.16,.008,'dark')
part(o,0,0,.50,.30,.32,.025,'oak')
o=item('vanity','Туалетный столик в ступенчатой композиции','26-35','desk',4.32,.32,.30,.72,.78,notes='Подвесная столешница 720 × 300 мм с ящиком; единая линия с тумбочкой и высоким шкафом. Неглубокая конструкция оставляет свободным открывание балконной двери.')
part(o,.035,0,.68,.265,.72,.06,'cream');part(o,0,0,.74,.30,.72,.04,'oak')
part(o,0,.02,.68,.018,.68,.06,'cream');part(o,-.001,.30,.70,.003,.12,.012,'metal')
o=item('vanity-chair','Задвижной пуф туалетного столика','26-35','stool',4.33,.52,.28,.32,.45,notes='В хранении полностью под столиком. Перед открыванием балконной двери задвинуть пуф.')
legs(o,.28,.32,.38);part(o,0,0,.38,.28,.32,.07,'linen','rounded')
o=item('vanity-mirror','Зеркало над столиком на стене изголовья','26-35','mirror',4.59,.37,.03,.62,.76,False)
part(o,0,0,.98,.03,.62,.76,'oak','rounded');part(o,-.008,.025,1.005,.012,.57,.71,'metal')
o=item('vanity-tower','Высокий шкаф с полками у балкона','26-35','cabinet',4.32,.01,.30,.30,2.6,notes='Продолжение туалетного столика: закрытый низ и открытые верхние полки. Боковина на 30 мм дальше правого края балконного проёма; створка открывается свободно.')
for y in [0,.282]:part(o,0,y,.08,.30,.018,2.52,'cream')
part(o,.282,.018,.08,.018,.264,2.52,'cream')
for z in [.08,.85,1.2,1.55,1.9,2.25,2.575]:part(o,0,.018,z,.282,.264,.025,'oak')
part(o,0,.025,.12,.018,.25,.69,'cream');part(o,-.001,.22,.40,.003,.012,.14,'metal')
desk('bedroom-desk','Рабочее место у окна на стене с балконом','26-35',.55,.06,1.45,.6)
chair('bedroom-chair','26-35',1.0,.9,.55,.55)
o=item('bedroom-monitor','Монитор у окна','26-35','monitor',1.0,.2,.56,.07,.4,False)
part(o,.24,0,.76,.08,.07,.12,'dark');part(o,0,0,.88,.56,.06,.34,'dark','rounded');part(o,.014,.061,.9,.532,.007,.31,'blue')

# WC and bathroom. Bath 1600 x 750, adjacent tall storage, 900-mm basin.
o=item('toilet','Унитаз','37','toilet',5.45,6.72,.46,.67,.85)
part(o,.04,.17,0,.38,.38,.38,'white','rounded');part(o,0,0,.38,.46,.55,.09,'white','rounded');part(o,.055,.06,.475,.35,.39,.015,'stone','rounded');part(o,.035,.5,.1,.39,.17,.75,'white','rounded')
o=item('wc-basin','Мини-раковина 400 × 230','37','basin',5.99,6.06,.23,.4,.83)
part(o,0,0,.75,.23,.4,.08,'white','rounded');part(o,.035,.05,.83,.16,.27,.005,'stone','rounded');part(o,.19,.32,.83,.02,.02,.13,'metal')
o=item('bath','Ванна 1600 × 750 — предварительно','38','bath',8.18,5.98,.75,1.6,.59)
part(o,0,0,.05,.75,1.6,.5,'white','rounded');part(o,.065,.065,.555,.62,1.47,.022,'stone','rounded');part(o,.09,.09,.575,.57,1.42,.008,'#dce4df','rounded')
part(o,.7,1.4,.65,.025,.08,.025,'metal')
# Wall-to-wall wash area, without a separate tall cabinet on this wall.
o=item('bath-vanity','Раковина-столешница на всю стену 1450 мм','38','basin',6.355,5.945,.47,1.45,.84,notes='Единая подвесная тумба с ящиками и длинной интегрированной раковиной. Столешница 1450 × 470 мм, по 10 мм от торцов стены. У входа глубина ограничена, чтобы не сужать дверной проём.')
part(o,.012,0,.24,.438,1.45,.52,'oak')
for y in [.012,.737]:
    for z in [.27,.52]:part(o,.45,y,z,.018,.701,.22,'cream')
part(o,0,0,.77,.47,1.45,.07,'white')
part(o,.085,.15,.841,.34,1.15,.008,'stone','rounded')
part(o,.025,.70,.84,.025,.025,.16,'metal');part(o,.035,.70,.975,.15,.025,.025,'metal')
o=item('bath-mirror','Зеркало на всю ширину тумбы 1430 мм','38','mirror',6.35,5.955,.035,1.43,1.10,False)
part(o,0,0,1.06,.035,1.43,1.10,'oak');part(o,.036,.012,1.072,.008,1.406,1.076,'metal')

# Fill the remaining stepped recess with an integrated storage wall.
o=item('bath-niche-storage','Встроенный шкаф и полки в нише за ванной','38','cabinet',7.755,7.555,1.2,.24,2.6,notes='Эскиз: ниша глубиной 240 мм после ванны 1600 мм. Закрытые шкафчики выше борта ванны и открытые верхние полки; влагостойкое исполнение, размеры уточнить по обмеру.')
# White side reveals and back visually continue the wall, flush to the ceiling.
for x in [0,1.175]:part(o,x,0,0,.025,.24,2.6,'white')
part(o,.025,.225,0,1.15,.015,2.6,'white')
part(o,.025,0,0,1.15,.025,.70,'white')
for z in [.70,1.475,1.825,2.175,2.575]:part(o,.025,0,z,1.15,.225,.025,'oak')
for x in [.03,.605]:
    part(o,x,-.005,.75,.565,.025,.70,'cream')
    part(o,x+.49,-.022,1.0,.012,.018,.15,'metal')
part(o,.59,0,1.5,.02,.225,1.075,'white')
# Folded towels on the open shelves.
for x in [.10,.70]:
    for z in [1.50,1.85,2.20]:
        part(o,x,.045,z,.38,.14,.075,'linen','rounded')
        part(o,x,.045,z+.076,.38,.14,.06,'white','rounded')

# Cat resources in separate places, away from laundry noise.
o=item('cat-food','Место кормления кота','26-33','cat-food',7.2,.88,.42,.32,.1)
part(o,0,0,.005,.42,.32,.012,'sand','rounded')
for x in [.04,.23]:part(o,x,.08,.025,.15,.15,.05,'white','round')
o=item('cat-water','Вода для Зефирчика в тихом углу прихожей','26-32','cat-water',8.45,5.53,.24,.24,.12)
part(o,0,0,.01,.24,.24,.09,'white','round');part(o,.03,.03,.105,.18,.18,.005,'blue','round')
o=item('cat-litter','Лоток Зефирчика в уборной','37','cat-litter',5.14,6.29,.52,.40,.22,notes='Постоянный доступ через приоткрытую дверь или кошачью дверцу. Открытый съёмный лоток для уборки.')
part(o,0,0,.01,.52,.40,.16,'stone','rounded');part(o,.025,.025,.17,.47,.35,.008,'sand','rounded')
o=item('cat-scratcher','Когтеточка и лежанка у окна','26-35','cat-scratcher',.35,2.45,.52,.52,1.1)
part(o,0,0,0,.52,.52,.05,'oak','rounded');part(o,.19,.19,.05,.14,.14,.85,'sand','round');part(o,.03,.03,.9,.46,.46,.12,'linen','rounded')

# Small accessories, all on supporting surfaces.
for id,room,x,y,z in [('office-lamp','26-34',5.45,.62,.76),('bedroom-lamp','26-35',.65,.2,.76),('vanity-lamp','26-35',4.41,.83,.78)]:
    o=item(id,'Настольный светильник',room,'lamp',x,y,.14,.14,.4,False)
    part(o,0,0,z,.14,.14,.025,'dark','round');part(o,.06,.06,z+.025,.02,.02,.26,'dark');part(o,-.03,-.03,z+.28,.2,.2,.11,'sand','round')


o=item('kitchen-pendant','Подвес над обеденным столом','26-33','lamp',9.295,1.42,.26,.26,.36,False)
part(o,.12,.12,2.08,.012,.012,.51,'dark');part(o,0,0,1.88,.26,.26,.2,'sand','round')
o=item('bedroom-art','Картина над изголовьем','26-35','art',4.59,1.55,.02,1.,.65,False)
part(o,0,0,1.25,.02,1,.65,'oak');part(o,-.008,.035,1.285,.012,.93,.58,'clay')
o=item('office-plant','Зелень на столе кабинета','26-34','plant',5.4,1.65,.16,.16,.36,False)
part(o,0,0,.76,.16,.16,.14,'clay','round');part(o,-.025,-.025,.9,.21,.21,.23,'sage','sphere')


# Final wall alignment: 10–20 mm furniture gaps, appliance service gaps retained.
def shift(id,dx=0,dy=0):
    o=next(o for o in items if o['id']==id)
    o['x']=round(o['x']+dx,4);o['y']=round(o['y']+dy,4)
    o['footprints']=[[[round(x+dx,4),round(y+dy,4)] for x,y in ring] for ring in o['footprints']]

for id in ['office-desk','office-monitor','office-lamp','office-plant','office-chair']:
    shift(id,-.07,-.54)
shift('office-shelf',-.05,-.54)
shift('office-bookcase',-.07,.25)
shift('office-media',-.07)
shift('office-console',-.07)
shift('office-tv',-.05)
shift('office-pouf',.04)
# Litter relocated into WC, with a clear route past the basin.

shift('bed',.27,.25)
shift('bedroom-art',0,.25)
shift('bedroom-wardrobe',-.14,.035)
for id in ['bedroom-desk','bedroom-monitor','bedroom-lamp']:shift(id,0,-.05)
shift('bedroom-chair',0,-.05)
shift('cat-scratcher',-.34)
shift('sofa',-.10,.11)
shift('tv',-.25,-.01)
shift('media',-.25,-.06)
shift('cat-food',-.095)
shift('hall-bench',-.04,-.005)
shift('hall-niche',0,.015)
shift('laundry',-.024,.03)
shift('bath',.025,-.035)

# Joinery follows actual wall faces, leaving only 2 mm visual installation joints.
# Fill the formerly visible rear voids without shifting the aligned fronts.
for id in ['prep-window','sink','dishwasher','prep','oven']:
    o=next(v for v in items if v['id']==id)
    part(o,.56,0,.08,.018,o['d'],.80,'sage')
for id in ['upper-window','upper-a','upper-b','hood-upper','meter']:
    o=next(v for v in items if v['id']==id)
    part(o,.33,0,1.48,.008,o['d'],.92,'cream')
for id in ['fridge','fridge-upper']:
    o=next(v for v in items if v['id']==id)
    part(o,.65,0,.08 if id=='fridge' else 2.17,.048,.7,2.07 if id=='fridge' else .23,'cream')
o=item('kitchen-end-infill','Торцевой добор кухни до перегородки','26-33','cabinet',10.485,4.05,.698,.208,2.60,notes='Закрывает прежний зазор 210 мм до перегородки. Сверху технический короб; глубина корпуса за фасадом ограничена трассой.')
part(o,0,0,.08,.698,.208,2.32,'cream')
# Top is occupied by the existing ceiling duct; a flush fascia covers its exposed edge.
part(o,-.025,0,2.40,.025,.208,.20,'cream')

# Slim open niche beside/behind the left edge of the TV: no changes to the duct.
o=item('tv-niche-library','Ниша ТВ: PS5, книги и подсветка','26-33','shelving',7.105,.005,.435,.32,2.60,False,'Узкая открытая ниша рядом с коробом. PS5 Slim показана горизонтально ниже экрана, с открытым фасадом; вентиляционные зазоры уточнить по модели консоли. Воздуховод не изменён.')
part(o,0,0,.08,.018,.32,2.52,'oak');part(o,.417,0,.08,.018,.32,2.52,'oak')
part(o,.018,0,.08,.399,.015,2.52,'sage')
for z in [.32,.74,1.83,2.19,2.575]:
    part(o,.018,.015,z,.399,.305,.025,'oak')
    if z>1.8:part(o,.025,.275,z-.005,.385,.009,.004,'#fff1d6','light')
# Horizontal black-and-white PS5 Slim, on the low shelf and clear of the screen.
part(o,.034,.035,.36,.36,.25,.075,'white','rounded')
part(o,.034,.035,.389,.36,.25,.018,'dark')
for j,color in enumerate(['cream','clay','blue','sand','cream']):
    part(o,.04+j*.045,.055,1.855,.033,.18,.22+(j%2)*.035,color)
part(o,.29,.09,2.215,.075,.075,.13,'clay','round')
part(o,.09,.05,2.215,.14,.18,.035,'cream')

# Open shelving in the small recess created by the kitchen wall relocation.
o=item('hall-niche-library','Полки в нише прихожей с тёплой подсветкой','26-32','shelving',7.12,4.10,.86,.25,2.60,False,'Открытый стеллаж в выемке от кухонной стены, книги и керамика. Скрытые световые профили 3000 K; проход остаётся свободным.')
for x in [0,.835]:part(o,x,0,1.245,.025,.25,1.355,'oak')
for z in [1.25,1.70,2.15,2.575]:
    part(o,0,0,z,.86,.25,.025,'oak')
    part(o,.04,.018,z-.005,.78,.009,.004,'#fff1d6','light')
for j,color in enumerate(['cream','blue','clay','sand','cream','sage']):
    part(o,.06+j*.046,.045,1.725,.035,.16,.26+(j%2)*.025,color)
part(o,.58,.07,1.275,.12,.12,.22,'clay','round')
part(o,.12,.04,2.175,.22,.17,.035,'cream')
part(o,.14,.04,2.21,.20,.17,.032,'blue')
part(o,.59,.07,2.175,.10,.10,.16,'sand','round')

# Matte ceilings follow the room outline; native layer can be enabled separately.
for room,r in g.ROOMS.items():
    poly=Polygon([(x/1000,y/1000) for x,y in r['poly']])
    x0,y0,x1,y1=poly.bounds
    o=item('ceiling-'+room,'Матовый белый потолок — '+r['name'],room,'ceiling',x0,y0,x1-x0,y1-y0,.01,False)
    xs=sorted({x for x,y in poly.exterior.coords});ys=sorted({y for x,y in poly.exterior.coords})
    for xa,xb in zip(xs,xs[1:]):
        for ya,yb in zip(ys,ys[1:]):
            if poly.covers(box(xa,ya,xb,yb)):part(o,xa-x0,ya-y0,2.60,xb-xa,yb-ya,.01,'white')
# Recessed linear profiles, warm neutral white; schematic fixture dimensions.
for id,room,x,y,w,d in [
    ('office','26-34',6.10,.65,.035,2.8),
    ('kitchen-work','26-33',10.20,.65,.035,2.75),
    ('kitchen-living','26-33',8.35,.65,.035,2.75),
    ('bedroom-a','26-35',1.2,.70,.035,2.8),
    ('bedroom-b','26-35',3.85,.70,.035,2.8),
    ('hall','26-32',6.0,4.80,4.5,.035),
    ('entrance','26-32',10.5,5.35,.035,2.35),
    ('corridor','36',3.85,5.25,.035,1.1),
    ('bath','38',7.45,6.12,.035,1.25),
    ('wc','37',5.68,6.35,.035,.95)]:
    o=item('linear-'+id,'Линейный свет — 3000 K',room,'ceiling-light',x,y,w,d,.019,False,'Встраиваемый профиль с рассеивателем. Схема освещения предварительная, без светотехнического расчёта.')
    part(o,-.006,-.006,2.585,w+.012,d+.012,.015,'dark')
    part(o,0,0,2.581,w,d,.004,'#fff1d6','light')


def layout():
    return dict(version=1,title='Тестовая расстановка 01',units='m',items=items,
        palette=C,spawns={
          '26-33':{'point':[10.01,2.25],'target':[8.3,.4]},
          '26-35':{'point':[1.9,2.4],'target':[3.6,2.05]},
          '26-34':{'point':[6.18,2.15],'target':[5.2,2.55]},
          '36':{'point':[4.15,5.35],'target':[3.6,6.25]},
          '37':{'point':[5.60,6.02],'target':[5.68,7.12]},
          '38':{'point':[7.55,6.18],'target':[7.5,7.0]},
        },notes=[
          'Размеры мебели предварительные, конкретные модели не выбраны.',
          'Котёл, счётчик, вытяжка и потолочные короба — только места и объёмы. Дымоход котла не соединяется с вытяжкой.',
          'Фасад счётчика условно вентилируемый и съёмный. Реальные зазоры и ревизии — по паспорту и инженерному проекту.',
          '77-дюймовый ТВ шире грани короба: крепление требует отдельной проверки.',
          'Шкаф 2000 × 750 × 2600 расположен в большой нише слева от входа вдоль ванной.',
          'Лоток в уборной требует постоянного доступа кота.'
        ])


def validate():
    ids=set(); footprints={}
    rooms={k:Polygon([(x/1000,y/1000) for x,y in r['poly']]) for k,r in g.ROOMS.items()}
    for o in items:
        assert o['id'] not in ids;ids.add(o['id'])
        assert o['parts']
        for p in o['parts']:assert min(p['w'],p['d'],p['h'])>0 and p['z']+p['h']<=2.611,(o['id'],p)
        if not o['block']:continue
        poly=unary_union([Polygon(p) for p in o['footprints']]);footprints[o['id']]=poly
        assert poly.difference(rooms[o['room']]).area<.001,(o['id'],'outside room')
    for a,pa in footprints.items():
        for b,pb in footprints.items():
            if a<b and pa.intersection(pb).area>=.001:
                if (a=='dining' and b.startswith('dining-chair')) or (b=='dining' and a.startswith('dining-chair')) or {a,b}=={'vanity','vanity-chair'}:
                    oa=next(o for o in items if o['id']==a);ob=next(o for o in items if o['id']==b)
                    # Seats are partly tucked under the tabletop, clear of its legs.
                    for p in oa['parts']:
                        for q in ob['parts']:
                            overlap=[min(oa['x']+p['x']+p['w'],ob['x']+q['x']+q['w'])-max(oa['x']+p['x'],ob['x']+q['x']),min(oa['y']+p['y']+p['d'],ob['y']+q['y']+q['d'])-max(oa['y']+p['y'],ob['y']+q['y']),min(p['z']+p['h'],q['z']+q['h'])-max(p['z'],q['z'])]
                            assert min(overlap)<=.0001,(a,b,'parts intersect')
                else:raise AssertionError((a,b,'overlap'))
    # Keep the cooking aisle and the bedroom-to-hall route free.
    assert not unary_union(list(footprints.values())).intersects(box(9.98,.7,10.56,3.33))
    assert not unary_union(list(footprints.values())).intersects(box(3.95,4.76,4.59,5.73))
    by_id={o['id']:o for o in items}
    sofa=by_id['sofa'];table=by_id['dining'];tv=by_id['tv']
    counter=by_id['prep-window'];top=next(p for p in counter['parts'] if p['color']==C['stone'] and p['z']==.88)
    window=next(w for w in g.WINDOWS if w.mark=='ОК4')
    assert abs(top['w']-.6)<1e-9
    assert 0<window.b/1000-(counter['x']+top['x'])<.08
    assert counter['y']==.66 and counter['d']==.29
    wardrobe=by_id['hall-niche'];assert wardrobe['d']==2.0 and wardrobe['w']==.75 and wardrobe['h']==2.6
    assert wardrobe['x']==9.07 and wardrobe['y']==5.815
    assert by_id['bath']['d']==1.6 and by_id['bath']['w']==.75 and by_id['bath']['x']>8
    assert by_id['bedroom-desk']['y']<.1
    assert all(by_id[id]['x']==4.32 for id in ['bedside','vanity','vanity-tower'])
    assert by_id['bedside']['h']<by_id['vanity']['h']<by_id['vanity-tower']['h']
    assert by_id['cat-water']['room']=='26-32'
    assert min(by_id[id]['x']+p['x'] for id in ['bedside','vanity','vanity-chair','vanity-tower'] for p in by_id[id]['parts'])>=4.318
    for id in ['upper-window','upper-a','upper-b','fridge-upper','hood-upper','boiler-cabinet','meter']:
        assert abs(max(p['z']+p['h'] for p in by_id[id]['parts'])-2.6)<1e-6,(id,'not ceiling aligned')
    for id in ['upper-window','upper-a','upper-b','fridge-upper','hood-upper','meter']:
        o=by_id[id]
        for duct_id in ['duct-east','duct-cross','duct-link']:
            duct=by_id[duct_id]
            for p in o['parts']:
                for q in duct['parts']:
                    overlap=[min(o['x']+p['x']+p['w'],duct['x']+q['x']+q['w'])-max(o['x']+p['x'],duct['x']+q['x']),min(o['y']+p['y']+p['d'],duct['y']+q['y']+q['d'])-max(o['y']+p['y'],duct['y']+q['y']),min(p['z']+p['h'],q['z']+q['h'])-max(p['z'],q['z'])]
                    assert min(overlap)<=.0001,(id,duct_id,'cabinet intersects duct')
    assert 'bath-tower' not in by_id
    assert by_id['bath-vanity']['d']==1.45 and by_id['bath-vanity']['y']==5.945
    assert by_id['bath-vanity']['x']+.47<=6.835-.005
    assert by_id['boiler-cabinet']['y']==.01 and by_id['boiler-cabinet']['h']==2.6
    assert by_id['boiler-cabinet']['x']>=window.b/1000+.009
    assert abs(by_id['boiler']['x']+by_id['boiler']['w']-11.175)<1e-6
    assert by_id['boiler-gas-pipe']['y']+by_id['boiler-gas-pipe']['d']<by_id['boiler']['y']
    assert 'boiler-flue' in by_id
    cover=by_id['boiler-flue-cover'];assert cover['specification']['material']=='unspecified'
    assert abs(max(p['z']+p['h'] for p in cover['parts'])-2.6)<1e-6
    connection=by_id['boiler-flue']['connection'];assert connection['duct']=='duct_bottom'
    assert box(*(v/1000 for v in g.DUCTS['duct_bottom'][1])).contains(Polygon([(connection['point'][0]-.005,connection['point'][1]-.005),(connection['point'][0]+.005,connection['point'][1]-.005),(connection['point'][0],connection['point'][1]+.005)]))
    shoes=by_id['hall-shoes'];assert shoes['x']-wardrobe['x']-wardrobe['w']>=1.0
    assert by_id['hall-coats']['y']==shoes['y']
    assert by_id['bed']['w']==2.0 and by_id['bed']['d']==1.8
    # Rear faces meet the measured room boundaries, with small fitting gaps.
    assert .009<=4.63-(by_id['bed']['x']+by_id['bed']['w'])<=.021
    assert .009<=3.97-(sofa['y']+sofa['d'])<=.021
    assert .009<=by_id['office-desk']['x']-5.12<=.021
    assert .009<=by_id['office-desk']['y']<=.021
    assert .009<=8.965-(by_id['bath']['x']+by_id['bath']['w'])<=.021
    assert .009<=by_id['bath']['y']-5.935<=.021
    assert abs(by_id['bath-niche-storage']['y']-(by_id['bath']['y']+by_id['bath']['d'])-.01)<1e-6

    assert max(x for poly in sofa['footprints'] for x,y in poly)<=g.X_DUCT_R/1000
    assert table['w']<=.6 and table['d']>table['w']
    tv_view=unary_union([Polygon(poly) for poly in sofa['footprints']]+[box(tv['x'],tv['y'],tv['x']+tv['w'],tv['y']+tv['d'])]).convex_hull
    for o in items:
        if o['id']=='dining':
            assert tv_view.intersection(footprints[o['id']]).area<.00001,'table crosses TV view'
        if o['id'].startswith('dining-chair'):
            assert o['h']<min(p['z'] for p in tv['parts'])
            assert o['x']>table['x'] and o['x']+o['w']>table['x']+table['w']
            assert counter['x']+top['x']-(o['x']+o['w'])>=.73
    # Door sweeps use the project parameters, not the library's simplified drawing.
    wall_map={w.key:w for w in g.WALLS}
    from build import frame,offset_along
    occupied=unary_union(list(footprints.values()))
    for door in g.DOORS:
        if not door.leaf:continue
        wall=wall_map[door.wall];direction,normal,_=frame(wall);center,width=offset_along(wall,door.a,door.b)
        ends=[(wall.p1[0]+direction[0]*(center+t*width/2),wall.p1[1]+direction[1]*(center+t*width/2)) for t in [-1,1]]
        axis=0 if abs(direction[0])>abs(direction[1]) else 1
        hinge=(min if door.hinge=='low' else max)(ends,key=lambda p:p[axis]);closed=ends[1] if hinge==ends[0] else ends[0]
        opened=list(hinge);opened[1-axis]+=width*(-1 if door.swing=='low' else 1)
        a=math.atan2(closed[1]-hinge[1],closed[0]-hinge[0]);b=math.atan2(opened[1]-hinge[1],opened[0]-hinge[0]);delta=(b-a+math.pi)%(2*math.pi)-math.pi
        sweep=Polygon([(hinge[0]/1000,hinge[1]/1000)]+[((hinge[0]+width*math.cos(a+delta*i/24))/1000,(hinge[1]+width*math.sin(a+delta*i/24))/1000) for i in range(25)])
        assert sweep.intersection(occupied).area<.001,(door.mark,'furniture blocks door swing')
    print(f'Furniture: {len(items)} items / {sum(len(o["parts"]) for o in items)} parts; floor footprints checked.')


def write():
    validate();data=layout()
    (HERE/'furniture.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
    (ROOT/'viewer/public/assets/furnished-furniture.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))


def apply_archicad():
    from ac import AC
    ac=AC();assert Path(ac.tapir('GetProjectInfo')['projectPath']).resolve()==HERE/'kv26_furnished.pln'
    baseline=json.loads((HERE.parent/'kv26_bendery/BASELINE.json').read_text())
    assert hashlib.sha256((HERE.parent/'kv26_bendery/kv26.pln').read_bytes()).hexdigest()==baseline['sha256']
    layers=['КВ26 - Мебель (эскиз)','КВ26 - Потолочные короба (эскиз)','КВ26 - Матовые потолки и свет']
    ac.tapir('CreateLayers',{'layerDataArray':[{'name':n,'isHidden':n==layers[2],'intersectionGroupNr':0} for n in layers],'overwriteExisting':True})
    attrs=ac.tapir('GetAttributesByType',{'attributeType':'Layer'})['attributes'];layer_ids={r['name']:r['index'] for r in attrs}
    surfaces={r['name']:r['attributeId'] for r in ac.tapir('GetAttributesByType',{'attributeType':'Surface'})['attributes']}
    surf={C['oak']:surfaces['Дерево - Орех Горизонтальный'],C['dark']:surfaces['Краска - Антрацит'],C['white']:surfaces['Керамика - Фарфор'],C['metal']:surfaces['Металл - Сталь Нержавеющая'],C['linen']:surfaces['Ткань - 01'],C['blue']:surfaces['Стекло - Голубое']}
    manifest=HERE/'furniture_elements.json'
    if manifest.exists():
        current={e['elementId']['guid'] for e in ac.tapir('GetElementsByType',{'elementType':'Morph'})['elements']}
        old=[{'elementId':e} for e in json.loads(manifest.read_text())['elements'] if e['guid'] in current]
        if old:ac.tapir('DeleteElements',{'elements':old})
    payload=[];meta=[]
    for o in items:
        for p in o['parts']:
            payload.append(dict(basePoint=dict(x=o['x']+p['x'],y=o['y']+p['y'],z=p['z']),size=dict(x=p['w'],y=p['d'],z=p['h']),surfaceId=surf.get(p['color'],surfaces['Краска - Белила Титановые']),floorIndex=0))
            meta.append(o)
    created=[]
    for start in range(0,len(payload),50):
        es=ac.tapir('CreateMorphs',{'morphsData':payload[start:start+50]})['elements']
        assert all('elementId' in e for e in es),es
        # Save each batch immediately so interrupted runs remain safely idempotent.
        created.extend(e['elementId'] for e in es)
        manifest.write_text(json.dumps({'elements':created},indent=2))
        result=ac.tapir('SetDetailsOfElements',{'elementsWithDetails':[dict(elementId=e['elementId'],details=dict(layerIndex=layer_ids[layers[2 if o['kind'] in ('ceiling','ceiling-light') else 1 if o['kind']=='duct' else 0]])) for e,o in zip(es,meta[start:start+50])]})
        assert all(r.get('success') for r in result['executionResults']),result
    print(ac.tapir('SaveProject'));print('Archicad furniture created:',len(created))

def check_live():
    from ac import AC
    ac=AC();assert Path(ac.tapir('GetProjectInfo')['projectPath']).resolve()==HERE/'kv26_furnished.pln'
    elements=json.loads((HERE/'furniture_elements.json').read_text())['elements']
    parts=[(o,p) for o in items for p in o['parts']];assert len(elements)==len(parts)
    checked=0
    for start in range(0,len(elements),50):
        rows=ac.tapir('GetDetailsOfElements',{'elements':[{'elementId':e} for e in elements[start:start+50]]})['detailsOfElements']
        for row,(o,p) in zip(rows,parts[start:start+50],strict=True):
            assert row['type']=='Morph'
            details=row['details'];expected=[o['x']+p['x'],o['y']+p['y'],p['z']]
            assert all(abs(details['origin'][axis]-v)<1e-5 for axis,v in zip('xyz',expected)),o['id']
            vertices=details['body']['vertices']
            assert all(abs(max(v[a] for v in vertices)-min(v[a] for v in vertices)-size)<1e-5 for a,size in zip('xyz',[p['w'],p['d'],p['h']])),o['id']
            checked+=1
    (HERE/'furniture_audit.json').write_text(json.dumps({'items':len(items),'parts':checked,'origins_and_sizes_match':True},indent=2))
    print('Live furniture verified:',checked,'parts with matching coordinates and sizes.')

if __name__=='__main__':
    args=argparse.ArgumentParser();args.add_argument('--apply',action='store_true');args.add_argument('--check-live',action='store_true');a=args.parse_args();write()
    if a.apply:apply_archicad()
    if a.check_live:check_live()
