"""One picture per wheel for the picker: same spot, same camera, so sizes are honest. python3 pick.py only=car q=1"""
import wheels; from wheels import *
wheels.CHALK = True
a = args(); q = float(a.get('q', .4)); spp = int(a.get('spp', 14)); k = 1. if a.get('fine') else 1.7
for key in a.get('only', ','.join(SPEC)).split(','):
    s, M = reset(.28); shop(marks=False); daylight(.72); wheel(key, M, (.62, .02), -20, 0, None, k); sunbeam(3.0); R = SPEC[key]['R']
    camera((5.4, 0, .74), (0, 0, .74), 142, 11, (.75, 0, R), (0, -.245)); render(s, HERE+f'/out/pick_{key}.exr', int(1200*q), int(1000*q), spp)
