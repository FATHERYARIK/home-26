"""Conceptual electrical point layout. No cable, breaker or final load sizing."""
from __future__ import annotations
import argparse,csv,hashlib,html,json,math,sys
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'projects/kv26_furnished')]
from shapely.geometry import Point,Polygon,box
from shapely.ops import unary_union
import geometry as g
points=[]
LIGHTS={
 'K1':('Рабочая линия кухни',['linear-kitchen-work']), 'K2':('Свет гостиной',['linear-kitchen-living']),
 'K3':('Подвес над столом',['kitchen-pendant']), 'K4':('Подсветка кухни',['upper-window','upper-a','upper-b']),
 'B1':('Линия спальни у рабочего места',['linear-bedroom-a']), 'B2':('Линия спальни у кровати',['linear-bedroom-b']),
 'B3':('Подсветка шкафа и столика',['bedroom-wardrobe','vanity-mirror']),
 'O1':('Основной свет кабинета',['linear-office']), 'O2':('Свет рабочего места и полки',['office-shelf']),
 'H1':('Свет входной зоны',['linear-entrance']), 'H2':('Свет прихожей',['linear-hall']),
 'H3':('Зеркало и декоративные полки',['mirror-hall','hall-niche-library']),
 'C1':('Свет коридора',['linear-corridor']), 'W1':('Свет уборной',['linear-wc']),
 'A1':('Свет ванной',['linear-bath']), 'A2':('Подсветка зеркала ванной',['bath-mirror']),
 'BR':('Бра справа',['reading-right']), 'BL':('Бра слева',['reading-left']), 'BAL':('Свет балкона',['balcony-light'])}
ROOMS={k:v['name'] for k,v in g.ROOMS.items()}|{'balcony':'Балкон'}
def add(id,name,room,x,y,h,normal,modules,group,access='',controls=(),pending=False,kind='socket',notes='',under_window=False):
 points.append(dict(id=id,name=name,room=room,roomName=ROOMS[room],x=x,y=y,height=h,normal=list(normal),modules=modules.split(),group=group,access=access,controls=list(controls),pending=pending,kind=kind,notes=notes,underWindow=under_window,status='Место для согласования' if pending else 'Предварительная расстановка',width=round(.014+.071*len(modules.split()),3)))
