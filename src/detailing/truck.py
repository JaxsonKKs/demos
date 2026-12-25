"""Builds the side of a pickup that isn't any real pickup. Units are metres, x along the truck, z up, the camera is at -y."""
import bpy, numpy as np, math, os, mathutils
import mud as M

ZB, XR, SILL = 1.20, 1.12, .50                    # belt line, back edge of the door, top of the black sill
GAP = [(0, SILL - .10), (0, 1.17), (.035, 1.235), (.43, 1.735), (1.10, 1.745), (XR, 1.20), (XR, SILL - .10)]
WIN = [(.105, 1.255), (.475, 1.675), (1.035, 1.685), (1.052, 1.255)]
WIN2 = [(1.19, 1.255), (1.20, 1.685), (1.86, 1.665), (2.02, 1.255)]
ARCH = (-.60, .36, .45)
HX, HZ = .985, 1.108                              # door handle
sp = lambda x, k: k * np.logaddexp(0, x / k)      # a soft corner

def out(x, z):
    """how far the bodywork bulges towards you"""
    o = .034 - .16 * (z - .84) ** 2 - .014 * (x - .55) ** 2
    o = o - .42 * sp(z - 1.085, .006) - .30 * sp(.655 - z, .005) + .20 * sp(.615 - z, .005)
    o = o - .20 * sp(z - 1.235, .008)
    r = np.hypot(x - ARCH[0], z - ARCH[1]) - ARCH[2]                         # the wheel arch lip flares out
    return o + .020 * np.exp(-(np.clip(r, 0, 1) / .045) ** 2)

def poly_sdf(P, x, z, r=0.0):
    """distance to a polygon with rounded corners, negative inside"""
    P = np.array(P, float)
    if r:
        c = P.mean(0); Q = []
        n = len(P); A = .5 * sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)); sg = 1 if A > 0 else -1
        L = []
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]; t = (b - a) / np.hypot(*(b - a)); nrm = np.array([-t[1], t[0]]) * sg; L.append((a + nrm * r, t))
        for i in range(n):
            (p, u), (q, v) = L[i - 1], L[i]; k = np.cross(np.r_[q - p, 0], np.r_[v, 0])[2] / np.cross(np.r_[u, 0], np.r_[v, 0])[2]; Q.append(p + u * k)
        P = np.array(Q)
    d = np.full(np.shape(x), 1e9); ins = np.zeros(np.shape(x), bool); n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; e = b - a; wx, wz = x - a[0], z - a[1]; t = np.clip((wx * e[0] + wz * e[1]) / (e @ e), 0, 1)
        d = np.minimum(d, np.hypot(wx - e[0] * t, wz - e[1] * t))
        ins ^= ((a[1] > z) != (b[1] > z)) & (x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    return np.where(ins, -d, d) - r

def sheet(name, x0, x1, z0, z1, h, depth, sdfs=(), keep=None, uvmap=True):
    """a height-field panel. Vertices next to an edge are snapped onto it, so shut lines stay crisp."""
    nx, nz = int((x1 - x0) / h) + 1, int((z1 - z0) / h) + 1
    X, Z = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(z0, z1, nz)); hx = X[0, 1] - X[0, 0]
    for f, levels in sdfs:
        d = f(X, Z); e = 1e-5; gx, gz = (f(X + e, Z) - d) / e, (f(X, Z + e) - d) / e; n = np.hypot(gx, gz) + 1e-9
        for lv in levels:
            k = np.abs(d - lv) < hx * .5; X = np.where(k, X - (d - lv) * gx / n, X); Z = np.where(k, Z - (d - lv) * gz / n, Z)
    Y = -depth(X, Z)
    ok = np.ones_like(X, bool) if keep is None else keep(X, Z)
    idx = np.arange(nx * nz).reshape(nz, nx); a, b, c, d = idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]
    o4 = np.stack([ok[:-1, :-1], ok[:-1, 1:], ok[1:, 1:], ok[1:, :-1]], -1); q4 = np.stack([a, b, c, d], -1); n4 = o4.sum(-1); full = q4[n4 == 4]
    part, po = q4[n4 == 3], o4[n4 == 3]; miss = np.argmin(po, -1); tri = np.stack([part[np.arange(len(part)), (miss + k) % 4] for k in (1, 2, 3)], -1)      # corners cut by an edge
    F = np.concatenate([full[:, [0, 1, 2]], full[:, [0, 2, 3]], tri])
    used = np.unique(F); re = np.full(nx * nz, -1); re[used] = np.arange(len(used)); F = re[F]
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)[used]
    return mesh(name, V, F, uv=((V[:, 0] - M.X0) / (M.X1 - M.X0), (V[:, 2] - M.Z0) / (M.Z1 - M.Z0)) if uvmap else None)

def mesh(name, V, F, uv=None, smooth=True):
    me = bpy.data.meshes.new(name); F = np.asarray(F)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', np.asarray(V, np.float32).ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32))
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', (np.arange(len(F)) * F.shape[1]).astype(np.int32))
    me.update(calc_edges=True); me.validate()
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    if uv is not None:
        l = me.uv_layers.new(name='UV'); vi = F.ravel(); l.data.foreach_set('uv', np.stack([uv[0][vi], uv[1][vi]], -1).astype(np.float32).ravel())
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob

def image(name, a, color=True):
    h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'
    if a.ndim == 2: a = np.repeat(a[..., None], 3, 2)
    if color: a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
    b = np.ones((h, w, 4), np.float32); b[..., :3] = a[::-1]; im.pixels.foreach_set(b.ravel()); im.update(); im.pack(); return im

# ---------------------------------------------------------------- materials
class Mat:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.n = s.m.node_tree.nodes; s.l = s.m.node_tree.links; s.b = s.n['Principled BSDF']; s.o = s.n['Material Output']
    def node(s, t, **k):
        n = s.n.new(t)
        for a, v in k.items():
            if a.startswith('_'): n.inputs[a[1:].replace('_', ' ')].default_value = v
            else: setattr(n, a, v)
        return n
    def set(s, **k):
        for a, v in k.items(): s.b.inputs[a.replace('_', ' ')].default_value = v
        return s
    def tex(s, im, interp='Linear'): t = s.node('ShaderNodeTexImage', image=im, interpolation=interp, extension='EXTEND'); return t
    def link(s, a, b): s.l.new(a, b)

def hex2lin(h):
    c = [int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c) + (1,)

def paint(col, film=None, muds=None, name='paint'):
    m = Mat(name); c = hex2lin(col); m.set(Base_Color=c, Metallic=.55, Roughness=.34, Coat_Weight=1, Coat_Roughness=.02, Coat_IOR=1.55)
    v = m.node('ShaderNodeTexVoronoi', _Scale=2600); g = m.node('ShaderNodeNewGeometry'); m.link(g.outputs['Position'], v.inputs['Vector'])
    mx = m.node('ShaderNodeMix', data_type='VECTOR'); mx.inputs['Factor'].default_value = .10                       # metal flake
    sub = m.node('ShaderNodeVectorMath', operation='SUBTRACT'); sub.inputs[1].default_value = (.5, .5, .5); m.link(v.outputs['Color'], sub.inputs[0])
    m.link(g.outputs['Normal'], mx.inputs[4]); m.link(sub.outputs[0], mx.inputs[5]); nn = m.node('ShaderNodeVectorMath', operation='NORMALIZE'); m.link(mx.outputs[1], nn.inputs[0]); m.link(nn.outputs[0], m.b.inputs['Normal'])
    if film is not None: dusty(m, film)
    return m.m

