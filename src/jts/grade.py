"""EXR to finished picture: filmic curve, light sharpening, fine grain."""
import sys, numpy as np, cv2, OpenEXR
def load(p): c = OpenEXR.File(p).channels(); return np.nan_to_num(c['RGBA' if 'RGBA' in c else 'RGB'].pixels.astype(np.float32))
LW = np.array([.2126, .7152, .0722], np.float32)
def tone(x, ev=0., con=1.06, sat=1.06):
    x = np.maximum(x[..., :3], 0)*2**ev; L = x@LW; f = lambda v: (v*(2.51*v+.03))/(v*(2.43*v+.59)+.14); pl = x*(f(L)/np.maximum(L, 1e-6))[..., None]; pc = f(x); m = np.clip(L*1.1, 0, .85)[..., None]*.75+.25; y = pl*(1-m)+pc*m
    g = (y@LW)[..., None]; y = np.clip(g+(y-g)*sat, 0, 1); y = np.where(y <= .0031308, 12.92*y, 1.055*np.power(np.maximum(y, 1e-6), 1/2.4)-.055); return np.clip((y-.5)*con+.5, 0, 1)
def finish(y, grain=.008, sharp=.35):
    y = np.clip(y+(y-cv2.GaussianBlur(y, (0, 0), 1.1))*sharp, 0, 1); n = cv2.GaussianBlur(np.random.default_rng(1).standard_normal(y.shape[:2]).astype(np.float32), (0, 0), .7); return (np.clip(y+(n*grain*1.6)[..., None], 0, 1)*255+.5).astype(np.uint8)
if __name__ == '__main__': cv2.imwrite(sys.argv[3], finish(tone(load(sys.argv[1]), float(sys.argv[2])))[:, :, ::-1])