# Kitchen: service access is in ADJACENT cabinets, never behind the appliance itself.
add('K01','Рабочая поверхность: чайник, кофе, резерв','26-33',11.180,1.95,1.10,(-1,0),'socket socket socket','P-KITCHEN','Над рабочей поверхностью, вне чаши мойки и варочной панели')
add('K02','Рабочая поверхность: блендер, тостер, резерв','26-33',11.180,2.35,1.10,(-1,0),'socket socket socket','P-KITCHEN','Над зоной подготовки')
add('K03','Посудомойка — отдельный потребитель','26-33',11.180,2.22,.30,(-1,0),'socket','D-DISHWASHER','Сервисный отсек соседней тумбы; доступ через фасад, не за ПММ')
add('K04','Духовой шкаф — отдельный потребитель','26-33',11.180,2.58,.30,(-1,0),'feed','D-OVEN','Сервисный отсек соседней тумбы',kind='fixed',notes='Тип соединения и мощность — по паспорту духовки; это не обычная универсальная розетка')
add('K05','Индукционная панель — отдельное подключение','26-33',11.180,2.55,.52,(-1,0),'feed','D-INDUCTION','Доступная клеммная коробка в соседней тумбе',kind='fixed',notes='Ввод, число фаз, мощность, кабель и защита пока неизвестны; не подключать через бытовой удлинитель')
add('K06','Холодильник','26-33',11.180,4.15,.35,(-1,0),'socket','D-FRIDGE','Через съёмный торцевой добор, не за холодильником',notes='Сохранить питание при отключении общего света')
add('K07','Вытяжка кухни','26-33',11.180,2.88,2.20,(-1,0),'socket','P-KITCHEN-FIXED','За съёмным верхним фасадом, с доступом')
add('K08','Котёл и резерв питания','26-33',11.180,.46,1.00,(-1,0),'socket socket','D-BOILER','В нижнем сервисном отделении пенала, ниже корпуса котла',notes='Согласовать с газовым оборудованием; доступ не перекрывать трубами')
add('K09','Автоматика водяных полов / насос — резерв','26-33',11.180,.35,.55,(-1,0),'socket socket','D-HYDRONIC','В сервисной зоне котла; место коллектора пока не назначено',notes='Водяной пол от котла подтверждён владельцем; мощность и схема контроллера по отопительному проекту')
add('K10','ТВ 77: питание и сеть','26-33',8.20,.343,1.25,(0,1),'socket socket lan lan','P-TV','За выдвижным/съёмным креплением телевизора',notes='Накладной ввод; воздуховод не штробить и не использовать для проводов')
add('K11','PS5 и техника в открытой нише','26-33',7.32,.010,.58,(0,1),'socket socket socket socket lan','P-TV','На задней стенке открытой ниши, над консолью',notes='Кабели через мебельный кабельный ввод; вентиляционный канал не изменять')
add('K12','Зарядки у дивана','26-33',7.090,1.42,.65,(1,0),'socket socket socket usb-c','P-LIVING','Сбоку от дивана, до начала шезлонга')
add('K13','Сервисная розетка гостиной','26-33',7.102,3.65,1.05,(1,0),'socket socket','P-LIVING','Над спинкой дивана; проверить по выбранной модели',notes='Высота выше спинки 830 мм')
add('K14','Питание подсветки кухни','26-33',11.180,2.42,2.30,(-1,0),'feed','L-KITCHEN','Блок питания в доступном верхнем шкафу',('K4',),kind='fixed')
add('KS1','Свет кухни и гостиной у входа','26-33',10.64,4.255,1.05,(0,-1),'switch switch switch','L-KITCHEN','На сохранённом простенке справа от проёма',('K1','K2','K3'),kind='switch')
add('KS2','Подсветка и рабочий свет у кухни','26-33',11.180,2.15,1.10,(-1,0),'switch2','L-KITCHEN','Над столешницей',('K1','K4'),kind='switch')
add('KT','Регулятор водяного пола: кухня-гостиная','26-33',7.102,3.35,1.45,(1,0),'thermostat','CTL-HEAT','Внутренняя перегородка, вне тепла техники',kind='thermostat')
# Bedroom: both sides of bed have charging and duplicated light controls.
for id,y,reading in [('B01',1.21,'BR'),('B02',3.40,'BL')]:
 add(id,'Кровать: две розетки, USB-C и управление светом','26-35',4.625,y,.65,(-1,0),'socket socket usb-c switch2','P-BEDROOM','Над тумбочкой / сбоку от кровати',('B1','B2'),notes='USB-C PD со сменным модулем; проходные/импульсные схемы света согласовать')
 add(id+'L','Вывод для бра чтения','26-35',4.625,y,1.30,(-1,0),'feed','L-BEDROOM','Рядом с соответствующей стороной кровати',(reading,),kind='fixed',notes='Бра со встроенной клавишей у соответствующей стороны кровати')
