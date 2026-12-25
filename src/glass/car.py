"""A car with everything but its glass taken away. It turns as you scroll, stopping at each kind of window."""
import glass as G; from glass import *; from flat import sheet, rimline, edge_mat, outline
FR = 30; W0, H0 = 1100, 660
def front(a, b, o=0.): w = .71 - .125 * b; return V((a * w, 1.02 - .80 * b - .19 * a * a + o * .45, 1.0 + .47 * b + .018 * math.sin(math.pi * b) + o * .85))
def back(a, b, o=0.): w = .62 - .05 * b; return V((a * w, -1.93 + .36 * b + .10 * a * a - o * .8, 1.09 + .36 * b + o * .5))
def roof(a, b, o=0.): return V((a * .43, .02 - .78 * b, 1.535 - .022 * a * a - .018 * (2 * b - 1) ** 2 + o))
def side(sd): return lambda y, z, o=0.: V((sd * (.83 - .30 * (z - 1.) - .10 * max(0, z - 1.25) ** 1.4 - .045 * ((y + .3) / 1.2) ** 2 + o), y, z))
def build(name):
    s = reset(); world_flat((.10, .12, .14), 1.); gl = glass_mat((.80, .93, .89), 1.5); dk = glass_mat((.24, .30, .31), 1.5); ed = edge_mat((.12, .62, .48), .75); fr = plain('frit', (.004, .004, .005), .25); from shapely import affinity
    def pane(n, pts, r, f, mat, band=0, sc=(1, 1), cell=.05):
        p = outline([(x * sc[0], y * sc[1]) for x, y in pts], r); p = affinity.scale(p, 1 / sc[0], 1 / sc[1], origin=(0, 0)); inner = affinity.scale(affinity.scale(p, *sc, origin=(0, 0)).buffer(-band), 1 / sc[0], 1 / sc[1], origin=(0, 0)) if band else None; c = cell / max(sc)
        sheet(n, p, lambda x, y: f(x, y), mat, c); rimline(n + 'e', p, lambda x, y, t: f(x, y, -t), 0, .009, ed)
        if band: sheet(n + 'f', p, lambda x, y: f(x, y, .0012), fr, c * .5, hole=inner)
        return p
    sq = [(-1, 0), (1, 0), (1, 1), (-1, 1)]; pane('ws', sq, .06, front, gl, .034, (.68, .92)); pane('bw', sq, .06, back, gl, .030, (.60, .52)); pane('rf', sq, .07, roof, dk, .045, (.43, .78))
    for sd in (-1, 1):
        f = side(sd); pane('fd', [(.74, 1.035), (.20, 1.405), (-.05, 1.470), (-.09, 1.03)], .030, f, gl); pane('rd', [(-.15, 1.03), (-.115, 1.475), (-.80, 1.465), (-.93, 1.05)], .030, f, gl); pane('qt', [(-1.0, 1.055), (-.87, 1.462), (-1.30, 1.420), (-1.56, 1.20), (-1.56, 1.11)], .035, f, gl, .020)
    wire = plain('wire', (.55, .24, .10), .4, metal=.3)
    for i in range(7): grid('line', lambda a, b, i=i: back((a - .5) * 2 * .88, .13 + .74 * i / 6 + (b - .5) * .008, .002), 60, 1, wire)
    etch = lambda path: ink_mat(path, (.96, .99, 1.), .6, .4, fill=.75)
    grid('strip', lambda a, b: front((.5 - a) * 2 * .86, .765 + .135 * b, .0016), 60, 8, etch(strip_map(name)))
    for p, c, wd, hg in (((-1.9, 1.9, 3.1), (0, 0, 1.2), .7, 3.2), ((2.3, .3, 2.7), (0, -.4, 1.2), .5, 3.4), ((.2, -2.9, 2.9), (0, -1, 1.2), 2.6, .5), ((-2.6, -1.2, 1.7), (0, -.6, 1.2), .4, 2.4), ((.6, 3.2, 1.9), (0, .6, 1.2), 1.6, .3)): softbox(p, c, (wd, hg), 95)
    return s
def strip_map(name, W=2600, H=300):
    from PIL import Image, ImageDraw, ImageFont
    L = name_lines(name.upper()); t = L[0] if len(L) < 3 else ' '.join(L[:2]); F = os.path.join(HERE, 'fonts', 'overpass.ttf'); s = 330
    while s > 60:
        f = ImageFont.truetype(F, s); f.set_variation_by_axes([900]); b = f.getbbox(t)
        if b[2] - b[0] < W - 60 and b[3] - b[1] < H - 20: break
        s -= 6
    im = Image.new('L', (W, H)); ImageDraw.Draw(im).text(((W - b[2] - b[0]) / 2, (H - (b[3] - b[1])) / 2 - b[1]), t, font=f, fill=255); return save(np.asarray(im), 'strip.png')
# the turn: (how far through, angle round the car, camera height angle)
KEYS = [(0., 24, 11), (.10, 24, 11), (.36, 78, 7), (.44, 82, 7), (.68, 152, 12), (.76, 156, 12), (1., 214, 38)]
def pose(t):
    for (t0, a0, e0), (t1, a1, e1) in zip(KEYS, KEYS[1:]):
        if t <= t1: q = (t - t0) / (t1 - t0); q = q * q * (3 - 2 * q); return a0 + (a1 - a0) * q, e0 + (e1 - e0) * q
def look(s, t):
    a, e = map(math.radians, pose(t)); k = max(0., (e - .21) / (math.radians(38) - .21)); d = 7.2 + 1.5 * k; c = V((0, -.42, 1.24 - .10 * k)); cam = s.camera or camera((0, 5, 1), (0, 0, 1), 84, W0, H0); L = c + V((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * d; cam.location = L; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = (c - L).to_track_quat('-Z', 'Y'); s.camera = cam
