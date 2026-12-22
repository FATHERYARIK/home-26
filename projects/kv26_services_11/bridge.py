from pathlib import Path
import sys,types,json,hashlib,csv,time
R=Path(__file__).resolve().parent
V=R.parent/'kv26_review_10'
doc=R/'kv26_services_11.pln'
assert (R/'source.sha256').read_text()==hashlib.sha256((V/'kv26_review_10.pln').read_bytes()).hexdigest()
sys.path.insert(0,str(V))
room=types.ModuleType("room");sys.modules['room']=room
room.__file__=str(V/'room.py')
exec(compile((V/'room.py').read_text().replace("target=root/'kv26_review_10.pln'",f"target=Path({str(doc)!r})"),room.__file__,'exec'),room.__dict__)
from room import c,attr,details,element,geom,xyz,prev,o,desk,safe,guid,sh
import qa, build10
o.lighting.mapfile=R/'lights.json'
def write(name,obj): (R/name).write_text(json.dumps(obj,ensure_ascii=False,indent=1))
def read(name):return json.loads((R/name).read_text())
parts=room.read('parts.json')
def valid():
    for g,p in qa.predicted().items():
        yield (parts[p['key']][p['i']] if p['key'] in parts else element(g)),p
