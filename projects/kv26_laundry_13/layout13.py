import bridge
from verify12 import *
from shapely import box
from shapely.affinity import rotate
from copy import deepcopy
layers['U13']='КВ26 • 13 • Шкаф и корзины'
layers['F13']='КВ26 • 13 • Дверцы постирочной'
layers['B13']='КВ26 • 13 • Лоток в уборной'
# All dimensions in mm. One common horizontal centre line for the five sockets.
line={'C01':4920,'C06':5026.5,'C02':5369,'C03':5475.5,'C04':5649.5,'C05':5720.5}
xwall=3285.082
height=955
def configure():
 for p in desk.v.base.ps:
    if p['code'] in line:p.update(x=xwall,y=line[p['code']],h=height,n='E')
def light():
 for p in o.lights:
    if p['code']=='П6' and p['origin'][0]<4000:
        p['origin']=[4300,5961,77]
        p['rect']=[4045,5954,79,510,14,3]
light()
def mode13(name='Интерьер'):
 base='Интерьер'if name in ['Шкаф внутри','Техника и розетки','Без корзин']else name
 s=dict(modes12())[base]
 on=base in ['Интерьер','Коллектор','Сервис 3D','Каркас','Все марки Э06']
 s.update({layers['B13']:not on,layers['F13']:not on or name in ('Шкаф внутри','Без корзин'),layers['U13']:not on})
 return s
def set13(name='Интерьер'):
 s=mode13(name)
 for hide in [True,False]:o.switch([l for l,t in s.items()if t==hide],hide)
def combos13():
 current=c("GetLayers",dict(attributeIds=[dict(attributeId=a['attributeId'])for a in attr('Layer')]))['layers']
 sets=[]
 for name in [*modes,'Шкаф внутри']:
    s=mode13(name)
    ls=[dict({k:a[k]for k in ['attributeId','isLocked','isWireframe','intersectionGroupNr']},isHidden=s.get(a['name'],a['isHidden']))for a in current]
    sets.append(dict(name='КВ26 • 13 • '+name,layers=ls))
 r=c('CreateLayerCombinations',dict(layerCombinationDataArray=sets,overwriteExisting=True))
 assert len(r['attributeIds'])==len(sets)
def cabinet():
 B,C,P=qa.B,qa.C,qa.P
 def begin(k,ly='U13'):qa.start('V13-'+k,ly)
 begin('Tall')
 # Two 690 mm bays, scribed side fillers, shared divider
 B(3955,5940,.8,20,680,2509.2,166)
 B(4625,5940,.8,20,680,2509.2,166)
 B(4645,5940,.8,20,55,2509.2,142)
 B(3975,6602,100,650,18,2410,166)
 B(3975,5990,.8,650,18,91.2,143)
 B(3975,5940,92,650,662,20,167)
 for z in [662,1010,1380,1780,2135,2490]:
    B(3975,5940 if z in (1780,2490)else 5960,z,650,662 if z in (1780,2490)else 642,20,167)
 # Night guide is now fixed under the toe kick rather than across the washer.
 B(4037,5944,82,526,35,10,144)
 begin('Bridge')
 B(3295,5940,1780,660,674,20,167)
 B(3295,5940,1800,18,674,690,166)
 B(3937,5940,1800,18,674,690,166)
 B(3313,6596,1800,624,18,690,166)
 B(3313,5960,2135,624,636,20,167)
 B(3295,5940,2490,660,674,20,167)
 B(3285.2,5940,1780,9.8,45,730,166)
 B(3285.2,5920,2510,1379.8,55,30,166)
 begin('Tall-doors','F13')
 for x,x2,u in [(3957,4298,4259),(4302,4643,4329)]:
    B(x,5919,100,x2-x,19,1678,142,2)
    for z in (853,1093):B(u,5892,z,12,27,12,143,2)
    B(u,5882,853,12,10,252,143,3)
 begin('Upper-doors','F13')
 for x,x2 in ((3297,3623),(3627,3953),(3957,4298),(4302,4643)):
    B(x,5919,1782,x2-x,19,724,166,2)
 # removable light and dark linen bins, opening to the front, separate service compartment
 for i,x in enumerate([4108,4360]):
    begin('Hamper'+str(i+1))
    m=150 if i==0 else 149
    y=5990
    g=qa.ring(x,y,230,430,16)
    inner=qa.ring(x+8,y+8,214,414,8)
    P(g,112,10,m)
    P(g-inner,122,405,m)
    P(qa.ring(x-3,y-3,236,436,19)-inner,527,13,143)
    B(x+59,y-7,430,112,7,42,143,3)
    B(x+65,y-10,436,100,3,30,166,2)
 # folded linen above baskets, removeable storage boxes
 begin('Linen')
 for i,x in enumerate((4010,4315)):
    for j in range(3):
        qa.soft(x,6030,682+60*j,270,380,60,150 if i==0 else 149)
 for z in [1030,1400]:
    for x in (4005,4315):
        B(x,6030,z,280,390,206,150,8)
        B(x+94,6027,z+110,92,3,32,143,1)
        B(x+102,6025,z+115,76,2,22,142,1)
 for z in (1800,2155):
    for x in (3335,3640,4005,4315):
        B(x,6050,z,270,390,210,150,8)
        B(x+91,6045,z+137,88,5,26,143,2)
 begin('Tray-base','B13')
 # thin mat, no step across the door
 P(qa.ring(5126,5984,414,540,44),.8,3,149)
 return {k:v for k,v in qa.groups.items()if k.startswith('V13-')}
