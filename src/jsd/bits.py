import sys;which=sys.argv[-1]
exec(open('/home/claude/work/bl.py').read())
from shapely.geometry import Point,Polygon,box as sbox
from shapely.ops import unary_union
from shapely import affinity
if which=='wrench':
    chrome=mat('c',(.93,.93,.94),.24,1);bump(chrome,14,.5,.0035);bump_done=1;nail=mat('n',(.35,.34,.33),.4,1);catcher(.012)
    def wrench(L,a):
        """combination wrench, ring end up; a = jaw size"""
        ring=Point(0,0).buffer(a*.86,64);neck=Polygon([(-a*.36,-a*.3),(a*.36,-a*.3),(a*.30,-L*.5),(a*.40,-L+a*.5),(-a*.40,-L+a*.5),(-a*.30,-L*.5)])
        head=affinity.scale(Point(0,-L).buffer(a*1.12,64),1,1.02);body=unary_union([ring,neck.buffer(a*.06),head]).buffer(a*.12).buffer(-a*.12)
        star=unary_union([affinity.rotate(Point(0,0).buffer(a*.60,6),r) for r in(0,30)])
        jaw=affinity.rotate(unary_union([sbox(-a*.5,-L-a*2,a*.5,-L-a*.0),Point(0,-L).buffer(a*.5,24)]),-15,origin=(0,-L))
        rec=sbox(-a*.14,-L*.72,a*.14,-L*.24).buffer(a*.08)
        return body.difference(star).difference(jaw),rec
    x=-.205
    for i,(L,a) in enumerate(((.30,.032),(.268,.0285),(.238,.025),(.21,.022),(.185,.019),(.162,.0165),(.14,.0145))):
        p,rec=wrench(L,a);rot=[.03,-.02,.045,-.01,.02,-.035,.015][i]
        o=shape(p,.0022+a*.05,.0011,chrome,(x,.17),rot,-.006);rg=rec.difference(rec.buffer(-a*.045));shape(rg,.0006,.0003,chrome,(x,.17),rot,-.0085-a*.05);shape(affinity.scale(Point(0,0).buffer(a*.80,64),1,1).difference(Point(0,0).buffer(a*.66,64)),.0006,.0003,chrome,(x,.17),rot,-.0085-a*.05)
        cyl((x,.02,.17+a*.52),(x,-.02,.17+a*.56),.0026,nail,16);cyl((x,-.02,.17+a*.56),(x,-.0225,.17+a*.56),.006,nail,24,.0008)
        x+=.062+a*.55-.012*i*.35
    world((1,1,1),(.72,.76,.8),(.05,.05,.06),.95);area((-.7,-.8,.95),(0,0,0),.14,.14,7,(1,.95,.86))
    shoot('/home/claude/work/js/wrench.png',1200,960,64,ortho=.56,loc=(-.005,-5,.03))
if which=='clock':
    from playwright.sync_api import sync_playwright as P
    import math as m
    t=''.join(f'<path d="M500 {60 if i%5 else 52}V{84 if i%5 else 108}" stroke="#17181a" stroke-width="{5 if i%5 else 15}" transform="rotate({i*6} 500 500)"/>' for i in range(60))
    n=''.join(f'<text x="{500+322*m.sin(i*m.pi/6):.0f}" y="{500-322*m.cos(i*m.pi/6)+42:.0f}" font-size="116" text-anchor="middle" font-family="A" fill="#17181a">{i}</text>' for i in range(1,13))
    H=f'<style>@font-face{{font-family:A;src:url(/home/claude/demos/mainfront/jsd/anton.woff2)}}*{{margin:0}}</style><svg width="1000" height="1000"><rect width="1000" height="1000" fill="#f4f3ee"/>{t}{n}<text x="500" y="672" font-size="54" text-anchor="middle" font-family="A" fill="#f04a1d">JSD AUTO SERVICE</text></svg>'
    open('/home/claude/work/js/face.html','w').write(H)
    with P() as p:
        b=p.chromium.launch();g=b.new_page(viewport={'width':1000,'height':1000});g.goto('file:///home/claude/work/js/face.html');g.wait_for_timeout(400);g.screenshot(path='/home/claude/work/js/face.png')
    catcher(.0);rim=mat('r',(.02,.02,.021),.28,0,.5);f=imgmat('f','/home/claude/work/js/face.png',.55)
    cyl((0,0,0),(0,-.022,0),.15,rim,128,.004)
    bpy.ops.mesh.primitive_torus_add(major_radius=.143,minor_radius=.0125,major_segments=160,minor_segments=32,location=(0,-.024,0),rotation=(math.pi/2,0,0));o=bpy.context.object;bpy.ops.object.shade_smooth();o.data.materials.append(rim)
    bpy.ops.mesh.primitive_circle_add(vertices=128,radius=.134,fill_type='NGON',location=(0,-.0235,0),rotation=(math.pi/2,0,0));o=bpy.context.object
    uv=o.data.uv_layers.new() if not o.data.uv_layers else o.data.uv_layers[0]
    for l in o.data.loops:
        v=o.data.vertices[l.vertex_index].co;uv.data[l.index].uv=(v.x/.268+.5,v.y/.268+.5)
    o.data.materials.append(f)
    world((1,1,1),(.7,.75,.8),(.25,.25,.25),.6);area((-.7,-.8,.9),(0,0,0),.15,.15,8,(1,.95,.86));area((.8,-1.4,.3),(0,0,0),.6,.9,5,(.9,.95,1))
    shoot('/home/claude/work/js/clock.png',900,900,64,ortho=.38,loc=(.006,-5,-.008))
if which=='wire':
    # one repeat of double-loop wire binding: 25.4 mm period with two loops
    blk=mat('b',(.03,.03,.032),.25,.4,.6);catcher(0);hole=mat('h',(.01,.01,.01),.9);P_=.0127
    for k in range(-3,4):
        cx=k*P_
        box(cx-.0032,cx+.0032,-.0004,.0002,-.0085,-.0045,hole,.0008);box(cx-.0032,cx+.0032,-.0004,.0002,.0045,.0085,hole,.0008)
        for dx in(-.0017,.0017):
            cu=bpy.data.curves.new('w','CURVE');cu.dimensions='3D';cu.bevel_depth=.00062;cu.bevel_resolution=6;s=cu.splines.new('POLY');pts=[(cx+dx,-.0074*math.sin(a),-.0066*math.cos(a)) for a in [math.pi*i/30 for i in range(31)]];s.points.add(30)
            for p,q in zip(s.points,pts):p.co=(*q,1)
            ob=bpy.data.objects.new('w',cu);sc.collection.objects.link(ob);cu.materials.append(blk)
    world((1,1,1),(.7,.75,.8),(.3,.3,.3),.8);area((-.05,-.12,.2),(0,0,0),.06,.06,.18,(1,.97,.9))
    shoot('/home/claude/work/js/wire.png',400,360,64,ortho=P_*2,loc=(P_/2,-1,0))
