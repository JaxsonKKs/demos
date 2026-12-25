"""One function per picture. K scales the size, S the quality. Each returns nothing and writes PNGs into tmp."""
import math, os, json
import valve as v
from valve import bpy, lin
WALL = 1.18; TILT = math.radians(20)
TURN = 72           # the wheel looks the same every 72 degrees, so a few pictures across that make an endless turn

def on_the_wall(name, paint, wall, vox):
    v.reset(); g, w = v.valve(name, paint, vox); w.rotation_euler.z = math.radians(12)
    cu, so = v.m_copper(0, [-2.25, 2.25]), v.m_solder(); v.pipe_x(2.15, 16, cu); v.pipe_x(-16, -2.15, cu); v.joint(2.22, so, 1); v.joint(-2.22, so, -1)
    v.box('wall', (70, .2, 50), (0, WALL + .1, 0), v.m_wall(wall), 0); return w
def daylight():
    v.world((.55, .60, .66), (.16, .16, .17), .8); v.sun((-.8, -1.15, .75), 3.4, 2.5)
    v.area((-5, -7, 6), (0, 0, .5), (3, 6), 420, (1, .98, .95)); v.area((6, -6, 2), (0, 0, 0), (1.2, 7), 160, (.85, .93, 1))
    v.card((0, -9, -3.3), (0, 0, 0), (30, 3.0), (1.5, 1.42, 1.3)); v.card((0, -7, -7.4), (0, 0, 0), (30, 3), (.01, .01, .012)); v.card((0, -10, 1.2), (0, 0, 0), (30, 2), (.02, .02, .025)); v.card((0, -7, 9), (0, 0, 0), (26, 2.5), (2.2, 2.2, 2.2))
def spin(w, tmp, tag, region, spp, turn, n=8, alpha=False):
    """the same picture with the wheel a little further round each time, cropped to the wheel"""
    a = w.rotation_euler.z
    for i in range(n):
        w.rotation_euler.z = a + turn * math.radians(TURN / n * i); v.render(f'{tmp}/{tag}-{i:02d}.png', spp, .03, region=region, alpha=alpha)
    w.rotation_euler.z = a

def around():
    """the box in the picture that the handwheel can ever touch"""
    p = [v.project((1.52 * math.cos(a), 1.52 * math.sin(a), v.WHEEL_Z + z)) for a in [i * .3 for i in range(21)] for z in (-.22, .46)]; return (max(0, min(x for x, _ in p)), max(0, min(y for _, y in p)), min(1, max(x for x, _ in p)), max(y for _, y in p))
HERO = dict(l=(2400, 1350, 11.2, 0.), p=(1200, 2340, 5.4, 1.1))          # size, units across, how far the middle of the picture sits above the pipe
def hero(m, name, paint, wall, tmp, K, S, vox, frames=True, still=True):
    w = on_the_wall(name, paint, wall, vox); daylight(); W, H, across, up = HERO[m]; R = 26; c, s = math.cos(TILT), math.sin(TILT)
    v.camera((0, -R * c - up * s * 0, R * s + up), (0, 0, up), across, int(W * K), int(H * K))
    if still: v.render(f'{tmp}/hero-{m}.png', int(96 * S), .025)
    if frames: r = around(); spin(w, tmp, f'spin-{m}', r, int(60 * S), -1); json.dump(r, open(f'{tmp}/spin-{m}.json', 'w'))

