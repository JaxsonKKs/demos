(function(){
var D=document,W=window,$=function(q,r){return(r||D).querySelector(q)},$$=function(q,r){return[].slice.call((r||D).querySelectorAll(q))},
 still=matchMedia('(prefers-reduced-motion:reduce)').matches,TEL='+18259772662',MAIL='mainfront.ca@gmail.com',
 S=D.documentElement.dataset.s||'s/',ease=function(x){return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
/* ---- a picture that fails to load gets two more tries, then steps aside quietly ---- */
function retry(i){if(!i||i.tagName!=='IMG'||!i.getAttribute('src')||i.src.indexOf('data:')===0)return;var n=+(i.dataset.tries||0);if(n>1){i.classList.add('gone');return}i.dataset.tries=n+1;
 setTimeout(function(){var q='retry='+(n+1),fix=function(u){return u.replace(/[?&]retry=\d/,'').replace(/^(\S+)/,function(x){return x+(x.indexOf('?')<0?'?':'&')+q})};
  if(i.parentNode&&i.parentNode.tagName==='PICTURE')$$('source',i.parentNode).forEach(function(s){if(s.srcset.indexOf(',')<0)s.srcset=fix(s.srcset)});i.src=fix(i.getAttribute('src'))},n?4000:800)}
D.addEventListener('error',function(e){retry(e.target)},true);D.addEventListener('load',function(e){if(e.target.classList)e.target.classList.remove('gone')},true);
$$('img').forEach(function(i){if(i.complete&&!i.naturalWidth&&i.getAttribute('src'))retry(i)});
/* ---- the shop's name: typed on the page, or sent in a link like mainfront.ca/?shop=Joes+Tire ---- */
var clean=function(s){return String(s||'').replace(/[\u0000-\u001f<>]/g,'').replace(/\s+/g,' ').slice(0,34)},shop='',fromLink=false;
try{shop=clean(new URLSearchParams(location.search).get('shop')).trim();fromLink=!!shop;if(shop)sessionStorage.setItem('mf_shop',shop);else shop=clean(sessionStorage.getItem('mf_shop')).trim()}catch(e){}
function words(){return shop?'Hi Jaxson, this is '+shop+'. Can you build me a free sample website?':'Hi Jaxson, can you build me a free sample website? My business is called '}
function sms(m){return'sms:'+TEL+'?&body='+encodeURIComponent(m)}
function mail(m,s){return'mailto:'+MAIL+'?subject='+encodeURIComponent(s||(shop?'Free sample for '+shop:'Free sample website'))+'&body='+encodeURIComponent(m)}
function links(){$$('[data-sms]').forEach(function(a){a.href=sms(words())});$$('[data-mail]').forEach(function(a){a.href=mail(words())});try{shop?sessionStorage.setItem('mf_shop',shop):sessionStorage.removeItem('mf_shop')}catch(e){}}
links();
/* phones open the message app with everything written; computers get it to email or copy */
function send(form,m,sub){var b=$('.msg',form.parentNode);if(matchMedia('(pointer:coarse)').matches){location.href=sms(m);return}
 $('.mt',b).textContent=m;$('[data-em]',b).href=mail(m,sub);b.hidden=false;var c=$('[data-cp]',b);c.textContent='Copy it';
 c.onclick=function(){var ok=function(){c.textContent='Copied';setTimeout(function(){c.textContent='Copy it'},1800)},no=function(){c.textContent='Select it above'};navigator.clipboard?navigator.clipboard.writeText(m).then(ok,no):no()}}

/* ---- menu ---- */
var mb=$('.mb'),menu=$('.menu');
if(mb){var set=function(o){D.body.classList.toggle('mo',o);mb.setAttribute('aria-expanded',o);mb.textContent=o?'Close':'Menu';menu.inert=!o;$$('main,.end,.bar').forEach(function(e){e.inert=o})};set(false);
 mb.onclick=function(){set(!D.body.classList.contains('mo'))};addEventListener('keydown',function(e){if(e.key==='Escape'&&D.body.classList.contains('mo')){set(false);mb.focus()}});
 menu.addEventListener('click',function(e){if(e.target.closest('a'))set(false)});matchMedia('(min-width:1020px)').addEventListener('change',function(){set(false)})}
/* ---- call bar on phones: away while a big call button is already on screen ---- */
var bar=$('.bar');if(bar&&'IntersectionObserver'in W){var seen=new Set(),io=new IntersectionObserver(function(es){es.forEach(function(e){e.isIntersecting?seen.add(e.target):seen.delete(e.target)});bar.classList.toggle('up',!seen.size)});$$('[data-nobar]').forEach(function(e){io.observe(e)})}

/* ---- the big door on the home page ---- */
function anim(door,from,to,ms,each,done){if(still){door.angle(to);door.draw(true);done&&done();return}
 var t0=0,id;(function go(t){if(!t0&&t)t0=t;var x=t0?Math.min(1,(t-t0)/ms):0;door.angle(from+(to-from)*ease(x));door.draw(x>=1);each&&each(x);if(x<1)id=requestAnimationFrame(go);else done&&done()})(0);return id}
var hero=$('.hero');
if(hero){(function(){
 var cv=$('canvas',hero),way=$('.way',hero),pic=$('img',way),cap=$('.cap',hero),wide=matchMedia('(min-width:1020px)'),busy=false,want=null,cur=$('.pick button',hero);
 var door=W.Door&&Door(cv,{rect:function(){return{x:way.offsetLeft,y:way.offsetTop,w:way.offsetWidth,h:way.offsetHeight}},
  eye:function(w,h,r){return wide.matches?{x:Math.max(-1.3,(w*.5-r.x)/r.w),y:1.25,z:3.3}:{x:.3,y:1.25,z:2.9}}});
 if(!door){plain();if(shop&&fromLink)note()}
 cv.addEventListener('webglcontextlost',function(e){e.preventDefault();door=null;busy=false;plain()});
 /* no 3D here: show the still photograph of the same door instead */
 function plain(){var s=$('.still',hero)||$('.scene',hero).appendChild(D.createElement('img')),src=(cur||$('.pick button',hero)).dataset.src.replace('site-','door-');hero.classList.remove('flat');var x=way.offsetLeft,y=way.offsetTop,w=way.offsetWidth/.4125;s.className='still';s.alt='';s.src=src;s.style.cssText='width:'+w+'px;left:'+(x-w*.075)+'px;top:'+(y-w*1.4*.15)+'px';hero.classList.add('flat')}
 function esc(s){var d=D.createElement('i');d.textContent=s;return d.innerHTML}
 function note(){cap.innerHTML='<b>'+esc(shop)+'</b><br>Your website goes behind this door. <a href="'+sms(words()).replace(/&/g,'&amp;')+'">Text us and we’ll build it.</a>'}
 function show(b){cur=b;$$('.pick button',hero).forEach(function(x){x.setAttribute('aria-pressed',x===b)});cap.innerHTML=b.dataset.cap;way.href=b.dataset.url;way.setAttribute('aria-label','Open the '+b.dataset.name+' website')}
 function load(b,cb){var i=new Image();i.onerror=function(){busy=false};i.onload=function(){var f=function(){cb(i)};i.decode?i.decode().then(f,f):f()};i.src=b.dataset.src}
 function open(){busy=true;anim(door,door.state.a,104,1250,null,function(){busy=false;if(want){var w=want;want=null;swap(w)}})}
 function swap(b){show(b);if(!door){plain();return}if(busy){want=b;return}busy=true;
  load(b,function(i){door&&anim(door,door.state.a,0,door.state.a>40?520:200,null,function(){pic.src=i.src;way.style.visibility='';door.site(i);door.name(b.dataset.door);door.draw();setTimeout(open,still?0:170)})})}
 $$('.pick button',hero).forEach(function(b){b.onclick=function(){if(b!==cur||door&&door.state.a<90)swap(b)};b.addEventListener('pointerenter',function(){(new Image()).src=b.dataset.src},{once:true})});
 if(door){
  var fonts=D.fonts?D.fonts.load('640 40px Mf'):Promise.resolve();
  Promise.all([Promise.race([fonts,new Promise(function(r){setTimeout(r,1200)})]),new Promise(function(r){pic.complete&&pic.naturalWidth?r():(pic.onload=r,pic.onerror=r)}).then(function(){return pic.decode?pic.decode().catch(function(){}):0})]).then(function(){
   if(!pic.naturalWidth||!door)return;door.site(pic);pic.onload=null;
   if(shop&&fromLink){door.name(shop.toUpperCase());note();$$('.pick button',hero).forEach(function(x){x.setAttribute('aria-pressed',false)});cur=null;door.angle(0);door.draw(true);way.style.visibility='hidden';hero.classList.add('ready');return}
   door.name(cur.dataset.door);door.angle(still?104:0);door.draw(true);hero.classList.add('ready');if(!still)setTimeout(open,380)});
  /* the viewpoint drifts with the mouse, or with the scroll on a phone */
  var tx=0,ty=0,lx=0,ly=0,run=0,tick=function(){lx+=(tx-lx)*.12;ly+=(ty-ly)*.12;var on=Math.abs(tx-lx)+Math.abs(ty-ly)>.004;door&&door.look(lx,ly);if(!busy&&door)door.draw(!on);run=on?requestAnimationFrame(tick):0},kick=function(){if(!run)run=requestAnimationFrame(tick)};
  if(!still){if(matchMedia('(hover:hover)').matches)hero.addEventListener('pointermove',function(e){tx=(e.clientX/innerWidth-.5)*2;ty=-(e.clientY/innerHeight-.5)*1.2;kick()});
   else addEventListener('scroll',function(){if(scrollY<innerHeight*1.7){ty=Math.min(1.6,scrollY/innerHeight*1.4);kick()}},{passive:true})}
  var rs;W.addEventListener('resize',function(){clearTimeout(rs);rs=setTimeout(function(){door&&door.draw(true)},60)});
 }else addEventListener('resize',plain);
})()}

/* ---- your name on the door ---- */
var yours=$('.yours');
if(yours){(function(){
 var cv=$('canvas',yours),sc=$('.scene',yours),inp=$('input',yours),form=$('form',yours),door=null,ang=0,id=0;
 inp.value=shop;
 function up(){shop=clean(inp.value).trim();links();if(!door)return;door.name(shop?shop.toUpperCase():'YOUR NAME');var to=shop?13:0;door.state.under=shop?1:.35;cancelAnimationFrame(id);id=anim(door,door.state.a,to,420)}
 inp.addEventListener('input',up);
 form.addEventListener('submit',function(e){e.preventDefault();if(!clean(inp.value).trim()){inp.focus();return}up();send(form,words())});
 function start(){if(door)return;door=W.Door&&Door(cv,{fade:.12,rect:function(w,h){var b=Math.min(h*.66/2.164,w*.4);return{x:innerWidth>1019?w*.36-b*.5:w*.5-b*.62,y:h*.8-b*2.164,w:b,h:b*2.164}},eye:function(){return{x:.4,y:1.25,z:3.1}}});
  if(!door)return;sc.classList.add('on');var i=new Image();i.onload=function(){(D.fonts?D.fonts.load('640 40px Mf'):Promise.resolve()).then(up,up)};i.onload=(function(f){return function(){var g=function(){if(door){door.site(i);f()}};i.decode?i.decode().then(g,g):g()}})(i.onload);i.src=S+'site-tirebiterz.webp';
  addEventListener('resize',function(){door&&door.draw(true)});cv.addEventListener('webglcontextlost',function(){sc.classList.remove('on');cv.style.display='none';door=null})}
 if('IntersectionObserver'in W){var o=new IntersectionObserver(function(e){if(e[0].isIntersecting){o.disconnect();start()}},{rootMargin:'300px'});o.observe(sc)}else start();
})()}

/* ---- doors in the hall open as you reach them ---- */
(function(){
 var cells=$$('.door .pic');if(!cells.length)return;
 /* one small WebGL canvas films each door, so thirteen doors cost the same as one */
 if(!still&&W.Door&&'IntersectionObserver'in W){
  var gl=D.createElement('canvas'),door=null,q=[],on=false,slow=false;gl.style.cssText='position:absolute;left:-9999px;top:0;width:360px;height:504px';
  var aim=function(c){var im=$('img',c);if(!im.naturalWidth)return false;if(!door){D.body.appendChild(gl);door=Door(gl,{keep:1,fade:.07,scale:Math.min(1.5,devicePixelRatio||1),rect:function(){return{x:27,y:75.6,w:148.5,h:148.5*2.164}},eye:function(){return{x:.2,y:1.25,z:2.9}}});if(!door){slow=true;return false}}
   var k=im.naturalWidth/800,x=D.createElement('canvas');x.width=280;x.height=606;x.getContext('2d').drawImage(im,60*k,168*k,330*k,330*2.164*k,0,0,280,606);door.site(x);door.name(c.dataset.door);door.angle(4);door.draw();return true},
  /* shut it just before it scrolls into sight, then open it once enough of it is showing */
  shut=function(c){if(slow||on||c.v||c.seen||!aim(c))return;var v=c.v=D.createElement('canvas');v.width=gl.width;v.height=gl.height;v.style.objectFit='cover';v.getContext('2d').drawImage(gl,0,0);c.appendChild(v)},
  bare=function(c){var v=c.v;if(v){v.style.opacity=0;setTimeout(function(){v.remove()},260)}},
  film=function(){if(on||!q.length)return;var c=q.shift();c.seen=1;if(slow||!c.v||!aim(c)){bare(c);film();return}on=true;
   var g=c.v.getContext('2d'),n=0,t=performance.now(),cp=function(){g.drawImage(gl,0,0)};
   anim(door,4,104,620,function(){cp();if(++n===6&&performance.now()-t>420)slow=true},function(){cp();bare(c);on=false;film()})};
  var near=new IntersectionObserver(function(es){es.forEach(function(e){if(!e.isIntersecting)return;near.unobserve(e.target);var im=$('img',e.target),go=function(){var b=e.target.getBoundingClientRect();if(b.top>innerHeight*.55)shut(e.target)},f=function(){im.decode?im.decode().then(go,go):go()};im.complete?f():im.addEventListener('load',f,{once:true})})},{rootMargin:'0px 0px 260px 0px'}),
  o=new IntersectionObserver(function(es){es.forEach(function(e){if(!e.isIntersecting)return;o.unobserve(e.target);q.push(e.target);film()})},{threshold:.4});
  cells.forEach(function(c){near.observe(c);o.observe(c)});
 }
 /* rest a mouse on one and the page inside scrolls */
 if(matchMedia('(hover:hover)').matches)$$('.door').forEach(function(a){var p=$('.pic',a),k,im,an;
  a.addEventListener('pointerenter',function(){if(!k){k=D.createElement('span');k.className='peek';im=new Image();im.alt='';k.appendChild(im);p.appendChild(k)}
   var go=function(){if(!a.matches(':hover'))return;k.classList.add('on');if(still)return;var d=im.offsetHeight-k.offsetHeight;an=im.animate([{transform:'none'},{transform:'translateY('+-d+'px)'}],{duration:d*13,delay:350,fill:'both',easing:'linear'})};
   if(!im.src){im.onload=go;im.src=p.dataset.long}else if(im.complete)go()});
  a.addEventListener('pointerleave',function(){if(k){k.classList.remove('on');setTimeout(function(){an&&!a.matches(':hover')&&an.cancel()},350)}})});
})();

/* ---- the text writer ---- */
$$('.tool').forEach(function(T){
 var K={barber:0,snow:0,tire:{l:'Tire shop',f:[['What size?',['205/55R16','225/65R17','275/65R18']],['How many?',['1','2','4']]],t:function(a){return'Hi, do you have '+(a[1]==='1'?'a used tire':a[1]+' used tires')+' in '+a[0]+'?'},d:[1,2]},
  barber:{l:'Barber',f:[['On the sides?',['0','1','2','3']],['On top?',['4','8','Scissors']]],t:function(a){return'Hi, can I come in for a '+a[0]+' on the sides and '+(a[1]==='Scissors'?'scissors':'a'+(a[1]==='8'?'n ':' ')+a[1])+' on top?'},d:[2,2]},
  snow:{l:'Snow removal',f:[['Which driveway?',['Single','Double','Long']],['And the walk?',['Yes','No']]],t:function(a){return'Hi, what would it cost to clear a '+a[0].toLowerCase()+' driveway'+(a[1]==='Yes'?' and the front walk':'')+'?'},d:[1,0]}};
 var tabs=$('.tabs',T),F=$('.flds',T),out=$('.mt',T),now='barber';
 function write(){out.textContent=K[now].t($$('input:checked',F).map(function(i){return i.value}))}
 function draw(){var k=K[now];$$('button',tabs).forEach(function(b){var s=b.dataset.k===now;b.setAttribute('aria-selected',s);b.tabIndex=s?0:-1});
  F.innerHTML=k.f.map(function(f,i){return'<fieldset><legend>'+f[0]+'</legend><div class="opts">'+f[1].map(function(o,j){return'<label><input type="radio" name="'+T.id+i+'" value="'+o+'"'+(j===k.d[i]?' checked':'')+'><span>'+o+'</span></label>'}).join('')+'</div></fieldset>'}).join('');write()}
 tabs.innerHTML=Object.keys(K).map(function(k){return'<button type="button" role="tab" aria-controls="'+T.id+'-p" data-k="'+k+'">'+K[k].l+'</button>'}).join('');
 tabs.addEventListener('click',function(e){var b=e.target.closest('button');if(b){now=b.dataset.k;draw()}});
 tabs.addEventListener('keydown',function(e){var n=Object.keys(K),i=n.indexOf(now)+(e.key==='ArrowRight'?1:e.key==='ArrowLeft'?-1:0);if(n[i]&&n[i]!==now){now=n[i];draw();$('[aria-selected=true]',tabs).focus();e.preventDefault()}});
 F.addEventListener('change',write);draw();
});

/* ---- the open sign ---- */
var sg=$('.sign');if(sg){(function(){
 var a=$('#so'),b=$('#sc'),o=$('output',sg),h=function(x){x=+x;var m=x%1?':30':'';x=Math.floor(x);return(x%12||12)+m+(x<12||x===24?' am':' pm')};
 function f(sel,lo,hi,d){for(var x=lo;x<=hi;x+=.5){var p=D.createElement('option');p.value=x;p.textContent=h(x);if(x===d)p.selected=true;sel.appendChild(p)}}f(a,5,12,8);f(b,13,23.5,17.5);
 function say(){var d=new Date,n=d.getHours()+d.getMinutes()/60,s=+a.value,c=+b.value;o.textContent=n<s?'Closed. Opens at '+h(s)+'.':n>=c?'Closed. Opens tomorrow at '+h(s)+'.':c-n<=.5?'Open, but only till '+h(c)+'.':'Open now, until '+h(c)+'.'}
 a.onchange=b.onchange=say;say();setInterval(say,20000)
})()}

/* ---- the first year, added up ---- */
var yr=$('.year');if(yr){var tot=$('.tot',yr),how=$('.how',yr),was=1100;$$('input',yr).forEach(function(i){i.addEventListener('change',function(){var care=$('input:checked',yr).value==='care',to=care?1100:500,t0=0;how.textContent=how.dataset[care?'care':'own'];
 if(still){tot.textContent='$'+to.toLocaleString('en-CA');was=to;return}var from=was;was=to;requestAnimationFrame(function go(t){t0=t0||t;var x=Math.min(1,(t-t0)/450);tot.textContent='$'+Math.round((from+(to-from)*ease(x))/10*1)*10;if(x<1&&was===to)requestAnimationFrame(go);else tot.textContent='$'+was.toLocaleString('en-CA')})})})}

/* ---- contact form ---- */
var cf=$('#write');if(cf){var nm=$('#c-shop');nm.value=shop;var ch=$$('input,select,textarea',cf);
 function letter(){var v=function(i){return clean2($('#'+i).value)},s=v('c-shop'),k=v('c-kind'),u=v('c-site'),x=v('c-more');return'Hi Jaxson, this is '+(s||'(business name)')+(k?', '+(/^[aeiou]/i.test(k)?'an ':'a ')+k.toLowerCase():'')+'. Can you build me a free sample website?'+(u?' My site now is '+u+'.':'')+(x?' '+x:'')}
 function clean2(s){return String(s||'').replace(/[<>]/g,'').replace(/\s+/g,' ').trim().slice(0,400)}
 cf.addEventListener('submit',function(e){e.preventDefault();if(!nm.value.trim()){nm.focus();return}shop=clean(nm.value).trim();links();send(cf,letter(),'Free sample for '+shop)})}
})();
