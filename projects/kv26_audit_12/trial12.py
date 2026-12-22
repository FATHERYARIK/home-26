from verify12 import *
def sample():
 safe()
 scenes()
 walk.cams.update({'lunch':((9550,3680,1620),(9170,1450,650),82),'dry':((9670,2840,1440),(10310,1860,620),81),'both':((9750,3750,1450),(9590,1430,740),79),'access12':((7420,6400,1290),(8210,7420,1270),93),'morning':((2210,1960,1540),(4150,730,910),80)})
 walk.take(R,['tub','access12','morning','kitchen','lunch'])
 g=read('final.json')
 delta={k:(-450,0,0)for k in ['dining-chair-north','dining-chair-south']}
 delta.update({k:(-455,0,0)for k in ['dryer-front','dry-rack','dry-tray','dry-plates','dry-cups']})
 delta.update({'office-chair':(350,0,0),'vanity-chair':(-400,0,0)})
 es=[element(i) for i,v in g.items() if v['key']in delta]
 def loc():
    return {guid(e):np.array([a['details']['origin'][i]for i in 'xyz'])for e,a in zip(es,details(es),strict=True)}
 def move(q):
    c('ChangeWindow',dict(windowType='FloorPlan'))
    mmove(q)
    c('ChangeWindow',dict(windowType='3DModel'))
 old=c('GetSuspendGroupsMode')['suspendGroups']
 initial=loc()
 try:
    c('SetSuspendGroupsMode',dict(suspendGroups=True))
    move([(e,delta[g[guid(e)]['key']])for e in es])
    for a,v in loc().items():assert max(abs((v-initial[a])*1000-delta[g[a]['key']]))<.01
    walk.cams['morning2']=walk.cams['morning'];walk.cams['lunch2']=walk.cams['lunch'];walk.cams['work2']=walk.cams['work']
    walk.take(R,['dry','both','lunch2','morning2','work2'])
 finally:
    move([(element(i),list((initial[i]-v)*1000))for i,v in loc().items()if max(abs(v-initial[i]))>.000001])
    c('SetSuspendGroupsMode',dict(suspendGroups=old))
    assert all(max(abs(v-initial[i]))<.000001 for i,v in loc().items())
    print('restored',len(es),activecheck())
 checkedview()
 walk.take(R,['table'])
 print(c('SaveProject'))
if __name__=='__main__':sample()
