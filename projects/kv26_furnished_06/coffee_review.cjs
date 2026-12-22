const {chromium}=require('../../viewer/node_modules/playwright')
const {pathToFileURL}=require('url')
const fs=require('fs')
const image=(name,alt,cls='')=>`<img class="${cls}" alt="${alt}" src="data:image/png;base64,${fs.readFileSync(__dirname+'/'+name+'.png').toString('base64')}">`
const ranges=[['У СВЧ',515],['Мойка',340],['Нарезка',792],['Индукция',306],['Чайник',447]]
const cuts=ranges.map(([name,n])=>`<div style="flex:${n}">${name}<b>${String(n/10).replace('.',',')} см</b></div>`).join('')
const out=`<!doctype html><html lang="ru"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Квартира 26 · Чайник и сушка</title>
<style>
*{box-sizing:border-box}body{background:#f9f6ef;color:#312921;font:16px/1.4 -apple-system,BlinkMacSystemFont,Arial,sans-serif;margin:0}main{max-width:1220px;margin:auto;padding:26px 40px}header,.bar,nav,.run{display:flex;align-items:center;justify-content:space-between;gap:5px}header{font-size:12px;color:#7c624c;letter-spacing:1.8px;text-transform:uppercase;border-bottom:1px solid #baad9a;padding-bottom:10px}h1{font:normal 39px Georgia,serif;letter-spacing:-1.15px;margin:15px 0 20px}button{font:inherit;cursor:pointer;border:1px solid #c9b79f;padding:8px 16px;border-radius:30px;background:none;color:inherit}button[aria-pressed=true]{background:#574133;color:white}article{display:grid;grid-template-columns:1.52fr 1fr 1fr;gap:16px}figure{margin:0;min-width:0}img{width:100%;height:310px;object-fit:cover;object-position:50% 44%;display:block;border-radius:4px}.full{object-position:50% 47%}[hidden]{display:none}h2{font:normal 23px Georgia,serif;margin:12px 0 6px}p{margin:0;font-size:15px}.run{gap:3px;margin:18px 0 6px}.run div{text-align:center;padding:9px 0;background:#e7e0d4;font-size:15px}.run b{display:block;font-size:17px}.run div:nth-child(3){color:white;background:#506656}.run div:last-child{background:#926548;color:white}small{color:#74644f}footer{margin-top:17px;border-top:1px solid #c9bca8;padding-top:11px;font-size:14px;color:#51443a}
@media screen and (max-width:950px){main{padding:18px}.bar{display:block}nav{justify-content:start;margin:0 0 15px;flex-wrap:wrap}button{padding:7px 10px;font-size:14px}h1{font-size:32px}article{grid-template-columns:1fr 1fr}article figure:first-child{grid-column:1/-1}header{font-size:10px}.run div,.run b{font-size:12px}.run{gap:2px}.full{height:auto;aspect-ratio:1.35}}
@media screen and (max-width:580px){article{display:block}figure{margin-bottom:22px}.run div,.run b{font-size:11px}img{height:auto;aspect-ratio:1.18}.full{aspect-ratio:1.05}}
@page{size:A4 landscape;margin:0}
@media print{body{-webkit-print-color-adjust:exact}main{padding:24px 36px}nav{display:none}h1{font-size:35px}img,.full{height:290px;max-height:290px}footer{font-size:13px}}
</style>
<main><header><span>Квартира 26　/　Кухня</span><span>Archicad　 ·　 06</span></header>
<div class="bar"><h1>Чайник у окна, сушка в ящике</h1><nav><button aria-pressed="true">Сейчас</button><button aria-pressed="false">Было</button><button aria-pressed="false">Открыть сушку</button></nav></div>
<article>
<figure><div id="new">${image("counter","Кухня после изменений","full")}</div>
<div hidden id="old">${image("previous_counter","Предыдущий вариант кухни","full")}</div>
<h2 id="caption">Столешница 240 × 62 см</h2>
<p id="descr">Посудомойка слева от мойки. Справа под столешницей выдвижная сушка. Сортировка переехала под мойку. Верхние шкафы свободны для хранения.</p></figure>
<figure>${image('rack','Выдвижная сушка справа от мойки')}<h2>Нижняя сушка</h2><p>В тумбе шириной 60 см выдвижная решётка для двенадцати тарелок и шести чашек в эскизе. Капли собираются в съёмном поддоне. Снизу отдельный ящик.</p></figure>
<figure>${image('kettle','Чайник у окна')}<h2>Чайник у окна</h2><p>В ящике под чайником хлебница. От чайника до стекла индукции 20,8 см. Справа от плиты осталось место для чашки.</p></figure>
</article>
<div class="run">${cuts}</div><small>Столешница слева направо по виду из кухни. Указаны расстояния по краям чаши и стекла плиты.</small>
<footer><b>Перед заказом</b> сверить открывание крышки чайника, место розетки, защиту от нагрева и ход направляющих, проветривание и доступ к поддону. Замерить арматуру и счётчик. С газовым специалистом проверить допустимость экрана, зазоры, вентиляцию и доступ для обслуживания.</footer>
${fs.readFileSync(__dirname+'/drawer.tpl','utf8').replace('@HERO@',image('dry_hero','Выдвижной ящик с посудой'))}
</main>
<template id="open">${image('kitchen_use','Рабочая зона с выдвинутой сушкой','full')}</template>
<script>
const buttons = [...document.querySelectorAll("button")],current=document.getElementById('new'), old=document.getElementById('old'), first=current.innerHTML
buttons.forEach((btn,i)=>btn.onclick=()=>{
buttons.forEach((b,j)=>b.setAttribute("aria-pressed",i===j))
current.hidden=i===1;old.hidden=i!==1
current.innerHTML=i===2?document.getElementById('open').innerHTML:first
document.getElementById('caption').textContent=['Столешница 240 × 62 см','Прежнее расположение','Рабочая зона крупнее'][i]
document.getElementById('descr').textContent=[orig,'Раньше была сушка 45 см и высокий экран до пола. На схеме ниже указаны новые размеры.','Сушка выдвигается на 45 см. Между её открытым фасадом и столом 64 см. Слева от мойки осталось 51,5 см для горячей посуды.'][i]
})
const orig=document.getElementById('descr').textContent
</script></html>`
fs.writeFileSync(__dirname+'/coffee.html',out)
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true})
 try{
 const page=await browser.newPage()
 await page.goto(pathToFileURL(__dirname+'/coffee.html').href)
 for(const width of [360,390,820,1190]){
 await page.setViewportSize({width,height:900})
 for(const name of ['Было','Открыть сушку','Сейчас']){
 await page.getByRole('button',{name,exact:true}).click()
 await page.waitForFunction(()=>Array.from(document.images).every(i=>i.naturalWidth>0))
 if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth || document.querySelectorAll('[aria-pressed=true]').length!==1))throw Error(name)
 }}
 for(const id of ['dw','tray']){
 await page.locator('#'+id).uncheck()
 if(await page.locator(id==='dw'?'#door':'#drawer').isVisible())throw Error(id)
 await page.locator('#'+id).check()
 }
 await page.pdf({path:__dirname+'/coffee.pdf',printBackground:true,preferCSSPageSize:true})
 }finally{await browser.close()}
})()
