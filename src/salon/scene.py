"""Render settings, lights, surface and the stamped steel ring."""
import bpy, math, numpy as np
from hair import *

def reset(world=(.62, .74, .82), strength=.55):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; s.render.threads_mode = 'AUTO'
    c.use_denoising = True
    try: c.denoiser = 'OPENIMAGEDENOISE'
    except Exception as e: print('denoiser', e)
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.max_bounces = 12; c.transmission_bounces = 9; c.glossy_bounces = 5; c.diffuse_bounces = 3; c.transparent_max_bounces = 6; c.sample_clamp_indirect = 4; c.caustics_reflective = False; c.caustics_refractive = False
    s.cycles_curves.shape = 'RIBBONS'; s.cycles_curves.subdivisions = 2; s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (*world, 1); bg.inputs[1].default_value = strength; return s

def area(loc, to, size, power, col=(1, 1, 1), spread=180):
    from mathutils import Vector
    d = bpy.data.lights.new('a', 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = size; d.energy = power; d.color = col; d.spread = math.radians(spread); o = bpy.data.objects.new('a', d); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o

def cam(center, height_cm, res, tilt=0., dist=90., roll=0.):
    """looks straight down (tilt in degrees leans it back); height_cm is how much of the surface the picture is tall"""
    s = bpy.context.scene; c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; t = math.radians(tilt); c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; c.lens = 24 * dist / height_cm; c.clip_end = 500
    o.location = (center[0], center[1] - dist * math.sin(t), dist * math.cos(t)); o.rotation_euler = (t, 0, math.radians(roll)); s.render.resolution_x, s.render.resolution_y = res; return o

def pbr(name, col, rough=.5, metal=0., **k):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col[:3], 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    for i, v in k.items(): b.inputs[i.replace('_', ' ')].default_value = v
    return m

def surface(col, catcher=False, size=140):
    bpy.ops.mesh.primitive_plane_add(size=size); o = bpy.context.object; m = pbr('surface', lin(col) if isinstance(col, str) else col, .62); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 900; n.inputs['Detail'].default_value = 3; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .12; bp.inputs['Distance'].default_value = .02; nt.links.new(n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    o.data.materials.append(m); o.is_shadow_catcher = catcher; return o

def render(path, scale=1., spp=48, alpha=False, noise=.02, exposure=0.):
    s = bpy.context.scene; s.render.resolution_percentage = int(100 * scale); s.cycles.samples = spp; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = noise; s.render.film_transparent = alpha; s.view_settings.exposure = exposure
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA' if alpha else 'RGB'; s.render.filepath = path; bpy.ops.render.render(write_still=True)

RI, RO, TOP = 2.05, 3.60, .30            # the ring, in centimetres
def stamp(name, px=130, span=238, h=.80):
    """the name as a picture wrapped flat: across is the angle, down is from the outer edge in. Long names go on two rows"""
    from PIL import Image, ImageDraw, ImageFont; import os
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'GravitasOne.ttf'); rm = (RI + RO) / 2; W, H = int(TAU * rm * px), int((RO - RI) * px); im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); tr = .06; name = ' '.join(name.upper().split()) if '|' not in name else name.upper()
    def wide(t, cm): F = ImageFont.truetype(f, max(4, int(cm * px / .70))); return F, sum(F.getlength(c) for c in t) + tr * cm * px * (len(t) - 1)
    def fit(t, cm, r): room = math.radians(span) * r * px * rm / r; return min(cm, cm * room / wide(t, cm)[1])
    rows = [t.strip() for t in name.split('|')][:2]; k = fit(rows[0], h, rm)
    if len(rows) == 1 and k < .50 and ' ' in name:
        w = name.split(' '); rows = max(([' '.join(w[:i]), ' '.join(w[i:])] for i in range(1, len(w))), key=lambda t: min(fit(t[0], .56, rm), fit(t[1], .56, rm)))
    k = [fit(rows[0], h, rm)] if len(rows) == 1 else [min(fit(rows[0], .56, rm), fit(rows[1], .56, rm))] * 2
    for i, t in enumerate(rows):
        F, w = wide(t, k[i]); x = W / 2 - w / 2; mid = H / 2 if len(rows) == 1 else H / 2 + (i - .5) * (k[i] + .13) * px; y = mid + k[i] * px / 2
        for c in t: d.text((x, y), c, 255, font=F, anchor='ls'); x += F.getlength(c) + tr * k[i] * px
    return np.asarray(im, np.float32) / 255, k[0]

