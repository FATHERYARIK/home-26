const fs=require('node:fs'),{chromium}=require('../../viewer/node_modules/playwright'),{pathToFileURL}=require('node:url')
const audit=JSON.parse(fs.readFileSync('audit.json'))
if(audit.dryer_mm!==600||audit.prep_mm!==792||audit.worktop_left_mm!==515) throw Error('check geometry')
const img=n=>'data:image/png;base64,'+fs.readFileSync(n+'.png').toString('base64')
const sheets=[
 ['Кухня','От пенала до окна',
 ['k26_front','Общий вид','Между чашей и стеклом плиты теперь 79,2 см вместо 64,2 см. Плита и вытяжка сдвинуты вместе на 15 см к окну.'],
 ['kitchen_review','В Archicad','Под столешницей слева направо идут посудомойка 45, мойка 45, сушка 60, два ящика под плитой 60 и тумба 30 см. Выше чайника нет шкафа.'],
 'Основная столешница 240 × 62 см. Высота от пола 90 см. Ширину рабочих участков считаем от кромок чаши и стекла.'],
 ['Доска','Слева от мойки',
 ['k26_dock','Хранение','Доска 39 × 40 см стоит на ребре у фартука. Чтобы снять, приподнимите её на 5,5 см и потяните к себе. Внизу съёмный лоток.'],
 ['k26_board','Нарезка','Боковые опоры опираются на столешницу. За доской открыты 5,4 см чаши для стока. Для обычного мытья или наполнения чайника доску лучше снять.'],
 'Все 51,5 см слева от чаши нужны для разгрузки холодильника и горячей посуды. Перед подставкой свободен прямоугольник 38 × 50 см. Для горячего используйте подставку.'],
 ['Сушка и хлеб','Два отдельных ящика',
 ['k26_dishes','Сушка','Справа от мойки тумба 60 см. Между боковинами 56,4 см. На эскизе 12 тарелок и 6 чашек. Под решёткой съёмный поддон, ниже ещё один ящик.'],
 ['k26_bread','Хлебница','Верхний ящик под чайником выдвигается на 50 см. Контейнер с крышкой 18,6 × 38,6 × 17,2 см можно вынуть целиком.'],
 'При выдвижении сушки на 45 см остаётся 64 см до стола. Табуреты лучше задвинуть. Ориентир для подбора — <a href="https://sebas.md/ru/shop/sushka-dlya-posudy-vydvizhnaya-pod-fasad-v-korpus-elitte-inoxa/">INOXA 5703EY-60PC</a>. Фактическую вместимость и ход сверить на образце.'],
 ['У котла','Свободный угол или столик',
 ['k26_corner','Свободно','Базовый вид. Верхний белый экран снимается. Внизу нет шкафа, полок или стационарной столешницы. Подводки ниже корпуса пока не показаны.'],
 ['k26_trolley','Со столиком','Вариант для примерки. Подкатной столик 40 × 40 см на уровне столешницы, зазор 1 см. Отдельная комбинация слоёв в Archicad «КВ26 • 06 • Примерка столика».'],
 'Корпус <a href="https://centr-klimata.md/ru/product/kotel_gazovyiy_innovita_kaldaia_28-35_kondens?v=1">Innovita Kaldaia 28/35</a> имеет размеры 40 × 33,5 × 74 см. Измерить подводки, краны и счётчик. До заказа согласовать экран и столик, вентиляцию и доступ с газовым специалистом.']]
