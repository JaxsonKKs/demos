"""Seven real wheels, wheelbarrow to skid steer, built from numbers.
The shop name on the truck tire comes from name=... on the command line (see build.sh)."""
import bpy, sys, os, math, time, numpy as np, cv2
from mathutils import Vector
from scipy.interpolate import CubicSpline
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
HERE = os.path.dirname(os.path.abspath(__file__)); TAU = 2*math.pi
rng = np.random.default_rng(11); _N = rng.random((256, 256)).astype(np.float32)
sm = lambda x: (lambda t: t*t*(3-2*t))(np.clip(x, 0, 1))
tri = lambda x: 1-4*np.abs((x % 1)-.5)
def noise(x, y):
    xi = np.floor(x).astype(np.int64); yi = np.floor(y).astype(np.int64); fx = x-xi; fy = y-yi
    fx = fx*fx*(3-2*fx); fy = fy*fy*(3-2*fy)
    a = _N[xi&255, yi&255]; b = _N[(xi+1)&255, yi&255]; c = _N[xi&255, (yi+1)&255]; d = _N[(xi+1)&255, (yi+1)&255]
    return (a*(1-fx)+b*fx)*(1-fy)+(c*(1-fx)+d*fx)*fy
def fbm(x, y, o=4):
    s = 0; a = .5; t = 0
    for i in range(o): s = s+a*noise(x*2**i+17.3*i, y*2**i+9.1*i); t += a; a *= .5
    return s/t
def font(w=900, wd=125):
    p = f'{HERE}/fonts/saira-{w}-{wd}.ttf'
    if not os.path.exists(p):
        f = TTFont(f'{HERE}/fonts/saira-wdth.woff2'); f.flavor = None; instantiateVariableFont(f, dict(wght=w, wdth=wd), inplace=True); f.save(p)
    return p

# ---------------------------------------------------------------- treads: rubber height (0..1) at u (round the tire) and v (across)
def t_highway(u, v, P, T):                      # car: four ribs, fine slots
    s = np.abs(v)/T; uu = u+np.where(v > 0, 0, P*.4)
    g = np.minimum(np.abs(s-.16), np.abs(s-.60))*T-.0042
    ang = uu-(s*T)*.55; ph = np.abs((ang/P) % 1-.5)*P
    sl = np.where((s > .22)&(s < .54), ph-.0014, 1); sh = np.where(s > .66, np.abs(((uu-(s*T)*.18)/P*1.0) % 1-.5)*P-.0021, 1)
    si = np.where((s > .22), np.abs(((ang+P*.25)/(P*.5)) % 1-.5)*P*.5-.0005, 1)
    return np.minimum(np.minimum(sm(g/.0011), sm(sl/.0010)), np.minimum(sm(sh/.0012), .45+.55*sm(si/.0004)))
def t_allterrain(u, v, P, T):                   # truck: staggered interlocking blocks
    s = np.abs(v)/T; uu = u+np.where(v > 0, 0, P*.5)
    c = np.abs(s*T-.0125-.0030*tri(uu/P*2))-.0032; m = np.abs(s-.50-.055*tri(uu/P+.2))*T-.0050
    row = s > .50; a = np.where(row, uu-(s*T)*.16, uu+(s*T)*.62+P*.33); ph = np.abs((a/P) % 1-.5)*P
    x = ph-np.where(row, .0062, .0044)
    ct = np.where(s*T < .0125, np.abs((uu/P*2) % 1-.5)*P*.5-.0022, 1)
    k = np.abs((a/P*2+.5) % 1-.5)*P*.5; si = np.where(s*T > .0125, k-.0009+.0006*tri(s*T/.010), 1)
    h = np.minimum(np.minimum(sm(c/.0013), sm(m/.0013)), np.minimum(sm(x/.0014), sm(ct/.0013)))
    return np.minimum(h, .40+.60*sm(si/.0005))
def t_rib(u, v, P, T):                          # trailer: straight ribs
    s = np.abs(v)/T; g = np.minimum(np.abs(s-.0), np.abs(s-.45))*T-.0040
    w = np.where(s > .5, np.abs((u/P) % 1-.5)*P-.0006, 1)
    return np.minimum(sm(g/.0012), .55+.45*sm(w/.0005))
def t_saw(u, v, P, T):                          # wheelbarrow: centre rib and side blocks
    s = np.abs(v)/T; uu = u+np.where(v > 0, 0, P*.5); g = np.abs(s-.22)*T-.0024; ph = np.abs(((uu-(s*T)*.45)/P) % 1-.5)*P-.0030
    return np.minimum(sm(g/.0012), np.where(s > .22, sm(ph/.0013), 1))
def t_turf(u, v, P, T):                         # ride-on mower: small turf blocks
    a = (u+v*.9)/P; b = (u-v*.9)/P; d = np.minimum(np.abs(a % 1-.5), np.abs(b % 1-.5))*P-.0030
    return sm(d/.0014)
