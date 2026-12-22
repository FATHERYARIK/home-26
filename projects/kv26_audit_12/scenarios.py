import json,math,csv,hashlib
from pathlib import Path
from collections import Counter
from shapely import box,union_all,Point
from shapely.affinity import rotate,translate
R=Path(__file__).resolve().parent
def read(f):return json.loads((R/f).read_text())
d=read('final.json')
a=read('baseline.json')
def shape(src,k,i=None,lo=0,hi=3000):
 return union_all([box(x,y,X,Y)for p in src.values()if p['key']==k and (i==None or p['i'] in i)for x,y,z,X,Y,Z in [p['box']] if hi>z and lo<Z])
def now(k,*args):return shape(d,k,*args)
def bounds(k,*args): return now(k,*args).bounds
def sweep(k,i,origin,deg=90):
    g=now(k,i)
    return union_all([rotate(g,n,origin)for n in range(deg+1)])
def data():
 table=now('dining')
 before=shape(a,'dining')
 sofa=now('sofa')
 rack=translate(now('dryer-front'),-455,0)
 oven=box(10520-550,3053,10520,3647)
 dishwasher=box(10530-725,2602,10530,3048)
 fridge=box(10520-584,4229,10520,4248)
 swing=sweep('A12-Pivot',[6,7,8,10,11,13,14,15,16],(8194,6226.5))
 waist=now('Vanity',None,568,1990)
 bath=now('Bath')
 cab=sweep('A12-Cabinet',[12,13,14,15,16,17],(8143,7570))
 bed=now('bed')
 seat=translate(now('vanity-chair'),-400,0)
 balcony=Point(4180,0).buffer(1110,quad_segs=128).intersection(box(3070,0,4180,1110))
 moves=[translate(now(k),-450,0) for k in ('dining-chair-north','dining-chair-south')]
 q={'Торец стола до тележки, до':before.distance(shape(a,'cart')),'Торец до стены у окна':table.bounds[1],'Рабочий проход до столешницы':now('worktop').distance(table),'До открытой сушки (ход 455)':rack.distance(table),'ПММ (вылет 725) до дивана':dishwasher.distance(sofa),'Духовка (550) до дивана':oven.distance(sofa),'Холодильник при 90° до выступа':fridge.distance(box(8045,4015,9165,4290)),'Стул до дивана при сдвиге 450':min(p.distance(sofa)for p in moves),'Створка душа до полотенца':swing.distance(now('Towel')),'Створка душа до умывальника':swing.distance(waist),'Дверца шкафа до бортика':sweep("A12-Cabinet",[12],(8143,7570)).distance(bath),'Между ванной и фасадами тумбы':bath.distance(now('Vanity')),'Между кроватью и шкафом':bed.distance(now('bedroom-wardrobe')),'Балкон до убранного пуфа':balcony.distance(now('vanity-chair')),'Кресло до стены при откате 350':7120-350-bounds('office-chair')[2],'Между креслом и консолью':now('office-pouf').distance(now('office-media')),'Открытая дверь ванной до стены холла':5785-820-4365,'Перед унитазом до закрытой двери':bounds('WC-suite')[1]-5960}
 print({k:round(v,1) for k,v in q.items()})
 assert seat.intersects(balcony) and all(x>0 for x in q.values())
 for p in moves:assert not any(p.intersects(now(k))for k in ['sofa','media','cat-food','tv'])
 assert all(not swing.intersects(now(k))for k in ['Towel','Vanity','Bath-shower','A12-Cabinet','A12-Niche'])
 assert not swing.intersects(now('A12-Pivot',[0,1,2,3,4]))
 assert not swing.intersects(cab)
 assert not balcony.intersects(now('vanity'))
 for k in ['Wall','Window','Door','Slab']:
    assert {g:v for g,v in d.items() if v['key']==k}=={g:v for g,v in a.items() if v['key']==k}
 with open('clearance.csv','w',encoding='utf-8-sig') as f:
    w=csv.writer(f,delimiter=';');w.writerow(['Сценарий по модели','Минимальный зазор в плане, мм','Комментарий'])
    for k,v in q.items():w.writerow([k,round(v),'Проверка по габаритам. Фурнитура и размеры человека не включены.'])
    w.writerow(['Пуф выдвинут на 400',0,'Пересекает сектор открывания балкона'])
 pairs=read('final-clash.json')
 category=lambda x,y:'Стыки стен' if x==y=='Wall' else 'Одна группа' if x==y else 'Декоративная облицовка пола' if 'quartz'in (x,y) else 'Заполнение проёма'if {x,y}&{'Door','Window'}else 'Прочее'
 count=Counter()
 with open('clashes.csv','w',encoding='utf-8-sig') as f:
    w=csv.writer(f,delimiter=';')
    w.writerow(['Категория','А','№','Б','№','GUID А','GUID Б'])
    for g,h in pairs:
        x,y=d[g],d[h];t=category(x['key'],y['key']);count[t]+=1
        w.writerow([t,x['key'],x['i'],y['key'],y['i'],g,h])
 print(count)
 assert hashlib.sha256((R.parent/'kv26_services_11/kv26_services_11.pln').read_bytes()).hexdigest()==(R/'source.sha256').read_text()
 (R/'audit.json').write_text(json.dumps(dict(clearances=q,contacts=count,objects=len(d),balconyConflict=True),ensure_ascii=False,indent=2))
if __name__=='__main__':data()
