# python bouquet.py cutouts-folder garden|crown|<bloom> out.png width
# Arranges cut-outs of real flowers (Smithsonian Gardens photographs, CC0) into this invitation's own compositions.
import sys,math,numpy as np,cv2
D,kind,out,W=sys.argv[1]+'/',sys.argv[2],sys.argv[3],int(sys.argv[4]); rng=np.random.default_rng(21); R=lambda a,b:rng.uniform(a,b)
TONE=dict(rosya=((206,152,146),.95,.55),rosyb=((208,156,150),.95,.55),old=((214,170,164),1.,.42),pink=((200,140,134),.95,.5),deep=((166,104,102),1.,.42),cream=((243,226,206),.85,.48),gold=((222,194,136),.95,.45),peach=((238,212,184),.9,.45),tea=((236,212,174),.9,.45),mini=((244,230,212),.8,.55),clus=((244,228,212),.85,.5),white=((248,240,226),1.,.45),bud=((212,164,158),.95,.5),
 s1=((242,234,216),.9,.4),s2=((190,198,160),.9,.45),s3=((146,164,118),1.,.5),s4=((212,160,156),1.,.28),s5=((238,224,202),.9,.5),s6=((158,106,98),.95,.55),s7=((188,122,120),1.,.32),s8=((246,240,226),.9,.5))
BASE=dict(s1=(.53,1,.53,0),s2=(.15,1,.8,0),s3=(0,1,.75,0),s4=(.61,1,.5,0),s5=(.72,1,.45,0),s6=(.33,1,.5,0),s7=(.97,1,.35,0),s8=(0,1,.8,.1))
def load(n):
    im=cv2.imread(D+n+'.webp',-1).astype(np.float32); a=im[...,3]/255; c=im[...,2::-1]/255
    lab=cv2.cvtColor(c,cv2.COLOR_RGB2LAB); w=a>.6; m=lab[w].mean(0)
    if n[0]=='l' and n[1:].isdigit(): t,k,s=(108,128,98),.95,.50; lift=(8,.88)
    else: (t,k,s),lift=TONE[n],(7,.93)
    T=cv2.cvtColor(np.float32([[np.array(t)/255]]),cv2.COLOR_RGB2LAB)[0,0]; ab=(lab[...,1:]-m[1:])*s+m[1:]*(1-k)+T[1:]*k; L=lift[0]+lab[...,0]*lift[1]; L=L+(T[0]-L[w].mean())*.45*k*1.6
    c=np.clip(cv2.cvtColor(np.dstack([np.clip(L,0,100),ab]).astype(np.float32),cv2.COLOR_LAB2RGB),0,1)
    e=cv2.erode(a,np.ones((5,5))); f=cv2.GaussianBlur(c*e[...,None],(0,0),5)/(cv2.GaussianBlur(e,(0,0),5)[...,None]+1e-3); r=np.clip((1-e)*(a>0),0,1)[...,None]*.85; c=c*(1-r)+f*r   # no dark halo from the old background
    return c,cv2.erode(a,np.ones((3,3)))
C={}
def spr(n):
    if n not in C: C[n]=load(n)
    return C[n]
