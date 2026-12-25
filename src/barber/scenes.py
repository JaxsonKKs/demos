"""Every picture on the page. Each function builds one scene and returns the finished PNG path."""
from clipper import *
TMP=os.path.join(tempfile.gettempdir(),'barber'); os.makedirs(TMP,exist_ok=True)
def vinyl(color):
    m=mat('vinyl',srgb(color),.42,0.,Coat_Weight=.12,Coat_Roughness=.16,Specular_IOR_Level=.35)
    bump(m,14,.22,.02,3,'vor'); bump(m,2.2,.18,.05,2); return m
def seat(color,pitch=4.0,ang=0,x=46,y=40,hi=1.):
    """Channel-stitched barber chair seat: padded ribs with a stitched valley between them."""
    a=math.radians(ang); nx,ny=int(1500*hi),220; u=np.linspace(-x,x,nx); v=np.linspace(-y,y,ny); U,V=np.meshgrid(u,v,indexing='ij')
    r=np.random.default_rng(4); f=np.abs(((U/pitch+.5)%1)-.5)*2                    # 0 on the crown, 1 in the valley
    h=np.clip(1-f**2.1,0,1)**.62; pull=.5+.5*np.cos(V*2*math.pi/.62)            # stitches pucker the valley
    Z=1.35*h-1.35-.10*np.clip((f-.72)/.28,0,1)*pull
    w=np.clip((f-.35)/.5,0,1)                                                      # puckers run out from the seam and fade
    for k in range(5): Z+=.03*w*h*np.sin(V*2*math.pi/r.uniform(.9,2.1)+np.floor(U/pitch+.5)*r.uniform(0,6)+r.uniform(0,6)+f*2)
    for k in range(7): Z+=.028*np.sin(U*r.uniform(-.5,.5)+V*r.uniform(-.7,.7)+r.uniform(0,6))
    ca,sa=math.cos(a),math.sin(a); P=np.stack([U*ca-V*sa,U*sa+V*ca,Z],-1); grid('seat',P,vinyl(color))
    # thread: one short stitch per pucker
    t0=srgb(color); th=mat('thread',tuple(.72*q+.09 for q in t0[:3]),.6); V_,F_=[],[]
    for i in range(int(-x/pitch)-1,int(x/pitch)+1):
        cx=(i+.5)*pitch
        for yy in np.arange(-y,y,.62):
            q=len(V_)
            for t in np.linspace(-1,1,7):
                for g in np.linspace(0,2*np.pi,7)[:-1]:
                    rr=.055*(1-abs(t)**6*.7); px,py,pz=cx+rr*math.cos(g),yy+.23*t,-1.24+rr*math.sin(g)-.05*t*t; V_.append((px*ca-py*sa,px*sa+py*ca,pz))
            for s_ in range(6):
                for g in range(6): F_.append((q+s_*6+g,q+s_*6+(g+1)%6,q+s_*6+6+(g+1)%6,q+s_*6+6+g))
    me=bpy.data.meshes.new('thread'); me.from_pydata(V_,[],F_); me.update(); obj('thread',me,th)
# overhead bank lights the engraved face, dark gaps draw the edges of the chrome
STUDIO=[(90,62,80,21,(1,1,1),.95,16),(-90,26,42,8,(1,1,1),2.4,3),(28,15,8,8,(1,.97,.93),1.3,3),(-165,24,13,18,(1,1,1),2.2,3),(150,16,18,5,(1,1,1),1.6,3),
        (44,50,24,26,(1,1,1),.52,20)]          # a dimmer end, so the head isn't a blank white
def hero(name,color,phone=False,scale=1.,samples=160,hi=1.):
    w,h=(1200,1800) if phone else (2400,1350)
    reset(int(w*scale),int(h*scale),samples); envmap(STUDIO,base=(.022,.022,.025),floor=tuple(.14*q+.003 for q in srgb(color)[:3]))
    seat(color,hi=hi)
    root,M=clipper(name,color,hi,cord=[(-14,.6,.6),(-17,3.2,.45),(-21,4.6,.45),(-30,2,.45)] if not phone else [(-13,.4,.6),(-16,-2,.45),(-20,-7,.45),(-30,-12,.45)])
    if phone:
        root.rotation_euler=(0,0,math.radians(52)); root.location=(.4,-1.2,0)
        lamp((-12,14,24),(0,0,0),9,3600); camera((0,-17,38),(.5,3.6,0),lens=77)
    else:
        root.rotation_euler=(0,0,math.radians(4)); root.location=(.9,-3.6,0)
        lamp((-16,15,22),(0,-3,0),9,3600); camera((0,-25,33),(-.6,.6,0),lens=66)
    p=os.path.join(TMP,'hero-%s.png'%('p' if phone else 'l')); return render(p)
