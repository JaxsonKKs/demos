# paint for the trailer doors: 2.42 x 2.62 m at 1000 px/m
import random
from playwright.sync_api import sync_playwright as P
G,R,C,Y='#073b27','#cf2413','#f6ecd2','#f6a80c'
random.seed(4)
def spruce(x,b,h,c):
    w=h*.36;return f'<path d="M{x} {b-h}L{x+w*.3:.0f} {b-h*.66:.0f}H{x+w*.17:.0f}L{x+w*.42:.0f} {b-h*.36:.0f}H{x+w*.24:.0f}L{x+w*.55:.0f} {b-h*.06:.0f}H{x+w*.07:.0f}V{b}H{x-w*.07:.0f}V{b-h*.06:.0f}H{x-w*.55:.0f}L{x-w*.24:.0f} {b-h*.36:.0f}H{x-w*.42:.0f}L{x-w*.17:.0f} {b-h*.66:.0f}H{x-w*.3:.0f}Z" fill="{c}"/>'
W,H=2420,2620
trees=''.join(spruce(x,2330+random.randint(-20,25),random.randint(230,470),G) for x in range(40,2420,118))
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" fill="{C}"/>
<circle cx="1640" cy="1770" r="235" fill="{Y}"/>
<path d="M-50 2330L430 1690L640 1900L930 1560L1290 1950L1620 1680L2000 2010L2180 1870L2500 2200V2400H-50Z" fill="#5d8d76"/>
<path d="M930 1560L1064 1705L1000 1690L950 1762L892 1700L836 1734L800 1712ZM430 1690L512 1772L462 1760L430 1800L392 1756L344 1804ZM1620 1680L1733 1779L1672 1768L1634 1812L1590 1758L1520 1762Z" fill="{C}"/>
{trees}
<rect y="2282" width="{W}" height="{H-2282}" fill="{G}"/>
<path d="M0 2352H{W}" stroke="{Y}" stroke-width="14"/><path d="M0 2378H{W}" stroke="{R}" stroke-width="8"/>
<g font-family="Bevan" text-anchor="middle">
<text x="1205" y="850" font-size="850" letter-spacing="-6" fill="{R}" transform="translate(26 26)">C&amp;K</text>
<text x="1205" y="850" font-size="850" letter-spacing="-6" fill="{G}" stroke="{C}" stroke-width="0">C&amp;K</text>
<text x="1210" y="1190" font-size="236" fill="{G}">Truck &amp; Trailer</text>
<text x="1210" y="1428" font-size="236" fill="{G}">Repair</text>
<path d="M250 1346H740M1680 1346H2170" stroke="{R}" stroke-width="16"/><path d="M250 1378H740M1680 1378H2170" stroke="{G}" stroke-width="7"/>
<text x="1160" y="2548" text-anchor="end" font-size="176" letter-spacing="6" fill="{C}">Prince</text><text x="1262" y="2548" text-anchor="start" font-size="176" letter-spacing="6" fill="{C}">George</text></g></svg>'''
html=f'<style>@font-face{{font-family:Bevan;src:url(bevan.woff2)}}*{{margin:0}}svg{{display:block}}</style>{svg}'
open('art.html','w').write(html)
flap='<style>@font-face{font-family:Bevan;src:url(bevan.woff2)}*{margin:0}body{background:#0c0c0c;color:#e9e2cf;font:128px/1 Bevan;text-align:center;width:620px;height:750px;padding-top:585px;box-sizing:border-box}</style>C&amp;K'
open('flap.html','w').write(flap)
plate='<style>@font-face{font-family:Bevan;src:url(bevan.woff2)}*{margin:0}body{background:#f7f4ea;color:#0f4a32;font:88px/1 Bevan;white-space:nowrap;text-align:center;width:620px;height:310px;padding-top:128px;box-sizing:border-box;box-shadow:inset 0 0 0 10px #0f4a32}small{position:absolute;left:0;right:0;top:36px;font:700 34px Arial;letter-spacing:6px}</style><small>MONDAY TO FRIDAY</small>OPEN 7AM'
open('plate.html','w').write(plate)
with P() as p:
    b=p.chromium.launch()
    for n,w,h in(('art',W,H),('flap',620,750),('plate',620,310)):
        g=b.new_page(viewport={'width':w,'height':h});g.goto(f'file:///home/claude/work/tr/{n}.html');g.wait_for_timeout(500);g.screenshot(path=n+'.png')
