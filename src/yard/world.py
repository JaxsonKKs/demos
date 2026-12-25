"""Everything round the shovel: deep snow with a path cut through it, long grass with a strip mown through it, the street behind."""
from kit import *

def haze(m, out, far=150., tint='#f0d9c8', most=.93):
    """distance fades into the morning"""
    d = m.n('ShaderNodeCameraData').outputs['View Distance']; f = m.math('MULTIPLY', m.math('SUBTRACT', 1., m.math('POWER', 2.718, m.math('DIVIDE', d, -far))), most); e = m.n('ShaderNodeEmission', Color=lin(tint), Strength=.95); x = m.n('ShaderNodeMixShader'); m.l(f, x.inputs[0]); m.l(out, x.inputs[1]); m.l(e, x.inputs[2]); m.t.links.new(x.outputs[0], m.o.inputs['Surface'])

def snow_mat(name='snow', disp=True, hz=None, tint='#f0d9c8', fine=1., soft=1.):
    """uv.x runs along the cut in metres, uv.y: 0-1 up the wall, 1-2 over the rim, then the top"""
    m = Mat(name, Base_Color=(.945, .965, .985, 1), Roughness=.62, Subsurface_Weight=1., Subsurface_Scale=.0026, Specular_IOR_Level=.35); m.b.inputs['Subsurface Radius'].default_value = (1., .92, .86); p = m.geo()
    spark = m.n('ShaderNodeTexVoronoi', Scale=900); m.l(p, spark.inputs['Vector']); gl = m.n('ShaderNodeVectorMath', operation='SUBTRACT'); m.l(spark.outputs['Color'], gl.inputs[0]); gl.inputs[1].default_value = (.5, .5, .5); sc = m.n('ShaderNodeVectorMath', operation='SCALE'); sc.inputs['Scale'].default_value = 1.5; m.l(gl, sc.inputs[0]); ad = m.n('ShaderNodeVectorMath', operation='ADD'); m.l(sc, ad.inputs[0]); m.l(m.geo('Normal'), ad.inputs[1]); nn = m.n('ShaderNodeVectorMath', operation='NORMALIZE'); m.l(ad, nn.inputs[0]); m.l(nn.outputs[0], m.b.inputs['Coat Normal']); m.set(Coat_Weight=.11, Coat_Roughness=.16, Coat_IOR=1.31)
    grain = m.noise(p, 420, 3, .6); g2 = m.noise(p, 95, 5, .62)
    crust = m.math('ADD', m.math('MULTIPLY', m.noise(p, 210, 6, .74), 1.), m.math('MULTIPLY', m.noise(p, 640, 3, .7), .35)); lump_ = m.noise(p, 60, 7, .72); m.l(m.bump(m.math('ADD', crust, m.math('MULTIPLY', lump_, 0. if disp else 3.2)), .0006 if disp else .0034*soft, 1.), 'Normal')
    if disp:
        uv = m.n('ShaderNodeSeparateXYZ'); m.l(m.co('UV'), uv.inputs[0]); t, s = uv.outputs['X'], uv.outputs['Y']; q = m.n('ShaderNodeSeparateXYZ'); m.l(p, q.inputs[0]); z = q.outputs['Z']; S = lambda x: m.math('SUBTRACT', x, .5)
        wall = m.ramp(m.math('DIVIDE', s, 3.), (0., 1.), (.40, 1.), (.62, 0.)); rim = m.ramp(m.math('DIVIDE', s, 3.), (.22, 0.), (.40, 1.), (.52, 1.), (.72, 0.)); top = m.math('SUBTRACT', 1., wall)
        w_ = m.math('ADD', m.math('DIVIDE', t, .36), m.math('MULTIPLY', m.noise(p, 1.7, 2), .7)); fr = m.math('FRACT', w_); fl = m.math('FLOOR', w_)                                    # each blade-width slice sits a little proud or shy
        def step(k): x = m.n('ShaderNodeTexWhiteNoise', noise_dimensions='1D'); m.l(m.math('ADD', fl, k), x.inputs['W']); return x.outputs['Value']
        e = m.ramp(fr, (.80, 0.), (1., 1.)); slab = m.math('ADD', m.math('MULTIPLY', step(0.), m.math('SUBTRACT', 1., e)), m.math('MULTIPLY', step(1.), e))
        band = m.noise(m.map(p, (3.2, 3.2, 46)), 1, 5, .6); chunk = m.noise(p, 10, 5, .62); crumb = m.noise(p, 46, 7, .70); pit = m.noise(p, 130, 4, .7); vor = m.n('ShaderNodeTexVoronoi', Scale=17, feature='SMOOTH_F1', Smoothness=.25); m.l(p, vor.inputs['Vector'])
        hw = m.math('MULTIPLY', S(slab), .026); hw = m.math('ADD', hw, m.math('MULTIPLY', S(band), .034)); hw = m.math('ADD', hw, m.math('MULTIPLY', S(chunk), .044)); hw = m.math('ADD', hw, m.math('MULTIPLY', S(crumb), .040)); hw = m.math('ADD', hw, m.math('MULTIPLY', S(pit), .017))
        hr = m.math('ADD', m.math('MULTIPLY', S(chunk), .070), m.math('MULTIPLY', m.math('SUBTRACT', .35, vor.outputs['Distance']), .055))
        ht = m.math('MULTIPLY', S(g2), .0045); h = m.math('ADD', m.math('MULTIPLY', hw, wall), m.math('MULTIPLY', ht, top)); h = m.math('ADD', h, m.math('MULTIPLY', hr, rim)); h = m.math('ADD', h, m.math('MULTIPLY', S(grain), .0022*fine))
        d = m.n('ShaderNodeDisplacement', Midlevel=0., Scale=1.); m.l(h, d.inputs['Height']); m.t.links.new(d.outputs[0], m.o.inputs['Displacement']); m.m.displacement_method = 'DISPLACEMENT'
    if hz: haze(m, m.b.outputs[0], hz, tint)
    return m.m

