import { test, expect } from '@playwright/test';

test('2D: variants, room selection, dimensions, zoom and keyboard',async({page})=>{
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('/?project=replanning');await expect(page.locator('.room-row')).toHaveCount(7);
  await expect(page.locator('#project-title')).toHaveText('Перепланировка');
  const entry=await page.evaluate(()=>window.viewerData.openings.find(o=>o.mark==='Д7'));
  expect(entry.a[0]).toBeCloseTo(6.0,5);expect(entry.b[0]).toBeCloseTo(6.8,5);
  expect(entry.hinge[0]).toBeCloseTo(6.8,5);expect(entry.opened[1]).toBeGreaterThan(entry.hinge[1]);
  const alignment=await page.evaluate(()=>{
    const room=window.viewerData.rooms.find(r=>r.id==='26-34');
    const windowOpening=window.viewerData.openings.find(o=>o.mark==='ОК3');
    return {officeEdge:Math.max(...room.polygon.filter(p=>Math.abs(p[1])<1e-6).map(p=>p[0])),windowEdge:Math.max(windowOpening.a[0],windowOpening.b[0])};
  });
  expect(alignment.officeEdge).toBeCloseTo(alignment.windowEdge,5);
  await expect(page.locator('#summary-room-area')).toContainText('16,5');
  await expect(page.locator('#summary-flat-area')).toContainText('68,1');
  expect(await page.evaluate(()=>window.viewerData.openings.some(o=>o.mark==='Д4'))).toBe(false);
  await expect(page.locator('.room-row[data-room="26-34"]')).toContainText('8,0');
  await page.locator('.room-row[data-room="26-34"]').click();
  await expect(page.locator('#detail-name')).toHaveText('Кабинет');
  await expect(page.locator('#detail-area')).toHaveText('8,0 м²');
  await page.locator('.plan-room[data-room="26-33"]').click();
  await expect(page.locator('#detail-name')).toHaveText('Кухня');
  await page.locator('#dimensions').click();await expect(page.locator('.dimension-text')).toHaveCount(40);
  const original=await page.locator('#floorplan').getAttribute('viewBox');
  await page.locator('#zoom-in').click();const zoomed=await page.locator('#floorplan').getAttribute('viewBox');expect(zoomed).not.toBe(original);
  await page.locator('#project-existing').click();await expect(page.locator('#project-title')).toHaveText('Исходное состояние');
  await expect(page.locator('.room-row[data-room="26-34"]')).toContainText('Столовая');
  expect(await page.locator('#floorplan').getAttribute('viewBox')).toBe(zoomed);
  await page.locator('#project-existing').focus();await page.keyboard.press('ArrowDown');
  await expect(page.locator('#project-replanning')).toHaveAttribute('aria-selected','true');
  await page.locator('#home-view').click();expect(await page.locator('#floorplan').getAttribute('viewBox')).toBe(original);
  await page.screenshot({path:'test-results/desktop-2d.png',fullPage:true});expect(errors).toEqual([]);
});

test('3D: actual IFC geometry renders and project changes preserve a working model',async({page})=>{
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('/?project=replanning&view=3d');
  await page.waitForFunction(()=>window.modelReady===true,{timeout:30000});
  await expect(page.locator('#view-3d canvas')).toBeVisible();
  await expect(page.locator('#model-fallback')).toBeHidden();
  await expect(page.locator('.three-label')).toHaveCount(7);
  await page.screenshot({path:'test-results/desktop-3d.png',fullPage:true});
  await page.locator('#project-existing').click();
  await expect(page.locator('#project-title')).toHaveText('Исходное состояние');
  await expect(page.locator('#model-loading')).toBeHidden({timeout:30000});
  await expect(page.locator('#model-fallback')).toBeHidden();
  await expect(page.locator('#download-model')).toHaveAttribute('href','/assets/existing.glb');
  const canvas=page.locator('#view-3d canvas');const bounds=await canvas.boundingBox();
  await page.mouse.move(bounds.x+bounds.width*.55,bounds.y+bounds.height*.5);
  await page.mouse.down();await page.mouse.move(bounds.x+bounds.width*.7,bounds.y+bounds.height*.55,{steps:8});await page.mouse.up();
  await page.locator('.room-row[data-room="26-35"]').click();await expect(page.locator('#detail-name')).toHaveText('Жилая комната');
  await page.screenshot({path:'test-results/existing-3d-rotated.png',fullPage:true});
  expect(errors).toEqual([]);
});

test('mobile: responsive page and room controls stay within viewport',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto('/?project=replanning');
  await expect(page.locator('.room-row')).toHaveCount(7);
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBe(true);
  await page.locator('.room-row[data-room="26-34"]').click();await expect(page.locator('#detail-name')).toHaveText('Кабинет');
  await page.locator('#clear-room').click();
  await page.screenshot({path:'test-results/mobile-2d.png',fullPage:true});
});

test('2D initial load defers the 3D engine and game',async({page})=>{
 const requests=[];page.on('request',r=>requests.push(r.url()));await page.goto('/?project=furnished');await expect(page.locator('.furniture-item')).toHaveCount(82);
 expect(requests.some(u=>/three[._]|\/three\/|\/src\/(drive|walk|furniture)\.js/.test(u))).toBe(false);
 await page.locator('#mode-3d').click();await page.waitForFunction(()=>window.modelReady);expect(requests.some(u=>/three[._]|\/three\//.test(u))).toBe(true);
});
