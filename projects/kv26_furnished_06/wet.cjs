const fs=require('node:fs')
const {chromium}=require('../../viewer/node_modules/playwright')
const {pathToFileURL}=require('node:url')
const get=n=>fs.readFileSync(__dirname+'/'+n)
const model=JSON.parse(get('audit.json')).wet_zone
const items=JSON.parse(get('furniture.json')).items
const [x,y,z,w,d,h]=items['wet-tray'].parts[0].q
if (x!==10960 || w!==132 || d!==126 || model.rear_slot_mm!==54 || model.drip_edge_over_bowl_mm!==34) throw Error('Refresh diagram')
const shot=(key,alt,hidden=false)=>`<img ${hidden?'hidden':''} alt="${alt}" src="data:image/png;base64,${get('wet_'+key+'.png').toString('base64')}">`
const html=`<!doctype html><html lang="ru"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Квартира 26 · Мойка</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#302b24;background:#faf8f3;font:16px/1.4 -apple-system,BlinkMacSystemFont,Arial,sans-serif}main{max-width:1180px;margin:auto;padding:28px 40px}header,.bar,nav{display:flex;align-items:center;justify-content:space-between;gap:6px}header{font-size:12px;color:#715c45;text-transform:uppercase;letter-spacing:2px;border-bottom:1px solid #bcae99;padding-bottom:11px}h1,h2{font:normal 40px Georgia,serif;letter-spacing:-1.3px;margin:17px 0 18px}h2{font-size:23px;letter-spacing:-.5px;margin:12px 0 5px}
button{border-radius:24px;padding:8px 17px;background:transparent;color:inherit;cursor:pointer;border:1px solid #c9bdad;font:inherit}button[aria-pressed=true]{background:#41584f;border-color:#41584f;color:#fff}
section{display:grid;grid-template-columns:1.09fr 1fr 1fr;gap:18px}figure{margin:0;min-width:0}img{width:100%;height:314px;display:block;object-fit:cover;object-position:50% 43%;border-radius:4px}img[hidden]{display:none}p{margin:0;font-size:15px}article{background:#e7ece7;margin:18px 0 12px;padding:14px 19px;display:grid;align-items:center;gap:24px;grid-template-columns:360px 1fr}article h2{margin-top:0}svg{width:100%;display:block}footer{font-size:13px;color:#645949}svg text{font:14px Arial;fill:#263f38}
@media screen and (max-width:920px){main{padding:20px}section{grid-template-columns:1fr 1fr}figure:first-child{grid-column:1/-1}h1{font-size:31px}.bar{display:block}nav{justify-content:start;margin-bottom:15px}article{grid-template-columns:1fr}svg{max-width:450px}figure:first-child img{height:410px;object-fit:contain;background:#e8e2d9}}
@media screen and (max-width:560px){section{display:block}header{font-size:10px}button{font-size:14px;padding:7px 12px}figure{margin-bottom:19px}figure:first-child img,img{height:auto;aspect-ratio:1;object-fit:cover}article{padding:14px}}
@page{size:A4 landscape;margin:0}
@media print{body{-webkit-print-color-adjust:exact}main{padding:22px 36px}img{height:288px}nav{display:none}article{margin:15px 0 10px;padding:10px 19px}h1{font-size:36px}footer{font-size:13px}}
</style><main>
<header><span>Квартира 26　/　Кухня</span><span>Archicad　·　06</span></header>
<div class="bar"><h1>Всё под рукой у мойки</h1><nav><button aria-pressed="true">Без доски</button><button aria-pressed="false">С доской</button><button aria-pressed="false">Сверху</button></nav></div>
<section>
<figure>${shot('sink','Мойка со стороны кухни')}${shot('board','Доска над чашей',true)}${shot('top','Вид на чашу сверху',true)}<h2>Два канала воды</h2><p>Слева рычаг фильтрованной воды, справа обычной. Чаша 34 × 40 × 19 см. Для нарезки между мойкой и плитой остаётся 79,2 см.</p></figure>
<figure>${shot('caddy','Съёмный держатель слева от крана')}<h2>Губка и скребок</h2><p>В открытой решётке губка стоит на ребре. У скребка своя ячейка. Решётку и наклонный лоток можно поднять по отдельности и промыть.</p></figure>
<figure>${shot('soap','Помпа для средства справа от крана')}<h2>Дозатор Fairy</h2><p>Справа от смесителя помпа на 300 мл. Носик выходит над чашей. Лоток для запасной бутылки стоит внизу справа, за контейнерами.</p></figure>
</section>
<article>
<svg viewBox="0 0 365 114" role="img" aria-label="Разрез через лоток и край доски">
<path d="M159 66H354V104H159Z" fill="#faf8f3"/><path d="M155 110V66H354" stroke="#797e7b" stroke-width="4" fill="none"/>
<rect x="4" y="37" width="90" height="25" rx="4" fill="#b08964"/><text x="23" y="54" style="fill:white">Доска</text>
<path d="M117 48L266 33" stroke="#48524c" stroke-width="5"/><path d="M175 43V66M250 36V66" stroke="#48524c" stroke-width="5"/>
<path d="M230 26L144 35L151 29M144 35L153 39M117 57V80L111 72M117 80L123 72" stroke="#257b88" stroke-width="2" fill="none"/>
<path d="M94 70V98M155 70V98M94 92H155" stroke="#253a36" fill="none"/>
<text x="39" y="97">54 мм</text><text x="179" y="92">Столешница</text><text x="121" y="17">Сток в чашу</text>
</svg>
<div><h2>Лоток выступает над чашей на 34 мм</h2><p>Съёмная доска 39 × 40 см опирается по бокам. Сзади остаётся полоса шириной 54 мм. В неё направлены слив лотка и носик дозатора. Под мойкой предусмотрен поддон с бортиками 22 мм.</p></div></article>
<footer>Эскиз для подбора оборудования. До сверления сверить шаблоны, ход рычага, место под флакон и сифон. На образце проверить устойчивость доски и сток. Ржавеющую мочалку заменить. Для самой мойки использовать мягкую губку.</footer>
</main><script>
const buttons=[...document.querySelectorAll('button')],shots=document.querySelectorAll('figure:first-child img')
buttons.forEach((b,i)=>b.onclick=()=>buttons.forEach((t,j)=>{t.setAttribute('aria-pressed',i===j);shots[j].hidden=i!==j}))
</script></html>`
fs.writeFileSync(__dirname+'/wet.html',html)
;(async()=>{
const browser=await chromium.launch({channel:'chrome',headless:true})
try{
const page=await browser.newPage()
await page.goto(pathToFileURL(__dirname+'/wet.html').href)
await page.waitForFunction(()=>Array.from(document.images).every(img=>img.naturalWidth>0))
for(const width of [360,390,810,1190]){
await page.setViewportSize({width,height:850})
for(const name of ['С доской','Сверху','Без доски']){
await page.getByRole('button',{name,exact:true}).click()
if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth || document.querySelectorAll('img:not([hidden])').length!==3))throw Error(name)
}}
await page.pdf({path:__dirname+'/wet.pdf',printBackground:true,preferCSSPageSize:true})
}finally{await browser.close()}
})()
