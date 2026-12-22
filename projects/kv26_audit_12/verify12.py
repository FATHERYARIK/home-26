from rev12 import *
def activecheck():
 cur=c('GetLayers',dict(attributeIds=[dict(attributeId=a['attributeId'])for a in attr('Layer')]))['layers']
 return [(a['name'],a['isHidden'])for a in cur if a['isHidden']!=dict(modes12())['Интерьер'].get(a['name'],a['isHidden'])]
def checkedview():
 select12()
 c("RebuildView")
 print('visibility',activecheck())
 assert not activecheck()
def check_model():
 data=read('measured.json')
 data12=read('new12.json')
 for k,es in data12.items():
    for i,e in enumerate(es):
        g=guid(e);data[g].update(key=k,i=i)
    assert all(a['details']['body']['isClosed']for a in details(es))
 for t in ['Door','Wall','Window','Slab']:
    saved=room.read('before/'+t+'.json')
    assert [a['details']for e,a,g in saved]==[a['details']for a in details([e for e,a,g in saved])],t
 print('door sweep',qa.sweep(data),'outlets',qa.points(data,220))
 delta=sorted(set(map(tuple,read('after-clash.json')))-set(map(tuple,read('before-clash.json'))))
 print('new pairs',len(delta),[[(data[g]['key'],data[g]['i'])for g in row]for row in delta[:12]])
 for k in ['dining','kettle','cat-water','cart','B07','bath-niche-storage','dining-chair-north','dining-chair-south']:
    b=[a['box']for a in data.values()if a['key']==k]
    print(k,len(b),list(map(float,np.r_[np.min(b,0)[:3],np.max(b,0)[3:]]))if b else '-')
 print('layer differences',activecheck())
 write('actual.json',data)
 o.lighting.test()
if __name__=='__main__':check_model()
