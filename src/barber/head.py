"""The back of a head, with hair grown to the exact guard length. Not brand-specific: only re-render if you want a new look."""
from common import *
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def ell(P,c,r,rot=None):
    q=P-np.array(c); q=q@rot if rot is not None else q; r=np.array(r); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/r**2,axis=-1)+1e-9; return k0*(k0-1)/k1
def Rz(a): c,s=math.cos(a),math.sin(a); return np.array(((c,-s,0),(s,c,0),(0,0,1)))
def Rx(a): c,s=math.cos(a),math.sin(a); return np.array(((1,0,0),(0,c,-s),(0,s,c)))
def skull(P):
    d=ell(P,(0,.2,1.0),(7.55,9.5,8.7)); d=smin(d,ell(P,(0,-3.6,-1.6),(6.5,6.2,6.2)),2.2)      # occiput
    d=smin(d,ell(P,(0,4.2,-6.0),(5.9,6.2,6.0)),2.5)                                             # jaw
    a=np.array((0,-.4,-6.)); b=np.array((0,-1.6,-20.)); q=P-a; t=np.clip((q@(b-a))/((b-a)@(b-a)),0,1); c=q-t[...,None]*(b-a)
    n=np.sqrt((c[...,0]/1.06)**2+(c[...,1]/1.02)**2+c[...,2]**2)-(5.15+1.7*np.clip(t-.45,0,1)**1.5*1.6); d=smin(d,n,2.6)
    # the two cords and the hollow at the nape
    d=d+.28*np.exp(-(P[...,0]/1.1)**2-((P[...,2]+8.2)/2.6)**2)*(P[...,1]<0)
    return d
def ears(P):
    out=np.full(P.shape[:-1],99.)
    for s in (1,-1):
        Q=P*np.array((s,1,1))-np.array((7.15,1.3,-2.3)); R=Rz(math.radians(-30))@Rx(math.radians(12)); q=Q@R
        # q: x out of the disc, y front to back, z up
        y,z=q[...,1]+1.15,q[...,2]; squeeze=1+.17*np.clip(-z/3.1,0,1); rr=np.sqrt((y*squeeze/1.75)**2+(z/3.15)**2)+1e-6
        cup=.42*np.clip(rr,0,1)**2; plate=np.maximum(np.abs(q[...,0]-cup)-.13,(rr-1)*1.7)
        rim=np.sqrt((q[...,0]-.5)**2+((rr-.94)*1.9)**2)-.27; rim=np.where(z<-2.2,rim+.12*(-2.2-z),rim)
        lobe=ell(q,(.25,-.75,-2.75),(.42,.85,.95)); back=ell(q,(-.15,-.35,.1),(.75,1.05,1.7))
        e=smin(smin(smin(plate,rim,.28),lobe,.4),back,.5); out=np.minimum(out,e)
    return out
def surface(fn,lo,hi,step,chunk=48):
    from skimage.measure import marching_cubes
    ax=[np.arange(l,h,step) for l,h in zip(lo,hi)]; V=np.empty([len(a) for a in ax],np.float32)
    for i in range(0,len(ax[0]),chunk): V[i:i+chunk]=fn(np.stack(np.meshgrid(ax[0][i:i+chunk],ax[1],ax[2],indexing='ij'),-1))
    v,f,_,_=marching_cubes(V,0,spacing=(step,)*3); return v+np.array(lo),f[:,::-1]
def trimesh(name,v,f,m):
    me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype(np.float32).ravel()); F=f.astype(np.int32)
    me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype=np.int32))
    me.update(calc_edges=True); me.validate(); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); return obj(name,me,m)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def coverage(P):
    """0 to 1: where hair grows. Squared-off nape, clean arc round the ear."""
    x,y,z=P[...,0],P[...,1],P[...,2]; ax=np.abs(x)
    nape=ss(-9.6,-7.6,z+.10*np.clip(ax-2.6,0,9)**1.5*-1*.55)
    ear=np.sqrt(((y-.75)/2.7)**2+((z+1.9)/3.9)**2); arc=np.where((ax>4)&(y>-4),ss(.97,1.1,ear),1)
    behind=np.where((y>-1.4)&(z<-2.2)&(ax>3.4),0,1); face=ss(6.4,5.2,y-.42*np.clip(z-1,0,9)); face=np.where((y>1)&(z<-1.5),0,face)
    return nape*arc*behind*face
