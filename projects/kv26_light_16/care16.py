"""Vanity and appliance study. Positions in mm, referenced to the finished floor."""
from audit16 import *
from itertools import chain
from shapely.geometry import Point,box
import csv
P=prev.n.layers['P']
power='КВ26 • Э06 • Питание'
base=read('before-care/current.json')
archive=[g for g,v in read('../kv26_levels_15/after.json').items() if v['key']=='A05']
archive.extend(g for g,v in base.items() if v['key']=='Vanity' and v["i"] in (18,19,20,21))
assert len(archive)==7
points={
    'A05':(6465,'Резерв для зарядки щёток','Для совместимого зарядного устройства. Сверить защиту и доступ к вилке.'),
    'A08':(6570,'Станция бритвы','Питание отдельно от света. Проверить паспорт зарядки, габариты адаптера и условия размещения.'),
    'A07':(6785,'Фен у зеркала','Разъём у края тумбы. Сверить с A01 на обратной стороне. Фен убирать остывшим и отключённым.')}
def start(k):qa.start('Care-'+k,'P')
def cyl(x,y,z,d,h,m):C(x-d/2,y-d/2,z,d,d,h,m)
def rod(a,b,r,m):qa.rail(a,b,r,m)
def wire(nodes,r,m):
    for a,b in zip(nodes,nodes[1:]):rod(a,b,r,m)
def turn(x,y,z,profile,m):
    a=[]
    rings=[[[x+w*math.cos(t),y+d*math.sin(t),z+h] for t in np.arange(24)*math.pi/12]for h,w,d in profile]
    qa.atelier.mesh(a,rings,m)
    qa.groups[qa.start.__globals__['name']].append(dict(q=a[0]['q'],rings=a[0]['rings'],m=m))
def cup(x,y,z,r,h,m):
    cyl(x,y,z,2*r,5,m)
    outer=Point(x,y).buffer(r,quad_segs=8)
    inner=Point(x,y).buffer(r-4,quad_segs=8)
    for side in [-1,1]:
        qa.P((outer-inner).intersection(box(x,y-r-1,x+side*(r+1),y+r+1)),z+5,h-5,m)
