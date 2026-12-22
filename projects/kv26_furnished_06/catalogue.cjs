const fs = require('node:fs')
const assert = require('node:assert/strict')
const {pathToFileURL} = require('node:url')
const {chromium} = require('../../viewer/node_modules/playwright')
const md = {
  "mw": "https://ultra.md/product/binovenmicrounde-bosch-bfl524mb0",
  "ov": "https://ultra.md/product/binovenel-bosch-hba534eb0",
  "fr": "https://darwin.md/frigider-bosch-kin86vfe0-cu-2-camere-white.html",
  "dw": "https://darwin.md/masina-de-spalat-vase-bosch-spv2ikx10e-full-size-black.html",
  "hb": "https://smadshop.md/ro/electrocasnice-online/plita-incorporabila-cu-inductie-bosch-pib375fb1e-black.html",
  "hd2": "https://bomba.md/ro/product/hota-telescopica-bosch-dfm064w54-1-motoare-405-m3-h-596-cm-inox-727543/",
  "sk5": "https://franke.arthouse.md/chiuvete-si-baterii/chiuvete-de-bucatarie/cuve-inox/aton-anx-110-34-inox-lucios-sub-blat/",
  "j": "https://uno.md/ru/product/787621-smesitel-dlya-kuhni-blanco-fontas-ii-chernyy-526157",
  "soap2": "https://www.pandashop.md/ru/product/active-sm-black-matt-00322017/",
  "co": "https://bomba.md/ro/product/fierbator-de-apa-electric-bosch-twk3p420-601449/",
  "fi": "https://aquadom.md/Bytovyye-Filtry-dlya-vody-pod-moyku/crystal-solo"
}
const items = require('./furniture.json').items
const audit = require('./audit.json')
const parts = key => items[key].parts.map(p=>p.q)
function size(qs) {
  return [1,0,2].map(i=>Math.max(...qs.map(q=>q[i]+q[i+3]))-Math.min(...qs.map(q=>q[i])))
}
// Installation envelopes exclude projecting knobs, handles and surface markings.
for (const [qs, expected] of [
  [parts('fridge-unit'),[541,548,1772]],
  [parts('oven').slice(0,2),[594,548,595]],
  [parts('microwave').slice(0,2),[594,317,382]],
  [parts('dishwasher').slice(4).concat([parts('dish-door')[1]]),[448,550,815]],
  [parts('hob').slice(0,2),[306,527,51]],
  [parts('hood').slice(0,2),[598,290,203]],
  [parts('sink').filter(q=>q[2]===678),[370,430,190]],
  [parts('kettle'),[216,150,275]]
]) assert.deepEqual(size(qs),expected)
assert.deepEqual(size(parts('tap')),[160,252.5,300])
assert.deepEqual(size(parts('wet-filter').slice(0,4)),[90,90,345])
assert.equal(audit.wet_zone.kettle_fill_travel,true)
assert(!items.coffee)
assert.equal(parts('hob').filter(q=>q[2]===905 && q[3]===q[4]).length,2)
assert.equal(size(parts('wet-soap').filter(q=>q[2]>=900))[2],100)
assert.deepEqual(audit.wet_zone.bowl_mm,[340,400,190])
assert.deepEqual([audit.worktop_left_mm,audit.prep_mm,audit.kettle_to_glass_mm],[515,792,208])
const data = [
  ['fr','Холодильник','KIN86VFE0','541 × 548 × 1772','Ниша 564 × 590 × 1775. За корпусом 42 мм. Сверху и снизу по 235 см² открытого сечения в эскизе.'],
  ['mw','Микроволновка','BFL524MB0','594 × 317 × 382','Ниша 564 × 590 × 382. Низ рамки на высоте 991 мм. Дверца открывается влево.'],
  ['ov','Духовой шкаф','HBA534EB0','594 × 548 × 595','Ниша 564 × 590 × 595. Низ на высоте 380 мм. Глубина без выступа ручки.'],
  ['dw','Посудомойка','SPV2IKX10E','448 × 550 × 815','Проём шириной 450 мм. Высота с регулировкой 868 мм. Фасад 446 × 725 мм.'],
  ['hb','Индукция','PIB375FB1E','306 × 527 × 51','Две зоны Ø210 и Ø145. Вырез 270 × 490 мм. По центру вытяжки.'],
  ['hd2','Вытяжка','DFM064W54','598 × 290 × 203','При выдвижении глубина 455 мм. С патрубком высота 248 мм. Вывод воздуха уточнить отдельно.'],
  ['sk5','Мойка под столешницу','122.0204.647','370 × 430 × 190','Aton ANX 110-34. Тумба 450 мм. Чаша внутри 340 × 400 мм, глубина 190 мм. Радиус углов 36 мм.'],
  ['j','Смеситель FONTAS II','526157','160 × 252,5 × 300','Слева фильтрованная вода, справа обычная. Вылет 205 мм, выход в 266 мм над столешницей.'],
  ['soap2','Дозатор Fairy','119.0547.906','Высота 100 мм','Справа от смесителя. Вмещает 300 мл. Для запаса под мойкой есть лоток 90 × 110 мм.'],
  ['fi','Фильтр под мойкой','Кристалл Соло','Ø90 × 345 мм','Место слева за контейнерами. Модель для оценки габаритов. Проверить подводку и ход картриджа.'],
  ['co','Электрочайник','TWK3P420','216 × 150 × 275','Объём 1,7 л. До стекла плиты 208 мм. Над ним нет шкафа.']
]
function row([id,label,sku,dim,note]) {
  const brand = id==='j'?'BLANCO':id==='fi'?'Аквафор':sku.includes('.')?'Franke':'Bosch'
  const locale = id==='mw'?'de-DE':'ro-RO'
  const sheet = {j:'https://www.blanco.de/armaturen/fontasiifilter/blancofontasii_59.710/526157',fi:'https://aquaphor.com/media/uploads_files/SOLO_eng_brosh_printer.pdf#page=1'}[id] || (brand==='Bosch'?'https://media3.bosch-home.com/Documents/specsheet/'+locale+'/'+sku+'.pdf#page='+(id==='co'?1:3):'https://www.franke.com/product-sheet/fks-pt-b2b/products/'+sku+'/specreport?applicationName=website&lang=pt#page=1')
  return '<tr><td><b>'+label+'</b><br><a href="'+md[id]+'">'+brand+' '+sku+'</a></td><td>'+dim+'<br><a href="'+sheet+'">Данные '+brand+'</a></td><td>'+note+'</td></tr>'
}
function table(rows){
  return '<table><thead><tr><th>Модель в Молдове</th><th>Габарит прибора</th><th>Что заложено в Archicad</th></tr></thead><tbody>'+rows.map(row).join('')+'</tbody></table>'
}
const photo=(id,alt)=>'<img alt="'+alt+'" src="data:image/png;base64,'+fs.readFileSync(id+'.png').toString('base64')+'">'
const hdr = n=>'<header>КВАРТИРА 26　 /　 КУХНЯ 06 <span>КИШИНЁВ　　 '+n+' / 02</span></header>'
const html = `<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Кухня 06 · Техника и ниши</title><style>
*{box-sizing:border-box}body{margin:0;background:#eae6df;color:#302c25;font:14px/1.37 Arial,sans-serif}
section{background:#fffdf8;max-width:794px;margin:20px auto;padding:36px 40px}
header{display:flex;justify-content:space-between;color:#765539;letter-spacing:1.5px;border-bottom:1px solid #c6b7a5;padding-bottom:12px;font-size:11px}
h1{font:normal 36px Georgia,serif;margin:21px 0 6px}p{margin:0 0 17px}
figure{margin:0;display:flex;gap:9px;height:245px}img{flex:1;min-width:0;object-fit:cover;object-position:50% 51%}
table{width:100%;border-collapse:collapse;margin:21px 0;font-size:13.5px}th{text-align:left;font-size:12px;color:#795433}th,td{padding:12px 8px 12px 0;border-bottom:1px solid #ddd4c7}td:first-child{width:29%}td:nth-child(2){width:25%}td{vertical-align:top}
a{display:inline-block;color:#275f56;font-size:12px;text-underline-offset:3px;margin-top:4px}aside{background:#eee8df;padding:16px 18px;margin-top:14px}footer{color:#655e53;font-size:12px;margin-top:16px}
.run{display:flex;gap:3px;margin-top:16px}.run div{background:#e5dccf;text-align:center;padding:10px 0;font-size:13px}.run div:nth-child(3){background:#375e53;color:white}.run b{display:block;font-size:17px}
@media screen and (max-width:660px){section{padding:17px;margin:8px auto}header{font-size:9px}h1{font-size:30px}figure{height:160px}thead{display:none}tr{display:grid;grid-template-columns:1.3fr 1fr}td:nth-child(n){width:auto}td:last-child{grid-column:1/-1}td:first-child,td:nth-child(2){border:0;padding-bottom:0}.run div{font-size:10px}.run b{font-size:14px}}
@page{size:A4;margin:0}@media print{body{background:white}section{margin:0;break-after:page}section:last-child{break-after:auto}section:last-child figure{height:214px}section:last-child td{padding:9px 6px 9px 0}}
</style>
<section>${hdr('01')}<h1>Техника и ниши</h1><p>Размеры в миллиметрах. Порядок в таблице — ширина × глубина × высота.</p>
<figure>${photo('counter','Кухонный ряд')}${photo('soup_open','Открытая СВЧ и миска справа на столешнице')}</figure>
${table(data.slice(0,6))}
<aside><b>Когда достаёте горячее.</b> Между пеналом и чашей мойки свободно 515 мм столешницы. На виде справа показана миска диаметром 220 мм. Уровень тарелки в СВЧ принят около 1050 мм от пола. Его стоит примерить на выбранной модели.</aside>
<footer>Ссылки в первом столбце ведут в местные каталоги, во втором — к производителям. Модели выбраны для проверки размеров. Наличие в магазинах и цены могут меняться.</footer></section>
<section>${hdr('02')}<h1>Мойка и рабочая поверхность</h1><p>Столешница 2400 × 620 мм на высоте 900 мм. Окно справа, пеналы слева.</p>
<figure>${photo('wet_sink','Смеситель, лоток и дозатор')}${photo('filter','Резерв для фильтра и запас Fairy под мойкой')}${photo('kettle','Чайник на столешнице')}</figure>
<div class="run">${[['У пенала',515],['Чаша',340],['Нарезка',792],['Индукция',306],['Чайник',447]].map(([k,w])=>'<div style="flex:'+w+'">'+k+'<b>'+w+'</b></div>').join('')}</div>
${table(data.slice(6))}
<aside><b>После мытья.</b> Слева от мойки стоит посудомойка. Справа под столешницей выдвигается сушка с поддоном. Ориентир для тумбы 600 мм — INOXA 5703EY-60PC. При выдвинутой сушке до стола остаётся 640 мм. Для смены картриджа снимается выдвижной блок.</aside>
<footer>Перед изготовлением проверьте шаблон мойки, ход рычага рядом с дозатором, место для сифона и шлангов, место розетки и зазоры у плиты. Положение петель, вентиляцию, цоколь и вырезы согласуйте по инструкциям купленных приборов. Размеры котла и его экрана требуют отдельной сверки на месте.</footer></section></html>`
fs.writeFileSync('catalogue.html',html)
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true})
 try{
 const page=await browser.newPage()
 await page.goto(pathToFileURL(__dirname+'/catalogue.html').href)
 for (const width of [375,794]){
 await page.setViewportSize({width,height:1122})
 assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth&&[...document.images].every(i=>i.naturalWidth>0)&&document.links.length===22))
 }
 await page.emulateMedia({media:'print'})
 console.log(await page.evaluate(()=>[...document.querySelectorAll('section')].map(e=>e.offsetHeight)))
 await page.pdf({path:'catalogue.pdf',preferCSSPageSize:true,printBackground:true})
 }finally{await browser.close()}
})()
