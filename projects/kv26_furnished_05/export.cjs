const {chromium}=require('../../viewer/node_modules/playwright');
const {pathToFileURL}=require('url');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try{
 const page=await browser.newPage({viewport:{width:1300,height:920}});
 page.on('pageerror',err=>{throw err});
 await page.goto(pathToFileURL(__dirname+'/lighting.html').href);
 await page.waitForFunction(()=>[...document.images].every(i=>i.complete&&i.naturalWidth>0));
 for(const v of ['Ужин','Разогрев','Вечер','Ночь','День','Работа']){
 await page.getByRole('button',{name:v,exact:true}).click();
 console.log(v,await page.locator('#lux li').first().innerText());}
 await page.waitForTimeout(400);
 await page.screenshot({path:'lighting.png'});
 await page.pdf({path:'lighting.pdf',printBackground:true,preferCSSPageSize:true});
 await page.setViewportSize({width:390,height:844});
 if(await page.evaluate(()=>document.documentElement.scrollWidth)>390)throw new Error('horizontal overflow');
 }finally{await browser.close()}
})();
