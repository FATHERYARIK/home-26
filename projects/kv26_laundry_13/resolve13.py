from shots13 import *
def update():
 assert not (R/'resolved').exists()
 (R/'resolved').touch()
 with pen():
    set13()
    o.switch([layers['L'],layers['E'],prev.lv['X']],False)
    data=read('native13.json')
    prev.assign([(data['V13-Tall'].pop(),'X')])
    write('native13.json',data)
    shape(ids('guide-П6',[0]),lambda i,x,y,z:(x,y,min(z,92)))
    mmove([(data['V13-Hamper'+str(i)][4],(0,-1,0))for i in (1,2)])
    ann=read('../kv26_services_11/labels11.json')
    changed={}
    for key,off,x,y,tx,ty in [('L',35,5190,6610,5730,6150),('E',40,3285,5685.5,4070,5340)]:
        old=ann[key][off:off+5];a=details(old)[0]
        assert abs(a['details']['begCoordinate']['x']*1000+52-x)<.1
        prev.assign([(e,'X')for e in old])
        r=min(215/abs(tx-x),140/abs(ty-y))
        corners=[(x-52,y),(x,y-52),(x+52,y),(x,y+52),(x-52,y)]
        lines=[dict(begCoordinate=dict(x=u/1000,y=v/1000),endCoordinate=dict(x=w/1000,y=z/1000),floorInd=0,layerIndex=a['layerIndex'],linePenIndex=a['details']['linePenIndex'])for (u,v),(w,z)in list(zip(corners,corners[1:]))+[((x,y),(tx+(x-tx)*r,ty+(y-ty)*r))]]
        changed[key]=c('CreateLineElements',dict(linesData=lines))['elements']
    write('nodes13.json',changed)
    set13()
 c('ChangeWindow',dict(windowType='3DModel'))
 set13()
 print(c('SaveProject'))
def frame():
 walk.cams.update({'wall13':((3970,4720,1265),(3970,6230,1265),101),'wcfront':((5860,6010,1440),(5640,6830,720),109),'raised13':((3970,4720,1265),(3970,6230,1265),101)})
 set13('Шкаф внутри')
 walk.take(R,['raised13'])
 set13()
 walk.take(R,['wcfront','wall13'])
 print(c('SaveProject'))
if __name__=='__main__':update();frame()
