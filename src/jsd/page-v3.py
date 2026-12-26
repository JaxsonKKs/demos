import re
src=open('/home/claude/work/jsd2.py').read()
gm=re.search(r"gm='(.*?)'",src).group(1)
rev='https://www.google.com/maps/search/?api=1&amp;query=JSD%20Auto%20Service&amp;query_place_id=ChIJE0d4ZACfiFMROb7HBCXwtJw'
T=[('start','Won’t start','my vehicle won’t start','The end of a car battery with its cable clamped on'),('noise','Making a noise','my vehicle is making a noise','The top of an engine opened up, timing chain showing'),('light','Warning light','I’ve got a warning light on','A dash lit up orange with a warning on the screen'),('leak','Leaking','my vehicle is leaking something','A mechanic looking up under a car'),('brake','Brakes','my brakes don’t feel right','A brake disc and caliper with the wheel off'),('else','Something else','I need something looked at','Hands turning a wrench under a hood')]
tiles=''.join(f'<label class="t"><input type="radio" name="y" value="{m}"><img src="i/t-{n}.webp" alt="{a}" width="820" height="695" loading="lazy"><span>{l}</span></label>' for n,l,m,a in T)
tag='<span class="tag">Stand-in photo. Yours goes here.</span>'
head=re.search(r"html=f'''(.*?)<link rel=\"preload\" href=\"i/wall.webp\"",src,re.S).group(1).replace('{{','{').replace('}}','}').replace('#a9aaa6','#0b0d11')
css='''
/* The shop before opening. Your finger is the work light, then you hit the switch and the tubes come on. */
@font-face{font-family:Anton;src:url(anton.woff2) format("woff2");font-display:swap}
@font-face{font-family:BC;src:url(bc500.woff2) format("woff2");font-weight:500;font-display:swap}
@font-face{font-family:BC;src:url(bc700.woff2) format("woff2");font-weight:700;font-display:swap}
@font-face{font-family:Marker;src:url(marker.woff2) format("woff2");font-display:swap}
:root{--o:#f4511c;--k:#14161a;--w:#efeee8;--n:#0b0d11;--pad:clamp(1.1rem,4vw,4.5rem);--bar:0px}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;background:var(--n)}
body{margin:0;background:var(--n);color:var(--k);font:500 1.3rem/1.35 BC,"Arial Narrow",Arial,sans-serif;padding-bottom:var(--bar)}
h1,h2,p,ul,fieldset,legend,blockquote,figure{margin:0;padding:0;border:0}
h1,h2,blockquote{font:400 1em/1.04 Anton,Impact,sans-serif}
a{color:inherit} img{display:block} button{font:inherit;color:inherit;-webkit-tap-highlight-color:transparent}
:focus-visible{outline:4px solid #6db1ff;outline-offset:3px}
.tag{position:absolute;z-index:3;right:0;bottom:0;background:rgba(12,13,14,.76);color:#fff;font:500 1rem/1.2 BC,"Arial Narrow",sans-serif;padding:.35rem .6rem}
.btn{display:inline-block;border:0;cursor:pointer;background:var(--o);color:var(--k);font:400 clamp(1.5rem,1.9vw,2rem)/1 Anton,Impact,sans-serif;text-decoration:none;padding:1rem 1.4rem 1.1rem;text-align:center}
.btn:hover{background:#ff7446} .btn.w{background:#fff} .btn.w:hover{background:#dcdcd6}
section{position:relative}
picture{display:contents}
/* ---- the shop ---- */
.shop{height:100svh;min-height:34rem;overflow:hidden;overflow:clip;background:var(--n);color:#fff;touch-action:pan-y;user-select:none;-webkit-user-select:none}
.shop>picture img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 42%}
.floor{position:absolute;inset:42% 0 0;background:linear-gradient(0deg,rgba(9,10,14,.9),rgba(9,10,14,.62) 42%,rgba(9,10,14,0));pointer-events:none}
.veil,.z{position:absolute;pointer-events:none;will-change:transform,opacity}
.veil{left:0;top:0;width:260vmax;height:260vmax;margin:-130vmax 0 0 -130vmax;max-width:none}
.z{inset:0;opacity:0;--d:rgba(7,9,14,.95)}
.z1{background:linear-gradient(90deg,transparent 22%,var(--d) 38%,var(--d) 58%,transparent 74%)} .z2{background:linear-gradient(90deg,var(--d) 22%,transparent 38%)} .z3{background:linear-gradient(90deg,transparent 58%,var(--d) 74%)}
.top{position:absolute;z-index:2;left:var(--pad);right:var(--pad);top:clamp(1rem,2.2vw,2rem);display:flex;justify-content:space-between;gap:1rem;align-items:baseline;font-weight:700;font-size:clamp(1.15rem,1.5vw,1.5rem)}
.top b{font:400 clamp(1.7rem,2.5vw,2.7rem)/1 Anton,Impact,sans-serif}
.up{position:absolute;z-index:2;left:var(--pad);right:var(--pad);bottom:calc(var(--bar) + clamp(1.2rem,3vw,3rem));display:flex;justify-content:space-between;align-items:flex-end;gap:2rem;pointer-events:none} .up>*{pointer-events:auto}
h1{font-size:min(11.6vw,27svh);line-height:1.02;letter-spacing:-.005em;white-space:nowrap;pointer-events:none!important}
.sw{position:absolute;right:0;bottom:.4rem;max-width:min(21rem,38%);text-align:right} .sw p{margin-top:.7rem;font-weight:700;font-size:1.25rem;line-height:1.25;min-height:2.5em}
/* ---- what's it doing ---- */
.ask{background:var(--w);padding:clamp(2.6rem,5.4vw,6rem) var(--pad) clamp(2.6rem,5.4vw,6rem);display:grid;grid-template-columns:minmax(0,1.75fr) minmax(19rem,1fr);gap:clamp(1.4rem,3vw,3.4rem);align-items:start}
.ask h2{grid-column:1/-1;font-size:clamp(3.6rem,9vw,10.5rem)}
.ts{display:grid;grid-template-columns:repeat(3,1fr);gap:clamp(.4rem,.7vw,.8rem)}
.t{position:relative;display:block;overflow:hidden;background:#222;cursor:pointer} .t img{width:100%;height:auto;aspect-ratio:1.18}
.t input{position:absolute;z-index:2;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:pointer}
.t::after{content:"";position:absolute;inset:45% 0 0;background:linear-gradient(0deg,rgba(8,9,12,.85),rgba(8,9,12,0))}
.t span{position:absolute;z-index:1;left:0;bottom:0;padding:.45rem .8rem .55rem;color:#fff;font:400 clamp(1.35rem,2.15vw,2.4rem)/1.1 Anton,Impact,sans-serif}
.t:hover img{filter:brightness(1.14)} .t:has(:checked){outline:clamp(5px,.5vw,8px) solid var(--o)} .t input:checked~span{background:var(--o);color:var(--k)} .t:has(:focus-visible){outline:4px solid #1a6fe0;outline-offset:3px}
.pn{position:sticky;top:1.4rem} .pn legend{font:400 clamp(1.7rem,2.2vw,2.4rem)/1.1 Anton,Impact,sans-serif;margin-bottom:.7rem}
.ds{display:grid;grid-template-columns:repeat(4,1fr);gap:.4rem} .ds label{position:relative}
.ds input{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:pointer}
.ds span{display:block;background:#fff;padding:.5rem .3rem .55rem;text-align:center;font-weight:700;line-height:1.15;font-size:1.15rem} .ds b{display:block;font:400 1.75rem/1.1 Anton,Impact,sans-serif} .ds small{font-size:1rem;font-weight:500}
.ds input:checked+span{background:var(--o)} .ds input:focus-visible+span{outline:4px solid #1a6fe0;outline-offset:2px}
.msg{position:relative;margin:1.3rem 0 1.2rem;background:var(--k);color:#fff;padding:1rem 1.2rem 1.1rem;border-radius:1.3rem 1.3rem .25rem 1.3rem;font-size:1.4rem;line-height:1.3;min-height:4.6em}
.pn .btn{display:block} .pn .btn+a{display:block;text-align:center;font-weight:700;margin-top:.9rem}
/* ---- the alternator ---- */
.alt{background:#08090c;color:#fff;overflow:hidden;min-height:min(62vw,100svh);display:grid;align-items:center}
.alt>picture img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:30% 45%}
.alt::before{content:"";position:absolute;z-index:1;inset:0;background:radial-gradient(33vw 27vw at 33.5% 46%,rgba(8,9,12,0) 42%,rgba(8,9,12,.93))}
.alt blockquote{position:relative;z-index:2;margin:5rem var(--pad) 5rem 56%;font-size:clamp(2.2rem,3.9vw,4.9rem);line-height:1.12} .alt em{font-style:normal;color:var(--o)}
.by{display:block;font:700 1.25rem/1.3 BC,"Arial Narrow",sans-serif;margin-top:1.1rem}
.mk{position:absolute;z-index:2;left:31%;top:12%;color:#ffd84a;font:400 clamp(1.5rem,2.2vw,2.6rem)/1.1 Marker,cursive;transform:rotate(-4deg)} .mk svg{display:block;width:3.2em;margin:.1em 0 0 .6em;overflow:visible}
/* ---- rigs ---- */
.rig{min-height:min(52vw,100svh);overflow:hidden;background:#d9b98b}
.rig>picture img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:60% 100%}
.rig div{position:relative;z-index:1;padding:clamp(1.8rem,3.6vw,4rem) var(--pad);width:min(44%,48rem)} .rig h2{font-size:clamp(4.4rem,10.6vw,12.5rem);white-space:nowrap}
.rig p{font-size:clamp(1.35rem,1.75vw,1.85rem);line-height:1.32;margin-top:.8rem;font-weight:700} .rig a{font-weight:700;display:inline-block;margin-top:.9rem}
/* ---- the week ---- */
.week{background:var(--o);display:grid;grid-template-columns:1fr 1.06fr;color:var(--k)}
.week div{padding:clamp(2.4rem,4.6vw,5.4rem) var(--pad)} .week h2{font-size:clamp(3.6rem,7.6vw,8.8rem)}
.week ul{list-style:none;margin-top:1.4rem} .week li{display:flex;justify-content:space-between;border-top:2px solid var(--k);padding:.42rem 0 .5rem;font-weight:700;font-size:1.4rem} .week li b{font:400 1.75rem/1.2 Anton,Impact,sans-serif}
.week li.on{background:var(--k);color:#fff;margin-inline:-.8rem;padding-inline:.8rem} .week li.on b::after{content:" (today)";font:700 1.2rem/1 BC,"Arial Narrow",sans-serif}
.week figure{position:relative;min-height:26rem;overflow:hidden} .week figure img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:62% 50%}
/* ---- find us ---- */
.find{min-height:min(56vw,96svh);display:grid;align-items:end;color:#fff;overflow:hidden;background:#111}
.find>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 60%}
.find::before{content:"";position:absolute;z-index:1;inset:20% 0 0;background:linear-gradient(0deg,rgba(9,10,14,.92),rgba(9,10,14,0))}
.find div{position:relative;z-index:2;padding:clamp(2rem,4vw,4.4rem) var(--pad)} .find h2{font-size:clamp(3.2rem,9.6vw,11.5rem)} .find p{font-size:1.45rem;font-weight:700;margin:.4rem 0 1.3rem} .find .btn+.btn{margin-left:.6rem}
footer{background:var(--k);color:#fff;padding:1.8rem var(--pad);display:flex;flex-wrap:wrap;gap:.6rem 2rem;justify-content:space-between}
.bar{display:none}
@media(max-width:820px){
 :root{--bar:calc(3.9rem + env(safe-area-inset-bottom))}
 .shop{min-height:0} .shop>picture img{object-position:50% 40%} .z1{background:linear-gradient(90deg,var(--d) 58%,transparent 86%)} .z2{display:none}
 .floor{inset:36% 0 0}
 .top{font-size:1.1rem} .top span{text-align:right;max-width:10.5rem;line-height:1.15}
 .up{display:block} h1{font-size:14.3vw} .sw{position:static;max-width:none;text-align:left;margin-top:1rem;display:flex;align-items:center;gap:1rem} .sw .btn{flex:none;font-size:1.35rem;padding:.85rem 1.05rem .95rem} .sw p{margin:0;font-size:1.12rem;line-height:1.2;min-height:0}
 .ask{grid-template-columns:1fr;gap:1.2rem} .ask h2{font-size:15.4vw} .ts{grid-template-columns:1fr 1fr} .t span{font-size:1.32rem;white-space:nowrap} .pn{position:static;margin-top:.8rem;scroll-margin-top:1rem}
 .alt{display:block;min-height:0;padding-top:104vw} .alt>picture img{height:124vw;object-position:50% 50%} .alt::before{height:124.5vw;inset:0 0 auto;background:radial-gradient(66vw 58vw at 48% 47%,rgba(8,9,12,0) 45%,rgba(8,9,12,.5) 80%,rgba(8,9,12,.72)),linear-gradient(0deg,#08090c,rgba(8,9,12,0) 34%)} .alt blockquote{margin:0 var(--pad);padding-bottom:3.2rem;font-size:9.4vw} .mk{left:30%;top:7vw} .alt .tag{bottom:auto;top:0}
 .rig{min-height:0;padding-bottom:80vw;background:#a7a9ae} .rig>picture img{top:auto;height:116vw;object-position:50% 100%;-webkit-mask-image:linear-gradient(transparent,#000 26%);mask-image:linear-gradient(transparent,#000 26%)} .rig div{width:auto} .rig h2{font-size:22vw}
 .week{grid-template-columns:1fr} .week figure{order:-1;min-height:74vw} .week h2{font-size:15vw}
 .find{min-height:135vw} .find h2{font-size:14.6vw} .find .btn{display:block;margin:0 0 .6rem!important}
 .bar{position:fixed;z-index:9;inset:auto 0 0;display:grid;grid-template-columns:1fr 1.25fr 1.15fr;height:var(--bar);padding-bottom:env(safe-area-inset-bottom);background:var(--k);opacity:.999}
 .bar a{display:grid;place-items:center;text-decoration:none;font:400 1.45rem/1 Anton,Impact,sans-serif;color:#fff} .bar a:nth-child(2){background:var(--o);color:var(--k)}
}
@media(max-height:520px) and (min-width:560px){h1{font-size:min(10vw,24svh)} .sw p{display:none}}
'''
body='''
<main>
<section class="shop" id="shop">
  <picture><source media="(max-width:820px)" srcset="i/shop-m.webp"><img src="i/shop.webp" alt="Inside a repair shop: workbenches, shelves of oil and rows of tube lights" fetchpriority="high"></picture>
  <div class="floor"></div><div class="z z1"></div><div class="z z2"></div><div class="z z3"></div>
  <img class="veil" id="veil" src="i/veil.webp" alt="" draggable="false">
  <div class="top"><b>JSD Auto Service</b><span id="st">Open 7 days</span></div>
  <div class="up"><h1>Open every day.<br>Sunday too.</h1>
  <div class="sw"><button class="btn" id="sw" type="button">Lights on</button><p id="hint">That’s your work light. Move it around, or hit the switch.</p></div></div>
</section>

<section class="ask" id="ask">
  <h2>What’s it doing?</h2>
  <div class="ts" id="ts" role="radiogroup" aria-label="What’s it doing?">TILES</div>
  <div class="pn" id="pn">
    <fieldset><legend>When do you want in?</legend><div class="ds" id="ds"></div></fieldset>
    <p class="msg" id="msg" aria-live="polite">Hi JSD, when can I bring my vehicle in?</p>
    <a class="btn" data-sms href="sms:+17788901836">Text this to JSD</a><a href="tel:+17788901836">or call 778-890-1836</a>
  </div>
</section>

<section class="alt">
  <picture><source media="(max-width:820px)" srcset="i/engine-m.webp"><img src="i/engine.webp" alt="An engine with the alternator lit up" loading="lazy"></picture>
  <div class="mk" aria-hidden="true">Alternator<svg viewBox="0 0 90 70"><path d="M50 2C64 22 58 42 34 62M36 40L32 64L56 60" fill="none" stroke="currentColor" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
  <blockquote>“My <em>alternator</em> went out while I was on the road, and these guys took care of it immediately.”<span class="by">Google review</span></blockquote>TAG
</section>

<section class="rig">
  <picture><source media="(max-width:820px)" srcset="i/rig-m.webp"><img src="i/rig.webp" alt="A dark highway tractor and trailer parked at sunset" loading="lazy"></picture>
  <div><h2>Rigs too.</h2><p>“They didn’t try to upsell unnecessary repairs, explained the exact problem in plain English, and got our rig running smoother than ever.”</p><a href="REV" target="_blank" rel="noopener">5.0 from 6 Google reviews</a></div>TAG
</section>

<section class="week">
  <div><h2>See you Sunday.</h2><ul id="wk"><li><b>Monday</b>9 to 7</li><li><b>Tuesday</b>9 to 7</li><li><b>Wednesday</b>9 to 7</li><li><b>Thursday</b>9 to 7</li><li><b>Friday</b>9 to 7</li><li><b>Saturday</b>9 to 7</li><li><b>Sunday</b>10 to 5</li></ul></div>
  <figure><img src="i/hoist.webp" alt="A silver car up on an orange hoist with its hood open" loading="lazy">TAG</figure>
</section>

<section class="find">
  <img src="i/lifts.webp" alt="A shop floor with red hoists" loading="lazy">
  <div><h2>9231 National Place</h2><p>Prince George, BC V2N 5T1</p><a class="btn" href="GM" target="_blank" rel="noopener">Get directions</a><a class="btn w" href="tel:+17788901836">778-890-1836</a></div>TAG
</section>
</main>
<footer><span>JSD Auto Service</span><span>Sample site by <a href="https://mainfront.ca">Mainfront</a></span></footer>
<nav class="bar" aria-label="Contact"><a href="tel:+17788901836">Call</a><a data-sms href="sms:+17788901836">Text</a><a href="GM" target="_blank" rel="noopener">Directions</a></nav>
<script>
(function(){
  var $=function(i){return document.getElementById(i)},qa=function(s){return [].slice.call(document.querySelectorAll(s))},calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
  /* ---- work light, then the switch ---- */
  var shop=$('shop'),veil=$('veil'),zs=qa('.z'),sw=$('sw'),hint=$('hint'),W=0,H=0,lit=false,run=0,held=0,x=0,y=0,tx=0,ty=0,last=0,t0=0,can=!!veil.animate;
  function size(){W=shop.offsetWidth;H=shop.offsetHeight}
  function put(){veil.style.transform='translate3d('+x.toFixed(1)+'px,'+y.toFixed(1)+'px,0)'}
  function step(n){
    if(lit||scrollY>H){run=0;return}
    var d=Math.min(50,Math.max(0,n-last));last=n;
    if(n>held){var q=(n-t0)/1000;tx=W*(.5+.33*Math.sin(q*.62+.4));ty=H*(.42+.17*Math.sin(q*1.05))}   /* nobody holding it: it swings on its cord */
    var k=1-Math.exp(-d/(n>held?420:70));x+=(tx-x)*k;y+=(ty-y)*k;put();requestAnimationFrame(step);
  }
  function start(){if(run||lit)return;run=1;last=t0=performance.now();requestAnimationFrame(step)}
  function aim(e){if(lit)return;var r=shop.getBoundingClientRect();tx=e.clientX-r.left;ty=e.clientY-r.top;held=performance.now()+2600;start()}
  shop.addEventListener('pointermove',aim,{passive:true});shop.addEventListener('pointerdown',aim,{passive:true});
  var seq=[[1,.15,.9,.1,.75,0],[1,.3,1,.5,0],[1,.1,.85,0]],wait=[140,520,860];
  function on(fast){
    if(lit)return;lit=true;sw.textContent='Lights off';sw.setAttribute('aria-pressed','true');hint.textContent='Come on in.';
    if(calm||!can||fast===1){veil.style.opacity=0;return}
    veil.style.opacity=0;
    zs.forEach(function(z,i){z.animate(seq[i].map(function(v){return {opacity:v,easing:'steps(1,end)'}}),{duration:[520,430,380][i],delay:wait[i],fill:'backwards'})});
  }
  function off(){lit=false;sw.textContent='Lights on';sw.setAttribute('aria-pressed','false');hint.textContent='That’s your work light. Move it around, or hit the switch.';veil.style.opacity=1;start()}
  sw.addEventListener('click',function(){lit?off():on()});
  size();x=W*.5;y=H*.42;put();addEventListener('resize',size);
  if(calm)on(1);else start();
  var auto=setInterval(function(){if(lit||scrollY>60){clearInterval(auto);on()}else if(performance.now()-t0>9000&&performance.now()>held){clearInterval(auto);on()}},250);
  addEventListener('scroll',function(){if(!lit&&scrollY>H*.12)on()},{passive:true});
  /* ---- dates. Prince George is UTC-7 all year since BC stopped changing its clocks in 2026. ---- */
  var DAY=864e5,D=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'],M=['January','February','March','April','May','June','July','August','September','October','November','December'];
  var n=new Date((+new URLSearchParams(location.search).get('t')||Date.now())-7*36e5),h=n.getUTCHours()+n.getUTCMinutes()/60,today=Date.UTC(n.getUTCFullYear(),n.getUTCMonth(),n.getUTCDate());
  function hol(t){var d=new Date(t),m=(d.getUTCMonth()+1)*100+d.getUTCDate();return m===1225||m===1226||m===101}
  function hrs(t){return new Date(t).getUTCDay()?[9,19]:[10,17]}
  var o=hrs(today);$('st').textContent=hol(today)?'Holiday hours. Call first':h<o[0]?'Opens today at '+o[0]+' am':h<o[1]?'Open now until '+(o[1]-12)+' pm':hol(today+DAY)?'Holiday hours. Call first':'Opens tomorrow at '+hrs(today+DAY)[0]+' am';
  var li=$('wk').children[(new Date(today).getUTCDay()+6)%7];li.className='on';if(hol(today))li.lastChild.nodeValue='Call first';
  for(var i=0,t=today,c=0;c<8;t+=DAY){if(t===today&&h>=o[1])continue;var d=new Date(t);c++;
    $('ds').insertAdjacentHTML('beforeend','<label><input type="radio" name="d" value="'+(t===today?'today':'on '+D[d.getUTCDay()]+', '+M[d.getUTCMonth()]+' '+d.getUTCDate())+'"><span>'+(t===today?'Today':D[d.getUTCDay()].slice(0,3))+'<b>'+d.getUTCDate()+'</b><small>'+(hol(t)?'call first':hrs(t)[0]+' to '+(hrs(t)[1]-12))+'</small></span></label>')}
  /* ---- the text writes itself ---- */
  function say(e){
    var a=document.querySelector('#ts :checked'),b=document.querySelector('#ds :checked'),m='Hi JSD, '+(a?a.value+'. ':'')+(b?(a?'Can I bring it in ':'can I bring my vehicle in ')+b.value+'?':(a?'When can I bring it in?':'when can I bring my vehicle in?'));
    $('msg').textContent=m;qa('[data-sms]').forEach(function(l){l.href='sms:+17788901836?&body='+encodeURIComponent(m)});
    if(e&&e.target.name==='y'&&innerWidth<=820)setTimeout(function(){$('pn').scrollIntoView({block:'start',behavior:calm?'auto':'smooth'})},260);
  }
  $('ask').addEventListener('change',say);say();
})();
</script>
<script src="https://jaxsonkks.github.io/demos/track.js" defer></script>
</body>
</html>'''
html=head+'''<link rel="preload" href="i/shop-m.webp" as="image" media="(max-width:820px)"><link rel="preload" href="i/shop.webp" as="image" media="(min-width:821px)"><link rel="preload" href="i/veil.webp" as="image">
<style>'''+css+'</style>\n</head>\n<body>'+body
for a,b in(('TILES',tiles),('TAG',tag),('GM',gm),('REV',rev)):html=html.replace(a,b)
open('/home/claude/demos/mainfront/jsd/index.html','w').write(html)
