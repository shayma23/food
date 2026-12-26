# python backgrounds.py silk|paper|ink out.png width
import sys,numpy as np
from scipy.ndimage import gaussian_filter as G, zoom
from PIL import Image
kind,out,W=sys.argv[1],sys.argv[2],int(sys.argv[3]); H=W*16//9; k=W/1080
Y,X=np.mgrid[0:H,0:W].astype(np.float32)/W; rng=np.random.default_rng(5)
hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)/255
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def noise(f,seed,ox=0,oy=0):
    r=np.random.default_rng(seed); g=r.standard_normal((int(2*f)+8,int(f)+8)).astype(np.float32)
    from scipy.ndimage import map_coordinates
    return map_coordinates(g,[(Y+oy)*f+2,(X+ox)*f+2],order=3,mode='reflect')
def fbm(f,s,ox=0,oy=0,o=4): return sum(noise(f*2**i,s+i,ox,oy)*.5**i for i in range(o))
def lerp(a,b,t): return a+(b-a)*t[...,None]
def ramp(v,st):
    c=np.zeros((*v.shape,3),np.float32)+hx(st[0][1])
    for (a,_),(b,h) in zip(st,st[1:]): c=lerp(c,hx(h),ss(a,b,v))
    return c
def foil(seed=9):
    n=.5+.5*np.sin((X*1.1+Y*.8)*9+fbm(2.5,seed)*2.2)
    return ramp(n,[(0,'#8d6219'),(.45,'#c79a42'),(.8,'#f3dc9c'),(1,'#fff3cf')])
if kind=='silk':
    wx=fbm(1.1,20,o=2)*.16; wy=fbm(1.0,40,o=2)*.16
    d=(X*.62+Y*.60)+wx; e=(X*.7-Y*.5)+wy
    amp=.25+.75*ss(.28,.72,np.hypot((X-.5)*1.05,(Y-.9)*.62))
    fold=lambda p,q:(1-np.abs(np.sin(p*np.pi+q)))**1.6
    h=fold(d*3.1,e*1.6)*.055+fold(d*5.3+1,e*2.4+.6)*.022+np.sin(d*13+e*5)*.005
    h=G(h,5*k)*amp
    gy,gx=np.gradient(h*W); n=np.dstack([-gx,-gy,np.ones_like(gx)*.55]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    def L(v,p): v=np.array(v,np.float32);v/=np.linalg.norm(v); return np.clip(n@v,0,1)**p
    df=L([-.5,-.6,.8],1); sp=L([-.35,-.5,.8],16)+.6*L([.6,-.2,.7],22)
    c=ramp(df,[(0,'#0b2219'),(.55,'#1f4a38'),(1,'#3c7257')])+sp[...,None]*hx('#a9c4a4')*.34
    c+=rng.normal(0,.008,(H,W,1)); v=1-.35*ss(.5,1.15,np.hypot(X-.5,(Y-.9)*.7)); c*=v[...,None]
    # fine gold strands riding the folds
    f=foil()
    for i in range(7):
        line=(X*.62+Y*.60)+wx*1.25+.02*np.sin(e*7+i*.5)-(1.375+i*.017); g=np.hypot(*np.gradient(line))
        a=np.exp(-(line/g/(1.0*k))**2)*(.35+.65*ss(.3,.7,.5+.5*np.sin(e*5+i))); c=lerp(c,f,a*.9)
        line=(X*.62+Y*.60)+wx*1.25+.02*np.sin(e*7+i*.5)-(-.03+i*.015); g=np.hypot(*np.gradient(line)); a=np.exp(-(line/g/(1.0*k))**2); c=lerp(c,f,a*.8)
elif kind=='paper':
    r=(np.abs((X-.5)/.5)**2.6+np.abs((Y-.889)/.889)**3.2)**(1/2.8)
    f=foil(); cols=['#fbf5ea','#f4ddd2','#e6b5a6','#b9cbb2','#6f9a7c','#2f6249','#1a3f2f']
    c=np.zeros((H,W,3),np.float32)+hx(cols[0])
    grain=G(rng.standard_normal((H,W)),1*k)*.035
    for i,h in enumerate(cols[1:]):
        fld=r+ (.062*fbm(1.7,60,ox=i*.09,oy=i*.13,o=2)+.035*np.sin((X*3+Y*2.2)*2+i*.8))-(.86+i*.052)
        g=np.hypot(*np.gradient(fld)); dist=fld/np.maximum(g,1e-5); m=np.clip(dist+.5,0,1)
        sh=G(np.roll(m,(int(9*k),int(6*k)),(0,1)),13*k); c*=(1-.36*sh*(1-m))[...,None]
        body=hx(h)*(1+grain+.05*ss(0,60*k,dist)-.02)[...,None]
        c=lerp(c,body,m); rim=np.clip(dist+.5,0,1)*np.clip((3.0*k if i%2==0 else 1.3*k)-dist+.5,0,1); c=lerp(c,f,rim)
else:
    a=fbm(1.2,3,o=4); b=fbm(1.2,13,o=4); q=fbm(1.5,23,ox=a*.22,oy=b*.22,o=4); s=fbm(1.3,33,ox=q*.24,oy=a*.2,o=5)
    ctr=1-ss(.33,.70,np.hypot((X-.5)*1.25,(Y-.86)*.68)); v=.60+.27*s+.05*q; v=v*(1-ctr*.9)+ctr*.10
    c=ramp(v,[(0,'#fdf8f0'),(.24,'#f8e7dd'),(.42,'#e9b9aa'),(.56,'#cfdcc8'),(.72,'#5f8d72'),(.9,'#1f4a38')])
    c*=(1-.10*np.abs(np.sin(s*7+q*3))**6*(1-ctr))[...,None]
    f=foil()
    for lv,w in((.30,1.2),(.50,3.2),(.64,1.4),(.80,2.4)):
        g=np.hypot(*np.gradient(v)); wd=w*k*(.35+1.3*ss(-1,1.2,fbm(5,70,o=2))); al=np.exp(-((v-lv)/np.maximum(g,2e-5/k)/wd)**2); c=lerp(c,f,al*.95)
    sp=(noise(230,90)>3.05)*(1-ctr); c=lerp(c,f,np.clip(sp,0,1).astype(np.float32))
m=int(W*.03); Image.fromarray(np.uint8(np.clip(c,0,1)*255)).crop((m,m*16//9,W-m,H-m*16//9)).resize((W,H),3).save(out,quality=94)
