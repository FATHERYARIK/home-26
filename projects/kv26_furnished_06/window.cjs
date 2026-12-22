const fs = require('node:fs')
const {chromium} = require('../../viewer/node_modules/playwright')
const {pathToFileURL} = require('node:url')
const read = name => fs.readFileSync(__dirname + '/' + name)
const model = JSON.parse(read('furniture.json')).items
const pipe = model.pipe.parts.find(p => p.q[3] > 1100).q
const bottom = model["screen-pipe"].parts[0].q
const ceiling = model["canvas-26-33"].parts[0].q[2]
const slab = 2600, head = 2450, side = bottom[4]
if (side !== slab - bottom[2] || side!==140 || ceiling!==2540) throw Error('Check section dimensions')
const x = n=>90+1.5*n, y=n=>80+1.5*(slab-n)
const shots = ['panel','panel_open'].map((name,i)=>'<img '+(i?'hidden':'')+' alt="'+(i?'За панелью':'Вид со стороны кухни')+'" src="data:image/png;base64,'+read(name+'.png').toString('base64')+'">').join('')
const html = `<!doctype html><html lang="ru"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Квартира 26 · Над кухонным окном</title>
<style>
*{box-sizing:border-box}body{background:#faf8f4;color:#302f2a;font:16px/1.42 -apple-system,BlinkMacSystemFont,Arial,sans-serif;margin:0}main{margin:auto;max-width:1190px;padding:30px 42px}header,nav{display:flex;align-items:center;justify-content:space-between;gap:6px}header{font-size:12px;letter-spacing:2px;text-transform:uppercase;color:#79583e;border-bottom:1px solid #c7bfb1;padding-bottom:12px}h1{font:normal 43px Georgia;letter-spacing:-1.5px;margin:17px 0 22px}section{display:grid;grid-template-columns:1fr 1fr;gap:36px}figure{margin:0;min-width:0}img{width:100%;height:460px;object-fit:cover;object-position:50% 15%;border-radius:3px}button{font:inherit;border:1px solid #c7bfb1;border-radius:22px;background:none;color:inherit;padding:6px 16px;cursor:pointer}button[aria-pressed=true]{background:#574433;color:#fff}nav{justify-content:center;margin-top:10px}svg{width:100%;display:block}p{margin:8px 0 0}footer{margin-top:22px;border-top:1px solid #c7bfb1;padding-top:13px;color:#585247;font-size:14px}b{color:#83421f}figcaption{display:none}text{font:15px Arial,sans-serif;fill:#353a35}.small{font-size:13px;fill:#746755}.key{font:bold 16px Arial;fill:#9e471e}
@media(max-width:800px){section{grid-template-columns:1fr;gap:18px}main{padding:20px}h1{font-size:32px}header{font-size:10px}img{height:auto}button{font-size:14px;padding:7px 10px}}
@page{size:A4 landscape;margin:0}@media print{body{-webkit-print-color-adjust:exact}main{padding:26px 40px}nav{display:none}figcaption{display:block;margin-top:10px;color:#736959}}
</style><main>
<header><span>Квартира 26　/　Кухня</span><span>Эскиз　·　06</span></header>
<h1>Потолок над кухонным окном</h1>
<section><figure>${shots}<nav><button aria-pressed="true">С панелью</button><button aria-pressed="false">За панелью</button></nav><figcaption>Вид из Archicad со стороны обеденного стола</figcaption></figure>
<div><svg viewBox="0 0 500 393" role="img" aria-label="Поперечный разрез короба в миллиметрах">
<defs><pattern id="cut" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#dfdbd4"/><path d="M0 8L8 0" stroke="#ccc7be"/></pattern></defs>
<text x="0" y="15" class="small">РАЗРЕЗ　 /　 РАЗМЕРЫ В ММ</text>
<path d="M12 47H485V80H90V305H12Z" fill="url(#cut)"/>
<text x="345" y="68">Плита  2600</text>
<path d="M12 305H90V80H485" stroke="#494740" fill="none" stroke-width="1.5"/>
<path d="M12 305H46V376H12" fill="#dae8ec"/><path d="M46 305V376" stroke="#91aab0" stroke-width="5"/>
<text x="137" y="376" class="small">Верх проёма  2450</text>
<path d="M90 305L120 371H130" stroke="#90877a" fill="none"/>
<path d="M291 80H300V170H291Z" fill="#80786e"/>
<path d="M300 170H485" stroke="#2f625a" stroke-width="4"/>
<text x="351" y="193" style="fill:#2f625a">Полотно  2540</text>
<path d="M291 170H300V290H90V281H291Z" fill="#c3895b" stroke="#81512d"/>
<circle cx="${x(pipe[1]+pipe[4]/2)}" cy="${y(pipe[2]+pipe[5]/2)}" r="${pipe[4]*.75}" fill="#edeae4" stroke="#565348" stroke-width="2"/>
<text text-anchor="middle" x="165" y="203">Труба</text><text text-anchor="middle" class="small" x="165" y="223">Ø ${pipe[4]}*</text>
<g stroke="#746755" fill="none"><path d="M90 106H291M90 101V111M291 101V111M325 80V290M320 80H330M320 170H330M320 290H330"/></g>
<rect x="171" y="95" width="43" height="22" fill="#faf8f4"/><text x="192" y="111" text-anchor="middle">${side}</text>
<text x="337" y="130">${slab-ceiling}</text><text x="337" y="236" class="key">${ceiling-bottom[2]} видно</text>
<path d="M92 297.5H168L195 322H223" stroke="#9e471e" fill="none"/><text x="231" y="327" class="key">${bottom[2]-head} до проёма</text>
<text x="326" y="373" class="small">* Условный диаметр</text>
</svg>
<p><b>Запас над окном всего ${bottom[2]-head} мм.</b> Полотно подходит к грани короба по всей длине ${bottom[3]} мм. В эскизе короб имеет сечение ${side} × ${side} мм.</p>
<p>Для проверки нужны два размера с учётом муфт и отводов. Измерить вылет от стены до передней точки трубы и расстояние от плиты до её нижней точки.</p></div></section>
<footer>Эскиз для обсуждения с замерщиком. Опускание потолка, положение трубы и габариты короба предварительные. До изготовления газовый специалист должен проверить допустимость панелей, материал, вентиляцию, зазоры и доступ к котлу и соединениям.</footer>
</main><script>
const buttons=[...document.querySelectorAll("button")];buttons.forEach((b,i)=>b.onclick=()=>buttons.forEach((el,j)=>{el.setAttribute("aria-pressed",i===j);document.images[j].hidden=i!==j}))
</script></html>`
fs.writeFileSync(__dirname+'/window.html',html)
;(async()=>{
const browser = await chromium.launch({channel:'chrome',headless:true})
try{
const page=await browser.newPage()
await page.goto(pathToFileURL(__dirname+'/window.html').href)
for(const width of [390,1190]){
await page.setViewportSize({width,height:850})
for (const name of ['За панелью','С панелью']){
await page.getByRole('button',{name,exact:true}).click()
if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth || document.querySelectorAll('img:not([hidden])').length!==1))throw Error(name)
}}
await page.pdf({path:__dirname+'/window.pdf',printBackground:true,preferCSSPageSize:true})
}finally{await browser.close()}
})()
