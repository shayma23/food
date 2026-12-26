"""Sheer flowers: petals are thin 3D sheets; every pixel sums how much petal the light passes through (as an X-ray does).
usage: python silk.py garden|climb|note|b1|b2|b3|b4 out.png"""
import numpy as np, cv2, math, sys
kind,out=sys.argv[1:3]; rng=np.random.default_rng(5)
W,H=dict(garden=(1400,1080),climb=(1100,2090),note=(800,744)).get(kind,(460,460)); D=np.zeros((H,W,3),np.float32)
C=dict(blush=(.09,.30,.27),rose=(.15,.44,.38),gold=(.09,.21,.50),ivory=(.06,.11,.21),sage=(.36,.20,.36),leaf=(.44,.26,.42))
def splat(x,y,m,col,k=1.):
    i=np.floor(x).astype(np.int32); j=np.floor(y).astype(np.int32); fx=x-i; fy=y-j; ok=(i>=0)&(i<W-1)&(j>=0)&(j<H-1); i,j,fx,fy,m=i[ok],j[ok],fx[ok],fy[ok],m[ok]
    d=np.zeros(W*H,np.float64)
    for a,b,w in((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)): d+=np.bincount((j+b)*W+i+a,w*m,W*H)
    d=cv2.GaussianBlur(d.reshape(H,W).astype(np.float32),(0,0),.7); d=2.6*(1-np.exp(-d/2.6)); D[:]+=d[...,None]*np.float32(C[col])*k
def petals(cx,cy,S,lean,elev,layers,k=1.):
    """layers: colour,count,half-angle,r(v),h(v),tip,ruffle,phase"""
    for col,n,A,r,h,tip,ruf,ph0 in layers:
        N=int(min(1000,S*3.2)); v,u=np.meshgrid(1-(1-(np.arange(N)+.5)/N)**2,((np.arange(N)+.5)/N)*2-1,indexing='ij')
        X=[];Y=[];M=[]
        for q in range(n):
            ph=ph0+q*2*math.pi/n+rng.normal(0,.06); p1,p2=rng.uniform(0,6,2); sz=rng.uniform(.93,1.07)
            half=A*(np.sin(np.pi*np.clip(v,0,1)**.62*.5)**.8)*np.clip(1-v**tip,0,1)**.5; a=ph+u*half
            edge=v**2; z_=u*half/A; w=ruf*edge*(np.sin(z_*4.2+p1)+.5*np.sin(z_*8+p2)*np.abs(z_))
            R=(r(v)+w*.8)*sz; Z=(h(v)+w*.55-.05*u*u*v)*sz
            x=R*np.cos(a); y=R*np.sin(a); sx=x; sy=-(Z*math.cos(elev)+y*math.sin(elev))
            c,s=math.cos(lean),math.sin(lean); px=cx+S*(sx*c-sy*s); py=cy+S*(sx*s+sy*c)
            # true sheet area per sample -> thickness mass
            e1=np.stack(np.gradient(np.stack([x,y,Z]),axis=1)); e2=np.stack(np.gradient(np.stack([x,y,Z]),axis=2)); ar=np.linalg.norm(np.cross(e1,e2,axis=0),axis=0)*S*S
            vein=1+.34*np.cos(u*30+3*np.sin(v*3+p1))**8*(1-v*.35)+.10*np.sin(u*95+v*6)+.55*np.exp(-(u/.045)**2)*(1-v)
            th=(.30+.32*(1-v)**1.6+.16*np.exp(-((1-np.abs(u))/.05)**2))*vein
            X.append(px.ravel());Y.append(py.ravel());M.append((ar*th).ravel())
        splat(np.concatenate(X),np.concatenate(Y),np.concatenate(M),col,k)
def tube(P,w0,w1,col='leaf',k=1.):
    P=np.asarray(P,float); n=len(P); t=np.gradient(P,axis=0); L=np.linalg.norm(t,axis=1); nx=-t[:,1]/L; ny=t[:,0]/L; w=np.linspace(w0,w1,n); q=(np.arange(40)+.5)/40*2-1
    x=P[:,0,None]+nx[:,None]*w[:,None]*q; y=P[:,1,None]+ny[:,None]*w[:,None]*q; m=(L[:,None]*w[:,None]*2/40)*(.55+.5*np.abs(q)**3); splat(x.ravel(),y.ravel(),m.ravel(),col,k)
