"""Two independent monitors, mm relative to original AC datum."""
import math,sys,json,hashlib,copy
from pathlib import Path
from collections import defaultdict
import numpy as np
import shapely as sh
from shapely.geometry import Polygon,Point,box
from shapely import affinity
here=Path(__file__).resolve().parent
src=here.parent/'kv26_detail_07'
sys.path.insert(0,str(src))
import rev as v
from layout import atelier
target=here/'kv26_office_08.pln'
assert hashlib.sha256(v.dest.read_bytes()).hexdigest()==(here/'source.sha256').read_text()
v.base.layout.TARGET=target
native=json.loads((v.old/'native.json').read_text())
O='26-34'
base=copy.deepcopy(v.items)
replace=['office-monitor','office-desk','office-plant','light-detail','led-Р9']
old=[e for k in replace for e in v.lib[k]]
parts=defaultdict(list)
def piece(k,q,m='graphite',form='box',**kw):
    parts[k].append(dict(q=list(q),mat=m,form=form,**kw))
def slab(k,g,z,h,mat):
    x,y,u,w=g.bounds
    piece(k,[x,y,z,u-x,w-y,h],mat,'prism',poly=sh.orient_polygons(g))
def softrect(x,y,w,d,r):
    return box(x+r,y+r,x+w-r,y+d-r).buffer(r,quad_segs=5)
# Regular 1500 x 700 worktop with one clear cable port and open U tray.
port=Point(5296,1051)
slab('desk',softrect(5130,120,700,1500,22)-port.buffer(31,quad_segs=12),720,40,'kitchen-oak')
slab('port',port.buffer(35,quad_segs=12)-port.buffer(28,quad_segs=12),760,2,'graphite')
slab('port',port.buffer(30,quad_segs=12)-port.buffer(28,quad_segs=12),721,39,'graphite')
parts['desk'].extend(copy.deepcopy(base['office-desk']['parts'][1:9]))
for x,z,w,h in [(5180,635,76,3),(5180,638,3,55),(5253,638,3,27)]:
    piece('tray',[x,272,z,w,928,h])
for y in [285,1160]:
    piece('tray',[5180,y,693,3,25,27])
    piece('tray',[5183,y,716,42,25,4])
slab('pad',softrect(5408,380,400,800,15),760,4,'felt')
slab('input',softrect(5540,649,141,326,7),764,15,'graphite')
# Compact layout including distinct spacebar.
for i in range(6):
    count=[14,14,13,13,13,8][i];sw=[1.0]*count
    if i==5:sw[3]=6
    if i==3:sw[0]=1.4;sw[-1]=1.6
    y=655
    for j,r in enumerate(sw):
        d=314*r/sum(sw)
        piece('input',[5546+i*21.6,y,779,18.6,d-2.3,5],'iron' if i<5 else 'graphite')
        y+=d
parts['mouse'].append(copy.deepcopy(base['office-desk']['parts'][-1]))
# Same plant and pot away from the screens, on the lower shelf.
for a in base['office-plant']['parts']:
    t=copy.deepcopy(a)
    for j,origin in enumerate([5480,1451,760]):
        t['q'][j]=[5247,888,1786][j]+.8*(a['q'][j]-origin)
        t['q'][j+3]*=.8
    if 'rings' in t:t['rings']=(np.asarray(t['rings'])*.8).tolist()
    parts['plant'].append(t)
specs={}
def display(key,x,y,ang,width,height,depth,active_w,active_h,bottom,footW,back,front,portrait=False):
    # Local A points toward the operator, B to their right.
    f=math.radians(ang)
    N=np.array([math.cos(f),-math.sin(f),0])
    T=np.array([math.sin(f),math.cos(f),0])
    pt=lambda a,b,z: np.array([x,y,z])+N*a+T*b
    w=width
    mid=bottom+height/2
    specs[key]=dict(origin=pt(0,0,mid).tolist(),width=width,height=height,depth=depth,
        angle=ang,base=[footW,back+front],bottom=bottom,top=bottom+height)
    def panel(a,b,z,t,l,h,mat='graphite',r=0):
        if r==0:g=box(a,b,a+t,b+l)
        else:g=softrect(a,b,t,l,r)
        slab(key,affinity.translate(affinity.rotate(g,-ang,(0,0)),x,y),z,h,mat)
    def tube(a,b,c,d,h,j,r,mat='iron'):
        atelier.pole(parts[key],pt(a,b,c),pt(d,h,j),r,mat)
    # Stand, telescoping post, rotating pivot and main shell.
    panel(-back,-footW/2,760,back+front,footW,9,'iron',13)
    panel(-back+12,-25,769,38,50,mid-778,'iron',6)
    panel(-back+20,-17,mid-9,22,34,65,'graphite',4)
    tube(-back+50,0,mid,-depth,0,mid,22)
    tube(-depth-14,0,mid,-depth,0,mid,46,'dark')
    panel(-depth,-w*.31,bottom+.17*height,depth-18,w*.62,height*.66,'graphite',9)
    panel(-18,-w/2,bottom,16,w,height,'graphite',3)
    panel(-2,-w/2,bottom,1.65,w,height,'dark')
    screen_y=(w-active_w)/2
    border=6
    by=-w/2+border if portrait else -w/2+screen_y
    z0=bottom+(height-active_h)/2 if portrait else bottom+height-active_h-border
    panel(-.35,by,z0,.35,active_w,active_h,'night')
    if portrait:panel(-.34,w/2-6,mid-13,.34,1.6,26,'iron')
    else:panel(-.34,-13,bottom+5,.34,26,1.5,'iron')
    specs[key]['active']=[by,z0,active_w,active_h]
