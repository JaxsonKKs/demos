#!/usr/bin/env python3
"""Puts a company's own name on the shovel, in every picture and in the page.

  New company (copies the sample into its own folder, then re-renders only the pictures that show the name):
    python3 src/yard/render.py --name "Your Company Name" --out mainfront/your-company

  After editing the settings block at the top of index.html by hand (phone, hours, towns...):
    python3 src/yard/render.py --sync --out mainfront/your-company

  --sub "Snow & Lawn"   the small line under the name ("" for none)       --paint "#1d4f9e"   the shovel's paint
  --only push,flat      just some pictures                                --draft             small, rough and quick, saved to src/yard/draft/
A | in the name picks where it breaks onto a second line."""
import argparse, os, sys, subprocess, time, re, json, shutil, html
HERE = os.path.dirname(os.path.abspath(__file__)); SAMPLE = os.path.normpath(os.path.join(HERE, '..', '..', 'mainfront', 'yard'))
FLOOR = .07
NAMED = 'hero-winter-p hero-winter-d hero-summer-p hero-summer-d push churn flat'.split(); PLAIN = 'lane cover mower plot-s plot-c1 plot-c2 plot-c3 plot-t1 plot-t2 plot-t3 plot-m1 plot-m2 plot-m3'.split()
SPP = dict(hero=32, push=48, churn=28, flat=48, lane=28, cover=20, mower=64, plot=36)
def job(k, a):
    sc = {'hero': .3, 'lane': .3, 'cover': .3, 'churn': .4}.get(k.split('-')[0], .4) if a.draft else 1; n = str(10 if a.draft else SPP[k.split('-')[0]]); s = str(sc); t = [a.name, a.sub]+([a.paint] if a.paint else [])
    if k[:4] == 'hero': _, season, v = k.split('-'); return ['hero.py', season, v, s, n]+t
    if k[:4] == 'plot' or k == 'mower': return ['plot.py', k[5:] or k, s, n] if k != 'mower' else ['plot.py', 'mower', s, n]
    return ['push.py', {'push': 'shovel'}.get(k, k), s, n]+t
