"""The line-up. python3 hero.py mode=l|p name="JT's Tire & Rims" town=... phone=... q=1 spp=48 fine=1"""
from wheels import *
import json
a = args(); mode = a.get('mode', 'l'); q = float(a.get('q', .4)); spp = int(a.get('spp', 14)); k = 1. if a.get('fine') else 1.7
name = a.get('name', "JT's Tire & Rims"); art = shop_art(name, a.get('town', 'Olds Alberta'), a.get('phone', '403-507-2511'))
s, M = reset(.28); shop(); daylight(.72)
# key: (x toward camera, y to the right, yaw)
L = dict(barrow=(1.60, -1.02, -34), mower=(1.22, -.67, -20), quad=(.66, -.33, -36), car=(.62, .20, -24), trailer=(-.55, -.08, -30), truck=(1.36, .74, -25), skid=(.02, 1.36, -34))
P = dict(barrow=(1.98, -.44, -34), mower=(2.18, -.06, -20), quad=(1.05, -.40, -34), car=(.05, -.52, -26), trailer=(-.85, -.10, -32), truck=(1.22, .315, -23), skid=(-.25, .60, -34))
S = L if mode == 'l' else P
for key, (x, y, w) in S.items(): wheel(key, M, (x, y), w, {'truck': -4, 'car': 9, 'trailer': 14, 'skid': 5, 'quad': 21, 'mower': 8, 'barrow': 3}[key], art if key == 'truck' else None, k if key == 'truck' else k*1.55)   # full detail only where it shows, to stay under 6 GB
if mode == 'l': W, H = 2400, 1800; camera((5.75, .08, 1.02), (0, .08, 1.02), 58, 8, (1.6, .7, .5), (0, -.052))
else: W, H = 1200, 2200; camera((6.9, .0, 1.75), (0, .0, 1.75), 128, 9, (1.5, .3, .5), (0, -.405))
sunbeam(float(a.get('sun', 3.2)))
boxes = {}
for key, (x, y, w) in S.items():
    R = SPEC[key]['R']; c = math.radians(w); pts = [(x+R*math.cos(t)*-math.sin(c)*1.0+o*math.cos(c), y+R*math.cos(t)*math.cos(c)+o*math.sin(c), R+R*math.sin(t)) for t in np.linspace(0, TAU, 24) for o in (-SPEC[key]['W'], SPEC[key]['W'])]
    p = project(s, pts) if False else None; boxes[key] = pts
s.render.resolution_x = W; s.render.resolution_y = H
out = {k_: (lambda v: [min(p[0] for p in v), min(p[1] for p in v), max(p[0] for p in v), max(p[1] for p in v)])(project(s, v)) for k_, v in boxes.items()}; json.dump(out, open(HERE+f'/out/hero_{mode}.json', 'w'))
render(s, a.get('out', HERE+f'/out/hero_{mode}.exr'), int(W*q), int(H*q), spp)
