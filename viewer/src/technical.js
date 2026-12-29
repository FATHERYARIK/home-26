import './technical.css'
const $=id=>document.getElementById(id)
const fmt=n=>Number(n).toLocaleString('ru-RU',{maximumFractionDigits:3,useGrouping:false})
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const size=ns=>ns.map(fmt).join(' × ')+' мм'
const coords=([x,y])=>'X '+fmt(x)+' · Y '+fmt(y)+' мм'
const xy=([x,y])=>x+','+(-y)
const polygon=(pts,style)=>'<polygon points="'+pts.map(xy).join(' ')+'" '+style+'/>'
const project=ps=>ps.map(([x,y])=>[1000*x,1000*y])
const line=(a,b,attr='')=>'<line x1="'+a[0]+'" y1="'+(-a[1])+'" x2="'+b[0]+'" y2="'+(-b[1])+'" '+attr+'/>'
const txt=(p,value,s,other='')=>'<text x="'+p[0]+'" y="'+(-p[1])+'" font-size="'+s+'" text-anchor="middle" dominant-baseline="central" '+other+'>'+esc(value)+'</text>'
const center=(a,b)=>[(a[0]+b[0])/2,(a[1]+b[1])/2]
const loc=([x,y,u,v])=>[[x,y],[x,v],[u,v],[u,y]]
const bounds=ps=>[Math.min(...ps.map(p=>p[0])),Math.min(...ps.map(p=>p[1])),Math.max(...ps.map(p=>p[0])),Math.max(...ps.map(p=>p[1]))]
const sections={
 dims:['Размеры','Размеры в миллиметрах. Выберите цепочку на плане или в списке. Ноль высот — верх стяжки.'],
 openings:['Проёмы и высоты','Ширина × высота проёма. У окон указана высота низа от пола.'],
 walls:['Стены','Размер по опорной линии. Для отделки сверяйтесь с внутренними размерами на первом листе.'],
 furniture:['Мебель и техника','Габариты модели по осям X × Y × высота, включая выступающие части.'],
 heat:['Тёплый пол','Эскиз зон обогрева. Штриховка — исключения. F4 объединяет холл и постирочную. Раскладка петель и шаг труб не заданы.'],
 power:['Электрика','Центры от чистого пола. Оранжевые точки требуют согласования. Есть блоки на одной вертикали.'],
 light:['Освещение','Светильники, места управления и доля потока для каждого сценария.'],
 lux:['Освещённость','Расчёт прямого света в люксах. Без дневного света и отражений.'],
 water:['Вода и стоки','Узлы водоснабжения и отвода воды. Трассы и высоты скрытых вводов не заданы.'],
 leak:['Контроль протечек','Предварительные места датчиков.'],
 air:['Вентиляция и климат','Вытяжка, котёл и кондиционер. Показаны ориентиры для согласования.'],
 signal:['Питание и связь','Узлы питания и слаботочной сети. Точки подключений — на листе «Электрика».'],
 check:['Проверки на объекте','Открытые вопросы для специалистов перед монтажом.'],
 survey:['Исходные обмеры','Архив до перепланировки. Снятая Д4 и старая перегородка сохранены только в списке.']
}
const letters={heat:'F',water:'W',leak:'L',air:'V',signal:'E',check:'X'}
const roomTags={K:33,O:34,B:35,H:32,C:36,W:37,A:38,L:39}
const serviceRooms={F:[35,34,33,32,37,38,33],W:[33,33,36,38,38,37,37,33],V:[33,33,33,37,38,35,36,34],L:[33,33,33,36,38,38,37,37],E:[32,32,32,34,34,33,35,33,36,32],X:[33,33,33,37,38,36,32,35]}
function surveyRoom(group){
 if(group==='Высоты')return 0
 if(group==='Коридор')return 36
 if(group.startsWith('Д'))return {'Д1':32,'Д2':37,'Д3':38,'Д4':33,'Д5':35,'Д6':35}[group]
 if(group.startsWith('ОК'))return [0,35,35,34,33][+group.slice(2)]
 const n=+group.slice(1)
 return n>=35?38:n>=31?37:n>=23?35:n>=19?34:n>=9?33:32
}
function dataRows(sheet,t,data,names){
 const rows=[]
 const add=(id,room,title,value,detail='',geometry={})=>rows.push({id:String(id),room,title,value,detail,...geometry})
 if(sheet==='dims'){
  for(const [n,r,name,points,pos,values]of t.chains){
   const note=({13:'Прямой замер отсутствует.',23:'Принято по цепочке у двери. Надпись 1180 мм неоднозначна.',29:'Скос правой стены согласует восемь длин. Углы расчётные.',44:'390 мм уже включают выступ 75 мм.',45:'Ширина Д5 расчётная.'})[n]
   add('Р'+n,r,name,values.map(fmt).join(' + ')+' мм',[names[r],note].filter(Boolean).join(' · '),{points,pos,values})
  }
 }else if(sheet==='openings'){
  for(const [c,r,name,a,b,w,h,sill,note]of t.openings)add(c,r,name,size([w,h]),(sill?'Низ '+fmt(sill)+' мм · ':'')+note,{points:[a,b],pin:center(a,b)})
  for(const [i,[name,h]]of t.levels.entries())add('Н'+(i+1),0,name,fmt(h)+' мм')
 }else if(sheet==='walls'){
  for(const [i,a,b,u,v,h,l]of t.walls)add('С'+i,0,'Стена '+i,fmt(l)+' мм · '+fmt(u)+(u===v?'':' → '+fmt(v))+' мм','Длина · толщина. Высота '+fmt(h)+' мм. '+coords(a)+' → '+coords(b),{points:[a,b],pin:center(a,b)})
 }else if(sheet==='furniture'){
  for(const [i,[room,name,[x,y,z,u,v,h]]]of t.items.entries())add('М'+(i+1),room,name,size([u-x,v-y,h-z]),names[room]+' · низ '+fmt(z)+' мм · верх '+fmt(h)+' мм. '+coords([x,y]),{points:loc([x,y,u,v]),pin:center([x,y],[u,v])})
 }else if(sheet==='power'){
  for(const [code,place,title,block,state,x,y,h,side,w,d,light,note]of t.points)add(code,roomTags[code[0]],title,block+' · '+fmt(h)+' мм',[place,state,coords([x,y]),side,size([w,d]),light,note].filter(Boolean).join(' · '),{pin:[+x,+y],warn:state==='Согласовать',href:'#view=plan&point='+code,link:'На электроплане'})
 }else if(sheet==='light'){
  for(const [code,name,keys,panel,...values]of t.controls){
   const fixtures=data.lights.filter(a=>a[5]===code)
   const pins=fixtures.map(a=>a[1].slice(0,2))
   const positions=fixtures.map(a=>coords(a[1])+' · Z '+fmt(a[1][2])+' мм').join(' / ')
   add(code,+fixtures[0][0],name,keys+' · '+panel,positions+' · '+data.modes.map((m,i)=>m+' '+values[i]+'%').join(' / '),{pins,pin:pins[0]})
  }
 }else if(sheet==='lux'){
  for(const [i,[title,mode,avg,min,max]]of t.lux.entries()){
   const [a,b]=t.grids[i]
   add('Л'+(i+1),[33,33,33,33,33,33,33,34,34,35,35,35,32,32,36,36,38,38,37][i],title,avg+' лк · '+mode,'Минимум '+min+' лк · максимум '+max+' лк · '+coords(a)+' → '+coords(b)+' · Z '+a[2]+'…'+b[2]+' мм',{pin:center(a,b),points:loc([a[0],a[1],b[0],b[1]])})
  }
 }else if(sheet==='survey'){
  for(const [group,code,name,n,approx,status]of t.survey)add(code,surveyRoom(group),group+' · '+name,n==null?'Нет значения':(approx?'≈ ':'')+fmt(n)+' мм',status,{warn:n==null||approx})
 }else{
  for(const [code,x,y,u,v,title,note,state]of t.service){
   if(letters[sheet]!==code[0])continue
   const room=serviceRooms[code[0]][Number(code.slice(1))-1]
   const zone=t.heat[code],therm=zone&&t.points.find(r=>r[0]===title.split(' ').at(-1))
   const value=zone?fmt(zone[0])+' м² · регулятор '+fmt(therm[7])+' мм':state+' · '+coords([x,y])
   const go=code==='F7'||code==='V2'?['#view=model&room=33&angle=collector','Коллектор в 3D']:therm?['#view=plan&point='+therm[0],'Регулятор '+therm[0]]:code==='V6'?['#view=model&room=35&angle=climate','Кондиционер в 3D']:null
   add(code,room,code==='F7'?'Коллектор под котлом':title,value,(zone?coords([x,y])+' · ':'')+note,{pin:[x,y],label:[u,v],href:go?.[0],link:go?.[1]})
  }
  rows.sort((a,b)=>+a.id.slice(1)-Number(b.id.slice(1)))
 }
 return rows
}

