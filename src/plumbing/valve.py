"""The brass gate valve, the copper pipe and everything they connect to. All of it is built from numbers: no downloads, no stock models.
   The pipe runs along X, up is +Z, the camera side is -Y. The pipe's radius is 0.5."""
import bpy, bmesh, math, os, numpy as np
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); FONT = os.path.join(HERE, 'fonts', 'changa-one.ttf')
PIPE = .5
D = bpy.data

# ---------- scene ----------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def link(o):
    bpy.context.scene.collection.objects.link(o); return o
def smooth(o, deg=35):
    me = o.data; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    bm = bmesh.new(); bm.from_mesh(me); a = math.radians(deg)
    for e in bm.edges: e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > a)
    bm.to_mesh(me); bm.free(); return o
def mesh(name, V, F, mat, deg=35):
    me = D.meshes.new(name); me.from_pydata(V, [], F); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.materials.append(mat); return smooth(link(D.objects.new(name, me)), deg)
def lathe(name, prof, mat, axis='Z', seg=160, deg=30):
    """prof = [(radius, along)...], open or closed at r=0, spun round an axis"""
    n = len(prof); V = []; F = []
    for s in range(seg):
        a = 2 * math.pi * s / seg; c, d = math.cos(a), math.sin(a)
        for r, h in prof: V.append((r * c, r * d, h) if axis == 'Z' else (h, r * c, r * d))
    for s in range(seg):
        t = (s + 1) % seg
        for i in range(n - 1): F.append((s * n + i, s * n + i + 1, t * n + i + 1, t * n + i))
    return mesh(name, V, F, mat, deg)
def prism(name, r, z0, z1, mat, sides=6, bev=.05, turn=0):
    """a nut: hexagon with its corners turned down like the real thing"""
    k = math.cos(math.pi / sides); seg = 180; V = []; F = []; H = [(z0, 0), (z0 + bev, 1), (z1 - bev, 1), (z1, 0)]
    for z, full in H:
        for s in range(seg):
            a = 2 * math.pi * s / seg + turn; w = (a + math.pi / sides) % (2 * math.pi / sides) - math.pi / sides
            rr = r * k / math.cos(w); rr = rr if full else min(rr, r * k * 1.02); V.append((rr * math.cos(a), rr * math.sin(a), z))
    for j in range(len(H) - 1):
        for s in range(seg):
            t = (s + 1) % seg; F.append((j * seg + s, j * seg + t, (j + 1) * seg + t, (j + 1) * seg + s))
    F += [tuple(range(seg - 1, -1, -1)), tuple(range((len(H) - 1) * seg, len(H) * seg))]
    return mesh(name, V, F, mat, 18)
def tube(name, pts, r, mat, res=24, kind='POLY'):
    c = D.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 16; c.use_fill_caps = True
    s = c.splines.new('POLY'); s.points.add(len(pts) - 1)
    for q, p in zip(s.points, pts): q.co = (*p, 1)
    s.use_smooth = True; o = link(D.objects.new(name, c)); c.materials.append(mat); return o
def box(name, size, loc, mat, bev=.04, rot=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=4, profile=.5, affect='EDGES')
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat); o = smooth(link(D.objects.new(name, me)), 40); o.location = loc
    if rot: o.rotation_euler = rot
    return o
def group(name, obs):
    e = link(D.objects.new(name, None))
    for o in obs:
        if o.parent is None: o.parent = e
    return e

# ---------- materials ----------
def lin(h):
    h = h.lstrip('#'); f = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))
