from palette import *
enamel='КВ26 • 09 • Белая эмаль рам и дверей'
def apply():
    safe()
    a=next(x for x in surfaces()if x["index"]==15)
    assert a['attributeId']==orig[15]['attributeId'] and not a.get('texture',{}).get('name')
    a.pop('index')
    a.pop('texture',None)
    a.update(name=enamel,surfaceColor=rgb('fbfaf7'),specularColor=rgb('fdfbf7'),diffuseReflection=88,ambientReflection=86,specularReflection=6,shine=830,materialType='General')
    resp=c('CreateSurfaces',dict(surfaceDataArray=[a],overwriteExisting=True))
    print(resp)
    assert resp['attributeIds'][0]['attributeId']==orig[15]['attributeId']
    result=next(x for x in surfaces()if x["index"]==15)
    print(result)
    if result['name']==enamel and not any(x['name']==orig[15]['name'] for x in surfaces()):
        pine=deepcopy(orig[15]);pine.pop('attributeId');pine.pop('index')
        print(c('CreateSurfaces',dict(surfaceDataArray=[pine],overwriteExisting=False)))
if __name__=='__main__':apply()
