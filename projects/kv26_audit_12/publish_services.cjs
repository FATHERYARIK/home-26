const {chromium}=require('../../viewer/node_modules/playwright')
const {pathToFileURL}=require('url')
;(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true})
 try{
  const p=await b.newPage({viewport:{width:390,height:844}})
  await p.goto(pathToFileURL(__dirname+'/services.html').href)
  await p.waitForFunction(()=>Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0))
  console.log(await p.evaluate(()=>[innerWidth,document.documentElement.scrollWidth]))
  await p.setViewportSize({width:1460,height:965});await p.locator("g[data-id=X2]").dispatchEvent("click");console.log(await p.locator(".hi").count());await p.reload();await p.waitForFunction(()=>Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0));await p.emulateMedia({media:"print"});console.log(await p.evaluate(()=>[...document.querySelectorAll("section")].map(s=>Math.round(s.lastElementChild.getBoundingClientRect().top-s.lastElementChild.previousElementSibling.getBoundingClientRect().bottom))))
  console.log(await p.evaluate(()=>[...document.querySelectorAll('section')].map(el=>Math.round(el.getBoundingClientRect().bottom-el.lastElementChild.getBoundingClientRect().bottom))))
  await p.pdf({path:'services.pdf',printBackground:true,preferCSSPageSize:true})
 }finally{await b.close()}
})()
