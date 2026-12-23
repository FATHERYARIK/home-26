from audit16 import *
from shapely.geometry import box
from shapely.affinity import rotate,translate
from shapely import union_all
from itertools import chain
import gzip
data=read('before-bath/current.json')
layer=prev.n.layers['P']
def design():
    def start(k):qa.start('Bath16-'+k,'P')
    def ring(x,y,w,d,r):
        return box(x+r,y+r,x+w-r,y+d-r).buffer(r,quad_segs=5)
    def shell(a,b,z,h,m):
        # Two open contours so the empty centre survives both exporters.
        x,y,u,v=a.bounds; t=(x+u)/2
        for half in [box(x-1,y-1,t,v+1),box(t,y-1,u+1,v+1)]:
            p=a.difference(b).intersection(half)
            assert p.geom_type=='Polygon' and not p.interiors
            qa.P(p,z,h,m)
    def cloth(x,style):
        # Cross sections gathered at the hanging loop, opening into folds below.
        for a,b in [((x-10,7341,1572),(x-7,7362,1608)),((x-7,7362,1608),(x+7,7362,1608)),((x+7,7362,1608),(x+10,7341,1572))]:
            qa.rail(a,b,3.2,style)
        bottom=706 if style==149 else 770
        sections=[(bottom,101),(bottom+18,103),(bottom+27,103),(bottom+34,104),(bottom+42,104),(bottom+160,106),(1190,102),(1390,83),(1500,54),(1560,27),(1579,12)]
        rings=[]
        for z,w in sections:
            t=(z-bottom)/(1579-bottom)
            s=[]
            for j in range(33):
                a=(j-16)/16
                wave=math.sin(a*10.3+1.9*t)+.22*math.sin(15*a+t)
                s.append([x+a*w+5*math.sin(t*6),7340+wave*(13-11*t)+12*(1-t),z])
            rings.append(s+[[u,v+10,r] for u,v,r in s[::-1]])
        for n,(start,end) in enumerate([(0,1),(1,2),(2,3),(3,4),(4,10)]):
            a=[]
            qa.atelier.mesh(a,rings[start:end+1],style if n%2==0 else (150 if style==149 else 158))
            qa.groups[qa.start.__globals__['name']].append(dict(q=a[0]['q'],rings=a[0]['rings'],m=a[0]['mat']))
    for n,x in enumerate([6980,7250,7570]):
        start('Hook'+str(n+1))
        C(x-22,7404,1578,44,6,44,144,'y')
        C(x-18,7399,1582,36,5,36,152,'y')
        C(x-7,7350,1593,14,49,14,144,'y')
        C(x-13,7343,1587,26,7,26,152,'y')
        C(x-12,7338,1588,24,5,24,143,'y')
        if n<2:
            start('Towel'+str(n+1))
            cloth(x,[149,153][n])
    start('Basket')
    B(7325,7115,.9,290,240,22.1,143,24)
    outer=ring(7310,7100,320,270,32)
    inner=ring(7322,7112,296,246,20)
    qa.P(outer,23,13,150)
    shell(outer,inner,36,487,150)
    for x in range(7346,7596,12):
        B(x,7098,39,5,2,473,153,0.8)
    B(7323,7113,36,294,244,3,159,19)
    shell(ring(7323,7113,294,244,19),ring(7326,7116,288,238,16),39,484,159)
    shell(outer,ring(7326,7116,288,238,16),523,12,159)
    shell(outer,ring(7352,7158,236,154,55),535,18,167)
    return {k:v for k,v in qa.groups.items()if k.startswith('Bath16-')}
def verify(d):
    def footprint(k,inds=None):
        return union_all([box(x,y,u,v) for p in d.values() if p['key']==k and (inds is None or p['i'] in inds)for x,y,z,u,v,h in [p['box']]])
    def swing(k,inds,point):
        a=footprint(k,inds)
        return union_all([rotate(a,i,point)for i in range(91)])
    basket=footprint('Bath16-Basket')
    towels=union_all([footprint('Bath16-Towel'+str(j))for j in (1,2)])
    cab=swing('A12-Cabinet',range(12,18),(8143,7570))
    glass=swing('A12-Pivot',[6,7,8,10,11,13,14,15,16],(8194,6226.5))
    vanity=footprint('Vanity',[3,4,5,6])
    stats={'basketToVanity':basket.distance(vanity),'drawer450':basket.distance(translate(vanity,450,0)),
           'cabinetToBasket':cab.distance(basket),'glassToBasket':glass.distance(basket),
           'glassToTowels':glass.distance(towels),'basketToBath':basket.distance(footprint('Bath')),
           'ventZ':2250-25-1622,'mainAisle':footprint('Bath').distance(vanity)}
    assert all(a>0 for a in stats.values())
    assert not qa.sweep(d)['bath']
    print(stats);return stats
def install():
    safe()
    assert not (R/'bath-parts.json').exists()
    assert data==read('current.json')
    groups=design()
    idx=prev.idx()[layer]
    native=defaultdict(list)
    jobs=[(k,build10.payload(p)) for k,v in groups.items() for p in v]
    print('parts',len(jobs))
    with pen():
        for batch in build10.chunks(jobs,16):
            es=c('CreateMorphs',dict(morphsData=[p for k,p in batch]))['elements']
            for (k,_),e in zip(batch,es,strict=True):
                if 'elementId' in e:native[k].append(e)
            write('bath-parts.json',native)
            assert all('elementId'in e for e in es),[e for e in es if 'elementId'not in e]
            o.check(c('SetDetailsOfElements',dict(elementsWithDetails=[dict(**e,details=dict(layerIndex=idx))for e in es])))
        print('groups',len(c('CreateGroups',dict(elementGroups=[dict(elements=es) for es in native.values()]))['groupGuids']))
    auditBath()
def auditBath():
    safe()
    native=read('bath-parts.json')
    d=deepcopy(data)
    for k,es in native.items():
        for j,(e,b,det) in enumerate(zip(es,geom(es),details(es),strict=True)):
            v=np.array([[p[n] for n in 'xyz'] for body in b['bodies'] for p in body['vertices']])*1000
            assert det['details']['body']['isClosed'],(k,j)
            d[guid(e)]=dict(key=k,i=j,layer=layer,box=np.r_[v.min(0),v.max(0)].round(3).tolist())
    hits=c('GetCollisions',dict(elementsGroup1=list(chain(*native.values())),elementsGroup2=[element(g)for g in data],settings=dict(performSurfaceCheck=False,surfaceTolerance=.000001,volumeTolerance=.00000002)))['collisions']
    pairs=[[(d[g]['key'],d[g]['i'])for g in [p['elementId1']['guid'],p['elementId2']['guid']]]for p in hits]
    print('contacts',len(pairs),pairs[:6])
    assert not pairs
    write('bath-clearance.json',verify(d))
    write('current.json',d)
    print(c('SaveProject'))
def views():
    walk.cams.update({'basket':((7310,6020,1340),(7290,7390,1050),84),'linen16':((7360,6100,1180),(7400,7400,1000),75)})
    shots('tour',['tub','wash','basket'])
if __name__=='__main__':install()
