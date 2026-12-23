import bridge
from living import *
import inspect,math,csv
F=bridge.F
B,C=qa.B,qa.C
original=read('../kv26_levels_15/lights.json')
NAMES=['День','Работа','Вечер','Ночь','Ужин','Разогрев','Поздняя работа','Сон','Чтение в спальне','Пришли домой','У зеркала','Кино','Постирочная','Книга · общий свет']
# Existing dimmer values in percent. Separate local fixtures are simulated manually.
extra=[
 {'С5':20,'С3':8,'С12':10,'С14':9,'С15':100,'П6':6},
 {'П1':35,'П3':28,'П5':25,'П6':12,'П7':12,'П8':38,'П9':100,'К5':12,'К9':12},
 {'В1':48,'В2':85,'В3':10,'П1':10,'П7':10},
 {'К5':19,'К9':9,'П7':8,'П8':12,'П6':7},
 {'П2':100,'П1':30,'П6':12,'П10':100,'П7':10}, {'С1':88,'С2':76,'С5':60,'С8':25,'С15':100}]
updates={'К1':{5:78},'К6':{2:9,4:32},'К10':{4:40},'К2':{2:6},'П1':{2:5},'П8':{2:25},'В1':{2:8,3:3},'В2':{2:8},'В3':{2:22},'Т1':{2:10,3:3},'Т2':{2:24},'Р9':{6:88},'Р2':{6:9},'Р4':{6:5},'С9':{2:8}}
bars={'П9':('26-32','У крючков прихожей',10949,7110,2180,True),'П10':('36','Бельевой шкаф',4300,5993,1380,False),'Р10':('26-34','Стена за мониторами',5181,974,1750,True)}
local={'К11':('Konstsmide Lille mini','касание'), 'С15':('Varta Book Light','кнопка на клипсе'),'П9':('Yeelight A40','вручную или датчик'),'П10':('Yeelight A40','датчик при открытии'),'Р10':('Yeelight A40','вручную, без датчика')}
def setup():
 assert len(o.lights)==len(original)==59
 assert o.lighting.schedule()==[{k:v for k,v in q.items()if k!='elementId'}for q in original]
 for q in o.lights:
    q['scenes']=q['scenes'].copy()
    for i,t in updates.get(q['code'],{}).items():q['scenes'][i]=t
 def area(k,room,name,x,y,z,w,d,lm,sc,angle=120):
    q=deepcopy(next(t for t in o.lights if t['code']=='П6'))
    q.pop('elementId',None)
    q.update(code=k,title=name,room=room,origin=[x,y,z],rect=[x-w/2,y-d/2,z+2,w,d,1],kelvin=2700,scenes=sc,length=max(w,d),flux_per_m=lm*1000/max(w,d),rated_lm=lm,beam_fwhm=angle)
    q['params'].update(c4dDetAreaX=w/1000,c4dDetAreaY=d/1000,gs_color_green=.75,gs_color_blue=.48)
    o.lighting.set_level(q,1)
    o.lights.append(q)
 for k,(room,name,x,y,z,along)in bars.items():
    sc=[0]*8
    if k=='Р10':sc[6]=15
    area(k,room,name,x,y,z-14,18 if along else 348,348 if along else 18,90,sc)
 area('К11','26-33','Лампа на обеденном столе',9290,650,890,54,54,100,[0,0,18,0,35,0,0,0])
 q=deepcopy(next(t for t in o.lights if t['code']=='Р4'))
 q.pop('elementId',None)
 q.update(code='С15',room='26-35',title='Свет на книгу',origin=[3540,1810,854],target=[3540,1810,697],rect=[3534,1804,854,12,12,0],kelvin=4000,lumens=9,rated_lm=9,scenes=[0]*8,beam=96)
 q['params'].update(gs_color_green=.92,gs_color_blue=.8,targetPosX=0,targetPosY=0,targetPosZ=-.157,c4dDetOuterAngle=math.radians(96),c4dDetInnerAngle=math.radians(52.8))
 o.lighting.set_level(q,1)
 o.lights.append(q)
 for q in o.lights:q['scenes']+=[s.get(q['code'],0)for s in extra]
setup()
if (R/'table-clearance.json').exists():
    for q,saved in zip(o.lights,read('lights.json'),strict=True):
        if q['code']=='К11':
            for k in ['origin','rect']:q[k]=saved[k]
        if q['code']=='К10':
            for k in ['origin','target','rect']:q[k]=saved[k]
            for param in ('targetPosX','targetPosY','targetPosZ'):q['params'][param]=saved['params'][param]
