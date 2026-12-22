from atlas11 import *
import walk
def refresh():
    with edit():
        book=read("labels11.json")
        o.check(c('DeleteElements',dict(elements=book.pop('F'))))
        write('labels11.json',book)
    draw()
def capture():
    c('ChangeWindow',dict(windowType='3DModel'))
    use('Сервис 3D')
    time.sleep(.6)
    actual=c("GetLayers",dict(attributeIds=[dict(attributeId=a["attributeId"]) for a in attr("Layer")]))["layers"]
    print([(a['name'],a['isHidden'])for a in actual if a['isHidden']!=state('Сервис 3D').get(a['name'],a['isHidden'])])
    walk.cams['access']=((8870,900,1390),(10750,440,1275),80)
    walk.cams['lower11']=((9480,420,615),(10790,285,620),79)
    walk.take(R,['access','lower11'])
    use('Интерьер')
    walk.take(R,['corner'])
    print(c('SaveProject'))
if __name__=='__main__':refresh();capture()
