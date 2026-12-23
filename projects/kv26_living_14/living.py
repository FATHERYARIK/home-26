import bridge
from layout13 import *
import walk, numpy as np
views={'hall14':((7640,5640,1370),(7640,4170,1270),83),'angle14':((9250,5210,1450),(7610,4350,1330),90),'sofa14':((9300,1220,1350),(8140,3580,1150),82),'pass14':((9700,2150,1550),(9800,5000,1890),75),'charge14':((8370,2560,1180),(7470,3900,860),55)}
walk.cams.update(views)
def shots(dest,keys=views):
 safe()
 (R/dest).mkdir(exist_ok=True)
 c('ChangeWindow',dict(windowType='3DModel'));set13()
 walk.take(R/dest,keys)
def bounds(es):
 for e,bb in zip(es,geom(es)):
    a=np.array([list(v.values())for b in bb['bodies']for v in b['vertices']])*1000
    print(guid(e)[:5],np.round(np.r_[a.min(0),a.max(0)],2) if a.size else None)
def walls():
 e=room.read('before/Door.json')[7][0]
 d=details([e])[0]
 assert d['id']=='П3' and d['details']['ownerElementId']==ids('Wall',[7])[0]['elementId']
 o.check(c('DeleteElements',dict(elements=[e])))
 o.check(c('ModifyWalls',dict(wallsWithDetails=[dict(**ids('Wall',[7])[0],begCoordinate=dict(x=10.55,y=4.29)),dict(**ids('Wall',[28])[0],begCoordinate=dict(x=8.045,y=4.29))])))
 d=details(ids('Wall',[28]))[0]['details']
 e=c('CreateWalls',dict(wallsData=[dict(begCoordinate=dict(x=7.24,y=4.015),endCoordinate=dict(x=8.045,y=4.015),thickness=.075,structureType='Basic',buildingMaterialId=d['buildingMaterialId'],referenceLineLocation='Outside',height=2.6,floorIndex=0,zCoordinate=0)]))['elements'][0]
 write('partition.json',e)
 o.check(c('SetDetailsOfElements',dict(elementsWithDetails=[dict(**e,details=dict(layerIndex=2))])))
 o.check(c('ModifyWalls',dict(wallsWithDetails=[dict(**e,**{k:d[k] for k in ('referenceMaterial','oppositeMaterial','sideMaterial')})])))
 bounds([e]+ids('Wall',[7,17,28]))
def cut(p,hall):
 return (p.union(box(7240,4090,8045,4365)) if hall else p.difference(box(7200,4015,8045,4300)).union(box(9850,4290,10550,4365))).simplify(.001)
def morph(e,p,q):
 t=details([e])[0]['details']
 assert np.allclose([t['origin'][i]*1000 for i in 'xyz'],q[:3])
 b=prev.body(sh.orient_polygons(p),q)
 for f in b['polygons']:f.update(surfaceId=t['surfaceId'])
 o.check(c('ModifyMorphs',dict(morphsWithDetails=[dict(**e,body=b,surfaceId=t['surfaceId'])])))
def ceiling():
 for k in ['fabric-26-33','fabric-26-32']:
    d=prev.groups[k][0];p=cut(d['poly'],k.endswith('32'))
    print(k,round(p.area-d['poly'].area))
    morph(ids(k)[0],p,d['q'])
 for e in ids('quartz',[87,97]):
    x,y,z,X,Y,Z=orig[guid(e)]['box']
    morph(e,box(x,y,X,4015),[x,y,z,X-x,4015-y,Z-z])
