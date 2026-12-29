import './show.css'
import {technical} from './technical.js'
const $=q=>document.querySelector(q)
const icons={
 ruler:'M2 16 16 2l6 6L8 22ZM6 12l3 3m0-6 2 2m1-5 3 3',
 print:'M6 8V3h12v5M6 17H3V8h18v9h-3M6 14h12v7H6ZM17 11h1',
 download:'M12 3v12m-5-5 5 5 5-5M3 15v5h18v-5',
 box:'M12 2 3 7v10l9 5 9-5V7ZM3 7l9 5 9-5M12 12v10M8 4l9 5',
 plan:'M3 3h18v18H3ZM10 3v6m0 4v8m0-9h5m3 0h3M3 9h3',
 image:'M3 4h18v16H3zM3 16l5-5 4 4 3-3 6 6M16 8h.5v.5H16Z',
 share:'M9 8H5v13h14V8h-4M12 14V2M8 6l4-4 4 4',
 expand:'M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6',
 sun:'M16 12a4 4 0 1 1-8 0 4 4 0 1 1 8 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5',
 plus:'M4 12h16M12 4v16',minus:'M4 12h16',reset:'M3 10a9 9 0 1 1 2 8M3 4v6h6',
 spin:'M9 5C5 5 2 8 2 12s4 6 9 6h2m-4-4 4 4-4 4M15 5c5 1 7 4 7 7 0 2-1 4-3 5',
 prev:'M15 5l-7 7 7 7',next:'M9 5l7 7-7 7',bolt:'M14 2 4 14h7l-1 8 10-12h-7Z',
 home:'M2 11 12 3l10 8M5 9v12h5v-7h4v7h5V9',
 sofa:'M5 10V6q0-2 2-2h10q2 0 2 2v4M6 14h12v-2a2 2 0 1 1 4 0v6H2v-6a2 2 0 1 1 4 0ZM5 18v2m14-2v2',
 bed:'M2 19V9m20 10v-5H2m2 0V6h16v8M8 10h2m4 0h2',
 screen:'M3 4h18v13H3ZM12 17v3m-4 0h8',door:'M5 21V3h14v18M3 21h18M14 12h1',
 bath:'M2 12h20M4 12v3q0 4 4 4h8q4 0 4-4v-3M5 12V5q2-4 5 0M7 19v2m10-2v2',
 drop:'M12 2Q5 11 5 14a7 7 0 1 0 14 0q0-3-7-12ZM9 15q0 2 2 2',
 machine:'M4 3h16v18H4ZM4 8h16M7 5.5h1M16 14a4 4 0 1 1-8 0 4 4 0 1 1 8 0',
 balcony:'M2 10h20M4 10v10h16V10M9 10v10m6 0V10M6 7V3h12v4'
}
function icon(k){return '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="'+icons[k]+'"/></svg>'}
document.querySelectorAll('[data-icon]').forEach(el=>{el.insertAdjacentHTML('afterbegin',icon(el.dataset.icon));if(el.title)el.setAttribute('aria-label',el.title)})
const list=[
 [0,'Вся квартира','home'],[33,'Кухня-гостиная','sofa',9.11,2.2],[35,'Спальня','bed',2.27,2.38],[34,'Кабинет','screen',6.12,2.28],
 [32,'Прихожая','door',10.07,6.07],[38,'Ванная','bath',7.75,6.77],[37,'Уборная','drop',5.66,6.68],
 [36,'Постирочная','machine',3.97,5.56],[39,'Балкон','balcony',3.45,-1.18]]
