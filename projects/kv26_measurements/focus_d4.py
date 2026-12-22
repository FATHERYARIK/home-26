"""Показ первого замера на плане обмерной копии. Размеры БТИ для сверки."""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / 'tools'), str(HERE.parent / 'kv26_bendery')]
from ac import AC
from build import LAYER, plan_view

TARGET = HERE / 'kv26_measurements.pln'
NAME = 'КВ26 - Обмер С01 - Д4 (до уточнения)'
FILE = HERE / 'focus_d4.json'

def pt(x, y):
    return {'x': x / 1000, 'y': y / 1000}

def main():
    ac = AC()
    call = ac.tapir
    def guard():
        if Path(call('GetProjectInfo')['projectPath']).resolve() != TARGET:
            raise RuntimeError('Откройте обмерную копию')
    guard()
    def layers():
        return {v['name'].strip(): v['index'] for v in call('GetAttributesByType', {'attributeType':'Layer'})['attributes']}
    def details(kind):
        items = call('GetElementsByType', {'elementType':kind})['elements']
        return [(e['elementId'], row['details']) for e,row in zip(items,call('GetDetailsOfElements',{'elements':items})['detailsOfElements'],strict=True)]
    def mm(d):
        return round(1000*d)
    if not FILE.exists():
        call('ChangeWindow', {'navigatorItemId':plan_view(ac)})
        (owner,w), = [(e,v) for e,v in details('Wall') if mm(v['endCoordinate']['x'])==11185 and mm(v['endCoordinate']['y'])==4260 and mm(v['begCoordinate']['y'])==4260]
        (door,d), = [(e,v) for e,v in details('Door') if v['ownerElementId']==owner]
        center = w['begCoordinate']['x']+d['centerOffset']
        x1,x2 = mm(center-d['width']/2),mm(center+d['width']/2)
        y0 = mm(w['begCoordinate']['y'])
        y = y0 + mm(w['begThickness'])
        print('Границы Д4',x1,x2,y0,y)
        if (x1,x2,y0,y)!=(9465,10360,4260,4365) or NAME in layers():
            raise RuntimeError('Проверьте положение двери или существующую разметку')
        guard()
        call('CreateLayers',{'layerDataArray':[{'name':NAME,'isHidden':False}]+[{'name':LAYER[k],'isHidden':True} for k in ('dimension','zone','hotspot')], 'overwriteExisting':True})
        layer=layers()[NAME]
        state={'door':door,'wall':owner,'layer':layer}
        def record(key,entries):
            state[key]=entries
            FILE.write_text(json.dumps(state,indent=2))
        tags=[]
        def tag(x,y,value,size,frame=False):
            style=dict(height=size,anchor='MiddleMiddle',justification='Center',fontName='Arial',penIndex=1,bold=True)
            if frame:
                style.update(usedContour=True,contourPenIndex=1,contourOffset=0.65)
            tags.append(dict(coordinate=dict(pt(x,y),z=0),text=value,style=style,floorIndex=0,layerIndex=layer))
        tag(9912,4930,'А',2.5,True)
        tag(10755,4930,'Б',2.5,True)
        tag(9190,3800,'В',2.5,True)
        tag(9950,5350,'С01   /   ПРИХОЖАЯ',2.15)
        tag(9900,3860,'Д4',2.25)
        tag(9900,3140,'КУХНЯ',2.15)
        record('tags',call('CreateTexts',{'textsData':tags})['elements'])
        points=[(x1,y),(x2,y),(11150,y),(9320,y0),(9320,y),(8480,5510),(11760,2950)]
        record('points',call('CreateHotspots',{'hotspotsData':[dict(position=pt(*p),floorInd=0,layerIndex=layer) for p in points]})['elements'])
        def dimension(ref,dx,dy,ids):
            return dict(referencePoint=pt(*ref),direction=dict(x=dx,y=dy),floorIndex=0,witnessPoints=[{'elementId':state['points'][i]['elementId']} for i in ids])
        dims=[dimension((x1,4620),1,0,[0,1,2]),dimension((9250,y0),0,1,[3,4])]
        record('dims',call('CreateAssociativeDimensions',{'dimensionsData':dims})['elements'])
    state=json.loads(FILE.read_text())
    guard()
    if not state.get('placed'):
        def visibility(hide):
            call('CreateLayers', {'layerDataArray':[{'name':LAYER['dimension'],'isHidden':hide}], 'overwriteExisting':True})
        visibility(False)
        moves = [{'elementId':e['elementId'],'details':{'layerIndex':state['layer']}} for e in state['dims']]
        result = call('SetDetailsOfElements',{'elementsWithDetails':moves})
        print(result)
        if all(item['success'] for item in result['executionResults']):
            visibility(True)
            state['placed']=True
            FILE.write_text(json.dumps(state,indent=2))
    if not state.get('layout'):
        print(call('ModifyTexts',{'textsWithDetails':[dict(state['tags'][2],coordinate=dict(pt(9190,3800),z=0))]}))
        print(call('MoveElements',{'elementsWithMoveVectors':[
            dict(state['points'][-2],moveVector=dict(pt(165,0),z=0)),
            dict(state['points'][-1],moveVector=dict(pt(-165,0),z=0))
        ]}))
        state['layout']=True
        FILE.write_text(json.dumps(state,indent=2))
    call('FitInWindow',{'elements':state['points']})
    call('RebuildView')
    time.sleep(1)
    call('SaveCurrentWindowAsImage',{'imageFilePath':str(HERE/'D4.png')})
    if '--save' in sys.argv:
        guard()
        print(call('SaveProject'))
if __name__=='__main__':
    main()