def t_knobby(u, v, P, T):                       # quad: open knobs
    s = np.abs(v)/T; row = np.where(s < .30, 0, np.where(s < .68, 1, 2)); uu = u+row*P*.5+np.where((v > 0)&(row > 0), P*.0, 0)
    ph = np.abs((uu/P) % 1-.5)*P; c = np.where(row == 0, 0., np.where(row == 1, .49, .88)); hw = np.where(row == 0, .17, np.where(row == 1, .135, .115))
    d = np.minimum(P*.27-ph, (hw-np.abs(s-c))*T); return sm(d/.0022)
def t_lug(u, v, P, T):                          # skid steer: deep angled bars
    s = np.abs(v); uu = u+np.where(v > 0, 0, P*.5); a = uu-s*.62; ph = np.abs((a/P) % 1-.5)*P
    bar = (P*.205+.010*sm((s/T-.45)/.5))-ph*.85; inner = s+.010-0; d = np.minimum(bar, inner); return sm(d/.0045)

SPEC = dict(
 barrow=dict(R=.200, W=.0575, rim=.1016, T=.040, dep=.0050, P=.0262, tread=t_saw, size='4.80/4.00-8', crown=.008, hs=.0125),
 mower=dict(R=.189, W=.076, rim=.0762, T=.062, dep=.0060, P=.0300, tread=t_turf, size='15X6.00-6', crown=.010, hs=.0125),
 quad=dict(R=.312, W=.101, rim=.1524, T=.086, dep=.0170, P=.0545, tread=t_knobby, size='25X8-12', crown=.013, hs=.0170),
 trailer=dict(R=.345, W=.103, rim=.1905, T=.077, dep=.0075, P=.0180, tread=t_rib, size='ST205/75R15', crown=.0045, hs=.0155),
 car=dict(R=.316, W=.1025, rim=.2032, T=.087, dep=.0078, P=.0310, tread=t_highway, size='205/55R16', crown=.0050, hs=.0125),
 truck=dict(R=.421, W=.1390, rim=.2286, T=.112, dep=.0128, P=.0530, tread=t_allterrain, size='LT275/70R18', crown=.0060, hs=.0150),
 skid=dict(R=.390, W=.1340, rim=.2096, T=.122, dep=.0260, P=.1290, tread=t_lug, size='10-16.5', crown=.0085, hs=.0210),
)
# ---------------------------------------------------------------- cross-section by arc length
class Prof:
    def __init__(s, sp):
        R, W, rr, T, c, dep = sp['R'], sp['W'], sp['rim'], sp['T'], sp['crown'], sp['dep']; B = R-dep; H = B-rr
        x = [0, .5*T, T, min(W*.955, T+.55*(W-T)+.004), W*.985, W, W*.985, W*.93, W*.86, W*.80]
        r = [B, B-c*.22, B-c, B-c-.10*H, B-c-.24*H, rr+.50*H, rr+.32*H, rr+.16*H, rr+.05*H, rr-.004]
        q = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(r)))]); s.cx = CubicSpline(q, x); s.cr = CubicSpline(q, r, bc_type=((1, 0.), 'not-a-knot'))
        s.qq = np.linspace(0, q[-1], 4000); s.L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(s.cx(s.qq)), np.diff(s.cr(s.qq))))]); s.max = s.L[-1]
        s.qs = float(np.interp(q[3], s.qq, s.L))+.004
    def __call__(s, q):
        a = np.interp(np.abs(q), s.L, s.qq); x = s.cx(a); r = s.cr(a); dx = s.cx(a, 1); dr = s.cr(a, 1); n = np.hypot(dx, dr); sg = np.where(q < 0, -1., 1.)
        return x*sg, r, (-dr/n)*sg, dx/n
    def at(s, r):
        q = np.linspace(s.qs*.9, s.max, 3000); rr = s(q)[1]; return float(np.interp(-r, -rr, q))