def dusty(m, film, dust='#a8906f', k=1.0):
    d = m.node('ShaderNodeBsdfPrincipled'); d.inputs['Base Color'].default_value = hex2lin(dust); d.inputs['Roughness'].default_value = .9
    t = m.tex(film); mu = m.node('ShaderNodeMath', operation='MULTIPLY'); mu.inputs[1].default_value = k; m.link(t.outputs['Color'], mu.inputs[0])
    s = m.node('ShaderNodeMixShader'); m.link(mu.outputs[0], s.inputs[0]); m.link(m.b.outputs[0], s.inputs[1]); m.link(d.outputs[0], s.inputs[2]); m.link(s.outputs[0], m.o.inputs['Surface'])

def mudmat(col, h, name='mud'):
    m = Mat(name); t = m.tex(col); m.link(t.outputs['Color'], m.b.inputs['Base Color']); m.set(Roughness=.86, Specular_IOR_Level=.25)
    n = m.node('ShaderNodeTexNoise', _Scale=900, _Detail=4); g = m.node('ShaderNodeNewGeometry'); m.link(g.outputs['Position'], n.inputs['Vector'])
    b0 = m.node('ShaderNodeBump', _Strength=.5, _Distance=.0009); m.link(n.outputs['Fac'], b0.inputs['Height'])
    hh = m.tex(h, 'Cubic'); b = m.node('ShaderNodeBump', _Strength=.8, _Distance=.001); m.link(hh.outputs['Color'], b.inputs['Height']); m.link(b0.outputs[0], b.inputs['Normal']); m.link(b.outputs[0], m.b.inputs['Normal'])
    return m.m

def plastic(col='#17191b', rough=.5, bump=0.0, film=None, k=1.0, name='plastic'):
    m = Mat(name); m.set(Base_Color=hex2lin(col), Roughness=rough)
    if bump:
        n = m.node('ShaderNodeTexVoronoi', _Scale=620); g = m.node('ShaderNodeNewGeometry'); m.link(g.outputs['Position'], n.inputs['Vector'])
        b = m.node('ShaderNodeBump', _Strength=bump, _Distance=.0006); m.link(n.outputs['Distance'], b.inputs['Height']); m.link(b.outputs[0], m.b.inputs['Normal'])
    if film is not None: dusty(m, film, k=k)
    return m.m

def grubby(name='grubby'):
    """black plastic that's been down the same road as the rest of it"""
    m = Mat(name); m.set(Roughness=.75); n = m.node('ShaderNodeTexNoise', _Scale=38, _Detail=8, _Roughness=.72); g = m.node('ShaderNodeNewGeometry'); m.link(g.outputs['Position'], n.inputs['Vector'])
    r = m.node('ShaderNodeValToRGB'); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .40, .60; r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = hex2lin('#2b2723'), hex2lin('#8f7d64'); m.link(n.outputs[0], r.inputs[0]); m.link(r.outputs[0], m.b.inputs['Base Color'])
    b = m.node('ShaderNodeBump', _Strength=.7, _Distance=.003); m.link(n.outputs[0], b.inputs['Height']); m.link(b.outputs[0], m.b.inputs['Normal']); return m.m

def chrome(): return Mat('chrome').set(Base_Color=(.93, .94, .95, 1), Metallic=1, Roughness=.045).m

def glass(film=None, tint='#0b1012'):
    m = Mat('glass'); m.set(Base_Color=hex2lin(tint), Roughness=.015, IOR=1.5, Coat_Weight=1, Coat_Roughness=.01)
    if film is not None: dusty(m, film, k=.36)
    return m.m

# ---------------------------------------------------------------- shapes
def rbox(name, size, loc, r, mat, seg=5, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); b = o.modifiers.new('b', 'BEVEL'); b.width = r; b.segments = seg; b.limit_method = 'NONE'
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.materials.append(mat); return o

def tube(name, pts, r, mat, closed=True, flat=1.0):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 6; s = c.splines.new('POLY'); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    s.use_cyclic_u = closed; o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o); o.data.materials.append(mat); return o

def outline(P, r, n=10):
    """points along a rounded polygon"""
    P = np.array(P, float); Q = []; k = len(P)
    for i in range(k):
        a, b, c = P[i - 1], P[i], P[(i + 1) % k]; u, v = (a - b) / np.hypot(*(a - b)), (c - b) / np.hypot(*(c - b)); ang = math.acos(np.clip(u @ v, -1, 1)); t = r / math.tan(ang / 2)
        s, e = b + u * t, b + v * t; m = b + (u + v) / np.hypot(*(u + v)) * r / math.sin(ang / 2)
        a0, a1 = math.atan2(*(s - m)[::-1]), math.atan2(*(e - m)[::-1]); da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        Q += [m + r * np.array([math.cos(a0 + da * j / n), math.sin(a0 + da * j / n)]) for j in range(n + 1)]
    return np.array(Q)

def badge(text, cx, zc, wmax, hmax, mat, base=out, font=None, deep=.0055, gap=.0012):
    """the shop's name as a cast chrome badge, bent to follow the door. Long names go on two lines."""
    here = os.path.dirname(os.path.abspath(__file__)); f = bpy.data.fonts.load(font or os.path.join(here, 'fonts', 'badge.ttf'))
    words = text.split(); opts = [text]
    if len(text) > 16 and len(words) > 1:
        opts = ['\n'.join([' '.join(words[:i]), ' '.join(words[i:])]) for i in range(1, len(words))]
    best = None
    for t in opts:
        c = bpy.data.curves.new('badge', 'FONT'); c.body = t; c.font = f; c.align_x = 'CENTER'; c.space_line = .66; c.size = 1; c.offset = .012; c.resolution_u = 8
        o = bpy.data.objects.new('badge', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); w, h = o.dimensions[:2]; s = min(wmax / w, hmax * (1.28 if '\n' in t else 1) / h)
        rank = w if '\n' in t else -s                                          # two lines: take the most even split
        if best is None or rank < best[2]:
            if best: bpy.data.objects.remove(best[0])
            best = (o, s, rank)
        else: bpy.data.objects.remove(o)
    o, s, _ = best; o_text = o.data.body; o.data.size = s; o.data.offset = .022 if '\n' in o.data.body else .012; o.data.offset *= s; o.data.extrude = deep / 2 - .0012; o.data.bevel_depth = .0032; o.data.offset -= .0014; o.data.bevel_resolution = 6
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    n = len(me.vertices); v = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    x, zz, d = v[:, 0] - (v[:, 0].max() + v[:, 0].min()) / 2 + cx, v[:, 1] - (v[:, 1].max() + v[:, 1].min()) / 2 + zc + (.004 if chr(10) in o_text else 0), v[:, 2]
    v = np.stack([x, -(base(x, zz) + gap + deep / 2 + .0020 + d), zz], -1).astype(np.float32); me.vertices.foreach_set('co', v.ravel()); me.update()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new('badge', me); bpy.context.scene.collection.objects.link(ob); me.materials.append(mat)
    e = ob.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = math.radians(50)
    return ob, (x.min(), x.max(), zz.min(), zz.max())

