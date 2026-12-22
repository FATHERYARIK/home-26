from details10 import *
def predicted():
    data={g:p for g,p in active().items() if not replaced(p)}
    for k,ps in groups.items():
        for i,p in enumerate(ps):
            a=np.array(p['q'][:3])
            data[k+str(i)]=dict(key=k,i=i,box=[*a,*(a+p['q'][3:])])
    return data
def clashes(data):
    touched=defaultdict(list)
    for k,ps in groups.items():
        for i,p in enumerate(ps):
            a=np.array(p['q'][:3])
            q=[*a,*(a+p['q'][3:])]
            for g,t in data.items():
                h=t['key']
                if k==h or h in ('Wall','Slab','quartz'):continue
                if intersect(q,t['box'],.15):
                    touched[(k,h)].append((i,t['i']))
    for k,v in touched.items():print(k,v[:10])
def sweep(data):
    swings={'entry':(10950,8565,-1000,1000),'wc':(5360,5785,700,-700),'bath':(7730,5785,-820,-820),'bed':(4380,4510,-995,-995),'terrace':(4180,0,-1110,1110),'office':(6920,4280,-800,-800)}
    check={}
    for s,(x,y,dx,dy) in swings.items():
        sector=Point(x,y).buffer(abs(dx),quad_segs=96).intersection(box(x,y,x+dx,y+dy))
        hits=[]
        for p in data.values():
            k=p['key'];a,b,z,A,B,Z=p['box']
            if k in ['Door','Window','Slab','Wall','quartz','Entry-hardware'] or k.startswith('Leaf-') or z>2110:continue
            if sector.intersection(box(a,b,A,B)).area>.1:hits.append(k)
        check[s]=sorted(set(hits))
    return check
if __name__=='__main__':
    data=predicted()
    clashes(data)
    print(points(data,220),sweep(data))

