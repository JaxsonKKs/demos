#!/usr/bin/env python3
"""Puts a salon's own name on the ring, everywhere the ring shows its name.

  New salon (copies the sample into its own folder, then renders the pictures that carry the name):
    python3 src/salon/render.py --name "Northern Lights Hair" --to northern-lights

  After editing the settings at the top of index.html by hand, so the tab title and link preview match:
    python3 src/salon/render.py --to northern-lights --text

  --draft            small and rough, about two minutes, saved to src/salon/draft/ and never to the site
  --only hero-p,end  just some pictures           --all   every picture, about an hour and a half
  "Northern Lights|Hair & Colour" in --name picks where a long name breaks onto its second row"""
import argparse, os, sys, time, subprocess, tempfile, json, re, shutil, html
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..', '..', 'mainfront')); SAMPLE = os.path.join(ROOT, 'salon')
A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('--name'); A.add_argument('--to', default='salon'); A.add_argument('--text', action='store_true'); A.add_argument('--draft', action='store_true'); A.add_argument('--only', default=''); A.add_argument('--all', action='store_true'); A.add_argument('--one', help=argparse.SUPPRESS)
NAMED = 'hero-p hero-d ring'.split(); SHADE = 'copper espresso honey black chestnut auburn cherry ash platinum silver rose teal'.split(); FAN = 'cut colour highlights curls blowout braid'.split()
ALL = NAMED + ['ring0', 'comb', 'end', 'cut'] + ['shade-' + k for k in SHADE] + ['fan-' + k for k in FAN]
SCENE = dict(ring='toolring', ring0='plainring'); SPP = dict(hero=34, shade=26, fan=26, cut=28, ring=90, ring0=70, comb=70, end=40); GAMMA = dict(black=1.7, espresso=1.25)

def layer(im, g=1.):
    """see-through pictures: soften the shadow, deepen very dark hair, and fade everything out before the picture's edge"""
    import numpy as np
    p = np.asarray(im).astype(np.float32); a = p[..., 3] / 255; c = p[..., :3].max(-1); sh = (a < .97) * np.clip((26 - c) / 26, 0, 1); a = a * (1 - .42 * sh); a = np.clip((a - .015) / .985, 0, 1); h, w = a.shape; x = np.arange(w) / w; e = np.clip(np.minimum(x, 1 - x) / .05, 0, 1)[None] * np.clip((1 - np.arange(h) / h) / .05, 0, 1)[:, None]; a = np.where(a > .97, a, a * e); p[..., :3] = 255 * (p[..., :3] / 255)**g; p[..., 3] = a * 255
    from PIL import Image; return Image.fromarray(p.clip(0, 255).astype(np.uint8), 'RGBA')