# ---------------------------------------------------------------- the sky the paint reflects: open prairie, low sun
def prairie(sun_dir, w=4096, strength=1.0, warm=1.0):
    h = w // 2; rng = np.random.default_rng(3); v, u = np.mgrid[0:h, 0:w].astype(np.float32); el = (.5 - (v + .5) / h) * math.pi; ph = -((u + .5) / w - .5) * 2 * math.pi; az = np.arctan2(np.cos(ph), np.sin(ph))      # 0 is straight ahead of the camera
    e = np.clip(el / (math.pi / 2), 0, 1)[..., None]
    zen, mid, hor = np.array([.10, .20, .42]), np.array([.36, .52, .74]), np.array([1.25, .98, .70]) * np.array([1, 1, 1 / warm])
    sky = np.where(e < .22, hor + (mid - hor) * M.smooth(0, .22, e), mid + (zen - mid) * M.smooth(.22, .9, e))
    dx = np.stack([np.cos(el) * np.sin(az), np.cos(el) * np.cos(az), np.sin(el)], -1); s = np.array(sun_dir) / np.linalg.norm(sun_dir); c = np.clip(dx @ s, 0, 1)[..., None]
    sky = sky + np.array([1.6, 1.0, .5]) * c ** 24 * 1.4 + np.array([3, 2.2, 1.4]) * c ** 300 * 3
    cl = M.noise(rng, 600, 7, (h, w), (2.6, .55)); cl = M.smooth(.50, .72, cl)[..., None] * M.smooth(.02, .16, e) * M.smooth(.95, .4, e); sky = sky * (1 - cl * .75) + np.array([1.5, 1.32, 1.18]) * cl * .75
    g = M.noise(rng, 40, 4, (h, w), (3, .4))[..., None]; gd = np.clip(-el / (math.pi / 2), 0, 1)[..., None]
    ground = (np.array([.30, .215, .135]) * (.7 + .6 * g)) * (1 - .55 * M.smooth(0, .5, gd)) + np.array([.10, .075, .04]) * M.smooth(.05, 0, gd)
    line = .006 + .020 * M.noise(rng, 120, 6, (1, w))[0] ** 2 + .02 * (M.noise(rng, 52, 5, (1, w))[0] > .56)               # a far shelterbelt
    img = np.where((el > 0)[..., None], sky, ground); img = np.where(((el > -.002) & (el < line[None]))[..., None], np.array([.050, .055, .045]), img)
    back = M.smooth(1.25, 2.0, np.abs(az)); top = .13 + .10 * M.noise(rng, 260, 7, (1, w))[0] ** 1.5                      # a big dark treeline behind you, so the paint reads deep
    img = np.where((back > .5)[..., None] & ((el > -.01) & (el < top[None]))[..., None], np.array([.030, .036, .030]), img)
    img = img * (1 - (.62 * back * M.smooth(-.02, .05, el) * M.smooth(1.3, .6, el))[..., None])
    b = np.ones((h, w, 4), np.float32); b[..., :3] = img[::-1]; im = bpy.data.images.new('sky', w, h, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(b.ravel()); im.pack()
    W = bpy.data.worlds.new('w'); bpy.context.scene.world = W; W.use_nodes = True; n = W.node_tree.nodes; t = n.new('ShaderNodeTexEnvironment'); t.image = im; W.node_tree.links.new(t.outputs[0], n['Background'].inputs[0]); n['Background'].inputs[1].default_value = strength

def sun(direction, power, angle=1.2, col=(1, .86, .68)):
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = power; l.angle = math.radians(angle); l.color = col; o = bpy.data.objects.new('sun', l); bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = mathutils.Vector(direction).to_track_quat('Z', 'Y').to_euler(); return o

def softbox(loc, target, size, power, col=(1, 1, 1), spread=180):
    l = bpy.data.lights.new('area', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = power; l.color = col; l.spread = math.radians(spread); o = bpy.data.objects.new('area', l); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (mathutils.Vector(target) - mathutils.Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o

def strip(x0, x1, z0, z1, y=-6, power=3.0, col=(1, .97, .92), soft=.35, tilt=0.0):
    """a soft white card that only shows up in reflections. This is what makes chrome look like chrome."""
    o = mesh('strip', [(x0, y, z0), (x1, y, z0), (x1, y + tilt, z1), (x0, y + tilt, z1)], [(0, 1, 2, 3)], (np.array([0, 1, 1, 0.]), np.array([0, 0, 1, 1.])), False)
    m = Mat('strip'); n = m.node; uv = n('ShaderNodeUVMap'); sx = n('ShaderNodeSeparateXYZ'); m.link(uv.outputs[0], sx.inputs[0]); f = []
    for a in (0, 1):
        v = n('ShaderNodeMath', operation='PINGPONG'); v.inputs[1].default_value = .5; m.link(sx.outputs[a], v.inputs[0]); r = n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); r.inputs[2].default_value = soft if a else .12; m.link(v.outputs[0], r.inputs[0]); f.append(r)
    mu = n('ShaderNodeMath', operation='MULTIPLY'); m.link(f[0].outputs[0], mu.inputs[0]); m.link(f[1].outputs[0], mu.inputs[1]); e = n('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = power
    tr = n('ShaderNodeBsdfTransparent'); mix = n('ShaderNodeMixShader'); m.link(mu.outputs[0], mix.inputs[0]); m.link(tr.outputs[0], mix.inputs[1]); m.link(e.outputs[0], mix.inputs[2]); m.link(mix.outputs[0], m.o.inputs['Surface'])
    o.data.materials.append(m.m); o.visible_diffuse = o.visible_camera = o.visible_shadow = o.visible_transmission = False; m.m.cycles.emission_sampling = 'NONE'; return o

def rig(kind='hero', floor=0.0):
    """light shared by the outdoor pictures: low sun raking from the front of the truck, plus the reflection cards"""
    S = (-.80, -.42, .62); prairie(S, strength=.75); sun(S, 5.2, col=(1, .90, .76)); ground()
    if kind == 'close':                                                       # shop tubes, so the gloss has something sharp to show
        for y, w_, p in ((-3.6, .42, 7), (-2.35, .10, 7), (-1.25, .05, 5)): strip(-3, 4.6, floor + .010, floor + .011, y=y, tilt=w_, power=p, soft=.12)
        for z, w_, p in ((3.1, .30, 7), (3.9, .10, 6), (4.9, .5, 3)): strip(-2.6, 3.9, z, z + w_, y=-4, power=p, soft=.12)
        strip(-3, 4.6, .55, .74, y=-4, power=1.6, soft=.4); strip(-3, 4.6, 5.4, 8.5, y=-3, power=6, soft=.3); return      # the last one only catches water beads
    if kind == 'end': strip(-1.6, 6, 8, 8.01, y=-2.6, tilt=2.2, power=7, col=(.62, .80, 1), soft=.5)
    if kind == 'door':
        strip(-3, 4, floor + .010, floor + .011, y=-3.2, tilt=1.5, power=4.6, soft=.35); strip(-2.6, 3.2, floor + .012, floor + .013, y=-1.0, tilt=.55, power=1.3, soft=.5); strip(-1.6, 2.6, floor + .003, floor + .004, y=-.42, tilt=.38, power=1.25, soft=.4); strip(-1.6, 2.6, 8, 8.01, y=-2.6, tilt=2.2, power=7, col=(.62, .80, 1), soft=.5)
        strip(-2.2, 2.6, 1.9, 5.2, y=-4.2, power=1.15, col=(.80, .90, 1), soft=.5); return
    strip(-6, 9, -.06, .50, power=4.2)                                    # lights the chrome name
    strip(-6, 9, .012, .013, y=-2.9, tilt=1.3, power=5, soft=.3)             # a hard line along the body crease
    strip(-6, 9, .010, .011, y=-1.35, tilt=.62, power=1.5, soft=.5)          # a soft roll-off below it

def ground():
    q = mesh('ground', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)]); m = Mat('ground'); m.set(Roughness=.95); n = m.node('ShaderNodeTexNoise', _Scale=5, _Detail=9); g = m.node('ShaderNodeNewGeometry'); m.link(g.outputs['Position'], n.inputs['Vector'])
    r = m.node('ShaderNodeMix', data_type='RGBA'); r.inputs[6].default_value = (.055, .040, .026, 1); r.inputs[7].default_value = (.24, .18, .12, 1); m.link(n.outputs[0], r.inputs[0]); m.link(r.outputs[2], m.b.inputs['Base Color'])
    b = m.node('ShaderNodeBump', _Strength=1, _Distance=.02); m.link(n.outputs[0], b.inputs['Height']); m.link(b.outputs[0], m.b.inputs['Normal']); q.data.materials.append(m.m)

def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)