add('B03','Туалетный столик: фен, приборы и зарядки','26-35',4.625,.70,.89,(-1,0),'socket socket usb-c','P-BEDROOM','Над столешницей 780 мм и ниже зеркала 980 мм')
add('B04','Рабочее место спальни: компьютер и сеть','26-35',1.43,.005,.30,(0,1),'socket socket socket socket lan lan','P-BEDROOM-DESK','Под столом, доступ со стороны ног',under_window=True)
add('B05','Зарядки над рабочим столом','26-35',.70,.005,.95,(0,1),'socket socket usb-c','P-BEDROOM-DESK','На простенке слева от окна, над столешницей')
add('B06','Сервис: уборка, утюг, отпариватель','26-35',3.05,4.485,.30,(0,-1),'socket socket socket','P-BEDROOM','Свободный простенок между шкафом и дверью')
add('B07','Питание подсветки шкафа','26-35',.38,4.495,2.35,(0,-1),'feed','L-BEDROOM','Через сервисную крышку шкафа',('B3',),kind='fixed')
add('B08','Кондиционер спальни — отдельный потребитель','26-35',3.12,4.485,2.35,(0,-1),'feed','D-AC','Резерв рядом с зоной над входом в спальню',kind='fixed',notes='Монтажник определяет положение блока, питание наружного/внутреннего блока и трассу; штроба не назначена')
add('BS1','Свет спальни у двери','26-35',3.26,4.485,1.05,(0,-1),'switch switch switch2','L-BEDROOM','Со стороны ручки двери',('B1','B2','B3','BAL'),kind='switch')
add('BT','Регулятор водяного пола: спальня','26-35',.005,3.30,1.45,(1,0),'thermostat','CTL-HEAT','Внутренняя зона без шкафа и прямого солнца',kind='thermostat')
# Office: desktop power is split into an accessible charger block and a PC service block.
add('O01','Рабочий стол: компьютер, мониторы, резерв','26-34',5.125,1.04,.30,(1,0),'socket socket socket socket lan lan','P-OFFICE','Доступный кабельный отсек под столом')
add('O02','Зарядки над столом кабинета','26-34',5.125,.25,.98,(1,0),'socket socket usb-c','P-OFFICE','Над столешницей, рядом с краем монитора')
add('O03','ТВ кабинета: питание и сеть','26-34',5.125,2.60,1.35,(1,0),'socket socket lan','P-OFFICE-MEDIA','За съёмным/поворотным креплением ТВ')
add('O04','Приставка и медиатехника кабинета','26-34',5.125,2.60,.60,(1,0),'socket socket socket lan','P-OFFICE-MEDIA','Над низкой тумбой, под телевизором')
add('O05','Резерв у зоны отдыха кабинета','26-34',6.99,2.25,.35,(-1,0),'socket socket','P-OFFICE','На свободной правой перегородке')
add('O06','Настольный светильник кабинета','26-34',5.125,1.28,.98,(1,0),'socket','P-OFFICE','Выше рабочего стола')
add('OS','Свет кабинета у двери','26-34',5.77,4.275,1.05,(0,-1),'switch2','L-OFFICE','Слева от проёма, со стороны ручки',('O1','O2'),kind='switch')
add('OT','Регулятор водяного пола: кабинет','26-34',6.992,3.30,1.45,(-1,0),'thermostat','CTL-HEAT','Ниже края открытой двери, вне рабочей техники',kind='thermostat')
# Hall and corridor: entry panel is a reservation, not an assumed relocation.
add('H01','Сервисная розетка у входа','26-32',11.145,8.42,.30,(-1,0),'socket socket','P-HALL','Свободная стена под выключателем')
add('H02','Зарядки рядом с обувницей','26-32',11.145,7.42,.92,(-1,0),'socket socket usb-c','P-HALL','Между верхом обувницы и панелью курток')
add('H03','Питание роутера / сетевого оборудования','26-32',11.145,7.85,1.15,(-1,0),'socket socket','P-NETWORK','Рядом со слаботочным боксом, не в закрытой мебельной полости')
add('H04','Слаботочный бокс: роутер и коммутация','26-32',11.145,7.78,1.75,(-1,0),'network','NET','Отдельный вентилируемый бокс с раздельным вводом',kind='network')
add('H05','Резерв места квартирного щита','26-32',11.145,8.20,1.70,(-1,0),'panel','PANEL','Перед щитом свободный доступ; текущее место ввода не известно',kind='panel',pending=True,notes='Состав, ввод, число фаз и мощность не определены; это не схема щита')
add('H06','Питание подсветки открытой ниши','26-32',7.65,4.080,2.30,(0,1),'feed','L-HALL','Доступный блок питания на верхней открытой полке',('H3',),kind='fixed')
add('HS1','Свет входа и прихожей','26-32',11.145,8.42,1.05,(-1,0),'switch2','L-HALL','Сразу при входе',('H1','H2'),kind='switch')
add('HS3','Зеркало и полки прихожей','26-32',11.145,6.25,1.05,(-1,0),'switch','L-HALL','Между зеркалом и панелью курток',('H3',),kind='switch')
add('HT','Регулятор водяного пола: прихожая и коридор','26-32',8.35,5.780,1.45,(0,-1),'thermostat','CTL-HEAT','На внутренней стене ванной со стороны прихожей',kind='thermostat')
add('C01','Стиральная машина — отдельный потребитель','36',4.625,5.84,1.35,(-1,0),'socket','D-WASHER','Сбоку перед колонной, не за машиной')
add('C02','Сушильная машина — отдельный потребитель','36',4.625,5.84,1.60,(-1,0),'socket','D-DRYER','Сбоку перед колонной, независимо от стиральной')
add('C03','Робот-пылесос / база зарядки','36',3.235,5.37,.25,(1,0),'socket','P-CORRIDOR','Вдоль левой стены, сохраняется проход')
add('C04','Хозяйственные приборы у постирочной','36',3.235,5.72,.90,(1,0),'socket socket','P-CORRIDOR','Перед фронтом колонны машин')
add('CS1','Свет коридора у спальни','36',3.36,4.686,1.05,(0,1),'switch2','L-CORRIDOR','На простенке со стороны ручки двери спальни',('C1','H2'),kind='switch')
add('CS2','Свет коридора у постирочной','36',4.625,5.84,1.05,(-1,0),'switch2','L-CORRIDOR','До фронта шкафа, под сервисными розетками',('C1','H2'),kind='switch')
# Wet rooms: ordinary bathroom charging is only a marked reservation pending local zone checks.
add('W01','Питание автоматического лотка — резерв','37',5.125,6.50,.36,(1,0),'socket','P-WC','Выше лотка, сбоку от него',pending=True,notes='Проверить условия влажного помещения и защиту; включать только при выборе автоматического лотка')
add('WS','Свет уборной — снаружи','26-32',6.10,5.780,1.05,(0,-1),'switch','L-WC','Со стороны ручки двери',('W1',),kind='switch')
add('WT','Регулятор водяного пола уборной — снаружи','26-32',6.10,5.780,1.45,(0,-1),'thermostat','CTL-HEAT','В прихожей; управление отдельным контуром по проекту ОВ',kind='thermostat',notes='Нужен выносной датчик соответствующего санузла; тип и питание по выбранной системе')
add('W02','Резерв питания вытяжки уборной','37',5.65,7.400,2.35,(0,-1),'feed','L-WC','Провод вне вентиляционного канала',pending=True,kind='fixed',notes='Принудительную вытяжку и совместимость с газовым котлом проверить по проекту вентиляции')
add('A01','Место зарядки щёток / бритвы — согласовать','38',6.345,6.25,1.30,(1,0),'socket socket','P-BATH','У дальнего от ванны края умывальника',pending=True,notes='Не готовая к монтажу розетка: проверить местные зоны, защиту и допустимое исполнение; размеры ванны и обмер обязательны')
add('A02','Питание зеркала ванной','38',6.345,6.65,2.23,(1,0),'feed','L-BATH','Стационарный вывод, доступ к драйверу вне мокрой зоны',('A2',),kind='fixed',pending=True)
add('A03','Резерв питания вытяжки ванной','38',7.35,7.400,2.35,(0,-1),'feed','L-BATH','Провод вне вентиляционного канала',pending=True,kind='fixed',notes='Сначала вентиляционный проект с учётом котла')
add('AS','Свет и зеркало ванной — снаружи','26-32',6.65,5.780,1.05,(0,-1),'switch2','L-BATH','Со стороны ручки двери',('A1','A2'),kind='switch')
add('AT','Регулятор водяного пола ванной — снаружи','26-32',6.65,5.780,1.45,(0,-1),'thermostat','CTL-HEAT','В прихожей, по схеме отопительной автоматики',kind='thermostat',notes='Нужен выносной датчик ванной; тип и питание по выбранной системе')
add('BAL1','Резерв розеток балкона','balcony',4.625,-.95,.35,(-1,0),'socket socket','P-BALCONY','Исполнение для условий балкона определяет электрик',pending=True)
add('BAL2','Вывод света балкона','balcony',4.625,-.95,2.25,(-1,0),'feed','L-BEDROOM','По условиям балкона и выбранному светильнику',('BAL',),kind='fixed',pending=True)


