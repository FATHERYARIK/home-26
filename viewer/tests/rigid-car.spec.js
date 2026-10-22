import {test,expect} from '@playwright/test';
import {RigidCarPhysics} from '../src/rigid-car.js';
const run=(p,seconds,input={})=>{for(let t=0;t<seconds;t+=1/120)p.step(1/120,input)};
test('real chassis rests on four spring wheels and accelerates with wheel traction',()=>{
 const p=new RigidCarPhysics();expect(p.grounded).toBe(true);expect(p.vehicle.wheelInfos).toHaveLength(4);run(p,1,{throttle:1});expect(p.z).toBeLessThan(-5.5);expect(p.speed).toBeGreaterThan(1);expect(p.chassis.quaternion.w).toBeGreaterThan(.95);for(const w of p.vehicle.wheelInfos)expect(w.suspensionLength).toBeGreaterThan(0);
});
test('free rigid body can overturn, contacts prevent floor penetration, recovery keeps location',()=>{
 const p=new RigidCarPhysics();p.chassis.quaternion.setFromEuler(0,0,Math.PI);p.chassis.position.y=.6;p.chassis.angularVelocity.z=.2;run(p,.6);expect(p.overturned).toBe(true);expect(p.chassis.position.y).toBeGreaterThan(.15);const x=p.x,z=p.z;p.recover();expect(p.overturned).toBe(false);expect(p.x).toBeCloseTo(x,2);expect(p.z).toBeCloseTo(z,2);expect(p.grounded).toBe(true);
});
test('jumps and real wall impacts transfer angular momentum without tunnelling',()=>{
 const p=new RigidCarPhysics();expect(p.jump()).toBe(true);run(p,.25);expect(p.height).toBeGreaterThan(.35);run(p,1);expect(p.height).toBeLessThan(.08);p.reset(0,0,-Math.PI/2);p.box(.65,.4,.12,.1,.8,.6);run(p,1.5,{throttle:1,boost:true});expect(p.x).toBeLessThan(.73);expect(p.hitCount).toBeGreaterThan(0);expect(Number.isFinite(p.chassis.quaternion.w)).toBe(true);
});

test('traction boost increases speed and locked brakes stop the car',()=>{
 const normal=new RigidCarPhysics(),turbo=new RigidCarPhysics();run(normal,1,{throttle:1});run(turbo,1,{throttle:1,boost:true});expect(turbo.speed).toBeGreaterThan(normal.speed+.6);expect(turbo.speed).toBeLessThan(3.2);run(turbo,2,{brake:true});expect(Math.abs(turbo.speed)).toBeLessThan(.13);
});
test('jump cannot be retriggered before the wheels land',()=>{
 const p=new RigidCarPhysics();expect(p.jump()).toBe(true);expect(p.jump()).toBe(false);run(p,.3);expect(p.jump()).toBe(false);run(p,1);expect(p.jump()).toBe(true);
});
test('flight is supported by forces and lands on the real top of furniture',()=>{
 const p=new RigidCarPhysics();p.toggleFlight();run(p,1.5);expect(p.height).toBeGreaterThan(1);run(p,2,{lift:1});expect(p.height).toBeGreaterThan(1.65);expect(p.height).toBeLessThan(1.85);p.box(p.x,.30,p.z,2,.6,2);p.toggleFlight();run(p,2);expect(p.height).toBeGreaterThan(.5);expect(p.height).toBeLessThan(.7);expect(p.grounded).toBe(true);
});
test('120 Hz substeps preserve rigid motion across frame rates and cap tab pauses',()=>{
 const a=new RigidCarPhysics(),b=new RigidCarPhysics();for(let i=0;i<30;i++)a.step(1/30,{throttle:1,steer:.3});for(let i=0;i<120;i++)b.step(1/120,{throttle:1,steer:.3});expect(a.x).toBeCloseTo(b.x,3);expect(a.z).toBeCloseTo(b.z,3);const x=a.x,z=a.z;a.step(10,{throttle:1,boost:true});expect(Math.hypot(a.x-x,a.z-z)).toBeLessThan(.35);
});
