from finish import *
from embed import library
from frames import enamel
safe()
rows,ws=json.loads((root/'before/records.json').read_text())
verify_rows(rows)
verify_walls(ws)
m=verify()
pics={a['texture']['name'] for a in m.values() if a.get('texture',{}).get('name')}
assert len(pics)==18 and not pics-library()
a=surfaces()
assert next(x for x in a if x['index']==15)['name']==enamel
es=office.elements('Window')+office.elements('Door')
assert len(es)==12
geo=c('Get3DGeometryOfElements',dict(elements=es))['geometries3D']
uses=[any(p.get('surfaceId')==orig[15]['attributeId'] for g in b['bodies'] for p in g['polygons'])for b in geo]
assert sum(uses)==9 and all(uses[:4])
office.lighting.test()
save('after/attributes.json',a)
save('audit.json',dict(elements=len(rows),faces=sum(len(faces(r['orig'])) for r in rows),walls=len(ws),frames=sum(uses),materials=len(plans)+1,embedded=sorted(pics),source_sha256=(root/'source.sha256').read_text()))
print('Verified library, surface assignments and opening frames')

