"""Somebody's front yard from above, for the size picker. python3 plot.py s|c1|c2|c3|t1|t2|t3|m1|m2|m3|mower scale samples
s = snowed in, c = cleared (1, 2 or 3 cars wide), t = lawn left too long, m = the same lawn mown. All ten line up exactly."""
import sys; from world import *
OUT = os.environ.get('OUT', os.path.join(HERE, 'raw')); PXM = 62.5; PW, PH = 16., 14.4                # metres shown; 1000 x 900 px
RIGHT = 6.6; WIDE = {1: 3.3, 2: 6.2, 3: 9.0}; TOPY = 10.5; WALK = (9.05, 10.2); STEP = (-5.8, -4.3, 11.95); SIDE = (1.35, 2.85); STRIPE = 1.0
TO = (-.76, .38, .53)
def light(w):
    if w: sky((-90, '#9db3de'), (0, '#cfdaf0'), (20, '#aac5f0'), (90, '#7ba6ec'), strength=1.05); sun(TO, 5.8, lin('#ffd3a8'), 1.5)
    else: sky((-90, '#7d8f5a'), (0, '#e6ead8'), (20, '#c3dcf0'), (90, '#8cbcf0'), strength=1.1); sun(TO, 6., lin('#ffdcae'), 1.5)
def regions(n):
    """True where there's something to walk or drive on"""
    h, w = int(PH*PXM), int(PW*PXM); X = (np.arange(w)+.5)/PXM-PW/2; Y = PH-(np.arange(h)+.5)/PXM; X, Y = np.meshgrid(X, Y); L = RIGHT-WIDE[n]; r = dict(drive=(X > L) & (X < RIGHT) & (Y > SIDE[0]-.1) & (Y < 12), walk=(X > STEP[0]) & (X < L+.1) & (Y > WALK[0]) & (Y < WALK[1]), steps=(X > STEP[0]) & (X < STEP[1]) & (Y >= WALK[1]-.1) & (Y < STEP[2]+.4), side=(Y > SIDE[0]) & (Y < SIDE[1]), street=(Y < SIDE[0]-.15)); return X, Y, r
def floor_col(X, Y, r, seed=5):
    h, w = X.shape; a = fbm(h, w, 260, 6, seed); f = fbm(h, w, 5, .7, seed+1, .8); con = np.array([.150, .146, .144])*(.74+.44*a+.30*(f-.5))[..., None]; asp = np.array([.052, .053, .058])*(.70+.6*a+.5*(f-.5))[..., None]; st = r['street'] | (Y < SIDE[0]-.15); c = np.where(st[..., None], asp, con); jy = np.abs(((Y-SIDE[0])/1.5) % 1-.5)*1.5; jx = np.abs(((X-RIGHT)/2.9) % 1-.5)*2.9; j = np.minimum(np.where(r['drive'] & (Y > SIDE[1]-.05), np.abs(((Y-SIDE[1])/2.4) % 1-.5)*2.4, 9), np.where(r['drive'], np.abs(((X-RIGHT)/3.0+.5) % 1-.5)*3.0+np.where(np.abs(X-RIGHT) < .2, 9, 0), 9)); j = np.minimum(j, np.where(r['walk'] | (r['side'] & ~r['drive']), np.abs((X/1.4) % 1-.5)*1.4, 9)); return c*(1-.55*np.exp(-(j/.022)**2))[..., None], a, f
