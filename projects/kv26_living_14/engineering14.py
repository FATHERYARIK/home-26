from pathlib import Path
import json,html,csv
R=Path(__file__).resolve().parent
d=json.loads((R/'atlas.json').read_text())
sty="""*{box-sizing:border-box}body{margin:0;font:16px/1.38 Arial,sans-serif;background:#e4e7e4;color:#172f34}section{margin:22px auto;padding:3.4%;max-width:1450px;background:#fff;break-after:page;position:relative}header,footer{display:flex;justify-content:space-between;align-items:center;font-weight:bold;letter-spacing:1.4px;font-size:13px;text-transform:uppercase}header{border-bottom:1px solid #aac0bd;padding-bottom:15px}footer{border-top:1px solid #ccd5d0;color:#516562;padding-top:14px;margin-top:22px;font-size:12px}h1{font:normal 44px Georgia,serif;margin:20px 0 10px;letter-spacing:-1.1px}h2{font-size:19px;margin:0 0 6px}p{margin:0;color:#3f5356}main{display:grid;grid-template-columns:1.22fr 1fr;gap:3%;align-items:start;margin-top:23px}svg{width:100%;background:#f8f8f5;border-radius:10px}.map{position:sticky;top:15px}.rows{display:grid;gap:5px}article{display:flex;align-items:start;padding:7px 4px;gap:13px;border-bottom:1px solid #dce4e1}article:last-child{border:0}article b{padding:4px 0;min-width:46px;border-radius:18px;text-align:center;color:white;background:var(--c);font-size:15px}article p{font-size:15px;margin-top:2px}.note{margin-top:12px;background:#f3f1eb;border-left:4px solid var(--c);padding:16px 20px;font-size:15px}article:hover,.hi{background:#eaf1ef}svg g:hover rect,svg g.hi rect{fill:#152728}g[data-id],article[data-id]{cursor:pointer}.photos,.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:16px;margin-top:22px}.photos{grid-template-columns:repeat(4,1fr)}figure{margin:0}img{width:100%;aspect-ratio:.85;object-fit:cover;border-radius:6px}figcaption{margin-top:8px;font-weight:bold}.grid div{padding:17px 20px;background:#f4f6f4}.grid p,figure p{font-size:15px;margin-top:4px}nav{margin:15px auto;max-width:1450px;display:flex;flex-wrap:wrap;gap:12px;padding:8px}a{color:#164a4b}nav a{padding:6px 12px;border:1px solid;border-radius:24px;text-decoration:none}.lead{max-width:1150px}strong{color:var(--c)}@media screen and (max-width:920px){main,.grid{display:block}.map{position:static}.photos{grid-template-columns:1fr 1fr}h1{font-size:31px}section{padding:5%}header,footer{font-size:10px;gap:12px}.grid div{margin:8px 0}}@page{size:A3 landscape;margin:0}@media print{body{background:white;print-color-adjust:exact;-webkit-print-color-adjust:exact}section{max-width:none;width:420mm;height:296.5mm;margin:0;padding:12mm 16mm;break-inside:avoid}footer{position:absolute;bottom:11mm;left:16mm;right:16mm}nav{display:none}.map{position:static}article p,.note,.grid p,figure p{font-size:16px}.rows{gap:4px}h1{font-size:48px}#E article{padding:2px 4px}#E article p{font-size:15px}section:last-of-type{break-after:auto}}"""
sheets={
'X':('#9a5035','Обмер до закрытия стен','Начните с этих восьми мест. Вопросы на плане привязаны к зоне осмотра. Координаты скрытых вводов предстоит установить.','Для каждой точки запишите расстояния от двух внутренних углов и высоту от чистого пола. Сделайте общий снимок и крупный план с рулеткой. Для стока нужна высота оси, для короба — границы открывания.'),
'W':('#216482','Вода и канализация','Рядом с каждой мокрой зоной оставляем доступ к арматуре и возможность вынуть сифон. Привязка приборов взята из модели.','Защита от протечек. Обсудить датчики у пола под мойкой и ПММ, у колонны, под котлом, ванной, у тумбы и бачка. Место блока и приводов на вводе определить после обследования. Проверить ручной доступ и сигнализацию без интернета.'),
'L':('#326374','Контроль протечек','Восемь зон для проверки. Коды L1–L8 относятся к этой схеме. Точки балкона L01 и L02 приведены отдельно в электрике.','На обмере определить место квартирного ввода, ручного запора и приводов. Согласовать доступный блок управления, питание и оповещение. Предусмотреть тест датчиков без разборки мебели. По системе отопления нужен отдельный сценарий с проектировщиком котла.'),
'F':('#a35426','Тёплый пол','Цветом показано предварительное поле после исключения мебели. Линии с марками указывают на регуляторы. Балкон за пределами расчёта.','Для эскиза принят отступ 100 мм от контуров. Суммарно около '+str(round(sum(d['area'].values()),1)).replace('.',',')+' м² для проверки. Это оценка геометрии. В уборной осталось всего 0,37 м². Проверить тепловую отдачу в обоих санузлах. Площадь не задаёт длину трубы, шаг или мощность.'),
'V':('#386c59','Воздух, котёл и климат','Раздельно сверить дымоудаление, вытяжку кухни, вентиляцию санузлов и кондиционер. Направление трубы на фото не раскрывает устройство шахты.','Облицовка котла условная. Допустимость экранов, доступ для сервиса, приток воздуха, сигнализацию газа и CO, отвод конденсата и фактический дымоход согласовать с газовой службой. Короб и примыкание натяжного потолка пока не отдавать в производство.'),
'E':('#605486','Питание и домашняя сеть','На плане выделены узлы координации. Все 90 позиций с высотами, статусом и назначением перечислены в points.csv. Марки K, B, H, O, A, C, W, L взяты из электрики Э06.','В H05 сходятся 9 портов комнат и линия H17. Ещё один порт для связи с роутером. Для эскиза подходит коммутатор на 16 портов. Проверить глубину вместе с кабелями, питание точки доступа и охлаждение.')}
def svg(key,col):
    s='<svg viewBox="-1000 -9170 13200 11200" xmlns="http://www.w3.org/2000/svg"><g transform="scale(1,-1)">'
    def poly(p,fill,edge='#344e51',width=70):
        return '<polygon points="'+' '.join(f'{x},{y}'for x,y in p)+f'" fill="{fill}" stroke="{edge}" stroke-width="{width}" stroke-linejoin="round"/>'
    for p in d['rooms']:s+=poly(p,'white')
    s+='<path d="M2280 0V-1845H4630V0 M3070 0H4180" stroke="#98a6a7" stroke-width="36" fill="none"/><path d="M3070 0H4180" stroke="white" stroke-width="136"/>'
    for x,y,X,Y in [(0,760,0,1870),(870,0,1980,0),(5810,0,6920,0),(9490,0,10600,0)]:
        s+=f'<path d="M{x} {y}L{X} {Y}" stroke="#c3dce4" stroke-width="90"/><path d="M{x} {y}L{X} {Y}" stroke="white" stroke-width="26"/>'
    for x,y,X,Y in d['exclude']:
        s+=f'<rect x="{x}" y="{y}" width="{X-x}" height="{Y-y}" fill="#e1e5e3"/>'
    for x,y,X,Y in [(8990,880,9440,2140),(5130,120,5830,1620),(10550,2150,11110,2600),(10550,2600,11110,3050),(10600,0,11130,650),(3955,5940,4645,6620),(5133,5994,5533,6514),(3320,5940,3920,6540),(6360,5970,6835,7400),(8170,5965,8920,7565),(7765,7580,8145,7817),(8145,7580,8925,7817),(5475,6725,5861,7410)]:
        s+=f'<rect x="{x}" y="{y}" width="{X-x}" height="{Y-y}" rx="36" fill="#dae0df" stroke="#8ca19d" stroke-width="14"/>'
    if key=='F':
        for k,parts in d['heat'].items():
            for g in parts:s+=poly(json.loads(g)['coordinates'][0],'#f9e2c9',col,15)
    for x,y,X,Y in [(3385,4595,4380,4595),(5360,5872,6060,5872),(6910,5872,7730,5872),(6120,4320,6920,4320),(9165,4340,10550,4340),(9950,8565,10950,8565),(4630,5230,5120,5230)]:
        s+=f'<path d="M{x} {y}L{X} {Y}" stroke="white" stroke-width="{850 if y==5230 else 256}"/>'
    s+='</g>'
    for x,y,t in [(3455,-1030,'БАЛКОН'),(1370,2050,'СПАЛЬНЯ'),(6110,2120,'КАБИНЕТ'),(8490,2270,'КУХНЯ'),(6330,5030,'ХОЛЛ')]:
        s+=f'<text x="{x}" y="{-y}" text-anchor="middle" font-size="165" letter-spacing="16" fill="#627571">{t}</text>'
    for k,x,y,a,b,t,n in d['marks']:
        if k[0]!=key:continue
        s+=f'<g data-id="{k}"><path d="M{x} {-y} L{a} {-b}" stroke="{col}" stroke-width="27"/><circle cx="{x}" cy="{-y}" r="79" fill="{col}" stroke="white" stroke-width="20"/><rect x="{a-322}" y="{-b-184}" width="644" height="368" rx="180" fill="{col}"/><text text-anchor="middle" font-size="244" font-weight="bold" fill="white" x="{a}" y="{-b+86}">{k}</text></g>'
    return s+'</svg>'
