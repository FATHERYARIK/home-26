import {furniturePlan} from './furniture-plan.js';
let THREE,DriveController,WalkController,OrbitControls,GLTFLoader,buildFurniture,graphicsPromise;
function ensureGraphics(){return graphicsPromise??=Promise.all([import('three'),import('./drive.js'),import('./walk.js'),import('three/addons/controls/OrbitControls.js'),import('three/addons/loaders/GLTFLoader.js'),import('./furniture.js')]).then(([three,drive,walk,orbit,loader,furniture])=>{THREE=three;DriveController=drive.DriveController;WalkController=walk.WalkController;OrbitControls=orbit.OrbitControls;GLTFLoader=loader.GLTFLoader;buildFurniture=furniture.buildFurniture;target=new THREE.Vector3(5.7,.3,-3.65);baseCamera=new THREE.Vector3(-3,19,6);raycaster=new THREE.Raycaster();pointer=new THREE.Vector2()}).catch(error=>{graphicsPromise=null;throw error})}

const paths={share:'M12 16V3m-4 4 4-4 4 4M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7',download:'M12 3v12m-4-4 4 4 4-4M5 16v4h14v-4',chevronDown:'m6 9 6 6 6-6',check:'m5 12 4 4L19 6',spark:'m12 3 2.5 6.5L21 12l-6.5 2.5L12 21l-2.5-6.5L3 12l6.5-2.5L12 3',shield:'M12 3 4 6v6c0 5 8 9 8 9s8-4 8-9V6l-8-3m-4 9 3 3 5-6',plan:'M4 4h16v16H4V4m0 9h9V4m0 9h7m-7 0v7',cube:'m12 3 9 5v9l-9 5-9-5V8l9-5m-9 5 9 5 9-5m-9 5v9',layers:'m12 3 9 5-9 5-9-5 9-5M3 12l9 5 9-5M3 16l9 5 9-5',ruler:'m3 16 13-13 5 5L8 21l-5-5m7-7 2 2m2-6 2 2m-9 5 2 2',type:'M4 5h16M12 5v15M8 20h8',expand:'M8 3H3v5m13-5h5v5M3 16v5h5m13-5v5h-5',minus:'M5 12h14',plus:'M12 5v14M5 12h14',fit:'M8 3H3v5m13-5h5v5M3 16v5h5m13-5v5h-5M8 8h8v8H8V8',mouse:'M12 3a6 6 0 0 0-6 6v6a6 6 0 0 0 12 0V9a6 6 0 0 0-6-6m0 0v7',close:'m6 6 12 12M6 18 18 6'};
document.querySelectorAll('[data-icon]').forEach(el=>el.innerHTML=`<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${paths[el.dataset.icon]||paths.plan}"/></svg>`);
const $=id=>document.getElementById(id);
const format=n=>Number(n).toLocaleString('ru-RU',{minimumFractionDigits:1,maximumFractionDigits:1});
const escape=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const url=new URL(location.href);
let state={project:['existing','replanning','furnished'].includes(url.searchParams.get('project'))?url.searchParams.get('project'):'furnished',mode:['3d','walk','drive'].includes(url.searchParams.get('view'))?url.searchParams.get('view'):'2d',room:null,dimensions:false,labels:true};
let data;const cache=new Map(), modelCache=new Map(),furnitureCache=new Map();
let planView={x:-1,y:-9.8,w:14.5,h:12};
let renderer,scene,camera,controls,modelGroup,floorGroup,furnitureGroup,walker,driver,cameraTween;let render3dReady=false,loadToken=0;
let target,baseCamera,raycaster,pointer;
let clickStart;
const initialView={...planView};

const navigating=()=>['walk','drive'].includes(state.mode);
const activeController=()=>state.mode==='drive'?driver:walker;