def snow(n):
    X, Y, r = regions(n or 2); h, w = X.shape; big, mid, fine = fbm(h, w, 420, 60, 1), fbm(h, w, 60, 8, 2), fbm(h, w, 8, 1, 3, 1.4); lump = fbm(h, w, 13, 2.2, 6, 1.9); base = .27+.16*(big-.5)+.035*(mid-.5)+.008*(fine-.5); curb = .10*ss(SIDE[0]-.25, SIDE[0]+.05, Y); base = base+curb; base = base+np.where(r['steps'], 0, 0)+.34*ss(WALK[1]+.2, WALK[1]+1.2, Y)*np.exp(-np.maximum(np.maximum(STEP[0]-X, X-STEP[1]), 0)/.18); c, a, f = floor_col(X, Y, r); clear = r['street'].copy()
    if n:
        for k in ('drive', 'walk', 'steps', 'side'): clear |= r[k]
    dout = cv2.distanceTransform((~clear).astype(np.uint8), cv2.DIST_L2, 5)/PXM+.030*(fbm(h, w, 22, 3, 8)-.5)*(~clear); dplow = cv2.distanceTransform((~r['street']).astype(np.uint8), cv2.DIST_L2, 5)/PXM; wall = ss(.0, .045, dout); heap = np.exp(-((dout-.30)/.21)**2)*ss(0, .10, dout)*(.10+.42*np.clip(lump-.36, 0, .5)); heap = heap*(1 if n else np.exp(-dplow/.5)); H = (base+heap)*wall; stp = np.zeros_like(H)
    if n: stp = np.where(r['steps'], np.where(Y > 11.15, .46, np.where(Y > 10.75, .31, np.where(Y > 10.35, .16, 0))), 0)
    H = H+stp; S = ss(0, .02, dout)*(~clear); dust = .55*ss(.50, .86, fbm(h, w, 60, 1.0, 9, 1.9, ax=(5, 1))*.8+.30*np.exp(-cv2.distanceTransform(clear.astype(np.uint8), cv2.DIST_L2, 5)/PXM/.20)+.05*(f-.5)); dust = np.where(r['street'], np.maximum(dust*.5, .16+.34*ss(.35, .75, fbm(h, w, 80, 1.5, 12, 1.9, ax=(1, 9)))), dust); c = c*(1-dust[..., None])+np.array([.80, .83, .88])*dust[..., None]; col = c*(1-S[..., None])+np.array([.93, .95, .975])*S[..., None]; return H, col, np.dstack([S, .5+.2*S, S*fine+(1-S)*f*.3])
def lawn_floor(n):
    X, Y, r = regions(n); h, w = X.shape; c, a, f = floor_col(X, Y, r); hard = r['street'] | r['drive'] | r['walk'] | r['steps'] | r['side'] | (Y < SIDE[0]); bed = (X > STEP[1]+.12) & (X < -2.7) & (Y > WALK[1]+.1); green = np.array([.045, .085, .016])*(.6+.8*fbm(h, w, 30, 2, 14))[..., None]; mul = np.array([.050, .030, .020])*(.4+1.1*f)[..., None]; col = np.where(hard[..., None], c*1.25, np.where(bed[..., None], mul, green)); stp = np.where(r['steps'], np.where(Y > 11.15, .46, np.where(Y > 10.75, .31, np.where(Y > 10.35, .16, 0))), 0)+.10*ss(SIDE[0]-.06, SIDE[0], Y); return stp+np.where(hard, .0, .01), col, np.dstack([np.zeros_like(X), np.full_like(X, .75), f*.4]), hard | bed
def sheet(H, col, data):
    from push import height_mat; h, w = H.shape; X = (np.arange(w)+.5)/PXM-PW/2; Y = PH-(np.arange(h)+.5)/PXM; X, Y = np.meshgrid(X, Y); uv = np.stack([(X+PW/2)/PW, Y/PH], -1).reshape(-1, 2); m = height_mat('lot', col, data); return mesh('lot', np.stack([X, Y, H], -1).reshape(-1, 3), grid(h, w)[:, ::-1], m, uv)
def roofs(w):
    """a gable over the garage, a long slope over the house"""
    if w: m = snow_mat('roof', False, soft=6.)
    else:
        m = Mat('shingle', Roughness=.9); p = m.geo(); q = m.n('ShaderNodeTexBrick', Scale=1., Mortar_Size=.03, Brick_Width=.34, Row_Height=.15); q.inputs['Color1'].default_value = lin('#5f5a57'); q.inputs['Color2'].default_value = lin('#48444a'); q.inputs['Mortar'].default_value = lin('#2c2a2d'); m.l(p, q.inputs['Vector']); m.l(q.outputs[0], 'Base Color'); m = m.m
    fas = Mat('fascia', Base_Color=lin('#e6e1d8'), Roughness=.6).m; t = .30 if w else .05
    def slab(P, th, nm):
        # P: four corners of a roof plane, counter-clockwise from above
        P = np.array(P, float); n = 60; u = np.linspace(0, 1, n); U, V = np.meshgrid(u, u); G = ((1-U)*(1-V))[..., None]*P[0]+(U*(1-V))[..., None]*P[1]+(U*V)[..., None]*P[2]+((1-U)*V)[..., None]*P[3]; e = np.minimum(np.minimum(U, 1-U)*np.linalg.norm(P[1]-P[0]), np.minimum(V, 1-V)*np.linalg.norm(P[2]-P[1])); soft = np.sqrt(np.clip(e/.22, 0, 1)) if w else 1.
        G[..., 2] += th*soft+(.10*(fbm(n, n, 40, 6, len(nm))-.5)*np.clip(e/.5, 0, 1) if w else 0); mesh(nm, G.reshape(-1, 3), grid(n, n), m); mesh(nm+'f', np.concatenate([P, P-[0, 0, .22]]), [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], fas, smooth=False)
    xr = 2.15; slab([(-2.95, 10.45, 2.55), (xr, 10.45, 4.2), (xr, 17, 4.2), (-2.95, 17, 2.55)], t, 'gl'); slab([(xr, 10.45, 4.2), (7.25, 10.45, 2.55), (7.25, 17, 2.55), (xr, 17, 4.2)], t, 'garage'); slab([(-7.3, 11.85, 2.62), (-2.5, 11.85, 2.62), (-2.5, 17, 4.55), (-7.3, 17, 4.55)], t, 'main')
    b = Mat('brick', Base_Color=lin('#8d6a5a'), Roughness=.9).m; z0, z1 = 2.6, 4.75; x, y, s = -6.2, 13.7, .36; mesh('ch', [(x-s, y-s, z0), (x+s, y-s, z0), (x+s, y+s, z0), (x-s, y+s, z0), (x-s, y-s, z1), (x+s, y-s, z1), (x+s, y+s, z1), (x-s, y+s, z1)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], b, smooth=False)
    wl = Mat('wall', Base_Color=lin('#a7988c')).m; mesh('wl', [(-2.6, 10.75, 0), (6.9, 10.75, 0), (6.9, 10.75, 2.5), (-2.6, 10.75, 2.5), (-7, 12.2, 0), (-2.6, 12.2, 0), (-2.6, 12.2, 2.5), (-7, 12.2, 2.5)], [(0, 1, 2, 3), (4, 5, 6, 7)], wl, smooth=False)