def validate():
 ids=set();source=json.loads((ROOT/'viewer/public/assets/furnished.json').read_text())
 walls=unary_union([Polygon([(x,-y) for x,y in w['outer']], [[(x,-y) for x,y in h] for h in w['holes']]) for w in source['walls']])
 rooms={k:Polygon([(x/1000,y/1000) for x,y in r['poly']]) for k,r in g.ROOMS.items()};rooms['balcony']=box(2.28,-1.845,4.63,-.545)
 for p in points:
  assert p['id'] not in ids;p['id'] and ids.add(p['id']);assert .20<=p['height']<=2.40
  assert len(p['modules'])<=6 and p['modules'];assert p['access']
  assert sum(abs(n) for n in p['normal'])==1
  assert all(c in LIGHTS for c in p['controls']),p['id']
  if p['room']!='balcony' and not p['underWindow']:
   assert walls.distance(Point(p['x'],p['y']))<.04,(p['id'],'not on a wall',walls.distance(Point(p['x'],p['y'])))
  assert rooms[p['room']].buffer(.035).covers(Point(p['x'],p['y'])),(p['id'],'outside room')
 # The 600-mm worktops have no outlet in the basin/hob footprints.
 assert all(p['height']>1.05 for p in points if p['id'] in ['K01','K02'])
 assert next(p for p in points if p['id']=='K03')['y']>2.15
 assert next(p for p in points if p['id']=='K05')['modules']==['feed']
 assert len([p for p in points if p['kind']=='thermostat'])==6
 assert all(p['pending'] for p in points if p['room'] in ['38','balcony'])
 for a in points:
  for b in points:
   if a['id']>=b['id'] or a['normal']!=b['normal']:continue
   n=a['normal'];ta=(n[1],-n[0]);normal_dist=abs((a['x']-b['x'])*n[0]+(a['y']-b['y'])*n[1]);along=abs((a['x']-b['x'])*ta[0]+(a['y']-b['y'])*ta[1]);z=abs(a['height']-b['height'])
   assert not(normal_dist<.01 and along<(a['width']+b['width'])/2+.015 and z<.11),(a['id'],b['id'],'plates overlap')
 return source


