import {test,expect} from '@playwright/test';
import {canStand} from '../src/walk.js';
import {readFileSync} from 'node:fs';

test('walk collision: doors and open kitchen connect rooms, walls and outside block movement',()=>{
  for(const id of ['existing','replanning']){
    const data=JSON.parse(readFileSync(new URL(`../public/assets/${id}.json`,import.meta.url)));
    for(const r of data.rooms)expect(canStand(data,...r.label),`${id}: ${r.name} spawn`).toBe(true);
    expect(canStand(data,12,-2)).toBe(false);
    expect(canStand(data,4.8,-2)).toBe(false);
  }
  const data=JSON.parse(readFileSync(new URL('../public/assets/replanning.json',import.meta.url)));
  for(let z=-3.8;z>=-4.9;z-=.03)expect(canStand(data,6.4,z),'office doorway').toBe(true);
  for(let z=-3.8;z>=-4.9;z-=.03)expect(canStand(data,9.7,z),'open kitchen').toBe(true);
  expect(canStand(data,7.04,-2.3)).toBe(false);
  expect(canStand(data,10.8,-4.31)).toBe(false);
});

test('walk: room jump, keyboard movement, wall collision, mouse look, exit and project change',async({page})=>{
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('/?view=walk');await page.waitForFunction(()=>window.modelReady===true);
  await expect(page.locator('#mode-walk')).toHaveAttribute('aria-selected','true');
  await expect(page.locator('#walk-hud')).toBeVisible();
  expect(await page.evaluate(()=>window.viewerCamera.position.y)).toBeCloseTo(1.6);
  await page.locator('#furniture').click();
  await page.locator('.room-row[data-room="26-34"]').click();
  await expect(page.locator('#walk-room')).toHaveText('Кабинет');
  const before=await page.evaluate(()=>window.viewerCamera.position.toArray());
  await page.keyboard.down('w');await page.waitForTimeout(500);await page.keyboard.up('w');
  expect(await page.evaluate(()=>window.viewerCamera.position.z)).toBeLessThan(before[2]-.1);
  await page.keyboard.down('d');await page.waitForTimeout(1800);await page.keyboard.up('d');
  const atWall=await page.evaluate(()=>window.viewerCamera.position.x);
  expect(atWall).toBeLessThan(6.87);expect(atWall).toBeGreaterThan(6.65);
  const canvas=page.locator('#view-3d canvas'),box=await canvas.boundingBox();
  const yaw=await page.evaluate(()=>window.viewerCamera.rotation.y);
  await page.mouse.move(box.x+box.width*.5,box.y+box.height*.5);await page.mouse.down();await page.mouse.move(box.x+box.width*.65,box.y+box.height*.5,{steps:6});await page.mouse.up();
  expect(await page.evaluate(()=>window.viewerCamera.rotation.y)).not.toBe(yaw);
  await page.screenshot({path:'test-results/walk-desktop.png',fullPage:true});
  await page.keyboard.press('Escape');await expect(page.locator('#mode-3d')).toHaveAttribute('aria-selected','true');
  await expect(page.locator('#walk-hud')).toBeHidden();
  await page.locator('.room-row[data-room="26-35"]').click();
  await expect.poll(()=>page.evaluate(()=>window.viewerCamera.position.y)).toBeCloseTo(4.85,1);
  expect(await page.evaluate(()=>window.viewerCamera.position.x)).toBeGreaterThan(-1);
  await page.locator('#mode-walk').click();await page.locator('#project-existing').click();
  await expect(page.locator('#model-loading')).toBeHidden();
  await expect(page.locator('#walk-room')).toHaveText('Прихожая');
  expect(await page.evaluate(()=>window.viewerCamera.position.y)).toBeCloseTo(1.6);
  expect(errors).toEqual([]);
});

test('mobile walk: touch buttons move and exit stays accessible',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto('/?view=walk');
  await page.waitForFunction(()=>window.modelReady===true);
  await page.locator('#furniture').click();
  await page.locator('.room-row[data-room="26-34"]').click();
  const before=await page.evaluate(()=>window.viewerCamera.position.z);
  const button=page.getByRole('button',{name:'Шаг вперёд'});const box=await button.boundingBox();
  await page.mouse.move(box.x+20,box.y+20);await page.mouse.down();await page.waitForTimeout(500);await page.mouse.up();
  expect(await page.evaluate(()=>window.viewerCamera.position.z)).toBeLessThan(before-.1);
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBe(true);
  await page.screenshot({path:'test-results/walk-mobile.png',fullPage:true});
  await page.locator('#walk-exit').click();await expect(page.locator('#walk-pad')).toBeHidden();
});
