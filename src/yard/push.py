"""The shovel from straight above. python3 push.py tiles|shovel|churn|flat scale samples [name] [sub]"""
import sys; from world import *; import shovel as SH
OUT = os.environ.get('OUT', os.path.join(HERE, 'raw')); PX = 1000; PW, PH = 2.0, 1.2; HALF = .335; LAP = .1      # tile: 1000 px a metre, 2 m wide, repeats every 1.2 m
SUN = (-.78, .40, .56)
def morning(k=1.): sky((-90, '#9db3de'), (0, '#cfdaf0'), (20, '#aac5f0'), (90, '#7ba6ec'), strength=1.05); sun(SUN, 5.6*k, lin('#ffd3a8'), 2.2)
def height_mat(name, col, data, depth=None):
    """snow or pavement painted from arrays, so the tile really repeats"""
    m = Mat(name, Roughness=.6, Subsurface_Weight=0., Subsurface_Scale=.004); m.b.inputs['Subsurface Radius'].default_value = (1., .92, .86); t = m.n('ShaderNodeTexImage', image=image(name+'c', col)); m.l(t, 'Base Color'); g = m.n('ShaderNodeTexImage', image=image(name+'d', data, True)); q = m.n('ShaderNodeSeparateColor'); m.l(g, q.inputs[0]); m.l(q.outputs[0], 'Subsurface Weight'); m.l(q.outputs[1], 'Roughness'); m.l(m.bump(q.outputs[2], .0045), 'Normal'); return m.m
def tile(kind):
    h, w = int(PH*PX), int(PW*PX); X = (np.arange(w)+.5)/PX-PW/2; yy = np.arange(h)/PX; big = fbm(h, w, 700, 90, 1); mid = fbm(h, w, 160, 14, 2); rip = fbm(h, w, 260, 20, 3, ax=(2.6, 1)); fine = fbm(h, w, 22, 1, 4, 1.2); grit = fbm(h, w, 6, .5, 5, .6); lump = fbm(h, w, 60, 5, 6, 2.1); lump2 = fbm(h, w, 26, 2, 7, 2.)
    base = .075+.030*(big-.5)+.012*(rip-.5)+.004*(mid-.5)+.0012*(fine-.5); S = np.ones((h, w), np.float32)
    if kind == 'lane':
        wob = lambda s: .016*(fbm(h, 4, 260, 18, s)[:, :1]-.5)+.012*(fbm(h, 4, 40, 3, s+1)[:, :1]-.5); eL, eR = -HALF+wob(11), HALF+wob(21); d = np.maximum(eL-X[None], X[None]-eR)      # metres into the bank, below 0 on the pavement
        d = d+.012*(lump2-.5)+.010*(lump-.5); hill = np.exp(-((d-.075)/.062)**2)*ss(0, .03, d); chunky = np.clip(lump-.42, 0, .3)*.17+np.clip(lump2-.45, 0, .3)*.055; wall = ss(-.002, .014, d); H = (base*wall+hill*(.026+chunky*1.25))*ss(-.004, .012, d)
        S = ss(-.001, .006, d)
    else: H = base
    H = H.astype(np.float32); a = fbm(h, w, 420, 6, 41); f = fbm(h, w, 14, .8, 42, 1.1); peb = fbm(h, w, 12, 2, 43, 1.2); con = np.array([.066, .065, .071])*(.74+.56*a+.16*(f-.5))[..., None]; con = con*(1-.30*ss(.66, .74, peb))[..., None]; con += (np.array([.11, .108, .105])*ss(.70, .80, f)[..., None])*.45
    streak = fbm(h, w, 80, 5, 44, 1.7, ax=(12, 1)); dust = .21*ss(.50, .85, streak*.8+.2*a+.30*ss(-.09, 0, np.abs(X)[None]-HALF)); joint = np.exp(-(np.abs(yy-.31)/.0045)**2)[:, None]+0.; con = con*(1-.72*joint)[..., None]; dust = np.maximum(dust, .7*np.exp(-(np.abs(yy-.31)/.007)**2)[:, None]*ss(.42, .6, f)); con = con*(1-dust[..., None])+np.array([.80, .83, .88])*dust[..., None]
    snow = np.array([.93, .95, .975])*(1-.05*(1-mid))[..., None]; col = con*(1-S[..., None])+snow*S[..., None]; data = np.dstack([S, .40+.25*S+.2*(1-S)*f, S*(.55*fine+.45*grit)+(1-S)*(.03*f-.5*joint)]); return H, col, data
