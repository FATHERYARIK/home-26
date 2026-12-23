"""Free-standing dining table. All coordinates in mm, rear edge towards sofa."""
from audit16 import *
import three16 as prior
from three16 import box,union_all,Point,translate,combinations,chain,rect,collision,vector
base=read('before-square/current.json')
oldlights=read('before-square/lights.json')
# Stored centre, then offset from stored to dining position.
seats={'dining-chair-north':((9040,1470),210,-455),
       'dining-chair-south':((9040,1880),210,455),
       'dining-chair-end':((9420,1675),425,0)}
replace=[g for g,p in base.items() if p['key'] in (*seats,'dining')]
options=dict(shift=[-305,1025,0],targets=((9130,1440,751),(9240,1910,751)))
assert len(replace)==22

def design():
    qa.start('dining','M')
    B(8760,1250,718,850,850,32,166,75)
    for x in (8820,9550):
        for y in (1310,2040):C(x-18,y-18,0,36,36,718,144)
        B(x-10,1328,665,20,694,53,166,2)
    for y in (1310,2040):B(8838,y-10,665,694,20,53,166,2)
    for k,((x,y),_,_) in seats.items():
        qa.start(k,'M')
        for a in (-117,117):
            for b in (-117,117):C(x+a-18,y+b-18,0,36,36,383,166)
        B(x-164,y-164,383,328,328,19,166,55)
        B(x-185,y-185,402,370,370,58,173,78)
    return {k:qa.groups[k]for k in ('dining',*seats)}

def sightlines(d):
    # Project the opaque bounding boxes towards the screen. The conservative
    # square envelope includes the missing material at the rounded corners.
    x0,_,z0,x1,y1,z1=next(p['box'] for p in d.values()if p['key']=='tv' and p['i']==1)
    objects=[p['box']for p in d.values()if p['key'] in ('dining','L16-К11')]
    result=[]
    for ex,ey,ez in [(7770,3500,1150),(8530,3500,1150),(8780,3500,1050),(8820,3500,900)]:
        shadows=[]
        for x,y,z,u,v,h in objects:
            if not y1<y<v<ey:continue
            corners=[Point(ex+(a-ex)*(ey-y1)/(ey-b),ez+(c-ez)*(ey-y1)/(ey-b))
                     for a in (x,u)for b in (y,v)for c in (z,h)]
            shadows.append(union_all(corners).convex_hull)
        screen=box(x0,z0,x1,z1)
        result.append(dict(eye=[ex,ey,ez],occludedPct=round(100*screen.intersection(union_all(shadows)).area/screen.area,3)))
    assert all(p['occludedPct']==0 for p in result[:3])
    return result

def clearances(d):
    def shape(k,ids=None):
        items=[box(x,y,u,v)for p in d.values()if p['key']==k and (ids is None or p['i']in ids)
               for x,y,h,u,v,H in [p['box']]]
        assert items,k
        return union_all(items)
    top=shape('dining',[0])
    assert top.bounds==(8760,1250,9610,2100)
    legs=shape('dining',[1,2,4,5])
    lamp=shape('L16-К11')
    assert top.contains(lamp)
    swept=[]; chairs=[]
    for k,(_,dx,dy)in seats.items():
        s=shape(k)
        assert top.contains(s)
        mid=translate(s,0,dy)
        end=translate(mid,dx,0)
        chairs.append(end)
        swept.append(s.union(mid).convex_hull.union(mid.union(end).convex_hull))
    assert all(not a.intersects(b)for a,b in combinations(swept,2))
    for k in ('media','tv','sofa','Sofa-soft','lower','worktop','cat-food','dishwasher','tower','dry-base','hob'):
        obstacle=shape(k)
        assert all(not s.intersects(obstacle)for s in [top,*swept]),k
    margin=min(s.distance(legs)for s in swept)
    assert margin>=10
    plates=[Point(x,y).buffer(135) for x,y in [(9120,1435),(9120,1915),(9425,1675)]]
    glasses=[Point(x,y).buffer(40)for x,y in [(8860,1390),(8860,1960),(9510,1420)]]
    setting=plates+glasses+[lamp,Point(8880,1675).buffer(85)]
    assert all(top.buffer(-75).buffer(75).contains(p)for p in setting)
    assert all(not a.intersects(b)for a,b in combinations(setting,2))
    aisle=top.distance(shape('worktop'))
    return dict(table=list(top.bounds),aisle=aisle,wall=top.bounds[1],toMedia=top.distance(shape('media')),
        sofaEnd=top.distance(shape('sofa',[0])),chaise=top.distance(shape('sofa',[1])),
        stoolWidth=370,slideGap=margin,seats=[list(s.bounds)for s in chairs],
        stoolToKitchen=chairs[2].distance(shape('worktop')),seatToMedia=chairs[0].distance(shape('media')),
        seatToSofa=chairs[1].distance(shape('sofa')),kitchenDrawer450=aisle-450,
        sightlines=sightlines(d))

