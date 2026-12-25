O,K='#f04a1d','#17181a'
gm='https://www.google.com/maps/dir/?api=1&amp;destination=JSD%20Auto%20Service%2C%209231%20National%20Pl%2C%20Prince%20George%2C%20BC&amp;destination_place_id=ChIJE0d4ZACfiFMROb7HBCXwtJw'
why=[('Won’t start','It won’t start.','won’t start'),('Making a noise','It’s making a noise.','noise'),('Warning light','There’s a warning light on.','light on'),('Leaking','It’s leaking something.','leak'),('Brakes','The brakes don’t feel right.','brakes'),('Something else','','')]
opts=''.join(f'<label><input type="radio" name="y" value="{v}" data-s="{s}"{" checked" if not v else ""}><span>{l}</span></label>' for l,v,s in why)
html=f'''<!DOCTYPE html>
<html lang="en-CA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex">
<title>JSD Auto Service | Open 7 days in Prince George, BC</title>
<meta name="description" content="Auto repair at 9231 National Place, Prince George. Open every day, Sunday too. Call 778-890-1836.">
<meta name="theme-color" content="#a9aaa6">
<meta property="og:title" content="JSD Auto Service, Prince George">
<meta property="og:description" content="Open every day. Sunday too.">
<meta property="og:image" content="https://mainfront.ca/jsd/card.jpg">
<meta property="og:url" content="https://mainfront.ca/jsd/">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%23fff'/%3E%3Crect width='32' height='9' fill='%23f04a1d'/%3E%3Ctext x='16' y='28' font-size='19' font-weight='900' font-family='Arial' text-anchor='middle'%3E7%3C/text%3E%3C/svg%3E">
<link rel="preload" href="anton.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="i/wall.webp" as="image">
<style>
/* The calendar on the shop wall. They're open all seven days, so every square does something. */
@font-face{{font-family:Anton;src:url(anton.woff2) format("woff2");font-display:swap}}
@font-face{{font-family:BC;src:url(bc500.woff2) format("woff2");font-weight:500;font-display:swap}}
@font-face{{font-family:BC;src:url(bc700.woff2) format("woff2");font-weight:700;font-display:swap}}
@font-face{{font-family:Marker;src:url(marker.woff2) format("woff2");font-display:swap}}
:root{{--o:{O};--od:#b8300c;--k:{K};--red:#c9161d;--pad:clamp(1.1rem,4vw,4rem)}}
*{{box-sizing:border-box}}
html{{-webkit-text-size-adjust:100%;scroll-behavior:smooth;background:var(--k)}}
body{{margin:0;background:var(--k);color:var(--k);font:500 1.3rem/1.35 BC,"Arial Narrow",Arial,sans-serif}}
h1,h2,p,fieldset,blockquote,figure,figcaption{{margin:0;padding:0;border:0}}
h1,h2{{font:400 1em/1 Anton,Impact,sans-serif;text-wrap:balance}}
a{{color:inherit}} img{{display:block}}
button{{font:inherit;color:inherit;-webkit-tap-highlight-color:transparent}}
:focus-visible{{outline:4px solid #0a58c9;outline-offset:2px}}
.tag{{position:absolute;z-index:3;right:0;bottom:0;background:rgba(12,13,14,.76);color:#fff;font:500 1rem/1.2 BC,"Arial Narrow",sans-serif;padding:.35rem .6rem}}
.btn{{display:inline-block;background:var(--o);color:var(--k);font:400 1.65rem/1 Anton,Impact,sans-serif;text-decoration:none;padding:1.05rem 1.5rem 1.15rem}}
.btn:hover{{background:#ff6539}}
/* ---- the wall ---- */
.wall{{position:relative;background:#a9aaa6 url(i/wall.webp) 50% 0/max(100%,60rem) auto;padding:clamp(1rem,2.4vw,1.8rem) var(--pad) clamp(4rem,8vw,7rem);overflow:hidden}}
.wall::before{{content:"";position:absolute;inset:0;mix-blend-mode:multiply;background:linear-gradient(180deg,transparent 0 56%,#f2541f 56% calc(56% + 1.1rem),#3b3f43 calc(56% + 1.1rem))}}
.wall::after{{content:"";position:absolute;inset:0;pointer-events:none;background:radial-gradient(90rem 46rem at 22% -6%,rgba(255,248,228,.42),rgba(255,248,228,0) 65%),linear-gradient(100deg,rgba(0,0,0,0) 45%,rgba(10,12,16,.38))}}
.wall>*{{position:relative;z-index:1}} .wall>.hang{{z-index:2}}
.top{{display:flex;justify-content:space-between;gap:1rem;font-weight:700;font-size:1.35rem;line-height:1.2}}
.top a{{text-decoration:none;font:400 1.55rem/1 Anton,Impact,sans-serif}}
h1{{font-size:min(8.05vw,9.4rem);line-height:1.12;color:#ea3d0c;mix-blend-mode:multiply;white-space:nowrap;text-align:center;margin:clamp(.4rem,1.2vw,1rem) 0 clamp(1.8rem,3.4vw,3rem)}}
.hang{{position:relative;display:grid;grid-template-columns:minmax(0,1fr) min(52rem,56vw) minmax(0,1fr);gap:clamp(1rem,2.2vw,3rem);align-items:start;max-width:104rem;margin:auto}}
.clock{{position:relative;width:min(108%,18rem);margin-inline:-4%;justify-self:center;aspect-ratio:1}}
.clock img,.clock svg{{position:absolute;inset:0;width:100%;height:100%}}
.now{{text-align:center;text-wrap:balance;font-weight:700;font-size:1.45rem;line-height:1.2;margin-top:.2rem}}
.tools{{width:min(122%,25rem);justify-self:center;margin-top:1rem}} .tools img{{width:100%;height:auto}}
/* ---- the calendar ---- */
.cal{{position:relative;grid-column:2;perspective:2600px}}
/* the shadow is its own still layer, so flipping a page never redraws it */
.shd{{position:absolute;inset:0 0 -9px;border-radius:0 0 3px 3px;box-shadow:0 2px 3px rgba(0,0,0,.35),14px 26px 46px rgba(0,0,0,.42);will-change:transform}}
.cal::before{{content:"";position:absolute;left:50%;top:-1.5rem;width:3.2rem;height:3.2rem;transform:translateX(-50%) rotate(45deg);border:3px solid #26282a;border-right:0;border-bottom:0}}
.cal::after{{content:"";position:absolute;left:50%;top:-2.25rem;width:.95rem;height:.95rem;transform:translateX(-50%);border-radius:50%;background:radial-gradient(circle at 35% 30%,#d8d8d6,#55585a 60%,#2a2c2e)}}
.stack{{position:absolute;inset:auto 0 -9px;height:40px;background:repeating-linear-gradient(0deg,#d8d6cf 0 1px,#fbfaf6 1px 3px);border-radius:0 0 3px 3px}}
.page{{position:relative;background:#fdfcf8;transform-origin:50% 0;border-radius:0 0 3px 3px;overflow:hidden}}
.fly .dim{{position:absolute;inset:0;z-index:9;background:#000;opacity:0;pointer-events:none;will-change:opacity}}
.page.fly{{will-change:transform,opacity;position:absolute;inset:0;z-index:4;backface-visibility:visible}}
.wire{{position:absolute;z-index:6;left:0;right:0;top:-15px;height:36px;background:url(i/wire.webp) 50% 0/40px 36px repeat-x;pointer-events:none}}
.pic{{position:relative;aspect-ratio:16/9.6;overflow:hidden;background:#222}} .pic img{{width:100%;height:100%;object-fit:cover}}
.imp{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:.2rem 1.5rem;background:var(--o);padding:.7rem clamp(.9rem,2vw,1.6rem) .75rem;font-weight:700;line-height:1.2}}
.imp strong{{font:400 clamp(1.7rem,2.9vw,2.6rem)/1.1 Anton,Impact,sans-serif}}
.imp a{{font:400 clamp(1.7rem,2.9vw,2.6rem)/1.1 Anton,Impact,sans-serif;text-decoration:none}}
.mon{{display:flex;justify-content:space-between;align-items:center;gap:1rem;padding:.8rem clamp(.9rem,2vw,1.6rem) .55rem}}
.mon h2{{font-size:clamp(2rem,3.4vw,3rem)}}
.mon div{{display:flex;gap:.5rem;white-space:nowrap}} .mon h2{{white-space:nowrap}}
.mon button{{border:2px solid var(--k);background:none;font-weight:700;padding:.45rem .85rem .5rem;line-height:1.2;cursor:pointer}} .mon button:hover{{background:var(--k);color:#fff}}
.grid{{display:grid;grid-template-columns:repeat(7,1fr);border-top:2.5px solid var(--k)}}
.dow{{padding:.25rem 0;text-align:center;font-weight:700;border-bottom:2.5px solid var(--k)}} .dow:first-child{{color:var(--od)}}
.d{{position:relative;min-width:0;height:clamp(4.4rem,5.9vw,5.9rem);padding:.3rem .55rem;text-align:left;background:none;border:0;border-right:1.3px solid #2a2b2d;border-bottom:1.3px solid #2a2b2d}}
button.d{{cursor:pointer}} .grid>:nth-child(7n){{border-right:0}}
.d b{{display:block;font:400 clamp(1.7rem,2.6vw,2.45rem)/1.12 Anton,Impact,sans-serif}} .d em{{font-style:normal;font-size:1.1rem;line-height:1.1;display:block;color:#3b3e41}}
.d.sun b{{color:var(--od)}} button.d:not(:disabled):hover{{background:#fdeadf}}
.d:disabled{{cursor:default}} .d:disabled b{{color:#8d9194}}
.d.tod{{box-shadow:inset 0 0 0 4px var(--o)}}
.d svg{{position:absolute;z-index:1;pointer-events:none;overflow:visible;fill:none;stroke:var(--red);stroke-linecap:round;stroke-linejoin:round;mix-blend-mode:multiply}}
.d svg.x{{inset:10% 14%;width:72%;height:80%;stroke-width:5}}
.d svg.o{{inset:-7% -5%;width:110%;height:114%;stroke-width:6;stroke-dasharray:1400;stroke-dashoffset:1400;opacity:0}}
.d[aria-pressed=true] svg.o{{opacity:1;stroke-dashoffset:0;transition:stroke-dashoffset .7s ease-out}}
.d u{{position:absolute;z-index:2;left:42%;right:-.6rem;top:14%;font:400 clamp(1rem,1.65vw,1.55rem)/1.02 Marker,cursive;color:var(--red);text-decoration:none;transform:rotate(-8deg);text-align:center;pointer-events:none}}
/* ---- ask ---- */
.ask{{background:var(--k);color:#fff;padding:clamp(3rem,7vw,6rem) var(--pad);scroll-margin-top:0}}
.ask>div{{display:grid;grid-template-columns:auto minmax(0,1fr) minmax(0,.8fr);gap:2rem clamp(2rem,5vw,5rem);max-width:92rem;margin:auto;align-items:center}}
.pick{{font-weight:700;font-size:1.5rem;line-height:1.2}} .pick b{{display:block;font:400 clamp(8rem,19vw,17rem)/1.02 Anton,Impact,sans-serif;color:var(--o)}}
.ask h2{{font-size:clamp(2.4rem,4.6vw,4.2rem)}}
.row{{display:flex;flex-wrap:wrap;gap:.55rem;margin-top:1.3rem}} .row label{{position:relative}}
.row input{{position:absolute;inset:0;opacity:0;width:100%;height:100%;margin:0;cursor:pointer}}
.row span{{display:block;border:2px solid #fff;padding:.6rem 1rem;font-weight:700;line-height:1.2}}
.row input:checked+span{{background:#fff;color:var(--k)}} .row input:focus-visible+span{{outline:4px solid #7fb4ff;outline-offset:2px}}
.msg{{position:relative;background:#34c759;color:#04210b;border-radius:1.3rem 1.3rem .3rem 1.3rem;padding:1rem 1.25rem 1.05rem;font:500 1.15rem/1.4 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif;text-wrap:pretty}}
.act{{display:flex;flex-wrap:wrap;gap:.8rem 1.6rem;align-items:center;margin-top:1.3rem}} .act a:not(.btn){{font-weight:700}}
/* ---- reviews ---- */
.said{{position:relative;min-height:min(100svh,62rem);display:grid;align-items:end;color:#fff;overflow:hidden;background:#0d0a08}}
.said img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 30%}}
.said::after{{content:"";position:absolute;inset:0;background:linear-gradient(0deg,rgba(10,8,6,.94),rgba(10,8,6,.6) 38%,rgba(10,8,6,0) 72%)}}
.said div{{position:relative;z-index:2;padding:0 var(--pad) clamp(3rem,6vw,5rem);max-width:84rem}}
.said blockquote{{font:400 clamp(2.4rem,6.3vw,6.2rem)/1.1 Anton,Impact,sans-serif;text-wrap:balance}}
.said p{{margin-top:1rem;font-weight:700}} .said .tag{{bottom:auto;top:0}}
.five{{background:var(--o);padding:clamp(3rem,6vw,5rem) var(--pad)}}
.five>div{{display:grid;grid-template-columns:auto minmax(0,1fr);gap:1.5rem clamp(2rem,7vw,7rem);align-items:center;max-width:84rem;margin:auto}}
.five b{{display:block;font:400 clamp(8rem,20vw,18rem)/1 Anton,Impact,sans-serif}} .five span{{font-weight:700;font-size:1.5rem}}
.five blockquote{{font-size:clamp(1.55rem,2.4vw,2.15rem);line-height:1.3;text-wrap:pretty}} .five p{{margin-top:1rem;font-weight:700}}
/* ---- where ---- */
.at{{position:relative;color:#fff;overflow:hidden;min-height:min(100svh,60rem);display:grid;align-items:end;background:#111}}
.at>img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.at::after{{content:"";position:absolute;inset:0;background:linear-gradient(0deg,rgba(12,12,13,.95),rgba(12,12,13,.45) 45%,rgba(12,12,13,.1) 75%)}}
.at div.in{{position:relative;z-index:2;padding:clamp(9rem,24vw,20rem) var(--pad) clamp(2.5rem,5vw,4rem)}}
.at h2{{font-size:clamp(3.1rem,9.6vw,10rem)}} .at .g{{display:flex;flex-wrap:wrap;gap:1.4rem 3rem;align-items:end;justify-content:space-between;margin-top:1.2rem;font-size:1.45rem}} .at .tag{{bottom:auto;top:0}}
footer{{background:var(--k);color:#c9cdcf;padding:1.6rem var(--pad) 2rem;display:flex;flex-wrap:wrap;gap:.6rem 2.5rem;justify-content:space-between}}
.bar{{display:none}}
@media(max-width:1060px){{
 .hang{{grid-template-columns:minmax(0,46rem);justify-content:center}} .cal{{grid-column:1}} .side,.tools{{display:none}}
}}
@media(max-width:760px){{
 body{{padding-bottom:calc(3.9rem + env(safe-area-inset-bottom))}}
 .wall{{background-size:62rem auto;padding-inline:.85rem;padding-bottom:3.6rem}}
 .top{{font-size:1.2rem;padding-inline:.25rem}} .top a{{display:none}}
 h1{{font-size:18.4vw;line-height:1.06;white-space:normal;text-align:left;margin:.5rem .1rem 2.7rem}} h1 span{{display:block}}
 .hang{{position:static}} .cal,.wall>.hang>.side{{z-index:2}} .side{{display:block;position:absolute;right:.35rem;top:.5rem;width:27vw}} .clock{{width:100%}} .now{{display:none}}
 .pic{{aspect-ratio:4/2.75}}
 .imp{{padding-block:.55rem .6rem}} .imp strong,.imp a{{font-size:1.5rem}} .imp{{flex-wrap:nowrap}} .imp i{{display:none}}
 .mon h2{{font-size:2rem}} .mon button{{padding:.5rem .7rem .55rem}}
 .d{{height:4.15rem;padding:.25rem .1rem;text-align:center}} .d b{{font-size:1.75rem}} .d em{{font-size:.98rem}}
 .d u{{left:-.7rem;right:-.7rem;top:47%;font-size:.93rem;background:none;text-shadow:0 0 4px #fff,0 0 4px #fff,0 0 3px #fff}} .d.has em{{visibility:hidden}}
 .ask>div{{grid-template-columns:1fr}} .pick{{display:grid;grid-template-columns:auto 1fr;gap:1.3rem;align-items:center;font-size:1.7rem}} .pick b{{font-size:8.2rem}}
 .five>div{{grid-template-columns:1fr}} .said img{{object-position:62% 0;height:72%}} .said{{min-height:44rem}} .said::after{{background:linear-gradient(0deg,#0d0a08 36%,rgba(13,10,8,.5) 60%,rgba(13,10,8,0) 85%)}}
 .bar{{position:fixed;z-index:9;inset:auto 0 0;display:grid;grid-template-columns:1fr 1.1fr 1fr;background:#fff;color:var(--k);padding-bottom:env(safe-area-inset-bottom);height:calc(3.9rem + env(safe-area-inset-bottom))}}
 .bar a{{display:grid;place-items:center;text-decoration:none;font:400 1.35rem/1 Anton,Impact,sans-serif}} .bar a:first-child{{background:var(--o)}}
}}
@media(prefers-reduced-motion:reduce){{html{{scroll-behavior:auto}}.d[aria-pressed=true] svg.o{{transition:none}}}}
</style>
</head>
<body>
<main>
<section class="wall" id="cal">
  <div class="top"><span>JSD Auto Service, Prince George</span><a href="tel:+17788901836">778-890-1836</a></div>
  <h1><span>Open</span> <span>every day.</span> <span>Sunday too.</span></h1>
  <div class="hang">
    <div class="side"><div class="clock" role="img" aria-label="Shop clock showing the time in Prince George"><img src="i/clock.webp" alt="" width="900" height="900"><svg viewBox="0 0 380 380" aria-hidden="true"><g filter="url(#sh)" stroke-linecap="round" fill="none"><path id="hh" d="M196 196V118" stroke="#17181a" stroke-width="10"/><path id="mh" d="M196 200V84" stroke="#17181a" stroke-width="6.5"/><path id="sh2" d="M196 220V74" stroke="{O}" stroke-width="2.6"/></g><circle cx="196" cy="182" r="7" fill="{O}"/><defs><filter id="sh" x="-50%" y="-50%" width="200%" height="200%"><feDropShadow dx="3" dy="5" stdDeviation="2.5" flood-opacity=".4"/></filter></defs></svg></div><p class="now" id="st">Monday to Saturday 9 to 7, Sunday 10 to 5</p></div>
    <div class="cal"><div class="shd"></div><div class="stack"></div><div id="pages"></div><div class="wire"></div></div>
    <div class="tools"><img src="i/wrench.webp" alt="" width="1200" height="960"></div>
  </div>
</section>

<section class="ask" id="ask"><div>
  <div class="pick" aria-live="polite"><b id="pn"></b><div id="pt"></div></div>
  <div><h2>What’s it doing?</h2><div class="row" id="why">{opts}</div></div>
  <div><p class="msg" id="msg" aria-live="polite"></p><div class="act"><a class="btn" id="send" href="sms:+17788901836">Text this to JSD</a><a href="tel:+17788901836">Or just call</a></div></div>
</div></section>

<section class="said"><img src="i/hands.webp" alt="Greasy hands turning a wrench on an engine" loading="lazy"><span class="tag">Stand-in photo. Yours goes here.</span>
  <div><blockquote>“My alternator went out while I was on the road, and these guys took care of it immediately.”</blockquote><p>Google review</p></div>
</section>
<section class="five"><div>
  <div><b>5.0</b><span>from 6 Google reviews</span></div>
  <div><blockquote>“They didn’t try to upsell unnecessary repairs, explained the exact problem in plain English, and got our rig running smoother than ever.”</blockquote><p><a href="https://www.google.com/maps/search/?api=1&amp;query=JSD%20Auto%20Service&amp;query_place_id=ChIJE0d4ZACfiFMROb7HBCXwtJw" target="_blank" rel="noopener">Read them all on Google</a></p></div>
</div></section>
<section class="at"><img src="i/lifts.webp" alt="A shop floor with red hoists" loading="lazy"><span class="tag">Stand-in photo. Yours goes here.</span>
  <div class="in"><h2>9231 National Place</h2><div class="g"><p>Prince George, BC V2N 5T1<br>Monday to Saturday 9 am to 7 pm<br>Sunday 10 am to 5 pm</p><a class="btn" href="{gm}" target="_blank" rel="noopener">Get directions</a></div></div>
</section>
</main>
<footer><span>JSD Auto Service</span><span>Sample site by <a href="https://mainfront.ca">Mainfront</a></span></footer>
<nav class="bar" aria-label="Contact"><a href="tel:+17788901836">Call</a><a href="#cal" id="tocal">Pick a day</a><a href="{gm}" target="_blank" rel="noopener">Directions</a></nav>
<script>
(function(){{
  var $=function(i){{return document.getElementById(i)}},DAY=864e5,calm=matchMedia('(prefers-reduced-motion:reduce)').matches,
      D=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'],
      M=['January','February','March','April','May','June','July','August','September','October','November','December'],
      ALT=['A silver car up on an orange hoist with its hood open','Hands turning a wrench on an engine','A black car between two red hoists','The inside of an engine, close up'];
  /* Prince George is UTC-7 all year since BC stopped changing its clocks in 2026. All dates below are kept in UTC. */
  var fake=+new URLSearchParams(location.search).get('t'),off=fake?fake-Date.now():0;
  function pg(){{return new Date(Date.now()+off-7*36e5)}}
  var now=pg(),h=now.getUTCHours()+now.getUTCMinutes()/60,Y=now.getUTCFullYear(),MO=now.getUTCMonth(),today=Date.UTC(Y,MO,now.getUTCDate()),sel,cur=0,note='';
  function hol(t){{var d=new Date(t),m=(d.getUTCMonth()+1)*100+d.getUTCDate();return m===1225||m===1226||m===101}}
  function hrs(t){{return new Date(t).getUTCDay()?[9,19]:[10,17]}}
  function past(t){{return t<today||(t===today&&h>=hrs(t)[1])}}
  var H=hrs(today);
  $('st').textContent=hol(today)?'Holiday hours today. Call first.':h<H[0]?'Opens today at '+H[0]+' am':h<H[1]?'Open now until '+(H[1]-12)+' pm':'Closed now. Opens tomorrow at '+hrs(today+DAY)[0]+' am';
  /* one calendar page */
  function page(k){{
    var a=new Date(Date.UTC(Y,MO+k,1)),y=a.getUTCFullYear(),m=a.getUTCMonth(),n=new Date(Date.UTC(y,m+1,0)).getUTCDate(),p=document.createElement('div'),x;
    p.className='page';
    x='<div class="pic"><img src="i/m'+(k%4)+'.webp" alt="'+ALT[k%4]+'"><span class="tag">Stand-in photo. Yours goes here.</span></div>'+
      '<div class="imp"><strong>JSD Auto Service</strong><a href="tel:+17788901836">778-890-1836</a></div>'+
      '<div class="mon"><h2>'+M[m]+' '+y+'</h2><div>'+(k?'<button type="button" data-go="-1" aria-label="Back to '+M[(m+11)%12]+'">&lsaquo; '+M[(m+11)%12].slice(0,3)+'</button>':'')+(k<3?'<button type="button" data-go="1" aria-label="Flip to '+M[(m+1)%12]+'">'+M[(m+1)%12].slice(0,3)+' &rsaquo;</button>':'')+'</div></div><div class="grid">';
    D.forEach(function(d){{x+='<div class="dow">'+d.slice(0,3)+'</div>'}});
    for(var i=0;i<a.getUTCDay();i++)x+='<div class="d"></div>';
    for(i=1;i<=n;i++){{var t=Date.UTC(y,m,i),w=new Date(t).getUTCDay(),q=past(t);
      x+='<button type="button" class="d'+(w?'':' sun')+(t===today?' tod':'')+'" data-t="'+t+'"'+(q?' disabled':' aria-pressed="false"')+' aria-label="'+D[w]+', '+M[m]+' '+i+(t===today?', today':'')+'"><b>'+i+'</b>'+
         (q?'<svg class="x" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path vector-effect="non-scaling-stroke" d="'+['M8 12Q46 50 93 90M90 8Q56 40 9 93','M4 18Q50 46 96 84M94 14Q48 52 6 88','M12 8Q44 56 90 94M88 12Q58 44 12 90'][i%3]+'"/></svg>'
           :'<em>'+(hol(t)?'Call first':hrs(t)[0]+' to '+(hrs(t)[1]-12))+'</em><svg class="o" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path vector-effect="non-scaling-stroke" d="M62 7C24 0 5 24 6 52C8 82 32 97 58 94C86 91 98 70 94 44C90 18 66 3 34 12"/></svg>')+'</button>'}}
    for(i=a.getUTCDay()+n;i%7;i++)x+='<div class="d"></div>';
    p.innerHTML=x+'</div>';return p;
  }}
  var box=$('pages'),live=page(0),busy=false;box.appendChild(live);
  function mark(root){{
    [].forEach.call(root.querySelectorAll('button.d'),function(b){{
      var on=+b.dataset.t===sel,u=b.querySelector('u');if(!b.disabled)b.setAttribute('aria-pressed',on);
      if(u)u.remove();b.classList.toggle('has',on&&!!note);
      if(on&&note){{u=document.createElement('u');u.textContent=note;b.appendChild(u)}}
    }});
  }}
  function flip(dir){{
    if(busy)return;cur+=dir;var nx=page(cur);mark(nx);
    if(calm||!live.animate){{box.replaceChild(nx,live);live=nx;return}}
    busy=true;var old=live,top=dir>0?old:nx;
    if(dir>0){{box.insertBefore(nx,old)}}else box.appendChild(nx);
    top.classList.add('fly');live=nx;
    var up=[{{transform:'rotateX(0deg)',opacity:1}},{{transform:'rotateX(62deg)',opacity:1,offset:.7}},{{transform:'rotateX(98deg)',opacity:0}}];
    var a=top.animate(up,{{duration:760,easing:'cubic-bezier(.45,.05,.55,.95)',direction:dir>0?'normal':'reverse',fill:'both'}});
    var dim=document.createElement('i');dim.className='dim';top.appendChild(dim);dim.animate([{{opacity:0}},{{opacity:.14,offset:.7}},{{opacity:.3}}],{{duration:760,easing:'cubic-bezier(.45,.05,.55,.95)',direction:dir>0?'normal':'reverse',fill:'both'}});
    a.onfinish=function(){{a.cancel();dim.remove();top.classList.remove('fly');if(old.parentNode)old.remove();busy=false}};
  }}
  box.addEventListener('click',function(e){{
    var g=e.target.closest('[data-go]'),b=e.target.closest('button.d');
    if(g)return flip(+g.dataset.go);
    if(b&&!b.disabled){{pick(+b.dataset.t);if(innerWidth<=760)setTimeout(function(){{$('ask').scrollIntoView({{block:'start',behavior:calm?'auto':'smooth'}})}},950)}}
  }});
  function pick(t){{
    sel=t;mark(live);var d=new Date(t),k=hrs(t),o=$('pn');o.textContent=d.getUTCDate();
    $('pt').innerHTML=D[d.getUTCDay()]+'<br>'+M[d.getUTCMonth()]+'<br>'+(hol(t)?'Holiday, call first':k[0]+' am to '+(k[1]-12)+' pm');
    if(!calm&&o.animate)o.animate([{{transform:'translateY(-.18em) rotate(-4deg)'}},{{transform:'none'}}],{{duration:280,easing:'ease-out'}});say();
  }}
  function say(){{
    var d=new Date(sel),i=document.querySelector('#why input:checked');note=i.dataset.s;mark(live);
    var m='Hi JSD, can I bring my vehicle in on '+D[d.getUTCDay()]+', '+M[d.getUTCMonth()]+' '+d.getUTCDate()+'?'+(i.value?' '+i.value:'');
    $('msg').textContent=m;$('send').href='sms:+17788901836?&body='+encodeURIComponent(m);
  }}
  $('why').addEventListener('change',say);
  $('tocal').addEventListener('click',function(e){{e.preventDefault();live.querySelector('.mon').scrollIntoView({{block:'start',behavior:calm?'auto':'smooth'}})}});
  var t=today;while(past(t)||hol(t))t+=DAY;pick(t);
  /* the shop clock */
  function tick(){{var n=pg(),s=n.getUTCSeconds(),m=n.getUTCMinutes()+s/60,hh=n.getUTCHours()%12+m/60,r=function(i,a){{$(i).setAttribute('transform','rotate('+a.toFixed(2)+' 196 182)')}};r('hh',hh*30);r('mh',m*6);r('sh2',s*6)}}
  tick();setInterval(tick,1000);
}})();
</script>
<script src="https://jaxsonkks.github.io/demos/track.js" defer></script>
</body>
</html>'''
open('/home/claude/demos/mainfront/jsd/index.html','w').write(html)
