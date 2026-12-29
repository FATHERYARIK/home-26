"""Read-only reconciliation of the initial cutover. Archive required for this one-off comparison."""
from pathlib import Path
import hashlib, json, csv, gzip
from technical import bounds
root=Path(__file__).resolve().parents[1]
archive=root.parent/'projects'/'kv26_light_16'
web=root/'project'
origin=json.loads((web/'origin.json').read_text())
assert hashlib.sha256((archive/origin['file']).read_bytes()).hexdigest()==origin['sha256']
old=json.loads((archive/'current.json').read_text())
records=json.load(gzip.open(web/'geometry.json.gz'))
assert len(records)==len(old)==origin['parts']
assert old.keys()=={a[0] for a in records}
delta=0
for g,k,i,layer,bodies in records:
    p=old[g]
    assert (p['key'],p['i'],p['layer'])==(k,i,layer)
    box=bounds([v for vertices,faces in bodies for v in vertices])
    delta=max(delta,*[abs(a-b)for a,b in zip(p['box'],box,strict=True)])
assert delta<.001
for name in ('points.csv','openings.csv','controls.csv','lights.json','check_lux.csv','estimate.json','square-check.json'):
    assert (archive/name).read_text()==(web/name).read_text(),name
assert (archive.parent/'kv26_asbuilt/survey.json').read_text()==(web/'survey.json').read_text()
for name in ('atlas.json','services.csv'):
    if name.endswith('.json'):
        a,b=[json.loads((r/name).read_text())for r in (archive,web)]
        mark=next(m for m in a['marks']if m[0]=='F3')
        assert mark[2]==2830
        mark[2]=1295
    else:
        a,b=[list(csv.reader((r/name).open(encoding='utf-8-sig'),delimiter=';'))for r in (archive,web)]
        next(row for row in a if row[0]=='F3')[2]='1295'
    assert a==b,name
print('Matched',len(old),'active objects. Maximum bounding coordinate delta (mm):',round(delta,6))
