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

test('two recognizable styled avatars have height 160 cm, can switch and walk safely',async({page})=>{
 const errors=[];page.on('pageerror',e=>errors.push(e.message));await page.goto('/?project=furnished&view=people');await page.waitForFunction(()=>window.modelReady);await expect(page.locator('#mode-people')).toHaveAttribute('aria-selected','true');
 const initial=await page.evaluate(()=>{return window.viewerPeople.people.map((p,i)=>({visible:p.visible,name:p.name,height:window.viewerPeople.heights[i],position:p.position.toArray()}))});
 expect(initial.map(p=>p.name)).toEqual(['Вы','Арина']);for(const p of initial){expect(p.visible).toBe(true);expect(p.height).toBeCloseTo(1.6,3)}
 await page.locator('.room-row[data-room="26-35"]').click();const start=await page.evaluate(()=>window.viewerPeople.people[0].position.toArray());await page.keyboard.down('w');await expect.poll(async()=>{const p=await page.evaluate(()=>window.viewerPeople.people[0].position.toArray());return Math.hypot(p[0]-start[0],p[2]-start[2])}).toBeGreaterThan(.12);await page.keyboard.up('w');
 await page.locator('[data-person="1"]').click();expect(await page.evaluate(()=>window.viewerPeople.selected)).toBe(1);await expect(page.locator('[data-person="1"]')).toHaveAttribute('aria-pressed','true');
 const state=await page.evaluate(()=>({data:window.viewerData,positions:window.viewerPeople.people.map(p=>p.position.toArray())}));for(const p of state.positions)expect(canStand(state.data,p[0],p[2],.17)).toBe(true);
 await page.screenshot({path:'test-results/couple.png'});await page.locator('#mode-drive').click();expect(await page.evaluate(()=>window.viewerPeople.people.every(p=>!p.visible))).toBe(true);await expect(page.locator('#people-actions')).toBeHidden();expect(errors).toEqual([]);
});

test('mobile couple selector and graphics quality remain usable',async({page})=>{
 await page.setViewportSize({width:390,height:844});await page.goto('/?project=furnished&view=people');await page.waitForFunction(()=>window.modelReady);await page.locator('[data-person="1"]').click();await expect(page.locator('[data-person="1"]')).toHaveAttribute('aria-pressed','true');await page.locator('#graphics-quality').selectOption('high');await expect(page.locator('#graphics-quality')).toHaveValue('high');expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);await page.screenshot({path:'test-results/couple-mobile.png'});
});
