# python pearl.py outdir -> pearl.png (off-white pearl paper tile), g0..g2.png (glint tiles that take turns to twinkle)
import sys,numpy as np
from scipy.ndimage import gaussian_filter as G
from PIL import Image
o=sys.argv[1]+'/'; r=np.random.default_rng(7); n=512
f=lambda s:(lambda x:(x-x.mean())/x.std())(G(r.standard_normal((n,n)),s,mode='wrap'))
v=.7*f(40)+.35*f((3,9))+.7*f(.8); base=np.array([250,246,237]); im=base+v[...,None]*np.array([1.2,1.35,1.8])
Image.fromarray(np.clip(im,0,255).astype('uint8')).save(o+'pearl.png')
for k in range(3):
    a=np.zeros((n,n)); m=260; a[r.integers(0,n,m),r.integers(0,n,m)]=r.uniform(.35,1,m)
    big=np.zeros((n,n)); big[r.integers(0,n,16),r.integers(0,n,16)]=1
    a=np.clip(a*.9+G(a,.8,mode='wrap')*2.2+G(big,1.1,mode='wrap')*7+(G(big,(.4,4),mode='wrap')+G(big,(4,.4),mode='wrap'))*5,0,1)
    c=np.empty((n,n,4)); c[...,:3]=[(255,255,255),(226,190,112),(255,250,232)][k]; c[...,3]=a*255*[1,.75,1][k]; Image.fromarray(c.astype('uint8')).save(o+f'g{k}.png')