CLOSE = dict(l=(2400, 1100, 10.4), p=(1200, 1200, 5.6))
def close(m, name, paint, tmp, K, S, vox, frames=True, still=True):
    """after hours: one warm lamp, the water back on"""
    w = on_the_wall(name, paint, '#17465c', vox); W, H, across = CLOSE[m]; [v.strap(x, WALL, v.m_copper(2), v.m_steel()) for x in (-4.4, 4.4)]
    v.world((.030, .050, .075), (.008, .010, .014), 1.); v.area((-4.4, -3.0, 5.2), (0, 0, .3), (.9, .9), 620, (1, .66, .34), 'DISK'); v.area((7, -5, 3), (0, 0, 0), (1, 6), 95, (.35, .62, 1)); v.card((0, -9, -1.0), (0, 0, 0), (12, 2.2), (.95, .55, .26)); v.card((0, -7, 8), (0, 0, 0), (26, 1.6), (.5, .36, .22))
    R = 15; az, el = math.radians(-24 if m == 'l' else -16), math.radians(9); at = (.55 if m == 'l' else .1, 0, .85); v.camera((at[0] + R * math.sin(az) * math.cos(el), -R * math.cos(az) * math.cos(el), at[2] + R * math.sin(el)), at, across, int(W * K), int(H * K))
    if still: v.render(f'{tmp}/close-{m}.png', int(110 * S), .022, exposure=.35)
    if frames: r = around(); spin(w, tmp, f'cspin-{m}', r, int(66 * S), 1); json.dump(r, open(f'{tmp}/cspin-{m}.json', 'w'))

STAGE = (1150, 1725, 4.6)
def stage(paint, tmp, K, S, vox):
    """looking straight at the handle, pipe running down the page, split below it"""
    v.reset(); g, w = v.valve('', paint, vox, plate=False); w.rotation_euler.z = math.radians(-90 + 0); cu, so = v.m_copper(0, [-2.25, 2.25]), v.m_solder()
    v.pipe_x(-9, -2.15, cu); v.joint(2.22, so, 1); v.joint(-2.22, so, -1); v.burst(2.15, 12, 3.45, cu, vox)
    f = v.box('wall', (60, 60, .2), (0, 0, -WALL - .1), v.m_flat('#1b4152', .6), 0); f.is_shadow_catcher = True
    v.world((.50, .56, .62), (.10, .11, .12), .75); v.sun((-.75, -.70, 1.2), 2.9, 2.5); v.area((-6, -5, 8), (0, 0, 1), (4, 4), 520, (1, .97, .93)); v.area((3, 7, 6), (0, 0, 0), (7, 1.2), 200, (.8, .92, 1)); v.card((0, -2.6, 14), (0, 0, 0), (30, 1.4), (.01, .01, .012)); v.card((0, 5, 12), (0, 0, 0), (30, 2.2), (1.8, 1.8, 1.8))
    W, H, across = STAGE; c = v.camera((1.15, 0, 26), (1.15, 0, 0), across, int(W * K), int(H * K)); c.rotation_euler = (0, 0, math.pi / 2)
    v.render(f'{tmp}/stage.png', int(80 * S), .014, alpha=True); cx, cy = v.project((0, 0, 2.66)); ex = v.project((0, 1.26, 2.66))[0] - cx; q = ex * 1.13; r = (cx - q, cy - q * W / H, cx + q, cy + q * W / H)
    spin(w, tmp, 'tspin', r, int(56 * S), -1, 12, True); json.dump(dict(wheel=r, split=v.project((3.45, 0, .7)), ends=(v.project((2.85, 0, .6)), v.project((4.05, 0, .6)))), open(f'{tmp}/stage.json', 'w'))

