"""Small helpers shared by every picture: noise, materials, mesh building, camera, light, render."""
import bpy, math, os, sys, numpy as np, cv2, warnings
from mathutils import Matrix, Vector
warnings.filterwarnings('ignore'); HERE = os.path.dirname(os.path.abspath(__file__)); PI = math.pi
def lin(h):
    c = [int(h.lstrip('#')[i:i+2], 16)/255 for i in (0, 2, 4)]; return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c)+(1.,)
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def fbm(h, w, lo, hi=None, seed=0, slope=1.8, ax=(1, 1)):
    """tileable noise, 0..1, feature sizes from `lo` px down to `hi` px. ax stretches it (y, x)."""
    r = np.random.default_rng(seed); fy = np.fft.fftfreq(h)[:, None]*ax[0]; fx = np.fft.rfftfreq(w)[None]*ax[1]; f = np.sqrt(fy*fy+fx*fx)+1e-9
    a = np.where(f < 1/lo, 0, f**-slope)*(1 if hi is None else np.exp(-(f*hi)**2)); s = np.fft.irfft2(np.fft.rfft2(r.standard_normal((h, w)))*a, s=(h, w)); s = (s-s.mean())/s.std(); return np.clip(s*.18+.5, 0, 1).astype(np.float32)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.world = bpy.data.worlds.new('w'); return s
class Mat:
    """node material with short names: m.n('ShaderNodeTexNoise', Scale=4), m.l(a, b)"""
    def __init__(m, name, **k): m.m = bpy.data.materials.new(name); m.m.use_nodes = True; m.t = m.m.node_tree; m.b = m.t.nodes['Principled BSDF']; m.o = m.t.nodes['Material Output']; m.set(**k)
    def set(m, **k):
        for a, v in k.items(): m.b.inputs[a.replace('_', ' ')].default_value = v
        return m
    def n(m, kind, _in=None, **k):
        x = m.t.nodes.new(kind)
        for a, v in k.items():
            if a[0] == '_' or hasattr(x, a): setattr(x, a.lstrip('_'), v)
            else: x.inputs[a.replace('_', ' ')].default_value = v
        for a, v in (_in or {}).items(): m.l(v, x.inputs[a])
        return x
    def l(m, a, b): m.t.links.new(a if isinstance(a, bpy.types.NodeSocket) else a.outputs[0], b if isinstance(b, bpy.types.NodeSocket) else m.b.inputs[b]); return m
    def math(m, op, a, b=None, c=None, clamp=False):
        x = m.t.nodes.new('ShaderNodeMath'); x.operation = op; x.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: m.l(v, x.inputs[i])
        return x.outputs[0]
    def noise(m, vec, scale, detail=5, rough=.6, dist=0, dim='3D'): x = m.n('ShaderNodeTexNoise', Scale=scale, Detail=detail, Roughness=rough, Distortion=dist, noise_dimensions=dim); m.l(vec, x.inputs['Vector']); return x.outputs[0]
    def ramp(m, f, *stops):
        x = m.n('ShaderNodeValToRGB'); e = x.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for i, (p, c) in enumerate(stops): e[i].position = p; e[i].color = lin(c) if isinstance(c, str) else (c, c, c, 1)
        m.l(f, x.inputs[0]); return x.outputs[0]
    def mix(m, f, a, b):
        x = m.n('ShaderNodeMix', data_type='RGBA'); i = [q for q in x.inputs if q.enabled]
        for s, v in zip(i, (f, a, b)):
            if isinstance(v, bpy.types.NodeSocket): m.l(v, s)
            else: s.default_value = lin(v) if isinstance(v, str) else v
        return [q for q in x.outputs if q.enabled][0]
    def bump(m, h, dist=.001, strength=1., normal=None):
        x = m.n('ShaderNodeBump', Distance=dist, Strength=strength); m.l(h, x.inputs['Height'])
        if normal is not None: m.l(normal, x.inputs['Normal'])
        return x.outputs[0]
    def geo(m, what='Position'): return m.n('ShaderNodeNewGeometry').outputs[what]
    def co(m, what='Object'): return m.n('ShaderNodeTexCoord').outputs[what]
    def map(m, vec, scale=(1, 1, 1), rot=(0, 0, 0), loc=(0, 0, 0)): x = m.n('ShaderNodeMapping'); x.inputs['Scale'].default_value = scale; x.inputs['Rotation'].default_value = rot; x.inputs['Location'].default_value = loc; m.l(vec, x.inputs[0]); return x.outputs[0]
