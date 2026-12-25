"""The pass of a restaurant kitchen, built from code: steel ticket rail, paper tickets, brass bell, marbles.
   One unit is 10 cm. The dining room side is -Y, up is +Z. No downloads, no stock models."""
import bpy, bmesh, math, os, random, numpy as np
from mathutils import Vector, Matrix, noise as mnoise
HERE = os.path.dirname(os.path.abspath(__file__)); FONT = os.path.join(HERE, 'fonts', 'steel.ttf')

# ---------------------------------------------------------------- mesh helpers
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mesh(name, V, F, mat=None, auto=35):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], F); me.update(); o = link(bpy.data.objects.new(name, me))
    if mat: me.materials.append(mat)
    if auto is not None: shade(o, auto)
    return o
def shade(o, deg=35, fix=False):
    me = o.data; bm = bmesh.new(); bm.from_mesh(me)
    if fix: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    a = math.radians(deg)
    for e in bm.edges: e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > a)
    for f in bm.faces: f.smooth = True
    bm.to_mesh(me); bm.free()
def box(name, x, y, z, mat, bev=.01, seg=3):
    """box from (x0,x1) (y0,y1) (z0,z1)"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); S = [b - a for a, b in (x, y, z)]
    bmesh.ops.scale(bm, vec=S, verts=bm.verts); bmesh.ops.translate(bm, vec=[(a + b)/2 for a, b in (x, y, z)], verts=bm.verts)
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=seg, profile=.5, affect='EDGES')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat); o = link(bpy.data.objects.new(name, me)); shade(o, 40); return o
def lathe(name, prof, mat, at=(0, 0, 0), seg=160, auto=30, closed=False):
    """prof = [(radius, z)...] spun round Z"""
    n = len(prof); V = [(r*math.cos(2*math.pi*s/seg), r*math.sin(2*math.pi*s/seg), z) for s in range(seg) for r, z in prof]
    F = [(s*n + i, (s+1) % seg*n + i, (s+1) % seg*n + (i+1) % n, s*n + (i+1) % n) for s in range(seg) for i in range(n if closed else n - 1)]
    o = mesh(name, V, F, mat, None); shade(o, auto, True); o.location = at; return o
def rounded(P, r, n=6, closed=True):
    """round every corner of a polyline by r (a number, or one per corner)"""
    out = []; N = len(P)
    for i in range(N):
        p = Vector(P[i]); q = r[i] if isinstance(r, (list, tuple)) else r
        if not closed and i in (0, N - 1) or not q: out.append(tuple(p)); continue
        a, b = Vector(P[i-1]) - p, Vector(P[(i+1) % N]) - p; k = min(q, a.length*.49, b.length*.49); a, b = p + a.normalized()*k, p + b.normalized()*k
        for j in range(n + 1): t = j/n; out.append(tuple(a*(1-t)**2 + p*2*t*(1-t) + b*t*t))
    return out
def extrude_x(name, prof, x0, x1, mat, auto=35, caps=True):
    """prof = closed [(y, z)...] pulled along X"""
    n = len(prof); V = [(x0, y, z) for y, z in prof] + [(x1, y, z) for y, z in prof]; F = [(i, (i+1) % n, n + (i+1) % n, n + i) for i in range(n)]
    if caps: F += [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]
    o = mesh(name, V, F, mat, None); shade(o, auto, True); return o
def tube(name, pts, r, mat, cyclic=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 6; cu.use_fill_caps = True; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = cyclic
    for a, b in zip(sp.points, pts): a.co = (*b, 1)
    o = link(bpy.data.objects.new(name, cu)); cu.materials.append(mat)
    for s in cu.splines: s.use_smooth = True
    return o

# ---------------------------------------------------------------- materials
def lin(h): h = h.lstrip('#'); f = lambda c: c/12.92 if c <= .04045 else ((c + .055)/1.055)**2.4; return tuple(f(int(h[i:i+2], 16)/255) for i in (0, 2, 4))
class M:
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.b = next(n for n in s.t.nodes if n.type == 'BSDF_PRINCIPLED'); s._co = None
    def n(s, k, **p):
        x = s.t.nodes.new('ShaderNode' + k)
        for a, v in p.items():
            if a[0] == '_': x.inputs[a[1:].replace('_', ' ')].default_value = v
            else: setattr(x, a, v)
        return x
    def l(s, a, b): s.t.links.new(a, b)
    def set(s, **p):
        for a, v in p.items():
            i = s.b.inputs[a.replace('_', ' ')]
            if hasattr(v, 'is_output'): s.l(v, i)
            else: i.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and i.type == 'RGBA' else v
        return s
    def co(s, scale=(1, 1, 1), rot=(0, 0, 0), kind='Object'):
        c = s.n('TexCoord'); m = s.n('Mapping'); m.inputs['Scale'].default_value = scale; m.inputs['Rotation'].default_value = rot; s.l(c.outputs[kind], m.inputs[0]); return m.outputs[0]
    def noise(s, scale=(1, 1, 1), detail=4, rough=.55, rot=(0, 0, 0)): x = s.n('TexNoise', _Scale=1., _Detail=float(detail), _Roughness=rough); s.l(s.co(scale, rot), x.inputs['Vector']); return x.outputs[0]
    def ramp(s, f, *st):
        r = s.n('ValToRGB'); e = r.color_ramp.elements
        while len(e) < len(st): e.new(.5)
        for x, (p, c) in zip(e, st): x.position = p; x.color = (c, c, c, 1) if isinstance(c, (int, float)) else (*c, 1)
        s.l(f, r.inputs[0]); return r.outputs[0]
    def rng(s, f, a, b, c, d): r = s.n('MapRange'); s.l(f, r.inputs[0]); [setattr(r.inputs[i+1], 'default_value', v) for i, v in enumerate((a, b, c, d))]; return r.outputs[0]
    def vec(s, v): x = s.n('CombineXYZ'); [setattr(x.inputs[i], 'default_value', float(v[i])) for i in range(3)]; return x.outputs[0]
    def math(s, op, a, b=0.):
        x = s.n('Math', operation=op)
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: s.l(v, x.inputs[i])
        return x.outputs[0]
    def mix(s, f, a, b):
        x = s.n('Mix', data_type='RGBA')
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            elif isinstance(v, tuple): x.inputs[i].default_value = (*v, 1)
            else: s.l(v, x.inputs[i])
        return x.outputs[2]
    def bump(s, h, k=.2, d=.01, prev=None):
        b = s.n('Bump', _Strength=k, _Distance=d); s.l(h, b.inputs['Height'])
        if prev: s.l(prev, b.inputs['Normal'])
        return b.outputs[0]
def steel(name='steel', tone=.62, rough=.27, grain=1., axis='x', wear=1.):
    """satin stainless: brushed one way, wiped down with a greasy cloth every night for years"""
    s = M(name); long, fine = 1.1, 130; sc = lambda k, q=1: {'x': (long*q, fine*k, fine*k), 'z': (fine*k, fine*k, long*q)}[axis]
    a, b = s.noise(sc(1), 5, .7), s.noise(sc(.22, .6), 3, .6); brush = s.math('ADD', s.math('MULTIPLY', a, .65), s.math('MULTIPLY', b, .35))
    smear = s.noise((.9, 1.3, 1.9), 5, .62, (0, .5, .3)); wipe = s.noise({'x': (.35, 6, 6), 'z': (6, 6, .35)}[axis], 4, .6, (0, .12, 0))
    spots = s.ramp(s.noise((9, 9, 9), 2, .4), (.70, 0.), (.76, 1.))
    sv = s.n('TexVoronoi', feature='DISTANCE_TO_EDGE', _Scale=1.); s.l(s.co({'x': (.25, 7, 7), 'z': (7, 7, .25)}[axis], (.4, .23, .1)), sv.inputs['Vector']); scr = s.ramp(sv.outputs[0], (0., 1.), (.006, 0.))
    r = s.math('ADD', s.rng(brush, .3, .7, rough - .05, rough + .09), s.rng(smear, .35, .72, -.02, .07*wear)); r = s.math('ADD', r, s.math('MULTIPLY', spots, .06*wear)); r = s.math('ADD', r, s.math('MULTIPLY', s.ramp(wipe, (.5, 0.), (.72, 1.)), .05*wear))
    c = s.mix(s.rng(brush, .3, .7, 0., 1.), (tone*.90,)*3, (tone*1.05, tone*1.055, tone*1.06)); c = s.mix(s.math('MULTIPLY', scr, .25*wear), c, (tone*1.35,)*3)
    c = s.mix(s.math('MULTIPLY', s.ramp(smear, (.52, 0.), (.8, 1.)), .09*wear), c, (tone*.78, tone*.75, tone*.70))
    s.set(Metallic=1., Base_Color=c, Roughness=r, Anisotropic=.55, Tangent=s.vec((1, 0, 0) if axis == 'x' else (0, 0, 1)), Normal=s.bump(brush, .10*grain, .004, s.bump(s.noise((.8, .8, .8), 2), .10, .02))); return s.m
def brass(name='brass'):
    """polished, then handled ten thousand times: brown in the corners, bright where hands go"""
    s = M(name); ao = s.n('AmbientOcclusion', samples=8, only_local=True, _Distance=.16); dirt = s.ramp(ao.outputs['AO'], (.35, 1.), (.9, 0.)); pat = s.noise((3.1, 3.1, 3.1), 6, .62); fine = s.noise((40, 40, 7), 4, .6)
    age = s.math('ADD', s.math('MULTIPLY', dirt, .85), s.math('MULTIPLY', s.ramp(pat, (.52, 0.), (.76, 1.)), .30))
    c = s.mix(age, (.83, .56, .20), (.24, .125, .045)); s.set(Metallic=1., Base_Color=c, Roughness=s.math('ADD', s.rng(pat, .3, .75, .10, .27), s.math('MULTIPLY', dirt, .2)), Normal=s.bump(fine, .05, .003, s.bump(s.noise((2.2, 2.2, 2.2), 2), .05, .015))); return s.m
def enamel(col, name='enamel'):
    s = M(name); n = s.noise((5, 5, 5), 5, .6); c = lin(col); s.set(Base_Color=s.mix(s.ramp(n, (.4, 0.), (.75, .6)), c, tuple(v*.55 for v in c)), Roughness=s.rng(n, .3, .7, .42, .58), Specular_IOR_Level=.3, Coat_Weight=.10, Coat_Roughness=.10); return s.m
def paper(img=None, tint=(.86, .855, .835), name='paper', through=.28, lift=.10):
    """kitchen printer paper. A little light comes through it."""
    s = M(name); fib = s.noise((26, 26, 26), 5, .65); c = s.mix(s.rng(fib, .3, .7, 0., 1.), tuple(v*.955 for v in tint), tint)
    if img:
        t = s.n('TexImage', image=bpy.data.images.load(img, check_existing=True), extension='CLIP'); uv = s.n('UVMap', uv_map='uv'); s.l(uv.outputs[0], t.inputs[0]); m = s.n('Mix', data_type='RGBA', blend_type='MULTIPLY'); m.inputs[0].default_value = 1.; s.l(c, m.inputs[6]); s.l(t.outputs[0], m.inputs[7]); c = m.outputs[2]
    s.set(Base_Color=c, Emission_Color=c, Emission_Strength=lift, Roughness=.62, Specular_IOR_Level=.25, Normal=s.bump(fib, .10, .004, s.bump(s.noise((1.4, 1.4, .9), 3), .22, .035)))
    tr = s.n('BsdfTranslucent'); s.l(c, tr.inputs[0]); mx = s.n('MixShader'); mx.inputs[0].default_value = through; out = next(n for n in s.t.nodes if n.type == 'OUTPUT_MATERIAL'); s.l(s.b.outputs[0], mx.inputs[1]); s.l(tr.outputs[0], mx.inputs[2]); s.l(mx.outputs[0], out.inputs[0]); return s.m
def plain(name, col, rough=.5, metal=0., **k): return M(name).set(Base_Color=lin(col) if isinstance(col, str) else col, Roughness=rough, Metallic=metal, **k).m
def glow(name, col, power):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = power; o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0], o.inputs[0]); return m

# ---------------------------------------------------------------- the rail
Z0, Z1, YF, YB = -.30, .42, -.34, 0.                   # the flat face runs from Z0 to Z1, its front is at YF, the back plate at YB
LIP = (-.128, -.475)                                   # where the bent lip ends; paper goes up behind it
TH = .028
def letters(text, cap, xc, zc, tracking=.0):
    """outlines of the name, as closed loops of (x, z), centred on xc"""
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    f = TTFont(FONT); gs, cm, hm = f.getGlyphSet(), f.getBestCmap(), f['hmtx']; k = cap/f['OS/2'].sCapHeight; loops = []; x = 0.
    kern = lambda a, b: -.10 if (a + b) in ("TT'", "T'", "V'", 'AV', 'VA', 'LT', 'AT', 'TA', 'AY', 'YA', 'LV', 'LY') else 0.
    text = text.replace('’', "'"); q = [c for c in text]
    for i, ch in enumerate(q):
        g = cm.get(ord('’' if ch == "'" else ch)) or cm.get(ord(ch)) or cm[ord(' ')]; pen = DecomposingRecordingPen(gs); gs[g].draw(pen); cur = []
        for op, a in pen.value:
            if op == 'moveTo': cur = [a[0]]
            elif op == 'lineTo': cur.append(a[0])
            elif op == 'qCurveTo':
                P = list(a); p0 = cur[-1]
                for j in range(len(P) - 1):
                    c = P[j]; e = P[j+1] if j == len(P) - 2 else ((P[j][0] + P[j+1][0])/2, (P[j][1] + P[j+1][1])/2)
                    for t in (1/6, 2/6, 3/6, 4/6, 5/6, 1): cur.append(tuple(p0[d]*(1-t)**2 + 2*c[d]*t*(1-t) + e[d]*t*t for d in (0, 1)))
                    p0 = e
            elif op == 'closePath':
                pts = [cur[0]]
                for p in cur[1:]:
                    if math.dist(p, pts[-1]) > .5: pts.append(p)
                if math.dist(pts[0], pts[-1]) < .5: pts.pop()
                loops.append([(x + p[0]*k, p[1]*k) for p in pts])
        x += hm[g][0]*k + tracking*cap + (kern(ch, q[i+1])*cap*.7 if i + 1 < len(q) else 0)
    X = [p[0] for l in loops for p in l]; w = max(X) - min(X); dx = xc - (max(X) + min(X))/2
    return [[(p[0] + dx, p[1] + zc - cap/2) for p in l] for l in loops], w
def fit(name, wmax, hmax=.50, zc=.06):
    """one line if it can be read, otherwise two"""
    name = name.upper(); L, w = letters(name, hmax, 0, zc, .03)
    fit.cap = hmax
    if w <= wmax: return L, w
    one = hmax*wmax/w; words = name.replace('|', ' ').split(' ')
    if '|' in name or (one < .30 and len(words) > 1):
        lines = name.split('|') if '|' in name else min(([' '.join(words[:i]), ' '.join(words[i:])] for i in range(1, len(words))), key=lambda p: max(map(len, p)))
        cap = min(.265, min(.265*wmax/letters(t, .265, 0, 0, .03)[1] for t in lines)); two = [letters(t, cap, 0, zc + s*(cap*.5 + .042), .03) for t, s in zip(lines, (1, -1))]
        fit.cap = cap
        if cap > one: return two[0][0] + two[1][0], max(two[0][1], two[1][1])
    fit.cap = one; return letters(name, one, 0, zc, .03)
def face_plate(x0, x1, loops, mat, back, cap=.46):
    """the flat front of the rail with the name punched through it. The edges of every letter are rolled over like pressed metal."""
    cu = bpy.data.curves.new('face', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; k = max(.38, min(1, cap/.46)); bev = .0135*k             # small letters get a finer edge and a shallower press, or they fill up with shadow
    cu.extrude = TH/2 - bev; cu.bevel_depth = bev; cu.bevel_resolution = 3
    for l in [[(x0, Z0 - .004), (x1, Z0 - .004), (x1, Z1 + .004), (x0, Z1 + .004)]] + loops:
        sp = cu.splines.new('POLY'); sp.points.add(len(l) - 1); sp.use_cyclic_u = True
        for a, b in zip(sp.points, l): a.co = (*b, 0, 1)
    o = link(bpy.data.objects.new('face', cu)); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    me.transform(Matrix.Translation((0, YF + TH/2, 0)) @ Matrix.Rotation(math.pi/2, 4, 'X')); me.materials.clear(); me.materials.append(mat); f = link(bpy.data.objects.new('face', me)); shade(f, 32)
    if loops:
        X = [p[0] for l in loops for p in l]; Z = [p[1] for l in loops for p in l]; box('infill', (min(X) - .05, max(X) + .05), (YF + TH*(1.25 if k == 1 else .30 + .70*k), YF + TH*2), (min(Z) - .04, max(Z) + .04), back, 0)
    return f
def rail(x0, x1, name='', mat=None, red=None, wmax=3.75, xc=0., screws=()):
    mat = mat or steel(); red = red or enamel('#c4200f'); loops = []
    if name: L, w = fit(name, wmax); loops = [[(p[0] + xc, p[1]) for p in l] for l in L]
    face_plate(x0, x1, loops, mat, red, fit.cap if name else .46); t = TH
    top = rounded([(YF, Z1), (YF, Z1 + .075), (YB, Z1 + .075), (YB, LIP[1] - .03), (YB - t, LIP[1] - .03), (YB - t, Z1 + .075 - t), (YF + t, Z1 + .075 - t), (YF + t, Z1)], [0, .05, .012, .008, .008, .012, .03, 0]); extrude_x('rail-top', top, x0, x1, mat)
    ly, lz = LIP; lip = rounded([(YF, Z0), (YF, Z0 - .035), (ly, lz), (ly + .004, lz + t), (YF + t, Z0 - .035 + t*.45), (YF + t, Z0)], [0, .06, .012, .012, .04, 0], 8); extrude_x('rail-lip', lip, x0, x1, mat)
    dark = plain('slot', '#2c2d2e', .5)
    for x in screws: screw((x, YF, .06), mat, dark)
def screw(p, mat, dark, r=.062):
    o = lathe('screw', [(0, .030), (r*.55, .027), (r*.9, .015), (r, 0), (r, -.01)], mat, seg=48); o.rotation_euler = (math.pi/2, 0, 0); o.location = p
    for a in (.4, .4 + math.pi/2): c = box('slot', (-r*.62, r*.62), (-.034, -.02), (-.008, .008), dark, 0); c.rotation_euler = (0, a, 0); c.location = (p[0], p[1], p[2])

# ---------------------------------------------------------------- a paper ticket
def ticket(w, h, mat, at=(0, 0, 0), curl=.30, sway=.035, seed=0, tear=.026, tilt=0., back=None, crease=0.):
    """hangs from `at` (top middle). Curls toward you at the bottom the way roll paper does."""
    nx, nz = max(60, int(w/tear)*2), 90; R = random.Random(seed); ph = R.uniform(0, 6); V, F, U = [], [], []
    for j in range(nz + 1):
        t = j/nz; z = -h*t
        for i in range(nx + 1):
            u = i/nx - .5; k = max(0, (t - .52)/.48); y = -curl*k*k*(1 + .35*u*math.sin(ph)) - sway*math.sin(t*math.pi*1.1 + ph*.2)*(1 + .5*u) + .030*w*(4*u*u)*math.sin(t*2.6)*(.3 + t)
            y += .010*mnoise.noise(Vector((u*w*1.1 + seed*7, z*.8, 3)))*min(1, t*6) - crease*math.exp(-((t - .47)/.012)**2)
            zz = z + curl*curl*.32/h*k**3 + (tear*.62*(i % 2) if j == nz else 0); V.append((u*w, y, zz)); U.append((i/nx, 1 - t))
    for j in range(nz):
        for i in range(nx): a = j*(nx+1) + i; F.append((a, a + 1, a + nx + 2, a + nx + 1))
    o = mesh('ticket', V, F, mat, None); uv = o.data.uv_layers.new(name='uv')
    for lp in o.data.loops: uv.data[lp.index].uv = U[lp.vertex_index]
    for p in o.data.polygons: p.use_smooth = True
    o.location = at; o.rotation_euler = (0, tilt, 0)
    if back: b = ticket(w, h*1.022, back, (at[0] + w*.016, at[1] + .022, at[2]), curl*.90, sway, seed, tear, tilt - .010); return o, b
    return o

# ---------------------------------------------------------------- the bell
def bell(at=(0, 0, 0), s=1., press=0., mat=None):
    """a counter bell. s=1 is 8.5 cm across. press 0..1 pushes the plunger down."""
    b = mat or brass(); st = steel('bellsteel', .55, .16, .3); e = link(bpy.data.objects.new('bell', None)); parts = []
    R = .425; H = .30; P = []                          # dome: outside, rolled rim, inside
    for i in range(41): a = math.pi/2*i/40; P.append((R*math.sin(a)**.92 if a else .034, .235 + H*math.cos(a)**.80))
    P[0] = (.034, P[0][1]); P += [(R + .012, .222), (R + .016, .208), (R + .010, .196), (R - .004, .192), (R - .018, .20)] + [((R - .022)*math.sin(math.pi/2*i/20)**.92, .235 + (H - .022)*math.cos(math.pi/2*i/20)**.80) for i in range(20, 1, -1)]
    parts.append(lathe('dome', P, b, auto=50))
    parts.append(lathe('base', rounded([(0, 0), (.47, 0), (.485, .03), (.46, .075), (.40, .10), (.34, .145), (.30, .15), (0, .15)], [0, .01, .012, .02, .03, .03, .01, 0], 6, False), b))
    parts.append(lathe('post', [(0, .15), (.05, .15), (.05, .52), (0, .52)], st))
    zt = .235 + H; parts.append(lathe('nut', rounded([(0, zt + .055), (.062, zt + .055), (.072, zt + .02), (.095, zt + .012), (.10, zt - .012), (0, zt - .012)], [0, .012, .01, .01, .006, 0], 5, False), b))
    d = -.055*press; parts.append(lathe('stem', [(0, zt), (.024, zt), (.024, zt + .16 + d), (0, zt + .16 + d)], st)); parts.append(lathe('button', rounded([(0, zt + .245 + d), (.062, zt + .240 + d), (.098, zt + .200 + d), (.095, zt + .165 + d), (.04, zt + .140 + d), (0, zt + .140 + d)], [0, .03, .03, .02, .02, 0], 7, False), b))
    for o in parts: o.parent = e
    e.location = at; e.scale = (s,)*3; return e

# ---------------------------------------------------------------- glass marble, and the small stuff on the counter
def marble(at, r=.105, spin=(0, 0, 0), cols=('#d22a14', '#f3efe6'), seed=1):
    g = bpy.data.materials.get('glass')
    if not g:                                          # light has to get through to the colour inside, so the glass casts almost no shadow
        q = M('glass').set(Base_Color=(.95, .985, .975), Roughness=0., IOR=1.45, Transmission_Weight=1.); lp, tr, mx = q.n('LightPath'), q.n('BsdfTransparent'), q.n('MixShader'); tr.inputs[0].default_value = (.93, .96, .95, 1); out = next(n for n in q.t.nodes if n.type == 'OUTPUT_MATERIAL')
        q.l(q.math('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray']), mx.inputs[0]); q.l(q.b.outputs[0], mx.inputs[1]); q.l(tr.outputs[0], mx.inputs[2]); q.l(mx.outputs[0], out.inputs[0]); g = q.m
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=64, radius=r); me = bpy.data.meshes.new('marble'); bm.to_mesh(me); bm.free(); me.materials.append(g); o = link(bpy.data.objects.new('marble', me)); [setattr(p, 'use_smooth', True) for p in me.polygons]
    for k in range(4):                                 # the cat's eye: twisted ribbons of coloured glass inside
        m = bpy.data.materials.get('vane%d' % (k % 2)) or plain('vane%d' % (k % 2), cols[k % 2], .35); V, F = [], []; n, q = 40, 8
        for j in range(n + 1):
            t = j/n*2 - 1; wd = r*.74*math.sqrt(max(0, 1 - t*t))**1.1; a = k*math.pi/2 + t*1.25 + seed
            for i in range(q + 1): f = i/q; rr = wd*(.06 + .94*f); b = a + .55*f*f; V.append((rr*math.cos(b), rr*math.sin(b), t*r*.80))
        for j in range(n):
            for i in range(q): c = j*(q+1) + i; F.append((c, c+1, c+q+2, c+q+1))
        v = mesh('vane', V, F, m, None); [setattr(p, 'use_smooth', True) for p in v.data.polygons]; md = v.modifiers.new('s', 'SOLIDIFY'); md.thickness = r*.035; v.parent = o
    o.location = at; o.rotation_euler = spin; return o
def plates(at, n=7, r=1.25, seed=2):
    china = M('china').set(Base_Color=(.80, .79, .765), Roughness=.10, Coat_Weight=.4, Coat_Roughness=.04).m; band = plain('band', '#a81a10', .16); R = random.Random(seed)
    for i in range(n):
        dx, dy = R.uniform(-.02, .02), R.uniform(-.02, .02); z = at[2] + i*.098
        P = rounded([(0, .02), (r*.62, .02), (r*.70, .05), (r*.985, .150), (r, .165), (r*.985, .178), (r*.69, .085), (r*.60, .052), (0, .052)], [0, .02, .03, .01, .01, .01, .03, .02, 0], 5, False); lathe('plate', P, china, (at[0] + dx, at[1] + dy, z), 128)
        lathe('foot', [(r*.52, .02), (r*.52, 0), (r*.56, 0), (r*.57, .025)], china, (at[0] + dx, at[1] + dy, z), 96); lathe('band', [(r*1.001, .1575), (r*1.0030, .1650), (r*1.0005, .1725)], band, (at[0] + dx, at[1] + dy, z), 128)
def spike(at, imgs, n=16, seed=4):
    """where finished tickets go"""
    st = steel('spike', .6, .2, .3); lathe('sp-base', rounded([(0, .06), (.42, .05), (.46, 0), (0, 0)], [0, .03, .01, 0], 5, False), plain('iron', '#1d1d1e', .42), at, 96); lathe('sp-pin', [(0, 1.62), (.006, 1.58), (.018, 1.4), (.018, .05)], st, at, 24); R = random.Random(seed)
    for i in range(n):
        w, h = .8, R.uniform(.9, 1.5); a = R.uniform(-.5, .5) + (math.pi if R.random() < .4 else 0); z = at[2] + .10 + i*.052; nx, ny = 24, 36; V, F, U = [], [], []; c = R.uniform(-.2, .2); f1, f2 = R.uniform(.10, .3), R.uniform(0, 6)
        for j in range(ny + 1):
            for k in range(nx + 1):
                x, y = (k/nx - .5)*w, (j/ny - .5)*h + c*h*.4; d = math.hypot(x, y); zz = -f1*(d*.9)**1.8 + .03*math.sin(x*6 + f2) + .02*math.sin(y*7 + f2) + .05*mnoise.noise(Vector((x*2, y*2, i))); V.append((x*math.cos(a) - y*math.sin(a), x*math.sin(a) + y*math.cos(a), zz)); U.append((k/nx, 1 - j/ny))
        for j in range(ny):
            for k in range(nx): q = j*(nx+1) + k; F.append((q, q+1, q+nx+2, q+nx+1))
        o = mesh('spiked', V, F, imgs[i % len(imgs)], None); uv = o.data.uv_layers.new(name='uv')
        for lp in o.data.loops: uv.data[lp.index].uv = U[lp.vertex_index]
        for p in o.data.polygons: p.use_smooth = True
        o.location = (at[0], at[1], z)

# ---------------------------------------------------------------- lights, camera
def area(loc, to, sx, power, col=(1, 1, 1), sy=None, spread=180, cam=False):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = power; l.color = col; l.size = sx; l.spread = math.radians(spread)
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = link(bpy.data.objects.new('a', l)); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = cam; return o
def world(top=(.5, .55, .6), bottom=(.05, .045, .04), k=.3):
    w = bpy.context.scene.world or bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); n = t.nodes.new
    c = n('ShaderNodeTexCoord'); s = n('ShaderNodeSeparateXYZ'); r = n('ShaderNodeValToRGB'); b = n('ShaderNodeBackground'); o = n('ShaderNodeOutputWorld'); m = n('ShaderNodeMapRange'); m.inputs[1].default_value = -1; r.color_ramp.elements[0].color = (*bottom, 1); r.color_ramp.elements[1].color = (*top, 1); b.inputs[1].default_value = k
    for a, q in ((c.outputs['Generated'], s.inputs[0]), (s.outputs[2], m.inputs[0]), (m.outputs[0], r.inputs[0]), (r.outputs[0], b.inputs[0]), (b.outputs[0], o.inputs[0])): t.links.new(a, q)
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def camera(loc, to, W, H, width, shift=(0, 0), focus=None, fstop=None):
    """width = how much of the picture plane (through `to`) fits across the frame"""
    s = bpy.context.scene; c = bpy.data.cameras.new('c'); o = link(bpy.data.objects.new('c', c)); o.location = loc; d = Vector(to) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); s.camera = o; c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 36; c.lens = 36*d.length/width; c.shift_x, c.shift_y = shift; c.clip_end = 500; c.clip_start = .01
    if fstop: c.dof.use_dof = True; c.dof.focus_distance = focus or d.length; c.dof.aperture_fstop = fstop; c.dof.aperture_blades = 7
    s.render.resolution_x, s.render.resolution_y = W, H; return o
def render(path, samples=96, scale=1., alpha=False, exposure=0., noise=.02, crop=None, look='AgX - Medium High Contrast', bounces=9):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = noise; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = bounces; c.sample_clamp_indirect = 6; c.sample_clamp_direct = 0; c.caustics_refractive = False; c.caustics_reflective = False; c.blur_glossy = .6
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = look; s.view_settings.exposure = exposure; s.render.film_transparent = alpha; s.render.resolution_percentage = max(1, round(scale*100)); s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA' if alpha else 'RGB'; s.render.filepath = path; s.render.use_persistent_data = True
    if crop: s.render.use_border = s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = crop
    bpy.ops.render.render(write_still=True)
