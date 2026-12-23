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

test('Уход у раковины, станция и отдельное питание',async({page,request})=>{
 const data=await (await request.get('/flat.json')).json()
 const plan=makePlan(data)
 for(const [x,y] of [[7.35,6.76],[7.22,6.81],[7.94,6.73]])expect(plan.valid(x,y)).toBe(true)
 for(const [id,x] of [['A05',6465],['A07',6785],['A08',6570]]){
   expect(data.points.find(p=>p[0]===id).slice(3,7)).toEqual(['Согласовать',x,5960,955])
 }
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 await page.goto('/#view=model&room=38&angle=care',{waitUntil:'networkidle'})
 await page.locator('canvas').waitFor()
 await page.locator('#load').waitFor({state:'hidden'})
 for(const [name,width,height] of [['wide',1400,920],['mobile',390,844]]){
   await page.setViewportSize({width,height})
   for(const angle of ['care','daily','']){
     await page.selectOption('#bathView',angle)
     await page.waitForTimeout(400)
     await page.screenshot({path:'/tmp/kv16-'+name+(angle||'wash')+'.png'})
   }
 }
 await page.selectOption('#bathView','care')
 await expect(page.locator('#locator')).toHaveAttribute('transform',/7.35 -6.76/)
 await expect(page).toHaveURL(/angle=care/)
 await page.goto('/#view=plan&point=A08')
 await expect(page.locator('.bathNote')).toContainText('электрик')
 await expect(page.locator('#point option:checked')).toContainText('бритвы')
 await page.goto('/#view=tour&room=38&photo=care')
 await expect(page.locator('#photo')).toHaveAttribute('src','/care.webp')
 await page.click('#next')
 await expect(page.locator('#photo')).toHaveAttribute('src','/daily.webp')
 expect(errors).toEqual([])
})
