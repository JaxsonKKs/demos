"""The clippers. Tail at -x, blade at +x, name engraved on the top face. Our own shape, not a real brand's."""
from common import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
NX0,NX1,NW=-4.95,3.6,1.3           # engraved panel: x range and half width
def S(x,pts):
    from scipy.interpolate import PchipInterpolator
    a=np.array(pts); return PchipInterpolator(a[:,0],a[:,1],extrapolate=True)(x)
W=lambda x:S(x,[(-9,2.05),(-6.5,2.16),(-3,2.0),(0,1.93),(3,2.08),(5,2.3),(6.6,2.32)])
T=lambda x:S(x,[(-9,2.95),(-6.5,3.32),(-3,3.42),(0,3.34),(2.5,3.05),(4.4,2.45),(5.7,1.75),(6.6,1.2)])
B=lambda x:S(x,[(-9,.45),(-6.5,.12),(-3,.1),(2,.12),(4.5,.3),(6.6,.62)])
def lines(name):
    w=name.upper().split()
    if len(name)<=16 or len(w)==1: return [' '.join(w)]
    best=min(range(1,len(w)),key=lambda i:max(len(' '.join(w[:i])),len(' '.join(w[i:]))))
    return [' '.join(w[:best]),' '.join(w[best:])]
def mask(name,ppc=240):
    """The engraving, fitted to the panel however long the name is. Returns a 0-1 image and its file."""
    pw,ph=int((NX1-NX0)*ppc),int(2*NW*ppc); I=Image.new('L',(pw,ph),0); d=ImageDraw.Draw(I); L=lines(name)
    path=os.path.join(HERE,'engrave.ttf'); font=lambda z:ImageFont.truetype(path,z)
    H=-font(1000).getbbox('H',anchor='ls')[1]/1000                       # cap height of the face
    width=lambda t,z:sum(font(z).getlength(c) for c in t)+z*.055*(len(t)-1)
    cap=ph*(.68 if len(L)==1 else .40); s=int(cap/H)
    while max(width(t,s) for t in L)>pw*.98: s-=2
    f=font(s); cap=H*s; gap=cap*.30; tot=cap*len(L)+gap*(len(L)-1); y=(ph-tot)/2+cap
    for t in L:
        x=(pw-width(t,s))/2
        for c in t:
            g=Image.new('L',(int(f.getlength(c))+40,int(cap*1.6)),0); ImageDraw.Draw(g).text((20,cap+4),c,255,font=f,anchor='ls')
            box=g.getbbox()
            if box and box[3]>cap*1.1+4: g=g.crop((0,0,g.width,box[3])).resize((g.width,int(cap)+4),Image.LANCZOS)   # letters that hang below the line get lifted onto it
            I.paste(255,(int(x)-20,int(y-cap)-4),g); x+=f.getlength(c)+s*.055
        y+=cap+gap
    p=os.path.join(tempfile.gettempdir(),'engrave.png'); I.filter(ImageFilter.GaussianBlur(1.2)).save(p)
    return np.asarray(I.filter(ImageFilter.GaussianBlur(ppc*.012)),np.float32)/255,p,cap/ppc
def materials():
    ch=mat('chrome',(.86,.87,.88),.045,1.); bump(ch,55,.012,.004,2,stretch=(.12,1,1))
    return dict(chrome=ch,steel=mat('steel',(.62,.63,.65),.2,1.),dark=mat('dark',(.012,.012,.013),.38),
        rubber=mat('rubber',(.012,.012,.013),.5),red=mat('enamel',srgb('#a30d16'),.18,Coat_Weight=1.,Coat_Roughness=.04),
        brush=brushed())
def brushed():
    m=mat('brushed',(.7,.71,.73),.24,1.); bump(m,40,.12,.01,4,stretch=(1,.02,1)); return m