def geometry():
 def start(name):qa.start('L16-'+name,'J')
 def turn(x,y,z,profile,m):
    theta=np.arange(36)*np.pi/18;a=[]
    qa.atelier.mesh(a,[[[x+r*np.cos(t),y+r*np.sin(t),z+h] for t in theta]for h,r in profile],m)
    qa.groups[qa.start.__globals__['name']].append(dict(q=a[0]['q'],rings=a[0]['rings'],m=m))
 # 75 x 200. Shade, foot and soft ring. Simplified furniture object.
 start('К11')
 x,y,z=9290,650,750
 turn(x,y,z,[(0,32),(1,36),(3,37.5),(7,37.5),(9,35),(10,13),(13,7),(16,5),(139,5)],158)
 turn(x,y,z,[(139,6),(142,9),(146,9)],152)
 turn(x,y,z,[(142,31),(144,34),(147,34)],161)
 turn(x,y,z,[(145,37.5),(148,37.5),(196,26),(199,24),(200,21)],158)
 C(x-7,y-7,z+200-0.1,14,14,.1,152)
 for k,(_,_,x,y,z,along)in bars.items():
    start(k)
    def rect(u,v,t,w,h,d,m,r):
        a,b=(h,w)if along else(w,h)
        X,Y=(v,u)if along else(u,v)
        B(x+X-a/2,y+Y-b/2,z-t-d,a,b,d,m,r)
    for u in [-143,143]:rect(u,0,0,35,25,2,144,3)
    rect(0,0,2,400,40,9,144,6)
    rect(0,0,11,348,18,1,161,5)
    for u,m in [(-186,160),(186,143)]:
        C(x-6+(0 if along else u),y-6+(u if along else 0),z-13,12,12,2,m)
 # Open book resting on the duvet, clipped at the far end.
 start('С15')
 x,y,z=3540,1810,675
 B(x-111,y-147,z,222,294,3,149,4)
 for i in (-1,1):
    Y=y+72*i
    B(x-107,Y-69,z+3,214,138,16,157,2)
    B(x-107,Y-69,z+19,214,138,2,153,2)
    for j in range(14):
        B(x-78+j*12,Y-52,z+21,1,78 if j in (4,13)else 103,.2,158)
 B(x-121,y-16,z+21,52,32,10,144,4)
 B(x-123,y-14,z+1,11,28,20,144,3)
 B(x-120,y-12,z+31,42,24,4,143,3)
 C(x-93,y-6,z+35,12,12,2,152)
 path=[(x-110,y,z+35),(x-110,y,z+125),(x-104,y,z+147),(x-92,y,z+165),(x-73,y,z+178),(x-52,y,z+187),(x-8,y,z+187)]
 for a,b in zip(path,path[1:]):qa.rail(a,b,3.3,144)
 C(x-11,y-11,z+182,22,22,12,144)
 C(x-8,y-8,z+181,16,16,1,161)
 return {k:v for k,v in qa.groups.items()if k.startswith('L16-')}
def preset(i):
 import lightplan
 lightplan.NAMES=NAMES
 o.lighting.preset(i)
def build():
 safe()
 assert not (R/'started').exists()
 assert len(o.elements('Lamp'))==59
 assert all({**a,'scenes':b['scenes']}==b for a,b in zip(o.lighting.schedule()[:59],[{k:v for k,v in q.items()if k!='elementId'}for q in original]))
 (R/'started').touch()
 with pen():
    set13()
    groups=geometry()
    idx=prev.idx()[prev.n.layers['J']]
    blocks=defaultdict(list)
    for batch in build10.chunks([(k,p)for k,v in groups.items()for p in v],25):
        es=c('CreateMorphs',dict(morphsData=[build10.payload(p)for k,p in batch]))['elements']
        assert all('elementId'in e for e in es),es
        for (k,p),e in zip(batch,es,strict=True):blocks[k].append(e)
        write('native16.json',blocks)
        o.check(c('SetDetailsOfElements',dict(elementsWithDetails=[dict(**e,details=dict(layerIndex=idx))for e in es])))
    print('groups',len(c('CreateGroups',dict(elementGroups=[dict(elements=v) for v in blocks.values()]))['groupGuids']))
    o.lighting.generate()
    set13()
    exec(inspect.getsource(combos14).replace('КВ26 • 14 • ','КВ26 • 16 • ').replace('def combos14','def combos16')+'\ncombos16()',globals())
 print(c('SaveProject'))
if __name__=='__main__':build()