def camera(loc, target, lens, w, h, shift=(0, 0), focus=None, fstop=8):
    c = bpy.data.cameras.new('c'); c.lens = lens; c.shift_x, c.shift_y = shift; o = bpy.data.objects.new('c', c); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (mathutils.Vector(target) - mathutils.Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); s = bpy.context.scene; s.camera = o; s.render.resolution_x, s.render.resolution_y = w, h
    if focus: c.dof.use_dof = True; c.dof.focus_distance = focus; c.dof.aperture_fstop = fstop
    return o

def render(path, samples=96, scale=1.0, alpha=False, exposure=0.0, look='AgX - Medium High Contrast', noise=.02):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = noise; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 4; c.transmission_bounces = 4; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6
    s.render.resolution_percentage = int(scale * 100); s.render.film_transparent = alpha; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA' if alpha else 'RGB'
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = look; s.view_settings.exposure = exposure; s.render.filepath = path; s.render.threads_mode = 'AUTO'
    bpy.ops.render.render(write_still=True)

def rim(name, P, r, yf, yb, mat, h=.004):
    """the folded edge of the door skin, running back from the outline"""
    o = outline(P, r, 14); L = []
    for a, b in zip(o, np.roll(o, -1, 0)):
        n = max(1, int(np.hypot(*(b - a)) / h)); L += [a + (b - a) * t / n for t in range(n)]
    L = np.array(L); n = len(L); ys = [yf(L[:, 0], L[:, 1])]; yb = ys[0] + yb; ys = [ys[0], ys[0] * .5 + yb * .5, yb]
    V = np.concatenate([np.c_[L[:, 0], y, L[:, 1]] for y in ys]); i = np.arange(n); j = (i + 1) % n
    F = np.concatenate([np.c_[i + k * n, j + k * n, j + (k + 1) * n, i + (k + 1) * n] for k in range(2)]); o = mesh(name, V, F, ((V[:, 0] - M.X0) / (M.X1 - M.X0), (V[:, 2] - M.Z0) / (M.Z1 - M.Z0))); o.data.materials.append(mat); return o