function toast(message){$('toast').textContent=message;$('toast').classList.add('show');clearTimeout(toast.timeout);toast.timeout=setTimeout(()=>$('toast').classList.remove('show'),3000)}
function saveURL(){const u=new URL(location.href);u.searchParams.set('project',state.project);u.searchParams.set('view',state.mode);history.replaceState({},'',u)}
function pathRing(points){return points.map((p,i)=>`${i?'L':'M'}${p[0]} ${p[1]}`).join(' ')+'Z'}
function polygonPath(poly){return pathRing(poly.outer)+poly.holes.map(pathRing).join(' ')}
function setPlanView(){ $('floorplan').setAttribute('viewBox',`${planView.x} ${planView.y} ${planView.w} ${planView.h}`);$('reset-view').textContent=state.mode==='2d'?`${Math.round(initialView.w/planView.w*100)}%`:'Обзор'; }
function zoom(factor,center){if(state.mode!=='2d'){if(!camera)return;if(navigating()){activeController()?.moveBy(factor<1?'KeyW':'KeyS',.25);return}cameraTween=null;camera.position.sub(controls.target).multiplyScalar(factor).add(controls.target);controls.update();return;}const newW=Math.max(2.2,Math.min(35,planView.w*factor)),ratio=newW/planView.w;const anchor=center||{x:planView.x+planView.w/2,y:planView.y+planView.h/2};planView.x=anchor.x-(anchor.x-planView.x)*ratio;planView.y=anchor.y-(anchor.y-planView.y)*ratio;planView.w=newW;planView.h*=ratio;setPlanView()}
function resetView(){if(navigating()){setMode('3d');return}cameraTween=null;if(state.mode!=='2d'&&camera){camera.position.copy(baseCamera);controls.target.copy(target);controls.update()}else{planView={...initialView};setPlanView()}}
function renderPlan(){
  const chunks=[];
  chunks.push(`<g class="balcony">${data.balcony.map(p=>`<path d="${polygonPath(p)}" fill="#f2f3e8" stroke="#a7b49a" stroke-width=".018"/>`).join('')}<text x="3.45" y="1.2" text-anchor="middle" font-size=".14" fill="#91a082">Балкон · 3,1 м²</text></g>`);
  chunks.push(`<g class="rooms">${data.rooms.map(r=>`<path class="plan-room ${r.changed?'changed':''} ${state.room===r.id?'selected':''}" data-room="${r.id}" d="${pathRing(r.polygon)}" aria-label="${escape(r.name)}, ${format(r.area)} квадратных метров"><title>${escape(r.name)} · ${format(r.area)} м²</title></path>`).join('')}</g>`);
  chunks.push(`<g>${data.walls.map(p=>`<path class="wall" d="${polygonPath(p)}"/>`).join('')}</g>`);
  chunks.push(`<g id="plan-furniture">${furniturePlan(data)}</g>`);
  chunks.push(`<g>${data.openings.map(o=>{
    if(o.kind==='window'){const dx=o.b[0]-o.a[0],dy=o.b[1]-o.a[1],len=Math.hypot(dx,dy),nx=-dy/len*.04,ny=dx/len*.04;return [-1,1].map(sign=>`<line class="glass-line" x1="${o.a[0]+nx*sign}" y1="${o.a[1]+ny*sign}" x2="${o.b[0]+nx*sign}" y2="${o.b[1]+ny*sign}"/>`).join('')}
    if(!o.leaf)return '';
    const h=o.hinge,c=o.closed,z=o.opened,cross=(c[0]-h[0])*(z[1]-h[1])-(c[1]-h[1])*(z[0]-h[0]);
    return `<path class="door-leaf" d="M${h[0]} ${h[1]}L${z[0]} ${z[1]}"/><path class="door-swing" d="M${c[0]} ${c[1]}A${o.width} ${o.width} 0 0 ${cross>0?1:0} ${z[0]} ${z[1]}"/>`;
  }).join('')}</g>`);
  if(state.labels)chunks.push(`<g>${data.rooms.map(r=>{const small=r.area<5;return `<text class="room-tag" x="${r.label[0]}" y="${r.label[1]-.06}" font-size="${small?.16:.22}" font-weight="550"><tspan x="${r.label[0]}">${escape(r.name)}</tspan><tspan class="tag-area" x="${r.label[0]}" dy=".25" font-size="${small?.15:.21}">${format(r.area)} м²</tspan></text>`}).join('')}</g>`);
  if(state.dimensions)chunks.push(`<g>${data.dimensions.map(dim=>{const dx=dim.b[0]-dim.a[0],dy=dim.b[1]-dim.a[1],len=Math.hypot(dx,dy);if(!len)return '';const nx=dy/len*dim.offset,ny=-dx/len*dim.offset;const a=[dim.a[0]+nx,dim.a[1]+ny],b=[dim.b[0]+nx,dim.b[1]+ny];let angle=Math.atan2(dy,dx)*180/Math.PI;if(angle>90||angle<-90)angle+=180;return `<path class="dimension" d="M${dim.a[0]} ${dim.a[1]}L${a[0]} ${a[1]}L${b[0]} ${b[1]}L${dim.b[0]} ${dim.b[1]}"/><text class="dimension-text" transform="translate(${(a[0]+b[0])/2} ${(a[1]+b[1])/2-.035}) rotate(${angle})">${dim.value.toLocaleString('ru-RU')}</text>`}).join('')}</g>`);
  $('plan-content').innerHTML=chunks.join('');
  $('plan-content').querySelectorAll('[data-item]').forEach(el=>el.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();showFurniture(el.dataset.item)}}));

}
function roomList(){ $('room-list').innerHTML=data.rooms.map((r,i)=>`<button class="room-row ${r.changed?'changed':''} ${state.room===r.id?'selected':''}" data-room="${r.id}" aria-pressed="${state.room===r.id}"><span class="room-number">${String(i+1).padStart(2,'0')}</span><span class="room-name">${escape(r.name)}</span><span class="room-area">${format(r.area)} <small>м²</small></span></button>`).join('');$('room-count').textContent=data.rooms.length;$('room-list').querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>selectRoom(b.dataset.room))) }
function selectRoom(id){state.room=state.room===id?null:id;roomList();renderPlan();$('room-detail').hidden=!state.room;const r=data.rooms.find(r=>r.id===state.room);if(r){$('detail-name').textContent=r.name;$('detail-area').textContent=`${format(r.area)} м²`;$('detail-change').textContent=r.changed?`В исходнике: ${format(r.baselineArea)} м²`:'Высота потолка 2,60 м'}if(floorGroup)floorGroup.children.forEach(m=>{m.material.opacity=m.userData.roomId===state.room?.55:0});if(r&&state.mode!=='2d'&&window.modelReady)goToRoom(r); }
async function setProject(id){
  if(!['existing','replanning','furnished'].includes(id))return;
  state.project=id;state.room=null;const expected=id;
  if(!cache.has(id)){const [response,furniture]=await Promise.all([fetch(`/assets/${id}.json`),id==='furnished'?fetch('/assets/furnished-furniture.json'):null]);if(!response.ok)throw new Error('Не удалось загрузить проект');const loaded=await response.json();if(furniture?.ok)loaded.furniture=await furniture.json();loaded.furnitureVisible=true;cache.set(id,loaded)}
  if(state.project!==expected)return;
  data=cache.get(id);window.viewerData=data;$('furniture').hidden=!data.furniture?.items?.length;$('furniture').setAttribute('aria-pressed',data.furnitureVisible!==false);$('summary-flat-area').innerHTML=`${format(data.flatArea)} <small>м²</small>`;
  document.querySelectorAll('[data-project]').forEach(b=>{const active=b.dataset.project===id;b.classList.toggle('active',active);b.setAttribute('aria-selected',active);b.tabIndex=active?0:-1});
  $('project-caption').textContent=id==='existing'?'БАЗОВАЯ ВЕРСИЯ':id==='furnished'?'МЕБЛИРОВКА 01':'БЕЗ МЕБЕЛИ';$('project-title').textContent=id==='existing'?'Исходное состояние':id==='furnished'?'Меблировка':'Перепланировка';
  $('variant-note').lastElementChild.innerHTML=id==='existing'?'Отправная точка проекта.<br>Сохранена для сравнения.':id==='furnished'?'Отдельная тестовая расстановка.<br>Чистая перепланировка сохранена.':'Сохранённая перепланировка.<br>Без мебели и оборудования.';
  const kitchen=data.rooms.find(r=>r.id==='26-33');$('summary-room-area').innerHTML=`${format(kitchen.area)} <small>м²</small>`;$('summary-delta').textContent=`было ${format(kitchen.baselineArea)}`;$('summary-delta').hidden=id==='existing';
  $('download-plan').href=data.planImage;$('download-plan').download=`${id}-plan.png`;$('download-model').href=data.model;$('download-model').download=`${id}.glb`;
  $('room-detail').hidden=true;roomList();renderPlan();saveURL();if(state.mode!=='2d')await load3d();
}
function goToRoom(room){
  cameraTween=null;
  if(navigating()){activeController().teleport(room);renderer.domElement.focus({preventScroll:true});return}
  const toTarget=new THREE.Vector3(room.label[0],.35,room.label[1]);
  const toPosition=toTarget.clone().add(new THREE.Vector3(-1.8,4.5,3.8));
  cameraTween={start:performance.now(),fromPosition:camera.position.clone(),fromTarget:controls.target.clone(),toPosition,toTarget};
}
function applyNavigation(){
  if(!walker||!driver)return;
  cameraTween=null;controls.enabled=!navigating();if(furnitureGroup)furnitureGroup.children.forEach(o=>{if(o.userData.walkCeiling)o.visible=navigating()});
  renderer.shadowMap.enabled=state.mode!=='drive';renderer.setPixelRatio(Math.min(devicePixelRatio,state.mode==='drive'?1.15:1.5));resize3d();
  furnitureGroup?.traverse(o=>{if(o.isReflector||o.isPointLight)o.visible=state.mode!=='drive'});
  walker.leave();driver.leave();
  if(navigating())activeController().enter(data.rooms.find(r=>r.id===state.room)||data.rooms.find(r=>r.id==='26-32'));
  else {camera.position.copy(baseCamera);controls.target.copy(target);controls.update()}
}
function setMode(mode){
  state.mode=['3d','walk','drive'].includes(mode)?mode:'2d';
  walker?.clear();driver?.clear();
  document.querySelectorAll('[data-mode]').forEach(b=>{const active=b.dataset.mode===state.mode;b.classList.toggle('active',active);b.setAttribute('aria-selected',active);b.tabIndex=active?0:-1});
  $('view-2d').hidden=state.mode!=='2d';$('view-3d').hidden=state.mode==='2d';
  $('view-3d').setAttribute('aria-labelledby',state.mode==='drive'?'mode-drive':navigating()?'mode-walk':'mode-3d');
  $('dimensions').hidden=state.mode!=='2d';$('walk-hud').hidden=!navigating();$('walk-pad').hidden=!navigating();
  $('viewer').classList.toggle('walking',navigating());$('viewer').classList.toggle('driving',state.mode==='drive');$('drive-actions').hidden=state.mode!=='drive';
  $('canvas-caption').textContent=state.mode==='drive'?'Зефирчик за рулём':navigating()?'Прогулка по квартире':state.mode==='3d'?'3D из Archicad':'План квартиры';
  $('view-hint').lastElementChild.textContent=state.mode==='drive'?'ЛКМ — ехать к указателю · ПКМ — камера · WASD — руль · Space — прыжок · B — турбо · F — полёт · Z/X — высота · Shift — тормоз':navigating()?'WASD / стрелки — идти · Потяните мышью — осмотреться · Esc — обзор':state.mode==='3d'?'Выберите комнату — приблизить · Перетаскивание — вращение':'Колесо — масштаб · Перетаскивание — перемещение';
  $('walk-height').textContent=state.mode==='drive'?'Зефирчик · кабриолет':'Высота глаз 1,60 м';
  for(const b of document.querySelectorAll('[data-walk-key]')){const k=b.dataset.walkKey;b.setAttribute('aria-label',state.mode==='drive'?({KeyQ:'Руль влево',KeyW:'Газ',KeyE:'Руль вправо',KeyA:'Повернуть влево',KeyS:'Задний ход',KeyD:'Повернуть вправо'}[k]):({KeyQ:'Повернуться влево',KeyW:'Шаг вперёд',KeyE:'Повернуться вправо',KeyA:'Шаг влево',KeyS:'Шаг назад',KeyD:'Шаг вправо'}[k]));}
  saveURL();setPlanView();
  if(state.mode!=='2d'&&data){if(window.modelReady)applyNavigation();else load3d()}
  else if(walker){walker.leave();driver.leave();controls.enabled=true}
  if(renderer)resize3d();
}
function addFloorOverlays(){if(floorGroup){scene.remove(floorGroup);floorGroup.children.forEach(m=>{m.geometry.dispose();m.material.dispose()})}floorGroup=new THREE.Group();data.rooms.forEach(r=>{const shape=new THREE.Shape();r.polygon.forEach((p,i)=>i?shape.lineTo(p[0],-p[1]):shape.moveTo(p[0],-p[1]));const geometry=new THREE.ShapeGeometry(shape);geometry.rotateX(-Math.PI/2);const mesh=new THREE.Mesh(geometry,new THREE.MeshBasicMaterial({color:0x80b77b,transparent:true,opacity:r.id===state.room?.55:0,side:THREE.DoubleSide,depthWrite:false}));mesh.position.y=.015;mesh.userData.roomId=r.id;floorGroup.add(mesh)});scene.add(floorGroup)}
function resize3d(){if(!renderer||!camera)return;const box=$('view-3d').getBoundingClientRect();if(!box.width||!box.height)return;renderer.setSize(box.width,box.height);camera.aspect=box.width/box.height;camera.updateProjectionMatrix()}
function init3d(){
  renderer=new THREE.WebGLRenderer({antialias:true,alpha:false,powerPreference:'high-performance'});renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));renderer.setClearColor(0xf5f6f0);renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFShadowMap;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.0;renderer.domElement.tabIndex=0;renderer.domElement.setAttribute('aria-label','3D-модель квартиры. Перетаскивание вращает модель, колесо меняет масштаб, стрелки перемещают камеру.');$('view-3d').prepend(renderer.domElement);
  scene=new THREE.Scene();camera=new THREE.PerspectiveCamera(38,1,.1,100);camera.position.copy(baseCamera);controls=new OrbitControls(camera,renderer.domElement);controls.target.copy(target);controls.enableDamping=true;controls.dampingFactor=.08;controls.maxPolarAngle=Math.PI*.48;controls.minDistance=1.5;controls.maxDistance=40;controls.listenToKeyEvents(renderer.domElement);controls.update();
  scene.add(new THREE.HemisphereLight(0xffffff,0xc2cbb6,1.6));const sun=new THREE.DirectionalLight(0xffffff,2.2);sun.position.set(-5,16,8);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.camera.left=-15;sun.shadow.camera.right=15;sun.shadow.camera.top=15;sun.shadow.camera.bottom=-15;sun.shadow.normalBias=.06;sun.shadow.bias=-.0002;sun.shadow.camera.far=45;scene.add(sun);scene.add(new THREE.AmbientLight(0xffffff,.5));
  const ground=new THREE.Mesh(new THREE.PlaneGeometry(200,200),new THREE.ShadowMaterial({opacity:.13}));ground.rotation.x=-Math.PI/2;ground.position.y=-.235;ground.receiveShadow=true;scene.add(ground);
  walker=new WalkController(camera,renderer.domElement,()=>data,room=>{if($('walk-room').textContent!==room.name)$('walk-room').textContent=room.name});
  driver=new DriveController(camera,renderer.domElement,()=>data,room=>{$('walk-room').textContent=room.name},scene);window.viewerDriver=driver;
  controls.addEventListener('start',()=>cameraTween=null);
  renderer.domElement.addEventListener('pointerdown',e=>{cameraTween=null;clickStart={x:e.clientX,y:e.clientY}});renderer.domElement.addEventListener('pointerup',e=>{if(navigating()||!clickStart||Math.hypot(e.clientX-clickStart.x,e.clientY-clickStart.y)>5)return;const rect=renderer.domElement.getBoundingClientRect();pointer.set((e.clientX-rect.left)/rect.width*2-1,-(e.clientY-rect.top)/rect.height*2+1);raycaster.setFromCamera(pointer,camera);if(furnitureGroup?.visible){const furnitureHit=raycaster.intersectObjects(furnitureGroup.children,true).find(h=>h.object.userData.itemId);if(furnitureHit){showFurniture(furnitureHit.object.userData.itemId);return}}const hit=raycaster.intersectObjects(floorGroup?.children||[])[0];if(hit)selectRoom(hit.object.userData.roomId)});
  new ResizeObserver(resize3d).observe($('viewer'));renderer.setAnimationLoop(time=>{if(state.mode==='2d'||document.hidden)return;if(navigating())activeController().update(time);else {if(cameraTween){const t=Math.min((performance.now()-cameraTween.start)/450,1),ease=t*t*(3-2*t);camera.position.lerpVectors(cameraTween.fromPosition,cameraTween.toPosition,ease);controls.target.lerpVectors(cameraTween.fromTarget,cameraTween.toTarget,ease);if(t===1)cameraTween=null}controls.update();}renderer.render(scene,camera);update3dLabels()});render3dReady=true;resize3d();
}
function update3dLabels(){const parent=$('three-labels');if(!state.labels||navigating()){parent.hidden=true;return}parent.hidden=false;const rect=$('view-3d').getBoundingClientRect();for(const el of parent.children){const r=data.rooms.find(r=>r.id===el.dataset.room);if(!r)continue;const p=new THREE.Vector3(r.label[0],.05,r.label[1]).project(camera);el.style.left=`${(p.x*.5+.5)*rect.width}px`;el.style.top=`${(-p.y*.5+.5)*rect.height}px`;el.style.display=p.z<1&&p.z>-1?'':'none'}}
async function load3d(){const token=++loadToken;window.modelReady=false;$('model-loading').hidden=false;$('model-fallback').hidden=true;try{if(!render3dReady){await ensureGraphics();if(token!==loadToken)return;if(!render3dReady)init3d()}const key=state.project;let model=modelCache.get(key);if(!model){const gltf=await new GLTFLoader().loadAsync(data.model);model=gltf.scene;model.traverse(o=>{if(!o.isMesh)return;o.castShadow=true;o.receiveShadow=false;const mats=Array.isArray(o.material)?o.material:[o.material];mats.forEach(m=>{m.side=THREE.DoubleSide;m.roughness=.88;m.metalness=0;const lightness=(m.color.r+m.color.g+m.color.b)/3;if(m.transparent&&m.opacity<.6){m.color.set('#b1cbc8');m.opacity=.34;m.depthWrite=false}else if(lightness<.35)m.color.set('#657368');else if(m.color.r>m.color.b*1.2)m.color.set('#d6d7c9');else m.color.set('#f1f0e7')})});modelCache.set(key,model)}if(token!==loadToken)return;if(modelGroup)scene.remove(modelGroup);modelGroup=model;scene.add(modelGroup);addFloorOverlays();if(furnitureGroup)scene.remove(furnitureGroup);if(!furnitureCache.has(key))furnitureCache.set(key,buildFurniture(data));furnitureGroup=furnitureCache.get(key);furnitureGroup.visible=data.furnitureVisible!==false;scene.add(furnitureGroup);$('three-labels').innerHTML=data.rooms.map(r=>`<button class="three-label" data-room="${r.id}" aria-label="Перейти: ${escape(r.name)}">${escape(r.name)} · ${format(r.area)}</button>`).join('');resize3d();$('model-loading').hidden=true;window.modelReady=true;$('three-labels').querySelectorAll('[data-room]').forEach(b=>b.addEventListener('click',()=>selectRoom(b.dataset.room)));applyNavigation();window.viewerCamera=camera;}catch(error){console.error(error);if(token!==loadToken)return;$('model-loading').hidden=true;$('fallback-image').src=data.preview3d;$('model-fallback').hidden=false;window.modelReady=false;}}

