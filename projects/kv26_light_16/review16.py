"""Single migration of the furnished v16. Run on the pre-review file once."""
from audit16 import *
import csv

offset={'K11':[0,0,305],'K12':[0,-165,0],'K16':[0,-1535,0],'K20':[1900,-2320,0]}
def install():
    safe()
    d=read('current.json')
    assert d==read('before-review/current.json') and not (R/'review.json').exists()
    ids=[g for g,p in d.items() if p['key'] in offset]
    removed=[g for g,p in d.items() if p['key']=='K13']
    es=[element(g) for g in ids]
    assert len(ids)==38 and len(removed)==17
    turn=np.array([[0,-1,0],[1,0,0],[0,0,1]])
    pivot=np.array([7240,2320,955])
    moves=[];edits=[];expected={}
    with pen():
        for g,e,a in zip(ids,es,details(es),strict=True):
            code=d[g]['key']
            delta=np.array(offset[code])
            b=np.array(d[g]['box']).reshape(2,3)
            if code=='K20':
                spec=a['details']
                body=deepcopy(spec['body'])
                origin=np.array([spec['origin'][k] for k in 'xyz'])*1000
                b=(b-pivot)@turn.T+pivot
                delta=delta+(turn-np.eye(3))@(origin-pivot)
                for pt in body['vertices']:
                    pt.update(dict(zip('xyz',(turn@np.array([pt[k] for k in 'xyz'])).tolist())))
                for key in ['edgeOverrides','isClosed']:body.pop(key,None)
                edits.append(dict(**e,body=body,surfaceId=spec['surfaceId']))
            expected[g]=np.r_[b.min(0),b.max(0)]+np.tile(offset[code],2)
            moves.append(dict(**e,moveVector=xyz(delta.tolist())))
        o.check(c('ModifyMorphs',dict(morphsWithDetails=edits)))
        o.check(c('MoveElements',dict(elementsWithMoveVectors=moves)))
        prev.assign([(element(g),'X') for g in removed])
    assert all(q['layerIndex']==prev.idx()[prev.lv['X']] for q in details([element(g) for g in removed]))
    for g in removed:del d[g]
    for g,b in zip(ids,geom(es),strict=True):
        a=np.array([[v[k]for k in 'xyz'] for body in b['bodies'] for v in body['vertices']])*1000
        rect=np.r_[a.min(0),a.max(0)].round(3)
        assert np.max(abs(rect-expected[g]))<.05,(g,rect,expected[g])
        d[g]['box']=rect.tolist()
    hits=c('GetCollisions',dict(elementsGroup1=es,elementsGroup2=[element(g)for g in d if g not in ids],settings=dict(performSurfaceCheck=False,surfaceTolerance=.000001,volumeTolerance=.00000002)))['collisions']
    print('contacts',len(hits),hits[:2])
    assert not hits and not any(qa.sweep(d).values())
    with (R/'before-review/points.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f,delimiter=';'))
    for r in rows:
        if r[0] in offset:
            r[5:8]=map(str,np.array(r[5:8],int)+offset[r[0]])
            r[12]={'K11':'Один ряд с K12. У обеих спинок остаются K22 и K23.',
                   'K12':'В одном ряду с зарядкой у шезлонга. Кино и ночной проход.',
                   'K16':'Над K12 со стороны прохода. Проверить влияние солнца и сквозняка.',
                   'K20':'В одном ряду с K21. Свет обеда и дивана.'}[r[0]]
            if r[0]=='K20':r[2]='Свет у стола';r[8]='вверх'
    with (R/'points.csv').open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f,delimiter=';',lineterminator='\n').writerows(r for r in rows if r[0]!='K13')
    write('review.json',dict(archived=removed,updated={g:d[g] for g in ids},doors=qa.sweep(d)))
    write('current.json',d)
    print(c('SaveProject'))
def capture():
    walk.cams.update({'kitchen':((8370,2250,1450),(10980,2190,1240),91),
    'tablewall':((9980,1810,1560),(9240,360,710),68),
    'charging':((8610,1250,1370),(7240,1700,950),85)})
    shots('tour',['kitchen','look','sofa','dining16','tablewall','charging'])
    shots('views',['meal','look','dining16'])
    print(c('SaveProject'))
if __name__=='__main__':install()
