(function(R){var _=`#version 300 es
in vec2 p;void main(){gl_Position=vec4(p,0.,1.);}`,D=`#version 300 es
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
}`;R.Door=function(g,u){var e=g.getContext("webgl2",{alpha:!0,premultipliedAlpha:!0,antialias:!1,preserveDrawingBuffer:!0,powerPreference:"low-power"});if(!e)return null;function P(r,o){var t=e.createShader(r);return e.shaderSource(t,o),e.compileShader(t),e.getShaderParameter(t,e.COMPILE_STATUS)?t:(u.debug&&console.error(e.getShaderInfoLog(t)),null)}var A=P(e.VERTEX_SHADER,_),w=P(e.FRAGMENT_SHADER,D);if(!A||!w)return null;var p=e.createProgram();if(e.attachShader(p,A),e.attachShader(p,w),e.linkProgram(p),!e.getProgramParameter(p,e.LINK_STATUS))return null;e.useProgram(p),e.bindBuffer(e.ARRAY_BUFFER,e.createBuffer()),e.bufferData(e.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),e.STATIC_DRAW);var b=e.getAttribLocation(p,"p");e.enableVertexAttribArray(b),e.vertexAttribPointer(b,2,e.FLOAT,!1,0,0);var n={};"R E A H G L V K B S C N".split(" ").forEach(function(r){n[r]=e.getUniformLocation(p,r)}),e.uniform1i(n.S,0),e.uniform1i(n.C,1),e.uniform1i(n.N,2);function y(r,o){var t=e.createTexture();return e.activeTexture(e.TEXTURE0+r),e.bindTexture(e.TEXTURE_2D,t),e.texParameteri(e.TEXTURE_2D,e.TEXTURE_WRAP_S,e.CLAMP_TO_EDGE),e.texParameteri(e.TEXTURE_2D,e.TEXTURE_WRAP_T,e.CLAMP_TO_EDGE),e.texParameteri(e.TEXTURE_2D,e.TEXTURE_MIN_FILTER,o?e.LINEAR_MIPMAP_LINEAR:e.LINEAR),e.texParameteri(e.TEXTURE_2D,e.TEXTURE_MAG_FILTER,e.LINEAR),e.texImage2D(e.TEXTURE_2D,0,e.RGBA,1,1,0,e.RGBA,e.UNSIGNED_BYTE,new Uint8Array([0,0,0,0])),o&&e.generateMipmap(e.TEXTURE_2D),t}y(0,1),y(1,0),y(2,1);var c={a:0,lx:0,ly:0,v:[.05,.05,.05],under:1,level:1};function E(r,o){var t=document.createElement("canvas");return t.width=r,t.height=o,t}var F={state:c,site:function(r){var o=r.naturalWidth||r.width,t=Math.min(r.naturalHeight||r.height,o*2.164),a=E(256,554),v=a.getContext("2d");v.drawImage(r,0,0,o,t,0,0,256,554),e.activeTexture(e.TEXTURE0),e.texImage2D(e.TEXTURE_2D,0,e.RGBA,e.RGBA,e.UNSIGNED_BYTE,u.keep?(function(){var x=E(780,1688);return x.getContext("2d").drawImage(r,0,0,o,t,0,0,780,1688),x})():a),e.generateMipmap(e.TEXTURE_2D);var i=E(8,10),f=i.getContext("2d",{willReadFrequently:!0});f.imageSmoothingQuality="high";var h=E(32,40),s=h.getContext("2d");s.imageSmoothingQuality="high",s.drawImage(a,0,0,32,40),f.drawImage(h,0,0,8,10),e.activeTexture(e.TEXTURE1),e.texImage2D(e.TEXTURE_2D,0,e.RGBA,e.RGBA,e.UNSIGNED_BYTE,i);var d=f.getImageData(0,0,8,10).data,l=[0,0,0],m;for(m=0;m<d.length;m++)m%4<3&&(l[m%4]+=Math.pow(d[m]/255,2)/80);c.v=l;var T=.3*l[0]+.6*l[1]+.1*l[2];c.level=Math.min(3.4,Math.max(.95,.34/Math.pow(T+.012,.62)))},name:function(r){var o=E(512,1108),t=o.getContext("2d");if(r=(r||"").trim(),r){var a=r.split(" "),v=[r];if(r.length>13&&a.length>1){var i=1e9,f;for(f=1;f<a.length;f++){var h=a.slice(0,f).join(" "),s=a.slice(f).join(" "),d=Math.max(h.length,s.length);d<i&&(i=d,v=[h,s])}}t.save(),t.translate(256,554),t.rotate(-Math.PI/2),t.fillStyle="#fff",t.textAlign="center",t.textBaseline="middle";var l=v.length>1?190:250,m=function(x){return"640 "+x+"px Mf,Arial,sans-serif"};t.font=m(l),"letterSpacing"in t&&(t.letterSpacing="-6px"),"wordSpacing"in t&&(t.wordSpacing="26px");var T=Math.max.apply(0,v.map(function(x){return t.measureText(x).width}));l=Math.min(l,l*960/T),t.font=m(l),v.forEach(function(x,M){t.fillText(x,0,(M-(v.length-1)/2)*l*1.02+l*.04-(v.length>1?16:0))}),t.restore()}e.activeTexture(e.TEXTURE2),e.pixelStorei(e.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!0),e.texImage2D(e.TEXTURE_2D,0,e.RGBA,e.RGBA,e.UNSIGNED_BYTE,o),e.pixelStorei(e.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!1),e.generateMipmap(e.TEXTURE_2D)},angle:function(r){c.a=r},look:function(r,o){c.lx=r,c.ly=o},draw:function(r){var o=g.clientWidth,t=g.clientHeight,a=u.rect(o,t),v=R.devicePixelRatio||1,i=u.scale||(r?Math.min(2,Math.max(1.5,v)):Math.min(1.25,v)),f=r?34e5:13e5;!u.scale&&o*t*i*i>f&&(i=Math.sqrt(f/(o*t)));var h=Math.round(o*i),s=Math.round(t*i);(g.width!==h||g.height!==s)&&(g.width=h,g.height=s),e.viewport(0,0,h,s);var d=u.eye(o,t,a);e.uniform4f(n.R,a.x*i,(a.y+a.h)*i,a.w*i,s),e.uniform3f(n.E,d.x+c.lx*.42,d.y+c.ly*.22,d.z),e.uniform1f(n.A,c.a*Math.PI/180),e.uniform1f(n.H,a.h/a.w),e.uniform1f(n.G,c.under*c.level),e.uniform1f(n.L,c.level),e.uniform3fv(n.V,c.v),e.uniform1f(n.K,u.keep?1:0),e.uniform2f(n.B,h,(u.fade||0)*h),e.drawArrays(e.TRIANGLES,0,3)}};return F}})(window);