def dice(o, px=1.):
    s = o.modifiers.new('d', 'SUBSURF'); s.subdivision_type = 'SIMPLE'; s.levels = 0; s.render_levels = 1; s.use_adaptive_subdivision = True; s.adaptive_pixel_size = px; return o

def cut_snow(mat, half=.70, back=.42, near=-3.4, depth=.42, r=.10, far=160., lean=.035, left=None, field=None):
    """a U-shaped cut seen from its open end: left wall, back wall, right wall, and the field beyond"""
    b = []; n = []
    for y in np.linspace(near, back-r, 230): b.append((-half, y)); n.append((-1, 0))
    for a in np.linspace(0, PI/2, 16)[1:]: b.append((-half+r-r*math.cos(a), back-r+r*math.sin(a))); n.append((-math.cos(a), math.sin(a)))
    for x in np.linspace(-half+r, half-r, 90)[1:]: b.append((x, back)); n.append((0, 1))
    for a in np.linspace(0, PI/2, 16)[1:]: b.append((half-r+r*math.sin(a), back-r+r*math.cos(a))); n.append((math.sin(a), math.cos(a)))
    for y in np.linspace(back-r, near, 230)[1:]: b.append((half, y)); n.append((1, 0))
    b, n = np.array(b), np.array(n, float); t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(b, axis=0), axis=1))]); rr = .028; prof = [(-.055, -.004, 0.), (-.030, .007, .02), (-.012, .024, .06)]
    prof += [(lean*k, .05+(depth-rr-.05)*k, .1+.9*k) for k in np.linspace(0, 1, 26)]; prof += [(lean+rr*(1-math.cos(a)), depth-rr+rr*math.sin(a), 1+a/(PI/2)) for a in np.linspace(0, PI/2, 9)[1:]]
    prof += [(lean+rr+d, depth+.03*(1-math.exp(-d*2)), 2+min(d*6, 6)) for d in np.concatenate([np.linspace(.01, .5, 24), np.geomspace(.53, far, 60)])]
    P = np.array(prof); dp = np.where(b[:, 0] < 0, (left or depth)/depth, 1.); V = np.zeros((len(P), len(b), 3)); V[..., :2] = b[None]+n[None]*P[:, None, :1]; V[..., 2] = P[:, 1:2]*dp[None]; from mathutils import noise as N
    k = np.nonzero(P[:, 2] >= 2)[0]      # wind-shaped top: long soft swells and low ripples
    for i in k:
        g = float(ss(0, .5, P[i, 0]-lean-rr)); V[i, :, 2] += [g*(.10*N.noise(Vector((x*.55, y*.32, 3.1)))+.05*N.noise(Vector((x*1.6, y*.9, 9.)))+.012*N.noise(Vector((x*2.2+y, y*6.5, 1.)))) for x, y, _ in V[i]]
    cut = int(np.searchsorted(P[:, 0], .34+lean)); split = max(cut, k[0]+3); uv = np.stack([np.repeat(t[None], len(P), 0), np.repeat(P[:, 2:3], len(b), 1)], -1); n_ = len(b); a = mesh('cut', V[:split+1].reshape(-1, 3), grid(split+1, n_), mat, uv[:split+1].reshape(-1, 2)); f = mesh('field', V[split:].reshape(-1, 3), grid(len(P)-split, n_), field or mat, uv[split:].reshape(-1, 2)); return a, f

