import {chromium} from '@playwright/test'
import assert from 'node:assert/strict'
const browser=await chromium.launch({channel:'chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']})
const page=await browser.newPage({viewport:{width:820,height:1050}})
const errors=[]
page.on('pageerror',e=>errors.push(e.message))
page.on('response',r=>{if(r.status()>=400)errors.push(r.url())})
const shot=async label=>{await page.waitForTimeout(380);await page.screenshot({path:'/tmp/kv16-'+process.argv[3]+label+'.png'})}
async function drag(dx,dy,button='left'){
  await page.mouse.move(400,500)
  await page.mouse.down({button})
  await page.mouse.move(400+dx,500+dy,{steps:2})
  await page.mouse.up({button})
}
try{
 await page.goto((process.argv[2]||'http://127.0.0.1:5196/')+'#view=model&room=33',{waitUntil:'networkidle'})
 await page.locator('canvas').waitFor()
 await page.locator('#load').waitFor({state:'hidden'})
 await drag(239,0,'right')
 await drag(0,-162,'right')
 await drag(-85,68)
 await shot('corner')
 await drag(-78,116)
 await shot('top')
 await page.selectOption('#light','2')
 await shot('evening')
 await page.setViewportSize({width:395,height:850})
 await page.selectOption('#light','0')
 await drag(72,-145)
 await shot('phone')
 await page.goto((process.argv[2]||'http://127.0.0.1:5196/')+'?check=1#view=model&room=33&angle=boiler',{waitUntil:'networkidle'})
 await page.locator('#load').waitFor({state:'hidden'})
 await shot('link')
 assert.match(await page.locator('#locator').getAttribute('transform'),/^translate\(9\.51 -0\.685\)/)
 await page.setViewportSize({width:1320,height:870})
 await shot('desktop')
 assert.deepEqual(errors,[])
 console.log('OK',page.url())
} finally {await browser.close()}
