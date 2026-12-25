"""The first and last pictures: from the driver's seat of a pickup at sunrise.
   shot(mode, name, crack)   mode 'l' wide, 'p' tall; 'el'/'ep' the same seat with new glass"""
import glass as G; from glass import *

ZD = ZB - .035      # top of the dash
def outside(day, sun_at=None):
    """a gravel road at dawn, far out of focus: fields, a grid road, spruce, a grain elevator, the truck that threw the rock"""
    s = bpy.context.scene; w = bpy.data.worlds.new('sky'); s.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); N = lambda k, **p: [setattr(x := t.nodes.new('ShaderNode' + k), a, b) for a, b in p.items()] and x or t.nodes.new('ShaderNode' + k)
    tc = t.nodes.new('ShaderNodeTexCoord'); sx = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Generated'], sx.inputs[0]); cr = t.nodes.new('ShaderNodeValToRGB'); mp = t.nodes.new('ShaderNodeMapRange'); mp.inputs[1].default_value = -.05; mp.inputs[2].default_value = .75
    t.links.new(sx.outputs[2], mp.inputs[0]); t.links.new(mp.outputs[0], cr.inputs[0]); e = cr.color_ramp
    st = [(0, (.42, .28, .17)), (.066, (.98, .50, .20)), (.115, (.86, .60, .38)), (.20, (.29, .40, .48)), (.36, (.070, .155, .255)), (1, (.012, .032, .070))] if not day else [(0, (.75, .76, .76)), (.066, (.74, .79, .82)), (.13, (.44, .62, .78)), (.32, (.13, .33, .60)), (1, (.03, .12, .33))]
    while len(e.elements) < len(st): e.elements.new(.5)
    for q, (p, c) in zip(e.elements, st): q.position = p; q.color = (*c, 1)
    sd = V(sun_at or (.16, 1, .055 if not day else .20)).normalized(); dp = t.nodes.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'; dp.inputs[1].default_value = sd; nz = t.nodes.new('ShaderNodeVectorMath'); nz.operation = 'NORMALIZE'; t.links.new(tc.outputs['Generated'], nz.inputs[0]); t.links.new(nz.outputs[0], dp.inputs[0])
    def powr(ex, k, col):
        m = t.nodes.new('ShaderNodeMath'); m.operation = 'POWER'; m.use_clamp = True; mx = t.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; mx.inputs[1].default_value = 0; t.links.new(dp.outputs['Value'], mx.inputs[0]); t.links.new(mx.outputs[0], m.inputs[0]); m.inputs[1].default_value = ex; v = t.nodes.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; v.inputs[0].default_value = [c * k for c in col]; t.links.new(m.outputs[0], v.inputs['Scale']); return v
    acc = cr.outputs[0]
    for ex, k, col in ((18, .55 if not day else .16, (1, .56, .26) if not day else (1, .85, .66)), (160, 1.3 if not day else .5, (1, .62, .30) if not day else (1, .85, .66)), (6000, 9, (1, .80, .55))):
        a = t.nodes.new('ShaderNodeVectorMath'); a.operation = 'ADD'; t.links.new(acc, a.inputs[0]); t.links.new(powr(ex, k, col).outputs[0], a.inputs[1]); acc = a.outputs[0]
    b = t.nodes.new('ShaderNodeBackground'); b.inputs[1].default_value = .9 if not day else 1.15; t.links.new(acc, b.inputs[0]); o = t.nodes.new('ShaderNodeOutputWorld'); t.links.new(b.outputs[0], o.inputs[0])
    sun(sd, .9 if not day else 3.6 if sun_at else 2.2, (1, .66, .40) if not day else (1, .90, .76), 1.2)
    snow = plain('snow', (.50, .62, .78) if not day else (.72, .77, .84), .8); m = Mat('road'); c = m.n('SeparateXYZ', {0: m.n('TexCoord').outputs['Object']}); ax = m.math('ABSOLUTE', m.math('ADD', m.math('ABSOLUTE', m.math('ADD', c.outputs[0], 1.7)), -1.75)); trk = m.math('ABSOLUTE', m.math('SUBTRACT', ax, .85)); g = m.smooth(trk, .20, .62)
    road = m.done(m.n('BsdfPrincipled', {'Base Color': m.n('Mix', {0: g, 6: (.14, .13, .125), 7: (.42, .44, .47)}, data_type='RGBA').outputs[2], 'Roughness': .7}))
    land = lambda x, y: -.25 + .5 * math.sin((x / 3000 + .5) * 40) * (max(0, y - 3) / 2500) ** (1 / 3)      # nearly flat, like it is out there
    grid('field', lambda a, q: V(((a - .5) * 3000, 3 + 2500 * q ** 3, land((a - .5) * 3000, 3 + 2500 * q ** 3))), 60, 60, snow); grid('road', lambda a, q: V(((a - .5) * 7.4 - 1.7, 2 + 1400 * q ** 3, land(-1.7, 2 + 1400 * q ** 3) + .09)), 4, 160, road)
    dark = plain('tree', (.012, .020, .022), .9); r = random.Random(5)
    for i in range(70):
        x = r.uniform(-260, 330); y = r.uniform(190, 420); h = r.uniform(7, 17)
        if abs(x + 1.7) < 14: continue
        bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=h * .20, depth=h, location=(x, y, h / 2)); bpy.context.object.data.materials.append(dark)
    for i in range(9):      # power poles down the left ditch
        y = 40 + i * 45; box('pole', (-9.5, y, 4.5), (.28, .28, 9), dark, 0); box('arm', (-9.5, y, 8.3), (2.2, .16, .16), dark, 0)
    el = plain('elev', (.16, .045, .035) if not day else (.34, .07, .05), .8); box('elev', (-62, 260, 12), (13, 12, 24), el, 0); box('cup', (-62, 260, 27), (5, 12, 7), el, 0); box('annex', (-49, 260, 6), (12, 11, 12), el, 0)
    if not day:             # the gravel truck, long gone
        TX = -.2; k = plain('trk', (.02, .022, .025), .6); box('box', (TX, 56, 2.1), (2.5, 7, 2.3), k, .05); box('cab', (TX, 61, 1.9), (2.4, 2.2, 2.7), k, .1)
        lm = Mat('tail'); lm = lm.done(lm.n('Emission', {'Color': (1, .035, .015), 'Strength': 42.}))
        for x in (-1.02, 1.02): box('tl', (TX + x, 52.4, 1.05), (.34, .05, .20), lm, 0)
    # the hood
    paint = plain('paint', (.030, .042, .055) if not day else (.05, .075, .10), .34, coat=.5)
    def hood(a, q): x = (a - .5) * 1.72; e = abs(a - .5) * 2; return V((x, 1.10 + 1.35 * q - .16 * e * e, ZB - .035 + .055 * (1 - e ** 3) - .075 * q ** 2.2 + .022 * math.exp(-((abs(x) - .46) / .05) ** 2) - .10 * max(0, e - .86) * 7))
    grid('hood', hood, 90, 40, paint)

