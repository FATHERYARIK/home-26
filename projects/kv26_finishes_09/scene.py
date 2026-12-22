from pathlib import Path
import sys,json,hashlib,time,math
root=Path(__file__).resolve().parent
doc=root/'kv26_finishes_09.pln'
prior=root.parent/'kv26_office_08'
sys.path.insert(0,str(prior))
import desk
desk.v.base.layout.TARGET=doc
import office
from office import c,views,guard,attr
def safe():
    guard()
    assert hashlib.sha256((prior/'kv26_office_08.pln').read_bytes()).hexdigest()==(root/'source.sha256').read_text()
safe()
angles=dict(kitchen=((10.67,1.23,1.24),(8.76,2.58,1.5),73),bed=((3.6,2.06,1.1),(.46,3.58,1.42),82),office=((5.34,.896,1.18),(6.966,1.026,1.244),61),hall=((10.1,6.75,1.2),(9.94,4.48,1.49),87),bath=((6.38,6.72,1.41),(8.12,6.17,1.48),90),floor=((6.04,1.71,.5),(6.57,3.99,1.5),76),run=((10.73,2.444,1.25),(7.53,2.444,1.43),81))
def shots(folder,names):
    views.HERE=root/folder
    c('ChangeWindow',dict(windowType='3DModel'))
    for k in names or angles:views.projection(k,*angles[k])
def surfaces():
    ids=[dict(attributeId=a['attributeId']) for a in attr('Surface')]
    rows=c('GetSurfaces',dict(attributeIds=ids))
    return rows['surfaces']
def save(name,d):
    (root/name).write_text(json.dumps(d,indent=1,ensure_ascii=False))
if __name__=='__main__':shots(sys.argv[1],sys.argv[2:])
