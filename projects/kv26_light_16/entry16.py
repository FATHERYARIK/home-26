from audit16 import *
from shapely import box,Point,Polygon
from shapely.affinity import rotate,translate
from itertools import chain
layer=prev.n.layers['M']
def keytray():
    # Millimetres, measured from the entrance wall. No fasteners through the wall are modelled.
    def rr(x,y,w,d,r):
        return box(x+r,y+r,x+w-r,y+d-r).buffer(r,quad_segs=6)
    def rim(a,b,z,h,m):
        x,y,u,v=a.bounds;t=b.centroid.x
        for mask in (box(x-1,y-1,t,v+1),box(t,y-1,u+1,v+1)):
            p=a.difference(b).intersection(mask)
            if p.geom_type=="MultiPolygon":
                for piece in p.geoms:qa.P(piece,z,h,m)
                continue
            assert p.geom_type=="Polygon" and not p.interiors
            qa.P(p,z,h,m)
    qa.start('Entry16-Tray','M')
    # A recessed graphite base and rounded oak rim with a graphite felt liner.
    qa.P(rr(11024,8008,126,312,12),932,12,144)
    outside=rr(11010,7994,140,340,20)
    inside=rr(11020,8004,120,320,10)
    qa.P(outside,944,12,167)
    rim(outside,inside,956,22,166)
    qa.P(rr(11020.5,8004.5,119,319,9.5),956,4,159)
    # Two separate sets, a remote and a leather tag, resting on the insert.
    for i,(x,y,angle) in enumerate([(11076,8088,16),(11083,8246,-24)]):
        qa.start('Entry16-Keys'+str(i+1),'M')
        def orient(p):return translate(rotate(p,angle,origin=(0,0)),x,y)
        def part(p,z,h,m):qa.P(orient(p),z,h,m)
        ring=Point(x,y)
        rim(ring.buffer(14,quad_segs=10),ring.buffer(11.7,quad_segs=10),961,2.3,11)
        def key(rot,metal):
            bow=Point(0,20).buffer(10.5,quad_segs=8)
            blade=Polygon([(-4,26),(-4,54),(-1,58),(3.7,56),(3.7,53),(1,51),(3.7,49),(3.7,46),(.5,43),(3.7,40),(3.7,26)])
            body=rotate(bow.union(blade),rot,origin=(0,0))
            hole=rotate(Point(0,14).buffer(3,quad_segs=6),rot,origin=(0,0))
            rim(orient(body),orient(hole),960,2.5,metal)
            part(rotate(box(-2,31,-1,52),rot,origin=(0,0)),962.5,.35,143)
        key(22,11 if i==0 else 152)
        key(-22,152 if i==0 else 11)
        part(rr(-6,-21,12,11,2),961,3,11)
        if i==0:
            part(rr(-15,-68,30,52,10),960,9,144)
            part(rr(-14,-67,28,50,9),969,1,11)
            part(rr(-12,-65,24,46,8),970,1,49)
            for t in (-57,-43,-29):
                part(rr(-8,t-5,16,10,3),971,1,143)
                part(rr(-3,t-1,6,2,.6),972,.15,11)
        else:
            part(rr(-12,-64,24,48,9),960,5,151)
            part(rr(-10,-62,20,44,7),965,.4,143)
            part(rr(-9,-61,18,42,6),965.4,.4,151)
            part(Point(0,-23).buffer(2.75,quad_segs=6),965.8,1,152)
    return {k:v for k,v in qa.groups.items()if k.startswith('Entry16-')}
def validate():
    safe()
    native=read('entry-parts.json')
    d=read('before-keys/current.json')
    new=list(chain(*native.values()))
    old=[element(g)for g in d]
    for k,es in native.items():
        for j,(e,b,det) in enumerate(zip(es,geom(es),details(es),strict=True)):
            v=np.array([[p[n] for n in 'xyz'] for body in b['bodies'] for p in body['vertices']])*1000
            assert det['details']['body']['isClosed'],(k,j)
            d[guid(e)]=dict(key=k,i=j,layer=layer,box=np.r_[v.min(0),v.max(0)].round(3).tolist())
    hits=c('GetCollisions',dict(elementsGroup1=new,elementsGroup2=old,settings=dict(performSurfaceCheck=False,surfaceTolerance=.000001,volumeTolerance=.00000002)))['collisions']
    assert not hits,hits[:2]
    assert not qa.sweep(d)['entry']
    boxes=np.array([p['box'] for p in d.values()if p['key'].startswith('Entry16-')])
    x,y,h=boxes[:,:3].min(0);u,v,H=boxes[:,3:].max(0)
    clearance=dict(socket=y-7894,coatPanel=y-7540,doorTrim=x-10993,doorWall=8565-v,boardBelow=1330-H,entryClear=x-9840)
    assert min(clearance.values())>0 and u<=11150
    print(len(new),'new; zero previous collisions',clearance)
    write('entry-clearance.json',clearance)
    write('current.json',d)
    print(c('SaveProject'))
def install():
    safe()
    assert not (R/'entry-parts.json').exists()
    assert read('current.json')==read('before-keys/current.json')
    idx=prev.idx()[layer]
    native=defaultdict(list)
    jobs=[(k,build10.payload(p)) for k,v in keytray().items() for p in v]
    with pen():
        for batch in build10.chunks(jobs,16):
            es=c('CreateMorphs',dict(morphsData=[p for k,p in batch]))['elements']
            for (k,_),e in zip(batch,es,strict=True):
                if 'elementId' in e:native[k].append(e)
            write('entry-parts.json',native)
            assert all('elementId'in e for e in es),[e for e in es if 'elementId'not in e]
            o.check(c('SetDetailsOfElements',dict(elementsWithDetails=[dict(**e,details=dict(layerIndex=idx))for e in es])))
        assert len(c('CreateGroups',dict(elementGroups=[dict(elements=v)for v in native.values()]))['groupGuids'])==3
    validate()
def capture():
    walk.cams.update({'keys':((10470,7940,1430),(11060,8120,1000),54),'arrival':((10100,7050,1480),(11050,7920,1100),91)})
    shots('tour',['entry','hall','hooks','arrival','keys'])
if __name__=='__main__':
    install()
    capture()