class M:
    """small shorthand for building node materials"""
    def __init__(s, name):
        s.m = D.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.b = s.t.nodes['Principled BSDF']; s._co = None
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
            else: i.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 else v
        return s
    def co(s):
        if s._co is None: s._co = s.n('TexCoord').outputs['Object']
        return s._co
    def scale(s, v): m = s.n('Mapping', _Scale=v); s.l(s.co(), m.inputs['Vector']); return m.outputs[0]
    def noise(s, sc, det=4, rough=.55, co=None, dist=0):
        x = s.n('TexNoise', _Scale=sc, _Detail=det, _Roughness=rough, _Distortion=dist); s.l(co or s.co(), x.inputs['Vector']); return x.outputs[0]
    def ramp(s, f, *st):
        r = s.n('ValToRGB'); e = r.color_ramp.elements
        while len(e) < len(st): e.new(.5)
        for x, (p, c) in zip(e, st): x.position = p; x.color = (*c, 1) if isinstance(c, tuple) else (c, c, c, 1)
        s.l(f, r.inputs[0]); return r.outputs[0]
    def mix(s, f, a, b):
        x = s.n('Mix', data_type='RGBA')
        for i, v in ((0, f), (6, a), (7, b)):
            if hasattr(v, 'is_output'): s.l(v, x.inputs[i])
            else: x.inputs[i].default_value = (*v, 1) if isinstance(v, tuple) else v
        return x.outputs[2]
    def math(s, op, a, b=0.):
        x = s.n('Math', operation=op)
        for i, v in enumerate((a, b)):
            if hasattr(v, 'is_output'): s.l(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x.outputs[0]
    def bump(s, h, st=.2, dist=.01, prev=None):
        b = s.n('Bump', _Strength=st, _Distance=dist); s.l(h, b.inputs['Height'])
        if prev: s.l(prev, b.inputs['Normal'])
        return b.outputs[0]
    def ao(s, d=.15):
        a = s.n('AmbientOcclusion', samples=6, only_local=True, _Distance=d); return a.outputs['AO']
    def sep(s): x = s.n('SeparateXYZ'); s.l(s.co(), x.inputs[0]); return x.outputs

def m_cast(face=None):
    """sand-cast brass. face = the depth (y) past which it's the raised lettering, buffed bright"""
    s = M('cast'); big, mid = s.noise(1.6, 6, .6), s.noise(6, 6, .65)
    c = s.mix(s.ramp(big, (.3, 0.), (.72, 1.)), (.66, .385, .115), (.52, .275, .075)); c = s.mix(s.math('MULTIPLY', s.ramp(mid, (.5, 0.), (.75, 1.)), .5), c, (.40, .19, .06))
    cav = s.ramp(s.ao(.22), (.35, 1.), (.93, 0.)); c = s.mix(s.math('MULTIPLY', cav, .78), c, (.085, .040, .016))
    grain = s.noise(38, 5, .7); fine = s.noise(110, 2, .6); r = s.ramp(mid, (.25, .30), (.8, .48))
    bmp = s.bump(fine, .22, .012, s.bump(grain, .34, .022, s.bump(big, .10, .06)))
    if face is not None:
        dep = s.math('SUBTRACT', s.math('MULTIPLY', s.sep()[1], -1.), face); hi = s.ramp(dep, (.0, 0.), (.012, 1.)); scr = s.noise(9, 6, .7, s.scale((1.2, 1, 16)))
        x, z = s.math('ABSOLUTE', s.sep()[0]), s.math('ABSOLUTE', s.sep()[2]); on = s.math('MULTIPLY', s.math('MULTIPLY', s.ramp(s.math('ADD', dep, .5), (.5 - RAISE + .005, 0.), (.5 - RAISE + .02, 1.)), s.math('LESS_THAN', x, PLATE[0] - .10)), s.math('LESS_THAN', z, PLATE[1] - .10))
        c = s.mix(s.math('MULTIPLY', on, s.ramp(grain, (.2, .97), (.8, .80))), c, (.030, .017, .011)); r = s.mix(on, r, (.55,) * 3)          # the sunk field is left dark, so the letters read
        c = s.mix(hi, c, s.mix(s.ramp(scr, (.35, 0.), (.7, 1.)), (.98, .73, .33), (.88, .60, .23))); r = s.mix(hi, r, s.ramp(scr, (.3, .22), (.8, .36)))
        bmp2 = s.bump(scr, .10, .006); mx = s.n('Mix', data_type='VECTOR'); s.l(hi, mx.inputs[0]); s.l(bmp, mx.inputs[4]); s.l(bmp2, mx.inputs[5]); bmp = mx.outputs[1]
    return s.set(Base_Color=c, Metallic=1., Roughness=r, Normal=bmp).m
def m_brass(name='brass', col=(.83, .57, .22), rough=.2, lathe_marks=None):
    """machined brass"""
    s = M(name); n = s.noise(5, 6, .65); c = s.mix(s.ramp(n, (.4, 0.), (.8, .75)), col, tuple(v * .62 for v in col)); c = s.mix(s.math('MULTIPLY', s.ramp(s.ao(.08), (.4, 1.), (.95, 0.)), .7), c, (.10, .05, .02))
    s.set(Base_Color=c, Metallic=1., Roughness=s.ramp(n, (.3, rough * .8), (.85, rough * 1.9)))
    if lathe_marks: s.set(Normal=s.bump(s.noise(30, 3, .7, s.scale(lathe_marks)), .12, .008))
    return s.m
def m_copper(axis=0, stain=None, soot=1.):
    """drawn copper tube: long soft draw lines, handling marks and a heat tint next to each soldered joint"""
    s = M('copper'); st = [22, 22, 22]; st[axis] = .5; draw = s.noise(5, 4, .7, s.scale(tuple(st))); blot = s.noise(1.1, 7, .62, dist=.6); spot = s.noise(4.2, 6, .7)
    c = s.mix(s.ramp(blot, (.36, 0.), (.70, 1.)), (.97, .47, .27), (.80, .315, .15)); c = s.mix(s.math('MULTIPLY', s.ramp(draw, (.4, 0.), (.75, 1.)), .28), c, (.98, .60, .42))
    c = s.mix(s.math('MULTIPLY', s.ramp(spot, (.60, 0.), (.74, 1.)), .5), c, (.36, .125, .06))
    if stain:   # dark, rainbowy heat marks beside the joints: list of positions along the pipe
        near = None
        for p in stain:
            d = s.math('ABSOLUTE', s.math('SUBTRACT', s.sep()[axis], p)); near = d if near is None else s.math('MINIMUM', near, d)
        near = s.math('ADD', near, s.math('MULTIPLY', s.math('SUBTRACT', s.noise(2.3, 4), .5), .5))
        c = s.mix(s.math('MULTIPLY', s.ramp(near, (.0, 1.), (.55, 0.)), .72 * soot), c, (.30, .075, .06)); c = s.mix(s.math('MULTIPLY', s.ramp(near, (.0, 0.), (.12, .0), (.2, 1.), (.38, 0.)), .28 * soot), c, (.40, .20, .42))
    r = s.mix(s.ramp(blot, (.35, 0.), (.75, 1.)), (.12,) * 3, (.27,) * 3)
    if stain:   # flux left on the joint goes green
        gr = s.math('MULTIPLY', s.ramp(near, (.0, 1.), (.16, .75), (.30, 0.)), s.ramp(s.noise(5.5, 8, .75), (.47, 0.), (.60, 1.))); c = s.mix(s.math('MULTIPLY', gr, .72), c, (.115, .30, .235)); r = s.mix(gr, r, (.75,) * 3)
    return s.set(Base_Color=c, Metallic=1., Roughness=r, Normal=s.bump(draw, .07, .01, s.bump(blot, .03, .05))).m
def m_solder():
    s = M('solder'); return s.set(Base_Color=(.62, .62, .60), Metallic=1., Roughness=s.ramp(s.noise(9, 4), (.3, .18), (.8, .4)), Normal=s.bump(s.noise(10, 3), .3, .03)).m
def m_enamel(col='#c4161c', name='enamel', still=False):
    """old paint on cast iron: orange peel, rubbed-through grips, chips with a dark edge, dust in the corners"""
    s = M(name); base = lin(col); n = s.noise(2.5, 6, .62); c = s.mix(s.ramp(n, (.34, 0.), (.70, .85)), base, tuple(v * .50 for v in base)); c = s.mix(s.math('MULTIPLY', s.ramp(s.noise(13, 6, .7), (.46, 0.), (.72, 1.)), .30), c, tuple(v * .30 for v in base))
    ao = s.ao(.20); c = s.mix(s.math('MULTIPLY', s.ramp(ao, (.35, 1.), (.93, 0.)), .85), c, (.030, .014, .010))
    g = s.n('NewGeometry').outputs['Pointiness']; rag = s.noise(9, 9, .78); wear = s.math('ADD', s.math('MULTIPLY', s.math('SUBTRACT', g, .5), 5.2), s.math('MULTIPLY', s.math('SUBTRACT', rag, .5), 1.55)); wear = s.math('ADD', wear, s.math('MULTIPLY', s.math('SUBTRACT', s.noise(1.7, 3), .5), .55))
    x, y, _ = s.sep(); rim = s.math('SQRT', s.math('ADD', s.math('MULTIPLY', x, x), s.math('MULTIPLY', y, y))); wear = s.math('ADD', wear, s.math('MULTIPLY', s.math('MAXIMUM', s.math('SUBTRACT', rim, 1.16), 0.), 1.5))      # hands rub the outside of the rim
    lip = s.ramp(wear, (.235, 0.), (.25, 1.)); bare = s.ramp(wear, (.27, 0.), (.285, 1.)); spot = s.ramp(s.noise(15, 5, .62), (.665, 0.), (.675, 1.)); bare = s.math('MAXIMUM', bare, spot); lip = s.math('MAXIMUM', lip, spot)
    iron = s.mix(s.ramp(s.noise(22, 5, .7), (.35, 0.), (.7, 1.)), (.115, .105, .098), (.20, .085, .040)); c = s.mix(lip, c, (.045, .022, .018)); c = s.mix(bare, c, iron)
    r = s.mix(bare, s.ramp(s.noise(7, 6, .7), (.30, .20), (.78, .50)), (.46,) * 3); h = s.math('MULTIPLY', lip, -1.)
    return s.set(Base_Color=c, Roughness=r, Metallic=s.math('MULTIPLY', bare, .55), Coat_Weight=.22, Coat_Roughness=.12, Normal=s.bump(h, .55, .016, s.bump(s.noise(46, 4, .62), .26, .012, s.bump(s.noise(5, 4), .16, .035)))).m
def m_steel(rough=.3, col=(.62, .63, .64)):
    s = M('steel'); n = s.noise(8, 5); return s.set(Base_Color=s.mix(s.ramp(n, (.4, 0.), (.8, .7)), col, tuple(v * .5 for v in col)), Metallic=1., Roughness=s.ramp(n, (.3, rough * .8), (.8, rough * 1.5))).m
def m_flat(col, rough=.5, name='flat', **k): return M(name).set(Base_Color=lin(col), Roughness=rough, **k).m
def m_wall(col, bump=1., vary=.10):
    """trowelled, painted wall"""
    s = M('wall'); b = lin(col); n = s.noise(.22, 6, .6); c = s.mix(s.ramp(n, (.35, 0.), (.7, 1.)), b, tuple(v * (1 - vary) for v in b))
    t = s.noise(1.1, 7, .62, s.scale((1, 1, 1.7)), .5); return s.set(Base_Color=c, Roughness=s.ramp(t, (.3, .42), (.75, .62)), Normal=s.bump(s.noise(26, 3, .6), .10 * bump, .02, s.bump(t, .24 * bump, .10))).m

# ---------- the casting ----------
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def fit_lines(name):
    """'BIG NAME|SMALL LINE' to choose the break yourself. Without a | the trade words go on the small line. Returns (big lines, small line)"""
    import re
    L = [x.strip() for x in name.upper().split('|') if x.strip()]
    if len(L) > 1: return L[:-1][:2], L[-1]
    m = re.match(r"^(.{2,}?)\s+((?:PLUMBING|HEATING|MECHANICAL|DRAIN|GAS\s?FITTING|ROOTER)\b.*)$", L[0])
    return ([m[1]], m[2]) if m else (L, '')
def lettering(name, W=2.72, H=.92):
    """signed distance to the letters on the plate, plus the plate's own (x, z) box. The name is set as big as the plate allows, on one line or two."""
    P = 300; f = ImageFont.truetype(FONT, 400); cap = f.getbbox('H'); ch = cap[3] - cap[1]; asp = lambda t: (f.getbbox(t)[2] - f.getbbox(t)[0]) / ch
    big, small = fit_lines(name)
    def size(big):
        gap = .115 if len(big) + bool(small) < 3 else .075; hs = min(W / asp(small), .26) if small else 0
        if len(big) == 2: hs = min(hs, .19)
        return min([(H - hs - gap * (len(big) - (not small))) / len(big), .64] + [W / asp(t) for t in big]), hs, gap
    w_ = big[0].split()
    if len(big) == 1 and len(w_) > 1:       # would two shorter lines come out bigger?
        two = min(([' '.join(w_[:i]), ' '.join(w_[i:])] for i in range(1, len(w_))), key=lambda p: max(asp(p[0]), asp(p[1])))
        if size(two)[0] > size(big)[0] * 1.12: big = two
    b_, s_, gap = size(big); L = big + ([small] if small else []); hs = [b_] * len(big) + ([s_] if small else [])
    if min(hs) < .145: print(f'cast: NOTE "{L[hs.index(min(hs))]}" is too long to read on a phone. Shorten it, or pick the breaks with |')
    w, h = int((W + .6) * P), int((H + .6) * P); im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); tot = sum(hs) + gap * (len(L) - 1); z = (h - tot * P) / 2
    for t, hh in zip(L, hs):
        ff = ImageFont.truetype(FONT, max(8, int(400 * hh * P / ch))); track = 1.0
        b = ff.getbbox(t); bh = ff.getbbox('H'); s = .035 * hh * P; tw = b[2] - b[0] + s * (len(t) - 1); k = min(1, W * P / tw)
        if k < 1: ff = ImageFont.truetype(FONT, int(ff.size * k)); b = ff.getbbox(t); bh = ff.getbbox('H'); tw = b[2] - b[0] + s * (len(t) - 1)
        x = (w - tw) / 2 - b[0]
        for ch_i, c in enumerate(t):
            d.text((x + ff.getlength(t[:ch_i]) + s * ch_i, z - bh[1] + (hh * P - (bh[3] - bh[1])) / 2), c, font=ff, fill=255)
        z += (hh + gap) * P
    import cv2
    a = np.asarray(im); a = (a > 127).astype(np.uint8); sd = cv2.distanceTransform(1 - a, cv2.DIST_L2, 5) - cv2.distanceTransform(a, cv2.DIST_L2, 5); sd = cv2.GaussianBlur(sd, (0, 0), 1.5) / P
    z0 = (h - tot * P) / 2
    for hh in hs:                                                                                       # thin small lines would vanish in the sand, so they get a little extra metal
        sd[int(max(0, z0 - gap * P / 2)):int(z0 + (hh + gap / 2) * P)] -= max(0, .30 - hh) * .06; z0 += (hh + gap) * P
    print('cast:', ' / '.join(f'{t} ({h_:.2f})' for t, h_ in zip(L, hs))); return sd, w / P, h / P