# ---------------------------------------------------------------- lettering, laid on the sidewall
PX = 3600
class Art:
    def __init__(s, pr, rm): s.pr = pr; s.rm = rm; s.w = int(TAU*rm*PX); s.h = int((pr.max-pr.qs)*PX); s.big = np.zeros((s.h, s.w), np.float32); s.small = s.big.copy()
    def paste(s, dst, img, th, r, h):
        hp = int(h*PX); wp = int(img.shape[1]/img.shape[0]*hp); im = cv2.resize(img, (wp, hp), interpolation=cv2.INTER_AREA)
        y = int((s.pr.at(r)-s.pr.qs)*PX-hp/2); xs = (np.arange(wp)+int((th % 360)/360*s.w-wp/2)) % s.w; y0 = max(0, y); y1 = min(s.h, y+hp)
        dst[y0:y1][:, xs] = np.maximum(dst[y0:y1][:, xs], np.clip(im[y0-y:y1-y], 0, 1)); return wp/s.w*360
    def sample(s, img, th, q):
        x = ((np.degrees(th) % 360)/360*s.w).astype(np.float32); y = ((q-s.pr.qs)*PX).astype(np.float32); pad = np.concatenate([img, img[:, :8]], 1); o = np.empty(x.shape, np.float32)
        for i in range(0, x.shape[0], 8000): o[i:i+8000] = cv2.remap(pad, x[i:i+8000], y[i:i+8000], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        return o
def text(t, w=900, wd=125, track=.03, size=260):
    f = ImageFont.truetype(font(w, wd), size); L = sum(f.getlength(c)+track*size for c in t); im = Image.new('L', (int(L)+20, int(size*1.25)), 0); d = ImageDraw.Draw(im); x = 8
    for c in t: d.text((x, size), c, fill=255, font=f, anchor='ls'); x += f.getlength(c)+track*size
    a = np.asarray(im, np.float32)/255; cap = -f.getbbox('H', anchor='ls')[1]; return a[size-cap-6:size+6]

# ---------------------------------------------------------------- mesh + materials
def grid(name, X, Y, Z, attrs, closed, mat):
    nu, nv = X.shape; co = np.stack([X, Y, Z], -1).astype(np.float32).reshape(-1); i = np.arange(nu if closed else nu-1); j = np.arange(nv-1); I, J = np.meshgrid(i, j, indexing='ij'); I2 = (I+1) % nu
    q = np.stack([I*nv+J, I2*nv+J, I2*nv+J+1, I*nv+J+1], -1).reshape(-1).astype(np.int32); m = bpy.data.meshes.new(name); m.vertices.add(nu*nv); m.vertices.foreach_set('co', co); nf = len(q)//4
    m.loops.add(len(q)); m.loops.foreach_set('vertex_index', q); m.polygons.add(nf); m.polygons.foreach_set('loop_start', np.arange(0, len(q), 4, dtype=np.int32)); m.polygons.foreach_set('use_smooth', np.ones(nf, bool))
    for k, v in attrs.items(): a = m.attributes.new(k, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.broadcast_to(v, X.shape).astype(np.float32).reshape(-1))
    m.update(calc_edges=True); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o)
    if mat: m.materials.append(mat)
    return o
def mat(name, build):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(b.outputs[0], o.inputs[0]); build(nt, b); return m
def attr(nt, n): a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = n; return a.outputs['Fac']
def mixn(nt, f, a, b, kind='RGBA'):
    m = nt.nodes.new('ShaderNodeMix'); m.data_type = kind; ia, ib, o = (6, 7, 2) if kind == 'RGBA' else (2, 3, 0); nt.links.new(f, m.inputs[0])
    for s, v in ((ia, a), (ib, b)):
        if isinstance(v, tuple): m.inputs[s].default_value = (*v, 1)
        elif isinstance(v, (int, float)): m.inputs[s].default_value = v
        else: nt.links.new(v, m.inputs[s])
    return m.outputs[o]
def nz(nt, scale, detail=4, lo=.35, hi=.7, rough=.5, stretch=None):
    t = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; v = t.outputs['Object']
    if stretch: mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; nt.links.new(v, mp.inputs[0]); v = mp.outputs[0]
    nt.links.new(v, n.inputs['Vector']); r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = lo; r.inputs[2].default_value = hi; nt.links.new(n.outputs[0], r.inputs[0]); return r.outputs[0]
