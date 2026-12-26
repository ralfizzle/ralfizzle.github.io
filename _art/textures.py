"""Stone textures and a glowing stone frame (for border-image) and tablet. textures.py OUT_DIR"""
import numpy as np, sys
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter
out=sys.argv[1]; rng=np.random.default_rng(4)
def noise(n,scales):
    a=np.zeros((n,n))
    for s,w in scales:
        g=gaussian_filter(rng.normal(size=(n,n)),s,mode='wrap'); a+=w*g/g.std()
    return a
def relief(h): r=np.roll(h,1,0)-np.roll(h,-1,0)+np.roll(h,1,1)-np.roll(h,-1,1); return r/r.std()
h=noise(700,[(60,1),(18,.6),(5,.25),(1.2,.12)]); t=h/h.std()*.55+relief(h)*.75
def stone(base,amp,name): Image.fromarray(np.clip(np.array(base)+amp*t[...,None]*np.array([.95,.9,1.15]),0,255).astype('uint8')).save(f'{out}/{name}',quality=80)
stone((35,31,54),3.4,'bg_slate.jpg'); stone((17,14,31),2.2,'bg_black.jpg'); stone((50,44,78),4.6,'bg_tablet.jpg')
B,E=44,176; n=2*B+E; k=4; N=n*k
yy,xx=np.mgrid[0:N,0:N]/k; e=np.minimum(np.minimum(xx,yy),np.minimum(n-xx,n-yy))   # distance from the outer edge
top=(np.minimum(xx,yy)<=np.minimum(n-xx,n-yy))
col=np.zeros((N,N,3))
def band(a,b,c): m=(e>=a)&(e<b); col[m]=c
STONE=np.array([86,78,122.]); band(0,2,(10,8,20)); band(2,B-2.5,STONE); band(B-2.5,B,(10,8,20))
def bevel(a,b,k1): # light from the upper left
    m=(e>=a)&(e<b); col[m&top]*=k1; col[m&~top]*=1/k1
bevel(2,7,1.5); bevel(B-8,B-2.5,1/1.6)
# stone joints, evenly spaced so the edge tile repeats
for j in np.arange(B,n-B+1,E/2):
    for ax,o in ((xx,yy),(yy,xx)):
        m=(np.abs(ax-j)<1.1)&(np.minimum(o,n-o)<B-2.5)&(np.minimum(o,n-o)>2); col[m]*=.35
g=gaussian_filter(rng.normal(size=(N,N)),5); g2=gaussian_filter(rng.normal(size=(N,N)),22); col*=(1+.09*g/g.std()+.07*g2/g2.std())[...,None]
# the glowing groove
c=B*.52; groove=np.exp(-((e-c)/1.3)**2); halo=np.exp(-((e-c)/4.5)**2)
col*=(1-.75*np.exp(-((e-c)/3.4)**4))[...,None]
col+=halo[...,None]*np.array([34,18,78])+groove[...,None]*np.array([128,98,215])
# corner studs with a gem
for cx in (B/2,n-B/2):
    for cy in (B/2,n-B/2):
        d=np.abs(xx-cx)+np.abs(yy-cy); s=np.maximum(np.abs(xx-cx),np.abs(yy-cy))
        m=s<19; lit=((xx-cx)+(yy-cy))<0
        col[m]=np.where(lit[...,None],[120,109,165],[60,53,90])[m]; m=s<16; col[m]=np.array([74,66,106])*(1+.08*(g/g.std()))[m][:,None]
        m=d<16.5; col[m]=(20,12,40); m=d<13.5; f=np.clip(1-np.hypot(xx-cx+2,yy-cy+3)/13,0,1)
        col[m]=(np.array([96,52,205])+f[...,None]*np.array([140,150,60]))[m]
        m=(d<13.5)&(xx-cx>0)&(yy-cy>0); col[m]*=.72
a=np.where(e<B,255,0); im=Image.fromarray(np.dstack([np.clip(col,0,255),a]).astype('uint8')).resize((n,n),Image.LANCZOS)
im.save(f'{out}/frame.png',optimize=True)