FACE = 1.045      # how far the plate stands out from the middle of the pipe
RAISE = .10; PLATE = (1.60, .64)      # half the plate's width and height
def body(name, vox=.0125, plate=True):
    import cv2; from skimage import measure
    lo = np.array([-2.35, -1.26 if plate else -1.0, -1.12]); hi = np.array([2.35, 1.0, 1.62]); n = np.ceil((hi - lo) / vox).astype(int) + 1
    x, y, z = [np.float32(lo[i] + vox * np.arange(n[i])) for i in range(3)]; X, Y, Z = x[:, None, None], y[None, :, None], z[None, None, :]
    # barrel: fat in the middle, tapering to the ends
    t = np.clip(np.abs(X) / 1.95, 0, 1); R = .60 + .36 * (1 - t * t) ** 1.0; d = (np.sqrt((Y / 1.0) ** 2 + (Z / 1.02) ** 2) - R) * .93; d = np.maximum(d, np.abs(X) - 1.95)
    # wrench flats at both ends
    ax = np.abs(X); hx = np.maximum(np.abs(Z), np.abs(Z) * .5 + np.abs(Y) * .8660254) - .70; rr = np.sqrt(Y * Y + Z * Z) - .775; h = np.maximum(np.maximum(hx, rr), np.abs(ax - 1.95) - .27); d = smin(d, h, .09)
    # neck that takes the bonnet, with a flange
    nk = np.maximum(np.sqrt(X * X + Y * Y) - .62, np.abs(Z - .8) - .62); d = smin(d, nk, .30); fl = np.maximum(np.sqrt(X * X + Y * Y) - .76, np.abs(Z - 1.36) - .10); d = smin(d, fl, .07)
    if plate:
        qx, qz = np.abs(X) - (PLATE[0] - .34), np.abs(Z) - (PLATE[1] - .34); q = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qz, 0) ** 2) + np.minimum(np.maximum(qx, qz), 0) - .34
        slab = np.maximum(q, np.abs(Y + (FACE - .5)) - .5); slab = np.maximum(slab, (q + (-Y - FACE)) * .7071 + .035); d = smin(d, slab, .13)
        rim = np.maximum(np.abs(q + .060) - .034, np.maximum(-Y - FACE - RAISE, Y + FACE - .1)); d = smin(d, rim, .02)       # a thin raised border
        sd, w, hh = lettering(name); xx, zz = np.meshgrid(x, z, indexing='ij'); P = sd.shape[1] / w
        L = cv2.remap(sd.astype(np.float32), ((xx + w / 2) * P).astype(np.float32), ((hh / 2 - zz) * P).astype(np.float32), cv2.INTER_LINEAR, borderValue=9)[:, None, :]
        dep = -Y - FACE; let = np.maximum(L + np.maximum(dep, 0) * .10, np.maximum(dep - RAISE, -dep - .1)); d = smin(d, let, .016)
        d = np.broadcast_to(d, tuple(n)).copy()
    v, f, _, _ = measure.marching_cubes(np.float32(d), 0, spacing=(vox,) * 3); v += lo
    me = D.meshes.new('body'); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.float32(v).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f[:, ::-1].astype(np.int32).ravel()); me.polygons.add(len(f))
    me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    o = link(D.objects.new('body', me)); me.materials.append(m_cast(FACE + RAISE - .02 if plate else None))
    sm = o.modifiers.new('s', 'SMOOTH'); sm.factor = .5; sm.iterations = 2; return o