// Pointer-based SVG navigation, including two-finger zoom.
let pressedFurniture=null;let pressedRoom=null;let planDragged=false;const pointers=new Map();let panStart,pinchStart;
function svgPoint(clientX,clientY){const point=new DOMPoint(clientX,clientY);return point.matrixTransform($('floorplan').getScreenCTM().inverse())}
$('floorplan').addEventListener('wheel',e=>{e.preventDefault();zoom(e.deltaY>0?1.1:1/1.1,svgPoint(e.clientX,e.clientY))},{passive:false});
$('floorplan').addEventListener('pointerdown',e=>{pressedFurniture=e.target.closest('[data-item]')?.dataset.item||null;pressedRoom=e.target.closest('[data-room]')?.dataset.room||null;planDragged=false;pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});panStart={x:e.clientX,y:e.clientY,view:{...planView}};if(pointers.size===2){const p=[...pointers.values()];pinchStart={distance:Math.hypot(p[0].x-p[1].x,p[0].y-p[1].y),view:{...planView}}}$('floorplan').setPointerCapture(e.pointerId)});
$('floorplan').addEventListener('pointermove',e=>{if(!pointers.has(e.pointerId))return;pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});if(pointers.size===2&&pinchStart){const p=[...pointers.values()],distance=Math.hypot(p[0].x-p[1].x,p[0].y-p[1].y),ratio=pinchStart.distance/Math.max(1,distance);const view=pinchStart.view;planView={x:view.x+view.w*(1-ratio)/2,y:view.y+view.h*(1-ratio)/2,w:view.w*ratio,h:view.h*ratio};planDragged=true;setPlanView();return}if(!panStart)return;const dx=e.clientX-panStart.x,dy=e.clientY-panStart.y;if(Math.hypot(dx,dy)>4)planDragged=true;const rect=$('floorplan').getBoundingClientRect(),scale=Math.max(panStart.view.w/rect.width,panStart.view.h/rect.height);planView.x=panStart.view.x-dx*scale;planView.y=panStart.view.y-dy*scale;setPlanView()});
function endPointer(e){if(e.type==='pointerup'&&!planDragged&&pressedFurniture&&pointers.size===1)showFurniture(pressedFurniture);pressedFurniture=null;if(e.type==='pointerup'&&!planDragged&&pressedRoom&&pointers.size===1)selectRoom(pressedRoom);pressedRoom=null;pointers.delete(e.pointerId);if(!pointers.size){panStart=null;pinchStart=null}if($('floorplan').hasPointerCapture(e.pointerId))$('floorplan').releasePointerCapture(e.pointerId)}$('floorplan').addEventListener('pointerup',endPointer);$('floorplan').addEventListener('pointercancel',endPointer);

