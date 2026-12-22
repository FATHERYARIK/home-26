from checks import *
from shapely.geometry import box,Point
from desk import atelier
from shapely import affinity
groups=defaultdict(list)
layer={}
def start(key,t='M'):
    global name
    name=key;layer[name]=t
def B(x,y,z,w,d,h,m,r=0):
    assert min(w,d,h)>0
    p=dict(q=[x,y,z,w,d,h],m=m)
    if r:p['poly']=box(x+r,y+r,x+w-r,y+d-r).buffer(r,quad_segs=5)
    groups[name].append(p)
def C(x,y,z,w,d,h,m,axis='z'):
    B(x,y,z,w,d,h,m)
    groups[name][-1]['axis']=axis
def P(poly,z,h,m):
    x,y,a,b=poly.bounds;B(x,y,z,a-x,b-y,h,m)
    groups[name][-1]['poly']=sh.orient_polygons(poly)
def ring(x,y,w,d,r):return box(x+r,y+r,x+w-r,y+d-r).buffer(r,quad_segs=7)
def rail(a,b,r,m):
    ss=[]
    atelier.pole(ss,a,b,r,m,n=16)
    groups[name].append(dict(q=ss[0]['q'],rings=ss[0]['rings'],m=m))
def soft(x,y,z,w,d,h,m):
    ss=[]
    atelier.soft(ss,x,y,z,w,d,h,'m',p=.19 if w>460 else .32)
    groups[name].append(dict(q=ss[0]['q'],rings=ss[0]['rings'],m=m))
# Archicad openings remain untouched. Removable trim is modelled in closed position.
for i,(key,sgn) in {1:('WC',-1),2:('Bath',1),3:('Bedroom',1),4:('Balcony',1),6:('Study',1)}.items():
    g=read('before/Door.json')[i][2]['bodies'][-1]
    a=np.array([list(v.values())for v in g['vertices']])*1000
    x,y,z=a.min(0);X,Y,Z=a.max(0)
    start('Leaf-'+key,'D')
    if i!=4:
        B(x,y-6,z,X-x,6,Z-z,142)
        B(x,Y,z,X-x,6,Z-z,142)
    u=x-40 if sgn==1 else X+40
    for n in (1,-1):
        plane=(y+Y)/2+20*n
        C(u-25,min(plane,plane+8*n),972,50,8,50,144,'y')
        C(u-10,min(plane+8*n,plane+52*n),987,20,44,20,144,'y')
        B(u-10 if sgn==1 else u-111,plane+n*53-9,987,121,18,20,144,6)
        if i in (1,2):C(u-18,min(plane,plane+8*n),890,36,8,36,144,'y')
start('Entry-hardware','D')
for n,y in [(-1,8625),(1,8665)]:
    C(10045,min(y,y+n*9),981,50,9,50,144,'y')
    C(10058,min(y+n*9,y+n*54),994,24,45,24,144,'y')
    B(10060,y+54*n-10,996,128,20,20,144,7)
    C(10050,min(y,y+n*8),880,40,8,40,144,'y')
    C(10440,min(y,y+n*4),1510,20,4,20,144,'y')
# Kitchen only. Visible division taken approximately from the owner's photograph.
start('Kitchen-sash','D')
for pos in (-285,-320):
    B(9565,pos,1990,960,15,58,15)
    B(10144,pos,885,55,15,1105,15)
B(10153,-270,1360,26,28,63,15,4)
B(10156,-248,1270,20,20,140,15,7)
# Joinery support at floor level, reference surface z=0.8.
start('Entry-bases')
B(9120,5850,.8,625,1920,79.2,143)
B(10898,6343,.8,230,1194,44.63,143)
B(10898,6365,45.43,230,1150,11.36,143)
B(8020,4380,.8,850,167,79.2,143)
B(8040,4380,80,810,167,20,143)
# Tray for keys on the open shelf, away from H11.
start('Entry-tray')
B(8420,4397,875,370,161,9,165,30)
P(ring(8420,4397,370,161,30)-ring(8429,4406,352,143,22),884,22,165)
start('Sofa-feet')
for x,y in [(7365,1770),(7995,1770),(7365,2940),(7995,2940),(7365,3160),(7995,3160),(8945,3160),(7365,3840),(7995,3840),(8945,3840)]:
    C(x-25,y-25,.8,50,50,119.2,144)
