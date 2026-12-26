#!/usr/bin/env python3
"""Cuts Mona Sans (SIL Open Font License, by GitHub) down to what this site uses. The licence asks changed copies to drop the name, so it's called Mf.
   python3 src/mainfront/font.py path/to/mona-sans-latin-wdth-normal.woff2"""
import sys
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.varLib import instancer
f = TTFont(sys.argv[1]); f = instancer.instantiateVariableFont(f, {'wght': (400, 800), 'wdth': (75, 125)})
o = subset.Options(); o.layout_features = ['kern', 'liga', 'calt', 'tnum', 'lnum', 'ccmp', 'locl', 'mark']; o.flavor = 'woff2'; o.name_IDs = ['*']
s = subset.Subsetter(o); s.populate(unicodes=list(range(0x20, 0x7f)) + [0xa0, 0xa9, 0xd7, 0xe9, 0xe8, 0xc9, 0x2013, 0x2018, 0x2019, 0x201c, 0x201d, 0x2026, 0x2192]); s.subset(f)
for n in f['name'].names:
    if n.nameID in (1, 3, 4, 6, 16, 25): f['name'].setName('Mf', n.nameID, n.platformID, n.platEncID, n.langID)
f.flavor = 'woff2'; f.save('mainfront/s/mf.woff2')