# ---------------------------------------------------------------- the whole side of the truck
def side(paintcol, name, mudmap=None, h=.0018, badge_at=(.555, .603, .90, .140), x0=-.75, x1=2.15, caked=False):
    gap = lambda x, z: poly_sdf(GAP, x, z, .035); win = lambda x, z: poly_sdf(WIN, x, z, .03); win2 = lambda x, z: poly_sdf(WIN2, x, z, .03); arch = lambda x, z: np.hypot(x - ARCH[0], z - ARCH[1]) - ARCH[2]
    G = .0032
    def body(x, z):
        d = np.abs(gap(x, z)); o = out(x, z) - .020 * M.smooth(G + .0012, G - .0008, d) - .0012 * M.smooth(G + .003, G, d)
        c = np.hypot(x - HX, (z - HZ) / .62) - .056; o = o - .017 * M.smooth(.012, -.035, c)              # finger cup behind the handle
        f = np.where(x < -.002, np.clip(z - 1.09, 0, .099), 0); return o - (.10 - np.sqrt(np.clip(.01 - f * f, 0, 1)))    # top of the fender rolls over
    pillar = lambda x, z: poly_sdf([(-.09, 1.0), (-.055, 1.20), (.375, 1.80), (3.6, 1.80), (3.6, 1.0)], x, z)
    keep = lambda x, z: (arch(x, z) > -1e-6) & (win(x, z) > -1e-6) & (win2(x, z) > -1e-6) & ((pillar(x, z) < 1e-6) | (z < 1.187))
    levels = [(gap, [-G - .0015, -G + .001, G - .001, G + .0015]), (win, [0]), (win2, [0]), (arch, [0])]
    film = colr = hm = None
    if mudmap: film, colr, hm = image('film', mudmap['film'], False), image('col', mudmap['col']), image('h', mudmap['h'] / 10, False)
    P = paint(paintcol, film); b = sheet('body', x0, x1, SILL - .012, 1.80, h, body, levels, keep); b.data.materials.append(P)
    blk = plastic('#121416', .55, 0, film, .8, 'black'); rub = plastic('#0c0d0e', .7, 0, film, .55, 'rubber'); cr = chrome()
    # black sill along the bottom, and arch trim
    sillf = lambda x, z: .030 + .030 * np.sqrt(np.clip(1 - np.clip((z - (SILL - .035)) / .035, 0, 1) ** 2, 0, 1)) - .9 * np.clip(.30 - z, 0, 1) - .05 * sp(.40 - z, .01)
    s = sheet('sill', x0, x1, M.Z0, SILL, h, sillf, [(lambda x, z: arch(x, z) - .005, [0])], lambda x, z: arch(x, z) > .0049); s.data.materials.append(plastic('#1a1c1e', .62, .5, film, .75, 'sill'))
    a = np.linspace(-.25, math.pi, 90); tube('archtrim', [(ARCH[0] + (ARCH[2] - .002) * math.cos(t), -out(ARCH[0] + ARCH[2] * math.cos(t), ARCH[1] + ARCH[2] * math.sin(t)) + .004, ARCH[1] + (ARCH[2] - .002) * math.sin(t)) for t in a], .012, blk, False)
    dark = plastic('#0a0908', .95, 0, None, 1, 'dark'); q = mesh('liner', [(-1.6, .22, -.4), (2.6, .22, -.4), (2.6, .22, .9), (-1.6, .22, .9)], [(0, 1, 2, 3)]); q.data.materials.append(dark)
    R = lambda x, z: np.hypot(x - ARCH[0], z - ARCH[1] + .02); wall = lambda x, z: -.030 + .045 * np.sqrt(np.clip(1 - ((R(x, z) - .305) / .098) ** 2, 0, 1)) + .003 * (np.abs(R(x, z) - .30) < .004) + .0025 * (np.abs(R(x, z) - .36) < .003)
    ty = sheet('tyre', -1.02, -.18, .16, .76, .003, wall, (), lambda x, z: (R(x, z) > .208) & (R(x, z) < .402)); ty.data.materials.append(plastic('#141414', .8, .3, film, .9, 'tyrerubber'))
    rm = sheet('rim', -1.0, -.36, .16, .60, .003, lambda x, z: -.045 - .05 * M.smooth(.19, .10, R(x, z)) + .03 * M.smooth(.10, .06, R(x, z)), (), lambda x, z: R(x, z) < .215); rm.data.materials.append(plastic('#2a2c2e', .4, 0, film, .9, 'rim'))
    # glass, seals, belt strip
    gl = glass(film)
    for i, Wd in enumerate((WIN, WIN2)):
        g = sheet('glass%d' % i, min(p[0] for p in Wd) - .02, max(p[0] for p in Wd) + .02, 1.22, 1.71, .006, lambda x, z: out(x, z) - .016, (), lambda x, z, q=Wd: poly_sdf(q, x, z, .03) < .018); g.data.materials.append(gl)
        o = outline(Wd, .03); tube('seal%d' % i, [(x, -(out(x, z) - .008), z) for x, z in o], .0095, rub); o = outline(Wd, .03)
    for i, (xa, xb) in enumerate(((.075, 1.075), (1.165, 2.05))):
        o = rbox('belt%d' % i, (xb - xa, .012, .019), ((xa + xb) / 2, -(out((xa + xb) / 2, 1.243) + .002), 1.243), .005, blk)
    # windshield and hood, only ever glimpsed
    q = mesh('shield', [(-.08, .03, 1.20), (.37, .06, 1.80), (.37, 1.4, 1.80), (-.30, 1.4, 1.20)], [(0, 1, 2, 3)]); q.data.materials.append(plastic('#2b2a27', .35, 0, None, 1, 'shieldm')); q.visible_shadow = False
    q = mesh('hood', [(-1.6, .055, 1.187), (-.06, .058, 1.187), (-.06, 1.5, 1.23), (-1.6, 1.5, 1.20)], [(0, 1, 2, 3)]); q.data.materials.append(plastic('#8b7a62' if mudmap else paintcol, .8 if mudmap else .2, 0, None, 1, 'hoodp'))
    # door handle
    hz, hy = HZ, -out(HX, HZ)
    rbox('handle', (.205, .017, .031), (HX, hy - .026, hz), .0082, P, 6)
    for dx in (-.085, .085): rbox('post', (.030, .036, .026), (HX + dx, hy - .010, hz), .007, blk)
    # mirror
    mm = grubby() if mudmap else plastic('#141617', .42, 0, None, 1, 'mirror'); my = -out(.09, 1.30)
    rbox('m1', (.115, .185, .245), (.105, my - .185, 1.335), .034, mm, 8, (0, 0, math.radians(-13))); rbox('m2', (.06, .14, .045), (.105, my - .06, 1.265), .016, mm)
    for o in ('m1', 'm2'): bpy.data.objects[o].visible_shadow = False                                              # its shadow would sit on the headline
    bd = badge(name, badge_at[0], badge_at[1], badge_at[2], badge_at[3], plastic('#8d8170', .5, .4, None, 1, 'cakedchrome') if caked else cr)
    if mudmap is not None:
        import cv2
        hh = mudmap['h']
        def samp(x, z):
            a, c = M.px(x, z); return cv2.remap(hh, a.astype(np.float32), c.astype(np.float32), cv2.INTER_LINEAR)
        def mudd(x, z):
            d = np.abs(gap(x, z)); t = samp(x, z) / 1000 * 1.0; w = M.smooth(.0075, .0035, d + (samp(x + .013, z + .01) - .6) * .0007)
            c = np.hypot(x - HX, (z - HZ) / .62) - .056
            base = out(x, z) - .017 * M.smooth(.012, -.035, c); f = np.where(x < -.002, np.clip(z - 1.09, 0, .099), 0); base = base - (.10 - np.sqrt(np.clip(.01 - f * f, 0, 1)))
            return base + t - .0003 - w * .030
        edge = lambda x, z: keep(x, z) & (win(x, z) > .012) & (win2(x, z) > .012) & (arch(x, z) > .012)
        mo = sheet('mud', x0, x1, SILL + .001, 1.79, h * .85, mudd, (), lambda x, z: edge(x, z)); mm_ = mudmat(colr, hm); mo.data.materials.append(mm_)
        gm = sheet('mudglass', .09, 2.05, 1.245, 1.70, h * 1.2, lambda x, z: out(x, z) - .016 + (samp(x, z) - 1.05) / 1000, (), lambda x, z: (win(x, z) < -.010) | (win2(x, z) < -.010)); gm.data.materials.append(mm_)
        tm = sheet('mudtyre', -1.02, -.18, .16, .76, .0025, lambda x, z: wall(x, z) + (samp(x, z) - 1.6) / 1000, (), lambda x, z: (R(x, z) > .212) & (R(x, z) < .400)); tm.data.materials.append(mm_)
        sm = sheet('mudsill', x0, x1, .22, SILL - .001, h, lambda x, z: sillf(x, z) + (samp(x, z) - .9) / 1000, (), lambda x, z: arch(x, z) > .012); sm.data.materials.append(mm_)
    return bd

# ---------------------------------------------------------------- one door on its own, seen from outside
DOOR = [(0, SILL + .006), (0, 1.17), (.035, 1.235), (.43, 1.735), (1.10, 1.745), (XR, 1.20), (XR, SILL + .006)]
door = lambda x, z: poly_sdf(DOOR, x, z, .032)

def door_out(paintcol, name, mudmap=None, h=.0016):
    win = lambda x, z: poly_sdf(WIN, x, z, .03)
    cup = lambda x, z: .017 * M.smooth(.012, -.035, np.hypot(x - HX, (z - HZ) / .62) - .056)
    roll = lambda x, z: .006 * M.smooth(-.008, 0, door(x, z)) ** 2
    film = colr = hm = None
    if mudmap: film, colr, hm = image('film', mudmap['film'], False), image('col', mudmap['col']), image('h', mudmap['h'] / 10, False)
    P = paint(paintcol, film); f = lambda x, z: out(x, z) - cup(x, z) - roll(x, z)
    b = sheet('body', -.01, 1.13, .49, 1.76, h, f, [(door, [0, -.004]), (win, [0])], lambda x, z: (door(x, z) < 1e-6) & (win(x, z) > -1e-6)); b.data.materials.append(P)
    rim('edge', DOOR, .032, lambda x, z: -f(x, z), .075, P)
    blk = plastic('#121416', .55, 0, film, .8, 'black'); rub = plastic('#0c0d0e', .7, 0, film, .55, 'rubber')
    g = sheet('glass', .08, 1.08, 1.23, 1.71, .006, lambda x, z: out(x, z) - .016, (), lambda x, z: win(x, z) < .015); g.data.materials.append(glass(film))
    o = outline(WIN, .03); tube('seal', [(x, -(out(x, z) - .008), z) for x, z in o], .0095, rub); rbox('belt', (1.0, .012, .019), (.575, -(out(.575, 1.243) + .002), 1.243), .005, blk)
    hy = -out(HX, HZ); rbox('handle', (.205, .017, .031), (HX, hy - .026, HZ), .0082, P, 6)
    for dx in (-.085, .085): rbox('post', (.030, .036, .026), (HX + dx, hy - .010, HZ), .007, blk)
    mm = grubby() if mudmap else plastic('#141617', .42, 0, None, 1, 'mirror'); my = -out(.09, 1.30); rbox('m1', (.115, .185, .245), (.105, my - .185, 1.335), .034, mm, 8, (0, 0, math.radians(-13))); rbox('m2', (.06, .14, .045), (.105, my - .06, 1.265), .016, mm)
    for q in ('m1', 'm2'): bpy.data.objects[q].visible_shadow = False
    cr = chrome()
    if mudmap: cr = plastic('#8d8170', .5, .4, None, 1, 'cakedchrome')
    badge(name, .555, .603, .90, .140, cr)
    if mudmap:
        import cv2
        samp = lambda x, z: cv2.remap(mudmap['h'], *[a.astype(np.float32) for a in M.px(x, z)], cv2.INTER_LINEAR); mt = mudmat(colr, hm)
        o = sheet('mud', -.01, 1.13, .49, 1.76, h * .9, lambda x, z: f(x, z) + samp(x, z) / 1000 - .0003 - .02 * M.smooth(-.004, .001, door(x, z)), (), lambda x, z: (door(x, z) < 0) & (win(x, z) > .012)); o.data.materials.append(mt)
        o = sheet('mudglass', .09, 1.07, 1.245, 1.70, h, lambda x, z: out(x, z) - .016 + (samp(x, z) - 1.05) / 1000, (), lambda x, z: win(x, z) < -.010); o.data.materials.append(mt)

