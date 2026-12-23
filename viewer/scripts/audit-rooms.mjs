import {chromium} from '@playwright/test'
import {mkdir} from 'node:fs/promises'

const url=process.argv[2]||'http://127.0.0.1:5196/'
const dir=process.argv[3]||'/tmp/kv16-review'
await mkdir(dir,{recursive:true})
const browser=await chromium.launch({channel:'chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']})
try{
 const page=await browser.newPage({viewport:{width:1200,height:720}})
 page.on('pageerror',console.error)
 await page.goto(url,{waitUntil:'networkidle'})
 await page.waitForSelector('canvas')
 await page.locator('#load').waitFor({state:'hidden'})
 await page.addStyleTag({content:'#model>*:not(canvas),#hint{visibility:hidden!important}'})
 const clip=await page.locator('canvas').boundingBox()
 for(let id=32;id<=39;id++){
   await page.click('[data-room="'+id+'"]')
   if(process.argv.includes('--corners')){
     await page.mouse.move(550,400)
     await page.mouse.down()
     await page.mouse.move(746,296)
     await page.mouse.up()
   }
   for(let i=0;i<4;i++){
     if(i){
       await page.mouse.move(535,400)
       await page.mouse.down()
       await page.mouse.move(928,400)
       await page.mouse.up()
     }
     await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))))
     await page.screenshot({path:dir+'/'+id+'-'+i+'.jpg',quality:92,clip})
   }
   console.log(id)
 }
}finally{await browser.close()}
