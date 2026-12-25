"""The shots. Each one sets up kitchen.py's parts and leaves the scene ready to render."""
from kitchen import *
import tempfile
LAMP = (1., .47, .16)

def printed(lines, w=440, h=620, seed=0):
    """a ticket's print, as a picture to wrap on the paper. lines = [(text, size, bold, red)...]"""
    from PIL import Image, ImageDraw, ImageFont
    p = os.path.join(tempfile.gettempdir(), 'slip-%d.png' % (abs(hash((str(lines), w, h))) % 10**9))
    im = Image.new('RGB', (w, h), 'white'); d = ImageDraw.Draw(im); y = 92
    for t, sz, bold, red in lines:
        f = ImageFont.truetype(os.path.join(HERE, 'fonts', 'ticket-bold.ttf' if bold else 'ticket.ttf'), sz); d.text((30, y), t, font=f, fill=(190, 38, 22) if red else (38, 34, 36)); y += int(sz*1.42)
    im.save(p); return p
SLIPS = [[('TABLE 6', 46, 1, 0), ('', 14, 0, 0), ('2 DRY RIBS', 30, 1, 0), ('1 BEEF DIP', 30, 1, 0), ('  NO ONION', 30, 0, 1), ('1 FISH & CHIPS', 30, 1, 0), ('  X TARTAR', 30, 0, 1), ('1 POUTINE', 30, 1, 0)],
         [('PICKUP', 46, 1, 1), ('', 14, 0, 0), ('4 CHICKEN', 30, 1, 0), ('  FINGERS', 30, 1, 0), ('2 ONION RINGS', 30, 1, 0), ('1 COLESLAW', 30, 1, 0), ('  ON THE SIDE', 30, 0, 1)],
         [('TABLE 11', 46, 1, 0), ('', 14, 0, 0), ('1 LIVER', 30, 1, 0), ('  & ONIONS', 30, 1, 0), ('1 HOT TURKEY', 30, 1, 0), ('  X GRAVY', 30, 0, 1), ('2 COFFEE', 30, 1, 0)],
         [('BAR 2', 46, 1, 0), ('', 14, 0, 0), ('1 WINGS HOT', 30, 1, 0), ('1 PICKLES', 30, 1, 0), ('  X DILL DIP', 30, 0, 1)]]

def back_kitchen(zc, on=1.):
    """what you see through the window: far enough back to be soft"""
    st, dk, wl = steel('bksteel', .55, .32), plain('iron2', '#141414', .5), plain('wall', '#8f8a80', .55); fl = plain('floor', '#3a3430', .6); cop = plain('copper', (.62, .26, .13), .25, 1.)
    box('wall', (-60, 60), (38, 38.5), (-20, 30), wl, 0); box('floor', (-60, 60), (4, 38), (-12.4, -12), fl, 0); box('ceil', (-60, 60), (4, 38), (14, 14.4), plain('ceil', '#5d5850', .8), 0)
    box('hood', (-13, 9), (27, 36), (3.2, 9), st, .15); box('hoodlip', (-13.2, 9.2), (26.8, 27.3), (2.7, 3.5), st, .08)
    for x in (-9.5, -2, 5.5): area((x, 31, 3.1), (x, 31, -5), 3.2, 900*on + .01, (1, .80, .55), 1.2); box('hl', (x - 1.5, x + 1.5), (30.4, 31.6), (3.02, 3.1), glow('hl%d' % int(x*2), (1, .78, .5), 14*on + .03), 0)
    box('range', (-13, 9), (28, 35), (-12, -4.4), dk, .1); box('rangefront', (-13, 9), (27.7, 28), (-6.2, -4.4), st, .05)
    for i, (x, r, h, m) in enumerate(((-11, 1.7, 2.6, st), (-7.2, 1.4, 1.2, dk), (-3.4, 1.9, 1.9, cop), (.8, 1.5, .8, dk), (4.6, 1.8, 3.1, st), (7.6, 1.1, 1.6, st))):
        lathe('pot', [(0, 0), (r, 0), (r, h), (r - .06, h), (r - .06, .1), (0, .1)], m, (x, 30.5, -4.3), 64); lathe('flame', [(r*.35, .0), (r*.62, .13), (r*.5, .0)], glow('fl%d' % i, (.12, .30, 1), 3.2*on), (x, 30.5, -4.42), 48)
    tube('rack', [(-16, 21, 2.15), (16, 21, 2.15)], .09, st)
    for i, (x, r) in enumerate(((-12.4, 1.15), (-9.6, 1.5), (-6.6, 1.0), (-4.2, 1.35), (4.4, 1.5), (7.4, 1.1), (10., 1.4), (12.8, 1.1))):
        m = (st, dk, cop, dk, cop, st, dk, st)[i]; o = lathe('pan', [(0, 0), (r*.8, 0), (r, .45), (r - .05, .45), (r*.78, .06), (0, .06)], m, (x, 21, 2.0 - r - 1.5), 64); o.rotation_euler = (math.pi/2, 0, 0); box('ph', (x - .1, x + .1), (20.9, 21.05), (2.0 - 1.6, 2.1), m, .03)
    box('shelf', (12, 30), (30, 35), (-1.6, -1.4), st, .03); box('fridge', (13, 24), (31, 37), (-12, 5.4), st, .15); box('fridge2', (-30, -15.5), (31, 37), (-12, 6), st, .15)
    for x, y, z, c, k in ((15, 30.8, 3.8, (1, .12, .05), 60), (17.2, 30.8, 3.8, (.2, 1, .35), 30), (-18, 30.8, 1, (1, .5, .1), 40)): lathe('led', [(0, -.13), (.13, 0), (0, .13)], glow('led%d' % int(x*10), c, k), (x, y, z), 16)
    area((0, 22, 13), (0, 24, -10), 14, 1500*on + 90, (1, .87, .72) if on else (.55, .7, 1), 3)

