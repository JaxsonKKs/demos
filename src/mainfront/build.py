#!/usr/bin/env python3
"""Builds mainfront.ca from src/mainfront. Run from the repo root:
     python3 src/mainfront/build.py              writes the live files into mainfront/
     python3 src/mainfront/build.py --to DIR     writes a self-contained preview copy into DIR
Pages are in pages/. The samples are in sites.json. Pictures come from assets.py."""
import hashlib, html, json, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
PREVIEW = sys.argv[sys.argv.index('--to') + 1] if '--to' in sys.argv else None
OUT = PREVIEW or ROOT + '/mainfront'
BASE = 'https://mainfront.ca/'; UPDATED = '2026-12-25'
SITES = json.load(open(HERE + '/sites.json')); BY = {s['id']: s for s in SITES}
PAGES = ['home', 'work', 'website-design', 'website-development', 'pricing', 'about', 'contact']
NAV = [('work', 'Work'), ('website-design', 'Design'), ('website-development', 'Development'), ('pricing', 'Pricing'), ('about', 'About')]
MARK = '<path fill="currentColor" d="M9.2 100H27.7V25L53.9 100H69L95.1 25V100H113.7V0H88.2L61.6 75.8L34.6 0H9.2ZM128.1 100H148.6L159.7 74.2H195.3L206 100H226.4L184.4 0H169.8ZM166.4 56.4 177.1 26.1 187.8 56.4ZM292.8 100H311.3V27.3L353.1 100H373.8V0H355.3V72.8L313.9 0H292.8ZM398.3 100H416.9V59H447.7V41.3H416.9V17.7H449.2V0H398.3ZM468.7 100H487.2V61.7L513.5 100H536.3L509.3 63.1C527.3 58.6 535.4 47.6 535.4 32.1C535.4 21.9 531.7 13.3 524.8 7.4C518.3 1.9 511.2 0 497.5 0H468.7ZM487.2 47.8V17.7H495.5C513.1 17.7 516.7 23.7 516.7 32.6C516.7 43.2 510.6 47.8 496.3 47.8ZM547.4 50.1C547.4 78.9 570.7 101.8 600.1 101.8C629.2 101.8 651.6 79.2 651.6 49.9C651.6 21.4 628.8 -1.8 600.2 -1.8C570.4 -1.8 547.4 20.8 547.4 50.1ZM566.1 50.1C566.1 30.7 580.7 16.1 599.9 16.1C618.5 16.1 633 31 633 50.2C633 69.4 618.9 83.9 599.9 83.9C581 83.9 566.1 69 566.1 50.1ZM671.7 100H690.2V27.3L732 100H752.7V0H734.2V72.8L692.8 0H671.7ZM769 17.7H787.5V100H806V17.7H824.6V0H769Z"/><path class="dr" fill="#d3122f" d="M235.5 0 L275.5 -12 V112 L235.5 100Z"/>'
def logo(): return f'<svg viewBox="0 -12 824.8 124" role="img" aria-label="Mainfront">{MARK}</svg>'
CALL = '<a class="call" href="tel:+18259772662"><span>{}(825) 977-2662</span></a>'

