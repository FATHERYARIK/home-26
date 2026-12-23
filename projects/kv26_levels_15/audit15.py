from levels import *
from collections import Counter
def audit():
 safe()
 act=survey('after.json')
 before=read('before.json')
 calc=trial()
 d=deepcopy(orig)
 for g,a in act.items():
    assert np.allclose(a['box'],calc[g]['box'],rtol=0,atol=.03),(g,a,calc[g])
    assert a['layer']==before[g]['layer']
    d[g]=a
 decor=ids('vanity',[3,4,5,6,7])+ids('office-coffee')+ids('office-bookcase',range(58,63))
 for e,b in zip(decor,geom(decor),strict=True):
    a=np.array([list(v.values()) for bb in b['bodies']for v in bb['vertices']])*1000
    assert np.allclose(np.r_[a.min(0),a.max(0)],calc[guid(e)]['box'],atol=.01)
    d[guid(e)]=calc[guid(e)]
 report=[];new=[]
 for k,r in old.items():
    rr=r.copy()
    for j,u in enumerate(delta(k)):rr[5+j]='%g'%(float(r[5+j])+u) if j==2 else str(round(float(r[5+j])+u,4)).removesuffix('.0')
    h=center(face(d,k))[2];assert abs(h-float(rr[7]))<.02
    i=int(r[8]in ['влево','вправо'])
    modules=[center(d[guid(e)]) for e in sets[k] if abs(d[guid(e)]['box'][5]-d[guid(e)]['box'][2]-65)<.001 and abs(d[guid(e)]['box'][i+3]-d[guid(e)]['box'][i]-65)<.01]
    xys=[v[i]for v in modules]or [center(face(d,k))[i]]
    assert abs(np.mean(xys)-float(rr[i+5]))<.1,(k,xys,rr)
    assert all(abs(v[2]-h)<.01 for v in modules)
    if k=='O07':rr[12]='Над блоком O06 на одной оси. Для смены сцен во время работы.'
    if k=='H06':rr[12]='На одной оси с местом под сетевой узел H05. Проверить кабель до оборудования.'
    if k=='B07':rr[12]='Выше ночной подсветки и рядом со шкафом. Оставить доступ для вилки утюга.'
    new.append(rr)
    report.append(dict(code=k,old=float(r[7]),h=h,parts=len(sets[k]),modules=len(modules),delta=delta(k),reserve=r[4]=='Согласовать'))
 print('modules',sum(q['modules']for q in report))
 print('modules missing',[(q['code']) for q in report if not q['modules'] and not q['reserve']])
 print('access');testmargin(d);backs(d)
 print('doors',qa.sweep(d))
 write('current.json',{g:t for g,t in d.items() if t['layer']!=desk.v.el.layerset['R']})
 write('report.json',report)
 with (R/'points.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,delimiter=';').writerows([header,*new])
 es=[element(g)for g,a in act.items() if old[a['key']][4]!='Согласовать']
 pairs=c('GetCollisions',dict(elementsGroup1=es,elementsGroup2=[element(g)for g in read('current.json')],settings=dict(performSurfaceCheck=False,surfaceTolerance=.000001,volumeTolerance=.00000002)))['collisions']
 pairs=sorted(set(tuple(sorted((t['elementId1']['guid'],t['elementId2']['guid'])))for t in pairs))
 print('contacts',len(pairs),[[(d[g]['key'],d[g]['i'])for g in pair]for pair in pairs][:12])
 write('contacts.json',pairs)
 print('sums',Counter(int(q['h'])for q in report if not q['reserve']))
 print(c('GetProjectInfo'))
if __name__=='__main__':audit()
