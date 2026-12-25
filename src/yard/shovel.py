"""The shovel. Its own space: x across the blade, y up the blade from the cutting edge, z out of the face (toward whoever reads the name)."""
from kit import *
from PIL import Image, ImageDraw, ImageFont
W, H, T, PPM = .60, .385, .0016, 3400      # blade width, height, sheet thickness (m), texture pixels per metre
BEND = math.radians(24)                    # how far the handle kicks forward from the blade
FONT = os.path.join(HERE, 'fonts', 'bowlby.ttf')

def fit(name, sub):
    """up to 12 letters stay on one line. After that, whichever split makes the biggest letters. A | in the name decides it instead."""
    probe = ImageFont.truetype(FONT, 400); wide = lambda t: probe.getlength(t.upper())/400; room = .288-.088-(.025+.017 if sub else 0); cap = .742
    def size(L): return min(.462/max(map(wide, L)), room/(cap*len(L)+.17*(len(L)-1)), .104)
    if '|' in name: L = [x.strip() for x in name.split('|') if x.strip()]; return L, size(L)
    w = name.split(); n = len(w); J = ' '.join; ways = [[name]]+[[J(w[:i]), J(w[i:])] for i in range(1, n)]+[[J(w[:i]), J(w[i:k]), J(w[k:])] for i in range(1, n) for k in range(i+1, n)]; best = max(ways, key=lambda L: size(L)*(1-.06*(len(L)-1))*(1+.25*len(L[0])/len(name)))      # near ties: the fuller first line reads better
    return (ways[0], size(ways[0])) if len(name) <= 12 else (best, size(best))

def lettering(name, sub):
    """the die that stamps the blade: 1 where the steel is pressed in"""
    h, w = int(H*PPM), int(W*PPM); im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); L, size = fit(name, sub); size *= PPM; cap = .742; top, bot = .288*PPM, .088*PPM; subh = .025*PPM if sub else 0
    if sub: probe = ImageFont.truetype(FONT, 400); subh = min(subh, .445*PPM/(sum(probe.getlength(c)/400+.10*cap for c in sub.upper()))*cap)      # shrink the small line until it fits
    gap = .017*PPM; f = ImageFont.truetype(FONT, int(size)); lh = size*(cap+.17); block = size*cap+lh*(len(L)-1)+(subh+gap if sub else 0); y = h-top+(top-bot-block)/2
    for x in L: d.text((w/2, y+size*cap), x.upper(), 255, f, anchor='ms'); y += lh
    if sub:
        y += gap-lh+size*cap; fs = ImageFont.truetype(FONT, int(subh/cap)); tr = .10*subh; tw = sum(fs.getlength(c)+tr for c in sub.upper())-tr; x = w/2-tw/2
        for c in sub.upper(): d.text((x, y+subh), c, 255, fs, anchor='ls'); x += fs.getlength(c)+tr
    return np.asarray(im, np.float32)/255