class Cv:
    def __init__(s,w,h): s.w,s.h=w,h; s.c=np.zeros((h,w,3),np.float32); s.a=np.zeros((h,w),np.float32)
    def over(s,c,a):
        o=a+s.a*(1-a); s.c=(c*a[...,None]+s.c*(s.a*(1-a))[...,None])/np.maximum(o,1e-4)[...,None]; s.a=o
    def lay(s,n,M,size,dark=1.,shadow=.30,op=1.):
        c,a=spr(n); k=max(.02,math.hypot(M[0,0],M[1,0])); 
        if k<.5: c=cv2.GaussianBlur(c,(0,0),.38/k); a=cv2.GaussianBlur(a,(0,0),.38/k)
        pts=np.array([[0,0,1],[a.shape[1],0,1],[0,a.shape[0],1],[a.shape[1],a.shape[0],1]])@M.T; pad=int(size*.12)+6; x0,y0=np.maximum(0,pts.min(0)-pad).astype(int); x1,y1=np.minimum([s.w,s.h],pts.max(0)+pad).astype(int)
        if x1<=x0 or y1<=y0: return
        N=M.copy(); N[0,2]-=x0; N[1,2]-=y0; g=(x1-x0,y1-y0); A=cv2.warpAffine(a,N,g,flags=cv2.INTER_LINEAR)*op; Cc=cv2.warpAffine(c*a[...,None],N,g,flags=cv2.INTER_LINEAR)/np.maximum(A/op,1e-3)[...,None]; Cc=np.clip(Cc*dark,0,1)
        off=size*.035; S=cv2.GaussianBlur(cv2.warpAffine(A,np.float32([[1,0,off*.6],[0,1,off]]),g),(0,0),max(.8,size*.035))*shadow
        sl=np.s_[y0:y1,x0:x1]; bc,ba=s.c[sl],s.a[sl]; sc=np.array([.35,.30,.20],np.float32)
        for col,al in((np.broadcast_to(sc,Cc.shape),S*(.45+.55*ba)),(Cc,A)): o=al+ba*(1-al); bc=(col*al[...,None]+bc*(ba*(1-al))[...,None])/np.maximum(o,1e-4)[...,None]; ba=o
        s.c[sl],s.a[sl]=bc,ba
    def bloom(s,n,x,y,r,rot=0,**k):
        c,a=spr(n); h,w=a.shape; z=2*r/max(h,w); s.lay(n,cv2.getRotationMatrix2D((w/2,h/2),rot,z)+np.float32([[0,0,x-w/2],[0,0,y-h/2]]),2*r,**k)
    def leaf(s,x,y,L,ang,n=None,dark=1.,flip=None,**k):
        n=n or('l1','l2','l4','l3')[int(R(0,3.6))]; z=L/600; f=(1 if R(0,1)<.5 else -1) if flip is None else flip; c,t=math.cos(ang),math.sin(ang); M=np.float32([[z*c,-z*t*f,0],[z*t,z*c*f,0]]); M[:,2]=np.array([x,y])-M[:,:2]@np.array([20,220]); s.lay(n,M,L,dark,**k)
    def stem(s,P,w0,w1,col=(138,146,108)):
        P=np.asarray(P,float); k=4; x0,y0=np.maximum(0,P.min(0)-12).astype(int); x1,y1=np.minimum([s.w,s.h],P.max(0)+12).astype(int); m=np.zeros((s.h,s.w),np.float32)
        if x1<=x0 or y1<=y0: return
        b=np.zeros(((y1-y0)*k,(x1-x0)*k),np.uint8)
        for i,p in enumerate(P[:-1]):
            for t in np.linspace(0,1,8): q=(p+(P[i+1]-p)*t-[x0,y0])*k; cv2.circle(b,(round(q[0]),round(q[1])),max(1,round((w0+(w1-w0)*i/len(P))*k/2)),255,-1)
        m[y0:y1,x0:x1]=cv2.resize(b,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)/255.; sh=cv2.GaussianBlur(np.roll(m,(3,2),(0,1)),(0,0),2.2)*.20; s.over(np.float32([.35,.30,.20])*np.ones_like(s.c),sh)
        s.over(np.float32(col)/255*np.ones_like(s.c),m)
    def save(s,p): cv2.imwrite(p,cv2.cvtColor((np.dstack([np.clip(s.c,0,1),np.clip(s.a,0,1)])*255+.5).astype(np.uint8),cv2.COLOR_RGBA2BGRA))
def crv(pts,n=30):
    P=[np.array(p,float) for p in pts]; P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1:i+3]
        for k in range(n): t=k/n; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[P[-2]])
