#!/usr/bin/env python3
"""Makes the kitchen printer's typeface: every letter is struck out of round pins, like an impact printer does it.
   python3 src/restaurant/printer_font.py   writes fonts/ticket.ttf (for the renders) and fonts/ticket.woff2 (for the page)."""
import os, math, sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.ttLib import TTFont
import pathops
HERE = os.path.dirname(os.path.abspath(__file__))
# five columns per letter, one bit per pin, top pin first
C = {' ': '0000000000', '!': '00005F0000', '"': '0007000700', '#': '147F147F14', '$': '242A7F2A12', '%': '2313086462', '&': '3649562050', "'": '0000070000', '(': '001C224100', ')': '0041221C00', '*': '2A1C7F1C2A', '+': '08083E0808', ',': '0080603000', '-': '0008080800', '.': '0000606000', '/': '2010080402',
     '0': '3E4141413E', '1': '00427F4000', '2': '7249494946', '3': '2141494D33', '4': '1814127F10', '5': '2745454539', '6': '3C4A494931', '7': '4121110907', '8': '3649494936', '9': '464949291E', ':': '0000660000', ';': '0080662600', '<': '0814224100', '=': '1414141414', '>': '0041221408', '?': '0201590906', '@': '3E415D594E',
     'A': '7C1211127C', 'B': '7F49494936', 'C': '3E41414122', 'D': '7F4141413E', 'E': '7F49494941', 'F': '7F09090901', 'G': '3E41495972', 'H': '7F0808087F', 'I': '00417F4100', 'J': '2040413F01', 'K': '7F08142241', 'L': '7F40404040', 'M': '7F020C027F', 'N': '7F0408107F', 'O': '3E4141413E', 'P': '7F09090906', 'Q': '3E4151215E', 'R': '7F09192946', 'S': '2649494932', 'T': '01017F0101', 'U': '3F4040403F', 'V': '1F2040201F', 'W': '7F2018207F', 'X': '6314081463', 'Y': '0304780403', 'Z': '6151494543',
     'a': '2054545478', 'b': '7F48444438', 'c': '3844444428', 'd': '384444487F', 'e': '3854545418', 'f': '087E090902', 'g': '18A4A4A47C', 'h': '7F08040478', 'i': '00447D4000', 'j': '4080847D00', 'k': '7F10284400', 'l': '00417F4000', 'm': '7C04780478', 'n': '7C08040478', 'o': '3844444438', 'p': 'FC24242418', 'q': '18242424FC', 'r': '7C08040408', 's': '4854545424', 't': '043F444420', 'u': '3C4040207C', 'v': '1C2040201C', 'w': '3C4030403C', 'x': '4428102844', 'y': '1CA0A0A07C', 'z': '4464544C44',
     '_': '8080808080', 'é': '3854565518', 'è': '3855565418', 'à': '2055565478', 'ç': '1CA2A22214', 'ñ': '7A09050A70', '·': '0000080000', '×': '0022140822', '°': '0006090600'}
C['×'] = '2214081422'
ALIAS = {'’': "'", '‘': "'", '“': '"', '”': '"', '–': '-', '—': '-', 'É': 'E', '\u00a0': ' '}
P = 100                                              # pin pitch; a letter is 5 columns wide and 7 pins tall, plus one column of gap
K = .5523
def dot(pen, x, y, r):
    pen.moveTo((x + r, y)); pen.curveTo((x + r, y + K*r), (x + K*r, y + r), (x, y + r)); pen.curveTo((x - K*r, y + r), (x - r, y + K*r), (x - r, y)); pen.curveTo((x - r, y - K*r), (x - K*r, y - r), (x, y - r)); pen.curveTo((x + K*r, y - r), (x + r, y - K*r), (x + r, y)); pen.closePath()
def pins(ch):
    h = C[ch]; cols = [int(h[i:i+2], 16) for i in range(0, 10, 2)]
    on = {(c, r) for c in range(5) for r in range(8) if cols[c] >> r & 1}; out = {(float(c), float(r)) for c, r in on}
    for c, r in on:                                  # the head fires again half a step along, which fills the gaps the way the real one does
        for dc, dr in ((1, 0), (0, 1), (1, 1), (1, -1)):
            if (c + dc, r + dr) in on and not (dc and dr and ((c + dc, r) in on or (c, r + dr) in on)): out.add((c + dc/2, r + dr/2))
    return out
def build(path, bold=0., r=56, tall=1.):
    names, cmap, gl, adv = ['.notdef'], {}, {}, {}
    empty = TTGlyphPen(None).glyph(); gl['.notdef'] = empty; adv['.notdef'] = (6*P, 0)
    for ch in list(C) + list(ALIAS):
        n = 'u%04X' % ord(ch); names.append(n); cmap[ord(ch)] = n; p = pathops.Path(); pen = p.getPen()
        for c, row in sorted(pins(ALIAS.get(ch, ch))):
            on = (c, row + .5) in pins(ALIAS.get(ch, ch)) or (c, row + 1) in pins(ALIAS.get(ch, ch))
            for s in ((0, bold) if bold else (0,)):
                for v in ((0, .5) if tall > 1 and on else (0,)): dot(pen, 70 + c*P + s*P, (650 - (row + v*.5)*P)*tall, r)      # double height: each row is struck twice
        q = pathops.Path()
        if ch.strip() and ch != '\u00a0': pathops.union([p], q.getPen())
        t = TTGlyphPen(None); q.draw(Cu2QuPen(t, 2.5, reverse_direction=False)); gl[n] = t.glyph(); adv[n] = (int(6*P + bold*P*.5), 0)
    fb = FontBuilder(1000, isTTF=True); fb.setupGlyphOrder(names); fb.setupCharacterMap(cmap); fb.setupGlyf(gl)
    fb.setupHorizontalMetrics({n: (adv[n][0], getattr(gl[n], 'xMin', 0) or 0) for n in names}); up, dn = int(800*tall), int(200*tall); fb.setupHorizontalHeader(ascent=up, descent=-dn)
    w = 700 if bold else 400; fb.setupNameTable({'familyName': 'Mainfront Ticket' + (' Tall' if tall > 1 else ''), 'styleName': 'Bold' if bold else 'Regular'}); fb.setupOS2(sTypoAscender=up, sTypoDescender=-dn, usWinAscent=up, usWinDescent=dn + 20, usWeightClass=w, sCapHeight=int(700*tall), sxHeight=int(500*tall)); fb.setupPost(isFixedPitch=1); fb.save(path)
if __name__ == '__main__':
    for n, b, r, h in (('ticket', 0., 57, 1.), ('ticket-bold', .42, 58, 1.), ('ticket-tall', .5, 62, 1.8)):
        t = os.path.join(HERE, 'fonts', n + '.ttf'); build(t, b, r, h); f = TTFont(t); f.flavor = 'woff2'; f.save(t[:-3] + 'woff2'); print(n, os.path.getsize(t), os.path.getsize(t[:-3] + 'woff2'))
