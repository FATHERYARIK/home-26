from pathlib import Path
import json,csv,html
R=Path(__file__).resolve().parent
read=lambda n:json.loads((R/n).read_text())
lights=read('lights.json');est=read('estimate.json');links=read('links.json')
extra=['Чтение в спальне','Пришли домой','У зеркала','Кино','Постирочная','Книга · общий свет']
local={'К11':'Lille mini · касание','С15':'Varta · клипса','П9':'A40 · датчик или кнопка','П10':'A40 · датчик или кнопка','Р10':'A40 · вручную'}
with (R.parent/'kv26_levels_15/controls.csv').open(encoding='utf-8-sig')as f:head,*lines=csv.reader(f,delimiter=';')
names=head[4:]+extra
assert len(names)==14
for k,t in local.items():lines.append([k,next(q['title']for q in lights if q['code']==k),t,'Автономно'])
for row in lines:
 v=[q['scenes']for q in lights if q['code']==row[0]]
 assert v and len(v[0])==len(names) and all(p==v[0]for p in v)
 row[4:]=v[0]
assert set(x[0]for x in lines)==set(q['code']for q in lights)
with (R/'controls.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,delimiter=';',lineterminator='\n').writerows([head+extra,*lines])
with (R/'check_lux.csv').open('w',encoding='utf-8-sig',newline='')as f:
 w=csv.writer(f,delimiter=';',lineterminator='\n')
 w.writerow(['Участок','Сцена','Среднее, лк','Минимум, лк','Максимум, лк','Замер, лк','Что изменить'])
 for p in est:
    i=p['i'];w.writerow([p['name'],names[i],*(round(p[k][i])for k in ('mean','low','high')),'',''])
def link(k,title):return '<a href="'+links[k]+'">'+title+'</a>'
def page(i,title):
 return f'<section><header>Квартира 26　 /　 Свет и интерьер<span>Версия 16　 ·　 0{i} / 05</span></header><h1>{title}</h1>'
end='<footer>Бендеры　 /　 Archicad 29<span>Эскиз　 ·　 23 декабря 2026</span></footer></section>'
def pic(img,title,body):
 return f'<figure><img src="views/{img}.png"><h3>{title}</h3><p>{body}</p></figure>'
out="""<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Квартира 26 · Вечерний свет</title>
<style>
@page{size:297mm 210mm;margin:0}*{box-sizing:border-box}body{margin:0;background:#dadcd8;color:#233b36;font:16px/1.4 Arial,sans-serif}
section{margin:18px auto;width:297mm;height:209.7mm;padding:10mm 12mm;background:#fcfaf5;position:relative;break-after:page}
header,footer{display:flex;justify-content:space-between;font-size:11px;letter-spacing:1.8px;text-transform:uppercase;border-bottom:1px solid #b1bcb6;padding-bottom:11px}
footer{border:0;border-top:1px solid #b1bcb6;position:absolute;bottom:8mm;left:12mm;right:12mm;padding:12px 0 0}h1{font:40px/1.15 Georgia;margin:19px 0;letter-spacing:-1px}
main{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}figure{margin:0}img{width:100%;height:310px;display:block;object-fit:cover}h3{font-size:18px;margin:14px 0 6px}p{margin:0 0 10px;font-size:15px}
aside{background:#e9ede6;padding:15px 20px;margin-top:13px;font-size:15px}a{color:#866130;text-decoration:underline;text-underline-offset:3px}
.grid{display:grid;grid-template-columns:1.65fr 1fr;gap:26px}table{border-collapse:collapse;font-size:14px;width:100%}th,td{padding:4px 8px;text-align:left;border-bottom:1px solid #ccd4cd}th{background:#344f47;color:white;font-weight:400}td:last-child,th:last-child{text-align:right}article{background:#eee9dd;padding:15px 20px}article h3:first-child{margin-top:0}article p{font-size:14px;margin-top:5px}.buy td{padding:14px 8px}.price{font:32px Georgia;margin:8px 0 13px}.panel{max-width:297mm;background:#1d3531;color:#fff9e9;margin:16px auto;padding:26px 35px}.panel h2{font:29px Georgia;margin:0 0 10px}.row{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0 16px}button{cursor:pointer;border:1px solid #91a695;border-radius:20px;padding:8px 12px;background:transparent;color:inherit;font-size:14px}button.active{background:#f4c892;color:#1d3531;border-color:#f4c892}
.stat{display:grid;grid-template-columns:1fr 1fr;gap:8px 36px}.stat div{font-size:14px;background:linear-gradient(to right,#385850 var(--pct),#243f39 var(--pct));padding:6px}.stat span{float:right;color:#ffdfa2}.panel p{color:#cad8d0;font-size:14px}.manual{margin-top:18px;color:#f3cf96}
@media print{section{margin:0}.panel{display:none}}@media screen and (max-width:950px){section{width:100%;height:auto;padding:18px}.panel{padding:18px}main,.grid,.stat{display:block}footer{position:static;margin-top:20px}header,footer{gap:15px;font-size:10px}figure{margin:18px 0}h1{font-size:29px}img{height:auto}td,th,.buy td{font-size:12px;padding:6px 3px}.stat div{margin:4px 0}}
</style><body><div class="panel"><h2>Как меняется свет в квартире</h2><p>Выберите режим. Проценты показывают заданный поток каждой группы. Нулевые группы скрыты.</p><div class="row"></div><div class="stat"></div><div class="manual"></div></div>"""
out+=page(1,'Мягкий свет у стола и дивана')+'<main>'
out+=pic('meal','За ужином','Стол на троих. Два спота К10 направлены к окну и к свободному торцу. В сцене «Ужин» К10 работает на 40%, линия К6 на 32%.')
out+=pic('look','С дивана','Лампа находится в стороне от экрана. В режиме «Кино» выключите её касанием. Остаются свет под тумбой ТВ и ориентиры у пола.')
out+=pic('dining16','После 20–21 часа','При сне в 23–00 постепенно убавляйте общий свет. При готовке включайте свет клавишами K09 и K10. Для фильма лампа выключена.')
out+='</main><aside>Виды из 3D-окна показывают расположение приборов. Яркость на картинках условная. В проекте 91 позиция электрики. Точки у зеркала в ванной требуют согласования.</aside>'+end
out+=page(2,'Два экрана и свет для чтения')+'<main>'
out+=pic('work16','Кабинет','Передняя линия Р2 освещает стол. За ней добавлена короткая Р10 ближе к стене. Два бортика закрывают прямой вид на диоды. Проверить с кресла на своей высоте.')
out+=pic('shelf','Поздняя работа','Включите Р10 вручную на малой яркости. На клавиатуру светит Р9. Для бумаг и мелкого текста выбирайте «Работа». Экран справа остаётся вертикальным.')
out+=pic('bedside','Спальня','Одна съёмная лампа на книге. Для короткого чтения включается только ближний подвес на малой яркости и нижний свет. Для долгого чтения добавляется общий свет.')
out+='</main><aside>Лампу на клипсе можно перенести на диван. Если второй человек уже спит, выключите подвес и направьте свет на страницу. Перед сном уберите книгу вместе с лампой.</aside>'+end
out+=page(3,'Найти ключи, бельё и дорогу ночью')+'<main>'
out+=pic('hooks','Прихожая','Под верхней полкой у крючков светит П9. Для подсветки книг и наград сохраняется отдельная клавиша H11. Если датчик реагирует на проход, оставьте ручное включение.')
out+=pic('linen','Постирочная','П10 под полкой на высоте 1380 мм. Вид со снятыми фасадами. Проверить, видит ли датчик руку при открывании и гаснет ли после закрытия. Для сортировки включить П2.')
out+=pic('wash','Ночью','Режим «Сон» гасит все источники в модели. Режим «Ночь» показывает путь до санузла. Автономные приборы выключаются отдельно. Для балкона можно взять лампу со стола.')
out+='</main><aside><b>Ванная и уборная.</b> Сохранены боковой свет зеркала и нижние ориентиры. Ночью задано 3% потолочного света в обеих комнатах. Если драйвер мерцает, подобрать устойчивый минимум при наладке. Новых электрических точек в мокрых зонах нет.</aside>'+end
out+=page(4,'Что купить в Молдове')+'<div class="grid"><div><table class="buy"><tr><th>Модель и продавец</th><th>Шт.</th><th>За шт., MDL</th><th>Всего, MDL</th></tr>'
for a,b,c,d,e in [('lille','Konstsmide Lille mini · IVO',1,'1 826,98','1 826,98'),('y40','Yeelight A40 · Maximum',3,'439','1 317'),('varta','Varta Book Light · Xstyle',1,'225','225')]:
 out+=f'<tr><td>{link(a,b)}</td><td>{c}</td><td>{d}</td><td>{e}</td></tr>'
out+='</table><h3>Пять приборов без доставки</h3><div class="price">3 368,98 MDL</div><p>Цены на страницах продавцов при проверке. Доставка в Бендеры и остаток трёх одинаковых планок требуют уточнения. Монтаж, бортики и диммеры в сумму не входят.</p>'
out+='<h3>С чего начать</h3><p>Сначала взять одну планку и клипсу за 664 MDL. Примерить планку в трёх местах, проверить свет из кресла, срабатывание датчика и доступ для зарядки. Две остальные покупать после примерки.</p>'
out+='<h3>При заказе стационарного света</h3><p>Запросить файлы IES или LDT, совместимый драйвер и испытание на малой яркости. Для зеркал и кухни ориентир по цветопередаче Ra ≥ 90. Согласовать крепление и доступ к драйверам до закрытия потолка.</p></div>'
out+='<article><h3>Лампа на столе</h3><p>'+link('spec','Konstsmide 7835-330')+'. Песочная, высота 200 мм, свет 2200 или 2700 К, 10–100 лм. Для ужина начать с 2700 К и трети яркости.</p><h3>Три планки</h3><p>'+link('yspec','Yeelight Closet Light')+'. В карточке Maximum указаны и 2700, и 3300 К. Выбирать по маркировке на упаковке. Для эскиза принято 2700 К и 90 лм. Габарит с креплением условный, 400 × 40 × 13 мм.</p><h3>Клипса</h3><p>Varta, 9 лм по данным Xstyle. Цветовая температура и форма пучка в расчёте условные. Держать запасные батарейки вне доступа питомца.</p><h3>Режим дня</h3><p>'+link('cie','Рекомендации CIE')+' поддерживают яркий день, снижение света за три часа до сна и темноту во время сна.</p></article></div>'+end
out+=page(5,'Сколько света попадает на поверхность')+'<div class="grid"><div><table><tr><th>Участок</th><th>Режим</th><th>Ср., лк</th><th>Мин., лк</th></tr>'
for r in est:
 i=r['i'];out+=f"<tr><td>{r['name']}</td><td>{names[i]}</td><td>{round(r['mean'][i])}</td><td>{round(r['low'][i])}</td></tr>"
out+='</table></div><article><h3>Метод</h3><p>Предварительная оценка прямого света на сетке 9 × 9 точек для каждого участка. На полу ванной исключены точки под корзиной. Для зеркала расчёт вертикальный. Мебель упрощена до прямоугольных объёмов. Полка рассчитана при открытых дверцах.</p><p>Коэффициент запаса учтён множителем 0,8. Дневной свет, отражения и реальные кривые силы света не учтены. Погрешность особенно велика вблизи ламп и за экранами.</p><h3>Что проверить люксметром</h3><p>На месте измерить центр и края рабочей зоны, клавиатуру, страницу и лицо у зеркала. Для ночного режима пройти маршрут и проверить самые тёмные места. Проверить отражения в ТВ и обоих мониторах.</p><h3>Границы проверки</h3><p>Это ориентиры отдельных поверхностей. Соответствие нормам, мерцание, блики и воздействие на сон этим расчётом не подтверждаются.</p></article></div>'+end
out+='<script>const modes='+json.dumps(names,ensure_ascii=False)+', groups='+json.dumps(lines,ensure_ascii=False)+''';
function show(i){document.querySelectorAll('button').forEach((b,j)=>b.classList.toggle('active',j===i));let a=groups.filter(r=>r[i+4]>0),m=a.filter(r=>r[3]=='Автономно');document.querySelector('.stat').innerHTML=a.map(r=>'<div style="--pct:'+r[4+i]+'%"><span>'+r[4+i]+'%</span>'+r[0]+' · '+r[1]+'</div>').join('')||'Все источники в модели выключены.';document.querySelector('.manual').textContent=m.length?'Включить отдельно в квартире — '+m.map(r=>r[0]+' '+r[2]).join(', ')+'.':'Проверьте, что автономные лампы выключены.'}
modes.forEach((s,i)=>{let b=document.createElement('button');b.textContent=s;b.onclick=()=>show(i);document.querySelector('.row').append(b)});show(2)</script></body></html>'''
(R/'light.html').write_text(out)

import base64,re
def embed(m):
 return 'src="data:image/png;base64,'+base64.b64encode((R/m[1]).read_bytes()).decode()+'"'
(R/'light.html').write_text(re.sub('src="(views/[a-z0-9]+[.]png)"',embed,out))
