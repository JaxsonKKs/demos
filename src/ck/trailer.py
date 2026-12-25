import bpy,math,sys,random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
EXP=float(sys.argv[-3]);S=int(sys.argv[-2]);SPP=int(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def mat(n,c,r=.4,m=0,coat=0,em=None,es=0):
    M=bpy.data.materials.new(n);M.use_nodes=True;b=M.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;b.inputs['Coat Weight'].default_value=coat
    if em:b.inputs['Emission Color'].default_value=(*em,1);b.inputs['Emission Strength'].default_value=es
    return M
def grime(M,amt=.5,scale=6,col=(.16,.13,.1),zlo=1.2,zhi=2.6):
    """road dirt: heavier low down, broken up with noise"""
    t=M.node_tree;N=t.nodes;L=t.links;b=N['Principled BSDF']
    geo=N.new('ShaderNodeNewGeometry');sep=N.new('ShaderNodeSeparateXYZ');L.new(geo.outputs['Position'],sep.inputs[0])
    mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=zlo;mr.inputs[2].default_value=zhi;mr.inputs[3].default_value=1;mr.inputs[4].default_value=.12;L.new(sep.outputs['Z'],mr.inputs[0])
    mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,.35);L.new(geo.outputs['Position'],mp.inputs[0])
    no=N.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=scale;no.inputs['Detail'].default_value=9;no.inputs['Roughness'].default_value=.68;L.new(mp.outputs[0],no.inputs['Vector'])
    ra=N.new('ShaderNodeValToRGB');ra.color_ramp.elements[0].position=.42;ra.color_ramp.elements[1].position=.78;L.new(no.outputs['Fac'],ra.inputs[0])
    mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';L.new(mr.outputs[0],mu.inputs[0]);L.new(ra.outputs[0],mu.inputs[1])
    m2=N.new('ShaderNodeMath');m2.operation='MULTIPLY';m2.inputs[1].default_value=amt;L.new(mu.outputs[0],m2.inputs[0])
    mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L.new(m2.outputs[0],mx.inputs[0])
    src=b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None
    if src:L.new(src,mx.inputs[6])
    else:mx.inputs[6].default_value=b.inputs['Base Color'].default_value
    mx.inputs[7].default_value=(*col,1);L.new(mx.outputs[2],b.inputs['Base Color'])
    r0=b.inputs['Roughness'].default_value
    rr=N.new('ShaderNodeMapRange');rr.inputs[3].default_value=r0;rr.inputs[4].default_value=min(1,r0+.45);L.new(m2.outputs[0],rr.inputs[0]);L.new(rr.outputs[0],b.inputs['Roughness'])
def bump(M,scale,st,dist=.002):
    t=M.node_tree;N=t.nodes;b=N['Principled BSDF'];no=N.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=scale;no.inputs['Detail'].default_value=4
    tc=N.new('ShaderNodeTexCoord');t.links.new(tc.outputs['Object'],no.inputs['Vector'])
    bu=N.new('ShaderNodeBump');bu.inputs['Strength'].default_value=st;bu.inputs['Distance'].default_value=dist;t.links.new(no.outputs['Fac'],bu.inputs['Height']);t.links.new(bu.outputs[0],b.inputs['Normal'])
def imgmat(n,path,r,coat=0):
    M=mat(n,(1,1,1),r,0,coat);t=M.node_tree;i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(path);t.links.new(i.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color']);return M
def box(x0,x1,y0,y1,z0,z1,M,bev=.004,seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2));o=bpy.context.object;o.scale=(x1-x0,y1-y0,z1-z0);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bev:
        m=o.modifiers.new('b','BEVEL');m.width=bev;m.segments=seg;m.limit_method='ANGLE'
        bpy.ops.object.shade_smooth()
    o.data.materials.append(M);return o