def geometry(p):
 """Axis-aligned Morph parts, in Archicad's positive-Y metre coordinates."""
 result=[];nx,ny=p['normal'];tx,ty=ny,-nx
 def rect(u,z,w,h,depth,color,v=0):
  xs=[p['x']+tx*q+nx*r for q in [u-w/2,u+w/2] for r in [v,v+depth]];ys=[p['y']+ty*q+ny*r for q in [u-w/2,u+w/2] for r in [v,v+depth]]
  result.append(dict(x=round(min(xs),5),y=round(min(ys),5),z=round(p['height']+z-h/2,5),w=round(max(xs)-min(xs),5),d=round(max(ys)-min(ys),5),h=h,color=color))
 if p['kind'] in ['panel','network']:
  rect(0,0,.35 if p['kind']=='panel' else .28,.60 if p['kind']=='panel' else .36,.055,'white');rect(0,0,.28 if p['kind']=='panel' else .21,.52 if p['kind']=='panel' else .28,.008,'cream',.055);return result
 rect(0,0,p['width'],.086,.012,'white')
 for i,m in enumerate(p['modules']):
  u=(i-(len(p['modules'])-1)/2)*.071;rect(u,0,.063,.067,.005,'cream',.012)
  if p['pending']:rect(u,0,.014,.014,.001,'amber',.017)
  elif m=='socket':
   for du in [-.007,.007]:rect(u+du,0,.004,.004,.002,'dark',.017)
  elif m=='usb-c':
   for dz in [-.011,.011]:rect(u,dz,.025,.007,.002,'dark',.017)
  elif m=='lan':rect(u,0,.018,.014,.002,'dark',.017)
  elif m=='thermostat':rect(u,.004,.042,.027,.002,'dark',.017)
  elif m.startswith('switch'):
   rect(u,0,.054,.057,.003,'white',.017)
   if m=='switch2':rect(u,0,.001,.052,.002,'dark',.020)
  else:rect(u,0,.014,.014,.002,'dark',.017)
 return result


