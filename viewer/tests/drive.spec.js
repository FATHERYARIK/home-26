import {test,expect} from '@playwright/test';
import {canStand} from '../src/walk.js';

test('Zefirchik: chase camera, steering, collision, room jumps and exit',async({page})=>{
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('/?project=furnished&view=drive');await page.waitForFunction(()=>window.modelReady);
  await expect(page.locator('#mode-drive')).toHaveAttribute('aria-selected','true');
  await expect(page.locator('#walk-height')).toHaveText('Зефирчик · кабриолет');
  for(const id of ['26-32','26-33','26-34','26-35','36','37','38']){
    await page.locator(`.room-row[data-room="${id}"]`).click();
    const state=await page.evaluate(()=>({data:window.viewerData,position:window.viewerDriver.vehicle.position.toArray(),camera:window.viewerCamera.position.toArray(),visible:window.viewerDriver.vehicle.visible}));
    expect(state.visible).toBe(true);expect(canStand(state.data,state.position[0],state.position[2],.26),id).toBe(true);
    expect(Math.hypot(state.camera[0]-state.position[0],state.camera[2]-state.position[2])).toBeGreaterThan(.2);
  }
  await page.locator('.room-row[data-room="26-35"]').click();
  const before=await page.evaluate(()=>window.viewerDriver.vehicle.position.toArray());
  await page.keyboard.down('w');await expect.poll(async()=>{const p=await page.evaluate(()=>window.viewerDriver.vehicle.position.toArray());return Math.hypot(p[0]-before[0],p[2]-before[2])},{timeout:10000}).toBeGreaterThan(.12);await page.keyboard.up('w');
  const after=await page.evaluate(()=>window.viewerDriver.vehicle.position.toArray());expect(Math.hypot(after[0]-before[0],after[2]-before[2])).toBeGreaterThan(.08);
  const yaw=await page.evaluate(()=>window.viewerDriver.yaw);await page.keyboard.down('a');await expect.poll(()=>page.evaluate(()=>window.viewerDriver.yaw),{timeout:5000}).toBeGreaterThan(yaw+.15);await page.keyboard.up('a');expect(await page.evaluate(()=>window.viewerDriver.yaw)).toBeGreaterThan(yaw+.1);
  // A long advance must stop before a wall or furniture, including after turning.
  await page.evaluate(()=>window.viewerDriver.advance(20));
  expect(await page.evaluate(()=>{const d=window.viewerDriver;return Number.isFinite(d.vehicle.position.x)})).toBe(true);
  const stopped=await page.evaluate(()=>({data:window.viewerData,p:window.viewerDriver.vehicle.position.toArray()}));expect(canStand(stopped.data,stopped.p[0],stopped.p[2],.26)).toBe(true);
  await page.keyboard.down('Shift');await expect.poll(async()=>Math.abs(await page.evaluate(()=>window.viewerDriver.speed))).toBeLessThan(.02);await page.keyboard.up('Shift');
  await page.locator('.room-row[data-room="26-33"]').click();await page.screenshot({path:'test-results/zefirchik-drive.png'});
  await page.keyboard.press('Escape');await expect(page.locator('#mode-3d')).toHaveAttribute('aria-selected','true');expect(await page.evaluate(()=>window.viewerDriver.vehicle.visible)).toBe(false);
  await page.locator('#mode-walk').click();expect(await page.evaluate(()=>window.viewerCamera.position.y)).toBeCloseTo(1.6);
  await page.locator('#mode-drive').click();await page.locator('#project-existing').click();await page.waitForFunction(()=>window.modelReady);expect(await page.evaluate(()=>window.viewerDriver.vehicle.visible)).toBe(true);expect(errors).toEqual([]);
});

test('mobile: gas and steering controls, no page overflow',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto('/?project=replanning&view=drive');await page.waitForFunction(()=>window.modelReady);
  expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  await page.locator('#drive-more summary').click();await page.locator('[data-drive-action=mouse]').click();const start=await page.evaluate(()=>window.viewerDriver.vehicle.position.toArray());const box=await page.getByRole('button',{name:'Газ',exact:true}).boundingBox();
  await page.mouse.move(box.x+box.width/2,box.y+box.height/2);await page.mouse.down();await page.waitForTimeout(550);await page.mouse.up();
  const end=await page.evaluate(()=>window.viewerDriver.vehicle.position.toArray());expect(Math.hypot(end[0]-start[0],end[2]-start[2])).toBeGreaterThan(.05);
  await expect(page.getByRole('button',{name:'Повернуть влево',exact:true})).toBeVisible();await page.screenshot({path:'test-results/zefirchik-mobile.png'});
});

