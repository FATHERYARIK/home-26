import bridge
from nodes11 import *
import numpy as np
from collections import Counter
def get():
    ly={v:k for k,v in prev.idx().items()}
    cur=c('GetLayers',dict(attributeIds=[dict(attributeId=a['attributeId']) for a in attr("Layer")]))['layers']
    st={a['name']:a['isHidden'] for a in cur}
    print('visibility',[(l,t)for l,t in state('Интерьер').items() if st[l]!=t])
    lookup={guid(e):(p['key'],int(p['i'])) for e,p in valid()}
    lookup.update({guid(e):(k,i) for k,v in json.loads((S/'services.json').read_text()).items() for i,e in enumerate(v)})
    data={}
    for ty in ['Wall','Door','Window','Slab','Morph']:
        es=o.elements(ty)
        for batch in build10.chunks(es,65):
            for e,d,b in zip(batch,details(batch),geom(batch),strict=True):
                g=guid(e);l=ly[d['layerIndex']]
                if st[l] or not b.get('bodies'):continue
                a=np.array([list(v.values())for bb in b['bodies'] for v in bb['vertices']])*1000
                k,i=lookup.get(g,(ty,-1))
                data[g]=dict(key=k,i=i,layer=l,box=np.r_[a.min(0),a.max(0)].round(3).tolist())
        print(ty,len(data))
    write('baseline.json',data)
    print('unknown',Counter(p['layer']for p in data.values()if p['i']==-1))
    print('absent',Counter(k for g,(k,i)in lookup.items()if g not in data).most_common(20))
    return data
def scan(data,name):
    es=[element(g) for g in data]
    r=c('GetCollisions',dict(elementsGroup1=es,elementsGroup2=es,settings=dict(performSurfaceCheck=False,surfaceTolerance=.000001,volumeTolerance=.00000002)))
    pairs=sorted(set(tuple(sorted((t['elementId1']['guid'],t['elementId2']['guid'])))for t in r['collisions']))
    write(name,pairs)
    print('pairs',len(pairs))
    print(Counter(tuple(sorted((data[x]['key'],data[y]['key'])))for x,y in pairs if data[x]['key']!=data[y]['key']).most_common(90))
if __name__=='__main__':scan(get(),'before-clash.json')
