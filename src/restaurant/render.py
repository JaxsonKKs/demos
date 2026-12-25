#!/usr/bin/env python3
"""Stamps a restaurant's own name into the steel rail, everywhere the rail shows up on the site.

  New restaurant (copies the sample into its own folder, then re-renders only the part of each picture that shows the name):
    python3 src/restaurant/render.py --name "Your Restaurant" --out mainfront/your-restaurant

  After editing the settings block at the top of index.html by hand (phone, hours, menu...):
    python3 src/restaurant/render.py --sync --out mainfront/your-restaurant

  --rail "NORTHERN LIGHTS|KITCHEN"   stamp something other than the full name. | starts a second line.
  --ink "#1f4fa8"    the enamel in the letters, and the page's accent colour
  --draft            quick and rough, to check the fit. Saved to src/restaurant/draft, the site is left alone.
  --all              re-render every picture from nothing (about two hours on 2 cores)
  --only hero,grip   just some of: hero, strip, grip, close, ticket, slip, ball, groove, pen, counter"""
import argparse, html, json, os, re, shutil, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); SAMPLE = os.path.normpath(os.path.join(HERE, '..', '..', 'mainfront', 'restaurant'))
A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
for k in ('name', 'rail', 'ink', 'only'): A.add_argument('--' + k)
for k in ('sync', 'draft', 'all'): A.add_argument('--' + k, action='store_true')
A.add_argument('--encode', action='store_true', help=argparse.SUPPRESS)      # save the last renders again without rendering
A.add_argument('--out', default=SAMPLE); a = A.parse_args(); page = os.path.join(a.out, 'index.html'); TMP = os.path.join(tempfile.gettempdir(), 'pass-render'); os.makedirs(TMP, exist_ok=True)

def settings(**change):
    """read the settings block, change it, and write the head tags that Google and link previews read"""
    t = open(page, encoding='utf-8').read(); m = re.search(r'(<script type="application/json" id="place">)(.*?)(</script>)', t, re.S); raw = m[2]
    for k, v in change.items():
        if v is not None: raw = re.sub(r'("%s":\s*)"(?:[^"\\]|\\.)*"' % k, lambda q: q[1] + json.dumps(v, ensure_ascii=False), raw, count=1)
    S = json.loads(raw); e = lambda x: html.escape(x, quote=False).replace('"', '&quot;'); slug = os.path.basename(os.path.normpath(os.path.abspath(a.out))); say = ('Call or text ' if S['texts'] else 'Call ') + S['phone'] + '.'
    head = '\n'.join(['<!-- head:start (written by render.py --sync) -->', '<title>%s</title>' % e('%s | %s in %s' % (S['name'], S['trade'], S['city'])), '<meta name="description" content="%s">' % e(S['intro'] + ' ' + say), '<meta property="og:title" content="%s">' % e(S['name'] + ', ' + S['city']),
        '<meta property="og:description" content="%s">' % e(' '.join(S['headline']) + ' ' + say), '<meta property="og:image" content="https://mainfront.ca/%s/card.jpg">' % slug, '<meta property="og:url" content="https://mainfront.ca/%s/">' % slug, '<!-- head:end -->'])
    t = t[:m.start(2)] + raw + t[m.end(2):]; t = re.sub(r'<!-- head:start.*?head:end -->', lambda _: head, t, flags=re.S); open(page, 'w', encoding='utf-8').write(t); return S

new = not os.path.exists(page)
if new and a.out != SAMPLE and not a.draft: shutil.copytree(SAMPLE, a.out, dirs_exist_ok=True); print('Copied the sample to', a.out)
if a.draft and new: page = os.path.join(SAMPLE, 'index.html'); S = json.loads(re.search(r'id="place">(.*?)</script>', open(page, encoding='utf-8').read(), re.S)[1]); S.update({k: v for k, v in (('name', a.name), ('rail', a.rail or a.name), ('ink', a.ink)) if v})
elif os.path.exists(page):
    S = settings(name=a.name, rail=a.rail or a.name, ink=a.ink) if not a.draft else json.loads(re.search(r'id="place">(.*?)</script>', open(page, encoding='utf-8').read(), re.S)[1])
    if a.draft: S.update({k: v for k, v in (('name', a.name), ('rail', a.rail or a.name), ('ink', a.ink)) if v})
