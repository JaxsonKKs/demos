from PIL import Image
import numpy as np
a=np.asarray(Image.open('rear.png')).astype(float).copy();h,w=a.shape[:2]
x=np.arange(w)/w*4-2;f=np.clip((1.97-abs(x))/.62,0,1);f=f*f*(3-2*f)
y=1-np.arange(h)/h;ground=(abs(x)>1.32)
g=np.clip((np.arange(h)/h-.80)/.10,0,1);g=g*g*(3-2*g);k=np.clip((abs(x)-1.31)/.3,0,1);k=k*k*(3-2*k);a[...,3]*=np.where(ground,f,1)[None,:]*(1-(1-g[:,None])*k[None,:])
v=np.clip(np.arange(h)[::-1]/(h*.03),0,1);a[...,3]*=v[:,None]
im=Image.fromarray(a.astype('uint8'),'RGBA');im.save('rear2.png')
b=Image.new('RGBA',im.size,'#f5b92e');b.alpha_composite(im);b.convert('RGB').save('/home/claude/work/s.png')
