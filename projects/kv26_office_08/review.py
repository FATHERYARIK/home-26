from desk import *
import estimate as E,csv
from itertools import product
from collections import Counter
eye=np.array([6145,812,1200],float)
ss=[r for r in lights if r['room']==O]
window=np.array([[x,0,z]for x in np.linspace(5810,6920,31)for z in np.linspace(810,2450,31)])
def rays(sp):
    th=math.radians(sp['angle'])
    n=np.array([math.cos(th),-math.sin(th),0.])
    t=np.array([math.sin(th),math.cos(th),0.])
    a=np.array(sp['origin'])
    left,bot,w,h=sp['active']
    allsrc=[(r['code'],*E.source(r)[:2],r.get('beam',180))for r in ss]+[('window',window,np.array([0,1,0]),180)]
    hits=Counter();floor_z=[]
    for dy,dz in product([-100,0,100],repeat=2):
        obs=eye+np.array([0,dy,dz])
        dist=(obs-a)@n
        mir=obs-2*dist*n
        for code,s,u,angle in allsrc:
            good=s[(s-a)@n>0]
            P=mir+(good-mir)*(dist/((good-mir)@n))[:,None]
            yy=(P-a)@t
            ray=P-good
            mask=((yy>=left)&(yy<=left+w)&(P[:,2]>=bot)&(P[:,2]<=bot+h)&((ray@u)>math.cos(math.radians(angle/2))*np.linalg.norm(ray,axis=1)))
            if np.any(mask):
                hits[code]+=1
                if code=="window":floor_z.append(min(good[mask][:,2]))
    return dict(counts=dict(hits),min_window_z=min(floor_z,default=None))
def test_light():
    # Use oriented geometry for turned casing; all other furniture uses AABB.
    ob=E.blocks({**{k:a for k,a in base.items() if k not in replace},**{k:dict(room=O,parts=g) for k,g in parts.items() if k!='right'}})[O]
    angle=math.radians(specs['right']['angle'])
    rot=np.array([[math.cos(angle),math.sin(angle),0],[-math.sin(angle),math.cos(angle),0],[0,0,1]])
    obs=[]
    for p in parts['right']:
        q=p['q'];x,y,X,Y=affinity.rotate(footprint(p),30,origin=(0,0)).bounds
        obs.append((np.array([x,y,q[2]]),np.array([X,Y,q[2]+q[5]])))
    org=E.visibility
    E.visibility=lambda P,S,g:org(P,S,g)&org(P@rot,S@rot,obs)
    results={}
    try:
        for nm,a,b in [('desk',[5425,455,812],[5795,1195,812]),('keyboard',[5540,649,790],[5681,975,790]),('mouse',[5500,985,812],[5780,1175,812])]:
            pts=E.make_points(a,b)
            coeff=E.matrix(pts,np.array([0,0,1]),ss,ob)
            z=coeff@np.array([r['scenes'] for r in ss])*.008
            results[nm]=dict(bounds=[a,b],avg=z.mean(0).round(1).tolist(),minimum=z.min(0).round(1).tolist(),work_U0=round(float(z[:,1].min()/z[:,1].mean()),3))
    finally:E.visibility=org
    return results
def audit():
    assert not intersections()
    assert specs['right']['origin'][1]>specs['main']['origin'][1]
    assert specs['main']['origin'][1]==eye[1]
    assert abs((parts['input'][0]['q'][1]+parts['input'][0]['q'][4]/2)-eye[1])<1
    norms={}
    for k in ['main','right']:
        d=np.array(specs[k]['origin'])-eye
        norms[k]=dict(to_center_mm=round(float(np.linalg.norm(d))),off_center_deg=round(math.degrees(math.atan2(d[1],-d[0])),1),rays=rays(specs[k]))
        foot=footprint(parts[k][0])
        assert parts['desk'][0]['poly'].covers(foot)
        assert all(foot.distance(footprint(parts[g][0]))>10 for g in ['pad','port'])
    for k in ['O06','O07']:
        p=O07 if k=='O07' else v.base.index[k]
        area=v.el.bbox(p,400)
        if k=='O06':
            # Full face including border for 300 mm, three insert faces for 400.
            assert not any(v.el.cross(v.el.bbox(p,300),m['q']) for name,m in static() if name!=k)
            area[1]+=10.5
            area[4]-=21
        assert all(not v.el.cross(area,m['q'])for g in parts.values()for m in g)
        assert all(not v.el.cross(area,m['q'])for name,m in static()if name!=k)
    assert not any(v.el.cross(a['q'],[5263,1018,605,66,66,115]) for a in parts['desk'][1:]+parts['tray'])
    return dict(screens=specs,eye=eye.tolist(),sightlines=norms,light=test_light(),cases_gap=round(footprint(parts['main'][6]).distance(footprint(parts['right'][6])),2))
if __name__=='__main__':
    result=audit()
    print(result['sightlines'],result['light'],result['cases_gap'])
    (here/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=1))
    with (v.old/'points.csv').open(encoding='utf-8-sig') as r,(here/'points.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';')
        for row in csv.reader(r,delimiter=';'):
            if row[0]=='O07':
                row[6:8]=[O07['y'],O07['h']];row[-2]=O07['note']
            w.writerow(row)

