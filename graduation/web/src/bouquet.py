# python bouquet.py cutouts-folder garden|frame|<bloom> out.png width
# Arranges cut-outs of real flowers (Smithsonian Gardens photographs, CC0) into this invitation's own compositions.
import sys,math,numpy as np,cv2
D,kind,out,W=sys.argv[1]+'/',sys.argv[2],sys.argv[3],int(sys.argv[4]); rng=np.random.default_rng(21); R=lambda a,b:rng.uniform(a,b)
TONE=dict(rosya=((208,154,148),.80,.62),rosyb=((208,154,148),.80,.62),old=((216,172,166),.88,.50),pink=((205,140,132),.8,.6),cream=((241,222,202),.72,.60),gold=((231,206,150),.80,.60),peach=((238,208,172),.7,.6),tea=((238,214,178),.74,.60),mini=((245,231,214),.7,.65),clus=((244,228,214),.7,.62),white=((248,240,226),1.0,.55),bud=((214,166,158),.8,.6))
def load(n):
    im=cv2.imread(D+n+'.webp',-1).astype(np.float32); a=im[...,3]/255; c=im[...,2::-1]/255
    lab=cv2.cvtColor(c,cv2.COLOR_RGB2LAB); w=a>.6; m=lab[w].mean(0)
    if n[0]=='l' and n[1:].isdigit(): t,k,s=((150,164,132),.88,.50) if kind=='frame' else((128,146,114),.85,.52); lift=(24,.72)
    else: (t,k,s),lift=TONE[n],(17,.83)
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
        S=4; m=np.zeros((s.h,s.w),np.float32); P=np.asarray(P); 
        for i in range(len(P)-1): cv2.line(m,tuple(int(v*16) for v in P[i]),tuple(int(v*16) for v in P[i+1]),1.,max(1,round(w0+(w1-w0)*i/len(P))),cv2.LINE_AA,4)
        m=np.clip(cv2.GaussianBlur(m,(0,0),.7)*1.15,0,1); sh=cv2.GaussianBlur(np.roll(m,(3,2),(0,1)),(0,0),2.2)*.22; s.over(np.float32([.35,.30,.20])*np.ones_like(s.c),sh); lit=np.clip((np.roll(m,1,0)-np.roll(m,-1,0)),-1,1)[...,None]*-.10; s.over(np.clip(np.float32(col)/255+lit,0,1)*np.ones_like(s.c),m)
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
if kind=='garden':
    h=int(W*.74); cv=Cv(W,h); U=W/1000; q=math.pi
    for x,y,L,a,b,s,n,t in[(20,470,330,-1.35,.35,74,8,None),(975,520,330,-1.80,-.38,74,8,None),(60,560,300,-.95,.45,72,7,'mini'),(935,590,290,-2.25,-.45,72,7,None),(250,650,240,-1.05,.45,64,6,None),(760,660,240,-2.05,-.45,64,6,'mini'),(420,640,215,-1.95,-.4,58,6,None),(600,640,215,-1.15,.4,58,6,None),(10,300,190,-1.2,.5,56,5,None),(992,350,190,-1.9,-.5,56,5,None)]: spray(cv,x*U,y*U,L*U,a,b,s*.86*U,n+1,t,U)
    for i in range(46):                                                # deep foliage that closes the gaps behind the roses
        x=R(0,1000); e=abs(x-500)/500; y=R(610,740)-150*max(0,e-.62)/.38*R(.3,1.6); cv.leaf(x*U,y*U,R(78,112)*U,R(-2.9,-.2),dark=R(.66,.84),shadow=.3)
    for x,y,L,a in[(60,330,120,-.2),(40,450,130,.1),(955,390,120,3.4),(960,500,130,3.0),(150,560,135,-.8),(180,640,130,-.25),(340,610,130,-1.1),(385,640,125,-2.2),(610,590,130,-.7),(625,650,130,-.1),(850,570,135,-2.3),(820,650,130,-2.9),(270,560,120,-1.7),(735,580,120,-1.4),(110,720,140,.2),(300,730,120,-.4),(690,730,120,-2.7),(890,720,130,3.0)]: cv.leaf(x*U,y*U,L*.80*U,a,('l1','l2','l3')[int(R(0,2.7))],dark=R(.88,1.04))
    for n,x,y,r,o in[('mini',22,212,44,-10),('cream',-2,330,74,30),('rosya',34,462,84,0),('mini',980,268,42,30),('rosyb',1004,382,76,20),('cream',968,506,84,-40),('tea',118,566,72,60),('old',884,600,72,10),('clus',268,628,98,-8),('gold',742,648,86,20),('mini',392,600,50,20),('mini',628,604,48,-30),
        ('cream',62,672,104,100),('rosyb',508,634,108,0),('cream',944,684,100,10),('gold',182,706,74,-60),('rosya',340,722,82,40),('tea',636,714,82,20),('clus',812,732,88,170),('mini',444,730,56,60),('rosyb',716,752,62,120)]: cv.bloom(n,x*U,y*U,r*U,o,shadow=.42)
    cv.save(out)
