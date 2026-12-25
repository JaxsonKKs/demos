"""Every part of the brake, built from code. No downloads, no stock models.
   Axis of the wheel = Y. The camera side is -Y. Up is +Z. One unit is about 10 cm."""
import bpy, bmesh, math, os, sys, numpy as np
from mathutils import Vector, Matrix
HERE=os.path.dirname(os.path.abspath(__file__))

# ---------- small helpers ----------
def obj(name, verts, faces, mat=None, smooth=True, auto=35):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    if smooth: shade(o,auto)
    return o
def shade(o,deg=35):
    me=o.data; me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    bm=bmesh.new(); bm.from_mesh(me); a=math.radians(deg)
    for e in bm.edges: e.smooth=not(len(e.link_faces)==2 and e.calc_face_angle(0)>a)
    bm.to_mesh(me); bm.free()
def fixn(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
def lathe(name,prof,mat,seg=256,closed=True,auto=30):
    """prof = [(radius,y)...] spun round Y"""
    n=len(prof); V=[];F=[]
    for s in range(seg):
        a=2*math.pi*s/seg; c,d=math.cos(a),math.sin(a)
        V+=[(r*c,y,r*d) for r,y in prof]
    for s in range(seg):
        t=(s+1)%seg
        for i in range(n if closed else n-1):
            j=(i+1)%n; F.append((s*n+i,s*n+j,t*n+j,t*n+i))
    o=obj(name,V,F,mat,False); fixn(o); shade(o,auto); return o
def cham(pts,c=.012):
    """chamfer every corner of a closed (r,y) profile"""
    out=[];n=len(pts)
    for i in range(n):
        p,a,b=Vector(pts[i]),Vector(pts[i-1]),Vector(pts[(i+1)%n])
        for q in(a,b):
            d=(q-p); k=min(c,d.length*.4); out.append(tuple(p+d.normalized()*k))
    return out
def box(name,size,loc,mat,bev=.02,seg=3,rot=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=size,verts=bm.verts)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,profile=.5,affect='EDGES')
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat); shade(o,40); o.location=loc
    if rot: o.rotation_euler=rot
    return o
def cyl(name,r,p0,p1,mat,seg=48,bev=.012,auto=40):
    p0,p1=Vector(p0),Vector(p1); L=(p1-p0).length
    o=lathe(name,cham([(1e-4,0),(r,0),(r,L),(1e-4,L)],bev) if bev else [(1e-4,0),(r,0),(r,L),(1e-4,L)],mat,seg,auto=auto)
    o.matrix_world=Matrix.Translation(p0)@(p1-p0).to_track_quat('Y','Z').to_matrix().to_4x4(); return o
def hexb(name,r,y0,y1,mat,at=(0,0),bev=.02,socket=0):
    """hex nut / bolt head along Y"""
    bm=bmesh.new(); ring=lambda R,y:[bm.verts.new((R*math.cos(math.pi/3*i),y,R*math.sin(math.pi/3*i))) for i in range(6)]
    a,b,c=ring(r,y1),ring(r,y0+bev),ring(r-bev*1.3,y0)
    for p,q in((a,b),(b,c)):
        for i in range(6): bm.faces.new((p[i],p[(i+1)%6],q[(i+1)%6],q[i]))
    bm.faces.new(a); bm.faces.new(c); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat); o.location=(at[0],0,at[1])
    m=o.modifiers.new('b','BEVEL'); m.width=.008; m.segments=2; m.limit_method='ANGLE'; shade(o,40); return o
def tube(name,pts,r,mat,res=12):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=6; cu.resolution_u=res; cu.use_fill_caps=True
    sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for b,p in zip(sp.bezier_points,pts): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(mat); return o
def join(name,obs):
    e=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(e)
    for o in obs:
        if o.parent is None: o.parent=e
    return e

