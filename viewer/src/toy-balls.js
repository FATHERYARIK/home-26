import * as THREE from 'three';
import {canStand} from './walk.js';
// Fixed pool: no allocation or growing scene graph while firing.
export class ToyBalls{
 constructor(scene,getData){this.getData=getData;this.lastShot=-Infinity;this.shots=0;this.group=new THREE.Group();scene.add(this.group);const geo=new THREE.SphereGeometry(.055,12,8);const mats=['#efb465','#84b9c2','#b4bd87'].map(color=>new THREE.MeshStandardMaterial({color,roughness:.42}));this.balls=Array.from({length:24},(_,i)=>{const mesh=new THREE.Mesh(geo,mats[i%3]);mesh.visible=false;this.group.add(mesh);return {mesh,life:0,vx:0,vy:0,vz:0}})}
 clear(){for(const b of this.balls){b.life=0;b.mesh.visible=false}this.lastShot=-Infinity}
 fire(position,yaw,time){if(time-this.lastShot<180)return false;this.lastShot=time;const b=this.balls.find(b=>b.life<=0)||this.balls.reduce((a,b)=>a.life<b.life?a:b);b.mesh.position.set(position.x-Math.sin(yaw)*.32,position.y+.30,position.z-Math.cos(yaw)*.32);if(!canStand(this.getData(),b.mesh.position.x,b.mesh.position.z,.055,b.mesh.position.y-.055))b.mesh.position.set(position.x,position.y+.30,position.z);b.vx=-Math.sin(yaw)*4.5;b.vz=-Math.cos(yaw)*4.5;b.vy=1.6;b.life=7;b.mesh.visible=true;this.shots++;return true}
 update(dt){const data=this.getData(),steps=Math.max(1,Math.ceil(dt/(1/90))),h=dt/steps;for(const b of this.balls){if(b.life<=0)continue;b.life-=dt;if(b.life<=0){b.mesh.visible=false;continue}const p=b.mesh.position;for(let i=0;i<steps;i++){
  b.vy-=6*h;let y=p.y+b.vy*h;if(y<.055){y=.055;b.vy=Math.abs(b.vy)*.62;b.vx*=.83;b.vz*=.83}if(y>2.48){y=2.48;b.vy=-Math.abs(b.vy)*.6}
  if(canStand(data,p.x+b.vx*h,p.z,.055,y-.055))p.x+=b.vx*h;else b.vx*=-.68;
  if(canStand(data,p.x,p.z+b.vz*h,.055,y-.055))p.z+=b.vz*h;else b.vz*=-.68;
  if(y<p.y&&!canStand(data,p.x,p.z,.055,y-.055)){b.vy=Math.abs(b.vy)*.6}else p.y=y;
 }}}
}
