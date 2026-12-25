#!/usr/bin/env python3
"""Casts a company's own name into the brass valve on the plumbing sample.

  New company (copies the sample into its own folder first, then renders only the pictures that show the name):
    python3 src/plumbing/build.py "Northern Lights Plumbing & Heating" --to northern-lights

  Check the fit first, about 2 minutes, saved to src/plumbing/draft and not to the site:
    python3 src/plumbing/build.py "Northern Lights Plumbing & Heating" --draft

  After editing the SETTINGS block in the page by hand (phone, city, hours...), so the tab title and link preview match:
    python3 src/plumbing/build.py --to northern-lights --text

  "BIG NAME|SMALLER LINE"   a | picks where the name breaks on the brass
  --paint "#0a5c36"         handwheel and lever colour (redoes every picture)
  --wall "#86d0ee"          wall colour behind the valve
  --only hero-l,close-p     just some pictures: hero-l hero-p close-l close-p stage find-l find-p bends levers
"""
import argparse, os, re, shutil, subprocess, sys, tempfile, time, html as H, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ROOT = os.path.dirname(os.path.dirname(HERE)); SITE = os.path.join(ROOT, 'mainfront')
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('name', nargs='?')
for k in ('to', 'paint', 'wall', 'only', 'out'): ap.add_argument('--' + k)
for k in ('draft', 'text'): ap.add_argument('--' + k, action='store_true')
ap.add_argument('--one', help=argparse.SUPPRESS); ap.add_argument('--tmp', help=argparse.SUPPRESS); ap.add_argument('--reuse', action='store_true', help=argparse.SUPPRESS); A = ap.parse_args()
NAMED = ['hero-l', 'hero-p', 'close-l', 'close-p']; REST = ['stage', 'find-l', 'find-p', 'bends', 'levers']      # only the first four show the name
K, S, VOX = (.4, .45, .022) if A.draft else (1, .42, .0125)

if A.one:       # one picture per process, so memory is handed back between them
    import scenes as s
    name, paint, wall = json.loads(A.name); k, _, m = A.one.partition('-')
    if k == 'hero': s.hero(m, name, paint, wall, A.tmp, K, S, VOX, not A.draft)
    elif k == 'close': s.close(m, name, paint, A.tmp, K, S, VOX, not A.draft)
    elif k == 'stage': s.stage(paint, A.tmp, K, S, VOX)
    elif k == 'find': s.find(paint, A.tmp, K, S, VOX, m)
    elif k == 'bends': s.bends(A.tmp, K, S)
    elif k == 'levers': s.levers(paint, A.tmp, K, S)
    sys.exit()

src = os.path.join(SITE, 'plumbing'); site = os.path.join(SITE, A.to) if A.to else src
if A.to and not re.fullmatch(r'[a-z0-9-]+', A.to): sys.exit('--to is a folder name: small letters, numbers and dashes only')
if A.to and not A.draft:
    if A.name and os.path.exists(site) and not A.only: sys.exit(f'mainfront/{A.to} already exists. Pick another folder name, or leave the company name out to redo it from its own settings.')
    if not os.path.exists(site):
        if not A.name: sys.exit(f'mainfront/{A.to} does not exist yet. Give the company name too.')
        shutil.copytree(src, site); print('Copied the sample to mainfront/' + A.to)
page = os.path.join(site if os.path.exists(site) else src, 'index.html'); doc = open(page, encoding='utf8').read() if os.path.exists(page) else ''
def get(k, d=''): m = re.search(rf'^\s*{k}:\s*"((?:[^"\\]|\\.)*)"', doc, re.M); return json.loads('"' + m[1] + '"') if m else d
def put(k, v):
    global doc; doc = re.sub(rf'^(\s*{k}:\s*)"(?:[^"\\]|\\.)*"', lambda m: m[1] + json.dumps(v, ensure_ascii=False), doc, count=1, flags=re.M)
