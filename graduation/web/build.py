# python build.py seal.png assets-folder thmanyah-otf-folder [names.txt] -> index.html (one self-contained file)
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
A=sys.argv[2]+'/'  # folder with the rendered pink/white/blush/gold/back/front/frame/tl/tr/pearl/g0-g2 PNGs
t=open(H+'/src/page.html').read()
V=dict(F4=font('IBMPlexSansArabic-Regular.ttf'),DISP=font('MarkaziText.ttf'),SEAL=img(seal,420,'WEBP',quality=90),
 LOGO=img(I+'logo.png',620,'WEBP',quality=90),TITLE=img(I+'title.png',1100,'WEBP',quality=80),FRAME=img(A+'frame.png',1170,'WEBP',quality=84),BACK=img(A+'back.png',1300,'WEBP',quality=82),FRONT=img(A+'front.png',1300,'WEBP',quality=82),
 TL=img(A+'tl.png',600,'WEBP',quality=84),TR=img(A+'tr.png',600,'WEBP',quality=84),PEARL=img(A+'pearl.png',512,'WEBP',quality=80),**{f'G{k}':img(A+f'g{k}.png',512,'WEBP',quality=60) for k in range(3)},
 **{k.upper():img(A+k+'.png',330,'WEBP',quality=86) for k in('pink','white','blush','gold')})
import json,subprocess,glob,tempfile,uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
for k,v in V.items(): assert '{{'+k+'}}' in t,k; t=t.replace('{{'+k+'}}',v)
t=t.replace('{{EVENT}}',open(H+'/event.json').read())
# Thmanyah's licence lets us design websites with the font but not make the font files
# downloadable, so every word is drawn as an outline here and no font file is shipped.
FACE=dict(l='sans-Light',s='sans-Regular',m='sans-Medium',b='sans-Bold',d='serifdisplay-Bold'); L={}
def face(c):
    if c not in L:
        p=glob.glob(sys.argv[3]+'/**/thmanyah'+FACE[c]+'.otf',recursive=True)[0]; f=TTFont(p); L[c]=(hb.Font(hb.Face(hb.Blob.from_file_path(p))),f.getGlyphSet(),f.getGlyphOrder(),1000/f['head'].unitsPerEm)
    return L[c]
def outline(c,w):
    f,gs,order,k=face(c); b=hb.Buffer(); b.add_str(w); b.guess_segment_properties(); hb.shape(f,b); x=0; pen=SVGPathPen(gs,ntos=lambda v:str(round(v)))
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        assert i.codepoint,('missing glyph',c,w); gs[order[i.codepoint]].draw(TransformPen(pen,(k,0,0,-k,(x+p.x_offset)*k,-p.y_offset*k))); x+=p.x_advance
    return [round(x*k),pen.getCommands()]
names=[n.strip() for n in open(sys.argv[4])] if len(sys.argv)>4 else ['فاطمة أحمد محمد']
tmp=tempfile.mkdtemp()+'/p.html'; open(tmp,'w').write(t.replace('{{WORDS}}','{}'))
need=set(json.loads(subprocess.check_output(['node',H+'/src/words.js',tmp])))|{'l|'+c for c in '0123456789'}|{'d|'+w for n in names for w in n.split()}
t=t.replace('{{WORDS}}',json.dumps({k:outline(*k.split('|',1)) for k in sorted(need)},ensure_ascii=False,separators=(',',':')))
assert '{{' not in t
open(H+'/index.html','w').write(t); print(len(t)//1024,'KB',len(need),'words')
