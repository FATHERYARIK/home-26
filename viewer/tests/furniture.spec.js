import {test,expect} from '@playwright/test';
import {canStand} from '../src/walk.js';
import {readFileSync} from 'node:fs';

test('furniture: all requested zones, clear aisles and safe room spawn points',()=>{
  const data=JSON.parse(readFileSync(new URL('../public/assets/furnished.json',import.meta.url)));
  data.furniture=JSON.parse(readFileSync(new URL('../public/assets/furnished-furniture.json',import.meta.url)));
  const ids=new Set(data.furniture.items.map(o=>o.id));
  for(const id of ['fridge','oven','sink','dishwasher','prep','upper-a','upper-window','boiler-gas-pipe','fridge-upper','hood-upper','boiler','boiler-flue-cover','boiler-cabinet','meter','tv','sofa','dining','hall-niche','hall-shoes','hall-coats','mirror-hall','office-desk','office-pouf','office-tv','office-console','bed','bedroom-wardrobe','vanity','bedside','vanity-tower','bedroom-desk','toilet','wc-basin','bath','bath-niche-storage','bath-vanity','laundry','laundry-tower','tv-niche-library','hall-niche-library','kitchen-end-infill','cat-food','cat-water','cat-litter','cat-scratcher'])expect(ids.has(id),id).toBe(true);
  for(const [room,spawn] of Object.entries(data.furniture.spawns))expect(canStand(data,spawn.point[0],-spawn.point[1]),room).toBe(true);
  const sofa=data.furniture.items.find(o=>o.id==='sofa'),table=data.furniture.items.find(o=>o.id==='dining'),tv=data.furniture.items.find(o=>o.id==='tv');
  const byId=Object.fromEntries(data.furniture.items.map(o=>[o.id,o]));
  expect(byId['hall-niche'].d).toBe(2);expect(byId['hall-niche'].h).toBe(2.6);expect(byId['hall-niche'].w).toBe(.75);
  expect(ids.has('bath-tower')).toBe(false);expect(byId['bath-vanity'].d).toBe(1.45);
  expect(byId.bath.d).toBe(1.6);expect(byId.bath.w).toBe(.75);expect(byId['bedroom-desk'].y).toBeLessThan(.1);
  expect(byId['vanity'].x).toBe(4.32);expect(byId['cat-water'].room).toBe('26-32');expect(byId['boiler-flue'].connection.duct).toBe('duct_bottom');
  expect(byId['office-desk'].d).toBe(1.4);expect(byId['office-desk'].w).toBe(.6);
  expect(data.furniture.items.filter(o=>o.kind==='ceiling')).toHaveLength(7);
  expect(data.furniture.items.filter(o=>o.kind==='ceiling-light')).toHaveLength(10);
  const windowOpening=data.openings.find(o=>o.mark==='ОК4');
  expect(Math.max(windowOpening.a[0],windowOpening.b[0])).toBeCloseTo(10.635);
  expect(byId['boiler-cabinet'].x).toBeGreaterThan(Math.max(windowOpening.a[0],windowOpening.b[0]));
  expect(byId['boiler-cabinet'].specification.owner_location).toBe('corner_between_window_and_kitchen');
  expect(byId['boiler-cabinet'].h).toBe(2.6);expect(byId['boiler-flue-cover'].y).toBe(0);
  expect(byId['boiler-gas-pipe'].y+byId['boiler-gas-pipe'].d).toBeLessThan(byId.boiler.y);
  for(const o of data.furniture.items.filter(o=>o.id.startsWith('dining-chair'))){expect(o.h).toBeLessThan(.6);expect(o.x).toBeGreaterThan(table.x);expect(o.x+o.w).toBeGreaterThan(table.x+table.w);}

  expect(Math.max(...sofa.footprints.flat().map(p=>p[0]))).toBeLessThanOrEqual(9.085);
  expect(table.w).toBe(.55);expect(table.d).toBe(1.4);expect(table.x).toBeGreaterThan(tv.x+tv.w);
  expect(canStand(data,8.6,-3.35)).toBe(false); // sofa
  expect(canStand(data,10.01,-2.25)).toBe(true); // cooking aisle
  expect(canStand(data,3.6,-6.2)).toBe(false); // laundry
  expect(canStand(data,4.15,-5.35)).toBe(true); // corridor
  data.furnitureVisible=false;expect(canStand(data,8.6,-3.35)).toBe(true);
});

test('furnished 2D / 3D, furniture toggle, room walks and downloadable model',async({page})=>{
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('/?project=furnished');await expect(page.locator('.furniture-item')).toHaveCount(82);
  await page.screenshot({path:'test-results/furnished-plan.png',fullPage:true});
  await page.locator('#mode-3d').click();await page.waitForFunction(()=>window.modelReady===true);
  await expect(page.locator('#model-fallback')).toBeHidden();
  await page.screenshot({path:'test-results/furnished-3d.png',fullPage:true});
  await page.locator('#mode-walk').click();await page.locator('.room-row[data-room="26-33"]').click();
  await expect(page.locator('#walk-room')).toHaveText('Кухня');
  expect(await page.evaluate(()=>window.viewerCamera.position.x)).toBeCloseTo(10.01);
  await page.screenshot({path:'test-results/furnished-kitchen-walk.png',fullPage:true});
  await page.locator('.room-row[data-room="26-34"]').click();
  await expect(page.locator('#walk-room')).toHaveText('Кабинет');
  await page.screenshot({path:'test-results/furnished-office-walk.png',fullPage:true});
  await page.locator('.room-row[data-room="26-35"]').click();
  await page.screenshot({path:'test-results/furnished-bedroom-walk.png',fullPage:true});
  await page.locator('#mode-3d').click();
  await page.locator('#export').click();
  const downloadPromise=page.waitForEvent('download',{timeout:30000});
  await page.locator('#download-model').click();
  const download=await downloadPromise;expect(download.suggestedFilename()).toBe('kv26-furnished.glb');
  await page.locator('#project-replanning').click();await expect(page.locator('#furniture')).toBeHidden();
  expect(await page.evaluate(()=>Boolean(window.viewerData.furniture))).toBe(false);
  await page.locator('#project-existing').click();await expect(page.locator('#furniture')).toBeHidden();
  await expect(page.locator('#model-fallback')).toBeHidden();expect(errors).toEqual([]);
});
