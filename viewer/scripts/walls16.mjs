import {chromium} from '@playwright/test'
import assert from 'node:assert/strict'
const b=await chromium.launch({channel:'chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']})
const p=await b.newPage({viewport:{width:1360,height:910}})
const errors=[]
p.on('pageerror',e=>errors.push(e.message))
p.on('response',r=>{if(r.status()>=400)errors.push(r.url())})
const shot=async label=>{await p.waitForTimeout(410);await p.screenshot({path:'/tmp/kv16-'+label+'.png'})}
try{
 await p.goto(process.argv[2]||'http://127.0.0.1:5196/',{waitUntil:'networkidle'})
 await p.locator('canvas').waitFor()
 await p.locator('#load').waitFor({state:'hidden'})
 await shot('whole')
 const drag=async(dx,dy)=>{
   await p.mouse.move(810,426);await p.mouse.down()
   await p.mouse.move(810+dx,426+dy,{steps:3});await p.mouse.up()
 }
 await drag(333,-47)
 await shot('back')
 for(let i=0;i<3;i++)await p.click('#in')
 await shot('close')
 await drag(223,0)
 await shot('right')
 await p.click('[data-room="34"]')
 await shot('study')
 await p.click('[data-room="0"]')
 await p.setViewportSize({width:390,height:844})
 await shot('small')
 assert.deepEqual(errors,[])
 console.log('OK',p.url())
}finally{await b.close()}
