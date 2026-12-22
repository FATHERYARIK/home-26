from qa import *
from contextlib import contextmanager
materials={m['index']:m['attributeId']for m in attr('Surface')}
def payload(p):
    out=prev.n.solid(dict(q=p['q'],c='white',axis=p.get("axis","")))
    if 'poly' in p:out['body']=prev.body(sh.orient_polygons(p['poly']),p['q'])
    elif 'rings' in p:
        out['body']=prev.n.ac.special(dict(form='loft',q=p['q'],rings=p['rings']))
    out['surfaceId']=materials[p['m']]
    if 'body'in out:
        out.pop('size',None)
        for poly in out['body']['polygons']:poly['surfaceId']=out['surfaceId']
    return out
@contextmanager
def edit():
    safe()
    c('ChangeWindow',dict(windowType='FloorPlan'))
    on=c('GetSuspendGroupsMode')['suspendGroups']
    try:
        c('SetSuspendGroupsMode',dict(suspendGroups=True))
        o.switch([prev.lv['X']],False)
        yield
    finally:
        c('SetSuspendGroupsMode',dict(suspendGroups=on))
        prev.select('Интерьер')
        c('ChangeWindow',dict(windowType='3DModel'))
def chunks(seq,n=32):
    for i in range(0,len(seq),n):yield seq[i:i+n]
def move_layer(pairs):
    idx=prev.idx()
    for rows in chunks(pairs):
        o.check(c('SetDetailsOfElements',dict(elementsWithDetails=[dict(**e,details=dict(layerIndex=idx[prev.n.layers[layer[k]]]))for k,e in rows])))
def build():
    safe()
    groupsid=defaultdict(list,read('parts.json') if (root/'parts.json').exists()else {})
    data=[(k,payload(p))for k,v in groups.items()for p in v[len(groupsid[k]):]]
    old=[element(g)for g,p in active().items() if replaced(p)]
    print('new',len(data),'old',len(old))
    with edit():
        for batch in chunks(data,24):
            result=c('CreateMorphs',dict(morphsData=[p for _,p in batch]))['elements']
            for (k,p),e in zip(batch,result,strict=True):
                if 'elementId' not in e:print('problem',k,e);continue
                groupsid[k].append(e)
            write('parts.json',groupsid)
            assert all('elementId'in e for e in result)
        move_layer([(k,e)for k,v in groupsid.items()for e in v])
        print(str(c('CreateGroups',dict(elementGroups=[dict(elements=v)for v in groupsid.values()if len(v)>1])))[:160])
        prev.assign([(e,'X')for e in old])
    print(c('SaveProject'))
def check():
    safe()
    ids=read('parts.json')
    ii=prev.idx()
    errors=[]
    assert set(ids)==set(groups)
    new=[(k,j,e,p)for k,v in ids.items()for j,(e,p)in enumerate(zip(v,groups[k],strict=True))]
    for batch in chunks(new):
        es=[e for k,i,e,p in batch]
        for (k,i,e,p),d in zip(batch,details(es),strict=True):
            t=d['details'];assert d['layerIndex']==ii[prev.n.layers[layer[k]]]
            assert t['surfaceId']==materials[p['m']] and t['body']['isClosed'],(k,i)
            coord=np.array([list(v.values())for v in t['body']['vertices']])*1000
            bbox=np.r_[coord.min(0)+np.array(list(t['origin'].values()))*1000,np.ptp(coord,axis=0)]
            if max(abs(bbox-p['q']))>.06:errors.append((k,i,bbox.tolist(),p['q']))
    print('new',len(new),'bbox issues',errors[:4]);assert not errors
    old=[element(g)for g,p in active().items()if replaced(p)]
    assert all(d['layerIndex']==ii[prev.lv['X']] for d in details(old))
    for typ in ['Door','Window','Wall','Slab']:
        saved=read('before/'+typ+'.json')
        org=[a for e,a,g in saved]
        assert [a['details'] for a in org]==[d['details'] for d in details([e for e,a,g in saved])],typ
    models=predicted()
    res=points(models,220);sw=sweep(models)
    assert not res and not any(sw.values()),(res,sw)
    o.lighting.test()
    write('checks.json',dict(morphs=len(new),archived=len(old),door_sectors=sw,approach_220=res,points=len([p for p in desk.v.base.ps if p['kind']!='R']),reserved=26))
if __name__=='__main__':
    if '--build' in sys.argv:build()
    check()
