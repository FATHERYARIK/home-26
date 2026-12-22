"""Procedural material swatches. Coordinates are periodic in both directions."""
from pathlib import Path
import numpy as np
from PIL import Image
import json,sys
here=Path(__file__).resolve().parent
dest=here/'textures'
tau=np.float32(np.pi*2)
def init(w,h,seed):
    global rng,u,v,W,H
    W,H=w,h
    rng=np.random.default_rng(seed)
    u=np.arange(w,dtype='f')[None,:]/w
    v=np.arange(h,dtype='f')[:,None]/h
def white():
    return rng.standard_normal((H,W),dtype='f')
def n(nx,ny,x=None,y=None):
    a=rng.standard_normal((ny,nx),dtype='f')
    i=(u if x is None else x)*nx
    j=(v if y is None else y)*ny
    X=np.floor(i).astype('i');Y=np.floor(j).astype('i')
    dx=i-X.astype('f');dy=j-Y.astype('f')
    dx*=dx*(3-2*dx);dy*=dy*(3-2*dy)
    x0=X%nx;x1=(X+1)%nx;y0=Y%ny;y1=(Y+1)%ny
    return ((1-dy)*((1-dx)*a[y0,x0]+dx*a[y0,x1])+dy*((1-dx)*a[y1,x0]+dx*a[y1,x1]))*1.33
def write(name,col,f,extras=None):
    data=np.array(col,dtype='f')+f[:,:,None]
    if extras is not None:data+=extras
    arr=np.clip(np.rint(data),0,255).astype('uint8')
    path=dest/('kv09_'+name+'.jpg')
    Image.fromarray(arr).save(path,quality=95,subsampling=0,optimize=True)
    print(path.name,path.stat().st_size)
def oak(name,col,seed,gain=1,side=False):
    init(1280,2048,seed)
    # Longitudinal cut. Offset growth rings and split-flitch colour variation.
    x=u+.006*n(4,3)+.0014*n(19,5)+.00044*n(60,19)+.00009*white()
    f=0
    for j in range(6):
        mid=(j+.5)/6+rng.uniform(-.035,.035)
        dx=(x-mid+.5)%1-.5
        r0=rng.uniform(.055,.105)+.032*np.sin(tau*(v+rng.random()))
        r=np.sqrt(dx**2+r0**2)
        phi=r*rng.uniform(117,167)+.125*n(42,4)+rng.random()
        sig=np.sin(tau*phi)
        w=np.clip(1-abs(dx)*11,0,1)
        f+=w*(sig*5-13*np.maximum(sig,0)**7+3*np.sin(2*tau*phi+.55))
    tone=n(11,1,x)*4+n(33,2,x)*4.3+n(82,4,x)*3+n(155,9,x)*2.4
    k=n(355,22,x)
    pores=n(810,148,x)
    grain=3*k+3.7*n(535,38,x)+2.0*pores-17*np.maximum(pores-1.20,0)**1.15
    fleck=np.maximum(n(330,48,x)-1.5,0)*10
    f=(f+tone+grain+fleck+white()*2.3)*gain
    f=np.clip(f-f.mean(),-53,37)
    if side:f=f.T
    write(name,col,f)
def mineral(name,col,seed,depth,vein=0):
    init(1792 if vein else 768,1024 if vein else 768,seed)
    r=W/H
    def field(d):return n(int(r*d),d)
    f=depth*(3*field(4)+1.8*field(12)+1.35*field(29)+field(61)+field(135)+1.55*white())
    if vein:
        x=u+.021*field(6)+.007*field(15)+.002*field(51)+.0009*field(134)+.0003*white()
        y=v+.05*field(4)+.015*field(10)+.007*field(33)+.002*field(92)+.0006*white()
        p=2*x+y+.16*n(4,3,x,y)
        w=abs(np.sin(tau*p))
        mask=np.clip(.5+.38*field(5)+.13*field(24),0,1)
        f-=vein*mask*(10*np.exp(-w*5)+24*np.exp(-w*41)+5*np.exp(-w*120))
        f-=vein*.36*np.exp(-abs(np.sin(tau*(p+.06*field(6))))*26)
        f+=vein*4*np.exp(-abs(w-.14)*14)
    write(name,col,f)
def textile(name,col,seed,pitch,gain):
    init(768,768,seed)
    a=tau*((u+0.00065*n(36,16))*pitch)
    b=tau*((v+.00065*n(22,37))*pitch)
    t=5*(np.cos(a)+np.cos(b))+7*np.sin(a*.5)*np.sin(b*.5)
    slub=n(pitch,9)+n(10,pitch)
    f=t+2.5*slub+white()*5+n(14,14)*1.8+n(85,85)*2
    write(name,col,f*gain)
if __name__=='__main__':
    if 'oak' in sys.argv or len(sys.argv)==1:
        oak('cask',(186,142,109),13)
        oak('smoke',(141,101,78),47,.92)
        oak('natural',(196,159,126),26,.87)
        for j,col in enumerate([(222,192,159),(226,196,164),(219,189,155)]):
            oak('grain'+str(j),col,103+j,.64)
    if 'stone' in sys.argv or len(sys.argv)==1:
        mineral('lime',(247,242,232),92,.40)
        mineral('ivory',(248,244,237),88,.80,1.22)
        mineral('pearl',(232,220,204),47,.95,.66)
        mineral('sage',(160,168,146),17,.48)
        mineral('mist',(236,226,209),70,.62)
    if 'cloth' in sys.argv or len(sys.argv)==1:
        for j,(key,col,pitch,gain) in enumerate([
         ('oat',(222,201,179),150,.86),('boucle',(245,237,222),104,.87),
         ('wool',(131,146,122),124,1.06),('sisal',(196,171,146),76,1.30),
         ('flannel',(89,86,81),188,.51),('linen',(218,202,187),134,1.03)]):
            textile(key,col,200+j,pitch,gain)
        mineral('saddle',(168,109,75),84,.8)

