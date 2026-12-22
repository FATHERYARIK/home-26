from pathlib import Path
panels=[
 ('run','Кухня','Рядом с матовым белым верхом тёплый дуб задаёт основной цвет кухни. На высоких пеналах и нижних фасадах волокна идут вертикально.', [('cask','Дуб карамель'),('ivory','Светлый камень'),('grain1','Пшеничный дуб')]),
 ('kitchen','Рабочая зона','Фартук и столешница получили спокойные прожилки. Белая эмаль у окна поддерживает тон верхних фасадов и экрана котла.', [('ivory','Тёплый белый'),('cask','Дуб фасадов'),('lime','Стена у окна')]),
 ('floor','Кабинет','Крупная кварцевая плитка с рисунком дерева стала светлее. Три варианта волокон чередуются в существующей раскладке. У кресла появилась фактура шерсти.', [('grain0','Кварцевая плитка'),('wool','Шерсть'),('smoke','Дымчатый дуб')]),
 ('office','У рабочего стола','На столешнице рисунок идёт вдоль длинной стороны. Тёмные полки и мягкий шалфей на стене обрамляют два экрана.', [('cask','Рабочая поверхность'),('sage','Шалфей'),('flannel','Фетр')]),
 ('bed','Спальня','На светлом постельном белье видно мелкое плетение. У ковра фактура крупнее. Дерево у изголовья темнее пола, а панели повторяют зелёный оттенок пледа.', [('boucle','Молочная ткань'),('sisal','Песочная шерсть'),('smoke','Дуб панелей')]),
 ('hall','Прихожая','На высоких дверцах дерево развёрнуто по высоте. Более светлый оттенок дуба связывает шкаф, сиденье и открытую вешалку.', [('natural','Натуральный дуб'),('linen','Лён'),('grain2','Пшеничный дуб')]),
 ('bath','Ванная','Стены и столешница получили рисунок светлого известняка. Белая чаша отделена от камня, у смесителя матовая графитовая отделка.', [('pearl','Светлый известняк'),('natural','Тумба'),('linen','Текстиль')])]
s="""<!doctype html><html lang=ru><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>КВ 26 · Покрытия в Archicad</title><style>
*{box-sizing:border-box}body{margin:0;background:#f8f6f1;color:#253a34;font:17px/1.42 -apple-system,Arial,sans-serif}section{max-width:1280px;margin:auto;padding:32px 5vw}header{display:flex;justify-content:space-between;letter-spacing:.13em;font-size:13px;border-bottom:1px solid #b1b6ab;padding-bottom:14px}main{display:grid;grid-template-columns:1.2fr 1fr;gap:5%;margin:24px auto}figure{margin:0;position:relative}figure img{width:100%;display:block}figure+figure{position:absolute;inset:0;clip-path:inset(0 0 0 var(--at))}i{position:absolute;left:var(--at);height:100%;top:0;border-left:2px solid white;pointer-events:none}i:after{content:'↔';position:absolute;top:50%;transform:translate(-50%,-50%);background:white;color:#233b34;border-radius:50%;padding:5px 10px;font:24px Arial}article{position:relative;--at:32%;overflow:hidden;align-self:start}input{width:100%;height:100%;position:absolute;inset:0;opacity:0;cursor:ew-resize;margin:0}figcaption{position:absolute;top:12px;left:12px;background:#22332bd9;color:white;padding:5px 12px;font-size:14px}figure+figure figcaption{right:12px;left:auto}h1{font:44px/1.07 Georgia;margin:22px 0 18px}p{max-width:40ch;margin:0 0 20px}div{display:flex;align-items:center;gap:18px;margin:13px 0}div img{height:74px;width:114px;object-fit:cover}small{display:block;color:#675842;margin-top:24px;font-size:15px}footer{font-size:14px;border-top:1px solid #b1b6ab;padding-top:12px;color:#57665d}
@media screen and (max-width:740px){main{display:block}h1{font-size:35px}div img{height:53px}header{font-size:10px}}
@page{size:1400px 910px;margin:0}
@media print{section{max-width:none;padding:38px 46px;height:910px;break-after:page}main{grid-template-columns:962px auto;gap:34px}article{display:grid;grid-template-columns:1fr 1fr;gap:12px;align-self:stretch}figure+figure{position:relative;clip-path:none}input,i,small{display:none}figure img{height:643px;object-fit:contain;background:#efede7}h1{font-size:36px}div img{height:76px;width:96px}footer{font-size:16px}}
</style>"""
for i,(k,title,txt,mats) in enumerate(panels,1):
    s+=f'<section><header><span>КВ 26 &nbsp; / &nbsp; ПОКРЫТИЯ</span><span>ARCHICAD 29 &nbsp; · &nbsp; 0{i} / 07</span></header><main><article>'
    for folder,label in [('before','08 · Было'),('after','09 · Стало')]:
        s+=f'<figure><img alt="{title} · {label}" src="{folder}/{k}.png"><figcaption>{label}</figcaption></figure>'
    s+="""<i></i><input type=range min=0 max=100 value=32 aria-label="Сравнить" oninput="this.parentElement.style.setProperty('--at', this.value+'%')"></article>"""
    s+=f'<aside><h1>{title}</h1><p>{txt}</p>'
    for key,name in mats:s+=f'<div><img alt="" src="textures/kv09_{key}.jpg">{name}</div>'
    s+='<small>Потяни разделитель на изображении, чтобы сравнить версии.</small></aside></main><footer>Снимки из 3D-окна Archicad с одной точки. В версии 09 отключены контуры. Перед заказом сравните образцы при дневном и вечернем свете.</footer></section>'
Path('compare.html').write_text(s+'</html>')