def lay(kind, step=2):
    H, col, data = tile(kind); H = H[::step, ::step]; h, w = H.shape; H = np.vstack([H, H[:1]]); x = (np.arange(w)*step+.5*step)/PX-PW/2; y = PH/2-np.arange(h+1)*step/PX; X, Y = np.meshgrid(x, y); uv = np.stack([(X+PW/2)/PW, (Y+PH/2)/PH], -1).reshape(-1, 2); o = mesh(kind, np.stack([X, Y, H], -1).reshape(-1, 3), grid(h+1, w)[:, ::-1], height_mat(kind, col, data), uv)
    for k in range(-1, 2):
        for j in range(-1, 2):
            if k or j: q = bpy.data.objects.new(kind, o.data); q.location = (j*PW, k*PH, 0); bpy.context.scene.collection.objects.link(q)
    if kind == 'lane':      # a few crumbs the blade rolled over, repeated so the tile still repeats
        r = np.random.default_rng(12); lm = snow_mat('lump', False); P, Z = [], []
        for i in range(230): sg = r.choice([-1, 1]); s = min(.0034*(1/r.random())**.62, .020); x_ = sg*(HALF-abs(r.normal(0, .045))) if i % 6 else r.uniform(-HALF, HALF); y_ = r.uniform(-PH/2, PH/2); [(P.append((x_, y_+k*PH, s*.25)), Z.append(s)) for k in (-1, 0, 1)]
        for j in range(8): scatter([rock(4, 120+j, .5, (1, .85, .75))], P[j*3::24]+P[j*3+1::24]+P[j*3+2::24], Z[j*3::24]*3, lm, 1, 'crumb')
def down(w, h, across, cx=0., cy=0.): return camera((cx, cy, 6), (cx, cy, 0), 50, w, h, ortho=across*(1 if w >= h else 1), roll=(0, 0, 0))
PITCH = 16.
def shovel_down(name, sub, step=.0011, long_=1.34, paint=None):
    """blade nearly flat and riding forward (down the page), handle running up the page"""
    r, p = SH.build(name, sub, step, paint, reach=long_, shine=.60); r.matrix_world = Matrix.Translation((0, 0, .004)) @ Matrix.Rotation(math.radians(PITCH), 4, 'X'); return r, p
def roll(mat, phase, seed=3):
    """the roll of snow in front of the blade. phase 0..1 turns it once, so the frames loop"""
    n, k = 300, 150; T = fbm(256, 1024, 110, 12, 51, 1.9); T2 = fbm(256, 1024, 46, 7, 52, 1.9); x = np.linspace(-.44, .44, n); th = np.linspace(-.25*PI, 1.15*PI, k); R = .060*np.exp(-np.abs(x/.33)**5.)*(1+.18*np.sin(x*17+1)*.6)+.020*np.exp(-np.abs(x/.41)**8); V = np.zeros((k, n, 3)); cy, cz = .014, .006
    for i, t in enumerate(th):
        v = ((t/(2*PI)-phase) % 1.)*256; u = (x+.5)*1000; a = cv2.remap(np.vstack([T, T[:2]]), u.astype(np.float32)[None], np.full((1, n), v, np.float32), cv2.INTER_LINEAR)[0]; b = cv2.remap(np.vstack([T2, T2[:2]]), u.astype(np.float32)[None], np.full((1, n), v, np.float32), cv2.INTER_LINEAR)[0]; r = R*(.98+.55*(a-.5)+.34*(b-.5)); side = -.045*ss(.24, .42, np.abs(x))*0; V[i] = np.stack([x, cy-np.cos(t)*r*1.05+.055*ss(.27, .44, np.abs(x)), cz+np.sin(t)*r*.92], 1)
    mesh('roll', V.reshape(-1, 3), grid(k, n), mat); g = np.random.default_rng(seed); pro = [rock(4, 80+i, .5, (1, g.uniform(.7, 1), g.uniform(.65, 1))) for i in range(10)]; P, S = [], []
    for i in range(1500):
        x0 = float(np.clip(g.normal(0, .21), -.43, .43)); s = min(.0058*(1/g.random())**.55, .036); rr = (.060*math.exp(-abs(x0/.33)**5)+.016)*g.uniform(.72, 1.12); q = 2*PI*(g.random()-phase*1.); P.append((x0, cy-math.cos(q)*rr*1.08+.055*float(ss(.27, .44, abs(x0))), cz+math.sin(q)*rr)); S.append(s)
    scatter(pro, P, S, mat, seed, 'tumble'); P, S = [], []      # what has already spilled off the ends and lies still relative to the blade
    for i in range(260): sg = g.choice([-1, 1]); P.append((sg*g.normal(.372, .026), .03+abs(g.normal(0, .10)), .008)); S.append(min(.004*(1/g.random())**.6, .024))
    scatter(pro, P, S, mat, seed+1, 'spill')
