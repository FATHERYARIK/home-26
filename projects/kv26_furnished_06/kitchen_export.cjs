const {chromium}=require('../../viewer/node_modules/playwright');
const {pathToFileURL}=require('url');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try{
 const page=await browser.newPage({viewport:{width:1240,height:900}});
 await page.goto(pathToFileURL(__dirname+'/kitchen.html').href);
 await page.waitForFunction(()=>[...document.images].every(i=>i.complete&&i.naturalWidth>0));
 for(const width of [390,1240]){
  await page.setViewportSize({width,height:900});
  for(const name of ['СВЧ','Проход','Нарезка','Сортировка','Котёл','Над окном','Чайник','Сушка','У мойки','Доска','Общий вид','Кухня']){
   await page.getByRole('button',{name,exact:true}).click();
   if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth||document.querySelectorAll("section:not([hidden]) img").length!==2))throw Error(name);
  }
 }
 await page.pdf({path:'kitchen.pdf',printBackground:true,preferCSSPageSize:true});
 }finally{await browser.close()}
})();
