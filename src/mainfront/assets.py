#!/usr/bin/env python3
"""Makes every picture the Mainfront site uses. Run from the repo root:  python3 src/mainfront/assets.py [site ids]

For each entry in sites.json it opens the real sample, photographs it on a phone, and puts that behind the red door.
Needs: playwright with Chrome, pillow, fonttools + brotli (font only)."""
import base64, functools, http.server, io, json, os, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = ROOT + '/mainfront/s'
SITES = json.load(open(HERE + '/sites.json')); only = sys.argv[1:]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
# photograph the samples on a weekday at noon so their open signs say open
OPEN = "(()=>{const D=Date,t=D.UTC(2027,0,12,19,20),s=D.now();class X extends D{constructor(...a){if(a.length)super(...a);else super(t+(D.now()-s))}static now(){return t+(D.now()-s)}}window.Date=X})()"
# the home town stays off the Mainfront site
NOTOWN = "()=>{const w=document.createTreeWalker(document.body,4);let n;while(n=w.nextNode())n.nodeValue=n.nodeValue.replace(/,? ?Stony Plain(, AB)?/g,'')}"
def save(im, name, q=80): im.convert('RGB').save(f'{OUT}/{name}.webp', quality=q, method=6)
os.makedirs(OUT, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    shot = {}
    for s in SITES:
        if only and s['id'] not in only: continue
        c = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True, timezone_id='America/Edmonton'); c.add_init_script(OPEN)
        c.route('**/track.js', lambda r: r.abort()); c.route('**/script.google.com/**', lambda r: r.abort())
        g = c.new_page(); g.goto(f'http://127.0.0.1:{PORT}/{s["dir"]}/'); g.wait_for_timeout(3500); g.evaluate(NOTOWN); g.wait_for_timeout(200)
        im = Image.open(io.BytesIO(g.screenshot())).convert('RGB'); shot[s['id']] = im
        save(im.resize((560, 1212), Image.LANCZOS), 'site-' + s['id'], 74)
        # a long strip of the same page, for the slow scroll when a mouse rests on it
        h = g.evaluate('document.documentElement.scrollHeight'); y = 0
        while y < h: g.evaluate(f'scrollTo(0,{y})'); g.wait_for_timeout(90); y += 500
        g.evaluate('scrollTo(0,0)'); g.wait_for_timeout(300)
        full = Image.open(io.BytesIO(g.screenshot(full_page=True))).convert('RGB'); full = full.crop((0, 0, 780, min(full.height, 5600)))
        save(full.resize((420, round(full.height * 420 / 780)), Image.LANCZOS), 'long-' + s['id'], 58); c.close(); print('photographed', s['id'])
    c = b.new_context(viewport={'width': 800, 'height': 1120}, device_scale_factor=1); g = c.new_page(); g.on('console', lambda m: 'GL Driver' in m.text or print(m.text[:300]))
    g.goto(f'http://127.0.0.1:{PORT}/src/mainfront/bake.html')
    def bake(im, angle, name='', size=None):
        f = io.BytesIO(); im.save(f, 'JPEG', quality=94)
        return Image.open(io.BytesIO(base64.b64decode(g.evaluate('a=>bake(...a)', ['data:image/jpeg;base64,' + base64.b64encode(f.getvalue()).decode(), angle, name, size]).split(',')[1])))
    for i, im in shot.items(): save(bake(im, 104), 'door-' + i, 80); print('behind the door', i)
    if not only or 'tirebiterz' in only:
        t = shot['auto'] if 'auto' in shot else shot['tirebiterz']
        save(bake(t, 0, 'YOUR NAME'), 'state-shut'); save(bake(t, 30, 'YOUR NAME'), 'state-ajar'); save(bake(t, 104), 'state-open'); save(bake(t, 0), 'shut')
        save(bake(shot.get('salon', t), 104, '', [1440, 854, 1.25, 690, 150, 228, -.35, 3.2]), 'about')
        # the picture that shows when a link is shared
        g.set_viewport_size({'width': 1200, 'height': 630}); bake(shot['tirebiterz'], 104, '', [1200, 630, 1, 700, 92, 182, -.45, 3.2, 0])
        mark = open(HERE + '/build.py').read().split("MARK = '")[1].split("'\n")[0].replace('class="dr" ', '')
        g.evaluate("m=>{const h=document.getElementById('h');h.hidden=false;h.innerHTML='<svg viewBox=\"0 -12 824.8 124\">'+m+'</svg><b>Customers try your website before they try you.</b><span>(825) 977-2662</span>'}", mark)
        g.wait_for_timeout(300); Image.open(io.BytesIO(g.screenshot())).convert('RGB').save(OUT + '/card.jpg', quality=86)
        # the first client, on a computer and on something narrower
        for n, w, h, k in (('tb-d', 1440, 854, 1.25), ('tb-m', 800, 552, 1.25)):
            c2 = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=k, timezone_id='America/Edmonton'); c2.add_init_script(OPEN); c2.route('**/track.js', lambda r: r.abort())
            q = c2.new_page(); q.goto(f'http://127.0.0.1:{PORT}/mainfront/tirebiterz/'); q.wait_for_timeout(3500); save(Image.open(io.BytesIO(q.screenshot())), n, 78); c2.close()
    b.close()
if not only:
    # the shop's name on a real object from its trade
    M = ROOT + '/mainfront/'
    for name, f, box, w in [('n-tire', 'tirebiterz/yard-l.webp', (1330, 20, 2310, 510), 980), ('n-caliper', 'auto/hero-l.webp', (1110, 50, 2270, 630), 1100), ('n-clipper', 'barber/hero-l.webp', (560, 640, 1960, 1240), 1100),
                            ('n-ring', 'salon/hero-d.webp', (90, 340, 1070, 830), 980), ('n-shovel', 'yard/hero-winter-d.webp', (600, 610, 1400, 1010), 800)]:
        im = Image.open(M + f).convert('RGB').crop(box); save(im.resize((w, round(im.height * w / im.width)), Image.LANCZOS), name, 78)