function dimension(r,chosen){
 const [a,...rest]=r.points,b=rest.at(-1)
 const len=r.values.reduce((s,x)=>s+x,0)
 const dx=(b[0]-a[0])/len,dy=r.id==='Р54'?0:(b[1]-a[1])/len
 const at=(v,h=0)=>[r.pos[0]+dx*v-dy*h,r.pos[1]+dy*v+dx*h]
 const col=chosen?'#c44e1a':'#245e56'
 const angle=-Math.atan2(dy,dx)*180/Math.PI
 let s=line(at(-38),at(len+38))+'<line stroke="transparent" stroke-width="150" x1="'+r.pos[0]+'" y1="'+(-r.pos[1])+'" x2="'+at(len)[0]+'" y2="'+(-at(len)[1])+'"/>'
 let v=0
 for(const [i,p]of r.points.entries()){
  if(i)v+=r.values[i-1]
  s+=line(p,at(v),'opacity=".48"')+line(at(v-36,-36),at(v+36,36),'stroke-width="16"')
  if(!i)continue
  const length=r.values[i-1], m=at(v-length/2,0)
  const tilt=angle<=-100?angle+180:angle>=100?angle-180:angle
  const sz=length<200?94:length<400?113:150
  s+=txt(m,fmt(length),sz,'fill="'+col+'" stroke="#fffdf9" stroke-width="32" paint-order="stroke" transform="rotate('+tilt+' '+xy(m)+')"')
 }
 return '<g data-code="'+r.id+'" stroke="'+col+'" stroke-width="'+(chosen?16:8)+'">'+s+'</g>'
}
function draw(sheet,t,data,rows,picked){
 const hot='#bc4c20',green='#215348'
 const background=['heat','water','leak','signal','air','check','power','light','furniture','lux'].includes(sheet)
 let s='<defs><pattern id="hatch" width="75" height="75" patternUnits="userSpaceOnUse" patternTransform="rotate(40)"><path d="M0 0V75" stroke="#aaa99b" stroke-width="17"/></pattern></defs>'
 const plate=(ps,color)=>polygon(project(ps),'fill="'+color+'"')
 s+=Object.values(data.rooms).map(([ps])=>plate(ps,'#fffefa')).join('')
 if(sheet==='heat'){
  s+=t.exclude.map(b=>polygon(loc(b),'fill="url(#hatch)" opacity=".7"')).join('')
  for(const [k,[,regions]] of Object.entries(t.heat))for(const rings of regions){
   const path=rings.map(ps=>'M'+ps.map(xy).join('L')+'Z').join(' ')
   s+='<path data-code="'+k+'" fill-rule="evenodd" stroke="#c1743c" stroke-width="13" fill="'+(picked===k?'#ed9559':'#f9d7ae')+'" d="'+path+'"/>'
  }
 }
 if(background)s+=data.furniture.map(ps=>polygon(project(ps),'fill="#bdcabd" fill-opacity=".24" stroke="#a5afa7" stroke-width="9"')).join('')
 s+=data.walls.map(ps=>plate(ps,'#46564f')).join('')
 for(const [cut,sash]of data.windows){
   s+=polygon(loc(cut),'fill="#fffdf9" stroke="#65909a" stroke-width="16"')
   s+=polygon(loc(sash),'fill="#a6c9cf" stroke="#65909a" stroke-width="15"')
 }
 if(['openings','furniture','walls'].includes(sheet)){
   for(const [x,y,u,sign] of [[5388,5805,6032,-1],[7702,5805,6938,1],[4352,4530,3413,1],[4152,-315,3098,-1],[6892,4300,6148,1]]){
     const radius=Math.abs(u-x),to=[x,y+(u-x)*sign]
     s+=line([x,y],to,'stroke="#84948e" stroke-width="24"')+'<path d="M'+xy([u,y])+' A'+radius+' '+radius+' 0 0 '+(sign===1?0:1)+' '+xy(to)+'" fill="none" stroke="#84948e" stroke-width="10"/>'
   }
 }
 const used=[]
 const pin=(r,p,sel,override)=>{
   const [x,y]=p, label=override||r.id
   const large=!!letters[sheet],w=Math.max(190,label.length*(large?140:91)+(large?152:84)),h=large?310:216
   let q=r.label||[x,y]
   const collides=([a,b])=>used.some(([u,v,k])=>Math.abs(a-u)<(k+w)/2+38&&Math.abs(b-v)<235)
   if(collides(q))for(let j=1;j<150;j++){
     const radius=Math.ceil(j/10)*265,angle=j*2.39996
     const a=[x+radius*Math.cos(angle),y+radius*Math.sin(angle)]
     if(a[1]>-1900&&a[1]<9150&&!collides(a)){q=a;break}
   }
   used.push([...q,w])
   const color=sel?hot:r.warn?'#984412':green
   const [u,v]=q
   return '<g data-code="'+esc(r.id)+'" fill="'+color+'">'+line(p,q,'stroke="'+color+'" stroke-width="14"')+'<circle cx="'+x+'" cy="'+(-y)+'" r="42"/><rect x="'+(u-w/2)+'" y="'+(-v-h/2)+'" width="'+w+'" height="'+h+'" rx="54" stroke="white" stroke-width="10"/>'+txt(q,label,large?207:142,'fill="white"')+'</g>'
 }
 if(sheet==='survey'){
   s+=txt([5700,5050],'Контур после перепланировки',170,'fill="'+green+'"')
 }
 for(const r of [...rows].sort((a,b)=>Number(a.id===picked)-Number(b.id===picked))){
   const sel=r.id===picked
   if(sheet==='dims'){s+=dimension(r,sel);continue}
   if(r.points){
    if(r.points.length===2)s+=line(...r.points,'stroke="'+(sel?hot:'#438778')+'" stroke-width="'+(sel?66:29)+'"')
    else if(sel||sheet==='lux')s+=polygon(r.points,'fill="#ec915b" fill-opacity=".28" stroke="'+hot+'" stroke-width="18"')
   }
   if(r.pin)for(const p of r.pins||[r.pin])s+=pin(r,p,sel)
 }
 return s
}

