const {chromium}=require('../../viewer/node_modules/playwright');
const {pathToFileURL}=require('url');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try{
 const page=await browser.newPage({viewport:{width:1300,height:920}});
 page.on('pageerror',err=>{throw err});
 await page.goto(pathToFileURL(__dirname+'/lighting.html').href);
 await page.waitForFunction(()=>[...document.images].every(i=>i.complete&&i.naturalWidth>0));
 for(const v of ['Сон','Поздняя работа','Ужин','Разогрев','Вечер','Ночь','День','Работа']){
 await page.getByRole('button',{name:v,exact:true}).click();
 console.log(v,await page.locator('#lux li').first().innerText());}
 async function grids(){
   const count=await page.locator("select option").count()
   if(count!==19)throw new Error("zone count");
   for(let i=count-1;i>=0;i--){
     await page.selectOption("select",String(i))
     const values=await page.locator(".heat span").allTextContents()
     if(values.length!==81 || values.some(x=>!Number.isFinite(Number(x))))throw new Error("invalid grid")
   }
 }
 await grids()
 await page.waitForTimeout(400);
 await page.screenshot({path:'lighting.png'});
 await page.pdf({path:'lighting.pdf',printBackground:true,preferCSSPageSize:true});
 await page.setViewportSize({width:390,height:844});
 await grids()
 if(await page.evaluate(()=>document.documentElement.scrollWidth)>390)throw new Error('horizontal overflow');
 }finally{await browser.close()}
})();
