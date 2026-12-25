"""Hair, made strand by strand. One unit is one centimetre, so a lock is about 25 long and each hair is about 0.08 mm thick, like the real thing."""
import numpy as np, bpy, math
TAU = 2 * math.pi
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

def spline(pts, m=600):
    """smooth curve through the points, evenly spaced along its length"""
    p = np.asarray(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]; t = np.linspace(0, 1, 80, endpoint=False)[:, None]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    q = np.vstack(out + [p[-2:-1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; u = np.linspace(0, s[-1], m)
    return np.stack([np.interp(u, s, q[:, k]) for k in range(3)], 1), s[-1]

def soften(g, k0, r=58):
    """rounds off the joins in the curve after the first k0 points, so loose hairs far from the middle never get corners"""
    w = np.hanning(2 * r + 1); w /= w.sum(); p = np.vstack([2 * g[0] - g[r:0:-1], g, 2 * g[-1] - g[-2:-r - 2:-1]]); q = np.stack([np.convolve(p[:, k], w, 'valid') for k in range(3)], 1); q = np.stack([np.convolve(np.r_[np.full(r, q[0, k]) + np.arange(-r, 0) * (q[1, k] - q[0, k]), q[:, k], np.full(r, q[-1, k]) + np.arange(1, r + 1) * (q[-1, k] - q[-2, k])], w, 'valid') for k in range(3)], 1)
    b = ss(k0, k0 + 2 * r, np.arange(len(g)))[:, None] if k0 else 1; return g * (1 - b) + q * b

def frame(g, d=None, k=0):
    """d and k: for the first k points, where the hair folds back over the ring, sideways is fixed square to d"""
    T = np.gradient(g, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.cross([0, 0, 1.], T)
    if k: N[:k] = np.cross([0, 0, 1.], [*d, 0.])
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    return T, N, np.cross(T, N)

def wob(rng, n, t, f, k=3):
    """n smooth random wiggles over t, about -1 to 1"""
    F = rng.uniform(.5, 1.5, (n, k, 1)) * f * np.arange(1, k + 1)[None, :, None]; P = rng.uniform(0, TAU, (n, k, 1)); A = rng.uniform(.5, 1, (n, k, 1)) / np.arange(1, k + 1)[None, :, None]
    return (A * np.sin(TAU * F * t[None, None] + P)).sum(1) / 1.2

def lock(guide, n=9000, K=70, width=1.9, thick=.55, root=.42, open_at=.16, tip=.5, taper=.22, ribbons=8, clumps=16, spread=1., twist=0., wave=0., wavef=3., phase=0., stray=.035, blunt=.0, lift=0., curl=0., curlf=9., seed=1, floor=True, rootz=.45, neck=None, d=None):
    rng = np.random.default_rng(seed); G, L = spline(guide); G = soften(G, int(neck[-1][0] / L * len(G) * .8) if neck else 0) if len(guide) < 40 else G; T, N, B = frame(G, d, int(neck[-1][0] / L * len(G) * .8) if neck else 0); t = np.linspace(0, 1, K) if not neck else np.r_[np.linspace(0, neck[-1][0] / L, K // 4, endpoint=False), np.linspace(neck[-1][0] / L, 1, K - K // 4)]; gi = t * (len(G) - 1); at = lambda A: np.stack([np.interp(gi, np.arange(len(G)), A[:, k]) for k in range(3)], 1)
    g, Nn, Bb = at(G), at(N), at(B)
    rid = rng.integers(0, ribbons, n); cid = rid * clumps + rng.integers(0, clumps, n)
    ang = rng.uniform(0, TAU, ribbons); rad = np.sqrt(rng.uniform(0, 1, ribbons)); ru0 = np.linspace(-.78, .78, ribbons)[rng.permutation(ribbons)]; rv0 = np.sin(ang) * rad * .7
    grow = ss(neck[-1][0] / L, neck[-1][0] / L + .4, t) if neck else ss(0, .5, t)
    ru = ru0[:, None] + .30 * spread * grow * wob(rng, ribbons, t, 1.0); rv = rv0[:, None] + .55 * spread * grow * wob(rng, ribbons, t, 1.1)
    cu0 = rng.normal(0, .155, ribbons * clumps); cv0 = rng.normal(0, .34, ribbons * clumps)
    cu = cu0[:, None] * (1 + .35 * wob(rng, ribbons * clumps, t, 1.2)) + .085 * spread * grow * wob(rng, ribbons * clumps, t, 1.8); cv = cv0[:, None] * (1 + .5 * wob(rng, ribbons * clumps, t, 1.5))
    pinch = 1 - .55 * ss(.5, 1, t)                                                  # hairs in a clump gather toward the tip
    su = rng.normal(0, .050, n)[:, None] * pinch + .012 * grow * wob(rng, n, t, 2.6, 2); sv = rng.normal(0, .16, n)[:, None] * pinch + .03 * wob(rng, n, t, 2.2, 2)
    a = ru[rid] + cu[cid] + su; b = rv[rid] + cv[cid] + sv
    odd = rng.random(n) < stray; a[odd] += (rng.normal(0, .5, odd.sum())[:, None] * grow + .28 * grow * wob(rng, odd.sum(), t, 1.4)); b[odd] += np.abs(rng.normal(0, .9, odd.sum()))[:, None] * grow
    op = ss(0, open_at, t); W = root + (width - root) * op; H = rootz + (thick - rootz) * op; end = 1 - (1 - tip) * ss(1 - taper * 2.2, 1, t); W = W * end; H = H * (1 - .4 * ss(.7, 1, t))
    if neck:      # (cm along, half width, half height): the loop over the ring and the squeeze in the band, before the lock opens
        nk = np.array(neck, float); s0 = nk[-1, 0]; sc = t * L; o2 = ss(s0, s0 + open_at * L, sc); W = np.where(sc < s0, np.interp(sc, nk[:, 0], nk[:, 1]), nk[-1, 1] + (width - nk[-1, 1]) * o2) * end; H = np.where(sc < s0, np.interp(sc, nk[:, 0], nk[:, 2]), nk[-1, 2] + (thick - nk[-1, 2]) * o2) * (1 - .4 * ss(.7, 1, t)); op = o2
    # at the band every hair sits inside a round-cornered bundle
    r0 = np.sqrt(a**2 + b**2) + 1e-6; squeeze = np.minimum(1, 1 / r0); q = 1 - op; a = a * (q * squeeze + 1 - q); b = b * (q * squeeze + 1 - q)
    th = twist * np.sin(TAU * (wavef * t + phase)) * grow if wave else twist * t
    x, y = a * W, b * H; X, Y = x * np.cos(th) - y * np.sin(th), x * np.sin(th) + y * np.cos(th)
    if wave: X = X + wave * grow * np.sin(TAU * (wavef * t + phase)); Y = Y + wave * .35 * grow * (1 + np.cos(TAU * (wavef * t + phase) * 1.0))
    if curl:
        ph = rng.uniform(0, TAU, ribbons)[rid][:, None] + rng.normal(0, .22, ribbons * clumps)[cid][:, None]; c = curl * op * (1 - .25 * t); X = X + c * np.cos(TAU * curlf * t + ph); Y = Y + c * np.sin(TAU * curlf * t + ph) + c
    # on the inside of a bend, hairs pack together instead of crossing over each other
    bendG = (np.gradient(T, axis=0) * N).sum(1) * (len(G) - 1) / L; bendG = np.convolve(np.pad(bendG, 20, 'edge'), np.ones(41) / 41, 'valid'); q0 = np.interp(gi, np.arange(len(G)), bendG); q0 = np.where(np.arange(K) < K // 4, 0, q0) if neck else q0; Rb = 1 / np.maximum(np.abs(q0), 1e-3); sg = np.sign(q0); Xi = X * sg; lo, hi = .30 * Rb, .45 * Rb; X = np.where(Xi > lo, sg * (lo + hi * np.tanh((Xi - lo) / hi)), X)
    P = g[None] + X[..., None] * Nn[None] + (Y + H + lift)[..., None] * Bb[None]
    if floor: z = P[..., 2]; P[..., 2] = np.where(z < .25, .25 * np.exp((z - .25) / .25), z) * .98 + .012
    # hairs are not all the same length
    ln = 1 - np.abs(rng.normal(0, .012 if blunt else .085, n)) - (0 if blunt else .0); ln = np.clip(ln, .45, 1); u = np.interp((t[None] * ln[:, None]).ravel(), t, np.arange(K)).reshape(n, K); i = np.minimum(u.astype(int), K - 2); f = (u - i)[..., None]; r = np.arange(n)[:, None]
    P = P[r, i] * (1 - f) + P[r, i + 1] * f
    return dict(P=P.astype(np.float32), c=cid, r=rid, clumprand=rng.random(ribbons * clumps)[cid].astype(np.float32), rnd=rng.random(n).astype(np.float32), L=L, t=(t[None] * ln[:, None]).astype(np.float32))

def curves(name, h, mat, rad=.0042):
    """the numbers above, as Blender hair"""
    n, K, _ = h['P'].shape; c = bpy.data.hair_curves.new(name); c.add_curves([K] * n); c.attributes['position'].data.foreach_set('vector', h['P'].ravel())
    R = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT'); prof = 1 - .65 * ss(.8, 1, np.linspace(0, 1, K)); R.data.foreach_set('value', (np.tile(prof, n) * np.repeat(.75 + .5 * h['rnd'], K) * rad).astype(np.float32))
    for k, v, d in (('clump', h['clumprand'], 'CURVE'), ('hrand', h['rnd'], 'CURVE'), ('along', h['t'].ravel(), 'POINT')): q = c.attributes.new(k, 'FLOAT', d); q.data.foreach_set('value', v)
    o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o); c.materials.append(mat); return o

def lin(h):
    h = h.lstrip('#'); v = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]); return tuple(np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055)**2.4)) + (1,)

def hairmat(name, root, tip=None, rough=.24, radial=.38, vary=.30, streak=None, fade=(.25, .7), coat=.0):
    """root and tip are the colour of the lock as you'd see it; streak adds foiled pieces"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; l = nt.links.new; out = N('ShaderNodeOutputMaterial'); b = N('ShaderNodeBsdfHairPrincipled'); l(b.outputs[0], out.inputs[0])
    b.inputs['Roughness'].default_value = rough; b.inputs['Radial Roughness'].default_value = radial; b.inputs['Coat'].default_value = coat; b.inputs['Offset'].default_value = math.radians(2.5); b.inputs['Random Roughness'].default_value = .15
    at = lambda k: (lambda n: (setattr(n, 'attribute_name', k), n)[1])(N('ShaderNodeAttribute')).outputs['Fac']
    def mix(f, a, c):
        n = N('ShaderNodeMix'); n.data_type = 'RGBA'; (l(f, n.inputs[0]) if not isinstance(f, float) else setattr(n.inputs[0], 'default_value', f))
        for s, v in ((n.inputs[6], a), (n.inputs[7], c)): (l(v, s) if hasattr(v, 'links') else setattr(s, 'default_value', v))
        return n.outputs[2]
    col = lin(root)
    if tip: r = N('ShaderNodeMapRange'); l(at('along'), r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value = fade; col = mix(r.outputs[0], lin(root), lin(tip))
    if streak: r = N('ShaderNodeMapRange'); l(at('clump'), r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value = .60, .64; col = mix(r.outputs[0], col, lin(streak))
    hsv = N('ShaderNodeHueSaturation'); (l(col, hsv.inputs['Color']) if hasattr(col, 'links') else setattr(hsv.inputs['Color'], 'default_value', col))
    a = N('ShaderNodeMath'); a.operation = 'ADD'; l(at('clump'), a.inputs[0]); l(at('hrand'), a.inputs[1]); r = N('ShaderNodeMapRange'); l(a.outputs[0], r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value = 0, 2; r.inputs[3].default_value, r.inputs[4].default_value = 1 - vary, 1 + vary; l(r.outputs[0], hsv.inputs['Value'])
    l(hsv.outputs[0], b.inputs['Color']); return m
