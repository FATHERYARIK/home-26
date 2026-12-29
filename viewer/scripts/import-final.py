"""One-time read-only import. Not used by the web build."""
from pathlib import Path
import sys, gzip, json, hashlib, collections
out=Path(__file__).resolve().parents[1]/'project'
srcdir=out.parents[1]/'projects/kv26_light_16'
sys.path.insert(0,str(srcdir))
from audit16 import safe,read,guid,element,o,attr,c,details,geom
safe()
d=read('current.json')
pln=srcdir/'kv26_light_16.pln'
assert Path(c('GetProjectInfo')['projectPath'])==pln
def save(name,value):
    (out/(name+'.json')).write_text(json.dumps(value,ensure_ascii=False,indent=1)+'\n')
def mm(x):return round(x*1000,6)
def xy(p):return [mm(p[t])for t in 'xy']
dims=c('GetDimensionData',dict(elements=o.elements('Dimension')))['dimensionsData']
save('dimensions',[dict(id=row['elementId']['guid'],line=xy(row['dimensionLinePosition']),points=[xy(p['coordinate']) for p in row['witnessPoints']],values=[mm(p['dimensionValue']) for p in row['witnessPoints'][1:]]) for row in dims])
save('rooms',[dict(name=z['details']['name'],number=int(z['details']['numberStr'][-2:]or 39),outline=[xy(p)for p in z['details']['polygonOutline']])for z in details(o.elements('Zone'))])
for k in ('Wall','Door','Window','Slab'):
    es=o.elements(k)
    save(k.lower()+'s',{guid(e):r for e,r in zip(es,details(es),strict=True)})
surfs=c('GetSurfaces',dict(attributeIds=[dict(attributeId=a['attributeId'])for a in attr('Surface')]))['surfaces']
palette={a['attributeId']['guid']:a['index']for a in surfs}
save('materials',{a['index']:dict(name=a['name'],texture=a.get('texture',{}).get('name',''),color=a['surfaceColor'])for a in surfs})
layers={a['index']:a['name']for a in attr('Layer')}
others=[e for e in o.elements('Morph')if guid(e)not in d]
summary=collections.Counter()
for i in range(0,len(others),30):
    summary.update(layers[a['layerIndex']]for a in details(others[i:i+30]))
print('not in current design',summary)
parts=[]
for start in range(0,len(d),40):
    ids=list(d)[start:start+40]
    for g,el in zip(ids,geom([element(g)for g in ids]),strict=True):
        row=d[g]; bodies=[]
        for b in el['bodies']:
            v=[[mm(p[k])for k in 'xyz']for p in b['vertices']]
            ps=[[palette[p['surfaceId']['guid']],*p['vertexIds']]for p in b['polygons']]
            bodies.append([v,ps])
        assert bodies,g
        parts.append([g,row['key'],row['i'],row['layer'],bodies])
    if start%800==0:print(start)
with gzip.GzipFile(out/'geometry.json.gz','wb',mtime=0)as f:f.write(json.dumps(parts,ensure_ascii=False,separators=(',',':')).encode())
save('origin',dict(file=pln.name,sha256=hashlib.sha256(pln.read_bytes()).hexdigest(),parts=len(parts),otherMorphLayers=summary,dimensionChains=len(dims),lamps=[guid(e)for e in o.elements('Lamp')]))
