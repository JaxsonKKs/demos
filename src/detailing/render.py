#!/usr/bin/env python3
"""Puts a shop's own name on the detailing sample: the chrome on the truck, the settings, the tab title and the link preview.

  New shop (copies the sample into its own folder first, renders only the pictures that show the name):
    python3 src/detailing/render.py --name "Your Shop Name" --out mainfront/your-shop

  After editing the settings block at the top of index.html by hand (phone, hours, owner...):
    python3 src/detailing/render.py --sync --out mainfront/your-shop

Name, paint colour and headline come from that settings block unless you give them here.
  --paint "#a11d21"   the truck's colour (re-renders everything)
  --lines "There's a|truck under|there"   what the finger writes, | for a new line
  --only hero-p,end   just some pictures          --draft   quick rough versions to check the fit"""
import argparse, os, sys, time, subprocess, tempfile, json, re, shutil, html
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
A.add_argument('--name'); A.add_argument('--paint'); A.add_argument('--lines'); A.add_argument('--sync', action='store_true')
SAMPLE = os.path.normpath(os.path.join(HERE, '..', '..', 'mainfront', 'detailing'))
A.add_argument('--only', default=''); A.add_argument('--draft', action='store_true'); A.add_argument('--out', default=SAMPLE); A.add_argument('--one', help=argparse.SUPPRESS)
a = A.parse_args(); ALL = 'hero-p hero-d hero-p0 hero-d0 out-clean out-dirty in-clean in-dirty foam inside gloss beads mud end cloth'.split()
NAMED = 'hero-p hero-d hero-p0 hero-d0 out-clean out-dirty end'.split()      # the only ones that show the shop's name

def shot(k, png, scale, spp):
    import truck as T, mud as M, bpy
    T.reset(); R = lambda **q: T.render(png, samples=spp, scale=scale, noise=.03 if a.draft else .014, **q)
    if k[:4] == 'hero' or k == 'end':
        m = None
        if k != 'end':
            w = M.finger_lines(a.lines.split('|'), .062, 1.135, .100, .146, [.77, .90, .90, .90]); m = M.make(writing=w, finger=.0118, swipes=[([(-.5, .525), (.1, .60), (.7, .60), (1.25, .655), (1.75, .90)], .099 if len(a.name) > 16 and ' ' in a.name else .082, 1.7)], hold=k[-1] == '0')      # ...0 is the moment before the cloth goes over the name
        T.side(a.paint, a.name, m, caked=k[-1] == '0', x1=2.9 if k == 'end' else 2.15); T.rig('end' if k == 'end' else 'hero')
        if k[:6] == 'hero-d': T.camera((-.30, -3.9, .86), (.72, 0, .86), 62, 2400, 1350, shift=(0, -.045))
        elif k[:6] == 'hero-p': T.camera((.35, -3.9, .86), (.555, 0, .86), 90, 1200, 1320)
        else: T.camera((-.25, -3.9, .86), (.70, 0, .86), 55, 2400, 1100, shift=(0, -.012))
        R(exposure=.3 if k == 'end' else 0)
    elif k in ('out-clean', 'out-dirty', 'in-clean', 'in-dirty'):
        o, d = k[0] == 'o', 'dirty' in k
        T.door_out(a.paint, a.name, M.make(seed=11) if d else None) if o else T.door_in(a.paint, d)
        T.rig('door', .5); g = bpy.data.objects['ground']; g.location.z = .5; g.is_shadow_catcher = True
        T.camera((.12 if o else .95, -4.6, 1.02), (.56, 0, 1.02), 118, 1160, 1300, shift=(0, .066)); R(alpha=True)
    elif k in ('foam', 'gloss', 'beads', 'mud'):
        T.closeup(a.paint, k, M.make(seed=11) if k == 'mud' else None); T.rig('close'); T.camera((.72, -3.2, .99), (.975, 0, .945), 208, 1200, 1200); R(exposure=dict(gloss=.4, beads=.3).get(k, 0))
    elif k == 'inside':
        T.door_in(a.paint); T.rig('door', .5); T.camera((.80, -3.2, 1.10), (.56, 0, .90), 160, 1200, 1200); R(exposure=.8)
    elif k == 'cloth':
        T.cloth(); T.sun((-.8, -.6, .7), 4.5, col=(1, .95, .88)); T.softbox((.5, -1, .6), (0, 0, 0), (1, 1), 12); T.camera((0, -1.2, 0), (0, 0, 0), 190, 420, 380); R(alpha=True)

