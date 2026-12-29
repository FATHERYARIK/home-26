"""Build independent web sources into a display mesh and precise technical sheets (mm)."""
import csv,gzip,json,math
from collections import defaultdict
from shapely.geometry import shape,Polygon,box
from shapely.ops import unary_union

def read(root,name):
    return json.loads((root/(name+'.json')).read_text())

def model(project):
    # A GUID, not a material or a triangle index, identifies the editable part.
    records=json.load(gzip.open(project/'geometry.json.gz'))
    ids={e[0] for e in records}
    assert len(ids)==len(records)==read(project,'origin')['parts']
    for edit in read(project,'changes'):
        chosen=[p for p in records if p[0] in edit.get('ids',[]) or p[1] in edit.get('keys',[])]
        assert chosen and len(chosen)==edit['count'],edit
        if edit.get('remove'):
            records=[p for p in records if p not in chosen]
            continue
        scale=edit.get('scale',[1,1,1])
        assert min(scale)>0 and len(scale)==3
        pivot=edit.get('pivot',[0,0,0])
        shift=edit.get('move',[0,0,0])
        for _,_,_,_,bodies in chosen:
            for vertices,faces in bodies:
                for p in vertices:
                    p[:]=[round(pivot[i]+(p[i]-pivot[i])*scale[i]+shift[i],6)for i in range(3)]
                for face in faces:face[0]=edit.get('material',face[0])
    data=[]
    for _,key,i,layer,bodies in records:
        assert bodies
        # Only the rendering copy is quantized, never the drawing or the editable source.
        data.append([key,i,layer.split(' • ')[-1],[[[[round(x*10)for x in p] for p in v],ps] for v,ps in bodies]])
    return data,read(project,'materials'),read(project,'rooms'),records

def bounds(vertices):
    axes=list(zip(*vertices))
    return [round(f(a),4)for f in (min,max) for a in axes]

# Key groups are measured as model envelopes, not nominal appliance dimensions.
items={
 33:'dining Стол|dining-chair-north Табурет у окна|dining-chair-south Табурет у дивана|dining-chair-end Третье место|sofa+Sofa-soft Диван|tv Телевизор|media ТВ-тумба с панелью|fridge Холодильник|tower Пенал|oven Духовка|microwave СВЧ|worktop Столешница|hob Варочная панель|hood Вытяжка|dishwasher Посудомойка|dry-base Шкаф с сушкой|sink Секция мойки|waste Блок для мусора|boiler Котёл · эскиз|UF Коллектор и трубы · эскиз',
 34:'desk Стол|office-chair Кресло|right Вертикальный монитор|office-coffee Кофемашина|office-bookcase Стеллаж|office-media Тумба|office-pouf Пуф',
 35:'bed Кровать с изголовьем|bedroom-wardrobe Шкаф|bedroom-desk Стол|bedroom-chair Кресло|vanity Туалетный столик|B15 Кондиционер · эскиз|cat-scratcher Когтеточка',
 32:'hall-shoes Банкетка|hall-coats Панель для одежды|Entry16-Tray Ключница|H04 Щит · эскиз|V14-Case Стеллаж у дивана',
 36:'Washer Стиральная машина|Dryer Сушильная машина|V13-Tall Высокий шкаф|V13-Hamper1 Корзина 1|V13-Hamper2 Корзина 2',
 37:'Tray-cat Лоток|WC-suite Унитаз|WC-basin Раковина',
 38:'Bath Ванна|Vanity Тумба с раковиной|bath-mirror Зеркало|Bath16-Basket Корзина|Care-Shelf Полка|Care-Cradle Держатель фена|Care-Dock Зарядная станция'}
