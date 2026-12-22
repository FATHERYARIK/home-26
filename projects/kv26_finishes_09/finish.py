from palette import *
from collections import Counter
import numpy as np
from contextlib import contextmanager
new={k:a['attributeId'] for k,a in verify().items()}
old={a['name']:a['attributeId']for a in orig.values()}
keys={'kitchen-oak':'cask','clove':'smoke','oak':'natural','linen':'linen','stone':'stone',**{'tile'+str(i):'grain'+str(i)for i in range(3)}}
def details(el):return c('GetDetailsOfElements',dict(elements=el))['detailsOfElements']
def groups(el):return c('GetGroupsOfElements',dict(elements=el))['groupGuids']
def faces(a):return a['details']['body']['polygons']
def batch(el):
    for j in range(0,len(el),25):yield el[j:j+25]
custom={
    'bath-vanity':{'stone':'glaze','white':'stone','cream':142,'metal':144},
    'bath':{'white':'glaze','stone':'bowl'},
    'wc-basin':{'white':'glaze','stone':'bowl','metal':144},
    'toilet':{'white':'glaze','stone':'bowl'},
    'laundry':{'white':142,'stone':146},
    'bath-niche-storage':{'white':142},
    'hall-coats':{'sage':149,'dark':144},
    'hall-shoes':{'cream':142},
    'hall-bench':{'cream':142},
    'sofa':{'sage':149,'sand':150},
    'dining':{'dark':144},
}
def mapping():
    sub={}
    def add(k,ps,ids):
        for p,e in zip(ps,ids,strict=True):
            key=keys.get(p['mat'])
            key=custom.get(k,{}).get(p['mat'],key)
            if key is None: continue
            if key=='stone' and k in ('boiler','wet-soap','cat-litter'):continue
            sub[e['elementId']['guid']]=(k,p['mat'],key)
    for k,r in desk.base.items():
        if k not in desk.replace+desk.v.old_keys+['serving-cart']:add(k,r['parts'],desk.v.lib[k])
    gs=json.loads(office.prev.manifest.read_text())
    for k,g in desk.v.groups.items():add(k,g,gs[k])
    gs=json.loads(office.file.read_text())
    for k,g in desk.parts.items():add(k,g,gs[k])
    return sub
def take():
    ids=mapping()
    rows=[]
    for b in batch([dict(elementId=dict(guid=g))for g in ids]):
        for e,a,grp in zip(b,details(b),groups(b),strict=True):
            k,s,key=ids[e['elementId']['guid']]
            base=old[office.prev.n.ac.materials[s]]
            assert a['details']['surfaceId']==base,(k,s,a['details']['surfaceId'])
            assert all(f.get('surfaceId',base)==base for f in faces(a)),k
            rows.append(dict(el=e,obj=k,key=key,group=grp,orig=a))
    return rows
def walls():
    es=office.elements('Wall')
    return [dict(el=e,orig=a)for e,a in zip(es,details(es),strict=True)]
def wallpayload(w):
    out=dict(**w['el'])
    d=w['orig']['details']
    x,y=d['begCoordinate'].values()
    wet={(5.12,5.785):'oppositeMaterial',(6.2,7.41):'oppositeMaterial',(9.09,5.96):'oppositeMaterial',(8.958124,8.1):'oppositeMaterial',(5.12,7.41):'referenceMaterial'}
    for side in ['referenceMaterial','oppositeMaterial','sideMaterial']:
        if d[side].get('attributeId')!=orig[81]['attributeId']:continue
        key='bath' if wet.get((x,y))==side else 'wall'
        out[side]=dict(overridden=True,attributeId=new[key])
    return out
