"""Read-only checks against the open AC29 project and the web release."""
from audit16 import *
from collections import Counter
import csv

def verify():
    safe()
    d=read('current.json')
    from three16 import clearances
    stats=clearances(d)
    for filename in ('three-check.json','table-clearance.json'):
        saved=read(filename)
        for key in stats.keys() & saved.keys():
            assert np.allclose(stats[key],saved[key]),key
    assert stats['aisle']>=900 and stats['seatToMedia']>=145
    web=json.loads((R.parent.parent/'viewer/release/flat.json').read_text())
    with (R/'points.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.reader(f,delimiter=';'))[1:]
    assert len(rows)==len(web['points'])==len(set(r[0] for r in rows))==91
    assert len(web['rooms'])==8 and len(web['modes'])==14 and len(web['lights'])==64
    es=[element(row[-1])for row in rows]
    for row,point,b in zip(rows,web['points'],geom(es),strict=True):
        code=row[0]
        coords=np.array(row[5:8],float)
        assert (row[4]=='Согласовать')==(row[-1] not in d or code in {'A05','A07','A08','H04','B15'}),code
        if code=='B15':
            assert d[row[-1]]['key']=='B15' and coords.tolist()==[0,3370,2262.5]
        if code=='H04':
            assert d[row[-1]]['key']=='H04' and coords.tolist()==[11150,8250,1610]
            assert read('panel-audit.json')['keyTray']==352
        if code in {'A05','A07','A08'}:assert d[row[-1]]['key']==code and row[7]=='955'
        assert code==point[0] and row[4]==point[3] and np.allclose(coords,point[4:7]),code
        a=np.array([[v[k] for k in 'xyz']for body in b['bodies']for v in body['vertices']])*1000
        centre=(a.max(0)+a.min(0))/2
        # XY is a mounting face, Z is the centre of the frame.
        assert abs(centre[2]-coords[2])<.1 and max(abs(centre[:2]-coords[:2]))<13,code
    codes={r[0]for r in rows}
    points=[element(g)for g,p in d.items()if p['key'] in codes]
    rest=[element(g)for g,p in d.items()if p['key'] not in codes]
    hits=c('GetCollisions',dict(elementsGroup1=points,elementsGroup2=rest,
        settings=dict(performSurfaceCheck=False,surfaceTolerance=.000001,volumeTolerance=.00000002)))['collisions']
    assert not hits,hits[:3]
    assert not any(qa.sweep(d).values())
    assert all(t['layerIndex']==prev.idx()[prev.lv['X']] for t in details([element(g)for g in read('review.json')['archived']]))
    print('Points',Counter(r[4]for r in rows),'Parts',len(points),'Doors',qa.sweep(d))
    o.lighting.test()

if __name__=='__main__':verify()
