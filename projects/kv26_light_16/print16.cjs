const {chromium}=require('../../viewer/node_modules/playwright')
const {pathToFileURL}=require('url')
;(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true})
 try{
  const p=await b.newPage({viewport:{width:390,height:844}})
  await p.goto(pathToFileURL(__dirname+'/light.html').href)
  await p.waitForFunction(()=>Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0))
  console.log(await p.evaluate(()=>[innerWidth,document.documentElement.scrollWidth]))
  for(let i=0;i<14;i++){await p.locator("button").nth(i).click();if(!(await p.locator(".stat").textContent()).length)throw Error("scene");}await p.locator("button").nth(7).click();console.log(await p.locator(".stat").textContent())
  await p.setViewportSize({width:1600,height:1140});await p.emulateMedia({media:'print'})
 console.log(await p.evaluate(()=>[...document.querySelectorAll('section')].map(s=>Math.round(s.lastElementChild.getBoundingClientRect().top-s.lastElementChild.previousElementSibling.getBoundingClientRect().bottom))))
 await p.pdf({path:'light.pdf',printBackground:true,preferCSSPageSize:true})
 }finally{await b.close()}
})()
