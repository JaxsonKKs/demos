#!/usr/bin/env python3
"""Re-render every picture on the site with a different shop name cast into the caliper.

   python3 src/auto/build.py "Northern Lights Automotive & Sons" --to northern-lights

   --to FOLDER   copy mainfront/auto to mainfront/FOLDER first and put the name in its settings (leave it out to redo mainfront/auto)
   --paint HEX   caliper, engine and stripe colour          --wall HEX   lower half of the wall
   --text        only copy the name, town and phone from the settings into the page title and link preview, no rendering
   --only LIST   any of: hero,chassis,clock,spin,explode    --draft      small and rough, about 5 minutes, saved to src/auto/draft
   Use a | in the name to choose where the line breaks: "COLDSNAP|AUTO REPAIR"
"""
import argparse,os,re,shutil,sys,json,time
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); ROOT=os.path.dirname(os.path.dirname(HERE)); SITE=os.path.join(ROOT,'mainfront')
ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('name',nargs='?'); ap.add_argument('--to'); ap.add_argument('--paint'); ap.add_argument('--wall'); ap.add_argument('--only',default='hero,chassis,clock,spin,explode'); ap.add_argument('--draft',action='store_true'); ap.add_argument('--out'); ap.add_argument('--text',action='store_true')
A=ap.parse_args(); src=os.path.join(SITE,'auto'); site=os.path.join(SITE,A.to) if A.to else src
if A.to and not A.draft and not A.text and not os.path.exists(site): shutil.copytree(src,site)
elif A.to and A.name and not A.draft and not A.text: sys.exit(f'mainfront/{A.to} already exists. Pick another folder name, or leave the shop name out to re-render it from its own settings.')
elif A.to and not os.path.exists(site) and not A.draft: sys.exit(f'mainfront/{A.to} does not exist yet')
page=os.path.join(site if os.path.exists(site) else src,'index.html'); html=open(page,encoding='utf8').read() if os.path.exists(page) else ''
def setting(k,d): m=re.search(rf"(?:^|,)\s*{k}:\s*'((?:[^'\\]|\\.)*)'",html,re.M); return m.group(1).replace("\\'","'") if m else d
def put(k,v):
    global html; html=re.sub(rf"^(\s*{k}:\s*)'(?:[^'\\]|\\.)*'",lambda m:m.group(1)+"'"+v.replace("\\","").replace("'","\\'")+"'",html,count=1,flags=re.M)
name=A.name or setting('cast','COLDSNAP|AUTO REPAIR'); paint=A.paint or setting('paint','#e24a00'); lower=A.wall or setting('wall','#2b5849'); upper='#d3dccb'
if A.name and html and not A.draft:
    put('cast',A.name)
    if A.to: put('name',A.name.replace('|',' '))
    if A.paint: put('paint',paint)
    if A.wall: put('wall',lower)
    open(page,'w',encoding='utf8').write(html)
def stamp():
    """Google and text-message previews can't run the page's script, so the title and preview are written into the HTML here"""
    global html; e=lambda t:t.replace('&','&amp;').replace('"','&quot;').replace('<','&lt;'); n,c,r,ph=(e(setting(k,'')) for k in('name','city','region','phone')); u='https://mainfront.ca/'+os.path.basename(site)+'/'
    t=f'''<!--stamp-->
<title>{n} | {c}, {r}</title>
<meta name="description" content="Auto repair in {c}. Tell us where the noise is and when it happens. Call or text {ph}.">
<meta property="og:title" content="{n}, {c}">
<meta property="og:description" content="Bring us the noise. Call or text {ph}.">
<meta property="og:image" content="{u}card.jpg">
<meta property="og:url" content="{u}">
<!--/stamp-->'''
    html=re.sub(r'<!--stamp-->.*?<!--/stamp-->',lambda m:t,html,flags=re.S); open(page,'w',encoding='utf8').write(html)
