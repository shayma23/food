// ---- living paper and living flowers (WebGL) ----
const GLV='attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}';
function glx(c,fs,src,onload){const g=c.getContext('webgl',{alpha:true,premultipliedAlpha:true,antialias:false});if(!g)return null;const P=g.createProgram();for(const[t,s]of[[g.VERTEX_SHADER,GLV],[g.FRAGMENT_SHADER,'precision highp float;'+fs]]){const h=g.createShader(t);g.shaderSource(h,s);g.compileShader(h);if(!g.getShaderParameter(h,g.COMPILE_STATUS)){console.error(g.getShaderInfoLog(h));return null}g.attachShader(P,h)}
g.linkProgram(P);g.useProgram(P);g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.bindAttribLocation(P,0,'p');g.vertexAttribPointer(g.getAttribLocation(P,'p'),2,g.FLOAT,false,0,0);
const L={},u=n=>L[n]??(L[n]=g.getUniformLocation(P,n)),im=new Image();im.onload=()=>{g.bindTexture(g.TEXTURE_2D,g.createTexture());g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,true);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!c.dataset.raw);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,im);
const pot=im.width==im.height&&!(im.width&im.width-1);if(pot)g.generateMipmap(g.TEXTURE_2D);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,pot?g.LINEAR_MIPMAP_LINEAR:g.LINEAR);for(const w of[g.TEXTURE_WRAP_S,g.TEXTURE_WRAP_T])g.texParameteri(g.TEXTURE_2D,w,pot?g.REPEAT:g.CLAMP_TO_EDGE);onload()};im.src=src;return{g,u}}
// gift-wrapping paper: real grain + embossed lattice, light travels with time, scroll and phone tilt
const tilt={x:0,y:0};addEventListener('deviceorientation',e=>{if(e.gamma!=null){tilt.x=Math.max(-1,Math.min(1,e.gamma/35));tilt.y=Math.max(-1,Math.min(1,(e.beta-45)/35))}});
const loops=[];
{const c=$('#paper');c.dataset.raw=1;let ok=false;const X=glx(c,`varying vec2 v;uniform sampler2D t;uniform vec2 r;uniform float k,T,S;uniform vec2 q;
void main(){vec2 px=vec2(v.x*r.x,(1.-v.y)*r.y)/k;vec4 m=texture2D(t,px/vec2(168.,-168.));vec2 n=m.rg*2.-1.;n.y=-n.y;float gr=(m.b-.5)*2.;
vec2 w=px/390.;float a=w.x*.75+w.y*1.05-S*.0016+q.x*.7+q.y*.5;
float s1=sin(a*2.6-T*.33+.6*sin(w.y*1.7+T*.17)),s2=sin(a*1.35+w.x*1.2+T*.21+1.7);
float li=.55*s1+.45*s2;float sh=smoothstep(.35,1.,li);
vec3 col=mix(vec3(.915,.892,.842),vec3(.985,.972,.945),smoothstep(-1.,.55,li));col=mix(col,vec3(1.,.998,.988),sh*.8);
float e=dot(n,normalize(vec2(.7+q.x,.8+q.y)));col+=e*(.045+.075*sh)*vec3(1.,.97,.88);
float ln=length(n);col=mix(col,vec3(.86,.75,.52),ln*(.07+.17*smoothstep(-.1,.8,s1)));
col+=gr*(.013+.03*sh);col+=step(.62,gr)*(gr-.62)*sh*.55;gl_FragColor=vec4(col,1.);}`,window.__paper,()=>ok=true);
if(X){const{g,u}=X;let W,H,K;const fit=()=>{K=Math.min(2,devicePixelRatio);W=c.width=c.clientWidth*K;H=c.height=c.clientHeight*K;g.viewport(0,0,W,H)};fit();addEventListener('resize',fit);
let sx=0;loops.push((t,dt)=>{if(!ok)return;sx+=(scrollY-sx)*.12;g.uniform2f(u('r'),W,H);g.uniform1f(u('k'),K);g.uniform1f(u('T'),t);g.uniform1f(u('S'),sx);g.uniform2f(u('q'),tilt.x,tilt.y);g.drawArrays(g.TRIANGLES,0,3)})}else c.remove()}
// artwork that sways, follows the finger and springs back. data-anchor: b = rooted at the bottom, e = rooted at the edges
const arts=$$('canvas.art').map(c=>{let ok=false;const A=c.dataset.anchor,X=glx(c,`varying vec2 v;uniform sampler2D t;uniform float T,R,G,Z,I;uniform vec4 f[3];
void main(){float y=v.y*R;vec2 p=vec2((v.x-.5)*.965+.5,v.y*R/I);
float ed=min(min(p.x,1.-p.x),min(p.y,1.-p.y)*R);float am=${A=='b'?'smoothstep(.0,.55,y)*.010+.0035':'smoothstep(.01,.22,ed)*.0065'};am*=Z;
vec2 d=vec2(sin(T*1.05+p.x*5.+y*3.)+.55*sin(T*1.9+p.x*11.-y*6.),.55*sin(T*1.3+p.x*8.+1.)+.3*sin(T*2.3+y*13.))*am;
for(int i=0;i<3;i++){vec2 o=vec2(p.x,y)-f[i].xy;float w=exp(-dot(o,o)/.022);d+=f[i].zw*w*${A=='b'?'smoothstep(-.02,.12,y)':'smoothstep(0.,.05,ed)'};}
vec2 s=p-vec2(d.x,d.y/I);vec4 c=texture2D(t,s);if(s.y>.998)c*=0.;
float h=${A=='b'?'y/R*.75+.25*abs(p.x-.5)':'min(p.x,1.-p.x)*1.5+.25*abs(sin(p.y*6.))'};c*=smoothstep(h-.02,h+.16,G*1.25);gl_FragColor=c;}`,window['__'+c.dataset.src],()=>{ok=true});const asp=+c.dataset.asp;
if(!X)return c.style.background=`url(${window['__'+c.dataset.src]}) bottom/100% auto no-repeat`,null;const{g,u}=X,F=[0,1,2].map(()=>({x:-9,y:0,dx:0,dy:0,vx:0,vy:0,tx:0,ty:0}));let W=0,H=0,gr=0,vis=false,gust=0;const o={c,F,grow:false,gust:v=>gust=v,vis:()=>vis};
new IntersectionObserver(e=>{vis=e[0].isIntersecting;if(e[0].intersectionRatio>.12)o.grow=true},{threshold:[0,.12,.3]}).observe(c);
loops.push((t,dt)=>{if(!vis||!ok)return;const K=Math.min(2.5,devicePixelRatio),w=Math.round(c.clientWidth*K),h=Math.round(c.clientHeight*K);if(w!=W||h!=H){W=c.width=w;H=c.height=h;g.viewport(0,0,W,H)}
if(o.grow)gr=calm?1:Math.min(1,gr+dt/2.4);gust*=Math.exp(-dt*1.1);const S=Math.min(dt,.033);for(const q of F){q.vx+=((q.tx-q.dx)*95-q.vx*7)*S;q.vy+=((q.ty-q.dy)*95-q.vy*7)*S;q.dx+=q.vx*S;q.dy+=q.vy*S;q.tx*=Math.exp(-dt*5);q.ty*=Math.exp(-dt*5)}
g.uniform1f(u('T'),t);g.uniform1f(u('R'),H/W);g.uniform1f(u('I'),asp);g.uniform1f(u('G'),gr<1?1-Math.pow(1-gr,2.2):1);g.uniform1f(u('Z'),calm?0:1+gust);g.uniform4fv(u('f[0]'),F.flatMap(q=>[q.x,q.y,q.dx,q.dy]));g.drawArrays(g.TRIANGLES,0,3)});return o}).filter(Boolean);
let lp=null,slot=0;
const poke=(x,y,down)=>{for(const o of arts){if(!o.vis())continue;const b=o.c.getBoundingClientRect();if(x<b.left-20||x>b.right+20||y<b.top-20||y>b.bottom+20)continue;const X=(x-b.left)/b.width,Y=(b.bottom-y)/b.width,m=lp?[(x-lp.x)/b.width,-(y-lp.y)/b.width]:[0,0],cl=v=>Math.max(-.05,Math.min(.05,v));
if(down){slot=(slot+1)%3;const q=o.F[slot];q.x=X;q.y=Y;q.vy-=.5;q.vx+=(Math.random()-.5)*.7;shed(x,y,7)}else{const q=o.F[slot];if(Math.hypot(q.x-X,q.y-Y)>.16){slot=(slot+1)%3;o.F[slot].x=X;o.F[slot].y=Y}const z=o.F[slot];z.x+=(X-z.x)*.3;z.y+=(Y-z.y)*.3;z.tx=cl(z.tx+m[0]*.9);z.ty=cl(z.ty+m[1]*.9);if(Math.random()<.05)shed(x,y,1)}}lp={x,y}};
addEventListener('pointerdown',e=>{lp=null;poke(e.clientX,e.clientY,true)},{passive:true});addEventListener('pointermove',e=>poke(e.clientX,e.clientY,false),{passive:true});addEventListener('touchmove',e=>poke(e.touches[0].clientX,e.touches[0].clientY,false),{passive:true});
let ls=scrollY;addEventListener('scroll',()=>{const d=scrollY-ls;ls=scrollY;for(const o of arts)if(o.vis())for(const q of o.F){if(q.x<0){q.x=Math.random();q.y=.3}q.ty=Math.max(-.02,Math.min(.02,q.ty+d*.0002))}},{passive:true});
// one overlay for everything that flies: rounded paper squares in the four theme colours, and fallen florets
const sky=$('#dust'),sx2=sky.getContext('2d');let bits=[];const flo=['fp','fw','fg'].map(k=>{const i=new Image();i.src=window['__'+k];return i});
function shed(x,y,n){if(calm)return;for(let i=0;i<n;i++)bits.push({f:flo[Math.random()*3|0],x,y,u:(Math.random()-.5)*110,v:-30-Math.random()*80,s:9+Math.random()*8,a:Math.random()*6,w:(Math.random()-.5)*2,p:Math.random()*6,q:1,l:4.5})}
function squares(x,y,n){if(calm)return;const C=['#2f6b52','#8fae8c','#c99a3f','#e6c778','#fffaf0','#fffaf0','#e3a49b','#f1c9c1'];for(let i=0;i<n;i++){const a=-Math.PI/2+(Math.random()-.5)*2.5,v=170+Math.random()*560;bits.push({c:C[i%8],x,y,u:Math.cos(a)*v,v:Math.sin(a)*v,s:5+Math.random()*6,a:Math.random()*6,w:(Math.random()-.5)*6,p:Math.random()*6,q:2+Math.random()*4,l:6})}}
loops.push((t,dt)=>{if(!bits.length)return;const K=Math.min(2,devicePixelRatio),W=innerWidth,H=innerHeight;if(sky.width!=(W*K|0)||sky.height!=(H*K|0)){sky.width=W*K;sky.height=H*K}const x=sx2;x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,sky.width,sky.height);const d=Math.min(dt,.04);
for(const b of bits){const k=Math.exp(-d*(b.c?1.9:1.2));b.u*=k;b.v=b.v*k+(b.c?150:62)*d;b.x+=(b.u+Math.sin(t*1.7+b.p)*16)*d;b.y+=b.v*d;b.a+=b.w*d;b.p+=b.q*d;b.l-=d;const fl=.25+.75*Math.abs(Math.cos(b.p));x.setTransform(K,0,0,K,b.x*K,b.y*K);x.rotate(b.a);x.scale(1,b.c?fl:.75+.25*fl);x.globalAlpha=Math.max(0,Math.min(1,b.l));
if(b.c){x.shadowColor='#6b5a3055';x.shadowBlur=3*K;x.shadowOffsetY=1.5*K;x.fillStyle=b.c;x.beginPath();x.roundRect?x.roundRect(-b.s/2,-b.s/2,b.s,b.s,b.s*.3):x.rect(-b.s/2,-b.s/2,b.s,b.s);x.fill();x.shadowColor='transparent'}else if(b.f.width)x.drawImage(b.f,-b.s,-b.s,b.s*2,b.s*2)}
bits=bits.filter(b=>b.l>0&&b.y<H+30);if(!bits.length){x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,sky.width,sky.height)}});
{let p=0;const f=n=>{const t=n/1e3,dt=Math.min(.1,t-p);p=t;for(const l of loops)l(t%2000,dt);if(!calm||t<8)requestAnimationFrame(f)};requestAnimationFrame(f)}
