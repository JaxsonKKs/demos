exec(open('/home/claude/work/bl.py').read())
from playwright.sync_api import sync_playwright as P
H='''<style>@font-face{font-family:B;src:url(/home/claude/demos/mainfront/ck/barlow700.woff2)}*{margin:0}body{width:2400px;height:1300px;background:#0b6a3e;color:#fff;font:700 330px/1 B;box-sizing:border-box;padding:150px 0 0 170px;position:relative}i{position:absolute;inset:34px;border:22px solid #fff;border-radius:110px}p{font-size:176px;margin-top:80px;white-space:nowrap;letter-spacing:-2px}p+p{margin-top:34px}svg{position:absolute;right:190px;top:165px;width:290px}</style><i></i>Penn Road<svg viewBox="0 0 60 60"><path d="M8 54V34Q8 20 22 20H36V6L56 26L36 46V32H24Q20 32 20 36V54Z" fill="#fff"/></svg><p>C&amp;K Truck &amp; Trailer Repair</p><p>9267</p>'''
open('/home/claude/work/tr/sign.html','w').write(H)
with P() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':2400,'height':1300});g.goto('file:///home/claude/work/tr/sign.html');g.wait_for_timeout(400);g.screenshot(path='/home/claude/work/tr/sign_t.png')
face=imgmat('f','/home/claude/work/tr/sign_t.png',.35,.35);bump(face,120,.05);grime(face,.35,9,(.2,.18,.14),0,1.2)
post=mat('p',(.42,.33,.22),.8);bump(post,30,.5,.004);alu=mat('a',(.7,.7,.7),.4,1);st=mat('s',(.6,.6,.6),.3,1)
W,H=2.4,1.3
box(-W/2,W/2,.0,.012,0,H,alu,.004)
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-.002,H/2),rotation=(math.pi/2,0,0));o=bpy.context.object;o.scale=(W,H,1);o.data.materials.append(face)
for s in(-1,1):
    box(s*.82-.07,s*.82+.07,.02,.16,-1.4,H+.06,post,.01)
    for z in(.2,H-.2):cyl((s*.82,-.002,z),(s*.82,-.012,z),.022,st,6,.003)
world((.7,.85,1),(1,.97,.9),(.3,.35,.25),.7);area((-4,-6,5),(0,0,.5),1,1,520,(1,.92,.78))
for o in sc.objects:
    if o.type=='MESH':pass
sc.collection.objects.update() if hasattr(sc.collection.objects,'update') else None
shoot('/home/claude/work/tr/sign.png',1300,1300,48,loc=(0,-9,-.02),lens=118,exp=.1)
