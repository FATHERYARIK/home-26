import * as THREE from 'three';
import {batchStaticMeshes} from './render-batching.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {WalkController,canStand} from './walk.js';
import {ToyBalls} from './toy-balls.js';
import {RigidCarPhysics} from './rigid-car.js';

// A toy-sized convertible fits the apartment's real doorways. Front is local -Z.
export function createZefirCar(){
  const car=new THREE.Group();car.name='Зефирчик в кабриолете';
  const mats={white:new THREE.MeshStandardMaterial({color:'#faf8f0',roughness:.5}),black:new THREE.MeshStandardMaterial({color:'#24282b',roughness:.65}),pink:new THREE.MeshStandardMaterial({color:'#e6a8aa'}),green:new THREE.MeshStandardMaterial({color:'#b6d5a1'}),metal:new THREE.MeshStandardMaterial({color:'#b8c4c4',metalness:.6,roughness:.3})};
  function mesh(geometry,material,x,y,z,parent=car){const o=new THREE.Mesh(geometry,mats[material]);o.position.set(x,y,z);o.castShadow=false;parent.add(o);return o}
  const box=(w,h,d,m,x,y,z)=>mesh(new RoundedBoxGeometry(w,h,d,1,.015),m,x,y,z);
  const ball=(x,y,z,sx,sy,sz,m,parent=car)=>{const o=mesh(new THREE.SphereGeometry(1,20,14),m,x,y,z,parent);o.scale.set(sx,sy,sz);return o};
  box(.27,.075,.44,'white',0,.115,0);box(.25,.055,.15,'black',0,.17,-.135);box(.25,.045,.07,'black',0,.16,.175);
  for(const x of [-.124,.124])box(.024,.065,.21,'white',x,.175,.02);
  box(.16,.1,.045,'black',0,.20,.105);box(.15,.025,.13,'black',0,.16,.025);
  car.userData.wheels=[];
  for(const x of [-.139,.139])for(const z of [-.135,.135]){const group=new THREE.Group();group.position.set(x,.072,z);car.add(group);const tire=mesh(new THREE.CylinderGeometry(.055,.055,.028,24),'black',0,0,0,group);tire.rotation.z=Math.PI/2;const hub=mesh(new THREE.CylinderGeometry(.027,.027,.03,16),'metal',0,0,0,group);hub.rotation.z=Math.PI/2;car.userData.wheels.push(group)}
  for(const x of [-.085,.085]){box(.048,.024,.012,'white',x,.145,-.224);box(.04,.017,.012,'pink',x,.144,.224)}
  const glass=new THREE.Mesh(new THREE.BoxGeometry(.23,.07,.009),new THREE.MeshStandardMaterial({color:'#b9e2de',transparent:true,opacity:.35,roughness:.15}));glass.position.set(0,.235,-.083);glass.rotation.x=-.22;car.add(glass);
  for(const x of [-.12,.12])box(.01,.08,.012,'metal',x,.235,-.083);
  // Tuxedo kitten: black back, white bib, muzzle, paws and split face.
  ball(0,.255,.035,.067,.092,.055,'black');ball(0,.265,-.012,.047,.065,.018,'white');
  ball(0,.365,-.002,.083,.075,.068,'white');ball(-.038,.38,.006,.047,.067,.063,'black');ball(.038,.401,.007,.045,.043,.057,'black');
  for(const x of [-.052,.052]){const ear=mesh(new THREE.ConeGeometry(.039,.075,3),'black',x,.44,.001);ear.rotation.y=Math.PI;const inner=mesh(new THREE.ConeGeometry(.022,.045,3),'pink',x,.443,-.022);inner.rotation.y=Math.PI;}
  for(const x of [-.029,.029]){ball(x,.374,-.064,.018,.022,.009,'green');ball(x,.374,-.072,.006,.016,.004,'black');ball(x-.004,.381,-.076,.004,.005,.002,'white');ball(x*.48,.345,-.067,.025,.018,.013,'white');}
  ball(0,.355,-.081,.009,.006,.005,'pink');
  for(const x of [-.045,.045]){ball(x,.252,-.043,.022,.025,.033,'white');for(const y of [.344,.351]){const whisker=box(.064,.0015,.0015,'white',x,y,-.074);whisker.rotation.z=x<0?.08:-.08;}}
  const steering=mesh(new THREE.TorusGeometry(.039,.005,8,24),'black',0,.245,-.061);steering.rotation.x=-.45;
  const tail=new THREE.Group();tail.position.set(.047,.225,.08);car.add(tail);ball(.025,.02,.027,.022,.025,.06,'black',tail);ball(.032,.028,.075,.018,.019,.025,'white',tail);car.userData.tail=tail;
  const flame=new THREE.Group();flame.position.set(0,.115,.24);car.add(flame);flame.visible=false;
  for(const [radius,length,color,z] of [[.05,.28,'#ff7c25',.12],[.028,.20,'#fff2a0',.08]]){
    const jet=new THREE.Mesh(new THREE.ConeGeometry(radius,length,8),new THREE.MeshBasicMaterial({color}));jet.rotation.x=Math.PI/2;jet.position.z=z;flame.add(jet);
  }
  car.userData.flame=flame;
  batchStaticMeshes(car);return car;
}