display('main',5310,812,0,612.5,356.55,49.99,596.74,335.66,843.45,272.84,145,47.16)
angle=30
display('right',5312+157.115*math.sin(math.radians(angle)),1135+157.115*math.cos(math.radians(angle)),angle,314.23,538.64,50.03,296.46,527.04,789,270,150,31.75,True)
# Removable monitor lamp and its independent rotary remote.
barx=5368;barz=1228
piece('bar',[5284,796,1200,32,32,9])
piece('bar',[5277,796,1165,9,32,35])
piece('bar',[5310,796,1196,4,32,4])
piece('bar',[5300,796,1209,58,32,20])
atelier.pole(parts['bar'],(barx,588,barz),(barx,1036,barz),11.5,'graphite',n=24)
piece('led-Р9',[5368,605,1213.5,8,414,3],'glow3500')
for z,r,h,m in [(760,32,10,'dark'),(770,33.25,23,'graphite'),(793,31,1,'iron')]:
    piece('dial',[5670-r,1330-r,z,r*2,r*2,h],m,'round',axis='z')
# Keep local control visible on wall above the left bank.
shift=[0,-1042,35]
O07=copy.deepcopy(v.base.index['O07'])
O07.update(y=328,h=1220,note='Над левыми розетками. Работа, поздняя работа, видеосвязь, выключить кабинет. У Р9 отдельный регулятор на столе.')
lights=copy.deepcopy(v.lights)
lamp=next(r for r in lights if r['code']=='Р9')
lamp.update(rect=parts['led-Р9'][0]['q'],origin=[5372,812,1211.5],length=414,flux_per_m=650,rated_lm=269.1)
lamp['params'].update(c4dDetAreaX=.008,c4dDetAreaY=.414,photoIntensityLumen=round(269.1*lamp['scenes'][1]/100,3))

dy=-63
for key in ('office-lamp','led-Р8'):
    for part in base[key]['parts']:part['q'][1]+=dy
r8=next(r for r in lights if r['code']=='Р8')
r8['origin'][1]+=dy
r8['rect']=base['led-Р8']['parts'][0]['q'].copy()
def footprint(p):
    if 'poly'in p:return p['poly']
    return v.plan(p['q'])
def static():
    for k,g in base.items():
        if k in replace or g['room']!=O:continue
        for p in g['parts']:yield k,p
    for k,g in v.el.shapes.items():
        if not k.startswith('O'):continue
        for p in g:
            q=p['q'].copy()
            if k=='O07':q[:3]=[a+b for a,b in zip(q,shift)]
            yield k,dict(q=q,c=p["c"])
def intersections():
    a=list(static());bad=set()
    for k,g in parts.items():
        for p in g:
            for ok,op in a:
                if v.el.cross(p['q'],op['q']) and footprint(p).intersection(footprint(op)).area>.02:
                    bad.add((k,ok))
        a.extend((k,p) for p in g)
    return bad
def check():
    bad=intersections()
    print('Contacts',bad)
    for k in ['main','right']:
        print(k,specs[k],footprint(parts[k][0]).bounds)
    print('clearances')
    for k,i in [('main','right'),('pad','right'),('main','port'),('right','port'),('pad','main')]:
        print(k,i,footprint(parts[k][0]).distance(footprint(parts[i][0])))
    for k in ('O06','O07'):
        p=O07 if k=='O07' else v.base.index[k]
        reach=v.el.bbox(p,400)
        print('Reach',k,[n for n,g in parts.items() if any(v.el.cross(reach,a['q']) for a in g)])
    print(len(parts),sum(map(len,parts.values())))
if __name__=='__main__':check()

