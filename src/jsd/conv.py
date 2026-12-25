from PIL import Image
import numpy as np
O='/home/claude/demos/mainfront/jsd/i/'
def feather(im,m):
    a=np.asarray(im).astype(float).copy();h,w=a.shape[:2];x=np.minimum(np.arange(w),np.arange(w)[::-1])/(w*m);y=np.minimum(np.arange(h),np.arange(h)[::-1])/(h*m)
    f=np.clip(x,0,1)[None,:]*np.clip(y,0,1)[:,None];a[...,3]*=f;return Image.fromarray(a.astype('uint8'),'RGBA')
feather(Image.open('js/clock.png').convert('RGBA'),.05).resize((760,760),3).save(O+'clock.webp',quality=86,method=6)
feather(Image.open('js/wrench.png').convert('RGBA'),.05).save(O+'wrench.webp',quality=84,method=6)
w=Image.open('js/wire.png').convert('RGBA');w.resize((120,108),3).save(O+'wire.webp',quality=90,method=6)
b=Image.new('RGBA',(400*3,360),'#fdfcf8');[b.alpha_composite(w,(i*400,0)) for i in range(3)];b.convert('RGB').save('/home/claude/work/s1.png')
