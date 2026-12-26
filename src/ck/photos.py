import cv2,numpy as np
P='/home/claude/work/ph2/';Q='/home/claude/work/ph/';C='/home/claude/demos/mainfront/ck-new/i/';J='/home/claude/demos/mainfront/jsd/i/'
def rd(p):return cv2.imread(p)
def wr(p,im,w,q=80):
    h=round(im.shape[0]*w/im.shape[1]);cv2.imwrite(p,cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,q])
def crop(im,x0,y0,x1,y1):h,w=im.shape[:2];return im[int(h*y0):int(h*y1),int(w*x0):int(w*x1)]
def lv(im,lo,hi,g=1.):
    t=np.clip((np.arange(256)-lo)/(hi-lo),0,1)**(1/g)*255;return cv2.LUT(im,t.astype('uint8'))
def wipe(im,boxes,th=14,r=7):   # paint small dark lettering out of a flat panel
    h,w=im.shape[:2]
    for x0,y0,x1,y1 in boxes:
        a,b,c,d=int(x0*w),int(y0*h),int(x1*w),int(y1*h);s=im[b:d,a:c]
        base=cv2.medianBlur(s,0x7f if min(s.shape[:2])>127 else 51);m=(np.abs(s.astype(int)-base.astype(int)).max(2)>th).astype('uint8')*255
        m=cv2.dilate(m,np.ones((9,9),'uint8'));im[b:d,a:c]=cv2.inpaint(s,m,r,cv2.INPAINT_TELEA)
    return im
# --- C&K ---
row=rd(P+'row.jpg')
row=wipe(row,[(.195,.255,.237,.290),(.298,.255,.346,.333),(.646,.247,.686,.292),(.703,.255,.752,.333),(.355,.27,.3625,.50),(.0865,.26,.0965,.50),(.527,.44,.537,.51),(.897,.44,.906,.51),(.793,.45,.7965,.51)])
row=lv(row,6,246,1.06);wr(C+'nose.webp',row,2400,78);wr(C+'nose-m.webp',crop(row,.355,0,.835,1),1300,78)
six=rd(P+'six.jpg');h,w=six.shape[:2]
# cover the trailer maker's label with clean red frame from between the wheels
y0,y1=int(.555*h),int(.640*h);xs=int(.918*w);n=w-xs;src=six[y0:y1,int(.300*w):int(.345*w)].astype(float)
col=np.median(src,axis=1,keepdims=True);dst=six[y0:y1,xs:].astype(float);ref=np.median(six[y0:y1,int(.905*w):int(.916*w)].astype(float),axis=1,keepdims=True)
fill=np.repeat(ref,n,1)+np.random.default_rng(1).normal(0,2.2,(y1-y0,n,1));a=np.clip(np.arange(n)/18,0,1)[None,:,None];six[y0:y1,xs:]=np.clip(dst*(1-a)+fill*a,0,255)
print('white side colour',six[60:90,100:-100].reshape(-1,3).mean(0)[::-1],six[60:90,:40].reshape(-1,3).mean(0)[::-1],six[60:90,-40:].reshape(-1,3).mean(0)[::-1])
wr(C+'side.webp',six,2400,78);wr(C+'side-m.webp',crop(six,.27,.18,.96,1),1300,78)
dawn=rd(P+'dawn.jpg');wr(C+'dawn.webp',dawn,2400,80);wr(C+'dawn-m.webp',crop(dawn,.27,0,.76,1),1100,80)
dusk=rd(P+'dusk.jpg');wr(C+'dusk.webp',lv(dusk,0,245,1.1),2400,78);wr(C+'dusk-m.webp',crop(lv(dusk,0,245,1.1),.42,.02,.9,1),1100,78)
wr(C+'under.webp',lv(rd(P+'undertruck.jpg'),0,235,1.25),1500,78)
# --- JSD ---
shop=lv(rd(P+'shop.jpg'),14,226,1.12);shop=cv2.addWeighted(shop,1.14,cv2.GaussianBlur(shop,(0,0),40),-.14,0)
wr(J+'shop.webp',shop,2600,78);wr(J+'shop-m.webp',crop(shop,.31,0,.73,1),1250,78)
eng=rd(P+'engine.jpg');wr(J+'engine.webp',eng,2400,78);wr(J+'engine-m.webp',crop(eng,.13,.08,.67,.98),1300,78)
rig=lv(rd(P+'blacktruck.jpg'),4,248,1.05);h,w=rig.shape[:2];m=np.zeros((h,w),'uint8');m[int(.15*h):int(.775*h),int(.268*w):int(.292*w)]=255;m[int(.145*h):int(.235*h),int(.258*w):int(.305*w)]=255
rig=cv2.inpaint(rig,m,9,cv2.INPAINT_TELEA);k=cv2.GaussianBlur(m,(0,0),7)[...,None]/255.;rig=np.clip(rig+np.random.default_rng(2).normal(0,2.5,(h,w,1))*k,0,255).astype('uint8')
wr(J+'rig.webp',rig,2400,78);wr(J+'rig-m.webp',crop(rig,.26,0,.72,1),1200,78)
for n,im in(('t-start',crop(rd(P+'batt.jpg'),.52,.36,.94,.98)),('t-light',crop(rd(P+'warn.jpg'),.02,.2,1,.86)),('t-brake',crop(rd(P+'brake.jpg'),.26,.05,1,1)),('t-noise',rd(Q+'gears.jpg')),('t-leak',crop(rd(Q+'under.jpg'),0,.18,1,.74)),('t-else',rd(Q+'wrench.jpg'))):
    h,w=im.shape[:2];s=min(h*1.18,w);x=(w-s)/2;im=im[(h-int(s/1.18))//2:(h-int(s/1.18))//2+int(s/1.18),int(x):int(x+s)];wr(J+n+'.webp',im,820,78)
wr(J+'hoist.webp',rd(Q+'silver.jpg'),1700,78)