name = A.name or get('cast', 'Dryfoot|Plumbing & Heating'); paint = A.paint or get('handle', '#c4161c'); wall = A.wall or get('wall', '#86d0ee')
if doc and not A.draft and not A.out:
    if A.name: put('cast', A.name)
    if A.name and A.to: put('name', re.sub(r'\s*\|\s*', ' ', A.name)); put('short', re.split(r'\||\s+(?=Plumbing|Heating|Mechanical|Drain|Gas)', A.name)[0].strip())
    if A.paint: put('handle', paint)
    if A.wall: put('wall', wall)
    # link previews can't run the page's script, so the title and preview are written into the page here
    e = lambda t: H.escape(t, quote=True); u = f'https://mainfront.ca/{os.path.basename(site)}/'; n, c, r, ph = (e(get(k)) for k in ('name', 'city', 'province', 'phone'))
    head = f'''<!--stamp-->
<title>{n} | {c}, {r}</title>
<meta name="description" content="Plumbing and heating in {c}. Turn the water off, tell us what’s leaking, blocked or cold, and text it in. {ph}.">
<meta property="og:title" content="{n}, {c}">
<meta property="og:description" content="Righty tighty. Then call {ph}.">
<meta property="og:image" content="{u}card.jpg">
<meta property="og:url" content="{u}">
<!--/stamp-->'''
    doc = re.sub(r'<!--stamp-->.*?<!--/stamp-->', lambda m: head, doc, flags=re.S); open(page, 'w', encoding='utf8').write(doc)
if A.text: sys.exit('The title and link preview match the settings now: ' + page)

out = A.out or (os.path.join(HERE, 'draft') if A.draft else site); os.makedirs(out, exist_ok=True); tmp = A.tmp or tempfile.mkdtemp(prefix='valve-'); os.makedirs(tmp, exist_ok=True)
todo = A.only.split(',') if A.only else (['hero-l', 'hero-p'] if A.draft else NAMED if A.name and not A.paint else NAMED + REST); T0 = time.time()
from PIL import Image, ImageDraw, ImageFilter, ImageFont
def webp(im, f, q, w=None):
    if w: w = int(w * K)
    if w and w < im.width: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    if im.mode == 'RGB': im = im.filter(ImageFilter.UnsharpMask(1.3, 55, 1))      # the noise cleaner softens fine wear, this brings it back
    p = os.path.join(out, f); im.save(p, 'WEBP', quality=q, method=6, alpha_quality=80); print(f'   {f:20} {im.width}x{im.height}  {os.path.getsize(p) // 1024} KB', flush=True)
def facts(**k):
    """numbers the page needs to line pictures up. Written into the page, so nothing has to be measured by hand"""
    global doc
    if A.draft or A.out or not doc: print('   ', k); return
    d = json.loads(re.search(r'/\*fit\*/(.*?)/\*end\*/', doc, re.S)[1]); d.update(k); doc = re.sub(r'/\*fit\*/.*?/\*end\*/', lambda m: '/*fit*/' + json.dumps(d, separators=(',', ':')) + '/*end*/', doc, flags=re.S); open(page, 'w', encoding='utf8').write(doc)
def sheet(tag, f, n, w, q, full=.97, soft=.012):
    """the turning pictures side by side in one file, edges feathered so they melt into the still"""
    import numpy as np
    ims = [Image.open(f'{tmp}/{tag}-{i:02d}.png') for i in range(n)]; ims = [im.filter(ImageFilter.UnsharpMask(1.3, 55, 1)) if im.mode == 'RGB' else im for im in ims]; h = round(ims[0].height * w * K / ims[0].width); w = int(w * K); W = Image.new('RGBA', (w * n // 2, h * 2)); m = Image.new('L', (w * 2, h * 2)); d = ImageDraw.Draw(m); d.ellipse([w * (1 - full), h * (1 - full), w * (1 + full), h * (1 + full)], fill=255); m = m.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(w * soft))
    for i, im in enumerate(ims):
        im = im.convert('RGBA').resize((w, h), Image.LANCZOS); a = np.asarray(im).copy(); a[..., 3] = (a[..., 3].astype(np.uint16) * np.asarray(m) // 255).astype(np.uint8); W.paste(Image.fromarray(a), (i % (n // 2) * w, i // (n // 2) * h))
    webp(W, f, q)
def shade(im, box):
    """the average colour of a strip of the picture, so the page's own background can match it"""
    w, h = im.size; return '#%02x%02x%02x' % im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h))).convert('RGB').resize((1, 1), Image.BOX).getpixel((0, 0))