# ---------- materials ----------
class N:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.b=s.t.nodes['Principled BSDF']
    def n(s,k,**p):
        x=s.t.nodes.new('ShaderNode'+k)
        for a,v in p.items():
            if a.startswith('_'): x.inputs[a[1:].replace('_',' ')].default_value=v
            else: setattr(x,a,v)
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def set(s,**p):
        for a,v in p.items(): s.b.inputs[a.replace('_',' ')].default_value=v
        return s
    def ramp(s,fac,stops):
        r=s.n('ValToRGB'); e=r.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for x,(p,c) in zip(e,stops): x.position=p; x.color=(*c,1) if len(c)==3 else c
        s.l(fac,r.inputs[0]); return r.outputs[0]
    def noise(s,scale,detail=4,rough=.55,co=None):
        x=s.n('TexNoise',_Scale=scale,_Detail=detail,_Roughness=rough); s.l(co or s.co(),x.inputs['Vector']); return x.outputs[0]
    def co(s):
        if not hasattr(s,'_co'): s._co=s.n('TexCoord').outputs['Object']
        return s._co
    def bump(s,h,strength=.2,dist=.01,prev=None):
        b=s.n('Bump',_Strength=strength,_Distance=dist); s.l(h,b.inputs['Height'])
        if prev: s.l(prev,b.inputs['Normal'])
        return b.outputs[0]
    def mix(s,f,a,b):
        x=s.n('Mix',data_type='RGBA'); 
        if isinstance(f,(int,float)): x.inputs[0].default_value=f
        else: s.l(f,x.inputs[0])
        for i,v in((6,a),(7,b)):
            if isinstance(v,tuple): x.inputs[i].default_value=(*v,1)
            else: s.l(v,x.inputs[i])
        return x.outputs[2]
    def math(s,op,a,b=0.):
        x=s.n('Math',operation=op)
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: s.l(v,x.inputs[i])
        return x.outputs[0]
def lin(h):
    h=h.lstrip('#'); f=lambda c:c/12.92 if c<=.04045 else((c+.055)/1.055)**2.4
    return tuple(f(int(h[i:i+2],16)/255) for i in(0,2,4))

def mat_paint(name,hexcol,letters='#f4f1e6'):
    """enamel over a sand casting. The raised letters are painted by a mesh attribute."""
    s=N(name); base=lin(hexcol)
    grime=s.noise(2.2,6,.6); c=s.mix(s.ramp(grime,[(.42,(0,0,0)),(.75,(.35,)*3)]),base,tuple(x*.55 for x in base))
    sp=s.n('SeparateXYZ'); s.l(s.co(),sp.inputs[0]); f=s.ramp(s.math('MULTIPLY',sp.outputs[1],-1.),[(.8145,(0,0,0)),(.8175,(1,1,1))])   # paint only the raised faces
    c=s.mix(f,c,lin(letters))
    cav=s.n('AmbientOcclusion',samples=6,only_local=True,_Distance=.16); dirt=s.ramp(cav.outputs['AO'],[(.30,(1,1,1)),(.88,(0,0,0))])
    c=s.mix(s.math('MULTIPLY',dirt,.62),c,(.02,.017,.014)); s.l(c,s.b.inputs['Base Color'])
    r=s.ramp(s.noise(7,5),[(.3,(.24,)*3),(.8,(.42,)*3)]); s.l(r,s.b.inputs['Roughness'])
    s.set(Coat_Weight=.5,Coat_Roughness=.12)
    s.l(s.bump(s.noise(75,3,.6),.20,.010,s.bump(s.noise(9,3),.05,.02)),s.b.inputs['Normal']); return s.m
def mat_face():
    """the machined braking surface: lathe rings that catch the light in a bow tie"""
    s=N('face'); g=s.n('NewGeometry'); tc=s.co()
    sep=s.n('SeparateXYZ'); s.l(tc,sep.inputs[0]); x,z=sep.outputs[0],sep.outputs[2]
    r=s.math('SQRT',s.math('ADD',s.math('MULTIPLY',x,x),s.math('MULTIPLY',z,z)))
    cm=s.n('CombineXYZ'); s.l(r,cm.inputs[0]); rings=s.n('TexNoise',_Scale=85.,_Detail=5.,_Roughness=.75); s.l(cm.outputs[0],rings.inputs['Vector'])
    band=s.n('TexNoise',_Scale=9.,_Detail=3.); s.l(cm.outputs[0],band.inputs['Vector'])
    col=s.ramp(rings.outputs[0],[(.25,(.50,.51,.52)),(.75,(.80,.81,.82))]); col=s.mix(s.math('MULTIPLY',s.ramp(band.outputs[0],[(.4,(0,)*3),(.7,(1,)*3)]),.35),col,(.44,.44,.45))
    s.l(col,s.b.inputs['Base Color']); s.set(Metallic=1.,Anisotropic=.72)
    s.l(s.ramp(band.outputs[0],[(.3,(.24,)*3),(.7,(.36,)*3)]),s.b.inputs['Roughness'])
    t=s.n('Tangent',direction_type='RADIAL',axis='Y'); s.l(t.outputs[0],s.b.inputs['Tangent'])
    s.l(s.bump(rings.outputs[0],.22,.004),s.b.inputs['Normal']); return s.m