def spray(cv,x,y,L,ang,bend,sz,n=7,tip=None,U=1,w=3.2):
    """a natural leafy shoot: thin stem, paired leaves that shrink to the tip, sometimes ending in a bud"""
    P=[(x,y)]; a=ang
    for i in range(30): a+=bend/30; P.append((P[-1][0]+math.cos(a)*L/30,P[-1][1]+math.sin(a)*L/30))
    cv.stem(P,w*U,1.2*U)
    for i in range(n):
        u=.14+.80*i/max(1,n-1); j=min(29,int(u*30)); p=P[j]; d=math.atan2(P[j+1][1]-p[1],P[j+1][0]-p[0]); 
        for k in((1,-1) if i%2==0 else(-1,1)): cv.leaf(p[0],p[1],sz*(1.08-.55*u)*R(.85,1.1),d+k*R(.62,.95),('l1','l2','l4')[int(R(0,3))],R(.92,1.06),shadow=.22)
    e=P[-1]; a=math.atan2(e[1]-P[-3][1],e[0]-P[-3][0])
    if tip: cv.bloom(tip,e[0],e[1],sz*.36,R(-40,40),shadow=.2)
    else: cv.leaf(e[0],e[1],sz*.5,a,'l1',shadow=.2)
def reach(cv,n,x,y,L,lean,U,dark=1.,flip=1):
    """a real flowering stem standing at x,y, L tall, leaning by an angle"""
    c,a=spr(n); h,w=a.shape; bx,by,tx,ty=BASE[n]; B=np.array([bx*w,by*h]); T=np.array([tx*w,ty*h]); d=T-B; z=L/np.hypot(*d); a0=math.atan2(d[1],d[0]*flip); r=(-math.pi/2+lean)-a0; c_,s_=math.cos(r),math.sin(r); M=np.float32([[z*c_*flip,-z*s_,0],[z*s_*flip,z*c_,0]]); M[:,2]=np.array([x,y])-M[:,:2]@B; cv.lay(n,M,L*.5,dark,shadow=.16)