def start(i,k,col,name,lead):
    return f'<section id="{k}" style="--c:{col}"><header><strong>КВ 26 &nbsp; / &nbsp; Инженерные системы</strong><span>Бендеры &nbsp; • &nbsp; Вариант 14</span></header><h1>{name}</h1><p class="lead">{lead}</p>'
def end(i):
    return f'<footer><span>Согласование &nbsp; / &nbsp; Размеры в мм &nbsp; / &nbsp; Схема без масштаба</span><span>Лист 0{i} &nbsp; / &nbsp; 08</span></footer></section>'
out='<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>КВ 26 • Инженерные системы</title><style>'+sty+'</style><body><nav>'+''.join(f'<a href="#{k}">{v[1]}</a>'for k,v in sheets.items())+'<a href="#P">Примерка</a><a href="#S">До монтажа</a></nav>'
for i,(key,(col,title,lead,aside)) in enumerate(sheets.items(),1):
    out+=start(i,key,col,title,lead)+'<main><div class="map">'+svg(key,col)+'<div class="note">'+aside+'</div></div><div class="rows">'
    for k,x,y,a,b,t,n in d['marks']:
        if k[0]!=key:continue
        if k in d['area']:t+=' · ≈ '+str(d['area'][k]).replace('.',',')+' м²'
        out+=f'<article data-id="{k}"><b>{k}</b><div><strong>{t}</strong><p>{n}</p></div></article>'
    out+='</div></main>'+end(i)
