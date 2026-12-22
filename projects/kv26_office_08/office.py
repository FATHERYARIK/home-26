from desk import *
import apply07 as prev
from native import c,attr,idx,check,guard,switch,elements,xyz
import lighting
import views
views.HERE=here
lighting.mapfile=here/'lights.json'
def schedule():
    return [{k:a for k,a in row.items() if k!='elementId'} for row in lights]
lighting.schedule=schedule
def layer(k):
    return prev.n.layers['J' if k in ['bar','led-Р9']else 'M']
file=here/'native.json'
def lamp_y():
    elems=v.lib['office-lamp']+v.lib['led-Р8']
    ds=c('GetDetailsOfElements',{'elements':elems})['detailsOfElements']
    return [round((d['details']['origin']['y']+min(p['y']for p in d['details']['body']['vertices']))*1000,2) for d in ds]
def adjust():
    guard()
    before=lamp_y()
    assert before==[199,266,161,183,269],before
    on=c('GetSuspendGroupsMode')['suspendGroups']
    try:
        c('SetSuspendGroupsMode',{'suspendGroups':True})
        es=v.lib['office-lamp']+v.lib['led-Р8']+[dict(elementId=r8['elementId'])]
        check(c('MoveElements',{'elementsWithMoveVectors':[dict(**e,moveVector=xyz([0,dy,0])) for e in es]}))
    finally:c('SetSuspendGroupsMode',{'suspendGroups':on})
    assert lamp_y()==[y+dy for y in before],lamp_y()
    lighting.mapfile.write_text(json.dumps(lights,ensure_ascii=False,indent=1))
    lighting.test()
    print(c("SaveProject"))
def setup():
    guard()
    assert not file.exists()
    adjust()
    assert not intersections()
    c('ChangeWindow',{'windowType':'FloorPlan'})
    prev.select('Интерьер')
    switch([prev.lv['X'],v.el.layerset['Z']],False)
    on=c('GetSuspendGroupsMode')['suspendGroups']
    try:
        c('SetSuspendGroupsMode',{'suspendGroups':True})
        prev.assign([(e,'X') for e in old])
    finally:c('SetSuspendGroupsMode',{'suspendGroups':on})
    labels=json.loads((v.old/'labels.json').read_text())
    i=[p['code'] for p in v.base.ps].index('O07')
    start=labels[i];end=labels[i+len(v.base.ps)]
    assert c('GetDetailsOfElements',{'elements':[start]})['detailsOfElements'][0]['details']['begCoordinate']['y']==1.37
    # Replace leader and label to keep the new mark legible above the relocated switches.
    li=idx()[v.el.layerset['Z']]
    ann=c('CreateLineElements',{'linesData':[dict(begCoordinate=dict(x=5.138,y=.328),endCoordinate=dict(x=5.46,y=.15),floorInd=0,layerIndex=li)]})['elements']
    ann+=c('CreateTexts',{'textsData':[dict(coordinate=dict(x=5.57,y=.09,z=0),text='O07',style=dict(height=1.12,anchor='MiddleMiddle',fontName='Arial',penIndex=1),floorIndex=0,layerIndex=li)]})['elements']
    assert len(ann)==2 and all('elementId'in e for e in ann)
    (here/'marks.json').write_text(json.dumps(ann))
    check(c('SetDetailsOfElements',{'elementsWithDetails':[dict(**e,details=dict(layerIndex=idx()[prev.lv['X']])) for e in (start,end)]}))
    # Select the complete switch group once when grouping is active.
    keys=native['O07'] if on else native['O07'][:1]
    check(c('MoveElements',{'elementsWithMoveVectors':[dict(**e,moveVector=xyz(shift)) for e in keys]}))
    item=lamp
    original=next(a for a in v.lights if a['code']=='Р9')
    check(c('MoveElements',{'elementsWithMoveVectors':[dict(elementId=item['elementId'],moveVector=xyz([a-b for a,b in zip(item['origin'],original['origin'])]))]}))
    check(c('SetGDLParametersOfElements',{'elementsWithGDLParameters':[dict(elementId=item['elementId'],gdlParameters=[dict(name=k,value=item['params'][k])for k in ['c4dDetAreaX','c4dDetAreaY','photoIntensityLumen']])]}))
    lighting.mapfile.write_text(json.dumps(lights,ensure_ascii=False,indent=1))
    lighting.test()
    print('Lights updated')
def build():
    guard()
    assert not file.exists()
    ids=idx()
    data=[(k,prev.payload(p))for k,g in parts.items()for p in g]
    gs=defaultdict(list)
    for j in range(0,len(data),30):
        batch=data[j:j+30]
        es=c('CreateMorphs',{'morphsData':[p for k,p in batch]})['elements']
        for e,(k,p) in zip(es,batch,strict=True):
            if 'elementId'in e:gs[k].append(e)
        file.write_text(json.dumps(gs,indent=1,ensure_ascii=False))
        assert all('elementId'in e for e in es),es
        check(c('SetDetailsOfElements',{'elementsWithDetails':[dict(**e,details={'layerIndex':ids[layer(k)]})for e,(k,p)in zip(es,batch)]}))
        print('Built',j+len(batch))
    print(str(c('CreateGroups',{'elementGroups':[{'elements':g} for g in gs.values()if len(g)>1]}))[:105])
    prev.select('Интерьер')
    print(c('SaveProject'))
def verify():
    guard()
    assert not intersections()
    assert lamp_y()==[136,203,98,120,206]
    ids=idx()
    gs=json.loads(file.read_text())
    rows=[(e,p,layer(k)) for k,g in parts.items()for e,p in zip(gs[k],g,strict=True)]
    rows.extend((e,p,v.el.layerset['S']) for e,p in zip(native['O07'],v.el.shapes['O07'],strict=True))
    for j in range(0,len(rows),32):
        batch=rows[j:j+32]
        details=c('GetDetailsOfElements',{'elements':[e for e,p,l in batch]})['detailsOfElements']
        for a,(e,p,l)in zip(details,batch,strict=True):
            d=a['details'];assert d['body'].get('isClosed',True)
            assert a['layerIndex']==ids[l]
            for i,axis in enumerate('xyz'):
                vs=[t[axis]for t in d['body']['vertices']]
                off=shift[i] if l==v.el.layerset['S'] else 0
                assert abs((min(vs)+d['origin'][axis])*1000-p['q'][i]-off)<.15,(p,off,d['origin'])
                assert abs((max(vs)-min(vs))*1000-p['q'][i+3])<.15
    for i in range(0,len(old),25):
        assert all(d['layerIndex']==ids[prev.lv['X']]for d in c('GetDetailsOfElements',{'elements':old[i:i+25]})['detailsOfElements'])
    lighting.test()
    print('Verified',len(rows))
def shots():
    c('ChangeWindow',{'windowType':'3DModel'})
    prev.select('Интерьер')
    for k,look,eye,fov in [('from_chair',(5.36,.948,1.088),(6.145,.812,1.20),73),
        ('fit',(5.429,.946,.80),(5.978,.92,1.728),75),
        ('side',(5.35,.96,1.1),(6.65,1.98,1.395),69),
        ('front',(5.34,.896,1.180),(6.966,1.026,1.244),61)]:
        views.projection(k,look,eye,fov)
    print(c("SaveProject"))
if __name__=='__main__':
    if '--add' in sys.argv:setup();build()
    verify()
    shots()