def warmer(zc, x0=-11, x1=11, on=1.):
    """the strip heat lamp bolted under the shelf: folded steel with a glowing quartz tube in it"""
    st = steel('hood', .6, .24); y = 1.75; z = .18; t = .035
    P = rounded([(y - .55, z - .52), (y - .30, z), (y + .30, z), (y + .55, z - .52), (y + .55 - t*1.1, z - .52), (y + .28, z - t), (y - .28, z - t), (y - .55 + t*1.1, z - .52)], [.01, .05, .05, .01, .01, .04, .04, .01], 5); extrude_x('hoodfold', P, x0, x1, st)
    g = glow('quartz', (1, .33, .07), 26*on + .02) if on else plain('quartz', '#b9b2a6', .15); xs = np.arange(x0 + 1.2, x1 - 1, 3.1)
    for x in xs:
        tube('q', [(x - 1.35, y, z - .30), (x + 1.35, y, z - .30)], .05, g)
        for s in (-1, 1): box('cap', (x + s*1.35 - .09, x + s*1.35 + .09), (y - .09, y + .09), (z - .39, z - .02), plain('cer', '#d8d2c4', .5), .02)
        if on: area((x, y, z - .37), (x, y - .15, -6), 2.7, 330*on, LAMP, .30, 160)