def bez(a,b,c,d,n=900): t=np.linspace(0,1,n)[:,None]; a,b,c,d=map(np.array,(a,b,c,d)); return a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3
def leaf(x,y,L,ang,bend,w,k=1.):
    n=900; t=(np.arange(n)+.5)/n; a=ang+bend*t**1.5; px=x+np.cumsum(np.cos(a))*L/n; py=y+np.cumsum(np.sin(a))*L/n; q=(np.arange(260)+.5)/260*2-1; ww=w*np.sin(np.pi*t**.75)**.9
    fold=np.where(q>0,1,.72); X=px[:,None]-np.sin(a)[:,None]*ww[:,None]*q*fold; Y=py[:,None]+np.cos(a)[:,None]*ww[:,None]*q*fold
    m=(L/n)*(ww[:,None]*2/260)*(.42+.20*np.cos(q*42)**6+.7*np.exp(-(q/.05)**2)); splat(X.ravel(),Y.ravel(),np.broadcast_to(m,X.shape).ravel(),'leaf',k)
def dots(cx,cy,S,lean,elev,n,r,h,col='gold',k=1.):
    c,s=math.cos(lean),math.sin(lean)
    for i in range(n):
        a=rng.uniform(0,6.28); R=r*math.sqrt(rng.uniform(.05,1)); z=h*rng.uniform(.7,1.1); x=R*math.cos(a); y=-(z*math.cos(elev)+R*math.sin(a)*math.sin(elev)); p=(cx+S*(x*c-y*s),cy+S*(x*s+y*c)); tube(bez((cx,cy),(cx+(p[0]-cx)*.3,cy+(p[1]-cy)*.4),p,p,120),S*.004,S*.004,col,k); q=np.random.default_rng(i).normal(0,S*.013,(900,2)); splat(p[0]+q[:,0],p[1]+q[:,1],np.full(900,S*S*.0000022*1.0),col,k*1.1)
T=math.sin
def tulip(x,y,S,l,c,k): petals(x,y,S,l,.30,[(c,3,1.15,lambda v:.40*np.sin(np.pi*np.minimum(v*.74+.02,1))**.75,lambda v:1.05*v,5,.02,.3),(c,3,1.0,lambda v:.34*np.sin(np.pi*np.minimum(v*.76+.02,1))**.75,lambda v:.98*v,5,.02,1.35)],k)
def poppy(x,y,S,l,c,k): petals(x,y,S,l,.52,[(c,3,1.25,lambda v:.78*v**.85,lambda v:.62*v**1.5,9,.075,.2),(c,3,1.15,lambda v:.60*v**.85,lambda v:.70*v**1.35,9,.075,1.2)],k); dots(x,y,S,l,.52,26,.20,.34,'gold',k)
def cosmos(x,y,S,l,c,k): petals(x,y,S,l,1.0,[(c,8,.40,lambda v:.80*v,lambda v:.16*v**1.4,12,.03,.1)],k); dots(x,y,S,l,1.0,30,.12,.12,'gold',k)
def lotus(x,y,S,l,c,k): petals(x,y,S,l,.42,[(c,8,.42,lambda v:.86*np.sin(v*1.45),lambda v:.52*v**1.7,2.2,.012,.1),(c,8,.40,lambda v:.60*np.sin(v*1.5),lambda v:.74*v**1.4,2.2,.012,.5),(c,6,.42,lambda v:.36*np.sin(v*1.6),lambda v:.80*v**1.2,2.2,.01,.2)],k); dots(x,y,S,l,.42,20,.14,.34,'gold',k)
def bell(x,y,S,l,c,k): petals(x,y,S,l,.25,[(c,5,.72,lambda v:.36*v**.6+.10*v**4,lambda v:.8*v,4,.02,.1)],k)
F=dict(tulip=tulip,poppy=poppy,cosmos=cosmos,lotus=lotus,bell=bell)
def stand(kd,fx,hx,hy,S,c,k,z=1.):
    P=bez((fx,H+20),(fx+rng.uniform(-30,30)*z,H-(H-hy)*.4),(hx-(hx-fx)*.3+rng.uniform(-14,14)*z,hy+(H-hy)*.35),(hx,hy)); d=P[-1]-P[-40]; tube(P,(4.6*S/200+1.3)*z**.3,2.8*S/200+.9,'leaf',k); F[kd](hx,hy,S,math.atan2(d[0],-d[1]),c,k)
