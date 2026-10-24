"""Numbered survey kit based on the frozen EXISTING variant, not proposed walls."""
from pathlib import Path
import json,math,csv,html
from shapely.geometry import Polygon,LineString
ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).parent;OUT=ROOT/'viewer/public/measurements';OUT.mkdir(exist_ok=True)
src=json.loads((ROOT/'viewer/public/assets/existing.json').read_text());rooms=src['rooms']+[{'id':'balcony','name':'Балкон','polygon':src['balcony'][0]['outer']}]
rows=[];sheets=[];counter=0;diagonal=0
esc=lambda s:html.escape(str(s),quote=True)
def row(id,room,name,kind,extra=''):
 r=dict(id=id,room=room,name=name,kind=kind,extra=extra,value='');rows.append(r);return r
def text(x,y,s,size=.13,color='#244e45',anchor='middle'):
 return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}" stroke="white" stroke-width=".025" paint-order="stroke">{esc(s)}</text>'
def svg_room(room,number):
 global counter,diagonal
 pts=[tuple(p) for p in room['polygon']]
 if pts[-1]==pts[0]:pts.pop()
 poly=Polygon(pts);sign=1 if sum(pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts)))>0 else -1
 body=[f'<polygon points="'+ ' '.join(f'{x},{y}' for x,y in pts)+'" fill="#fafaf5" stroke="#bfc8c2" stroke-width=".12"/>'];owned=[]
 for i,a in enumerate(pts):
  b=pts[(i+1)%len(pts)];dx,dy=b[0]-a[0],b[1]-a[1];length=math.hypot(dx,dy);ux,uy=dx/length,dy/length;nx,ny=-uy*sign,ux*sign
  counter+=1;code=f'С{counter:02}';row(code,room['name'],f'Вся сторона У{i+1} → У{(i+1)%len(pts)+1}, включая проёмы','сторона');owned.append(code)
  segments=[]
  for o in src['openings']:
   ts=[];dist=[]
   for q in [o['a'],o['b']]:ts.append((q[0]-a[0])*ux+(q[1]-a[1])*uy);dist.append(abs((q[0]-a[0])*nx+(q[1]-a[1])*ny))
   lo,hi=sorted(ts)
   if max(dist)<.315 and lo>-.015 and hi<length+.015 and hi-lo>.15:segments.append((max(0,lo),min(length,hi),o['mark']))
  segments.sort();cuts=[(0,'угол')]
  for lo,hi,mark in segments:cuts.extend([(lo,mark+' начало'),(hi,mark+' конец')])
  cuts.append((length,'угол'));cuts=sorted(cuts)
  for lo,hi,mark in segments:
   x1,y1=a[0]+ux*lo,a[1]+uy*lo;x2,y2=a[0]+ux*hi,a[1]+uy*hi
   body.append(f'<path d="M{x1},{y1}L{x2},{y2}" stroke="white" stroke-width=".16"/><path d="M{x1},{y1}L{x2},{y2}" stroke="#bc782a" stroke-width=".035"/>');body.append(text((x1+x2)/2+nx*.12,(y1+y2)/2+ny*.12,mark,.11,'#a76514'))
  if segments:
   for j,((lo,lname),(hi,hname)) in enumerate(zip(cuts,cuts[1:]),1):
    mark=next((m for l,h,m in segments if abs(l-lo)<.01 and abs(h-hi)<.01),None)
    desc=f'{code}, участок {j}: '+(f'ширина {mark} на этой стороне' if mark else f'{lname} → {hname}')+(' (если край проёма в углу — запишите 0)' if hi-lo<.005 else '')
    sub=f'{code}.{j}';row(sub,room['name'],desc,'цепочка');owned.append(sub)
    p=(a[0]+ux*(lo+hi)/2+nx*.32,a[1]+uy*(lo+hi)/2+ny*.32)
    body.append(text(*p,str(j),.12,'#a76514'))
    for t in [lo,hi]:
     xx,yy=a[0]+ux*t,a[1]+uy*t;body.append(f'<path d="M{xx+nx*.08},{yy+ny*.08}l{nx*.4},{ny*.4}" stroke="#c19761" stroke-width=".008"/>')
  # The full-side arrow always runs corner to corner; the inner numbers are chain positions.
  aa=(a[0]-nx*.28,a[1]-ny*.28);bb=(b[0]-nx*.28,b[1]-ny*.28)
  body.append(f'<path d="M{aa[0]},{aa[1]}L{bb[0]},{bb[1]}" stroke="#2f7167" stroke-width=".012" marker-start="url(#arrow)" marker-end="url(#arrow)"/>');body.append(text((aa[0]+bb[0])/2-nx*.1,(aa[1]+bb[1])/2-ny*.1,code,.16))
 for i,(x,y) in enumerate(pts):
  cx,cy=poly.centroid.x,poly.centroid.y;v=math.hypot(x-cx,y-cy);body.append(f'<circle cx="{x}" cy="{y}" r=".025" fill="#ae4842"/>');body.append(text(x+(x-cx)/(v or 1)*.15,y+(y-cy)/(v or 1)*.15,f'У{i+1}',.10,'#ae4842'))
 candidates=[]
 for i in range(len(pts)):
  for j in range(i+2,len(pts)):
   if i==0 and j==len(pts)-1:continue
   line=LineString([pts[i],pts[j]])
   if poly.buffer(.001).covers(line):candidates.append((line.length,i,j))
 candidates.sort(reverse=True);chosen=[]
 for _,i,j in candidates:
  if len(chosen)==2:break
  if chosen and (i==chosen[0][0] or j==chosen[0][1]):continue
  chosen.append((i,j))
 for i,j in chosen:
  diagonal+=1;code=f'ДГ{diagonal:02}';row(code,room['name'],f'Диагональ У{i+1} → У{j+1}','диагональ');owned.append(code);a,b=pts[i],pts[j]
  body.append(f'<path d="M{a[0]},{a[1]}L{b[0]},{b[1]}" stroke="#84639d" stroke-width=".012" stroke-dasharray=".07 .05"/>');body.append(text(a[0]*.65+b[0]*.35,a[1]*.65+b[1]*.35,code,.13,'#76528d'))
 for suffix,name in [('a','в центре'),('b','у окна / дальней стены'),('c','у входа')]:
  code=f'В{number}{suffix}';row(code,room['name'],'Высота пол → потолок '+name,'высота');owned.append(code)
 xs,ys=zip(*pts);x0,y0=min(xs)-.75,min(ys)-.75;w,h=max(xs)-min(xs)+1.5,max(ys)-min(ys)+1.5
 defs='<defs><marker id="arrow" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10" fill="none" stroke="#2f7167" stroke-width="1.3"/></marker></defs>'
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {h}" style="width:100%;height:100%" font-family="Arial">{defs}'+''.join(body)+'</svg>'
 (HERE/f'room-{number}.svg').write_text(svg);return dict(number=number,name=room['name'],svg=svg,rows=[r for r in rows if r['id'] in owned])