def clipper(name,accent='#a30d16',hi=1.,cord=None):
    M=materials(); M['red']=mat('accent',srgb(accent),.18,Coat_Weight=1.,Coat_Roughness=.04)
    root=bpy.data.objects.new('clipper',None); bpy.context.scene.collection.objects.link(root)
    E,file,cap=mask(name); eh,ew=E.shape
    # body: a loft with extra points where the name is cut
    x=np.unique(np.concatenate([-9+1.6*(1-np.cos(np.linspace(0,np.pi/2,90))),np.linspace(-7.4,6.6,int(560*hi)),np.linspace(NX0,NX1,int(1250*hi))]))
    x=x[np.concatenate([[True],np.diff(x)>1e-4])]
    top=np.linspace(-NW,NW,int(400*hi))/2.05; n=3.1
    tt=np.arccos(np.sign(top)*np.abs(top)**(n/2))                       # angles that land evenly across the panel
    rest=np.linspace(tt.min(),tt.max()-2*np.pi,240)[1:-1]; th=np.concatenate([tt,rest]) if tt[0]>tt[-1] else np.concatenate([tt[::-1],rest])
    X,TH=np.meshgrid(x,th,indexing='ij'); r=1.5; e=np.clip((-9+r-X)/r,0,1); end=np.clip(1-e**2.5,1e-5,1)**(1/2.5)
    w,t,b=W(x)[:,None],T(x)[:,None],B(x)[:,None]; mid=b+(t-b)*.42
    c,s=np.cos(TH),np.sin(TH); Y=np.sign(c)*np.abs(c)**(2/n)*w*end; sz=np.abs(s)**(2/n)
    Z=np.where(s>0,mid+sz*(t-mid)*end,mid-sz*(mid-b)*end)
    P=np.stack([X,Y,Z],-1); du=np.gradient(P,axis=0); dv=np.gradient(P,axis=1); N=np.cross(dv,du); N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-12
    if N[len(x)//2,len(tt)//2,2]<0: N=-N
    up=(s>0)&(N[...,2]>.3); D=np.zeros_like(X)
    u=(X-NX0)/(NX1-NX0); v=(Y+NW)/(2*NW); inn=up&(u>=0)&(u<=1)&(v>=0)&(v<=1)
    iu=np.clip(u*(ew-1),0,ew-1); iv=np.clip((1-v)*(eh-1),0,eh-1); from scipy.ndimage import map_coordinates
    D-=np.where(inn,map_coordinates(E,[iv,iu],order=1),0)*.05
    def groove(a,a0,hw,soft): q=np.clip((hw+soft-np.abs(a-a0))/soft,0,1); return q*q*(3-2*q)
    for g in (4.05,):  D-=groove(X,g,.022,.03)*.05                         # seam between body and head
    for k in range(6):  D-=groove(X,-7.5+k*.36,.055,.05)*np.clip((1.35-np.abs(Y))/.12,0,1)*up*.14   # cooling slots
    side=(np.abs(N[...,1])>.55); zz=(Z-b)/(t-b)
    for k in range(3):  D-=groove(Z,.95+k*.42+0*X,.03,.05)*side*np.clip((X+7.2)/.4,0,1)*np.clip((-3.4-X)/.4,0,1)*.05     # speed lines, rear flanks
    P=P+N*D[...,None]
    m=M['chrome'].copy(); tr=m.node_tree; pb=tr.nodes['Principled BSDF']
    im=bpy.data.images.load(file); im.colorspace_settings.name='Non-Color'; tx=tr.nodes.new('ShaderNodeTexImage'); tx.image=im; tx.extension='CLIP'; tx.interpolation='Cubic'
    uv=np.stack([np.where(up,u,-5),np.where(up,v,-5)],-1); hs=tr.nodes.new('ShaderNodeValToRGB'); hs.color_ramp.elements[0].position=.45; hs.color_ramp.elements[1].position=.7
    tr.links.new(tx.outputs[0],hs.inputs[0])
    for sock,val in (('Metallic',0.),('Roughness',.6),('Specular IOR Level',.08)):
        mx=tr.nodes.new('ShaderNodeMix'); mx.inputs[2].default_value=pb.inputs[sock].default_value; mx.inputs[3].default_value=val; tr.links.new(hs.outputs[0],mx.inputs[0]); tr.links.new(mx.outputs[0],pb.inputs[sock])
    mc=tr.nodes.new('ShaderNodeMix'); mc.data_type='RGBA'; mc.inputs[6].default_value=pb.inputs['Base Color'].default_value; mc.inputs[7].default_value=(.004,.004,.005,1)
    tr.links.new(hs.outputs[0],mc.inputs[0]); tr.links.new(mc.outputs[2],pb.inputs['Base Color'])
    grid('body',P,m,uv,True,root)
    # dark liners inside the cooling slots
    for k in range(6): poly('slot',[(-7.5+k*.36+a,yy,float(T(-7.5+k*.36))-.095) for a,yy in ((-.05,-1.2),(.05,-1.2),(.05,1.2),(-.05,1.2))],[(0,1,2,3)],M['dark'],smooth=False,parent=root)
    # blade set: fixed blade underneath, cutter riding on it
    def comb(nm,w2,x0,xt,xr,z0,z1,nt,m,tip):
        """Outline with teeth, extruded and thinned toward the tips."""
        p=2*w2/nt; pts=[(x0,-w2),(xr-.1,-w2)]
        for i in range(nt):
            a=-w2+i*p; pts+=[(xr,a+p*.16),(xt-.05,a+p*.30),(xt,a+p*.42),(xt,a+p*.58),(xt-.05,a+p*.70),(xr,a+p*.84)]
        pts+=[(xr-.1,w2),(x0,w2)]
        def to3(a,b_,q):
            k=np.clip((a-xr)/(xt-xr),0,1); zz=(z0 if q==0 else z1); mz=z0+.03; return (a,b_,zz-0*k if q==0 else z1+(mz+tip-z1)*k**.8)
        return prism(nm,pts,0,1,m,to3,.012,2,root)
    comb('fixed',2.32,4.7,8.05,7.05,.18,.5,30,M['brush'],.05)
    comb('cutter',1.95,5.4,7.72,6.95,.52,.98,24,M['steel'],.10)
    # nose plate between cutter and body
    poly('nose',[(6.3,-2.05,.5),(6.95,-1.9,.55),(6.95,1.9,.55),(6.3,2.05,.5),(6.3,-2.05,1.22),(6.95,-1.9,1.02),(6.95,1.9,1.02),(6.3,2.05,1.22)],
         [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],M['steel'],.05,4,True,root)
    # flank facing the camera (-y): thumb switch and taper lever
    ys=lambda q:-float(W(q))
    def cap_(cx,cz,L,h,d0,d1,m,b_,nm):
        a=np.linspace(-np.pi/2,np.pi/2,14); pts=[(cx+L+h*math.cos(q),cz+h*math.sin(q)) for q in a]+[(cx-L-h*math.cos(q),cz-h*math.sin(q)) for q in a]
        y0=ys(cx); return prism(nm,pts,y0-d0,y0-d1,m,lambda a_,b2,t_:(a_,t_,b2),b_,4,root)
    cap_(-1.2,1.75,1.05,.42,-.3,.03,M['dark'],.02,'track'); cap_(-.75,1.75,.42,.32,-.2,.26,M['red'],.07,'slider')
    for k in range(5): cap_(-1.07+k*.16,1.75,.001,.02,.2,.285,M['red'],0,'rib') if 0 else prism('rib',[(-1.1+k*.175,1.53),(-1.04+k*.175,1.53),(-1.04+k*.175,1.97),(-1.1+k*.175,1.97)],ys(-1)-.2,ys(-1)-.305,M['red'],lambda a_,b2,t_:(a_,t_,b2),.02,2,root)
    cyl('pivot',(3.0,ys(3)+.2,1.35),(3.0,ys(3)-.2,1.35),.36,M['steel'],.05,parent=root)
    lv=[(2.75,1.15),(3.2,1.12),(3.3,1.45),(1.35,2.38),(.95,2.42),(.72,2.22),(.85,1.98),(1.15,1.9)]
    prism('lever',lv,ys(2.2)-.12,ys(2.2)-.27,M['chrome'],lambda a,b2,t_:(a,t_,b2),.05,4,root)
    cyl('pin',(3.0,ys(3)-.2,1.35),(3.0,ys(3)-.32,1.35),.2,M['steel'],.03,parent=root)
    poly('kerf',[(2.86,ys(3)-.323,1.33),(3.14,ys(3)-.323,1.33),(3.14,ys(3)-.323,1.37),(2.86,ys(3)-.323,1.37)],[(0,1,2,3)],M['dark'],smooth=False,parent=root)
    # screws on the head
    for yy in (-1.35,1.35):
        z=float(T(4.62))-.13; nrm=np.array((float(T(4.52)-T(4.72))/.2,0,1)); nrm/=np.linalg.norm(nrm); p=np.array((4.62,yy,z))
        cyl('screw',p-nrm*.2,p+nrm*.07,.17,M['steel'],.03,parent=root)
        q=p+nrm*.074; tx_=np.array((nrm[2],0,-nrm[0])); poly('kerf',[q+tx_*a+np.array((0,b2,0)) for a,b2 in ((-.13,-.02),(.13,-.02),(.13,.02),(-.13,.02))],[(0,1,2,3)],M['dark'],smooth=False,parent=root)
    # strain relief and cord
    for k in range(9): cyl('relief',(-8.9-k*.2,0,1.55),(-9.04-k*.2,0,1.55),.46-k*.022,M['rubber'],.035,parent=root)
    cyl('core',(-8.6,0,1.55),(-10.9,0,1.55),.27,M['rubber'],.02,parent=root)
    if cord is not None: tube('cord',[(-10.2,0,1.55),(-11,0,1.55),(-11.8,0,1.5)]+cord,.27,M['rubber'],root)
    return root,M
