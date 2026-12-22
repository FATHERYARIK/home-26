from layout13 import *
walk.cams.update({'wide13':((4040,4740,1340),(4000,6100,1280),90),'inside13':((4020,4720,1290),(4020,6160,1240),89),'left13':((4585,5310,1170),(3285,5320,960),69),'wc13':((6010,6520,1290),(5240,6300,415),101),'wcwide':((5820,5980,1490),(5540,6870,520),108),'bins':((3810,5100,1150),(4290,6270,645),75),'side13':((4520,4820,1310),(3660,5710,1200),93)})
def capture():
 safe();c('ChangeWindow',dict(windowType='3DModel'))
 set13('Шкаф внутри')
 walk.take(R,['bins','inside13'])
 set13()
 walk.take(R,['left13','wc13','wcwide','side13','wide13'])
 print(c('SaveProject'))
if __name__=='__main__':capture()
