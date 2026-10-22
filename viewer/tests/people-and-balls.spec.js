import {test,expect} from '@playwright/test';
import {canStand} from '../src/walk.js';

test('left drag rotates the camera; click and C shoot pooled bouncing balls',async({page})=>{
 await page.goto('/?project=furnished&view=drive');await page.waitForFunction(()=>window.modelReady);await page.locator('#view-3d canvas').scrollIntoViewIfNeeded();const box=await page.locator('#view-3d canvas').boundingBox(),x=box.x+box.width*.5,y=box.y+box.height*.5;
 const before=await page.evaluate(()=>({yaw:window.viewerDriver.yaw,orbit:window.viewerDriver.orbitYaw,shots:window.viewerDriver.balls.shots}));await page.mouse.move(x,y);await page.mouse.down();await page.mouse.move(x+85,y-15,{steps:10});await page.mouse.up();
 expect(Math.abs(await page.evaluate(()=>window.viewerDriver.orbitYaw)-before.orbit)).toBeGreaterThan(.2);expect(await page.evaluate(()=>window.viewerDriver.yaw)).toBeCloseTo(before.yaw,2);expect(await page.evaluate(()=>window.viewerDriver.balls.shots)).toBe(before.shots);
 await page.mouse.click(x,y);await expect.poll(()=>page.evaluate(()=>window.viewerDriver.balls.shots)).toBeGreaterThan(before.shots);await page.waitForTimeout(200);await page.keyboard.press('c');expect(await page.evaluate(()=>window.viewerDriver.balls.shots)).toBeGreaterThan(before.shots+1);
 const pool=await page.evaluate(()=>{const d=window.viewerDriver;for(let i=0;i<40;i++)d.balls.fire(d.vehicle.position,d.yaw,performance.now()+300+i*200);return {count:d.balls.balls.length,meshes:d.balls.group.children.length}});expect(pool).toEqual({count:24,meshes:24});
 await page.keyboard.press('r');expect(await page.evaluate(()=>window.viewerDriver.balls.balls.filter(b=>b.mesh.visible).length)).toBe(0);
});

test('both 160 cm characters walk autonomously inside Zefirchik and disappear outside it',async({page})=>{
 const errors=[];page.on('pageerror',e=>errors.push(e.message));await page.goto('/?project=furnished&view=drive');await page.waitForFunction(()=>window.modelReady);await expect(page.locator('#mode-people')).toHaveCount(0);
 const initial=await page.evaluate(()=>window.viewerPeople.people.map(p=>({visible:p.visible,name:p.name,height:p.userData.height,position:p.position.toArray()})));
 expect(initial.map(p=>p.name)).toEqual(['Вы','Арина']);for(const p of initial){expect(p.visible).toBe(true);expect(p.height).toBe(1.6)}
 await expect.poll(async()=>page.evaluate(starts=>window.viewerPeople.people.map((p,i)=>Math.hypot(p.position.x-starts[i][0],p.position.z-starts[i][2])).filter(d=>d>.12).length,initial.map(p=>p.position)),{timeout:12000}).toBe(2);
 const state=await page.evaluate(()=>({data:window.viewerData,positions:window.viewerPeople.people.map(p=>p.position.toArray()),plans:window.viewerPeople.plans}));for(const p of state.positions)expect(canStand(state.data,p[0],p[2],.20)).toBe(true);expect(state.plans).toBeGreaterThan(1);
 await page.screenshot({path:'test-results/autonomous-people.png'});await page.locator('#mode-walk').click();expect(await page.evaluate(()=>window.viewerPeople.people.every(p=>!p.visible))).toBe(true);expect(errors).toEqual([]);
});

test('mobile lighting, real roll and recover controls remain usable',async({page})=>{
 await page.setViewportSize({width:390,height:844});await page.goto('/?project=furnished&view=people');await page.waitForFunction(()=>window.modelReady);await expect(page.locator('#mode-drive')).toHaveAttribute('aria-selected','true');
 await page.locator('#lighting-mood').selectOption('evening');await expect(page.locator('#lighting-mood')).toHaveValue('evening');
 await page.evaluate(()=>{const p=window.viewerDriver.physics;p.chassis.quaternion.setFromEuler(0,0,Math.PI);p.chassis.position.y=.7;p.chassis.velocity.setZero();p.chassis.angularVelocity.setZero()});await expect.poll(()=>page.evaluate(()=>window.viewerDriver.physics.overturned)).toBe(true);
 await page.locator('[data-drive-action=recover]').click();await expect.poll(()=>page.evaluate(()=>window.viewerDriver.physics.overturned)).toBe(false);await page.locator('#drive-more summary').click();await page.locator('[data-drive-action=lights]').click();expect(await page.evaluate(()=>window.viewerDriver.headlights)).toBe(false);
 expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);await page.screenshot({path:'test-results/dynamic-lighting-mobile.png'});
});
