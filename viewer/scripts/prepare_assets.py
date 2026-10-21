"""Prepare neutral 2D geometry and actual Archicad IFC -> GLB assets."""
import importlib
import json
import shutil
import sys
from pathlib import Path

import ifcopenshell
import ifcopenshell.geom
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'viewer/public/assets'
OUT.mkdir(parents=True, exist_ok=True)


def rings(geom):
    return [
        {'outer': [[round(x/1000, 6), round(-y/1000, 6)] for x,y in p.exterior.coords],
         'holes': [[[round(x/1000, 6), round(-y/1000, 6)] for x,y in ring.coords] for ring in p.interiors]}
        for p in getattr(geom, 'geoms', [geom]) if p.geom_type == 'Polygon'
    ]


projects=[]
for key, folder, title, subtitle in [
    ('existing','kv26_bendery','Исходное состояние','Принятая базовая версия'),
    ('replanning','kv26_replanning','Перепланировка без мебели','Кабинет и расширенная кухня'),
    ('furnished','kv26_furnished','Меблировка 01','Отдельный вариант с мебелью'),
]:
    path=ROOT/'projects'/folder
    sys.path.insert(0,str(path))
    for module in ('geometry','build'): sys.modules.pop(module,None)
    g=importlib.import_module('geometry'); b=importlib.import_module('build')
    wall_map={w.key:w for w in g.WALLS}
    solid=unary_union([Polygon(b.quad(w)) for w in g.WALLS]+[box(*r) for _,r in g.DUCTS.values()]+[box(*g.SHAFT[1])])
    cuts=[]; openings=[]
    for opening in [*g.DOORS,*g.WINDOWS]:
        wall=wall_map[opening.wall]; d,n,_=b.frame(wall); s,width=b.offset_along(wall,opening.a,opening.b)
        t=sum(b.thickness(wall))/2
        p=(wall.p1[0]+d[0]*s,wall.p1[1]+d[1]*s)
        corners=[(p[0]+d[0]*u+n[0]*v,p[1]+d[1]*u+n[1]*v)
                 for u,v in [(-width/2,-1),(width/2,-1),(width/2,t+1),(-width/2,t+1)]]
        cuts.append(Polygon(corners))
        def pt(u,v):
            return [round((p[0]+d[0]*u+n[0]*v)/1000,6),round(-(p[1]+d[1]*u+n[1]*v)/1000,6)]
        item={'mark':opening.mark,'kind':'door' if isinstance(opening,g.Door) else 'window',
              'a':pt(-width/2,t/2),'b':pt(width/2,t/2),'width':width/1000}
        if isinstance(opening,g.Door):
            item['leaf']=opening.leaf
            if opening.leaf:
                horizontal=abs(d[0])>abs(d[1]); axis=0 if horizontal else 1
                a=pt(-width/2,t/2); z=pt(width/2,t/2)
                hinge=min((a,z),key=lambda p:p[axis]) if opening.hinge=='low' else max((a,z),key=lambda p:p[axis])
                closed=z if hinge==a else a
                leaf=hinge.copy(); other=1-axis
                sign=-1 if opening.swing=='low' else 1
                leaf[other]+=sign*width/1000*(1 if other==0 else -1)
                item.update(hinge=hinge,closed=closed,opened=leaf)
        openings.append(item)
    solid=solid.difference(unary_union(cuts))
    rooms=[]
    for num,r in g.ROOMS.items():
        rooms.append({'id':num,'name':r['name'],'area':r['area'],'baselineArea':r.get('baseline_area',r['area']),
                      'polygon':rings(Polygon(r['poly']))[0]['outer'],
                      'label':[g.TAGS[num][0]/1000,-g.TAGS[num][1]/1000],
                      'changed':key in ('replanning','furnished') and num in ('26-32','26-33','26-34')})
    data={'id':key,'title':title,'subtitle':subtitle,'walls':rings(solid),'rooms':rooms,
          'balcony':rings(Polygon(g.BALCONY)),'openings':openings,
          'dimensions':[{'a':[a[0]/1000,-a[1]/1000],'b':[z[0]/1000,-z[1]/1000],'offset':offset/1000,
                         'value':round(((a[0]-z[0])**2+(a[1]-z[1])**2)**0.5)} for a,z,offset in g.DIMS],
          'flatArea':round(sum(Polygon(r['poly']).area/1e6 for r in g.ROOMS.values()),1),
          'height':g.CEILING/1000,'wallThickness':105,'planImage':f'/assets/{key}-archicad.png',
          'model':f'/assets/{key}.glb','preview3d':f'/assets/{key}-3d.png'}
    (OUT/f'{key}.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
    shutil.copy2(path/'preview_plan.png',OUT/f'{key}-archicad.png')
    shutil.copy2(path/'preview_3d_south.png',OUT/f'{key}-3d.png')
    ifc=ifcopenshell.open(str(ROOT/f'viewer/exports/{key}.ifc'))
    settings=ifcopenshell.geom.settings(); settings.set('apply-default-materials',True); settings.set('use-element-guids',True)
    serialiser=ifcopenshell.geom.serializers.gltf(str(OUT/f'{key}.glb'),settings)
    serialiser.setFile(ifc); serialiser.setUnitNameAndMagnitude('METER',1.0); serialiser.writeHeader()
    include=[e for e in ifc.by_type('IfcProduct') if e.Representation and not e.is_a('IfcSpace') and not e.is_a('IfcOpeningElement')]
    iterator=ifcopenshell.geom.iterator(settings,ifc,2,include=include)
    count=0
    if iterator.initialize():
        while True:
            shape=iterator.get()
            serialiser.write(shape); count+=1
            if not iterator.next(): break
    serialiser.finalize()
    assert count>20,count
    data['meshCount']=count; projects.append({k:data[k] for k in ('id','title','subtitle','flatArea','model','meshCount')})
    print(key, len(rooms),'rooms,',count,'actual IFC meshes,', (OUT/f'{key}.glb').stat().st_size,'GLB bytes')
    sys.path.pop(0)
(OUT/'projects.json').write_text(json.dumps(projects,ensure_ascii=False,indent=2))

# Furniture is a separate, switchable sketch layer; keep the structural GLB unchanged.
import subprocess
subprocess.run([sys.executable,str(ROOT/"projects/kv26_furnished/furniture.py")],check=True)