def concrete_mat(dust=1., joint=1.2, off=0., edge=.70):
    m = Mat('concrete', Specular_IOR_Level=.45); p = m.geo(); q = m.n('ShaderNodeSeparateXYZ'); m.l(p, q.inputs[0]); a = m.noise(p, 3.2, 6, .62); f = m.noise(p, 140, 5, .7); peb = m.noise(p, 38, 3, .5); c = m.ramp(a, (.30, '#4b4a4c'), (.52, '#6b6968'), (.72, '#858280')); c = m.mix(m.ramp(f, (.42, .0), (.72, .45)), c, '#a5a19c'); c = m.mix(m.ramp(peb, (.60, 0.), (.70, .5)), c, '#3a393b')
    jy = m.math('ABSOLUTE', m.math('SUBTRACT', m.math('FRACT', m.math('ADD', m.math('DIVIDE', q.outputs['Y'], joint), off)), .5)); jo = m.ramp(m.math('MULTIPLY', jy, joint*10), (0.005*10, 1.), (0.011*10, 0.)); c = m.mix(jo, c, '#262527')
    # powder the blade leaves behind: streaks along the push, more by the walls
    st = m.noise(m.map(p, (34, 1.3, 1)), 1, 6, .68); sp = m.noise(p, 26, 7, .74); ex = m.math('ABSOLUTE', q.outputs['X']); wal = m.ramp(ex, (edge-.17, 0.), (edge, .30)); k = m.math('ADD', m.math('MULTIPLY', st, .62), m.math('MULTIPLY', sp, .52)); k = m.math('ADD', k, wal); k = m.math('ADD', k, m.math('MULTIPLY', jo, .08)); d = m.ramp(k, (.655-.02*dust, 0.), (.745-.02*dust, .9*min(dust, 1)))
    m.l(m.mix(d, c, '#eef1f6'), 'Base Color'); m.l(m.mix(d, m.ramp(a, (.3, .36), (.6, .62)), (.8, .8, .8, 1)), 'Roughness'); m.set(Subsurface_Scale=.004); h = m.math('ADD', m.math('MULTIPLY', f, .22), m.math('MULTIPLY', d, 1.1)); br = m.noise(m.map(p, (5, 170, 1)), 1, 2); h = m.math('ADD', h, m.math('MULTIPLY', br, .20)); h = m.math('SUBTRACT', h, m.math('MULTIPLY', jo, 2.5)); m.l(m.bump(h, .0032, .9), 'Normal'); return m.m

