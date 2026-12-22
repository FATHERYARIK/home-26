const {chromium}=require('../../viewer/node_modules/playwright')
const {pathToFileURL}=require('url')
;(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true})
 try{
  const p=await b.newPage({viewport:{width:390,height:844}})
  await p.goto(pathToFileURL(__dirname+'/audit.html').href)
  await p.waitForFunction(()=>Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0))
  console.log(await p.evaluate(()=>[innerWidth,document.documentElement.scrollWidth]))
  await p.locator("button").first().click()
  await p.waitForTimeout(1880)
  console.log(await p.locator("#p1 img").last().getAttribute('src'))
  await p.locator("button").first().click()
  await p.setViewportSize({width:1600,height:1150});await p.emulateMedia({media:"print"})
  console.log(await p.evaluate(()=>[...document.querySelectorAll("section")].map(s=>Math.round(s.lastElementChild.getBoundingClientRect().top-s.querySelector('main').getBoundingClientRect().bottom))))
  await p.pdf({path:'audit.pdf',printBackground:true,preferCSSPageSize:true})
 }finally{await b.close()}
})()