WHEEL_Z, WHEEL_R = 2.66, 1.26
def handwheel(mat, r=WHEEL_R, vox=.013):
    """five spokes and a scalloped rim, cast in one piece"""
    from skimage import measure
    lo = np.array([-r - .2, -r - .2, -.26]); hi = -lo; n = np.ceil((hi - lo) / vox).astype(int) + 1; x, y, z = [np.float32(lo[i] + vox * np.arange(n[i])) for i in range(3)]; X, Y, Z = x[:, None, None], y[None, :, None], z[None, None, :]
    R = np.sqrt(X * X + Y * Y); A = np.arctan2(Y, X); wav = .040 * np.cos(A * 15)                         # 15 finger grips, so it repeats every 72 degrees with the spokes
    d = np.sqrt((R - (r - .13) - wav * .8) ** 2 + (Z * 1.05) ** 2) - .150
    dish = -.10 * np.clip(1 - R / r, 0, 1); w = (A + math.pi / 5 + math.pi / 2) % (2 * math.pi / 5) - math.pi / 5; side = np.abs(np.sin(w)) * R; wid = .125 + .07 * np.clip(1 - R / .75, 0, 1) + .05 * np.clip((R - .8) / .4, 0, 1)
    sp = np.maximum(np.sqrt(np.maximum(side - wid + .07, 0) ** 2 + (np.maximum(np.abs(Z - dish) - .035, 0)) ** 2) - .07, np.maximum(R - r + .12, -np.cos(w) * 9)); d = smin(d, sp, .10)
    hub = np.maximum(R - .34, np.abs(Z) - .19); hub = np.maximum(hub, (R - .34 + np.abs(Z) - .19) * .7071 + .04); d = smin(d, hub, .08)
    d = np.array(np.broadcast_to(d, tuple(n)), np.float32); v, f, _, _ = measure.marching_cubes(d, 0, spacing=(vox,) * 3); v += lo
    me = D.meshes.new('wheel'); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.float32(v).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f[:, ::-1].astype(np.int32).ravel()); me.polygons.add(len(f))
    me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); me.materials.append(mat); return link(D.objects.new('wheel', me))