dim_rooms=[35]*4+[33]+[32]*8+[36]*6+[35]*2+[37]*3+[38]*6+[39]*2+[38]+[34]*4+[33]*4+[35,35,36,35,33,32,37,38,34,34,33,33,33,33]
dim_names="""Ширина у окон|Ширина у входа|Глубина слева|Глубина справа|Глубина кухни|Ширина холла|Проход в холле|Стена санузлов|Вдоль ванной|Уступ|До входной стены|Стена с Д1|Правая стена · по модели|Дальняя стена|Левая стена|Справа до прохода|От угла до Д2|Выступ у П1|Глубина выступа|Стена Д5|Простенок справа от Д5|Стена с Д2|Напротив Д2 · по модели|Глубина|Слева|До уступа|Справа от уступа|Глубина уступа|Справа|Стена с Д3|Ширина с парапетом|Глубина с парапетом|Стена Д3|Ширина кабинета|Глубина слева|Глубина справа|Перегородка|Ширина кухни|Выступ у окна|Короб у входа|Стена у прохода|Окно и балконная дверь|Боковое окно|Уступ и проход П1|Простенок и Д5 · расчёт|Окно кухни|Вход Д1|Проём Д2|Проём Д3|Окно кабинета|Вход Д7|Ниша и выступ|Проход и стена|Стена со стороны кухни|Глубина ниши""".split('|')
def compile_sheets(root,out,records,flat,lines,dump):
    get=lambda n:read(root,n)
    bykey=defaultdict(list)
    byid={}
    for g,k,i,l,bodies in records:
        v=[p for vs,_ in bodies for p in vs]
        bykey[k]+=v
        byid[g]=bounds(v)
    dims=get('dimensions')
    chains=[]
    for n,(d,r,title)in enumerate(zip(dims,dim_rooms,dim_names,strict=True),1):
        for a,b,v in zip(d['points'][:-1],d['points'][1:],d['values'],strict=True):
            length=abs(b[0]-a[0]) if n==54 else math.dist(a,b)
            assert abs(length-v)<.002,(n,length,v)
        chains.append([n,r,title,d['points'],d['line'],d['values']])
    windows=get('windows')
    holes={**get('doors'),**windows}
    openings=[]
    for row,(n,j,r)in zip(lines('openings')[1:],[(47,1,32),(48,1,37),(49,1,38),(45,1,35),(42,3,35),(44,1,36),(51,1,34),(53,0,33),(43,1,35),(42,1,35),(50,1,34),(46,1,33)],strict=True):
        code,name,w,h,note,g=row
        a,b=chains[n-1][3][j:j+2]
        width=chains[n-1][5][j]
        assert abs(width-float(w))<.05
        sill=0
        if g:
            z=holes[g]['details']
            assert holes[g]['id']==code and abs(width-z['width']*1000)<.002 and abs(float(h)-z['height']*1000)<.002
            sill=round(z['sillHeight']*1000,3)
            if g in windows:
                xx,yy,zz,u,v,H=byid[g]
                assert max(u-xx,v-yy)==width and zz==sill and H-zz==float(h)
        openings.append([code,r,name,a,b,width,float(h),sill,note])
    walls=[]
    for i,(g,row)in enumerate(get('walls').items(),1):
        q=row['details']
        a,b=[[round(q[k+'Coordinate'][c]*1000,4)for c in 'xy']for k in ['beg','end']]
        walls.append([i,a,b,*[round(q[k]*1000,3)for k in ['begThickness','endThickness','height']],round(math.dist(a,b),3)])
        assert g in byid
    furniture=[]
    for room,group in items.items():
        for text in group.split('|'):
            keys,name=text.split(' ',1)
            v=[p for key in keys.split('+')for p in bykey[key]]
            assert v,keys
            furniture.append([room,name,bounds(v)])
    assert next(p[2] for p in furniture if p[1]=='Стол')[:2]==get('square-check')['table'][:2]
    points=[r[:-1]for r in lines('points')[1:]]
    electric={r[0]:r for r in points}
    assert len(electric)==len(points)==91
    lights=get('lights')
    controls=lines('controls')[1:]
    control={r[0]:r for r in controls}
    assert set(control)=={q['code']for q in lights} and {q['elementId']['guid']for q in lights}==set(get('origin')['lamps'])
    for q in lights:assert q['scenes']==list(map(int,control[q['code']][4:]))
    atlas=get('atlas')
    marks={m[0]:m for m in atlas['marks']}
    service=[]
    for code,x,y,label,note,state,_ in lines('services')[1:]:
        m=marks[code]
        assert (float(x),float(y))==tuple(m[1:3]),code
        service.append([code,*m[1:5],label,note,state])
    assert len(service)==len(marks)==49
    heat={}
    active=[]
    for k,parts in atlas['heat'].items():
        rings=[json.loads(p) for p in parts]
        polygons=[shape(p)for p in rings]
        assert all(p.is_valid for p in polygons)
        active+=polygons
        total=sum(p.area for p in polygons)/1e6
        assert round(total,2)==atlas['area'][k],(k,total)
        heat[k]=[round(total,2),[p['coordinates']for p in rings]]
    assert abs(unary_union(active).area-sum(p.area for p in active))<.05
    for k in ('F1','F2','F3','F4','F5','F6'):
        mark=marks[k]; point=electric[mark[5].split()[-1]]
        assert point[4]=='Отопление' and list(map(float,point[5:7]))==mark[1:3],k
    survey=[[group,p['id'],p['description'],p['value_mm'],p.get('approximate',False),p.get('status','')]for group,items0 in get('survey').items()for p in items0]
    from illuminance import calc
    grid=calc({g:dict(key=k,box=byid[g])for g,k,*_ in records},lights)
    lux=[[p['name'],flat['modes'][p['i']],*[str(round(p[key][p['i']]))for key in ('mean','low','high')],'','']for p in grid]
    if not get('changes'):
        assert lux==lines('check_lux')[1:],[(a,b) for a,b in zip(lux,lines('check_lux')[1:]) if a!=b]
    tech=dict(chains=chains,openings=openings,walls=walls,items=furniture,points=points,controls=controls,
        lux=lux,grids=[q['grid']for q in grid],service=service,heat=heat,exclude=atlas['exclude'],survey=survey,
        levels=[['Стяжка',100],['До плиты',2600],['До полотна · эскиз',2540]],
        parts=len(records))
    (out/'tech.json').write_text(dump(tech))
    print('Parts',len(records),'Technical sheets', {k:len(v)for k,v in tech.items()if isinstance(v,(list,dict))})