if html and not A.draft and not A.out: stamp()
if A.text: sys.exit('Title and link preview updated in '+page)
out=A.out or(os.path.join(HERE,'draft') if A.draft else site); tmp=os.path.join('/tmp','brake-render'); os.makedirs(out,exist_ok=True); os.makedirs(tmp,exist_ok=True)
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import parts; from parts import bpy,render,font_file
K=.4 if A.draft else 1; S=lambda n:max(16,int(n*(.35 if A.draft else 1))); px=lambda n:int(round(n*K/2)*2); VOX=.014 if A.draft else .0065; T0=time.time()
def webp(im,f,q,w=None):
    if w and w<im.width: im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
    p=os.path.join(out,f); im.save(p,'WEBP',quality=q,method=6,alpha_quality=80); print(f'{f:18} {im.width}x{im.height}  {os.path.getsize(p)//1024} KB  ({time.time()-T0:.0f}s)',flush=True)
do=A.only.split(',')
if 'hero' in do:
    import hero
    for m,W,H,ws in(('l',2400,1350,(1600,)),('p',1200,2400,(800,))):
        W,H=px(W),px(H); hero.scene(name,paint,VOX,m,W,H,S(80),lower,upper); render(f'{tmp}/hero-{m}.png'); im=Image.open(f'{tmp}/hero-{m}.png').convert('RGB'); webp(im,f'hero-{m}.webp',78)
        for w in ws: webp(im,f'hero-{m}-{w}.webp',76,px(w))
        if m=='l':   # the picture that shows up when the link is texted
            c=im.resize((1200,675),Image.LANCZOS).crop((0,20,1200,650)); d=ImageDraw.Draw(c); f=ImageFont.truetype(font_file(75,900),112)
            for i,t in enumerate(('Bring us','the noise.')): d.text((58,46+i*104),t,font=f,fill=(16,30,25))
            c.save(os.path.join(out,'card.jpg'),quality=84)
            k=W/2400; im.crop([int(v*k) for v in(1130,50,2270,1190)]).resize((180,180),Image.LANCZOS).save(os.path.join(out,'icon.png'))
if 'chassis' in do:
    import chassis; W,H=px(1800),px(960); chassis.build(paint,name,W,H,S(72),.03 if A.draft else .02); render(f'{tmp}/chassis.png'); im=Image.open(f'{tmp}/chassis.png').convert('RGB'); webp(im,'chassis.webp',76); webp(im,'chassis-900.webp',74,px(900))
if 'clock' in do:
    import clock; clock.layers(px(1000),S(64),tmp)
    for n in('face','hour','minute','pivot'):
        im=Image.open(f'{tmp}/clock-{n}.png'); webp(im,f'clock-{n}.webp',78)
if 'spin' in do:
    import hero; W,H=px(2400),px(1350); s,B=hero.scene(name,paint,VOX*1.3,'l',W,H,S(56),lower,upper); cx,cy,r=hero.hat_box(W,H); r*=1.04; C=px(440)
    q=s.render; q.use_border=q.use_crop_to_border=True; q.border_min_x,q.border_max_x,q.border_min_y,q.border_max_y=(cx-r)/W,(cx+r)/W,1-(cy+r)/H,1-(cy-r)/H
    sheet=Image.new('RGBA',(C*4,C*3)); k=C*4; mask=Image.new('L',(k,k)); ImageDraw.Draw(mask).ellipse([k*.045]*2+[k*.955]*2,fill=255); mask=mask.resize((C,C),Image.LANCZOS).filter(ImageFilter.GaussianBlur(C*.012))
    for i in range(hero.SPIN):
        hero.turn(B,i); render(f'{tmp}/spin-{i:02d}.png'); im=Image.open(f'{tmp}/spin-{i:02d}.png').convert('RGB').resize((C,C),Image.LANCZOS); im.putalpha(mask); sheet.paste(im,(i%4*C,i//4*C))
    webp(sheet,'spin.webp',60); print('SPIN box, share of hero-l width:',json.dumps([round(v/W,5) for v in(cx-r,cy-r,2*r)]))
if 'explode' in do:
    import explode; W,H=px(1100),px(790); s,B,cam=explode.build(name,paint,W,H,S(44),VOX*1.4); tags=[]
    for i in range(explode.N):
        explode.pose(B,i/(explode.N-1)); tags.append(explode.anchors(B,cam)); render(f'{tmp}/ex-{i:02d}.png'); im=Image.open(f'{tmp}/ex-{i:02d}.png'); webp(im,f'apart-{i:02d}.webp',74)
    json.dump(tags,open(f'{tmp}/tags.json','w')); print('TAGS',json.dumps(tags))
print(f'done in {(time.time()-T0)/60:.0f} min -> {out}')