def mower(name,color,scale=1.,samples=128,hi=1.):
    """Straight-down view with no background: this is the pair that drives across the hair."""
    reset(int(1300*scale),int(420*scale),samples,True)
    envmap([(0,90,180,34,(1,1,1),.95,16),(90,30,60,7,(1,1,1),2.2,3),(-90,30,60,7,(1,1,1),2.2,3),(0,28,16,12,(1,1,1),.8,6),(180,28,16,12,(1,1,1),2.2,3)],base=(.012,.012,.014))
    clipper(name,color,hi,cord=[(-13,0,1.4),(-20,0,1.4),(-30,0,1.4)]); lamp((0,0,30),(0,0,0),12,1500).visible_glossy=False
    camera((-1.6,0,40),(-1.6,0,0),ortho=19.9); return render(os.path.join(TMP,'mower.png'))
def field(long,w=1600,h=900,samples=40,seed=5):
    """A patch of hair from above, before (long) and after (short) the clippers go over it."""
    reset(w,h,samples); envmap([(120,55,60,18,(1,1,1),3.2,14),(-40,40,40,14,(1,1,1),1.6,14)],base=(.07,.07,.075))
    lamp((-34,26,22),(0,0,0),12,42000); lamp((40,-20,26),(0,0,0),12,12000)
    X,Y=36.,20.5; grid('scalp',np.stack([*np.meshgrid(np.linspace(-X,X,2),np.linspace(-Y,Y,2),indexing='ij'),np.zeros((2,2))],-1),mat('scalp',srgb('#2a2624' if long else '#544d4b'),.6))
    r=np.random.default_rng(seed); n=170000 if long else 620000; P=np.stack([r.uniform(-X,X,n),r.uniform(-Y,Y,n),np.zeros(n)],-1)
    def flow(P,fs,s): q=np.random.default_rng(s); return sum(np.sin(P[:,:2]@q.normal(size=2)*f+q.uniform(0,6))*q.uniform(.5,1) for f in fs)
    a=-1.1+.34*flow(P,(.05,.09,.16,.3),1)+(.20*flow(P,(.8,1.3,2.2),2) if long else .08*flow(P,(.8,1.6),2)); g=np.stack([np.cos(a),np.sin(a),np.zeros(n)],-1)
    M=hairmat(.92,.0,.26,.38)
    if long:
        # each strand is combed along a slowly turning current, so neighbours fall into the same locks
        N=16; L=r.uniform(7,13,n); lift=.12+.75*r.random(n)**1.6; R=np.random.default_rng(11); K=R.normal(size=(9,2))*np.array([.05,.07,.10,.16,.24,.35,.5,.8,1.2])[:,None]; ph=R.uniform(0,6,9); am=np.array([.5,.45,.4,.32,.26,.2,.15,.10,.07]); lock=r.integers(0,5,n)*1.3
        p=P.copy(); p[:,0]*=1.15; p[:,1]=p[:,1]*1.3+4; Q=[p.copy()]; st=L/(N-1)
        for i in range(N-1):
            an=-1.25+np.sum(am*np.sin(p[:,:2]@K.T+ph+np.outer(lock,np.array([0,0,0,0,.2,.4,.7,1,1]))),1); q=(i+1)/(N-1); p=p+np.stack([np.cos(an)*st,np.sin(an)*st,0*an],-1); p[:,2]=lift*(1-(1-min(1,q*3))**2)*(1-.45*q)+.03; Q.append(p.copy())
        curves('h',np.stack(Q,1),.0135,M)
    else:
        D=g*1.1+np.array((0,0,1.))+r.normal(size=(n,3))*.16; D/=np.linalg.norm(D,axis=1,keepdims=True); hair('h',P,D,r.uniform(.30,.42,n),.0105,M,points=4)
    camera((0,0,80),(0,0,0),ortho=64); return render(os.path.join(TMP,'long.png' if long else 'short.png'))
