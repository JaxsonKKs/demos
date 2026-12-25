"""Everything that isn't the cab: the windshield you tap, the damage, coins, the wiper, the back window, the chip up close, the road sign."""
import glass as G; from glass import *
import numpy as np

def outline(pts, r, step=.012):
    """a polygon with rounded corners, as evenly spaced points"""
    from shapely.geometry import Polygon
    p = Polygon(pts).buffer(-r, join_style=1).buffer(r, join_style=1, quad_segs=24); return p
def sheet(name, poly, to3d, mat, cell=.03, hole=None, uvbox=None, flip=False):
    """fills an outline with triangles and bends it onto a surface"""
    from scipy.spatial import Delaunay
    from shapely.geometry import Point
    from shapely import contains_xy
    area = poly.difference(hole) if hole is not None else poly; x0, y0, x1, y1 = poly.bounds; P = []
    for g in [area.exterior, *area.interiors]:
        n = max(24, int(g.length / (cell * .4))); P += [g.interpolate(i / n, True).coords[0] for i in range(n)]
    gx, gy = np.meshgrid(np.arange(x0, x1, cell), np.arange(y0, y1, cell)); q = np.c_[gx.ravel(), gy.ravel()]; inn = area.buffer(-cell * .35); q = q[contains_xy(inn, q[:, 0], q[:, 1])] if not inn.is_empty else q[:0]
    P = np.vstack([np.array(P), q]); t = Delaunay(P).simplices; c = P[t].mean(1); t = t[contains_xy(area, c[:, 0], c[:, 1])]
    b = uvbox or (x0, x1, y0, y1); uv = np.c_[(P[:, 0] - b[0]) / (b[1] - b[0]), (P[:, 1] - b[2]) / (b[3] - b[2])]
    if flip: t = t[:, ::-1]
    return mesh(name, [to3d(*p) for p in P], [tuple(int(i) for i in k) for k in t], mat, uv)
def rimline(name, poly, to3d, off, thick, mat, n=360):
    """the cut edge of a sheet of glass, which is where you see how green it is"""
    g = poly.exterior; P = [g.interpolate(i / n, True).coords[0] for i in range(n)]; vs = [to3d(*p, 0.) for p in P] + [to3d(*p, thick) for p in P]; return mesh(name, vs, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat)
def edge_mat(col=(.10, .46, .38), k=.55):
    m = Mat('edge'); return m.done(m.mix(.35, m.n('AddShader', {0: m.n('BsdfTranslucent', {'Color': col}), 1: m.n('Emission', {'Color': col, 'Strength': k})}), m.n('BsdfGlossy', {'Color': (.7, 1., .92), 'Roughness': .15})))

def studio(level=.9, warm=False):
    world_flat((.72, .80, .86), level)

def sheen_map(W=900, H=560):
    """daylight sliding across the glass: two soft slanted bands"""
    x, y = np.meshgrid(np.arange(W) / W, np.arange(H) / H); d = x + y * .42; b = lambda c, w: np.clip(1 - np.abs(d - c) / w, 0, 1) ** 1.5; e = np.minimum(1, np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) * 9)
    return save(((b(.60, .13) * .15 + b(.78, .05) * .13) * e * 255).astype(np.uint8), 'sheen.png')
