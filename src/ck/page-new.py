G,R,C,Y,K='#0b3a28','#cf2413','#f6ecd2','#f5b22b','#141615'
SP=[('rad',23.6,60.5,6,17),('boost pipe',41.4,52.6,6.8,8),('engine',53.4,62.5,8.6,8.6),('air intake',60.6,46.4,9.4,7),('front tires',53.5,80,12.4,8),('air cleaner',77.6,54.4,5.6,15),('wipers',65,32,11,9),('mirror',87.6,26.4,3.6,11),('exhaust',51.6,12.4,2,12.4),('roof lights',68,13.6,11,6.4),('door',90,51,8.4,15),('steering',28,81,7.4,6.6)]
btn=''.join(f'<button type="button" class="sp" aria-pressed="false" data-n="{n}" style="left:{x-a:.1f}%;top:{y-b:.1f}%;width:{2*a:.1f}%;height:{2*b:.1f}%"><i></i><svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path d="M60 4C24 -3 3 22 3 51C4 83 30 99 57 96C86 92 100 70 97 43C94 17 68 0 36 9"/></svg><b>{n[0].upper()+n[1:]}</b></button>' for n,x,y,a,b in SP)
def spots(L):return ''.join(f'<button type="button" class="sp" aria-pressed="false" data-t="1" data-n="{n}" style="left:{x-a:.1f}%;top:{y-b:.1f}%;width:{2*a:.1f}%;height:{2*b:.1f}%"><i></i><svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path d="M60 4C24 -3 3 22 3 51C4 83 30 99 57 96C86 92 100 70 97 43C94 17 68 0 36 9"/></svg><b>{n[0].upper()+n[1:]}</b></button>' for n,x,y,a,b in L)
NOSE=[('roof',66,24.2,13.5,3.6),('side panel',45,50,6,17),('air lines',72.9,63.6,3.4,4.6),('landing gear',58,76.8,9.4,8.6),('light cord',29.2,63.6,3,6)]
SIDE=[('tires',16.4,77.2,11.4,17),('brakes',49.5,77,6.6,9.8),('mud flap',35.3,79,3.2,9),('marker light',33.7,52,2.6,2.6),('suspension',66.4,69,4.4,9)]
def mob(L,x0,y0,x1,y1):return [(n,(x-x0)/(x1-x0)*100,(y-y0)/(y1-y0)*100,a/(x1-x0)*100,b/(y1-y0)*100) for n,x,y,a,b in L if x0+a*.6<x<x1-a*.6]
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
<link rel="preload" href="i/frame.webp" as="image" media="(min-width:821px)"><link rel="preload" href="i/frame-m.webp" as="image" media="(max-width:820px)"><link rel="preload" href="i/wall.webp" as="image"><link rel="preload" href="i/door-l.webp" as="image"><link rel="preload" href="i/door-r.webp" as="image">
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
.wall{{position:absolute;left:-150%;top:-50%;width:400%;height:200%}}
.wall img{{width:100%;height:100%}}
/* everything that moves is its own layer and only ever changes transform or opacity, so nothing is repainted while the doors swing */
.wall img,.big,.rig>picture img,.door,.side,.open-it{{will-change:transform}} .dark,.say,#spots,.door i{{will-change:opacity}}
.big{{position:absolute;top:51%;font:400 min(calc(var(--w)*.34),calc((50vw - var(--w)*.36)/3.25))/.8 Bevan,Georgia,serif;color:var(--g);transform:translateY(-50%);white-space:nowrap}}
.big.l{{right:59.6%}} .big.r{{left:59.6%}}
.gl .rig>*,.gl .rig img,.gl .dark{{visibility:hidden!important}}
#skin{{position:absolute;inset:0;width:100%;height:100%;cursor:pointer;display:none}} .gl #skin{{display:block}}
.rig>picture img{{position:absolute;inset:0;width:100%;height:100%}}
.door{{position:absolute;top:{y0:.3f}%;height:{y1-y0:.3f}%;width:{(x1-x0)/2:.3f}%;transform-style:preserve-3d}}
.door.l{{left:{x0:.3f}%;transform-origin:0 50%}} .door.r{{left:{(x0+x1)/2:.3f}%;transform-origin:100% 50%}}
.door img,.door span,.door i{{position:absolute;inset:0;width:100%;height:100%;backface-visibility:hidden;-webkit-backface-visibility:hidden}}
.door i{{background:#000;opacity:0}}
.door span{{transform:rotateY(180deg);background:linear-gradient(90deg,#8f8a7c,#c9c2ae 8%,#bdb6a3 60%,#8d8778)}}
.side{{position:absolute;z-index:2;bottom:clamp(1.4rem,5vh,3.4rem);font-weight:700;font-size:1.3rem;line-height:1.3}}
.side.a{{left:var(--pad)}} .side.b{{right:var(--pad)}}
.open-it{{position:absolute;z-index:2;left:50%;bottom:calc(var(--bar) + .9rem);transform:translateX(-50%);border:0;background:none;font-weight:700;font-size:1.15rem;cursor:pointer;padding:.5rem 1rem;white-space:nowrap}}
.open-it svg{{display:block;width:1.5rem;margin:.1rem auto 0;animation:nod 1.8s ease-in-out infinite}}
@keyframes nod{{50%{{transform:translateY(.35rem)}}}}
body{{background:var(--k)}} .hrs picture,.way picture{{display:contents}}
/* ---- the trailer: walk back along it, tapping as you go ---- */
.nose{{position:relative;overflow:hidden;background:#5d7276}}
.nose .ph,.flank .ph{{position:relative;width:100%;aspect-ratio:3/2}} .nose .ph>img,.flank .ph>img{{width:100%;height:100%}}
.nose .sp i,.flank .sp i{{background:#ffd228}}
.nose .mo,.flank .mo{{display:none}}
.nose .sp path{{stroke:#e0220f}} .nose .sp b{{color:#d81c09;top:-.75em;text-shadow:0 0 5px #fff,0 0 5px #fff,0 0 2px #fff}} .flank .sp b{{text-shadow:0 0 6px #000,0 0 6px #000,0 0 3px #000}}
.nose h2{{position:absolute;z-index:2;left:var(--pad);right:var(--pad);top:clamp(1.6rem,4vw,4rem);color:#fff;font-size:clamp(3rem,9.6vw,11rem);line-height:.9;pointer-events:none;text-shadow:0 2px 24px rgba(20,40,44,.35)}}
.nose p{{position:absolute;z-index:2;right:var(--pad);bottom:clamp(1.4rem,3.4vw,3.2rem);font-weight:700;font-size:clamp(1.15rem,1.7vw,1.6rem);line-height:1.3;background:var(--y);padding:.7rem 1.1rem .8rem}}
/* the white side of a real trailer is where the list gets written */
.flank{{position:relative;background:#e8edf0;color:var(--g);overflow:hidden}}
.flank .ph{{margin-top:clamp(-9rem,-7vw,-2rem)}}
.flank .wr{{position:absolute;z-index:3;left:var(--pad);right:var(--pad);top:clamp(2rem,3.6vw,4rem);display:grid;grid-template-columns:1.12fr 1fr;gap:clamp(1.5rem,5vw,6rem);pointer-events:none}} .flank .wr>*{{pointer-events:auto}}
.flank h2{{font-size:clamp(2.6rem,5.6vw,6.4rem);line-height:.92;mix-blend-mode:multiply}}
.pad{{font:400 clamp(1.45rem,2.15vw,2.5rem)/1.24 Marker,cursive;color:#c01c0c;list-style:none;margin:clamp(.6rem,1.2vw,1.3rem) 0 0;transform:rotate(-1.4deg);transform-origin:0 0;mix-blend-mode:multiply}}
.pad .none{{color:#42604f}}
.ask{{display:flex;flex-direction:column;gap:clamp(.7rem,1.1vw,1.2rem);align-items:flex-start}}
.flank fieldset{{display:flex;flex-wrap:wrap;gap:.5rem .55rem;align-items:center}} .flank legend{{float:left;font-weight:700;font-size:1.2rem;width:7.6rem;white-space:nowrap}}
.ch{{display:contents}} .ch label{{position:relative}}
.ch input{{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:pointer}}
.ch span{{display:block;border:2px solid var(--g);padding:.45rem .85rem .5rem;font-weight:700;line-height:1.2;background:#fff}}
.ch input:checked+span{{background:var(--g);color:#fff}} .ch input:focus-visible+span{{outline:4px solid #2b7de0;outline-offset:2px}}
.go{{display:flex;flex-wrap:wrap;gap:.7rem}} .go .call.alt{{background:var(--g)}} .go .call.alt:hover{{background:#062417}}
.tape{{height:1.1rem;background:var(--tape)}}
/* ---- photos ---- */
figure{{position:relative;overflow:hidden}} figure img{{width:100%;height:100%;object-fit:cover}}
figcaption,.cap{{position:absolute;z-index:2;right:0;bottom:0;background:rgba(10,12,11,.74);color:#fff;font-size:.88rem;line-height:1.2;padding:.4rem .65rem}}
.cap{{bottom:auto;top:0}}
.hrs{{position:relative;min-height:min(100svh,62vw);display:grid;align-content:space-between;color:#0c2440;overflow:hidden;background:#b9b6d6}}
.hrs>picture img,.way>picture img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.hrs h2{{position:relative;padding:clamp(2.4rem,5vw,5rem) var(--pad) 0;font-size:clamp(3rem,10.4vw,12rem);line-height:.9;color:var(--g)}}
.days{{position:relative;list-style:none;margin:0;padding:clamp(5rem,16vw,14rem) var(--pad) clamp(1.6rem,3.4vw,3.2rem);display:grid;grid-template-columns:repeat(7,1fr);color:#fff;background:linear-gradient(0deg,rgba(16,18,34,.86),rgba(16,18,34,.6) 45%,rgba(16,18,34,0))}}
.days li{{border-top:3px solid #fff;padding:.7rem .4rem 0 0;font-size:clamp(1rem,1.35vw,1.35rem);line-height:1.3;white-space:nowrap}}
.days b{{display:block;font:400 clamp(1.15rem,1.75vw,1.9rem)/1.2 Bevan,Georgia,serif}}
.days .shut{{border-color:rgba(255,255,255,.4);color:#c9cad8}} .days .on{{border-color:var(--y);color:var(--y)}}
.in{{background:var(--k);display:grid;grid-template-columns:1.5fr 1fr;gap:clamp(.4rem,.8vw,.8rem);padding-block:clamp(.4rem,.8vw,.8rem)}}
.in figure{{height:clamp(15rem,29vw,34rem)}} .in figure:first-child{{grid-column:1/-1;height:clamp(24rem,54vw,60rem)}}
.in h2{{position:absolute;z-index:2;right:var(--pad);bottom:clamp(2.4rem,4vw,4rem);color:#fff;font-size:clamp(3rem,8.6vw,10rem);line-height:.86;text-align:right;text-shadow:0 2px 26px rgba(0,0,0,.45)}}
.in figure:first-child::after{{content:"";position:absolute;inset:40% 0 0;background:linear-gradient(0deg,rgba(8,12,10,.72),rgba(8,12,10,0))}}
.way{{position:relative;min-height:min(100svh,62vw);display:grid;align-items:end;color:#fff;overflow:hidden;background:#17191a}}
.way .d{{position:relative;padding:clamp(2rem,5vw,5rem) var(--pad);font-weight:700;font-size:clamp(1.2rem,1.6vw,1.55rem);line-height:1.35}}
.way h2{{font-size:clamp(3rem,8vw,9.4rem);line-height:.9;margin-bottom:.8rem;text-shadow:0 2px 26px rgba(0,0,0,.5)}}
.way .go{{margin-top:1.4rem}}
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
 .nose .de,.flank .de{{display:none}} .nose .mo,.flank .mo{{display:block}}
 .nose .ph{{aspect-ratio:1344/1867}} .flank .ph{{aspect-ratio:1932/1531;margin-top:-1.4rem}}
 .nose h2{{top:1.3rem;font-size:12.6vw}} .nose p{{position:static;text-align:center;font-size:1.12rem}} .nose .cap{{top:auto;bottom:2.95rem}}
 .flank .wr{{position:relative;left:auto;right:auto;top:auto;grid-template-columns:1fr;gap:1.6rem;padding:2.4rem var(--pad) 0;z-index:3}} .flank h2{{font-size:13.4vw}} .pad{{font-size:1.75rem;min-height:3.8em}}
 .flank fieldset{{width:100%}} .flank legend{{width:100%;margin-bottom:.1rem}} .flank .go{{width:100%}} .flank .go .call{{flex:1 1 100%;text-align:center}}
 .hrs{{min-height:0;aspect-ratio:auto}} .hrs h2{{padding-top:2.6rem;font-size:14.5vw}} .days{{grid-template-columns:1fr;margin-top:52vw;padding:26vw var(--pad) 2rem;background:linear-gradient(0deg,#10121f,#10121f 74%,rgba(16,18,31,0))}} .hrs{{background:#10121f}} .hrs>picture img{{height:136vw}} .days li{{display:flex;justify-content:space-between;border-width:1px;padding:.55rem 0;font-size:1.15rem}} .days b{{font-size:1.25rem}} .days .on{{border-color:var(--y)}}
 .in{{grid-template-columns:1fr}} .in figure{{height:70vw}} .in figure:first-child{{height:118vw}} .in h2{{font-size:17vw}}
 .way{{min-height:150vw}} .way h2{{font-size:12.6vw}} .way .go .call{{flex:1 1 100%;text-align:center}}
 .sw{{display:inline}}
 .bar{{opacity:.999;position:fixed;z-index:9;inset:auto 0 0;display:grid;grid-template-columns:1fr 1.25fr 1.15fr;height:var(--bar);padding-bottom:env(safe-area-inset-bottom);background:var(--g)}}
 .bar a{{display:grid;place-items:center;text-decoration:none;font:400 1.12rem/1 Bevan,Georgia,serif;color:#fff}} .bar a:nth-child(2){{background:var(--r)}} .bar a+a+a{{background:#141615}}
}}
@media(min-width:821px) and (max-height:520px){{.open-it{{display:none}}}}
@media(max-width:820px) and (max-height:520px){{.side.a{{left:var(--pad);right:auto;text-align:left;bottom:calc(var(--bar) + 1rem)}}}}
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
    <div class="say" id="say"><div><h2>Tap what’s wrong with it.</h2><p id="live" aria-live="polite">It goes on your list.<span class="sw"> Swipe the photo to see more.</span></p></div><a class="call" data-sms href="sms:+12506179706">Text the list</a></div>
    <div class="dark" id="dark"></div>
    <canvas id="skin" aria-hidden="true"></canvas>
    <div class="rig" id="rig">
      <div class="wall"><img src="i/wall.webp" alt=""><span class="big l" aria-hidden="true">Open</span><span class="big r" aria-hidden="true">at 7.</span></div>
      <picture><source media="(max-width:820px)" srcset="i/frame-m.webp"><img src="i/frame.webp" alt="" width="1500" height="1725"></picture>
      <div class="door l" id="dl"><img src="i/door-l.webp" alt=""><i></i><span></span></div>
      <div class="door r" id="dr"><img src="i/door-r.webp" alt=""><i></i><span></span></div>
    </div>
    <div class="side a" data-out><span id="st">Open 7 am, Monday to Friday</span><br>9267 Penn Road, Prince George</div>
    <div class="side b" data-out><a class="call" href="tel:+12506179706">250-617-9706</a></div>
    <button class="open-it" id="openit" type="button" data-out>Open it up<svg viewBox="0 0 24 14" aria-hidden="true"><path d="M2 2l10 9L22 2" fill="none" stroke="currentColor" stroke-width="4"/></svg></button>
  </div>
</section>

<section class="nose" id="trailer">
  <h2>Now the trailer.</h2>
  <div class="ph de"><img src="i/nose.webp" alt="White highway trailers backed up in a row, air lines and landing gear showing" loading="lazy">{spots(NOSE)}</div>
  <div class="ph mo"><img src="i/nose-m.webp" alt="The front of a white highway trailer, air lines and landing gear showing" loading="lazy">{spots(mob(NOSE,35.5,0,83.5,100))}</div>
  <p>Tap anything that’s leaking, hanging or dead.</p>
  <span class="cap">Stand-in photo. Yours goes here.</span>
</section>

<section class="flank" id="list">
  <div class="wr">
    <div><h2>Your list.</h2><ul class="pad" id="pad" aria-live="polite"><li class="none">Nothing yet. Tap the truck or the trailer.</li></ul></div>
    <div class="ask">
      <fieldset><legend>Can it move?</legend><div class="ch">{chips('mv',[('Still drives','still drives'),('Not moving','not moving')],'radio')}</div></fieldset>
      <fieldset><legend>Loaded?</legend><div class="ch">{chips('ld',[('Loaded','loaded'),('Empty','empty')],'radio')}</div></fieldset>
      <div class="go"><a class="call" data-sms href="sms:+12506179706">Text it to C&amp;K</a><a class="call alt" href="tel:+12506179706">Call 250-617-9706</a></div>
    </div>
  </div>
  <div class="ph de"><img src="i/side.webp" alt="Three axles on the side of a white trailer" loading="lazy">{spots(SIDE)}</div>
  <div class="ph mo"><img src="i/side-m.webp" alt="Trailer axles and tires" loading="lazy">{spots(mob([('tires',81.4,77.2,11.2,17)]+SIDE[1:],27,18,96,100))}</div>
  <figcaption>Stand-in photo. Yours goes here.</figcaption>
</section>

<section class="hrs" id="hours">
  <picture><source media="(max-width:820px)" srcset="i/dawn-m.webp"><img src="i/dawn.webp" alt="A truck on a snowy road just before sunrise" loading="lazy"></picture>
  <h2>Doors open<br>at 7&nbsp;am.</h2>
  <ul class="days" id="days"><li><b>Monday</b>7 to 4:30</li><li><b>Tuesday</b>7 to 4:30</li><li><b>Wednesday</b>7 to 4:30</li><li><b>Thursday</b>7 to 4:30</li><li><b>Friday</b>7 to 4:30</li><li class="shut"><b>Saturday</b>Closed</li><li class="shut"><b>Sunday</b>Closed</li></ul>
  <span class="cap">Stand-in photo</span>
</section>

<section class="in">
  <figure><img src="i/bay.webp" alt="A red highway tractor parked inside a bright shop" loading="lazy"><h2>Bring<br>it in.</h2>{tag}</figure>
  <figure><img src="i/under.webp" alt="A mechanic lying under the front of a truck" loading="lazy">{tag}</figure>
  <figure><img src="i/yellow.webp" alt="A yellow tractor with its door open and exhaust coming off the stack" loading="lazy">{tag}</figure>
</section>

<section class="way">
  <picture><source media="(max-width:820px)" srcset="i/dusk-m.webp"><img src="i/dusk.webp" alt="A highway tractor and trailer coming down the road with its lights on" loading="lazy"></picture>
  <span class="cap">Stand-in photo</span>
  <div class="d"><h2>9267<br>Penn Road.</h2>Prince George, BC V2N 5T6
  <div class="go"><a class="call" href="{gm}" target="_blank" rel="noopener">Get directions</a><a class="call alt" href="tel:+12506179706">250-617-9706</a></div></div>
</section>
</main>
<footer><div class="tape"></div><div class="f"><a href="tel:+12506179706">250-617-9706</a><span>C&amp;K Truck and Trailer Repair Ltd.</span><span>Sample site by <a href="https://mainfront.ca">Mainfront</a></span></div></footer>
<nav class="bar" aria-label="Contact"><a href="tel:+12506179706">Call</a><a data-sms id="bt" href="sms:+12506179706">Text</a><a href="{gm}" target="_blank" rel="noopener">Directions</a></nav>
<script>
(function(){{
  var $=function(i){{return document.getElementById(i)}},qa=function(s){{return [].slice.call(document.querySelectorAll(s))}};
  /* ---- doors ---- */
  var yard=$('yard'),stage=$('stage'),rig=$('rig'),dl=$('dl'),dr=$('dr'),dark=$('dark'),say=$('say'),photo=$('photo'),pan=$('pan'),spots=$('spots'),outs=qa('[data-out]'),
      calm=matchMedia('(prefers-reduced-motion:reduce)').matches,peek=0,cx=.5,cy={(y0+y1)/200:.5f},ow={(x1-x0)/100:.5f},oh={(y1-y0)/100:.5f};
  function cl(v){{return v<0?0:v>1?1:v}} function io(v){{v=cl(v);return v*v*(3-2*v)}}
  var il=dl.children[1],ir=dr.children[1],skin=$('skin'),G=null,W,H,rw,rh,rt,y0,len,vw=0,want=0,now=0,run=0,then=0,p0=0,shut=null,fine=1,slow=0,seen=0,forced=/[?&]chip/.test(location.search);
  /* measure once, not on every frame */
  function size(hard){{
    var w=innerWidth;if(hard!==1&&w===vw&&stage.offsetHeight===H)return; /* a phone's address bar sliding away is not a resize */
    W=stage.offsetWidth;H=stage.offsetHeight;rw=rig.offsetWidth;rh=rig.offsetHeight;rt=rig.offsetTop;
    y0=yard.offsetTop;len=yard.offsetHeight-H;if(w!==vw){{vw=w;centre()}}
    if(G)G.size();where();now=want;draw(now);
  }}
  function where(){{want=cl((scrollY-y0)/len);if(calm)want=want>.3?1:0}}
  function draw(t){{
    var a=Math.max(io(t/.46)*118,peek),z=io((t-.16)/.46),s=1+(Math.max(W/(rw*ow),H/(rh*oh))*1.03-1)*z,dy=(H/2-(rt+rh*cy))*z,
        P='perspective('+(rw*1.9).toFixed(0)+'px) rotateY(',sh=.45*Math.sin(Math.min(a,90)*Math.PI/180),o=1-cl(t/.1),q=cl((t-.58)/.08);
    var k=(o>0?1:0)+(q>0?2:0)+(t>=.64?4:0);
    if(k!==shut){{shut=k;outs.forEach(function(e){{e.style.visibility=o>0?'visible':'hidden'}});spots.style.visibility=say.style.visibility=q>0?'visible':'hidden';skin.style.visibility=rig.style.visibility=t>=.64?'hidden':'visible'}}
    outs.forEach(function(e){{e.style.opacity=o}});say.style.opacity=spots.style.opacity=q;
    if(G){{if(t<.64)G.draw(a,s,dy,sh,(1-io((t-.02)/.36))*.86);return}}
    rig.style.transform='translate3d(0,'+dy.toFixed(2)+'px,0) scale('+s.toFixed(4)+')';
    dl.style.transform=P+(-a).toFixed(2)+'deg)';dr.style.transform=P+a.toFixed(2)+'deg)';
    il.style.opacity=ir.style.opacity=sh.toFixed(3);
    dark.style.opacity=((1-io((t-.02)/.36))*.86).toFixed(3);
  }}
  /* glide to where the scroll is, so a mouse wheel that jumps still looks smooth */
  function step(n){{
    var d=Math.min(60,Math.max(0,n-then));then=n;
    if(p0){{var q=(n-p0)/1500;if(q>=1||scrollY>40)p0=peek=0;else peek=Math.sin(Math.max(0,q)*Math.PI)*15}}
    now+=(want-now)*(1-Math.exp(-d/65));if(calm||Math.abs(want-now)<.0005)now=want;
    draw(now);
    if(G&&d&&!forced){{seen++;slow+=d;if(seen===12){{if(slow/12>42){{if(fine>.45){{fine*=.7;G.size();draw(now)}}else{{G=null;stage.classList.remove('gl');draw(now)}}}}seen=slow=0}}}}
    if(now!==want||p0)requestAnimationFrame(step);else run=seen=slow=0;
  }}
  function kick(){{if(!run){{run=1;then=performance.now();requestAnimationFrame(step)}}}}
  function centre(){{photo.scrollLeft=(pan.offsetWidth-photo.offsetWidth)*.47}}
  addEventListener('scroll',function(){{where();if(now!==want)kick()}},{{passive:true}});addEventListener('resize',size);
  function go(){{scrollTo({{top:yard.offsetTop+(yard.offsetHeight-stage.offsetHeight)*.72,behavior:calm?'auto':'smooth'}})}}
  rig.addEventListener('click',go);skin.addEventListener('click',go);$('openit').addEventListener('click',go);
  size(1);addEventListener('load',function(){{vw=0;size(1)}});
  /* The trailer drawn on the graphics chip: five flat pictures, one canvas, nothing for the browser to repaint.
     Same numbers as the CSS version above it, which stays as the backup. */
  function chip(){{
    var g=skin.getContext('webgl2',{{alpha:true,antialias:true,premultipliedAlpha:true,failIfMajorPerformanceCaveat:!forced}});if(!g)return null;
    function sh(t,c){{var x=g.createShader(t);g.shaderSource(x,c);g.compileShader(x);return x}}
    var p=g.createProgram();
    g.attachShader(p,sh(g.VERTEX_SHADER,'#version 300 es\\nin vec4 p;in vec2 u;out vec2 v;void main(){{v=u;gl_Position=p;}}'));
    g.attachShader(p,sh(g.FRAGMENT_SHADER,'#version 300 es\\nprecision highp float;in vec2 v;out vec4 o;uniform sampler2D t;uniform vec4 k;void main(){{o=texture(t,v,-.6)*k;}}'));
    g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))return null;g.useProgram(p);
    var b=new Float32Array(24),k=g.getUniformLocation(p,'k'),lp=g.getAttribLocation(p,'p'),lu=g.getAttribLocation(p,'u'),an=g.getExtension('EXT_texture_filter_anisotropic');
    g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,b.byteLength,g.DYNAMIC_DRAW);
    g.enableVertexAttribArray(lp);g.vertexAttribPointer(lp,4,g.FLOAT,false,24,0);g.enableVertexAttribArray(lu);g.vertexAttribPointer(lu,2,g.FLOAT,false,24,16);
    g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
    function tex(i,old){{
      var t=old||g.createTexture();g.bindTexture(g.TEXTURE_2D,t);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,i);g.generateMipmap(g.TEXTURE_2D);
      g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);
      if(an)g.texParameterf(g.TEXTURE_2D,an.TEXTURE_MAX_ANISOTROPY_EXT,8);return t;
    }}
    function cv(w,h,f){{var c=document.createElement('canvas');c.width=Math.max(1,Math.ceil(w));c.height=Math.max(1,Math.ceil(h));f(c.getContext('2d'),c);return c}}
    var wall=tex(rig.querySelector('.wall img')),frame=tex(rig.querySelector('picture img')),front=[tex(dl.children[0]),tex(dr.children[0])],
        back=tex(cv(256,4,function(x){{var l=x.createLinearGradient(0,0,256,0);l.addColorStop(0,'#8f8a7c');l.addColorStop(.08,'#c9c2ae');l.addColorStop(.6,'#bdb6a3');l.addColorStop(1,'#8d8778');x.fillStyle=l;x.fillRect(0,0,256,4)}})),
        words=[].map.call(rig.querySelectorAll('.big'),function(e){{return {{e:e,t:0}}}}),S=1,DY=0,cxp=0;
    /* c = four corners in trailer pixels as x,y,w: top left, bottom left, top right, bottom right */
    function quad(t,c,u0,u1,r,m){{
      for(var i=0;i<4;i++){{
        var w=c[i*3+2],X=cxp+(c[i*3]-rw/2)*S,Y=rt+rh*cy+(c[i*3+1]-rh*cy)*S+DY,o=i*6;
        b[o]=(X/W*2-1)*w;b[o+1]=(1-Y/H*2)*w;b[o+2]=0;b[o+3]=w;b[o+4]=i<2?u0:u1;b[o+5]=i%2;
      }}
      g.bindTexture(g.TEXTURE_2D,t);g.uniform4f(k,r,r,r,m);g.bufferSubData(g.ARRAY_BUFFER,0,b);g.drawArrays(g.TRIANGLE_STRIP,0,4);
    }}
    function flat(t,x,y,w,h){{quad(t,[x,y,1,x,y+h,1,x+w,y,1,x+w,y+h,1],0,1,1,1)}}
    function door(i,a,sh){{
      var r=a*Math.PI/180,P=Math.round(rw*1.9),w=rw*ow/2,d=i?-1:1,hx=rw*(i?{x1/100:.5f}:{x0/100:.5f}),top=rh*{y0/100:.5f},mid=top+rh*oh/2,f=1-w*Math.sin(r)/P,x=hx+d*w*Math.cos(r)/f,v=rh*oh/2,
          A=[hx,mid-v,1,hx,mid+v,1],B=[x,mid-v/f,f,x,mid+v/f,f],c=i?B.concat(A):A.concat(B);
      if(a<90)quad(front[i],c,0,1,1-sh,1);else quad(back,c,1,0,1,1);
    }}
    return {{
      size:function(){{
        var q=Math.min(devicePixelRatio||1,Math.sqrt(4.4e6/(W*H)))*fine;skin.width=Math.round(W*q);skin.height=Math.round(H*q);g.viewport(0,0,skin.width,skin.height);cxp=rig.offsetLeft+rw/2;
        words.forEach(function(o){{
          var e=o.e,w=e.offsetWidth,h=e.offsetHeight;o.w=w;if(!w)return;var fs=parseFloat(getComputedStyle(e).fontSize),pd=fs*.35;
          o.t=tex(cv((w+pd*2)*q,(h+pd*2)*q,function(x){{x.scale(q,q);x.font='400 '+fs+'px Bevan,Georgia,serif';x.fillStyle='{G}';var m=x.measureText(e.textContent),A=m.fontBoundingBoxAscent,D=m.fontBoundingBoxDescent;x.fillText(e.textContent,pd,pd+(h-A-D)/2+A)}}),o.t||null);
          o.x=e.offsetLeft-rw*1.5-pd;o.y=e.offsetTop-h/2-rh*.5-pd;o.W=w+pd*2;o.H=h+pd*2;
        }});
      }},
      draw:function(a,s,dy,sh,dk){{
        g.clearColor(6/255*dk,9/255*dk,8/255*dk,dk);g.clear(g.COLOR_BUFFER_BIT);S=s;DY=dy;
        flat(wall,-1.5*rw,-.5*rh,4*rw,2*rh);words.forEach(function(o){{if(o.w)flat(o.t,o.x,o.y,o.W,o.H)}});flat(frame,0,0,rw,rh);door(0,a,sh);door(1,a,sh);
      }}
    }};
  }}
  function boot(){{try{{G=chip()}}catch(e){{G=null}}stage.classList.toggle('gl',!!G);size(1)}}
  skin.addEventListener('webglcontextlost',function(e){{e.preventDefault();G=null;stage.classList.remove('gl');draw(now)}});skin.addEventListener('webglcontextrestored',boot);
  /* once every picture is ready, the doors shift a little so people know they open */
  function ready(i){{return i.decode?i.decode().catch(function(){{}}):0}}
  if(window.Promise)Promise.all(qa('.stage img').map(ready).concat(document.fonts?document.fonts.ready:0)).then(function(){{boot();if(!calm)setTimeout(function(){{if(scrollY<40){{p0=performance.now();kick()}}}},500)}});
  /* ---- the list ---- */
  var sp=qa('.sp'),ways=qa('[data-sms]');
  function up(x){{return x.charAt(0).toUpperCase()+x.slice(1)}}
  function list(){{
    var seen={{}},A=[],B=[];
    sp.forEach(function(b){{if(b.getAttribute('aria-pressed')!=='true')return;var k=(b.dataset.t||'')+b.dataset.n;if(seen[k])return;seen[k]=1;(b.dataset.t?B:A).push(b.dataset.n)}});
    var q=qa('.ch input:checked').map(function(i){{return i.value}}),L=[];
    if(A.length)L.push('Truck: '+A.join(', '));if(B.length)L.push('Trailer: '+B.join(', '));if(q.length)L.push(up(q.join(', ')));
    var p=$('pad');p.textContent='';
    (L.length?L:['Nothing yet. Tap the truck or the trailer.']).forEach(function(x){{var e=document.createElement('li');e.textContent=x;if(!L.length)e.className='none';p.appendChild(e)}});
    var what=A.length&&!B.length?'my truck':B.length&&!A.length?'my trailer':'my truck and trailer',m=L.length?'Hi C&K, can I bring in '+(A.length||B.length?what:'my rig')+'? '+L.join('. ')+'.':'Hi C&K, when can I bring my rig in?';
    ways.forEach(function(a){{a.href='sms:+12506179706?&body='+encodeURIComponent(m)}});
    var n=A.length+B.length;$('bt').textContent=n?'Text '+n+' thing'+(n>1?'s':''):'Text';
    $('live').textContent=n?'On your list: '+A.concat(B.map(function(x){{return 'trailer '+x}})).join(', ')+'.':'It goes on your list.';
  }}
  sp.forEach(function(b){{b.addEventListener('click',function(){{var v=b.getAttribute('aria-pressed')!=='true';
    sp.forEach(function(c){{if(c.dataset.n===b.dataset.n&&c.dataset.t===b.dataset.t)c.setAttribute('aria-pressed',v)}});list()}})}});
  $('list').addEventListener('change',list);list();
  /* Open or closed. Prince George is UTC-7 all year since BC stopped changing its clocks in 2026. */
  function st(){{
    var d=new Date((+new URLSearchParams(location.search).get('t')||Date.now())-7*36e5),w=d.getUTCDay(),h=d.getUTCHours()+d.getUTCMinutes()/60,m=(d.getUTCMonth()+1)*100+d.getUTCDate(),wk=w>0&&w<6,t;
    if(m===1225||m===1226||m===101)t='Holiday hours. Call first';
    else if(wk&&h>=7&&h<16.5)t='Open now until 4:30 pm';
    else if(wk&&h<7)t='Opens today at 7 am';
    else t='Closed now. Opens '+(w>=5?'Monday':'tomorrow')+' at 7 am';
    $('st').textContent=t;
    [].forEach.call($('days').children,function(l,i){{var n=(i+1)%7===w;l.classList.toggle('on',n);if(n&&/^Holiday/.test(t))l.lastChild.nodeValue='Call first'}});
  }}
  st();setInterval(st,3e4);
}})();
</script>
<script src="https://jaxsonkks.github.io/demos/track.js" defer></script>
</body>
</html>'''
open('/home/claude/demos/mainfront/ck-new/index.html','w').write(html)