def cyl(p,q,r,M,v=32,bev=0):
    p,q=Vector(p),Vector(q);d=q-p;bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d.length,vertices=v,location=(p+q)/2);o=bpy.context.object;o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    if bev:m=o.modifiers.new('b','BEVEL');m.width=bev;m.segments=3;m.limit_method='ANGLE'
    bpy.ops.object.shade_smooth_by_angle(angle=.7);o.data.materials.append(M);return o
alu=mat('alu',(.72,.73,.73),.38,1);bump(alu,220,.12);grime(alu,.55,9)
steel=mat('steel',(.62,.63,.64),.24,1);bump(steel,60,.05);grime(steel,.45,24)
galv=mat('galv',(.5,.51,.51),.45,1);grime(galv,.7,16)
frame=mat('frame',(.80,.76,.66),.32,0,.4);bump(frame,40,.05);grime(frame,.55,8)
rub=mat('rub',(.012,.012,.012),.72);black=mat('black',(.02,.02,.02),.5);grime(black,.35,8,(.12,.1,.08),.2,1.2)
tire=mat('tire',(.018,.018,.018),.78);bump(tire,90,.25);grime(tire,.6,14,(.14,.11,.08),0,1.1)
red=mat('red',(.55,.01,.006),.18,0,1,(1,.015,.004),.55);redhot=mat('redhot',(.6,.02,.01),.15,0,1,(1,.04,.01),1.6)
tr=mat('tr',(.62,.02,.015),.25,0,.6);tw=mat('tw',(.9,.9,.88),.25,0,.6);grime(tr,.35,30,(.16,.13,.1),.3,1.4);grime(tw,.4,30,(.2,.16,.12),.3,1.4)
paint=imgmat('paint','/home/claude/work/tr/art.png',.3,.55);bump(paint,3.2,.16,.012);grime(paint,.42,7)
FX,ZB,ZT=1.3,1.15,4.1;OX,OB,OT=1.21,1.30,3.93
# rear frame
box(-FX,-OX,-.06,.2,OB,OT,frame,.008);box(OX,FX,-.06,.2,OB,OT,frame,.008);box(-FX,FX,-.06,.2,OT,ZT,frame,.008);box(-FX,FX,-.07,.2,ZB,OB,alu,.008)
box(-FX,FX,-.04,.25,.93,ZB,black,.01)
box(-OX,OX,.06,.1,OB,OT,rub,0)
# doors
for s in(-1,1):
    x0,x1=(-OX+.004,-.006) if s<0 else (.006,OX-.004)
    bpy.ops.mesh.primitive_plane_add(size=1,location=((x0+x1)/2,-.032,(OB+OT)/2),rotation=(math.pi/2,0,0));d=bpy.context.object
    d.scale=(x1-x0-.05,OT-OB-.058,1);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    uv=d.data.uv_layers[0]
    for l in d.data.loops:
        v=d.data.vertices[l.vertex_index].co;uv.data[l.index].uv=((v.x+OX)/(2*OX),(v.z-OB)/(OT-OB))
    d.data.materials.append(paint)
    # solid door behind paint + aluminium edge
    box(x0,x1,-.03,.03,OB+.004,OT-.004,rub,.003)
    e=.026
    for a in((x0,x0+e,OB+.004,OT-.004),(x1-e,x1,OB+.004,OT-.004),(x0,x1,OB+.004,OB+.004+e),(x0,x1,OT-.004-e,OT-.004)):box(a[0],a[1],-.04,0,a[2],a[3],alu,.004)
    # hinges
    for z in(1.52,2.23,2.98,3.70):
        a,b=(s*1.045,s*1.255);box(min(a,b),max(a,b),-.052,-.036,z-.035,z+.035,galv,.006)
        cyl((s*1.212,-.058,z-.05),(s*1.212,-.058,z+.05),.017,galv,24,.003)
        for k in(1.08,1.13,1.235):
            for dz in(-.018,.018):cyl((s*k,-.05,z+dz),(s*k,-.06,z+dz),.0075,steel,12,.002)
    # lock rods
    for rx in(.215,.80):
        x=s*rx;cyl((x,-.085,OB-.06),(x,-.085,OT+.07),.0165,steel,32)
        for z in(OB-.055,OT+.065):
            box(x-.045,x+.045,-.10,-.055,z-.028,z+.028,galv,.008);cyl((x,-.085,z-.034),(x,-.085,z+.034),.026,galv,24,.004)
        for z in(1.46,2.02,2.62,3.22,3.78):
            box(x-.052,x+.052,-.052,-.036,z-.022,z+.022,galv,.005);cyl((x,-.085,z-.02),(x,-.085,z+.02),.0245,galv,24,.004)
            for k in(-.038,.038):cyl((x+k,-.05,z),(x+k,-.06,z),.0075,steel,12,.002)
        # handle
        hz=1.80 if rx<.5 else 1.74;dirn=s if rx<.5 else -s;L=.40
        box(min(x,x+dirn*L),max(x,x+dirn*L),-.118,-.104,hz-.016,hz+.016,steel,.006)
        cyl((x,-.085,hz-.03),(x,-.085,hz+.03),.028,galv,24,.004)
        hx=x+dirn*(L-.09);box(hx-.03,hx+.03,-.125,-.036,hz-.045,hz+.03,galv,.008)
        cyl((x+dirn*(L-.02),-.111,hz),(x+dirn*(L+.045),-.111,hz),.0175,rub,20,.006)