def design():
    # Three separate covered faces. The marks remain pending in the electrical schedule.
    for k,(x,_,_) in points.items():
        qa.start(k,'P')
        B(x-43,5960,912,86,9,86,142,3)
        B(x-34,5969,921,68,3,68,143,1)
        B(x-33,5972,922,66,7,66,176,2)
        C(x-31,5974,985,62,8,8,142,'x')
        B(x-14,5979,925,28,3,3,152,.7)
    # Shelf with a rear cord notch and a low retaining lip.
    start('Shelf')
    qa.P(box(6444,5976,6612,6124).buffer(16,quad_segs=6)-box(6458,5959,6474,5986),1136,14,167)
    B(6490,5960,1102,110,7,34,152,2)
    B(6450,6135,1150,156,5,7,152,2)
    start('Dock')
    cyl(6536,6052,1150,99,5,144)
    turn(6536,6052,1155,[(0,51,51),(7,53,53),(18,51,50),(34,40,39),(38,33,33)],155)
    cyl(6536,6052,1193,64,3,152)
    B(6528,6102,1163,16,2,3,138,.7)
    start('Shaver')
    turn(6536,6052,1196,[(0,18,15),(24,21,16),(68,17,15),(104,23,21),(118,24,21)],144)
    B(6555,6044,1275,4,16,26,155,1)
    C(6559,6047,1286,2,10,10,152,'x')
    cyl(6536,6052,1314,43,6,152)
    turn(6536,6052,1320,[(0,21,19),(8,31,31),(19,34,33),(22,31,31)],155)
    for dx,dy in [(14,-13),(-14,-13),(0,12)]:
        for z,d,h,m in [(1342,26,3,140),(1345,22,2,144),(1347,17,1,140)]:
            cyl(6536+dx,6052+dy,z,d,h,m)
    start('Cradle')
    B(6690,5960,1355,126,10,92,144,3)
    for x in [6720,6786]:
        rod((x,5970,1390),(x,6110,1390),7,144)
        rod((x,6110,1390),(x,6110,1418),7,144)
        cyl(x,6110,1418,14,4,152)
    start('Dryer')
    # Barrel rests on both forks, handle drops through the slot between them.
    C(6695,6010,1397,118,90,90,155,'x')
    C(6688,6010,1397,7,90,90,152,'x')
    C(6662,6020,1407,26,70,70,144,'x')
    C(6659,6026,1413,3,58,58,155,'x')
    C(6813,6013,1400,5,84,84,152,'x')
    C(6818,6015,1402,4,80,80,144,'x')
    for d in [64,56,48,40,32,24,16]:
        C(6822+(64-d)/16,6055-d/2,1442-d/2,.5,d,d,155 if d%16==0 else 144,'x')
    cyl(6753,6055,1245,36,152,155)
    cyl(6753,6055,1237,36,8,152)
    for z in [1318,1350]:C(6769,6048,z,4,14,14,152,'x')
    cyl(6753,6055,1211,15,26,144)
    start('Cord')
    # Loose cord on a separate peg, disconnected plug.
    C(6794,5960,1262,18,62,18,144,'y')
    C(6791,6022,1259,24,6,24,152,'y')
    wire([(6753,6055,1211),(6753,6055,1188),(6757,6048,1178),(6771,6025,1182),(6781,6017,1229)],3,144)
    for j in range(4):
        x,y=6800+j*2,6017-j*7
        pts=[(x+22*math.cos(t),y,1205+78*math.sin(t)) for t in np.arange(25)*math.pi/12]
        wire(pts,3,144)
    B(6771,5990,1192,13,37,20,151,2)
    wire([(6828,5996,1205),(6830,5996,1160),(6822,5996,1133)],3,144)
    B(6810,5986,1103,24,20,30,144,5)
    for x in (6816,6828):cyl(x,5996,1089,4,14,140)

    start('Skincare')
    B(6488,6128,840,282,145,9,167,19)
    for x,y,d,h,m in [(6535,6170,58,103,176),(6535,6237,55,82,154)]:
        cyl(x,y,849,d,h,m)
        cyl(x,y,849+h,d-8,5,152)
        cyl(x,y,854+h,d-9,31,143)
        B(x+d/2-.3,y-11,885,1,22,16,142)
    for x,y,d,h,m in [(6615,6214,80,47,154),(6709,6214,81,51,176)]:
        cyl(x,y,849,d,h,m)
        cyl(x,y,849+h,d,3,152)
        cyl(x,y,852+h,d,15,142)
    start('Soap')
    B(6480,7088,840,130,102,7,174,17)
    cyl(6535,7138,847,76,113,154)
    turn(6535,7138,960,[(0,38,38),(6,36,36),(13,17,17)],154)
    cyl(6535,7138,973,32,12,152)
    cyl(6535,7138,985,13,16,144)
    B(6525,7091,1001,20,57,9,144,4)
    cyl(6535,7098,993,10,8,144)
    start('Dish')
    B(6654,7084,840,112,146,9,176,22)
    for x in [6672,6691,6710,6729,6748]:
        B(x-2,7099,849,4,116,4,145,1)
    turn(6710,7155,853,[(0,29,39),(5,34,48),(22,34,48),(27,28,39)],145)
    start('Oral')
    B(6464,7234,840,299,125,9,174,22)
    for i,(x,m) in enumerate([(6514,154),(6596,176)]):
        cup(x,7295,849,36,80,m)
        y=7295
        turn(x,y,854,[(0,6,7),(12,8,8),(95,8,7),(128,4,4),(156,4,4)],144 if i==0 else 156)
        B(x-3,y-6,1010,6,12,29,144 if i==0 else 156,2)
        for z in range(1013,1038,5):B(x+3,y-5,z,10,10,3,176,1)
    cyl(6701,7295,849,43,24,142)
    turn(6701,7295,873,[(0,19,19),(9,24,24),(87,16,28),(124,2,32)],176)
    B(6699,7263,997,4,64,6,154,1)
    cyl(6701,7295,888,48,7,154)
    return {k:v for k,v in qa.groups.items() if k.startswith('Care-') or k in points}

