"""Shared bits: scene setup, materials, lighting map, mesh helpers. Units are centimetres."""
import bpy, math, os, tempfile, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
def srgb(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
def reset(w,h,samples,alpha=False,exposure=0.):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles
    c.device='CPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.02
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=8; c.glossy_bounces=5; c.diffuse_bounces=3; c.caustics_reflective=False; c.caustics_refractive=False
    c.sample_clamp_indirect=6
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100
    s.render.film_transparent=alpha; s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA' if alpha else 'RGB'
    s.view_settings.view_transform='Standard'; s.view_settings.look='None'; s.view_settings.exposure=exposure
    s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True
    return s
def render(path):
    s=bpy.context.scene; s.render.filepath=path; bpy.ops.render.render(write_still=True); return path
def envmap(boxes,base=(.02,.02,.022),floor=None,w=1024):
    """Studio lighting painted on a sphere. Each box: azimuth, elevation, half width, half height (degrees), colour, power, softness."""
    h=w//2; az=180-(np.arange(w)+.5)/w*360; el=(np.arange(h)+.5)/h*180-90
    A,E=np.meshgrid(az,el); I=np.zeros((h,w,3),np.float32)+np.array(base,np.float32)
    if floor is not None:
        k=np.clip((-E)/12,0,1)[...,None]; I=I*(1-k)+np.array(floor,np.float32)*k
    for a,e,hw,hh,col,p,s in boxes:
        d=(A-a+180)%360-180
        m=np.clip((hw-np.abs(d))/s+.5,0,1)*np.clip((hh-np.abs(E-e))/s+.5,0,1); m=m*m*(3-2*m)
        I=I*(1-m[...,None])+np.array(col,np.float32)*p*m[...,None]
    im=bpy.data.images.new('env',w,h,float_buffer=True,alpha=False); im.colorspace_settings.name='Linear Rec.709'
    im.pixels.foreach_set(np.dstack([I,np.ones((h,w))]).astype(np.float32).ravel()); im.update()
    t=bpy.context.scene.world.node_tree; e=t.nodes.new('ShaderNodeTexEnvironment'); e.image=im
    t.links.new(e.outputs[0],t.nodes['Background'].inputs[0]); return im
def mat(name,color,rough=.4,metal=0.,**kw):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=color if len(color)==4 else (*color,1)
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    for k,v in kw.items(): b.inputs[k.replace('_',' ')].default_value=v
    return m
def bump(m,scale,strength,dist=.01,detail=3.,kind='noise',stretch=None):
    t=m.node_tree; b=t.nodes['Principled BSDF']; c=t.nodes.new('ShaderNodeTexCoord'); src=c.outputs['Object']
    if stretch:
        mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; t.links.new(src,mp.inputs[0]); src=mp.outputs[0]
    if kind=='noise': n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Detail'].default_value=detail; o=n.outputs[0]
    else: n=t.nodes.new('ShaderNodeTexVoronoi'); n.feature='DISTANCE_TO_EDGE'; o=n.outputs[0]
    n.inputs['Scale'].default_value=scale; t.links.new(src,n.inputs['Vector'])
    if kind!='noise':
        r=t.nodes.new('ShaderNodeMapRange'); r.inputs[2].default_value=.18; t.links.new(o,r.inputs[0]); o=r.outputs[0]
    u=t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=strength; u.inputs['Distance'].default_value=dist
    t.links.new(o,u.inputs['Height']); old=b.inputs['Normal'].links
    if old: t.links.new(old[0].from_socket,u.inputs['Normal'])
    t.links.new(u.outputs[0],b.inputs['Normal'])
def obj(name,me,m=None,parent=None):
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    if parent: o.parent=parent
    return o
def grid(name,P,m,uv=None,wrap=False,parent=None):
    """P: (nu,nv,3) points. wrap closes the v direction."""
    nu,nv=P.shape[:2]; me=bpy.data.meshes.new(name); i=np.arange(nu*nv).reshape(nu,nv)
    j=np.roll(i,-1,1) if wrap else None
    a=(i[:-1],i[1:],j[1:],j[:-1]) if wrap else (i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:])
    F=np.stack([x.ravel() for x in a],1).astype(np.int32)
    me.vertices.add(nu*nv); me.vertices.foreach_set('co',P.astype(np.float32).ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32))
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    if uv is not None:
        l=me.uv_layers.new(name='UV'); l.data.foreach_set('uv',uv.reshape(-1,2)[F.ravel()].astype(np.float32).ravel())
    return obj(name,me,m,parent)