LIFT = .32                               # the ring rests on the hair folded under it
def ring(name, at=(0, 0), face=90., NA=3600, NR=240):
    """a flat steel ring with the name pressed into it. face is the angle the middle of the name sits at"""
    import cv2
    art, h = stamp(name) if name else (np.zeros((200, 2300), np.float32), 1); k = int(max(3, h * 6)) | 1; g = cv2.GaussianBlur(art, (0, 0), 2.6); lip = cv2.GaussianBlur(art, (0, 0), 9) - g
    H, W = art.shape; rr = np.linspace(RI, RO, NR); an = np.linspace(0, TAU, NA, endpoint=False); mx = ((-an + math.radians(face) + math.pi) % TAU / TAU * (W - 1)).astype(np.float32); my = ((RO - rr) / (RO - RI) * (H - 1)).astype(np.float32); X, Y = np.meshgrid(mx, my, indexing='ij'); S = cv2.remap(g, X, Y, cv2.INTER_LINEAR); Lp = cv2.remap(lip, X, Y, cv2.INTER_LINEAR)
    e = np.minimum(rr - RI, RO - rr); bev = .09; edge = np.where(e < bev, bev - np.sqrt(np.clip(bev**2 - (bev - e)**2, 0, None)), 0); z = TOP - edge[None] - .062 * ss(.12, .88, S) + .02 * np.clip(Lp, 0, 1); z = z + LIFT
    P = np.stack([at[0] + np.cos(an)[:, None] * rr, at[1] + np.sin(an)[:, None] * rr, z], -1).reshape(-1, 3); lowI = np.stack([at[0] + np.cos(an) * RI, at[1] + np.sin(an) * RI, 0 * an + LIFT], -1); lowO = np.stack([at[0] + np.cos(an) * RO, at[1] + np.sin(an) * RO, 0 * an + LIFT], -1); V = np.vstack([P, lowI, lowO])
    i = np.arange(NA); j = (i + 1) % NA; a, b = np.meshgrid(i, np.arange(NR - 1), indexing='ij'); j2 = j[a]; q = np.stack([a * NR + b, a * NR + b + 1, j2 * NR + b + 1, j2 * NR + b], -1).reshape(-1, 4); n0 = NA * NR
    sI = np.stack([i * NR, j * NR, n0 + j, n0 + i], -1); sO = np.stack([j * NR + NR - 1, i * NR + NR - 1, n0 + NA + i, n0 + NA + j], -1); Q = np.vstack([q, sI, sO])
    m = bpy.data.meshes.new('ring'); m.vertices.add(len(V)); m.vertices.foreach_set('co', V.astype(np.float32).ravel()); m.loops.add(Q.size); m.loops.foreach_set('vertex_index', Q.astype(np.int32).ravel()); m.polygons.add(len(Q)); m.polygons.foreach_set('loop_start', np.arange(0, Q.size, 4, dtype=np.int32)); m.update(calc_edges=True); m.polygons.foreach_set('use_smooth', np.ones(len(Q), bool))
    for k_, v in (('stamp', np.r_[S.ravel(), np.zeros(2 * NA)]), ('ang', np.r_[np.repeat(an, NR), an, an]), ('rad', np.r_[np.tile(rr, NA), 0 * an + RI, 0 * an + RO])): A = m.attributes.new(k_, 'FLOAT', 'POINT'); A.data.foreach_set('value', v.astype(np.float32))
    o = bpy.data.objects.new('ring', m); bpy.context.scene.collection.objects.link(o); m.materials.append(steel(at=at)); return o

