from pathlib import Path
def update(fn,needle,after):
 p=Path(fn)
 t=p.read_text()
 assert t.count(needle)==1
 p.write_text(t.replace(needle,after))
update('nodes11.py','def state(mode):',"""layers['L']='КВ26 • 11 • Контроль протечек'
modes['Протечки']=('План с марками','DL')
def state(mode):""")
update('atlas11.py','rows=[]',"data+='\\n'+(R/'extra.txt').read_text().strip()\nrows=[]")
update('atlas11.py',"'WFEVX',[4,6,1,3,2]","'WFEVXL',[4,6,1,3,2,4]")
update('atlas11.py',"head={'W'","head={'L':'КОНТРОЛЬ ПРОТЕЧЕК','W'")
update('book11.py',"'F':('#a35426'", """'L':('#326374','Контроль протечек','Восемь зон для проверки. Коды L1–L8 относятся к этой схеме. Точки балкона L01 и L02 приведены отдельно в электрике.','На обмере определить место квартирного ввода, ручного запора и приводов. Согласовать доступный блок управления, питание и оповещение. Предусмотреть тест датчиков без разборки мебели. По системе отопления нужен отдельный сценарий с проектировщиком котла.'),
'F':('#a35426'""")
update('book11.py','&nbsp; 07','&nbsp; 08')
update('book11.py',"start(6,'P'","start(7,'P'")
update('book11.py',"end(6)","end(7)")
update('book11.py',"start(7,'S'","start(8,'S'")
update('book11.py','</div>\'+end(7)','</div>\'+end(8)')
update('book11.py','Проверить, достаточно ли отдачи малых полей ванной и уборной.','В уборной осталось всего 0,37 м². Проверить тепловую отдачу в обоих санузлах.')
