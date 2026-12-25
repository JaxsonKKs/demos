"""Every picture on the page, as a scene. render.py calls shot(name)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene import *
SKY = '#b4cedb'
# what the dye looks like on the lock: root, tip, shine 0-1, light and dark variation
SHADES = dict(black=('#0b0a0c', None, 1.15, .5), espresso=('#24130d', None, 1.1, .55), chestnut=('#54280f', None, 1., .55), auburn=('#5e160a', None, 1., .55), copper=('#8a2f08', None, 1., .6), honey=('#9c6230', None, .8, .5), ash=('#a08a6c', None, .7, .45), platinum=('#e4cf9e', None, .5, .28), silver=('#8f9499', None, .8, .5), cherry=('#74040e', None, 1.05, .5), rose=('#c8566a', None, .7, .4), teal=('#04525c', None, 1.05, .5))
def mat(k, **q): r, t, g, v = SHADES[k]; return hairmat(k, r, t, rough=.07, radial=.26, vary=v, **q)
def glow(xs, H, p=1500, y=0, along='x', size=14):
    shine([area((x, y + 3, 17) if along == 'x' else (y + 3, x, 17), (x, y, 0) if along == 'x' else (y, x, 0), (.5, size) if along == 'x' else (size, .5), p * k, (1, .96, .92)) for x, k in xs], H)
def ringlight(R, objs, k=1.): shine([area((R[0] + 5, R[1] + 9, 16), (*R, 0), (1.5, 1.5), 900 * k), area((R[0] - 6, R[1] - 8, 16), (*R, 0), (1.5, 1.5), 500 * k)], objs)
KEY = (-.75, .55, .62)

def hero(name, wide, shade='copper'):
    reset(strength=.62); surface(SKY)
    if wide:
        R = (-8.6, .55); d = (.88, -.47); rest = [(-1.0, -1.7), (2.4, -.3), (6.2, 1.45), (11, .55), (15.5, -1.75), (20.5, -1.5), (26, 1.8)]; k = dict(n=13000, width=2.45, thick=.8, twist=.5, seed=3, open_at=.18, K=90); xs = [(1.0, 1), (7.2, .8), (14, 1)]
        cam((3.0, -.25, 0), 20, (2400, 1350), tilt=8)
    else:
        R = (-2.7, 4.3); d = (.80, -.60); rest = [(2.9, .55), (4.75, -1.5), (4.75, -4.5), (2.1, -7.0), (-2.6, -7.75), (-8.5, -6.9), (-13, -7.2)]; k = dict(n=13000, width=2.05, thick=.8, twist=.3, seed=9, spread=.65, open_at=.20, K=90); xs = [(1.2, .7), (-2.5, 1)]
        cam((0, 0, 0), 25.2, (1200, 2160), tilt=6)
    g, bp = hang(R, d, rest); H = curves('h', lock(g, neck=NECK, d=d, **k), mat(shade)); r = ring(name, R, 112 if wide else 104); b = band(bp, d); sun(KEY, 2.6, 14); glow(xs, [H]); ringlight(R, [r, b])
    if not wide: shine([area((8, -3.2, 17), (4.6, -3.2, 0), (14, .5), 1100, (1, .96, .92))], [H])

# the tool's lock: ring at the top, hair hanging down. All shades share the same hairs so one can turn into another
VIEW = (9.6, 21.0)                         # centimetres across and down
def down(rest, d=(0, -1.)): return hang((0, 0), d, rest)
def hold():                                # ring and band only catch shadows here; they come from their own picture
    r = ring('', (0, 0)); r.is_shadow_catcher = True; b = band((0, -(RO + .98)), (0, -1)); b.is_holdout = True; return r, b
def catch(): surface('#ffffff', catcher=True)
def frame_tool(): cam((0, -VIEW[1] / 2 + RO + .35, 0), VIEW[1], (600, 1312))
def shade(k):
    reset(strength=.62); catch(); hold(); g, _ = down([(-.15, -7.4), (-.55, -9.4), (-.1, -11.8), (.5, -14), (.15, -16.6)]); H = curves('h', lock(g, n=10500, width=2.0, thick=.75, twist=.3, seed=12, stray=.022, neck=NECK, d=(0, -1), open_at=.20, K=80, tip=.62), mat(k)); sun(KEY, 2.6, 14); glow([(-8.2, .85), (-13.6, .9)], [H], along='y'); frame_tool()
def toolring(name): reset(strength=.62); catch(); r = ring(name, (0, 0), 90); b = band((0, -(RO + .98)), (0, -1)); sun(KEY, 2.6, 14); ringlight((0, 0), [r, b]); frame_tool()

# six ways to wear it, for the services
OVER = (-.25, .35, 1.)
def fan(k):
    reset(strength=.75); catch(); hold(); q = dict(n=9500, neck=NECK, d=(0, -1), open_at=.20, K=80, seed=21); xs = [(-8.4, .9), (-13.8, .8)]
    if k == 'cut': g, _ = down([(0, -8), (0, -12), (.05, -15), (0, -17.2)]); h = [lock(g, width=1.95, thick=.6, blunt=1, tip=.97, taper=.02, spread=.45, stray=.012, **q)]; m = mat('chestnut')
    elif k == 'colour': g, _ = down([(.2, -7.4), (.6, -9.6), (.05, -12.2), (-.5, -14.6), (-.1, -17)]); h = [lock(g, width=2.0, thick=.75, twist=-.3, stray=.022, **{**q, 'seed': 12})]; m = mat('teal')
    elif k == 'highlights': g, _ = down([(.2, -8), (-.35, -11), (.3, -14.4), (-.1, -17.4)]); h = [lock(g, width=2.05, thick=.65, twist=.4, **q)]; m = hairmat('bal', '#3a2010', '#b98a4c', rough=.07, radial=.26, vary=.45, streak='#c89a5a', fade=(.34, .74))
    elif k == 'curls': g, _ = down([(0, -8), (.1, -12), (0, -16.2)]); h = [lock(g, width=1.25, thick=.55, curl=.62, curlf=6.5, ribbons=7, spread=.6, stray=.05, **{**q, 'K': 200, 'n': 8000})]; m = mat('espresso')
    elif k == 'blowout': g, _ = down([(-.7, -7.4), (-1.0, -9.8), (.5, -12.4), (1.0, -14.7), (.1, -16.5), (-1.6, -17.0)]); h = [lock(g, width=1.8, thick=.8, twist=1.2, tip=.7, **q)]; m = mat('honey')
    elif k == 'braid':
        g, _ = down([(0, -5.6)]); h = [lock(g, n=5000, K=60, width=.56, thick=.36, neck=NECK, d=(0, -1), seed=4, spread=.1, stray=0, blunt=1, tip=1, taper=.01)]; m = hairmat('br', '#43200f', None, rough=.07, radial=.26, vary=.55, streak='#8a5a2a')
        for j in range(3):
            y = np.linspace(-4.7, -15.6, 90); u = (y + 4.7) / (y[-1] + 4.7); th = TAU * 2.75 * u + j * TAU / 3; A = .74 * ss(0, .07, u) * (1 - ss(.93, 1, u)) * (1 - .22 * u); pts = np.stack([A * np.sin(th), y, .40 + .46 * A * np.sin(2 * th)], 1); pts = np.vstack([pts, [[(j - 1) * .35, -16.6, .2], [(j - 1) * .5, -17.4, .1]]])
            h.append(lock(pts, n=4200, K=190, width=.72, thick=.34, root=.26, rootz=.2, open_at=.07, tip=.6, taper=.05, ribbons=5, clumps=12, spread=.12, stray=.012, twist=0, seed=40 + j, floor=True))
        xs = [(-8.4, .7), (-11.4, .6), (-14, .7)]
        e = band((0, -15.75), (0, -1), .40, .33, .42, .42); e.data.materials.clear(); e.data.materials.append(pbr('elastic', (.05, .015, .02), .6))
    H = [curves('h%d' % i, x, m) for i, x in enumerate(h)]; sun(OVER, 2.7, 25); glow(xs, H, along='y', p=1300); frame_tool()
def plainring(): reset(strength=.55); catch(); r = ring('', (0, 0)); [band((math.cos(a) * (RO + .98), math.sin(a) * (RO + .98)), (math.cos(a), math.sin(a))) for a in [math.radians(-90 + 60 * i) for i in range(6)]]; sun(KEY, 2.1, 20); ringlight((0, 0), [o for o in bpy.data.objects if o.name[:4] in ('ring', 'band')], .7); cam((0, 0, 0), 13, (820, 820))

# the cut: a straight lock with its tips at the 0 mark of a steel comb, 1 inch = 2.54
INCH = 2.54
def comb(x0, y, inches=9, z=.0):
    import cv2; from PIL import Image, ImageDraw, ImageFont
    Lx = inches * INCH + 1.6; hh = 1.45; px = 150; W, H = int(Lx * px), int(hh * px); im = Image.new('L', (W, H), 0); D = ImageDraw.Draw(im); F = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'GravitasOne.ttf'), 92); X = lambda v: W - int((.55 + v * INCH) * px)
    for q in range(inches * 8 + 1): D.rectangle([X(q / 8) - 4, 0, X(q / 8) + 4, 72 if q % 8 == 0 else 50 if q % 4 == 0 else 32], fill=255)
    for q in range(1, inches + 1): D.text((X(q), 190), str(q), 255, font=F, anchor='ms')
    a = cv2.GaussianBlur(np.asarray(im, np.float32) / 255, (0, 0), 2.2); st = 2; a = a[::st, ::st]; ny, nx = a.shape; xs = np.linspace(-Lx + .55, .55, nx) + x0; ys = np.linspace(0, -hh, ny) + y; e = np.minimum.reduce([np.tile(np.arange(nx), (ny, 1)), np.tile(np.arange(nx)[::-1], (ny, 1)), np.tile(np.arange(ny)[::-1, None], (1, nx))]) * st / px; zed = z + .16 - np.where(e < .08, .08 - np.sqrt(np.clip(.0064 - (.08 - e)**2, 0, None)), 0) - .04 * ss(.12, .88, a)
    V = np.stack([np.tile(xs, (ny, 1)), np.tile(ys[:, None], (1, nx)), zed], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(ny - 1), np.arange(nx - 1), indexing='ij'); Q = np.stack([i * nx + j, (i + 1) * nx + j, (i + 1) * nx + j + 1, i * nx + j + 1], -1).reshape(-1, 4)
    m = bpy.data.meshes.new('comb'); m.vertices.add(len(V)); m.vertices.foreach_set('co', V.astype(np.float32).ravel()); m.loops.add(Q.size); m.loops.foreach_set('vertex_index', Q.astype(np.int32).ravel()); m.polygons.add(len(Q)); m.polygons.foreach_set('loop_start', np.arange(0, Q.size, 4, dtype=np.int32)); m.update(calc_edges=True); m.polygons.foreach_set('use_smooth', np.ones(len(Q), bool)); A = m.attributes.new('stamp', 'FLOAT', 'POINT'); A.data.foreach_set('value', ss(.35, .9, a).astype(np.float32).ravel())
    s = pbr('combsteel', (.72, .73, .74), .26, 1.); nt = s.node_tree; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'stamp'; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (.72, .73, .74, 1); mx.inputs[7].default_value = (.016, .012, .013, 1); nt.links.new(at.outputs['Fac'], mx.inputs[0]); nt.links.new(mx.outputs[2], nt.nodes['Principled BSDF'].inputs['Base Color'])
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.6, 60, 1); no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .14; bp.inputs['Distance'].default_value = .012; nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], no.inputs['Vector']); nt.links.new(no.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], nt.nodes['Principled BSDF'].inputs['Normal'])
    o = bpy.data.objects.new('comb', m); bpy.context.scene.collection.objects.link(o); m.materials.append(s); out = [o]
    tm = bpy.data.meshes.new('teeth'); v = []; f = []; n = int(Lx / .30); w = .075
    for q in range(n):
        cx = x0 + .55 - .16 - q * (Lx - .32) / (n - 1); ww = .16 if q in (0, n - 1) else w; k = len(v)
        for yy, zz, s_ in ((y - .02, .15, 1), (y + 1.9, .13, .8), (y + 2.25, .07, .35)): v += [(cx - ww * s_, yy, z + .01), (cx - ww * s_ * .7, yy, z + zz), (cx + ww * s_ * .7, yy, z + zz), (cx + ww * s_, yy, z + .01)]
        for r in (0, 4): f += [(k + r + c, k + r + c + 1, k + r + c + 5, k + r + c + 4) for c in range(3)]
        f.append((k + 8, k + 9, k + 10, k + 11))
    tm.from_pydata(v, [], f); o = bpy.data.objects.new('teeth', tm); bpy.context.scene.collection.objects.link(o); tm.materials.append(steel(turned=False, rough=.24)); return out + [o]
CUTVIEW = (26.0, 8.2)
def cutlock():
    reset(strength=.62); catch(); g = [(-27.5, 1.2, 0), (-20, 1.25, 0), (-12, 1.15, 0), (-5, 1.2, 0), (0, 1.2, 0)]; H = curves('h', lock(g, n=12000, width=2.0, thick=.7, root=1.7, rootz=.6, open_at=.3, blunt=1, tip=1., taper=.015, spread=.5, stray=.015, seed=8, K=90), mat('honey', )); sun(KEY, 2.6, 14); glow([(-4.2, .8), (-11.5, .9), (-19, .8)], [H], y=1.2); cutcam()
def cutcam(): cam((-CUTVIEW[0] / 2 + 1.0, .3, 0), CUTVIEW[1], (2080, 656))
def combonly(): reset(strength=.62); catch(); c = comb(0, -1.35); sun(KEY, 2.6, 14); shine([area((-6, 9, 15), (-6, -2, 0), (3, 1.5), 1400), area((-17, 8, 15), (-17, -2, 0), (2, 1.5), 900)], c); cutcam()

def end():
    """the punchline: exactly one inch, on the floor of the page"""
    reset(strength=.62); surface('#c4541c'); rng = np.random.default_rng(2); c = comb(1.27, -1.15, 9); parts = []
    n = 9000; cl = rng.integers(0, 110, n); y0 = np.sort(rng.uniform(-1.6, 1.6, 110))[cl] + rng.normal(0, .035, n); h0 = np.sqrt(np.clip(1 - (y0 / 1.75)**2, 0, 1)); z0 = h0 * (rng.random(110)[cl] * .75 + rng.random(n) * .3); tl = np.linspace(-1, 1, 14); an = rng.normal(0, .07, 110)[cl] + rng.normal(0, .035, n); bow = rng.normal(0, .05, 110)[cl]
    P = np.stack([tl[None] * (1.27 + rng.normal(0, .03, n))[:, None] + .035 * rng.normal(0, 1, n)[:, None], .95 + y0[:, None] + an[:, None] * tl * 1.27 + bow[:, None] * tl**2, .03 + z0[:, None] * .75 * (1 - .10 * tl**2)], -1).astype(np.float32)
    parts.append(dict(P=P, clumprand=rng.random(110)[cl].astype(np.float32), rnd=rng.random(n).astype(np.float32), t=np.tile(np.linspace(0, 1, 14), (n, 1)).astype(np.float32)))
    n = 90; P = np.zeros((n, 14, 3), np.float32); t = np.linspace(-.5, .5, 14)
    for i in range(n):
        a = rng.normal(0, .8) + (math.pi if rng.random() < .5 else 0); c0 = np.array([rng.normal(1.5, 3.4), rng.normal(.6, 1.7)]); L = rng.uniform(1.2, 2.5); b = rng.normal(0, .5); P[i, :, 0] = c0[0] + np.cos(a + b * t) * t * L; P[i, :, 1] = c0[1] + np.sin(a + b * t) * t * L; P[i, :, 2] = .03 + .1 * rng.random() + .2 * t**2
    parts.append(dict(P=P, clumprand=rng.random(n).astype(np.float32), rnd=rng.random(n).astype(np.float32), t=np.tile(np.linspace(0, 1, 14), (n, 1)).astype(np.float32)))
    H = [curves('h%d' % i, x, mat('honey'), .0055 if i == 0 else .008) for i, x in enumerate(parts)]; sun(KEY, 2.6, 14); glow([(.35, 1.1)], H); shine([area((-3, 9, 15), (-3, -2, 0), (3, 1.5), 700)], c); cam((-1.2, -.2, 0), 7.6, (2000, 860), tilt=8)

ALPHA = ('shade', 'toolring', 'fan', 'plainring', 'cut', 'comb')
def shot(k, name='Pennyloop', hair='copper'):
    """builds the scene for one picture and says whether it needs a see-through background"""
    a, _, b = k.partition('-')
    if a == 'hero': hero(name, b == 'd', hair)
    elif a == 'shade': shade(b)
    elif a == 'fan': fan(b)
    else: dict(toolring=lambda: toolring(name), plainring=plainring, cut=cutlock, comb=combonly, end=end)[a]()
    return a in ALPHA
