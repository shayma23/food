# python pearl.py paper-photo.jpg outdir -> pearl.png (real wrapping-paper grain, seamless, off-white), glint.png (its brightest grains)
import sys,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
im=np.asarray(Image.open(sys.argv[1]).convert('L')).astype(float); h,w=im.shape; k=w/1200
c=im[int(430*k):int(430*k)+640,int(300*k):int(300*k)+640]; g=c-G(c,7); g/=G(g*g,40)**.5+1e-3
n,b=512,128; t=np.linspace(0,1,b)                                   # wrap edges with an equal-power blend
def wrap(a): r=a[:n].copy(); s=t.reshape(-1,*[1]*(a.ndim-1)); r[:b]=a[:b]*np.sin(s*np.pi/2)+a[n:n+b]*np.cos(s*np.pi/2); return r
g=wrap(wrap(g).T).T; g=np.clip(g,-3,3); o=sys.argv[2]+'/'
Image.fromarray(np.clip(np.array([247,242,232])+g[...,None]*np.array([2.6,2.7,3.0]),0,255).astype('uint8')).save(o+'pearl.png')
a=np.clip((g-1.25)/1.5,0,1); r=np.full((n,n,4),255.); r[...,2]=246; r[...,3]=a*255; Image.fromarray(r.astype('uint8')).save(o+'glint.png')