def check():
    safe()
    ns=read('square-parts.json')
    lamps,heads=prior.lights(base,oldlights,**options)
    d={g:deepcopy(p)for g,p in base.items()if g not in replace}
    for k,es in ns.items():
        for i,(e,b,t)in enumerate(zip(es,geom(es),details(es),strict=True)):
            assert t['details']['body']['isClosed']
            d[guid(e)]=dict(key=k,i=i,layer=prev.n.layers['M'],box=rect(b))
    moved=list(heads)+[g for g,p in base.items()if p['key']=='L16-К11']
    for g,b in zip(moved,geom([element(g)for g in moved]),strict=True):d[g]['box']=rect(b)
    assert all(q['layerIndex']==prev.idx()[prev.lv['X']]for q in details([element(g) for g in replace]))
    for q in lamps:
        if q['code'] in ('К10','К11'):assert np.linalg.norm(vector(q['elementId']['guid'])-q['origin'])<.1
    new=list(chain(*ns.values()))
    hits=collision(d,new,[element(g)for g in base if g not in replace and base[g]['key']!='quartz'])
    cross=[h for h in collision(d,new,new)if h[0][0]!=h[1][0]]
    print('contacts',hits[:6],cross[:4])
    assert not hits and not cross and not any(qa.sweep(d).values())
    stats=clearances(d);print(stats)
    write('square-check.json',dict(archived=replace,changed=moved,**stats))
    write('table-clearance.json',stats)
    write('current.json',d)
    write('lights.json',lamps)
    print(c('SaveProject'))

def install():
    safe()
    assert not (R/'square-parts.json').exists() and read('current.json')==base
    assert read('lights.json')==oldlights
    groups=design()
    d={g:deepcopy(p)for g,p in base.items()if g not in replace}
    for g,p in d.items():
        if p['key']=='L16-К11':p['box']=(np.array(p['box'])+options['shift']*2).tolist()
    for k,v in groups.items():
        for i,p in enumerate(v):
            a=np.array(p['q'])
            d[(k,i)]=dict(key=k,i=i,box=np.r_[a[:3],a[:3]+a[3:]].tolist())
    print('preview',clearances(d))
    prior.replace_groups(groups,replace,'square-parts.json',lambda:prior.aim(base,oldlights,**options))
    check()

def capture():
    safe()
    walk.cams.update({
      'charging':((8610,1250,1370),(7240,1700,950),85),
      'look':((8780,3500,1050),(8380,415,1020),76),
      'lowview':((8820,3500,900),(8380,415,1020),76),
      'tablewall':((10070,520,1570),(8960,2030,800),78),
      'meal':((10010,3230,1570),(9120,1600,730),73),
      'dining16':((9850,3390,1620),(9050,1430,855),80),
      'three':((10220,2400,2320),(9190,1675,620),76),
      'kitchen':((8280,2460,1450),(10980,2190,1240),91)})
    shots('tour',['kitchen','sofa','look','lowview','dining16','tablewall','entry','charging'])
    shots('views',['meal','look','dining16'])
    prior.capture_seats(read('current.json'),seats)