def page(slug):
    raw = open(f'{HERE}/pages/{slug}.html').read(); head, body = raw.split('\n---\n', 1)
    m = dict(l.split(': ', 1) for l in head.strip().splitlines()); home = slug == 'home'; r = '' if home else '../'
    def link(to):   # to = page slug, optionally with #part
        s, _, h = to.partition('#'); h = '#' + h if h else ''
        if s == 'home': return (r + ('index.html' if PREVIEW else '') or './') + h if not (home and h) else h
        return f'{r}{s}/' + ('index.html' if PREVIEW else '') + h
    def out(u): return u.replace('~', BASE if PREVIEW else r)
    def ext(u): return ' target="_blank" rel="noopener"' if PREVIEW or not u.startswith('~') else ''
    def door(i, eager=False):
        s = BY[i]; tag = {'client': 'Client', 'sample': 'Sample'}[s['kind']]
        return (f'<a class="door" href="{out(s["url"])}"{ext(s["url"])}><span class="pic" data-door="{html.escape(s["door"])}" data-long="{r}s/long-{i}.webp"><img src="{r}s/door-{i}.webp" width="900" height="1260" alt="The {html.escape(s["name"])} website on a phone, seen through an open red door"{"" if eager else " loading=lazy"}></span>'
                f'<span class="tx"><b>{html.escape(s["name"], False)}</b><span>{s["does"]}</span></span></a>')
    def pick():
        o = ''
        for n, i in enumerate(['tirebiterz', 'auto', 'salon', 'restaurant', 'barber', 'yard', 'plumbing', 'detailing', 'glass', 'smallengine']):
            s = BY[i]; what = 'Our first client' if s['kind'] == 'client' else 'A sample we made up'
            cap = f'<b>{html.escape(s["name"], False)}</b><br>{what}. <a href="{out(s["url"])}"{ext(s["url"])}>Go in</a>'
            o += f'<button type="button" aria-pressed="{"true" if not n else "false"}" data-door="{html.escape(s["door"])}" data-name="{html.escape(s["name"])}" data-src="{r}s/site-{i}.webp" data-url="{out(s["url"])}" data-cap="{html.escape(cap)}">{s["trade"]}</button>'
        return o
    def faq(ids):
        o = ''
        for q in ids.split(','):
            a, b = FAQ[q.strip()]; o += f'<details><summary>{a}</summary>' + ''.join(f'<p>{x}</p>' for x in b.split('|')) + '</details>'
        return o
    fill = {'call': CALL.format('Call '), 'call0': CALL.format(''), 'tool': TOOL, 'pick': pick(), 'yours': YOURS.replace('{{s}}', r + 's/'), 'msg': MSG}
    def tok(x):
        k, _, v = x.group(1).partition(':')
        if k == 'link': return link(v)
        if k == 'door': return door(v)
        if k == 'doors': return ''.join(door(s['id']) for s in SITES if s['kind'] == v)
        if k == 'faq': return faq(v)
        if k == 'url': return out(BY[v]['url'])
        if k == 'ext': return ext(BY[v]['url'])
        if k == 's': return r + 's/' + v
        if k == 'n': return str(len(SITES))
        if k == 'N': return dict(zip(range(9, 21), 'Nine Ten Eleven Twelve Thirteen Fourteen Fifteen Sixteen Seventeen Eighteen Nineteen Twenty'.split())).get(len(SITES), str(len(SITES)))
        return fill[k]
    for _ in range(3): body = re.sub(r'\{\{([\w-]+(?::[^}]*)?)\}\}', tok, body)
    url = BASE if home else f'{BASE}{slug}/'; title = m['title'].replace('{{n}}', str(len(SITES))); desc = m['description']
    cur = lambda s: ' aria-current="page"' if s == slug else ''
    nav = ''.join(f'<a href="{link(s)}"{cur(s)}>{t}</a>' for s, t in NAV)
    ld = [{'@type': 'Organization', '@id': BASE + '#org', 'name': 'Mainfront', 'url': BASE, 'logo': BASE + 'a/door.png', 'telephone': '+1-825-977-2662', 'email': 'mainfront.ca@gmail.com', 'areaServed': {'@type': 'Country', 'name': 'Canada'}}]
    if home: ld.append({'@type': 'WebSite', '@id': BASE + '#site', 'name': 'Mainfront', 'url': BASE, 'inLanguage': 'en-CA', 'publisher': {'@id': BASE + '#org'}})
    else: ld.append({'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Mainfront', 'item': BASE}, {'@type': 'ListItem', 'position': 2, 'name': m['crumb'], 'item': url}]})
    if 'service' in m:
        ld.append({'@type': 'Service', 'name': m['service'], 'serviceType': m['service'], 'url': url, 'provider': {'@id': BASE + '#org'}, 'areaServed': {'@type': 'Country', 'name': 'Canada'},
                   'offers': [{'@type': 'Offer', 'name': 'Front Door', 'price': '500', 'priceCurrency': 'CAD'}]})
    if slug == 'work': ld.append({'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': n + 1, 'name': s['name'], 'url': s['url'].replace('~', BASE)} for n, s in enumerate(SITES)]})
    js = (f'<script src="{r}s/door.js" defer></script>' if m.get('door') else '') + f'<script src="{r}s/site.js" defer></script>'
    if not PREVIEW: js += '<script src="https://jaxsonkks.github.io/demos/track.js" defer></script>'
    pre = f'<link rel="preload" href="{r}s/site-tirebiterz.webp" as="image">' if home else ''
    menu = ''.join(f'<li><a href="{link(s)}"{cur(s)}>{t}</a></li>' for s, t in [('home', 'Home')] + [(a, {'website-design': 'Website design', 'website-development': 'Development'}.get(a, b)) for a, b in NAV] + [('contact', 'Contact')])
    foot_s = ''.join(f'<li><a href="{out(BY[i]["url"])}"{ext(BY[i]["url"])}>{html.escape(BY[i]["name"], False)}</a></li>' for i in ('tirebiterz', 'auto', 'salon', 'restaurant', 'barber'))
    doc = f'''<!doctype html>
<html lang="en-CA" data-s="{r}s/">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">{'<meta name="claude:search" content="Private preview of the redesigned Mainfront website: a dark room where a red door opens onto real small business websites. Seven linked pages: home, work, website design, website development, pricing, about and contact.">' if PREVIEW else ''}
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Mainfront"><meta property="og:url" content="{url}">
<meta property="og:title" content="{m.get('og', title)}"><meta property="og:description" content="{desc}">
<meta property="og:image" content="{BASE}s/card.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="A red door open onto a tire shop’s website">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0f0e0e">
<link rel="icon" href="{r}a/door.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="{r}a/door.png">
<link rel="preload" href="{r}s/mf.woff2" as="font" type="font/woff2" crossorigin>{pre}
<link rel="stylesheet" href="{r}s/site.css">
<script type="application/ld+json">{json.dumps({'@context': 'https://schema.org', '@graph': ld}, ensure_ascii=False, separators=(',', ':'))}</script>
{js}
</head>
<body>
<a class="skip" href="#main">Skip to the page</a>
<header class="top"><a class="logo" href="{link('home')}" aria-label="Mainfront, home">{logo()}</a>
<nav aria-label="Main">{nav}{CALL.format('')}</nav><button class="mb" type="button" aria-expanded="false" aria-controls="menu">Menu</button></header>
<div class="menu" id="menu"><div><nav aria-label="Menu"><ul>{menu}</ul></nav><div><a class="n" href="tel:+18259772662">Call (825) 977-2662</a><div class="t"><a data-sms href="sms:+18259772662">Text us</a><a data-mail href="mailto:mainfront.ca@gmail.com">Email us</a></div></div></div></div>
<main id="main">
{body.strip()}
</main>
<footer class="end w"><div class="cols">
<div><a class="n" href="tel:+18259772662">(825) 977-2662</a><br><a data-sms href="sms:+18259772662">Text us</a><br><a data-mail href="mailto:mainfront.ca@gmail.com">mainfront.ca@gmail.com</a></div>
<ul><li><a href="{link('website-design')}">Website design</a></li><li><a href="{link('website-development')}">Website development</a></li><li><a href="{link('pricing')}">Pricing</a></li></ul>
<ul><li><a href="{link('work')}">Our work</a></li><li><a href="{link('about')}">About</a></li><li><a href="{link('contact')}">Contact</a></li></ul>
<ul>{foot_s}</ul></div>
<a class="wm" href="{link('home')}" aria-label="Mainfront, home">{logo()}</a>
<small><span>© 2026 Mainfront</span><span>Websites for small businesses across Canada</span></small></footer>
<nav class="bar" aria-label="Call or text"><a href="tel:+18259772662">Call us</a><a data-sms href="sms:+18259772662">Text us</a></nav>
</body>
</html>
'''
    if not PREVIEW:   # the styles go inside the page: as a separate file, someone loading mid-launch could get the new page with the old styles, and keep them for hours
        css = open(f'{OUT}/s/site.css').read().strip()
        css = re.sub(r'url\((?!["\']?(?:data:|https?:|/|#))(["\']?)', lambda x: f'url({x.group(1)}{r}s/', css); assert '</style' not in css
        doc = doc.replace(f'<link rel="stylesheet" href="{r}s/site.css">', f'<style>{css}</style>'); assert '<style>' in doc
    if not PREVIEW:   # browsers keep these files for hours, so a changed file gets a new address
        ver = lambda x: x.group(0) + '?v=' + hashlib.sha1(open(f'{OUT}/s/{x.group(1)}', 'rb').read()).hexdigest()[:8]
        doc = re.sub(r'(?<=/)?\bs/((?:site|door)\.(?:css|js)|state-\w+\.webp)(?=")', ver, doc)
    f = f'{OUT}/index.html' if home else f'{OUT}/{slug}/index.html'; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w').write(doc)

