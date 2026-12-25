"""The first picture, winter and summer from the same spot. python3 hero.py winter|summer d|p scale samples [name]"""
import sys; from world import *; import shovel as SH
def lumps(mat, n=2400, seed=2, half=.70, back=.42, near=-3.):
    """what falls off a shovel: a lot of crumbs, a few chunks, most of it along the walls"""
    r = np.random.default_rng(seed); pro = [rock(4, i, .5, (1, r.uniform(.7, 1), r.uniform(.6, .9))) for i in range(9)]; P, S = [], []
    for i in range(n):
        s = min(.0032*(1/r.random())**.62, .052); side = r.random()
        if side < .72: x = (half+.02-abs(r.normal(0, .06)))*(1 if r.random() < .5 else -1); y = r.uniform(near, back)
        elif side < .84: x = r.uniform(-half, half); y = back-abs(r.normal(0, .09))
        else: x = r.uniform(-half, half); y = r.uniform(near, back); s *= .6
        P.append((x, y, s*.28)); S.append(s)
    return scatter(pro, P, S, mat, seed)
def pile(mat, seed=4):
    """the last bite: loose snow the blade is still standing in"""
    r = np.random.default_rng(seed); pro = [rock(4, 20+i, .55) for i in range(8)]; P, S = [], []
    for i in range(1500):
        x = r.normal(0, .19)*1.25; y = r.normal(.03, .055); top = .046*math.exp(-(x/.27)**2-((y-.03)/.075)**2)*(1+.4*math.sin(x*31)); s = min(.0055*(1/r.random())**.52, .036)
        if abs(x) < .40: P.append((x, y, r.uniform(-.2, 1)*top)); S.append(s)
    return scatter(pro, P, S, mat, seed, 'pile')
def on_blade(mat, root, seed=6):
    """snow stuck to the steel: along the bottom, in the corners, on the back lip"""
    r = np.random.default_rng(seed); pro = [rock(4, 40+i, .5, (1, 1, .6)) for i in range(7)]; bpy.context.view_layer.update(); M = root.matrix_world; P, S = [], []
    def put(u, v, s): z = float(SH.form(np.array(u), np.array(v))); P.append(M @ Vector((u, v, z+s*.10))); S.append(s)
    for i in range(520): u = r.uniform(-.262, .262); e = r.random(); put(u, abs(r.normal(0, .020+.030*(abs(u)/.28)**3)), .0025+.012*e**4)
    for i in range(260): sg = r.choice([-1, 1]); put(sg*(.266-abs(r.normal(0, .012))), r.uniform(.0, .15)*r.random()+.004, .003+.012*r.random()**3)
    for i in range(300): u = r.normal(.0, .15); u = float(np.clip(u, -.215, .215)); P.append(M @ Vector((u, SH.H-.003-abs(r.normal(0, .004)), float(SH.form(np.array(u), np.array(SH.H-.004)))+.003))); S.append(.005+.013*r.random()**2)
    return scatter(pro, P, S, mat, seed, 'stuck')
def thrown(mat, half, seed=9, near=-1.9, back=.42, depth=.42):
    """where the snow went: heaps of broken blocks along the top of both banks"""
    r = np.random.default_rng(seed); pro = [rock(4, 60+i, .42, (1, r.uniform(.7, 1), r.uniform(.6, .95))) for i in range(12)]; P, S = [], []
    for i in range(1700):
        sg = r.choice([-1, 1]); y = r.uniform(near, back+.1); hill = .5+.5*math.sin(y*3.1+sg*1.3+math.sin(y*7)); d = .10+abs(r.normal(0, .16+.10*hill)); top = .085*hill*math.exp(-((d-.20)/.17)**2); s = min(.010*(1/r.random())**.55, .115)*(.55+.6*hill); P.append((sg*(half+.05+d), y, depth+.004+r.uniform(0, .8)*top+s*.06)); S.append(s)
    return scatter(pro, P, S, mat, seed, 'thrown')
