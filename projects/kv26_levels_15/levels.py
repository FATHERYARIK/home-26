import bridge
from living import *
import csv,inspect
A=bridge.A
with (A/'points.csv').open(encoding='utf-8-sig') as file:header,*rows=csv.reader(file,delimiter=';')
old={r[0]:r for r in rows}
base=read('../kv26_electrical_06/native.json')
sets={k:ids(k) or base.get(k,[]) for k in old}
def survey(filename):
 safe()
 layer={i:l for l,i in prev.idx().items()}
 data={}
 flat=[(k,j,e)for k,es in sets.items()for j,e in enumerate(es)]
 for batch in build10.chunks(flat,45):
    es=[e for k,j,e in batch]
    for (k,j,e),d,b in zip(batch,details(es),geom(es),strict=True):
        a=np.array([list(v.values())for bb in b['bodies'] for v in bb['vertices']])*1000
        assert len(a),(k,j)
        data[guid(e)]=dict(key=k,i=j,layer=layer[d['layerIndex']],box=np.r_[a.min(0),a.max(0)].round(3).tolist())
 write(filename,data)
 print('survey',len(data))
 return data
def center(t):
 x,y,z,X,Y,Z=t['box'];return [(x+X)/2,(y+Y)/2,(z+Z)/2]
def face(data,k):
 return data[guid(sets[k][0])]
def compare(data,rows):
 for r in rows:
    k=r[0];b=face(data,k);x,y,z=center(b);i=int(r[8]in ('влево','вправо'))
    delta=np.array([x,y,z])-np.array(r[5:8],float)
    if abs(delta[i])>.2 or abs(delta[2])>.1 or abs(delta[1-i])>12:print(k,b['box'],delta)
if __name__=='__main__':
 print('bad',[(k,len(es),old[k][-1][:5])for k,es in sets.items()if not es or guid(es[0])!=old[k][-1]])
 print(sum(map(len,sets.values())))
 compare(survey('before.json'),rows)
levels={
955:'K10 K12 K20 K21 B05 B16 O01 O13 H01 H06 H10 H11 H14 H15 C01 C02 C03 C04 C05 C06 W01 A01 K22 K23',
400:'K13 K17 B10 B11 B14 L01 O03 O04 O05 O14 H03 H12',
1450:'K16 B06 O02 H13 W02 A02 H02',
995:'K01 K02 O10 O11',
920:'B12 B13 O06',
885:'B08 B09 B02 B04',
775:'B01 B03',
520:'K14 K15',
825:'O08 O09',
650:'K11 O12 H09 B07',
1200:'K09 O07',
}
def targets():
 return {k:h for h,ks in levels.items()for k in ks.split()}
def predicted(lv=None):
 data=deepcopy(orig)
 for g,t in read('before.json').items():
    k=t['key']
    dz=(targets()if lv==None else lv).get(k,float(old[k][7]))-float(old[k][7])
    t['box'][2]+=dz;t['box'][5]+=dz
    data[g]=t
 return data
def envelope(d,k,reach=220,margin=0):
 x,y,z,X,Y,Z=face(d,k)['box']
 n=old[k][8]
 if n=='влево':return [x-reach,y-margin,z-margin,x,Y+margin,Z+margin]
 if n=='вправо':return [X,y-margin,z-margin,X+reach,Y+margin,Z+margin]
 if n=='вниз':return [x-margin,y-reach,z-margin,X+margin,y,Z+margin]
 return [x-margin,Y,z-margin,X+margin,Y+reach,Z+margin]
def front(d,reach=220,margin=0,extra=False):
 ks=[k for k in old if old[k][4]!='Согласовать' or k in ('B16','L01','K02')]
 groups=list(d.values())
 bounds=np.array([p['box']for p in groups])
 hit={}
 for k in ks:
    b=envelope(d,k,reach,margin)
    idx=np.where(np.all(np.minimum(bounds[:,3:],b[3:])-np.maximum(bounds[:,:3],b[:3])>.01,axis=1))[0]
    li=[groups[i]for i in idx if groups[i]['key']not in (k,'Wall','Slab','quartz','Window') and (groups[i]['key'] not in old or old[groups[i]['key']][4]!='Согласовать')]
    if li:hit[k]=sorted(set((v['key'],v['i'])if extra else v['key']for v in li))
 return hit
