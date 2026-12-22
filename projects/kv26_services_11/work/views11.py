from nodes11 import *
import walk
o.views.HERE=R
def plans():
    c('ChangeWindow',dict(windowType='FloorPlan'))
    use('Тепло')
    c("FitInWindow",dict(elements=o.elements("Wall")))
    o.views.snap('planF')
    use('Осмотр')
    o.views.snap('planX')
def shots():
    c('ChangeWindow',dict(windowType='FloorPlan'))
    use('Сервис 3D')
    walk.cams.update({'boiler':((9020,1310,1330),(10770,485,1265),87),'panels':((9930,7910,1580),(11100,7970,1430),79),'washer':((4100,5010,955),(4070,6210,723),86),'climate':((3400,2520,1480),(3520,4430,1980),70)})
    walk.take(R,['boiler','panels','climate'])
    c('ChangeWindow',dict(windowType='FloorPlan'))
    use('Интерьер')
    walk.take(R,['washer','corner','kitchen'])
    print(c('SaveProject'))
if __name__=='__main__':plans();shots()
