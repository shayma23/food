# python build.py seal.png lace.png -> index.html (one self-contained file)
import sys,base64,io,os
from fontTools import subset
from PIL import Image,ImageFilter
H=os.path.dirname(os.path.abspath(__file__)); I=H+'/../invitations/'
b64=lambda b:base64.b64encode(b).decode()
def font(p):
    o=subset.Options(); o.flavor='woff2'; o.layout_features=['*']; f=subset.load_font(I+'fonts/'+p,o); s=subset.Subsetter(o)
    s.populate(unicodes=[*range(32,127),*range(0x600,0x700),0x200c,0x200d,0xa0]); s.subset(f); b=io.BytesIO(); subset.save_font(f,b,o); return b64(b.getvalue())
def img(p,w,fmt,**k):
    i=p if isinstance(p,Image.Image) else Image.open(p); i=i.resize((w,round(i.height*w/i.width)),3); b=io.BytesIO(); i.save(b,fmt,**k); return f'data:image/{fmt.lower()};base64,'+b64(b.getvalue())
seal=Image.open(sys.argv[1]); a=seal.getchannel('A').filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.6)); seal.putalpha(a)
t=open(H+'/src/page.html').read()
for k,v in dict(ALEX=font('Alexandria.ttf'),MIRZA=font('Mirza-Bold.ttf'),SEAL=img(seal,420,'WEBP',quality=90),LACE=img(Image.open(sys.argv[2]).convert('RGB'),900,'WEBP',quality=72),LOGO=img(I+'logo.png',760,'WEBP',quality=90),TITLE=img(I+'title.png',1100,'WEBP',quality=80)).items(): t=t.replace('{{'+k+'}}',v)
open(H+'/index.html','w').write(t); print(len(t)//1024,'KB')