out+=start(7,'P','#216482','Что занимает место в квартире','Виды из модели Archicad. Голубым показаны объёмы для примерки. Габариты в мм. Выбор конкретного оборудования открыт.')+'<div class="photos">'
for name,t,n in [('access','Под котлом','Между трубами и корпусом проверен объём 430 × 452 × 260. Оставить для обслуживания. Реальный коллектор и обвязку ещё подобрать.'),('washer','У стиральной машины','Панель за дверцей рядом с двумя корзинами. Внутри примерка 90 × 370 × 400. Проверить полный доступ до заказа.'),('panels','У входа','Слева силовой щит, справа связь. Сетевой блок 340 × 400 × 220. Сверить глубину коммутации, доступ к розеткам ниже и открывание соседнего шкафа.'),('climate','Над дверью спальни','До эскизного потолка над блоком всего 85 мм. Не заказывать без проверки зазоров и траектории снятия фильтров.')]:
    out+=f'<figure><img src="{name}.png" alt="{t}"><figcaption>{t}</figcaption><p>{n}</p></figure>'
def grid(pairs):
    return '<div class="grid">'+''.join(f'<div><h2>{t}</h2><p>{n}</p></div>'for t,n in pairs)+'</div>'
out+='</div>'+grid([('Мокрая зона кухни','Проверить вместе наполнение ведра, колбу, запас моющего, шланги ПММ и сифон. До заказа сделать полноразмерный шаблон. При тесной посадке сначала уменьшить ведро или изменить формат фильтра.'),('Доступ без демонтажа','Подтвердить, что можно снять экран, перекрыть воду, вынуть фильтр, прочистить сифон и открыть щит. Синие объёмы показывают статическую примерку. Кинематика и монтажные зазоры требуют проверки.')])+end(7)
out+=start(8,'S','#216482','Последовательность согласования','Проверки привязаны к моменту, когда ещё можно изменить планировку. До подтверждения вводов и отметок трассы в модели остаются открытыми.')
out+=grid([
('01   /   До заказа инженерных работ','Пройти X1–X8 с рулеткой. Сопоставить отметки от чистого пола, положение стояков, счётчиков, ревизий и вентканалов. Проверить зазор перед щитами и трассу провайдера. Зафиксировать всё на фото.'),
('02   /   До разводки воды','Сантехнику проверить цепочки от ввода к котлу, мойке, ванной, умывальникам, бачку и стиральной машине. Определить расположение кранов, фильтров, защиты от протечек и доступ к ним. Для питьевой воды уточнить тип фильтра и необходимость отдельного слива.'),
('03   /   До выбора отметки пола','По каждому выпуску сверить высоту врезки, длину пути и необходимый перепад. Сначала проверить ванну и постирочную. В проекте заложено 100 мм под чистым полом. Помещаемость канализации в этом слое не подтверждена.'),
('04   /   До стяжки','Получить расчёт теплопотерь, покрытий, гидравлики, температурного режима, петель, автоматики и габаритов шкафа. Согласовать места швов, креплений и датчиков. До закрытия сохранить исполнительную съёмку труб с привязками и акт испытаний.'),
('05   /   До заказа кухни','Газовой службе и сервису проверить котёл, счётчик, приток, трубу у окна и доступ к арматуре при снятых панелях. Отдельно рассмотреть включение кухонной вытяжки. Сверить вводы техники с паспортами и деталями мебели.'),
('06   /   До электромонтажа','Электрику подтвердить ввод, одновременные нагрузки, линии, защиту, заземление, влажные зоны и исполнение балкона. При уходе оставить в работе холодильник, отопление, связь и защиту от протечек. Зарядка A05 до проверки остаётся запросом.'),
('07   /   До натяжного потолка','Высота до плиты 2600, полотно условно 2540. Совместить профили, закладные, трассы, датчики, Wi-Fi, доступ к драйверам и короб у окна. Проверить сервис у трубы. Для поздней работы проверить блики на обоих мониторах.'),
('08   /   При приёмке','Попросить профильных специалистов провести испытания. Пройти маршруты ночью, проверить ручное управление без сети, вызов домофона, работу при отключении питания и восстановлении. Получить маркировку щита, схему сети, фото трасс и паспорта.')])
out+='<div class="note">В Archicad используйте комбинации слоёв «КВ26 • 14». Ведомость services.csv предназначена для ответов по каждому узлу. Световые группы и сценарии приведены в controls.csv. Параметры групп в процентах не заменяют измерения освещённости.</div>'+end(8)
out+='<script>document.querySelectorAll("[data-id]").forEach(el=>el.onclick=()=>{document.querySelectorAll(".hi").forEach(n=>n.classList.remove("hi"));const id=el.dataset.id;document.querySelectorAll("[data-id="+id+"]").forEach(n=>n.classList.add("hi"));if(innerWidth<921) document.querySelector((el.tagName==="g"?"article":"g")+"[data-id="+id+"]").scrollIntoView({block:"center"})})</script></body></html>'
import base64
for image in ('access','washer','panels','climate'):
    url='data:image/png;base64,'+base64.b64encode((R.parent/"kv26_laundry_13"/(image+'.png')).read_bytes()).decode()
    out=out.replace('src="'+image+'.png"','src="'+url+'"')
(R/'services.html').write_text(out)