def image(name, a, data=False):
    """numpy (h, w) or (h, w, 3) 0..1, row 0 at the TOP. data=False means the numbers are linear colour"""
    a = np.atleast_3d(a).astype(np.float32); h, w = a.shape[:2]; a = np.repeat(a, 3, 2) if a.shape[2] == 1 else a; im = bpy.data.images.new(name, w, h, float_buffer=True); im.colorspace_settings.name = 'Non-Color' if data else 'Linear Rec.709'
    im.pixels.foreach_set(np.dstack([a, np.ones((h, w), np.float32)])[::-1].ravel()); im.update(); im.pack(); return im
def mesh(name, V, F, mat=None, uv=None, smooth=True):
    V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); me = bpy.data.meshes.new(name); k = F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32))
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    if uv is not None: me.uv_layers.new(name='uv').data.foreach_set('uv', np.asarray(uv, np.float32)[F.ravel()].ravel())
    me.update(calc_edges=True); me.validate(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o
def grid(h, w, wrap=False):
    i = np.arange(h*w).reshape(h, w); i = np.concatenate([i, i[:, :1]], 1) if wrap else i; return np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
def tube(name, pts, rad, mat=None, seg=40, flat=1.):
    """a round bar along pts (n, 3) with radius per point"""
    P = np.asarray(pts, float); R = np.broadcast_to(np.asarray(rad, float), len(P)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; u = np.cross(T[0], [0, 0, 1.]); u = np.cross(T[0], [0, 1., 0]) if np.linalg.norm(u) < 1e-3 else u; rows = []; a = np.linspace(0, 2*PI, seg, False)
    for p, t, r in zip(P, T, R): u = u-t*(u@t); u /= np.linalg.norm(u); v = np.cross(t, u); rows.append(p+r*(np.cos(a)[:, None]*u+np.sin(a)[:, None]*v*flat))
    V = np.concatenate(rows); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); uv = np.stack([np.tile(np.arange(seg)/seg, len(P)), np.repeat(L, seg)], 1); return mesh(name, V, grid(len(P), seg, True), mat, uv)
def lathe(name, prof, mat=None, seg=48): pr = np.asarray(prof, float); a = np.linspace(0, 2*PI, seg, False); V = np.stack([np.outer(pr[:, 0], np.cos(a)), np.outer(pr[:, 0], np.sin(a)), np.repeat(pr[:, 1:2], seg, 1)], -1).reshape(-1, 3); return mesh(name, V, grid(len(pr), seg, True), mat)
def rock(n=5, seed=0, rough=.35, squash=(1, 1, 1)):
    """one lump: a bumpy ball about 1 across"""
    import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=n, radius=.5); from mathutils import noise as N; r = np.random.default_rng(seed); off = Vector(r.uniform(-50, 50, 3))
    cuts = [(Vector(r.normal(size=3)).normalized(), r.uniform(.24, .42)) for _ in range(9)]
    for v in bm.verts:
        for d, k in cuts:
            q = v.co.dot(d)
            if q > k: v.co -= d*(q-k)*.9
        v.co *= 1+rough*(N.fractal(v.co*2.3+off, .75, 2.2, 6)*.62+.10*N.noise(v.co*13+off)); v.co = Vector((v.co.x*squash[0], v.co.y*squash[1], v.co.z*squash[2]))
    me = bpy.data.meshes.new(f'rock{seed}'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); return me
def scatter(protos, P, S, mat, seed=0, name='bits'):
    r = np.random.default_rng(seed); col = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(col)
    for me in protos:
        if not me.materials: me.materials.append(mat)
    for p, s in zip(P, S): o = bpy.data.objects.new(name, protos[r.integers(len(protos))]); o.location = p; o.rotation_euler = r.uniform(0, 6.283, 3); o.scale = (s, s, s); col.objects.link(o)
    return col