B(7385,3770,390,1540,160,30,149)
# Replace rigid blocks with rounded fabric cushions.
start('Sofa-soft')
for i,m in [(2,173),(3,173),(4,173),(5,149),(6,149),(7,149),(8,150),(9,150)]:
    q=desk.base['sofa']['parts'][i]['q'].copy()
    if i==5:q[0]=7385;q[3]=1540;q[4]=180
    if i in (2,3):q[4]=670
    if i==4:q[3]=675
    if i in (8,9):q[1]=3600;q[4]=170
    soft(*q,m)
start('Cat-pads','Z')
C(8600,5525,.8,240,240,9.2,144)
C(8630,5555,100,180,180,5,176)
B(7290,895,.8,420,320,4.2,158,40)
for x in (7330,7520):C(x,975,17,150,150,8,176)
# Desk accessories and mounting details
start('Study-TV')
B(5129,2440,1240,1,270,240,144)
B(5195,2130,1140,1,880,490,146)
B(7110,1510,1200,10,640,880,144)
B(5740,8,2528,1244,58,12,142)
start('Study-cables')
# Two short leads from the stands to the open port. No power design implied.
for x,y,dy in [(5236,875,-6),(5280,1270,6)]:
    rail((x,y,956),(x,y,831),3,144)
    rail((x,y,831),(5296,1051+dy,784),3,144)
    rail((5296,1051+dy,784),(5296,1051+dy,680),3,144)
    rail((5296,1051+dy,680),(5220,1051+dy,671),3,144)
rail((5236,875,956),(5260,875,956),3,144)
rail((5280,1270,956),(5332,1270,956),3,144)
start('Bedroom-trims')
B(2264,59,2522,2023,30,18,142)
B(812,6,2526,1220,47,14,142)
B(5,698,2526,51,1230,14,142)
P(ring(379,185,392,156,19)-box(535,230,615,300),760,9,144)
B(4620,320,657,10,720,100,164)
B(4608,565,1040,22,236,840,144)
# low plinth between the recessed bed support and floor where rug ends
B(4090,1500,.8,360,1600,9.2,143)
# Stacked appliances. 600 carcass, 90+ mm retained to rear wall.
start('Laundry-plinth')
B(3955,5940,.8,20,680,2399.2,166)
for j in (0,1):
    start(['Washer','Dryer'][j],'P')
    z=.8+j*885
    for x in (3340,3850):
        for y in (5990,6470):C(x,y,z,50,50,16,144)
    B(3320,5940,z+16,600,600,834,142,12)
    B(3323,5930,z+716,594,10,130,15)
    B(3680,5926,z+744,203,4,70,146,2)
    C(3579,5910,z+741,78,20,78,144,'y')
    C(3585,5904,z+747,66,6,66,11,'y')
    B(3341,5922,z+743,179,8,67,142)
    B(3350,5919,z+796,161,3,7,144)
    for x in range(3701,3832,26):B(x,5924,z+759,13,2,4,153)
    for r,y,d,m in [(228,5924,16,144),(212,5918,6,40),(187,5911,7,146),(168,5908,3,155)]:
        C(3620-r,y,z+409-r,2*r,d,2*r,m,'y')
    B(3806,5905,z+359,20,16,100,144,6)
start('Laundry-link','P')
B(3320,5940,850.8,600,600,35,144,6)
B(3335,5932,856,570,8,23,142)
# Wall-hung cabinet, clear of appliances
start('Laundry-upper')
B(3295,5960,1815,650,620,585,166)
B(3295,6580,1815,650,46,585,166)
for x in [3299,3622]:B(x,5940,1818,319,20,579,166)
B(3295,5940,1800,650,640,15,165)

# Plumbing. Physical voids in the bath and both sinks, rounded rims.
start('Bath','P')
B(8225,6000,.8,670,1515,69.2,143,15)
outer=ring(8170,5965,750,1600,32)
rim=ring(8230,6035,620,1450,98)
P(outer,70,64,176)
P(outer-rim,134,394,176)
P(outer-rim,528,32,176)
P(rim,134,2,177)
C(8507,6140,136,67,67,4,11)
B(8920,5997,545,10,1536,15,176)
B(8202,5960,545,686,5,15,176)
B(8202,7565,545,686,15,15,176)
start('Bath-shower','P')
for y in (6205,6355):
    C(8890,y-30,808,40,60,60,144,'x')
    C(8812,y-12,826,78,24,24,144,'x')
