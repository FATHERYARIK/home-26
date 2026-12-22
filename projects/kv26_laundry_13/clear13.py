from shapely import box,union_all
from shapely.affinity import rotate,translate
from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parent
a=json.loads((R/'current.json').read_text())
def hull(key,indices=None):
 return union_all([box(x,y,X,Y)for p in a.values()if p['key']==key and (indices is None or p['i']in indices)for x,y,z,X,Y,Z in [p['box']]])
def swing(i,xc,direction):
 body=hull('V13-Tall-doors',range(i,i+4))
 return union_all([rotate(body,direction*j,origin=(xc,5928.5))for j in range(91)])
left=swing(0,3957,-1)
right=swing(4,4643,1)
wall=box(4665,5785,5120,6780)
assert not left.intersects(right)
stationary=union_all([hull('Washer'),hull('Dryer'),wall])
print('door clearance',left.distance(stationary),right.distance(stationary))
assert left.disjoint(stationary) and right.disjoint(stationary)
opened=[rotate(hull('V13-Tall-doors',range(i,i+4)),ang,origin=(x,5928.5))for i,ang,x in [(0,-90,3957),(4,90,4643)]]
for j in (1,2):
 body=hull('V13-Hamper'+str(j))
 path=union_all([body,translate(body,0,-600)]).convex_hull
 assert path.disjoint(union_all([*opened,stationary,hull('D3')]))
assert not json.loads((R/'contacts.json').read_text())
sockets={}
for k in ('C01','C02','C03','C04','C05','C06'):
 parts=[p['box']for p in a.values()if p['key']==k]
 y0=min(p[1]for p in parts);y1=max(p[4]for p in parts)
 hits=set()
 for p in a.values():
    x,y,z,X,Y,Z=p['box']
    if p['key']!=k and x<3505.082 and X>3300.082 and y<y1 and Y>y0 and z<998 and Z>912:hits.add(p['key'])
 assert not hits,hits
 sockets[k]=dict(y0=y0,y1=y1,centerZ=(min(p[2]for p in parts)+max(p[5]for p in parts))/2)
 assert sockets[k]['centerZ']==955
t=hull('Tray-cat')
run=union_all([t,translate(t,370,0)]).convex_hull
assert run.disjoint(hull('WC-suite'))
assert run.bounds[1]>5960
mid=translate(t,370,0)
assert 5360+50<mid.bounds[0] and mid.bounds[2]<6060-50
assert hashlib.sha256((R.parent/'kv26_audit_12'/'kv26_audit_12.pln').read_bytes()).hexdigest()==(R/'source.sha256').read_text()
print(sockets)
(R/'verified13.json').write_text(json.dumps(dict(blocks=sockets,door_clearance_mm=[left.distance(stationary),right.distance(stationary)],trayBounds=t.bounds,shiftedBounds=mid.bounds),indent=1))