def house(x, y, w=11., d=8., h=2.7, yaw=0., pitch=.42, wall='#b9aa9a', snowy=True, hz=150., tint='#f0d9c8', lit=2., roof='#4a4644'):
    W_ = Mat('wall', Base_Color=lin(wall), Roughness=.8); haze(W_, W_.b.outputs[0], hz, tint); R_ = Mat('roof', Base_Color=(.88, .91, .95, 1) if snowy else lin(roof), Roughness=.8); haze(R_, R_.b.outputs[0], hz, tint); G_ = Mat('lit'); G_.set(Emission_Color=lin('#ffc27a'), Emission_Strength=lit); haze(G_, G_.b.outputs[0], hz, tint); D_ = Mat('trim', Base_Color=lin('#e9e4dc')); haze(D_, D_.b.outputs[0], hz, tint)
    root = bpy.data.objects.new('house', None); bpy.context.scene.collection.objects.link(root); q = d/2*pitch; a, b = w/2, d/2; ob = []
    ob.append(mesh('w', [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, -b, h), (a, -b, h), (a, b, h), (-a, b, h), (-a, 0, h+q), (a, 0, h+q)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 4, 8, 7), (5, 6, 9, 9)][:4], W_.m, smooth=False)); ob.append(mesh('g', [(-a, -b, h), (-a, 0, h+q), (-a, b, h), (a, -b, h), (a, 0, h+q), (a, b, h)], [(0, 1, 2), (3, 5, 4)], W_.m, smooth=False))
    o = .5; th = .32 if snowy else .14; z0 = h-o*pitch
    for s in (-1, 1): ob.append(mesh('r', [(-a-o, s*(b+o), z0), (a+o, s*(b+o), z0), (a+o, 0, h+q), (-a-o, 0, h+q), (-a-o, s*(b+o), z0+th), (a+o, s*(b+o), z0+th), (a+o, 0, h+q+th), (-a-o, 0, h+q+th)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (0, 3, 7, 4)], R_.m, smooth=False))
    for cx, ww, zz, hh, mt in ((-a*.55, 1.9, .95, 1.15, G_), (a*.1, 1., 0, 2.1, D_), (a*.6, 2.3, .95, 1.15, G_)): ob.append(mesh('win', [(cx-ww/2, -b-.03, zz), (cx+ww/2, -b-.03, zz), (cx+ww/2, -b-.03, zz+hh), (cx-ww/2, -b-.03, zz+hh)], [(0, 1, 2, 3)], mt.m))
    ob.append(mesh('ch', [(sx*.4+a*.3, sy*.35+b*.4, zz) for zz in (h, h+q+1.) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], W_.m, smooth=False))
    for q_ in ob: q_.parent = root
    root.location = (x, y, 0); root.rotation_euler = (0, 0, math.radians(yaw)); return root
def spruce(x, y, h=9., seed=0, snowy=True, hz=150., tint='#f0d9c8', col='#2f4036'):
    r = np.random.default_rng(seed); m = Mat('spruce', Roughness=.9); g = m.geo('Normal'); q = m.n('ShaderNodeSeparateXYZ'); m.l(g, q.inputs[0]); n = m.noise(m.geo(), 2.4, 5, .7); f = m.ramp(m.math('ADD', q.outputs['Z'], m.math('MULTIPLY', m.math('SUBTRACT', n, .5), 1.4)), (.42, 0.), (.62, .85 if snowy else .0)); m.l(m.mix(f, col, '#e6ebf2' if snowy else '#4d6a44'), 'Base Color'); haze(m, m.b.outputs[0], hz, tint); V, F = [], []; k = 0; L = 15; sg = 26
    for i in range(L):
        z = h*(.06+.94*i/L); R = h*.21*(1-i/L)**.85*r.uniform(.88, 1.12)+.05; dz = h/L*1.9; a = np.linspace(0, 2*PI, sg, False)+r.random(); jag = R*(1+.26*r.standard_normal(sg)).clip(.45, 1.5); V += [(x, y, z+dz)]+[(x+math.cos(t)*j, y+math.sin(t)*j, z-.18*j) for t, j in zip(a, jag)]; F += [(k, k+1+j, k+1+(j+1) % sg) for j in range(sg)]; k += sg+1
    return mesh('spruce', V, F, m.m, smooth=False)