def write():
 source=validate();counts=Counter(m for p in points if not p['pending'] for m in p['modules']);counts['pending_points']=sum(p['pending'] for p in points);counts['points']=len(points);counts['switch_keys']=sum(2 if m=='switch2' else 1 for p in points for m in p['modules'] if m.startswith('switch'))
 data=dict(version=1,title='Электрика · расстановка 01',status='Концепция размещения, не монтажный проект',units='m',points=points,counts=dict(counts),lights={k:dict(name=v[0],fixtures=v[1]) for k,v in LIGHTS.items()},assumptions={'heating':'Водяной тёплый пол от газового котла','airConditioners':'Один в спальне','hob':'Индукционная панель','supplyPhases':None,'availablePowerKW':None,'cablesAndBreakers':None},notes=['Высоты — до центра от чистого пола; обмер и согласование мебели обязательны.','Кабели, автоматы, защитное отключение, заземление и нагрузки рассчитывает электрик после проверки ввода.','Янтарные точки требуют отдельного согласования; ванной и балкона это касается в первую очередь.','Вентиляционные и дымовые каналы не используются для проводки.','Расположение щита, коллектора и трасс пока не подтверждено.'])
 (HERE/'electrical.json').write_text(json.dumps(data,ensure_ascii=False,indent=2));(ROOT/'viewer/public/assets/electrical-points.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
 variant=dict(source);variant.update(id='electrical',title='Электрика',subtitle='Розетки, зарядки и управление светом',planImage='/assets/electrical-plan.svg');(ROOT/'viewer/public/assets/electrical.json').write_text(json.dumps(variant,ensure_ascii=False,separators=(',',':')))
 fields=['id','roomName','name','x','y','height','modules','group','controls','access','status','notes']
 labels=['Марка','Помещение','Назначение','X, м','Y, м','Высота центра, мм','Модули','Группа потребителей','Управление светом','Доступ','Статус','Примечание']
 with (HERE/'points.csv').open('w',encoding='utf-8-sig',newline='') as f:
  writer=csv.DictWriter(f,fields,delimiter=';');writer.writerow(dict(zip(fields,labels)))
  for p in points:writer.writerow({k:round(p[k]*1000) if k=='height' else ' / '.join(p[k]) if isinstance(p[k],list) else p[k] for k in fields})
 (ROOT/'viewer/public/assets/electrical-points.csv').write_bytes((HERE/'points.csv').read_bytes())
 (HERE/'SUMMARY.json').write_text(json.dumps(data['counts'],ensure_ascii=False,indent=2));make_svg(source,data)
 print(json.dumps(data['counts'],ensure_ascii=False));return data


def make_svg(source,data):
 def ring(r):return 'M'+'L'.join(f'{x:.3f},{-y:.3f}' for x,y in r)+'Z'
 # Standalone drawing in the same positive-Y orientation, transformed once for SVG.
 body=[]
 for w in source['walls']:body.append(f'<path d="{ring(w["outer"])}'+''.join(ring(h) for h in w['holes'])+'" fill="#d7dbd8" fill-rule="evenodd" stroke="#8e9892" stroke-width=".012"/>')
 furniture=json.loads((ROOT/'viewer/public/assets/furnished-furniture.json').read_text())
 for item in furniture['items']:
  if item.get('block'):
   for fp in item['footprints']:body.append('<polygon points="'+' '.join(f'{x},{y}' for x,y in fp)+'" fill="#e8e6dd" stroke="#c5c7be" stroke-width=".008"/>')
 for o in source['openings']:
  a,b=o['a'],o['b'];body.append(f'<path d="M{a[0]},{-a[1]} L{b[0]},{-b[1]}" stroke="#9fb7bd" stroke-width=".025"/>')
 for r in source['rooms']:body.append(f'<text x="{r["label"][0]}" y="{-r["label"][1]}" text-anchor="middle" font-size=".16" fill="#a2aaa5">{html.escape(r["name"])}</text>')
 for index,p in enumerate(points):
  slot=sum(abs(q['x']-p['x'])<.12 and abs(q['y']-p['y'])<.12 and q['normal']==p['normal'] for q in points[:index])
  color='#b57c1b' if p['pending'] else '#2d6d9c' if p['kind']=='switch' else '#39735d';nx,ny=p['normal'];x=p['x']+nx*(.12+slot*.22);y=p['y']+ny*(.12+slot*.22)
  body.append(f'<path d="M{p["x"]},{p["y"]} L{x},{y}" stroke="{color}" stroke-width=".008"/><circle cx="{x}" cy="{y}" r=".055" fill="white" stroke="{color}" stroke-width=".017"/><text x="{x+.075}" y="{y+.035}" font-size=".095" fill="{color}">{p["id"]} · {round(p["height"]*1000)}</text>')
 # Native plan Y is up on paper; mirrored glyph positions are prevented by grouping only coordinates above.
 # Use a positive-Y page with text upright: invert each primitive's Y through a wrapper for shapes only.
 content=''.join(body)
 # Reflect vertical page using a negative viewBox and individually reflect text back.
 import re
 content=re.sub(r'(<text[^>]* x="([^"]+)" y="([^"]+)"[^>]*)(>)',lambda m:m.group(1)+f' transform="translate(0,{2*float(m.group(3))}) scale(1,-1)"'+m.group(4),content)
 counts=data['counts'];title='КВАРТИРА 26 · ЭЛЕКТРИКА · КОНЦЕПЦИЯ РАЗМЕЩЕНИЯ'
 svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="-1 -10 21 14.85"><rect x="-1" y="-10" width="21" height="14.85" fill="white"/><text x="-.5" y="-9.45" font-family="Arial" font-size=".25" fill="#244c3c">{title}</text><g transform="scale(1,-1)" font-family="Arial">{content}</g><g font-family="Arial" fill="#3f5148" font-size=".16"><text x="13" y="-8.9">Высоты — мм от чистого пола</text><text x="13" y="-8.5">Зелёный — розетки / выводы</text><text x="13" y="-8.15">Синий — управление светом</text><text x="13" y="-7.8">Янтарный — требует согласования</text><text x="13" y="-7.2">Блоков и выводов: {counts['points']}</text><text x="13" y="-6.85">Розеток в основной расстановке: {counts['socket']}</text><text x="13" y="-6.5">Модулей USB-C: {counts['usb-c']}</text><text x="13" y="-6.15">Клавиш управления: {counts['switch_keys']}</text><text x="13" y="-5.8">Регуляторов водяного пола: 6</text><text x="13" y="-5.1">Индукция · духовка · ПММ</text><text x="13" y="-4.75">Стиральная · сушильная · кондиционер</text><text x="13" y="-4.4">Отдельные потребители для расчёта</text><text x="13" y="-3.7">Ввод и доступная мощность неизвестны.</text><text x="13" y="-3.35">Кабели и автоматы не назначены.</text><text x="13" y="-2.6">План 1:50 · печатать без масштабирования</text></g></svg>'''
 (HERE/'plan.svg').write_text(svg);(ROOT/'viewer/public/assets/electrical-plan.svg').write_text(svg)


def apply_archicad():
 from ac import AC
 ac=AC();path=Path(ac.tapir('GetProjectInfo')['projectPath']).resolve();target=HERE/'kv26_electrical.pln';source=ROOT/'projects/kv26_furnished/kv26_furnished.pln'
 assert path in [source,target],f'Unexpected active PLN: {path}'
 if path==source:
  assert not target.exists(),'Existing electrical PLN must be opened explicitly'
  ac.tapir('SaveProject',{'projectPath':str(target)})
 layer='КВ26 - Электрика (расстановка)';ac.tapir('CreateLayers',{'layerDataArray':[{'name':layer,'isHidden':False,'intersectionGroupNr':0}],'overwriteExisting':True})
 layers={a['name']:a['index'] for a in ac.tapir('GetAttributesByType',{'attributeType':'Layer'})['attributes']};surfs={a['name']:a['attributeId'] for a in ac.tapir('GetAttributesByType',{'attributeType':'Surface'})['attributes']}
 manifest=HERE/'elements.json'
 if manifest.exists():
  old=json.loads(manifest.read_text())['elements'];current={e['elementId']['guid'] for e in (ac.api('GetAllElements')['elements']+ac.tapir('GetElementsByType',{'elementType':'Text'})['elements'])};old=[{'elementId':e} for e in old if e['guid'] in current]
  if old:ac.tapir('DeleteElements',{'elements':old})
 payload=[]
 for p in points:
  for part in geometry(p):payload.append(dict(basePoint=dict(x=part['x'],y=part['y'],z=part['z']),size=dict(x=part['w'],y=part['d'],z=part['h']),surfaceId=surfs['Краска - Антрацит'] if part['color']=='dark' else surfs['Краска - Белила Титановые'],floorIndex=0))
 created=[]
 for start in range(0,len(payload),50):
  es=ac.tapir('CreateMorphs',{'morphsData':payload[start:start+50]})['elements'];created.extend(e['elementId'] for e in es);manifest.write_text(json.dumps({'elements':created},indent=2))
  result=ac.tapir('SetDetailsOfElements',{'elementsWithDetails':[{'elementId':e['elementId'],'details':{'layerIndex':layers[layer]}} for e in es]});assert all(r.get('success') for r in result['executionResults'])
 texts=[]
 for i,p in enumerate(points):
  nx,ny=p['normal'];texts.append(dict(coordinate=dict(x=p['x']+nx*.18,y=p['y']+ny*.18,z=0),text=f"{p['id']} / h={round(p['height']*1000)}",style=dict(height=1.5,anchor='MiddleMiddle',fontName='Arial',penIndex=1),floorIndex=0,layerIndex=layers[layer]))
 labels=ac.tapir('CreateTexts',{'textsData':texts})['elements'];created.extend(e['elementId'] for e in labels);manifest.write_text(json.dumps({'elements':created,'morphCount':len(payload),'labelCount':len(labels)},indent=2));ac.tapir('SaveProject');print('Native electrical project:',len(payload),'parts,',len(labels),'labels')
 (HERE/'BASELINE.json').write_text(json.dumps({'source':str(source.relative_to(ROOT)),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'project':target.name},indent=2))

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--apply',action='store_true');args=parser.parse_args();write()
 if args.apply:apply_archicad()