def mat_iron(name='iron',tone=(.12,.122,.125),rust=.25,metal=.75,still=False):
    s=N(name)
    if still: s._co=s.n('NewGeometry').outputs['Position']
    n=s.noise(5,8,.65); c=s.mix(s.ramp(n,[(.35,(0,)*3),(.7,(1,)*3)]),tone,tuple(x*1.7 for x in tone))
    f=s.ramp(s.noise(3.1,9,.7),[(.62-rust*.35,(0,)*3),(.78,(1,)*3)]); c=s.mix(s.math('MULTIPLY',f,min(1,rust*2.2)),c,(.17,.062,.022))
    s.l(c,s.b.inputs['Base Color']); s.l(s.math('SUBTRACT',metal,s.math('MULTIPLY',f,min(.7,rust*1.5))),s.b.inputs['Metallic'])
    s.l(s.ramp(n,[(.3,(.42,)*3),(.8,(.66,)*3)]),s.b.inputs['Roughness']); s.l(s.bump(s.noise(70,4,.6),.35,.012),s.b.inputs['Normal']); return s.m
def mat_steel(name='zinc',col=(.60,.61,.60),rough=.28):
    s=N(name); s.set(Metallic=1.); n=s.noise(14,5); s.l(s.mix(s.ramp(n,[(.35,(0,)*3),(.75,(.6,)*3)]),col,tuple(x*.55 for x in col)),s.b.inputs['Base Color'])
    s.l(s.ramp(n,[(.3,(rough*.8,)*3),(.8,(rough*1.6,)*3)]),s.b.inputs['Roughness']); return s.m
def mat_pad():
    """friction material: dark resin with brass and steel flecks"""
    s=N('friction'); v=s.n('TexVoronoi',_Scale=46.); s.l(s.co(),v.inputs['Vector']); f=s.ramp(v.outputs['Color'],[(.86,(0,)*3),(.9,(1,)*3)])
    c=s.mix(f,(.045,.042,.04),(.42,.27,.12)); s.l(c,s.b.inputs['Base Color']); s.l(s.math('MULTIPLY',f,.9),s.b.inputs['Metallic']); s.set(Roughness=.8)
    s.l(s.bump(s.noise(60,4),.6,.012),s.b.inputs['Normal']); return s.m
def mat_rubber(name='rubber',col=(.016,.016,.017),rough=.55):
    s=N(name); s.set(Roughness=rough); s.b.inputs['Base Color'].default_value=(*col,1); s.l(s.bump(s.noise(40,3),.15,.01),s.b.inputs['Normal']); return s.m

# ---------- the caliper: a signed distance field, so every join gets a cast fillet ----------
def font_file(wdth,wght):
    p=f'/tmp/saira-{wdth}-{wght}.ttf'
    if not os.path.exists(p):
        from fontTools.ttLib import TTFont; from fontTools.varLib import instancer
        f=TTFont(os.path.join(HERE,'saira.woff2')); f=instancer.instantiateVariableFont(f,{'wdth':wdth,'wght':wght}); f.flavor=None; f.save(p)
    return p
def split_name(name):
    if '|' in name: return [x.strip() for x in name.split('|')]
    w=name.split()
    if len(name)<=9 or len(w)==1: return [name]
    return list(min(((' '.join(w[:i]),' '.join(w[i:])) for i in range(1,len(w))),key=lambda p:abs(len(p[0])-len(p[1]))))