for n,r in enumerate(rooms,1):sheets.append(svg_room(r,n))
openrows=[]
for o in src['openings']:
 for suffix,name in [('Ш','Ширина видимого проёма, между откосами (не по наличникам)'),('В','Высота проёма от пола / подоконника'),('Т','Толщина стены в откосе, с отделкой; указать, если скрыта'),('Г','Глубина откоса от внутренней стены до рамы')]+([('П','Высота пола до подоконника'),('К','Толщина / выступ подоконника, подписать оба размера')] if o['kind']=='window' else []):
  openrows.append(row(o['mark']+'-'+suffix,'Проёмы',name,'проём'))
notes='''<p><b>Все значения — мм. Числа на схеме — марки, а не размеры!</b> Основа: исходное состояние БТИ, не перепланировка. Не сверяйте измерения с расчётными цифрами модели: вписывайте фактические.</p><ol><li>Начните с прихожей. На каждом листе углы обозначены У1, У2… Стороны С01… измеряйте от указанного угла до следующего по линии стены, включая проём. Измерять между поверхностями стен, выше плинтуса, на одной высоте; запишите высоту измерения.</li><li>Если на стороне есть дверь или окно, измерьте отдельно все участки 1, 2, 3… по направлению стрелки. Например: С01.1 — угол → край проёма; С01.2 — ширина проёма; С01.3 — другой край → угол. Их сумма должна примерно равняться С01. Если есть расхождение, повторите замер, а не исправляйте число.</li><li>Красные точки У… — реальные внутренние углы, включая уступы. ДГ… — прямое расстояние между указанными углами, не сумма стен. Диагонали нужны, чтобы проверить прямые углы. Не пытайтесь согласовать противоположные стены искусственно.</li><li>Высоту потолка замерьте в трёх местах. В проёмах измерьте ширину внизу/посередине/вверху и высоту слева/справа, запишите разброс. В окнах дополнительно — подоконник и откосы; толщина стены — при доступном откосе, без разборки. Балконную дверь запишите отдельно от окна.</li><li>Трубы, стояки, венткороба и газовый котёл: сфотографируйте, подпишите ближайшую С… и расстояния до двух соседних стен + пола, габариты и высоту. Не принимайте декоративную обшивку за границу канала. Ничего не переносим по результатам этого обмера автоматически.</li><li>Отметьте выступы, которых нет на схеме: комната, стена С…, отступ от начального У…, ширина × глубина × высота. Если край скрыт мебелью/наличником, напишите «скрыт», не угадывайте. Фото комнаты от двери и каждого сложного угла помогут разобрать записи.</li></ol><p><b>Как прислать:</b> «Кухня: С09 = 1540; С10 = 325; С12.1 = …; ДГ03 = …; высота В2a = …». Можно прислать фото заполненных листов. В веб-версии записи сохраняются в этом браузере; экспортируйте текст перед уходом.</p>'''
style='''*{box-sizing:border-box}body{margin:0;background:#f4f5f0;color:#263e36;font:15px/1.5 Arial}main{max-width:1000px;margin:auto;padding:20px}h1{font-size:25px}h2{font-size:23px}.card{background:white;border:1px solid #d9e1d9;border-radius:14px;padding:22px;margin:20px 0}.drawing{height:550px}table{border-collapse:collapse;width:100%}th,td{border:1px solid #ccd6cf;padding:7px;text-align:left}th{background:#edf3ed}input{width:100%;min-width:85px;padding:10px;border:1px solid #a6bbaf;border-radius:6px;font:inherit}.value{width:180px}button,a.action{display:inline-block;padding:12px 18px;border-radius:8px;border:0;background:#215b4b;color:white;font:inherit;cursor:pointer;text-decoration:none;margin:5px}.hint{color:#78613d;font-size:13px}.nav{display:flex;gap:8px;flex-wrap:wrap}.nav a{color:#215b4b}.note{width:100%;min-height:130px;font:inherit}@media(max-width:600px){main{padding:10px}.card{padding:12px}.drawing{height:450px}table{font-size:12px}th,td{padding:5px}.value{width:100px}input{padding:9px 4px}h2{font-size:19px}}@media print{@page{size:A4 portrait;margin:12mm}body{background:white;font-size:10px}main{padding:0;max-width:none}.card{border:0;padding:0;margin:0;break-before:page}h2{font-size:18px}.drawing{height:135mm}table{font-size:9px}th,td{padding:4px}tr{break-inside:avoid}thead{display:table-header-group}input{border:0;border-bottom:1px solid #aaa;border-radius:0;padding:0;height:16px;min-width:0}.web-only{display:none}.hint{font-size:10px}h1{font-size:20px}.intro{break-after:page}.value{width:30mm}.note{min-height:70mm}}'''
def table(rs):
 return '<table><thead><tr><th>Марка</th><th>Что мерить</th><th class="value">Факт, мм</th></tr></thead><tbody>'+''.join(f'<tr><td><b>{esc(r["id"])}</b></td><td>{esc(r["name"])}</td><td><input aria-label="{esc(r["id"])}" data-id="{esc(r["id"])}" inputmode="decimal" placeholder="______"></td></tr>' for r in rs)+'</tbody></table>'