const shots=[
 [33,'kitchen','Кухонный гарнитур'],[33,'dining16','Обеденная зона'],[33,'tablewall','От окна к дивану'],[33,'three','Стол на троих'],[33,'sofa','Гостиная'],[33,'look','Телевизор с дивана'],[33,'lowview','У подлокотника полулёжа'],[33,'charging','Зарядка у шезлонга'],
 [35,'bed','Спальня'],[35,'climate','Кондиционер'],[35,'bedside','Изголовье'],[35,'vanity','Туалетный столик'],
 [34,'desk','Кабинет'],[34,'work16','Рабочий стол'],[34,'coffee','Кофейный уголок'],
 [32,'entry','Входная зона'],[32,'arrival','У входной двери'],[32,'keys','Ключница'],[32,'panel','Квартирный электрощит'],[32,'hall','Прихожая'],[32,'front14','Встроенные полки'],[32,'hooks','Вешалка'],
 [38,'tub','Ванная'],[38,'basket','Полотенца и бельё'],[38,'wash','Умывальник'],[38,'care','Фен и зарядная станция'],[38,'daily','Уход у раковины'],[37,'wc','Уборная'],[36,'laundry','Постирочная'],
 [39,'bal_out','Фасад'],[39,'balcony','Вид с балкона']]

const data=await fetch('/flat.json').then(r=>r.json())
let view,room,mode,shot,electric,point,entry,angle,corner,saved
const tech=technical(data,list,sync)
let flat,spin=false,loading=false,failed=false
function readLink(){
 const params=new URLSearchParams(location.hash.slice(1))
 saved=params.get('pose')
 tech.read(params)
 view=['model','plan','tour','tech'].includes(params.get('view'))?params.get('view'):'model'
 room=list.find(l=>l[0]===+params.get('room'))?.[0]||0
 mode=data.modes.indexOf(params.get('light'));if(mode<0)mode=0
 shot=Math.max(0,shots.findIndex(s=>s[1]===(params.get('photo')==='twoseats'?'three':params.get('photo'))))
 electric=params.has('point'),point=Math.max(0,data.points.findIndex(p=>p[0]===params.get('point')))
 entry=params.get('view')==='walk'
 if(entry)room=32
 angle=params.get('angle')
 corner=view==='model'&&({32:['keys','panel'],33:['boiler','collector','pair','table','tucked'],35:['climate'],38:['basket','care','daily']}[room]?.includes(angle)??false)
 if(corner)entry=angle
 if(failed&&view==='model')view='plan'
}
readLink()
window.addEventListener('hashchange',()=>{readLink();render()})
$('#minimap').innerHTML='<svg viewBox="-1 -9.6 14 12" aria-label="Ваше положение на плане">'+
  poly(data.outline,'#fffdf6')+list.slice(1).map(([id,name])=>
    poly(data.rooms[id][0],'#f7f2e8','data-jump="'+id+'" role="button" tabindex="0" aria-label="'+name+'"')).join('')+data.walls.map(p=>poly(p,'#60736b')).join('')+
  '<g id="locator"><path d="M0 0 -1.65 -2.4H1.65Z" fill="#e08e44" opacity=".5"/><circle r=".52" fill="#c85717" stroke="white" stroke-width=".15"/></g></svg>'