def inside(day, wheel=True):
    """dash, gauges hump, vents, pillars, header, steering wheel. Dark, so the light does the drawing."""
    dash = plain('dash', (.022, .024, .027), .56 if not day else .74, bump=.8, scale=420, spec=.4); hard = plain('hard', (.012, .013, .015), .42, bump=.4, scale=700); lea = plain('leather', (.018, .018, .019), .46, bump=.9, scale=520, spec=.5); cloth = plain('cloth', (.20, .195, .185), .95, bump=.6, scale=900)
    def top(a, q):      # a = across, q = 0 at the glass, 1 at the edge facing you
        x = (a - .5) * 1.72; y = 1.03 - .19 * (x / .735) ** 2 - .635 * q; z = ZD + .052 * math.exp(-q * 9) - .012 * q - .115 * max(0, q - .80) ** 1.5 / .2 ** 1.5
        hump = math.exp(-((x + .37) / .20) ** 4) * (1 / (1 + math.exp(-(q - .52) * 22))) * (1 - max(0, (q - .86) / .14) ** 2); z += .062 * hump; c = math.exp(-((x) / .15) ** 6) * (1 / (1 + math.exp(-(q - .66) * 30))); return V((x, y, z + .020 * c))
    grid('dash', top, 220, 120, dash)
    def front(a, q): p = top(a, 1); return V((p.x, p.y - .02 * math.sin(q * 3) - .01, p.z - .9 * q))
    grid('front', front, 160, 10, hard)
    slot = plain('slot', (.002, .002, .002), .9)      # defroster outlet along the bottom of the glass
    for x0, x1 in ((-.52, -.06), (.06, .52)):
        n = 26
        for i in range(n):
            x = x0 + (x1 - x0) * (i + .5) / n; y = .925 - .19 * (x / .735) ** 2; box('fin', (x, y, ZD + .013), ((x1 - x0) / n * .55, .032, .003), slot, 0)
    # pillars and header hug the glass
    for sd in (-1, 1): grid('pillar', lambda a, q, sd=sd: ws(sd * (.985 + .20 * a), -.06 + 1.12 * q, -.012 - .05 * math.sin(a * math.pi) * 1.) , 12, 40, cloth)
    grid('header', lambda a, q: ws((a - .5) * 2.3, .965 + .06 * min(1, q * 5), -.012 - .04 * math.sin(min(1, q * 5) * math.pi / 2)) + V((0, -1.2 * max(0, q - .2), .05 * max(0, q - .2))), 60, 24, cloth)
    if wheel:
        c = V((-.37, .215, ZD - .085)); ax = V((0, -math.cos(math.radians(28)), math.sin(math.radians(28)))); e1 = V((1, 0, 0)); e2 = ax.cross(e1).normalized(); R = .188
        pts = [c + (e1 * math.cos(q) + e2 * math.sin(q)) * R for q in [i / 120 * math.tau for i in range(121)]]; tube('rim', pts, lambda t: .0155 + .0012 * math.sin(t * math.tau * 2 + 1.2), lea, 20)
        for q in (math.pi * 1.0, 0, math.pi * .5): tube('spoke', [c + ax * -.02, c + ax * -.012 + (e1 * math.cos(q) + e2 * math.sin(q)) * R * .55, c + (e1 * math.cos(q) + e2 * math.sin(q)) * R], .015, hard, 10)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.068, location=c - ax * .015); bpy.context.object.scale = (1, .55, .9); bpy.context.object.data.materials.append(hard)
