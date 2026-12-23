"""One-time AC29 revision for the side-window air conditioner and three seats."""
from audit16 import *
from table16 import rot,vector
from shapely import box,union_all,Point
from shapely.affinity import translate
from itertools import chain,combinations
import csv

base=read('before-three/current.json')
oldlights=read('before-three/lights.json')
stools={'dining-chair-north':(355,500,0),'dining-chair-south':(915,-535,105),'dining-chair-end':(1290,0,430)}
replace=[g for g,p in base.items() if p['key'] in (*stools,'dining')]
markers=[g for g,p in read('../kv26_levels_15/after.json').items() if p['key']=='B15']
assert len(replace)==16 and len(markers)==3
def design():
    qa.start('dining','M')
    B(9060,20,716,550,1460,34,166,42)
    for x in [9109,9561]:
        for y in [67,1433]:
            C(x-19,y-19,0,38,38,716,144)
        B(x-12,86,655,24,1328,61,166,2)
    for k,(y,dx,dy) in stools.items():
        qa.start(k,'M')
        for x in (9210,9460):
            for a in (-125,125):C(x-20,y+a-20,0,40,40,392,166)
        B(9150,y-185,392,370,370,68,173,38)
    # Side facade only. B15 goes at x=0. Profile lofts run along the wall.
    qa.start('B15','K')
    B(0,2975,2120,10,790,285,142,3)
    def section(y,width,poly,m):
        rings=[[[x,Y,z]for x,z in poly] for Y in (y,y+width)]
        a=[]
        qa.atelier.mesh(a,rings,m)
        qa.groups['B15'].append(dict(q=a[0]['q'],rings=a[0]['rings'],m=m))
    section(2975,790,[(10,2120),(10,2404),(133,2404),(151,2401),(162,2390),(166,2374),
                       (166,2199),(159,2188),(108,2175),(75,2120)],142)
    section(2980,780,[(166,2201),(166,2374),(162,2390),(172,2389),(184,2377),(191,2356),
                       (195,2300),(194,2250),(190,2215),(186,2201)],176)
    B(166,2983,2197,18,774,4,140,1)
    section(2997,746,[(76,2121),(108,2173),(157,2187),(150,2151),(139,2135)],144)
    for y in range(3020,3730,56):
        section(y,2,[(115,2130),(119,2158),(153,2178),(149,2150)],140)
    section(2997,746,[(85,2122),(86,2128),(153,2140),(157,2135)],142)
    for y in [2976,3744]:
        section(y,20,[(75,2120),(108,2175),(159,2188),(167,2173),(154,2141),(131,2123)],142)
    for x in range(30,130,11):B(x,3004,2404,5,732,.7,140,1)
    B(194,3035,2250,.7,60,9,140,.4)
    B(194.7,3042,2253,.3,12,3,138)
    return {k:v for k,v in qa.groups.items()if k in (*stools,'dining','B15')}

def lights(base=base,oldlights=oldlights,shift=(45.,0,0),targets=((9390,365,751),(9335,1120,751))):
    lamps=deepcopy(oldlights)
    heads={}
    for q in lamps:
        if q['code']=='К11':step=np.array(shift)
        elif q['code']=='К10':
            first=q['origin'][1]<1400
            pivot=np.array([9690.,1190 if first else 1700,2480.])
            target=list(targets[0 if first else 1])
            old=np.array(q['origin'])
            turn=rot(old-pivot,np.array(target)-pivot)
            step=(turn-np.eye(3))@(old-pivot)
            q['target']=target
            q['params'].update({'targetPos'+k:float(v)for k,v in zip('XYZ',(target-old-step)/1000)})
            for g,p in base.items():
                x,y,h,u,v,H=p['box']
                if p['key']=='Morph' and 9500<x<9800 and h<2450 and abs(y-pivot[1])<100:
                    heads[g]=(pivot,turn)
        else:continue
        q['origin']=(step+q['origin']).tolist()
        q['rect'][:3]=(step+q['rect'][:3]).tolist()
    assert len(heads)==6
    return lamps,heads

def aim(base=base,oldlights=oldlights,**options):
    lamps,heads=lights(base,oldlights,**options)
    edits=[];targets=[]
    moves=[dict(**element(g),moveVector=xyz(options.get('shift',[45,0,0])))for g,p in base.items()if p['key']=='L16-К11']
    for old,new in zip(oldlights,lamps):
        if old['code'] not in ('К10','К11'):continue
        g=old['elementId']['guid']
        assert np.linalg.norm(vector(g)-old['origin'])<.1
        moves.append(dict(**element(g),moveVector=xyz((np.array(new['origin'])-old['origin']).tolist())))
        if old['code']=='К10':
            targets.append(dict(elementId=old['elementId'],gdlParameters=[dict(name=k,value=v) for k,v in new['params'].items() if k.startswith('targetPos')]))
    for g,(pivot,turn) in heads.items():
        a=details([element(g)])[0]['details']
        body=deepcopy(a['body'])
        origin=np.array([a['origin'][k]for k in 'xyz'])
        for p in body['vertices']:
            pos=(np.array([p[k]for k in 'xyz'])+origin)*1000
            adjusted=(pivot+turn@(pos-pivot))/1000-origin
            p.update(dict(zip('xyz',adjusted.round(9).tolist())))
        body.pop('edgeOverrides',None);body.pop('isClosed',None)
        edits.append(dict(**element(g),body=body,surfaceId=a['surfaceId']))
    o.check(c('MoveElements',dict(elementsWithMoveVectors=moves)))
    o.check(c('ModifyMorphs',dict(morphsWithDetails=edits)))
    o.check(c('SetGDLParametersOfElements',dict(elementsWithGDLParameters=targets)))

