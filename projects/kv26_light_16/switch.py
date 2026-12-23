from light16 import NAMES,preset
print('Квартира 26 · Откройте kv26_light_16.pln в Archicad 29')
print('Автономные лампы показаны условно. В квартире они включаются локально.')
for i,name in enumerate(NAMES,1):print(f'{i:2}   {name}')
while True:
 value=input('Номер сцены или Enter для выхода  ').strip()
 if not value:break
 if value in map(str,range(1,len(NAMES)+1)):
    preset(int(value)-1)
    print('Сцена применена в проекте. Для оценки света нужен фоторендер. Изменения не сохранены.')
    break