def maps(name, sub, seed=3, worn=1., shine=1.):
    """what years of scraping did: height, paint left, colour, roughness. Paint only survives where snow can't rub: the rim and inside the letters."""
    A = lettering(name, sub); h, w = A.shape; mm = PPM/1000; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); u = X/PPM-W/2; v = H-Y/PPM; r = np.random.default_rng(seed); ins = (A > .5).astype(np.uint8)
    din = cv2.distanceTransform(ins, cv2.DIST_L2, 5)/mm; dout = cv2.distanceTransform(1-ins, cv2.DIST_L2, 5)/mm
    press = ss(0, 2.1, din)*1.; Hh = -.0030*press+.00035*np.exp(-(dout/1.6)**2)*(1-ins)                       # pressed in, with the little lip that gets pushed up round it
    iw, il, ih, rr = W/2-.034, .030, H-.030, .055; qx = np.abs(u)-(iw-rr); qy = np.abs(v-(il+ih)/2)-((ih-il)/2-rr); box = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))+np.minimum(np.maximum(qx, qy), 0)-rr   # stiffening bead
    fade = ss(.06, .12, v); Hh += .0032*np.exp(-(box/.0052)**2)*fade
    n1, n2, n3 = fbm(h, w, 420, 2, seed), fbm(h, w, 90, 1, seed+1), fbm(h, w, 1200, 30, seed+2)
    rub = ss(1.02, .60, np.abs(u)/(W/2)*(.93+.14*n3))*ss(.375, .300, v+.05*(n3-.5))*1.+.55*np.exp(-(box/.006)**2)*fade+.8*ss(.05, .02, v); keep = 1-rub*1.25*worn; paint = ss(.44, .56, keep+(n1-.5)*1.0+(n2-.5)*.7)
    inl = np.clip(din/.9, 0, 1)*(1-.95*ss(.70, .78, n2*.6+n1*.4)); paint = np.maximum(paint*(1-ins), inl)
    S = np.zeros((h, w), np.uint8); D = np.zeros((h, w), np.uint8)                                             # scratches: mostly the way it's pushed
    for i in range(5200):
        a = r.normal(PI/2, .10) if i % 6 else r.uniform(0, PI); L_ = r.gamma(1.6, 24)*mm; x, y = r.uniform(0, w), h-abs(r.normal(0, .55))*h; cv2.line(S if i % 9 else D, (int(x*8), int(y*8)), (int((x+math.cos(a)*L_)*8), int((y+math.sin(a)*L_)*8)), int(r.uniform(40, 190)), 1 if i % 40 else 2, cv2.LINE_AA, 3)
    S = S.astype(np.float32)/255; D = D.astype(np.float32)/255; deep = ss(.45, .8, D); paint = paint*(1-.85*deep*(1-ins)); edge = ss(.020, .008, v+.004*(n1-.5))
    rust = ss(.56, .70, n1*.45+n2*.55)*ss(.05, .6, paint*(1-paint)*4)*.9+.5*ss(.80, .88, n2)*ss(.55, .75, n3)*(1-paint)
    steel = np.array([.70, .705, .715])*shine*(.80+.34*n3+.14*(n2-.5))[..., None]*(1+.45*S-.35*D)[..., None]; steel = steel*(1-edge[..., None])+np.array([.86, .86, .86])*shine**.5*edge[..., None]
    red = PAINT*(.80+.34*n3+.24*(n2-.5))[..., None]; red = red*(1+.10*S)[..., None]
    col = steel*(1-paint[..., None])+red*paint[..., None]; rr_ = np.clip(rust, 0, 1)[..., None]*.92; col = col*(1-rr_)+np.array([.085, .034, .014])*rr_
    rough = (.34+.16*n1-.12*S+.12*D-.12*edge)*(1-paint)+(.42+.16*n2)*paint+.35*rust; metal = (1-paint)*(1-np.clip(rust*1.3, 0, 1)); fine = .00006*S-.00016*D+.00012*paint+.00010*(n2-.5)*paint
    return dict(h=Hh, fine=fine, col=np.clip(col, 0, 1), rough=np.clip(rough, .12, .9), metal=metal, ins=ins)
PAINT = np.array(lin('#ad1713')[:3])

def form(u, v):
    """the pressed shape of the sheet, before the name goes in"""
    a = np.abs(u)/(W/2); z = .010*a*a+.044*ss(.70, 1.06, a)**1.35*(.35+.65*ss(0, .22, v)); t = np.clip((v-.300)/.085, 0, 1); z = z+.040*t**2.1+.006*(v/H)**2; rs = .0225*ss(.262, .385, v)+1e-6; k = np.sqrt(np.clip(1-(u/(rs*1.25))**2, 0, 1)); return z+rs*k**.8*.95

