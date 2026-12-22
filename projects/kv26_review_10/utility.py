from update import *
from walk import take
safe()
ids=read('parts.json')
assert 'Utility' not in ids
update(['Tray-cat','Laundry-plinth'])
with edit():
    es=c('CreateMorphs',dict(morphsData=[payload(p)for p in groups['Utility']]))['elements']
    assert all('elementId'in e for e in es)
    ids['Utility']=es
    write('parts.json',ids)
    move_layer([('Utility',e)for e in es])
    c('CreateGroups',dict(elementGroups=[dict(elements=es+ids['Laundry-plinth'])]))
    prev.assign([(e,'X')for e in desk.v.lib['laundry-tower']])
check()
print(c('SaveProject'))
take('after',['laundry','wc','basin','sofa','table','corner','wardrobe','tv','entry','out','hall','bench','kitchen','bed'])
