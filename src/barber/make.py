#!/usr/bin/env python3
"""Turn the barber sample into a real shop's demo, or re-render its pictures. See README.md."""
import argparse, os, re, shutil, sys, time
HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(os.path.dirname(HERE)); SAMPLE=os.path.join(REPO,'mainfront','barber')
p=argparse.ArgumentParser(description=__doc__); a=p.add_argument
a('--name',help='shop name, as it should be cut into the clippers'); a('--out',required=True,help='site folder, e.g. mainfront/joes-barbershop. Made from the sample if it is new')
a('--kind',help='word after the name on the page, "" for none'); a('--owner'); a('--phone'); a('--address'); a('--city'); a('--map',help='what Google Maps should look up')
a('--visits',choices=['walk-ins','appointments']); a('--landline',action='store_true',help='the number cannot get texts'); a('--color',help='chair colour, e.g. "#0f4d3a"')
a('--draft',action='store_true',help='quick, small, grainy pictures to check the look'); a('--only',help='just these pictures, comma separated: hero-l hero-p mower switch seat guards tuft field cuts'); o=p.parse_args()
out=os.path.abspath(os.path.join(REPO,o.out)) if not os.path.isabs(o.out) else o.out
if not out.startswith(os.path.join(REPO,'mainfront')+os.sep): sys.exit('Keep --out inside mainfront/')
fresh=not os.path.exists(os.path.join(out,'index.html'))
if fresh:
    if not o.name: sys.exit('A new shop needs --name')
    shutil.copytree(SAMPLE,out,dirs_exist_ok=True)
f=os.path.join(out,'index.html'); s=open(f,encoding='utf-8').read()
def get(k): return re.search(r'^  %s:\s*"((?:[^"\\]|\\.)*)"'%k,s,re.M).group(1).replace('\\"','"')
def put(k,v):
    global s
    if v is None: return
    s,n=re.subn(r'^(  %s:\s*)"(?:[^"\\]|\\.)*"'%k,lambda m:m.group(1)+'"'+v.replace('\\','\\\\').replace('"','\\"')+'"',s,count=1,flags=re.M)
    if not n: sys.exit('Could not find the setting '+k)
kind=o.kind if o.kind is not None else ('' if o.name and re.search(r'barber|salon|cuts?\b|shop',o.name,re.I) else None)
for k,v in dict(name=o.name,kind=kind,owner=o.owner,phone=o.phone,address=o.address,city=o.city,visits=o.visits,accent=o.color,mapQuery=o.map or (', '.join(x for x in (o.name,o.address,o.city) if x) if o.address else None)).items(): put(k,v)
if o.landline: s=re.sub(r'^(  texts:\s*)true',r'\1false',s,flags=re.M)
# the accent and its two darker shades
c=[int(get('accent').lstrip('#')[i:i+2],16) for i in (0,2,4)]; sh=lambda k:'#%02x%02x%02x'%tuple(round(x*k) for x in c)
s=re.sub(r'--red:#\w+;--deep:#\w+;--dark:#\w+;','--red:%s;--deep:%s;--dark:%s;'%(sh(1),sh(.78),sh(.47)),s); s=re.sub(r'(name="theme-color" content=")[^"]*',lambda m:m.group(1)+sh(.78),s)
# the few things link previews read before any script runs
esc=lambda t:t.replace('&','&amp;').replace('"','&quot;').replace('<','&lt;'); full=(get('name')+' '+get('kind')).strip()
s=re.sub(r'<title>.*?</title>',lambda m:'<title>%s, %s</title>'%(esc(full),esc(get('city'))),s)
s=re.sub(r'(property="og:title" content=")[^"]*',lambda m:m.group(1)+esc(full),s)
s=re.sub(r'(property="og:image" content=")[^"]*',lambda m:m.group(1)+'https://mainfront.ca/%s/card.jpg'%os.path.relpath(out,os.path.join(REPO,'mainfront')).replace(os.sep,'/'),s)
tel='+1'+re.sub(r'\D','',get('phone'))[-10:]; s=re.sub(r'(href="(?:tel|sms):)\+\d+',lambda m:m.group(1)+tel,s)
for k,v in dict(full=full,city=get('city'),phone=get('phone'),address=get('address')).items(): s=re.sub(r'(data-t="%s"[^>]*>)[^<]*'%k,lambda m:m.group(1)+esc(v),s)
open(f,'w',encoding='utf-8').write(s)

