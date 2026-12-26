// ---- opening confetti ----
const loops=[];
// one overlay for everything that flies: rounded paper squares in the four theme colours
const sky=$('#dust'),sx2=sky.getContext('2d');let bits=[];
function squares(x,y,n){if(calm)return;const C=['#2f6b52','#8fae8c','#c99a3f','#e6c778','#fffaf0','#fffaf0','#e3a49b','#f1c9c1'];for(let i=0;i<n;i++){const a=-Math.PI/2+(Math.random()-.5)*2.5,v=170+Math.random()*560;bits.push({c:C[i%8],x,y,u:Math.cos(a)*v,v:Math.sin(a)*v,s:5+Math.random()*6,a:Math.random()*6,w:(Math.random()-.5)*6,p:Math.random()*6,q:2+Math.random()*4,l:6})}}
loops.push((t,dt)=>{if(!bits.length)return;const K=Math.min(2,devicePixelRatio),W=innerWidth,H=innerHeight;if(sky.width!=(W*K|0)||sky.height!=(H*K|0)){sky.width=W*K;sky.height=H*K}const x=sx2;x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,sky.width,sky.height);const d=Math.min(dt,.04);
for(const b of bits){const k=Math.exp(-d*(b.c?1.9:1.2));b.u*=k;b.v=b.v*k+(b.c?150:62)*d;b.x+=(b.u+Math.sin(t*1.7+b.p)*16)*d;b.y+=b.v*d;b.a+=b.w*d;b.p+=b.q*d;b.l-=d;const fl=.25+.75*Math.abs(Math.cos(b.p));x.setTransform(K,0,0,K,b.x*K,b.y*K);x.rotate(b.a);x.scale(1,b.c?fl:.75+.25*fl);x.globalAlpha=Math.max(0,Math.min(1,b.l));
if(b.c){x.shadowColor='#6b5a3055';x.shadowBlur=3*K;x.shadowOffsetY=1.5*K;x.fillStyle=b.c;x.beginPath();x.roundRect?x.roundRect(-b.s/2,-b.s/2,b.s,b.s,b.s*.3):x.rect(-b.s/2,-b.s/2,b.s,b.s);x.fill();x.shadowColor='transparent'}}
bits=bits.filter(b=>b.l>0&&b.y<H+30);if(!bits.length){x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,sky.width,sky.height)}});
{let p=0;const f=n=>{const t=n/1e3,dt=Math.min(.1,t-p);p=t;for(const l of loops)l(t%2000,dt);if(!calm||t<8)requestAnimationFrame(f)};requestAnimationFrame(f)}