FIND = dict(l=(2400, 1200, 20.6), p=(1200, 1320, 12.8))
def find(paint, tmp, K, S, vox, ms='lp'):
    """a basement: water comes up through the floor, meets the main shutoff, then the meter, then a second valve"""
    for m in ms:
        v.reset(); cu, cx_, so = v.m_copper(0), v.m_copper(0, [.4]), v.m_solder(); X0, X1, TOP = -3.6, 5.4, 6.1
        g, w = v.valve('', paint, max(vox, .016), plate=False); w.rotation_euler.z = .5; g.rotation_euler = (0, -math.pi / 2, 0); g.location = (X0, 0, 3.0)
        t = v.link(v.D.objects.new('t', None)); g.parent = t; g.location = (0, 0, 0); g.rotation_euler = (0, -math.pi / 2, 0); t.location = (X0, 0, 3.05); t.rotation_euler = (0, 0, math.radians(68))     # stem out toward you, a bit to the left
        v.straight((X0, 0, -1), (X0, 0, .9), v.m_copper(0, [1.9])); v.straight((X0, 0, 5.2), (X0, 0, TOP - 1.2), cx_); b = 1.2
        v.elbow((X0 + b, 0, TOP - b), math.pi / 2, b, v.m_copper(1), so); v.straight((X0 + b, 0, TOP), (-1.0, 0, TOP), cu); me = v.meter(); me.location = (.35, 0, TOP); me.scale = (.95,) * 3; v.straight((1.9, 0, TOP), (X1 - b, 0, TOP), cu)
        bv, l = v.lever_valve('#1c5f9e'); bv.location = (3.05, 0, TOP); bv.rotation_euler = (math.radians(62), 0, 0); bv.scale = (.82,) * 3; v.elbow((X1 - b, 0, TOP + b), -math.pi / 2, b, v.m_copper(1), so); v.straight((X1, 0, TOP + b), (X1, 0, 22), v.m_copper(0, [.4]))
        v.tube('wire', [(1.1, .2, TOP + .9), (1.7, .55, TOP + 1.5), (1.9, .9, TOP + 2.8), (1.95, 1.0, TOP + 5), (1.95, 1.0, 22)], .055, v.m_flat('#8d8f8c', .5, 'wire'))
        s = v.M('concrete'); n = s.noise(.45, 9, .66); q = s.noise(3.2, 8, .7); c = s.mix(s.ramp(n, (.32, 0.), (.72, 1.)), (.42, .415, .40), (.235, .232, .225)); c = s.mix(s.math('MULTIPLY', s.ramp(q, (.55, 0.), (.75, 1.)), .5), c, (.17, .167, .16)); pits = s.n('TexVoronoi', _Scale=2.3); s.l(s.co(), pits.inputs['Vector']); pit = s.ramp(pits.outputs[0], (.035, 0.), (.075, 1.)); c = s.mix(pit, (.07, .068, .065), c); s.set(Base_Color=c, Roughness=.82, Normal=s.bump(pit, .5, .05, s.bump(q, .35, .05, s.bump(s.noise(22, 4), .22, .02))))
        v.box('wall', (70, .4, 60), (0, 1.5, 10), s.m, 0); v.box('floor', (70, 40, .4), (0, -14, -.2), s.m, 0)
        for x in (-13.1, -7.4): v.box('seam', (.05, .03, 60), (x, 1.29, 10), v.m_flat('#4a4946', .9, 'seam'), 0)       # form lines left in the pour
        for x in (-10.2,): v.lathe('tie', [(.0001, 0), (.16, 0), (.2, .02)], v.m_flat('#3a3936', .9, 'tie'), 'Z', 40).matrix_world = v.Matrix.Translation((x, 1.285, 6.2)) @ v.Matrix.Rotation(math.pi / 2, 4, 'X')
        v.lathe('sleeve', [(.52, 0), (.84, 0), (.84, .10), (.76, .17), (.52, .19)], v.m_flat('#2a2a29', .8, 'sleeve'), 'Z', 96).location = (X0, 0, 0)
        v.world((.20, .24, .28), (.05, .05, .05), .55); v.sun((-.9, -1.0, 1.0), 2.5, 2.0, (1, .95, .87)); v.area((-7.5, -7, 8), (X0, 0, 3), (2.4, 2.4), 620, (1, .90, .76)); v.area((9, -8, 9), (3, 0, 5), (2, 5), 260, (.75, .87, 1)); v.card((0, -12, 4), (0, 0, 4), (30, 2.6), (1.1, 1.05, 1.)); v.card((0, -11, -.5), (0, 0, 4), (30, 3), (.02, .02, .02))
        W, H, across = FIND[m]; at = (3.1, 0, 4.45) if m == 'l' else (.1, 0, 5.3); v.camera((at[0] - 3.2, -24, at[2] + 7.2), at, across, int(W * K), int(H * K)); v.render(f'{tmp}/find-{m}.png', int(84 * S), .025, exposure=.55)
        json.dump(dict(wheel=v.project((X0 - 1.0, -2.45, 3.05)), valve=v.project((X0, 0, 3.05)), street=v.project((X0, 0, .5)), meter=v.project((.35, 0, TOP + 1.2)), lever=v.project((3.05, -1, TOP + .4)), house=v.project((X1, 0, TOP + 2.2))), open(f'{tmp}/find-{m}.json', 'w'))