# ---------------------------------------------------------------- the same door from the driver's seat (mirrored, so the front is on the right)
def door_in(paintcol, dirty=False, seed=5):
    mx = lambda P: [(XR - x, z) for x, z in P][::-1]; D, WN = mx(DOOR), mx(WIN); dr = lambda x, z: poly_sdf(D, x, z, .032); win = lambda x, z: poly_sdf(WN, x, z, .03)
    rng = np.random.default_rng(seed); film = colr = hm = None; mm = None
    if dirty:
        zz, xx = np.mgrid[0:M.H, 0:M.W].astype(np.float32); X, Z = M.X0 + xx / 1000, M.Z1 - zz / 1000; mm = M.make(seed, amount=.85); boots = M.smooth(.80, .56, Z + .16 * (M.noise(rng, 120, 4) - .5) * 2)
        mm['h'] = mm['h'] - 3.2 * (1 - boots) - .5; dust = .16 + .42 * M.noise(rng, 160, 5) * M.noise(rng, 14, 3) * 2; film_a = np.clip(dust + boots * .55, 0, .92)
        nose = np.zeros((M.H, M.W), np.float32); import cv2                                              # a dog has had its nose on the glass
        for _ in range(30):
            a, b = M.px(rng.normal(.42, .13), rng.normal(1.40, .05)); cv2.ellipse(nose, (int(a), int(b)), (int(rng.integers(12, 26)), int(rng.integers(9, 18))), float(rng.integers(0, 180)), 0, 360, float(rng.uniform(.35, .8)), int(rng.integers(3, 9)), cv2.LINE_AA)
        nose = cv2.GaussianBlur(nose, (0, 0), 2.5) * (.4 + 1.1 * M.noise(rng, 10, 3)); film_a = np.maximum(film_a, np.where(Z > 1.25, nose * .75, 0))
        film, colr, hm = image('film', film_a.astype(np.float32), False), image('col', mm['col']), image('h', mm['h'] / 10, False)
    trimP = [(.060, .560), (.060, 1.215), (1.060, 1.215), (1.060, 1.15), (1.066, .560)]; trim = lambda x, z: poly_sdf(trimP, x, z, .05)
    S = lambda a, b, v: M.smooth(a, b, v)
    box = lambda x, z, cx, cz, hx, hz, r: np.hypot(np.maximum(np.abs(x - cx) - hx + r, 0), np.maximum(np.abs(z - cz) - hz + r, 0)) + np.minimum(np.maximum(np.abs(x - cx) - hx + r, np.abs(z - cz) - hz + r), 0) - r
    pocket = lambda x, z: box(x, z, .43, .675, .30, .062, .03); arm = lambda x, z: box(x, z, .50, .905, .37, .040, .036); spk = lambda x, z: np.hypot(x - .895, z - .690) - .088; ins = lambda x, z: box(x, z, .56, 1.055, .435, .062, .03); pull = lambda x, z: box(x, z, .36, .905, .125, .019, .017)
    def f(x, z):
        o = .030 * np.sqrt(np.clip(1 - np.clip(1 + trim(x, z) / .030, 0, 1) ** 2, 0, 1)) + .008 * np.exp(-((z - 1.12) / .10) ** 2)
        o = o - .006 * S(.004, -.006, ins(x, z)); o = o + .070 * np.sqrt(np.clip(1 - np.clip(1 + arm(x, z) / .036, 0, 1) ** 2, 0, 1)) - .034 * S(.004, -.006, pull(x, z))
        lip = box(x, z, .43, .655, .325, .088, .045); o = o + .036 * S(.004, -.026, lip) - .058 * S(.002, -.010, pocket(x, z)) * S(.60, .66, z) ** .5
        o = o + .007 * S(.012, .004, np.abs(spk(x, z) - .004)) - .004 * S(0, -.005, spk(x, z)); return o
    blk = plastic('#3b3e40', .55, .55, film, 1, 'trim'); P = paint(paintcol, film)
    sh = sheet('shell', -.01, 1.13, .49, 1.76, .0022, lambda x, z: -.004 - .006 * S(-.008, 0, dr(x, z)) ** 2, [(dr, [0]), (win, [0])], lambda x, z: (dr(x, z) < 1e-6) & (win(x, z) > -1e-6)); sh.data.materials.append(P)
    rim('edge', D, .032, lambda x, z: .010 + 0 * x, .09, P)
    tr = sheet('trim', .05, 1.075, .55, 1.225, .0016, f, [(trim, [0]), (pocket, [0, -.010]), (spk, [0])], lambda x, z: trim(x, z) < 1e-6); tr.data.materials.append(blk)
    # cloth insert
    cl = Mat('cloth'); cl.set(Base_Color=hex2lin('#7d8280'), Roughness=.95, Sheen_Weight=.5); w = cl.node('ShaderNodeTexWave', _Scale=210, _Distortion=1.5); g = cl.node('ShaderNodeNewGeometry'); cl.link(g.outputs['Position'], w.inputs['Vector']); bb = cl.node('ShaderNodeBump', _Strength=.35, _Distance=.001); cl.link(w.outputs[0], bb.inputs['Height']); cl.link(bb.outputs[0], cl.b.inputs['Normal'])
    if film: dusty(cl, film)
    q = sheet('insert', .12, 1.0, .985, 1.125, .003, lambda x, z: f(x, z) + .0012, (), lambda x, z: ins(x, z) < -.004); q.data.materials.append(cl.m)
    tube('stitch', [(x, -(f(x, z) + .002), z) for x, z in outline([(.128, .996), (.128, 1.114), (.992, 1.114), (.992, .996)], .028)], .0011, plastic('#d8a21a', .8, 0, None, 1, 'thread'))
    # speaker holes
    sp_ = plastic('#070707', .9, 0, None, 1, 'hole'); pts = [(.895 + .0085 * (i + .5 * (j % 2)), .690 + .0074 * j) for i in range(-11, 12) for j in range(-12, 13)]; pts = [(x, z) for x, z in pts if np.hypot(x - .895, z - .69) < .078]
    V, F = [], []
    for x, z in pts:
        k = len(V); V += [(x + .0025 * math.cos(t), -(f(np.array(x), np.array(z)) + .0006), z + .0025 * math.sin(t)) for t in np.arange(8) * math.pi / 4]; F.append(range(k, k + 8))
    o = mesh('holes', np.array(V, float), np.array([list(r) for r in F]), None, False); o.data.materials.append(sp_)
    # lever, lock, window switches, seals, glass
    cr = chrome(); sat = plastic('#3a3c3e', .35, 0, film, .7, 'switch'); rbox('bezel', (.150, .020, .060), (.845, -.040, 1.055), .012, sat, 6); rbox('lever', (.105, .016, .030), (.835, -.056, 1.055), .0075, cr, 6)
    for i in range(4): rbox('sw', (.030, .012, .017), (.60 + .040 * i, -.100, .925), .0045, sat, 4, (math.radians(-28), 0, 0))
    rub = plastic('#0c0d0e', .7, 0, film, .6, 'rubber'); tube('seal', [(x, .004, z) for x, z in outline(WN, .03)], .0105, rub); tube('weather', [(x, -.002, z) for x, z in outline([(x + (.56 - x) * .034, z + (1.1 - z) * .034) for x, z in D], .03)], .0075, rub)
    gm = Mat('gl'); gm.set(Base_Color=(.55, .60, .60, 1), Roughness=.02, Transmission_Weight=.0, Alpha=.40, Coat_Weight=1); 
    if film: dusty(gm, film)
    g = sheet('glass', .03, 1.09, 1.23, 1.71, .006, lambda x, z: -.012 + 0 * x, (), lambda x, z: win(x, z) < .015); g.data.materials.append(gm.m)
    if not dirty: return
    import cv2
    samp = lambda x, z: cv2.remap(mm['h'], *[a.astype(np.float32) for a in M.px(x, z)], cv2.INTER_LINEAR); mt = mudmat(colr, hm)
    o = sheet('mud', .05, 1.075, .55, 1.0, .0015, lambda x, z: f(x, z) + samp(x, z) / 1000 - .0003, (), lambda x, z: trim(x, z) < -.004); o.data.materials.append(mt)
    o = sheet('mudshell', -.01, 1.13, .49, .9, .002, lambda x, z: -.004 + samp(x, z) / 1000, (), lambda x, z: (dr(x, z) < -.004) & (trim(x, z) > .004)); o.data.materials.append(mt)
    # coffee, from the armrest down
    co = Mat('coffee'); co.set(Base_Color=hex2lin('#3b1f0d'), Roughness=.22, Coat_Weight=.6)
    def drip(x0, z0, z1, r):
        t = np.linspace(0, 1, 40); x = x0 + np.cumsum(rng.normal(0, .0005, 40)); z = z0 + (z1 - z0) * t; p = [(a, -(f(np.array(a), np.array(b)) + .0004), b) for a, b in zip(x, z)]; o = tube('drip', p, r, co.m, False); o.data.use_fill_caps = True
        for s_, k in zip(o.data.splines[0].points, np.r_[np.linspace(1, .55, 36), .9, 1.25, 1.2, .8]): s_.radius = k
    for x0, z1, r in ((.705, .60, .0032), (.722, .72, .0026), (.690, .78, .0022), (.742, .66, .0021)): drip(x0, .868, z1, r)
    # hair and crumbs
    hair = bpy.data.curves.new('hair', 'CURVE'); hair.dimensions = '3D'; hair.bevel_depth = .00017; hair.bevel_resolution = 0
    for _ in range(1100):
        x, z = rng.uniform(.10, 1.0), rng.choice([rng.normal(1.055, .035), rng.uniform(.88, .95), rng.uniform(.60, 1.18)], p=[.55, .25, .20]); a = rng.uniform(0, math.pi); L = rng.uniform(.014, .042); k = rng.normal(0, 13); n = 7; s_ = hair.splines.new('POLY'); s_.points.add(n - 1)
        for i in range(n):
            t = (i / (n - 1) - .5) * L; xx_, zz_ = x + t * math.cos(a) - k * t * t * math.sin(a), z + t * math.sin(a) + k * t * t * math.cos(a); s_.points[i].co = (xx_, -(f(np.array(xx_), np.array(zz_)) + .0016 + .003 * rng.random()), zz_, 1)
    o = bpy.data.objects.new('hair', hair); bpy.context.scene.collection.objects.link(o); hair.materials.append(plastic('#d9cfbd', .5, 0, None, 1, 'hairm'))
    tan_ = [plastic(c, .8, 0, None, 1, 'crumb') for c in ('#c08a3e', '#a86a28', '#d8b06a', '#6d4a2a')]
    for _ in range(90):
        x = rng.uniform(.16, .84); w_ = rng.random() < .55; z, y = (.944, rng.uniform(-.085, -.045)) if w_ else (rng.uniform(.618, .632), rng.uniform(-.052, -.02)); r = rng.uniform(.0018, .0062); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(x if w_ else .14 + (x - .16) * .85, y, z)); c = bpy.context.object; c.scale = (rng.uniform(.6, 1.5), rng.uniform(.6, 1.2), rng.uniform(.5, .9)); c.rotation_euler = rng.uniform(0, 6, 3); c.data.materials.append(tan_[int(rng.integers(0, 4))])
    # a crushed cup and a receipt left in the pocket
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=.031, radius2=.041, depth=.105, location=(.30, -.030, .690), rotation=(.10, .30, 0)); c = bpy.context.object
    v = np.empty(len(c.data.vertices) * 3, np.float32); c.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); v[:, 1] *= .62; c.data.vertices.foreach_set('co', v.ravel()); c.data.materials.append(plastic('#e8e2d6', .7, 0, None, 1, 'cup'))
    n = 26; gx, gz = np.meshgrid(np.linspace(0, .085, n), np.linspace(0, .15, n)); wav = .006 * np.sin(gx * 90 + gz * 30) + .004 * np.sin(gz * 120); V = np.stack([.50 + gx + .10 * gz, -.030 + wav, .60 + gz], -1).reshape(-1, 3); i = np.arange(n * n).reshape(n, n); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); o = mesh('receipt', V, F); o.data.materials.append(plastic('#f2efe6', .8, 0, None, 1, 'paper'))

