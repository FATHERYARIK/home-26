from verify12 import *
if __name__=='__main__':
 assert not (R/'fine').exists()
 (R/'fine').touch()
 with pen():
    o.switch([prev.lv['X'],prev.lv['W']],False)
    prev.assign([(e,'X') for e in ids('cart')])
    mmove([(e,(0,50,0))for e in ids('kettle')])
    checkedview()
 c('ChangeWindow',dict(windowType='3DModel'))
 checkedview()
 scenes()
 walk.cams['niche2']=((7870,6200,1440),(8040,7690,1200),77)
 walk.take(R,['wet','niche2','aisle','table','corner','wardrobe','vanity','work','chair','laundry','wc','out','bed'])
 print('vis',activecheck(),c('SaveProject'))
