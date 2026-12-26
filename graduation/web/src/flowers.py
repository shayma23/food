"""Lift the flowers off the centre's two pictures, keeping their own soft shadows.
python flowers.py corners.png wreath.png outdir"""
import sys,cv2,numpy as np
# outlines of the two big cream blossoms, whose petals are almost the colour of the wall
BIG=[[(0,0),(118,0),(122,8),(135,21),(152,17),(162,25),(168,42),(166,57),(178,63),(192,73),(198,85),(194,101),(203,112),(200,126),(190,138),(172,143),(178,158),(175,175),(166,178),(163,187),(142,191),(121,184),(117,202),(108,212),(90,224),(72,218),(55,207),(46,222),(28,229),(5,234),(0,234)],
[(874,1293),(876,1282),(885,1277),(902,1279),(901,1265),(908,1255),(925,1253),(940,1259),(955,1246),(970,1250),(983,1262),(997,1250),(1015,1250),(1024,1256),(1024,1362),(1010,1377),(1000,1376),(1010,1400),(1021,1427),(1015,1437),(1003,1440),(985,1437),(972,1419),(958,1421),(948,1420),(948,1435),(935,1452),(914,1462),(897,1450),(891,1432),(886,1440),(875,1442),(855,1436),(848,1425),(848,1407),(852,1400),(840,1395),(828,1380),(825,1370),(830,1358),(845,1343),(862,1341),(850,1330),(848,1318),(855,1310),(862,1302)]]
def lift(p,big=()):
    im=cv2.imread(p).astype(np.float32); H,W=im.shape[:2]; lab=cv2.cvtColor(im/255,cv2.COLOR_BGR2LAB)
    # wall colour: smooth fit from pixels that are certainly wall, refined twice
    g=cv2.GaussianBlur(im,(0,0),1.1); s=g.max(2)-g.min(2); edge=np.abs(g-cv2.GaussianBlur(im,(0,0),9)).max(2); m=((s>34)|(edge>9)).astype(np.uint8)
    for k in(15,9):
        far=1-cv2.dilate(m,np.ones((k*2+1,)*2,np.uint8)); w=cv2.GaussianBlur(far.astype(np.float32),(0,0),26)+1e-4; bg=cv2.GaussianBlur(im*far[...,None],(0,0),26)/w[...,None]
        d=np.abs(g-bg).max(2); m=((d>17)|(s>38)).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(m); m=np.isin(l,np.where(st[:,4]>60)[0][1:]).astype(np.uint8)
    f=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))); lab_=np.full((H,W),cv2.GC_BGD,np.uint8); near=cv2.dilate(f,np.ones((9,9),np.uint8)); lab_[near>0]=cv2.GC_PR_BGD; lab_[f>0]=cv2.GC_PR_FGD; lab_[(cv2.erode(f,np.ones((5,5),np.uint8))>0)&(d>30)]=cv2.GC_FGD
    cv2.grabCut(im.astype(np.uint8),lab_,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK); c=((lab_==1)|(lab_==3)).astype(np.uint8); c|=((d>34)&(s>40)).astype(np.uint8)
    for q in big: cv2.fillPoly(c,[np.array(q,np.int32)],1)
    n,l,st,_=cv2.connectedComponentsWithStats(1-c); 
    for i in range(1,n):
        if st[i,4]<900: c[l==i]=1                                  # small holes inside petals, not the open wreath
    n,l,st,_=cv2.connectedComponentsWithStats(c); c=np.isin(l,np.where(st[:,4]>70)[0][1:]).astype(np.float32)
    a=np.clip(cv2.GaussianBlur(c,(0,0),1.)*1.5-.35,0,1); r=cv2.GaussianBlur((im/np.maximum(bg,1)).mean(2),(0,0),1.5); sh=np.clip(1-r-.006,0,.4)*1.25*np.clip(1-cv2.distanceTransform((c<.5).astype(np.uint8),cv2.DIST_L2,5)/34,0,1)
    o=a+sh*(1-a); col=(im*a[...,None]+np.float32([70,98,128])*(sh*(1-a))[...,None])/np.maximum(o,1e-3)[...,None]; return np.dstack([col,o*255]).clip(0,255).astype(np.uint8)
# three single blossoms of the wreath picture: corner of a 100px window, then outline in eighths of a pixel
ONE=dict(b1=(850,232,[(370,137),(420,150),(460,195),(472,245),(460,310),(500,280),(560,277),(620,297),(658,345),(663,395),(640,450),(590,480),(520,482),(545,530),(547,590),(520,640),(470,672),(420,678),(370,655),(335,605),(322,550),(335,500),(290,540),(230,548),(170,525),(130,470),(128,410),(165,360),(225,337),(285,342),(262,290),(260,240),(280,180),(320,145)]),
 b2=(464,1388,[(400,68),(455,75),(500,110),(525,170),(520,245),(560,225),(640,215),(710,240),(755,300),(755,370),(715,425),(655,458),(700,480),(735,540),(740,610),(715,680),(655,725),(590,732),(525,710),(475,660),(448,615),(438,680),(400,750),(340,782),(280,788),(210,765),(165,710),(158,640),(175,570),(215,512),(150,500),(90,455),(55,395),(55,325),(90,275),(150,255),(220,258),(290,285),(275,225),(283,150),(325,95)]),
 b3=(464,12,[(385,100),(430,115),(475,160),(492,215),(487,262),(530,230),(590,218),(650,235),(685,290),(683,350),(650,410),(615,435),(650,470),(662,530),(645,600),(600,645),(540,658),(480,640),(430,595),(400,545),(385,600),(345,660),(285,688),(220,685),(165,650),(142,590),(145,530),(175,475),(125,445),(90,390),(80,330),(95,275),(140,240),(200,230),(250,240),(292,262),(278,210),(290,160),(335,115)]))
def bloom(p,x,y,q):
    c=cv2.resize(cv2.imread(p)[y:y+100,x:x+100],(800,800),interpolation=cv2.INTER_CUBIC); q=np.array(q,np.float32); m=np.zeros((800,800),np.uint8); cv2.fillPoly(m,[q.astype(np.int32)],255)
    m=cv2.GaussianBlur(m,(0,0),13); m=np.clip((m.astype(np.float32)-138)*7,0,255); m=cv2.GaussianBlur(m,(0,0),2.5).astype(np.uint8); o=np.dstack([c,m]); a,b=q.min(0),q.max(0); r=int((b-a).max()/2+8); cx,cy=((a+b)/2+400).astype(int)
    return cv2.resize(cv2.copyMakeBorder(o,400,400,400,400,cv2.BORDER_CONSTANT)[cy-r:cy+r,cx-r:cx+r],(220,220),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    A,B,O=sys.argv[1:4]; a,b=lift(A,BIG),lift(B); sv=lambda n,q:cv2.imwrite(f'{O}/{n}.png',q)
    sv('start',a[0:650,0:550]); sv('end',a[780:1536,410:1024]); sv('side_r',a[85:475,905:1024]); sv('side_l',a[975:1350,0:135]); sv('climb',a[785:1190,885:1024]); sv('wreath',b)
    sv('garland',b[8:205,235:785])
    for k,v in ONE.items(): sv(k,bloom(B,*v))