def steel(at=(0, 0), col=(.72, .73, .74), rough=.27, turned=True):
    m = pbr('steel', col, rough, 1.); nt = m.node_tree; N = nt.nodes.new; l = nt.links.new; b = nt.nodes['Principled BSDF']; A = lambda k: (lambda n: (setattr(n, 'attribute_name', k), n)[1])(N('ShaderNodeAttribute')).outputs['Fac']
    if turned:
        c = N('ShaderNodeCombineXYZ'); r = N('ShaderNodeMath'); r.operation = 'MULTIPLY'; r.inputs[1].default_value = 95; l(A('rad'), r.inputs[0]); a = N('ShaderNodeMath'); a.operation = 'MULTIPLY'; a.inputs[1].default_value = 1.2; l(A('ang'), a.inputs[0]); l(r.outputs[0], c.inputs[0]); l(a.outputs[0], c.inputs[1]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = 4; l(c.outputs[0], n.inputs['Vector'])
        bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .16; bp.inputs['Distance'].default_value = .012; l(n.outputs[0], bp.inputs['Height']); l(bp.outputs[0], b.inputs['Normal'])
        g = N('ShaderNodeNewGeometry'); s = N('ShaderNodeVectorMath'); s.operation = 'SUBTRACT'; l(g.outputs['Position'], s.inputs[0]); s.inputs[1].default_value = (*at, 0); x = N('ShaderNodeVectorMath'); x.operation = 'CROSS_PRODUCT'; l(s.outputs[0], x.inputs[1]); x.inputs[0].default_value = (0, 0, 1); l(x.outputs[0], b.inputs['Tangent']); b.inputs['Anisotropic'].default_value = .72
        mr = N('ShaderNodeMapRange'); mr.inputs[1].default_value, mr.inputs[2].default_value = .35, .95; l(A('stamp'), mr.inputs[0]); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; l(mr.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (*col, 1); mx.inputs[7].default_value = (.016, .012, .013, 1); l(mx.outputs[2], b.inputs['Base Color'])
        rr = N('ShaderNodeMapRange'); l(mr.outputs[0], rr.inputs[0]); rr.inputs[3].default_value, rr.inputs[4].default_value = rough, .55; l(rr.outputs[0], b.inputs['Roughness'])
    return m

def band(p, d, w=.62, h=.40, L=.95, z=.50):
    """the crimped steel band that holds the lock shut. p is its middle, d the direction the hair runs"""
    d = np.array([*d, 0.]); d /= np.linalg.norm(d); n = np.array([-d[1], d[0], 0]); u = np.array([0, 0, 1.]); A = 160; an = np.linspace(0, TAU, A, endpoint=False); e = 2.7; cx = np.sign(np.cos(an)) * np.abs(np.cos(an))**(2 / e); cy = np.sign(np.sin(an)) * np.abs(np.sin(an))**(2 / e)
    rows = []; s = np.linspace(-1, 1, 81)
    for v in s: r = .045 * math.exp(-((abs(v) - .93) / .06)**2) - .035 * (math.exp(-((v - .36) / .07)**2) + math.exp(-((v + .36) / .07)**2)); rows.append((v * L / 2, r))
    prof = [(-L / 2, -.05)] + rows + [(L / 2, -.05)]
    V = np.array([[np.array([*p, z]) + d * x + n * cx[i] * (w + r) + u * cy[i] * (h + r) for i in range(A)] for x, r in prof]).reshape(-1, 3); F = [(k * A + i, k * A + (i + 1) % A, (k + 1) * A + (i + 1) % A, (k + 1) * A + i) for k in range(len(prof) - 1) for i in range(A)]
    m = bpy.data.meshes.new('band'); m.from_pydata(V.tolist(), [], F); m.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); o = bpy.data.objects.new('band', m); bpy.context.scene.collection.objects.link(o); m.materials.append(steel(turned=False, rough=.2)); return o

def hang(at, d, rest):
    """points for a lock that starts under the ring at `at`, folds up through the hole and over the top, goes through the band and then follows `rest`"""
    d = np.array(d, float); d /= np.linalg.norm(d); a = np.array(at, float); f = lambda r, z: (*(a + d * r), z); hi = LIFT + TOP + .015
    return [f(RI + .75, LIFT - .01), f(RI + .12, LIFT - .01), f(RI - .13, LIFT + TOP / 2), f(RI + .12, hi), f(RI + .8, hi + .01), f(RO - .22, hi), f(RO + .30, .34), f(RO + .95, .14), f(RO + 1.6, .02)] + [(*p, 0.) if len(p) == 2 else tuple(p) for p in rest], a + d * (RO + .98)
NECK = [(0, .8, .13), (.7, .92, .13), (1.3, .95, .14), (2.2, .86, .18), (3.2, .60, .30), (3.7, .56, .36), (4.4, .56, .36)]

def shine(lights, hair):
    """lights that only the hair sees: they make the bright bands across a healthy lock without bleaching the surface"""
    c = bpy.data.collections.new('shine'); [c.objects.link(o) for o in hair]
    for L in lights: L.light_linking.receiver_collection = c

def sun(frm, power, soft=12, col=(1, .955, .90)):
    from mathutils import Vector
    d = bpy.data.lights.new('sun', 'SUN'); d.energy = power; d.angle = math.radians(soft); d.color = col; o = bpy.data.objects.new('sun', d); o.rotation_euler = Vector(frm).to_track_quat('Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
