from verify12 import *
safe()
g=read('final.json')
assert not activecheck()
assert not qa.points(g,220) and not any(qa.sweep(g).values())
for ty in ['Wall','Slab','Door','Window']:
    before=room.read('before/'+ty+'.json')
    assert [a['details']for _,a,_ in before]==[x['details']for x in details([e for e,a,b in before])]
marks=[x['id'] for x in details(o.elements('Door')+o.elements('Window'))]
assert len(set(marks))==len(marks)==12
lst=[element(i)for i,p in g.items()if p['key'] in ('dining-chair-north','dining-chair-south','dryer-front','dry-rack','dry-tray','dry-plates','dry-cups','office-chair','vanity-chair','B07','dining','kettle','cat-water','A12-Pivot','A12-Cabinet','A12-Access','A12-Niche')]
for batch in build10.chunks(lst):
    for e,b in zip(batch,geom(batch),strict=True):
        a=np.array([list(v.values())for bb in b['bodies']for v in bb['vertices']])*1000
        assert np.max(abs(np.r_[a.min(0),a.max(0)]-g[guid(e)]['box']))<.01
ctrl={q[0]:q[1:] for q in list(csv.reader((R/'controls.csv').read_text(encoding='utf-8-sig').splitlines(),delimiter=';'))[1:]}
for q in read('lights.json'):assert q['scenes']==list(map(int,ctrl[q['code']][3:]))
o.lighting.test()
assert len([a for a in attr('LayerCombination')if '• 12 •' in a['name']])==11
print(len(lst), 'verified after restoration',marks)
print(c('GetProjectInfo')['projectPath'])

