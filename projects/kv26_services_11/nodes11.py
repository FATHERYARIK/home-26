from bridge import *
from collections import defaultdict
from contextlib import contextmanager
layers={k:"КВ26 • 11 • "+n for k,n in zip('DRWEVFX',['Сифоны и сервисная панель','Проверка габаритов 3D','Вода и стоки','Питание и связь','Воздух и котёл','Зоны тёплого пола','Обмер на месте'])}
modes={'Интерьер':('Интерьер','D'),'Вода и стоки':('План с марками','DW'),'Тепло':('План с марками','DF'),'Воздух и котёл':('План с марками','DV'),'Осмотр':('План с марками','DX'),'Питание и связь':('План с марками','DE'),'Все марки Э06':('План с марками','D'),'Сервис 3D':('Обслуживание котла','DR'),'Коллектор':('Доступ к коллектору','DR'),'Каркас':('Каркас без полотна','D')}
layers['L']='КВ26 • 11 • Контроль протечек'
modes['Протечки']=('План с марками','DL')
def state(mode):
    name,on=modes[mode]
    s=prev.state(name)
    if on not in ['D','DR']:
        s.update({l:True for l in desk.v.el.layerset.values()})
        for k in 'DKMPZBFURYL':s[prev.n.layers[k]]=True
        for l in prev.lv.values():s[l]=True
    return {**s,**{l:k not in on for k,l in layers.items()}}
def use(mode):
    s=state(mode)
    for h in [True,False]:o.switch([l for l,t in s.items() if t==h],h)
def combos():
    current=c("GetLayers",dict(attributeIds=[dict(attributeId=a["attributeId"]) for a in attr("Layer")]))["layers"]
    arr=[]
    for name in modes:
        s=state(name)
        ls=[dict({k:a[k] for k in ['attributeId','isLocked','isWireframe','intersectionGroupNr']},isHidden=s.get(a['name'],a['isHidden'])) for a in current]
        arr.append(dict(name='КВ26 • 11 • '+name,layers=ls))
    r=c('CreateLayerCombinations',dict(layerCombinationDataArray=arr,overwriteExisting=True))
    assert len(r['attributeIds'])==len(arr)
@contextmanager
def edit():
    safe()
    c('ChangeWindow',dict(windowType='FloorPlan'))
    old=c('GetSuspendGroupsMode')['suspendGroups']
    try:
        c('SetSuspendGroupsMode',dict(suspendGroups=True))
        use('Интерьер')
        o.switch(list(layers.values()),False)
        yield
    finally:
        c('SetSuspendGroupsMode',dict(suspendGroups=old))
        use('Интерьер')
items=defaultdict(list)
def add(k,m,x,y,z,a,b,h,axis=''):
    items[k].append(dict(m=m,q=[x,y,z,a,b,h],axis=axis))
def trap(k,x,y,z,base,side):
    add(k,11,x-20,y-20,base+102,40,40,z-base-102,'z')
    add(k,144,x-29,y-29,z-9,58,58,9,'z')
    add(k,11,x-42,y-42,base,84,84,102,'z')
    add(k,144,x-44,y-44,base+10,88,88,8,'z')
    add(k,11,x+39 if side>x else side,y-18,base+54,abs(side-x)-39,36,36,'x')
trap('D1',6592,6682,626,407,6360)
trap('D2',10904,2365,678,442,11130)
# Left end of the adjoining niche, protected from the open tray
add('D3',142,4073,5970,206,16,392,414)
add('D3',142,3975,5970,190,114,392,16)
add('D3',142,3975,5970,620,114,392,16)
add('D3',144,3975,5955,195,110,14,435)
add('D3',166,3980,5951,200,100,4,425)
add('D3',11,4022,5946,559,16,5,16,'y')
# Measurement templates, only in service views, in mm
boxes={'R1':[3978,5980,212,90,370,400],'R2':[10630,140,870,430,452,260],'R3':[10985,8060,1330,160,380,560],'R4':[10925,7610,1300,220,340,400],'R5':[11020,2460,255,80,110,225],'R6':[3380,4310,2170,790,195,285]}
for k,q in boxes.items():add(k,29,*q)
def build():
    safe()
    if not set(layers.values())<=set(prev.idx()):
        r=c('CreateLayers',dict(layerDataArray=[dict(name=n,isHidden=False,intersectionGroupNr=0)for n in layers.values()],overwriteExisting=True))
        assert set(layers.values())<=set(prev.idx()),r
    with edit():
        base=qa.groups['Vanity'][0]
        p=build10.payload(dict(**base,poly=sh.box(6360,5970,6815,7400).difference(sh.box(6300,6510,6740,6860))))
        e=parts['Vanity'][0]
        o.check(c('ModifyMorphs',dict(morphsWithDetails=[dict(**e,body=p['body'],surfaceId=p['surfaceId'])])))
        elements=read('services.json') if (R/'services.json').exists() else {}
        ids=prev.idx()
        for k,li in items.items():
            if k in elements:continue
            es=c('CreateMorphs',dict(morphsData=[build10.payload(p) for p in li]))['elements']
            assert all('elementId'in v for v in es),es
            elements[k]=es
            write('services.json',elements)
            o.check(c('SetDetailsOfElements',dict(elementsWithDetails=[dict(**el,details=dict(layerIndex=ids[layers[k[0]]]))for el in es])))
            if len(es)>1:c('CreateGroups',dict(elementGroups=[dict(elements=es)]))
    combos()
    print(c('SaveProject'))
def verify():
    safe()
    use('Интерьер')
    o.switch([layers['R']],False)
    es=read('services.json')
    idx=prev.idx()
    src={guid(e):k+'-'+str(i)for k,v in es.items()for i,e in enumerate(v)}
    old={guid(e):p['key']+'-'+str(p['i']) for e,p in valid()}
    names={**old,**src}
    new=[element(g) for g in src]
    for g,d in zip(src,details(new),strict=True):
        assert d['layerIndex']==idx[layers[src[g][0]]] and d['details']['body']['isClosed']
    checks={}
    for name,other in [('existing',list(old)),('new',list(src))]:
        r=c('GetCollisions',dict(elementsGroup1=new,elementsGroup2=[element(g) for g in other],settings=dict(performSurfaceCheck=False,surfaceTolerance=.000001,volumeTolerance=.00000002)))
        checks[name]=[(names[x['elementId1']['guid']],names[x['elementId2']['guid']])for x in r['collisions']]
    print('against',len(old),checks)
    write('clash.json',checks)
    use('Интерьер')
if __name__=='__main__':build();verify()