def bends(tmp, K, S):
    """a square loop of pipe. The page cuts it into corners and straights, so one light falls on all of them"""
    v.reset(); cu, el, so = v.m_copper(0), v.m_copper(1), v.m_solder(); q, b = 4.0, 1.15; c = v.math.pi
    for sx, sz, a in ((1, 1, 0), (-1, 1, c / 2), (-1, -1, c), (1, -1, -c / 2)): v.elbow((sx * (q - b), 0, sz * (q - b)), a, b, el, so)
    e = q - b; [v.straight(p, r, cu) for p, r in (((-e, 0, q), (e, 0, q)), ((-e, 0, -q), (e, 0, -q)), ((q, 0, -e), (q, 0, e)), ((-q, 0, -e), (-q, 0, e)))]
    f = v.box('wall', (60, .2, 60), (0, .82, 0), v.m_flat('#dfe7e8', .6), 0); f.is_shadow_catcher = True; soft_front(); v.camera((0, -40, 0), (0, 0, 0), 10, int(1400 * K), int(1400 * K), ortho=True); v.render(f'{tmp}/bends.png', int(72 * S), .014, alpha=True)
def soft_front():
    v.world((.62, .66, .70), (.20, .20, .21), .85); v.sun((-.7, -1.3, .8), 2.6, 9); v.area((-6, -8, 7), (0, 0, 0), (3, 6), 420); v.card((0, -11, 2.6), (0, 0, 0), (40, 1.6), (2.4, 2.4, 2.4)); v.card((0, -11, -4.2), (0, 0, 0), (40, 3), (.012, .012, .014)); v.card((-9, -9, 0), (0, 0, 0), (1.4, 40), (2., 2., 2.)); v.card((7, -9, 0), (0, 0, 0), (3, 40), (.02, .02, .022))
def levers(paint, tmp, K, S):
    """one branch of the week: a tee off the main, a quarter-turn valve, then pipe running off the page"""
    for shut in (0, 1):
        v.reset(); bv, l = v.lever_valve(paint, bool(shut)); bv.rotation_euler = (math.radians(90), 0, 0); cu, el, so = v.m_copper(0, [-1.1, 1.1]), v.m_copper(1), v.m_solder(); v.pipe_x(1.0, 12, cu); v.pipe_x(-3.0, -1.0, cu); [v.joint(s * 1.12, so, s) for s in (-1, 1)]
        T = -3.1; b = v.PIPE + .055; c = [(v.PIPE, -.90), (b, -.89), (b + .02, -.86), (b + .02, -.52), (b, -.50), (b, .50), (b + .02, .52), (b + .02, .86), (b, .89), (v.PIPE, .90)]; v.lathe('tee', c, el, 'Z', 128).location = (T, 0, 0)
        v.lathe('arm', [(b, T), (b, T + .60), (b + .02, T + .62), (b + .02, T + .98), (b, T + 1.0), (v.PIPE, T + 1.01)], el, 'X', 128); v.lathe('s', [(b, T + .99), (v.PIPE + .01, T + 1.05)], so, 'X', 96); [v.lathe('s', [(b, s * .88), (v.PIPE + .01, s * .95)], so, 'Z', 96) for s in (-1,)]
        f = v.box('wall', (60, .2, 60), (0, .98, 0), v.m_flat('#dfe7e8', .6), 0); f.is_shadow_catcher = True; soft_front(); v.camera((.8, -40, 0), (.8, 0, 0), 9.6, int(1056 * K), int(550 * K), ortho=True); v.render(f'{tmp}/lever-{"shut" if shut else "open"}.png', int(72 * S), .014, alpha=True)