ZC = dict(p=-5.6, l=-3.92)            # how far below the rail the counter sits
def pass_shot(name, mode, on=1., tickets=True, main=None, press=0., ink='#c4200f'):
    """the whole pass, dead straight on. mode p = phone, l = desktop"""
    reset(); zc = ZC[mode]; st = steel(); R = random.Random(3)
    rail(-9, 9, name, st, enamel(ink), 3.7 if mode == 'p' else 5.0, screws=((-2.02, 2.02) if mode == 'p' else (-6.2, -3.0, 3.0, 6.2)))
    under = steel('under', .60, .22); box('shelf', (-11, 11), (-.0, 5.2), (Z1 + .075, Z1 + .16), under, .01); box('shelf-edge', (-11, 11), (-.42, .02), (Z1 + .085, Z1 + 1.1), steel('edge', .62, .3), .03)
    warmer(zc, on=on)
    fr = -1.55; ctop = steel('counter', .60, .23, .8); extrude_x('counter', rounded([(fr, zc), (6.4, zc), (6.4, zc - 3.6), (fr, zc - 3.6)], [.09, 0, 0, 0], 8), -12, 12, ctop)
    for s in (-1, 1): box('jamb', (s*10.2 - .5, s*10.2 + .5), (-.1, 6), (-9, 2), under, .02)
    if tickets:
        imgs = [paper(printed(l), name='slip%d' % i) for i, l in enumerate(SLIPS)]; pk = paper(None, (.86, .56, .53), 'pink')
        for x, i, w, h, sd in ((-6.05, 0, 1.75, 2.45, 1), (-4.05, 1, 1.75, 2.2, 2), (4.0, 2, 1.75, 2.3, 5), (5.95, 3, 1.75, 1.95, 6)) if mode == 'l' else ((-2.62, 0, 1.6, 2.4, 1), (2.70, 2, 1.6, 2.1, 5)):
            ticket(w, h, imgs[i], (x, -.075, LIP[1] + .25), curl=.34, seed=sd, tilt=R.uniform(-.022, .022), back=pk)
        spike((-4.3 if mode == 'l' else -1.42, .9, zc), imgs, 14); plates((-6.3, 1.4, zc), 8) if mode == 'l' else None; plates((6.6, 1.7, zc), 5, 1.15, 5) if mode == 'l' else None
    if main: main()
    B = bell((3.0 if mode == 'l' else .98, -.35, zc), 1.42 if mode == 'l' else 1.36, press)
    back_kitchen(zc, on); world((.35, .40, .46), (.05, .04, .035), .20 if on else .13)
    k = 1. if on else .55
    area((-7, -11, 6.5), (0, 0, -1.5), 3.2, 900*k, (.96, .98, 1.), 2.2); area((8, -9, 2.5), (1, 0, -2.5), 1.2, 210*k, (1, .92, .84), 5); area((0, -13, -8), (0, 0, -5), 18, 330*k, (.95, .97, 1), 2.5); area((-2.5, -10, 0), (0, 0, -2.2), 4, 520*k, (1, .99, .97), 3); area((0, -7, 9), (0, -1, 0), 10, 180*k, (1, .97, .92), .5)
    return B

# picture plane is the front of the rail: units per frame width, and where the frame's middle sits
HERO = {'p': dict(W=1200, H=2372, width=4.2, cz=-3.33), 'l': dict(W=2600, H=1240, width=13., cz=-2.34)}
def pass_camera(mode):
    h = HERO[mode]; D = 14.; ez = -2.35; big = h['width']; return camera((0, YF - D, ez), (0, YF, ez), h['W'], h['H'], h['width'], shift=(0, (h['cz'] - ez)/big), focus=D, fstop=.55)

# the ticket your headline is printed on: width, how much of it shows below the rail
MAIN = {'p': dict(w=3.22, h=3.86, x=0.), 'l': dict(w=3.36, h=3.06, x=0.)}
def main_ticket(mode):
    """just the big ticket, lit by the same lamps, on nothing"""
    m = MAIN[mode]; made = []; mk = lambda: made.extend(ticket(m['w'], m['h'] + .25, paper(None, name='mainpaper'), (m['x'], -.085, LIP[1] + .25), curl=.42, seed=9, sway=.03, back=paper(None, (.86, .56, .53), 'pinkmain')))
    pass_shot('', mode, tickets=False, main=mk); pass_camera(mode)
    for o in bpy.context.scene.objects:
        if o.type in ('MESH', 'CURVE') and o not in made: o.visible_camera = False

def only(keep):
    for o in bpy.context.scene.objects:
        if o.type in ('MESH', 'CURVE') and o not in keep: o.visible_camera = False
def studio(k=1.):
    """plain, even light for the parts the page is built from"""
    world((.75, .78, .82), (.30, .29, .28), .55*k); area((-6, -12, 9), (0, 0, 0), 5, 620*k, (1, .99, .97), 3); area((7, -10, 1), (0, 0, 0), 3, 220*k, (.95, .98, 1), 6); area((0, -6, 8), (0, 0, 0), 24, 260*k, (1, 1, 1), .6)

