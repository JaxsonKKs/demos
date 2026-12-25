"""Same tire, two rims. python3 rims.py name=... q=1"""
from wheels import *
a = args(); q = float(a.get('q', .4)); spp = int(a.get('spp', 14)); k = 1. if a.get('fine') else 1.7
art = shop_art(a.get('name', "JT's Tire & Rims"), a.get('town', 'Olds Alberta'), a.get('phone', '403-507-2511'))
for tag, st in (('old', ('steel', 'rust')), ('new', ('six', 'machined'))):
    s, M = reset(.28); shop(marks=False); daylight(.72); wheel('truck', M, (.60, .0), -9, 0, art, k, st, .5 if tag == 'old' else .3); sunbeam(3.0)
    camera((5.4, 0, .62), (0, 0, .62), 176, 13, (.76, 0, .42), (0, -.125)); render(s, HERE+f'/out/rim_{tag}.exr', int(1500*q), int(1400*q), spp)
