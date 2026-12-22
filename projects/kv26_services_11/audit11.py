from atlas11 import *
def audit():
    safe()
    checks={}
    assert set('КВ26 • 11 • '+m for m in modes)=={s['name']for s in attr('LayerCombination')if '• 11 •' in s['name']}
    checks['layer_combinations']=len(modes)
    idx=prev.idx()
    ann=read('labels11.json')
    assert set(ann)==set(r[0][0]for r in rows)
    for key,es in ann.items():
        for batch in build10.chunks(es,80):
            assert all(d['layerIndex']==idx[layers[key]]for d in details(batch))
    checks['annotations']={k:len(v)for k,v in ann.items()}
    assert len(rows)==len(set(r[0]for r in rows))
    checks['nodes']=len(rows)
    for typ in ['Wall','Door','Window','Slab']:
        saved=room.read('before/'+typ+'.json')
        assert [e['details'] for _,e,_ in saved]==[d['details'] for d in details([e for e,a,g in saved])],typ
        checks[typ]=len(saved)
    data=qa.predicted()
    ids=read('services.json')
    for k,li in items.items():
        for i,(it,a) in enumerate(zip(li,details(ids[k]),strict=True)):
            q=it['q']
            assert a['layerIndex']==idx[layers[k[0]]]
            t=a['details']
            assert t['body']['isClosed']
            vs=room.np.array([list(v.values())for v in t['body']['vertices']])*1000
            expected=room.np.r_[vs.min(0)+room.np.array(list(t['origin'].values()))*1000,room.np.ptp(vs,axis=0)]
            assert max(abs(expected-q))<.1,(k,i,q,expected)
            data[k+str(i)]=dict(key=k,i=i,box=q[:3]+[a+b for a,b in zip(q[:3],q[3:])])
    checks['solids']=sum(len(li) for li in items.values())
    checks['approach']=qa.points(data,220)
    checks['doors']=qa.sweep(data)
    assert not checks['approach'] and not any(checks['doors'].values())
    assert not read('clash.json')['existing']
    assert details(parts['Vanity'][:1])[0]['details']['body']['isClosed']
    def table(n):return list(csv.reader((R/n).read_text(encoding='utf-8-sig').splitlines(),delimiter=';'))[1:]
    points=table('points.csv')
    assert len(points)==88 and len(table('services.csv'))==len(rows)
    controls={p[0]:list(map(int,p[4:]))for p in table('controls.csv')}
    assert all(p['scenes']==controls[p['code']]for p in read('lights.json'))
    assert len(controls)==45
    o.lighting.test()
    checks.update(points=len(points),groups=len(controls),sources=len(read('lights.json')))
    write('audit.json',checks)
    print(checks)
if __name__=='__main__':audit()
