"""Colour the rendered plaster: python gild.py renders outdir [half]   -> frame.png, door_<name>.png (left leaf)"""
import sys,numpy as np,cv2
R,out=sys.argv[1:3]; rd=lambda n:cv2.imread(f'{R}/{n}.png',0).astype(np.float32)/255
COL=dict(ivory=(250,245,233),green=(58,104,84),sage=(176,198,170),gold=(226,199,140),blush=(230,190,180),cream=(250,246,236))
def tone(sh,col,lo=.58):
    c=np.float32(col)/255; m=np.median(sh[(sh>.1)]); t=sh/m; t=np.clip(t,0,1.7)[...,None]; dark=c**1.5*np.float32([.70,.70,.66]); lit=np.where(t<1,dark*lo+(c-dark*lo)*np.clip((t-.35)/.65,0,1)**.9,c+(1-c)*np.clip((t-1)/.7,0,1)*.75); return lit
def foil(sh,H,W):
    m=np.median(sh[sh>.1]); y,x=np.mgrid[0:H,0:W].astype(np.float32); k=.5+.5*np.sin((x*.55+y*.83)/W*7.); t=np.clip(.30+.42*(sh/m-.6)+.28*k,0,1)[...,None]
    S=np.float32([[128,88,26],[186,138,54],[226,186,104],[252,232,178]])/255; q=t*3; i=np.clip(q[...,0].astype(int),0,2); f=q-i[...,None]; return S[i]*(1-f)+S[i+1]*f
def make(kind,col,panel=None):
    sh,g,a=rd(kind+'_shade'),rd(kind+'_gold'),rd(kind+'_alpha'); H,W=sh.shape; g=cv2.resize(g,(W,H),interpolation=cv2.INTER_AREA); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA); c=tone(sh,COL[col])
    if panel:
        s=W/1080; m=np.zeros((H,W),np.float32); x0,y0,x1,y1,r=[int(v*s) for v in(222,955,858,1745,46)]; q=np.zeros((H,W),np.uint8); cv2.rectangle(q,(x0+r,y0),(x1-r,y1),255,-1); cv2.rectangle(q,(x0,y0+r),(x1,y1-r),255,-1)
        for u in(x0+r,x1-r):
            for v in(y0+r,y1-r): cv2.circle(q,(u,v),r,255,-1,cv2.LINE_AA)
        q=q[...,None]/255.; c=c*(1-q)+tone(sh,COL[panel])*q
    G=foil(sh,H,W); g=g[...,None]; c=c*(1-g)+G*g; return (np.dstack([c[...,::-1],a])*255).clip(0,255).astype(np.uint8)
if __name__=='__main__':
    c=make('card','cream'); k=c.shape[1]/1080; z=lambda v:round(v*k); cv2.imwrite(out+'/card.png',c[z(720):z(1620),z(90):z(990)])
    f=make('frame','ivory'); cv2.imwrite(out+'/frame.png',f); g=cv2.imread(R+'/frame_gold.png',0); al=cv2.imread(R+'/frame_alpha.png',0); g=(g.astype(float)*al/255).astype(np.uint8); cv2.imwrite(out+'/glint.png',np.dstack([np.full_like(g,255)]*3+[g]))
    for n in('ivory','green','sage','gold','blush'):
        d=make('door',n,'cream'); cv2.imwrite(f'{out}/door_{n}.png',d[:,:d.shape[1]//2])
