"""The windshield and everything that touches it. Metres. x = right, y = forward (out over the hood), z = up.
A point on the glass is (u, v): u from -1 (driver's side) to 1, v from 0 (bottom) to 1 (top)."""
import atexit, bpy, math, os, random, shutil, sys, tempfile
import numpy as np
from mathutils import Vector as V, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); TMP = os.path.join(tempfile.gettempdir(), 'glass-%d' % os.getpid()); os.makedirs(TMP, exist_ok=True); atexit.register(shutil.rmtree, TMP, True)
RAKE, LEN, ZB, YB = math.radians(47), .84, 1.0, 1.02
RED = (.62, .012, .012)

def ws(u, v, off=0.):
    """point on the windshield; off = metres out of the cabin along the normal"""
    p = _ws(u, v)
    if off: p = p + wn(u, v) * off
    return p
def _ws(u, v):
    w = .735 - .115 * v; b = .030 * math.sin(math.pi * v); s = LEN * v
    return V((u * w, YB - s * math.cos(RAKE) + b * math.sin(RAKE) - .165 * u * u - .03 * u ** 4, ZB + s * math.sin(RAKE) + b * math.cos(RAKE)))
def wn(u, v):
    e = 1e-3; a = _ws(u + e, v) - _ws(u - e, v); b = _ws(u, v + e) - _ws(u, v - e); return a.cross(b).normalized() * -1

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; return s

# ---------------------------------------------------------------- materials
class Mat:
    """tiny helper: m = Mat('name'); m.n('ShaderNodeX', inputs...) returns the node"""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s.t.nodes.new('ShaderNodeOutputMaterial')
    def n(s, kind, _in=None, **props):
        x = s.t.nodes.new('ShaderNode' + kind)
        for k, v in props.items(): setattr(x, k, v)
        for k, v in (_in or {}).items():
            i = x.inputs[k]
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, i)
            elif hasattr(v, 'outputs'): s.t.links.new(v.outputs[0], i)
            else: i.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and i.type == 'RGBA' else v
        return x
    def mix(s, f, a, b): return s.n('MixShader', {0: f, 1: a, 2: b})
    def math(s, op, a, b=0., c=0., clamp=False):
        x = s.n('Math', {0: a, 1: b, 2: c}, operation=op); x.use_clamp = clamp; return x
    def ramp(s, f, stops, interp='LINEAR'):
        x = s.n('ValToRGB', {0: f}); e = x.color_ramp; e.interpolation = interp
        while len(e.elements) < len(stops): e.elements.new(.5)
        for q, (p, c) in zip(e.elements, stops): q.position = p; q.color = (*c, 1) if isinstance(c, tuple) else (c, c, c, 1)
        return x
    def smooth(s, x, lo, hi): return s.n('MapRange', {0: x, 1: lo, 2: hi, 3: 0., 4: 1.}, interpolation_type='SMOOTHSTEP')
    def img(s, path, raw=True, ext='EXTEND', uv=None):
        im = bpy.data.images.load(path, check_existing=True)
        if raw: im.colorspace_settings.name = 'Non-Color'
        x = s.n('TexImage', {0: uv} if uv else None, image=im, extension=ext, interpolation='Cubic' if raw else 'Linear'); return x
    def done(s, sh, disp=None):
        s.t.links.new(sh.outputs[0], s.out.inputs[0]); return s.m

def plain(name, col, rough=.5, metal=0., bump=None, coat=0., spec=.5, scale=600, sheen=0.):
    m = Mat(name); i = {'Base Color': col, 'Roughness': rough, 'Metallic': metal, 'Coat Weight': coat, 'Specular IOR Level': spec, 'Sheen Weight': sheen}
    if bump:
        c = m.n('TexCoord'); a = m.n('TexVoronoi', {'Vector': c.outputs['Object'], 'Scale': float(scale)}, feature='SMOOTH_F1'); i['Normal'] = m.n('Bump', {'Height': a.outputs[0], 'Strength': bump, 'Distance': .0006})
    return m.done(m.n('BsdfPrincipled', i))

# ---------------------------------------------------------------- meshes
def mesh(name, verts, faces, mat=None, uvs=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    if uvs is not None:
        l = me.uv_layers.new(name='uv'); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); l.data.foreach_set('uv', np.asarray(uvs, np.float32)[vi].ravel())
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o
def grid(name, f, nu, nv, mat=None, u=(0, 1), v=(0, 1), close=False):
    P = [f(u[0] + (u[1] - u[0]) * i / nu, v[0] + (v[1] - v[0]) * j / nv) for j in range(nv + 1) for i in range(nu + 1)]
    F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    return mesh(name, P, F, mat, [(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)])