def paint_mat(name='paint', wear=.5, scale=1.):
    m = Mat(name); p = m.co(); g = m.geo('Pointiness'); n = m.noise(p, 38*scale, 8, .72); n2 = m.noise(p, 9*scale, 4); e = m.math('MULTIPLY_ADD', g, 9., -4.62+wear*.25); f = m.math('ADD', e, m.math('MULTIPLY', m.math('SUBTRACT', n, .5), 1.7)); f = m.ramp(f, (.46, 0.), (.56, 1.))
    red = m.ramp(n2, (.3, '#8f1712'), (.7, '#c4221a')); red.node.color_ramp.elements[1].color = (*PAINT, 1); red.node.color_ramp.elements[0].color = (*(PAINT*.6), 1); m.l(m.mix(f, red, '#8d9096'), 'Base Color'); m.l(f, 'Metallic'); m.l(m.ramp(n, (.3, .34), (.7, .55)), 'Roughness'); m.l(m.bump(m.math('SUBTRACT', m.math('MULTIPLY', n, .25), f), .0002), 'Normal'); return m.m
def wood_mat():
    m = Mat('ash'); p = m.co('UV'); q = m.map(p, (9, 5.5, 1)); g = m.noise(m.map(p, (42, 2.6, 1)), 1.6, 7, .62, .35); ring = m.noise(m.map(p, (5, .55, 1)), 2.2, 3, .5, .6); dirt = m.noise(m.map(p, (6, 9, 1)), 1.3, 6, .7)
    c = m.ramp(g, (.30, '#8d6434'), (.48, '#c99d62'), (.75, '#e0bd86')); c = m.mix(m.ramp(ring, (.40, 0.), (.62, .55)), c, '#a87a45'); c = m.mix(m.ramp(dirt, (.52, 0.), (.80, .60)), c, '#5a4327'); m.l(c, 'Base Color'); m.l(m.ramp(g, (.3, .62), (.7, .40)), 'Roughness'); m.set(Coat_Weight=.18, Coat_Roughness=.35); m.l(m.bump(g, .0006, .7), 'Normal'); return m.m

