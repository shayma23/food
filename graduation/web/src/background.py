import cv2,numpy as np
import sys
im=cv2.imread(sys.argv[1]).astype(np.float32); H,W=im.shape[:2]; print(W,H)
w=round(H*1170/2532); x=int((W-w)*.42); c=im[:,x:x+w]; low=cv2.GaussianBlur(c,(0,0),5); g=(im-cv2.GaussianBlur(im,(0,0),5))
big=cv2.resize(low,(1170,2532),interpolation=cv2.INTER_CUBIC)
t=np.concatenate([g,g[::-1]],0); t=np.concatenate([t,t[:,::-1]],1)[:2532,:1170]; t=np.pad(t,((0,2532-t.shape[0]),(0,0),(0,0)),mode='reflect')   # the picture's own grain at its own size
o=(big+t).clip(0,255).astype(np.uint8); cv2.imwrite('pearl.png',o); print('mean source',im.mean((0,1))[::-1].round(),'phone',o.mean((0,1))[::-1].round())
