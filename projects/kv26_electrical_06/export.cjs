const {chromium}=require('../../viewer/node_modules/playwright'),{pathToFileURL}=require('url');
(async()=>{
const b=await chromium.launch({channel:'chrome',headless:true})
try{
const p=await b.newPage({viewport:{width:1540,height:1110}})
p.on('pageerror',e=>{throw e})
await p.goto(pathToFileURL(__dirname+'/electrical.html').href)
await p.waitForFunction(()=>[...document.images].every(i=>i.complete&&i.naturalWidth>0))
await p.emulateMedia({media:'print'})
console.log(await p.evaluate(()=>[...document.querySelectorAll('section')].map(s=>[s.id,Math.round(s.querySelector('footer').getBoundingClientRect().top-s.querySelector('footer').previousElementSibling.getBoundingClientRect().bottom)])))
await p.pdf({path:'electrical.pdf',printBackground:true,preferCSSPageSize:true})
await p.emulateMedia({media:'screen'})
await p.screenshot({path:'preview.png'})
for(let width of [1540,390]){
 await p.setViewportSize({width,height:900})
 console.log(await p.evaluate(()=>{
  for(let el of document.querySelectorAll('#tall [data-k]')){
   el.dispatchEvent(new MouseEvent('click',{bubbles:true}))
   if(!document.querySelector('tr.sel')||document.querySelector('tr.sel').dataset.k!==el.dataset.k)throw new Error(el.dataset.k)
  }
  return [innerWidth,document.documentElement.scrollWidth,document.querySelectorAll('tr[data-k]').length]
 }))
}
}finally{await b.close()}})()