def drop(im, u, clear=None):
    """swap the rendered shadow for one that ends cleanly, so the pieces join on the page without a visible box around them"""
    import numpy as np
    a = np.asarray(im).copy(); solid = np.where((a[..., :3].max(-1) >= 26) | (a[..., 3] > 250), a[..., 3], 0).astype(np.uint8); solid[solid < 150] = 0
    import cv2; n_, lab, st, _ = cv2.connectedComponentsWithStats((solid > 0).astype(np.uint8)); solid[lab != 1 + int(np.argmax(st[1:, 4]))] = 0      # keep the pipe, drop stray specks
    shut = cv2.morphologyEx((solid > 0).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((max(3, int(.10 * u) | 1),) * 2, np.uint8)); solid = np.where((shut > 0) & (solid == 0), np.where(a[..., 3] > 120, 255, 0), solid).astype(np.uint8)      # very dark metal at the edge is still metal
    hard = Image.fromarray(solid); base = hard.copy()
    if clear: base.paste(0, (0, 0, clear, base.height))
    pad = int(2 * u); big = Image.new('L', (im.width + pad * 2, im.height + pad * 2)); big.paste(base, (pad, pad))
    for x0, x1, to in ((0, pad, 'l'), (pad + im.width, big.width, 'r')):                       # pretend the pipe carries on past the picture
        col = base.crop((0, 0, 1, base.height)) if to == 'l' else base.crop((base.width - 1, 0, base.width, base.height)); big.paste(col.resize((pad, base.height)), (x0, pad))
    sh = Image.new('L', big.size); sh.paste(big, (int(.18 * u), int(.27 * u))); sh = sh.filter(ImageFilter.GaussianBlur(.11 * u)).crop((pad, pad, pad + im.width, pad + im.height)).point(lambda v: int(v * .32)); out_ = Image.new('RGBA', im.size, (8, 24, 34, 0)); out_.putalpha(sh)
    a[..., 3] = solid; out_.alpha_composite(Image.fromarray(a)); return out_
def fade(im):
    """the stage shadow, faded to nothing before the picture's sides"""
    import numpy as np
    a = np.asarray(im).copy(); al = a[..., 3].astype(np.float32); sh = (a[..., :3].max(-1) < 26) & (al < 250); x = np.arange(im.width) / im.width; f = np.clip(np.minimum(x / .22, (1 - x) / .22), 0, 1); f = f * f * (3 - 2 * f)
    al = np.where(sh, np.clip(al - 22, 0, 255) * .85 * f[None], al); a[..., 3] = al.astype(np.uint8); return Image.fromarray(a)