const html=`<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Кухня · Квартира 26</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f7f4ee;color:#253b31;font:16px/1.44 -apple-system,BlinkMacSystemFont,Arial,sans-serif}main{max-width:1470px;margin:auto;padding:0 4vw 22px}header,nav,.top,footer,.modes{display:flex;align-items:center;justify-content:space-between;gap:6px}header{border-bottom:1px solid #ddd5c8;padding:16px 0}header b,small{letter-spacing:2px;text-transform:uppercase;font-size:12px}h1{font:400 clamp(32px,3.5vw,59px)/1.07 Georgia,serif;letter-spacing:-1.8px;margin:23px 0 21px}button{font:inherit;font-size:15px;padding:10px 13px;cursor:pointer;background:none;color:inherit;border:1px solid transparent;border-radius:35px}button:hover{border-color:#87735c}button[aria-pressed=true]{background:#2c493f;color:white}.modes{background:#e6e2d7;border-radius:40px;padding:4px}.modes button[aria-pressed=true]{background:#fff;color:#273c32;box-shadow:0 1px 4px #34261220}
figure{margin:0;display:grid;grid-template-columns:minmax(0,1.8fr) minmax(280px,1fr);gap:3vw;align-items:center}figure[hidden],section[hidden]{display:none}img{width:100%;height:clamp(375px,61vh,760px);object-fit:contain;border-radius:5px;background:#e6e1d8;cursor:zoom-in}p{margin:0}h2{font:32px Georgia;margin:12px 0}small,a{color:#865638}aside{margin-top:17px;padding:15px 19px;background:#e7ebe3;border-radius:5px}footer{font-size:13px;color:#655f53;margin-top:18px}
dialog{padding:0;border:0;width:100vw;max-width:100vw;max-height:100vh}dialog img{display:block;background:#141815;height:100vh;cursor:zoom-out}
@media(max-width:860px){figure,header,footer,.top{display:block}header{padding:10px 0}nav{justify-content:flex-start;flex-wrap:wrap;margin:6px 0 0}button{font-size:14px;padding:9px}h1{margin:16px 0}.modes{display:inline-flex;margin-bottom:14px}img{height:auto;max-height:52vh}figcaption{margin-top:12px}h2{font-size:26px}aside{font-size:15px}}
@page{size:A4 landscape;margin:0}
@media print{body{-webkit-print-color-adjust:exact}main{padding:0 36px}header,footer,.modes{display:none}section,section[hidden]{display:block;break-after:page;padding-top:8px}section:last-of-type{break-after:auto}.pair{display:grid;grid-template-columns:1fr 1fr;gap:23px}figure,figure[hidden]{display:block}img{height:372px;margin-bottom:10px}h1{font-size:35px}h2{font-size:23px;margin:4px 0}p,aside{font-size:15px}}
</style><main><header><b>Квартира 26　 /　 Кухня</b><nav>${sheets.map(s=>'<button>'+s[0]+'</button>').join('')}</nav></header>
${sheets.map(([t,title,a,b,note],i)=>`<section><div class="top"><h1>${title}</h1><div class="modes"><button>${a[1]}</button><button>${b[1]}</button></div></div><div class="pair">${[a,b].map(([pic,name,desc],j)=>`<figure><img src="${img(pic)}" alt="${name}"><figcaption><small>0${i+1}　/　${t}</small><h2>${name}</h2><p>${desc}</p></figcaption></figure>`).join('')}</div><aside>${note}</aside></section>`).join('')}
<footer><span>Визуализации по модели Archicad · Эскиз для обсуждения с мебельщиком</span><span>Нажмите на изображение, чтобы увеличить</span></footer></main><dialog><img alt="Подробный вид"></dialog>
<script>
const secs=[...document.querySelectorAll("section")],dlg=document.querySelector("dialog")
function bind(els,items){function show(i){els.forEach((b,j)=>{b.setAttribute("aria-pressed",i===j);items[j].hidden=i!==j;b.onclick=()=>show(j)})}show(0)}
bind(document.querySelectorAll('nav button'),secs)
secs.forEach(sec=>bind(sec.querySelectorAll('.modes button'),sec.querySelectorAll('figure')))
document.querySelectorAll('figure img').forEach(im=>im.onclick=()=>{dlg.querySelector('img').src=im.src;dlg.showModal()})
dlg.onclick=()=>dlg.close()
</script></html>`
fs.writeFileSync('counter_review.html',html)
;(async()=>{
const browser=await chromium.launch({channel:'chrome',headless:true})
try{
 const p=await browser.newPage()
 await p.goto(pathToFileURL(__dirname+'/counter_review.html').href)
 for(const width of [390,1380]){
 await p.setViewportSize({width,height:900})
 for(const n of [0,1,2,3]){
 await p.locator('nav button').nth(n).click()
 for(const j of [0,1]){
 await p.locator('section:visible .modes button').nth(j).click()
 if(!await p.evaluate(async()=>{const im=document.querySelector('section:not([hidden]) figure:not([hidden]) img');await im.decode();return im.naturalWidth>600&&document.documentElement.scrollWidth<=innerWidth}))throw Error([n,j,width])
 }
 }}
 await p.locator('figure:visible img').click()
 await p.locator('dialog[open]').waitFor()
 await p.keyboard.press('Escape')
 await p.pdf({path:'counter_review.pdf',preferCSSPageSize:true,printBackground:true})
 console.log('8 views verified, both widths')
}finally{await browser.close()}
})()