# centre seal
box(-.012,.012,-.044,-.03,OB,OT,rub,.004)
# frame rivets
for s in(-1,1):
    for i in range(20):cyl((s*1.282,-.06,1.25+i*.146),(s*1.282,-.066,1.25+i*.146),.007,alu,12,.002)
# lamps
def oval(x,z,w,h,M,y=-.075):
    box(x-w/2-.012,x+w/2+.012,y+.008,y+.02,z-h/2-.012,z+h/2+.012,rub,.012);box(x-w/2,x+w/2,y-.008,y+.012,z-h/2,z+h/2,M,.012,4)
for x in(-.16,0,.16):oval(x,4.02,.095,.034,red)
for s in(-1,1):oval(s*1.2,4.02,.095,.034,red)
def lamp(x,z,M):
    cyl((x,-.05,z),(x,-.066,z),.068,rub,48,.006);cyl((x,-.06,z),(x,-.078,z),.054,M,48,.01)
    for a in range(6):cyl((x+.031*math.cos(a*1.047),-.074,z+.031*math.sin(a*1.047)),(x+.031*math.cos(a*1.047),-.081,z+.031*math.sin(a*1.047)),.0125,redhot,16,.003)
    cyl((x,-.074,z),(x,-.081,z),.0125,redhot,16,.003)
for s in(-1,1):
    lamp(s*1.17,1.04,red);lamp(s*1.0,1.04,red)
# tape
def tape(xa,xb,y,z,h):
    x=xa;i=0
    while x<xb-.001:
        w=.28 if i%2==0 else .18;w=min(w,xb-x);box(x,x+w-.002,y-.002,y+.004,z-h/2,z+h/2,tr if i%2==0 else tw,0);x+=w;i+=1