for i, k in enumerate(todo):
    t = time.time(); print(f'{i + 1}/{len(todo)}  {k}', flush=True)
    r = subprocess.CompletedProcess([], 0, '') if A.reuse else subprocess.run([sys.executable, os.path.abspath(__file__), json.dumps([name, paint, wall]), '--one', k, '--tmp', tmp] + (['--draft'] if A.draft else []), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode or 'Traceback' in r.stdout: sys.exit(r.stdout[-3000:])
    for l in r.stdout.splitlines():
        if l.startswith('cast:'): print('   ' + l)
    J = lambda f: json.load(open(f'{tmp}/{f}.json')); O = lambda f: Image.open(f'{tmp}/{f}.png'); m = k[-1]
    if k[:4] == 'hero':
        im = O(k).convert('RGB'); webp(im, f'{k}.webp', 80); webp(im, f'{k}-{1600 if m == "l" else 800}.webp', 78, 1600 if m == 'l' else 800)
        if not A.draft: sheet(f'spin-{m}', f'spin-{m}.webp', 8, 620 if m == 'l' else 620, 70); facts(**{'hero_' + m: [round(x, 5) for x in J(f'spin-{m}')]})
        if m == 'l': facts(air=shade(im, (0, .97, 1, 1)))
        if m == 'l':        # the picture people see when the link is texted to them
            import valve as v
            c = im.resize((1200, 675), Image.LANCZOS).crop((0, 22, 1200, 652)); d = ImageDraw.Draw(c); f = lambda z: ImageFont.truetype(v.FONT, z); ink = (12, 34, 48)
            d.text((44, 92), 'Righty', font=f(138), fill=ink); d.text((1156, 92), 'tighty.', font=f(138), fill=ink, anchor='ra'); t2 = 'Then call ' + get('phone', '780-555-0164'); z = 108
            while f(z).getlength(t2) > 1112: z -= 2
            d.text((600, 512), t2, font=f(z), fill=ink, anchor='mm'); c.save(os.path.join(out, 'card.jpg'), quality=86)
    if k[:5] == 'close':
        im = O(k).convert('RGB'); webp(im, f'{k}.webp', 78)
        if m == 'l': facts(night=shade(im, (0, .97, 1, 1)))
        if not A.draft: sheet(f'cspin-{m}', f'cspin-{m}.webp', 8, 600, 68); facts(**{'close_' + m: [round(x, 5) for x in J(f'cspin-{m}')]})
    if k == 'stage':
        im = fade(O('stage')); j = J('stage'); r = j['wheel']; hole = Image.new('L', im.size, 255); a_, b_ = im.size; mx, my, rx, ry = (r[0] + r[2]) / 2 * a_, (r[1] + r[3]) / 2 * b_, (r[2] - r[0]) / 2 * a_ * .925, (r[3] - r[1]) / 2 * b_ * .925
        ImageDraw.Draw(hole).ellipse([mx - rx, my - ry, mx + rx, my + ry], fill=0); al = im.getchannel('A'); im.putalpha(Image.composite(al, Image.new('L', im.size, 0), hole.filter(ImageFilter.GaussianBlur(1)))); webp(im, 'stage.webp', 80); sheet('tspin', 'wheel.webp', 12, 620, 66, .945, .004); facts(stage=j)      # the wheel's own pictures fill the hole
        e = im.crop((0, im.height - 12, im.width, im.height)).resize((im.width, 1), Image.BOX).resize((im.width, 16)); e.save(os.path.join(out, 'run.webp'), 'WEBP', lossless=True)      # plain pipe, stretched up and down past the picture
        w = O('tspin-00').convert('RGBA'); s_ = min(w.size); w = w.crop(((w.width - s_) // 2, (w.height - s_) // 2, (w.width + s_) // 2, (w.height + s_) // 2)).resize((180, 180), Image.LANCZOS); mk = Image.new('L', (720, 720)); ImageDraw.Draw(mk).ellipse([24, 24, 696, 696], fill=255); bg = Image.new('RGBA', (180, 180), (13, 36, 48, 255)); bg.alpha_composite(w); bg.putalpha(mk.resize((180, 180), Image.LANCZOS)); bg.quantize(200).save(os.path.join(out, 'icon.png'))
    if k[:4] == 'find': im = O(k).convert('RGB'); webp(im, f'{k}.webp', 72); facts(**{'find_' + m: J(k), **({'stone': shade(im, (0, .96, 1, 1))} if m == 'p' else {})})
    if k == 'bends':
        n = O('bends').width; u = n / 10; im = drop(O('bends'), u); q = round(2.7 * u)
        for f, b in (('tl', (0, 0)), ('tr', (n - q, 0)), ('bl', (0, n - q)), ('br', (n - q, n - q))): webp(im.crop((b[0], b[1], b[0] + q, b[1] + q)), f'pipe-{f}.webp', 80, 270)
        webp(im.crop((q, 0, n - q, q)), 'pipe-h.webp', 80, 460); webp(im.crop((n - q, q, n, n - q)), 'pipe-v.webp', 80, 270)
    if k == 'levers':
        for f in ('open', 'shut'): im = O('lever-' + f); u = im.width / 9.6; webp(drop(im, u, int(1.5 * u)), f'lever-{f}.webp', 80)
    print(f'   {time.time() - t:.0f} s', flush=True)
if not A.tmp: shutil.rmtree(tmp, ignore_errors=True)
print(f'Done in {(time.time() - T0) / 60:.0f} minutes. Pictures are in {out}')