overview='<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1 -10 14 13" style="width:100%;height:100%" font-family="Arial">'
for n,r in enumerate(rooms,1):
 overview+='<polygon points="'+' '.join(f'{x},{y}' for x,y in r['polygon'])+'" fill="#f3f6ef" stroke="#a0ada4" stroke-width=".08"/>'
 pp=Polygon(r['polygon']).representative_point();overview+=text(pp.x,pp.y,str(n)+'. '+r['name'],.17)
overview+='</svg>'
content='<main><section class="intro"><h1>Квартира 26 · обмерные листы · 24.10.2026</h1><div class="web-only"><a class="action" href="survey.pdf" download>Скачать PDF / офлайн</a><button id="export">Сохранить записи TXT</button><button id="copy">Копировать записи</button></div>'+notes+'<nav class="nav web-only">'+''.join(f'<a href="#room-{s["number"]}">{s["name"]}</a>' for s in sheets)+'</nav></section>'
content+='<section class="card"><h2>Ориентир: исходное состояние</h2><p>Вход сверху справа; окна и балкон внизу. Номера комнат соответствуют листам. Стены с двух сторон измеряем отдельно.</p><div class="drawing">'+overview+'</div></section>'
for s in sheets:
 content+=f'<section class="card" id="room-{s["number"]}"><h2>{s["number"]}. {s["name"]}</h2><p class="hint">Зелёная С… — вся сторона; оранжевые цифры — участки этой стороны. Красные У… — углы. Размеры не заданы: заполняем по факту. Схема не в масштабе.</p><div class="drawing">{s["svg"]}</div>'+table(s['rows'])+'</section>'
