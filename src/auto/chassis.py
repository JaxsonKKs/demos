from parts import *
import random
def bodies(color):
    M=materials(); en=mat_paint('engine',color); en2=mat_iron('alloy',(.42,.43,.43),.0,.9); prim=mat_iron('primer',(.40,.43,.41),.02,.05); black=mat_rubber('plastic',(.02,.021,.022),.42); seat=mat_rubber('seat',(.060,.075,.068),.5); ex=mat_iron('exhaust',(.36,.34,.31),.22,.9)
    tyre=tyre_mat(); rim=mat_steel('rim',(.55,.56,.57),.3); white=mat_rubber('tank',(.72,.72,.66),.4)
    # chassis frame: X across (driver = -X), Y forward, Z up
    def B(n,sz,lo,m,bev=.12,rot=None): return box(n,sz,lo,m,bev,3,rot)
    # floor, tunnel, sills
    B('floor',(11.6,20,.18),(0,-1.4,1.9),prim,.05); B('tunnel',(2.3,17,.9),(0,-1.2,2.15),prim,.3)
    for i in range(9): 
        for sx in(-1,1): B('rib',(3.4,.34,.16),(sx*3.4,-9.2+i*2.05,2.02),prim,.07)
    for sx in(-1,1):
        B('sill',(1.0,21.5,1.5),(sx*6.4,-1.2,2.3),prim,.25); B('rail',(.95,9.5,1.0),(sx*4.6,14.6,3.0),prim,.2); B('rrail',(.95,9,1.0),(sx*4.6,-15,3.0),prim,.2)
        lathe_z('tower',[(.55,4.9),(1.55,4.7),(1.7,4.5),(1.75,3.0),(1.2,3.0)],prim,(sx*5.55,13.3,0)); lathe_z('mount',[(.01,5.25),(.42,5.25),(.5,5.0),(1.0,4.98),(1.0,4.85),(.01,4.85)],M['rubber'],(sx*5.55,13.3,0))
        for a in range(3): lathe_z('mb',[(.01,5.3),(.17,5.3),(.17,4.8),(.01,4.8)],M['zinc'],(sx*5.55+.75*math.cos(a*2.094+.5),13.3+.75*math.sin(a*2.094+.5),0),6)
        spring((sx*5.1,-13.2),1.0,3.9,2.0,en2); lathe_z('ss',[(.01,4.1),(1.05,4.1),(1.1,3.9),(.01,3.9)],M['iron'],(sx*5.1,-13.2,0))
        tube('damper',[(sx*5.6,-15.1,2.0),(sx*5.4,-14.9,4.3)],.32,black)
        # arms and shafts
        tube('arm',[(sx*3.2,11.5,1.7),(sx*5.4,12.6,1.6),(sx*6.6,13.5,1.7)],.38,M['iron']); tube('arm',[(sx*3.4,15.4,1.7),(sx*5.4,14.4,1.6),(sx*6.6,13.5,1.7)],.32,M['iron'])
        tube('trail',[(sx*4.9,-9.6,2.2),(sx*5.6,-11.5,2.1),(sx*6.2,-13.4,2.9)],.52,M['iron'])
        tube('shaft',[(sx*1.6,13.6,3.1),(sx*6.5,13.5,3.2)],.24,M['zinc'])
        for a,b in((2.3,3.1),(5.6,6.4)):
            for k in range(4): r=.62-.07*k if a<3 else .41+.07*k; tube('boot',[(sx*(a+k*.2),13.58,3.12),(sx*(a+k*.2+.12),13.57,3.13)],r,M['rubber'])
        tube('tierod',[(sx*2.4,11.2,2.9),(sx*6.6,11.6,3.0)],.16,M['zinc'])
    tube('beam',[(-5.6,-11.8,2.3),(0,-11.6,2.3),(5.6,-11.8,2.3)],.55,M['iron']); tube('rack',[(-3.2,11.2,2.9),(3.2,11.2,2.9)],.33,en2)
    for sx in(-1,1): tube('rackboot',[(sx*2.4,11.2,2.9),(sx*3.6,11.25,2.9)],.42,M['rubber'])
    # nose
    tube('bumper',[(-7.2,17.6,3.3),(-5.8,18.9,3.3),(0,19.5,3.3),(5.8,18.9,3.3),(7.2,17.6,3.3)],.45,prim)
    B('rad',(8.2,.7,3.8),(0,18.0,3.2),black,.08); B('radcore',(7.4,.5,3.4),(0,18.35,3.2),en2,.03); B('radtop',(8.6,.95,.5),(0,18.0,5.05),black,.15)
    lathe_y('shroud',[(1.5,-.5),(1.62,-.5),(1.62,0),(1.5,0)],black,(1.6,17.6,3.3)); lathe_y('shroud',[(1.5,-.5),(1.62,-.5),(1.62,0),(1.5,0)],black,(-2.2,17.6,3.3))
    # engine, sideways like most front-drive cars
    B('block',(5.2,2.7,3.0),(1.2,15.0,3.0),M['iron'],.2); B('head',(5.3,2.4,1.1),(1.2,15.05,4.9),en2,.12)
    B('cover',(5.0,2.0,.62),(1.2,15.05,5.6),en,.24)
    for i in range(7): B('fin',(4.4,.09,.12),(1.2,14.42+i*.21,5.93),en,.035)
    for i in range(4): B('coil',(.62,.72,.3),(-.5+i*1.12,15.05,6.05),black,.08); lathe_z('cb',[(.01,6.27),(.1,6.27),(.1,6.1),(.01,6.1)],M['zinc'],(-.5+i*1.12+.2,15.3,0),6)
    lathe_z('oilcap',[(.01,6.3),(.36,6.3),(.42,6.22),(.42,5.8),(.01,5.8)],black,(3.35,14.75,0),10)
    for i in range(4): tube('runner',[(-.5+i*1.12,15.9,5.0),(-.5+i*1.12,16.55,5.3),(-.5+i*1.12,16.75,4.6)],.34,en2)
    tube('plenum',[(-1.2,16.85,4.5),(3.6,16.85,4.5)],.62,en2)
    for i in range(4): tube('header',[(-.5+i*1.12,13.9,4.7),(-.4+i*1.0,13.2,4.6),(.55+i*.25,12.6,3.2)],.27,ex)
    for (x,z,r) in((4.2,3.6,.95),(4.2,5.1,.55),(4.2,2.3,.8)): pass
    for yy,z,r in((15.1,2.7,.95),(16.2,4.1,.55),(14.0,4.2,.6),(15.3,4.9,.5)): lathe_x('pulley',cham([(.1,0),(r,0),(r,.1),(r-.08,.14),(r-.08,.26),(r,.3),(r,.4),(.1,.4)],.02),black if r>.9 else M['zinc'],(4.0,yy,z))
    lathe_x('bell',[(.01,0),(1.75,0),(1.8,-.2),(1.65,-1.2),(1.25,-1.9),(1.15,-3.0),(.9,-3.2),(.01,-3.2)],en2,(-1.45,14.7,3.2)); B('gear',(1.6,1.9,1.5),(-3.6,14.0,3.1),en2,.35)
    B('batt',(1.75,2.5,1.9),(-5.3,17.0,4.3),black,.1); B('bl',(1.75,2.5,.25),(-5.3,17.0,5.3),mat_rubber('bl',(.05,.06,.06),.35),.06)
    for d,c in((-.7,M['zinc']),(.7,M['zinc'])): lathe_z('term',[(.01,5.8),(.16,5.8),(.2,5.4),(.01,5.4)],c,(-5.7,17.0+d,0),24); tube('cable',[(-5.7,17+d,5.7),(-5.2,16.6+d,5.9),(-4.4,15.6+d*.4,5.2),(-3.4,15.2,4.4)],.11,mat_rubber('red',(.45,.02,.01),.4) if d>0 else black)
    B('air',(2.0,2.2,1.6),(5.6,17.0,4.4),black,.25); tube('duct',[(5.2,16.0,4.8),(4.9,15.0,6.0),(3.9,16.6,5.4),(3.6,16.8,4.6)],.38,black)
    B('res',(1.2,1.5,1.2),(5.9,10.9,4.6),white,.3); lathe_z('rc',[(.01,5.6),(.33,5.6),(.33,5.1),(.01,5.1)],black,(5.9,10.9,0),12)
    B('bf',(1.0,1.2,.7),(-4.0,10.7,5.0),white,.2); lathe_y('boost',[(.01,-1.3),(1.1,-1.25),(1.25,-.7),(1.1,-.05),(.01,0)],black,(-4.0,10.4,4.3)); lathe_z('bfc',[(.01,5.7),(.36,5.7),(.36,5.3),(.01,5.3)],mat_rubber('yc',(.65,.35,.02),.4),(-4.0,10.8,0),12)
    B('wall',(12.6,.25,3.2),(0,9.3,3.6),prim,.08); B('cowl',(12.8,1.1,.4),(0,9.0,5.2),black,.12)
    # exhaust, front to back
    tube('ex1',[(.9,12.6,3.0),(.7,11.6,1.9),(.35,10,2.55),(0,8.2,2.95),(0,5,2.95)],.36,ex); lathe_y('cat',[(.36,-1.9),(.85,-1.35),(.9,1.3),(.36,1.9)],ex,(0,4.0,3.0),(1.15,1,.75))
    tube('ex2',[(0,2.4,2.95),(0,-2,2.95),(0,-6.4,2.95)],.34,ex); lathe_y('resonator',[(.34,-1.9),(.78,-1.6),(.78,1.6),(.34,1.9)],ex,(0,-7.6,3.0))
    tube('ex3',[(0,-9.4,2.95),(.2,-10.8,3.3),(.9,-12.4,3.6),(1.5,-14.2,3.2),(1.2,-15.6,2.9)],.34,ex)
    lathe_x('muffler',[(.01,-2.7),(1.0,-2.66),(1.12,-2.5),(1.12,2.5),(1.0,2.66),(.01,2.7)],ex,(.9,-16.6,2.9),(1,1.15,.72)); tube('tail',[(3.4,-16.8,2.8),(4.2,-17.1,2.8),(4.5,-18.2,2.8),(4.5,-19.3,2.8)],.33,M['zinc'])
    tube('rbumper',[(-7.2,-17.7,3.3),(-5.8,-18.8,3.3),(0,-19.2,3.3),(5.8,-18.8,3.3),(7.2,-17.7,3.3)],.42,prim)
    B('fuel',(4.4,3.4,1.5),(-3.1,-8.6,2.7),black,.45); lathe_z('sender',[(.01,3.6),(.7,3.6),(.75,3.4),(.01,3.4)],M['zinc'],(-3.1,-8.6,0),32)
    # two seats and a steering wheel, so anyone can tell which way it is facing
    for sx in(-1,1):
        B('cush',(4.0,4.4,1.3),(sx*3.3,1.9,3.5),seat,.5); B('back',(3.9,1.3,5.6),(sx*3.3,-1.2,5.6),seat,.55,(.38,0,0)); B('head',(2.1,.8,1.5),(sx*3.3,-2.5,8.9),seat,.35,(.38,0,0))
        for k in(-1,1): B('bol',(.8,4.0,1.0),(sx*3.3+k*1.75,1.9,3.95),seat,.4); B('bb',(.75,1.2,4.4),(sx*3.3+k*1.7,-.85,5.6),seat,.4,(.38,0,0))
    B('dash',(12.0,2.0,1.5),(0,7.7,5.2),black,.6)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.75,minor_radius=.17,major_segments=96,minor_segments=16,location=(-3.3,5.0,6.5),rotation=(-.95,0,0)); w=bpy.context.object; w.data.materials.append(black); shade(w,80)
    B('sp',(3.2,.5,.16),(-3.3,5.0,6.5),black,.07,(-.95,0,0)); tube('col',[(-3.3,5.0,6.5),(-3.3,7.4,4.9)],.3,black)
    return M,tyre,rim