def guard(n,w=300,h=330,samples=64):
    """One guard comb, standing on its teeth, with its number raised out of the plastic."""
    reset(w,h,samples,True); envmap([(90,60,70,20,(1,1,1),.9,16),(-90,20,50,12,(1,1,1),1.8,5),(180,20,14,40,(1,1,1),1.6,5)]+([(-90,-20,70,24,(1,1,1),.8,26)] if n==0 else []),base=(.05,.05,.05)); lamp((-9,-16,14),(0,0,1.5),6,900); lamp((10,-6,8),(0,0,1.5),4,220)
    if n==0: m=mat('steel',(.70,.71,.73),.24,1.); bump(m,30,.10,.006,4,stretch=(.03,1,1))      # no guard: the bare blade
    else: m=mat('plastic',(.016,.016,.018),.36); bump(m,60,.10,.004,3)
    white=mat('num',(.012,.012,.013),.4) if n==0 else mat('white',(.85,.85,.84),.4)
    ln=[0,3,6,10,13,16,19,22,25][n]/10; W2=2.35; nt=15
    # back plate with a rounded shoulder, then teeth as long as the hair they leave
    pts=[(-W2,0),(W2,0),(W2,2.25)]+[(W2-.45+.45*math.cos(q),2.25+.45*math.sin(q)) for q in np.linspace(0,np.pi/2,8)]+[(-W2+.45-.45*math.sin(q),2.25+.45*math.cos(q)) for q in np.linspace(0,np.pi/2,8)]
    prism('plate',pts,-.17,.17,m,lambda a,b,t:(a,t,b+ln*.0+1.0),.07,4)
    prism('lip',[(-W2-.06,0),(W2+.06,0),(W2+.06,.38),(-W2-.06,.38)],-.3,.34,m,lambda a,b,t:(a,t,b+.86),.09,4)
    p=2*W2/nt
    nt=nt if n else 26; p=2*W2/nt
    for i in range(nt):
        x=-W2+(i+.5)*p; d=.35+ln*.62; prism('tooth',[(-.32,.95),(.3,.95),(.3,.35-ln*.42),(.12,.18-ln*.5),(-.12,.18-ln*.5),(-.32,.38-ln*.42)],x-p*.27,x+p*.27,m,lambda a,b,t:(t,a,b),.035,2)
    c=bpy.data.curves.new('n','FONT'); c.body=str(n); c.font=bpy.data.fonts.load(os.path.join(HERE,'engrave.ttf')); c.size=2.55; c.align_x='CENTER'; c.extrude=.05; c.bevel_depth=.022; c.bevel_resolution=3
    o=obj('num',c,white); o.rotation_euler=(math.pi/2,0,0); o.location=(0,-.2,1.52)
    camera((-3.2,-24,8.2),(0,0,1.42),ortho=5.9); return render(os.path.join(TMP,'guard-%d.png'%n))