content+='<section class="card"><h2>Окна, двери и толщина стен</h2><p>Марки Д…, П…, ОК… сохранены из исходного проекта. Записывайте диапазон, если размер разный по высоте. П1 / П2 — открытые проходы. Глубина откоса не равна полной толщине стены.</p>'+table(openrows)+'</section><section class="card"><h2>Дополнительные заметки</h2><p>Высота измерения стен от пола: ______ мм. Дата: ______. Прибор: ______. Отделка / стяжка / потолок: ______.</p><textarea class="note" data-id="notes" aria-label="Заметки"></textarea></section></main>'
script='''<script>const key='kv26-survey-20261024';let saved={};try{saved=JSON.parse(localStorage.getItem(key)||'{}')}catch{}for(const input of document.querySelectorAll('[data-id]')){input.value=saved[input.dataset.id]||'';input.addEventListener('input',()=>{saved[input.dataset.id]=input.value;try{localStorage.setItem(key,JSON.stringify(saved))}catch{}})}function output(){return 'Квартира 26 · обмер 24.10.2026 · мм\\n'+Array.from(document.querySelectorAll('[data-id]')).filter(i=>i.value.trim()).map(i=>i.dataset.id+' = '+i.value).join('\\n')}document.getElementById('export').onclick=()=>{const a=document.createElement('a'),url=URL.createObjectURL(new Blob([output()],{type:'text/plain;charset=utf-8'}));a.href=url;a.download='kv26-measurements.txt';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};document.getElementById('copy').onclick=async e=>{try{await navigator.clipboard.writeText(output());e.target.textContent='Скопировано'}catch{e.target.textContent='Используйте «Сохранить TXT»'}};</script>'''
page='<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Обмер квартиры 26</title><style>'+style+'</style></head><body>'+content+script+'</body></html>'
(HERE/'index.html').write_text(page);(OUT/'index.html').write_text(page);(HERE/'register.json').write_text(json.dumps({'source':'existing.json — исходное состояние','rooms':[{k:v for k,v in s.items() if k!='svg'} for s in sheets],'points':rows},ensure_ascii=False,indent=2))
with (HERE/'register.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,delimiter=';',lineterminator='\n');w.writerow(['Марка','Помещение','Что мерить','Факт, мм']);w.writerows([r['id'],r['room'],r['name'],''] for r in rows)
print(f'{counter} sides, {diagonal} diagonals, {len(rows)} entries; 8 room sheets')