for(const b of document.querySelectorAll('[data-project]'))b.addEventListener('click',()=>setProject(b.dataset.project).catch(()=>toast('Не удалось открыть проект. Обновите страницу.')));
for(const b of document.querySelectorAll('[data-mode]'))b.addEventListener('click',()=>setMode(b.dataset.mode));
for(const list of document.querySelectorAll('[role=tablist]'))list.addEventListener('keydown',e=>{if(!['ArrowRight','ArrowLeft','ArrowDown','ArrowUp','Home','End'].includes(e.key))return;e.preventDefault();const buttons=[...list.querySelectorAll('[role=tab]')],index=buttons.indexOf(document.activeElement);const next=e.key==='Home'?0:e.key==='End'?buttons.length-1:(index+(['ArrowRight','ArrowDown'].includes(e.key)?1:-1)+buttons.length)%buttons.length;buttons[next].focus();buttons[next].click()});
$('dimensions').addEventListener('click',()=>{state.dimensions=!state.dimensions;$('dimensions').setAttribute('aria-pressed',state.dimensions);renderPlan()});
$('labels').addEventListener('click',()=>{state.labels=!state.labels;$('labels').setAttribute('aria-pressed',state.labels);renderPlan();$('three-labels').hidden=!state.labels});
$('clear-room').addEventListener('click',()=>selectRoom(state.room));$('zoom-in').addEventListener('click',()=>zoom(.8));$('zoom-out').addEventListener('click',()=>zoom(1.25));$('reset-view').addEventListener('click',resetView);$('home-view').addEventListener('click',resetView);
$('export').addEventListener('click',()=>{const hidden=!$('export-menu').hidden;$('export-menu').hidden=hidden;$('export').setAttribute('aria-expanded',!hidden)});
document.addEventListener('click',e=>{if(!e.target.closest('.export-wrap')){$('export-menu').hidden=true;$('export').setAttribute('aria-expanded','false')}});
$('download-model').addEventListener('click',async e=>{if(!data.furniture?.items?.length||data.furnitureVisible===false)return;e.preventDefault();try{if(state.mode==='2d'||!window.modelReady)await load3d();const {GLTFExporter}=await import('three/addons/exporters/GLTFExporter.js');const group=new THREE.Group();group.add(modelGroup.clone(true),furnitureGroup.clone(true));group.traverse(o=>{if(o.isReflector)o.visible=false});const result=await new GLTFExporter().parseAsync(group,{binary:true,onlyVisible:true});const link=document.createElement('a');const url=URL.createObjectURL(new Blob([result],{type:'model/gltf-binary'}));link.href=url;link.download=state.project==='furnished'?'kv26-furnished.glb':`${state.project}-furnished.glb`;link.click();setTimeout(()=>URL.revokeObjectURL(url),30000)}catch(error){console.error(error);toast('Не удалось выгрузить мебель. Попробуйте из режима 3D.')}});
$('share').addEventListener('click',async()=>{try{await navigator.clipboard.writeText(location.href);toast('Ссылка на текущий вариант скопирована')}catch{toast('Ссылка на текущий вариант — в адресной строке браузера')}});
$('fullscreen').addEventListener('click',async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await $('viewer').requestFullscreen()}catch{toast('Полноэкранный режим недоступен в этом браузере')}});
function showFurniture(id){const item=data.furniture?.items.find(o=>o.id===id);if(item)toast(`${item.name} · ${Math.round(item.w*1000)} × ${Math.round(item.d*1000)} мм${item.notes?' · '+item.notes:''}`)}
$('furniture').addEventListener('click',()=>{data.furnitureVisible=data.furnitureVisible===false;$('furniture').setAttribute('aria-pressed',data.furnitureVisible);if(furnitureGroup)furnitureGroup.visible=data.furnitureVisible;renderPlan();if(navigating()&&data.furnitureVisible)activeController().teleport(data.rooms.find(r=>r.id===state.room)||data.rooms.find(r=>r.id==='26-32'));});
$('walk-exit').addEventListener('click',()=>setMode('3d'));
document.addEventListener('keydown',e=>{if(e.key==='Escape'){if(navigating())setMode('3d');if(state.room)selectRoom(state.room);$('export-menu').hidden=true}if(e.target.closest('input,textarea'))return;if(e.key==='+'||e.key==='=')zoom(.8);if(e.key==='-')zoom(1.25);if(e.key.toLowerCase()==='h')resetView()});
window.viewerState=state;
setMode(state.mode);setProject(state.project).catch(error=>{console.error(error);toast('Не удалось загрузить данные проекта. Обновите страницу.')});