export class DriveController extends WalkController{
  constructor(camera,canvas,getData,onRoom,scene){
    super(camera,canvas,getData,onRoom);this.balls=new ToyBalls(scene,getData);this.mouseMode='camera';this.headlights=true;this.physics=new RigidCarPhysics(getData());this.physicsData=getData();this.physicsFurnitureVisible=getData().furnitureVisible;this.vehicle=new THREE.Group();this.model=createZefirCar();this.vehicle.add(this.model);scene.add(this.vehicle);this.vehicle.visible=false;
    this.orbitYaw=0;this.cameraSnap=true;this.lastHud=0;this.lastRoomCheck=0;this.steering=0;this.cameraPoint=new THREE.Vector3();this.ray=new THREE.Raycaster();this.ground=new THREE.Plane(new THREE.Vector3(0,1,0),0);
    this.targetMarker=new THREE.Mesh(new THREE.RingGeometry(.07,.09,32),new THREE.MeshBasicMaterial({color:'#65bca2',transparent:true,opacity:.8,depthWrite:false,side:THREE.DoubleSide}));this.targetMarker.rotation.x=-Math.PI/2;this.targetMarker.visible=false;scene.add(this.targetMarker);
    this.shadow=new THREE.Mesh(new THREE.CircleGeometry(.23,32),new THREE.MeshBasicMaterial({color:'#2b3934',transparent:true,opacity:.16,depthWrite:false}));this.shadow.rotation.x=-Math.PI/2;this.shadow.visible=false;scene.add(this.shadow);
    canvas.addEventListener('contextmenu',e=>{if(this.active)e.preventDefault()});
    canvas.addEventListener('keydown',e=>{
      if(!this.active||e.ctrlKey||e.metaKey||e.altKey)return;
      if(['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.code)){this.mouseDrive=null;this.mouseTarget=null;this.targetMarker.visible=false}
      if(['Space','ShiftLeft','ShiftRight','KeyR','KeyB','KeyF','KeyZ','KeyX','KeyC','KeyV','KeyL'].includes(e.code)){e.preventDefault();e.stopPropagation();this.keys.add(e.code);if(e.code==='Space'&&!e.repeat)this.jump();if(e.code==='KeyR'&&!e.repeat)this.reset();if(e.code==='KeyF'&&!e.repeat)this.toggleFlight();if(e.code==='KeyC')this.shoot();if(e.code==='KeyV'&&!e.repeat)this.recover();if(e.code==='KeyL'&&!e.repeat)this.toggleHeadlights()}
    });
    document.querySelectorAll('[data-drive-action]').forEach(button=>{
      button.addEventListener('pointerdown',e=>{if(!this.active)return;e.preventDefault();button.setPointerCapture(e.pointerId);if(['brake','boost','up','down'].includes(button.dataset.driveAction))this.held.set(e.pointerId,{brake:'ShiftLeft',boost:'KeyB',up:'KeyZ',down:'KeyX'}[button.dataset.driveAction]);else this.action(button.dataset.driveAction)});
      const release=e=>{this.held.delete(e.pointerId);if(this.brakePointer===e.pointerId)this.brakePointer=null};for(const type of ['pointerup','pointercancel','lostpointercapture'])button.addEventListener(type,release);
      button.addEventListener('click',e=>{if(this.active&&e.detail===0){if(['brake','boost','up','down'].includes(button.dataset.driveAction)){this.held.set('accessible',{brake:'ShiftLeft',boost:'KeyB',up:'KeyZ',down:'KeyX'}[button.dataset.driveAction]);setTimeout(()=>this.held.delete('accessible'),350)}else this.action(button.dataset.driveAction)}});
    });
  }
  get speed(){return this.physics?.speed||0}
  set speed(value){if(this.physics){this.physics.vx=-Math.sin(this.yaw)*value;this.physics.vz=-Math.cos(this.yaw)*value}}
  clear(){super.clear();this.balls?.clear();this.mouseDrive=null;this.mouseTarget=null;this.orbitDrag=null;this.steering=0;this.brakePointer=null;this.brakeUntil=0;if(this.physics){this.physics.vx=0;this.physics.vz=0}if(this.targetMarker)this.targetMarker.visible=false}
  toggleFlight(){this.physics.toggleFlight();this.updateFlightUI()}
  updateFlightUI(){document.querySelector('[data-drive-action=flight]')?.setAttribute('aria-pressed',String(this.physics.flying));document.querySelectorAll('[data-drive-action=up],[data-drive-action=down]').forEach(b=>b.hidden=!this.physics.flying)}
  shoot(){return this.active&&this.balls.fire(this.vehicle.position,this.yaw,performance.now())}
  recover(){this.physics.recover();this.cameraSnap=true}
  toggleHeadlights(){this.headlights=!this.headlights;document.querySelector('[data-drive-action=lights]')?.setAttribute('aria-pressed',String(this.headlights))}
  action(action){if(action==='lights')this.toggleHeadlights();if(action==='recover')this.recover();if(action==='shoot')this.shoot();if(action==='mouse'){this.mouseMode=this.mouseMode==='camera'?'drive':'camera';const button=document.querySelector('[data-drive-action=mouse]');button.textContent=this.mouseMode==='camera'?'Мышь: камера':'Мышь: ехать';button.setAttribute('aria-pressed',String(this.mouseMode==='drive'))}if(action==='flight')this.toggleFlight();if(action==='jump')this.jump();if(action==='reset')this.reset();if(action==='camera'){this.orbitYaw=0;this.pitch=0}}
  jump(){return this.active&&this.physics.jump()}
  reset(){if(this.currentRoom)this.teleport(this.currentRoom)}
  enter(room){this.active=true;this.clear();this.vehicle.visible=true;this.shadow.visible=true;this.camera.fov=65;this.camera.near=.025;this.camera.updateProjectionMatrix();this.teleport(room);this.canvas.focus({preventScroll:true})}
  leave(){super.leave();this.vehicle.visible=false;this.shadow.visible=false;this.targetMarker.visible=false;this.camera.near=.1;this.camera.updateProjectionMatrix()}
  teleport(room){
    if(this.physicsData!==this.getData()||this.physicsFurnitureVisible!==this.getData().furnitureVisible){this.physics=new RigidCarPhysics(this.getData());this.physicsData=this.getData();this.physicsFurnitureVisible=this.getData().furnitureVisible}
    this.clear();this.teleporting=true;super.teleport(room);this.teleporting=false;const data=this.getData();let x=this.camera.position.x,z=this.camera.position.z;
    if(!canStand(data,x,z,.26)){const candidates=[];const xs=room.polygon.map(p=>p[0]),zs=room.polygon.map(p=>p[1]);for(let a=Math.min(...xs)+.28;a<Math.max(...xs);a+=.12)for(let b=Math.min(...zs)+.28;b<Math.max(...zs);b+=.12)if(canStand(data,a,b,.26))candidates.push([a,b]);candidates.sort((a,b)=>Math.hypot(a[0]-x,a[1]-z)-Math.hypot(b[0]-x,b[1]-z));if(candidates.length)[x,z]=candidates[0];}
    const clearance=yaw=>{let d=0;for(let step=.04;step<=1.2;step+=.04){if(!canStand(data,x-Math.sin(yaw)*step,z-Math.cos(yaw)*step,.26))break;d=step}return d};
    if(clearance(this.yaw)<.55){const headings=Array.from({length:24},(_,i)=>this.yaw+i*Math.PI/12);headings.sort((a,b)=>clearance(b)-clearance(a));this.yaw=headings[0];}
    this.lastRoomCheck=0;this.physics.reset(x,z,this.yaw);this.updateFlightUI();this.syncVisual(.016,0,0);this.orbitYaw=0;this.pitch=0;this.cameraSnap=true;this.currentRoom=room;this.look();
  }
  pointerDown(e){
    if(!this.active||![0,2].includes(e.button))return;e.preventDefault();this.canvas.focus({preventScroll:true});this.canvas.setPointerCapture(e.pointerId);
    if(e.button===2||e.pointerType==='touch'||this.mouseMode==='camera')this.orbitDrag={id:e.pointerId,x:e.clientX,y:e.clientY,startX:e.clientX,startY:e.clientY,button:e.button,moved:false};else{this.mouseDrive={id:e.pointerId};this.setMouseTarget(e)}
  }
  setMouseTarget(e){
    const box=this.canvas.getBoundingClientRect();this.ray.setFromCamera(new THREE.Vector2((e.clientX-box.left)/box.width*2-1,-(e.clientY-box.top)/box.height*2+1),this.camera);
    const target=this.ray.ray.intersectPlane(this.ground,new THREE.Vector3());
    if(target&&target.distanceTo(this.vehicle.position)<10){this.mouseTarget=target;this.targetMarker.position.set(target.x,.018,target.z);this.targetMarker.visible=true}else{this.mouseTarget=null;this.targetMarker.visible=false}
  }
  pointerMove(e){
    if(!this.active)return;
    if(this.orbitDrag?.id===e.pointerId){this.orbitDrag.moved ||= Math.hypot(e.clientX-this.orbitDrag.startX,e.clientY-this.orbitDrag.startY)>5;this.orbitYaw-=(e.clientX-this.orbitDrag.x)*.006;this.pitch=THREE.MathUtils.clamp(this.pitch-(e.clientY-this.orbitDrag.y)*.003,-.4,.7);Object.assign(this.orbitDrag,{x:e.clientX,y:e.clientY})}
    else if(this.mouseDrive?.id===e.pointerId)this.setMouseTarget(e);
  }
  pointerEnd(e){if(this.mouseDrive?.id===e.pointerId){this.mouseDrive=null;this.mouseTarget=null;this.brakeUntil=performance.now()+180;this.targetMarker.visible=false}if(this.orbitDrag?.id===e.pointerId){if(e.type==='pointerup'&&!this.orbitDrag.moved&&this.orbitDrag.button===0&&this.mouseMode==='camera')this.shoot();this.orbitDrag=null}}
  look(dt=.016){
    if(this.teleporting||!this.vehicle)return;const p=this.vehicle.position,angle=this.yaw+this.orbitYaw;
    let distance=.22;for(let d=.25;d<=1.15;d+=.07){if(!canStand(this.getData(),p.x+Math.sin(angle)*d,p.z+Math.cos(angle)*d,.035,p.y+.30))break;distance=d;}
    const desired=this.cameraPoint.set(p.x+Math.sin(angle)*distance,THREE.MathUtils.clamp(p.y+.60+distance*.35+this.pitch*.55,.35,2.35),p.z+Math.cos(angle)*distance);
    if(this.cameraSnap||!canStand(this.getData(),this.camera.position.x,this.camera.position.z,.035,this.camera.position.y)){this.camera.position.copy(desired);this.cameraSnap=false}else this.camera.position.lerp(desired,1-Math.exp(-12*dt));
    this.camera.lookAt(p.x,p.y+.30,p.z);
  }
  moveBy(key,distance){if(['KeyA','ArrowLeft','KeyQ'].includes(key))this.yaw+=distance*1.8;else if(['KeyD','ArrowRight','KeyE'].includes(key))this.yaw-=distance*1.8;else this.advance(['KeyS','ArrowDown'].includes(key)?-distance:distance);this.physics.yaw=this.yaw;this.look()}
  advance(distance){this.physics.x=this.vehicle.position.x;this.physics.z=this.vehicle.position.z;this.physics.yaw=this.yaw;this.physics.move(-Math.sin(this.yaw)*distance,-Math.cos(this.yaw)*distance,(x,z,height=0)=>canStand(this.getData(),x,z,.26,height));this.syncVisual(.016,0,0)}
  syncVisual(dt,steer,throttle){
    const state=this.physics;this.model.userData.flame.visible=state.boostActive;this.model.userData.flame.scale.z=1+Math.min(1,Math.abs(this.speed))*.25;this.yaw=state.yaw;this.vehicle.position.copy(state.chassis.position);this.vehicle.quaternion.copy(state.chassis.quaternion);this.model.position.y=-.13;this.model.rotation.set(0,0,0);
    const inverse=state.chassis.quaternion.conjugate();
    for(let i=0;i<this.model.userData.wheels.length;i++){state.vehicle.updateWheelTransform(i);const t=state.vehicle.wheelInfos[i].worldTransform,local=state.chassis.pointToLocalFrame(t.position),q=inverse.mult(t.quaternion),wheel=this.model.userData.wheels[i];wheel.position.set(local.x,local.y+.13,local.z);wheel.quaternion.copy(q)}
    this.model.userData.tail.rotation.y=Math.sin(state.travel*10)*.15;
    this.shadow.position.set(state.x,.008,state.z);this.shadow.scale.setScalar(1+state.height*.4);this.shadow.material.opacity=.16/(1+state.height*3);
    // Room labels change only when the room changes, at most 7 times a second.
    if(this.last-this.lastRoomCheck>150){const data=this.getData(),x=state.x,z=state.z;
      const room=data.rooms.find(r=>{let hit=false;const ring=r.polygon;for(let i=0,j=ring.length-1;i<ring.length;j=i++){const a=ring[i],b=ring[j];if((a[1]>z)!==(b[1]>z)&&x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0])hit=!hit}return hit});
      if(room&&room.id!==this.currentRoom?.id){this.currentRoom=room;this.onRoom(room)}this.lastRoomCheck=this.last;
    }
  }
  update(time){
    if(!this.active){this.last=0;return}const dt=this.last?Math.max(0,Math.min((time-this.last)/1000,.1)):0;this.last=time;
    const keys=new Set([...this.keys,...this.held.values()]);let throttle=Number(keys.has('KeyW')||keys.has('ArrowUp'))-Number(keys.has('KeyS')||keys.has('ArrowDown'));
    let steer=Number(keys.has('KeyA')||keys.has('ArrowLeft')||keys.has('KeyQ'))-Number(keys.has('KeyD')||keys.has('ArrowRight')||keys.has('KeyE'));
    let brake=keys.has('ShiftLeft')||keys.has('ShiftRight')||this.brakePointer!=null||time<this.brakeUntil;
    if(this.mouseDrive&&this.mouseTarget&&!throttle&&!steer){const dx=this.mouseTarget.x-this.physics.x,dz=this.mouseTarget.z-this.physics.z,angle=Math.atan2(-dx,-dz);const diff=Math.atan2(Math.sin(angle-this.yaw),Math.cos(angle-this.yaw));steer=THREE.MathUtils.clamp(diff*2.3,-1,1);const distance=Math.hypot(dx,dz);throttle=distance>.24&&Math.abs(diff)<1.15?Math.min(.85,(distance-.20)*1.3)*Math.max(.25,Math.cos(diff)):0;brake=brake||distance<.24;this.orbitYaw=THREE.MathUtils.damp(this.orbitYaw,0,5,dt)}
    this.steering=THREE.MathUtils.damp(this.steering,steer,12,dt);steer=this.steering;
    this.physics.step(dt,{throttle,steer,brake,boost:keys.has('KeyB'),lift:Number(keys.has('KeyZ'))-Number(keys.has('KeyX'))},(x,z,height=0)=>canStand(this.getData(),x,z,.26,height));this.syncVisual(dt,steer,throttle);this.look(dt);this.balls.update(dt);if(keys.has('KeyC'))this.shoot();
    if(time-this.lastHud>100){const hud=document.getElementById('drive-speed');if(hud)hud.textContent=this.physics.overturned?'На боку · V':this.physics.impact>.08?'Бум!':this.physics.flying?'Полёт · '+this.physics.height.toFixed(1)+' м':this.physics.boostActive?'Турбо!':!this.physics.grounded?'В воздухе':`${Math.abs(this.speed*3.6).toLocaleString('ru-RU',{maximumFractionDigits:1})} км/ч`;this.lastHud=time}
  }
}