def text_field(name,W=2.06,H=.60,px=900):
    """the shop name as a distance field over the name panel (width W, height H)"""
    from PIL import Image,ImageDraw,ImageFont; from scipy.ndimage import distance_transform_edt as edt
    lines=[l.upper() for l in split_name(name)]; im=Image.new('L',(int(W*px),int(H*px)),0); d=ImageDraw.Draw(im)
    gap=.075 if len(lines)>1 else 0; same=len(lines)>1 and min(map(len,lines))/max(map(len,lines))>.62
    share=[1] if len(lines)==1 else ([.66,.34] if '|' in name else [.5,.5])
    avail=H-gap*(len(lines)-1); blocks=[]
    # narrow letters need a lighter weight and more air, or they melt into each other in the casting
    wt=lambda wd,ch:(800,.045) if wd<=62 else (900,0) if ch>=.2 else (800,.03)
    for l,sh in zip(lines,share):
        best=None
        for wd in(125,112,100,87,75,62,50):
            ch=min(avail*sh,.46); wg,tr=wt(wd,ch); f=ImageFont.truetype(font_file(wd,wg),1000); cap=-f.getbbox('H',anchor='ls')[1]; w=(sum(f.getlength(c) for c in l)/cap+tr*3*(len(l)-1)*(1 if wd<=62 else .3))*ch
            k=min(1,W*.985/w)
            if best is None or ch*k>best[0]*1.02: best=(ch*k,wd,wg,tr*3*(1 if wd<=62 else .3))
        blocks.append((l,*best))
    tot=sum(b[1] for b in blocks)+gap*(len(blocks)-1); y=(H-tot)/2
    for l,ch,wd,wg,tr in blocks:
        f=ImageFont.truetype(font_file(wd,wg),1000); cap=-f.getbbox('H',anchor='ls')[1]; f=ImageFont.truetype(font_file(wd,wg),ch*px*1000/cap); t=tr*ch*px
        x=(W*px-sum(f.getlength(c)+t for c in l)+t)/2
        for c in l: d.text((x,(y+ch)*px),c,font=f,fill=255,anchor='ls'); x+=f.getlength(c)+t
        y+=ch+gap
    a=np.asarray(im)>127; print('name lines:',[(b[0],round(b[1],3),b[2]) for b in blocks]); return ((edt(~a)-edt(a))/px).astype('f4')
def caliper_mesh(name,vox=.0085,R=1.45):
    from skimage.measure import marching_cubes; from scipy.ndimage import map_coordinates
    x=np.arange(-1.95,1.95,vox,'f4'); y=np.arange(-.93,.80,vox,'f4'); z=np.arange(.48,2.06,vox,'f4')
    X,Z=np.meshgrid(x,z,indexing='ij'); U=np.arctan2(X,Z)*R; V=np.hypot(X,Z)
    def rbox(u,v,cu,cv,hu,hv,r):
        a,b=np.abs(u-cu)-hu+r,np.abs(v-cv)-hv+r; return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
    def ext(d2,yy,y0,y1,r=.035):
        a=d2[:,None,:]+r; b=(np.abs(yy-(y0+y1)/2)-(y1-y0)/2+r)[None,:,None]
        return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
    def su(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
    def ss(a,b,k): return -su(-a,b,k)
    taper=np.clip((np.abs(U)-.95)/.4,0,1)
    prof=rbox(U,V,0,1.42,1.32,.44,.20)+.10*taper*(V<1.42)
    d=None; ya=np.abs(y)
    d=ext(prof,ya,.335,.60,.06)
    for s in(-1,1):
        c=np.hypot(U-s*.60,V-1.33)-.355; d=su(d,ext(c,ya,.36,.70,.07),.07)
    # bridge over the disc, with two windows
    br=rbox(U,V,0,1.80,1.32,.135,.05); d=su(d,ext(br,ya,-.70,.52,.05),.09)
    for s in(-1,1):
        w=rbox(U,V,s*.56,1.82,.40,.40,.09); d=ss(d,ext(w,y,-.33,.33,.05),.05)
    # bolt bosses
    for s in(-1,1):
        c=np.hypot(U-s*1.20,V-1.30)-.17; d=su(d,ext(c,ya,.34,.665,.04),.05)
    # room for the disc and the pads
    slot=np.maximum(V-1.66,-(V-.2)); d=ss(d,ext(slot,y,-.335,.335,.02),.03)
    # name panel, then the letters
    W,H=2.06,.60; panel=rbox(U,V,0,1.47,W/2+.10,H/2+.085,.12); d=su(d,ext(panel,y,-.775,-.45,.045),.06)
    T=text_field(name,W,H); px=T.shape[1]/W; tu=(U+W/2)*px; tv=(1.47+H/2-V)*px
    t=map_coordinates(T,[tv.ravel(),tu.ravel()],order=1,mode='nearest').reshape(U.shape).astype('f4')
    out=np.maximum(np.maximum(-tu,tu-T.shape[1]),np.maximum(-tv,tv-T.shape[0]))/px; t=np.where(out>0,np.maximum(t,out),t)
    d=su(d,ext(t,y,-.845,-.72,.012),.018)
    v,f,_,_=marching_cubes(d,0)
    v=np.stack([v[:,0]*vox+x[0],v[:,1]*vox+y[0],v[:,2]*vox+z[0]],1); print('caliper tris',len(f)); return v,f[:,::-1]
def caliper(name,color,vox=.0085,letters='#f4f1e6',mats=None):
    v,f=caliper_mesh(name,vox); me=bpy.data.meshes.new('caliper'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype('f4').ravel())
    me.loops.add(len(f)*3); me.loops.foreach_set('vertex_index',f.astype('i4').ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,len(f)*3,3,'i4'))
    me.update(calc_edges=True); me.validate();
    me.polygons.foreach_set('use_smooth',np.ones(len(f),bool)); o=bpy.data.objects.new('caliper',me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat_paint('enamel',color,letters))
    M=mats; obs=[o]; P=lambda u,v,y:(v*math.sin(u/1.45),y,v*math.cos(u/1.45))
    for s in(-1,1):
        p=P(s*1.20,1.30,0); w=lathe('washer',cham([(.075,-.69),(.125,-.69),(.125,-.655),(.075,-.655)],.006),M['zinc'],48); w.location=(p[0],0,p[2]); obs.append(w)
        b=hexb('bolt',.098,-.79,-.68,M['zinc'],(p[0],p[2])); obs.append(b)
        # pad pins across the windows
        q=P(s*.56,1.79,0); obs.append(cyl('pin',.028,(q[0],-.42,q[2]),(q[0],.42,q[2]),M['zinc'],24,.004))
    # bleeder with its rubber cap, and the steel crossover pipe
    b0=P(1.02,1.92,-.50); b1=P(1.05,2.03,-.50); b2=P(1.09,2.17,-.50)
    obs+= [cyl('nip',.05,b0,b1,M['zinc'],6,.004,20),cyl('cap',.043,b1,b2,M['rubber'],32,.015)]
    obs.append(tube('pipe',[P(-1.10,1.88,-.50),P(-1.16,2.02,-.42),P(-1.18,2.05,0),P(-1.16,2.02,.42),P(-1.10,1.88,.50)],.026,M['zinc']))
    for yy in(-.50,.50): obs.append(cyl('nut',.056,P(-1.08,1.84,yy),P(-1.13,1.965,yy),M['zinc'],6,.006,20))
    return join('CALIPER',obs)

