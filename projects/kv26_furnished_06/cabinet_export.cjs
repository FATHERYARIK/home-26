const {chromium}=require('../../viewer/node_modules/playwright')
const {pathToFileURL}=require('url')
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true})
 try{
 const page=await browser.newPage({viewport:{width:1440,height:1200}})
 await page.goto(pathToFileURL(__dirname+'/cabinets.html').href)
 for (const width of [390,1440]){
   await page.setViewportSize({width,height:1200})
   for (const i of [1,2,0]){
     await page.locator('button').nth(i).click()
     if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1||document.querySelectorAll('section:not([hidden])').length!==1))throw Error('width '+width)
   }
 }
 await page.emulateMedia({media:'print'})
 console.log(await page.evaluate(()=>[...document.querySelectorAll('section')].map(s=>s.querySelector('footer').getBoundingClientRect().top-s.querySelector('footer').previousElementSibling.getBoundingClientRect().bottom)))
 await page.pdf({path:'cabinets.pdf',preferCSSPageSize:true,printBackground:true})
 } finally {await browser.close()}
})()