tape(-1.27,1.27,-.074,1.225,.05)
# plate
pl=imgmat('plate','/home/claude/work/tr/plate.png',.35,.3);grime(pl,.3,20)
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-.056,1.04),rotation=(math.pi/2,0,0));o=bpy.context.object;o.scale=(.31,.155,1);o.data.materials.append(pl)
box(-.165,.165,-.053,-.04,.955,1.125,galv,.006)
# underride bumper
box(-1.2,1.2,-.05,.05,.46,.57,frame,.012);tape(-1.18,1.18,-.054,.515,.05)
for s in(-1,1):box(s*.5-.05,s*.5+.05,-.03,.04,.55,.95,black,.01)
# flaps, wheels, axle
fl=imgmat('flap','/home/claude/work/tr/flap.png',.65);bump(fl,30,.12);grime(fl,.6,9,(.2,.17,.13),.1,1)
for s in(-1,1):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=20,y_subdivisions=20,size=1,location=(s*.955,.42,.6),rotation=(math.pi/2,0,0));o=bpy.context.object;o.scale=(.62,.72,1);bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    for v in o.data.vertices:v.co.y+=.05*(((.36-v.co.z)/.72)**2)+.006*math.sin(v.co.x*18)
    bpy.ops.object.shade_smooth();o.data.materials.append(fl)
    box(s*.955-.32,s*.955+.32,.40,.44,.93,.97,galv,.006)
    for cx in(1.13,.79):
        for yy in(1.05,2.35):
            bpy.ops.mesh.primitive_cylinder_add(radius=.51,depth=.28,vertices=128,location=(s*cx,yy,.51),rotation=(0,math.pi/2,0));t=bpy.context.object;m=t.modifiers.new('b','BEVEL');m.width=.045;m.segments=5;m.limit_method='ANGLE';bpy.ops.object.shade_smooth_by_angle(angle=.7);t.data.materials.append(tire)
            for g in(-.085,-.03,.03,.085):
                bpy.ops.mesh.primitive_torus_add(major_radius=.511,minor_radius=.007,major_segments=128,minor_segments=8,location=(s*cx+g,yy,.51),rotation=(0,math.pi/2,0));bpy.context.object.data.materials.append(rub)
for yy in(1.05,2.35):cyl((-1,yy,.51),(1,yy,.51),.07,black)
box(-1.25,1.25,.25,9,.95,1.15,black,0);box(-1.3,1.3,.2,9,1.15,4.1,frame,.01)
# ground shadow
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,0));g=bpy.context.object;g.is_shadow_catcher=True;g.data.materials.append(mat('gr',(.8,.5,.06),.9))
# light: low sun from the left, big soft sky
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;t=w.node_tree;bg=t.nodes['Background']
tc=t.nodes.new('ShaderNodeTexCoord');sp=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(tc.outputs['Generated'],sp.inputs[0]);ra=t.nodes.new('ShaderNodeValToRGB');t.links.new(sp.outputs['Z'],ra.inputs[0])
e=ra.color_ramp.elements;e[0].position=0;e[0].color=(.55,.33,.06,1);e[1].position=1;e[1].color=(.75,.85,1,1)
for p,c in((.03,(1,.78,.45,1)),(.25,(1,.95,.85,1)),(.32,(.35,.38,.42,1)),(.45,(.9,.95,1,1))):
    x=e.new(p);x.color=c
t.links.new(ra.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.75
def area(loc,rot,sx,sy,p,c):
    bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.shape='RECTANGLE';l.data.size=sx;l.data.size_y=sy;l.data.energy=p;l.data.color=c;d=Vector(rot)-Vector(loc);l.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
area((-4.2,-9,8.5),(0,0,2.2),1.6,1.6,1500,(1,.92,.8));area((6,-8,4),(0,0,2),4,5,220,(.8,.9,1))
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
co.location=(0,-15,2.05);co.rotation_euler=(math.pi/2,0,0)
RX=2000;RY=2300;sc.render.resolution_x=RX;sc.render.resolution_y=RY;sc.render.resolution_percentage=S
cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.lens=36*(15-.03)/4.60
sc.render.engine='CYCLES';sc.cycles.samples=SPP;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.02;sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;sc.render.film_transparent=True
sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=EXP
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
bpy.context.view_layer.update()
a=w2c(sc,co,Vector((-OX,-.03,OT)));b=w2c(sc,co,Vector((OX,-.03,OB)))
print('DOORS',a.x,1-a.y,b.x,1-b.y)
open('/home/claude/work/tr/doors.txt','w').write(f'{a.x} {1-a.y} {b.x} {1-b.y}')
sc.render.filepath='/home/claude/work/tr/rear.png';bpy.ops.render.render(write_still=True)
