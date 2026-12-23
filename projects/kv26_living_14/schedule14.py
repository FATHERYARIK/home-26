from living import *
import csv
def table(name,rows):
 with (R/name).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,delimiter=';').writerows(rows)
def loadtable(name):
 with (U/name).open(encoding='utf-8-sig')as f:return list(csv.reader(f,delimiter=';'))
def schedule():
 rows=loadtable('points.csv')
 for row in rows:
    k=row[0]
    if k in hall:row[5],row[7]=hall[k]
    if k=='K11':row[2]='У торца шезлонга';row[12]='Дополнительная точка у ног. У спинки предусмотрены K22 и K23.'
    if k=='H11':row[11]='П8';row[12]='Подсветка четырёх полок. Потолочный акцент П4 остаётся на H01 и H15.'
    if k=='H15':row[11]+=' П8'
 for k,x in power.items():
    name='Слева над диваном' if k=='K22' else 'Справа над диваном'
    rows.append([k,'Кухня и гостиная',name,'230 В + USB-C','Питание',x,3965,955,'вниз',157,86,'','Центр на 125 мм выше спинки. Проверить глубину блока в панели и доступ с подушками выбранного дивана.',guid(read('power14.json')[k][0])])
 table('points.csv',rows)
 rows=loadtable('controls.csv')
 for row in rows:
    if row[0]=='П4':row[1:3]=['Акцент на стене прихожей','H01']
 rows.append(['П8','Подсветка четырёх полок','H11','H15',*o.lights[-1]['scenes']])
 table('controls.csv',rows)
 rows=loadtable('openings.csv')
 for row in rows:
    if row[0]=='П3':row[:]=['Проход','Кухня и прихожая',1385,2540,'От чистого пола до проектного полотна. Проём П3 и участок стены над ним удалены из эскиза.','']
 table('openings.csv',rows)
 rows=loadtable('services.csv')
 for row in rows:
    if row[0]=='F4':row[1]=8600
 table('services.csv',rows)
 d=read('../kv26_laundry_13/atlas.json')
 for a in d['marks']:
    if a[0]=='F4':a[1]=8600
 for i in [2,3]:d['rooms'][i]=list(cut(sh.Polygon(d['rooms'][i]),i==2).exterior.coords)
 d['exclude'].remove([8015,4370,8875,4585])
 d['exclude']+=[[7240,4090,8045,4365],[7240,3965,9165,4015]]
 mask=sh.union_all([box(*q)for q in d['exclude']])
 heat=defaultdict(list)
 for code,poly in zip(['F1','F4','F4','F3','F2','F5','F6'],d['rooms']):
    for part in sh.get_parts(sh.Polygon(poly).difference(mask).buffer(-100,join_style=2)):
        if part.area>200000:heat[code].append(part)
 d.update(heat={k:[sh.to_geojson(p)for p in polys]for k,polys in heat.items()},area={k:round(sum(p.area for p in polys)/1e6,2)for k,polys in heat.items()})
 write('atlas.json',d)
 print(d['area'])
 return d,heat
def field(d,heat):
 safe()
 assert not (R/'field14.json').exists()
 old=read('../kv26_services_11/labels11.json')['F'][:-15]
 li=prev.idx()[layers['F']]
 lines=[]
 def path(coords):
    for (x,y),(a,b) in zip(coords,coords[1:]):
        if abs(x-a)+abs(y-b)>=1:lines.append(dict(begCoordinate=dict(x=x/1000,y=y/1000),endCoordinate=dict(x=a/1000,y=b/1000),floorInd=0,layerIndex=li,linePenIndex=6))
 for k,x,y,a,b,t,n in d['marks']:
    if k[0]!='F':continue
    path([(x-52,y),(x,y-52),(x+52,y),(x,y+52),(x-52,y)])
    r=min(215/max(1,abs(x-a)),140/max(1,abs(y-b)))
    path([(x,y),(a+(x-a)*r,b+(y-b)*r)])
 for ps in heat.values():
    for p in ps:
        for ring in [p.exterior,*p.interiors]:path(list(ring.coords))
        for dx in range(-9000,11500,392):
            for z in sh.get_parts(p.intersection(sh.LineString([(dx,0),(dx+9200,9200)]))):
                if z.length>25:path(list(z.coords))
 with pen():
    set13()
    o.switch([layers['F'],prev.lv['X']],False)
    assert all(a['layerIndex']==li and a['type']=='Line' for a in details(old))
    new=c('CreateLineElements',dict(linesData=lines))['elements']
    assert len(new)==len(lines)and all('elementId'in e for e in new)
    write('field14.json',new)
    prev.assign([(e,'X')for e in old])
    set13()
 shots('after',['wide14'])
 print(c('SaveProject'))
if __name__=='__main__':field(*schedule())