def bump(nt, b, h, s, d): p = nt.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value = s; p.inputs['Distance'].default_value = d; nt.links.new(h, p.inputs['Height']); nt.links.new(p.outputs[0], b.inputs['Normal'])
def rubber(nt, b):
    g = nz(nt, 30); f = nz(nt, 500, 2); c = mixn(nt, g, (.0070, .0072, .0078), (.0105, .0107, .0113)); c = mixn(nt, attr(nt, 'dust'), c, (.13, .12, .105)); c = mixn(nt, attr(nt, 'white'), c, (.80, .80, .78))
    nt.links.new(c, b.inputs['Base Color']); r = mixn(nt, g, .50, .62, 'FLOAT'); nt.links.new(mixn(nt, attr(nt, 'dust'), r, .9, 'FLOAT'), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .30; bump(nt, b, f, .12, .0004)
def paint(col, rough=.32, coat=.5, dirt=.25):
    def f(nt, b):
        g = nz(nt, 14, 5, .45, .8); c = mixn(nt, attr(nt, 'hole'), col, (.006, .006, .006)); m = nt.nodes.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; nt.links.new(g, m.inputs[0]); m.inputs[1].default_value = dirt
        c = mixn(nt, m.outputs[0], c, tuple(x*.45+.02 for x in col)); nt.links.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .12; bump(nt, b, nz(nt, 220, 2), .05, .0004)
    return f
def alloy(col=(.62, .63, .65), dark=(.018, .019, .021), rough=.24):
    def f(nt, b):
        c = mixn(nt, attr(nt, 'dark'), col, dark); c = mixn(nt, attr(nt, 'hole'), c, (.004, .004, .004)); nt.links.new(c, b.inputs['Base Color']); nt.links.new(mixn(nt, attr(nt, 'dark'), 1., .35, 'FLOAT'), b.inputs['Metallic'])
        b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = .5; b.inputs['Coat Roughness'].default_value = .08
    return f
def rust(nt, b):
    g = nz(nt, 26, 8, .40, .64, .62); g2 = nz(nt, 120, 6, .3, .7, .7); c = mixn(nt, g2, (.085, .026, .010), (.26, .095, .032)); p = mixn(nt, g2, (.10, .10, .10), (.17, .17, .165)); c = mixn(nt, g, p, c); c = mixn(nt, attr(nt, 'hole'), c, (.006, .005, .004))
    nt.links.new(c, b.inputs['Base Color']); nt.links.new(mixn(nt, g, .42, .92, 'FLOAT'), b.inputs['Roughness']); b.inputs['Metallic'].default_value = .15; bump(nt, b, g2, .5, .0012)
def steel(nt, b): b.inputs['Base Color'].default_value = (.60, .61, .63, 1); b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = .25
RED = (.56, .030, .012); ORANGE = (.78, .115, .012)
def materials():
    return dict(rubber=mat('rubber', rubber), steel=mat('steel', steel), red=mat('red', paint(RED)), orange=mat('orange', paint(ORANGE, .36, .4, .35)), cream=mat('cream', paint((.78, .70, .50), .34, .4, .18)), white=mat('white', paint((.80, .80, .79), .30, .5, .16)),
                black=mat('black', paint((.010, .010, .011), .34, .4, .1)), silver=mat('silver', alloy((.56, .57, .59), (.16, .165, .17), .26)), machined=mat('machined', alloy((.70, .71, .73), (.012, .0125, .0135), .19)), rust=mat('rust', rust))

# ---------------------------------------------------------------- tire
def tire(key, M, art_fn=None, rot=0., k=1., dust=.35):
    """k: mesh coarseness. Faces +x. Returns objects standing round the origin of the axle."""
    sp = SPEC[key]; pr = Prof(sp); R = sp['R']; n = max(3, round(TAU*R/sp['P'])); P = TAU*R/n; du = .0009*k*(1.3 if R < .25 else 1); obs = []
    th = np.linspace(0, TAU, int(TAU*R/du), endpoint=False); qs = pr.qs; q = np.arange(-qs, qs+.0008*k, .0008*k); q = np.linspace(-qs, qs, len(q)); Tt, Q = np.meshgrid(th, q, indexing='ij'); lt = Tt-math.radians(rot)
    x, r, nx, nr = pr(q); h = sp['tread'](lt*R, x[None]*np.ones_like(Tt), P, sp['T'])*sp['dep']; over = (np.abs(x)-sp['T'])
    ext = .030 if key in ('skid', 'quad') else .012 if key in ('truck', 'mower') else .006
    side = np.where(over > 0, 1-sm(over/ext*0+(np.abs(q)-pr.qs+.022)/.016), 1.); h = h*side[None]
    d = np.clip((fbm(lt*R*40, Q*40, 4)-.45)*2.2, 0, 1)*dust*(.35+.65*(h < sp['dep']*.5))
    X = x[None]+nx[None]*h; RR = r[None]+nr[None]*h; obs.append(grid(key+'_tread', X, RR*np.sin(Tt), RR*np.cos(Tt), dict(white=0, dust=d), True, M['rubber'])); del X, RR, h, d
    # sidewall
    rm = (sp['rim']+R)/2; art = Art(pr, rm)
    size_marks(art, sp, key)
    if art_fn: art_fn(art, sp)
    dq = (.00065 if key == 'truck' else .0009)*k; q = np.linspace(qs, pr.max, int((pr.max-qs)/dq)); th = np.linspace(0, TAU, int(TAU*rm/((.00075 if key == 'truck' else .0010)*k)), endpoint=False); Tt, Q = np.meshgrid(th, q, indexing='ij'); lt = Tt-math.radians(rot)
    x, r, nx, nr = pr(q); w = art.sample(art.big, lt, Q); s1 = art.sample(cv2.GaussianBlur(art.big, (0, 0), 1.3), lt, Q); s2 = art.sample(cv2.GaussianBlur(art.small, (0, 0), 1.0), lt, Q); H = R-sp['rim']; f = (r-sp['rim'])/H
    ring = lambda c, wd, a: a*np.exp(-((f-c)*H/wd)**2); g = R/.42
    base = ring(.80, .0016, .0011*g)+ring(.13, .0030, .0030*g)+ring(.22, .0010, .0008*g)+ring(.085, .0010, .0008*g); serr = ((f > .245)&(f < .285))*.0004
    h = base[None]+serr[None]*(.5+.5*np.sin(lt*rm*1500))+.0015*sm(s1*1.15)+.0007*sm(s2*1.1)
    if key in ('skid', 'quad', 'truck'):   # shoulder biters run on down the sidewall
        a = (lt*R+(0 if key != 'skid' else -sp['T']*.62))/P; hb = np.abs((a+(.0 if key != 'truck' else .1)) % 1-.5); wdt = {'skid': .235, 'quad': .20, 'truck': .30}[key]; top = {'skid': .80, 'quad': .84, 'truck': .905}[key]
        h = h+sm((wdt-hb)/.03)*(sm((f-top)/.05))[None]*{'skid': .010, 'quad': .006, 'truck': .0045}[key]
    X = x[None]+nx[None]*h; RR = r[None]+nr[None]*h; d = np.clip((fbm(lt*rm*70, Q*70+3, 5)-.50)*1.5+.25*(f < .2)[None], 0, 1)*dust*.55*(1-w)
    obs.append(grid(key+'_side', X, RR*np.sin(Tt), RR*np.cos(Tt), dict(white=w, dust=d), True, M['rubber']))
    q = np.linspace(-pr.max, -qs, 60); t2 = np.linspace(0, TAU, 240, endpoint=False); Tt, Q = np.meshgrid(t2, q, indexing='ij'); x, r, _, _ = pr(q); obs.append(grid(key+'_back', np.broadcast_to(x, Tt.shape), r[None]*np.sin(Tt), r[None]*np.cos(Tt), dict(white=0, dust=0), True, M['rubber']))
    return obs
CHALK = False
def size_marks(art, sp, key):
    """every tire carries a real size for that machine, moulded where you'd find it"""
    H = sp['R']-sp['rim']; r = sp['rim']+H*(.52 if key not in ('truck', 'car', 'trailer') else .40); im = text(sp['size'], 800, 112, .05)
    if CHALK:
        h = {'barrow': .0195, 'mower': .0195, 'quad': .0290, 'trailer': .0300, 'car': .0250, 'truck': .0400, 'skid': .0400}[key]; rr = sp['rim']+H*(.60 if key != 'barrow' else .56); im2 = text(sp['size'], 850, 118, .06); n = fbm(*np.meshgrid(np.arange(im2.shape[1])/9., np.arange(im2.shape[0])/9.), 4)
        art.paste(art.small, im2, 0, rr, h*1.5); art.paste(art.big, im2*np.clip(1.25-np.clip((n-.50)*4, 0, 1)*.55, 0, 1).astype(np.float32)*.86, 0, rr, h*1.5); return
    if key == 'truck': return
    for th in (0, 180): art.paste(art.small, im, th, sp['rim']+H*.55, sp['hs'])
    t2 = text('MAX LOAD AND PRESSURE ON SIDEWALL', 600, 100, .10); art.paste(art.small, t2, 90, sp['rim']+H*.52, sp['hs']*.42); art.paste(art.small, t2, 270, sp['rim']+H*.52, sp['hs']*.42)
def shop_art(name, small_l='', small_r=''):
    """the shop's name in raised white letters, fitted to the top of the truck tire"""
    def f(art, sp):
        H = sp['R']-sp['rim']; im = text(name.upper(), 900, 125, .035); r = sp['rim']+H*.565; h = min(.0700, math.radians(172)*r/(im.shape[1]/im.shape[0])*art.rm/r); art.paste(art.big, im, 0, r, h)
        art.paste(art.small, text(sp['size'], 800, 112, .05), 180, sp['rim']+H*.58, .0225)
        for th, t in ((122, small_r), (-122, small_l)):
            if t: art.paste(art.small, text(t.upper(), 700, 112, .10), th, sp['rim']+H*.58, .0150)
    return f

# ---------------------------------------------------------------- rims: a height map in polar form, plus a rolled edge
def rim(key, M, style, material, rot=0., k=1.):
    sp = SPEC[key]; Rr = sp['rim']; W = sp['W']; obs = []; pr = Prof(sp); xb = float(pr(np.array(pr.max))[0]); lipx = xb+.004
    r = np.concatenate([np.linspace(.0005, Rr*.90, int(330/k)), np.linspace(Rr*.903, Rr-.0045, 44)]); th = np.linspace(0, TAU, int(1500/k), endpoint=False); T, R = np.meshgrid(th, r, indexing='ij'); f = R/Rr; z = np.zeros_like(R); hole = np.zeros_like(R); dark = np.zeros_like(R)
    def fold(n, off=0): a = (T+off) % (TAU/n); a = np.minimum(a, TAU/n-a); return R*np.cos(a), R*np.sin(a)
    def cut(d, depth, soft=.004):            # d<0 inside the opening
        nonlocal z, hole; m = 1-sm((d+soft)/soft); z = z-depth*m; hole = np.maximum(hole, sm((-d-.35*soft)/soft))
    nuts = None
    if style in ('steel', 'skid', 'trailer'):
        dish = {'steel': .30, 'skid': .42, 'trailer': .34}[style]*W; z = lipx-dish+W*.16*np.exp(-((f-.62)/.13)**2)-W*.12*np.exp(-((f-.33)/.10)**2)
        well = sm((f-.80)/.05)*(1-sm((f-.93)/.05)); z = z-W*.28*well
        if style == 'trailer':
            xx, yy = fold(8, TAU/16); arm = np.abs(yy)-Rr*(.115-.03*(f-.4)); d = -np.minimum(np.minimum(arm, R-Rr*.44), Rr*.80-R); cut(d, W*.8, .005)
        else:
            n = 8 if style == 'skid' else 10; xx, yy = fold(n); d = np.hypot((xx-Rr*.68)/1.0, yy/1.0)-Rr*(.062 if style == 'skid' else .058); cut(d, W*.7, .004)
        cb = Rr*(.30 if style == 'skid' else .20); z = z-.006*np.exp(-((R-cb*1.12)/.003)**2); cut(R-cb, .14, .003); nuts = (8, Rr*.43) if style == 'skid' else (5, Rr*.31)
    if style == 'hub':                       # wheelbarrow and mower: two pressed halves and a bearing tube
        z = lipx-W*.55+W*.30*sm((f-.42)/.30)-W*.22*sm((f-.80)/.08)*(1-sm((f-.92)/.05)); hb = Rr*.215; z = np.where(R < hb, lipx+W*(.28 if key == 'barrow' else .05), z); cut(R-Rr*.105, W*.9, .0015)
        xx, yy = fold(5, .3); z = z-.0028*(1-sm((np.hypot(xx-Rr*.60, yy)-.0045)/.0012))*0; nuts = (5, Rr*.60)
    if style == 'quad':
        z = lipx-W*.50+W*.14*np.exp(-((f-.55)/.12)**2); xx, yy = fold(6, .2); d = np.hypot((xx-Rr*.66)/1.0, yy/1.55)-Rr*.105; cut(d, W*.7, .004); cut(R-Rr*.27, .04, .003); nuts = (4, Rr*.40)
    if style in ('split5', 'six'):
        n = 5 if style == 'split5' else 6; xx, yy = fold(n); a0 = R*np.sin(np.minimum((T % (TAU/n)), TAU/n-(T % (TAU/n)))); face = lipx-W*.30-W*.10*(1-f)**1.5+W*.10*sm((f-.75)/.25)
        if n == 5: arm = np.abs(np.abs(a0)-Rr*(.055+.125*f))-Rr*(.062-.010*f)
        else: arm = np.abs(a0)-Rr*(.118+.050*f**2)
        d = -np.minimum(np.minimum(arm, R-Rr*(.33 if n == 5 else .36)), Rr*.905-R); z = face; e = np.clip(-d, 0, 1); m = 1-sm((d+.005)/.005); z = z-W*.85*m; hole = np.maximum(hole, sm((-d-.0035)/.006)); z = z+.0022*sm((d-.002)/.004)
        if n == 6:
            pk = np.abs(a0)-Rr*(.050+.030*f); ip = np.minimum(np.minimum(-pk, R-Rr*.46), Rr*.80-R); z = z-.0060*sm((ip+.001)/.0025); dark = np.maximum(dark, sm((ip+.0008)/.0012)); dark = np.maximum(dark, sm((.0035-d)/.0012)*(R < Rr*.93))
            dark = np.maximum(dark, (R < Rr*.33)*1.)
        nl, rl = (5, Rr*.255) if n == 5 else (6, Rr*.262)
        for i in range(nl): c = TAU*i/nl+TAU/nl/2; dl = np.hypot(R*np.sin(T)-rl*math.sin(c), R*np.cos(T)-rl*math.cos(c)); z = z-.016*(1-sm((dl-.0125)/.002)); dark = np.maximum(dark, 1-sm((dl-.0125)/.001))
        cap = Rr*.150; z = np.where(R < cap, face+.004+.004*np.sqrt(np.clip(1-(R/cap)**2, 0, 1)), z); z = z-.003*np.exp(-((R-cap)/.0016)**2); nuts = (nl, rl)
    z = np.where(f > .955, np.maximum(z, lipx-.030+.030*sm((f-.955)/.04)), z)
    Tw = T+math.radians(rot); obs.append(grid(key+'_face', z, R*np.sin(Tw), R*np.cos(Tw), dict(hole=hole, dark=dark), True, M[material]))
    e = np.array([(lipx-.006, Rr-.0050), (lipx+.001, Rr-.0030), (lipx+.0042, Rr+.0030), (lipx+.0044, Rr+.0080), (lipx+.0020, Rr+.0112), (lipx-.0010, Rr+.0105), (lipx-.0022, Rr+.0060), (lipx-.004, Rr+.001), (0, Rr-.004), (-xb, Rr-.002)]); g = max(.55, Rr/.2286); e[1:8, 1] = Rr+(e[1:8, 1]-Rr)*g
    s = np.linspace(0, len(e)-1, 110); X = np.interp(s, range(len(e)), e[:, 0]); RR = np.interp(s, range(len(e)), e[:, 1]); t2 = np.linspace(0, TAU, 420, endpoint=False); T2, _ = np.meshgrid(t2, s, indexing='ij'); obs.append(grid(key+'_lip', np.broadcast_to(X, T2.shape), RR*np.sin(T2), RR*np.cos(T2), dict(hole=0, dark=0), True, M[material]))
    if nuts:
        nl, rl = nuts; big = style in ('skid', 'split5', 'six', 'trailer', 'steel', 'quad'); sz = .0100 if big else .0060
        for i in range(nl):
            c = TAU*i/nl+(TAU/nl/2 if style in ('split5', 'six') else (.3 if style == 'hub' else 0)); j = int(np.argmin(np.abs(r-rl))); i0 = int(((c % TAU)/TAU)*len(th)) % len(th); zz = float(z[i0, j]); c += math.radians(rot)
            bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=sz, radius2=sz*.82, depth=sz*2.0, location=(zz+sz*.7, rl*math.sin(c), rl*math.cos(c)), rotation=(c, math.pi/2, 0)); o = bpy.context.object; o.data.materials.append(M['rust' if material == 'rust' else 'steel']); b = o.modifiers.new('b', 'BEVEL'); b.width = sz*.12; b.segments = 2; obs.append(o)
    if style == 'hub':
        bpy.ops.mesh.primitive_torus_add(major_radius=Rr*.165, minor_radius=Rr*.05, location=(lipx+W*(.28 if key == 'barrow' else .05), 0, 0), rotation=(0, math.pi/2, 0)); o = bpy.context.object; o.data.materials.append(M['steel']); obs.append(o)
    # valve stem
    c = 2.5+math.radians(rot); bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=.0042, depth=.034, location=(lipx-.012, Rr*.90*math.sin(c), Rr*.90*math.cos(c)), rotation=(0, math.pi/2, 0)); o = bpy.context.object; o.data.materials.append(M['rubber']); obs.append(o)
    return obs
