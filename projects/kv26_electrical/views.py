"""Capture and export only the electrical Save-As project."""
from pathlib import Path
import sys,time,json,hashlib
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'projects/kv26_furnished')]
from ac import AC
from build import LAYER,plan_view
from views import camera,CAMERAS
ac=AC();assert Path(ac.tapir('GetProjectInfo')['projectPath']).resolve()==HERE/'kv26_electrical.pln'
ac.tapir('ChangeWindow',{'navigatorItemId':plan_view(ac)})
names=['КВ26 - Мебель (эскиз)','КВ26 - Потолочные короба (эскиз)','КВ26 - Электрика (расстановка)']
ac.tapir('CreateLayers',{'layerDataArray':[{'name':n,'isHidden':False} for n in names]+[{'name':LAYER['ceiling'],'isHidden':True}],'overwriteExisting':True})
zones=ac.tapir('GetElementsByType',{'elementType':'Zone'})['elements'];ac.tapir('FitInWindow',{'elements':zones});time.sleep(1)
ac.tapir('SaveCurrentWindowAsImage',{'imageFilePath':str(HERE/'preview_archicad_plan.png')})
for name,pos in CAMERAS.items():
 ac.tapir('ChangeWindow',{'windowType':'3DModel'});camera(ac,pos);ac.tapir('RebuildView');time.sleep(2);ac.tapir('SaveCurrentWindowAsImage',{'imageFilePath':str(HERE/f'preview_{name}.png')})
ac.tapir('IFCFileOperation',{'method':'save','ifcFilePath':str(ROOT/'viewer/exports/electrical.ifc')})
ac.tapir('ChangeWindow',{'windowType':'FloorPlan'});ac.tapir('SaveProject')
manifest=json.loads((HERE/'elements.json').read_text());current={e['elementId']['guid'] for e in (ac.api('GetAllElements')['elements']+ac.tapir('GetElementsByType',{'elementType':'Text'})['elements'])}
assert all(e['guid'] in current for e in manifest['elements'])
b=json.loads((HERE/'BASELINE.json').read_text());assert hashlib.sha256((ROOT/b['source']).read_bytes()).hexdigest()==b['source_sha256']
(HERE/'AUDIT.json').write_text(json.dumps({'allNativeElementsPresent':True,'morphCount':manifest['morphCount'],'labelCount':manifest['labelCount'],'furnishedSourceUnchanged':True},indent=2))
print('Views, IFC and source preservation verified')