export function technical(data,list,sync){
 const board=$('blueprint'),filter=$('place'),select=$('sheet'),input=$('findItem')
 const names=Object.fromEntries(list.map(([k,v])=>[k,v]))
 Object.entries(sections).forEach(([k,[name]],i)=>select.add(new Option(String(i+1).padStart(2,'0')+'   '+name,k)))
 list.forEach(([k,v])=>filter.add(new Option(v,k)))
 let t,loading,sheet='dims',room=0,picked='',rows=[],frame=[],viewport=[]
 const clip=([x,y,u,v],pad)=>[x-pad,-v-pad,u-x+pad*2,v-y+pad*2]
 const whole=[-900,-9750,14000,12150]
 function setFrame(a){viewport=a;board.setAttribute('viewBox',a.join(' '))}
 function zoom(by,x,y){
  const [a,b,w,h]=viewport
  if(!w)return
  const z=Math.max(450/w,Math.min(28000/w,by))
  x??=a+w/2;y??=b+h/2
  setFrame([x+(a-x)*z,y+(b-y)*z,w*z,h*z])
 }
 function world(x,y){return new DOMPoint(x,y).matrixTransform(board.getScreenCTM().inverse())}
 const down=new Map()
 let dragged=false,hit=''
 board.onwheel=e=>{
   e.preventDefault()
   const p=world(e.clientX,e.clientY)
   zoom(e.deltaY>0?1.16:.86,p.x,p.y)
 }
 board.onpointerdown=e=>{
   if(!down.size){dragged=false;hit=e.target.closest('[data-code]')?.dataset.code}
   board.setPointerCapture(e.pointerId)
   down.set(e.pointerId,[e.clientX,e.clientY])
 }
 board.onpointermove=e=>{
  if(!down.has(e.pointerId))return
  const [x,y]=down.get(e.pointerId)
  if(!dragged&&Math.hypot(e.clientX-x,e.clientY-y)<4)return
  dragged=true
  const other=[...down].find(([k])=>k!==e.pointerId)?.[1]
  if(other){
    const [u,v]=other,p=world(u,v)
    zoom(Math.hypot(x-u,y-v)/Math.max(1,Math.hypot(e.clientX-u,e.clientY-v)),p.x,p.y)
  }else{
    const a=world(x,y),b=world(e.clientX,e.clientY)
    setFrame([viewport[0]+a.x-b.x,viewport[1]+a.y-b.y,...viewport.slice(2)])
  }
  down.set(e.pointerId,[e.clientX,e.clientY])
 }
 board.onpointercancel=e=>{dragged=true;down.delete(e.pointerId)}
 board.onpointerup=e=>{
  if(!down.delete(e.pointerId)||dragged||!hit)return
  if(rows.some(r=>r.id===hit))choose(hit)
  else if(sheet==='heat'){room=0;filter.value='0';picked=hit;render();sync()}
 }
 $('bigger').onclick=()=>zoom(.72)
 $('smaller').onclick=()=>zoom(1.4)
 $('fit').onclick=()=>setFrame(frame)
 function choose(code){
  picked=picked===code?'':code
  display()
  const item=rows.find(r=>r.id===picked)
  if(item?.values)setFrame(clip(bounds([...item.points,item.pos]),610))
  else if(!item)setFrame(frame)
  sync()
 }
 function display(){
  const r=rows.find(r=>r.id===picked)
  board.innerHTML=draw(sheet,t,data,rows,picked)
  $('focusItem').hidden=!r
  if(r)$('focusItem').innerHTML='<button id="closeRec" aria-label="Снять выделение">×</button><b>'+esc(r.id+' · '+r.title)+'</b><strong>'+esc(r.value)+'</strong><p>'+esc(r.detail)+'</p>'+(r.href?'<a href="'+esc(r.href)+'">'+esc(r.link)+' ↗</a>':'')
  if(r)$('closeRec').onclick=()=>choose(picked)
  $('records').querySelectorAll('button').forEach(el=>el.setAttribute('aria-pressed',String(el.dataset.code===picked)))
  if(r&&r.pin){
    const [x,y]=r.pin
    const [a,b,w,h]=viewport
    if(x<a||x>a+w||-y<b||-y>b+h)setFrame(frame)
  }
 }
 function render(){
  if(!t||$('tech').hidden)return
  const choices=dataRows(sheet,t,data,names)
  const ps=room?project(data.rooms[room][0]):null
  const [x,y,u,v]=ps?bounds(ps):[0,0,0,0]
  const here=r=>!room||room===r.room||sheet==='heat'&&room===36&&r.id==='F4'||sheet==='walls'&&r.points&&
     Math.max(...r.points.map(a=>a[0]))>=x-510&&Math.min(...r.points.map(a=>a[0]))<=u+510&&
     Math.max(...r.points.map(a=>a[1]))>=y-550&&Math.min(...r.points.map(a=>a[1]))<=v+550||
     !r.room&&!r.points
  const q=input.value.toLowerCase().trim()
  rows=choices.filter(r=>here(r)&&[r.title,r.id,r.value,r.detail].join(' ').toLowerCase().includes(q))
  if(!rows.some(r=>r.id===picked))picked=''
  const positions=rows.flatMap(r=>[...r.pins||[],r.pin,r.label].filter(Boolean))
  frame=room?clip(bounds([...ps,...positions]),650):whole
  setFrame(frame)
  const area=rows.reduce((sum,r)=>sum+(t.heat[r.id]?.[0]||0),0)
  const [title,note]=sections[sheet]
  $('sheetTitle').innerHTML='<h2>'+title+(sheet==='heat'&&area?' · '+fmt(area)+' м²':'')+'</h2><p>'+note+'</p>'+
   (sheet==='heat'?'<a href="#view=model&room=33&angle=collector">Открыть коллектор в 3D ↗</a>':'')
  $('matches').textContent=rows.length+' / '+choices.length
  $('records').innerHTML=rows.map(r=>'<button data-code="'+esc(r.id)+'"><em class="'+(r.warn?'warn':'')+'">'+esc(r.id)+'</em><span>'+esc(r.title)+'<small>'+esc(r.value)+'</small></span></button>').join('')||'<p>Нет позиций. Выберите всю квартиру или измените поиск.</p>'
  $('records').scrollTop=0
  display()
  const current=rows.find(r=>r.id===picked)
  if(current?.values)setFrame(clip(bounds([...current.points,current.pos]),610))
 }
 $('records').onclick=e=>{const c=e.target.closest('button')?.dataset.code;if(c)choose(c)}
 input.oninput=()=>{render();sync()}
 select.onchange=()=>{sheet=select.value;room=0;filter.value='0';picked='';input.value='';render();sync()}
 filter.onchange=()=>{room=+filter.value;picked='';input.value='';render();sync()}
 $('csv').onclick=()=>{
   const table=[['Марка','Помещение','Позиция','Значение','Примечание'],...rows.map(r=>[r.id,names[r.room],r.title,r.value,r.detail])]
   const csv=table.map(a=>a.map(v=>'"'+String(v).replaceAll('"','""')+'"').join(';')).join('\r\n')
   const a=document.createElement('a')
   a.href=URL.createObjectURL(new Blob(['\ufeff',csv],{type:'text/csv;charset=utf-8'}))
   a.download='kv26-'+sheet+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)
 }
 function printable(sheet,rows,frame,room){
  return '<article>'+'<h2>Квартира 26 · '+sections[sheet][0]+' · '+names[room]+'</h2><p>'+sections[sheet][1]+'</p>'+
   (sheet==='survey'?'':'<svg viewBox="'+frame.join(' ')+'">'+draw(sheet,t,data,rows,'')+'</svg>')+
   '<table><thead><tr><th>Марка</th><th>Позиция</th><th>Значение</th><th>Примечания</th></tr></thead><tbody>'+
   rows.map(r=>'<tr><td>'+[r.id,r.title,r.value,r.detail].map(esc).join('</td><td>')+'</td></tr>').join('')+'</tbody></table></article>'
 }
 $('paper').onclick=()=>{
  if(!t)return
  $('printout').innerHTML=printable(sheet,rows,frame,room)
  window.print()
 }
 $('book').onclick=()=>{
  if(!t)return
  $('printout').innerHTML=Object.keys(sections).map(k=>printable(k,dataRows(k,t,data,names),whole,0)).join('')
  window.print()
 }
 return {
   room:()=>room,
   read(p){
    if(p.get('view')!=='tech'){picked='';input.value='';return}
    sheet=Object.hasOwn(sections,p.get('sheet'))?p.get('sheet'):'dims'
    picked=p.get('mark')||''
    input.value=p.get('q')?.slice(0,100)||''
   },
   params(p){p.set('sheet',sheet);if(picked)p.set('mark',picked);if(input.value)p.set('q',input.value)},
   async show(id){
    room=id
    filter.value=String(room);select.value=sheet
    if(!t){
      $('sheetTitle').textContent='Загружаем чертежи…'
      try{
       loading??=fetch('/tech.json').then(r=>r.json())
       t=await loading
      }catch{
       loading=null;$('sheetTitle').textContent='Не удалось загрузить чертежи. Перезагрузите страницу.';return
      }
    }
    render();sync()
   }
 }
}
