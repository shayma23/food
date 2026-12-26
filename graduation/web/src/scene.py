"""Lamp, faint side flowers and closing flower bed, taken from the scene picture the centre chose.
usage: python scene.py picture.jpg logo.png outdir"""
import cv2,numpy as np,sys
ref,logo,out=sys.argv[1:4]; im=cv2.imread(ref)[:,:731]; H,W=im.shape[:2]; site=np.float32([229,240,246])
def fit(img,boxes):
    A=[];B=[]
    for x0,x1,y0,y1 in boxes: Y,X=np.mgrid[y0:y1:5,x0:x1:5]; A.append(np.stack([np.ones(X.size),X.ravel()/W,Y.ravel()/H],1)); B.append(img[y0:y1:5,x0:x1:5].reshape(-1,3))
    k=np.linalg.lstsq(np.concatenate(A),np.concatenate(B).astype(float),rcond=None)[0]; Y,X=np.mgrid[0:H,0:W]; return (np.stack([np.ones(X.size),X.ravel()/W,Y.ravel()/H],1)@k).reshape(H,W,3).astype(np.float32)
def lift(img,bg,lo,hi):
    """relight from the picture's beige wall to our off-white, transparent where only wall is left"""
    r=img.astype(np.float32)/bg; d=np.abs(r-1).max(2); d=cv2.GaussianBlur(d,(0,0),.8); a=np.clip((d-lo)/(hi-lo),0,1); a=a*a*(3-2*a); r=np.where(r>1,1+(r-1)*.5,r); return np.dstack([np.clip(r*site,0,255),a*255])
up=lambda a,s:cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC).clip(0,255)
# ---- side flowers ----
soft=cv2.bilateralFilter(im,7,14,3); soft[:225,125:560]=soft[225:450,190:540].mean((0,1)); soft[128:225,540:602]=soft[225:300,540:560].mean((0,1)); small=cv2.resize(soft,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)
from scipy.ndimage import percentile_filter
bgs=np.dstack([percentile_filter(small[...,c],72,size=(29,29),mode='nearest') for c in range(3)]).astype(np.float32); bgs=cv2.resize(cv2.GaussianBlur(bgs,(0,0),10),(W,H),interpolation=cv2.INTER_CUBIC)
s=lift(soft,bgs,.026,.095); s[...,3]*=np.clip((site.sum()+4-s[...,:3].sum(2))/12,0,1)
L=s[8:1030,0:185].copy(); R=s[8:1030,546:731].copy()
f=np.clip((185-np.arange(185))/60,0,1); L[...,3]*=f; R[...,3]*=f[::-1]
def chain(a,b):
    b=b[:,::-1]; k=60; t=np.linspace(0,1,k)[:,None]; o=np.zeros((a.shape[0]+b.shape[0]-k,a.shape[1],4),np.float32); o[:a.shape[0]]=a; o[a.shape[0]:]=b[k:]; z=slice(a.shape[0]-k,a.shape[0]); wa=a[-k:,:,3]*(1-t); wb=b[:k,:,3]*t; w=np.maximum(wa+wb,1e-3)[...,None]; o[z,:,:3]=(a[-k:,:,:3]*wa[...,None]+b[:k,:,:3]*wb[...,None])/w; o[z,:,3]=wa+wb; return o