def shrubs(w):
    r = np.random.default_rng(4); g = Mat('leaf', Roughness=.8); n = g.noise(g.geo(), 26, 5, .7); up = g.n('ShaderNodeSeparateXYZ'); g.l(g.geo('Normal'), up.inputs[0]); c = g.ramp(n, (.3, '#233d18'), (.7, '#5d7f34')); f = g.ramp(g.math('ADD', up.outputs['Z'], g.math('MULTIPLY', n, .5)), (.72, 0.), (.95, 1. if w else 0.)); g.l(g.mix(f, c, '#eef2f8'), 'Base Color'); g.l(g.bump(n, .06), 'Normal'); scatter([rock(4, 90+i, .7) for i in range(4)], [(-3.9, 10.95, .30), (-3.35, 11.35, .34), (-3.15, 10.62, .22)], [.85, .8, .55], g.m, 2, 'shrub'); spruce(-7.35, 10.35, 5.2, 7, w, 1e6)
def grow(n, mown):
    X, Y, r = regions(n); H, col, data, no = lawn_floor(n)
    if mown: st_ = np.where(np.floor((RIGHT-WIDE[n]-X)/STRIPE).astype(int) % 2 == 0, 1.5, .8); col = np.where((no | (Y < SIDE[1]))[..., None], col, col*st_[..., None])
    sheet(H, col, data); rg = np.random.default_rng(3); k = 330000 if mown else 150000; x = rg.uniform(-8.1, 8.1, k); y = rg.uniform(0, PH, k); ix = np.clip(((x+PW/2)*PXM).astype(int), 0, X.shape[1]-1); iy = np.clip(((PH-y)*PXM).astype(int), 0, X.shape[0]-1); ok = ~no[iy, ix]; x, y = x[ok], y[ok]; m_ = len(x); L = RIGHT-WIDE[n]
    if mown:
        up = np.floor((L-x)/STRIPE).astype(int) % 2 == 0; up = np.where(x > RIGHT, True, up); a = rg.uniform(0, 2*PI, m_)
        for s, kk, cols in ((1, up, ('#6fa62e', '#9cc94e', '#b9d873')), (-1, ~up, ('#2c6414', '#4a861f', '#5f9130'))): q = kk.sum(); blades(f'm{s}', np.stack([x[kk], y[kk], np.full(q, .01)], 1), rg.uniform(.035, .06, q), rg.uniform(.008, .014, q), np.stack([np.cos(a[kk])*.02, np.sin(a[kk])*.02+s*.06], 1), grass_mat(f'm{s}', cols[0], cols[1], cols[2], cols[0], dead=.01), 4, 5)
    else:
        cl = fbm(X.shape[0], X.shape[1], 70, 9, 21); t = cl[np.clip(((PH-y)*PXM).astype(int), 0, X.shape[0]-1), np.clip(((x+PW/2)*PXM).astype(int), 0, X.shape[1]-1)]; h = (.10+.34*np.clip(t-.25, 0, .6))*rg.uniform(.7, 1.3, m_); a = rg.uniform(0, 2*PI, m_)*.6+t*9; blades('t', np.stack([x, y, np.full(m_, .01)], 1), h, rg.uniform(.007, .013, m_), np.stack([np.cos(a), np.sin(a)], 1)*(h*rg.uniform(.3, .9, m_))[:, None], grass_mat('t', '#2f5f14', '#7d9a34', '#b3a861', '#5d7a2c', dead=.07), 5, 5)
        q = 420; x = rg.uniform(-8, 8, q); y = rg.uniform(3, 9, q); ok = ~no[np.clip(((PH-y)*PXM).astype(int), 0, X.shape[0]-1), np.clip(((x+PW/2)*PXM).astype(int), 0, X.shape[1]-1)] & (fbm(X.shape[0], X.shape[1], 90, 20, 22)[np.clip(((PH-y)*PXM).astype(int), 0, X.shape[0]-1), np.clip(((x+PW/2)*PXM).astype(int), 0, X.shape[1]-1)] > .54); d = Mat('dandelion', Base_Color=lin('#ffc414'), Roughness=.8).m; scatter([rock(2, 97, .3, (1, 1, .5))], list(zip(x[ok], y[ok], np.full(ok.sum(), .27))), np.full(ok.sum(), .075), d, 3, 'dandelion')