elif kind=='frame':
    h=int(W*1.74); cv=Cv(W,h); U=W/1000; H=1740
    def vine(pts,step=40,sz=43,w=2.4):
        P=crv([(x*U,y*U) for x,y in pts]); cv.stem(P,w*U,1.1*U,(158,158,120)); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; s=step*U*.4; i=0
        while s<d[-1]:
            j=min(len(P)-2,np.searchsorted(d,s)); p=P[j]; a=math.atan2(P[j+1][1]-p[1],P[j+1][0]-p[0]); k=1 if i%2 else -1; u=s/d[-1]; z=(1-.35*u)*U
            if i%6==4: L=R(56,82)*z; b=a+k*R(.6,.9); q=[p+t*L*np.array([math.cos(b+k*.4*t),math.sin(b+k*.4*t)]) for t in np.linspace(0,1,9)]; cv.stem(q,1.8*U,1.*U,(158,158,120)); [cv.leaf(*q[m],sz*.62*z,b+g*k,shadow=.2,dark=1.06) for m,g in((3,-.9),(5,.9))]; cv.bloom(('mini','bud','mini')[int(R(0,3))],*q[-1],R(15,20)*z,R(-60,60),shadow=.25)
            else: cv.leaf(p[0],p[1],sz*R(.85,1.2)*z,a+k*R(.55,.95),dark=R(1.0,1.10),shadow=.22)
            s+=step*U*R(.6,.9); i+=1
        cv.leaf(*P[-1],sz*.6*U,a,'l1',shadow=.2,dark=1.06)
    vine([(-20,600),(46,450),(36,310),(88,170),(190,86),(330,62),(470,36)]); vine([(-10,430),(84,350),(74,230),(156,128),(280,40),(400,56)],52,36)
    vine([(1012,500),(950,372),(964,250),(905,140),(800,74),(690,58),(560,34)]); vine([(1015,350),(926,300),(934,190),(850,56),(730,34)],52,36)
    vine([(1014,H-620),(952,H-450),(964,H-300),(908,H-160),(800,H-80),(660,H-58),(520,H-36)]); vine([(1010,H-440),(914,H-350),(926,H-220),(846,H-120),(720,H-34),(600,H-50)],52,36)
    vine([(-12,H-500),(52,H-370),(38,H-250),(98,H-140),(210,H-76),(320,H-60),(440,H-34)]); vine([(-15,H-340),(76,H-290),(66,H-180),(160,H-54),(300,H-30)],52,36)
    for n,x,y,r,o in[('mini',178,78,30,40),('cream',52,196,46,0),('rosyb',104,112,60,0),('tea',930,92,40,30),('mini',862,64,26,10),('mini',966,178,28,80),('mini',800,H-68,32,0),('cream',960,H-214,48,60),('rosya',896,H-118,64,20),('gold',820,H-124,36,0),('mini',44,H-172,28,0),('old',92,H-98,40,40),('mini',160,H-62,26,60)]: cv.bloom(n,x*U,y*U,r*U,o,shadow=.34)
    cv.save(out)
else:
    S=W; cv=Cv(S,S); c=S/2
    for a in(2.55,.55,-2.35,-.75): cv.leaf(c+math.cos(a)*S*.14,c+math.sin(a)*S*.14,S*.31,a,dark=R(.92,1.02))
    cv.bloom(kind,c,c,S*.285,0,shadow=.4); cv.save(out)
