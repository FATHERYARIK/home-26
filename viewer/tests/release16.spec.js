import {test,expect} from '@playwright/test'
test('Публичная версия квартиры',async({page,request})=>{
 const errors=[]
 page.on('pageerror',err=>errors.push(err.message))
 await page.goto('/#view=tour&room=33&photo=sofa')
 await expect(page.locator('#photo')).toHaveAttribute('src','/sofa.webp')
 await expect.poll(()=>page.locator('#photo').evaluate(img=>img.naturalWidth)).toBeGreaterThan(0)
 await page.click('#next')
 await expect(page).toHaveURL(/photo=look/)
 await page.goto('/?test=1#view=plan&point=K22')
 await expect(page.locator('#point option:checked')).toContainText('K22')
 await expect(page.locator('#point')).toContainText('955 мм')
 await expect(page.locator('#drawing circle')).toHaveCount(91)
 await page.setViewportSize({width:390,height:844})
 await page.goto('/?test=2#view=model&room=34&light='+encodeURIComponent('Вечер'))
 await expect(page.locator('canvas')).toBeVisible({timeout:15000})
 await expect(page.locator('#load')).toBeHidden({timeout:15000})
 await expect(page.locator('#room')).toHaveValue('34')
 await expect(page.locator('#light')).toHaveValue('2')
 await expect(page.locator('#light option')).toHaveCount(14)
 await expect(page.locator('#room option')).toHaveCount(9)
 expect(errors).toEqual([])
 expect((await request.get('/assets/existing.glb')).status()).toBe(404)
})

test('Прихожая • открытая ключница у двери',async({page})=>{
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 await page.goto('/#view=model&room=32&angle=keys',{waitUntil:'networkidle'})
 await page.locator('canvas').waitFor()
 await page.locator('#load').waitFor({state:'hidden'})
 await expect(page.locator('#room')).toHaveValue('32')
 await expect(page.locator('#locator')).toHaveAttribute('transform',/10.53 -7.83/)
 for(const [name,width,height] of [['entrydesktop',1360,900],['entrymobile',390,844]]){
   await page.setViewportSize({width,height})
   await page.waitForTimeout(430)
   await page.screenshot({path:'/tmp/kv16-'+name+'.png'})
 }
 await page.goto('/?gallery=1#view=tour&room=32&photo=keys')
 await expect(page.locator('#photo')).toHaveAttribute('src','/keys.webp')
 await expect.poll(()=>page.locator('#photo').evaluate(img=>img.naturalWidth)).toBeGreaterThan(0)
 await page.click('#prev')
 await expect(page.locator('#photo')).toHaveAttribute('src','/arrival.webp')
 expect(errors).toEqual([])
})


test('Стол у окна • траектория обхода и два места',async({page,request})=>{
 const {makePlan}=await import('../src/navigation16.js')
 const data=await (await request.get('/flat.json')).json()
 const nav=makePlan(data)
 expect(nav.valid(9.93,2.06)).toBe(true)
 expect(nav.valid(9.29,1.7)).toBe(true)
 expect(nav.valid(9.29,.42)).toBe(false)
 expect(nav.move(9.29,1.7,0,-1)[1]).toBeGreaterThan(1.28)
 expect(data.lights.find(a=>a[5]==='К11')[1]).toEqual([9290,650,890])
 await page.goto('/#view=model&room=33&angle=table',{waitUntil:'networkidle'})
 await page.locator('canvas').waitFor()
 await page.locator('#load').waitFor({state:'hidden'})
 await expect(page.locator('#locator')).toHaveAttribute('transform',/9.93 -2.06/)
 for(const [name,width,height] of [['tabledesk',1380,900],['tablephone',390,844]]){
   await page.setViewportSize({width,height})
   await page.waitForTimeout(450)
   await page.screenshot({path:'/tmp/kv16-'+name+'.png'})
 }
 await page.goto('/?seats=1#view=tour&room=33&photo=twoseats')
 await expect(page.locator('#photo')).toHaveAttribute('src','/twoseats.webp')
 await expect.poll(()=>page.locator('#photo').evaluate(img=>img.naturalWidth)).toBeGreaterThan(0)
})
