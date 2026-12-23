from pathlib import Path
import sys,json,gzip
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root.parent/'projects/kv26_light_16'))
from light16 import *
safe()
d=read('current.json')
surfs=c('GetSurfaces',dict(attributeIds=[dict(attributeId=a['attributeId'])for a in attr('Surface')]))['surfaces']
p={a['attributeId']['guid']:a['index'] for a in surfs}
print(len(surfs))
zones=[z['details']for z in details(o.elements('Zone'))]
data=[]
for batch in build10.chunks(list(d),40):
 for guid_,el in zip(batch,geom([element(g)for g in batch]),strict=True):
    r=d[guid_]
    bodies=[]
    for b in el['bodies']:
        v=[[round(s[k]*10000)for k in 'xyz'] for s in b['vertices']]
        polys=[[p[f['surfaceId']['guid']],*f['vertexIds']]for f in b['polygons']]
        bodies.append([v,polys])
    assert bodies,(r['key'],r['i'])
    data.append([r['key'],r['i'],r['layer'].split(' • ')[-1],bodies])
 if len(data)%400==0:print(len(data))
with gzip.open(root/'exports/16.json.gz','wt',compresslevel=2)as f:json.dump([data,surfs,zones],f,separators=(',',':'))
print(len(data))