FAQ = json.load(open(HERE + '/faq.json'))
MSG = '<div class="msg" hidden role="status"><p class="mt"></p><div class="r"><a class="bt" data-em href="mailto:mainfront.ca@gmail.com">Email it</a><button class="bt" type="button" data-cp>Copy it</button></div><p>To text it, send it to <strong style="color:inherit">(825) 977-2662</strong>.</p></div>'
TOOL = '<div class="tool" id="tool"><div class="tabs" role="tablist" aria-label="Pick a trade"></div><div class="flds" id="tool-p" role="tabpanel" style="display:grid;gap:1.15rem"></div><div class="bub" aria-live="polite"><p class="mt"></p><p>Nothing gets sent from here. On a real site it opens in the customer’s messages.</p></div></div>'
YOURS = open(HERE + '/pages/_yours.html').read()

def small(src, dst):   # trims the scripts and styles when esbuild is around; the plain files work just as well
    r = subprocess.run(['npx', '--yes', 'esbuild@0.25', src, '--minify', '--charset=utf8', '--outfile=' + dst, '--log-level=error', '--allow-overwrite'], capture_output=True, text=True)
    if r.returncode: print(r.stderr[:400]); shutil.copy(src, dst)
os.makedirs(OUT + '/s', exist_ok=True)
if PREVIEW:
    os.makedirs(OUT + '/a', exist_ok=True)
    for f in os.listdir(ROOT + '/mainfront/s'): shutil.copy(f'{ROOT}/mainfront/s/{f}', OUT + '/s')
    for f in ('door.svg', 'door.png'): shutil.copy(f'{ROOT}/mainfront/a/{f}', OUT + '/a')
for f in ('site.css', 'site.js', 'door.js'): small(f'{HERE}/{f}', f'{OUT}/s/{f}')
for p in PAGES: page(p)
if not PREVIEW:
    shutil.copy(HERE + '/pages/404.html', OUT + '/404.html')
    open(OUT + '/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{BASE}{"" if p == "home" else p + "/"}</loc><lastmod>{UPDATED}</lastmod></url>\n' for p in PAGES) + '</urlset>\n')
print('built', len(PAGES), 'pages into', OUT)
