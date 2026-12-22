const fs=require("node:fs")
const {chromium}=require('../../viewer/node_modules/playwright')
const {pathToFileURL}=require('node:url')
const names=['office_evening','office_day','bed_evening','bed_day','desk_evening','chair_evening','coffee_evening']
const data=Object.fromEntries(names.map(n=>[n,'data:image/png;base64,'+fs.readFileSync(n+'.png').toString('base64')]))
fs.writeFileSync('rooms.html',fs.readFileSync('rooms.tpl','utf8').replace('@FILES@',JSON.stringify(data)))
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true})
 try{
 const p=await browser.newPage()
 p.on('pageerror',err=>{throw err})
 await p.goto(pathToFileURL(__dirname+'/rooms.html').href)
 for(const [width,height] of [[1366,900],[390,844]]){
 await p.setViewportSize({width,height})
 for(const name of ['Кабинет','Работа','Спальня','Вечер','Кофе','Стол','Кресло']){
 await p.getByRole('button',{name,exact:true}).click()
 const check=await p.evaluate(async()=>{await document.querySelector('#view').decode();return [document.querySelector('#view').naturalWidth,document.documentElement.scrollWidth]})
 if(check[0]!==1152||check[1]>width) throw new Error([name,...check])
 }
 await p.locator('#view').click()
 await p.waitForSelector('dialog[open]')
 await p.keyboard.press('Escape')
 await p.getByRole('button',{name:'Спальня'}).click()
 if(process.argv[2])await p.screenshot({path:process.argv[2]+'/gallery'+width+'.png'})
 console.log(width,'7 views, zoom OK')
 }
 }finally{await browser.close()}
})()