def save(k, png, out):
    from PIL import Image, ImageDraw, ImageEnhance
    im = Image.open(png); im.load(); w, h = im.size; j = lambda n: os.path.join(out, n); put = lambda i, n, q, **o: i.save(j(n), 'WEBP', quality=q, method=6, **o)
    if k[:4] == 'hero':
        put(im, k + '.webp', 86); s = 1600 if k == 'hero-d' else 800; put(im.resize((s, h * s // w), Image.LANCZOS), '%s-%d.webp' % (k, s), 88)
        if k == 'hero-d': y = int(h * .13); im.crop((0, y, int(w * .78), y + int(w * .78 * 630 / 1200))).resize((1200, 630), Image.LANCZOS).convert('RGB').save(j('card.jpg'), quality=86, optimize=True)
    elif k == 'end': put(im, 'end.webp', 82)
    else: put(layer(im, GAMMA.get(k.split('-')[-1], 1.)), k + '.webp', 80, alpha_quality=80)
    if k == 'ring0': r = int(h * 3.62 / 13); i = im.crop((w // 2 - r, h // 2 - r, w // 2 + r, h // 2 + r)); d = Image.new('L', i.size, 0); ImageDraw.Draw(d).ellipse((3, 3, 2 * r - 3, 2 * r - 3), fill=255); c = r - int(h * 2.03 / 13); ImageDraw.Draw(d).ellipse((c, c, 2 * r - c, 2 * r - c), fill=0); i = ImageEnhance.Contrast(ImageEnhance.Brightness(i.convert('RGB')).enhance(1.04)).enhance(1.3); i.putalpha(d); i.resize((176, 176), Image.LANCZOS).save(j('thumb.webp'), 'WEBP', quality=88, method=6)      # the ring you drag
    if k == 'ring': i = layer(im); b = i.crop((32, 0, 568, 536)).resize((180, 180), Image.LANCZOS); t = Image.new('RGBA', (180, 180), '#aac8d6'); t.alpha_composite(b); t.convert('RGB').save(j('icon.png'), optimize=True)

def chips(out):
    """the little hair samples on the buttons, cut from the same renders"""
    from PIL import Image
    f = [os.path.join(out, 'shade-%s.webp' % k) for k in SHADE]
    if all(map(os.path.exists, f)):
        S = Image.new('RGB', (150 * len(f), 150))
        for i, p in enumerate(f): S.paste(Image.open(p).convert('RGB').crop((215, 800, 365, 950)), (150 * i, 0))
        S.save(os.path.join(out, 'chips.webp'), 'WEBP', quality=78, method=6)

def settings(page, name=None):
    """read the settings block, change the name if there's a new one, and write the head tags that link previews read"""
    t = open(page, encoding='utf-8').read(); m = re.search(r'(<script type="application/json" id="shop">)(.*?)(</script>)', t, re.S); raw = m[2]
    if name: raw = re.sub(r'("name":\s*)"(?:[^"\\]|\\.)*"', lambda q: q[1] + json.dumps(name.replace('|', ' '), ensure_ascii=False), raw, count=1)
    S = json.loads(raw); e = lambda x: html.escape(x, quote=True); say = 'Call or text ' + S['phone'] + '.'; url = 'https://mainfront.ca/%s/' % os.path.basename(os.path.dirname(os.path.abspath(page))); H = S['headline'].replace('|', ' ')
    head = '\n'.join(['<!-- head:start, written by src/salon/render.py --text -->', '<title>%s</title>' % e('%s in %s | %s' % (S['trade'], S['town'], S['name'])), '<meta name="description" content="%s">' % e(S['intro'] + ' ' + say), '<meta property="og:title" content="%s">' % e('%s, %s' % (S['name'], S['town'])), '<meta property="og:description" content="%s">' % e(H + ' ' + say), '<meta property="og:image" content="%scard.jpg">' % url, '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">', '<meta property="og:url" content="%s">' % url, '<!-- head:end -->'])
    t = t[:m.start(2)] + raw + t[m.end(2):]; t = re.sub(r'<!-- head:start.*?head:end -->', lambda _: head, t, flags=re.S); open(page, 'w', encoding='utf-8').write(t); return S

if __name__ == '__main__':
    a = A.parse_args()
    if a.one:
        sys.path.insert(0, HERE); from shots import shot, render
        k, png = a.one.split('|', 1); al = shot(SCENE.get(k, k), a.name); render(png, .35 if a.draft else 1., 16 if a.draft else SPP[k.split('-')[0]], alpha=al, noise=.05 if a.draft else .025); os._exit(0)
    if not re.fullmatch(r'[a-z0-9-]+', a.to): sys.exit('--to is a folder name like northern-lights')
    out = os.path.join(ROOT, a.to); page = os.path.join(out, 'index.html')
    if a.draft: out = os.path.join(HERE, 'draft'); os.makedirs(out, exist_ok=True)
    elif not os.path.exists(page) and a.to != 'salon': shutil.copytree(SAMPLE, out); print('Copied the sample to', out)
    name = a.name
    if os.path.exists(page) and not a.draft: S = settings(page, a.name); name = a.name or S['name']
    if a.text: sys.exit(print('Title and preview now match the settings.'))
    todo = a.only.split(',') if a.only else ALL if a.all else NAMED; t0 = time.time()
    for i, k in enumerate(todo):
        t = time.time(); png = os.path.join(tempfile.gettempdir(), 'salon-%d-%s.png' % (os.getpid(), k)); r = subprocess.run([sys.executable, os.path.abspath(__file__), '--name', name or 'Pennyloop', '--one', k + '|' + png] + ['--draft'] * a.draft, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        if not os.path.exists(png): sys.exit(r.stdout[-3000:])
        if a.draft: shutil.move(png, os.path.join(out, k + '.png'))
        else: save(k, png, out); (shutil.copy(png, os.environ['KEEP']) if os.environ.get('KEEP') else None); os.remove(png)
        print('%2d/%d  %-16s %4.0fs' % (i + 1, len(todo), k, time.time() - t), flush=True)
    if not a.draft: chips(out)
    print('Done in %.0f minutes.' % ((time.time() - t0) / 60))
