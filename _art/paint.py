"""Turns the drawing into brush strokes, then adds the light: the eye, its beam, stars and embers.
paint.py SRC DST RADIUS ICON SCENE.json"""
import sys,numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter,gaussian_filter
src,dst,r=sys.argv[1],sys.argv[2],int(sys.argv[3])
a=np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
def kuw(a,r):
    l=a.mean(2); k=r+1
    m=uniform_filter(l,k); v=uniform_filter(l*l,k)-m*m
    c=np.stack([uniform_filter(a[...,i],k) for i in range(3)],2)
    h=r//2+r%2; best=None
    for dy,dx in ((-h,-h),(-h,h),(h,-h),(h,h),(0,-h),(0,h),(-h,0),(h,0)):
        vv=np.roll(v,(dy,dx),(0,1)); cc=np.roll(c,(dy,dx),(0,1))
        if best is None: best,o=vv.copy(),cc.copy()
        else: t=vv<best; best[t]=vv[t]; o[t]=cc[t]
    return o
b=kuw(kuw(a,r),max(3,r-2))
n=gaussian_filter(np.random.default_rng(1).normal(size=a.shape[:2]),(1.2,4)); n/=n.std()
b=b+n[...,None]*3.2

import json
from scipy.ndimage import zoom
J=json.load(open(sys.argv[5])); H,W=b.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
rng=np.random.default_rng(7); add=np.zeros_like(b); V=np.array([150,112,255],np.float32)
ex,ey,er=J['eye']; dx,dy=xx-ex,yy-ey; d=np.hypot(dx,dy)
def glow(x,y,r,col,k): add[:]+=np.exp(-((xx-x)**2+(yy-y)**2)/(2*r*r))[...,None]*np.array(col,np.float32)*k
# beam from the eye down over the river to the match post
a=np.arctan2(dy,-dx); mid=np.arctan2(720,1130); off=(a-mid)/.17
s=np.where(dx<0,np.exp(-off**8),0)*np.clip((d-er*.9)/80,0,1)*np.exp(-d/6000)
streak=gaussian_filter(rng.normal(size=4000),14); streak=streak/streak.std()
s=s*(1+.13*np.interp(a,np.linspace(-np.pi,np.pi,4000),streak))
add+=s[...,None]*V*.38
glow(ex,ey,230,V,.42); glow(ex,ey,120,V,.35)
for x,y,q in J['small']: glow(x,y,q*2.6,V,.55); glow(x,y,q*.6,(215,190,255),1)
# stars
n=230; X=rng.integers(0,W,n); Y=(rng.random(n)**1.6*520).astype(int); st=np.zeros((H,W),np.float32); st[Y,X]=rng.uniform(.3,1,n)
st=gaussian_filter(st,1.1)*7; lum=b.mean(2); add+=(st*np.clip((95-lum)/40,0,1)*(xx<1640))[...,None]*np.array([235,225,255],np.float32)
# embers over the burnt bank
n=130; e=np.zeros((H,W),np.float32); e[(rng.uniform(560,1120,n)).astype(int),(rng.random(n)**1.3*1000).astype(int)]=rng.uniform(.3,1,n)
add+=(gaussian_filter(e,1.6)*13+gaussian_filter(e,7)*60)[...,None]*np.array([255,120,60],np.float32)
b=255-(255-np.clip(b,0,255))*(1-np.clip(add,0,255)/255)
# the bot's own eye in the orb, and gold eyes on the banners
ic=Image.open(sys.argv[4]).convert('RGB'); z=int(er*2.12); t=np.asarray(ic.resize((z,z),Image.LANCZOS)).astype(np.float32)
t=np.clip(t*2.1,0,255); y0,x0=int(ey-z/2),int(ex-z/2); w=b[y0:y0+z,x0:x0+z]
g=np.stack([gaussian_filter(t[...,i],9) for i in range(3)],2)*.8
b[y0:y0+z,x0:x0+z]=255-(255-w)*(1-t/255)*(1-np.clip(g,0,255)/255)
im=Image.fromarray(np.clip(b,0,255).astype('uint8'))
k=np.asarray(ic).astype(np.float32).max(2); al=np.clip((gaussian_filter(k,1.5)-62)*3.2,0,255).astype('uint8')
for x,y,q in J['banners']:
    q=int(q*1.12); im.paste((240,196,96),(int(x-q*.05),int(y-q*.05)),Image.fromarray(al).resize((q,q),Image.LANCZOS))
im.crop((14,14,W-14,H-14)).save(dst,quality=84)
