"""Raw render to finished picture: exposure, film curve, colour, a little sharpening."""
import numpy as np, cv2, OpenEXR
LW = np.array([.2126, .7152, .0722], np.float32)
def load(p): c = OpenEXR.File(p).channels(); k = 'RGBA' if 'RGBA' in c else 'RGB'; return np.nan_to_num(c[k].pixels.astype(np.float32))
def curve(v, toe=.028, white=3.2): v = np.maximum(v, 0); f = lambda x: (x*(1+x/(white*white))/(1+x)); t = v*v/(v+toe); return f(t*1.55)/f(white*1.55)
def tone(x, ev=0., con=1.08, sat=1.12, wb=(1, 1, 1), keep=.62):
    x = np.maximum(x[..., :3], 0)*2**ev*np.array(wb, np.float32); L = x@LW; pl = x*(curve(L)/np.maximum(L, 1e-6))[..., None]; pc = curve(x); y = pl*keep+pc*(1-keep); g = (y@LW)[..., None]; y = np.clip(g+(y-g)*sat, 0, 1); y = np.where(y <= .0031308, 12.92*y, 1.055*np.power(np.maximum(y, 1e-6), 1/2.4)-.055); return np.clip((y-.5)*con+.5, 0, 1)
def finish(y, sharp=.35, grain=.006, local=0.):
    if local: y = np.clip(y+(y-cv2.GaussianBlur(y, (0, 0), 6))*local, 0, 1)
    y = np.clip(y+(y-cv2.GaussianBlur(y, (0, 0), 1.0))*sharp, 0, 1); n = cv2.GaussianBlur(np.random.default_rng(1).standard_normal(y.shape[:2]).astype(np.float32), (0, 0), .7); return (np.clip(y+(n*grain*1.6)[..., None], 0, 1)*255+.5).astype(np.uint8)
