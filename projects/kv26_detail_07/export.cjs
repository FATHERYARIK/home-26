const {chromium}=require('../../viewer/node_modules/playwright')
const {pathToFileURL}=require('url')
;(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true})
 try{
  const p=await b.newPage({viewport:{width:390,height:844}})
  await p.goto(pathToFileURL(__dirname+'/details.html').href)
  await p.waitForFunction(()=>Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0))
  console.log(await p.evaluate(()=>[innerWidth,document.documentElement.scrollWidth]))
  await p.emulateMedia({media:'print'})
  console.log(await p.evaluate(()=>[...document.querySelectorAll('section')].map(el=>Math.round(el.getBoundingClientRect().bottom-el.lastElementChild.getBoundingClientRect().bottom))))
  await p.pdf({path:'details.pdf',printBackground:true,preferCSSPageSize:true})
 }finally{await b.close()}
})()