def poly(name,V,F,m,bevel=0,seg=3,smooth=True,parent=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],F); me.update(); o=obj(name,me,m,parent)
    if bevel:
        b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=.5; b.harden_normals=True
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def prism(name,pts,axis_lo,axis_hi,m,to3,bevel=0,seg=3,parent=None):
    """Extrude a 2D outline. to3(a,b,t) maps it into space."""
    n=len(pts); V=[to3(a,b,axis_lo) for a,b in pts]+[to3(a,b,axis_hi) for a,b in pts]
    F=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    o=poly(name,V,F,m,bevel,seg,True,parent)
    import bmesh; b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free()
    return o
def cyl(name,p0,p1,r,m,bevel=.02,n=48,parent=None):
    from mathutils import Vector
    p0,p1=Vector(p0),Vector(p1); d=(p1-p0); q=d.to_track_quat('Z','Y')
    pts=[(math.cos(a)*r,math.sin(a)*r) for a in np.linspace(0,2*math.pi,n,endpoint=False)]
    return prism(name,pts,0,d.length,m,lambda a,b,t:p0+q@Vector((a,b,t)),bevel,3,parent)
def tube(name,pts,r,m,parent=None):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=8; c.resolution_u=24
    s=c.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u=True; s.order_u=4
    for p,q in zip(s.points,pts): p.co=(*q,1)
    return obj(name,c,m,parent)
def camera(loc,look,lens=None,ortho=None,shift=(0,0),fstop=None,focus=None,roll=0):
    from mathutils import Vector
    c=bpy.data.cameras.new('c'); o=obj('c',c); o.location=loc; q=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y')
    o.rotation_mode='QUATERNION'; from mathutils import Quaternion
    o.rotation_quaternion=q@Quaternion((0,0,1),math.radians(roll))
    c.clip_end=1000; c.shift_x,c.shift_y=shift
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    else: c.lens=lens
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus or (Vector(look)-Vector(loc)).length
    bpy.context.scene.camera=o; return o
def lamp(loc,look,size,power,color=(1,1,1),sy=None):
    from mathutils import Vector
    l=bpy.data.lights.new('l','AREA'); l.energy=power; l.color=color; l.size=size
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=obj('l',l); o.location=loc; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def curves(name,P,radius,m):
    """P: (strands, points, 3). Real hair curves, thinner at the tip."""
    n,k=P.shape[:2]; c=bpy.data.hair_curves.new(name); c.add_curves([k]*n)
    c.attributes['position'].data.foreach_set('vector',P.astype(np.float32).ravel())
    a=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT')
    a.data.foreach_set('value',np.repeat((radius*np.linspace(1,.75,k))[None],n,0).astype(np.float32).ravel())
    o=bpy.data.objects.new(name,c); bpy.context.scene.collection.objects.link(o); c.materials.append(m); return o
def hair(name,roots,dirs,length,radius,m,points=6,curl=0.,seed=0,droop=0.):
    """roots, dirs: (n,3); length: (n,)."""
    r=np.random.default_rng(seed); n=len(roots); t=np.linspace(0,1,points)[None,:,None]
    L=np.asarray(length)[:,None,None]; P=roots[:,None,:]+dirs[:,None,:]*L*t
    if curl: P=P+r.normal(size=(n,1,3))*curl*L*t**2
    if droop: P[...,2]-=(L[...,0]*droop*t[...,0]**2)
    return curves(name,P,radius,m)
def hairmat(melanin=.85,red=.35,rough=.32,rrough=.45,random=.25):
    m=bpy.data.materials.new('hair'); m.use_nodes=True; t=m.node_tree; t.nodes.clear()
    h=t.nodes.new('ShaderNodeBsdfHairPrincipled'); o=t.nodes.new('ShaderNodeOutputMaterial'); h.parametrization='MELANIN'
    def s(k,v):
        for i in h.inputs:
            if i.name==k and i.enabled: i.default_value=v
    s('Melanin',melanin); s('Melanin Redness',red); s('Roughness',rough); s('Radial Roughness',rrough); s('Random Color',random); s('Random Roughness',.2)
    t.links.new(h.outputs[0],o.inputs[0]); return m