def windshield_flat(name, W=1500, H=1010):
    """the whole windshield seen square on from the driver's side of it"""
    s = reset(); studio(.62); wm = 1.36; p = outline([(-1, 0), (1, 0), (1, 1), (-1, 1)], .001); from shapely.geometry import Polygon; from shapely import affinity
    p = affinity.scale(outline([(-.68, 0), (.68, 0), (.68, LEN), (-.68, LEN)], .062), 1 / .68, 1 / LEN, origin=(0, 0)); at = lambda o: (lambda x, y: ws(x, y, o)); full = (-1, 1, 0, 1)
    sheet('glass', p, at(0), glass_mat((.78, .89, .87), 1.2), .03, uvbox=full); rimline('edge', p, lambda x, y, t: ws(x, y, -t), 0, .006, edge_mat())
    sheet('frit', p, at(.0006), ink_mat(frit_map(), (.006, .006, .007), .32, .0), .02, uvbox=full); patch('bug', .10, .86, .0175, .0605, -.0010, ink_mat(band_map(name), (.96, .98, .98), .6, .3, fill=.75), (40, 6))
    def cover(m, uv, grown):
        c = m.n('SeparateXYZ', {0: uv}); x = m.math('ABSOLUTE', m.math('MULTIPLY_ADD', c.outputs[0], 2., -1.)); y = c.outputs[1]; n = m.n('TexNoise', {'Vector': uv, 'Scale': 5., 'Detail': 3.}).outputs[0]
        d = m.math('ADD', m.math('POWER', x, 3.), m.math('MULTIPLY', m.math('POWER', y, 3.), .70)); e = m.math('SUBTRACT', m.math('ADD', d, m.math('MULTIPLY', m.math('SUBTRACT', n, .5), .55)), m.math('MULTIPLY', m.math('SUBTRACT', grown, .45), .22)); return m.smooth(e, .40, .80), m.math('MULTIPLY_ADD', m.smooth(e, .8, 1.3), 6.0, .5)
    sheet('frost', p, at(.0012), frost_mat(cover, back=.45, lift=(.84, .88, .90), gain=1.5, film=.0, milk=.05), .03, uvbox=full); patch('sheen', -.93, .93, .09, .93, -.0014, ink_mat(sheen_map(), (.97, .99, 1.), 1., .3, fill=.6), (60, 40))
    k = plain('mir', (.012, .012, .013), .32); g = plain('mirg', (.42, .48, .52), .05, metal=1.); p = ws(0, .84, -.085); fw = -wn(0, .84); up = (ws(0, .9) - ws(0, .8)).normalized(); R = Matrix((V((1, 0, 0)), up.cross(V((1, 0, 0))) * 1, up)).transposed()
    for size, off, mt, bv in (((.25, .03, .07), 0, k, .016), ((.234, .004, .056), .0145, g, .012)):
        o = box('m', p + fw * off, size, mt, bv); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = R.to_quaternion()
    tube('stem', [p, ws(0, .905, -.002)], .011, k, 12); o = box('foot', ws(0, .905, -.012), (.055, .022, .075), k, .008); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = R.to_quaternion()
    c = ws(0, .5); n = -wn(0, .5); u2 = (ws(0, .6) - ws(0, .4)).normalized()
    softbox(c + n * 2.6 + V((1.9, 0, 0)) + u2 * .2, c, (.35, 2.2), 20, glossy=False); softbox(c + n * 1.6 + u2 * 2.4, c, (3, .8), 30, glossy=False)
    camera(c + n * 5.2 + u2 * .0, c, 122, W, H); cam = s.camera; cam.rotation_quaternion = Matrix((V((1, 0, 0)), u2, n)).transposed().to_quaternion(); cam.data.shift_y = .052
    return [spot(ws(a, b)) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1), (0, 0), (0, 1))]

def damage(kind, W, H):
    """a chip or a crack on its own, see-through, to drop on the glass wherever someone taps"""
    s = reset(); studio(.25); M = chip_mats(); c = ws(0, .5); n = -wn(0, .5); u2 = (ws(0, .6) - ws(0, .4)).normalized()
    if kind == 'chip': chip(0, .5, 1., 3, 9, M); f = 1100 * 36 / 1000
    else:
        line = wander((-.60, .5), (.60, .5), 900, .022, 23, (1.7, 4.3, 9.)); lip('lip', line, shade_mat(.05), .0024); sliver('crack', line, M[0], .0042, .0030, 5)
    softbox(c + n * 2 + V((-1.4, 0, 0)) + u2, c, (1, 1), 24); softbox(c - n * 2 + u2 * 1.5, c, (2, 1), 30)
    camera(c + n * 2., c, 36 / (.105 if kind == 'chip' else .90) * 2., W, H); s.camera.rotation_quaternion = Matrix((V((1, 0, 0)), u2, n)).transposed().to_quaternion()

def static_font(w=900):
    p = os.path.join(TMP, 'overpass-%d.ttf' % w)
    if not os.path.exists(p):
        from fontTools.ttLib import TTFont; from fontTools.varLib.instancer import instantiateVariableFont as I
        I(TTFont(os.path.join(HERE, 'fonts', 'overpass.ttf')), {'wght': w}).save(p)
    return p