def zones():
 from ac import AC
 ac=AC()
 o.switch(['Элементы Модели - Зоны'],False)
 es=o.elements('Zone');old=[];rows=[]
 for e,a in zip(es,details(es)):
    d=a['details'];n=d['numberStr']
    if n not in ('26-32','26-33'):continue
    assert a['layerIndex']==36 and not d['holes'] and d['isManual']
    old.append(e)
    p=sh.Polygon([(r['x']*1000,r['y']*1000) for r in d['polygonOutline']])
    s=cut(p,n=='26-32')
    print(n,p.area,s.area)
    rows.append(dict(**{k:d[k] for k in ('name','numberStr','categoryAttributeId','stampPosition')},floorIndex=0,geometry=dict(polygonCoordinates=[dict(x=x/1000,y=y/1000)for x,y in sh.orient_polygons(s).exterior.coords])))
 assert len(old)==2
 new=c('CreateZones',dict(zonesData=rows))['elements']
 assert len(new)==2 and all('elementId' in e for e in new),new
 write('zones.json',new)
 o.check(c('SetDetailsOfElements',dict(elementsWithDetails=[dict(**e,details=dict(layerIndex=36))for e in new])))
 prop=ac.api('GetPropertyIds',dict(properties=[dict(type='BuiltIn',nonLocalizedName='General_Height')]))['properties'][0]['propertyId']
 ac.api('SetPropertyValuesOfElements',dict(elementPropertyValues=[dict(**e,propertyId=prop,propertyValue=dict(type='length',status='normal',value=2.6))for e in new]))
 bb=c('Get3DBoundingBoxes',dict(elements=new))['boundingBoxes3D']
 mmove([(e,(0,0,-r['boundingBox3D']['zMin']*1000))for e,r in zip(new,bb)if abs(r['boundingBox3D']['zMin'])>1e-6])
 print(c('Get3DBoundingBoxes',dict(elements=new)))
 o.check(c('DeleteElements',dict(elements=old)))
 c('UpdateZones',{})
level=[1050,1460,1880,2280]
def lighting14():
 for j,z in enumerate(level):
    q=deepcopy(next(i for i in o.lights if i['code']=='П6'))
    q.pop('elementId',None)
    q.update(code='П8',title='Витрина в прихожей',room='26-32',origin=[7642.5,4325,z-8],rect=[7290,4319,z-6,705,12,3],length=705,kelvin=2700,flux_per_m=240,rated_lm=169.2,scenes=[35,55,22,0,18,22,0,0])
    q['params'].update(c4dDetAreaX=.705,c4dDetAreaY=.012,gs_color_green=.75,gs_color_blue=.48)
    o.lighting.set_level(q,1)
    o.lights.append(q)
lighting14()
hall={'H11':(8950,955),'H12':(8200,400),'H13':(8600,1450),'H14':(8200,955)}
power={'K22':7410,'K23':8980}
def relocate():
 o.switch([prev.lv['X']],False)
 prev.assign([(e,'X')for k in ('hall-niche-library','hall-bench','Entry-tray')for e in ids(k)]+[(e,'X')for e in ids('Entry-bases',[3,4])])
 steps=[]
 for k,(x,z) in hall.items():
    a,b,h,A,B,H=orig[guid(ids(k)[0])]['box']
    steps.extend((e,(x-(a+A)/2,0,z-(h+H)/2)) for e in ids(k))
 mmove(steps)
def addpower():
 blocks={}
 for k,x in power.items():
    p={**next(q for q in desk.v.base.ps if q['code']=='K21'),'code':k,'x':x,'y':3965,'h':955,'n':'S','mods':'pu','w':157}
    desk.v.el.block(p)
    es=c('CreateMorphs',dict(morphsData=[prev.n.solid(a) for a in desk.v.el.shapes[k]]))['elements']
    assert all('elementId'in e for e in es)
    blocks[k]=es
    write('power14.json',blocks)
    i=prev.idx()[desk.v.el.layerset['P']]
    o.check(c('SetDetailsOfElements',dict(elementsWithDetails=[dict(**e,details=dict(layerIndex=i))for e in es])))
    bounds(es[:1])
 print(c('CreateGroups',dict(elementGroups=[dict(elements=v) for v in blocks.values()])))
def marks():
 points=desk.v.base.ps
 book=read('../kv26_electrical_06/labels.json')
 z=desk.v.el.layerset['Z'];i=prev.idx()[z]
 o.switch([z,prev.lv['X']],False)
 old=[];texts=[];lines=[]
 for j,p in enumerate(points):
    if p['code'] in ('H12','H13','H14'):old.extend([book[j],book[j+len(points)]])
 assert all(d['layerIndex']==i for d in details(old))
 prev.assign([(e,'X')for e in old])
 for k,x,y,u,v in [('H12',8200,4365,7820,4740),('H14',8200,4365,8180,4950),('H13',8600,4365,8580,4740),('K22',7410,3965,7680,3520),('K23',8980,3965,8710,3520)]:
    lines.append(dict(begCoordinate=dict(x=x/1000,y=y/1000),endCoordinate=dict(x=(u+.21*(x-u))/1000,y=(v+.21*(y-v))/1000),floorInd=0,layerIndex=i))
    texts.append(dict(coordinate=xyz([u,v,0]),text=k,style=dict(height=1.12,fontName='Arial',anchor='MiddleMiddle',penIndex=1),floorIndex=0,layerIndex=i))
 res=c('CreateLineElements',dict(linesData=lines))['elements']+c('CreateTexts',dict(textsData=texts))['elements']
 assert len(res)==10 and all('elementId'in e for e in res)
 write('labels14.json',res)