def changes():
 # Trim adjacent faceplates to the shared 71 mm equipment pitch.
 for k in line:
    isfirst=k in ['C01','C02','C04']
    q=orig[guid(ids(k)[0])]['box']
    def trim(i,x,y,z):
        if isfirst and abs(y-q[4])<.01:y-=7.7
        elif not isfirst and abs(y-q[1])<.01:y+=7.7
        return x,y,z
    shape(ids(k,[0]),trim)
 steps=[]
 for k,y in line.items():
    v=orig[guid(ids(k)[0])]['box']
    dy=y-(v[1]+v[4])/2
    dz=height-(v[2]+v[5])/2
    for e in ids(k):
        a=orig[guid(e)]['box']
        dx=(xwall+4665-a[0]-a[3]) if k in ('C03','C06')else 0
        steps.append((e,(dx,dy,dz)))
 for e in ids('Tray-cat'):steps.append((e,(1033,4,3)))
 # Recess the night light within the plinth and move its native lamp with the profile.
 for k in ('led-П6','guide-П6'):steps.extend((e,(645,71,-140))for e in ids(k))
 lit=read('lights.json')
 a=next(v for v in lit if v['code']=='П6')
 steps.append((dict(elementId=a['elementId']),(645,71,-140)))
 mmove(steps)
 a.update(origin=[4300,5961,77],rect=[4045,5954,79,510,14,3])
 write('lights.json',lit)
def label13():
 allp=desk.v.base.ps
 book=read('../kv26_electrical_06/labels.json')
 dest={'C01':(2780,4840),'C06':(2780,5070),'C02':(2780,5330),'C03':(2780,5560),'C04':(2780,5790),'C05':(2780,6020)}
 z=desk.v.el.layerset['Z'];i=prev.idx()[z]
 o.switch([z],False)
 old=[];texts=[];lines=[]
 for j,p in enumerate(allp):
    if p['code'] not in line:continue
    k=p['code']
    old.extend([book[j],book[j+len(allp)]])
    u,v=dest[k];y=line[k]
    t=112/(xwall-u)
    lines.append(dict(begCoordinate=dict(x=xwall/1000,y=y/1000),endCoordinate=dict(x=(u+112)/1000,y=(v+(y-v)*t)/1000),floorInd=0,layerIndex=i))
    texts.append(dict(coordinate=xyz([u,v,0]),text=k,style=dict(height=1.12,fontName='Arial',anchor='MiddleMiddle',penIndex=1),floorIndex=0,layerIndex=i))
 assert all(d['layerIndex']==i for d in details(old))
 prev.assign([(e,'X') for e in old])
 res=c('CreateLineElements',dict(linesData=lines))['elements']+c('CreateTexts',dict(textsData=texts))['elements']
 assert len(res)==12 and all('elementId'in e for e in res)
 write('labels13.json',res)
def build():
 safe()
 assert not (R/'started').exists()
 (R/'started').touch()
 c('ChangeWindow',dict(windowType='FloorPlan'))
 c('CreateLayers',dict(layerDataArray=[dict(name=layers[k],isHidden=False,intersectionGroupNr=0) for k in ('F13','U13','B13')],overwriteExisting=True))
 with pen():
    set13()
    o.switch([prev.lv['X']],False)
    prev.assign([(e,'X')for k in ('Utility','Laundry-upper','Laundry-plinth')for e in ids(k)])
    changes()
    print('Positions updated')
    label13()
    print('labels done')
    li=cabinet();idx=prev.idx();blocks=defaultdict(list)
    for batch in build10.chunks([(k,p)for k,ps in li.items()for p in ps],30):
        es=c('CreateMorphs',dict(morphsData=[build10.payload(p)for k,p in batch]))['elements']
        assert all('elementId'in e for e in es),es
        for (k,p),e in zip(batch,es,strict=True):blocks[k].append(e)
        write('native13.json',blocks)
        o.check(c('SetDetailsOfElements',dict(elementsWithDetails=[dict(**e,details=dict(layerIndex=idx[layers[qa.layer[k]]]))for (k,p),e in zip(batch,es)])))
    o.check(c('SetDetailsOfElements',dict(elementsWithDetails=[dict(**e,details=dict(layerIndex=idx[layers['B13']]))for e in ids('Tray-cat')])))
    print(str(c('CreateGroups',dict(elementGroups=[dict(elements=v) for v in blocks.values() if len(v)>1])))[:100])
    set13();combos13()
 print(c('SaveProject'))
if __name__=='__main__':build()