# ---------- disc, hub, pads ----------
def disc(M,seg=300):
    obs=[]
    # braking plates
    for nm,a,b in(('front',-.14,-.052),('rear',.052,.14)): 
        o=lathe('plate-'+nm,cham([(.93,a),(1.60,a),(1.60,b),(.93,b)],.014),M['face'],seg); obs.append(o)
    # undercut and hat
    hat=[(.985,-.052),(.985,-.115),(.90,-.115),(.872,-.16),(.850,-.50),(.822,-.545),(.385,-.545),(.365,-.525),(.365,-.42),(.80,-.42),(.80,-.052)]
    h=lathe('hat',cham(hat,.012),M['hat'],seg,auto=25)
    cut=[]
    for i in range(5):
        a=math.pi/2+2*math.pi*i/5; cut.append(cyl('cut',.066,(.585*math.cos(a),-.75,.585*math.sin(a)),(.585*math.cos(a),-.35,.585*math.sin(a)),M['hat'],40,0))
    for c in cut:
        m=h.modifiers.new('hole','BOOLEAN'); m.object=c; m.operation='DIFFERENCE'; m.solver='EXACT'; bpy.context.view_layer.objects.active=h; bpy.ops.object.modifier_apply(modifier='hole'); bpy.data.objects.remove(c)
    shade(h,25); obs.append(h)
    V=[];F=[]
    for i in range(44):
        a=2*math.pi*i/44
        for k,(r,da) in enumerate(((.95,0),(1.18,.045),(1.38,.10),(1.575,.17))):
            for w in(-.018,.018):
                t=a+da; 
                for yy in(-.053,.053): V.append((r*math.cos(t)-w*math.sin(t),yy,r*math.sin(t)+w*math.cos(t)))
        b=i*16
        for k in range(3):
            p=b+k*4; q=p+4; F+=[(p,p+1,q+1,q),(p+2,q+2,q+3,p+3)]
        F+=[(b,b+2,b+3,b+1),(b+12,b+13,b+15,b+14)]
    v=obj('vanes',V,F,M['vane'],False); fixn(v); obs.append(v); return join('DISC',obs)