def valve(name, paint='#c4161c', vox=.0125, plate=True):
    """returns (everything, the wheel). Turn the wheel with wheel.rotation_euler.z"""
    B = m_brass(); N_ = m_brass('nut', (.80, .52, .19), .26); S = m_brass('stem', (.86, .62, .27), .14, (1, 1, 26)); st = m_steel()
    o = [body(name, vox, plate)]
    o += [prism('bonnet', .80, 1.42, 1.74, N_, 6, .05, .26), lathe('dome', [(.70, 1.72), (.60, 1.78), (.50, 1.86), (.40, 1.98), (.37, 2.10), (.0001, 2.10)], B, seg=128), prism('packing', .46, 2.02, 2.32, N_, 6, .05, .1), lathe('gland', [(.30, 2.30), (.30, 2.37), (.24, 2.40), (.0001, 2.40)], B, seg=96)]
    o += [lathe('stem', [(.165, 2.2), (.165, WHEEL_Z - .1)], S, seg=64)]
    w = handwheel(m_enamel(paint), vox=max(.013, vox)); nut = prism('nut', .23, .17, .34, st, 6, .035, .2); wash = lathe('washer', [(.0001, .16), (.30, .16), (.31, .175), (.30, .195), (.0001, .195)], st, seg=96); tip = lathe('tip', [(.10, .3), (.10, .40), (.075, .43), (.0001, .43)], S, seg=48)
    e = link(D.objects.new('turn', None)); e.location = (0, 0, WHEEL_Z)
    for q in (w, nut, wash, tip): q.parent = e
    return group('valve', o + [e]), e
