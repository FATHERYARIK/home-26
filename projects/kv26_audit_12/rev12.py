from scan12 import *
from copy import deepcopy
import walk
orig=read('baseline.json')
def ids(k,inds=None):
 return [element(g) for g,p in sorted(orig.items(),key=lambda i:i[1]['i'])if p['key']==k and (inds is None or p['i'] in inds)]
def mmove(li):
 for batch in build10.chunks(li,50):
    o.check(c('MoveElements',dict(elementsWithMoveVectors=[dict(**e,moveVector=xyz(q))for e,q in batch])))
def shape(es,func):
 arr=[]
 for e,a in zip(es,details(es),strict=True):
    d=a['details'];b=deepcopy(d['body'])
    assert d['xAxis']['x']==1 and d['yAxis']['y']==1
    for v in b['vertices']:
        pt=[(d['origin'][k]+v[k])*1000 for k in 'xyz']
        res=func(orig[guid(e)]['i'],*pt)
        for n,k in enumerate('xyz'):v[k]=round(res[n]/1000-d['origin'][k],9)
    b.pop('edgeOverrides',None);b.pop('isClosed',None)
    arr.append(dict(**e,body=b,surfaceId=d['surfaceId']))
 o.check(c('ModifyMorphs',dict(morphsWithDetails=arr)))
def table(i,x,y,z):
 if i==0:y=y+160 if y<1200 else y+20
 elif i==5:y=946 if y<1200 else 2074
 else:y+=160 if i in (1,3) else 20
 return x,y,z
def socket(i,x,y,z):
 return x,y+4500+x/308-4509.5-.08,z
def room12():
 g=qa.groups
 B,C=qa.B,qa.C
 qa.start('A12-Cabinet','P')
 # Shallow dry section, 380 wide. Top and bottom doors hinge on the bath side.
 for x in (7765,8127): B(x,7580,1,18,237,2527,142)
 B(7783,7801,1,344,16,2527,142)
 for z in (85,395,735,1080,1450,1750,2100,2508):B(7783,7580,z,344,221,18,142)
 B(7783,7620,1,344,18,84,144)
 for z,h,m,t in [(105,635,166,610),(744,1012,142,938),(1760,765,142,1840)]:
    B(7767,7560,z,376,19,h,m,3)
    B(7788,7548,t,13,12,88,152,3)
 qa.start('A12-Niche','P')
 B(8145,7580,1,780,234,559,142)
 B(8145,7580,560,780,234,265,142)
 B(8145,7580,825,780,234,24,142)
 B(8145,7580,849,35,234,358,142)
 B(8890,7580,849,35,234,358,142)
 B(8180,7795,849,710,19,358,142)
 B(8145,7580,1207,780,234,1321,142)
 for x,m,h in [(8245,149,160),(8330,142,136),(8410,156,110)]:
    C(x,7624,849,58,58,h,m)
    C(x+16,7640,849+h,26,26,16,144)
    B(x+21,7633,849+h+16,16,31,6,144,3)
 qa.start('A12-Glass','P')
 B(8190,5972,560,8,680,1430,24)
 B(8185,5960,560,18,12,1442,144)
 B(8185,5972,1990,18,687,12,144)
 B(8187,6652,560,14,7,1430,144)
 B(8185,5972,560,5,680,10,144)
 B(8198,5972,560,5,680,10,144)
 qa.start('A12-Access','P')
 # Flush service hatch outline, hardware to be sized to the actual bath.
 for z in (111,462):B(8168,6045,z,2,435,3,144)
 for y in (6045,6477):B(8168,y,114,2,3,348,144)
 return {k:v for k,v in g.items() if k.startswith('A12-')}
def modes12():
 # keep prior combinations intact and add dedicated sets for this copy
 for i,(name,(m,on)) in enumerate(list(modes.items())):
    cfg=state(name)
    cfg[prev.lv['W']]=True
    cfg[prev.lv['V']]=True
    yield name,cfg
def save_modes():
 current=c("GetLayers",dict(attributeIds=[dict(attributeId=a["attributeId"])for a in attr('Layer')]))['layers']
 sets=[]
 for name,s in modes12():
    ls=[dict({k:a[k]for k in ['attributeId','isLocked','isWireframe','intersectionGroupNr']},isHidden=s.get(a['name'],a['isHidden']))for a in current]
    sets.append(dict(name='КВ26 • 12 • '+name,layers=ls))
 r=c('CreateLayerCombinations',dict(layerCombinationDataArray=sets,overwriteExisting=True))
 assert len(r['attributeIds'])==len(sets)
def select12(mode='Интерьер'):
 s=dict(modes12())[mode]
 for hide in (True,False):o.switch([l for l,t in s.items()if t==hide],hide)
@contextmanager
def pen():
 safe()
 c('ChangeWindow',dict(windowType='FloorPlan'))
 old=c('GetSuspendGroupsMode')['suspendGroups']
 try:
    c('SetSuspendGroupsMode',dict(suspendGroups=True))
    yield
 finally:
    c('SetSuspendGroupsMode',dict(suspendGroups=old))
def build():
 assert not (R/'started').exists()
 (R/'started').touch()
 with pen():
    o.switch([prev.lv['X']],False)
    prev.assign([(e,'X')for e in ids('bath-niche-storage')])
    shape(ids('dining'),table)
    shape(ids('B07'),socket)
    li=[]
    for k,v,inds in [('dining-chair-north',(0,200,0),None),('dining-chair-south',(0,230,0),None),('kettle',(317,1120,0),None),('cat-water',(210,0,0),None),('Cat-pads',(210,0,0),[0,1])]:
        li.extend((e,v)for e in ids(k,inds))
    mmove(li)
    print('Moved',len(li))
    targets=room12()
    parts12={}
    for k,ps in targets.items():
        es=c('CreateMorphs',dict(morphsData=[build10.payload(p) for p in ps]))['elements']
        assert all('elementId'in e for e in es)
        parts12[k]=es
        write('new12.json',parts12)
    build10.move_layer([(k,e) for k,es in parts12.items()for e in es])
    print(str(c('CreateGroups',dict(elementGroups=[dict(elements=v)for v in parts12.values()])))[:100])
    select12();save_modes()
 print(c('SaveProject'))
def scenes():
 walk.cams.update({'niche':((7590,6090,1410),(8000,7680,1290),88),'shower':((7000,7080,1550),(8630,6500,1260),84),'aisle':((9780,4020,1440),(9570,610,1000),77),'wet':((8970,2470,1510),(10970,2010,1060),78),'hall2':((10240,5360,1470),(6840,5080,950),85)})
if __name__=='__main__':
 build()
 scenes()
 walk.take(R,['niche','shower','aisle','wet','hall2'])
 print(c('SaveProject'))

