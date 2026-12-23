"""H04 external envelope, millimetres. No wiring or internal panel layout."""
from audit16 import *
from shapely import box,Polygon,orient_polygons
from shapely.affinity import rotate
import csv

layer='КВ26 • Э06 • Питание'
old=read('before-panel/current.json')
markers=[g for g,p in read('../kv26_levels_15/after.json').items() if p['key']=='H04']
assert len(markers)==3

def design():
    qa.start('H04','P')
    def face(x,depth,poly,m):
        loop=list(orient_polygons(poly).exterior.coords)[:-1]
        parts=[]
        qa.atelier.mesh(parts,[[[u,y,z] for y,z in loop]for u in [x,x+depth]],m)
        p=parts[0]
        qa.groups['H04'].append(dict(q=p['q'],rings=p['rings'],m=m))
    def rect(x,depth,y,z,w,h,r,m):
        face(x,depth,box(y+r,z+r,y+w-r,z+h-r).buffer(r,quad_segs=4),m)
    # Back plate, case, edge trim and recessed dark line behind the leaf.
    rect(11142,8,8060,1330,380,560,8,142)
    rect(11016,126,8063,1333,374,554,8,142)
    rect(11010,6,8060,1330,380,560,8,176)
    rect(11008,2,8074,1344,352,532,5,144)
    rect(10997,11,8077,1347,346,526,4,142)
    for z in [1394,1776]:
        C(10998,8424,z,10,10,50,45)
    # Quarter turn latch and small exterior identifier.
    C(10993,8094,1596,4,28,28,144,'x')
    C(10991,8097,1599,2,22,22,45,'x')
    B(10990,8106.5,1604,1,3,12,155)
    def badge(x,d,pts,m):
        face(x,d,Polygon([(8250+u,1803+v) for u,v in pts]),m)
    badge(10996,1,[(-28,-18),(28,-18),(0,30)],144)
    badge(10995,1,[(-23,-15),(23,-15),(0,24)],78)
    badge(10994,1,[(-6,14),(1,14),(6,-2),(0,-1),(3,-12),(-8,3),(-2,2)],155)
    return qa.groups['H04']

def install():
    safe()
    assert not (R/'panel-parts.json').exists() and read('current.json')==old
    with pen():
        es=c('CreateMorphs',dict(morphsData=[build10.payload(p) for p in design()]))['elements']
        write('panel-parts.json',{'H04':es})
        assert all('elementId'in e for e in es),es
        idx=prev.idx()[layer]
        o.check(c('SetDetailsOfElements',dict(elementsWithDetails=[dict(**e,details=dict(layerIndex=idx)) for e in es])))
        assert len(c('CreateGroups',dict(elementGroups=[dict(elements=es)]))['groupGuids'])==1
        o.switch(['КВ26 • Э06 • Резерв'],False)
        try:prev.assign([(element(g),'X')for g in markers])
        finally:set13()
    check()

def check():
    safe()
    d=deepcopy(old)
    es=read('panel-parts.json')['H04']
    assert all(q['layerIndex']==prev.idx()[prev.lv['X']] for q in details([element(g)for g in markers]))
    for i,(e,b,t) in enumerate(zip(es,geom(es),details(es),strict=True)):
        assert t['details']['body']['isClosed']
        a=np.array([[p[k]for k in 'xyz'] for body in b['bodies']for p in body['vertices']])*1000
        d[guid(e)]=dict(key='H04',i=i,layer=layer,box=np.r_[a.min(0),a.max(0)].round(3).tolist())
    hits=c('GetCollisions',dict(elementsGroup1=es,elementsGroup2=[element(g)for g in old],
        settings=dict(performSurfaceCheck=False,surfaceTolerance=.000001,volumeTolerance=.00000002)))['collisions']
    assert not hits and not qa.sweep(d)['entry'],hits
    # Conservative envelope of the leaf, latch and badge swinging to 90 degrees.
    leaf=box(10989,8077,11008,8428)
    obstacles=[box(x,y,u,v) for q in old.values() for x,y,z,u,v,h in [q['box']]
               if h>1347 and z<1873 and x<11150 and u>10400 and v>7600 and y<8600]
    obstacles.append(box(10990,7610,11150,7950)) # network reserve
    sweep=[rotate(leaf,-i,origin=(11008,8428)) for i in range(91)]
    assert all(not a.intersects(b) for a in sweep for b in obstacles)
    bounds=np.array([d[guid(e)]['box'] for e in es])
    lo=bounds[:,:3].min(0);hi=bounds[:,3:].max(0)
    assert np.allclose(lo,[10990,8060,1330]) and np.allclose(hi,[11150,8440,1890])
    def group(k):return np.array([v['box']for v in old.values()if v['key']==k])
    stats=dict(bounds=[lo.tolist(),hi.tolist()],keyTray=lo[2]-group('Entry16-Tray')[:,5].max(),
        bell=group('H07')[:,2].min()-hi[2],swingDegrees=90,
        minSwingGap=min(a.distance(b) for a in sweep for b in obstacles),
        archived=markers,collisions=len(hits))
    print(stats)
    with (R/'before-panel/points.csv').open(encoding='utf-8-sig')as f:rows=list(csv.reader(f,delimiter=';'))
    row=next(r for r in rows if r[0]=='H04')
    row[3]='щит 380 × 560 × 160 мм · эскиз'
    row[12]='У входной двери над ключницей. Место указано владельцем. Замерить корпус, привязку и петли.'
    row[13]=guid(es[0])
    with (R/'points.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,delimiter=';',lineterminator='\n').writerows(rows)
    write('panel-audit.json',stats)
    write('current.json',d)
    print(c('SaveProject'))

def capture():
    walk.cams.update({'panel':((10100,7840,1510),(11070,8140,1490),79),
        'keys':((10470,7940,1430),(11060,8120,1000),54),
        'arrival':((10100,7050,1480),(11050,7920,1230),91)})
    shots('tour',['entry','arrival','keys','panel'])
    print(c('SaveProject'))
if __name__=='__main__':
    install()
    capture()
