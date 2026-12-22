from room import *
def active():
    excluded=set(desk.v.old_keys+desk.replace+['cart-side','serving-cart','UFC'])
    return {g:p for g,p in read('geo.json').items() if p['key'] not in excluded}
def intersect(b,q,t=.1):
    return all(min(b[i+3],q[i+3])-max(b[i],q[i])>t for i in range(3))
def points(data,dist):
    out={}
    for p in desk.v.base.ps:
        code=p['code']
        if p['kind']=='R':continue
        if code=='O07':p=desk.O07
        q=desk.v.base.bbox(p,dist)
        b=q[:3]+[x+y for x,y in zip(q[:3],q[3:])]
        out[code]=sorted({v['key'] for v in data.values() if v['key'] not in (code,'Wall','Slab','Window') and intersect(b,v['box'])})
    return {k:v for k,v in out.items()if v}
if __name__=='__main__':
    print(points(active(),220))
    print(points(active(),90))
    print([k for k in set(a['key']for a in active().values())if k in ['Morph','UF','UFC']])
    print([(p['i'],p['box'])for p in active().values()if p['key']=='bedroom-lamp'])
    print([(p['i'],p['box'])for p in active().values()if p['key']=='kettle'])

