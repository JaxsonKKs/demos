import bpy,math,sys,random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c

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

def world(top,side,floor,st):
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;t=w.node_tree;bg=t.nodes['Background']
    tc=t.nodes.new('ShaderNodeTexCoord');sp=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(tc.outputs['Generated'],sp.inputs[0]);ra=t.nodes.new('ShaderNodeValToRGB');t.links.new(sp.outputs['Z'],ra.inputs[0])
    e=ra.color_ramp.elements;e[0].color=(*floor,1);e[1].color=(*top,1);x=e.new(.5);x.color=(*side,1)
    t.links.new(ra.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=st
def area(loc,at,sx,sy,p,c):
    bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.shape='RECTANGLE';l.data.size=sx;l.data.size_y=sy;l.data.energy=p;l.data.color=c;d=Vector(at)-Vector(loc);l.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
def shoot(path,rx,ry,spp,ortho=None,loc=(0,-10,0),lens=None,transp=True,exp=0):
    cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;co.location=loc;co.rotation_euler=(math.pi/2,0,0);cam.clip_end=100
    if ortho:cam.type='ORTHO';cam.sensor_fit='HORIZONTAL';cam.ortho_scale=ortho
    else:cam.lens=lens
    sc.render.resolution_x=rx;sc.render.resolution_y=ry;sc.render.engine='CYCLES';sc.cycles.samples=spp;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.02;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5;sc.render.film_transparent=transp
    sc.view_settings.view_transform='Standard';sc.view_settings.exposure=exp;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA' if transp else 'RGB'
    sc.render.filepath=path;bpy.ops.render.render(write_still=True)
def catcher(y=0):
    bpy.ops.mesh.primitive_plane_add(size=20,location=(0,y,0),rotation=(math.pi/2,0,0));g=bpy.context.object;g.is_shadow_catcher=True;g.data.materials.append(mat('gr',(.7,.7,.7),.9))
def shape(poly,ext,bev,M,loc,rot=0,y=0):
    """shapely polygon -> extruded, bevelled solid facing -Y"""
    cu=bpy.data.curves.new('s','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=ext;cu.bevel_depth=bev;cu.bevel_resolution=3
    for ring in [poly.exterior]+list(poly.interiors):
        pts=list(ring.coords)[:-1];sp=cu.splines.new('POLY');sp.points.add(len(pts)-1);sp.use_cyclic_u=True
        for p,(a,b) in zip(sp.points,pts):p.co=(a,b,0,1)
    o=bpy.data.objects.new('s',cu);sc.collection.objects.link(o);o.location=(loc[0],y,loc[1]);o.rotation_euler=(math.pi/2,rot,0);cu.materials.append(M);return o