def _swap(o,ax,loc,sc=(1,1,1)):
    R={'z':Matrix.Rotation(math.radians(90),4,'X'),'y':Matrix.Identity(4),'x':Matrix.Rotation(math.radians(-90),4,'Z')}[ax]
    o.matrix_world=Matrix.Translation(loc)@Matrix.Diagonal((*sc,1))@R; return o
def lathe_z(n,p,m,loc,seg=64): return _swap(lathe(n,p,m,seg),'z',loc)     # y in the profile = height
def lathe_y(n,p,m,loc,sc=(1,1,1),seg=64): return _swap(lathe(n,p,m,seg),'y',loc,sc)
def lathe_x(n,p,m,loc,sc=(1,1,1),seg=64): return _swap(lathe(n,p,m,seg),'x',loc,sc)
def spring(c,r,z1,z0,mat):
    cu=bpy.data.curves.new('spring','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.14; cu.bevel_resolution=4; sp=cu.splines.new('POLY'); n=240; sp.points.add(n)
    for i,p in enumerate(sp.points): a=i/n*2*math.pi*5; p.co=(c[0]+r*math.cos(a),c[1]+r*math.sin(a),z0+(z1-z0)*i/n,1)
    o=bpy.data.objects.new('spring',cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(mat)
def tyre_mat():
    s=N('tyre'); s.set(Roughness=.72); s.b.inputs['Base Color'].default_value=(.022,.022,.023,1); return s.m
def wheel(at,side,tyre,rim,M):
    """side = -1 driver, +1 passenger. Real tread blocks, five double spokes, brake behind them."""
    obs=[]; R=3.2; w=1.05
    pr=[(2.12,-w),(2.5,-w-.08),(2.9,-w),(3.10,-w+.16),(3.14,-w+.3),(3.14,w-.3),(3.10,w-.16),(2.9,w),(2.5,w+.08),(2.12,w)]; obs.append(lathe('carcass',pr,tyre,128,auto=60))
    V=[];F=[]; rows=[(-.98,-.62,.0),(-.52,-.20,.5),(-.10,.22,0),(.32,.60,.5),(.70,1.0,.0)]
    for y0,y1,ph in rows:
        n=58
        for i in range(n):
            a0=(i+ph)/n*2*math.pi; a1=a0+.80/n*2*math.pi; k=len(V); sk=.03
            for r in(3.08,3.215):
                rr=r-(.07 if abs(y0)>.9 or abs(y1)>.95 else 0)*(1)
                for (y,a) in((y0,a0),(y1,a0+sk),(y1,a1+sk),(y0,a1)): V.append((rr*math.cos(a),y,rr*math.sin(a)))
            F+=[(k+4,k+5,k+6,k+7)]+[(k+j,k+(j+1)%4,k+4+(j+1)%4,k+4+j) for j in range(4)]
    o=obj('tread',V,F,tyre,False); fixn(o); obs.append(o)
    s=1; obs.append(lathe('barrel',[(2.12,-w),(2.2,-w-.04),(2.2,-w+.1),(2.0,-w+.25),(1.95,w-.2),(2.15,w),(2.1,w),(1.88,w-.25),(1.9,-w+.3),(2.05,-w+.05)],rim,128))
    for i in range(5):
        for d in(-.13,.13):
            a=math.pi/2+i*2*math.pi/5; p=lambda r,k:(r*math.cos(a+k),0,r*math.sin(a+k)); q0=p(.55,d*1.6);q1=p(2.1,d)
            v=Vector(q1)-Vector(q0); b=box('spoke',(v.length,.32,.30),((q0[0]+q1[0])/2,-w+.32,(q0[2]+q1[2])/2),rim,.08); b.rotation_euler=(0,-math.atan2(v.z,v.x),0); obs.append(b)
    obs.append(lathe('centre',cham([(.01,-w+.12),(.75,-w+.12),(.85,-w+.3),(.85,-w+.55),(.01,-w+.55)],.03),rim,64))
    for i in range(5): a=math.pi/2+math.pi/5+i*2*math.pi/5; obs.append(hexb('ln',.11,-w+.04,-w+.2,M['zinc'],(.55*math.cos(a),.55*math.sin(a))))
    e=join('WHEEL',obs); e.matrix_world=Matrix.Translation(at)@Matrix.Rotation(math.radians(-90 if side<0 else 90),4,'Z'); return e
def dup(e,mw):
    n=bpy.data.objects.new(e.name+'d',None); bpy.context.scene.collection.objects.link(n)
    for c in e.children:
        k=c.copy(); bpy.context.scene.collection.objects.link(k); k.parent=n; k.matrix_parent_inverse=c.matrix_parent_inverse.copy()
    n.matrix_world=mw; return n
def outline(mat):
    P=[(0,21.2),(5,20.8),(8.0,19.0),(9.0,15.5),(9.05,9),(9.0,6.9),(10.6,6.6),(10.6,5.6),(9.1,5.5),(9.1,-8),(9.0,-15.5),(8.2,-19.4),(5,-20.9),(0,-21.2)]
    P=P+[(-x,y) for x,y in P[::-1]][1:-1]
    # round it off, then sweep a painted line along it
    Q=[Vector(p) for p in P]
    for _ in range(3): Q=[v for i in range(len(Q)) for v in(Q[i].lerp(Q[(i+1)%len(Q)],.22),Q[i].lerp(Q[(i+1)%len(Q)],.78))]
    V=[];F=[];n=len(Q)
    for i in range(n): t=(Q[(i+1)%n]-Q[i-1]).normalized(); k=Vector((-t.y,t.x))*.17; V+=[(*(Q[i]+k),.012),(*(Q[i]-k),.012)]
    for i in range(n): a,b=2*i,2*((i+1)%n); F.append((a,a+1,b+1,b))
    return obj('outline',V,F,mat,False)
def mat_floor(col=(.60,.63,.59)):
    s=N('floor'); p=s.co(); n=s.noise(.16,9,.62); c=s.mix(s.ramp(n,[(.3,(0,)*3),(.72,(1,)*3)]),col,tuple(x*.72 for x in col)); f=s.noise(6,8,.7); c=s.mix(s.math('MULTIPLY',s.ramp(f,[(.35,(1,)*3),(.55,(0,)*3)]),.25),c,(.12,.12,.11))
    sp=s.n('SeparateXYZ'); s.l(p,sp.inputs[0])
    s.l(c,s.b.inputs['Base Color']); s.l(s.ramp(n,[(.3,(.28,)*3),(.7,(.5,)*3)]),s.b.inputs['Roughness']); s.l(s.bump(f,.25,.03),s.b.inputs['Normal']); return s.m
def line_mat():
    s=N('line'); f=s.ramp(s.noise(1.6,9,.75),[(.36,(0,)*3),(.44,(1,)*3)]); s.l(s.mix(f,(.60,.63,.59),(.95,.87,.82)),s.b.inputs['Base Color']); s.set(Roughness=.5); return s.m
def build(color,name,W,H,samples,vox=.03):
    reset(W,H,samples,exposure=-.25); M,t,r=bodies(color); obj('ground',[(-120,-120,0),(120,-120,0),(120,120,0),(-120,120,0)],[(0,1,2,3)],mat_floor(),False); outline(line_mat())
    # the same disc and caliper from the hero, once per corner
    D=disc(M,96); C=caliper(name,color,vox,'#f4f1e6',M); w0=wheel((0,0,0),-1,t,r,M)
    for sx in(-1,1):
        for sy in(-1,1):
            c=(sx*7.75,sy*13.5,3.2); rot=Matrix.Rotation(math.radians(-90 if sx<0 else 90),4,'Z')
            dup(w0,Matrix.Translation(c)@rot); k=Matrix.Translation((sx*7.35,sy*13.5,3.2))@rot@Matrix.Scale(.98,4)
            dup(D,k); dup(C,k@Matrix.Rotation(math.radians(-78 if sx*sy>0 else 78),4,'Y'))
    for e in(D,C,w0):
        for c in e.children: c.hide_render=True
    world((.62,.70,.70),.35)
    area((-24,20,40),(0,0,0),4.5,21000,(1,.96,.9)); area((14,-4,40),(0,0,0),2.2,5200,(.9,.96,1),size_y=46); area((-30,-24,16),(0,0,2),8,2200,(1,.94,.86))
    # front of the car to the left, driver's side toward you
    vw=46; d=130; tilt=math.radians(24); tx=0; cam=(-d*math.sin(tilt),0,d*math.cos(tilt)); lens=36*d/vw
    o=camera(cam,(-1.1,0,2.0),lens); f=(Vector((-1.1,0,2))-Vector(cam)).normalized(); right=Vector((0,-1,0)); up=right.cross(f).normalized(); o.matrix_world=Matrix.Translation(cam)@Matrix((right,up,-f)).transposed().to_4x4()
    return o
if __name__=='__main__':
    o=build('#e24a00','COLDSNAP|AUTO REPAIR',1200,640,24); render(HERE+'/out/ch.png')
    from bpy_extras.object_utils import world_to_camera_view as w2c
    for n,p in dict(fl=(-7.75,13.5,3.2),fr=(7.75,13.5,3.2),rl=(-7.75,-13.5,3.2),rr=(7.75,-13.5,3.2),eng=(1,15,5),under=(0,2,3),back=(1,-16.6,3)).items(): c=w2c(bpy.context.scene,o,Vector(p)); print('AT',n,round(c.x*100,1),round(100-c.y*100,1))