for n,c in(('sidel',chain(L,R)),('sider',chain(R,L))): cv2.imwrite(f'{out}/{n}.png',up(c,1.7).astype(np.uint8))
# ---- flower bed without the candles ----
m=np.zeros((H,W),np.uint8); wall=fit(im,[(190,235,1045,1090),(300,325,1045,1170),(350,420,1045,1160),(445,455,1045,1130),(490,520,1045,1090)])
C=[(248,1125,1310,8),(280,1088,1232,8),(294,1125,1262,8),(336,1055,1189,8),(376,1180,1240,7),(388,1207,1240,7),(432,1102,1219,8),(459,1158,1262,7),(475,1125,1244,8),(280,1215,1310,7),(469,1240,1310,7),(501,1188,1310,8)]
b=im.copy(); b[1040:1186,240:492]=wall[1040:1186,240:492]
for x,y0,y1,w in C: m[y0:y1,x-w:x+w+1]=255
open_=m.copy(); open_[1262:]=0; f=cv2.inpaint(b,m,5,cv2.INPAINT_TELEA); q=cv2.GaussianBlur(open_,(0,0),1.2)[...,None]/255.; b=(f*(1-q)+wall*q)
g=lift(b,wall,.03,.13); Y=np.arange(H)[:,None]; g[...,3]*=np.clip((Y-1040)/45,0,1)
Z=cv2.GaussianBlur(open_,(0,0),3)/255.; g[...,3]*=1-np.clip(Z*1.6,0,1); g=g[1034:]; X=np.arange(W)
mid=g.copy(); mid[...,3]*=np.clip((X-284)/6,0,1)*np.clip((451-X)/6,0,1); bed=mid[:,43:689].copy()     # keep the untouched roses, slide both bouquets in over the rest
for part,dx in((g[:,:240]*np.dstack([np.ones((g.shape[0],240))]*3+[np.repeat(np.clip((240-np.arange(240))/16,0,1)[None],g.shape[0],0)]),0),(g[:,489:]*np.dstack([np.ones((g.shape[0],242))]*3+[np.repeat(np.clip(np.arange(242)/16,0,1)[None],g.shape[0],0)]),404)):
    z=bed[:,dx:dx+part.shape[1]]; a=part[...,3:]/255; b_=z[...,3:]/255; o=a+b_*(1-a); z[...,:3]=np.where(o>1e-3,(part[...,:3]*a+z[...,:3]*b_*(1-a))/np.maximum(o,1e-3),site); z[...,3:]=o*255
g=up(bed,2); u=g[...,:3]; g[...,:3]=np.clip(u+.2*(u-cv2.GaussianBlur(u,(0,0),1.6)),0,255); cv2.imwrite(f'{out}/bed.png',g.astype(np.uint8))
# ---- lamp ----
P=np.float32([(60,478),(270,440),(330,395),(380,372),(455,358),(655,328),(712,318),(722,285),(738,250),(746,248),(746,0),(761,0),(761,248),(772,285),(788,318),(855,330),(960,352),(1050,368),(1100,362),(1160,392),(1230,440),(1420,468),(1424,535),(1415,580),(1380,596),(1310,592),(1250,570),(1218,540),(1190,570),(1120,602),(1040,606),(960,590),(905,562),(860,590),(800,612),(720,612),(640,595),(575,564),(520,590),(440,606),(360,606),(290,585),(245,557),(190,590),(130,592),(85,570),(65,530)])
k=3; big=cv2.resize(im[0:220,118:618],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); pm=np.zeros(big.shape[:2],np.uint8); cv2.fillPoly(pm,[P.astype(np.int32)],255); e=np.ones((9,9),np.uint8); gm=np.where(cv2.erode(pm,e)>0,1,np.where(cv2.dilate(pm,e)>0,3,0)).astype(np.uint8); cv2.grabCut(big,gm,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
a=((gm==1)|(gm==3)).astype(np.uint8)*255; a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((5,5))); a[:250]=pm[:250]; n,l,st,_=cv2.connectedComponentsWithStats(a); a=np.where(l==1+st[1:,4].argmax(),255,0).astype(np.uint8); a=cv2.GaussianBlur(cv2.erode(a,np.ones((3,3))),(0,0),1.5)
c=np.clip(big.astype(np.float32)*np.float32([1.03,1.03,1.02]),0,255); o=np.dstack([c,a])[:,45:1440]; cv2.imwrite(f'{out}/lamp.png',cv2.resize(o,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA).astype(np.uint8))
# ---- gold open-book mark of the logo ----
l=cv2.imread(logo,-1).astype(np.float32); g=np.clip((l[...,2]-l[...,0]-40)/50,0,1)*l[...,3]/255; ys,xs=np.where(g>.4); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; cv2.imwrite(f'{out}/mark.png',np.dstack([l[...,:3],g*255])[y0:y1,x0:x1].astype(np.uint8))