def ground(): m = Mat('g', Base_Color=(.2, .2, .2, 1)); o = mesh('g', [(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [(0, 1, 2, 3)], m.m); o.is_shadow_catcher = True; return o
def dusty(root, mat, n=700, seed=8):
    r = np.random.default_rng(seed); pro = [rock(3, 40+i, .5, (1, 1, .6)) for i in range(6)]; bpy.context.view_layer.update(); P, S = [], []
    for i in range(n): u, v = r.uniform(-.27, .27), abs(r.normal(.06, .035)); z = float(SH.form(np.array(u), np.array(v))); s = .0015+.010*r.random()**5; P.append(root.matrix_world @ Vector((u, v, z+s*.1))); S.append(s)
    scatter(pro, P, S, mat, seed, 'dusty')
FR = 10; CH = dict(w=1000, h=300, across=.94, cy=.035)      # the strip that changes while it pushes
if __name__ == '__main__':
    a = sys.argv[1:]; what, sc, spp = a[0], float(a[1]), int(a[2]); name = a[3] if len(a) > 3 else 'First Push'; sub = a[4] if len(a) > 4 else 'Snow & Lawn'; paint = a[5] if len(a) > 5 else None; st = .0022 if sc < .5 else .0011; nz = .05 if sc < .5 else .02
    if what in ('tiles', 'lane', 'cover'):
        for k in (('lane', 'cover') if what == 'tiles' else (what,)): reset(); morning(); lay(k, 3 if sc < .5 else 2); down(int((PW+LAP)*PX), int((PH+LAP)*PX), PW+LAP, LAP/2, -LAP/2); render(f'{OUT}/{k}.exr', spp, sc, noise=nz)
    if what == 'shovel':
        reset(); morning(); ground(); r, _ = shovel_down(name, sub, st, paint=paint); lm = snow_mat('lump', False); roll(lm, 0.); dusty(r, lm); down(1000, 1600, 1.6*1.5/1.6*1.0040, 0, .645); bpy.context.scene.camera.data.sensor_fit = 'HORIZONTAL'; bpy.context.scene.camera.data.ortho_scale = .94; render(f'{OUT}/push.exr', spp, sc, True, nz)
    if what == 'churn':
        for f in range(FR): reset(); morning(); ground(); r, _ = shovel_down(name, sub, .0022, paint=paint); lm = snow_mat('lump', False); roll(lm, f/FR); dusty(r, lm); down(CH['w'], CH['h'], CH['across'], 0, CH['cy']); render(f'{OUT}/churn{f:02d}.exr', spp, sc, True, nz)
    if what == 'flat':
        reset(); morning(); ground(); r, _ = SH.build(name, sub, st, paint, reach=.92, shine=.72); r.matrix_world = Matrix.Translation((0, 0, .150)) @ Matrix.Rotation(PI/2, 4, 'Z') @ Matrix.Rotation(-SH.BEND, 4, 'X'); down(1800, 900, 1.80, -.50, -.03); render(f'{OUT}/flat.exr', spp, sc, True, nz)
