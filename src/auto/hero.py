import sys,time; from parts import *
def scene(name,color,vox,mode,W,H,samples,lower='#2b5849',upper='#d3dccb'):
    s=reset(W,H,samples,exposure=-.55); B=brake(name,color,vox)
    line=-.42 if mode=='l' else -.05
    wall(1.15,line,lower=lower,upper=upper,stripe=color)
    lathe('mount',cham([(.1,.34),(.95,.34),(.95,.52),(.42,.60),(.42,1.16),(.1,1.16)],.02),B['M']['iron'],96)
    world((.55,.68,.66),.13)
    area((-8.2,-5.2,8.2),(.3,.2,.1),.9,3000,(1,.955,.88))         # the key: a high shop light, small enough to throw a real shadow
    area((-3.2,-8,1.2),(0,0,0),.22,560,(.92,.97,1),size_y=6)     # tubes for the bow tie on the disc
    area((5.2,-5.5,3.4),(0,0,0),.25,620,(.90,.96,1),size_y=5)
    area((1.5,-6,-7),(0,0,-.5),4,70,(1,.93,.85))
    cx,cz,D=-4.6,3.1,12.5
    if mode=='l': vw,ox,oy=7.7,-1.62,.10
    else: vw,ox,oy=3.62,-.06,2.02
    lens=36*(D-.35)/vw if W>=H else 36*(D-.35)/(vw*H/W)
    big=max(W,H); unit=vw/W   # units per pixel at the disc plane
    camera((cx,-D,cz),(cx,0,cz),lens,shift=((ox-cx)/(unit*big),(oy-cz)/(unit*big)))
    return s,B

SPIN=12
def turn(B,k):
    """k steps of 6 degrees: disc, nuts and hub turn together, the caliper stays put"""
    for n in('DISC','NUTS','HUB'): B[n].rotation_euler=(0,-math.radians(6*k),0)
def hat_box(W,H,r=.86,y=-.62):
    """where the middle of the disc lands in the picture, in pixels: centre x, centre y, radius"""
    from bpy_extras.object_utils import world_to_camera_view as w2c
    bpy.context.view_layer.update(); c=bpy.context.scene.camera; f=lambda v:(lambda q:(q.x*W,(1-q.y)*H))(w2c(bpy.context.scene,c,Vector(v)))
    a,b=f((0,y,0)),f((r,y,0)); return a[0],a[1],b[0]-a[0]
