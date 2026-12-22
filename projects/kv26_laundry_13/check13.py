from layout13 import *
from shapely import box,union_all
from shapely.affinity import translate
def check():
 safe();configure()
 cur=c('GetLayers',dict(attributeIds=[dict(attributeId=a['attributeId'])for a in attr('Layer')]))['layers']
 vis={a['name']:a['isHidden'] for a in cur}
 print('visibility',[(k,t)for k,t in mode13().items()if t!=vis[k]])
 assert all(t==vis[k]for k,t in mode13().items())
 ly={v:k for k,v in prev.idx().items()}
 data={g:deepcopy(p)for g,p in orig.items()if p['key'] not in ('Laundry-upper','Laundry-plinth','Utility')}
 new=read('native13.json')
 for k,es in new.items():
    for i,e in enumerate(es):data[guid(e)]=dict(key=k,i=i)
 es=[element(g)for g,p in data.items()if p['key'].startswith('V13-') or p['key']in [*line,'Tray-cat','led-П6','guide-П6']]
 for batch in build10.chunks(es,60):
    for e,b,d in zip(batch,geom(batch),details(batch),strict=True):
        a=np.array([list(v.values())for bb in b['bodies'] for v in bb['vertices']])*1000
        assert d['details']['body']['isClosed']
        assert not vis[ly[d['layerIndex']]]
        data[guid(e)].update(layer=ly[d['layerIndex']],box=np.r_[a.min(0),a.max(0)].round(3).tolist())
 write('current.json',data)
 other=[element(g)for g in data]
 pairs=[]
 for tag,checkset in [('model',other)]:
    ret=c('GetCollisions',dict(elementsGroup1=es,elementsGroup2=checkset,settings=dict(performSurfaceCheck=False,surfaceTolerance=.000001,volumeTolerance=.00000002)))
    pairs=sorted(set(tuple(sorted((t['elementId1']['guid'],t['elementId2']['guid'])))for t in ret['collisions']))
 print('contacts',len(pairs), [[(data[g]['key'],data[g]['i'])for g in pair]for pair in pairs][:15])
 write('contacts.json',pairs)
 for k in line:
    ba=[v['box']for v in data.values()if v['key']==k]
    ring=data[guid(ids(k)[0])]['box']
    print(k,ring,np.min(ba,axis=0)[0],np.max(ba,axis=0)[3])
    assert ring[0]==xwall and abs((ring[5]+ring[2])/2-955)<.1
 print('doors',qa.sweep(data),'sockets',qa.points(data,220))
 def select(key,indices=None):
    return union_all([box(x,y,X,Y)for p in data.values()if p['key']==key and (indices is None or p['i']in indices)for x,y,z,X,Y,Z in [p['box']]])
 tray=select('Tray-cat')
 print('tray',tray.bounds)
 shifted=translate(tray,370,0)
 assert shifted.bounds[0]>5360 and shifted.bounds[2]<6060
 assert tray.bounds[3]<select('WC-suite').bounds[1] and tray.bounds[1]>5960
 for i in (0,1):
    obj=select('V13-Hamper'+str(i+1))
    for j in range(0,601,10):
        t=translate(obj,0,-j)
        assert not t.intersects(select('D3')) and not t.intersects(select('Washer'))
 for name in ('Wall','Window','Door','Slab'):
    el=room.read('before/'+name+'.json')
    assert [a['details']for e,a,g in el]==[v['details']for v in details([e for e,a,g in el])]
 print('combos',len([a for a in attr('LayerCombination')if '• 13 •' in a['name']]))
 o.lighting.test()
if __name__=='__main__':check()
