#!/usr/bin/env python3
"""Puts a shop's own name on the glass and makes every picture the site uses.

  A new shop (copies the sample into its own folder, etches the name, renders the pictures that show it):
    python3 src/glass/build.py --name "Your Shop Name" --out mainfront/your-shop

  After editing the settings block at the top of index.html by hand (phone, hours, towns...):
    python3 src/glass/build.py --sync --out mainfront/your-shop

  --draft            quick rough versions in src/glass/draft, to check how the name fits before the long render
  --only hero-p,car  just some pictures        --all   every picture, not only the ones with the name on them
Use | in the name to choose where a line breaks: --name "Northern Lights|Windshield Repair" """
import argparse, os, sys, time, subprocess, tempfile, json, re, shutil, html
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); SAMPLE = os.path.normpath(os.path.join(HERE, '..', '..', 'mainfront', 'glass'))
A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('--name'); A.add_argument('--out', default=SAMPLE); A.add_argument('--only', default=''); A.add_argument('--all', action='store_true'); A.add_argument('--draft', action='store_true'); A.add_argument('--sync', action='store_true'); A.add_argument('--one', help=argparse.SUPPRESS); A.add_argument('--keep', help=argparse.SUPPRESS); A.add_argument('--reuse', help=argparse.SUPPRESS); A.add_argument('--spp', type=float, default=1., help=argparse.SUPPRESS); a = A.parse_args()
NAMED = 'hero-p hero-l shield car end-p end-l'.split(); PLAIN = 'chip crack coins wiper back-l back-p macro sign-l sign-p'.split(); ALL = NAMED + PLAIN
SIZE = {'l': (2200, 1238), 'p': (1200, 2300)}

def shot(k, png):
    """render one picture (or one set) to png, png with -b on the end for its second state"""
    import glass as G, cab, flat, car
    q = .3 if a.draft else 1.; N = lambda n: max(12, int(n * (.4 if a.draft else 1) * a.spp)); b = png.replace('.png', '-b.png'); R = lambda path, spp, **o: G.render(path, N(spp), o.pop('noise', .05 if a.draft else .025), scale=q, **o); info = None
    if k[:4] == 'hero':
        W, H = SIZE[k[-1]]; cab.shot(k[-1], a.name, W, H, crack=False); R(png, 44); cab.shot(k[-1], a.name, W, H); K = cab.L[k[-1]]; u0, u1, v0, v1 = K['marks']; p = [G.spot(G.ws(x, y)) for x in (u0, u1) for y in (v0, v1)]
        x0, x1 = max(0, min(x for x, _ in p)), min(1, max(x for x, _ in p)); y0, y1 = max(0, min(y for _, y in p)), min(1, max(y for _, y in p)); R(b, 44, border=(x0, x1, 1 - y1, 1 - y0)); info = dict(box=[x0, y0, x1, y1], chip=G.spot(G.ws(*K['chip'])), ticks=[G.spot(G.ws(*t)) for t in K['ticks']])
    elif k[:3] == 'end': W, H = SIZE[k[-1]]; cab.shot(k[-1], a.name, W, H, day=True); R(png, 40)
    elif k == 'shield': info = flat.windshield_flat(a.name); R(png, 90, alpha=True, noise=.02)
    elif k == 'chip': flat.damage('chip', 700, 700); R(png, 96, alpha=True)
    elif k == 'crack': flat.damage('crack', 1800, 300); R(png, 96, alpha=True)
    elif k == 'coins': info = flat.coins(); R(png, 90, alpha=True)
    elif k == 'wiper': flat.wiper(); R(png, 90, alpha=True)
    elif k[:4] == 'back':
        for c, p in ((False, png), (True, b)): info = flat.back_window(k[-1] == 'p', c, *((1700, 830) if k[-1] == 'l' else (1000, 1270))); R(p, 80, alpha=True, noise=.02)
    elif k == 'macro':
        for c, p in ((False, png), (True, b)): flat.macro(c, 1800, 1400); R(p, 64)
    elif k[:4] == 'sign': info = flat.sign(k[-1] == 'p', *((2000, 1200) if k[-1] == 'l' else (1100, 1700))); R(png, 56)
    elif k == 'car':
        s = car.build(a.name)
        for i in range(0, car.FR, 6 if a.draft else 1): car.look(s, i / (car.FR - 1)); R(png.replace('.png', '-%02d.png' % i), 64, alpha=True, noise=.02)
    json.dump(info, open(png + '.json', 'w'))