C(8787,6140,812,51,280,51,144,'y')
B(8620,6256,816,170,41,21,144,5)
C(8625,6262,795,28,28,21,144)
C(8810,6269,845,22,22,1300,144)
for z in [1175,2070]:B(8831,6265,z,99,30,20,144,4)
B(8533,6269,2123,294,22,22,144,6)
C(8415,6160,2105,240,240,18,144)
C(8425,6170,2101,220,220,4,40)
for t in range(8):
    for s in range(8):
        if (t-3.5)**2+(s-3.5)**2<15:C(8441+t*26,6186+s*26,2099,5,5,2,144)
start('Towel','P')
# Wall strip between door casing and bathtub.
for x in [7840,8080]:C(x-14,5960,1246,28,72,28,144,'y')
C(7812,6021,1249,296,22,22,144,'x')
B(7860,6043,785,201,19,481,150,6)
B(7860,6004,918,201,17,348,150,5)
B(7860,6004,1266,201,58,9,150,4)
B(7860,6062,817,201,1,12,149)
start('Vanity','P')
# open top inside cabinet and recessed basin
B(6360,5970,240,455,1430,378,166)
B(6360,5970,618,455,330,152,166)
B(6360,7070,618,455,330,152,166)
for y in [5983,6687]:
    for z in [270,520]:B(6815,y,z,20,691,220,142)
for z in [495,745]:B(6815,5983,z,7,1395,12,144)
basin=ring(6474,6310,311,747,54)
P(box(6360,5970,6835,7400)-basin,770,70,174)
P(ring(6467,6303,325,761,61)-basin,636,134,176)
P(ring(6467,6303,325,761,61),626,10,176)
P(basin,636,2,177)
C(6567,6657,638,50,50,3,11)
C(6400,6660,840,44,44,181,144)
B(6422,6666,979,179,32,25,144,5)
C(6574,6669,966,26,26,13,144)
B(6412,6670,1021,83,24,9,144,4)
# Soap and cup away from mirror connection
C(6480,7150,840,72,72,135,149)
C(6502,7172,975,28,28,20,144)
B(6510,7182,995,59,10,9,144)
C(6477,6120,840,88,88,93,176)
start('WC-basin','P')
sink=ring(5188,6150,147,320,32)
P(ring(5120,6110,235,400,20)-sink,724,106,176)
P(ring(5120,6110,235,400,20),706,18,176)
C(5222,6292,724,36,36,4,11)
C(5219,6289,595,42,42,111,144)
C(5120,6290,576,129,40,40,144,'x')
C(5134,6372,830,38,38,146,144)
B(5153,6377,944,107,27,20,144,3)
C(5234,6379,937,21,21,7,144)
B(5140,6382,976,61,18,9,144,3)
B(5120,6095,1060,16,430,850,144,6)
B(5136,6103,1068,5,414,834,91)
start('WC-suite','P')
B(5475,7192,.8,386,218,411.2,176,60)
B(5475,7200,412,386,195,421,176,33)
B(5466,7194,833,404,206,23,176,28)
C(5635,7255,856,66,66,5,11)
P(ring(5497,6814,346,378,145),.8,205.2,176)
P(ring(5440,6725,460,455,181),206,185,176)
P(ring(5442,6728,456,459,182),391,15,177)
P(ring(5440,6725,460,465,183),406,24,176)
start('Tissue','P')
C(6150,6500,654,50,54,54,144,'x')
C(6068,6515,669,83,24,24,144,'x')
C(6057,6526,669,24,158,24,144,'y')
C(6010,6540,622,118,123,118,153,'y')
B(6005,6544,520,5,116,162,153,2)
# Removable tray in the open bay, clear of the small washbasin.
start('Tray-cat','Z')
P(ring(4100,5990,400,520,52),.8,11.2,142)
P(ring(4100,5990,400,520,52)-ring(4112,6002,376,496,40),12,120,142)
P(ring(4112,6002,376,496,40),12,45,158)
start('Utility')
B(4625,5940,.8,20,680,2399.2,166)
B(3975,6602,.8,650,18,2399.2,166)
B(3975,5940,645,650,662,28,167)
B(3975,5940,2375,650,662,25,166)
for z in [1030,1430,1830,2110]:B(3975,5965,z,650,637,20,167)
for x,u in [(3957,4250),(4302,4338)]:
    B(x,5919,647,341,20,1752,142)
    for z in [1190,1350]:B(u,5893,z,12,26,12,144,2)
    B(u,5883,1190,12,10,172,144,4)
archive={'laundry-tower','bath','bath-vanity','wc-basin','toilet','cat-litter','laundry'}
def replaced(p):return p['key'] in archive or (p['key']=='sofa' and p['i']>=2)
if __name__=='__main__':print(len(groups),sum(map(len,groups.values())))