def save(k, png, out):
    from PIL import Image
    im = Image.open(png); w, h = im.size; j = lambda n: os.path.join(out, n)
    put = lambda i, n, q, **o: i.save(j(n), 'WEBP', quality=q, method=6, **o)
    if k[:6] == 'hero-d':
        put(im, k + '.webp', 66); put(im.resize((w * 2 // 3, h * 2 // 3), Image.LANCZOS), k + '-1600.webp', 72)
        if k[-1] == '0': return
        c = im.crop((int(w * .10), int(h * .12), int(w * .84), int(h * .12) + int(w * .74 * 630 / 1200))).resize((1200, 630), Image.LANCZOS); c.convert('RGB').save(j('card.jpg'), quality=84, optimize=True)
    elif k[:6] == 'hero-p': put(im, k + '.webp', 68); put(im.resize((w * 2 // 3, h * 2 // 3), Image.LANCZOS), k + '-800.webp', 74)
    elif k == 'cloth': put(im, 'cloth.webp', 80, alpha_quality=80)
    elif im.mode == 'RGBA':                                                    # let the shadow fade out before the picture's edge
        import numpy as np
        p = np.asarray(im).astype(np.float32); al = np.clip((p[..., 3] / 255 - .05) / .95, 0, 1); x = np.arange(w) / w; f = np.clip(x / .045, 0, 1) * np.clip((1 - x) / .055, 0, 1); f = f * f * (3 - 2 * f)
        p[..., 3] = np.where(al > .97, al, al * f[None]) * 255
        put(Image.fromarray(p.astype(np.uint8)), k + '.webp', 78, alpha_quality=85)
    else: put(im.resize((w * 5 // 6, h * 5 // 6), Image.LANCZOS) if k in ('foam', 'gloss', 'beads', 'mud', 'inside') else im, k + '.webp', 72)

def settings(page, **change):
    """read the shop block, make changes, and write the head tags that link previews read"""
    t = open(page, encoding='utf-8').read(); m = re.search(r'(<script type="application/json" id="shop">)(.*?)(</script>)', t, re.S); raw = m[2]
    for k, v in change.items():
        if v is not None: raw = re.sub(r'("%s":\s*)"(?:[^"\\]|\\.)*"' % k, lambda q: q[1] + json.dumps(v, ensure_ascii=False), raw, count=1)
    S = json.loads(raw); e = lambda x: html.escape(x, quote=False).replace('"', '&quot;'); say = 'Call or text ' + S['phone'] + '.'; slug = os.path.basename(os.path.normpath(os.path.dirname(os.path.abspath(page))))
    head = '\n'.join(['<!-- head:start (written by render.py --sync) -->', '<title>%s</title>' % e('%s in %s | %s' % (S['trade'].title(), S['city'], S['name'])),
        '<meta name="description" content="%s">' % e(S['intro'] + ' ' + say), '<meta property="og:title" content="%s">' % e(S['name'] + ', ' + S['city']), '<meta property="og:description" content="%s">' % e(S['headline'].replace('|', ' ') + '. ' + say),
        '<meta property="og:image" content="https://mainfront.ca/%s/card.jpg">' % slug, '<meta property="og:url" content="https://mainfront.ca/%s/">' % slug, '<!-- head:end -->'])
    t = t[:m.start(2)] + raw + t[m.end(2):]; t = re.sub(r'<!-- head:start.*?head:end -->', lambda _: head, t, flags=re.S); open(page, 'w', encoding='utf-8').write(t); return S

if a.one:
    shot(*a.one.split('|')[:2], .4 if a.draft else 1.0, 32 if a.draft else 84)
else:
    page = os.path.join(a.out, 'index.html'); new = not os.path.exists(page)
    if new:
        shutil.copytree(SAMPLE, a.out, dirs_exist_ok=True); print('Copied the sample to', a.out)
    S = settings(page, name=a.name, headline=a.lines, paint=a.paint)
    if a.sync: sys.exit('Settings are in step for ' + S['name'])
    colour = S['colours']['paint'] if a.paint else '#007a84' if S['colours']['paint'] == '#00747d' else S['colours']['paint']      # the render sits a shade lighter than the page
    todo = a.only.split(',') if a.only else NAMED if (new or a.name) and not a.paint else ALL; t0 = time.time()
    for i, k in enumerate(todo):
        t = time.time(); png = os.path.join(tempfile.gettempdir(), 'detailing-%d-%s.png' % (os.getpid(), k))
        r = subprocess.run([sys.executable, os.path.abspath(__file__), '--name', S['name'], '--paint', colour, '--lines', S['headline'], '--one', k + '|' + png] + (['--draft'] if a.draft else []), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        if r.returncode or not os.path.exists(png): sys.exit(r.stdout[-3000:])
        save(k, png, a.out); os.remove(png); print('%2d/%d  %-10s %4.0fs' % (i + 1, len(todo), k, time.time() - t), flush=True)
    print('Done in %.0f minutes.' % ((time.time() - t0) / 60))
