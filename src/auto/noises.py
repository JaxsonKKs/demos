#!/usr/bin/env python3
"""Makes the six car noises from maths (no recordings), plus the little waveform drawn on each button.
   python3 src/auto/noises.py mainfront/auto"""
import numpy as np, subprocess, sys, os, json
from scipy.signal import butter,sosfilt
SR=32000; rng=np.random.default_rng(7); out=sys.argv[1] if len(sys.argv)>1 else '.'
T=lambda s:np.arange(int(s*SR))/SR
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
lp=lambda x,b,o=2:sosfilt(butter(o,b,'low',fs=SR,output='sos'),x)
slow=lambda n,f:(lambda y:y/np.abs(y).max())(lp(rng.standard_normal(n),f))
def fade(x,a=.03,b=.15): n,m=int(a*SR),int(b*SR); x=x.copy(); x[:n]*=np.linspace(0,1,n)**2; x[-m:]*=np.linspace(1,0,m)**2; return x
def ring(t0,fs,ds,am,n):
    t=np.arange(n)/SR-t0; e=np.where(t>=0,1.,0.); return e*sum(a*np.sin(2*np.pi*f*np.maximum(t,0))*np.exp(-np.maximum(t,0)/d) for f,d,a in zip(fs,ds,am))
def squeal():
    t=T(2.1); f=2750-260*(t/2.1)**2+14*slow(len(t),9); p=2*np.pi*np.cumsum(f)/SR; a=.55+.45*np.clip(np.sin(2*np.pi*(6.5-1.6*t)*t)+.6,0,1)
    return fade((np.sin(p)+.32*np.sin(2*p)+.16*np.sin(3*p)+.05*bp(rng.standard_normal(len(t)),2000,6000))*a*(1+.25*slow(len(t),40)),.12,.35)
def grind():
    t=T(2.2); n=len(t); x=bp(rng.standard_normal(n),160,2600)+.7*bp(rng.standard_normal(n),420,760); r=np.abs(lp(rng.standard_normal(n),70)); r/=r.max(); ph=np.cumsum(7-2.2*t)/SR
    return fade(np.tanh(3.2*x*(.25+1.5*r))*(.45+.55*np.sin(np.pi*ph)**2),.06,.3)
def clunk():
    n=int(1.9*SR); x=np.zeros(n)
    for t0,a in((.05,1),(.17,.45),(1.0,.9),(1.11,.5)): x+=a*ring(t0,(68,121,236,410,870),(.11,.08,.05,.03,.012),(1,.8,.6,.45,.35),n)
    return np.tanh(1.5*x)
def click():
    n=int(2.1*SR); x=np.zeros(n); t0=.05; k=0
    while t0<2.0: x+=(.75+.25*rng.random())*ring(t0,(900,1850,3300,5200),(.010,.007,.005,.003),(.7,1,.7,.35),n); t0+=.155-.018*np.sin(k*.5); k+=1
    return x
def hum():
    t=T(2.6); n=len(t); f=78+34*(t/2.6); p=2*np.pi*np.cumsum(f)/SR; x=sum(np.sin(k*p+.4*k)/k**.75 for k in range(1,9)); x+=1.1*bp(rng.standard_normal(n),90,420)*2
    return fade(np.tanh(.6*x)*(.62+.38*np.sin(2*np.pi*np.cumsum(9+4*t/2.6)/SR)),.35,.4)
def rattle():
    n=int(2.1*SR); x=np.zeros(n); t0=.03
    while t0<2.0: g=.35+.65*max(0,np.sin(2*np.pi*1.4*t0+.4)); x+=g*(.4+.6*rng.random())*ring(t0,(1180,2230,2940,4710,6900),(.016,.013,.011,.008,.005),(.8,.7,1,.6,.3),n); t0+=.030+.016*rng.random()
    return x
W={}
for f in(squeal,grind,clunk,click,hum,rattle):
    x=f(); x=x/np.abs(x).max()*(.42 if f is squeal else .8); nm=f.__name__
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','56k',os.path.join(out,f'{nm}.mp3')],input=x.astype('f4').tobytes(),check=True)
    k=34; e=[float(np.sqrt((s**2).mean())+.4*np.abs(s).max()) for s in np.array_split(x,k)]; m=max(e); W[nm]=''.join(f'M{i*3+1.5} {12-max(.6,round(v/m*11,1)):g}V{12+max(.6,round(v/m*11,1)):g}' for i,v in enumerate(e))
print(json.dumps(W,indent=0))
