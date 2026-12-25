from PIL import Image
import numpy as np
O='/home/claude/demos/mainfront/ck/i/'
im=Image.open('rear2.png');W,H=im.size
x0,y0,x1,y1=[float(v) for v in open('doors.txt').read().split()]
X0,X1,Y0,Y1=round(x0*W),round(x1*W),round(y0*H),round(y1*H);xm=(X0+X1)//2
open('doors.txt','w').write(f'{X0/W} {Y0/H} {X1/W} {Y1/H}')
f=np.asarray(im).copy();f[Y0:Y1,X0:X1]=0
Image.fromarray(f,'RGBA').save(O+'frame.webp',quality=86,method=6,exact=False)
im.crop((X0,Y0,xm,Y1)).convert('RGB').save(O+'door-l.webp',quality=86,method=6)
im.crop((xm,Y0,X1,Y1)).convert('RGB').save(O+'door-r.webp',quality=86,method=6)
