from verify12 import *
def rework():
 assert not (R/'shower12.json').exists()
 glass=read('new12.json')['A12-Glass']
 B,C=qa.B,qa.C
 qa.start('A12-Pivot','P')
 # fixed return, pivot and moving panel
 B(8190,5972,560,8,238,1430,24)
 B(8185,5960,560,18,12,1442,144)
 B(8185,5972,1990,18,238,12,144)
 B(8185,5972,560,5,238,10,144)
 B(8198,5972,560,5,238,10,144)
 B(8185,6210,560,18,10,1442,144)
 B(8190,6234,568,8,418,1422,24)
 B(8187,6652,568,14,7,1422,144)
 B(8189,6234,560,10,418,8,24)
 for z in (715,1760):
    C(8184,6219,z,20,15,66,144)
    B(8185,6234,z+11,5,38,44,144)
    B(8198,6234,z+11,5,38,44,144)
 for x in (8163,8198):
    C(x,6580,1210,27,33,33,144,'x')
 with pen():
    o.switch([prev.lv['X']],False)
    prev.assign([(e,'X') for e in glass])
    ps=qa.groups['A12-Pivot']
    es=c('CreateMorphs',dict(morphsData=[build10.payload(p)for p in ps]))['elements']
    assert all('elementId'in e for e in es)
    write('shower12.json',es)
    build10.move_layer([('A12-Pivot',e)for e in es])
    c('CreateGroups',dict(elementGroups=[dict(elements=es[:6]),dict(elements=es[6:])]))
    checkedview()
 c('ChangeWindow',dict(windowType='3DModel'))
 checkedview()
 scenes()
 walk.cams['screen12']=((7040,6700,1350),(8610,6520,1265),92)
 walk.cams['niche3']=((8040,6140,1280),(8080,7700,1180),89)
 walk.take(R,['screen12','shower','niche3'])
 print(c('SaveProject'))
def analyze():
    data=read('actual.json')
    for e in read('new12.json')['A12-Glass']:data.pop(guid(e))
    es=read('shower12.json')
    assert not set(guid(e)for e in es).intersection(data)
    prevs=[element(g)for g in data]
    for i,(e,d,ge) in enumerate(zip(es,details(es),geom(es),strict=True)):
        assert d['details']['body']['isClosed']
        v=np.array([list(a.values())for b in ge['bodies']for a in b['vertices']])*1000
        data[guid(e)]=dict(key='A12-Pivot',i=i,layer=prev.n.layers['P'],box=np.r_[v.min(0),v.max(0)].round(3).tolist())
    write('final.json',data)
    assert not activecheck()
    assert set(guid(e)for e in o.elements('Morph')).issuperset(g for g,p in data.items()if p['key']not in ('Door','Window','Slab','Wall'))
    scan(data,'final-clash.json')
    print('sweep',qa.sweep(data),'points',qa.points(data,220))
    print('extra',[(data[g]['key'],data[h]['key']) for g,h in sorted(set(map(tuple,read('final-clash.json')))-set(map(tuple,read('before-clash.json'))))])
if __name__=='__main__':rework();analyze()
