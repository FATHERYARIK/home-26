import {chromium} from '@playwright/test'
import assert from 'node:assert/strict'
const b=await chromium.launch({channel:'chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']})
const p=await b.newPage()
p.on('pageerror',console.error)
p.on('console',m=>{if(m.type()==='error')console.log(m.text().slice(0,450))})
p.on('response',r=>{if(r.status()>=400)console.log(r.status(),r.url())})
const url=process.argv[2]||'http://127.0.0.1:5196/'
const snap=async(name,delay=480)=>{await p.waitForTimeout(delay);await p.screenshot({path:'/tmp/kv16-'+name+'.png'})}
try{
await p.goto(url,{waitUntil:'networkidle'})
console.log(p.url(),await p.title())
await p.waitForSelector('canvas',{timeout:14000})
await p.locator('#load').waitFor({state:'hidden',timeout:16000})
await snap('overview',900)
await p.selectOption('#light','2');await snap('evening')
await p.selectOption('#light','0')
for (const id of [33,34,35,32,36,37,38,39]){await p.click('[data-room="'+id+'"]');await snap(id,250)}
await p.click('[data-room="0"]')
await p.click('[data-view=plan]');await snap('plan')
await p.click('#electric')
assert.equal(await p.locator('#point option').count(),91)
await p.selectOption('#point select','86');await snap('electric')
await p.click('[data-view=tour]');await p.click('#next');await snap('tour')
await p.setViewportSize({width:390,height:844})
await p.click('[data-view=model]');await snap('mobile')
await p.selectOption('#room','35');await snap('inroom')
await p.click('[data-view=plan]');await snap('mplan')
await p.click('[data-view=tour]');await snap('mtour')
console.log('passed',await p.url())
}finally{await b.close()}
