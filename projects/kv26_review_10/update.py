from copy import deepcopy
from build10 import *
def update(keys):
    safe()
    ids=read('parts.json')
    data=[]
    for k in keys:
        for p,e in zip(groups[k],ids[k],strict=True):
            v=payload(p)
            cur=details([e])[0]['details']
            src=cur['origin']
            tr={a:t-src[a]for a,t in v['basePoint'].items()}
            if "body" not in v:
                b=deepcopy(cur["body"]);b.pop("edgeOverrides",None);b.pop("isClosed",None)
                for axis,len_ in v["size"].items():
                    high=max(pt[axis]for pt in b["vertices"])
                    for pt in b["vertices"]:pt[axis]=pt[axis]*len_/high
                for f in b["polygons"]: f["surfaceId"]=v["surfaceId"]
                v["body"]=b
            data.append(dict(**e,translation=tr,body=v['body'],surfaceId=v['surfaceId']))
    with edit():
        o.check(c('ModifyMorphs',dict(morphsWithDetails=data)))
if __name__=='__main__':
    update(['Sofa-soft','Kitchen-sash'])
    check()
    print(c('SaveProject'))