def export(k, raw, out):
    """graded, sharpened, saved for the web"""
    import numpy as np, cv2; from PIL import Image; from grade import load, tone, finish
    G = dict(ev=.0, con=1.12, sat=1.12, wb=(.97, 1, 1.06)) if 'winter' in k else dict(ev=.34, con=1.08, sat=1.04, wb=(.965, 1, 1.05)) if 'summer' in k else dict(ev=.40, con=1.08, sat=1.10, wb=(.985, 1, 1.02)) if k[:6] in ('plot-t', 'plot-m') else dict(ev=.12, con=1.11, sat=1.12, wb=(.975, 1, 1.04)); J = lambda n: os.path.join(out, n); put = lambda im, n, q, **o: im.save(J(n), 'WEBP', quality=q, method=6, **o); fit = lambda im, w: im.resize((w, round(im.height*w/im.width)), Image.LANCZOS)
    def solid(p, **g): return Image.fromarray(finish(tone(load(p), **G), **g))
    def cut(p, fade=(.05, .05, 0, 0), shade=True, **g):
        """see-through picture. Shadows thin out before they reach the left, right, top or bottom edge"""
        x = load(p); al = np.clip(x[..., 3], 0, 1); h, w = al.shape; u, v = (np.arange(w)+.5)/w, (np.arange(h)+.5)/h; r = lambda t, k: np.ones_like(t) if not k else np.clip(t/k, 0, 1); m = (r(u, fade[0])*r(1-u, fade[1]))[None]*(r(v, fade[2])*r(1-v, fade[3]))[:, None]; soft = np.clip((al-FLOOR)/(1-FLOOR), 0, 1)*m*m*(3-2*m); solid_ = np.clip((al-.93)/.06, 0, 1); al = np.where(solid_ > 0, np.maximum(soft, solid_), soft); y = finish(tone(x[..., :3]/np.maximum(x[..., 3:], 1e-3), **{**G, **g}), grain=.003); t = ((1-solid_)*np.clip((.16-(x[..., :3]/np.maximum(x[..., 3:], 1e-3)).max(2))/.13, 0, 1))[..., None]; y = (y*(1-t)+np.array([34, 46, 84])*t+.5).astype(np.uint8) if shade else y; y[al < .004] = 0;      # shadows on snow are blue, not black
        return Image.fromarray(np.dstack([y, (al*255+.5).astype(np.uint8)]))
    if k[:4] == 'hero':
        im = solid(f'{raw}/{k}.exr', sharp=.6, local=.30 if 'winter' in k else .12); d = k[-1] == 'd'; put(im, k+'.webp', 82 if 'winter' in k else 74); put(fit(im, 1400 if d else 800), k+('-1400' if d else '-800')+'.webp', 84 if 'winter' in k else 76)
        if k == 'hero-winter-d': x = im.width; h = round(x*.86*630/1200); t = round(im.height*.055); fit(im.crop((round(x*.07), t, round(x*.93), t+h)), 1200).resize((1200, 630), Image.LANCZOS).save(J('card.jpg'), quality=86, optimize=True)
    elif k == 'push':
        im = cut(f'{raw}/push.exr'); p = np.array(im); h = p.shape[0]; c = round(h*(1-.1882)); hard = load(f'{raw}/push.exr')[c:c+7, :, 3] > .985; p[c+7:, :, 3] = 0; p[c+2:c+7, :, 3] *= hard[2:]      # below here the page swaps in the moving frames; only solid steel overlaps
        put(Image.fromarray(p), 'push.webp', 80, alpha_quality=85); a = im.crop((round(im.width*.13), round(im.height*.0), round(im.width*.94), im.height)); put(fit(a, 150), 'mini.webp', 84, alpha_quality=90)
        s = round(im.width*.68); x0 = round(im.width*.16); y0 = round(im.height*.655); b = Image.new('RGB', (s, s), '#e9eef7'); c = im.crop((x0, y0, x0+s, min(y0+s, im.height))); b.paste(c, (0, 0), c); b.resize((180, 180), Image.LANCZOS).save(J('icon.png'), optimize=True)
    elif k == 'churn':
        from push import FR; f = [cut(f'{raw}/churn{i:02d}.exr', (.05, .05, 0, .16)) for i in range(FR)]; w, h = f[0].size; S = Image.new('RGBA', (w, h*FR)); [S.paste(q, (0, i*h)) for i, q in enumerate(f)]; put(S, 'churn.webp', 56, alpha_quality=50)
    elif k == 'flat': put(cut(f'{raw}/flat.exr', (.02, .10, .03, .10)), 'flat.webp', 80, alpha_quality=80)
    elif k == 'mower': put(fit(cut(f'{raw}/plot-mower.exr', shade=False), 150), 'mower.webp', 84, alpha_quality=90)
    elif k in ('lane', 'cover'):
        x = load(f'{raw}/{k}.exr')[..., :3]; from push import PW, PH, LAP; h, w = x.shape[:2]; W, H = round(w*PW/(PW+LAP)), round(h*PH/(PH+LAP)); a, b = w-W, h-H; f = np.linspace(0, 1, a, dtype=np.float32)[None, :, None]; x[:, :a] = x[:, :a]*f+x[:, W:W+a]*(1-f); f = np.linspace(0, 1, b, dtype=np.float32)[:, None, None]; x[:b] = x[:b]*f+x[H:H+b]*(1-f); x = x[:H, :W]      # fold the overlap back in, so it repeats without a seam
        for ax in (0, 1):      # and heal the hairline where two copies of the ground met
            x = np.roll(x, x.shape[ax]//2, ax); c = x.shape[ax]//2; g = np.linspace(0, 1, 11, dtype=np.float32); t = lambda i: np.take(x, i, ax); lo, hi = t(range(c-8, c-5)).mean(ax, keepdims=True), t(range(c+6, c+9)).mean(ax, keepdims=True); f = g.reshape((11, 1, 1) if ax == 0 else (1, 11, 1)); s = [slice(None)]*3; s[ax] = slice(c-5, c+6); x[tuple(s)] = lo*(1-f)+hi*f
            n = 44; y = np.moveaxis(x, ax, 0); band = y[c-n:c+n+1]; L = band.mean(2); ok = L > .38; pr = np.array([np.median(q[o]) if o.any() else 1. for q, o in zip(L, ok)]); e0, e1 = pr[:8].mean(), pr[-8:].mean(); pr = pr/np.linspace(e0, e1, len(pr)); band *= np.where(ok, 1/pr[:, None], 1)[..., None].astype(np.float32); x = np.roll(x, -(x.shape[ax]//2), ax)
        if k == 'lane':      # a white line of snow in the joint would run through the words, so leave the joint swept clean
            j = round(.31/PH*H); d = round(.016/PH*H); pave = np.median(x.mean(2), 0) < .22; up, dn = (np.minimum(np.median(q, 0), .13) for q in (x[j-d-6:j-d], x[j+d:j+d+6])); f = np.linspace(0, 1, 2*d, dtype=np.float32)[:, None, None]; g = 1-.5*np.exp(-(np.arange(2*d)-d)**2/(d*.22)**2)[:, None, None]; x[j-d:j+d][:, pave] = ((up*(1-f)+dn*f)*g)[:, pave]
        im = Image.fromarray(finish(np.pad(tone(x, .2, 1.10, 1.10, (.955, 1, 1.07)), ((24, 24), (24, 24), (0, 0)), 'wrap'), .7, .005, .35)[24:-24, 24:-24]); put(im, k+'.webp', 66); put(fit(im, 1200), k+'-1200.webp', 72)
    else: put(solid(f'{raw}/{k}.exr'), k+'.webp', 68)
def shop(page): m = re.search(r'<script type="application/json" id="shop">(.*?)</script>', page, re.S); return m, json.loads(m.group(1))
def sync(out, name=None, sub=None, paint=None):
    """keeps the tab title, the link preview and the settings saying the same thing"""
    p = os.path.join(out, 'index.html'); s = open(p, encoding='utf-8').read(); m, d = shop(s); raw = m.group(1); put = lambda r, k, v: re.sub(r'("%s":\s*)"(?:[^"\\]|\\.)*"' % k, lambda q: q.group(1)+json.dumps(v, ensure_ascii=False), r, count=1)
    if name is not None: raw = put(raw, 'name', name.replace('|', ' ').replace('  ', ' ')); raw = put(raw, 'stamp', name)
    if sub is not None: raw = put(raw, 'trade', sub)
    if paint: raw = put(raw, 'paint', paint)
    s = s[:m.start(1)]+raw+s[m.end(1):]; _, d = shop(s); e = lambda t: html.escape(t, quote=True); full = f"{d['name']} {d['trade']}".strip(); url = f"https://mainfront.ca/{os.path.basename(os.path.abspath(out))}/"; say = f"Snow removal and lawn care in {d['city']}. Pick the size of your driveway and text it in for a price. Call or text {d['phone']}."
    head = f'''<!-- head:start (written by render.py) -->
<title>Snow Removal and Lawn Care in {e(d['city'])} | {e(full)}</title>
<meta name="description" content="{e(say)}">
<meta property="og:title" content="{e(full)}, {e(d['city'])}">
<meta property="og:description" content="Sleep in. We’ve got the driveway. Call or text {e(d['phone'])}.">
<meta property="og:image" content="{url}card.jpg">
<meta property="og:url" content="{url}">
<!-- head:end -->'''
    s = re.sub(r'<!-- head:start.*?head:end -->', lambda _: head, s, flags=re.S); open(p, 'w', encoding='utf-8').write(s); print('settings, tab title and link preview now say:', full)
if __name__ == '__main__':
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('--name'); A.add_argument('--sub'); A.add_argument('--paint'); A.add_argument('--out', default=SAMPLE); A.add_argument('--only', default=''); A.add_argument('--all', action='store_true', help='also redo the pictures without a name in them'); A.add_argument('--draft', action='store_true'); A.add_argument('--sync', action='store_true'); A.add_argument('--raw', default=os.path.join(HERE, 'raw'), help=argparse.SUPPRESS); A.add_argument('--reuse', action='store_true', help=argparse.SUPPRESS)
    a = A.parse_args(); page = os.path.join(a.out, 'index.html')
    if not os.path.exists(page) and os.path.abspath(a.out) != SAMPLE:
        shutil.copytree(SAMPLE, a.out); print('copied the sample to', a.out)
    if a.sync: sync(a.out); sys.exit()
    if not a.draft and os.path.exists(page): sync(a.out, a.name, a.sub, a.paint)
    d = shop(open(page, encoding='utf-8').read())[1] if os.path.exists(page) else {}; a.name = a.name or d.get('stamp') or 'First Push'; a.sub = a.sub if a.sub is not None else d.get('trade', 'Snow & Lawn'); a.paint = a.paint or d.get('paint'); todo = [k for k in a.only.split(',') if k] or NAMED+(PLAIN if a.all else []); out = os.path.join(HERE, 'draft') if a.draft else a.out; os.makedirs(out, exist_ok=True); os.makedirs(a.raw, exist_ok=True); sys.path.insert(0, HERE); t0 = time.time()
    for i, k in enumerate(todo):
        t = time.time(); print(f'{i+1}/{len(todo)} {k}', end=' ', flush=True)
        if not a.reuse:
            p = subprocess.run([sys.executable]+job(k, a), cwd=HERE, env={**os.environ, 'OUT': os.path.abspath(a.raw)}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            if p.returncode: print(p.stdout[-3000:]); sys.exit(f'{k} failed ({p.returncode})')
        export(k, a.raw, out); print(f'{time.time()-t:.0f}s', flush=True)
    print(f'done in {(time.time()-t0)/60:.0f} min:', out)