def strip(name):
    """the rail by itself, for the parts of the page that hang from it. 24 units wide."""
    reset(); rail(-13, 13, name, steel(), enamel('#c4200f'), 5.2, screws=(-11, -7.5, -3.4, 3.4, 7.5, 11)); studio()
    c = camera((0, -40, -.02), (0, 0, -.02), 3000, 130, 24.); c.data.type = 'ORTHO'; c.data.ortho_scale = 24.

def slip():
    """one blank ticket, white with its pink copy. The page stretches the middle to fit whatever gets printed."""
    reset(); W, H = 3.2, 4.4; P = paper(None, name='sp', lift=.05); K = paper(None, (.86, .55, .52), 'spk', lift=.05); ticket(W, H, P, (0, 0, 0), curl=.42, seed=9, sway=.03, back=K); studio(1.1); area((0, -3, -7), (0, 0, -4), 3, 40, (1, 1, 1), 1)
    r = box('shade', (-4, 4), (-.35, .3), (.05, .6), plain('d', '#555555', .6), 0); r.visible_camera = False
    c = camera((0, -40, -2.25), (0, 0, -2.25), 860, 1160, 3.5); c.data.type = 'ORTHO'; c.data.ortho_scale = 3.5*1160/860

def groove():
    """the channel the marble rolls in, seen from the front"""
    reset(); st = steel(); P = rounded([(-.34, -.20), (-.34, .13), (-.30, .13), (-.30, -.155), (.02, -.155), (.02, .17), (.06, .17), (.06, -.20)], [.02, .012, .012, .05, .05, .012, .012, .02], 6); extrude_x('g', P, -13, 13, st); studio(); c = camera((0, -40, 0), (0, 0, 0), 2400, 80, 12.); c.data.type = 'ORTHO'; c.data.ortho_scale = 12.
def ball(i, n=16):
    """the marble, turning on the spot: frame i of n"""
    reset(); r = .5; o = marble((0, 0, 0), r, (0, 0, 0), seed=0); o.rotation_mode = 'QUATERNION'; from mathutils import Quaternion as Q; o.rotation_quaternion = Q((0, 1, 0), 2*math.pi*i/n) @ Q((1, 0, 0), math.radians(66))
    b = box('bk', (-3, 3), (1.1, 1.2), (-3, 3), plain('bk', '#b9bdc0', .6), 0); b.visible_camera = False; box('fl', (-3, 3), (-2, 1), (-.62, -.52), plain('fl', '#8d9194', .5), 0).visible_camera = False
    world((.95, .97, 1), (.25, .24, .23), .8); area((-2.2, -3, 3.2), (0, 0, 0), 1.3, 190); area((2.6, -2, .4), (0, 0, 0), .8, 50, (1, .9, .8), 2); c = camera((0, -8, 0), (0, 0, 0), 200, 200, 1.06); c.data.type = 'ORTHO'; c.data.ortho_scale = 1.06

def pen():
    """a stick pen lying on the counter, left there after drawing the map"""
    reset(); L = 7.2; bl = M('ink').set(Base_Color=lin('#16357f'), Roughness=.22, Coat_Weight=.5).m; wh = M('barrel').set(Base_Color=(.80, .80, .78), Roughness=.16, Coat_Weight=.6, Coat_Roughness=.05).m; mt = steel('tip', .7, .15, .2); hold = link(bpy.data.objects.new('pen', None)); ps = []
    def lx(name, prof, mat, seg=48): o = lathe(name, prof, mat, seg=seg); o.rotation_euler = (0, math.pi/2, 0); o.parent = hold; ps.append(o); return o
    lx('barrel', rounded([(0, -L/2), (.20, -L/2), (.20, L/2 - .3), (.19, L/2 - .2), (0, L/2 - .2)], [0, .02, .02, .02, 0], 4, False), wh, 6 if False else 48); lx('cone', rounded([(.17, L/2 - .3), (.165, L/2 - .1), (.07, L/2 + .32), (.05, L/2 + .36), (0, L/2 + .36)], [0, .05, .03, .01, 0], 5, False), wh); lx('nib', [(.045, L/2 + .33), (.022, L/2 + .52), (.012, L/2 + .55), (0, L/2 + .555)], mt); lx('plug', rounded([(0, -L/2 - .10), (.17, -L/2 - .10), (.19, -L/2 - .02), (.19, -L/2 + .1)], [0, .04, .02, 0], 5, False), bl); lx('band', [(.203, L/2 - .62), (.206, L/2 - .60), (.206, L/2 - .42), (.203, L/2 - .40)], bl)
    hold.rotation_euler = (0, 0, math.radians(58)); hold.location = (0, 0, .206); g = box('ground', (-20, 20), (-20, 20), (-.3, 0), plain('gr', '#d5d8d9', .8), 0); g.is_shadow_catcher = True
    world((.8, .85, .9), (.3, .3, .3), .5); area((-6, 5, 9), (0, 0, 0), 2.0, 900, (1, .98, .95)); area((7, -6, 6), (0, 0, 0), 5, 160, (.9, .95, 1)); c = camera((0, 0, 40), (0, 0, 0), 620, 860, 5.6); c.rotation_euler = (0, 0, 0); c.data.type = 'ORTHO'; c.data.ortho_scale = 5.6*860/620

