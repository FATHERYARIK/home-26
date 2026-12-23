from audit16 import *
def install_visors():
 native=read('native16.json')
 if 'L16-Visor'in native:return
 safe()
 with pen():
    set13()
    qa.start('L16-Visor','J')
    qa.B(5214,713,1695,8,520,55,164)
    qa.B(5362,270,1729,9,1220,21,164)
    es=c('CreateMorphs',dict(morphsData=[build10.payload(p)for p in qa.groups['L16-Visor']]))['elements']
    assert len(es)==2 and all('elementId'in e for e in es)
    native['L16-Visor']=es
    write('native16.json',native)
    o.check(c('SetDetailsOfElements',dict(elementsWithDetails=[dict(**e,details=dict(layerIndex=prev.idx()[prev.n.layers['J']]))for e in es])))
    c('CreateGroups',dict(elementGroups=[dict(elements=es)]))
def refresh():
 a=read('lights.json'); b=o.lighting.schedule()
 assert len(a)==len(b)==64
 for x,y in zip(a,b):
    assert {**x,'scenes':y['scenes']}=={**y,'elementId':x['elementId']}
    x['scenes']=y['scenes']
 write('lights.json',a)
def verify():
 safe()
 refresh()
 install_visors()
 c('ChangeWindow',dict(windowType='3DModel'))
 set13()
 preset(1)
 audit()
 print(c('SaveProject'))
 shots('views',['shelf','work16','dining16'])
 print(c('SaveProject'))
if __name__=='__main__':verify()
