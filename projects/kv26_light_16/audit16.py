from light16 import *
walk.cams.update({
'meal':((10020,2140,1380),(9310,620,795),74),
'book':((4490,1900,1340),(3520,1830,699),48),
'bedside':((2600,1040,1390),(3970,2080,840),75),
'shelf':((5690,938,1500),(5200,1000,1670),84),
'work16':((6410,1320,1140),(5160,910,1280),85),
'hooks':((10000,7030,1440),(11010,6950,1870),79),
'linen':((4290,5220,1200),(4280,6180,1200),84),
'look':((8300,3470,1150),(8480,230,1090),83),
'dining16':((9870,2450,1520),(9050,600,875),82)})
def audit():
 safe()
 native=read('native16.json')
 if (R/'bath-parts.json').exists():native.update(read('bath-parts.json'))
 if (R/'entry-parts.json').exists():native.update(read('entry-parts.json'))
 data=deepcopy(orig); new=[]
 if (R/'table-clearance.json').exists():
    for g,p in read('current.json').items():
        if g in data and p['key'] in ('Morph','dining','dining-chair-north','dining-chair-south'):data[g]=p
 for k,es in native.items():
    for j,(e,b,d) in enumerate(zip(es,geom(es),details(es),strict=True)):
        a=np.array([list(v.values())for bb in b['bodies'] for v in bb['vertices']])*1000
        assert d['details']['body']['isClosed']
        data[guid(e)]=dict(key=k,i=j,layer=prev.n.layers['P' if k.startswith('Bath16-') else 'M' if k.startswith('Entry16-') else 'J'],box=np.r_[a.min(0),a.max(0)].round(3).tolist())
        new.append(e)
 if (R/'review.json').exists():
    review=read('review.json')
    for g in review['archived']:data.pop(g,None)
    data.update(review['updated'])
 if (R/'care-audit.json').exists():
    current=read('current.json')
    for g in read('care-audit.json')['archived']:data.pop(g,None)
    for es in read('care-parts.json').values():
        for e in es:data[guid(e)]=current[guid(e)]
 if (R/'panel-audit.json').exists():
    current=read('current.json')
    for e in read('panel-parts.json')['H04']:data[guid(e)]=current[guid(e)]
 for step in ('three','square'):
    if not (R/(step+'-check.json')).exists():continue
    current=read('current.json')
    rev=read(step+'-check.json')
    for g in rev['archived']:data.pop(g,None)
    for g in rev['changed']:data[g]=current[g]
    for es in read(step+'-parts.json').values():
        for e in es:
            if guid(e) in current:data[guid(e)]=current[guid(e)]
 write('current.json',data)
 hits=c('GetCollisions',dict(elementsGroup1=new,elementsGroup2=[element(g)for g in orig if g in data],settings=dict(performSurfaceCheck=False,surfaceTolerance=.000001,volumeTolerance=.00000002)))['collisions']
 pairs=[[(data[g]['key'],data[g]['i'])for g in [p['elementId1']['guid'],p['elementId2']['guid']]]for p in hits]
 print('contacts',len(pairs),pairs[:5])
 print('doors',qa.sweep(data))
 write('contacts.json',pairs)
 assert [q['elementId']for q in read('lights.json')[:59]]==[q['elementId']for q in original]
 o.lighting.test()
def capture():
 shots('views',['meal','book','bedside','shelf','work16','hooks','look'])
 set13('Шкаф внутри')
 walk.take(R/'views',['linen'])
 set13()
 walk.take(R/'views',['dining16'])
 print(c('SaveProject'))
if __name__=='__main__':
 audit()
 capture()