def coins(W=1600, H=520):
    """blank slugs the size of a dime, quarter, loonie and toonie, with only the amount struck on them"""
    s = reset(); world_flat((.50, .54, .58), 1.); silver = plain('silver', (.80, .81, .82), .24, metal=1., bump=.05, scale=900); gold = plain('gold', (.90, .62, .22), .25, metal=1., bump=.05, scale=900); font = bpy.data.fonts.load(static_font()); x = -.052; dark = plain('ink', (.055, .050, .042), .45, metal=.6)
    def disc(cx, R, mat, sides=0, rim=True, inner=None):
        n = 330; prof = [(0, .00115), (.80, .00115), (.875, .00112), (.905, .00165), (.965, .00170), (.99, .00150), (1., .0011), (1., 0)]
        if inner: prof = [(inner, .00118)] + [p for p in prof if p[0] > inner]
        def f(a, b):
            i = min(len(prof) - 2, int(b * (len(prof) - 1))); q = b * (len(prof) - 1) - i; r_ = prof[i][0] * (1 - q) + prof[i + 1][0] * q; z = prof[i][1] * (1 - q) + prof[i + 1][1] * q; th = a * math.tau; k = 1
            if sides: w = (th % (math.tau / sides)) - math.pi / sides; k = 1 - (1 - math.cos(math.pi / sides) / math.cos(w)) * .8
            elif r_ > .995: k = 1 - .0045 * (.5 + .5 * math.sin(a * math.tau * 110))
            return V((cx + R * r_ * k * math.cos(th), R * r_ * k * math.sin(th), z))
        grid('coin', f, 660, len(prof) - 1, mat)
    def word(t, cx, size, mat):
        c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.font = font; c.size = size; c.extrude = .00022; c.bevel_depth = .00009; c.align_x = 'CENTER'; c.align_y = 'CENTER'; o = bpy.data.objects.new('t', c); o.location = (cx, -size * .04, .00118); s.collection.objects.link(o); c.materials.append(mat)
    out = []
    for t, d, mat, sd in (('10¢', 18.03, silver, 0), ('25¢', 23.88, silver, 0), ('$1', 26.5, gold, 11), ('$2', 28., silver, 0)):
        R = d / 2000; cx = x + R; x = cx + R + .0075; out.append((cx, R))
        if t == '$2': disc(cx, R, silver, inner=.60); disc(cx, R * .605, gold); word(t, cx, .0135, dark)
        else: disc(cx, R, mat, sd); word(t, cx, R * .95, dark)
    mid = (out[0][0] - out[0][1] + out[-1][0] + out[-1][1]) / 2; grid('floor', lambda a, b: V(((a - .5) * .4 + mid, (b - .5) * .2, 0)), 1, 1, plain('f', (.8, .8, .8))).is_shadow_catcher = True
    softbox((mid - .12, .10, .16), (mid, 0, 0), (.10, .10), .34); softbox((mid + .10, .14, .10), (mid, 0, 0), (.05, .14), .16); softbox((mid, -.16, .12), (mid, 0, 0), (.3, .03), .10)
    camera((mid, -.0, .5), (mid, 0, 0), 36 / .124 * .5, W, H); s.camera.rotation_quaternion = Matrix.Identity(3).to_quaternion(); return [(spot((c - r, 0, 0))[0], spot((c + r, 0, 0))[0]) for c, r in out]

def wiper(W=1800, H=260):
    """a wiper lying across the page, holding a note"""
    s = reset(); world_flat((.62, .70, .76), .7); k = plain('arm', (.010, .010, .011), .42, bump=.25, scale=1400); rub = plain('rub', (.004, .004, .004), .8)
    f = lambda x: .010 * (1 - (x / .31) ** 2)       # the blade bows a little
    def body(a, b): x = -.31 + .62 * a; w = .0085 * (1 - .55 * abs(2 * a - 1) ** 3); th = b * math.pi; return V((x, math.cos(th) * w, .008 + f(x) * .4 + .010 * math.sin(th) * (1 - .35 * abs(2 * a - 1) ** 3)))
    grid('spoiler', body, 200, 18, k); box('rubber', (0, -.001, .0045), (.618, .0042, .009), rub, .001)
    box('clip', (.02, 0, .021), (.062, .024, .017), k, .005); box('pin', (.02, 0, .031), (.030, .013, .006), k, .002)
    tube('arm', [(.045, .001, .024), (.14, .010, .031), (.28, .030, .036), (.50, .066, .040)], lambda t: .0055 + .0035 * t, k, 14)
    grid('floor', lambda a, b: V(((a - .5) * 1.4, (b - .5) * .6, 0)), 1, 1, plain('f', (.8, .8, .8))).is_shadow_catcher = True
    softbox((-.3, .5, .7), (0, 0, 0), (.5, .3), 7.); softbox((.4, .2, .5), (0, 0, 0), (.9, .06), 2.5); camera((0, 0, 2), (0, 0, 0), 36 / .68 * 2, W, H); s.camera.rotation_quaternion = Matrix.Identity(3).to_quaternion()