RIMS = dict(barrow=('hub', 'red'), mower=('hub', 'cream'), quad=('quad', 'black'), trailer=('trailer', 'white'), car=('split5', 'silver'), truck=('six', 'machined'), skid=('skid', 'orange'))
def wheel(key, M, pos=(0, 0), yaw=0., rot=0., art=None, k=1., rim_style=None, dust=.35, lean=0.):
    obs = tire(key, M, art, rot, k, dust)+rim(key, M, *(rim_style or RIMS[key]), rot, k); e = bpy.data.objects.new(key, None); bpy.context.scene.collection.objects.link(e)
    for o in obs: o.parent = e
    e.location = (pos[0], pos[1], SPEC[key]['R']-.002); e.rotation_euler = (0, math.radians(lean), math.radians(yaw)); return e, obs

# ---------------------------------------------------------------- the shop: ribbed white steel wall, sealed concrete, daylight from the bay door
def concrete(nt, b):
    a = nz(nt, 1.6, 8, .30, .72, .62); g = nz(nt, 9, 6, .30, .75, .6); s = nz(nt, 60, 4, .35, .8); c = mixn(nt, a, (.235, .238, .240), (.335, .336, .332)); m = nt.nodes.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; nt.links.new(g, m.inputs[0]); m.inputs[1].default_value = .35
    c = mixn(nt, m.outputs[0], c, (.19, .192, .195)); c = mixn(nt, attr(nt, 'mark'), c, (.045, .045, .046)); nt.links.new(c, b.inputs['Base Color']); nt.links.new(mixn(nt, a, .26, .46, 'FLOAT'), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .5; bump(nt, b, s, .10, .0006)
def wallm(nt, b): g = nz(nt, 2.2, 5, .3, .8); nt.links.new(mixn(nt, g, (.80, .80, .79), (.85, .85, .84)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .38; b.inputs['Coat Weight'].default_value = .15
def shop(wx=-1.5, y=(-7, 7), rib=.230, marks=True):
    fl = mat('floor', concrete); wl = mat('wall', wallm); xs = np.linspace(wx, 6, 1100); ys = np.linspace(*y, 1700); X, Y = np.meshgrid(xs, ys, indexing='ij'); jt = np.minimum(np.abs(X-.62), np.abs((Y+1.15) % 3.0-1.5)); jd = 1-sm((jt-.0012)/.003); mk = np.zeros_like(X)
    if marks:                                # tire scuffs where cars back in
        for (c0, sl, wd, a) in ((.35, .10, .17, .20), (1.75, .13, .17, .16)):
            d = np.abs(Y-(c0+sl*X))-wd/2; mk = np.maximum(mk, sm(-d/.02)*a*np.clip((fbm(X*3, Y*40, 4)-.42)*4, 0, 1)*sm((X+.6)/1.2))
    grid('floor', X, Y, -.004*jd, dict(mark=np.maximum(mk, jd*.85)), False, fl)
    ys = np.arange(y[0], y[1], .0035); p = (ys % rib)/rib; d = np.abs(p-.5)*rib; pr = .019*(1-sm((d-.016)/.013)); mi = np.abs((p*3) % 1-.5)*rib/3; pr = pr+.0028*(1-sm((mi-.006)/.006))*(d > .045); zs = np.linspace(0.10, 7, 12); Y, Z = np.meshgrid(ys, zs, indexing='ij'); grid('wall', wx+pr[:, None]*np.ones_like(Z), Y, Z, {}, False, wl)
    # screws in the ribs, a kick plate and its cap
    k = mat('kick', paint((.10, .105, .11), .42, .1, .3))
    def box(c, s, m): bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.scale = s; o.data.materials.append(m); v = o.modifiers.new('b', 'BEVEL'); v.width = .004; v.segments = 2; return o
    box((wx+.012, (y[0]+y[1])/2, .075), (.050, y[1]-y[0], .150), k)
def area(name, loc, target, size, power, col=(1, 1, 1), size_y=None, spread=None):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.color = col; l.shape = 'RECTANGLE'; l.size = size; l.size_y = size_y or size
    if spread: l.spread = math.radians(spread)
    o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def daylight(p=1.):
    area('door', (3.4, -5.4, 1.75), (-.3, .6, .55), 3.4, 330*p, (1, .985, .955), 2.9); area('strip', (.9, .6, 3.9), (.5, .6, 0), 4.6, 62*p, (.96, .98, 1), .30); area('strip2', (3.2, .6, 3.9), (3., .6, 0), 4.6, 46*p, (.96, .98, 1), .30); area('fill', (4.6, 3.6, 2.3), (0, .5, .4), 2.8, 34*p, (.86, .92, 1))
    wl = area('washlight', (2.6, .2, 5.2), (-1.5, .2, 1.6), 5., 105*p, (1, .985, .96), 1.2); c = bpy.data.collections.new('wallonly')
    for n in ('wall', 'floor'):
        if n in bpy.data.objects and bpy.data.objects[n].type == 'MESH': c.objects.link(bpy.data.objects[n])
    wl.light_linking.receiver_collection = c
def sunbeam(power=3.2, dirn=(-.70, 1., -.52), hole=(3.0, 7.2, 0., 3.6), yp=-4.):
    """low sun through an open bay door; the door frame only blocks the sun, not the sky light"""
    solid = bpy.data.collections.new('solid')
    for o in bpy.data.objects:
        if o.type == 'MESH': solid.objects.link(o)
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.light_linking.blocker_collection = solid
    x0, x1, z0, z1 = hole; V = [(-9, yp, -1), (14, yp, -1), (14, yp, 9), (-9, yp, 9), (x0, yp, z0), (x1, yp, z0), (x1, yp, z1), (x0, yp, z1)]; F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new('door'); me.from_pydata(V, [], F); o = bpy.data.objects.new('door', me); bpy.context.scene.collection.objects.link(o)
    for v in ('camera', 'diffuse', 'glossy'): setattr(o, 'visible_'+v, False)
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = power; l.angle = math.radians(1.1); l.color = (1, .90, .76); s = bpy.data.objects.new('sun', l); s.rotation_euler = Vector(dirn).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(s)
def camera(loc, target, lens, fstop=None, focus=None, shift=(0, 0)):
    c = bpy.data.cameras.new('c'); c.lens = lens; c.sensor_width = 36; c.sensor_fit = 'HORIZONTAL'; c.shift_x, c.shift_y = shift; o = bpy.data.objects.new('c', c); o.location = loc; o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = (Vector(focus)-Vector(loc)).length
    return o
def reset(amb=.35):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 0; c.volume_bounces = 0; c.caustics_reflective = False; c.caustics_refractive = False; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_auto_tile = True; c.tile_size = 1024; c.denoising_prefilter = 'FAST'
    s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '16'; s.render.image_settings.color_mode = 'RGBA'; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.80, .88, 1, 1); bg.inputs[1].default_value = amb
    return s, materials()
def render(s, path, w, h, spp):
    s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100; s.cycles.samples = spp; s.render.filepath = path; t = time.time(); bpy.ops.render.render(write_still=True); print('RENDER', os.path.basename(path), w, h, round(time.time()-t, 1), 's', flush=True)
def project(s, pts):
    from bpy_extras.object_utils import world_to_camera_view as f
    bpy.context.view_layer.update(); return [(round(float(v.x), 4), round(1-float(v.y), 4)) for v in (f(s, s.camera, Vector(p)) for p in pts)]
def args(): return dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x)