def install():
    safe()
    assert not (R/'three-parts.json').exists() and read('current.json')==base
    replace_groups(design(),replace+markers,'three-parts.json',aim)
    check()

def replace_groups(groups,archive,filename,adjust):
    native=defaultdict(list)
    jobs=[(k,build10.payload(p))for k,v in groups.items()for p in v]
    idx=prev.idx()
    with pen():
        for batch in build10.chunks(jobs,16):
            es=c('CreateMorphs',dict(morphsData=[p for k,p in batch]))['elements']
            for (k,_),e in zip(batch,es,strict=True):
                if 'elementId' in e:native[k].append(e)
            write(filename,native)
            assert all('elementId' in e for e in es),es
            o.check(c('SetDetailsOfElements',dict(elementsWithDetails=[dict(**e,details=dict(layerIndex=idx[prev.n.layers['K' if k=='B15' else 'M']]))for (k,_),e in zip(batch,es)])))
        print('groups',len(c('CreateGroups',dict(elementGroups=[dict(elements=v) for v in native.values()]))['groupGuids']))
        o.switch(['КВ26 • Э06 • Резерв'],False)
        try:prev.assign([(element(g),'X')for g in archive])
        finally:set13()
        adjust()


def collision(ds,es,others):
    hits=c('GetCollisions',dict(elementsGroup1=es,elementsGroup2=others,settings=dict(performSurfaceCheck=False,surfaceTolerance=.000001,volumeTolerance=.00000002)))['collisions']
    return [[(ds[h[k]['guid']]['key'],ds[h[k]['guid']]['i'])for k in ['elementId1','elementId2']]for h in hits]
def rect(body):
    v=np.array([[p[k]for k in 'xyz']for b in body['bodies']for p in b['vertices']])*1000
    return np.r_[v.min(0),v.max(0)].round(3).tolist()

def clearances(d):
    def footprint(k,indices=None):
        return union_all([box(x,y,u,v) for p in d.values() if p['key']==k and (indices is None or p['i']in indices) for x,y,h,u,v,H in [p['box']]])
    top=footprint('dining',[0])
    assert top.bounds==(9060,20,9610,1480)
    assert top.contains(footprint('L16-К11'))
    obstacles=['media','tv','sofa','lower','worktop','cat-food','dishwasher','tower','dry-base','hob']
    legs=footprint('dining',[1,2,4,5])
    swept=[]
    for k,(_,dx,dy) in stools.items():
        seat=footprint(k)
        # Clear the apron sideways before sliding the TV-side stool along the table.
        mid=translate(seat,dx,0)
        swept.append(seat.union(mid).convex_hull.union(mid.union(translate(mid,0,dy)).convex_hull))
    assert all(not a.intersects(b)for a,b in combinations(swept,2))
    for s in swept:
        assert not s.intersects(legs)
        for k in obstacles:assert not s.intersects(footprint(k)),k
    assert all(not top.intersects(footprint(k))for k in obstacles)
    # A separate 270 mm plate per place, clear of the lamp and the edge.
    plates=[Point(x,y).buffer(135) for x,y in [(9435,355),(9235,915),(9335,1280)]]
    assert all(top.contains(a) and not a.intersects(footprint('L16-К11'))for a in plates)
    assert all(not a.intersects(b)for a,b in combinations(plates,2))
    chairs=[translate(footprint(k),dx,dy)for k,(_,dx,dy)in stools.items()]
    ac=np.array([p['box'] for p in d.values() if p['key']=='B15'])
    low=ac[:,:3].min(0);high=ac[:,3:].max(0)
    assert np.allclose(high-low,[195,790,285])
    return dict(table=list(top.bounds),aisle=top.distance(footprint('worktop')),
        clearAtEnd=414,stoolWidth=370,slideGap=min(s.distance(legs)for s in swept),
        seats=[list(s.bounds)for s in chairs],stoolToKitchen=chairs[0].distance(footprint('worktop')),
        seatToMedia=chairs[1].distance(footprint('media')),endToKitchen=chairs[2].distance(footprint('worktop')),
        kitchenDrawer450=top.distance(footprint('worktop'))-450,windowBottomGap=810-750,
        acBounds=[low.tolist(),high.tolist()],shadeGap=low[1]-1928,wardrobeGap=3883-high[1],ceiling=2540-high[2])