def mower():
    red = Mat('red', Base_Color=lin('#b3201a'), Roughness=.32, Coat_Weight=.6).m; blk = Mat('blk', Base_Color=lin('#1c1c1f'), Roughness=.55).m; gr = Mat('gr', Base_Color=lin('#8b8e94'), Metallic=1., Roughness=.35).m; a = np.linspace(0, 2*PI, 72, False); se = lambda rx, ry, p: np.stack([rx*np.sign(np.cos(a))*np.abs(np.cos(a))**p, ry*np.sign(np.sin(a))*np.abs(np.sin(a))**p], 1)
    def shell(prof, m, c=(0, 0)): V = [np.column_stack([se(rx, ry, p)+c, np.full(72, z)]) for rx, ry, p, z in prof]; V.append(np.column_stack([np.zeros((72, 2))+c, np.full(72, prof[-1][3])])); mesh('s', np.concatenate(V), grid(len(V), 72, True), m)
    shell([(.27, .36, .62, .05), (.275, .365, .62, .14), (.262, .35, .62, .19), (.20, .27, .7, .215)], red); shell([(.135, .15, .8, .2), (.14, .155, .8, .33), (.115, .13, .85, .37)], blk, (0, .03)); shell([(.075, .075, 1, .37), (.07, .07, 1, .40)], gr, (0, .03)); shell([(.05, .035, .8, .30), (.05, .035, .8, .42)], red, (.10, -.10))
    for x in (-.30, .30):
        for y in (-.27, .27): o = lathe('w', [(0, .032), (.05, .034), (.085, .030), (.095, .015), (.095, -.015), (.085, -.03), (0, -.032)], blk, 32); o.rotation_euler = (0, PI/2, 0); o.location = (x, y, .095); h = lathe('h', [(0, .036), (.04, .036), (.045, .030)], gr, 24); h.rotation_euler = (0, PI/2 if x > 0 else -PI/2, 0); h.location = (x, y, .095)
    tube('b', [(-.20, -.30, .20), (-.215, -.52, .45), (-.215, -.86, .82), (-.17, -.93, .90), (0, -.945, .92), (.17, -.93, .90), (.215, -.86, .82), (.215, -.52, .45), (.20, -.30, .20)], .015, blk, 16); tube('g', [(-.17, -.93, .905), (0, -.947, .925), (.17, -.93, .905)], .021, red, 16)
if __name__ == '__main__':
    k, sc, spp = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); reset(); cam = lambda w, h, ac, cx, cy: camera((cx, cy, 30), (cx, cy, 0), 50, w, h, ortho=ac, roll=(0, 0, 0)); a = False
    if k == 'mower': light(False); g = Mat('g'); o = mesh('g', [(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [(0, 1, 2, 3)], g.m); o.is_shadow_catcher = True; mower(); cam(260, 420, .92, .06, -.29); a = True
    else:
        w = k[0] in 'sc'; light(w); roofs(w); shrubs(w); cam(1000, 900, PW, 0, PH/2)
        if w: sheet(*snow(0 if k == 's' else int(k[1])))
        else: grow(int(k[1]), k[0] == 'm')
    render(f'{OUT}/plot-{k}.exr', spp, sc, a, .05 if sc < .6 else .025)
