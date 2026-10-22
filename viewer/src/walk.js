import * as THREE from 'three';

function inside(p, ring) {
  let hit=false;
  for(let i=0,j=ring.length-1;i<ring.length;j=i++) {
    const a=ring[i],b=ring[j];
    if((a[1]>p[1])!==(b[1]>p[1]) && p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0])hit=!hit;
  }
  return hit;
}
function segmentDistance(p,a,b) {
  const dx=b[0]-a[0],dy=b[1]-a[1],length=dx*dx+dy*dy;
  const t=length?Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/length)):0;
  return Math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy);
}

// Navigation uses the same metre coordinates and doorway cuts as the plan.
export function canStand(data,x,z,radius=.12) {
  const points=[[x,z]];
  for(let i=0;i<12;i++)points.push([x+Math.cos(i*Math.PI/6)*radius,z+Math.sin(i*Math.PI/6)*radius]);
  return points.every(p=>{
    const onFloor=data.rooms.some(r=>inside(p,r.polygon)) || data.balcony.some(b=>inside(p,b.outer)) ||
      data.openings.some(o=>o.kind==='door'&&segmentDistance(p,o.a,o.b)<.65);
    return onFloor&&!data.walls.some(w=>inside(p,w.outer)&&!w.holes.some(h=>inside(p,h)))&&!(data.furnitureVisible!==false&&data.furniture?.items.some(o=>o.block&&o.footprints.some(r=>inside([p[0],-p[1]],r))));
  });
}

export class WalkController {
  constructor(camera,canvas,getData,onRoom) {
    Object.assign(this,{camera,canvas,getData,onRoom,active:false,yaw:0,pitch:0});
    this.keys=new Set();this.held=new Map();this.last=0;
    canvas.addEventListener('keydown',e=>{
      if(!this.active||e.ctrlKey||e.metaKey||e.altKey||!['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','KeyQ','KeyE'].includes(e.code))return;
      e.preventDefault();e.stopPropagation();this.keys.add(e.code);
    });
    window.addEventListener('keyup',e=>this.keys.delete(e.code));
    window.addEventListener('blur',()=>this.clear());
    canvas.addEventListener('blur',()=>this.clear());
    document.addEventListener('visibilitychange',()=>{if(document.hidden)this.clear()});
    canvas.addEventListener('pointerdown',e=>this.pointerDown(e));
    canvas.addEventListener('pointermove',e=>this.pointerMove(e));
    for(const type of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(type,e=>this.pointerEnd(e));
    document.querySelectorAll('[data-walk-key]').forEach(button=>{
      button.addEventListener('pointerdown',e=>{if(!this.active)return;e.preventDefault();button.setPointerCapture(e.pointerId);this.held.set(e.pointerId,button.dataset.walkKey)});
      const release=e=>this.held.delete(e.pointerId);
      button.addEventListener('pointerup',release);button.addEventListener('pointercancel',release);button.addEventListener('lostpointercapture',release);
      button.addEventListener('click',e=>{if(this.active&&e.detail===0)this.moveBy(button.dataset.walkKey,.2)});
    });
  }
  pointerDown(e){
    if(!this.active||e.button!==0)return;
    this.canvas.focus({preventScroll:true});this.drag={id:e.pointerId,x:e.clientX,y:e.clientY};this.canvas.setPointerCapture(e.pointerId);
  }
  pointerMove(e){
    if(!this.active||this.drag?.id!==e.pointerId)return;
    this.yaw-=(e.clientX-this.drag.x)*.004;this.pitch=Math.max(-1.05,Math.min(1.05,this.pitch-(e.clientY-this.drag.y)*.003));
    this.drag.x=e.clientX;this.drag.y=e.clientY;this.look();
  }
  pointerEnd(e){if(this.drag?.id===e.pointerId)this.drag=null}
  clear(){this.keys.clear();this.held.clear();this.drag=null;this.last=0}
  look(){this.camera.rotation.set(this.pitch,this.yaw,0,'YXZ')}
  enter(room){this.active=true;this.clear();this.camera.fov=68;this.camera.updateProjectionMatrix();this.teleport(room);this.canvas.focus({preventScroll:true})}
  leave(){this.active=false;this.clear();this.camera.fov=38;this.camera.updateProjectionMatrix()}
  teleport(room){
    const data=this.getData();const spawn=data.furnitureVisible!==false?data.furniture?.spawns?.[room.id]:null;let point=spawn?[spawn.point[0],-spawn.point[1]]:room.label;
    if(!canStand(data,...point)) {
      const xs=room.polygon.map(p=>p[0]),zs=room.polygon.map(p=>p[1]);
      const candidates=[];for(let x=Math.min(...xs)+.16;x<Math.max(...xs);x+=.16)for(let z=Math.min(...zs)+.16;z<Math.max(...zs);z+=.16){if(inside([x,z],room.polygon)&&canStand(data,x,z))candidates.push([x,z])}candidates.sort((a,b)=>Math.hypot(a[0]-point[0],a[1]-point[1])-Math.hypot(b[0]-point[0],b[1]-point[1]));point=candidates[0]||point;
    }
    this.camera.position.set(point[0],1.6,point[1]);this.yaw=spawn?.target?Math.atan2(-(spawn.target[0]-point[0]),spawn.target[1]+point[1]):0;this.pitch=-.06;this.look();this.onRoom(room);
  }
  moveBy(key,distance){
    if(key==='KeyQ'||key==='KeyE'){this.yaw+=(key==='KeyQ'?1:-1)*distance;this.look();return}
    let forward=0,side=0;
    if(['KeyW','ArrowUp'].includes(key))forward=1;
    if(['KeyS','ArrowDown'].includes(key))forward=-1;
    if(['KeyA','ArrowLeft'].includes(key))side=-1;
    if(['KeyD','ArrowRight'].includes(key))side=1;
    this.move(forward,side,distance);
  }
  move(forward,side,distance){
    const magnitude=Math.hypot(forward,side);if(!magnitude)return;
    const dx=(-Math.sin(this.yaw)*forward+Math.cos(this.yaw)*side)*distance/magnitude;
    const dz=(-Math.cos(this.yaw)*forward-Math.sin(this.yaw)*side)*distance/magnitude;
    const data=this.getData(),steps=Math.max(1,Math.ceil(Math.hypot(dx,dz)/.035));
    for(let i=0;i<steps;i++) {
      if(canStand(data,this.camera.position.x+dx/steps,this.camera.position.z))this.camera.position.x+=dx/steps;
      if(canStand(data,this.camera.position.x,this.camera.position.z+dz/steps))this.camera.position.z+=dz/steps;
    }
    const room=data.rooms.find(r=>inside([this.camera.position.x,this.camera.position.z],r.polygon));if(room)this.onRoom(room);
  }
  update(time){
    if(!this.active){this.last=0;return}
    const dt=this.last?Math.min((time-this.last)/1000,.05):0;this.last=time;
    const keys=new Set([...this.keys,...this.held.values()]);
    const forward=Number(keys.has('KeyW')||keys.has('ArrowUp'))-Number(keys.has('KeyS')||keys.has('ArrowDown'));
    const side=Number(keys.has('KeyD')||keys.has('ArrowRight'))-Number(keys.has('KeyA')||keys.has('ArrowLeft'));
    this.yaw+=(Number(keys.has('KeyQ'))-Number(keys.has('KeyE')))*dt*1.3;this.look();this.move(forward,side,dt*1.35);
  }
}
