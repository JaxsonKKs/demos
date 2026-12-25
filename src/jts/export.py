"""Finish the EXRs and write the web pictures."""
from grade import *
import os, json, shutil
from PIL import Image
a = dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x); D = a.get('dest', 'out/site'); os.makedirs(D, exist_ok=True)
def pic(n, ev, **k): return Image.fromarray(finish(tone(load(f'out/{n}.exr'), ev), **k))
def put(im, name, w=None, q=82, crop=None):
    if crop: im = im.crop(crop)
    if w and w != im.width: im = im.resize((w, round(im.height*w/im.width)), Image.LANCZOS)
    im.save(f'{D}/{name}', quality=q, method=6); print(name, im.size, os.path.getsize(f'{D}/{name}')//1024, 'KB')
only = a.get('only', 'hero,rims,pick,screw').split(',')
if 'hero' in only:
    l = pic('hero_l', .15); put(l, 'floor-l.webp', None, 80); put(l, 'floor-l-1400.webp', 1400, 80); p = pic('hero_p', .15); put(p, 'floor-p.webp', None, 80); put(p, 'floor-p-800.webp', 800, 80)
    c = l.resize((1200, 900), Image.LANCZOS).crop((0, 270, 1200, 900)); c.convert('RGB').save(f'{D}/card.jpg', quality=88)
if 'rims' in only:
    for t in ('old', 'new'): put(pic('rim_'+t, .15), f'rim-{t}.webp', 1200, 80)
if 'pick' in only:
    for k in ('barrow', 'mower', 'quad', 'trailer', 'car', 'truck', 'skid'): put(pic('pick_'+k, .15), f'w-{k}.webp', None, 80)
if 'screw' in only: s = pic('screw', 0.); put(s, 'screw.webp', None, 76); put(s, 'screw-1300.webp', 1300, 76)
