# the dark, with a work light's worth of hole in it
import numpy as np
from PIL import Image
n=1024;y,x=np.mgrid[0:n,0:n];r=np.hypot(x-n/2+.5,y-n/2+.5)/(n/2)
a=np.clip((r-.035)/.165,0,1);a=(a*a*(3-2*a))**.8
warm=np.exp(-((r-.05)/.075)**2)
al=.955*a+.10*warm*(1-a);k=(.955*a)/np.maximum(al,1e-6)
rgb=np.array([7,9,14.])[None,None]*k[...,None]+np.array([255,190,96.])[None,None]*(1-k[...,None])
rng=np.random.default_rng(3);al=al*255+rng.uniform(-.5,.5,al.shape)
Image.fromarray(np.dstack([rgb,np.clip(al,0,255)]).round().astype('uint8'),'RGBA').save('/home/claude/demos/mainfront/jsd/i/veil.webp',quality=90,alpha_quality=92,method=6)