def save(k, png, out):
    from PIL import Image
    import numpy as np, cv2, glob
    J = lambda n: os.path.join(out, n); b = png.replace('.png', '-b.png'); op = lambda p: Image.open(p); z = 1 if not a.draft else .3
    def put(i, n, q, w=None, **o):
        if w and w * z < i.width: i = i.resize((round(w * z), round(i.height * w * z / i.width)), Image.LANCZOS)
        i.save(J(n), 'WEBP', quality=q, method=6, **o)
    info = json.load(open(png + '.json')); json.dump(info, open(os.path.join(tempfile.gettempdir(), 'glass-info-%s.json' % k), 'w'))
    if k[:4] == 'hero':
        im = op(png).convert('RGB'); m = k[-1]; put(im, k + '.webp', 80 if m == 'p' else 74); put(im, k + ('-1500.webp' if m == 'l' else '-800.webp'), 82 if m == 'p' else 78, 1500 if m == 'l' else 800)
        B = op(b).convert('RGB'); x0, y0 = round(info['box'][0] * im.width), round(info['box'][1] * im.height); x0, y0 = min(x0, im.width - B.width), min(y0, im.height - B.height); A_ = np.asarray(im.crop((x0, y0, x0 + B.width, y0 + B.height))).astype(np.int16); d = np.abs(np.asarray(B).astype(np.int16) - A_).max(2).astype(np.uint8)
        g = cv2.dilate((cv2.GaussianBlur(d, (0, 0), 1.2) > 9).astype(np.uint8), np.ones((7, 7), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(g); keep = np.isin(lab, [i for i in range(1, n) if st[i, 4] > (700 if not a.draft else 60)]); al = cv2.GaussianBlur(cv2.dilate(keep.astype(np.uint8) * 255, np.ones((5, 5), np.uint8)), (0, 0), 2.6)
        ys, xs = np.where(al > 4); bx = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1); rgba = np.dstack([np.asarray(B), al])[bx[1]:bx[3], bx[0]:bx[2]].copy(); rgba[rgba[..., 3] < 3] = 0; put(Image.fromarray(rgba), 'crack-%s.webp' % m, 80, 1500 if m == 'l' and (bx[2] - bx[0]) > 1500 else None, alpha_quality=80)
        full = im.copy(); full.paste(B, (x0, y0), Image.fromarray(al)); place = [round(v, 5) for v in ((x0 + bx[0]) / im.width, (y0 + bx[1]) / im.height, (bx[2] - bx[0]) / im.width, (bx[3] - bx[1]) / im.height)]; half = .024 if m == 'l' else .075; stops = [round(min(1, max(0, (v - place[0]) / place[2])), 4) for v in (info['chip'][0] + (.012 if m == 'l' else .05), *[t[0] + half for t in info['ticks']])]; stops[-1] = 1; tell(out, 'crack', m, dict(x=place[0], y=place[1], w=place[2], h=place[3], stops=stops))
        if m == 'p':        # the browser tab: the ring and the chip
            w = im.width; cx, cy = info['chip'][0] * w, info['chip'][1] * im.height; r = w * .15; full.crop((int(cx - r), int(cy - r), int(cx + r), int(cy + r))).resize((180, 180), Image.LANCZOS).save(J('icon.png'), optimize=True)
    elif k[:3] == 'end': im = op(png).convert('RGB'); put(im, k + '.webp', 66); put(im, k + ('-1500.webp' if k[-1] == 'l' else '-800.webp'), 70, 1500 if k[-1] == 'l' else 800)
    elif k in ('shield', 'chip', 'crack', 'coins', 'wiper'):
        i = op(png)
        if k in ('coins', 'wiper'):      # let the soft shadow run out before the picture's edge, or it shows as a box
            p = np.asarray(i).astype(np.float32); al = p[..., 3] / 255; h, w = al.shape; e = np.minimum(np.minimum(np.arange(w), w - 1 - np.arange(w))[None] / (w * .035), np.minimum(np.arange(h), h - 1 - np.arange(h))[:, None] / (h * .16)); e = np.clip(e, 0, 1); e = e * e * (3 - 2 * e); soft = np.clip((al - .12) / .88, 0, 1) * e; q = np.clip((al - .75) / .2, 0, 1); p[..., 3] = (soft * (1 - q) + al * q) * 255; i = Image.fromarray(p.astype(np.uint8))
        put(i, k + '.webp', 78, dict(shield=1400, chip=520, crack=1800, coins=1200, wiper=1500)[k], alpha_quality=60 if k == 'shield' else 82)
    elif k[:4] == 'back': tell(out, 'lines', k[-1], info); w = 1400 if k[-1] == 'l' else 900; put(op(png), k + '.webp', 46, w, alpha_quality=40); put(op(b), k + '-on.webp', 66, w, alpha_quality=60)
    elif k == 'macro': put(op(png).convert('RGB'), 'macro.webp', 66); put(op(b).convert('RGB'), 'macro-after.webp', 66)
    elif k[:4] == 'sign': put(op(png).convert('RGB'), k + '.webp', 66)
    elif k == 'car':
        for f in sorted(glob.glob(png.replace('.png', '-*.png'))): put(op(f), 'car-%s.webp' % f[-6:-4], 54, 960, alpha_quality=55)

def tell(out, what, m, v):
    """the page needs to know where things landed in the pictures; those numbers live between /*what*/ marks in its script"""
    p = os.path.join(out, 'index.html')
    if not os.path.exists(p): return
    t = open(p, encoding='utf-8').read(); r = re.compile(r'(/\*%s\*/)(.*?)(/\*%s\*/)' % (what, what), re.S); q = r.search(t)
    if q: d = json.loads(q[2]); d[m] = v; open(p, 'w', encoding='utf-8').write(t[:q.start(2)] + json.dumps(d, separators=(',', ':')) + t[q.end(2):])

def card(out, S):
    """the picture that shows when the link gets texted: the first picture, the crack, the headline and the phone number"""
    from PIL import Image, ImageDraw, ImageFont
    J = lambda n: os.path.join(out, n)
    if not all(os.path.exists(J(n)) for n in ('hero-l.webp', 'crack-l.webp', 'index.html')): return
    im = Image.open(J('hero-l.webp')).convert('RGB'); w, h = im.size; c = json.loads(re.search(r'/\*crack\*/(.*?)/\*crack\*/', open(J('index.html'), encoding='utf-8').read(), re.S)[1])['l']; k = Image.open(J('crack-l.webp')).convert('RGBA').resize((round(c['w'] * w), round(c['h'] * h)), Image.LANCZOS); im.paste(k, (round(c['x'] * w), round(c['y'] * h)), k)
    t = int(w * .035); im = im.crop((0, t, w, t + int(w * 630 / 1200))).resize((1200, 630), Image.LANCZOS); d = ImageDraw.Draw(im); F = os.path.join(HERE, 'fonts', 'overpass.ttf')
    def f(s, v=900): x = ImageFont.truetype(F, s); x.set_variation_by_axes([v]); return x
    t = S['headline']; s = 100
    while f(s).getlength(t) > 1110: s -= 2
    d.text((45, 34), t, font=f(s), fill=(255, 255, 255)); d.text((45, 520), S['phone'], font=f(84), fill=(255, 255, 255)); im.save(J('card.jpg'), quality=84, optimize=True)

def settings(page, name=None):
    """read the settings block, change the name if asked, and write the tags that Google and text previews read"""
    t = open(page, encoding='utf-8').read(); m = re.search(r'(<script type="application/json" id="shop">)(.*?)(</script>)', t, re.S); raw = m[2]
    if name: raw = re.sub(r'("name":\s*)"(?:[^"\\]|\\.)*"', lambda q: q[1] + json.dumps(name.replace('|', ' '), ensure_ascii=False), raw, count=1); raw = re.sub(r'("etched":\s*)"(?:[^"\\]|\\.)*"', lambda q: q[1] + json.dumps(name, ensure_ascii=False), raw, count=1)
    S = json.loads(raw); e = lambda x: html.escape(x, quote=False).replace('"', '&quot;'); say = 'Call or text ' + S['phone'] + '.'; slug = os.path.basename(os.path.normpath(os.path.dirname(os.path.abspath(page))))
    head = '\n'.join(['<!-- head:start (written by build.py --sync) -->', '<title>%s</title>' % e('%s in %s | %s' % (S['trade'], S['city'], S['name'])), '<meta name="description" content="%s">' % e(S['intro'] + ' ' + say), '<meta property="og:title" content="%s">' % e(S['name'] + ', ' + S['city']), '<meta property="og:description" content="%s">' % e(S['headline'] + ' ' + say),
        '<meta property="og:image" content="https://mainfront.ca/%s/card.jpg">' % slug, '<meta property="og:url" content="https://mainfront.ca/%s/">' % slug, '<!-- head:end -->'])
    t = t[:m.start(2)] + raw + t[m.end(2):]; t = re.sub(r'<!-- head:start.*?head:end -->', lambda _: head, t, flags=re.S); open(page, 'w', encoding='utf-8').write(t); return S

if a.one: k, png = a.one.split('|'); shot(k, png); sys.exit()
page = os.path.join(a.out, 'index.html'); new = not os.path.exists(page) and os.path.normpath(a.out) != SAMPLE; S = None; dest = os.path.join(HERE, 'draft') if a.draft else a.out
if not a.draft:
    if new:
        if not a.name: sys.exit('Give the shop a name: --name "Your Shop Name"')
        shutil.copytree(SAMPLE, a.out); print('Copied the sample to', a.out)
    if os.path.exists(page): S = settings(page, a.name)
    if a.sync: card(a.out, S); sys.exit('Settings are in step for ' + S['name'])
name = a.name or (S and S.get('etched') or S and S['name']) or 'Loose Gravel Auto Glass'; os.makedirs(dest, exist_ok=True); todo = a.only.split(',') if a.only else ALL if a.all else NAMED; t0 = time.time()
for i, k in enumerate(todo):
    t = time.time(); tmp = tempfile.mkdtemp(prefix='glass-'); png = os.path.join(tmp, k + '.png')
    if a.reuse: save(k, os.path.join(a.reuse, k + '.png'), dest); os.rmdir(tmp); print('re-saved', k); k == 'hero-l' and card(dest, S); continue
    r = subprocess.run([sys.executable, os.path.abspath(__file__), '--name', name, '--one', k + '|' + png, '--spp', str(a.spp)] + (['--draft'] if a.draft else []), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode or not os.path.exists(png + '.json'): sys.exit(r.stdout[-3000:])
    if a.keep: shutil.copytree(tmp, a.keep, dirs_exist_ok=True)
    save(k, png, dest); shutil.rmtree(tmp); print('%2d/%d  %-8s %4.0fs' % (i + 1, len(todo), k, time.time() - t), flush=True)
    if k == 'hero-l' and S: card(dest, S)
print('Done in %.0f minutes -> %s' % ((time.time() - t0) / 60, dest))
