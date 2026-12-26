/* The red door. One small WebGL2 shader, no library.
   A dark room, a doorway in the far wall, and a red door on its hinge. Whatever site is behind the door is the
   only light in the room, so its colours land on the floor and on the door. The doorway itself is left
   transparent: the page puts a normal, sharp <img> of the site behind the canvas.

   var d = Door(canvas, {rect: fn -> {x,y,w,h} of the doorway in CSS px inside the canvas, eye:{x,y,z}});
   d.site(img)   light the room with this picture      d.name(text)  letter the front of the door
   d.angle(deg)  0 shut, about 104 open                d.look(x,y)   nudge the viewpoint, -1..1
   d.draw(sharp) render now                                                                          */
(function(w){
var VS='#version 300 es\nin vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
var FS=`#version 300 es
precision highp float;
uniform vec4 R;      /* doorway in device px: left, floor line, width, canvas height */
uniform vec3 E;      /* eye, in doorway widths */
uniform float A,H,G,L; /* door angle, doorway height, light under a shut door, light level */
uniform sampler2D S,C,N;  /* the site, its colours as a small grid, the lettering */
uniform vec3 V;      /* average colour of the site */
uniform float K;     /* 1 = opaque: paint the site too */
uniform vec2 B;      /* canvas width, and how far in from its edges the light dies away (0 = it doesn't) */
out vec4 o;
const float T=.045;          /* door thickness */
const vec3 RED=vec3(.62,.012,.028);
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
/* the door is a thin box: hinge at (1,y,0), running along D, thickness along M (towards the lit side) */
vec3 D,M;
/* returns distance; face: 1 lit side, 2 front, 3 edge, 0 miss. q = position on the door (0..1 from hinge, height) */
float leaf(vec3 a,vec3 d,out int face,out vec2 q){
  face=0;q=vec2(0);vec3 b=a-vec3(1,0,0);
  float du=dot(d,D),dv=dot(d,M),bu=dot(b,D),bv=dot(b,M);
  vec3 lo=vec3(0.,.010,-T),hi=vec3(1.004,H+.004,0.);
  vec3 bb=vec3(bu,b.y,bv),dd=vec3(du,d.y,dv);dd+=vec3(equal(dd,vec3(0)))*1e-6;
  vec3 t0=(lo-bb)/dd,t1=(hi-bb)/dd,mn=min(t0,t1),mx=max(t0,t1);
  float n=max(max(mn.x,mn.y),mn.z),f=min(min(mx.x,mx.y),mx.z);
  if(n>f||n<1e-3)return 1e9;
  q=(bb+dd*n).xy;
  if(mn.z>=mn.x&&mn.z>=mn.y)face=dv<0.?1:2;else face=3;
  return n;
}
vec3 site(vec2 p,float lod){vec2 u=vec2(p.x,1.-p.y/H);
  vec2 e=smoothstep(vec2(0),vec2(.012+.05*lod*.2),u)*smoothstep(vec2(0),vec2(.012+.05*lod*.2),1.-u);
  if(u.x<-.3||u.x>1.3||u.y<-.3||u.y>1.3)return vec3(0);
  vec3 c=textureLod(S,clamp(u,0.,1.),lod+K*1.6).rgb;return c*c*e.x*e.y;}
/* light arriving at P (surface normal n) from the doorway */
vec3 lit(vec3 P,vec3 n,bool self,float j){
  vec3 s=vec3(0);const int NX=9,NY=5;
  for(int iy=0;iy<NY;iy++)for(int ix=0;ix<NX;ix++){
    vec2 u=(vec2(ix,iy)+vec2(j,fract(j*7.3+float(ix)*.618)))/vec2(NX,NY);
    vec3 c=vec3(u.x,u.y*H,0.),v=c-P;float r2=dot(v,v),r=sqrt(r2);
    float g=max(dot(n,v),0.)*max(P.z,0.)/(r2*r2+.02);
    if(g<=0.)continue;
    if(!self){int f;vec2 q;float t=leaf(P,v,f,q);if(t<.999)continue;}
    vec3 k=texture(C,vec2(u.x,1.-u.y)).rgb;s+=k*k*g;
  }
  return s*H/float(NX*NY)*L;
}
vec3 paint(int face,vec2 q,vec3 P,vec3 d,float j,bool deep){
  float open=smoothstep(0.,.5,A);
  if(face==3)return RED*(.10+.9*dot(lit(P+D*.01,D,true,j),vec3(.33)));
  vec3 n=face==1?M:-M;
  vec3 col;
  if(face==1){
    vec3 e=lit(P+n*.004,n,true,j);
    col=RED*e*2.5+vec3(.020)*e;
    vec3 rd=reflect(d,n);
    if(rd.z<0.){vec3 h=P+rd*(-P.z/rd.z);float fr=.05+.5*pow(1.-abs(dot(d,n)),4.);
      col+=site(h.xy,3.6+1.2*length(h-P))*fr*L*(h.y>0.?1.:0.);}
    col+=RED*(.075+.05*q.y/H);
  }else{
    /* the front of the door, lit by a soft lamp behind the viewer */
    float lamp=.34+.30*smoothstep(-.2,1.1,q.y/H)-.10*q.x;
    col=RED*lamp*(.35+.65*abs(dot(n,normalize(E-P))));
    float t=texture(N,vec2(1.-q.x,1.-q.y/H)).a;
    col=mix(col,vec3(.86,.85,.83)*(lamp+.28),t);
  }
  /* a round knob, like the one in the logo */
  vec2 k=q-vec2(.885,H*.485);float r=length(k);
  float b=1.-smoothstep(.030,.034,r);
  if(b>0.){vec2 m=k/.034;vec3 kn=normalize(vec3(m,sqrt(max(0.,1.-dot(m,m)))));
    float sp=pow(max(0.,dot(kn,normalize(vec3(face==1?.55:-.35,.6,.55)))),18.);
    vec3 kc=vec3(.006)+(face==1?V*L*.5:vec3(.45))*sp+vec3(.02)*kn.y;col=mix(col,kc,b);}
  else if(r<.09)col*=mix(.55,1.,smoothstep(.034,.09,r));
  return col;
}
vec3 wall(vec2 p){
  vec2 c=vec2(clamp(p.x,0.,1.),clamp(p.y,0.,H));float d=length(p-c);
  vec3 col=vec3(.0022,.0019,.0019);
  col+=V*L*.010*exp(-d*2.2)*smoothstep(.02,.9,A);
  /* steel frame */
  float f=step(d,.030)*step(0.,p.y);
  col=mix(col,vec3(.010,.0095,.0095)+V*L*.035*smoothstep(.030,.0,d)*smoothstep(.02,.9,A),f);
  return col;
}
/* a lamp in the room behind throws the site's colours through the doorway, like stained glass */
vec3 beam(vec3 F,float j){
  if(A<.02)return vec3(0);
  vec3 Q=vec3(.66,2.75,-1.7),v=Q-F;float k=F.z/(F.z+1.7);vec3 p=F+v*k;
  float s=.03+.055*F.z;float e=smoothstep(-s,s,p.x)*smoothstep(-s,s,1.-p.x)*smoothstep(-.01,.03,p.y)*smoothstep(-s*2.,s*2.,H-p.y);
  if(e<=0.)return vec3(0);
  float sh=0.;for(int i=0;i<4;i++){vec3 w=v+vec3((float(i)+j-2.)*.16,0,0);int f;vec2 q;float t=leaf(F,w,f,q);sh+=t<k?0.:.25;}
  vec3 c=textureLod(S,vec2(clamp(p.x,.03,.97),1.-clamp(p.y/H,.03,.97)),4.6+K*1.6).rgb;
  return c*c*e*sh*L/(1.+F.z*F.z*.55);
}
vec3 ground(vec3 F,vec3 d,float j){
  vec3 e=lit(F,vec3(0,1,0),false,j);
  float g=vn(F.xz*vec2(3.,5.))*.5+vn(F.xz*vec2(23.,31.))*.3+vn(F.xz*vec2(90.,110.))*.2;
  vec3 col=vec3(.0030,.0027,.0027)+e*(.070+.050*g)+beam(F,j)*(.20+.13*g);
  /* a line of light under a shut door */
  float shut=1.-smoothstep(.0,.14,A);
  if(shut>0.){float x=smoothstep(-.10,.10,F.x)*smoothstep(1.10,.90,F.x);col+=V*G*shut*x*(.55*exp(-F.z*16.)+.10*exp(-F.z*3.2));}
  /* polished: mirror the wall, the site and the door, softer further away */
  vec3 r=vec3(d.x,-d.y,d.z);r.x+=(g-.5)*.030;r.z+=0.;
  float fr=.045+.42*pow(1.-abs(normalize(d).y),3.2);
  int f;vec2 q;float t=leaf(F,r,f,q);
  float tw=r.z<0.?-F.z/r.z:1e9;
  if(f>0&&t<tw){vec3 P=F+r*t;col+=paint(f,q,P,normalize(r),j,false)*fr*exp(-P.y*.55);}
  else if(tw<1e8){vec3 P=F+r*tw;if(P.x>-.4&&P.x<1.4&&P.y<H+.4)col+=site(P.xy,1.2+2.6*P.y)*L*fr*exp(-P.y*.42)*1.15;}
  return col;
}
vec3 tone(vec3 c){c=c/(1.+c*.22);return pow(max(c,0.),vec3(1./2.2));}
void main(){
  vec2 px=vec2(gl_FragCoord.x,R.w-gl_FragCoord.y);
  vec3 P=vec3((px.x-R.x)/R.z,(R.y-px.y)/R.z,0.);
  D=vec3(-cos(A),0.,sin(A));M=vec3(-sin(A),0.,-cos(A));
  vec3 d=P-E;float j=ign(gl_FragCoord.xy);
  int f;vec2 q;float t=leaf(E,d,f,q);
  float tf=d.y<0.?-E.y/d.y:1e9;       /* where the ray meets the floor; the wall is always at t=1 */
  float far=min(1.,tf);
  if(f>0&&t<far){o=vec4(tone(paint(f,q,E+d*t,normalize(d),j,true)),1.);}
  else if(tf<1.){vec3 F=E+d*tf;vec3 c=ground(F,d,j);
    c=mix(c,vec3(.0022,.0019,.0019),max(smoothstep(1.0,2.5,F.z),smoothstep(2.2,5.,abs(F.x-.5))));o=vec4(tone(c),1.);}
  else if(P.x>0.&&P.x<1.&&P.y<H){o=K>.5?vec4(textureLod(S,vec2(P.x,1.-P.y/H),0.).rgb,1.):vec4(0.);if(K>.5)return;else return;}
  else o=vec4(tone(wall(P.xy)),1.);
  if(B.y>0.&&!(f>0&&t<far)){float k=smoothstep(0.,B.y,min(px.x,B.x-px.x))*smoothstep(0.,B.y,min(px.y,R.w-px.y));o.rgb=mix(tone(vec3(.0022,.0019,.0019)),o.rgb,k);}
  o.rgb+=(h2(gl_FragCoord.xy)-.5)/(K>.5?420.:230.);
}`;
w.Door=function(cv,opt){
  var gl=cv.getContext('webgl2',{alpha:true,premultipliedAlpha:true,antialias:false,preserveDrawingBuffer:true,powerPreference:'low-power'});
  if(!gl)return null;
  function sh(t,s){var x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS)){if(opt.debug)console.error(gl.getShaderInfoLog(x));return null}return x}
  var a=sh(gl.VERTEX_SHADER,VS),b=sh(gl.FRAGMENT_SHADER,FS);if(!a||!b)return null;
  var pr=gl.createProgram();gl.attachShader(pr,a);gl.attachShader(pr,b);gl.linkProgram(pr);if(!gl.getProgramParameter(pr,gl.LINK_STATUS))return null;gl.useProgram(pr);
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
  var loc=gl.getAttribLocation(pr,'p');gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,2,gl.FLOAT,false,0,0);
  var U={};'R E A H G L V K B S C N'.split(' ').forEach(function(n){U[n]=gl.getUniformLocation(pr,n)});
  gl.uniform1i(U.S,0);gl.uniform1i(U.C,1);gl.uniform1i(U.N,2);
  function tex(unit,mip){var t=gl.createTexture();gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,t);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,mip?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([0,0,0,0]));if(mip)gl.generateMipmap(gl.TEXTURE_2D);return t}
  tex(0,1);tex(1,0);tex(2,1);
  var s={a:0,lx:0,ly:0,v:[.05,.05,.05],under:1,level:1};
  function cnv(x,y){var c=document.createElement('canvas');c.width=x;c.height=y;return c}
  var me={
    state:s,
    site:function(im){
      var iw=im.naturalWidth||im.width,ih=Math.min(im.naturalHeight||im.height,iw*2.164),c=cnv(256,554),g=c.getContext('2d');g.drawImage(im,0,0,iw,ih,0,0,256,554);
      gl.activeTexture(gl.TEXTURE0);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,opt.keep?(function(){var k=cnv(780,1688);k.getContext('2d').drawImage(im,0,0,iw,ih,0,0,780,1688);return k})():c);gl.generateMipmap(gl.TEXTURE_2D);
      var q=cnv(8,10),h=q.getContext('2d',{willReadFrequently:true});h.imageSmoothingQuality='high';var m=cnv(32,40),mg=m.getContext('2d');mg.imageSmoothingQuality='high';mg.drawImage(c,0,0,32,40);h.drawImage(m,0,0,8,10);
      gl.activeTexture(gl.TEXTURE1);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,q);
      var d=h.getImageData(0,0,8,10).data,v=[0,0,0],i;for(i=0;i<d.length;i++)if(i%4<3)v[i%4]+=Math.pow(d[i]/255,2)/80;s.v=v;
      /* dark sites get a brighter lamp, bright ones a dimmer one, so every room reads */
      var y=.3*v[0]+.6*v[1]+.1*v[2];s.level=Math.min(3.4,Math.max(.95,.34/Math.pow(y+.012,.62)));
    },
    name:function(t){
      var c=cnv(512,1108),g=c.getContext('2d');t=(t||'').trim();
      if(t){var words=t.split(' '),lines=[t];
        if(t.length>13&&words.length>1){var best=1e9,k;for(k=1;k<words.length;k++){var x=words.slice(0,k).join(' '),y=words.slice(k).join(' '),m=Math.max(x.length,y.length);if(m<best){best=m;lines=[x,y]}}}
        g.save();g.translate(256,554);g.rotate(-Math.PI/2);g.fillStyle='#fff';g.textAlign='center';g.textBaseline='middle';
        var fs=lines.length>1?190:250,f=function(z){return '640 '+z+'px Mf,Arial,sans-serif'};g.font=f(fs);
        if('letterSpacing' in g)g.letterSpacing='-6px';if('wordSpacing' in g)g.wordSpacing='26px';
        var wd=Math.max.apply(0,lines.map(function(l){return g.measureText(l).width}));fs=Math.min(fs,fs*960/wd);g.font=f(fs);
        lines.forEach(function(l,i){g.fillText(l,0,(i-(lines.length-1)/2)*fs*1.02+fs*.04-(lines.length>1?16:0))});g.restore()}
      gl.activeTexture(gl.TEXTURE2);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,c);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.generateMipmap(gl.TEXTURE_2D);
    },
    angle:function(a){s.a=a},look:function(x,y){s.lx=x;s.ly=y},
    draw:function(sharp){
      var W=cv.clientWidth,Hh=cv.clientHeight,r=opt.rect(W,Hh),dpr=w.devicePixelRatio||1,
        k=opt.scale||(sharp?Math.min(2,Math.max(1.5,dpr)):Math.min(1.25,dpr)),cap=sharp?3.4e6:1.3e6;if(!opt.scale&&W*Hh*k*k>cap)k=Math.sqrt(cap/(W*Hh));
      var x=Math.round(W*k),y=Math.round(Hh*k);if(cv.width!==x||cv.height!==y){cv.width=x;cv.height=y}gl.viewport(0,0,x,y);
      var e=opt.eye(W,Hh,r);
      gl.uniform4f(U.R,r.x*k,(r.y+r.h)*k,r.w*k,y);
      gl.uniform3f(U.E,e.x+s.lx*.42,e.y+s.ly*.22,e.z);
      gl.uniform1f(U.A,s.a*Math.PI/180);gl.uniform1f(U.H,r.h/r.w);gl.uniform1f(U.G,s.under*s.level);gl.uniform1f(U.L,s.level);
      gl.uniform3fv(U.V,s.v);gl.uniform1f(U.K,opt.keep?1:0);gl.uniform2f(U.B,x,(opt.fade||0)*x);gl.drawArrays(gl.TRIANGLES,0,3);
    }
  };
  return me;
};
})(window);
