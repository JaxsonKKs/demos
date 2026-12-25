# wall behind the trailer, baked once: yellow gradient, a hole where the doors are, and the dark inside edge.
# also a lighter trailer frame for phones
import numpy as np, sys
from math import erf
from PIL import Image
out='/home/claude/demos/mainfront/ck/i/'
x0,y0,x1,y1=[float(v) for v in open('/home/claude/work/tr/doors.txt').read().split()]
W,H=1600,920; k=5            # 1 px here = 5 px of the 2000x2300 rig; the wall is 400% x 200% of the rig
X=(np.arange(W)+.5)*k-3000; Y=(np.arange(H)+.5)*k-1150
L,R,T,B=x0*2000,x1*2000,y0*2300,y1*2300
u=(np.arange(W)+.5)/W; v=(np.arange(H)+.5)/H
r=np.hypot((u[None]-.5)/.5,(v[:,None]-.52)/.42); q=np.clip(r/.7,0,1)[...,None]
rgb=np.array([255,201,79.])*(1-q)+np.array([245,178,43.])*q
al=np.ones((H,W))
m=16                          # yellow stops 16 rig px outside the opening, hidden behind the metal
ins=(X>L-m)&(X<R+m); inv=(Y>T-m)&(Y<B+m); hole=ins[None]&inv[:,None]
sp=.012*2000; s=.05*2000/2*2**.5
g=lambda p,a,b:np.array([(erf((p_-a)/s)-erf((p_-b)/s))/2 for p_ in p])
clear=g(X,L+sp,R-sp)[None]*g(Y,T+sp,B-sp)[:,None]
rgb[hole]=0; al[hole]=(1-clear)[hole]
im=np.dstack([np.round(rgb),np.round(al*255)]).astype('uint8')
Image.fromarray(im,'RGBA').save(out+'wall.webp',lossless=True,exact=True,method=6)
f=Image.open(out+'frame.webp'); a=np.asarray(f)[...,3]
print('opening',L,T,R,B,'min frame alpha in the band just outside:',a[int(T)-16:int(B)+16,int(L)-16:int(L)-2].min(),a[int(T)-16:int(B)+16,int(R)+2:int(R)+16].min(),a[int(T)-16:int(T)-2,int(L):int(R)].min(),a[int(B)+2:int(B)+16,int(L):int(R)].min())
f.resize((1400,1610),Image.LANCZOS).save(out+'frame-m.webp',quality=84,method=6)