def switch(open_,color,w=1800,h=900,samples=128,scale=1.,phone=False):
    """The thumb switch up close on a brushed plate, engraved CLOSED and OPEN. The page shows whichever is true."""
    from head import ss
    if phone: w,h=1000,820
    reset(int(w*scale),int(h*scale),samples)
    envmap([(-90,58,80,22,(1,1,1),2.1,22),(-90,-2,80,9,(1,1,1),.55,10),(-20,20,26,40,(1,1,1),1.3,20),(-165,20,22,40,(1,1,1),1.0,20),(90,40,60,20,(1,1,1),1.6,8)],base=(.10,.10,.105)); lamp((-9,-12,16),(0,0,0),3,700)
    M=materials(); red=mat('accent',srgb(color),.2,Coat_Weight=1.,Coat_Roughness=.05)
    ppc=150; L_,H_=20.,9.; pw,ph=int(L_*ppc),int(H_*ppc); I=Image.new('L',(pw,ph),0); d=ImageDraw.Draw(I); f=ImageFont.truetype(os.path.join(HERE,'engrave.ttf'),int((2.35 if not phone else 1.75)*ppc))
    def word(t,cx,cy):
        s=.10*ppc; ww=sum(f.getlength(c) for c in t)+s*(len(t)-1); x=cx*ppc-ww/2; top=-f.getbbox('H',anchor='ls')[1]
        for c in t: d.text((x,ph-cy*ppc+top/2),c,255,font=f,anchor='ls'); x+=f.getlength(c)+s
    word('CLOSED',4.05 if not phone else 7.45,4.5 if not phone else 6.35); word('OPEN',15.3 if not phone else 12.8,4.5 if not phone else 6.35)
    p_=os.path.join(TMP,'sw.png'); I.filter(ImageFilter.GaussianBlur(1)).save(p_); E=np.asarray(I.filter(ImageFilter.GaussianBlur(2.2)),np.float32)/255
    nx,nz=2000,900; X,Z=np.meshgrid(np.linspace(-13,13,nx),np.linspace(-6.5,6.5,nz),indexing='ij'); sl,sh=2.3,.88; cz=0. if not phone else -.75
    r_=np.sqrt(np.maximum(np.abs(X)-(sl-sh),0)**2+(Z-cz)**2)-sh; iu=(X+L_/2)*ppc; iv=ph-(Z+H_/2)*ppc; ins=(iu>=0)&(iu<pw)&(iv>=0)&(iv<ph)
    Y=np.where(ins,E[np.clip(iv,0,ph-1).astype(int),np.clip(iu,0,pw-1).astype(int)],0)*.07+.9*ss(.02,-.10,r_)
    m=mat('plate',(.74,.75,.77),.30,1.); bump(m,14,.5,.02,6,stretch=(.02,1,1)); bump(m,60,.3,.008,3,stretch=(.012,1,1))
    t=m.node_tree; b=t.nodes['Principled BSDF']; im=bpy.data.images.load(p_); im.colorspace_settings.name='Non-Color'; tx=t.nodes.new('ShaderNodeTexImage'); tx.image=im; tx.extension='CLIP'
    hs=t.nodes.new('ShaderNodeValToRGB'); hs.color_ramp.elements[0].position=.45; hs.color_ramp.elements[1].position=.7; t.links.new(tx.outputs[0],hs.inputs[0])
    for sock,val in (('Metallic',0.),('Roughness',.6),('Specular IOR Level',.08)):
        mx=t.nodes.new('ShaderNodeMix'); mx.inputs[2].default_value=b.inputs[sock].default_value; mx.inputs[3].default_value=val; t.links.new(hs.outputs[0],mx.inputs[0]); t.links.new(mx.outputs[0],b.inputs[sock])
    mc=t.nodes.new('ShaderNodeMix'); mc.data_type='RGBA'; mc.inputs[6].default_value=(.74,.75,.77,1); mc.inputs[7].default_value=(.006,.006,.007,1); t.links.new(hs.outputs[0],mc.inputs[0]); t.links.new(mc.outputs[2],b.inputs['Base Color'])
    grid('wall',np.stack([X,Y,Z],-1),m,np.stack([iu/pw,1-iv/ph],-1))
    def ringpts(hl,hh,k=40): a=np.linspace(-np.pi/2,np.pi/2,k); return [(hl-hh+hh*math.cos(q),cz+hh*math.sin(q)) for q in a]+[(-hl+hh-hh*math.cos(q),cz-hh*math.sin(q)) for q in a]
    # rolled chrome bezel round the slot
    path=np.array(ringpts(sl+.13,sh+.13)); c0=np.roll(path,-1,0)-np.roll(path,1,0); c0/=np.linalg.norm(c0,axis=1,keepdims=True); nn=np.stack([c0[:,1],-c0[:,0]],1); a=np.linspace(0,2*np.pi,21)[:-1]
    B_=np.stack([path[:,None,0]+nn[:,None,0]*.17*np.cos(a),-.02+.15*np.sin(a)[None].repeat(len(path),0),path[:,None,1]+nn[:,None,1]*.17*np.cos(a)],-1); grid('bezel',np.concatenate([B_,B_[:1]]),M['chrome'],wrap=True)
    def pill(cx,hl,hh,y0,y1,mm,bv,nm): return prism(nm,[(cx+x,z) for x,z in ringpts(hl,hh,24)],y0,y1,mm,lambda a_,b_,t_:(a_,t_,b_),bv,6)
    pill(0,sl-.02,sh-.02,.55,.7,M['dark'],.01,'bed'); cx=1.12 if open_ else -1.12; pill(cx,1.02,.74,-.55,.6,red,.17,'knob')
    for k in range(6): x=cx-.5+k*.2; prism('rib',[(x-.045,cz-.46),(x+.045,cz-.46),(x+.045,cz+.46),(x-.045,cz+.46)],-.66,-.5,red,lambda a_,b_,t_:(a_,t_,b_),.04,3)
    if phone: camera((0,-60,16),(0,0,.15),lens=196)
    else: camera((0,-60,15),(0,0,0),lens=112)
    return render(os.path.join(TMP,'switch-%s-%s.png'%('open' if open_ else 'closed','p' if phone else 'l')))

