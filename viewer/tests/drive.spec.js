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
  await page.keyboard.down('Space');await page.waitForTimeout(300);await page.keyboard.up('Space');expect(Math.abs(await page.evaluate(()=>window.viewerDriver.speed))).toBeLessThan(.02);
  await page.locator('.room-row[data-room="26-33"]').click();await page.screenshot({path:'test-results/zefirchik-drive.png'});
  await page.keyboard.press('Escape');await expect(page.locator('#mode-3d')).toHaveAttribute('aria-selected','true');expect(await page.evaluate(()=>window.viewerDriver.vehicle.visible)).toBe(false);
  await page.locator('#mode-walk').click();expect(await page.evaluate(()=>window.viewerCamera.position.y)).toBeCloseTo(1.6);
  await page.locator('#mode-drive').click();await page.locator('#project-existing').click();await page.waitForFunction(()=>window.modelReady);expect(await page.evaluate(()=>window.viewerDriver.vehicle.visible)).toBe(true);expect(errors).toEqual([]);
});

test('mobile: gas and steering controls, no page overflow',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto('/?project=replanning&view=drive');await page.waitForFunction(()=>window.modelReady);
  expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  const start=await page.evaluate(()=>window.viewerDriver.vehicle.position.toArray());const box=await page.getByRole('button',{name:'Газ',exact:true}).boundingBox();
  await page.mouse.move(box.x+box.width/2,box.y+box.height/2);await page.mouse.down();await page.waitForTimeout(550);await page.mouse.up();
  const end=await page.evaluate(()=>window.viewerDriver.vehicle.position.toArray());expect(Math.hypot(end[0]-start[0],end[2]-start[2])).toBeGreaterThan(.05);
  await expect(page.getByRole('button',{name:'Повернуть влево',exact:true})).toBeVisible();await page.screenshot({path:'test-results/zefirchik-mobile.png'});
});