def furniture():
 B,C=qa.B,qa.C
 def start(k,l='M'):qa.start('V14-'+k,l)
 def turn(x,y,z,profile,m):
    angles=np.arange(32)*np.pi/16
    a=[]
    qa.atelier.mesh(a,[[[x+r*np.cos(t),y+r*np.sin(t),z+h] for t in angles]for h,r in profile],m)
    qa.groups[qa.start.__globals__['name']].append(dict(q=a[0]['q'],rings=a[0]['rings'],m=m))
 start('Sofa')
 # Independent lining. Thin front with void for wiring behind both outlets.
 B(7240,3965,.8,1925,12,1109.2,162)
 B(7240,3977,.8,18,38,1109.2,162)
 B(9147,3977,.8,18,38,1109.2,162)
 B(7240,3965,1110,1925,50,5,143)
 B(7240,3965,1115,1925,50,16,163)
 start('Case')
 B(7240,4090,.8,805,275,79.2,144)
 B(7240,4090,80,20,275,2440,162)
 B(8025,4090,80,20,275,2440,162)
 B(7260,4099,80,765,12,2440,164)
 B(7260,4111,80,765,233,18,163)
 B(7260,4111,378,765,220,18,163)
 B(7260,4111,650,765,254,20,163)
 for x in (7262,7644):B(x,4345,82,379,19,565,142,1)
 for z in level:B(7260,4111,z,765,254,22,163)
 B(7260,4111,2498,765,254,22,163)
 B(7261,4345,2304,763,19,192,162)
 B(7240,4290,2520,805,75,20,162)
 start('Light','J')
 for z in level:
    B(7290,4319,z-3,705,12,3,143)
    B(7290,4319,z-6,705,12,3,161)
    B(7260,4357,z-9,765,8,9,163)
 def books(x,z,num,seed):
    for i in range(num):
        j=(i+seed)%8
        w=[30,42,34,34,24,44,32,29][j];h=[245,291,268,268,232,270,248,218][j]
        m=[149,157,155,155,150,156,158,145][j];y=4320-j%3*5
        B(x,y-185,z,w,185,h,m,2)
        B(x+3,y,z+h-46,w-6,1.5,4,152)
        B(x+5,y,z+24,w-10,1.5,10,152 if m in (155,149,156)else 143)
        x+=w+2
 start('Books','D')
 books(7290,670,8,0);books(7738,1072,7,4);books(7290,1902,6,2)
 for a,x,z in ((0,7660,670),(1,7600,1902)):
    for j,m in enumerate([155,150,156] if a else [149,157,155]):
        B(x+j*14,4125+j*3,z+j*38,302-j*13,195,38,m,3)
 start('Awards','D')
 x=7795
 B(x-75,4150,1482,150,142,57,155,5)
 B(x-55,4292,1492,110,2,35,152)
 turn(x,4221,1539,[(0,56),(12,56),(22,32),(37,19),(96,12),(116,32),(129,56),(158,78),(210,86),(215,89),(220,89),(221,79),(203,76),(156,69),(136,48),(128,28)],152)
 for sgn in [-1,1]:
    points=[(x+sgn*a,4221,1539+b)for a,b in [(79,194),(119,203),(125,178),(105,143),(49,124)]]
    for a,b in zip(points,points[1:]):qa.rail(a,b,5,152)
 B(7380,4170,1482,171,114,32,143,4)
 C(7392,4210,1514,146,21,181,160,'y')
 C(7424,4231,1575,82,5,82,152,'y')
 start('Objects','D')
 turn(7470,4217,1072,[(0,48),(18,75),(75,95),(114,93),(160,71),(184,38),(241,30),(241.5,24),(189,31),(168,54)],176)
 turn(7830,4230,784,[(0,43),(8,48),(23,82),(53,95),(56,92),(39,74),(14,46)],152)
 start('Niche-floor','Q')
 B(7240,4090,.1,805,275,.7,167)
 return {k:v for k,v in qa.groups.items()if k.startswith('V14-')}