test('mouse driving, camera orbit, jump, impact and reset',async({page})=>{
  await page.goto('/?project=replanning&view=drive');await page.waitForFunction(()=>window.modelReady);await page.locator('.room-row[data-room="26-35"]').click();
  await page.locator('#drive-more summary').click();await page.locator('[data-drive-action=mouse]').click();const start=await page.evaluate(()=>window.viewerDriver.vehicle.position.toArray());
  const target=await page.evaluate(()=>{const d=window.viewerDriver,c=window.viewerCamera,p=d.vehicle.position;const v=c.position.clone().set(p.x-Math.sin(d.yaw)*.8,0,p.z-Math.cos(d.yaw)*.8).project(c);const r=document.querySelector('#view-3d canvas').getBoundingClientRect();return {x:r.x+(v.x+1)*r.width/2,y:r.y+(1-v.y)*r.height/2}});
  await page.mouse.move(target.x,target.y);await page.mouse.down();await expect.poll(async()=>{const p=await page.evaluate(()=>window.viewerDriver.vehicle.position.toArray());return Math.hypot(p[0]-start[0],p[2]-start[2])},{timeout:10000}).toBeGreaterThan(.12);await page.mouse.up();
  const yaw=await page.evaluate(()=>window.viewerDriver.yaw);const box=await page.locator('#view-3d canvas').boundingBox();await page.mouse.move(box.x+box.width*.5,box.y+box.height*.5);await page.mouse.down({button:'right'});await page.mouse.move(box.x+box.width*.65,box.y+box.height*.5,{steps:8});await page.mouse.up({button:'right'});expect(Math.abs(await page.evaluate(()=>window.viewerDriver.orbitYaw))).toBeGreaterThan(.2);expect(await page.evaluate(()=>window.viewerDriver.yaw)).toBeCloseTo(yaw,2);
  await page.keyboard.press('Space');await expect.poll(()=>page.evaluate(()=>window.viewerDriver.physics.height),{timeout:10000}).toBeGreaterThan(.08);const jumps=await page.evaluate(()=>window.viewerDriver.physics.jumpCount);await page.keyboard.press('Space');expect(await page.evaluate(()=>window.viewerDriver.physics.jumpCount)).toBe(jumps);
  await page.screenshot({path:'test-results/zefirchik-jump.png'});await expect.poll(()=>page.evaluate(()=>window.viewerDriver.physics.grounded),{timeout:10000}).toBe(true);
  await page.evaluate(()=>{const d=window.viewerDriver;d.physics.reset(4.25,-2.25,-Math.PI/2);d.syncVisual(.016,0,0)});await page.keyboard.down('w');await expect.poll(()=>page.evaluate(()=>window.viewerDriver.physics.hitCount),{timeout:10000}).toBeGreaterThan(0);await page.keyboard.up('w');expect(await page.evaluate(()=>{const b=window.viewerDriver.physics.chassis;b.updateAABB();return b.aabb.upperBound.x})).toBeLessThan(4.64);
  await page.keyboard.press('r');expect(await page.evaluate(()=>window.viewerDriver.physics.height)).toBe(0);expect(await page.evaluate(()=>window.viewerDriver.physics.hitCount)).toBe(0);await expect(page.locator('#drive-speed')).toBeVisible();
});

test('mobile jump and brake buttons work and disappear outside driving mode',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto('/?project=replanning&view=drive');await page.waitForFunction(()=>window.modelReady);
  await page.getByRole('button',{name:'Прыжок',exact:true}).click();await expect.poll(()=>page.evaluate(()=>window.viewerDriver.physics.height),{timeout:10000}).toBeGreaterThan(.06);
  await expect(page.getByRole('button',{name:'Тормоз',exact:true})).toBeVisible();expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);await page.screenshot({path:'test-results/zefirchik-physics-mobile.png'});
  await page.locator('#mode-walk').click();await expect(page.locator('#drive-actions')).toBeHidden();
});

test('keyboard takes priority over mouse and camera can be reset',async({page})=>{
  await page.goto('/?project=furnished&view=drive');await page.waitForFunction(()=>window.modelReady);
  await page.locator('#drive-more summary').click();await page.locator('[data-drive-action=mouse]').click();await page.locator('#view-3d canvas').scrollIntoViewIfNeeded();const box=await page.locator('#view-3d canvas').boundingBox();
  await page.mouse.move(box.x+box.width*.5,box.y+box.height*.5);await page.mouse.down();
  expect(await page.evaluate(()=>!!window.viewerDriver.mouseDrive)).toBe(true);
  await page.keyboard.down('w');expect(await page.evaluate(()=>window.viewerDriver.mouseDrive)).toBe(null);await page.keyboard.up('w');await page.mouse.up();
  await page.evaluate(()=>{window.viewerDriver.orbitYaw=1.2;window.viewerDriver.pitch=.3});
  await page.locator('[data-drive-action="camera"]').click();expect(await page.evaluate(()=>window.viewerDriver.orbitYaw)).toBe(0);
});

test('flight and turbo controls expose height and flame without leaving the apartment',async({page})=>{
 await page.goto('/?project=furnished&view=drive');await page.waitForFunction(()=>window.modelReady);await page.locator('.room-row[data-room="26-35"]').click();
 await page.locator('[data-drive-action=flight]').click();await expect(page.locator('[data-drive-action=flight]')).toHaveAttribute('aria-pressed','true');await expect(page.locator('[data-drive-action=up]')).toBeVisible();await expect.poll(()=>page.evaluate(()=>window.viewerDriver.physics.height)).toBeGreaterThan(.7);
 await page.keyboard.down('b');await page.keyboard.down('w');await expect.poll(()=>page.evaluate(()=>window.viewerDriver.model.userData.flame.visible)).toBe(true);await page.keyboard.up('b');await page.keyboard.up('w');await expect.poll(()=>page.evaluate(()=>window.viewerDriver.model.userData.flame.visible)).toBe(false);
 expect(await page.evaluate(()=>{const d=window.viewerDriver;d.physics.height=1.8;d.syncVisual(.016,0,0);d.cameraSnap=true;d.look();return window.viewerCamera.position.y})).toBeLessThanOrEqual(2.35);
 await page.locator('[data-drive-action=flight]').click();await expect(page.locator('[data-drive-action=up]')).toBeHidden();await page.keyboard.press('r');expect(await page.evaluate(()=>window.viewerDriver.physics.flying)).toBe(false);expect(await page.evaluate(()=>window.viewerDriver.physics.height)).toBe(0);
});