else: S = dict(name="Trivett's", rail="Trivett's", ink='#c4200f')
if a.sync: sys.exit('Settings are in step for ' + S['name'])

from PIL import Image, ImageDraw, ImageFilter
import numpy as np, scenes as X
from scenes import bpy, render
OUT = os.path.join(HERE, 'draft') if a.draft else a.out; os.makedirs(OUT, exist_ok=True); T0 = time.time(); Q = .4 if a.draft else 1.; N = lambda n: max(12, n//4) if a.draft else n; RAIL, INK = S['rail'], S['ink']
png = lambda n: os.path.join(TMP, n + '.png'); full = a.all or bool(a.only) or not os.path.exists(os.path.join(OUT, 'hero-p.webp'))
def shot(n, spp, scale=1., **k):
    if a.encode and os.path.exists(png(n)): return Image.open(png(n))
    render(png(n), N(spp), Q*scale, noise=.05 if a.draft else k.pop('noise', .025), **{x: y for x, y in k.items() if x != 'noise'}); return Image.open(png(n))
def put(im, n, q, w=None, **k):
    if w and w < im.width: im = im.resize((w, round(im.height*w/im.width)), Image.LANCZOS)
    p = os.path.join(OUT, n + '.webp'); im.save(p, 'WEBP', quality=q, method=6, **k); print('%-14s %4dx%-4d %4d KB  %5.0fs' % (n, *im.size, os.path.getsize(p)//1024, time.time() - T0), flush=True)
def grain(im, s=2.4, seed=1):
    """a little sensor noise. Without it the denoised steel looks too clean to be a photo"""
    p = np.asarray(im.convert('RGB')).astype(np.float32); n = np.random.default_rng(seed).normal(0, s, p.shape[:2])[..., None]; return Image.fromarray(np.clip(p + n*(.45 + .55*np.sin(np.clip(p.mean(2, keepdims=True)/255, 0, 1)*np.pi)), 0, 255).astype(np.uint8))
def cool(im, band, at=(0., 1.), side=None):
    """lamp light on brushed steel comes out looking like walnut. Take the brown out of the counter and leave the brass alone.
    band = top and bottom of the counter as shares of the whole picture, at = which part of the picture this is, side = (from, to) across, where even strong orange goes"""
    p = np.asarray(im.convert('RGB')).astype(np.float32); h, w = p.shape[:2]; y = at[0] + (at[1] - at[0])*(np.arange(h) + .5)/h; sm = lambda a, b, x: (lambda q: q*q*(3 - 2*q))(np.clip((x - a)/(b - a), 0, 1))
    m = (sm(band[0] - .012, band[0] + .012, y)*(1 - sm(band[1] - .012, band[1] + .012, y)))[:, None]; mx = p.max(2); st = (mx - p.min(2))/np.maximum(mx, 1); keep = .34 + .66*sm(.50, .74, st)
    if side: xs = np.arange(w)/w; e = sm(side[0] - .02, side[0] + .03, xs)*(1 - sm(side[1] - .03, side[1] + .02, xs)); keep = keep*(1 - e[None]) + np.minimum(keep, .45)*e[None]
    k = (1 - m*(1 - keep))[..., None]; g = (p @ np.array([.30, .59, .11], np.float32))[..., None]; return Image.fromarray(np.clip(g + (p - g)*k, 0, 255).astype(np.uint8))
def front(im, m, on):
    """the phone number sits on the front of the counter, so that panel has to be plainly light (open) or plainly dark (closed) for it to be read"""
    p = np.asarray(im.convert('RGB')).astype(np.float32); y = (np.arange(p.shape[0]) + .5)/p.shape[0]; e = np.clip((y - X.COUNTER[m][1] - .008)/.012, 0, 1)[:, None, None]; k = dict(p=.34, l=.66)[m]
    q = p + (np.array([214, 218, 220], np.float32) - p)*k if on else p*dict(p=.40, l=.52)[m]; return Image.fromarray(np.clip(p*(1 - e) + q*e, 0, 255).astype(np.uint8))
def white(im, to=(252, 251, 247), box=(.3, .35, .7, .6)):
    """lift the paper to a clean white without touching its shading"""
    p = np.asarray(im.convert('RGBA')).astype(np.float32); h, w = p.shape[:2]; ref = np.median(p[int(h*box[1]):int(h*box[3]), int(w*box[0]):int(w*box[2]), :3].reshape(-1, 3), 0); p[..., :3] = np.clip(p[..., :3]*(np.array(to)/ref), 0, 255); return Image.fromarray(p.astype(np.uint8))
def paste(old, crop, box):
    """drop a freshly rendered piece into the finished picture"""
    crop = crop.convert('RGB').resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS); m = Image.new('L', crop.size, 255); f = max(2, crop.height//40); ImageDraw.Draw(m).rectangle([0, crop.height - f, crop.width, crop.height], fill=0); old = old.convert('RGB'); old.paste(crop, box[:2], m.filter(ImageFilter.GaussianBlur(f/2))); return old

def hero():
    for m, ws in (('p', 800), ('l', 1700)):
        for on in (1., 0.):
            n = 'hero-' + m + ('' if on else '-off'); X.pass_shot(RAIL, m, on, ink=INK); X.pass_camera(m); h = X.HERO[m]; W, H = h['W'], h['H']; have = os.path.join(OUT, n + '.webp')
            if full or not os.path.exists(have): im = grain(front(cool(shot(n, 52 if on else 32), X.COUNTER[m]), m, on))
            else:
                cut = round(H*(.129 if m == 'p' else .192)); im = paste(Image.open(have), grain(shot(n, 52 if on else 32, crop=(0, 1, 1 - cut/H, 1))), (0, 0, W, cut))   # only the rail
            put(im, n, 80); put(im, n + '-%d' % ws, 80, round(ws*Q))
            if n == 'hero-l': card(im)
def card(im):
    """the picture that shows up when the link is texted, and the tab icon"""
    k = im.width/2600; t = os.path.join(OUT, 'ticket-l.webp'); im = im.convert('RGB'); u = im.width/13
    if os.path.exists(t):
        tk = Image.open(t).convert('RGBA'); w = round(X.SPRITE['l'][2]*u); tk = tk.resize((w, round(w*tk.height/tk.width)), Image.LANCZOS); im.paste(tk, (round(X.SPRITE['l'][0]*u), round(X.SPRITE['l'][1]*u)), tk)
        from PIL import ImageFont
        d = Image.new('L', im.size, 0); g = ImageDraw.Draw(d); L = S.get('headline', ['Ding.', "Supper's up."]); f = ImageFont.truetype(os.path.join(HERE, 'fonts', 'ticket-bold.ttf'), round(min(.46, 2.72/(.62*max(map(len, L))))*u)); y = 1.55
        for line in L:
            q = Image.new('L', (round(3.2*u), round(.6*u)), 0); ImageDraw.Draw(q).text((0, 0), line, font=f, fill=255); q = q.resize((q.width, round(q.height*1.9)), Image.LANCZOS); d.paste(q, (round((6.5 - 1.38)*u), round(y*u)), q); y += .95
        im.paste((27, 24, 23), (0, 0), d)
    c = im.crop((round(400*k), 0, round(2200*k), round(945*k))).resize((1200, 630), Image.LANCZOS); c.save(os.path.join(OUT, 'card.jpg'), quality=84)
def ticket():
    for m in 'pl':
        X.main_ticket(m); im = shot('ticket-' + m, 48, alpha=True); im = white(im, (250, 245, 238), (.4, .3, .6, .45)); h = X.HERO[m]; u = im.width/h['width']; y0 = round((X.LIPLINE[m])*u); b = im.crop((0, y0, im.width, im.height)).getbbox(); b = (b[0], y0, b[2], y0 + b[3]); im = im.crop(b); print('SPRITE', m, [round(v/u, 4) for v in (b[0], b[1], b[2] - b[0], b[3] - b[1])]); put(im, 'ticket-' + m, 78, round(900*Q), alpha_quality=85)
def ding():
    """the same bell with the button pushed down. Just that corner of the picture."""
    for m in 'pl':
        x0, y0, x1, y1 = X.DING[m]; X.pass_shot(RAIL, m, press=1., ink=INK); X.pass_camera(m); im = grain(cool(shot('ding-' + m, 52, crop=(x0, x1, 1 - y1, 1 - y0)), X.COUNTER[m], (y0, y1))); put(im, 'ding-' + m, 80)
        x0, y0, x1, y1 = X.DING['c' + m]; X.close(RAIL, m, 1.); im = grain(cool(shot('ding-c' + m, 48, crop=(x0, x1, 1 - y1, 1 - y0)), X.COUNTER['c' + m], (y0, y1), (.98, 2) if m == 'l' else None)); put(im, 'ding-c' + m, 78)
def close():
    for m, ws in (('l', 1600), ('p', 800)): X.close(RAIL, m); im = grain(cool(shot('close-' + m, 48), X.COUNTER['c' + m], side=(.875, 2) if m == 'l' else (.82, 2))); put(im, 'close-' + m, 78); put(im, 'close-%s-%d' % (m, ws), 78, round(ws*Q))
def strip():
    X.strip(RAIL); im = shot('strip', 80, alpha=True); p = np.asarray(im).astype(np.float32); p[..., :3] = np.clip(p[..., :3]*1.22, 0, 255); im = Image.fromarray(p.astype(np.uint8)); put(im, 'rail', 84, alpha_quality=80)
    X.strip(RAIL.strip()[0]); ic = shot('icon', 64, 2., crop=(.5 - .37/24, .5 + .37/24, .13, .87), alpha=True).convert('RGB'); k = min(ic.size); ic.crop(((ic.width - k)//2, (ic.height - k)//2, (ic.width + k)//2, (ic.height + k)//2)).resize((180, 180), Image.LANCZOS).save(os.path.join(OUT, 'icon.png'), optimize=True)      # just the first letter, for the browser tab
def grip():
    F = X.GRIPS; have = all(os.path.exists(os.path.join(OUT, 'grip-%02d.webp' % i)) for i in range(F))
    if full or not have:
        for i in range(F): X.grip(i/(F - 1), RAIL, INK); put(shot('grip-%02d' % i, 36, .96, noise=.035).convert('RGB'), 'grip-%02d' % i, 76)
    else:                                              # the face of the rail never moves, so one render of it does for every frame
        X.grip(0, RAIL, INK); f = shot('grip-face', 72, .96).convert('RGB'); m = Image.new('L', f.size, 0); ImageDraw.Draw(m).polygon([(x*f.width, y*f.height) for x, y in X.face_outline()], fill=255); m = m.filter(ImageFilter.GaussianBlur(1.2))
        for i in range(F): o = Image.open(os.path.join(OUT, 'grip-%02d.webp' % i)).convert('RGB').resize(f.size); o.paste(f, (0, 0), m); put(o, 'grip-%02d' % i, 76)
def slip():
    X.slip(); im = shot('slip', 64, alpha=True); b = im.getbbox(); im = white(im.crop(b)); print('SLIP box', b, im.size); put(im, 'slip', 82, alpha_quality=90)
def ball():
    n = 16; s = Image.new('RGBA', (120*n, 120))
    for i in range(n): X.ball(i, n); s.paste(shot('ball', 96, .7, alpha=True).convert('RGBA').resize((120, 120), Image.LANCZOS), (120*i, 0))
    put(s, 'marble', 82, alpha_quality=90)
def groove():
    X.groove(); im = shot('groove', 64, alpha=True); al = np.asarray(im)[..., 3].min(1); k = np.where(al > 252)[0]; put(im.crop((0, k[0], im.width, k[-1] + 1)).convert('RGB'), 'groove', 74)
def pen(): X.pen(); im = shot('pen', 96, alpha=True); im = im.crop(im.getbbox()); put(im, 'pen', 82, round(420*Q), alpha_quality=80)
def counter(): X.counter(); put(grain(shot('counter', 48)), 'counter', 60)
ALL = 'ticket strip slip ball groove pen counter hero grip close ding'.split(); todo = a.only.split(',') if a.only else ALL if full else ['strip', 'hero', 'grip']
for k in todo: globals()[k]()
print('Done in %.0f minutes. Pictures are in %s' % ((time.time() - T0)/60, OUT))
