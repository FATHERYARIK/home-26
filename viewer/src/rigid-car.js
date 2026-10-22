import * as C from 'cannon-es';
import {ShapeUtils,Vector2} from 'three';
const UP=new C.Vec3(0,1,0);
// Metres, kilograms, seconds. Four spring/damper wheel raycasts support a free rigid chassis.
export class RigidCarPhysics{
 constructor(data){
  this.world=new C.World({gravity:new C.Vec3(0,-9.81,0),allowSleep:true});this.world.broadphase=new C.SAPBroadphase(this.world);this.world.solver.iterations=12;this.world.defaultContactMaterial.friction=.5;this.world.defaultContactMaterial.restitution=.12;
  this.groundMaterial=new C.Material('surfaces');this.carMaterial=new C.Material('chassis');this.world.addContactMaterial(new C.ContactMaterial(this.groundMaterial,this.carMaterial,{friction:.45,restitution:.18,contactEquationStiffness:1e7,contactEquationRelaxation:4}));
  const floor=new C.Body({mass:0,material:this.groundMaterial,shape:new C.Plane()});floor.quaternion.setFromEuler(-Math.PI/2,0,0);this.world.addBody(floor);
  this.staticBodies=[];this.furnitureBodies=[];
  for(const wall of data?.walls||[])this.prism(wall.outer,wall.holes,0,2.6);
  // Door height is 2.1 m in the source project; lintels matter during flight.
  for(const opening of data?.openings||[]){if(opening.kind!=='door')continue;const [a,b]=[opening.a,opening.b],dx=b[0]-a[0],dz=b[1]-a[1],body=this.box((a[0]+b[0])/2,2.35,(a[1]+b[1])/2,Math.hypot(dx,dz),.5,.105);body.quaternion.setFromAxisAngle(UP,-Math.atan2(dz,dx));body.aabbNeedsUpdate=true;}
  if(data?.furnitureVisible!==false)for(const item of data?.furniture?.items||[]){if(!item.block)continue;const body=new C.Body({mass:0,material:this.groundMaterial,position:new C.Vec3(item.x,0,-item.y)});for(const p of item.parts){if(p.shape==='light'||p.w*p.d*p.h<.00002)continue;body.addShape(new C.Box(new C.Vec3(p.w/2,p.h/2,p.d/2)),new C.Vec3(p.x+p.w/2,p.z+p.h/2,-p.y-p.d/2))}if(body.shapes.length){this.world.addBody(body);this.furnitureBodies.push(body)}}
  // Ceiling is an actual collider, so flight cannot leave the apartment vertically.
  this.box(6,2.69,-4.5,15,.18,13);
  this.chassis=new C.Body({mass:1.6,material:this.carMaterial,linearDamping:.12,angularDamping:.28,allowSleep:false});this.chassis.addShape(new C.Box(new C.Vec3(.125,.045,.20)));this.chassis.addShape(new C.Box(new C.Vec3(.075,.115,.075)),new C.Vec3(0,.145,.015));this.chassis.addShape(new C.Sphere(.075),new C.Vec3(0,.27,0));
  this.vehicle=new C.RaycastVehicle({chassisBody:this.chassis,indexRightAxis:0,indexUpAxis:1,indexForwardAxis:2});
  for(const x of [-.139,.139])for(const z of [-.135,.135])this.vehicle.addWheel({radius:.055,directionLocal:new C.Vec3(0,-1,0),axleLocal:new C.Vec3(1,0,0),chassisConnectionPointLocal:new C.Vec3(x,-.025,z),suspensionRestLength:.08,suspensionStiffness:85,dampingRelaxation:3.0,dampingCompression:4.8,maxSuspensionForce:35,maxSuspensionTravel:.045,frictionSlip:2.5,rollInfluence:.30,isFrontWheel:z<0});
  this.vehicle.addToWorld(this.world);this.up=new C.Vec3();this.forward=new C.Vec3();this.force=new C.Vec3();this.steer=0;this.pedestrianBodies=[];this.reset(6,-5,0);
  this.chassis.addEventListener('collide',event=>{const strength=Math.abs(event.contact.getImpactVelocityAlongNormal());if(strength>.4&&this.cooldown<=0){this.hitCount++;this.impact=Math.min(1,strength/2);this.cooldown=.18}});
 }
 box(x,y,z,w,h,d){const b=new C.Body({mass:0,material:this.groundMaterial,shape:new C.Box(new C.Vec3(w/2,h/2,d/2)),position:new C.Vec3(x,y,z)});this.world.addBody(b);this.staticBodies.push(b);return b}
 prism(outer,holes=[],bottom=0,top=2.6){const contour=outer.map(p=>new Vector2(...p)),cuts=holes.map(r=>r.map(p=>new Vector2(...p)));const triangles=ShapeUtils.triangulateShape(contour,cuts),points=[...contour,...cuts.flat()];for(const tri of triangles){let [a,b,c]=tri.map(i=>points[i]);if((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)<0)[b,c]=[c,b];const area=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);if(area<1e-8)continue;const center=new C.Vec3((a.x+b.x+c.x)/3,(bottom+top)/2,(a.y+b.y+c.y)/3),vertices=[];for(const y of [bottom,top])for(const p of [a,b,c])vertices.push(new C.Vec3(p.x-center.x,y-center.y,p.y-center.z));const shape=new C.ConvexPolyhedron({vertices,faces:[[0,1,2],[3,5,4],[0,3,4,1],[1,4,5,2],[2,5,3,0]]});const body=new C.Body({mass:0,material:this.groundMaterial,shape,position:center});this.world.addBody(body);this.staticBodies.push(body)}}
 get x(){return this.chassis.position.x}set x(v){this.chassis.position.x=v}
 get z(){return this.chassis.position.z}set z(v){this.chassis.position.z=v}
 get height(){const h=this.chassis.position.y-.13;return !this.flying&&this.grounded&&h<.015?0:Math.max(0,h)}set height(v){this.chassis.position.y=v+.13}
 get yaw(){this.chassis.quaternion.vmult(new C.Vec3(0,0,-1),this.forward);return Math.atan2(-this.forward.x,-this.forward.z)}set yaw(v){this.chassis.quaternion.setFromAxisAngle(UP,v)}
 get vx(){return this.chassis.velocity.x}set vx(v){this.chassis.velocity.x=v}
 get vz(){return this.chassis.velocity.z}set vz(v){this.chassis.velocity.z=v}
 get vy(){return this.chassis.velocity.y}set vy(v){this.chassis.velocity.y=v}
 get speed(){this.chassis.quaternion.vmult(new C.Vec3(0,0,-1),this.forward);return this.chassis.velocity.dot(this.forward)}
 get grounded(){return this.vehicle.numWheelsOnGround>=2&&!this.flying&&this.jumpLock<=0}
 get overturned(){this.chassis.quaternion.vmult(UP,this.up);return this.up.y<.15}
 reset(x,z,yaw=0){this.chassis.position.set(x,.20,z);this.chassis.quaternion.setFromAxisAngle(UP,yaw);this.chassis.velocity.setZero();this.chassis.angularVelocity.setZero();this.chassis.force.setZero();this.chassis.torque.setZero();this.chassis.aabbNeedsUpdate=true;this.chassis.wakeUp();Object.assign(this,{flying:false,flightTarget:1.15,boostActive:false,impact:0,landing:0,hitCount:0,jumpCount:0,cooldown:0,travel:0,steer:0,jumpLock:0});for(const w of this.vehicle.wheelInfos){w.rotation=0;w.engineForce=0;w.brake=.1;w.steering=0}for(let i=0;i<30;i++)this.world.step(1/120)}
 recover(){const x=this.x,z=this.z,yaw=this.yaw;this.reset(x,z,yaw)}
 jump(){if(!this.grounded||this.overturned)return false;this.chassis.applyImpulse(new C.Vec3(0,4.8,0));this.jumpCount++;this.jumpLock=.22;return true}
 toggleFlight(){this.flying=!this.flying;this.flightTarget=Math.max(1.15,Math.min(1.8,this.height));return this.flying}
 setPedestrians(positions){while(this.pedestrianBodies.length<positions.length){const b=new C.Body({mass:0,type:C.Body.KINEMATIC,material:this.groundMaterial,shape:new C.Cylinder(.18,.18,1.60,10)});this.world.addBody(b);this.pedestrianBodies.push(b)}positions.forEach((p,i)=>{const b=this.pedestrianBodies[i];b.position.set(p.x,.80,p.z);b.aabbNeedsUpdate=true})}
 move(dx,dz,canMove){const steps=Math.ceil(Math.hypot(dx,dz)/.02);for(let i=0;i<steps;i++){if(!canMove(this.x+dx/steps,this.z+dz/steps,this.height))break;this.x+=dx/steps;this.z+=dz/steps}this.chassis.aabbNeedsUpdate=true}
 step(dt,input){const count=Math.max(1,Math.ceil(Math.min(.1,Math.max(0,dt))*120)),h=Math.min(.1,Math.max(0,dt))/count;if(!h)return;for(let n=0;n<count;n++){
  this.jumpLock=Math.max(0,this.jumpLock-h);this.impact=Math.max(0,this.impact-h*3);this.landing=Math.max(0,this.landing-h*4);this.cooldown=Math.max(0,this.cooldown-h);this.boostActive=!!input.boost&&!input.brake&&input.throttle>0&&!this.overturned;
  this.steer+=(Math.max(-1,Math.min(1,input.steer||0))*.55-this.steer)*(1-Math.exp(-12*h));const speed=this.speed,max=this.boostActive?2.8:1.65,throttle=input.brake?0:input.throttle||0;
  const drive=throttle>0?Math.max(0,1-speed/max):Math.max(0,1+speed/.85),engine=throttle*(this.boostActive?5.8:3.2)*1.6/2*drive;
  this.vehicle.wheelInfos.forEach((w,i)=>{this.vehicle.setSteeringValue(w.isFrontWheel?this.steer:0,i);this.vehicle.applyEngineForce(this.overturned?0:engine,i);this.vehicle.setBrake(input.brake ? .075 : throttle ? 0 : .0025,i)});
  if(this.flying){this.flightTarget=Math.max(.65,Math.min(1.8,this.flightTarget+(input.lift||0)*h));this.force.set(0,1.6*(9.81+(this.flightTarget-this.height)*28-this.vy*8),0);this.chassis.applyForce(this.force);this.chassis.quaternion.vmult(new C.Vec3(0,0,-1),this.forward);this.forward.scale(throttle*4,this.force);this.chassis.applyForce(this.force);this.chassis.quaternion.vmult(UP,this.up);this.up.cross(UP,this.force);this.force.scale(1.5,this.force);this.chassis.torque.vadd(this.force,this.chassis.torque);this.chassis.torque.y+=(input.steer||0)*.45-this.chassis.angularVelocity.y*.25;this.chassis.torque.x-=this.chassis.angularVelocity.x*.2;this.chassis.torque.z-=this.chassis.angularVelocity.z*.2;}
  const oldVy=this.vy,oldGround=this.grounded;this.world.step(h);if(!oldGround&&this.grounded)this.landing=Math.min(1,Math.abs(oldVy)/3);this.travel+=this.speed*h;if(input.brake&&this.grounded&&Math.hypot(this.vx,this.vz)<.13){this.vx=0;this.vz=0;this.chassis.angularVelocity.y*=Math.exp(-12*h)}
  const planar=Math.hypot(this.vx,this.vz);if(planar>3.2){this.vx*=3.2/planar;this.vz*=3.2/planar}if(this.chassis.position.y<-.5)this.recover();
 }}
}
