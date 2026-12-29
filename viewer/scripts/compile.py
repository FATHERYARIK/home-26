from pathlib import Path
from technical import compile_sheets, model, bounds, read
from shapely.geometry import Polygon,box,LineString
from shapely.ops import polygonize,unary_union
import json,gzip,csv
base=Path(__file__).resolve().parents[1]
out=base/'release'
out.mkdir(exist_ok=True)
project=base/'project'
(base/'exports').mkdir(exist_ok=True)
data,surfaces,zones,records=model(project)
def lines(file):
    return list(csv.reader(open(project/(file+'.csv'),encoding='utf-8-sig'),delimiter=';'))
def path(poly):
    return [[round(x,4),round(y,4)]for x,y in list(poly.exterior.coords)[:-1]]
def parts(p):
    return [p] if p.geom_type=='Polygon' else list(p.geoms)
colors={}
for index,m in surfaces.items():
    tex=m['texture'] if m['texture'].startswith('kv09_') else ''
    if tex:assert (out/(tex+'.webp')).is_file(),tex
    colors[index]=['#'+''.join('%02x'%round(m['color'][k]*255)for k in ('red','green','blue')),tex]
rooms={}
for a in zones:
    p=Polygon([(x/1000,y/1000) for x,y in a['outline']])
    rooms[str(a['number'])]=[path(p),round(p.area,2)]
walls=[];furniture={};floor=[];shadow=[]
for key,i,layer,bodies in data:
    X,Y,Z=zip(*(v for vtx,ps in bodies for v in vtx))
    x,y,h=[min(t)/10000 for t in (X,Y,Z)]
    u,v,H=[max(t)/10000 for t in (X,Y,Z)]
    if key=='Wall':
        floor.append(box(x,y,u,v))
        edges=[]
        for vv,ps in bodies:
            for m,*p in ps:
                cut=[]
                for a,b in zip(p,p[1:]+p[:1]):
                    ax,ay,az=vv[a];bx,by,bz=vv[b]
                    if (az<9450)!=(bz<9450):
                        t=(9450-az)/(bz-az)
                        cut.append((round(ax+t*(bx-ax)),round(ay+t*(by-ay))))
                cut.sort()
                for a,b in zip(cut[::2],cut[1::2]):
                    if a!=b:edges.append(LineString([(c/1e4,d/1e4) for c,d in (a,b)]))
        shape=list(polygonize(unary_union(edges)))
        if not shape:print('unsliced wall',i)
        walls+=shape or [box(x,y,u,v)]
    if key in 'Entry16-Tray Bath16-Basket cat-scratcher vanity-chair cat-food cat-water Tray-cat hall-niche office-bookcase V13-Tall V14-Case A12-Cabinet A12-Niche sofa dining dining-chair-north dining-chair-south dining-chair-end bed bedside desk office-chair bedroom-desk bedroom-wardrobe vanity hall-coats hall-shoes worktop fridge-unit tower Bath Washer WC-suite Vanity media office-pouf office-media'.split() and (u-x)*(v-y)>.04:
        furniture.setdefault(key,[]).append(box(x,y,u,v))
    if not key.startswith('dining-chair-') and key not in ('Slab','Window','Door','Wall') and h<0.5 and H>0.06 and u-x>.03 and v-y>.03:
        shadow.append([x,y,u,v])
planWalls=[path(p) for p in parts(unary_union(walls))]
footprint=unary_union(floor+[Polygon(r[0]) for r in rooms.values()]).buffer(.025,join_style=2).buffer(-.025,join_style=2)
outline=path(max(parts(footprint),key=lambda p:p.area))
planFurniture=[path(p) for group in furniture.values() for p in parts(unary_union(group))]
lights=[[a['room'][-2:],a['origin'],a['rated_lm'],a['scenes'],a['title'],a['code']] for a in json.load(open(project/'lights.json'))]
points=[[a[0],a[2],a[3],a[4],*map(float,a[5:8]),a[1]]for a in lines('points')[1:]]
seats=[]
for key,target in zip(['dining-chair-north','dining-chair-south','dining-chair-end'],json.load(open(project/'square-check.json'))['seats'],strict=True):
    init=unary_union(furniture[key]).bounds
    dest=[n/1000 for n in target]
    assert all(abs((dest[i+2]-dest[i])-(init[i+2]-init[i]))<.001 for i in range(2))
    seats.append(dict(key=key,offset=[round(dest[i]-init[i],4) for i in range(2)],path=path(box(*dest))))
# Fill the envelope for navigation while drawing the window cuts at their actual depth.
windows=[]
index={g:bounds([p for vertices,ps in bodies for p in vertices])for g,_,_,_,bodies in records}
for g,r in read(project,'windows').items():
    x,y,z,u,v,h=index[g]
    a,b,_,c,d,_=index[r['details']['ownerElementId']['guid']]
    opening=[x,b,u,d] if u-x>v-y else [a,y,c,v]
    windows.append([opening,[x,y,u,v]])
model=dict(windows=windows,seats=seats,rooms=rooms,outline=outline,walls=planWalls,furniture=planFurniture,lights=lights,points=points,modes=lines('controls')[0][4:])
def dump(obj):return json.dumps(obj,ensure_ascii=False,separators=(',',':'))
(base/'exports/flat.tmp').write_text(dump(model))
(base/'exports/materials16.tmp').write_text(dump([colors,shadow]))
(base/'exports/mesh.tmp').write_text(dump(data))
compile_sheets(project,out,records,model,lines,dump)
