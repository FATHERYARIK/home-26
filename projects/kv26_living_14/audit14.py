from living import *
def audit():
 safe()
 data={g:deepcopy(p)for g,p in orig.items()if p['key'] not in ('hall-niche-library','hall-bench','Entry-tray') and not(p['key']=='Entry-bases'and p['i'] in (3,4))}
 ix={v:k for k,v in prev.idx().items()}
 es=ids('Wall',[7,17,28])+ids('fabric-26-33')+ids('fabric-26-32')+ids('quartz',[87,97])+[e for k in hall for e in ids(k)]
 for k,li in {**read('native14.json'),**read('power14.json'),'Wall':[read('partition.json')]}.items():
    for idx,e in enumerate(li):
        data[guid(e)]=dict(key=k,i=idx if k!='Wall'else 100)
        es.append(e)
 for batch in build10.chunks(es,40):
    for e,b,d in zip(batch,geom(batch),details(batch),strict=True):
        a=np.array([list(v.values())for bb in b['bodies']for v in bb['vertices']])*1000
        if d['type']=='Morph':assert d['details']['body']['isClosed']
        data[guid(e)].update(layer=ix[d['layerIndex']],box=np.r_[a.min(0),a.max(0)].round(3).tolist())
 write('current.json',data)
 assert data[guid(ids('Wall',[17])[0])]['box']==orig[guid(ids('Wall',[17])[0])]['box']
 for k,x in power.items():
    b=data[guid(read('power14.json')[k][0])]['box']
    assert (b[0]+b[3])/2==x and (b[2]+b[5])/2==955
    print(k,b)
 for k,(x,z) in hall.items():
    b=data[guid(ids(k)[0])]['box']
    assert (b[0]+b[3])/2==x and (b[2]+b[5])/2==z
 for p in data.values():
    if p['key']=='Wall'and p['i'] in [7,17,28,100]:print(p['i'],p['box'])
 print('doors',qa.sweep(data))
 pairs=c('GetCollisions',dict(elementsGroup1=es,elementsGroup2=[element(g)for g in data],settings=dict(performSurfaceCheck=False,surfaceTolerance=.000001,volumeTolerance=.00000002)))['collisions']
 pairs=sorted(set(tuple(sorted((t['elementId1']['guid'],t['elementId2']['guid'])))for t in pairs))
 print('contacts',len(pairs),[[(data[g]['key'],data[g]['i'])for g in pair]for pair in pairs][:25])
 write('contacts.json',pairs)
 o.lighting.test()
 print([d['id'] for d in details(o.elements('Door'))])
 dims=c('GetDimensionData',dict(elements=read('dimensions.json')))['dimensionsData']
 print([[round(p['dimensionValue']*1000)for p in d['witnessPoints'][1:]]for d in dims])
 print('saved',c('GetProjectInfo')['projectLocation'])
if __name__=='__main__':audit()