def stalk(cv,n,x,y,L,lean,r,U,dark=1.):
    """a single small bloom on a hair-thin stem"""
    P=[(x+math.sin(lean*(t*.4+.6*t*t))*L*t,y-L*t*math.cos(lean*t*.7)) for t in np.linspace(0,1,14)]; P=crv(P,6); cv.stem(P,2.6*U,1.8*U,(124,140,100)); m=P[len(P)//2]; cv.leaf(m[0],m[1],24*U,-math.pi/2+lean+R(.6,1.),shadow=.12); cv.bloom(n,P[-1][0],P[-1][1],r,R(-50,50),dark=dark,shadow=.16)
def bank(cv,U,h,depth,tall):
    """a flower bed: dark foliage, then roses packed from back to front, thin stems reaching out of it"""
    top=lambda x:h-depth*U*(.72+.20*(abs(x-500)/500)**1.6+.10*math.sin(x*.013+1)+.06*math.sin(x*.031))
    for x,n,L,l,f in tall: reach(cv,n,x*U,h-depth*.45*U,L*U,l,U,R(.9,1.02),f)
    for x,n,L,l,r in STK: stalk(cv,n,x*U,h-depth*.5*U,L*tk*U,l,r*U,U)
    Y,X=np.mgrid[0:cv.h,0:cv.w]; f=np.clip((Y-np.vectorize(top)(np.arange(cv.w)/U)[None]-34*U)/(16*U),0,1).astype(np.float32); cv.over(np.float32([.20,.25,.18])*np.ones_like(cv.c),f)
    for i in range(330):
        x=R(-10,1010); q=R(0,1); y=top(x)+16*U+q*(h-top(x)); cv.leaf(x*U,y,R(40,66)*U,R(-2.9,-.25),dark=R(.40,.66),shadow=.35)
    for i in range(70): x=R(0,1000); cv.leaf(x*U,top(x)+R(6,44)*U,R(24,46)*U,-math.pi/2+R(-1.1,1.1),dark=R(.75,1.05),shadow=.22)
    mix=['rosyb','cream','deep','mini','rosya','tea','clus','cream','mini','old','cream','clus','deep','bud','gold','mini','tea']; pts=[]; last=[]
    for layer,(cnt,r0,r1,dk) in enumerate(((64,24,36,.68),(50,32,48,.86),(30,46,68,1.))):
        got=0
        for _ in range(4000):
            if got>=cnt: break
            x=R(-10,1010); r=R(r0,r1); t=top(x)/U; y=R(t+r*(.1 if layer<2 else .5)+(14*layer),h/U+r*.25)
            if any((x-a)**2+(y-b)**2<((r+c)*(.70 if q==layer else .42))**2 for a,b,c,q in pts): continue
            o=[m for m in mix if m not in last[-3:]]; n=o[int(R(0,len(o)-.01))]; last.append(n); pts.append((x,y,r,layer)); got+=1; cv.bloom(n,x*U,y*U,r*(1.25 if n=='clus' else .8 if n in('bud','mini') else 1)*U,R(-60,60) if n not in('bud','mini','clus') else R(-25,25),dark=dk*R(.94,1.05),shadow=.55)
        for i in range(16 if layer<2 else 9): x=R(0,1000); y=R(top(x)/U+20,h/U); cv.leaf(x*U,y*U,R(28,46)*U,R(-2.8,-.3),dark=R(.62,.95),shadow=.4)
if kind=='garden':
    h=int(W*.66); cv=Cv(W,h); U=W/1000; tk=1.
    STK=[(150,'mini',255,-.16,17),(265,'rosyb',200,.22,21),(395,'cream',170,-.2,20),(560,'mini',165,.16,15),(655,'deep',205,-.12,22),(790,'tea',220,.2,19),(905,'mini',285,.05,17),(52,'deep',300,.10,20),(470,'deep',150,.05,17)]
    bank(cv,U,h,265,[(30,'s2',330,.12,1),(95,'s4',300,.20,1),(205,'s6',330,.06,1),(300,'s3',215,.3,1),(345,'s7',185,-.25,1),(455,'s2',150,.12,-1),(600,'s4',185,.18,-1),(735,'s3',235,-.35,-1),(850,'s7',270,.16,-1),(925,'s6',370,-.10,-1),(975,'s2',350,-.16,-1),(995,'s4',240,-.1,1)]); cv.save(out)
elif kind=='crown':                                                   # the same bed hanging from the top edge
    rng=np.random.default_rng(77); h=int(W*.44); cv=Cv(W,h); U=W/1000; tk=.62
    STK=[(120,'mini',240,.14,16),(300,'deep',220,-.16,19),(520,'cream',190,.12,18),(690,'mini',230,.18,15),(860,'rosyb',250,-.12,20),(960,'deep',230,.05,17)]
    bank(cv,U,h,190,[(45,'s6',235,.10,1),(170,'s4',190,.2,1),(255,'s2',190,-.12,-1),(420,'s3',160,.3,1),(600,'s7',160,.2,-1),(760,'s2',185,.15,1),(930,'s4',215,-.15,-1),(985,'s3',230,-.3,-1)]); cv.c=cv.c[::-1].copy(); cv.a=cv.a[::-1].copy(); cv.save(out)
else:                                                                  # one bloom per department, with a bud and a little foliage
    S=W; cv=Cv(S,S); c=S/2; U=S/440; f=1 if kind in('rosyb','gold') else -1
    reach(cv,{'rosyb':'s4','cream':'s2','gold':'s3','white':'s5'}[kind],c+f*20*U,c,195*U,f*.75,U,1.,f)
    for a,L in((-2.2,108),(-1.75,84),(2.7,112),(2.15,96),(.55,104)): a=a if f==1 else math.pi-a; cv.leaf(c+math.cos(a)*62*U,c+math.sin(a)*62*U,L*U,a,('l1','l2')[int(R(0,2))],dark=R(.84,1.02),shadow=.25)
    cv.bloom('bud' if kind=='rosyb' else 'mini',c-f*86*U,c+66*U,34*U,f*40,shadow=.35); cv.bloom(kind,c,c,102*U,0,shadow=.45); cv.save(out)
