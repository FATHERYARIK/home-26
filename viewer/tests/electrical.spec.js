import {test,expect} from '@playwright/test';
test('electrical concept: appliance feeds, hydronic controls, safe reservations and downloadable schedule',async({page,request})=>{
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('/?project=electrical');await expect(page.locator('[data-electrical]')).toHaveCount(63);
 const data=await page.evaluate(()=>window.viewerData.electrical);
 expect(data.assumptions.heating).toContain('Водяной');expect(data.assumptions.supplyPhases).toBeNull();expect(data.assumptions.availablePowerKW).toBeNull();
 expect(data.counts).toMatchObject({socket:64,'usb-c':7,switch_keys:25,thermostat:6,pending_points:8});
 for(const id of ['K03','K04','K05','C01','C02','B08'])expect(data.points.find(p=>p.id===id).group).toMatch(/^D-/);
 expect(data.points.filter(p=>['38','balcony'].includes(p.room)).every(p=>p.pending)).toBe(true);
 expect(data.points.filter(p=>p.id==='K05')[0].modules).toEqual(['feed']);
 await page.locator('[data-electrical="K01"]').focus();await page.keyboard.press('Enter');await expect(page.locator('#electrical-detail')).toContainText('1100 мм');
 await page.locator('#electrical-detail-close').click();await page.locator('#electrical-toggle').click();await expect(page.locator('[data-electrical]')).toHaveCount(0);
 await page.locator('#electrical-toggle').click();await expect(page.locator('[data-electrical]')).toHaveCount(63);
 const pdf=await request.get('/assets/electrical-plan.pdf');expect(pdf.ok()).toBe(true);expect((await pdf.body()).subarray(0,4).toString()).toBe('%PDF');
 await page.locator('#project-replanning').click();await expect(page.locator('[data-electrical]')).toHaveCount(0);await expect(page.locator('#electrical-toggle')).toBeHidden();
 await page.locator('#project-furnished').click();await expect(page.locator('[data-electrical]')).toHaveCount(63);
 expect(errors).toEqual([]);
});
test('electrical 3D and Zefirchik share an efficient toggleable point layer',async({page})=>{
 const errors=[];page.on('pageerror',e=>errors.push(e.message));await page.goto('/?project=electrical&view=3d');await page.waitForFunction(()=>window.modelReady);
 const info=await page.evaluate(()=>({count:window.viewerElectrical.userData.pointCount,draws:window.viewerElectrical.children.length}));expect(info.count).toBe(63);expect(info.draws).toBeLessThan(16);
 await page.locator('#electrical-toggle').click();expect(await page.evaluate(()=>window.viewerElectrical.visible)).toBe(false);
 await page.locator('#electrical-toggle').click();await page.locator('#mode-drive').click();await expect(page.locator('#drive-actions')).toBeVisible();expect(await page.evaluate(()=>window.viewerElectrical.visible)).toBe(true);
 await page.screenshot({path:'test-results/electrical-drive.png'});expect(errors).toEqual([]);
});
test('electrical mobile controls and documents remain accessible',async({page})=>{
 await page.setViewportSize({width:390,height:844});await page.goto('/?project=electrical');await expect(page.locator('[data-electrical]')).toHaveCount(63);
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBe(true);
 await expect(page.locator('a[href="/assets/electrical-plan.pdf"]')).toBeVisible();await expect(page.locator('#electrical-toggle')).toBeVisible();
 await page.screenshot({path:'test-results/electrical-mobile.png',fullPage:true});
});