def shears(w=300,h=330,samples=64):
    """Barber shears for the "scissors on top" button."""
    reset(w,h,samples,True); envmap([(90,60,70,20,(1,1,1),1.2,16),(-90,-16,70,20,(1,1,1),.16,24),(180,20,14,40,(1,1,1),2.2,5),(0,20,14,40,(1,1,1),1.,5)],base=(.03,.03,.033)); lamp((-9,-16,14),(0,0,1.5),6,900)
    M=materials(); cz=1.95
    for sgn,y in ((1,-.12),(-1,.12)):
        a=math.radians(17)*sgn; rot=lambda x,z:(x*math.cos(a)-z*math.sin(a),x*math.sin(a)+z*math.cos(a)+cz)
        blade=[(-.10*sgn,-2.95),(.10*sgn,-2.6),(.27*sgn,-1.2),(.30*sgn,.05),(.16*sgn,.55),(.17*sgn,1.0),(-.13*sgn,1.0),(-.17*sgn,.45),(-.22*sgn,-.2)]
        prism('blade',[rot(*p) for p in blade],y-.07,y+.07,M['chrome'],lambda p,q,t:(p,t,q),.05,4)
        k=np.linspace(0,2*np.pi,49)[:-1]; c=(.12*sgn,1.62); g=np.linspace(0,2*np.pi,17)[:-1]; P=np.zeros((48,16,3))
        for i,q in enumerate(k):
            for j,e in enumerate(g): r1=.50+.13*math.cos(e); r2=.62+.13*math.cos(e); u=rot(c[0]+r1*math.cos(q),c[1]+r2*math.sin(q)); P[i,j]=(u[0],y+.13*math.sin(e),u[1])
        grid('ring',np.concatenate([P,P[:1]]),M['chrome'],wrap=True)
    cyl('pin',(0,-.26,cz),(0,.2,cz),.17,M['steel'],.04)
    camera((-3.2,-24,8.2),(0,0,1.62),ortho=5.75); return render(os.path.join(TMP,'guard-s.png'))
def tuft(w=864,h=576,samples=48):
    """A strip of hair seen from the side, 48 mm wide and 32 mm tall. The page crops its top at the length you picked."""
    reset(w,h,samples,True); envmap([(-90,40,60,30,(1,1,1),1.6,14),(170,30,30,30,(1,1,1),2.2,10)],base=(.12,.12,.12)); lamp((-10,-14,12),(0,0,1.5),5,2600)
    m=mat('skin',srgb('#b98a6c'),.5,Subsurface_Weight=.2,Subsurface_Scale=.2); poly('skin',[(-4,-.6,-.6),(4,-.6,-.6),(4,.6,-.6),(-4,.6,-.6),(-4,-.6,.15),(4,-.6,.15),(4,.6,.15),(-4,.6,.15)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,0,1,False)
    r=np.random.default_rng(1); n=9000; x=r.uniform(-3,3,n); y=r.uniform(-.55,.55,n); t=np.linspace(0,1,14)[None,:]; ph=x*2.1; k=r.normal(size=(n,3))
    X=x[:,None]+.16*t*np.sin(ph[:,None]+t*3)+k[:,:1]*.13*t+.02*np.sin(t*9+k[:,1:2]*9); Y=y[:,None]*(1+.1*t)+k[:,2:]*.05*t; Z=.13+3.4*t*(1-.05*np.abs(k[:,:1]))
    curves('h',np.stack([X,Y,Z],-1),.0075,hairmat(.8,.22)); camera((0,-40,1.6),(0,0,1.6),ortho=4.8); return render(os.path.join(TMP,'tuft.png'))
def bare(color,w=1800,h=900,samples=64,scale=1.):
    """The empty seat, for the footer."""
    reset(int(w*scale),int(h*scale),samples); envmap(STUDIO,base=(.022,.022,.025)); seat(color); lamp((-16,15,22),(0,-3,0),9,3000); camera((0,-25,33),(-.6,.6,0),lens=66); return render(os.path.join(TMP,'seat.png'))