def light(season, to):
    if season == 'winter': sky((-90, '#9db3de'), (-3, '#c4d2ec'), (0, '#d3dcf0'), (8, '#c3d3f0'), (20, '#aac5f0'), (42, '#86aff0'), (90, '#6394e4'), strength=1.25, seen=((-90, '#ffd9bd'), (-1, '#ffd8b8'), (4, '#ffdcc6'), (9, '#f6d9dc'), (15, '#d6dcf0'), (24, '#b3ccf2'), (40, '#93b8f0')), show=1.75); sun(to, 7., lin('#ffd6b0'), .8)
    else: sky((-90, '#5a6b3c'), (-3, '#c9c39a'), (0, '#ffe3ae'), (8, '#fbe6bf'), (20, '#d5e2e2'), (42, '#9ccbea'), (90, '#5f9fd8'), strength=1.05, seen=((-90, '#ffeccb'), (-1, '#ffebc6'), (4, '#fff0d6'), (9, '#eef1e6'), (15, '#cfe4f2'), (24, '#a9d2f4'), (40, '#82bdf2')), show=1.8); sun(to, 6.0, lin('#ffcb88'), .8)
def street(season, tint, mid=0.):
    w = season == 'winter'; k = dict(snowy=w, tint=tint, hz=70., lit=3. if w else 0.4)
    house(-31, 66, 13, 8, 2.8, 6, wall='#a7988c', **k); house(-11.5, 78, 11, 8, 2.8, -3, wall='#8fa0a8', **k); house(11.5, 74, 12, 8, 2.8, -4, wall='#b08e78', **k); house(35, 68, 13, 9, 2.8, -9, wall='#a9a79a', **k)
    for i, (x, y, h) in enumerate([(-21, 84, 9), (-18, 92, 11), (-2.6, 92, 8), (2.6, 88, 7), (21, 82, 9), (24, 95, 11), (-43, 80, 10), (47, 82, 10)]): spruce(x, y, h, i, w, 70., tint)
DICE = float(os.environ.get('DICE', 1.8))
VIEW = dict(d=dict(w=2000, h=1125, half=.72, sun=(-.72, -.69, .43), loc=(0, -2.45, .68), lens=35.5, shift=(0, -.083)), p=dict(w=1200, h=2480, half=.47, sun=(-.62, -.78, .52), loc=(0, -2.75, .68), lens=92, shift=(0, .18)))
def scene(season, view, name, sub, scale=1., step=.0011, paint=None):
    v = VIEW[view]; hf = v['half']; s = reset(); light(season, v['sun']); tint = '#ffdcc4' if season == 'winter' else '#ffeccb'; street(season, tint); root, parts = SH.build(name, sub, step, paint); SH.pose(root, (0, 0, -.004), 2.5, 0)
    if season == 'winter':
        near = snow_mat(hz=300., tint=tint); f, _ = cut_snow(near, hf, near=-1.75, far=140., field=snow_mat('field', False, hz=300., tint=tint, soft=.35)); dice(f, DICE); lm = snow_mat('lump', False)
        for sg in (-1, 1): mesh('behind', [(sg*(hf+.02), -7, 0), (sg*(hf+.035), -7, .42), (sg*9, -7, .45), (sg*9, -1.74, .45), (sg*(hf+.035), -1.74, .42), (sg*(hf+.02), -1.74, 0)], [(0, 1, 4, 5), (1, 2, 3, 4)], lm, smooth=False)
        mesh('path', [(-1.2, -4, 0), (1.2, -4, 0), (1.2, 1, 0), (-1.2, 1, 0)], [(0, 1, 2, 3)], concrete_mat(edge=hf)); lumps(lm, half=hf); pile(lm); on_blade(lm, root); thrown(lm, hf)
    else: meadow(hf, .42, tint=tint)
    camera(v['loc'], (0, 0, v['loc'][2]), v['lens'], v['w'], v['h'], v['shift'], fstop=2. if view == 'd' else 7., focus=-v['loc'][1]-.08); return s
if __name__ == '__main__':
    a = sys.argv[1:]; season, view, sc, spp = a[0], a[1], float(a[2]), int(a[3]); scene(season, view, a[4] if len(a) > 4 else 'First Push', a[5] if len(a) > 5 else 'Snow & Lawn', step=.002 if sc < .6 else .0011, paint=a[6] if len(a) > 6 else None); render(f"{os.environ.get('OUT', os.path.join(HERE, 'raw'))}/hero-{season}-{view}.exr", spp, sc, noise=.05 if sc < .6 else .02)
