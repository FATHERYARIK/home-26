from scene import *
from copy import deepcopy
orig={a['index']:a for a in json.loads((root/'before/attributes.json').read_text())}
def rgb(s):return dict(zip(('red','green','blue'),[v/255 for v in bytes.fromhex(s)]))
plans={}
def plan(key,title,col,pattern='',size=(1,1),spec=1,shine=220,ambient=84,diffuse=86,turn=False,metal=False):
    if isinstance(key,int):
        a=deepcopy(orig[key]);a.pop('index')
        assert not a.get('texture',{}).get('name')
    else:a=dict(name='КВ26 • 09 • '+title)
    a.update(materialType='Metal' if metal else 'General' if pattern or spec>1 else 'Matte',
             ambientReflection=ambient,diffuseReflection=diffuse,specularReflection=spec,shine=shine,
             surfaceColor=rgb(col),specularColor=rgb('f9f7f2'))
    if pattern:
        a['texture']=dict(name='kv09_'+pattern,xSize=size[0],ySize=size[1],rotationAngle=math.pi/2 if turn else 0)
    plans[key]=a
for k,t,color,tex in [('cask','Дуб карамель','ba8e6d','cask'),('smoke','Дуб дымчатый','8d654e','smoke'),('natural','Дуб натуральный','c49f7e','natural')]:
    plan(k,t+' • вдоль высоты',color,tex,(1.65,2.64),5,700)
    plan(k+'H',t+' • поперёк',color,tex,(1.65,2.64),5,700,turn=True)
for i,color in enumerate(['dec09f','e2c4a4','dbbd9b']):
    plan('grain'+str(i),'Кварцевая плитка • пшеничный дуб '+str(i+1),color,'grain'+str(i),(1.24,1.984),3,430,89,88)
plan('wall','Тёплый фарфор • стены','f7f2e8','lime',(1.46,1.46),1,120,87,91)
plan('bath','Светлый известняк • санузлы','e8dccc','pearl',(2.38,1.36),5,490,87,90)
plan('linen','Диван • натуральный лён','dacabB','linen',(.53,.53))
plan('stone','Травертин • тумбы','e8dccc','pearl',(1.75,1.0),6,840)
plan(145,'','f8f4ed','ivory',(2.80,1.60),9,1350,86,89)
for i,col,tex,side in [(147,'ece2d1','mist',1.25),(149,'83927a','wool',.52),(150,'dec9b3','oat',.57),(151,'a86d4b','saddle',.27),(153,'f5edde','boucle',.49),(154,'a0a892','sage',1.16),(158,'c4ab92','sisal',.65),(159,'595651','flannel',.32)]:
    plan(i,'',col,tex,(side,side),6 if i==151 else 1,670 if i==151 else 140)
for i,col,s,b in [(136,'fdfcf9',1,90),(140,'be9f80',1,100),(142,'fffdf9',3,420),(143,'53443c',8,900),(144,'2a2a2b',6,890),(146,'252b30',27,3400),(152,'c99d68',22,1600),(155,'1a262b',8,1850),(156,'c57554',7,650)]:
    plan(i,'',col,spec=s,shine=b,ambient=90 if i in (136,142) else 84,diffuse=90 if i in (136,142) else 85,metal=i in (152,143))
plan('glaze','Глазурь • белый фарфор','fffefa',spec=16,shine=2300,ambient=92,diffuse=91)
plan('bowl','Фарфор • внутри чаши','e1e1dd',spec=13,shine=2100,ambient=86,diffuse=87)
def current():
    m={a['name']:a for a in surfaces()}
    return {k:m[x['name']] for k,x in plans.items() if x['name'] in m}
def verify():
    m=current()
    for k,x in plans.items():
        r=m[k]
        if 'attributeId'in x:assert r['attributeId']==x['attributeId']
        if 'texture'in x:
            for f in ('name','xSize','ySize','rotationAngle'):
                t=x['texture'][f];v=r['texture'][f]
                assert v==t or (f!='name' and abs(v-t)<.00001),(k,f,t,v)
        assert all(r[q]==x[q] for q in ('ambientReflection','specularReflection','diffuseReflection','shine')),(k,r)
    return m
if __name__=='__main__':
    safe()
    resp=c('CreateSurfaces',dict(surfaceDataArray=list(plans.values()),overwriteExisting=True))
    print(len(resp['attributeIds']))
    save('palette.json',verify())
    print(c('SaveProject'))