for(const el of document.querySelectorAll('[data-jump]')){
  el.onclick=()=>selectRoom(+el.dataset.jump)
  el.onkeydown=e=>{
    if(e.key==='Enter'||e.key===' '){e.preventDefault();el.onclick()}
  }
}
const area=id=>data.rooms[id][1].toFixed(1).replace('.',',')+' м²'
for(const [id,name,ico] of list){
  const button=document.createElement('button')
  button.innerHTML=icon(ico)+name+(id?'<small>'+area(id)+'</small>':'')
  button.dataset.room=id
  button.onclick=()=>selectRoom(id)
  $('#rooms').append(button)
  $('#room').add(new Option(name,id))
}
data.modes.forEach((m,i)=>$('#light').add(new Option(m,i)))
function selectRoom(id,fromEntrance=false){
  saved=null
  corner=false
  entry=fromEntrance
  room=id
  shot=room?shots.findIndex(s=>s[0]===room):0
  if(electric&&room){
    const match=data.points.findIndex(p=>({33:'Кухня и гостиная',36:'Коридор и стирка'}[id]||list.find(l=>l[0]===id)[1])===p[7])
    if(match>=0)point=match
  }
  render()
}
function sync(){
  const p=new URLSearchParams({view})
  if(view==='tech'?tech.room():room)p.set('room',view==='tech'?tech.room():room)
  if(corner&&view==='model')p.set('angle',angle)
  if(view==='model'&&saved)p.set('pose',saved)
  if(view==='model'&&mode)p.set('light',data.modes[mode])
  if(view==='plan'&&electric)p.set('point',data.points[point][0])
  if(view==='tech')tech.params(p)
  if(view==='tour')p.set('photo',shots[shot][1])
  history.replaceState(null,'','#'+p)
}
function stop(){spin=false;flat?.rotate(false);$('#spin').classList.remove('active')}
function popup(message){$('#toast').textContent=message;$('#toast').classList.add('show');clearTimeout(popup.timer);popup.timer=setTimeout(()=>$('#toast').classList.remove('show'),3200)}
async function load(){
  if(loading||flat)return
  loading=true
  try{
    const {makeFlat}=await import('./flat.js')
    flat=await makeFlat($('#model'),data,{stop,enter:selectRoom,home:resetView,changeRoom(id){
      saved=null;corner=false
      room=id
      shot=shots.findIndex(s=>s[0]===room)
      reflectRoom()
      sync()
    }})
    $('#load').hidden=true
    if(view==='model'){flat.show(room,mode,entry,saved);entry=false}
    $('canvas').onpointerdown=stop
  }catch(error){
    console.error(error);failed=true;view='plan';render();popup('3D недоступно в этом браузере. Открыт план квартиры.')
  }
}
for(const select of document.querySelectorAll('.angles select'))select.onchange=e=>{
  angle=e.target.value
  saved=null
  corner=!!angle
  entry=angle
  e.target.blur()
  render()
}
function reflectRoom(){
  for(const [id,name] of [[38,'bath'],[32,'entry'],[33,'meal'],[35,'bed']]){
    const tools=$('#'+name+'Tools'),select=$('#'+name+'View')
    tools.hidden=room!==id
    select.value=room===id&&corner?angle:''
    tools.querySelector('span').textContent=select.selectedOptions[0].textContent
  }
  for(const el of document.querySelectorAll('[data-jump]'))el.classList.toggle('here',+el.dataset.jump===room)
  $('#room').value=room
  $('#roomSelect span').textContent=list.find(r=>r[0]===room)[1]
  for(const el of document.querySelectorAll('[data-room]'))el.classList.toggle('active',+el.dataset.room===room)
}
function render(){
  stop()
  if(corner&&view==='model')entry=angle
  flat?.clearInput()
  for(const el of document.querySelectorAll('nav button')){
    const active=el.dataset.view===view
    el.classList.toggle('active',active)
    el.setAttribute('aria-pressed',active)
    $('#'+el.dataset.view).hidden=!active
    if(el.dataset.view==='model')el.hidden=failed
  }
  reflectRoom()
  document.body.classList.toggle('technical',view==='tech')
  $('#hint').style.color=view==='model'&&mode>1?'#eee':''
  if(view==='model'){
    $('#light').value=mode;$('#scenario').textContent=data.modes[mode]
    $('#detailTitle').textContent=room?'Внутри комнаты':'Обзор квартиры'
    $('#detail').textContent=room?'Двойной щелчок по полу ведёт к точке. На мини-карте выберите комнату. Q и E поворачивают, Shift ускоряет шаг, Esc возвращает обзор.':'Двойной щелчок по комнате для входа. Стрелки перемещают вид. Левой кнопкой вращайте, правой сдвигайте модель.'
    $('#hint').textContent=room?'Стрелки / WASD · Потяните мышью для поворота · Дважды нажмите на пол для шага':'Стрелки · Двойной щелчок для входа в комнату'
    $('#pad').hidden=$('#minimap').hidden=!room
    $('#model').classList.toggle('walking',!!room)
    $('#walk').innerHTML=room?icon('box')+'Обзор':icon('door')+'Прогулка'
    $('#walk').title=room?'Вернуться к обзору квартиры (Esc)':'Начать прогулку от входной двери'
    $('#walk').setAttribute('aria-label',$('#walk').title)
    if(flat){flat.show(room,mode,entry,saved);entry=false}else load()
  }else if(view==='tech'){
    $('#hint').textContent=''
    tech.show(room)
  }else if(view==='tour'){
    if(room&&shots[shot][0]!==room)shot=shots.findIndex(s=>s[0]===room)
    $('#hint').textContent=''
    $('#detailTitle').textContent='Галерея интерьера'
    $('#detail').textContent='Листайте стрелками или проведите по экрану, чтобы перейти к следующему виду.'
    photo()
  }else plan()
  sync()
}
function photo(){
  const [id,file,name]=shots[shot],set=shots.filter(s=>!room||s[0]===room)
  $('#photo').src='/'+file+'.webp'
  $('#photo').alt=name
  $('#caption').innerHTML=name+'<small>'+list.find(l=>l[0]===id)[1]+' · '+(set.indexOf(shots[shot])+1)+' / '+set.length+'</small>'
  for(const btn of ['prev','next'])$('#'+btn).hidden=set.length<2
  sync()
}
function slide(step){
  do{shot=(shot+step+shots.length)%shots.length}while(room&&shots[shot][0]!==room)
  photo()
}
function poly(p,color,extra=''){return '<polygon points="'+p.map(([x,y])=>x+','+(-y)).join(' ')+'" fill="'+color+'" '+extra+'/>'}
function plan(){
  $('#electric').classList.toggle('active',electric)
  $('#electric').setAttribute('aria-pressed',electric)
  $('#point').hidden=!electric
  const count=data.points.length
  $('#detailTitle').textContent=electric?'Точек '+count+' · '+data.points.filter(p=>p[3]==='Согласовать').length+' на согласование':'Обмеры и планировка'
  $('#detail').textContent=electric?'Высоты указаны от чистого пола. Оранжевым выделены позиции для согласования.':'Нажмите на помещение, затем выберите 3D-обзор или интерьеры.'
  $('#hint').textContent=electric?'':'Площадь по контурам помещений модели'
  const selected=data.points[point]
  let svg='<svg viewBox="-0.85 -9.55 13.9 11.86" xmlns="http://www.w3.org/2000/svg">'+poly(data.outline,'#fffdf6')
  for(const [id] of list.slice(1))svg+=poly(data.rooms[id][0],id===room?'#cbded1':'#fcf9f1','data-id="'+id+'"')
  for(const p of data.furniture)svg+=poly(p,'#e8dfce','pointer-events="none" stroke="#ccbfaa" stroke-width=".018"')
  for(const p of data.walls)svg+=poly(p,'#46514c')
  for(const pair of data.windows)for(const [i,[x,y,u,v]]of pair.entries()){
    svg+=poly([[x,y],[u,y],[u,v],[x,v]].map(p=>p.map(a=>a/1000)),i?'#9bc1ca':'#fffdf6','stroke="#65909a" stroke-width=".018"')
  }
  if(!electric){
    for(const [id,name,,x,y] of list.slice(1))svg+='<text x="'+x+'" y="'+(-y)+'" style="font-size:'+(id===36||id===37?.141:.19)+'px">'+name+'<tspan x="'+x+'" dy=".26">'+area(id)+'</tspan></text>'
  }else{
    for(const i of [...data.points.keys()].filter(i=>i!==point).concat(point)){
      const [,,,status,x,y]=data.points[i]
      svg+='<circle cx="'+x/1000+'" cy="'+(-y/1000)+'" r="'+(point===i?.166:.087)+'" stroke="#fff" stroke-width=".028" fill="'+(point===i?'#1565b4':status==='Согласовать'?'#cb632c':'#12745b')+'" data-point="'+i+'"/>'
    }
    const [code,title,desc,status,,,height,place]=selected
    $('#point').innerHTML='<select aria-label="Электрическая точка"></select><div>'+place+' · '+desc+' · '+height+' мм</div><button id="back">←</button> '+(point+1)+' / '+count+' <button id="forward">→</button> '+(status==='Согласовать'?'<strong>Согласовать</strong>':status)
    if(['A05','A07','A08'].includes(code)){
      const note=document.createElement('div')
      note.className='bathNote'
      note.textContent='Эскиз. Зоны, защиту и место подключения проверяет электрик.'
      $('#point').append(note)
    }
    if(code==='B15'){
      const link=document.createElement('a')
      link.href='#view=model&room=35&angle=climate'
      link.textContent='Блок на стене бокового окна в 3D'
      link.style.display='block'
      $('#point').append(link)
    }
    if(code==='H04'){
      const link=document.createElement('a')
      link.href='#view=model&room=32&angle=panel'
      link.textContent='Посмотреть щит над ключницей в 3D'
      link.style.display='block'
      $('#point').append(link)
    }
    const input=$('#point select')
    data.points.forEach(([code,title],i)=>input.add(new Option(code+' · '+title,i)))
    input.value=point
    input.onchange=()=>pick(+input.value)
    $('#back').onclick=()=>pick((point+count-1)%count)
    $('#forward').onclick=()=>pick((point+1)%count)
  }
  $('#drawing').innerHTML=svg+'</svg>'
  $('#drawing').onclick=e=>{
    if(e.target.dataset.point!=null){
      const i=+e.target.dataset.point
      // On the plan, stacked buttons, sockets and thermostats share a footprint.
      const stack=data.points.flatMap((p,j)=>p[4]===selected[4]&&p[5]===selected[5]?[j]:[])
      pick(i===point?stack[(stack.indexOf(i)+1)%stack.length]:i)
    }
    else if(e.target.dataset.id)selectRoom(+e.target.dataset.id)
  }
  sync()
}
function pick(i){
  if(room&&data.points[i][7]!==data.points[point][7]){saved=null;corner=false}
  point=i
  if(room&&data.points[i][7]!==({33:'Кухня и гостиная',36:'Коридор и стирка'}[room]||list.find(r=>r[0]===room)[1]))room=0
  render()
}
$('#walk').onclick=()=>room?selectRoom(0):selectRoom(32,true)
$('#room').onchange=e=>{selectRoom(+e.target.value);e.target.blur()}
$('#light').addEventListener('change',e=>e.target.blur())
$('#light').onchange=e=>{mode=+e.target.value;$('#scenario').textContent=data.modes[mode];flat?.lighting(mode);$('#hint').style.color=mode>1?'#eee':'';sync()}
$('#electric').onclick=()=>{electric=!electric;if(electric&&room)selectRoom(room);else plan()}
document.querySelectorAll('nav button').forEach(btn=>btn.onclick=()=>{
  if(view===btn.dataset.view)return
  if(view==='model'&&flat)saved=flat.pose()
  if(view==='tech'){if(room!==tech.room()){saved=null;corner=false}room=tech.room()}
  view=btn.dataset.view
  render()
})
$('#prev').onclick=()=>slide(-1);$('#next').onclick=()=>slide(1)
let start
$('#photo').ondragstart=()=>false
$('#tour').onpointerdown=e=>start=e.clientX
$('#tour').onpointerup=e=>{if(Math.abs(e.clientX-start)>45)slide(e.clientX<start?1:-1)}
window.addEventListener('keydown',e=>{
  if(e.target.matches('select,input')||view==='tech')return
  if(view==='tour'&&['ArrowLeft','ArrowRight'].includes(e.key))slide(e.key==='ArrowLeft'?-1:1)
  if(e.key==='Escape'&&room)selectRoom(0)
})
$('#share').onclick=async()=>{
  if(view==='model'&&flat){
    stop();flat.clearInput();saved=flat.pose();sync()
  }
  try{await navigator.clipboard.writeText(location.href);popup('Ссылка на этот вид скопирована')}
  catch{prompt('Ссылка на квартиру',location.href)}
}
if(!document.fullscreenEnabled)$('#expand').hidden=true
$('#expand').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()
$('#out').onclick=()=>flat?.magnify(.82)
$('#in').onclick=()=>flat?.magnify(1.22)
function resetView(){stop();saved=null;corner=false;reflectRoom();sync();flat?.reset()}
$('#reset').onclick=resetView
$('#spin').onclick=()=>{spin=!spin;flat?.rotate(spin);$('#spin').classList.toggle('active',spin)}
render()
