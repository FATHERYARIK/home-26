from audit16 import *
from shapely import box,union_all
from shapely.affinity import translate
base=read('before-table/current.json')
oldlights=read('before-table/lights.json')
delta=np.array([75.,-860.,0.])
items=['dining','dining-chair-north','dining-chair-south','L16-К11']
moveids=[g for g,p in base.items() if p['key']in items]
assert len(moveids)==21
def rot(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b)
    x,y,z=np.cross(a,b)
    m=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return np.eye(3)+m+m@m/(1+a@b)
def adjustments():
    lamps=deepcopy(oldlights)
    heads={}
    for q in lamps:
        code=q["code"]
        if code=='К11':step=delta
        elif code=='К10':
            first=q['origin'][1]<1400
            pivot=np.array([9690.,1190 if first else 1700,2480.])
            target=[9290,335 if first else 965,751]
            old=np.array(q['origin'])
            turn=rot(old-pivot,np.array(target)-pivot)
            step=(turn-np.eye(3))@(old-pivot)
            q['target']=target
            q['params'].update({'targetPos'+k:float(v) for k,v in zip('XYZ',(target-old-step)/1000)})
            for g,p in base.items():
                x,y,h,u,v,H=p['box']
                if p['key']=='Morph' and 9500<x<9800 and h<2450 and abs(y-pivot[1])<100:
                    heads[g]=(pivot,turn)
        else:continue
        q['origin']=(step+q['origin']).tolist()
        q['rect'][:3]=(step+q['rect'][:3]).tolist()
    assert len(heads)==6
    return lamps,heads
def check(d):
    def shape(k):
        return union_all([box(x,y,u,v) for p in d.values()if p['key']==k for x,y,h,u,v,H in [p['box']]])
    top=shape('dining')
    assert np.allclose(top.bounds,[9065,20,9515,1280])
    near=translate(shape(items[1]),450,0)
    far=translate(shape(items[2]),-450,0)
    for k in ('media','tv','sofa','worktop','lower','cat-water','cat-food'):
        assert not any(f.intersects(shape(k)) for f in (near,far,top)),k
    assert shape('L16-К11').within(top)
    m=dict(wall=top.bounds[1],projection=top.bounds[0]-9050,windowHeight=810-750,
        media=top.distance(shape('media')),aisle=top.distance(shape('worktop')),
        seatWindowToScreen=near.distance(shape('lower')),seatWindowToKitchen=near.distance(shape('worktop')),
        seatAisleToMedia=far.distance(shape('media')),seatAisleToSofa=far.distance(shape('sofa')),
        outletBottom=912-750)
    print(m)
    assert all(v>0 for v in m.values())
    return m
def vector(g):
    return np.array([details([element(g)])[0]['details']['origin'][k] for k in 'xyz'])*1000
def install():
    safe()
    assert not (R/'table-start.json').exists()
    assert read('current.json')==base
    lamps,heads=adjustments()
    preview=deepcopy(base)
    for g in moveids:preview[g]['box']=(base[g]['box']+np.r_[delta,delta]).tolist()
    check(preview)
    with pen():
        edits=[]
        moves=[dict(**element(g),moveVector=xyz(delta.tolist()))for g in moveids]
        targets=[]
        for old,new in zip(oldlights,lamps):
            if old['code'] not in ('К10','К11'):continue
            guid_=old['elementId']['guid']
            assert np.linalg.norm(vector(guid_)-old['origin'])<.1
            moves.append(dict(**element(guid_),moveVector=xyz((np.array(new['origin'])-old['origin']).tolist())))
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
        write('table-start.json',moves)
        o.check(c('MoveElements',dict(elementsWithMoveVectors=moves)))
        print('moved',len(moves))
        o.check(c('ModifyMorphs',dict(morphsWithDetails=edits)))
        o.check(c('SetGDLParametersOfElements',dict(elementsWithGDLParameters=targets)))
    auditTable()
def auditTable():
    safe()
    lamps,heads=adjustments()
    d=deepcopy(base)
    ids=moveids+list(heads)
    es=[element(g) for g in ids]
    for g,b in zip(ids,geom(es),strict=True):
        verts=np.array([[v[t]for t in 'xyz'] for body in b['bodies']for v in body['vertices']])*1000
        rect=np.r_[verts.min(0),verts.max(0)].round(3)
        if g in moveids:assert np.max(abs(rect-base[g]['box']-np.r_[delta,delta]))<.1,(g,rect,base[g]['box'])
        d[g]['box']=rect.tolist()
    write('table-clearance.json',check(d))
    hits=c('GetCollisions',dict(elementsGroup1=[element(g)for g in moveids],elementsGroup2=[element(g) for g in base if g not in moveids and base[g]['key']!='quartz'],settings=dict(performSurfaceCheck=False,surfaceTolerance=.000001,volumeTolerance=.00000002)))['collisions']
    print('furniture hits',len(hits),hits[:1])
    assert not hits
    for q in lamps:
        if q['code'] in ('К10','К11'):assert np.linalg.norm(vector(q['elementId']['guid'])-q['origin'])<.1
    write('current.json',d)
    write('lights.json',lamps)
    print(c('SaveProject'))
def capture():
    walk.cams.update({'meal':((10020,2140,1380),(9310,620,795),74),'dining16':((9870,2450,1520),(9050,600,875),82),'tablewall':((9980,1810,1560),(9240,360,710),68)})
    shots('tour',['kitchen','sofa','look','entry','dining16','tablewall'])
    shots('views',['meal','dining16'])
if __name__=='__main__':install()
def seats():
    safe()
    d=read('current.json')
    chairs={g:450 if p['key']==items[1] else -450 for g,p in d.items()if p['key'] in items[1:3]}
    assert len(chairs)==10
    es=[element(g)for g in chairs]
    def loc():
        return np.array([[p['details']['origin'][k]for k in 'xyz']for p in details(es)])
    def move(vec):
        c('ChangeWindow',dict(windowType='FloorPlan'))
        o.check(c('MoveElements',dict(elementsWithMoveVectors=[dict(**e,moveVector=xyz(s.tolist()))for e,s in zip(es,vec)])))
    with pen():
        at=loc()
        steps=np.array([[v,0,0]for v in chairs.values()])
        try:
            move(steps)
            assert np.max(abs((loc()-at)*1000-steps))<.05
            hits=c('GetCollisions',dict(elementsGroup1=es,elementsGroup2=[element(g) for g,p in d.items() if g not in chairs and p['key']!='quartz'],settings=dict(performSurfaceCheck=False,surfaceTolerance=.000001,volumeTolerance=.00000002)))['collisions']
            print('pulled out',len(hits),hits[:2])
            assert not hits
            walk.cams['twoseats']=((9725,2510,1660),(9300,695,595),76)
            walk.take(R/'tour',['twoseats'])
        finally:
            if abs(loc()-at).max()>.00001:move((at-loc())*1000)
            assert np.max(abs(loc()-at))<.00001
    c('ChangeWindow',dict(windowType='3DModel'))
    walk.take(R/'tour',['dining16'])
    print('restored',c('SaveProject'))