def patch(name, u0, u1, v0, v1, off, mat, n=(60, 40)):
    """a sheet lying on the glass, with its own 0..1 texture space"""
    return grid(name, lambda a, b: ws(u0 + (u1 - u0) * a, v0 + (v1 - v0) * b, off), *n, mat)
def tube(name, pts, r, mat, seg=16):
    pts = [V(p) for p in pts]; P = []; F = []; up = V((0, 0, 1))
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); a = t.cross(up); a = (a if a.length > 1e-3 else t.cross(V((1, 0, 0)))).normalized(); b = t.cross(a); R = r(i / (len(pts) - 1)) if callable(r) else r
        P += [p + (a * math.cos(q) + b * math.sin(q)) * R for q in [k * math.tau / seg for k in range(seg)]]
    for i in range(len(pts) - 1): F += [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for k in range(seg)]
    F += [tuple(range(seg)), tuple(range(len(P) - seg, len(P)))]; return mesh(name, P, F, mat)
def box(name, c, size, mat, bevel=.004, rot=None):
    x, y, z = [q / 2 for q in size]; o = mesh(name, [(a * x, b * y, d * z) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat, smooth=False); o.location = c
    if rot: o.rotation_euler = rot
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3
    return o

# ---------------------------------------------------------------- pictures that go on the glass
def save(a, name):
    from PIL import Image
    p = os.path.join(TMP, name); Image.fromarray(a).save(p); return p
def noise2(w, h, cell, seed):
    import cv2
    r = np.random.default_rng(seed); return cv2.resize(r.random((max(2, h // cell + 2), max(2, w // cell + 2)), np.float32), (w, h), interpolation=cv2.INTER_CUBIC)

def frost_map():
    """R = crystals, G = the milky body between them, B = when it froze. Grown once by frost.c, kept as two small JPEGs."""
    p = os.path.join(TMP, 'frost.png')
    if os.path.exists(p): return p
    import cv2
    a = cv2.imread(os.path.join(HERE, 'frost.jpg'), 0).astype(np.float32) / 255; h, w = a.shape; q = cv2.resize(a, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
    body = cv2.resize(np.clip(cv2.GaussianBlur(q, (0, 0), 3.2) * 1.5 + cv2.GaussianBlur(q, (0, 0), 18) * .9, 0, 1), (w, h), interpolation=cv2.INTER_CUBIC)
    n = cv2.GaussianBlur(np.random.default_rng(1).random((h, w), np.float32), (0, 0), 1.1); body *= 1 + .22 * (n - n.mean()) / n.std()
    g = cv2.resize(cv2.imread(os.path.join(HERE, 'frost-age.jpg'), 0), (w, h), interpolation=cv2.INTER_CUBIC) / 255.
    cv2.imwrite(p, (np.clip(np.dstack([g, body, a]), 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1]); return p

def frit_map(W=4096):
    """the black band baked around the edge, breaking up into dots. White = black paint."""
    import cairocffi as c, functools
    H = int(W * LEN / 1.36); s = c.ImageSurface(c.FORMAT_A8, W, H); g = c.Context(s); mm = W / 1360
    def edge(x, y): return min(x, W - x, y - 0, H - y) / mm
    g.set_source_rgba(1, 1, 1, 1); st = 5.2 * mm; j = 0; y = 0.
    side, bot, top = 34, 58, 40
    def depth(x, y):      # mm inside the solid band's inner edge; rounded corners
        a = min(x, W - x) / mm - side; b = (H - y) / mm - bot; d = y / mm - top; b = min(b, d); R = 60
        return min(a, b) if a > R or b > R else R - math.hypot(max(0, R - a), max(0, R - b))
    while y < H:
        x = (st / 2 if j % 2 else 0)
        while x < W:
            d = depth(x, y)
            if d < 25: r = st * (.78 if d < 0 else .53 * (1 - d / 25) ** .55); g.arc(x, y, max(r, .2), 0, math.tau); g.fill()
            x += st
        y += st * .866; j += 1
    a = np.frombuffer(s.get_data(), np.uint8).reshape(H, s.get_stride())[:, :W].copy(); return save(a, 'frit.png')

def name_lines(name):
    n = name.strip()
    if '|' in n: return [x.strip() for x in n.split('|')][:3]
    w = n.split(); trade = {'auto', 'glass', 'windshield', 'windshields', 'windscreen', 'repair', 'chip', 'chips', 'ltd', 'ltd.', 'inc', 'inc.', 'service', 'services', 'co', 'co.', 'mobile', '&', 'and'}
    k = len(w)
    while k > 1 and w[k - 1].lower() in trade: k -= 1
    t = [x for x in w[k:] if x.lower().strip('.') not in ('ltd', 'inc', 'co')]; b = ' '.join(t)      # nobody etches "Ltd"
    if len(b) > 24: cut = next((i for i, x in enumerate(t) if x.lower() in ('and', '&') and i), len(t)); b = ' '.join(t[:cut])
    a = ' '.join(w[:k])
    if len(a) > 15 and ' ' in a:      # a long name takes two lines of its own, split where they come out most even
        i = min((abs(len(' '.join(w[:q])) - len(' '.join(w[q:k]))), q) for q in range(1, k))[1]; return [' '.join(w[:i]), ' '.join(w[i:k])] + ([b] if b else [])
    return [a] + ([b] if b else [])

def bug_map(name, town='', W=2400, H=1100):
    """the etched mark in the corner of the glass, cut with a stencil the way glass shops do it"""
    from PIL import Image, ImageDraw, ImageFont
    import cv2
    F = os.path.join(HERE, 'fonts', 'overpass.ttf')
    def font(s, w=900): f = ImageFont.truetype(F, s); f.set_variation_by_axes([w]); return f
    im = Image.new('L', (W, H)); d = ImageDraw.Draw(im); L = name_lines(name.upper()); m = 60
    def fit(t, wide, tall, w=900):
        s = int(tall); f = font(s, w); b = f.getbbox(t); s = min(s, int(s * wide / max(1, b[2] - b[0]))); f = font(s, w); b = f.getbbox(t); return f, b
    rows = []; big = L[:2] if len(L) == 3 else L[:1]; small = L[2:] if len(L) == 3 else L[1:]
    for t in big: rows.append((*fit(t, W - 2 * m, 560 if len(big) == 1 else 390), t, 900))
    for t in small: rows.append((*fit(t, (W - 2 * m) * .80, 215, 800), t, 800))
    gap = 64; tot = sum(b[3] - b[1] for _, b, _, _ in rows) + gap * (len(rows) - 1); y = (H - tot) / 2
    for f, b, t, _ in rows:
        w = b[2] - b[0]; d.text(((W - w) / 2 - b[0], y - b[1]), t, font=f, fill=255)
        if (_ == 800):      # a rule either side of the trade line, like the marks carmakes etch
            h = (y + (b[3] - b[1]) / 2); x0 = (W - w) / 2
            for a, e in ((m, x0 - 60), (x0 + w + 60, W - m)):
                if e - a > 40: d.rounded_rectangle([a, h - 9, e, h + 9], 9, fill=255)
        y += b[3] - b[1] + gap
    a = np.asarray(im).astype(np.float32) / 255; a = cv2.GaussianBlur(a, (0, 0), 3) + (noise2(W, H, 5, 3) - .5) * .32; a = np.clip((a - .42) / .16, 0, 1); a *= .84 + .16 * noise2(W, H, 26, 5)
    return save((np.clip(a, 0, 1) * 255).astype(np.uint8), 'bug.png')

def band_map(name, W=3000, H=210):
    """the name on one line, left bare in the black band like a maker's mark"""
    from PIL import Image, ImageDraw, ImageFont
    L = name_lines(name.upper()); t = ' '.join(L); t = t if len(t) <= 34 else L[0] if len(L) < 3 else ' '.join(L[:2]); F = os.path.join(HERE, 'fonts', 'overpass.ttf'); s = 190
    while True:
        f = ImageFont.truetype(F, s); f.set_variation_by_axes([900]); b = f.getbbox(t)
        if b[2] - b[0] < W - 20 or s < 40: break
        s -= 4
    im = Image.new('L', (W, H)); ImageDraw.Draw(im).text((W - 10 - b[2], (H - (b[3] - b[1])) / 2 - b[1]), t, font=f, fill=255); return save(np.asarray(im), 'band.png')

def crayon(W, H, draw, seed=4):
    """china-marker strokes: waxy, broken up by the tooth of the glass. draw(ctx) paints in pixels."""
    import cairocffi as c, cv2
    s = c.ImageSurface(c.FORMAT_A8, W, H); g = c.Context(s); g.set_source_rgba(1, 1, 1, 1); g.set_line_cap(c.LINE_CAP_ROUND); g.set_line_join(c.LINE_JOIN_ROUND); draw(g)
    a = np.frombuffer(s.get_data(), np.uint8).reshape(H, s.get_stride())[:, :W].astype(np.float32) / 255
    a = cv2.GaussianBlur(a, (0, 0), 2.0); n = noise2(W, H, 3, seed) * .6 + noise2(W, H, 9, seed + 1) * .4; streak = cv2.resize(np.random.default_rng(seed).random((H // 5, W // 60), np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    a = np.clip((a * 1.25 - .32 - n * .62 - streak * .16) / .18, 0, 1); return a

def marks_map(box, items, seed=4, ppm=2900, name='marks.png'):
    """dates written on the glass beside the damage. box = (u0, u1, v0, v1); items: ('ring', u, v, mm) ('tick', u, v, angle, mm) ('word', u, v, text, mm, tilt)"""
    from PIL import Image, ImageDraw, ImageFont
    u0, u1, v0, v1 = box; wide = (ws(u1, (v0 + v1) / 2) - ws(u0, (v0 + v1) / 2)).length; tall = (v1 - v0) * LEN; W, H = int(wide * ppm), int(tall * ppm); mm = ppm / 1000; X = lambda u: (u - u0) / (u1 - u0) * W; Y = lambda v: (v1 - v) / (v1 - v0) * H; r = random.Random(seed)
    hand = Image.new('L', (W, H)); F = os.path.join(HERE, 'fonts', 'hand.ttf')
    for it in items:
        if it[0] == 'word':
            _, u, v, t, h, tilt = it; f = ImageFont.truetype(F, int(h * mm * 1.35)); b = f.getbbox(t); q = Image.new('L', (b[2] - b[0] + 60, b[3] - b[1] + 60)); ImageDraw.Draw(q).text((30 - b[0], 30 - b[1]), t, font=f, fill=255, stroke_width=int(.42 * mm), stroke_fill=255); q = q.rotate(tilt, expand=True, resample=Image.BICUBIC); hand.paste(255, (int(X(u) - q.width / 2), int(Y(v) - q.height / 2)), q)
    def draw(g):
        for it in items:
            if it[0] == 'ring':
                _, u, v, d = it; g.set_line_width(4.2 * mm); g.new_path(); R = d / 2 * mm; n = 90
                for i in range(n + 1): q = i / n * (math.tau * 1.09) - 2.2; k = 1 + .05 * math.sin(q * 2 + .6) - .10 * (i / n); g.line_to(X(u) + R * 1.06 * k * math.cos(q), Y(v) + R * .94 * k * math.sin(q))
                g.stroke()
            if it[0] == 'tick':
                _, u, v, a, l = it; g.set_line_width(3.8 * mm); c, s_ = math.cos(a) * l * mm / 2, math.sin(a) * l * mm / 2; g.new_path(); g.move_to(X(u) - c, Y(v) + s_); g.curve_to(X(u) - c * .3 + 1.2 * mm, Y(v) + s_ * .3, X(u) + c * .3 + 1.0 * mm, Y(v) - s_ * .3, X(u) + c, Y(v) - s_); g.stroke()
    a = crayon(W, H, draw, seed); h = np.asarray(hand).astype(np.float32) / 255; n = noise2(W, H, 3, seed + 7) * .6 + noise2(W, H, 9, seed + 8) * .4; import cv2
    h = np.clip((cv2.GaussianBlur(h, (0, 0), 1.6) * 1.25 - .32 - n * .55) / .18, 0, 1); return save((np.maximum(a, h) * 255).astype(np.uint8), name)

# ---------------------------------------------------------------- glass, frost, damage
def glass_mat(tint=(.93, .975, .96), refl=1.):
    m = Mat('glass'); g = m.n('NewGeometry'); c = m.math('ABSOLUTE', m.n('VectorMath', {0: g.outputs['Normal'], 1: g.outputs['Incoming']}, operation='DOT_PRODUCT').outputs['Value'])      # same shine from either side of the sheet
    f = m.math('MULTIPLY_ADD', m.math('POWER', m.math('SUBTRACT', 1., c), 4.2), .96, .045); return m.done(m.mix(m.math('MULTIPLY', f, refl, clamp=True), m.n('BsdfTransparent', {'Color': tint}), m.n('BsdfGlossy', {'Color': (1., 1., 1.), 'Roughness': 0.})))
def ink_mat(path, col, rough=.5, back=.35, fill=0., op=1.):
    """paint, crayon or etching: colour shows where the picture is white"""
    m = Mat('ink'); t = m.img(path); sh = m.mix(back, m.n('BsdfPrincipled', {'Base Color': col, 'Roughness': rough}), m.n('BsdfTranslucent', {'Color': col}))
    if fill: sh = m.n('AddShader', {0: sh, 1: m.n('Emission', {'Color': col, 'Strength': fill})})
    return m.done(m.mix(m.math('MULTIPLY', t, op), m.n('BsdfTransparent'), sh))
def frost_mat(cover, white=(.90, .95, 1.), film=.035, gain=1., back=.80, milk=.44, lift=None):
    """cover(m, uv) gives how much of the frost is left at each spot, 0..1"""
    m = Mat('frost'); uv = m.n('UVMap').outputs[0]; t = m.img(frost_map(), uv=uv); c = m.n('SeparateColor', {0: t.outputs[0]}); thick, body, grown = c.outputs[0], c.outputs[1], c.outputs[2]
    left = cover(m, uv, grown); left, deep = left if isinstance(left, tuple) else (left, 1.); a = m.math('ADD', m.math('MULTIPLY', thick, .92 * gain), m.math('ADD', m.math('MULTIPLY', body, m.math('MULTIPLY', deep, milk)), film), clamp=True)
    a = m.math('MULTIPLY', a, left, clamp=True)
    nm = m.n('Bump', {'Height': thick, 'Strength': .9, 'Distance': .0016}); through = m.n('BsdfRefraction', {'Color': (.97, .985, 1.), 'Roughness': .55, 'IOR': 1.22, 'Normal': nm})      # light bends forward through ice, so frost shines near the sun
    ice = m.mix(back, m.n('BsdfDiffuse', {'Color': white, 'Normal': nm}), m.mix(.62, m.n('BsdfTranslucent', {'Color': white, 'Normal': nm}), through))
    ice = m.n('AddShader', {0: ice, 1: m.n('Emission', {'Color': lift, 'Strength': 1.})}) if lift else ice; ice = m.mix(.10, ice, m.n('BsdfGlossy', {'Color': (1., 1., 1.), 'Roughness': .28, 'Normal': nm}))
    return m.done(m.mix(a, m.n('BsdfTransparent'), ice))

def crack_mat(bright=.8):
    """a crack is a sliver of air inside the glass: a hard bright line at the surface that fades as it goes down"""
    m = Mat('crack'); uv = m.n('SeparateXYZ', {0: m.n('UVMap').outputs[0]}); L, q = uv.outputs[0], uv.outputs[1]
    n = m.n('TexNoise', {'Vector': m.n('CombineXYZ', {0: m.math('MULTIPLY', L, 170.), 1: m.math('MULTIPLY', q, 1.2)}), 'Scale': 1., 'Detail': 4.}).outputs[0]; fine = m.n('TexNoise', {'Vector': m.n('CombineXYZ', {0: m.math('MULTIPLY', L, 1900.), 1: m.math('MULTIPLY', q, 2.)}), 'Scale': 1., 'Detail': 3.}).outputs[0]
    line = m.math('SUBTRACT', 1., m.smooth(q, .06, .26)); body = m.math('MULTIPLY', m.math('SUBTRACT', .72, m.smooth(m.math('ADD', q, m.math('MULTIPLY', m.math('SUBTRACT', n, .5), 1.1)), .35, 1.05)), m.math('MULTIPLY_ADD', fine, .9, .18)); foot = m.math('MULTIPLY', m.smooth(q, .86, .97), m.smooth(n, .45, .6))
    a = m.math('MAXIMUM', m.math('MAXIMUM', line, body), m.math('MULTIPLY', foot, .7), clamp=True); air = m.mix(.4, m.n('BsdfGlossy', {'Color': (.95, .98, 1.), 'Roughness': .10}), m.n('BsdfTranslucent', {'Color': (.9, .95, 1.)}))
    air = m.n('AddShader', {0: air, 1: m.n('Emission', {'Color': (.86, .94, 1.), 'Strength': m.math('MULTIPLY', m.math('MULTIPLY_ADD', fine, 1.3, .1), bright)})})
    return m.done(m.mix(m.math('MULTIPLY', a, .93), m.n('BsdfTransparent', {'Color': (.66, .72, .75)}), air))
def shade_mat(dark=.13):
    m = Mat('shade'); return m.done(m.n('BsdfTransparent', {'Color': (dark, dark * 1.08, dark * 1.12)}))
def wander(a, b, n, amp, seed, freq=(1.3, 3.1, 7.)):
    """a line from a to b that drifts the way a crack does: long lazy curves, a few sharp turns"""
    r = random.Random(seed); ph = [r.random() * 6.28 for _ in freq]; am = [amp, amp * .45, amp * .16]; a, b = V((*a, 0)), V((*b, 0)); d = b - a; q = V((-d.y, d.x, 0)); P = []; kink = [r.uniform(.12, .92) for _ in range(5)]; kd = [r.choice((-1, 1)) * r.uniform(.3, 1) * amp * .5 for _ in kink]
    f = lambda t: sum(A * math.sin(F * t * math.pi + p) for A, F, p in zip(am, freq, ph)) + sum(D * max(0, 1 - abs(t - K) * 9) for K, D in zip(kink, kd)); f0, f1 = f(0), f(1)
    for i in range(n + 1): t = i / n; P.append(a + d * t + q * (f(t) - f0 * (1 - t) - f1 * t))
    return [(p.x, p.y) for p in P]
def sliver(name, uvpts, mat, deep=.0034, lean=.0016, seed=1, taper=(0, 1)):
    """the crack itself: a ribbon standing in the outer sheet of glass, leaning a little one way then the other"""
    r = random.Random(seed); ph = r.random() * 6; P, F, T = [], [], []; n = len(uvpts); L = 0; prev = None
    for i, (u, v) in enumerate(uvpts):
        p = ws(u, v, -.0002); nn = wn(u, v); a = ws(*uvpts[max(0, i - 1)]); b = ws(*uvpts[min(n - 1, i + 1)]); side = (b - a).cross(nn).normalized(); L += (p - prev).length if prev else 0; prev = p
        t = i / (n - 1); k = min(1, (1 - t) * 9 + .08) if taper[1] else 1; le = lean * math.sin(L * 38 + ph) + lean * .6
        for j in range(4): q = j / 3; P.append(p - nn * deep * q * k + side * (le * k * (q ** 1.4) + .00022 * math.sin(L * 900 + j))); T.append((L, q))
        if i: F += [((i - 1) * 4 + j, (i - 1) * 4 + j + 1, i * 4 + j + 1, i * 4 + j) for j in range(3)]
    return mesh(name, P, F, mat, T)
def lip(name, uvpts, mat, wide=.0015):
    """the dark edge beside a crack, where light gets bent away from you"""
    P, F = [], []
    for i, (u, v) in enumerate(uvpts):
        t = (ws(*uvpts[min(i + 1, len(uvpts) - 1)]) - ws(*uvpts[max(i - 1, 0)])); q = t.cross(wn(u, v)).normalized(); w = wide * (.7 + .5 * math.sin(i * .21) * math.sin(i * .047 + 1)); p = ws(u, v, -.0004); P += [p - q * w * .9, p + q * w]
        if i: F.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    return mesh(name, P, F, mat)
def chip(u, v, size=1., seed=3, legs=9, mats=None, reach=1.):
    """a star break with a half moon: a crushed pit, a lens of air pushed off to one side of it, hairline legs running out"""
    r = random.Random(seed); c = ws(u, v); nn = wn(u, v); ax = (ws(u + .01, v) - c).normalized(); ay = nn.cross(ax) * -1; mm = .001 * size; K = (ws(u + .5, v) - ws(u - .5, v)).length; at = lambda x, y: (u + x * mm / K, v + y * mm / LEN); cr, moon, crush, dark = mats
    def lens(a, b, R0, ox, oy, sq, dz):      # R0 mm across, off-centre, squashed, wavy edge
        th = a * math.tau; R = R0 * b * (1 + .10 * math.sin(2 * th + .8) + .055 * math.sin(3 * th + 2.) + .03 * math.sin(7 * th) + .018 * math.sin(13 * th + 1)); x, y = ox * b + R * math.cos(th), oy * b + R * math.sin(th) * sq; return c + ax * x * mm + ay * y * mm - nn * (dz + .0019 * b ** 1.4) * size
    grid('moon', lambda a, b: lens(a, b, 10.5, 3.2, -1.4, .92, .0006), 160, 40, moon, v=(.08, 1)); grid('moon2', lambda a, b: lens(a, b, 5.4, -2.0, 1.6, 1.1, .0003), 100, 24, moon, v=(.1, 1))
    def pit(a, b):
        th = a * math.tau; R = 2.5 * b * (1 + .24 * math.sin(3 * th + .4) + .17 * math.sin(5 * th + 2) + .09 * math.sin(11 * th)); j = .35 * math.sin(th * 9 + b * 17) * math.sin(b * 11) ; return c + ax * R * mm * math.cos(th) + ay * R * mm * math.sin(th) + nn * mm * (.32 - 1.3 * (1 - b * b) + j * b)
    grid('pit', pit, 90, 16, crush)
    for k in range(5):                        # flakes lifted around the edge of the pit
        th = r.random() * math.tau; d = r.uniform(2.2, 3.6); w = r.uniform(.7, 1.5); p = c + (ax * math.cos(th) + ay * math.sin(th)) * d * mm; t1 = (ax * math.cos(th + 1.2) + ay * math.sin(th + 1.2)) * w * mm; t2 = (ax * math.cos(th) + ay * math.sin(th)) * w * mm * .8; mesh('flake', [p - t1, p + t2 + nn * .0003, p + t1, p - t2 * .5 + nn * .0002], [(0, 1, 2, 3)], crush, smooth=False)
    for k in range(legs):
        th = (k + r.uniform(-.34, .34)) * math.tau / legs + .35; long = k % 3 == 0; R = (r.uniform(30, 44) if long else r.uniform(11, 23)) * reach; q = r.uniform(-.16, .16); a = at(1.6 * math.cos(th), 1.6 * math.sin(th)); b = at(R * math.cos(th + q), R * math.sin(th + q))
        w = wander(a, b, 70, .035, seed * 31 + k); lip('leglip', w, dark, .00042 * size); sliver('leg', w, cr, .0026 * size, .00062 * size * r.choice((-1, 1)), k)
        if long:                              # a short fork
            i = r.randrange(26, 48); p0 = w[i]; d = (th + q + r.choice((-1, 1)) * r.uniform(.4, .7)); x = (p0[0] - u) * K / mm + 9 * math.cos(d); y = (p0[1] - v) * LEN / mm + 9 * math.sin(d); f = wander(p0, at(x, y), 30, .03, k + 90); lip('leglip', f, dark, .0003 * size); sliver('leg', f, cr, .0018 * size, .0004 * size, k)
def chip_mats(bright=.8):
    m = Mat('moon'); uv = m.n('SeparateXYZ', {0: m.n('UVMap').outputs[0]}); an, b = uv.outputs[0], uv.outputs[1]; co = m.n('TexCoord').outputs['Object']; nz = m.n('TexNoise', {'Vector': co, 'Scale': 210., 'Detail': 4.}).outputs[0]; big = m.n('TexNoise', {'Vector': co, 'Scale': 75., 'Detail': 2.}).outputs[0]
    ang = m.math('MULTIPLY', an, math.tau); st = m.n('TexNoise', {'Vector': m.n('CombineXYZ', {0: m.math('MULTIPLY', m.math('COSINE', ang), 30.), 1: m.math('MULTIPLY', m.math('SINE', ang), 30.), 2: m.math('MULTIPLY', b, 2.2)}), 'Scale': 1., 'Detail': 5.}).outputs[0]      # hackle: fine lines fanning out from the hit
    side = m.math('MULTIPLY_ADD', m.math('COSINE', m.math('SUBTRACT', ang, 5.6)), .5, .5); sil = m.math('MULTIPLY', m.math('POWER', side, 1.7), m.math('MULTIPLY', m.smooth(b, .30, .82), m.math('SUBTRACT', 1., m.smooth(b, .90, 1.)))); sil = m.math('MULTIPLY', sil, m.math('MULTIPLY_ADD', m.smooth(st, .34, .68), .85, .12)); sil = m.math('MULTIPLY', sil, m.math('MULTIPLY_ADD', big, 1.7, -.10, clamp=True))
    rim = m.math('MULTIPLY', m.math('MULTIPLY', m.smooth(b, .955, .985), m.smooth(big, .47, .58)), .85); lit = m.math('ADD', m.math('MULTIPLY', sil, 1.15), rim, clamp=True)
    dk = m.math('MULTIPLY', m.math('SUBTRACT', 1., side), m.math('MULTIPLY', m.math('SUBTRACT', 1., m.smooth(b, .72, 1.)), m.math('MULTIPLY_ADD', nz, .9, .35, clamp=True))); tone = m.ramp(dk, [(0., (.80, .85, .87)), (.35, (.42, .47, .50)), (.8, (.10, .12, .14))])
    hue = m.ramp(m.math('FRACT', m.math('MULTIPLY_ADD', b, 2.3, m.math('MULTIPLY', big, 1.4))), [(0., (.80, .93, 1.)), (.35, (1., .95, .86)), (.65, (.86, 1., .95)), (1., (.80, .93, 1.))])      # thin air between glass shows a little colour, like oil on water
    a = m.done(m.mix(lit, m.n('BsdfTransparent', {'Color': tone.outputs[0]}), m.n('AddShader', {0: m.n('BsdfGlossy', {'Color': hue.outputs[0], 'Roughness': .20}), 1: m.n('Emission', {'Color': hue.outputs[0], 'Strength': .55})})))
    m = Mat('pit'); co = m.n('TexCoord').outputs['Object']; n = m.n('TexVoronoi', {'Vector': co, 'Scale': 1700.}); n2 = m.n('TexVoronoi', {'Vector': co, 'Scale': 4200.}); h = m.math('ADD', n.outputs[0], m.math('MULTIPLY', n2.outputs[0], .5)); bp = m.n('Bump', {'Height': h, 'Strength': 1., 'Distance': .0012}); q = m.mix(.45, m.n('BsdfDiffuse', {'Color': (.93, .96, 1.), 'Normal': bp}), m.n('BsdfGlossy', {'Roughness': .12, 'Normal': bp})); q = m.n('AddShader', {0: q, 1: m.n('Emission', {'Color': (.88, .95, 1.), 'Strength': m.math('MULTIPLY', m.smooth(n.outputs[0], .1, .75), .55)})})
    return [crack_mat(bright), a, m.done(m.mix(m.math('MULTIPLY_ADD', m.smooth(n.outputs[0], .0, .35), .45, .5), m.n('BsdfTransparent', {'Color': (.16, .18, .20)}), q)), shade_mat(.16)]

# ---------------------------------------------------------------- camera, light, render
def camera(loc, to, lens, W, H, focus=None, f=2.8, shift=(0, 0), roll=0., sensor=36.):
    s = bpy.context.scene; c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); s.collection.objects.link(o); loc, to = V(loc), V(to); o.location = loc
    q = (to - loc).to_track_quat('-Z', 'Y'); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q @ Matrix.Rotation(roll, 4, 'Z').to_quaternion()
    c.sensor_width = sensor; c.sensor_fit = 'HORIZONTAL'; c.lens = lens; c.shift_x, c.shift_y = shift; c.clip_start = .02; c.clip_end = 5000
    if focus is not None: c.dof.use_dof = True; c.dof.focus_distance = (V(focus) - loc).dot((q @ V((0, 0, -1)))) if hasattr(focus, '__len__') else focus; c.dof.aperture_fstop = f
    s.camera = o; s.render.resolution_x, s.render.resolution_y = W, H; s.render.resolution_percentage = 100; return o
def softbox(loc, to, size, power, col=(1, 1, 1), spread=180, glossy=True, name='box'):
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = power; l.color = col; l.spread = math.radians(spread); o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (V(to) - V(loc)).to_track_quat('-Z', 'Y'); bpy.context.scene.collection.objects.link(o); o.visible_glossy = glossy; return o
def sun(direction, strength, col, angle=.6):
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = strength; l.color = col; l.angle = math.radians(angle); o = bpy.data.objects.new('sun', l); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (-V(direction)).to_track_quat('-Z', 'Y'); bpy.context.scene.collection.objects.link(o); return o
def world_flat(col, strength=1.):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background'] if 'Background' in w.node_tree.nodes else w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = strength; return w
def render(path, spp=64, noise=.02, alpha=False, look='AgX - Medium High Contrast', exposure=0., scale=1., view='AgX', clamp=6., border=None):
    s = bpy.context.scene; r = s.render; c = s.cycles; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = noise; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.max_bounces = 10; c.diffuse_bounces = 2; c.glossy_bounces = 4; c.transmission_bounces = 8; c.transparent_max_bounces = 40; c.sample_clamp_indirect = clamp; c.caustics_reflective = c.caustics_refractive = False; c.seed = 7; c.blur_glossy = .6
    r.film_transparent = alpha; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA' if alpha else 'RGB'; r.image_settings.color_depth = '8'; r.threads_mode = 'AUTO'; r.resolution_percentage = int(100 * scale); r.use_persistent_data = True
    r.use_border = bool(border); r.use_crop_to_border = bool(border)
    if border: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = border
    s.view_settings.view_transform = view; s.view_settings.look = look if look and view == 'AgX' else 'None'; s.view_settings.exposure = exposure; r.filepath = path; bpy.ops.render.render(write_still=True)
def spot(p):
    """where a 3D point lands in the picture: (0..1 from left, 0..1 from top)"""
    from bpy_extras.object_utils import world_to_camera_view as w
    s = bpy.context.scene; bpy.context.view_layer.update(); q = w(s, s.camera, V(p)); return q.x, 1 - q.y