def build(name='First Push', sub='Snow & Lawn', step=.0011, paint=None, worn=1., reach=.80, shine=1.):
    """returns (root, dict of parts). Move the root to pose it."""
    global PAINT
    if paint: PAINT = np.array(lin(paint)[:3])
    M = maps(name, sub, worn=worn, shine=shine); nv, nu = int(H/step), int(W/step); v = np.linspace(0, 1, nv)**1.*H; s = np.linspace(-1, 1, nu); r1, r2 = .060, .014
    hw = W/2-np.where(v > H-r1, r1-np.sqrt(np.clip(r1**2-(v-(H-r1))**2, 0, None)), 0)-np.where(v < r2, r2-np.sqrt(np.clip(r2**2-(r2-v)**2, 0, None)), 0); U = s[None]*hw[:, None]; V = np.repeat(v[:, None], nu, 1)
    nick = .0016*(np.interp(U[0], np.linspace(-W/2, W/2, 90), np.random.default_rng(5).random(90)**3)); V = V-nick[None]*0+nick[None]*np.exp(-V/.004)
    hx, hy = (U+W/2)*PPM-.5, (H-V)*PPM-.5; hm = cv2.remap(M['h'].astype(np.float32), hx.astype(np.float32), hy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); Z = form(U, V)+hm
    uv = np.stack([(U+W/2)/W, V/H], -1).reshape(-1, 2); m = Mat('blade'); tx = lambda k, data: m.n('ShaderNodeTexImage', image=image(k, M[k] if k != 'fine' else M['fine']*2500+.5, data), interpolation='Cubic')
    m.l(tx('col', False), 'Base Color'); m.l(tx('rough', True), 'Roughness'); m.l(tx('metal', True), 'Metallic'); b = m.bump(tx('fine', True).outputs[0], 1/2500); br = m.noise(m.map(m.co('UV'), (900, 9, 1)), 1, 4, .7); m.l(m.bump(br, .00005, .5, b), 'Normal'); m.set(Anisotropic=.35)
    root = bpy.data.objects.new('shovel', None); bpy.context.scene.collection.objects.link(root); red = paint_mat(); parts = {}
    bl = mesh('blade', np.stack([U, V, Z], -1).reshape(-1, 3), grid(nv, nu), m.m, uv); bl.data.materials.append(red); so = bl.modifiers.new('t', 'SOLIDIFY'); so.thickness = T; so.offset = -1; so.material_offset = 1; so.material_offset_rim = 1; parts['blade'] = bl
    d = np.array([0, math.cos(BEND), math.sin(BEND)]); o = np.array([0, .330, float(form(np.array(0.), np.array(.330)))-.012]); at = lambda t: o+d*t          # the socket line
    parts['socket'] = tube('socket', [at(t) for t in (0, .02, .05, .12, .19, .1925, .1927)], [.0222, .0222, .0216, .0208, .0204, .0200, .0168], red); L0 = reach
    t = np.linspace(.10, L0, 110); parts['handle'] = tube('handle', [at(x) for x in t], .0162+.0009*np.sin((t-.1)*4.2)-.0008*ss(L0-.25, L0, t), wood_mat(), 56)
    side = np.array([1., 0, 0]); nrm = np.cross(side, d); rv = Mat('rivet', Metallic=1., Roughness=.38, Base_Color=lin('#8d9094')).m
    for x in (.075, .150):
        for sg in (1,): R = lathe('rivet', [(0, .0042), (.003, .0039), (.0055, .0026), (.0066, .0004), (.0066, -.004)], rv, 28); R.matrix_world = Matrix.Translation(at(x)+(-nrm if nrm[2] < 0 else nrm)*.0212) @ Vector(-nrm if nrm[2] < 0 else nrm).to_track_quat('Z', 'Y').to_matrix().to_4x4(); parts[f'rv{x}'] = R
    # the D-grip: a pressed steel fork with a wooden bar
    parts['cap'] = tube('cap', [at(x) for x in (L0-.075, L0-.074, L0-.03, L0, L0+.012)], [.0172, .0196, .0200, .0205, .0170], red); c = L0+.004
    for sg in (-1, 1):
        a = np.linspace(0, 1, 40); px = sg*(.006+.051*ss(0, .62, a)); py = c-.006+.100*a**.92; parts[f'arm{sg}'] = tube('arm', [at(q)+side*p for p, q in zip(px, py)], np.interp(a, [0, .25, 1], [.0125, .0098, .0105]), red, 32, .72); K = lathe('boss', [(0, .006), (.008, .0055), (.0105, .003), (.0115, -.006), (.0115, -.012)], red, 32); K.matrix_world = Matrix.Translation(at(c+.093)+side*sg*.0585) @ Vector(side*sg).to_track_quat('Z', 'Y').to_matrix().to_4x4(); parts[f'boss{sg}'] = K
    b_ = np.linspace(-.056, .056, 30); parts['bar'] = tube('bar', [at(c+.093)+side*x for x in b_], .0135+.0022*np.cos(b_/.056*1.35), wood_mat(), 40)
    for p in parts.values(): mw = p.matrix_world.copy(); p.parent = root; p.matrix_world = mw
    return root, parts
def pose(root, edge, lean=0., yaw=0., roll=0.):
    """stand it up: cutting edge at `edge`, face toward -y (the camera), handle vertical plus `lean` degrees back"""
    root.matrix_world = Matrix.Translation(edge) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(roll), 4, 'Y') @ Matrix.Rotation(PI/2-(-BEND)-math.radians(lean)*1., 4, 'X'); return root
if __name__ == '__main__':
    s = reset(); r, p = build(); pose(r, (0, 0, 0), 4); sky((-90, '#8899aa'), (0, '#ffe2c4'), (40, '#a9c0dd'), strength=.9); sun((-.8, -.62, .32), 3.5, (1, .78, .55)); g = Mat('g', Base_Color=(.7, .72, .76, 1)).m; mesh('fl', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], g)
    camera((0, -2.4, .75), (0, 0, .58), 50, 1000, 1300); render(os.path.join(HERE, 'raw', 'shovel.exr'), 32, .7)
    camera((.05, -1.1, .42), (0, -.05, .2), 62, 1200, 900); render(os.path.join(HERE, 'raw', 'blade.exr'), 32, 1)
