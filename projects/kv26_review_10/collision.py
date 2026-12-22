from qa import *
def scan():
    n={guid(e):(k,i)for k,g in read('parts.json').items()for i,e in enumerate(g)}
    old={g:(p['key'],p['i'])for g,p in active().items() if not replaced(p)}
    r=c('GetCollisions',dict(elementsGroup1=[element(g) for g in n],elementsGroup2=[element(g) for g in old],settings=dict(performSurfaceCheck=False,surfaceTolerance=0.000001,volumeTolerance=.00000002)))
    write('hits.json',r)
    print(str(r)[:350])
    return r
if __name__=='__main__':scan()
def pairs(r):
    n={guid(e):(k,i)for k,g in read('parts.json').items()for i,e in enumerate(g)}
    n.update({g:(p['key'],p['i'])for g,p in read('geo.json').items()})
    return [(n[x['elementId1']['guid']],n[x['elementId2']['guid']])for x in r['collisions']]