def hub(M,nuts=True):
    obs=[lathe('flange',cham([(.10,-.415),(.30,-.415),(.30,-.60),(.345,-.62),(.355,-.415),(.79,-.415),(.79,-.27),(.55,-.24),(.50,.34),(.10,.34)],.012),M['iron'],160)]
    obs.append(lathe('cap',[(1e-4,-.76),(.13,-.755),(.215,-.735),(.25,-.69),(.257,-.58),(.29,-.575),(.29,-.40),(1e-4,-.40)],M['zinc'],96,auto=50))
    studs=[]
    for i in range(5):
        a=math.pi/2+2*math.pi*i/5; x,z=.585*math.cos(a),.585*math.sin(a)
        s=cyl('stud',.052,(x,-1.0,z),(x,-.41,z),M['thread'],24,.012); obs.append(s)
        if nuts:
            n=hexb('lug',.118,-.735,-.60,M['zinc'],(x,z),.02); n.rotation_euler=(0,-a,0); studs.append(n)
            c=lathe('seat',cham([(.055,-.61),(.15,-.61),(.12,-.548),(.055,-.548)],.006),M['zinc'],48); c.location=(x,0,z); studs.append(c)
    return join('HUB',obs),join('NUTS',studs)
def pad(M,side,tab=True,thick=.115):
    """side -1 = the pad nearest the camera. Shape lives in polar space, like the real thing."""
    R=1.45
    def slab(nm,u,v0,v1,y0,y1,mat,notch=False,n=48):
        pts=[(-u+2*u*i/n,v1) for i in range(n+1)]+[(u-2*u*i/n,v0) for i in range(n+1)]
        bm=bmesh.new(); vs=[bm.verts.new((v*math.sin(t/R),y0,v*math.cos(t/R))) for t,v in pts]; f=bm.faces.new(vs)
        e=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,y1-y0,0),verts=[g for g in e['geom'] if isinstance(g,bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
        o=bpy.data.objects.new(nm,me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat)
        m=o.modifiers.new('b','BEVEL'); m.width=.012; m.segments=2; m.limit_method='ANGLE'; m.angle_limit=.6; shade(o,40); return o
    s=side; f0=.148; f1=f0+thick; b1=f1+.058; srt=lambda a,b:(min(a,b),max(a,b))
    obs=[]
    for c in(-1,1):   # friction block has a slot down the middle
        o=slab('friction',.385,1.03,1.555,*srt(s*f0,s*f1),M['pad']); o.rotation_euler=(0,c*.405/R,0); obs.append(o)
    obs.append(slab('plate',.86,.995,1.60,*srt(s*f1,s*b1),M['plate']))
    for c in(-1,1):
        t=slab('ear',.12,1.60,1.80,*srt(s*f1,s*b1),M['plate']); t.rotation_euler=(0,c*.56/R,0); obs.append(t)
    if tab:  # the wear indicator: a bent strip of spring steel
        P=lambda u,v,y:(v*math.sin(u/R),y,v*math.cos(u/R)); w=.05; path=[(1.30,b1+.012),(1.10,b1+.012),(.955,b1+.010),(.935,f1),(.95,f0+.035),(.985,f0+.028)]
        V=[];F=[]
        for v,y in path:
            for du in(-w,w): V.append(P(-.70+du,v,s*y))
        F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(path)-1)]
        o=obj('wear-tab',V,F,M['tab'],True,60); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.022; m=o.modifiers.new('b','BEVEL'); m.width=.005; m.segments=2; obs.append(o)
        q=P(-.70,1.22,s*(b1+.02)); obs.append(cyl('rivet',.03,q,(q[0],q[1]+s*.02,q[2]),M['zinc'],24,.008))
    return join('PAD'+('F' if s<0 else 'B'),obs)
def materials():
    return dict(face=mat_face(),hat=mat_iron('hat',(.36,.365,.36),.06,.85,True),vane=mat_iron('vane',(.10,.10,.10),.55,.5),iron=mat_iron('iron',(.13,.13,.13),.30),
        zinc=mat_steel(),thread=mat_steel('thread',(.45,.44,.40),.35),pad=mat_pad(),plate=mat_iron('plate',(.13,.135,.14),.10,.6),tab=mat_steel('tab',(.72,.66,.50),.22),rubber=mat_rubber())