def grass(n,a,b,p,w0,w1):
    for i in range(n):
        x=rng.uniform(-20,W+20); e=abs(x-W/2)/(W/2); s=1 if rng.random()<.5 else -1; leaf(x,H+15,rng.uniform(a*.7,a)+b*e**p,-math.pi/2+s*rng.uniform(.02,.2),s*rng.uniform(.1,.75),rng.uniform(w0,w1),rng.uniform(.3,.7))
#  kind, foot x, head x, head y (from the top), size, colour, strength
if kind=='garden':
    for g in [('tulip',45,52,330,190,'blush',.5),('poppy',150,175,470,190,'ivory',.8),('cosmos',330,345,560,120,'blush',.5),('tulip',1350,1352,300,200,'gold',.5),('poppy',1250,1215,440,200,'blush',.5),('cosmos',1075,1050,545,125,'gold',.55),
     ('lotus',90,105,705,225,'blush',.9),('tulip',290,262,690,165,'gold',.75),('poppy',430,440,775,175,'ivory',1.),('tulip',590,578,850,150,'blush',.8),('cosmos',715,722,925,110,'gold',.85),('tulip',850,862,835,150,'ivory',1.),('poppy',985,985,765,185,'rose',.8),('tulip',1135,1150,655,165,'ivory',1.),('lotus',1310,1300,690,235,'gold',.7),
     ('bell',375,398,640,75,'rose',.65),('bell',520,498,705,62,'gold',.65),('bell',925,925,690,70,'rose',.6),('bell',660,652,800,58,'rose',.65),('bell',215,232,330,72,'gold',.55),('bell',1165,1130,360,68,'rose',.55)]: stand(*g)
    grass(30,210,240,1.5,9,20)
elif kind=='climb':
    for g in [('tulip',40,60,640,135,'blush',.55),('bell',85,95,830,58,'gold',.65),('poppy',40,30,1010,140,'ivory',.95),('tulip',1060,1042,480,140,'gold',.55),('bell',1020,1010,730,58,'rose',.6),('poppy',1065,1076,930,140,'blush',.6),
     ('tulip',60,60,1290,120,'gold',.7),('tulip',1040,1045,1240,120,'ivory',1.),('lotus',95,100,1560,185,'blush',.9),('cosmos',240,245,1500,95,'ivory',1.),('tulip',290,285,1730,135,'ivory',1.),('poppy',420,415,1810,145,'gold',.75),('cosmos',545,550,1890,95,'blush',.8),('tulip',680,680,1815,125,'blush',.75),('poppy',810,815,1735,155,'rose',.8),('cosmos',875,870,1480,95,'gold',.7),('lotus',1010,1005,1560,190,'gold',.65),('bell',350,360,1640,56,'rose',.6),('bell',745,745,1650,56,'gold',.6)]: stand(*g)
    grass(26,190,330,2,8,17)
elif kind=='note':
    for g in [('tulip',30,42,200,95,'blush',.6),('poppy',60,62,360,105,'ivory',1.),('bell',95,112,250,42,'gold',.7),('tulip',772,760,150,98,'gold',.6),('poppy',740,742,320,108,'blush',.7),('bell',705,690,240,44,'rose',.65),('lotus',70,80,550,120,'blush',.9),('lotus',725,722,540,122,'gold',.7),('tulip',200,196,590,85,'ivory',1.),('poppy',300,300,640,95,'gold',.75),('tulip',400,400,655,85,'blush',.8),('poppy',500,500,640,95,'rose',.8),('tulip',610,610,590,85,'ivory',1.)]: stand(*g,z=.6)
    grass(16,110,150,2,5,10)
else:                                                   # one flower per department
    kd,c,S,y=dict(b1=('lotus','rose',215,320),b2=('poppy','ivory',215,320),b3=('tulip','gold',225,345),b4=('cosmos','blush',215,240))[kind]
    for a,b in((-2.75,.5),(-.4,-.5)): leaf(230,y+(0 if kind!='b4' else 30),190,a,b,24,.85)
    F[kd](230,y,S,.06,c,1.15 if c=='ivory' else .95)
T_=np.exp(-D); a=1-T_.min(2); c=np.where(a[...,None]>1e-3,(T_-(1-a[...,None]))/np.maximum(a[...,None],1e-3),1)
cv2.imwrite(out,(np.dstack([c[...,::-1],a])*255+.5).clip(0,255).astype(np.uint8))
