from pathlib import Path
import hashlib,json,sys,time,math
from collections import Counter,defaultdict
import numpy as np
import shapely as sh
root=Path(__file__).resolve().parent
src=root.parent/'kv26_finishes_09/kv26_finishes_09.pln'
target=root/'kv26_review_10.pln'
sys.path.insert(0,str(root.parent/'kv26_office_08'))
import desk
desk.v.base.layout.TARGET=target
import office as o
from office import c,guard,views,prev,attr,xyz
def safe():
    guard()
    assert hashlib.sha256(src.read_bytes()).hexdigest()==(root/'source.sha256').read_text()
safe()
def write(name,ob): (root/name).write_text(json.dumps(ob,ensure_ascii=False))
def read(name):return json.loads((root/name).read_text())
def element(g):return dict(elementId=dict(guid=g))
def guid(e):return e['elementId']['guid']
def details(es):return c('GetDetailsOfElements',dict(elements=es))['detailsOfElements']
def geom(es):return c('Get3DGeometryOfElements',dict(elements=es))['geometries3D']
def names():
    return {guid(e):(k,i)for t in [desk.v.lib,json.loads(prev.manifest.read_text()),json.loads(o.file.read_text()),desk.native]for k,v in t.items()for i,e in enumerate(v)}
def summary():
    groups=defaultdict(list)
    for g,p in read('geo.json').items():
        if 'box'in p:groups[p['key']].append(p['box'])
    for k,b in groups.items():
        if k.startswith(('led','hang','accent','canvas','T','guide','pendant','cat-'))or k[0].isupper():continue
        print(k,*map(round,np.min(b,axis=0)[:3]),'→',*map(round,np.max(b,axis=0)[3:]))
def record():
    ids=names();out={}
    for ty in ['Wall','Door','Window','Slab','Morph']:
        es=o.elements(ty);print(ty,len(es))
        for i in range(0,len(es),60):
            bs=es[i:i+60]
            data=geom(bs)
            for e,p in zip(bs,data,strict=True):
                g=guid(e);k,j=ids.get(g,(ty,i+bs.index(e)))
                if not p.get('bodies'):continue
                vs=np.array([list(a.values()) for b in p['bodies']for a in b['vertices']])*1000
                if len(vs):out[g]=dict(key=k,i=j,box=np.r_[vs.min(0),vs.max(0)].round(3).tolist())
        if ty!='Morph':write('before/'+ty+'.json',list(zip(es,details(es),geom(es))))
    write('geo.json',out)
if __name__=='__main__':record();summary()