def joint(x, mat, side=1):
    """the ring of solder where the copper goes in, slightly uneven"""
    seg = 160; V = []; F = []; rng = np.random.default_rng(int(abs(x) * 100) + (side > 0)); ph = rng.uniform(0, 6.28, 4)
    for s in range(seg):
        a = 2 * math.pi * s / seg; k = .75 + .18 * math.sin(2 * a + ph[0]) + .12 * math.sin(5 * a + ph[1]) + .07 * math.sin(9 * a + ph[2]) + .5 * max(0, -math.sin(a)) ** 6
        for h, r in ((-.02, .60), (0, .60), (.03 * k, .575), (.055 * k, .53), (.085 * k, .505), (.09 * k, .495)): V.append((x + side * h, r * math.cos(a), r * math.sin(a)))
    for s in range(seg):
        t = (s + 1) % seg
        for i in range(5): F.append((s * 6 + i, s * 6 + i + 1, t * 6 + i + 1, t * 6 + i))
    return mesh('solder', V, F, mat, 60)
def pipe_x(x0, x1, mat): return lathe('pipe', [(.0001, x0), (PIPE, x0), (PIPE, x1), (.0001, x1)], mat, 'X', 192)
def strap(x, wall, mat, screw):
    """copper pipe strap, screwed to the wall behind"""
    V = []; F = []; w = .20; R = PIPE + .012; T = .045; path = [(wall - .001, 1.12), (wall - .001, .66), (wall - .08, .565)] + [(R * math.cos(a), R * math.sin(a)) for a in np.linspace(math.radians(52), math.radians(-52 - 0), 2)]
    pts = [(wall - .02, 1.15), (wall - .02, .70), (wall - .10, .56)] + [(-R * math.cos(a) * 1.0, R * math.sin(a)) for a in np.linspace(math.radians(100), math.radians(-100), 60)] + [(wall - .10, -.56), (wall - .02, -.70), (wall - .02, -1.15)]
    for i, (y, z) in enumerate(pts):
        a = Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)]); nrm = Vector((-a.y, a.x)).normalized() * T
        if nrm.x > 0 and i < 3 or i > len(pts) - 4 and nrm.x > 0: nrm = -nrm
        for q, (yy, zz) in enumerate(((y, z), (y + nrm.x, z + nrm.y))):
            for xx in (-w, w): V.append((x + xx, yy, zz))
    for i in range(len(pts) - 1):
        a, b = i * 4, i * 4 + 4; F += [(a, a + 1, b + 1, b), (a + 2, a + 3, b + 3, b + 2), (a, a + 2, b + 2, b), (a + 1, a + 3, b + 3, b + 1)]
    o = [mesh('strap', V, F, mat, 50)]
    for z in (.93, -.93):
        h = lathe('screw', [(.0001, 0), (.13, 0), (.13, .03), (.10, .07), (.0001, .085)], screw, 'Z', 48); h.rotation_euler = (math.pi / 2, 0, 0); h.location = (x, wall - .06, z); o.append(h)
    return o

# ---------- light, camera, render ----------
def area(loc, at, size, power, col=(1, 1, 1), shape='RECTANGLE', cam=False):
    l = D.lights.new('a', 'AREA'); l.shape = shape; l.size, l.size_y = size; l.energy = power; l.color = col; o = link(D.objects.new('a', l)); o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = cam; return o
def card(loc, at, size, col):
    """a plain board that only the reflections can see: black ones give metal its dark edges"""
    s = M('card'); e = s.n('Emission'); e.inputs[0].default_value = (*col, 1); s.l(e.outputs[0], s.t.nodes['Material Output'].inputs[0]); w, h = size
    me = D.meshes.new('card'); me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)]); me.materials.append(s.m); o = link(D.objects.new('card', me)); o.location = loc
    o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = o.visible_diffuse = o.visible_shadow = False; return o
def sun(d, power, ang=1.2, col=(1, .96, .9)):
    l = D.lights.new('s', 'SUN'); l.energy = power; l.angle = math.radians(ang); l.color = col; o = link(D.objects.new('s', l)); o.rotation_euler = (-Vector(d)).to_track_quat('-Z', 'Y').to_euler(); return o
def world(top, bottom, k=1.):
    """a soft room: brighter ceiling, darker floor"""
    sc = bpy.context.scene; w = sc.world = D.worlds.new('w'); w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']; g = t.nodes.new('ShaderNodeTexCoord'); s = t.nodes.new('ShaderNodeSeparateXYZ'); r = t.nodes.new('ShaderNodeValToRGB'); m = t.nodes.new('ShaderNodeMapRange'); m.inputs[1].default_value = -1
    t.links.new(g.outputs['Generated'], s.inputs[0]); t.links.new(s.outputs[2], m.inputs[0]); t.links.new(m.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].position = .30; e[0].color = (*bottom, 1); e[1].position = .85; e[1].color = (*top, 1); t.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = k
