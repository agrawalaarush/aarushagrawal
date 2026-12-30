import numpy as np
from PIL import Image
R=np.load('fr.npy');n,H,W,_=R.shape;C=8;rows=-(-n//C)
S=np.zeros((rows*H,C*W,4),np.uint8)
for i,f in enumerate(R):S[i//C*H:i//C*H+H,i%C*W:i%C*W+W]=f
a=S[...,3]>0;print(n,len(np.unique(S[a][:,:3].astype(np.int32)@[65536,256,1])))
Image.fromarray(S).quantize(256,method=2,dither=0).save('site2/frames.png',optimize=True)
