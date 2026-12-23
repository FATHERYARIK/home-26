import {test,expect} from '@playwright/test'
import {makePlan} from '../src/navigation16.js'
import {readFileSync} from 'node:fs'

test('Проёмы и границы квартиры',()=>{
 const plan=makePlan(JSON.parse(readFileSync('release/flat.json')))
 const passages=[
  [10.1,7.45,0,-4,32,33],[6.5,5.1,0,-1.2,32,34],
  [5.71,5.1,0,1.2,32,37],[7.32,5.1,0,1.2,32,38],
  [5.4,5.1,-1.4,0,32,36],[4,5.1,0,-1.2,36,35],[3.65,.86,0,-2,35,39]
 ]
 for(const [x,y,dx,dy,a,b] of passages){
   expect(plan.zone(x,y)).toBe(a)
   expect(plan.valid(x,y)).toBeTruthy()
   const end=plan.move(x,y,dx,dy)
   expect(plan.zone(...end)).toBe(b)
   expect(plan.valid(...end)).toBeTruthy()
   expect(plan.zone(...plan.move(...end,-dx,-dy))).toBe(a)
 }
 expect(plan.move(10.1,7.45,0,6)[1]).toBeLessThan(8.56)
 expect(plan.move(8.35,2.5,-5,0)[0]).toBeGreaterThan(8.1)
 expect(plan.move(6,1.8,6,0)[0]).toBeLessThan(7.12)
})
test('Прогулка, клавиши, мышь, возврат и экранные стрелки',async({page})=>{
 test.setTimeout(100000)
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 const pos=()=>page.locator('#locator').getAttribute('transform')
 const y=async()=>Number((await pos()).split(' ')[1].split(')')[0])
 const snap=async(name)=>{await page.waitForTimeout(240);await page.screenshot({path:'/tmp/kv16-'+name+'.png'})}
 await page.goto('/',{waitUntil:'networkidle'})
 await page.locator('canvas').waitFor()
 await page.locator('#load').waitFor({state:'hidden'})
 await page.click('#walk')
 await snap('startwalk')
 await page.keyboard.down('ArrowUp')
 await expect.poll(y,{timeout:26000}).toBeGreaterThan(-4)
 await page.keyboard.up('ArrowUp')
 await expect(page.locator('#room')).toHaveValue('33')
 await snap('enroute')
 const from=await pos()
 await page.keyboard.press('KeyA')
 await expect.poll(pos).not.toBe(from)
 const prev=await pos()
 await page.mouse.move(800,350)
 await page.mouse.down()
 await page.mouse.move(650,350,{steps:2})
 await page.mouse.up()
 await expect.poll(pos).not.toBe(prev)
 await page.keyboard.press('Escape')
 await expect(page.locator('#pad')).toBeHidden()
 await snap('overviewwalk')
 await page.dblclick('canvas',{position:{x:300,y:294}})
 await expect(page.locator('#room')).toHaveValue('35')
 await page.setViewportSize({width:390,height:844})
 await page.selectOption('#room','34')
 await snap('touchwalk')
 const at=await pos()
 await page.click('[data-step=backward]')
 await expect.poll(pos).not.toBe(at)
 await page.click('#walk')
 await expect(page.locator('#room')).toHaveValue('0')
 expect(errors).toEqual([])
})

test('Прямая ссылка и одновременное движение и поворот на сенсорном экране',async({browser,baseURL})=>{
 const page=await browser.newPage({baseURL,viewport:{width:390,height:844},hasTouch:true,isMobile:true})
 try{
   await page.goto('/#view=walk',{waitUntil:'networkidle'})
   await page.locator('canvas').waitFor()
   await page.locator('#load').waitFor({state:'hidden'})
   await expect(page.locator('#room')).toHaveValue('32')
   const pose=async()=>((await page.locator('#locator').getAttribute('transform'))||'').match(/-?[\d.]+/g)?.map(Number)
   await expect.poll(async()=>Math.round((await pose())?.[1]*100)).toBe(-745)
   const cdp=await page.context().newCDPSession(page)
   const touch=(type,...touchPoints)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints})
   const {x,y,width,height}=await page.locator('[data-step=forward]').boundingBox()
   const forward={x:x+width/2,y:y+height/2,id:1}
   await touch('touchStart',forward)
   await touch('touchStart',forward,{x:205,y:400,id:2})
   await touch('touchMove',forward,{x:285,y:400,id:2})
   await page.waitForTimeout(260)
   await touch('touchEnd')
   await expect(page.locator('#pad .pressed')).toHaveCount(0)
   // Let the last requested render update the minimap before checking for drift.
   await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))))
   await expect.poll(async()=>Math.abs((await pose())[2])).toBeGreaterThan(4)
   expect((await pose())[1]).toBeGreaterThan(-7.45)
   const a=await pose()
   await page.waitForTimeout(300)
   expect(await pose()).toEqual(a)
 }finally{await page.close()}
})

test('Мини-карта, переход по полу и ссылка с ракурсом',async({page})=>{
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 await page.goto('/#view=walk',{waitUntil:'networkidle'})
 await page.locator('#load').waitFor({state:'hidden'})
 const locator=page.locator('#locator')
 const position=()=>locator.getAttribute('transform')
 const start=await position()
 const box=await page.locator('canvas').boundingBox()
 await page.mouse.dblclick(box.x+.5*box.width,box.y+.70*box.height)
 await expect.poll(position).not.toBe(start)
 await page.locator('[data-jump="35"]').click()
 await expect(page.locator('#room')).toHaveValue('35')
 await page.keyboard.press('KeyE')
 await page.keyboard.press('ArrowUp')
 await page.click('#in')
 await page.evaluate(()=>Object.defineProperty(navigator,'clipboard',{value:{writeText:async str=>window.testLink=str}}))
 await page.click('#share')
 const link=await page.evaluate(()=>window.testLink)
 expect(link).toContain('pose=')
 await page.click('[data-view=plan]')
 await page.click('[data-view=model]')
 await page.click('#share')
 expect(await page.evaluate(()=>window.testLink)).toBe(link)
 await page.goto('/#view=model&room=33&angle=boiler')
 await expect(locator).toHaveAttribute('transform',/9.85 -0.98/)
 await page.screenshot({path:'/tmp/kv16-review-boiler.png'})
 await page.goto(link)
 await expect(page.locator('#room')).toHaveValue('35')
 await page.click('#share')
 expect(await page.evaluate(()=>window.testLink)).toBe(link)
 await page.click('[data-room="39"]')
 await page.waitForTimeout(300)
 await page.screenshot({path:'/tmp/kv16-review-facade.png'})
 expect(errors).toEqual([])
})

test('Точки по высоте и защита от прохода сквозь мебель',async({request})=>{
 const data=await (await request.get('/flat.json')).json()
 const plan=makePlan(data)
 for(const [x,y] of [[5.43,6.2],[.26,2.7],[8.9,5.62],[7.45,1.04],[7.42,7.2]]){
   expect(plan.valid(x,y)).toBe(false)
 }
 expect(plan.valid(9.85,.98)).toBe(true)
 const codes=new Map(data.points.map(p=>[p[0],p]))
 expect(codes.has('K13')).toBe(false)
 for(const code of ['K11','K12','K20','K21','K22','K23'])expect(codes.get(code)[6]).toBe(955)
 expect(codes.get('K20').slice(4,6)).toEqual([9140,0])
 expect(data.points.filter(p=>p[3]==='Согласовать')).toHaveLength(26)
})