def brake(name,color,vox=.0085,nuts=True,letters='#f4f1e6'):
    M=materials(); h,n=hub(M,nuts); return dict(M=M,DISC=disc(M),HUB=h,NUTS=n,PADF=pad(M,-1),PADB=pad(M,1),CALIPER=caliper(name,color,vox,letters,M))

# ---------- scene ----------
def reset(w,h,samples,transparent=False,exposure=0.,view='Khronos PBR Neutral'):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles
    c.device='CPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.015; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=4; c.transmission_bounces=2; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=6
    s.render.resolution_x,s.render.resolution_y=w,h; s.render.film_transparent=transparent; s.render.use_persistent_data=True
    s.view_settings.view_transform=view; s.view_settings.exposure=exposure
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA' if transparent else 'RGB'; s.render.image_settings.compression=20
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; return s
def world(col,strength): b=bpy.context.scene.world.node_tree.nodes['Background']; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=strength
def area(loc,target,size,power,col=(1,1,1),size_y=None,spread=180):
    l=bpy.data.lights.new('a','AREA'); l.energy=power; l.color=col; l.size=size; l.spread=math.radians(spread)
    if size_y: l.shape='RECTANGLE'; l.size_y=size_y
    o=bpy.data.objects.new('a',l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def camera(loc,target,lens,shift=(0,0),roll=0,ortho=None):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.shift_x,c.shift_y=shift; c.clip_end=500
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    o=bpy.data.objects.new('c',c); bpy.context.scene.collection.objects.link(o); o.location=loc
    o.rotation_euler=((Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); bpy.context.scene.camera=o; return o
def render(path): bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True); print('wrote',path,flush=True)

def mat_wall(line_z,upper='#d3dccb',lower='#2b5849',stripe='#e8480c',bw=3.3,bh=1.62):
    """cinder block, painted two tones the way old shops did it: pale above, dark enamel where hands and tires hit"""
    s=N('wall'); g=s.n('NewGeometry').outputs['Position']; sep=s.n('SeparateXYZ'); s.l(g,sep.inputs[0]); cm=s.n('CombineXYZ'); s.l(sep.outputs[0],cm.inputs[0]); s.l(sep.outputs[2],cm.inputs[1]); p=cm.outputs[0]
    br=s.n('TexBrick',offset=.5,_Scale=1.,_Mortar_Size=.045,_Mortar_Smooth=.55,_Brick_Width=bw,_Row_Height=bh); s.l(p,br.inputs['Vector']); mort=br.outputs['Fac']
    wob=s.math('MULTIPLY',s.math('SUBTRACT',s.noise(3.,3,.6,p),.5),.018); z=s.math('ADD',sep.outputs[2],wob)
    f=s.ramp(s.math('ADD',s.math('MULTIPLY',s.math('SUBTRACT',z,line_z),40.),.5),[(0,(0,)*3),(1,(1,)*3)])
    f2=s.ramp(s.math('ADD',s.math('MULTIPLY',s.math('SUBTRACT',z,line_z+.10),40.),.5),[(0,(0,)*3),(1,(1,)*3)])
    big=s.ramp(s.noise(.55,5,.6,p),[(.3,(0,)*3),(.75,(1,)*3)])
    up=s.mix(big,lin(upper),tuple(x*.90 for x in lin(upper))); lo=s.mix(big,lin(lower),tuple(x*.78 for x in lin(lower)))
    c=s.mix(f,lo,s.mix(f2,lin(stripe),up)); c=s.mix(s.math('MULTIPLY',mort,.22),c,(.02,.03,.025)); s.l(c,s.b.inputs['Base Color'])
    s.l(s.ramp(s.noise(6,4,.6,p),[(.3,(.30,)*3),(.8,(.52,)*3)]),s.b.inputs['Roughness'])
    pit=s.ramp(s.noise(24,7,.75,p),[(.26,(0,)*3),(.42,(1,)*3)]); rough=s.noise(30,5,.65,p)
    b=s.bump(rough,.32,.02); b=s.bump(pit,.30,.02,b); b=s.bump(s.math('SUBTRACT',1.,mort),.9,.09,b); s.l(b,s.b.inputs['Normal']); return s.m
def wall(y,line_z,size=60,**k): return obj('wall',[(-size,y,-size),(size,y,-size),(size,y,size),(-size,y,size)],[(0,1,2,3)],mat_wall(line_z,**k),False)