def back_window(tall, clear, W, H):
    """the back window with its seven heating lines. One for each day."""
    s = reset(); w, h = (1.30, .62) if not tall else (.80, 1.02); world_flat((.050, .095, .150), 1.); from shapely.geometry import box as bx
    p = outline([(-w / 2, 0), (w / 2, 0), (w / 2 * (.93 if not tall else .95), h), (-w / 2 * (.93 if not tall else .95), h)], .075); z = lambda x, y, o=0.: V((x, y, .05 * (1 - (2 * x / w) ** 2) * (1 if not tall else .5) + o))
    sheet('glass', p, z, glass_mat((.82, .90, .90), .8)); inner = p.buffer(-.048 if not tall else -.042, join_style=1); fr = plain('frit', (.006, .006, .007), .32); sheet('frit', p, lambda x, y: z(x, y, .0008), fr, .012, hole=inner)
    dots = [];  st = .0062                                                       # the band breaks into dots on its way in
    for k in range(5):
        g = inner.buffer(-st * (.45 + k * .86), join_style=1).exterior; n = int(g.length / st); r_ = st * .47 * (1 - k / 5) ** .6; dots += [(*g.interpolate((i + (k % 2) / 2) / n, True).coords[0], r_) for i in range(n)]
    vs, fs = [], []
    for x, y, r_ in dots: b = len(vs); vs += [z(x + r_ * math.cos(q), y + r_ * math.sin(q), .0008) for q in [i / 10 * math.tau for i in range(10)]]; fs.append(tuple(range(b, b + 10)))
    mesh('dots', vs, fs, fr); wire = plain('wire', (.40, .17, .07), .5, metal=.3); x0, y0, x1, y1 = inner.bounds; ys = [y0 + (y1 - y0) * (.055 + .87 * i / 7) for i in range(7)][::-1]
    ex = lambda y: w / 2 * (1 - (.07 if not tall else .05) * y / h) - .062
    for y in ys: grid('line', lambda a, b, y=y: z((a - .5) * 2 * ex(y), y + (b - .5) * .0026, .0010), 80, 1, wire)
    for sd in (-1, 1): grid('bus', lambda a, b, sd=sd: (lambda y: z(sd * (ex(y) - .004 + .010 * a), y, .0011))(ys[-1] - .01 + (ys[0] - ys[-1] + .02) * b), 2, 40, wire)
    fm = frost_mat(lambda m, uv, grown: (1., 1.), back=.5, lift=(.13, .165, .19) if not clear else (.02, .03, .04), milk=.30 if not clear else .05, gain=1. if not clear else .06, film=.17 if not clear else .0)
    if not clear or True: k = .95; sheet('frost', p.buffer(-.02), lambda x, y: z(x, y, -.0012), fm, .03, uvbox=((-.68, .68, -.1, .75) if not tall else (-.74, .74, -.03, 1.05)))
    softbox((-.7, h * 1.25, -1.3), (0, h * .5, 0), (1.3, .7), 26, (1, .80, .62)); softbox((0, h * .5, -2.), (0, h * .5, 0), (2.4, 1.4), 22, (.62, .80, 1.)); softbox((-.5, h * 1.4, 1.6), (0, h * .5, 0), (1.6, .5), 12, (.85, .93, 1.), glossy=False)
    if clear: sheet('dawn', p.buffer(-.004), lambda x, y: z(x, y, -.006), dawn_card(), .05)
    for o in bpy.data.objects:
        if o.name.startswith('box'): o.visible_camera = o.visible_transmission = False
    vw = w * 1.02; camera((0, h / 2, 6), (0, h / 2, 0), 36 / vw * 6, W, H); s.camera.rotation_quaternion = Matrix.Identity(3).to_quaternion()
    return [round(spot(z(0, y))[1], 5) for y in ys]
def dawn_card():
    m = Mat('dawn'); uv = m.n('SeparateXYZ', {0: m.n('UVMap').outputs[0]}); return m.done(m.n('Emission', {'Color': m.ramp(uv.outputs[1], [(0., (.022, .036, .056)), (.40, (.030, .050, .076)), (.75, (.040, .072, .108)), (1., (.055, .095, .135))]).outputs[0], 'Strength': 1.}))