def paint(row):
    a=row['orig']['details']
    body=deepcopy(a['body'])
    xyz=np.array([list(p.values())for p in body['vertices']])
    dim=np.ptp(xyz,axis=0)
    key=row['key']
    woods=('natural','cask','smoke')
    for f in body['polygons']:
        material=key
        if key in woods:
            p=xyz[f['vertexIds']]
            normal=np.abs(np.cross(p[1]-p[0],p[2]-p[0]))
            # Keep door grain upright. On shelf edges follow the long side.
            if normal.argmax()==2:
                horizontal=dim[0]>dim[1]
            else:horizontal=dim[2]<.095 and max(dim[:2])>.20
            if horizontal:material+='H'
        f['surfaceId']=new[material]
    body.pop('isClosed',None)
    body.pop('edgeOverrides',None)
    if all(p["surfaceId"]==body["polygons"][0]["surfaceId"] for p in body["polygons"]):return dict(**row["el"],surfaceId=body["polygons"][0]["surfaceId"],body=body)
    return dict(**row['el'],surfaceId=new[key],body=body)
def digest(a):
    d=a['details']
    b=d['body']
    pt=[tuple(round(x,7)for x in p.values()) for p in b['vertices']]
    polygons=sorted(tuple(sorted(pt[i]for i in f['vertexIds']))for f in b['polygons'])
    return [a['layerIndex'],a['floorIndex'],d['origin'],d['xAxis'],d['yAxis'],d['zAxis'],b['edgeDefault'],b['isClosed'],sorted(pt),polygons]
def verify_rows(rows):
    for b in batch(rows):
        es=[r['el'] for r in b]
        for r,a,g in zip(b,details(es),groups(es),strict=True):
            assert digest(a)==digest(r['orig']),r['obj']
            assert g==r['group'],r['obj']
            dest=paint(r)
            assert a['details']['surfaceId']==dest['surfaceId'],r['obj']
            def colors(body):
                coords=[tuple(round(x,7)for x in p.values())for p in body['vertices']]
                return sorted((sorted(coords[j]for j in f['vertexIds']),f['surfaceId']['guid'])for f in body['polygons'])
            assert colors(a['details']['body'])==colors(dest['body']),r['obj']
    print('Verified',len(rows),'morphs',sum(len(faces(r['orig']))for r in rows),'faces')
def verify_walls(ws):
    for w,a in zip(ws,details([w['el']for w in ws]),strict=True):
        expected=deepcopy(w['orig']['details'])
        expected.update({k:v for k,v in wallpayload(w).items()if k!='elementId'})
        assert a['details']==expected,[(k,v,a['details'].get(k))for k,v in expected.items()if a['details'].get(k)!=v]
    print('Checked',len(ws),'walls')
@contextmanager
def edit():
    safe()
    on=c('GetSuspendGroupsMode')['suspendGroups']
    try:
        c('ChangeWindow',dict(windowType='FloorPlan'))
        c('SetSuspendGroupsMode',dict(suspendGroups=True))
        office.switch([office.prev.lv["V"]],False)
        yield
    finally:
        office.switch([office.prev.lv["V"]],True)
        c('SetSuspendGroupsMode',dict(suspendGroups=on))
        c('ChangeWindow',dict(windowType='3DModel'))
def coat(rows):
    for b in batch(rows):
        res=c('ModifyMorphs',dict(morphsWithDetails=[paint(r)for r in b]))['executionResults']
        bad=[(r['obj'],a)for r,a in zip(b,res,strict=True) if not a.get('success')]
        assert not bad,bad
    verify_rows(rows)
if __name__=='__main__':
    file=root/'before/records.json'
    if not file.exists():
        rows=take();ws=walls()
        save('before/records.json',[rows,ws])
    else:rows,ws=json.loads(file.read_text())
    print(Counter(r['key']for r in rows))
    if 'sample'in sys.argv:
        with edit():coat([next(r for r in rows if r['key']==k) for k in sorted(set(r['key']for r in rows),key=str)])
    elif 'all' in sys.argv:
        with edit():
            params=[wallpayload(w)for w in ws if len(wallpayload(w))>1]
            print(Counter('wet' if new['bath'] in [v.get('attributeId')for v in p.values()] else 'dry'for p in params))
            office.check(c('ModifyWalls',dict(wallsWithDetails=params)))
            verify_walls(ws)
            coat(rows)
        print(c('SaveProject'))
    else:
        verify_rows(rows);verify_walls(ws)