def mirror(x=0.):
    k = plain('mir', (.008, .008, .009), .35); g = plain('mirg', (.10, .12, .14), .03, metal=1.); p = ws(x, .86, -.075); o = box('mirror', p, (.25, .030, .068), k, .014, (math.radians(-12), 0, math.radians(8))); o2 = box('mirg', p + V((0, -.016, 0)), (.235, .002, .056), g, .001, (math.radians(-12), 0, math.radians(8))); tube('stem', [p + V((0, .01, .01)), ws(x, .90, -.004)], .009, k, 10)

L = dict(   # where things sit on the glass for each picture
    l=dict(chip=(-.46, .475), path=[(-.46, .475), (-.10, .452), (.24, .500), (.62, .462)], bug=(.40, .80, .085, .245), days=(.26, .58, 1.), marks=(-.62, .78, .28, .70)),
    p=dict(chip=(-.76, .625), path=[(-.76, .625), (-.60, .575), (-.42, .49), (-.235, .445)], bug=(-.86, -.44, .10, .27), days=(.34, .66, 1.), marks=(-.99, -.10, .30, .82), amp=.03, mon=.105, h1=(.17, .185, .52), h2=(.50, .13, .34)))

def shot(mode, name, W, H, crack=True, day=False):
    s = reset(); outside(day); inside(day, True); K = L[mode]
    grid('glass', lambda a, b: ws(a * 2 - 1, b), 120, 70, glass_mat((.90, .955, .94), .55))
    u0, v0 = 0, 0; m = Mat('band'); sh = m.done(m.n('BsdfTransparent', {'Color': m.ramp(m.n('SeparateXYZ', {0: m.n('UVMap').outputs[0]}).outputs[1], [(.62, (1., 1., 1.)), (.86, (.46, .60, .70)), (1., (.30, .44, .54))], 'EASE').outputs[0]})) if not day else None    # the blue sun strip across the top
    if sh: patch('band', -1, 1, 0, 1, -.0004, sh, (120, 70))
    patch('frit', -1, 1, 0, 1, .0006, ink_mat(frit_map(), (.004, .004, .005), .35, .0), (120, 70))
    if not day:
        def cover(m, uv, grown):
            """what the defroster has cleared so far: two humps of warm glass rising off the dash"""
            c = m.n('SeparateXYZ', {0: uv}); x, y = c.outputs[0], c.outputs[1]
            def hump(cx, w, h): d = m.math('DIVIDE', m.math('SUBTRACT', x, cx), w); return m.math('MULTIPLY', m.math('POWER', 2.718, m.math('MULTIPLY', m.math('POWER', m.math('ABSOLUTE', d), 2.4), -1.)), h)
            top = m.math('MAXIMUM', hump(*K.get('h1', (.33, .25, .56))), hump(*K.get('h2', (.68, .22, .47)))); n = m.n('TexNoise', {'Vector': uv, 'Scale': 7., 'Detail': 3.}); e = m.math('ADD', m.math('SUBTRACT', y, top), m.math('MULTIPLY', m.math('SUBTRACT', n.outputs[0], .5), .30)); e = m.math('SUBTRACT', e, m.math('MULTIPLY', m.math('SUBTRACT', grown, .45), .16))
            return m.math('MAXIMUM', m.smooth(e, -.035, .13), m.math('MULTIPLY', m.smooth(e, -.42, .06), .07)), m.math('MULTIPLY_ADD', m.smooth(e, .05, .50), 1.45, .75)
        patch('frost', -1, 1, 0, 1, .0012, frost_mat(cover, lift=(.05, .075, .10)), (120, 70))
    a, b, c, d = K['bug']; patch('bug', a, b, c, d, -.0008, ink_mat(bug_map(name), (.93, .97, 1.) if not day else (.10, .135, .17), .6, .3, fill=.30 if not day else 0.), (30, 14))
    if not day:
        M = chip_mats(1.7); chip(*K['chip'], K.get('size', 1.5), 3, 9, M)
        P = K['path']; line = []
        for i in range(len(P) - 1): seg = wander(P[i], P[i + 1], 160, K.get('amp', .026), 11 + i); line += seg if not line else seg[1:]
        u, v = K['chip']; it = [('ring', u, v, 112), ('word', u, v + K.get('mon', .098), 'Mon', 31, 4)]
        if crack:
            lip('lip', line, shade_mat()); sliver('crack', line, M[0], .0060, .0040 if mode == 'l' else .0032, 2)
            K['ticks'] = [line[min(len(line) - 1, int(t * (len(line) - 1)))] for t in K['days']]
            for t, w, s_ in zip(K['days'], ('Tue', 'Wed', 'Thu'), K.get('sides', (1, 1, 1))):
                i = min(len(line) - 2, int(t * (len(line) - 1))); p = line[i]; it += [('tick', p[0], p[1], 1.45, 30), ('word', p[0], p[1] + .062 * s_, w, 31, random.Random(w).uniform(-5, 5))]
        patch('marks', *K['marks'], -.0009, ink_mat(marks_map(K['marks'], it), RED, .45, .30, fill=.55), (60, 24))
    if mode == 'l': cam = camera((-.30, -.30, ZB + .235), (-.02, 1., ZB + .215), 27, W, H, focus=ws(0, .5), f=2.0)
    else: cam = camera((-.40, -.12, ZB + .225), (-.375, .9, ZB + .335), 55, W, H, focus=ws(-.5, .52), f=4.)
    return s