def install():
 li=furniture();idx=prev.idx();blocks=defaultdict(list,read('native14.json') if (R/'native14.json').exists()else {})
 for batch in build10.chunks([(k,p)for k,ps in li.items()for p in ps[len(blocks[k]):]],28):
    es=c('CreateMorphs',dict(morphsData=[build10.payload(p)for k,p in batch]))['elements']
    assert all('elementId'in e for e in es),es
    for (k,p),e in zip(batch,es,strict=True):blocks[k].append(e)
    write('native14.json',blocks)
    o.check(c('SetDetailsOfElements',dict(elementsWithDetails=[dict(**e,details=dict(layerIndex=idx[prev.n.layers[qa.layer[k]]]))for (k,p),e in zip(batch,es)])))
 print({k:len(v) for k,v in blocks.items()})
 print(str(c('CreateGroups',dict(elementGroups=[dict(elements=v) for v in blocks.values() if len(v)>1])))[:110])
def lightbuild():
 assert o.lighting.schedule()[:55]==[{k:v for k,v in d.items()if k!='elementId'} for d in read('lights.json')[:55]]
 o.lighting.generate()
 o.lighting.test()
def dim14():
 ls=['Размеры - Общий','2D Черчение - Узловые Точки']
 o.switch(ls,False)
 es=o.elements('Dimension');ds=c('GetDimensionData',dict(elements=es))['dimensionsData']
 old=next(d for d in ds if any(abs(p['coordinate']['x']-9.85)<.0001 and abs(p['coordinate']['y']-4.29)<.0001 for p in d['witnessPoints']))
 assert len(old['witnessPoints'])==5
 pts=[(7.24,4.015),(8.045,4.015),(9.165,4.015),(10.55,4.29),(7.24,4.09),(7.24,4.365)]
 hs=c('CreateHotspots',dict(hotspotsData=[dict(position=dict(x=x,y=y),floorInd=0,layerIndex=16)for x,y in pts]))['elements']
 data=[dict(referencePoint=dict(x=7.24,y=3.755),direction=dict(x=1,y=0),floorIndex=0,witnessPoints=hs[:4]),dict(referencePoint=dict(x=7.55,y=4.09),direction=dict(x=0,y=1),floorIndex=0,witnessPoints=hs[4:])]
 new=c('CreateAssociativeDimensions',dict(dimensionsData=data))['elements']
 print(new)
 o.check(c('SetDetailsOfElements',dict(elementsWithDetails=[dict(**e,details=dict(layerIndex=55))for e in new])))
 dims=c('GetDimensionData',dict(elements=new))['dimensionsData']
 assert [[round(p['dimensionValue']*1000)for p in d['witnessPoints'][1:]]for d in dims]==[[805,1120,1385],[275]]
 write('dimensions.json',new)
 o.check(c('DeleteElements',dict(elements=[dict(elementId=old['elementId'])])))
 o.switch([ls[1]],True)
def extra():
 li=furniture()
 parts=read('native14.json')
 todo=[li['V14-Awards'][2],*li['V14-Objects']]
 es=c('CreateMorphs',dict(morphsData=[build10.payload(p)for p in todo]))['elements']
 print(es)
 assert all('elementId'in e for e in es)
 parts['V14-Awards'].insert(2,es[0]);parts['V14-Objects']=es[1:]
 write('native14.json',parts)
 o.check(c('SetDetailsOfElements',dict(elementsWithDetails=[dict(**e,details=dict(layerIndex=prev.idx()[prev.n.layers['D']]))for e in es])))
def combos14():
 current=c("GetLayers",dict(attributeIds=[dict(attributeId=a['attributeId'])for a in attr('Layer')]))['layers']
 sets=[]
 for name in [*modes,'Шкаф внутри']:
    s=mode13(name)
    ls=[dict({k:a[k]for k in ['attributeId','isLocked','isWireframe','intersectionGroupNr']},isHidden=s.get(a['name'],a['isHidden']))for a in current]
    sets.append(dict(name='КВ26 • 14 • '+name,layers=ls))
 r=c('CreateLayerCombinations',dict(layerCombinationDataArray=sets,overwriteExisting=True))
 assert len(r['attributeIds'])==len(sets)
walk.cams.update({'front14':((7670,5740,1310),(7640,4180,1280),94),'wide14':((9450,1250,1340),(8790,3950,1240),83),'right14':((8280,2620,1260),(8890,3930,870),53),'entry14':((10070,5200,1430),(7860,4340,1180),72)})
