import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {WalkController,canStand} from './walk.js';

// A toy-sized convertible fits the apartment's real doorways. Front is local -Z.
export function createZefirCar(){
  const car=new THREE.Group();car.name='Зефирчик в кабриолете';
  const mats={white:new THREE.MeshStandardMaterial({color:'#faf8f0',roughness:.5}),black:new THREE.MeshStandardMaterial({color:'#24282b',roughness:.65}),pink:new THREE.MeshStandardMaterial({color:'#e6a8aa'}),green:new THREE.MeshStandardMaterial({color:'#b6d5a1'}),metal:new THREE.MeshStandardMaterial({color:'#b8c4c4',metalness:.6,roughness:.3})};
  function mesh(geometry,material,x,y,z,parent=car){const o=new THREE.Mesh(geometry,mats[material]);o.position.set(x,y,z);o.castShadow=true;parent.add(o);return o}
  const box=(w,h,d,m,x,y,z)=>mesh(new RoundedBoxGeometry(w,h,d,3,.015),m,x,y,z);
  const ball=(x,y,z,sx,sy,sz,m,parent=car)=>{const o=mesh(new THREE.SphereGeometry(1,20,14),m,x,y,z,parent);o.scale.set(sx,sy,sz);return o};
  box(.27,.075,.44,'white',0,.115,0);box(.25,.055,.15,'black',0,.17,-.135);box(.25,.045,.07,'black',0,.16,.175);
  for(const x of [-.124,.124])box(.024,.065,.21,'white',x,.175,.02);
  box(.16,.1,.045,'black',0,.20,.105);box(.15,.025,.13,'black',0,.16,.025);
  car.userData.wheels=[];
  for(const x of [-.139,.139])for(const z of [-.135,.135]){const wheel=mesh(new THREE.CylinderGeometry(.055,.055,.028,24),'black',x,.072,z);wheel.rotation.z=Math.PI/2;car.userData.wheels.push(wheel);const hub=mesh(new THREE.CylinderGeometry(.027,.027,.03,16),'metal',x,.072,z);hub.rotation.z=Math.PI/2;}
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
  return car;
}

export class DriveController extends WalkController{
  constructor(camera,canvas,getData,onRoom,scene){
    super(camera,canvas,getData,onRoom);this.vehicle=createZefirCar();scene.add(this.vehicle);this.vehicle.visible=false;this.speed=0;this.travel=0;
    canvas.addEventListener('keydown',e=>{if(this.active&&e.code==='Space'){e.preventDefault();this.keys.add('Space')}});
  }
  clear(){super.clear();this.speed=0}
  enter(room){this.active=true;this.clear();this.vehicle.visible=true;this.camera.fov=65;this.camera.near=.025;this.camera.updateProjectionMatrix();this.teleport(room);this.canvas.focus({preventScroll:true})}
  leave(){super.leave();this.vehicle.visible=false;this.camera.near=.1;this.camera.updateProjectionMatrix()}
  teleport(room){
    this.teleporting=true;super.teleport(room);this.teleporting=false;const data=this.getData();let x=this.camera.position.x,z=this.camera.position.z;
    if(!canStand(data,x,z,.26)){const candidates=[];const xs=room.polygon.map(p=>p[0]),zs=room.polygon.map(p=>p[1]);for(let a=Math.min(...xs)+.28;a<Math.max(...xs);a+=.12)for(let b=Math.min(...zs)+.28;b<Math.max(...zs);b+=.12)if(canStand(data,a,b,.26))candidates.push([a,b]);candidates.sort((a,b)=>Math.hypot(a[0]-x,a[1]-z)-Math.hypot(b[0]-x,b[1]-z));if(candidates.length)[x,z]=candidates[0];}
    this.vehicle.position.set(x,0,z);
    const clearance=yaw=>{let d=0;for(let step=.04;step<=1.2;step+=.04){if(!canStand(data,x-Math.sin(yaw)*step,z-Math.cos(yaw)*step,.26))break;d=step}return d};
    if(clearance(this.yaw)<.55){const headings=Array.from({length:24},(_,i)=>this.yaw+i*Math.PI/12);headings.sort((a,b)=>clearance(b)-clearance(a));this.yaw=headings[0];}
    this.speed=0;this.pitch=0;this.look();
  }
  look(){
    if(this.teleporting||!this.vehicle)return;const p=this.vehicle.position;this.vehicle.rotation.y=this.yaw;
    // Pull the chase camera in before a wall or piece of furniture, rather than through it.
    let distance=.22;for(let d=.25;d<=1.05;d+=.04){if(!canStand(this.getData(),p.x+Math.sin(this.yaw)*d,p.z+Math.cos(this.yaw)*d,.035))break;distance=d;}
    this.camera.position.set(p.x+Math.sin(this.yaw)*distance,.60+distance*.35+this.pitch*.22,p.z+Math.cos(this.yaw)*distance);
    this.camera.lookAt(p.x,.29,p.z);
  }
  moveBy(key,distance){if(['KeyA','ArrowLeft','KeyQ'].includes(key))this.yaw+=distance*1.8;else if(['KeyD','ArrowRight','KeyE'].includes(key))this.yaw-=distance*1.8;else this.advance(['KeyS','ArrowDown'].includes(key)?-distance:distance);this.look()}
  advance(distance){
    const p=this.vehicle.position,data=this.getData(),steps=Math.max(1,Math.ceil(Math.abs(distance)/.025));let moved=0;
    for(let i=0;i<steps;i++){const dx=-Math.sin(this.yaw)*distance/steps,dz=-Math.cos(this.yaw)*distance/steps;if(!canStand(data,p.x+dx,p.z+dz,.26)){this.speed=0;break}p.x+=dx;p.z+=dz;moved+=distance/steps;}
    this.travel+=moved;for(const wheel of this.vehicle.userData.wheels)wheel.rotation.x=-this.travel/.055;
    this.vehicle.userData.tail.rotation.y=Math.sin(this.travel*10)*.15;
    // Reuse room containment from the floor plan via a point-sized room-only probe.
    const room=data.rooms.find(r=>canStand({...data,rooms:[r],balcony:[],openings:[],walls:[],furnitureVisible:false},p.x,p.z,0));if(room)this.onRoom(room);
  }
  update(time){
    if(!this.active){this.last=0;return}const dt=this.last?Math.min((time-this.last)/1000,.05):0;this.last=time;
    const keys=new Set([...this.keys,...this.held.values()]);const throttle=Number(keys.has('KeyW')||keys.has('ArrowUp'))-Number(keys.has('KeyS')||keys.has('ArrowDown'));
    const turn=Number(keys.has('KeyA')||keys.has('ArrowLeft')||keys.has('KeyQ'))-Number(keys.has('KeyD')||keys.has('ArrowRight')||keys.has('KeyE'));
    this.yaw+=turn*dt*1.65;const target=keys.has('Space')?0:throttle*(throttle<0?.65:1.15);this.speed=THREE.MathUtils.damp(this.speed,target,keys.has('Space')?18:5,dt);
    this.advance(this.speed*dt);this.look();
  }
}