_cache={}
def base():
    if not _cache:
        _cache['head']=surface(lambda P:smin(skull(P),ears(P),.55),(-10.5,-11.5,-19.5),(10.6,11.6,10.6),.16)
        v,f=surface(skull,(-9,-11.5,-12),(9.1,11.6,10.6),.3); A,B,C=v[f[:,0]],v[f[:,1]],v[f[:,2]]; n=np.cross(B-A,C-A); ar=np.linalg.norm(n,axis=1)
        r=np.random.default_rng(7); N=330000; i=r.choice(len(f),N,p=ar/ar.sum()); a,b=r.random(N),r.random(N); k=a+b>1; a[k],b[k]=1-a[k],1-b[k]
        P=A[i]+(B[i]-A[i])*a[:,None]+(C[i]-A[i])*b[:,None]
        e=.05; g=np.stack([skull(P+np.eye(3)[j]*e)-skull(P-np.eye(3)[j]*e) for j in range(3)],-1); g/=np.linalg.norm(g,axis=1,keepdims=True)
        keep=r.random(N)<coverage(P); _cache['roots']=(P[keep],g[keep],r.random(keep.sum()))
    return _cache
def person(sides,top,sciss=False,skin='#b98a6c',melanin=.8):
    """sides, top: hair length in cm."""
    c=base(); v,f=c['head']; m=mat('skin',srgb(skin),.46,Subsurface_Weight=.25,Subsurface_Scale=.35,Specular_IOR_Level=.32); m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(1,.35,.18)
    bump(m,9,.10,.02,6)
    o=trimesh('head',v,f,m); cov=coverage(v)*(ears(v)>.12)
    at=o.data.color_attributes.new('stubble','FLOAT_COLOR','POINT'); q=ss(1.6,5.4,v[:,2]); sh=cov*(.8*(1-q)+.88*q)*(.75 if sides<.1 else 1); at.data.foreach_set('color',np.stack([sh,sh,sh,np.ones_like(sh)],1).astype(np.float32).ravel())
    t=m.node_tree; b=t.nodes['Principled BSDF']; a=t.nodes.new('ShaderNodeVertexColor'); a.layer_name='stubble'; mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'
    mx.inputs[6].default_value=srgb(skin); mx.inputs[7].default_value=srgb('#4d3d34'); t.links.new(a.outputs[0],mx.inputs[0]); t.links.new(mx.outputs[2],b.inputs['Base Color'])
    P,N,rnd=c['roots']; x,y,z=P.T; q=ss(1.6,5.2,z-.10*np.clip(-y-3,0,9)+1.2*(rnd-.5)) if not sciss else ss(2.2,7.4,z-.06*np.clip(-y-3,0,9)+2.4*(rnd-.5))**1.3
    L=(sides*(1-q)+top*q)*(1-.10*rnd); L*=(min(1,.12/max(sides,.12))+(1-min(1,.12/max(sides,.12)))*ss(-9.2,-4.6,z))          # always tapered into the neck
    # which way it lies: down the back and sides, round the crown, then forward
    crown=np.array((.9,-4.6,8.6)); g=P-crown; g/=np.linalg.norm(g,axis=1,keepdims=True); swirl=np.cross(N,g); g=g+.45*swirl*np.exp(-np.linalg.norm(P-crown,axis=1)/2.5)[:,None]
    fwd=ss(-4,0,y)*q; g=g*(1-fwd[:,None])+np.array((.35 if sciss else .1,1,.0))*fwd[:,None]
    g-=N*np.sum(g*N,1,keepdims=True); g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-6
    lay=.45+.55*np.clip(L/1.2,0,1)+(.9*q if sciss else 0); r=np.random.default_rng(3)
    # neighbours lean together, which is what makes it read as hair and not fur
    cl=sum(np.sin(P@r.normal(size=3)*w_+r.uniform(0,6))[:,None]*r.normal(size=3) for w_ in (1.1,1.7,2.6,4.1,6.0)); cl-=N*np.sum(cl*N,1,keepdims=True)
    D=N+g*lay[:,None]+cl*.07*(1+L[:,None]*.5)+r.normal(size=P.shape)*.13; D/=np.linalg.norm(D,axis=1,keepdims=True)
    if sciss: L=L*(1-q*.42*ss(1.5,-3.5,y))*(1-q**.5*.55*(1-rnd**.6))     # layered, shorter toward the back
    M=hairmat(melanin,.22); thin=.0046 if sides<.1 else .0062
    if sciss:
        # long strands are combed: they leave the scalp, bend over and follow the head
        long=slice(None); n=11; side=min(sides*.85,.22+sides*.5); cw=np.clip(L[long]/1.6,0,1)[:,None]**1.5; ql=q[long]; p=P[long]-N[long]*.03; d=D[long]; comb=g[long]+np.array((.45,.0,0))*fwd[long][:,None]; Q=[p]; st=(L[long]/(n-1))[:,None]
        rv=r.random((len(P),1))
        for i in range(n-1):
            e=.05; nn=np.stack([skull(p+np.eye(3)[j]*e)-skull(p-np.eye(3)[j]*e) for j in range(3)],-1); nn/=np.linalg.norm(nn,axis=1,keepdims=True)
            tg=comb-nn*np.sum(comb*nn,1,keepdims=True); tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-6
            k=min(1,(i+1)/5); kk=.42*k*cw; d=d*(1-kk)+(tg+cl[long]*.10+nn*.06)*kk; d/=np.linalg.norm(d,axis=1,keepdims=True)
            p=p+d*st; qp=ss(2.4,7.4,p[:,2]-.06*np.clip(-p[:,1]-3,0,9)); env=.05+side*(1-qp)+max(side,1.15)*qp          # the outline the barber cuts to
            sd=skull(p); f=min(1,(i+1)/4); p=p+nn*(np.clip(sd,.04+env*rv[:,0]*f*.8,env*(.75+.25*rv[:,0]))-sd)[:,None]*np.clip(cw*3,0,1); Q.append(p)
        curves('long',np.stack(Q,1),.0050 if sides<.1 else .0062,M); P=P[:0]
    if len(P): hair('hair',P-N*.03,D,L+.03,thin,M,points=5,curl=.05,seed=2,droop=.05)
    # neck strip and cape
    a=np.linspace(0,2*np.pi,240); hs=np.linspace(0,1,14)
    def ring(z0,off):
        R=np.zeros(len(a))+4.
        for _ in range(30):
            p=np.stack([R*np.cos(a),R*np.sin(a)-1.2,np.full(len(a),z0)],-1); R-=skull(p)-off
        return R
    zs=-13.6+1.5*hs; P_=np.stack([np.stack([ring(zz,.10+.03*math.sin(k*.9))*np.cos(a),ring(zz,.10)*np.sin(a)-1.2,np.full(len(a),zz)+.12*np.cos(a*1+1.2)],-1) for k,zz in enumerate(zs)])
    grid('strip',P_,mat('paper',(.86,.86,.85),.8),parent=None)
    s_=np.linspace(0,1,120); R0=ring(-13.4,.22); rows=[]
    for s in s_:
        flare=R0+22*s**1.35*(np.abs(np.cos(a))**1.2*.95+.32)+.55*np.sin(a*9+1)*s**.8*ss(0,.25,s)+.35*np.sin(a*17+2.2+3*s)*s*ss(0,.2,s)
        rows.append(np.stack([flare*np.cos(a),flare*np.sin(a)-1.2,-13.15-1.2*s-15.*s**2.0-.0*s+.10*np.cos(a+1.2)],-1))
    grid('cape',np.stack(rows),mat('cape',(.010,.010,.012),.42,Sheen_Weight=.15))
