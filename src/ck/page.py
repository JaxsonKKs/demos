G,R,C,Y,K='#0b3a28','#cf2413','#f6ecd2','#f5b22b','#141615'
SP=[('rad',23.6,60.5,6,17),('boost pipe',41.4,52.6,6.8,8),('engine',53.4,62.5,8.6,8.6),('air intake',60.6,46.4,9.4,7),('front tires',53.5,80,12.4,8),('air cleaner',77.6,54.4,5.6,15),('wipers',65,32,11,9),('mirror',87.6,26.4,3.6,11),('exhaust',51.6,12.4,2,12.4),('roof lights',68,13.6,11,6.4),('door',90,51,8.4,15),('steering',28,81,7.4,6.6)]
btn=''.join(f'<button type="button" class="sp" aria-pressed="false" data-n="{n}" style="left:{x-a:.1f}%;top:{y-b:.1f}%;width:{2*a:.1f}%;height:{2*b:.1f}%"><i></i><svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path d="M60 4C24 -3 3 22 3 51C4 83 30 99 57 96C86 92 100 70 97 43C94 17 68 0 36 9"/></svg><b>{n[0].upper()+n[1:]}</b></button>' for n,x,y,a,b in SP)
chips=lambda name,items,t='checkbox':''.join(f'<label><input type="{t}" name="{name}" value="{v}"><span>{l}</span></label>' for l,v in items)
gm='https://www.google.com/maps/dir/?api=1&amp;destination=C%26K%20Truck%20and%20Trailer%20Repair%2C%209267%20Penn%20Rd%2C%20Prince%20George%2C%20BC&amp;destination_place_id=ChIJCcnJbt6fiFMRx9qrQo2grOs'
tag='<figcaption>Stand-in photo. Yours goes here.</figcaption>'
D0=open('/home/claude/work/tr/doors.txt').read().split();x0,y0,x1,y1=[float(v)*100 for v in D0]
hx0,hx1=(150+x0)/4,(150+x1)/4;hy0,hy1=(50+y0)/2,(50+y1)/2
html=f'''<!DOCTYPE html>
<html lang="en-CA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex">
<title>C&amp;K Truck and Trailer Repair | Prince George, BC</title>
<meta name="description" content="Truck and trailer repair at 9267 Penn Road, Prince George. Open 7 am, Monday to Friday. Call 250-617-9706.">
<meta name="theme-color" content="{Y}">
<meta property="og:title" content="C&amp;K Truck and Trailer Repair">
<meta property="og:description" content="9267 Penn Road, Prince George. Doors open at 7.">
<meta property="og:image" content="https://mainfront.ca/ck/card.jpg">
<meta property="og:url" content="https://mainfront.ca/ck/">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%230b3a28'/%3E%3Ctext x='16' y='22' font-size='15' font-weight='900' font-family='serif' text-anchor='middle' fill='%23f5b22b'%3ECK%3C/text%3E%3C/svg%3E">
<link rel="preload" href="bevan.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="i/frame.webp" as="image"><link rel="preload" href="i/door-l.webp" as="image"><link rel="preload" href="i/door-r.webp" as="image">
<style>
/* The back doors of a trailer, with the shop's name on them. Scroll and they open. */
@font-face{{font-family:Bevan;src:url(bevan.woff2) format("woff2");font-display:swap}}
@font-face{{font-family:Barlow;src:url(barlow500.woff2) format("woff2");font-weight:500;font-display:swap}}
@font-face{{font-family:Barlow;src:url(barlow700.woff2) format("woff2");font-weight:700;font-display:swap}}
@font-face{{font-family:Marker;src:url(marker.woff2) format("woff2");font-display:swap}}
:root{{--g:{G};--r:{R};--c:{C};--y:{Y};--k:{K};--pad:clamp(1.25rem,5vw,5rem);--tape:repeating-linear-gradient(90deg,{R} 0 3.4rem,#fff 3.4rem 5.4rem);--bar:0px}}
*{{box-sizing:border-box}}
html{{-webkit-text-size-adjust:100%;background:var(--k)}}
body{{margin:0;background:var(--c);color:var(--k);font:500 1.15rem/1.5 Barlow,Arial,sans-serif}}
h1,h2,p,ul,figure,fieldset,legend{{margin:0;padding:0;border:0}}
h1,h2{{font:400 1em/1.03 Bevan,Georgia,serif;text-wrap:balance}}
h2{{font-size:clamp(2.1rem,5vw,4.3rem)}}
a{{color:inherit}} img{{display:block}}
button{{font:inherit;color:inherit;-webkit-tap-highlight-color:transparent}}
:focus-visible{{outline:4px solid #7fb4ff;outline-offset:3px}}
.sr{{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}}
.call{{display:inline-block;background:var(--r);color:#fff;text-decoration:none;font:400 clamp(1.45rem,2.4vw,2rem)/1 Bevan,Georgia,serif;padding:1.05rem 1.5rem 1.15rem;white-space:nowrap}}
.call:hover{{background:#a91a0c}}
/* ---- doors ---- */
.yard{{position:relative;height:290svh;background:var(--k)}}
.stage{{position:sticky;top:0;height:100svh;overflow:hidden;background:var(--k)}}
.photo{{position:absolute;inset:0;overflow-x:auto;overflow-y:hidden;scrollbar-width:none;overscroll-behavior-x:contain}}
.photo::-webkit-scrollbar{{display:none}}
.pan{{position:absolute;top:50%;left:0;width:max(100%,150svh);aspect-ratio:3/2;transform:translateY(-50%)}}
.pan img{{width:100%;height:100%;object-fit:cover}}
.shade{{position:absolute;inset:0;pointer-events:none;background:linear-gradient(0deg,rgba(8,16,12,.92),rgba(8,16,12,.55) 22%,rgba(8,16,12,0) 46%)}}
.dark{{position:absolute;inset:0;background:#060908;pointer-events:none}}
.say{{position:absolute;left:var(--pad);right:var(--pad);bottom:calc(var(--bar) + clamp(1.3rem,4vh,2.8rem));color:#fff;display:flex;flex-wrap:wrap;gap:1rem 2.5rem;align-items:end;justify-content:space-between;pointer-events:none}}
.say h2{{font-size:clamp(2rem,4.6vw,4rem)}}
.say p{{margin-top:.45rem;font-size:1.2rem;min-height:1.6em}}
.say a{{pointer-events:auto}}
.sp{{position:absolute;padding:0;border:0;background:none;cursor:pointer}}
.sp i{{position:absolute;left:50%;top:50%;width:1.5rem;height:1.5rem;margin:-.75rem;border-radius:50%;border:3px solid #fff;background:rgba(255,210,40,.9);box-shadow:0 1px 6px rgba(0,0,0,.6)}}
.sp svg{{position:absolute;inset:0;width:100%;height:100%;overflow:visible}}
.sp path{{fill:none;stroke:#ffdf2e;stroke-width:7;stroke-linecap:round;vector-effect:non-scaling-stroke;stroke-dasharray:2600;stroke-dashoffset:2600;opacity:0;transition:stroke-dashoffset .4s ease-out}}
.sp b{{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%) rotate(-5deg);font:400 clamp(1.5rem,2.4vw,2.3rem)/1 Marker,cursive;color:#ffdf2e;white-space:nowrap;opacity:0;text-shadow:0 2px 6px rgba(0,0,0,.75),0 0 2px #000}}
.sp:hover i{{background:#fff}}
.sp[aria-pressed=true] path{{stroke-dashoffset:0;opacity:1}} .sp[aria-pressed=true] b{{opacity:1}} .sp[aria-pressed=true] i{{opacity:0}}
.rig{{--w:min(138vw,84svh);position:absolute;left:50%;top:calc((100svh - var(--bar))*.485);width:var(--w);aspect-ratio:2000/2300;margin-left:calc(var(--w)/-2);margin-top:calc(var(--w)*-.575);transform-origin:50% {(y0+y1)/2:.3f}%;will-change:transform;cursor:pointer}}
.wall{{position:absolute;left:-150%;top:-50%;width:400%;height:200%;background:radial-gradient(50% 42% at 50% 52%,#ffc94f,var(--y) 70%);clip-path:polygon(evenodd,0 0,100% 0,100% 100%,0 100%,0 0,{hx0-.05:.3f}% {hy0-.05:.3f}%,{hx1+.05:.3f}% {hy0-.05:.3f}%,{hx1+.05:.3f}% {hy1+.05:.3f}%,{hx0-.05:.3f}% {hy1+.05:.3f}%,{hx0-.05:.3f}% {hy0-.05:.3f}%)}}
.big{{position:absolute;top:51%;font:400 min(calc(var(--w)*.34),calc((50vw - var(--w)*.36)/3.25))/.8 Bevan,Georgia,serif;color:var(--g);transform:translateY(-50%);white-space:nowrap}}
.big.l{{right:59.6%}} .big.r{{left:59.6%}}
.rig>img{{position:absolute;inset:0;width:100%;height:100%}}
.jamb{{position:absolute;left:{x0:.3f}%;top:{y0:.3f}%;width:{x1-x0:.3f}%;height:{y1-y0:.3f}%;box-shadow:inset 0 0 calc(var(--w)*.05) calc(var(--w)*.012) #000}}
.door{{position:absolute;top:{y0:.3f}%;height:{y1-y0:.3f}%;width:{(x1-x0)/2:.3f}%;transform-style:preserve-3d}}
.door.l{{left:{x0:.3f}%;transform-origin:0 50%}} .door.r{{left:{(x0+x1)/2:.3f}%;transform-origin:100% 50%}}
.door img,.door span{{position:absolute;inset:0;width:100%;height:100%;backface-visibility:hidden;-webkit-backface-visibility:hidden}}
.door span{{transform:rotateY(180deg);background:linear-gradient(90deg,#8f8a7c,#c9c2ae 8%,#bdb6a3 60%,#8d8778)}}
.side{{position:absolute;z-index:2;bottom:clamp(1.4rem,5vh,3.4rem);font-weight:700;font-size:1.3rem;line-height:1.3}}
.side.a{{left:var(--pad)}} .side.b{{right:var(--pad)}}
.open-it{{position:absolute;z-index:2;left:50%;bottom:calc(var(--bar) + .9rem);transform:translateX(-50%);border:0;background:none;font-weight:700;font-size:1.15rem;cursor:pointer;padding:.5rem 1rem;white-space:nowrap}}
.open-it svg{{display:block;width:1.5rem;margin:.1rem auto 0;animation:nod 1.8s ease-in-out infinite}}
@keyframes nod{{50%{{transform:translateY(.35rem)}}}}
/* ---- list ---- */
.list{{background:var(--g);color:#fff;padding:clamp(3rem,7vw,5.5rem) var(--pad)}}
.list .g{{display:grid;grid-template-columns:1fr 1fr;gap:2.4rem clamp(2rem,7vw,7rem)}}
.list legend{{font-weight:700;font-size:1.3rem;margin-bottom:.7rem}}
.list fieldset+fieldset{{margin-top:1.7rem}}
.ch{{display:flex;flex-wrap:wrap;gap:.55rem}} .ch label{{position:relative}}
.ch input{{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:pointer}}
.ch span{{display:block;border:2px solid #fff;padding:.6rem 1rem;font-weight:700;line-height:1.25}}
.ch input:checked+span{{background:#ffdf2e;border-color:#ffdf2e;color:var(--k)}} .ch input:focus-visible+span{{outline:4px solid #7fb4ff;outline-offset:2px}}
.pad{{font:400 clamp(1.7rem,3vw,2.5rem)/1.32 Marker,cursive;color:#ffdf2e;min-height:7.2em;border-bottom:3px solid rgba(255,255,255,.35);padding-bottom:1rem;margin:0;list-style:none;transform:rotate(-1.2deg)}}
.pad .none{{font:500 1.25rem/1.5 Barlow,Arial,sans-serif;color:#cfe0d6;transform:rotate(1.2deg)}}
.list .call{{margin-top:1.8rem}}
.tape{{height:1.1rem;background:var(--tape)}}
/* ---- photos ---- */
figure{{position:relative;overflow:hidden}} figure img{{width:100%;height:100%;object-fit:cover}}
figcaption{{position:absolute;right:0;bottom:0;background:rgba(10,12,11,.78);color:#fff;font-size:.9rem;line-height:1.2;padding:.45rem .7rem}}
.in{{background:var(--y);padding:clamp(3.5rem,8vw,7rem) 0 0}}
.in h2{{white-space:nowrap;font-size:clamp(3.6rem,13.6vw,15rem);line-height:.86;color:var(--g);padding-inline:var(--pad);margin-bottom:-.13em;position:relative;z-index:1}}
.in .g{{display:grid;grid-template-columns:2.15fr 1fr;gap:clamp(.6rem,1.4vw,1.3rem);height:clamp(24rem,52vw,50rem)}}
.in .g figure:last-child{{margin-top:calc(clamp(24rem,52vw,50rem)*-.16)}}
.hrs{{display:grid;grid-template-columns:minmax(0,.82fr) 1fr;background:var(--g);color:#fff}}
.hrs figure{{min-height:44rem}}
.hrs .t{{padding:clamp(3rem,7vw,6.5rem) var(--pad);align-self:center}}
.hrs em{{font-style:normal;color:var(--y)}}
.hrs p{{margin-top:1rem;font-size:1.3rem;max-width:30rem}}
.days{{list-style:none;margin-top:2rem;max-width:34rem}}
.days li{{display:flex;justify-content:space-between;gap:1rem;padding:.72rem 1rem;border-top:1px solid rgba(255,255,255,.28);font-size:1.25rem}}
.days b{{font:400 1.35rem/1.35 Bevan,Georgia,serif}}
.days .shut{{color:#a9c4b7}} .days .on{{background:var(--c);color:var(--k);border-color:var(--c)}}
.way{{position:relative;min-height:min(54rem,112svh);display:grid;align-items:end;overflow:hidden;background:#38543c}}
.way>img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 100%}}
.way a.s{{position:relative;display:block;width:min(41rem,100%);margin:4rem 0 -1px var(--pad)}}
.way a.s img{{width:100%;height:auto}}
.way .d{{position:absolute;right:var(--pad);bottom:clamp(2rem,6vw,5rem);text-align:right;color:#fff;font-weight:700;font-size:1.35rem;line-height:1.35;text-shadow:0 1px 10px rgba(0,0,0,.6)}}
.way .d .call{{margin-top:1rem;text-shadow:none}}
.way .cap{{position:absolute;right:0;top:0;background:rgba(10,12,11,.78);color:#fff;font-size:.9rem;padding:.45rem .7rem;line-height:1.2}}
footer{{background:var(--k);color:#fff}}
footer .f{{padding:2.4rem var(--pad) 2.8rem;display:flex;flex-wrap:wrap;gap:1rem 2.5rem;justify-content:space-between;align-items:center}}
footer .f>a{{font:400 clamp(1.8rem,4vw,2.6rem)/1 Bevan,Georgia,serif;text-decoration:none}}
.bar,.sw{{display:none}}
@media(max-width:820px){{
 :root{{--bar:calc(3.9rem + env(safe-area-inset-bottom))}}
 body{{padding-bottom:var(--bar)}}
 .yard{{height:270svh}}
 .rig{{--w:min(142vw,calc((100svh - var(--bar) - 7.2rem)/1.05));top:calc((100svh - var(--bar))*.44)}}
 .big{{display:none}}
 .side.a{{left:0;right:0;text-align:center;bottom:calc(var(--bar) + 4rem);font-size:1.1rem;line-height:1.25}} .side.b{{display:none}}
 .pan{{width:max(100%,125svh);top:0;transform:none}} .say{{gap:.6rem}} .say h2{{font-size:9vw}} .say .call{{display:none}}
 .list .g{{grid-template-columns:1fr}} .list .g>div:last-child{{order:-1}}
 .in .g{{grid-template-columns:1fr;height:auto}} .in .g figure:first-child{{height:78vw}} .in .g figure:last-child{{height:108vw;margin:0 0 0 22vw}}
 .hrs{{grid-template-columns:1fr}} .hrs figure{{min-height:0;height:112vw}}
 .way{{min-height:0;padding-top:34vw}} .way a.s{{width:86vw;margin:0 auto -1px;max-height:78vw;overflow:hidden}} .way .d{{position:relative;right:auto;bottom:auto;text-align:left;background:var(--g);padding:1.8rem var(--pad) 2rem;text-shadow:none}}
 .sw{{display:inline}}
 .bar{{position:fixed;z-index:9;inset:auto 0 0;display:grid;grid-template-columns:1.25fr 1fr;height:var(--bar);padding-bottom:env(safe-area-inset-bottom);background:var(--g)}}
 .bar a{{display:grid;place-items:center;text-decoration:none;font:400 1.3rem/1 Bevan,Georgia,serif;color:#fff}} .bar a:first-child{{background:var(--r)}}
}}
@media(prefers-reduced-motion:reduce){{.open-it svg{{animation:none}}.sp path{{transition:none}}}}
</style>
</head>
<body>
<main>
<h1 class="sr">C&amp;K Truck and Trailer Repair, Prince George</h1>
<section class="yard" id="yard">
  <div class="stage" id="stage">
    <div class="photo" id="photo" tabindex="-1"><div class="pan" id="pan"><img src="i/truck.webp" srcset="i/truck-m.webp 1500w, i/truck.webp 2600w" sizes="max(100vw,150svh)" alt="A green highway tractor with its hood tipped open and the engine showing"><div id="spots">{btn}</div></div></div>
    <div class="shade"></div>
    <div class="say" id="say"><div><h2>Tap what’s wrong with it.</h2><p id="live" aria-live="polite">Then call and read us the list.<span class="sw"> Swipe the photo to see more.</span></p></div><a class="call" href="tel:+12506179706">250-617-9706</a></div>
    <div class="dark" id="dark"></div>
    <div class="rig" id="rig">
      <div class="wall"><span class="big l" aria-hidden="true">Open</span><span class="big r" aria-hidden="true">at 7.</span></div>
      <div class="jamb"></div>
      <img src="i/frame.webp" alt="" width="1500" height="1725">
      <div class="door l" id="dl"><img src="i/door-l.webp" alt=""><span></span></div>
      <div class="door r" id="dr"><img src="i/door-r.webp" alt=""><span></span></div>
    </div>
    <div class="side a" data-out><span id="st">Open 7 am, Monday to Friday</span><br>9267 Penn Road, Prince George</div>
    <div class="side b" data-out><a class="call" href="tel:+12506179706">250-617-9706</a></div>
    <button class="open-it" id="openit" type="button" data-out>Open it up<svg viewBox="0 0 24 14" aria-hidden="true"><path d="M2 2l10 9L22 2" fill="none" stroke="currentColor" stroke-width="4"/></svg></button>
  </div>
</section>

<section class="list" id="list">
  <div class="g">
    <div>
      <fieldset><legend>Is it the trailer?</legend><div class="ch">{chips('tr',[('Lights','trailer lights'),('Brakes','trailer brakes'),('Tires','trailer tires'),('Doors','trailer doors'),('Landing gear','landing gear'),('Air lines','air lines'),('Body or roof','trailer body')])}</div></fieldset>
      <fieldset><legend>Can it move?</legend><div class="ch">{chips('mv',[('Still drives','still drives'),('Not moving','not moving')],'radio')}</div></fieldset>
      <fieldset><legend>Loaded?</legend><div class="ch">{chips('ld',[('Loaded','loaded'),('Empty','empty')],'radio')}</div></fieldset>
    </div>
    <div>
      <ul class="pad" id="pad" aria-live="polite"><li class="none">Nothing on the list yet. Tap the truck, or pick from here.</li></ul>
      <a class="call" href="tel:+12506179706">Call 250-617-9706</a>
    </div>
  </div>
</section>
<div class="tape"></div>

<section class="in">
  <h2>Bring it in.</h2>
  <div class="g"><figure><img src="i/bay.webp" alt="A red highway tractor parked inside a bright shop" loading="lazy">{tag}</figure><figure><img src="i/yellow.webp" alt="A yellow tractor with its door open and exhaust coming off the stack" loading="lazy">{tag}</figure></div>
</section>

<section class="hrs" id="hours">
  <figure><img src="i/white.webp" alt="A white highway tractor nosed into a shop bay" loading="lazy">{tag}</figure>
  <div class="t">
    <h2>Doors open at <em>7&nbsp;am.</em></h2>
    <p>Get in before the day gets going.</p>
    <ul class="days" id="days"><li><b>Monday</b>7 to 4:30</li><li><b>Tuesday</b>7 to 4:30</li><li><b>Wednesday</b>7 to 4:30</li><li><b>Thursday</b>7 to 4:30</li><li><b>Friday</b>7 to 4:30</li><li class="shut"><b>Saturday</b>Closed</li><li class="shut"><b>Sunday</b>Closed</li></ul>
  </div>
</section>

<section class="way">
  <img src="i/road.webp" alt="" loading="lazy"><span class="cap">Stand-in photo</span>
  <a class="s" href="{gm}" target="_blank" rel="noopener" aria-label="Directions to 9267 Penn Road"><img src="i/sign.webp" alt="Green road sign: Penn Road, C&amp;K Truck and Trailer Repair, 9267" width="1140" height="1300" loading="lazy"></a>
  <div class="d">9267 Penn Road<br>Prince George, BC V2N 5T6<br><a class="call" href="{gm}" target="_blank" rel="noopener">Get directions</a></div>
</section>
</main>
<footer><div class="tape"></div><div class="f"><a href="tel:+12506179706">250-617-9706</a><span>C&amp;K Truck and Trailer Repair Ltd.</span><span>Sample site by <a href="https://mainfront.ca">Mainfront</a></span></div></footer>
<nav class="bar" aria-label="Contact"><a href="tel:+12506179706">Call</a><a href="{gm}" target="_blank" rel="noopener">Directions</a></nav>
<script>
(function(){{
  var $=function(i){{return document.getElementById(i)}},qa=function(s){{return [].slice.call(document.querySelectorAll(s))}};
  /* ---- doors ---- */
  var yard=$('yard'),stage=$('stage'),rig=$('rig'),dl=$('dl'),dr=$('dr'),dark=$('dark'),say=$('say'),photo=$('photo'),pan=$('pan'),spots=$('spots'),outs=qa('[data-out]'),
      calm=matchMedia('(prefers-reduced-motion:reduce)').matches,peek=0,last=-1,cx=.5,cy={(y0+y1)/200:.5f},ow={(x1-x0)/100:.5f},oh={(y1-y0)/100:.5f};
  function cl(v){{return v<0?0:v>1?1:v}} function io(v){{v=cl(v);return v*v*(3-2*v)}}
  function draw(){{
    var H=stage.offsetHeight,W=stage.offsetWidth,t=cl(-yard.getBoundingClientRect().top/(yard.offsetHeight-H));
    if(calm)t=t>.3?1:0;
    var key=t+peek*2+W+H*.001;if(key===last)return;last=key;
    var a=Math.max(io(t/.46)*118,peek),z=io((t-.16)/.46),rw=rig.offsetWidth,rh=rig.offsetHeight,
        s=1+(Math.max(W/(rw*ow),H/(rh*oh))*1.03-1)*z,dy=(H/2-(rig.offsetTop+rh*cy))*z,done=t>=.64;
    rig.style.transform='translateY('+dy.toFixed(2)+'px) scale('+s.toFixed(4)+')';
    var P='perspective('+(rw*1.9).toFixed(0)+'px) rotateY(',sh=1-.45*Math.sin(Math.min(a,90)*Math.PI/180);
    dl.style.transform=P+(-a).toFixed(2)+'deg)';dr.style.transform=P+a.toFixed(2)+'deg)';
    dl.firstElementChild.style.filter=dr.firstElementChild.style.filter=a>.5&&a<92?'brightness('+sh.toFixed(3)+')':'';
    dark.style.opacity=(1-io((t-.02)/.36))*.86;
    outs.forEach(function(o){{o.style.opacity=1-cl(t/.1);o.style.visibility=t>.1?'hidden':'visible'}});
    rig.style.visibility=done?'hidden':'visible';
    say.style.opacity=spots.style.opacity=cl((t-.58)/.08);spots.style.visibility=say.style.visibility=t>.58?'visible':'hidden';
  }}
  function centre(){{photo.scrollLeft=(pan.offsetWidth-photo.offsetWidth)*.47}}
  addEventListener('scroll',function(){{requestAnimationFrame(draw)}},{{passive:true}});addEventListener('resize',function(){{last=-1;draw();centre()}});
  function go(){{scrollTo({{top:yard.offsetTop+(yard.offsetHeight-stage.offsetHeight)*.72,behavior:calm?'auto':'smooth'}})}}
  rig.addEventListener('click',go);$('openit').addEventListener('click',go);
  draw();centre();addEventListener('load',centre);
  /* the doors shift a little once, so people know they open */
  if(!calm)setTimeout(function(){{var b=performance.now();(function f(n){{var q=(n-b)/1500;if(q>=1||scrollY>40){{peek=0;last=-1;draw();return}}peek=Math.sin(q*Math.PI)*15;draw();requestAnimationFrame(f)}})(b)}},900);
  /* ---- the list ---- */
  var sp=qa('.sp');
  function list(){{
    var n=sp.filter(function(b){{return b.getAttribute('aria-pressed')==='true'}}).map(function(b){{return b.dataset.n}}).concat(qa('.ch input[type=checkbox]:checked').map(function(i){{return i.value}})),
        q=qa('.ch input[type=radio]:checked').map(function(i){{return i.value}}),all=n.concat(q.length?[q.join(', ')]:[]),p=$('pad');
    p.textContent='';
    if(!all.length){{var e=document.createElement('li');e.className='none';e.textContent='Nothing on the list yet. Tap the truck, or pick from here.';p.appendChild(e)}}
    all.forEach(function(x){{var e=document.createElement('li');e.textContent=x.charAt(0).toUpperCase()+x.slice(1);p.appendChild(e)}});
    $('live').textContent=n.length?'On your list: '+n.join(', ')+'.':'Then call and read us the list.';
  }}
  sp.forEach(function(b){{b.addEventListener('click',function(){{b.setAttribute('aria-pressed',b.getAttribute('aria-pressed')!=='true');list()}})}});
  document.querySelector('.list').addEventListener('change',list);
  /* Open or closed. Prince George is UTC-7 all year since BC stopped changing its clocks in 2026. */
  function st(){{
    var d=new Date((+new URLSearchParams(location.search).get('t')||Date.now())-7*36e5),w=d.getUTCDay(),h=d.getUTCHours()+d.getUTCMinutes()/60,m=(d.getUTCMonth()+1)*100+d.getUTCDate(),wk=w>0&&w<6,t;
    if(m===1225||m===1226||m===101)t='Holiday hours. Call first';
    else if(wk&&h>=7&&h<16.5)t='Open now until 4:30 pm';
    else if(wk&&h<7)t='Opens today at 7 am';
    else t='Closed now. Opens '+(w>=5?'Monday':'tomorrow')+' at 7 am';
    $('st').textContent=t;
    [].forEach.call($('days').children,function(l,i){{l.classList.toggle('on',(i+1)%7===w)}});
  }}
  st();setInterval(st,3e4);
}})();
</script>
<script src="https://jaxsonkks.github.io/demos/track.js" defer></script>
</body>
</html>'''
open('/home/claude/demos/mainfront/ck/index.html','w').write(html)