def install():
    safe()
    assert not (R/'care-parts.json').exists() and base==read('current.json')
    native=defaultdict(list)
    groups=design()
    jobs=[(k,build10.payload(p)) for k,v in groups.items() for p in v]
    layers=prev.idx()
    print('parts',len(jobs))
    with pen():
        for batch in build10.chunks(jobs,20):
            es=c('CreateMorphs',dict(morphsData=[p for k,p in batch]))['elements']
            for (k,_),e in zip(batch,es,strict=True):
                if 'elementId' in e:native[k].append(e)
            write('care-parts.json',native)
            assert all('elementId' in e for e in es),[e for e in es if 'elementId' not in e]
            o.check(c('SetDetailsOfElements',dict(elementsWithDetails=[dict(**e,details=dict(layerIndex=layers[power if k in points else P]))for (k,_),e in zip(batch,es)])))
        print('groups',len(c('CreateGroups',dict(elementGroups=[dict(elements=es) for es in native.values()]))['groupGuids']))
        retire()
    check()

def retire():
    o.switch(['КВ26 • Э06 • Резерв'],False)
    try:
        es=[element(g) for g in archive]
        prev.assign([(e,'X') for e,q in zip(es,details(es)) if q['layerIndex']!=prev.idx()[prev.lv['X']]])
    finally:set13()

def check():
    safe()
    native=read('care-parts.json')
    d={g:p for g,p in base.items()if g not in archive}
    for k,es in native.items():
        for j,(e,b,det) in enumerate(zip(es,geom(es),details(es),strict=True)):
            v=np.array([[p[n]for n in 'xyz'] for body in b['bodies'] for p in body['vertices']])*1000
            assert det['details']['body']['isClosed'],(k,j)
            d[guid(e)]=dict(key=k,i=j,layer=power if k in points else P,box=np.r_[v.min(0),v.max(0)].round(3).tolist())
    def contacts(es,others):
        hits=c('GetCollisions',dict(elementsGroup1=es,elementsGroup2=others,settings=dict(performSurfaceCheck=False,surfaceTolerance=.000001,volumeTolerance=.00000002)))['collisions']
        return [[(d[g]['key'],d[g]['i'])for g in [p['elementId1']['guid'],p['elementId2']['guid']]]for p in hits]
    es=list(chain(*native.values()))
    hits=contacts(es,[element(g)for g in base if g not in archive])
    inside=[pair for pair in contacts(es,es) if pair[0][0]!=pair[1][0]]
    print('contacts',len(hits),hits[:5],'across groups',len(inside),inside[:5])
    assert not hits and not inside and not qa.sweep(d)['bath']
    with (R/'before-care/points.csv').open(encoding='utf-8-sig')as f:rows=list(csv.reader(f,delimiter=';'))
    rows=[r for r in rows if r[0]!='A05']
    rows.extend([[k,'Ванная',title,'230 В · эскиз','Согласовать',x,5960,955,'вверх',86,86,'',note,guid(native[k][0])] for k,(x,title,note)in points.items()])
    with (R/'points.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,delimiter=';',lineterminator='\n').writerows(rows)
    write('current.json',d)
    write('care-audit.json',dict(archived=archive,parts=len(es),contacts=hits,betweenGroups=inside,swing=qa.sweep(d)['bath']))
    print(c('SaveProject'))

def capture():
    walk.cams.update({'care':((7380,6930,1450),(6620,6020,1180),66),
                      'daily':((7250,6840,1260),(6610,7140,925),48),
                      'wash':((7940,6730,1430),(6380,6660,1220),87),
                      'basket':((7310,6020,1340),(7290,7390,1050),84)})
    shots('tour',['care','daily','basket','wash'])
    print(c('SaveProject'))
if __name__=='__main__':install()
