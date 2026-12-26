# python pearl.py paper-photo.jpg outdir -> paper.png : seamless tile read by the shimmer shader
# R,G = slope of an embossed star lattice, B = grain of the real wrapping paper
import sys,numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter as G
im=np.asarray(Image.open(sys.argv[1]).convert('L')).astype(float); h,w=im.shape; k=w/1200
c=im[int(430*k):int(430*k)+640,int(300*k):int(300*k)+640]; g=c-G(c,7); g/=G(g*g,40)**.5+1e-3
n,b=512,128; t=np.linspace(0,1,b)
def wrap(a): r=a[:n].copy(); s=t[:,None]; r[:b]=a[:b]*np.sin(s*np.pi/2)+a[n:n+b]*np.cos(s*np.pi/2); return r
g=np.clip(wrap(wrap(g).T).T,-3,3)
S=4; N=n*S; I=Image.new('L',(N*3,N*3)); d=ImageDraw.Draw(I)
def poly(cx,cy,R,m,a0,wd,inner=None):
    P=[]
    for i in range(m*(2 if inner else 1)):
        r=R if not inner or i%2==0 else R*inner; a=a0+i*2*np.pi/(m*(2 if inner else 1)); P.append((cx+r*np.cos(a),cy+r*np.sin(a)))
    d.line(P+P[:2],fill=255,width=wd*S,joint='curve')
q=np.pi/8
for X in range(-1,4):
    for Y in range(-1,4):
        for ox,oy in((0,0),(.5,.5)):
            x,y=(X+ox)*N,(Y+oy)*N; R=N*.5/np.sqrt(2)
            poly(x,y,R*.98,8,0,5,.7654); poly(x,y,R*.80,8,0,2,.7654); poly(x,y,R*.40,8,q,3,.62)
            for i in range(8):                                          # small petals between the star points
                a=i*np.pi/4; u=np.linspace(0,1,24); r=R*(.26+.36*u); s=R*.085*np.sin(np.pi*u)
                for sg in(1,-1): d.line([(x+rr*np.cos(a)-sg*ss*np.sin(a),y+rr*np.sin(a)+sg*ss*np.cos(a)) for rr,ss in zip(r,s)],fill=255,width=3*S,joint='curve')
H=np.asarray(I.crop((N,N,2*N,2*N)).resize((n,n),Image.LANCZOS)).astype(float)/255
H=G(H,1.5,mode='wrap'); gx=(np.roll(H,-1,1)-np.roll(H,1,1)); gy=(np.roll(H,-1,0)-np.roll(H,1,0)); m=max(abs(gx).max(),abs(gy).max())
o=np.stack([128+gx/m*127,128+gy/m*127,128+g*42],-1); Image.fromarray(np.clip(o,0,255).astype('uint8')).save(sys.argv[2]+'/paper.png')
