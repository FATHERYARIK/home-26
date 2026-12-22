from verify12 import *
from ac import AC
def openings():
    safe()
    ac=AC()
    prop=ac.api('GetPropertyIds',dict(properties=[dict(type='BuiltIn',nonLocalizedName='General_ElementID')]))['properties'][0]['propertyId']
    rooms=['Вход','Уборная','Ванная','Спальня','Балкон','Коридор','Кабинет','Над проходом кухни','Спальня сбоку','Спальня у балкона','Кабинет','Кухня']
    names='Д1 Д2 Д3 Д5 Д6 П1 Д7 П3 ОК1 ОК2 ОК3 ОК4'.split()
    es=[e for ty in ('Door','Window')for e,a,g in room.read('before/'+ty+'.json')]
    before=details(es)
    assert all(a['id'] in ('ДВ - 002','ОК - 001',k) for k,a in zip(names,before,strict=True))
    res=ac.api('SetPropertyValuesOfElements',dict(elementPropertyValues=[dict(**e,propertyId=prop,propertyValue=dict(type='string',status='normal',value=k))for e,k in zip(es,names,strict=True)]))
    print(str(res)[:210])
    after=details(es)
    print([d['id'] for d in after])
    with (R/'openings.csv').open('w',encoding='utf-8-sig')as f:
        w=csv.writer(f,delimiter=';')
        w.writerow(['Марка','Где','Ширина по модели, мм','Высота по модели, мм','Примечание','GUID'])
        for k,n,e,a,b in zip(names,rooms,es,before,after,strict=True):
            assert b['id']==k and a['details']==b['details']
            p=b['details']
            w.writerow([k,n,round(1000*p['width'],1),round(1000*p['height'],1),{'Д5':'Ширина расчётная, нужен прямой замер','П3':'Вторая часть прохода. Рядом ещё 685 мм до потолка','Д7':'Проектный проём'}.get(k,'Сверить до заказа'),guid(e)])
    print(c('SaveProject'))
if __name__=='__main__':openings()