def macro(fixed, W=1500, H=1200):
    """the chip up close against the dawn. fixed = after the resin: a faint mark is still there, on purpose"""
    s = reset(); world_flat((.10, .15, .21), 1.); u, v = .02, .5; c = ws(u, v); n = -wn(u, v); up = (ws(u, v + .1) - ws(u, v - .1)).normalized(); rt = V((1, 0, 0)); P = lambda x, y, z: c + rt * x + up * y - n * z
    grid('glass', lambda a, b: ws(a * 2 - 1, b), 60, 40, glass_mat((.95, .98, .97), .6)); M = chip_mats()
    m = Mat('dawn'); uv = m.n('SeparateXYZ', {0: m.n('UVMap').outputs[0]}); sky = m.ramp(uv.outputs[1], [(.430, (.012, .022, .036)), (.447, (.040, .055, .080)), (.457, (.80, .33, .10)), (.471, (.52, .32, .19)), (.492, (.085, .135, .175)), (.530, (.018, .046, .080))], 'EASE'); grid('sky', lambda a, b: P((a - .5) * 6, (b - .5) * 5, 2.4), 1, 1, m.done(m.n('Emission', {'Color': sky.outputs[0], 'Strength': 1.})))      # the same dawn, thrown out of focus
    def orb(x, y, R, col, k): m = Mat('orb'); o = m.done(m.n('Emission', {'Color': col, 'Strength': k})); bpy.ops.mesh.primitive_uv_sphere_add(radius=R, location=P(x, y, 2.2)); bpy.context.object.data.materials.append(o)
    orb(.27, -.16, .020, (1., .72, .42), 34.); orb(-.27, -.235, .010, (1, .03, .012), 26.); orb(-.19, -.235, .010, (1, .03, .012), 26.); bk = plain('b', (.004, .006, .008), .9)
    for x, h, w in ((-.95, .34, .05), (-.86, .24, .045), (.80, .30, .05), (.95, .42, .06), (1.03, .22, .04), (.12, .14, .03)): mesh('tree', [P(x - w, -.24, 2.25), P(x + w, -.24, 2.25), P(x, -.24 + h, 2.25)], [(0, 1, 2)], bk)
    if not fixed: chip(u, v, 1.3, 3, 9, M)
    else:
        m = Mat('ghost'); b = m.n('SeparateXYZ', {0: m.n('UVMap').outputs[0]}).outputs[1]; nz = m.n('TexNoise', {'Vector': m.n('TexCoord').outputs['Object'], 'Scale': 75.}).outputs[0]; g = m.done(m.mix(m.math('MULTIPLY', m.math('MULTIPLY', m.smooth(b, .955, .985), m.smooth(nz, .47, .58)), .20), m.n('BsdfTransparent', {'Color': (.975, .98, .98)}), m.n('BsdfGlossy', {'Roughness': .3})))
        k = Mat('scar'); cc = k.n('TexNoise', {'Vector': k.n('TexCoord').outputs['Object'], 'Scale': 900.}); sc = k.done(k.mix(.22, k.n('BsdfTransparent', {'Color': (.80, .83, .85)}), k.n('BsdfGlossy', {'Roughness': .3, 'Normal': k.n('Bump', {'Height': cc.outputs[0], 'Strength': .5, 'Distance': .001})})))
        t = Mat('thread'); th = t.done(t.mix(.030, t.n('BsdfTransparent', {'Color': (.965, .975, .98)}), t.n('BsdfGlossy', {'Roughness': .3}))); chip(u, v, 1.3, 3, 9, [th, g, sc, shade_mat(.93)])
    def cover(m, uv, grown):
        q = m.n('SeparateXYZ', {0: uv}); dx = m.math('DIVIDE', m.math('SUBTRACT', q.outputs[0], .5), .40); dy = m.math('DIVIDE', m.math('SUBTRACT', q.outputs[1], .5), .40); d = m.math('SQRT', m.math('ADD', m.math('MULTIPLY', dx, dx), m.math('MULTIPLY', dy, dy))); nn = m.n('TexNoise', {'Vector': uv, 'Scale': 5., 'Detail': 3.}).outputs[0]
        e = m.math('SUBTRACT', m.math('ADD', d, m.math('MULTIPLY', m.math('SUBTRACT', nn, .5), .75)), m.math('MULTIPLY', m.math('SUBTRACT', grown, .45), .3)); return m.smooth(e, .86, 1.22), m.math('MULTIPLY_ADD', m.smooth(e, 1., 1.6), .8, .4)
    fm = frost_mat(cover, lift=(.04, .055, .07)); t = fm.node_tree; im = next(x for x in t.nodes if x.type == 'TEX_IMAGE'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.115, .165, 1); mp.inputs['Location'].default_value = (.553, .372, 0); t.links.new(next(x for x in t.nodes if x.type == 'UVMAP').outputs[0], mp.inputs[0]); t.links.new(mp.outputs[0], im.inputs[0])
    grid('frost', lambda a, b: P((a - .5) * .165, (b - .5) * .135, .0012), 4, 4, fm)
    softbox(P(-.25, .30, -.35), c, (.25, .12), 1.6); softbox(P(.3, .1, .5), c, (.2, .4), 2.4, (1, .8, .6)); camera(P(0, 0, -.42), c, 36 / .128 * .42, W, H, focus=P(0, 0, .001), f=4.); s.camera.rotation_quaternion = Matrix((rt, up, n)).transposed().to_quaternion()