def camera(loc, at, width, W, H, lens=None, ortho=False):
    """frames `width` units across at the point it looks at"""
    c = D.cameras.new('c'); o = link(D.objects.new('c', c)); o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); dist = (Vector(at) - Vector(loc)).length; c.sensor_fit = 'HORIZONTAL'
    if ortho: c.type = 'ORTHO'; c.ortho_scale = width
    else: c.angle_x = 2 * math.atan(width / 2 / dist)
    s = bpy.context.scene; s.camera = o; s.render.resolution_x = W; s.render.resolution_y = H; s.render.resolution_percentage = 100; c.clip_end = 500; return o
def render(path, spp=64, noise=.02, alpha=False, exposure=0., look='AgX - Medium High Contrast', region=None, view='AgX'):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = noise; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 10; c.glossy_bounces = 6; c.transmission_bounces = 10; c.transparent_max_bounces = 10; c.diffuse_bounces = 3; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 6
    s.view_settings.view_transform = view; s.view_settings.look = look if view == 'AgX' else 'None'; s.view_settings.exposure = exposure; r = s.render; r.film_transparent = alpha; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA' if alpha else 'RGB'; r.filepath = path; r.use_persistent_data = True
    r.use_border = r.use_crop_to_border = bool(region)
    if region: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = region[0], region[2], 1 - region[3], 1 - region[1]
    bpy.ops.render.render(write_still=True)
def project(p):
    """where a 3D point lands in the picture, 0-1 from the top left"""
    from bpy_extras.object_utils import world_to_camera_view as w; bpy.context.view_layer.update(); v = w(bpy.context.scene, bpy.context.scene.camera, Vector(p)); return round(v.x, 5), round(1 - v.y, 5)

# ---------- the other fittings ----------
def lever_valve(paint, shut=False):
    """a quarter-turn ball valve. Lever along the pipe is open, across it is shut. Stem points up."""
    B = m_brass('ball', (.80, .54, .20), .24); C = m_cast(); st = m_steel(.34); vinyl = M('grip'); vinyl.set(Base_Color=lin(paint), Roughness=.42, Normal=vinyl.bump(vinyl.noise(30, 2), .05, .01))
    o = [lathe('body', [(.0001, -1.12), (.60, -1.12), (.66, -1.08), (.66, -.62), (.60, -.56), (.64, -.50), (.80, -.30), (.84, 0), (.80, .30), (.64, .50), (.60, .56), (.66, .62), (.66, 1.08), (.60, 1.12), (.0001, 1.12)], C, 'X', 160, 28)]
    for x in (-.86, .86): h = prism('hex', .76, -.24, .24, B, 6, .05, .0); h.rotation_euler = (0, math.pi / 2, 0); h.location.x = x; o.append(h)
    o += [lathe('neck', [(.34, .55), (.34, 1.02), (.28, 1.08), (.0001, 1.08)], B, seg=96), lathe('post', [(.15, 1.0), (.15, 1.36), (.0001, 1.36)], B, seg=48)]
    e = link(D.objects.new('lever', None)); e.location = (0, 0, 1.14); parts = [prism('nut', .24, .12, .28, st, 6, .035, .3)]
    path = [(-.34, .06), (.45, .06), (.80, .20), (1.05, .30), (1.98, .30)]; W = .23; V = []; F = []
    def strip(path, w, th, mat, name):
        V = []; F = []
        for i, (x, z) in enumerate(path):
            for s in (-1, 1):
                for q in (0, th): V.append((x, s * w, z + q))
        for i in range(len(path) - 1):
            a, b = i * 4, i * 4 + 4; F += [(a, a + 2, b + 2, b), (a + 1, a + 3, b + 3, b + 1), (a, a + 1, b + 1, b), (a + 2, a + 3, b + 3, b + 2)]
        n = len(path) * 4; F += [(0, 1, 3, 2), (n - 4, n - 3, n - 1, n - 2)]; ob = mesh(name, V, F, mat, 30); m = ob.modifiers.new('b', 'BEVEL'); m.width = min(.05, th * .4); m.segments = 4; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(50); return ob
    parts.append(strip(path, W, .06, st, 'bar')); g = strip([(.98, .235), (1.10, .245), (2.10, .245)], W + .07, .19, vinyl.m, 'grip'); parts.append(g)
    for q in parts: q.parent = e
    e.rotation_euler.z = -math.pi / 2 if shut else 0
    return group('lever valve', o + [e]), e
def elbow(at, a0, r, cop, sol, plane='XZ'):
    """copper 90: a quarter bend from angle a0 to a0+90, with a socket and solder at each end"""
    c = Vector(at); A = [a0 + math.pi / 2 * i / 28 for i in range(29)]; P = [c + Vector((r * math.cos(a), 0, r * math.sin(a))) for a in A]; o = [tube('ell', P, PIPE + .055, cop)]
    for a, s in ((a0, -1), (a0 + math.pi / 2, 1)):
        p = c + Vector((r * math.cos(a), 0, r * math.sin(a))); t = Vector((-math.sin(a), 0, math.cos(a))) * s; L = .42
        k = lathe('cup', [(PIPE + .055, 0), (PIPE + .075, .03), (PIPE + .075, L - .03), (PIPE + .05, L), (PIPE, L + .005)], cop, 'Z', 128); k.matrix_world = Matrix.Translation(p) @ t.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        j = lathe('sol', [(PIPE + .062, L - .015), (PIPE + .05, L + .02), (PIPE + .012, L + .055), (PIPE - .01, L + .06)], sol, 'Z', 128); j.matrix_world = k.matrix_world.copy(); o += [k, j]
    return o