def grass_mat(name='grass', a='#2f5a14', b='#7f9a35', tip='#b9a763', root='#8f8f55', hz=None, tint='#fbe9c0', dead=.06):
    m = Mat(name); h = m.n('ShaderNodeHairInfo'); r, t = h.outputs['Random'], h.outputs['Intercept']; pt = m.noise(m.geo(), 1.1, 3); c = m.mix(m.math('ADD', m.math('MULTIPLY', r, .55), m.math('MULTIPLY', pt, .40)), a, b); c = m.mix(m.ramp(t, (.0, .85), (.28, 0.)), c, root); c = m.mix(m.ramp(t, (.62, 0.), (1., .55)), c, tip); c = m.mix(m.ramp(r, (1-dead-.01, 0.), (1-dead, .85)), c, '#b59d62')
    d = m.n('ShaderNodeBsdfDiffuse', Roughness=.4); l = m.n('ShaderNodeBsdfTranslucent'); g = m.n('ShaderNodeBsdfGlossy', Roughness=.34, Color=(.8, .85, .7, 1)); [m.l(c, q.inputs['Color']) for q in (d, l)]; x = m.n('ShaderNodeMixShader'); x.inputs[0].default_value = .42; y = m.n('ShaderNodeMixShader'); y.inputs[0].default_value = .07; m.l(d, x.inputs[1]); m.l(l, x.inputs[2]); m.l(x, y.inputs[1]); m.l(g, y.inputs[2])
    if hz: haze(m, y.outputs[0], hz, tint)
    else: m.t.links.new(y.outputs[0], m.o.inputs['Surface'])
    return m.m
def blades(name, P, H, R, lean, mat, k=6, seed=0, droop=.5):
    """one curve per blade of grass. P (n, 3) roots, H heights, R radii, lean (n, 2) how far the tip travels"""
    n = len(P); t = np.linspace(0, 1, k)[None]; r = np.random.default_rng(seed); w = r.normal(0, .035, (n, 2))*H[:, None]; X = np.zeros((n, k, 3), np.float32); b = t**2.2
    for i in (0, 1): X[..., i] = P[:, i:i+1]+lean[:, i:i+1]*b+w[:, i:i+1]*np.sin(t*PI)
    q = np.linalg.norm(lean, axis=1)/np.maximum(H, 1e-4); X[..., 2] = P[:, 2:3]+H[:, None]*(t-droop*np.clip(q, 0, 1.2)[:, None]*t**3*.6); cu = bpy.data.hair_curves.new(name); cu.add_curves([k]*n); cu.points.foreach_set('position', X.reshape(-1)); cu.points.foreach_set('radius', (R[:, None]*np.clip(1.05-t**2.6, .12, 1)).astype(np.float32).reshape(-1)); cu.materials.append(mat); o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); return o
def soil(col='#33401c', size=140., z=0., hz=None, tint='#fbe9c0', far='#6f8a3c'):
    m = Mat('soil', Roughness=1.); n = m.noise(m.geo(), 30, 6, .7); m.l(m.mix(m.ramp(n, (.3, 0.), (.7, 1.)), col, far), 'Base Color')
    if hz: haze(m, m.b.outputs[0], hz, tint)
    return mesh('soil', [(-size, -8, z), (size, -8, z), (size, size, z), (-size, size, z)], [(0, 1, 2, 3)], m.m)
