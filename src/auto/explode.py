from parts import *
import json
from bpy_extras.object_utils import world_to_camera_view as w2c
N=26
def ease(t,a,b): x=max(0,min(1,(t-a)/(b-a))); return x*x*(3-2*x)
def build(name,color,W,H,samples,vox):
    s=reset(W,H,samples,transparent=True,exposure=-.45); B=brake(name,color,vox)
    lathe('knuckle',cham([(.1,.30),(.62,.30),(.70,.42),(.60,.95),(.34,1.05),(.1,1.05)],.03),B['M']['iron'],96)
    for a in(.6,2.7,4.75): tube('arm',[(0+.4*math.cos(a),.55,.4*math.sin(a)),(1.0*math.cos(a),.72,1.0*math.sin(a))],.16,B['M']['iron'])
    world((.5,.62,.6),.22); area((-9,-9,9),(0,-1,0),1.6,3900,(1,.95,.88)); area((-10,-1.5,.5),(0,-1,0),.4,520,(.9,.97,1),size_y=7); area((3,-10,3),(0,-1,0),.5,520,(.9,.96,1),size_y=6); area((6,5,6),(0,-1,0),2,900,(1,.9,.8))
    cam=camera((0,-19,0),(0,0,0),50); return s,B,cam
def frame(t):
    """start close on the brake, back off as it comes apart"""
    a,c=ease(t,.0,.24),ease(t,.46,.74); vw=5.45+1.9*a+.75*c; tg=Vector((0,-.05-.10*a-1.42*c,.32+.56*a-.12*c)); az=math.radians(50); el=math.radians(13); d=19
    cam=bpy.context.scene.camera; cam.data.lens=36*d/vw; cam.location=tg+Vector((-math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))*d; cam.rotation_euler=(tg-cam.location).to_track_quat('-Z','Y').to_euler()
def pose(B,t):
    """0 = bolted together, 1 = laid out. Caliper first, then the pads, then the nuts and disc, and the hub is what is left."""
    frame(t); a,b,c,e=ease(t,.03,.24),ease(t,.27,.48),ease(t,.52,.74),ease(t,.78,.97)
    B['CALIPER'].location=(0,.35*c,1.42*a+.02*c)
    B['PADF'].location=(0,-.85*b-2.35*c-.35*e,0); B['PADB'].location=(0,.75*b-.35*c,0)
    B['NUTS'].location=(0,-3.75*c-.55*e,0); B['DISC'].location=(0,-2.35*c-.35*e,0)
def anchors(B,cam):
    P=dict(tab=B['PADF'].location+Vector((1.03*math.sin(-.70/1.45),-.30,1.03*math.cos(-.70/1.45))),caliper=B['CALIPER'].location+Vector((0,-.7,1.5)),pads=B['PADF'].location+Vector((-.55,-.2,1.15)),disc=B['DISC'].location+Vector((.55,-.15,-1.15)),hub=Vector((0,-.6,-.0)))
    bpy.context.view_layer.update(); return {k:[round(w2c(bpy.context.scene,cam,v).x*100,1),round(100-w2c(bpy.context.scene,cam,v).y*100,1)] for k,v in P.items()}
if __name__=='__main__':
    s,B,cam=build('COLDSNAP|AUTO REPAIR','#e24a00',600,430,20,.016)
    for i,t in enumerate((0,.26,.5,.74,1)): pose(B,t); print(anchors(B,cam)); render(HERE+f'/out/ex{i}.png')
