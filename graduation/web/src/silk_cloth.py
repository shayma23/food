"""Sage silk woven tone-on-tone with the invitation's own star lattice.  python silk_cloth.py paper.png out.png"""
import sys,numpy as np,cv2
W,H=1040,2250; rng=np.random.default_rng(11); Y,X=np.mgrid[0:H,0:W].astype(np.float32); x=X/W; y=Y/W
def noise(sx,sy,seed):
    r=np.random.default_rng(seed); n=r.normal(size=(int(sy)+4,int(sx)+4)).astype(np.float32); return cv2.resize(n,(W,H),interpolation=cv2.INTER_CUBIC)
u=x*.80+y*.46; v=-x*.46+y*.80                                   # folds fall diagonally
w1=cv2.GaussianBlur(noise(1,2,1),(0,0),90)*.10; w2=cv2.GaussianBlur(noise(1,2,3),(0,0),90)*.8
p=(u+w1)*2*np.pi
h=.62*np.sin(p*.95+w2+.6)+.26*np.sin(p*1.9+1.2+w2*1.3+v*.5)+.075*np.sin(p*3.7+w2*1.5-v*.8)
h=cv2.GaussianBlur(h,(0,0),9); gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=5)/16*W/60; gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=5)/16*W/60
gx/=np.std(gx)*1.7; gy/=np.std(gy)*2.1
n=np.dstack([-gx*.62,-gy*.62,np.ones_like(gx)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
L=np.float32([-.42,-.50,.76]); L/=np.linalg.norm(L); d=np.clip((n@L),0,1); half=L+np.float32([0,0,1]); half/=np.linalg.norm(half); s=np.clip(n@half,0,1)
# the woven lattice rides on the folds
t=cv2.imread(sys.argv[1])[...,::-1].astype(np.float32)/127.5-1; e=np.hypot(t[...,0],t[...,1]); k=512/360.; mx=((X+gx*16)*k)%512; my=((Y+gy*16)*k)%512
pat=cv2.remap(np.pad(e,((0,1),(0,1)),mode='wrap').astype(np.float32),mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR); pat=cv2.GaussianBlur(pat,(0,0),.8); pat/=pat.max()
tone=.60+.62*(d-d.mean())/d.std()*.17+.13*s**22; tone=np.clip(tone,0,1); tone=tone*tone*(3-2*tone)*.6+tone*.4
S=np.float32([[158,180,156],[190,206,184],[219,229,211],[246,247,237]]); q=tone*3; i=np.clip(q.astype(int),0,2); f=(q-i)[...,None]; c=S[i]*(1-f)+S[i+1]*f
c+=pat[...,None]*np.float32([13,12,9])*(1.15-tone[...,None]*.5); c+=rng.normal(0,1.1,(H,W,1)); cv2.imwrite(sys.argv[2],np.clip(c,0,255).astype(np.uint8)[...,::-1])