named=o.name is not None; tinted=o.color is not None      # asked for by name or colour: always re-render, so a stopped run can just be run again
want=set(o.only.split(',')) if o.only else ({'hero-l','hero-p','mower'} if named or tinted else set())|({'switch','seat'} if tinted else set())
if not want: print('Settings updated. No pictures needed re-rendering.'); sys.exit()
sys.path.insert(0,HERE); import scenes, head; from PIL import Image; import numpy as np; from scipy.ndimage import uniform_filter1d
name,color=get('name'),get('accent'); d=o.draft; sc=.4 if d else 1.; sp=lambda n:max(16,n//5) if d else n; hi=.5 if d else 1.
def save(im,fn,q=80,size=None):
    if size: im=im.resize(size,Image.LANCZOS)
    im.save(os.path.join(out,fn),quality=q,method=6); print('  ',fn,os.path.getsize(os.path.join(out,fn))//1024,'KB',flush=True)
t0=time.time()
if 'hero-l' in want:
    im=Image.open(scenes.hero(name,color,False,sc,sp(48),hi)).convert('RGB').resize((2400,1350),Image.LANCZOS); save(im,'hero-l.webp',80); save(im,'hero-l-1600.webp',78,(1600,900))
    im.crop((190,240,2290,1342)).resize((1200,630),Image.LANCZOS).save(os.path.join(out,'card.jpg'),quality=84)
if 'hero-p' in want:
    im=Image.open(scenes.hero(name,color,True,sc,sp(48),hi)).convert('RGB').resize((1200,1800),Image.LANCZOS); save(im,'hero-p.webp',78); save(im,'hero-p-800.webp',76,(800,1200))
if 'mower' in want: save(Image.open(scenes.mower(name,color,sc,sp(96),hi)),'mower.webp',84,(1300,420))
if 'switch' in want:
    for ph in (False,True):
        for op in (True,False):
            im=Image.open(scenes.switch(op,color,samples=sp(28),scale=sc,phone=ph)).convert('RGB'); im=im.resize((1000,820) if ph else (1800,900),Image.LANCZOS)
            # the bottom melts into a plain brushed plate that the hours sit on
            A=np.asarray(im,np.float32); L=A.mean(-1,keepdims=True); A=np.where(np.ptp(A,-1,keepdims=True)<40,A*(1+.24*np.clip((L-40)/60,0,1)),A); base=A[-60:].mean((0,1)); r=np.random.default_rng(2); w,h=im.size
            n=np.cumsum(r.normal(size=(1400,w)),1); n-=uniform_filter1d(n,121,axis=1); n=n/n.std()*3.2+r.normal(size=(1400,1))*2.2
            pl=base+n[...,None]; k=np.clip((np.arange(h)-h*.80)/(h*.18),0,1)[:,None,None]; A=A*(1-k)+pl[:h]*k; save(Image.fromarray(np.clip(A,0,255).astype(np.uint8)),'switch-%s-%s.webp'%('open' if op else 'closed','p' if ph else 'l'),80)
        if not ph: save(Image.fromarray(np.clip(pl[h:h+500,:1400],0,255).astype(np.uint8)),'plate.webp',62)
if 'seat' in want:
    im=Image.open(scenes.bare(color,samples=sp(48),scale=sc)).convert('RGB'); save(im,'seat.webp',72,(1600,800))
if 'guards' in want:
    S=Image.new('RGBA',(2000,220),(0,0,0,0))
    for i in range(10): S.paste(Image.open(scenes.guard(i,samples=sp(40)) if i<9 else scenes.shears(samples=sp(40))).resize((200,220),Image.LANCZOS),(i*200,0))
    save(S,'guards.webp',86)
    c=Image.open(scenes.guard(2,samples=sp(64))); R=Image.new('RGBA',(330,330),color); R.alpha_composite(c.convert('RGBA'),(17,16)); R.convert('RGB').resize((180,180),Image.LANCZOS).save(os.path.join(out,'icon.png'))
if 'tuft' in want: save(Image.open(scenes.tuft(samples=sp(48))),'tuft.webp',74)
if 'field' in want:
    for l in (True,False): save(Image.open(scenes.field(l,1600 if not d else 640,900 if not d else 360,sp(28))).convert('RGB'),'long.webp' if l else 'short.webp',66,(1600,900))
if 'cuts' in want:
    save(head.finish(Image.open(head.shoulders(os.path.join(scenes.TMP,'cape.png'),samples=sp(36)))),'cape.webp',78)
    for x,y in head.cuts(): save(head.finish(Image.open(head.cut(x,y,os.path.join(scenes.TMP,'cut.png')))),'cut-%s-%s.webp'%(x,y),78)
print('Done in %d minutes. Open %s and check it before you send it.'%((time.time()-t0)/60,os.path.relpath(f,REPO)))