def counter():
    """bare counter from above"""
    reset(); box('c', (-16, 16), (-12, 12), (-.2, 0), steel('ct', .62, .30, 1.), 0); world((.55, .60, .66), (.1, .1, .1), .45); area((-11, 9, 9), (-2, 1, 0), 5, 900, (1, .97, .93), 3); area((12, -6, 7), (3, 0, 0), 4, 260, (.85, .92, 1), 8); c = camera((0, 0, 40), (0, 0, 0), 1800, 1200, 18); c.rotation_euler = (0, 0, 0)

GRIPS = 16
def grip(t, name, ink='#c4200f'):
    """the rail cut open. t runs 0..1: the paper comes up, lifts the marble, and the marble drops and holds it"""
    reset(); st = steel(); rail(-9, 0, name, st, enamel(ink), 3.7, xc=-.40 - fit(name, 3.7)[1]/2); r = .105
    ease = lambda a, b: (lambda q: q*q*(3 - 2*q))(max(0, min(1, (t - a)/(b - a)))); top = -1.55 + 1.86*ease(0, .74) - .055*ease(.80, .92)
    up = ease(.50, .60)*(1 - ease(.80, .93)); wob = .012*math.sin(t*46)*up; cy, cz = -.133 - .035*up, -.315 + .078*up + wob
    marble((-.135, cy, cz), r, (.9 + 3.2*ease(.5, .95), .35, .5)); [marble((x, -.133, -.315), r, (x*3, x, 0), seed=i) for i, x in enumerate((-.62, -1.2, -1.9, -2.6))]
    P = paper(printed(SLIPS[1], 440, 620), (.88, .875, .86), 'gp'); ticket(1.75, 2.45, P, (-1.13, -.0335, top), curl=.22, sway=.0, seed=2)
    under = steel('under', .6, .22); box('shelf', (-11, .0), (0, 5.2), (Z1 + .075, Z1 + .16), under, .01); box('edge', (-11, 0), (-.42, .02), (Z1 + .085, Z1 + 1.1), steel('edge', .62, .3), .02)
    back_kitchen(-4, 1.); bpy.data.objects['floor'].location.z = -4
    for i, (x, y, z, c, k, rr) in enumerate(((-14, 3, 1.4, (1, .55, .2), 24, .30), (-17, 6, -.6, (1, .62, .3), 14, .34), (-12, 7.5, -2.4, (1, .32, .1), 12, .22), (-20, 2, -3, (1, .75, .5), 9, .3), (-16, 9, 3, (.8, .9, 1), 7, .3), (-13, 4.6, -4.4, (1, .5, .2), 10, .2))): lathe('bk', [(0, -rr), (rr*.7, -rr*.7), (rr, 0), (rr*.7, rr*.7), (0, rr)], glow('bk%d' % i, c, k), (x, y, z), 24)
    world((.45, .52, .60), (.10, .07, .05), .5); area((1.2, -5, 3.4), (-.6, -.3, 0), 2.6, 190, (1, .98, .95), 1.6); area((3.4, -.5, .1), (0, -.16, -.2), .7, 46, (.92, .97, 1), 1.2); area((-1.4, .7, -2.2), (-.8, 0, -.4), 1.6, 34, LAMP, .5); area((-3, -5, -2.5), (-1, 0, -.9), 2.4, 110, (1, .97, .93)); area((1.6, 1.6, -.9), (0, -.1, -.35), .6, 10, LAMP)
    camera((2.45, -1.95, -.02), (-.30, -.20, -.36), 1000, 1000, 1.52, focus=3.0, fstop=1.2)

