from parts import *
def wrench(mat,L,w=.105,box_r=.235,open_r=.25,vox=.006):
    """a combination wrench: ring end on the pivot, open end at the tip. Points up (+Z)."""
    from skimage.measure import marching_cubes
    x=np.arange(-.42,.42,vox,'f4'); z=np.arange(-.42,L+.42,vox,'f4'); y=np.arange(-.13,.13,vox,'f4'); X,Z=np.meshgrid(x,z,indexing='ij')
    su=lambda a,b,k:(lambda h:b*(1-h)+a*h-k*h*(1-h))(np.clip(.5+.5*(b-a)/k,0,1))
    rb=lambda u,v,hu,hv,r:np.hypot(np.maximum(np.abs(u)-hu+r,0),np.maximum(np.abs(v)-hv+r,0))+np.minimum(np.maximum(np.abs(u)-hu+r,np.abs(v)-hv+r),0)-r
    taper=w*(1-.18*np.clip(Z/L,0,1)); shaft=np.maximum(np.abs(X)-taper,np.maximum(-Z,Z-L+.12))
    a=math.radians(15); u=X*math.cos(a)+(Z-L)*math.sin(a); v=-X*math.sin(a)+(Z-L)*math.cos(a)
    head=np.hypot(X,Z-L)-open_r; d=su(su(shaft,np.hypot(X,Z)-box_r,.10),head,.12)
    jaw=np.maximum(np.abs(u)-.112,-(v+.02)); jaw=np.minimum(jaw,np.hypot(u,v+.02)-.112); d=np.maximum(d,-jaw)
    th=np.arctan2(X,Z); hole=np.hypot(X,Z)-(.135+.012*np.cos(12*th)); d=np.maximum(d,-hole)
    rec=rb(X,Z-L*.5,w*.52,L*.5-.42,w*.5); hy=.075; r=.03
    aa=d[:,None,:]+r; bb=(np.abs(y)-hy+r)[None,:,None]; D=np.hypot(np.maximum(aa,0),np.maximum(bb,0))+np.minimum(np.maximum(aa,bb),0)-r
    rr=np.maximum(rec[:,None,:],(y+hy-.028)[None,:,None]); D=-su(-D,rr,.018)
    V,F,_,_=marching_cubes(D,0); V=V*vox+np.array([x[0],y[0],z[0]]); return obj('wrench',V.tolist(),F[:,::-1].tolist(),mat,True,80)
def scene(px,samples):
    s=reset(px,px,samples,transparent=True,exposure=-.45); world((.6,.7,.68),.34); area((-5,-9,7),(0,0,0),2.2,900,(1,.96,.9)); area((-2.6,-9,3.4),(0,0,0),.6,190,(.92,.97,1),size_y=7); area((5,-7,-2),(0,0,0),3,260,(.9,.96,1)); camera((0,-70,0),(0,0,0),36*70/3.5); return s
def face():
    M=materials(); disc(M); w=mat_rubber('marker',(.012,.02,.017),.5)
    f=bpy.data.fonts.load(font_file(87,900))
    for i in range(12):
        a=math.radians(30*(i+1)); t=bpy.data.curves.new('t','FONT'); t.body=str(i+1); t.font=f; t.size=.36; t.align_x='CENTER'; t.align_y='CENTER'; t.extrude=.002; o=bpy.data.objects.new('t',t); bpy.context.scene.collection.objects.link(o)
        o.location=(1.225*math.sin(a),-.147,1.225*math.cos(a)); o.rotation_euler=(math.pi/2,0,0); t.materials.append(w)
def pivot():
    M=materials(); hexb('nut',.15,-.62,-.5,M['zinc'],(0,0),.03); lathe('w',cham([(.01,-.5),(.23,-.5),(.23,-.47),(.01,-.47)],.01),M['zinc'],64); cyl('s',.075,(0,-.72,0),(0,-.5,0),M['thread'],32,.015)
def layers(px,samples,out):
    for n,fn in(('face',face),('hour',lambda:wrench(mat_steel('chrome',(.80,.81,.80),.16),.93,.105)),('minute',lambda:wrench(mat_steel('chrome',(.80,.81,.80),.16),1.30,.088,.22,.215)),('pivot',pivot)):
        scene(px,samples); fn(); render(f'{out}/clock-{n}.png')
if __name__=='__main__': layers(420,20,HERE+'/out')