# ---------------------------------------------------------------- close-ups for the services strip
def closeup(paintcol, look, mudmap=None, seed=2):
    """the handle corner of the door: mud, foam, gloss or beads"""
    import cv2
    gap = lambda x, z: poly_sdf(GAP, x, z, .035); G = .0032; rng = np.random.default_rng(seed)
    cup = lambda x, z: .017 * M.smooth(.012, -.035, np.hypot(x - HX, (z - HZ) / .62) - .056)
    f = lambda x, z: out(x, z) - .020 * M.smooth(G + .0012, G - .0008, np.abs(gap(x, z))) - cup(x, z)
    film = image('film', mudmap['film'], False) if look == 'mud' else None; X0, X1, Zb, Zt = .02, 1.62, .66, 1.235
    P = paint(paintcol, film); b = sheet('body', X0, X1, Zb, Zt, .0014, f, [(gap, [-G - .0015, -G + .001, G - .001, G + .0015])]); b.data.materials.append(P)
    hy = -out(HX, HZ); rbox('handle', (.205, .017, .031), (HX, hy - .026, HZ), .0082, P, 6); blk = plastic('#121416', .5)
    for dx in (-.085, .085): rbox('post', (.030, .036, .026), (HX + dx, hy - .010, HZ), .007, blk)
    q = mesh('behind', [(-1, .1, 0), (3, .1, 0), (3, .1, 2), (-1, .1, 2)], [(0, 1, 2, 3)]); q.data.materials.append(plastic('#050505', 1))
    if look == 'mud':
        samp = lambda x, z: cv2.remap(mudmap['h'], *[a.astype(np.float32) for a in M.px(x, z)], cv2.INTER_LINEAR)
        o = sheet('mud', X0, X1, Zb, Zt, .0013, lambda x, z: out(x, z) - cup(x, z) + samp(x, z) / 1000 - .0003 - .03 * M.smooth(.0075, .0035, np.abs(gap(x, z)) + (samp(x + .013, z + .01) - .6) * .0007)); o.data.materials.append(mudmat(image('col', mudmap['col']), image('h', mudmap['h'] / 10, False)))
    if look in ('foam', 'beads'):
        s = 1250; w, h = int((X1 - X0) * s), int((Zt - Zb) * s); hh = np.zeros((h, w), np.float32)
        def dome(cx, cy, r, k, sq=1.0, add=False):
            R = int(r) + 2; X, Y = int(cx), int(cy); y0, y1, x0, x1 = max(0, Y - R), min(h, Y + R + 1), max(0, X - R), min(w, X + R + 1)
            if y0 >= y1 or x0 >= x1: return
            yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); d = np.hypot(xx - cx, (yy - cy) / sq) / r; v = k * r * np.sqrt(np.clip(1 - d * d, 0, 1)); hh[y0:y1, x0:x1] = np.maximum(hh[y0:y1, x0:x1], v)
        if look == 'foam':
            n1 = M.noise(rng, 170, 4, (h, w)); n2 = M.noise(rng, 34, 4, (h, w))
            for _ in range(30000): dome(rng.uniform(0, w), rng.uniform(0, h), 2 * 5 ** (rng.random() ** 2.2), .60)
            for _ in range(75):
                x = rng.uniform(0, w); y = rng.uniform(-h * .2, h * .7); l = rng.uniform(90, 420); r = rng.uniform(5, 13)
                for t in np.linspace(0, 1, int(l / 2)): dome(x + 3 * math.sin(t * 5 + x), y + l * t, r * (.45 + .55 * t), .95, 1.2)
            hh = cv2.GaussianBlur(hh, (0, 0), 1.3) + (n1 - .37) * 30 + (n2 - .5) * 12; hh = hh / s * .9; e = 0
        else:
            pts = []; grid = {}
            for _ in range(90000):
                r = 1.2 * 10 ** (rng.random() ** 1.7); x, y = rng.uniform(0, w), rng.uniform(0, h); c = (int(x // 30), int(y // 30))
                if all(np.hypot(x - a, y - b) > (r + k) * 1.10 for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b, k in grid.get((c[0] + i, c[1] + j), [])): grid.setdefault(c, []).append((x, y, r)); dome(x, y, r, .80, 1 + .015 * r)
            hh = np.where(hh > 0, hh, -2) / s; hh = cv2.GaussianBlur(hh, (0, 0), .7); e = 0
        samp = lambda x, z: cv2.remap(hh.astype(np.float32), ((x - X0) * s).astype(np.float32), ((Zt - z) * s).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        o = sheet('top', X0, X1, Zb, Zt, .0012 if look == 'foam' else .00085, lambda x, z: out(x, z) - cup(x, z) * (.6 if look == 'foam' else 1) + samp(x, z) - .0003 - (0 if look == 'foam' else .02 * M.smooth(.006, .004, np.abs(gap(x, z)))))
        if look == 'foam':
            m = Mat('foam'); m.set(Base_Color=(.90, .95, 1, 1), Roughness=.6, Subsurface_Weight=.25, Subsurface_Scale=.004, Subsurface_Radius=(1, 1, 1)); v = m.node('ShaderNodeTexVoronoi', _Scale=420, feature='SMOOTH_F1'); g = m.node('ShaderNodeNewGeometry'); m.link(g.outputs['Position'], v.inputs['Vector']); bb = m.node('ShaderNodeBump', _Strength=.55, _Distance=.0016, invert=True); m.link(v.outputs['Distance'], bb.inputs['Height']); m.link(bb.outputs[0], m.b.inputs['Normal'])
            for _ in range(70):                                                                       # a little on the handle too
                x = HX + rng.uniform(-.10, .10); bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=rng.uniform(.006, .015), location=(x, hy - .030 + rng.normal(0, .004), HZ + .014 + rng.normal(0, .004))); c = bpy.context.object; c.data.polygons.foreach_set('use_smooth', [True] * len(c.data.polygons)); c.data.materials.append(m.m)
        else:
            m = Mat('water'); m.set(Base_Color=(1, 1, 1, 1), Roughness=0, IOR=1.33, Transmission_Weight=1)
        o.data.materials.append(m.m)
        if look == 'beads': o.visible_shadow = False

def cloth():
    """the folded microfibre you wipe with"""
    import cv2
    rng = np.random.default_rng(8); n = 1000; big = M.noise(rng, 420, 2, (n, n)); fib = M.noise(rng, 4, 1, (n, n)); mid = M.noise(rng, 120, 2, (n, n))
    s = lambda a, x, z: cv2.remap(a, ((x + .1) / .2 * n).astype(np.float32), ((z + .1) / .2 * n).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) - .5
    bx = lambda x, z, hx, hz, r: np.hypot(np.maximum(np.abs(x) - hx + r, 0), np.maximum(np.abs(z) - hz + r, 0)) + np.minimum(np.maximum(np.abs(x) - hx + r, np.abs(z) - hz + r), 0) - r
    L = [(0, 0, .088, .076), (.004, .006, .084, .070), (-.006, .016, .076, .058)]                       # three folds, each a little short of the last
    def f(x, z):
        x2, z2 = x + s(big, x, z) * .012, z + s(big, z, x) * .012 + .05 * x * x; o = 0
        for cx, cz, hx, hz in L: d = bx(x2 - cx, z2 - cz, hx, hz, .012); o = o + .0085 * np.sqrt(np.clip(1 - np.clip(1 + d / .0055, 0, 1) ** 2, 0, 1)) - .0016 * np.exp(-((d + .0095) / .0013) ** 2)
        return o + s(big, x, z) * .010 + s(mid, x, z) * .003 + s(fib, x, z) * .0009
    m = Mat('cloth'); m.set(Base_Color=hex2lin('#f7b500'), Roughness=1, Sheen_Weight=.6, Sheen_Roughness=.4)
    o = sheet('cloth', -.1, .1, -.1, .1, .0004, f, (), lambda x, z: bx(x + s(big, x, z) * .012, z + s(big, z, x) * .012 + .05 * x * x, .088, .076, .012) < 0, uvmap=False); o.data.materials.append(m.m)
