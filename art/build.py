import numpy as np,json,sys,cv2
from PIL import Image
import mini
F=np.load('mini/f.npy')[:,:132];n=[k for k,_ in mini.ORDER];C=9;h,w=F.shape[1:3];S=np.zeros((-(-len(n)//C)*h,C*w,4),np.uint8)
for i,q in enumerate(F):S[i//C*h:i//C*h+h,i%C*w:i%C*w+w]=q
Image.fromarray(S).quantize(256,method=2,dither=0).save('site2/mini.png',optimize=True)
json.dump({k:i for i,k in enumerate(n)},open('mini/index.json','w'));print(len(n),S.shape)
import importlib
src=open('bgs.py').read().split("S={'1")[0];ns={};exec(src,ns);Dr,ramp,glow,Y,X,D,put,Cc=[ns[k] for k in('Dr','ramp','glow','Y','X','D','put','C')]
W,H=428,240
# comedy club: brick wall, one spotlight, one mic
v=.7+glow(214,96,58,4.2,.9);br=(np.floor(Y/9)%2)*9;mort=((Y%9)<1)|(((X+br)%18)<1);g=np.random.RandomState(2);tone=g.rand(40,60)[(Y//9).astype(int),((X+br)//18).astype(int)]
im=ramp(v+tone*.7-mort*.8,'1c0c16 341420 54202a 7c3334 a94f3e d98452 ffc27a');im[(np.abs(X-214)<10+(Y)*.36)&(Y<168)&(D>.30)]=Cc('ffd99a')
d=Dr(im);d.r(0,168,W,72,'1a0d18');d.e(214,178,92,13,'d98452');d.e(214,177,84,11,'ffc27a');d.r(0,166,60,3,'341420')
d.r(268,130,22,4,'1a0d18');d.l([(271,134),(265,176)],'1a0d18',2);d.l([(287,134),(293,176)],'1a0d18',2);d.r(274,120,5,10,'9fd0d8')
d.r(196,104,2,70,'120810');d.e(197,175,9,3,'120810');d.l([(197,104),(205,96)],'120810',2);d.e(206,95,3,3,'2a2030')
d.e(221,88,8,10,'120810');d.p([(206,102),(236,102),(238,140),(205,140)],'120810');d.r(208,140,10,36,'120810');d.r(224,140,10,36,'120810');d.l([(208,104),(200,118),(206,98)],'120810',5);d.l([(235,104),(250,114),(262,98)],'120810',5)
for y,s,c,rim in((196,7,'241020','7c3334'),(214,11,'160a14','54202a'),(238,16,'0d060c','341420')):
    x=-6
    while x<W+16:
        k=s*g.uniform(.88,1.12);yy=y+g.randint(-3,4);d.e(x,yy-1,k,k*1.15,rim);d.e(x,yy+1,k,k*1.15,c);d.e(x,yy+k*2.6,k*2,k*1.7,c);x+=k*g.uniform(2.4,3.2)
comedy=d.a()
b=np.load('bgs.npz')
def save(a,nm): Image.fromarray(a.astype(np.uint8)).quantize(128,method=2,dither=0).save(f'site2/{nm}.png',optimize=True)
save(b['1'],'art-concerts');save(comedy,'art-comedy');save(b['4'],'art-festivals');save(b['2'],'art-films')
# portrait for the about section, on the floodlit ground's sky
sk=ramp(.6+Y/H*2.2+glow(350,60,60,3.2)+glow(70,80,50,2.4),'101a33 16274a 24345a 4a4560 855c55 c98a4b f6cb80');fr=np.load('fr.npy')[50];o=sk.copy();m=fr[...,3]>0;o[24:240,58:370][m]=fr[...,:3][m];save(o,'art-about')