def meadow(half, back, near=-1.9, seed=1, tint='#fbe9c0', q=1., tall=.40):
    """grass nobody has cut since spring, and one strip that somebody has"""
    r = np.random.default_rng(seed); soil(hz=60., tint=tint); mt = grass_mat('tall', '#2a5c12', '#74a02e', '#b7ab62', hz=90., tint=tint); P = []; H = []; R = []
    def ring(n, x0, x1, y0, y1, rad, hs):
        x = r.uniform(x0, x1, n); y = r.uniform(y0, y1, n); vis = np.abs(x) < (y+2.45)*.62+.5; out = (np.abs(x) > half) | (y > back); k = vis & out; x, y = x[k], y[k]; P.append(np.stack([x, y, x*0], 1)); H.append(r.normal(tall, tall*.17, len(x)).clip(tall*.3, tall*1.5)*hs); R.append(rad*r.uniform(.7, 1.4, len(x)))
    ring(int(64000*q), -2.4, 2.4, near, 2.0, .0015, 1.); ring(int(70000*q), -7, 7, 1.6, 8, .0034, .98); ring(int(60000*q), -22, 22, 7, 30, .010, .95); ring(int(30000*q), -50, 50, 26, 66, .035, .9)
    P, H, R = np.concatenate(P), np.concatenate(H), np.concatenate(R); th = r.uniform(0, 2*PI, len(P)); mg = H*np.abs(r.normal(.18, .16, len(P))); L = np.stack([np.cos(th)*mg+H*.10, np.sin(th)*mg], 1); e = np.minimum(np.abs(np.abs(P[:, 0])-half), np.where(P[:, 1] > back, 9, 9)); L[:, 0] -= np.sign(P[:, 0])*H*.10*np.exp(-e/.08)*(P[:, 1] < back); blades('tall', P, H, R, L, mt, 7, 3)
    k = (np.random.default_rng(8).random(len(P)) < .030) & (P[:, 1] < 9); Q = P[k]; h = H[k]*1.18; st = grass_mat('seed', '#8b8a45', '#b9a868', '#d9c68d', '#7f8a45', tint=tint); n = len(Q); l2 = np.stack([r.normal(.03, .035, n), r.normal(0, .03, n)], 1); o = blades('stalk', Q, h, np.full(n, .0011), l2, st, 7, 4, .3)      # seed heads
    s_ = []; Hs = []; [s_.append(Q+np.stack([l2[:, 0]*u**2.2, l2[:, 1]*u**2.2, h*u], 1).astype(float)) or Hs.append(np.full(n, .020)) for u in np.linspace(.78, .985, 9)]; s_ = np.concatenate(s_); Hs = np.concatenate(Hs); a = r.uniform(0, 2*PI, len(s_)); blades('heads', s_, Hs, np.full(len(s_), .0019), np.stack([np.cos(a), np.sin(a)], 1)*.007, st, 4, 5)
    sm = grass_mat('mown', '#2b5a12', '#6f9a2c', '#8fa948', '#7c8a45', dead=.03); n = int(130000*q); x = r.uniform(-half-.03, half+.03, n); y = near+(back+.05-near)*r.random(n)**1.0; hh = r.normal(.036, .006, n).clip(.015, .06); a = r.uniform(0, 2*PI, n); lf = np.stack([np.cos(a)*.010, np.sin(a)*.010+.016*np.where(np.floor((x+half)/(half)) % 2 == 0, 1, -1)], 1); blades('mown', np.stack([x, y, x*0], 1), hh, r.uniform(.0008, .0016, n), lf, sm, 4, 6)
    n = 900; x = r.normal(0, half*.6, n).clip(-half, half); y = r.uniform(near, back, n); a = r.uniform(0, 2*PI, n); blades('cut', np.stack([x, y, np.full(n, .034)], 1), np.full(n, .010), np.full(n, .0013), np.stack([np.cos(a), np.sin(a)], 1)*r.uniform(.02, .06, n)[:, None], grass_mat('clip', '#6f8a35', '#a9ad5c', '#c1b371', '#8f9a4c'), 4, 7, .2)
