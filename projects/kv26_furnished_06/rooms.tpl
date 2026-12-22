<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Квартира 26 · Свет в интерьере</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f6f3ec;color:#323b33;font:16px/1.47 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}main{max-width:1520px;margin:auto;padding:0 4vw 26px}header,nav,footer,#switch{display:flex;align-items:center;justify-content:space-between;gap:8px}header{padding:18px 0;border-bottom:1px solid #d7d4ca}strong,small,footer{font-size:12px;letter-spacing:1.7px;text-transform:uppercase}nav{flex-wrap:wrap;justify-content:flex-start}button{cursor:pointer;background:transparent;color:inherit;font:inherit;font-size:15px;border:1px solid transparent;padding:10px 15px;border-radius:28px}button:hover{border-color:#627462}button[aria-pressed=true]{color:white;background:#35483c}
article{display:grid;grid-template-columns:minmax(0,1.65fr) minmax(290px,1fr);gap:5vw;align-items:center;padding:26px 0}
figure{margin:0;display:flex;align-items:center;justify-content:center}img{max-width:100%;height:auto;max-height:calc(100vh - 184px);border-radius:7px;cursor:zoom-in}
h1{font:normal clamp(40px,4vw,70px)/1.04 Georgia,serif;letter-spacing:-.045em;margin:17px 0 20px}small{color:#94613b;font-weight:600}#switch{display:inline-flex;background:#e7e5da;border-radius:30px;padding:4px;gap:0;margin-bottom:8px}#switch[hidden]{display:none}
p{max-width:34em}aside{padding:0 12px 0 0}#facts{border-top:1px solid #cbcfc3;padding-top:16px;margin-top:24px;color:#6d563a;font-size:15px}footer{border-top:1px solid #d7d4ca;padding:14px 0;letter-spacing:.3px;font-size:13px;text-transform:none;color:#6b6c60}dialog{background:#151713;max-width:100vw;max-height:100vh;width:100%;height:100%;padding:0;border:none}dialog[open]{display:grid;place-items:center}dialog img{cursor:zoom-out;max-height:100vh}dialog button{color:white;position:absolute;right:16px;top:12px;background:#333b;font-size:22px}
@media(max-width:820px){article{display:block;padding:15px 0}aside{padding:16px 0 0}header{display:block;padding:12px 0 6px}nav{gap:4px;margin-top:6px}button{font-size:14px;padding:9px 11px}img{max-height:52vh}h1{font-size:36px;margin:8px 0 14px}footer{display:block}footer span{display:block}}
</style>
<main><header><strong>Квартира 26　 /　 Интерьер 06</strong><nav aria-label="Ракурсы"></nav></header>
<article><figure><img id="view" alt="" tabindex="0" role="button" aria-label="Увеличить изображение"></figure>
<aside><small id="num"></small><h1></h1><div id="switch"><button>Вечер</button><button>Работа</button></div><p id="text"></p><p id="facts"></p></aside></article>
<footer><span>Эскиз по модели Archicad · Фон за окнами и яркость условны.</span><span>Нажмите на вид, чтобы увеличить.</span></footer></main>
<dialog aria-label="Просмотр крупным планом"><button aria-label="Закрыть">×</button><img alt=""></dialog>
<script>
const src=@FILES@, $=q=>document.querySelector(q)
const rooms=[
['Кабинет','office','Кабинет у окна','Вечером гаснет Г-образная линия. Спот выделяет рельеф у кресла, другой подсвечивает книги. Свет под тумбой мягко освещает проход.','Стол 150 × 70 см стоит боком к окну. Место для кофе у входа, вдали от монитора.','Для работы включаются потолочная линия и подсветка под полкой. Настольную лампу можно приглушить отдельно.'],
['Спальня','bed','Спальня','Матовые подвесы освобождают обе тумбы. Тёплый луч направлен на панно над мягким изголовьем. У пола остаётся свет, чтобы пройти к двери.','Ширина матраса 180 см. Для проверки заложена длина 200 см. До раздвижных дверей шкафа в узком месте 67,4 см.','Включены линии вдоль кровати, перед шкафом и у рабочего стола. Свет у зеркала выделен в отдельную группу.'],
['Кофе','coffee','Кофе в кабинете','На своей тумбе рядом с входом стоят кофемашина и банки. Чашки под рукой на первой полке. Подсветка падает прямо на рабочую поверхность.','Тумба 98 × 62 см, высота 90 см. Под светильником над машиной остаётся 48,5 см. До заказа сверить бак и розетку с выбранной моделью.'],
['Стол','desk','Рабочее место','Узкая полка над экраном оставляет место для настольной лампы. Оливковая панель служит спокойным фоном для монитора.','У окна два ящика и кабельный лоток. Подсветку полки и настольную лампу можно регулировать отдельно.'],
['Кресло','chair','Уголок отдыха','Мягкое кресло стоит напротив экрана. Над ним тёплый луч освещает рельеф. Для вечернего просмотра можно оставить только свет под тумбой.','Спот Р4 направлен на стену. При монтаже стоит проверить отражения на экране с места в кресле.']]
let i=0,j=0
function show(a,b){
 i=a;j=b;const [label,id,title,desc,fact,work]=rooms[i]
 $('#num').textContent='0'+(i+1)+' / 05　 ·　 '+(b?'Рабочий свет':'Вечерний свет')
 $('h1').textContent=title;$('#text').textContent=b?work:desc;$('#facts').textContent=fact
 $('#view').src=src[id+(b?'_day':'_evening')];$('#view').alt=title
 $('#switch').hidden=!work
 ;[...$('nav').children].forEach((e,k)=>e.setAttribute('aria-pressed',k===i))
 ;[...$('#switch').children].forEach((e,k)=>e.setAttribute('aria-pressed',k===j))
}
rooms.forEach(([name],n)=>{const btn=document.createElement('button');btn.innerText=name;btn.onclick=()=>show(n,n<2?j:0);$('nav').append(btn)})
;[...$('#switch').children].forEach((btn,k)=>btn.onclick=()=>show(i,k))
$('#view').onclick=()=>{$('dialog img').src=$('#view').src;$('dialog').showModal()}
$('#view').onkeydown=e=>{if(e.key==='Enter')$('#view').click()}
$('dialog').onclick=()=>$('dialog').close()
show(0,0)
</script></html>
