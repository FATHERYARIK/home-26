import {test,expect} from '@playwright/test';
import {CarPhysics} from '../src/drive-physics.js';
const open=()=>true;
function run(car,seconds,input,canMove=open,dt=1/120){for(let t=0;t<seconds-1e-8;t+=dt)car.step(dt,input,canMove)}

test('acceleration, coasting and braking have distinct behaviour',()=>{
  const car=new CarPhysics();run(car,.7,{throttle:1});const speed=car.speed;expect(speed).toBeGreaterThan(1);
  run(car,.15,{});expect(car.speed).toBeGreaterThan(.5);expect(car.speed).toBeLessThan(speed);
  run(car,.4,{throttle:1,brake:true});expect(Math.abs(car.speed)).toBeLessThan(.01);
});
test('swept wall collision rebounds without tunnelling',()=>{
  const car=new CarPhysics();car.reset(0,0,-Math.PI/2);let rebounded=false;
  for(let i=0;i<90;i++){car.step(1/60,{throttle:1},x=>x<.8);expect(car.x).toBeLessThan(.8);if(car.hitCount&&car.vx<0)rebounded=true}
  expect(car.hitCount).toBeGreaterThan(0);expect(rebounded).toBe(true);
  car.vx=10;car.move(20,0,x=>x<.8);expect(car.x).toBeLessThan(.8);
});
test('jump uses gravity, rejects double jump and lands on the floor',()=>{
  const car=new CarPhysics();expect(car.jump()).toBe(true);run(car,.25,{});expect(car.height).toBeGreaterThan(.4);expect(car.jump()).toBe(false);
  run(car,1,{});expect(car.height).toBe(0);expect(car.vy).toBe(0);expect(car.grounded).toBe(true);expect(car.jumpCount).toBe(1);expect(car.jump()).toBe(true);
});
test('fixed substeps keep steering stable across frame rates and cap long pauses',()=>{
  const a=new CarPhysics(),b=new CarPhysics();run(a,1,{throttle:1,steer:.4},open,1/30);run(b,1,{throttle:1,steer:.4},open,1/120);
  expect(a.x).toBeCloseTo(b.x,3);expect(a.z).toBeCloseTo(b.z,3);expect(a.yaw).toBeCloseTo(b.yaw,3);
  const x=a.x,z=a.z;a.step(10,{throttle:1},open);expect(Math.hypot(a.x-x,a.z-z)).toBeLessThan(.18);
});