def straight(p0, p1, mat, r=PIPE):
    p0, p1 = Vector(p0), Vector(p1); L = (p1 - p0).length; o = lathe('run', [(r, 0), (r, L)], mat, 'X', 160); o.matrix_world = Matrix.Translation(p0) @ (p1 - p0).to_track_quat('X', 'Z').to_matrix().to_4x4(); return o
def burst(x0, x1, at, mat, vox=.0125):
    """copper that froze: a fat blister, split open along the top with the lips peeled out"""
    from skimage import measure
    a, b = at - 1.15, at + 1.15; lo = np.array([a, -.86, -.62]); hi = np.array([b, .86, 1.0]); n = np.ceil((hi - lo) / vox).astype(int) + 1; x, y, z = [np.float32(lo[i] + vox * np.arange(n[i])) for i in range(3)]; X, Y, Z = x[:, None, None], y[None, :, None], z[None, None, :]
    u = X - at; ang = np.arctan2(Y, Z); R = np.sqrt(Y * Y + Z * Z); jag = .018 * np.sin(u * 31) + .012 * np.sin(u * 53 + 1.3); L = .62
    w = .17 * np.clip(1 - (np.abs(u) / L) ** 1.7, 0, 1) + jag * np.clip(1 - np.abs(u) / L, 0, 1); front = np.clip(np.cos(ang) * 1.15 + .1, 0, 1)
    side = np.abs(ang) * .52 - w; rb = PIPE - .03 + .15 * np.exp(-(u / .50) ** 2) * front + .13 * np.exp(-np.maximum(side, 0) / .10) * np.clip(1 - np.abs(u) / (L * 1.05), 0, 1) * (np.cos(ang) > 0)
    d = np.abs(R - rb) - .036; cut = np.maximum(-side, np.abs(u) - L); d = np.maximum(d, np.minimum(-(-side), 9) * 0 + np.where(np.abs(u) < L, -side, -9)); d = np.array(np.broadcast_to(d, tuple(n)), np.float32)
    v, f, _, _ = measure.marching_cubes(d, 0, spacing=(vox,) * 3); v += lo; me = D.meshes.new('burst'); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.float32(v).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f[:, ::-1].astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); me.materials.append(mat); o = link(D.objects.new('burst', me)); m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 2
    return [o, lathe('p1', [(PIPE, x0), (PIPE, a + .01)], mat, 'X', 192), lathe('p2', [(PIPE, b - .01), (PIPE, x1)], mat, 'X', 192), lathe('dark', [(.25, a), (.25, b)], m_flat('#05090b', .3, 'dark'), 'X', 48)]
def meter(paint='#1c5f9e'):
    """a house water meter: bronze body, blue register with a dial, a wire to the outside reader"""
    C = m_cast(); B = m_brass(); col = m_flat(paint, .38, 'collar'); blk = m_flat('#101214', .45, 'blk'); o = []
    o.append(lathe('shell', [(.0001, -1.75), (.56, -1.75), (.60, -1.70), (.60, -1.30), (.50, -1.24), (.56, -1.0), (.74, -.72), (.80, -.3), (.80, .3), (.74, .72), (.56, 1.0), (.50, 1.24), (.60, 1.30), (.60, 1.70), (.56, 1.75), (.0001, 1.75)], C, 'X', 160, 28))
    for x in (-1.58, 1.58): h = prism('union', .80, -.27, .27, B, 6, .05, .3); h.rotation_euler = (0, math.pi / 2, 0); h.location.x = x; o.append(h)
    o.append(lathe('can', [(.98, -.62), (1.04, -.55), (1.04, .52), (1.10, .56), (1.10, .78), (1.02, .84), (.0001, .84)], C, 'Z', 160, 28)); o.append(lathe('base', [(.0001, -.86), (.80, -.86), (.98, -.62)], C, 'Z', 160))
    o.append(lathe('register', [(.98, .84), (.98, 1.30), (.94, 1.36), (.0001, 1.36)], col, 'Z', 128))
    d = lathe('dial', [(.0001, 1.365), (.86, 1.365), (.86, 1.355)], m_flat('#e9e9e2', .25, 'dial', Coat_Weight=1.), 'Z', 128); o.append(d)
    o.append(box('digits', (.92, .20, .012), (0, .16, 1.372), blk, 0)); [o.append(box('n', (.10, .13, .016), (-.375 + .15 * i, .16, 1.374), m_flat('#f3f1e8' if i < 4 else '#c4161c', .4, 'n'), 0)) for i in range(6)]
    n = box('hand', (.030, .52, .014), (.05, -.30, 1.374), m_flat('#c4161c', .4, 'hand'), 0); n.rotation_euler.z = .7; o.append(n)
    return group('meter', o)