def face_outline():
    from bpy_extras.object_utils import world_to_camera_view as w2c
    bpy.context.view_layer.update(); s = bpy.context.scene; q = [w2c(s, s.camera, Vector(v)) for v in ((-4., YF, Z1 + .03), (-.012, YF, Z1 + .03), (-.012, YF, Z0 + .01), (-4., YF, Z0 + .01))]; return [(p.x, 1 - p.y) for p in q]

def close(name, mode, press=0.):
    """last picture: down at the counter with the bell, the rail out of focus behind it"""
    reset(); zc = -3.92; rail(-9, 9, name, steel(), enamel('#c4200f'), 4.2, xc=-.9 if mode == 'l' else .2); under = steel('under', .60, .22); box('shelf', (-11, 11), (0, 5.2), (Z1 + .075, Z1 + .16), under, .01); box('shelf-edge', (-11, 11), (-.42, .02), (Z1 + .085, Z1 + 1.1), steel('edge', .62, .3), .03); warmer(zc)
    extrude_x('counter', rounded([(-3.4, zc), (6.4, zc), (6.4, zc - 3.6), (-3.4, zc - 3.6)], [.09, 0, 0, 0], 8), -12, 12, steel('counter', .60, .20, .8)); imgs = [paper(printed(l), name='slip%d' % i) for i, l in enumerate(SLIPS)]; pk = paper(None, (.86, .56, .53), 'pink'); R = random.Random(3)
    for x, i, w, h, sd in ((-4.2, 0, 1.75, 2.3, 1), (-2.2, 1, 1.75, 1.9, 2), (.2, 2, 1.75, 2.2, 5), (2.3, 3, 1.75, 1.8, 6), (4.3, 1, 1.75, 2.1, 8)): ticket(w, h, imgs[i], (x, -.075, LIP[1] + .25), curl=.34, seed=sd, tilt=R.uniform(-.022, .022), back=pk)
    bell((1.15 if mode == 'l' else 0, -2.1, zc), 1.5, press); back_kitchen(zc); world((.35, .40, .46), (.05, .04, .035), .18)
    area((-5, -9, 3.5), (0, -1.5, -3), 2.2, 430, (.96, .98, 1.), 2.2); area((6, -6, 1), (1, -2, -3.4), .8, 90, (1, .88, .74), 4); area((0, -9, -7), (0, 0, -4), 6, 60, (.92, .96, 1), 2)
    if mode == 'l': camera((-1.1, -8.2, -2.85), (0, -2.1, -3.02), 2400, 1200, 5.0, focus=6.05, fstop=.55)
    else: camera((-.55, -8.4, -2.75), (0, -2.1, -2.62), 1200, 1440, 2.45, focus=6.2, fstop=.55)

# numbers the page and render.py share. All in the picture's own units (13 or 4.2 across) unless it says otherwise.
LIPLINE = {'p': 1.262, 'l': 1.108}                                # how far down the picture the rail ends and paper starts
SPRITE = {'p': (.4725, 1.26, 3.3425, 3.9988), 'l': (4.81, 1.11, 3.465, 3.265)}         # left, top, width, height of the big ticket
DING = {'p': (.55, .63, .92, .81), 'l': (.66, .55, .80, .79), 'cl': (.56, .36, .88, .92), 'cp': (.15, .50, .85, .99)}   # shares of the picture
COUNTER = {'p': (.644, .806), 'l': (.670, .782), 'cl': (.60, 1.1), 'cp': (.70, 1.1)}                        # top and bottom of the counter, same shares