def check():
    safe()
    ns=read('three-parts.json')
    lamps,heads=lights()
    d={g:deepcopy(p)for g,p in base.items()if g not in replace}
    for k,es in ns.items():
        for i,(e,b,t)in enumerate(zip(es,geom(es),details(es),strict=True)):
            assert t['details']['body']['isClosed'],(k,i)
            d[guid(e)]=dict(key=k,i=i,layer=prev.n.layers['K' if k=='B15' else 'M'],box=rect(b))
    moved=list(heads)+[g for g,p in base.items()if p['key']=='L16-К11']
    for g,b in zip(moved,geom([element(g)for g in moved]),strict=True):d[g]['box']=rect(b)
    assert all(q['layerIndex']==prev.idx()[prev.lv['X']]for q in details([element(g) for g in replace+markers]))
    for q in lamps:
        if q['code'] in ('К10','К11'):assert np.linalg.norm(vector(q['elementId']['guid'])-q['origin'])<.1
    new=list(chain(*ns.values()))
    hits=collision(d,new,[element(g)for g in base if g not in replace and base[g]['key']!='quartz'])
    cross=[h for h in collision(d,new,new)if h[0][0]!=h[1][0]]
    print('contacts',hits[:6],cross[:4])
    assert not hits and not cross and not any(qa.sweep(d).values())
    stats=clearances(d);print(stats)
    write('three-check.json',dict(archived=replace+markers,changed=moved,**stats))
    write('table-clearance.json',{k:v for k,v in stats.items() if k not in {'acBounds','ceiling','wardrobeGap','shadeGap'}})
    write('current.json',d)
    write('lights.json',lamps)
    with (R/'before-three/points.csv').open(encoding='utf-8-sig')as f:rows=list(csv.reader(f,delimiter=';'))
    row=next(r for r in rows if r[0]=='B15')
    row[3]='внутренний блок · эскиз'
    row[5:11]=[0,3370,2262.5,'вправо',790,285]
    row[12]='Центр корпуса на стене бокового окна. Точка питания зависит от выбранной сплит-системы.'
    row[13]=guid(ns['B15'][0])
    with (R/'points.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,delimiter=';',lineterminator='\n').writerows(rows)
    atlas=read('atlas.json')
    with (R/'before-three/services.csv').open(encoding='utf-8-sig')as f:rows=list(csv.reader(f,delimiter=';'))
    for key,txt in [('V6','Эскиз 790 × 195 × 285 мм на стене бокового окна между шторой и шкафом. Подтвердить модель, зазоры и доступ к фильтру.'),('X8','Сторона бокового окна спальни. Уточнить ограничения фасада, привязку наружного блока, трассу и дренаж. Балконный фасад исключён.')]:
        a=next(a for a in atlas['marks']if a[0]==key)
        a[1:5]=[0,3370,1250,3340 if key=='V6' else 2920]
        a[6]=txt
        row=next(r for r in rows if r[0]==key)
        row[1:3]=[0,3370];row[4]=txt
    write('atlas.json',atlas)
    with (R/'services.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,delimiter=';').writerows(rows)
    print(c('SaveProject'))
if __name__=='__main__':install()
def capture():
    safe()
    d=read('current.json')
    walk.cams.update({'climate':((2200,2040,1450),(0,2860,1710),76),
        'tablewall':((9990,2120,1520),(9275,440,770),72),
        'meal':((10080,2510,1500),(9335,770,745),78),
        'dining16':((9990,2680,1620),(9160,610,865),82),
        'three':((9770,2650,1840),(9290,730,520),75),
        'kitchen':((8370,2250,1450),(10980,2190,1240),91)})
    shots('tour',['climate','desk','kitchen','sofa','look','dining16','tablewall','entry'])
    shots('views',['meal','look','dining16'])
    capture_seats(d,stools)

def capture_seats(d,stools):
    seats=[(g,stools[p['key']])for g,p in d.items() if p['key'] in stools]
    es=[element(g)for g,_ in seats]
    other=[element(g)for g,p in d.items() if p['key'] not in stools and p['key']!='quartz']
    def location():
        return np.array([[p['details']['origin'][k]for k in 'xyz']for p in details(es)])*1000
    def move(ds):
        c('ChangeWindow',dict(windowType='FloorPlan'))
        o.check(c('MoveElements',dict(elementsWithMoveVectors=[dict(**e,moveVector=xyz(delta.tolist()))for e,delta in zip(es,ds)])))
    with pen():
        before=location()
        try:
            steps=np.array([[dx,dy,0]for _,(_,dx,dy)in seats],float)
            move(steps)
            assert np.max(abs(location()-before-steps))<.05
            hits=collision(d,es,other)
            print('pulled out',hits[:3])
            assert not hits
            walk.take(R/'tour',['three'])
        finally:
            if abs(location()-before).max()>.001:move(before-location())
            assert abs(location()-before).max()<.05
    c('ChangeWindow',dict(windowType='3DModel'))
    walk.take(R/'tour',['dining16'])
    print(c('SaveProject'))
