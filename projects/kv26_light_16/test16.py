from light16 import *
safe()
assert len(NAMES)==14
done=[]
try:
 for i in [0,*range(2,len(NAMES))]:
    preset(i)
    done.append(NAMES[i])
    write('tested.json',done)
finally:
 preset(1)
 done.append(NAMES[1])
 print(c('SaveProject'))
 write('tested.json',done)