def sign(tall, W, H):
    """a blank highway sign at the side of the road in full daylight. The page writes the towns on it."""
    import cab
    s = reset(); cab.outside(True, (-.55, -.62, .50))      # same road as the first picture, hours later
    for o in list(bpy.data.objects):
        if o.name.startswith('hood'): bpy.data.objects.remove(o)
    w, h = (4.3, 2.55) if not tall else (2.75, 3.75); y = 13.; cx = 2.8 if not tall else .0; z0 = 1.15; green = Mat('green'); n = green.n('TexVoronoi', {'Vector': green.n('TexCoord').outputs['Object'], 'Scale': 26.}); g = green.done(green.n('BsdfPrincipled', {'Base Color': (.0, .125, .058), 'Roughness': .42, 'Normal': green.n('Bump', {'Height': n.outputs[0], 'Strength': .05, 'Distance': .002})})); white = plain('w', (.86, .88, .88), .4); from shapely.geometry import box as bx
    fl = lambda o: (lambda x, zz: V((cx + x, y - o, z0 + zz))); R = lambda a, r_: bx(-w / 2 + a, a, w / 2 - a, h - a).buffer(-r_).buffer(r_, quad_segs=16)
    sheet('face', R(0, .14), fl(0), g, .05); sheet('line', R(.055, .10), fl(.004), white, .04, hole=R(.095, .07)); sheet('backing', R(0, .14), fl(-.02), plain('al', (.5, .52, .54), .4, metal=.8), .05)
    wood = plain('post', (.36, .30, .24), .85, bump=.6, scale=30)
    for x in ((-w * .30, w * .30)): box('post', (cx + x, y + .12, (z0 + h) / 2 - .1), (.15, .15, z0 + h + .1), wood, .01)
    sn = plain('cap', (.90, .93, .97), .7); r = random.Random(3)
    grid('snowcap', lambda a, b: V((cx - w / 2 + .10 + (w - .2) * a, y - .035 + .10 * math.cos(b * math.pi) * -1 * .7, z0 + h - .01 + (.075 + .03 * math.sin(a * 9 + 1) + .02 * math.sin(a * 23)) * math.sin(b * math.pi) * min(1, a * 14, (1 - a) * 14))), 90, 10, sn)
    def drift(a, b): x = cx + (a - .5) * 34; yy = y - 9.5 + 15 * b; k = math.sin(b * math.pi) ** .5; return V((x, yy, -.30 + k * (.34 + .34 * math.exp(-((yy - y - .2) / 1.5) ** 2) * (1 + .35 * math.sin(x * 1.1)) + .06 * math.sin(x * 1.7 + yy * .8) + .03 * math.sin(x * 4.1 - yy * 2.3))))
    grid('drift', drift, 160, 80, sn); sun((.6, -.5, .7), .9, (1, .97, .93), 40.); camera((0. if not tall else -.2, 0, 1.75), (cx * (.62 if not tall else 1), y, 2.05 if not tall else 2.62), 50 if not tall else 146, W, H, focus=(cx, y, 2), f=.32)
    a, b = spot((cx - w / 2 + .1, y, z0 + h - .1)), spot((cx + w / 2 - .1, y, z0 + .1)); return a, b