def camera(loc, look, lens=50, w=1600, h=900, shift=(0, 0), fstop=None, focus=None, ortho=None, roll=None):
    s = bpy.context.scene; c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; o.location = loc; d = Vector(look)-Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler() if roll is None else roll; c.lens = lens; c.sensor_width = 36; c.sensor_fit = 'HORIZONTAL'; c.shift_x, c.shift_y = shift; c.clip_end = 2000; s.render.resolution_x = w; s.render.resolution_y = h
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus or d.length
    return o
def sun(to_sun, power, col, size=.6): l = bpy.data.lights.new('sun', 'SUN'); l.energy = power; l.color = col[:3]; l.angle = math.radians(size); o = bpy.data.objects.new('sun', l); o.rotation_euler = Vector(to_sun).to_track_quat('Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def area(loc, look, size, power, col=(1, 1, 1), hide=True): l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = power; l.color = col[:3]; o = bpy.data.objects.new('a', l); o.location = loc; o.rotation_euler = (Vector(loc)-Vector(look)).to_track_quat('Z', 'Y').to_euler(); o.visible_camera = not hide; bpy.context.scene.collection.objects.link(o); return o
def sky(*stops, strength=1., seen=None, show=1.):
    """dawn, bottom to top: (elevation in degrees, '#colour')"""
    w = bpy.context.scene.world; w.use_nodes = True; t = w.node_tree; g = t.nodes.new('ShaderNodeTexCoord'); x = t.nodes.new('ShaderNodeSeparateXYZ'); r = t.nodes.new('ShaderNodeValToRGB'); a = t.nodes.new('ShaderNodeMath'); a.operation = 'ARCSINE'; m = t.nodes.new('ShaderNodeMapRange'); m.inputs[1].default_value = -PI/2; m.inputs[2].default_value = PI/2; t.links.new(g.outputs['Generated'], x.inputs[0]); t.links.new(x.outputs['Z'], a.inputs[0]); t.links.new(a.outputs[0], m.inputs[0]); t.links.new(m.outputs[0], r.inputs[0]); e = r.color_ramp.elements; r.color_ramp.interpolation = 'EASE'
    while len(e) < len(stops): e.new(.5)
    for i, (d, c) in enumerate(stops): e[i].position = (d+90)/180; e[i].color = lin(c)
    b = t.nodes['Background']; b.inputs[1].default_value = strength; t.links.new(r.outputs[0], b.inputs[0])
    if seen:      # what the camera sees can differ from what lights the scene
        r2 = t.nodes.new('ShaderNodeValToRGB'); r2.color_ramp.interpolation = 'EASE'; e = r2.color_ramp.elements; t.links.new(m.outputs[0], r2.inputs[0])
        while len(e) < len(seen): e.new(.5)
        for i, (d, c) in enumerate(seen): e[i].position = (d+90)/180; e[i].color = lin(c)
        b2 = t.nodes.new('ShaderNodeBackground'); b2.inputs[1].default_value = show; t.links.new(r2.outputs[0], b2.inputs[0]); lp = t.nodes.new('ShaderNodeLightPath'); x = t.nodes.new('ShaderNodeMixShader'); t.links.new(lp.outputs['Is Camera Ray'], x.inputs[0]); t.links.new(b.outputs[0], x.inputs[1]); t.links.new(b2.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], t.nodes['World Output'].inputs[0])
def render(path, samples=64, scale=1., alpha=False, noise=.02, bounces=6, dice=1., seed=0):
    s = bpy.context.scene; c = s.cycles; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = noise; c.adaptive_min_samples = min(16, samples); c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'; c.max_bounces = bounces; c.diffuse_bounces = 4; c.glossy_bounces = 4; c.transmission_bounces = 6; c.transparent_max_bounces = 16; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False; c.dicing_rate = dice; c.offscreen_dicing_scale = 8; c.seed = seed
    s.render.resolution_percentage = int(round(scale*100)); s.render.film_transparent = alpha; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_mode = 'RGBA' if alpha else 'RGB'; s.render.image_settings.color_depth = '16'; s.render.use_persistent_data = False; s.render.filepath = path; s.render.threads_mode = 'AUTO'
    if os.environ.get('CROP'): s.render.use_border = s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_min_y, s.render.border_max_x, s.render.border_max_y = map(float, os.environ['CROP'].split(','))      # look at one corner at full size
    import time; t = time.time(); bpy.ops.render.render(write_still=True); print(f'{os.path.basename(path)} {time.time()-t:.0f}s', flush=True)
