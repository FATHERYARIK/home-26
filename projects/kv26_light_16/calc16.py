from light16 import *
import estimate as em
from estimate import K,B as Bed,H,O
def calc():
 # Screens and cabinets are conservative boxes. No interreflections or daylight.
 data=read('current.json')
 boxes=[]
 for p in data.values():
    k=p['key'];v=np.array(p['box'])
    if (k!='L16-Visor' and k.startswith(('led-','guide-','fabric-','hang-','line-','pendant-','accent-','L16-','V14-Light','V13-Tall-doors','V13-Upper-doors'))or k in ('Wall','Door','Window','Slab','Morph','quartz','bar','office-lamp','bedroom-lamp','monitor-bar','V14-Books','V14-Awards','V14-Objects')):continue
    if max(v[3:]-v[:3])<135:continue
    boxes.append((v[:3],v[3:]))
 hallmask=[(np.array([5100,5786,0]),np.array([9089,8450,2540]))]
 screens=[(np.array([9025,1670,750]),np.array([9035,1680,891]))]
 checks=[
 (K,'Нарезка',[10570,1460,902],[10900,2110,902],1),
 (K,'Мойка',[10625,2205,902],[10940,2525,902],1),
 (K,'Варочная поверхность',[10600,1115,910],[11000,1385,910],1),
 (K,'У СВЧ',[10560,2667,902],[11025,3020,902],5),
 (K,'Стол у окна',[8970,1300,752],[9270,1570,752],4),
 (K,'Стол у дивана',[8970,1780,752],[9270,2050,752],4),
 (K,'Стол у кухни',[9290,1540,752],[9560,1810,752],4),
 (O,'Клавиатура днём',[5540,649,786],[5681,975,786],1),
 (O,'Клавиатура поздно',[5540,649,786],[5681,975,786],6),
 (Bed,'Стол спальни',[290,340,810],[925,640,810],1),
 (Bed,'Книга на кровати',[3450,1695,698],[3630,1925,698],8),
 (Bed,'Долгое чтение',[3450,1695,698],[3630,1925,698],13),
 (H,'Прихожая',[9930,6100,12],[10740,8020,12],1),
 (H,'Коридор',[5270,4800,12],[9700,5460,12],1),
 ('36','Перед стиркой',[3420,4960,12],[4510,5720,12],12),
 ('36','Средняя полка',[4035,5990,1032],[4565,6020,1032],12),
 ('38','Ванная у зеркала',[7010,6570,1400],[7010,6800,1770],10,[-1,0,0]),
 ('38','Ванная, пол',[6950,6100,12],[7960,7220,12],1),
 ('37','Уборная, пол',[5545,6050,12],[6090,6650,12],1)]
 result=[]
 for room,name,a,b,i,*vec in checks:
    P=em.make_points(a,b)
    if name=='Ванная, пол':
        basket=np.array([p['box'] for p in data.values() if p['key']=='Bath16-Basket'])
        occupied=((P[:,:2]>=basket[:,:2].min(0)) & (P[:,:2]<=basket[:,3:5].max(0))).all(1)
        P=P[~occupied]
        print('Под корзиной',sum(occupied))
    lights=[q for q in o.lights if q['room']==room]
    coeff=em.matrix(P,np.array(vec[0] if vec else [0,0,1]),lights,boxes+(screens if room==K else hallmask if room==H else []))*.8
    e=coeff@np.array([l['scenes'] for l in lights])/100
    print(name, round(e[:,i].mean()),round(e[:,i].min()),'evening',round(e[:,2].mean()))
    result.append(dict(name=name,i=i,grid=[a,b],mean=e.mean(0).round(1).tolist(),low=e.min(0).round(1).tolist(),high=e.max(0).round(1).tolist(),values=e[:,i].round().astype(int).tolist()))
 write('estimate.json',result)
if __name__=='__main__':calc()
