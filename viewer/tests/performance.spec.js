import {test,expect} from '@playwright/test';
import * as THREE from 'three';
import {batchStaticMeshes,itemFromHit} from '../src/render-batching.js';
import {RenderBudget} from '../src/render-budget.js';

test('material batches preserve world shape, picking IDs and independently hidden ceilings',()=>{
 const group=new THREE.Group();group.position.set(3,0,2);group.rotation.y=.4;const material=new THREE.MeshStandardMaterial();const originals=[];
 for(let i=0;i<3;i++){const item=new THREE.Group();item.position.set(i*2,0,0);item.userData.walkCeiling=i===2;group.add(item);const mesh=new THREE.Mesh(new THREE.BoxGeometry(1,1,1),material);mesh.position.y=.5;mesh.userData.itemId='item-'+i;item.add(mesh);originals.push(mesh)}
 group.updateWorldMatrix(true,true);const before=new THREE.Box3().setFromObject(group);batchStaticMeshes(group,originals);const after=new THREE.Box3().setFromObject(group);expect(after.min.distanceTo(before.min)).toBeLessThan(1e-5);expect(after.max.distanceTo(before.max)).toBeLessThan(1e-5);
 const batches=group.children.filter(o=>o.isMesh);expect(batches).toHaveLength(2);expect(batches.find(o=>o.userData.walkCeiling).visible).toBe(false);
 const visible=batches.find(o=>!o.userData.walkCeiling);expect(itemFromHit({object:visible,faceIndex:0})).toBe('item-0');expect(itemFromHit({object:visible,faceIndex:12})).toBe('item-1');
});

test('pixel budget fits large and Retina screens; sustained slow frames lower resolution',()=>{
 const b=new RenderBudget();expect(b.fps).toBe(30);expect(b.pixelRatio(3840,2160,2)**2*3840*2160).toBeLessThanOrEqual(1000001);
 for(let t=100;t<7000;t+=100)b.sample(t,80);expect(b.scale).toBeLessThan(1);expect(b.scale).toBeGreaterThanOrEqual(.65);
 b.setQuality('eco');expect(b.scale).toBe(1);expect(b.pixelRatio(1280,800,2)**2*1280*800).toBeLessThanOrEqual(450001);
 b.setQuality('high');expect(b.fps).toBe(60);expect(b.pixelRatio(1280,800,2)).toBeGreaterThan(1);
});

test('game uses a small draw budget and switches between economical and high lighting',async({page})=>{
 const errors=[];page.on('pageerror',e=>errors.push(e.message));await page.goto('/?project=furnished&view=drive');await page.waitForFunction(()=>window.modelReady&&window.viewerRenderStats);await page.locator('.room-row[data-room="26-33"]').click();
 await page.waitForTimeout(800);const stats=await page.evaluate(()=>window.viewerRenderStats);expect(stats.calls).toBeLessThan(160);expect(stats.triangles).toBeLessThan(70000);expect(stats.shadows).toBe(false);expect(stats.fpsLimit).toBe(30);
 await page.locator('#graphics-quality').selectOption('high');await expect.poll(()=>page.evaluate(()=>window.viewerRenderStats.shadows)).toBe(true);
 await page.locator('#graphics-quality').selectOption('eco');await expect.poll(()=>page.evaluate(()=>window.viewerRenderStats.quality)).toBe('eco');expect(await page.evaluate(()=>window.viewerRenderStats.shadows)).toBe(false);
 await page.screenshot({path:'test-results/optimized-game.png'});
 await page.reload();await expect(page.locator('#graphics-quality')).toHaveValue('eco');await page.waitForFunction(()=>window.modelReady);
 await page.locator('#mode-3d').click();await page.waitForTimeout(1800);const frame=await page.evaluate(()=>window.viewerRenderStats.frame);await page.waitForTimeout(700);expect(await page.evaluate(()=>window.viewerRenderStats.frame)).toBe(frame);
 await page.locator('#mode-drive').click();await expect.poll(()=>page.evaluate(()=>window.viewerRenderStats.frame)).toBeGreaterThan(frame);expect(errors).toEqual([]);
});
