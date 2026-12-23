import {test,expect} from '@playwright/test'
import {makePlan} from '../src/navigation16.js'
test('Ванная • вид от двери, корзина и крючки',async({page,request})=>{
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 const model=await (await request.get('/flat.json')).json()
 const nav=makePlan(model)
 expect(nav.valid(7.33,6.14)).toBe(true)
 expect(nav.valid(7.46,7.23)).toBe(false)
 expect(nav.move(7.46,6.25,0,1.4)[1]).toBeLessThan(7.1)
 await page.goto('/#view=model&room=38&angle=basket',{waitUntil:'networkidle'})
 await page.locator('canvas').waitFor()
 await page.locator('#load').waitFor({state:'hidden'})
 await expect(page.locator('#room')).toHaveValue('38')
 await expect(page.locator('#locator')).toHaveAttribute('transform',/7.33 -6.14/)
 for(const [n,width,height] of [['bathdesk',1390,930],['bathphone',390,844]]){
   await page.setViewportSize({width,height})
   await page.waitForTimeout(480)
   await page.screenshot({path:'/tmp/kv16-'+n+'.png'})
 }
 await page.goto('/?photo=1#view=tour&room=38&photo=basket')
 await expect(page.locator('#photo')).toHaveAttribute('src','/basket.webp')
 await expect.poll(()=>page.locator('#photo').evaluate(img=>img.naturalWidth)).toBeGreaterThan(0)
 expect(errors).toEqual([])
})
