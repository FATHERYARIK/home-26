from desk import *
project={k:copy.deepcopy(ob) for k,ob in base.items()if k not in replace and k not in v.old_keys and ob['room']==O}
for k,p in static():
    if k.startswith('O0') or k.startswith('O1'):
        project.setdefault(k,dict(room=O,parts=[]))['parts'].append(dict(q=p['q'],mat=p['c'],form='box'))
for k,g in parts.items():
    out=[]
    for a in g:
        q=a['q'];x,y,z,w,d,h=q
        if 'poly' in a:
            poly=a['poly']
            for area in sh.constrained_delaunay_triangles(poly).geoms if len(poly.interiors) else [poly]:
                loop=list(sh.orient_polygons(area).exterior.coords)[:-1]
                out.append(dict(q=q,form='box',mat=a['mat'],rings=[[(i-x,j-y,b)for i,j in loop]for b in (0,h)]))
        else:out.append(a)
    project[k]=dict(room=O,parts=out)
for k,g in v.groups.items():
    if k not in ['T2','T3','T4','accent-0','accent-1','accent-2']:continue
    project[k]=dict(room=O,parts=[dict(**p,form='loft' if 'rings'in p else 'box')for p in g])
(here/'furniture.json').write_text(json.dumps(dict(items=project),ensure_ascii=False))
s=(v.F/'evening.py').read_text().replace('0.85 if bed else 1.08','0.77').replace('if form != "box":','if form != "box":').replace('    if l == 2 and k not in','    if l == 2 and n!=3 and k not in')
s=s.replace('def render(name):','''views['work']=(False,1,(6880,1165,1400),(5340,895,1168),27)
views['late']=(False,6,(6840,1620,1320),(5320,935,1135),27)
colors.update(black='191919',light='bebab6',grey='484745',steel='c5c1ba')
colors['night']='10232a'
def render(name):''')
(here/'render.py').write_text(s)