HEADLIGHT=[(-150,40,30,34,(1,1,1),1.5,14),(-20,30,14,40,(1,1,1),2.6,8),(100,60,60,20,(1,1,1),1.1,14),(170,10,10,40,(1,1,1),2.4,8)]
def view(w,h,samples,alpha=True):
    reset(w,h,samples,alpha); envmap(HEADLIGHT,base=(.24,.24,.25)); lamp((-20,-26,20),(0,0,1),12,5200)
    lamp((26,6,14),(0,0,1),8,3000); camera((-13,-48,6.5),(0,-.2,-1.95),lens=65)

SIDES=[0,1,2,3,4,5,6,7,8]; MM=[.6,3,6,10,13,16,19,22,25]        # millimetres, from Wahl's own chart (0 = no guard)
def cuts():
    """Every order the picker allows: the top is never shorter than the sides. 's' means scissors on top."""
    return [(a,b) for a in SIDES for b in range(max(1,a),9)]+[(a,'s') for a in SIDES]
def cut(a,b,path,w=600,h=640,samples=24):
    view(w,h,samples); person(MM[a]/10,5.2 if b=='s' else MM[b]/10,b=='s'); return render(path)
def shoulders(path,h=640,samples=36):
    """The cape on its own, half as wide again, so the shoulders run past the edge of the head pictures."""
    view(int(h*600/640*1.5),h,samples); bpy.context.scene.camera.data.lens/=1.5; person(.06,.06); [bpy.data.objects.remove(x) for x in list(bpy.data.objects) if x.name in('head','hair','strip')]; return render(path)
def finish(im):
    """Print the cape blacker and put a little grain in the skin, so neither looks like plastic."""
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    A=np.asarray(im.convert('RGBA'),np.float32); C=A[...,:3]; v=C.max(-1); d=v-C.min(-1); h,w=v.shape; Y=np.arange(h)[:,None]/h; r=np.random.default_rng(8)
    cape=gaussian_filter(((d<16)&(v<150)&(Y>.80)&(A[...,3]>128)).astype(np.float32),1.2)*np.clip((Y-.80)/.03,0,1)
    f=gaussian_filter(r.normal(size=(h,w)),(.5,2.2)); f/=f.std(); g=gaussian_filter(r.normal(size=(h,w)),.7); g/=g.std()
    C=C*(1-.50*cape[...,None])+(f*2.2*cape)[...,None]                              # woven, not moulded
    skin=((d>28)&(v>120)).astype(np.float32); C=C+(g*2.6*gaussian_filter(skin,1))[...,None]
    return Image.fromarray(np.dstack([np.clip(C,0,255),A[...,3]]).astype(np.uint8),'RGBA')