offsets={'B12':(0,24),'B13':(0,24),'K09':(0,-40),'K17':(-120,0),'H06':(0,-20),'K13':(0,53),'O13':(0,-175),'B09':(0,-59.5),'H07':(0,-90)}
def delta(k):
 r=old[k]
 return (*offsets.get(k,(0,0)),targets().get(k,float(r[7]))-float(r[7]))
def trial():
 d=predicted()
 for t in d.values():
    k=t['key']
    x,y=offsets.get(k,(0,0))
    if k=='vanity' and t['i']>=3:y=-130
    if k=='office-coffee':y=-28
    if k=='office-bookcase' and 58<=t['i']<=62:y=20
    t['box']=(np.array(t['box'])+[x,y,0]*2).tolist()
 return d
def testmargin(d):
 for gap in [0,20,35]:
    print(gap, {k:[s for s in ss if s not in old]for k,ss in front(d,300,gap).items()if any(s not in old for s in ss)})
def backs(d):
 for k in targets():
    b=face(d,k)['box'];n=old[k][8];i=int(n in ['вниз','вверх'])
    a=1 if n in ['вниз','влево'] else -1
    co=b[i+3]if a==1 else b[i]
    support=[]
    for v in d.values():
        if v['key']in old:continue
        t=v['box']
        if t[1-i]<=b[1-i]+.2 and t[4-i]>=b[4-i]-.2 and t[2]<=b[2]+.2 and t[5]>=b[5]-.2 and t[i]-.8<=co<=t[i+3]+.8:support.append(v['key'])
    if not support:print('back?',k,b)
cams15={'entrance':((10760,8030,1320),(9840,8130,992),90),'switch':((9850,5430,1210),(10790,4365,960),70),'night':((3170,1070,1050),(4620,930,855),67),'sofa':((8820,1480,1280),(8170,3880,980),76),'hall':((8510,5530,1140),(8480,4360,945),83),'coffee':((6720,3540,1240),(5190,3600,1060),66),'desk':((1280,1210,1180),(305,315,761),82),'kitchen':((9910,2240,1410),(11080,1770,1090),75),'laundry':((4420,5200,1300),(3285,5350,935),72),'office':((6620,1030,1090),(5120,601,814),77),'bath':((6570,4650,1210),(6490,5785,1150),70)}
walk.cams.update(cams15)
def capture(name,keys=cams15):
 shots(name,keys)
def redo_lines():
 z=desk.v.el.layerset['Z'];i=prev.idx()[z]
 book=read('../kv26_electrical_06/labels.json')
 refs=[];new=[]
 for k,(dx,dy)in offsets.items():
    j=next(j for j,p in enumerate(desk.v.base.ps) if p['code']==k)
    refs.append(book[j])
    t=details([book[j]])[0];a=t['details'];x,y=map(float,old[k][5:7])
    assert t['layerIndex']==i and abs(a['begCoordinate']['x']*1000-x)<.1 and abs(a['begCoordinate']['y']*1000-y)<.1
    new.append(dict(begCoordinate=dict(x=(x+dx)/1000,y=(y+dy)/1000),endCoordinate=a['endCoordinate'],floorInd=0,layerIndex=i,linePenIndex=a['linePenIndex']))
 es=c('CreateLineElements',dict(linesData=new))['elements']
 assert len(es)==len(new)and all('elementId'in e for e in es)
 write('leaders.json',dict(zip(offsets,es)))
 prev.assign([(e,'X')for e in refs])
def change():
 safe()
 assert not (R/'started').exists()
 assert read('before.json')==survey('check-start.json')
 (R/'started').touch()
 with pen():
    set13()
    o.switch([desk.v.el.layerset[k] for k in ('R','Z')]+[prev.lv['X']],False)
    li=[(e,delta(k)) for k,es in sets.items()if any(delta(k))for e in es]+[(e,(0,-130,0))for e in ids('vanity',[3,4,5,6,7])]
    print('parts',len(li))
    mmove(li)
    redo_lines()
    set13()
    exec(inspect.getsource(combos14).replace('КВ26 • 14 • ','КВ26 • 15 • ').replace('def combos14','def combos15')+'\ncombos15()',globals())
 print(c('SaveProject'))
