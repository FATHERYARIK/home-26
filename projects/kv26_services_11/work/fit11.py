from nodes11 import *
with edit():
    e=read('services.json')['R2'][0]
    b=prev.body(sh.orient_polygons(sh.box(10630,140,11060,592)),[10630,52,870,430,540,260])
    for f in b['polygons']:f['surfaceId']=build10.materials[29]
    o.check(c('ModifyMorphs',dict(morphsWithDetails=[dict(**e,body=b,surfaceId=build10.materials[29])])))
verify()
print(c('SaveProject'))
