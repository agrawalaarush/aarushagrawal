import numpy as np, cv2, sys, os
O=os.environ.get('O','C')
from multiprocessing import Pool
W,H=312,216; U=34.8; CY=-1.0; D=16.0; N=84; LW=1.7
f=np.float32
def hx(s): return [tuple(int(c[i:i+2],16) for i in (0,2,4)) for c in s.split()]
RAMP={0:hx('0a0a10 14141d 1f1f2b 312e3a 5a4c48 cf9c55'),1:hx('34170e 61321a 90531f ba7a33 dba14f f5ca7c'),
2:hx('07080d 10121a 1b1e29 2b303f 485063 8b96ab'),3:hx('4b4f63 7d8297 aeb1bd d3d3d3 ebe9e0 ffffff'),
4:hx('050609 0c0d13 151720 222531 353a49 5c6476'),7:hx('07080d 10121a 1b1e29 2b303f 626d80 c9b48a'),
6:hx('8f98a8 b4bcc8 d2d8de e8ecee f7f8f6 ffffff'),5:hx('05060f 0d1233 1d2c6b 4a3f9c 58b6c9 f2fbff')}
BLK=hx('08080d 101019 1a1a25 2a2932 4d4341 bd8d52'); CRM=hx('4d4552 85736f b89f83 dfc797 f5e5be fffbec'); OLV=hx('14170f 232818 383e23 565b31 827f44 d0b26a')
RAMP[0]={'A':BLK,'B':CRM,'C':CRM,'D':OLV}[O]; RAMP[8]={'A':CRM,'B':CRM,'C':CRM,'D':BLK}[O]; RAMP[9]=BLK; RAMP[10]=hx('23262f 4a4f5c 7e8492 b3b8bf e2e2de ffffff'); RAMP[11]=hx('16161e 4a4a52 8d8a86 cfc8b8 f1ead8 fffdf4')
SHORT=O in 'CD'
def uv(p): return p[:,0]-.12*np.clip((p[:,1]+3)/1.3,0,1), p[:,1]
def flap(u,y,w=1.0):      # shirt collar wing
    a=np.abs(u); lo=-1.62-.95*np.clip((a-.30)/.62,0,1)*1.0
    return (y>-2.52)&(a<.62+.42*np.clip((-1.55-y)/.95,0,1))&(a>.50*np.clip((y+2.75)/1.05,0,1)+.02)&(y>-2.1-.55*np.clip((a-.15)/.75,0,1))
def layers(p):
    u,y=uv(p);a=np.abs(u);front=p[:,2]>-.35; n=len(p); m=np.zeros(n,int); bump=np.zeros(n,f)
    if O=='A':
        e=.80*np.clip((y+4.7)/2.6,0,1.1); m[a<e]=8; lap=(a>=e)&(a<e+.50*np.clip((y+4.7)/1.6,0,1)-.22*((y>-3.02)&(y<-2.86)))&(y<-1.9); bump[lap]=.05
        fl=flap(u,y); m[fl]=8; bump[fl]=.10; m[(a<.50*(y+2.85)/1.05)&~fl]=1
        pk=(np.abs(u-1.05)<.32)&(np.abs(y+3.62)<.035); bump[pk]=-.03
    if O=='B':
        fl=flap(u,y); bump[fl]=.10; m[(a<.46*(y+2.75)/1.05)&~fl]=1; pl=(np.abs(u)<.13)&(y<-2.75); bump[pl]=.03
        A=np.array([1.25,-1.95]);D_=np.array([-1.55,-5.6])-A;L=np.hypot(*D_);dd=np.abs((p[:,0]-A[0])*D_[1]-(p[:,1]-A[1])*D_[0])/L; st=dd<.23; m[st]=9; bump[st]=.07
    if O=='C':
        q_=np.sqrt((u/.80)**2+((y+1.52)/.62)**2); m[q_<1]=1; rb=(q_>=1)&(q_<1.22); bump[rb]=.045
        A=np.array([1.12,-1.95]);D_=np.array([-1.55,-5.6])-A;L=np.hypot(*D_);dd=np.abs((p[:,0]-A[0])*D_[1]-(p[:,1]-A[1])*D_[0])/L; st=dd<.175; m[st]=9; bump[st]=.065
    if O=='D':
        e=.42+.16*np.clip((-y-2),0,3); m[a<e]=8; bump[(a>=e)&(a<e+.13)]=.04
        q_=np.sqrt((u/.72)**2+((y+1.52)/.55)**2); m[(q_<1)]=1; bump[(q_>=1)&(q_<1.2)&(a<e)]=.03
        fl=flap(u,y); m[fl]=0; bump[fl]=.10
        pk=(np.abs(a-1.08)<.34)&(y<-3.25)&(y>-4.15); bump[pk]=.05; bump[(np.abs(a-1.08)<.36)&(y<-3.25)&(y>-3.5)]=.08
    m[~front]=0; bump[~front]=0
    if O=='C': m[(~front)&(a<.70)&(y>-2.2)]=1
    return m,bump
B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.-.47
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def cap(p,a,b,r1,r2=None):
    a=np.array(a,f);b=np.array(b,f);ba=b-a;pa=p-a
    h=np.clip(pa@ba/(ba@ba),0,1); r=r1 if r2 is None else r1+(r2-r1)*h
    return np.linalg.norm(pa-h[:,None]*ba,axis=1)-r
def ell(p,c,r): 
    r=np.array(r,f);q=(p-np.array(c,f))/r;k=np.linalg.norm(q,axis=1);return (k-1)*r.min()
def box(p,c,h,r):
    q=np.abs(p-np.array(c,f))-np.array(h,f)+r
    return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
def cyl(p,z0,z1,r):
    d=np.stack([np.hypot(p[:,0],p[:,1])-r,np.abs(p[:,2]-(z0+z1)/2)-(z1-z0)/2],1)
    return np.minimum(d.max(1),0)+np.linalg.norm(np.maximum(d,0),axis=1)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def ik(s,w,l1,l2,pole):
    s=np.array(s,float);d=w-s;L=min(np.linalg.norm(d),(l1+l2)*.995);u=d/np.linalg.norm(d)
    a=(l1*l1-l2*l2+L*L)/(2*L);h=np.sqrt(max(l1*l1-a*a,0));p=np.array(pole,float);p-=u*(p@u);p/=np.linalg.norm(p)
    return s+u*a+p*h
KT=[0,.07,.13,.20,.29,.37,.45,.57,.69,.79,.89,1]
KEY=dict(
 gx=[-14,-14,0,1,0,-5,-4,0,0,0,0,0], gy=[-3,-3,-1,0,0,13,13,2,0,0,0,0],
 op=[1.15,1.15,1.5,1.3,1.25,.95,.9,1.12,1.05,.9,.85,.9],
 bl=[0,0,17,5,2,0,3,9,6,-2,-4,-3], br=[0,0,17,19,17,3,6,15,9,-3,-5,-4], fu=[0,0,0,2,4,2,0,0,0,8,9,7],
 sm=[0,0,0,.15,.45,.55,.8,1,1,.7,.75,1], oo=[0,0,1,.25,0,0,0,0,0,0,0,0], gr=[0,0,0,0,0,0,.1,.36,.36,.1,.1,.3],
 ti=[-5,-5,2,12,16,8,3,-1,-2,-3,-3,-3], ya=[-1,-1,.3,.2,0,-.5,-.4,0,0,0,0,0], pi=[0,0,-.6,0,.2,1.1,1.1,.2,0,0,0,0],
 le=[0,0,-.5,.6,1.2,.8,.5,.6,.6,.9,1.2,1.2], ro=[.04,.04,-.01,-.065,-.095,-.03,.02,.035,.02,0,0,0],
 sh=[0,0,.17,.03,0,0,.04,.12,.16,.14,.1,.1])
def ex(t):
    i=min(np.searchsorted(KT,t,side='right')-1,len(KT)-2); u=ss(KT[i],KT[i+1],t)
    return {k:v[i]+(v[i+1]-v[i])*u for k,v in KEY.items()}
PV=np.array([0,-5.8,0.])
def body(t):
    x=ex(t);c,s_=np.cos(x['ro']),np.sin(x['ro']); R=np.array([[c,-s_,0],[s_,c,0],[0,0,1]]); T=np.array([0,x['sh'],x['le']*.55])
    return R,T
def eyeat(M): v=M@np.array([327,504,1.])/8; return np.array([(v[0]-W/2)/U,CY-(v[1]-H/2)/U])
def pose(t):
    e=ss(.04,.86,np.clip((t-.33)/.53,0,1)); 
    P0,P1,P2=np.array([.15,-5.35,1.5]),np.array([-.5,-2.2,2.6]),np.array([-.56,-.05,1.35+.5*ex(t)['le']])
    P2[:2]+=eyeat(M_(t))-EYE0
    c=(1-e)**2*P0+2*e*(1-e)*P1+e*e*P2
    d=np.array([-.62,-.52,.62])*(1-ss(.1,.9,e))+np.array([0,0,1.])*ss(.1,.9,e); d/=np.linalg.norm(d)
    roll=.30*(1-ss(.2,.95,e)); up=np.array([np.sin(roll),np.cos(roll),0.])
    x=np.cross(up,d);x/=np.linalg.norm(x);y=np.cross(d,x)
    return c,np.stack([x,y,d]),e   # rows local axes
def scene(t):
    c,R,e=pose(t); wl=lambda v:c+np.array(v)@R
    wr=wl([-.98,-.5,-.4]); wL=wl([.42,-.98,.75])
    BR_,BT=body(t); inv=lambda p:((p-(PV+BT).astype(f))@BR_.astype(f)+PV.astype(f)).astype(f)
    fw=lambda v:list(BR_@(np.array(v)-PV)+PV+BT)
    sr,sl=fw([-1.72,-2.55,-.35]),fw([1.72,-2.55,-.35])
    er=ik(sr,wr,2.35,2.3,[-.5,-1,.25]); el=ik(sl,wL,2.35,2.3,[.6,-1,.1])
    a_=(el-wL)/np.linalg.norm(el-wL); vw=np.array([.05,-.2,1.]); nn=vw-a_*(vw@a_); nn/=np.linalg.norm(nn)
    WR=np.stack([np.cross(a_,nn),a_,nn]); WC=wL+(el-wL)*.2+nn*.27     # watch frame: 12 o'clock, along the arm, outwards
    def F(p):
        q=((p-c.astype(f))@R.T.astype(f))
        pw=p; p=inv(p)
        fold=.028*np.sin(p[:,1]*6+3*np.sin(p[:,0]*2.2))
        t0=smin(cap(p,(-1.42,-2.45,-.35),(1.42,-2.45,-.35),.56),box(p,(0,-5,-.35),(1.62,2.6,.8),.7),.5)
        t0=smin(t0,cap(p,(-.8,-2.0,-.5),(1.0,-2.0,-.5),.36),.45)
        t0=t0-layers(p)[1]
        p=pw
        if SHORT:
            k_=.78 if O=='C' else 1.0
            sv=lambda s_,el:cap(p,s_,np.array(s_)+(np.array(el)-np.array(s_))*k_,.54,.50)
            ar=np.minimum(sv(sr,er),sv(sl,el))
            if O=='D':
                ro=lambda el,w:cap(p,el,np.array(el)+(np.array(w)-np.array(el))*.22,.47,.45)
                ar=np.minimum(ar,np.minimum(ro(er,wr),ro(el,wL)))
        else:
            arm=lambda s_,el,w:smin(cap(p,s_,el,.53,.43),cap(p,el,w,.43,.30),.18)
            ar=np.minimum(arm(sr,er,wr),arm(sl,el,wL))
        ho=smin(t0,ar,.14)+fold
        sk=ell(q,(-.86,-.12,-.05),(.2,.46,.36))
        sk=smin(sk,cap(q,(-.98,-.5,-.4),(-.88,-.25,-.1),.24),.12)
        for y in(.14,-.08,-.3,-.5): sk=np.minimum(sk,np.minimum(cap(q,(-.88,y,.12),(-.82,y+.02,.58),.115),cap(q,(-.82,y+.02,.58),(-.46,y+.05,.66),.108)))
        sk=np.minimum(sk,cap(q,(-.88,.3,.0),(-.6,.6,.3),.11))
        L=ell(q,(.05,-.62,1.15),(.45,.17,.44)); L=smin(L,cap(q,(.42,-.98,.75),(.2,-.7,1.0),.26),.14)
        for z in(.86,1.08,1.3,1.5): L=np.minimum(L,np.minimum(cap(q,(-.25,-.6,z),(-.54,-.36,z),.115),cap(q,(-.54,-.36,z),(-.56,-.02,z+.02),.105)))
        L=np.minimum(L,np.minimum(cap(q,(.3,-.6,.95),(.56,-.3,1.1),.13),cap(q,(.56,-.3,1.1),(.55,.02,1.2),.11)))
        sk=np.minimum(sk,L)
        if SHORT:
            fa=lambda s_,el,w:smin(cap(p,s_,el,.36,.33),cap(p,el,w,.35,.215),.15)
            sk=smin(sk,np.minimum(fa(sr,er,wr),fa(sl,el,wL)),.08)
        cb=np.minimum(box(q,(0,-.05,0),(.68,.48,.32),.08),box(q,(-.5,-.08,.28),(.17,.44,.24),.1))
        cb=np.minimum(cb,box(q,(0,.48,-.05),(.27,.17,.34),.06)); cb=np.minimum(cb,box(q,(.0,1.0,.0),(.42,.25,.3),.06)); cb=np.minimum(cb,box(q,(0,.7,0),(.2,.12,.2),.03))
        cb=np.minimum(cb,cap(q,(-.48,.44,.1),(-.48,.52,.1),.1))
        wh=np.minimum(np.minimum(cyl(q,.3,.55,.4),cyl(q,.55,1.95,.44)),np.maximum(cyl(q,1.9,2.4,.52),-cyl(q,1.96,2.6,.455)))
        ru=np.minimum(cyl(q,.72,.95,.465),cyl(q,1.35,1.72,.47)); ru=np.minimum(ru,np.maximum(cyl(q,2.36,2.43,.53),-cyl(q,1.96,2.6,.455)))
        ru=np.minimum(ru,np.maximum(cyl(q,1.93,2.42,.462),-cyl(q,1.94,2.6,.445)))
        gl=cyl(q,1.8,1.99,.45); fl=box(q,(0,1.0,.3),(.35,.18,.03),.02)
        st=1e3*np.ones(len(p),f)
        if SHORT:
            q3=((p-WC.astype(f))@WR.T.astype(f)); rr=np.hypot(q3[:,0],q3[:,1])
            st=np.maximum(np.abs(np.hypot(q3[:,0],(q3[:,2]+.27)))-.29,np.abs(q3[:,1])-.115-.03*(np.abs(q3[:,0])<.3))
        case=np.maximum(rr-.245,np.abs(q3[:,2]-.04)-.055); case=np.minimum(case,np.linalg.norm(q3-np.array([0,-.27,.04],f),axis=1)-.045)
        dial=np.maximum(rr-.19,np.abs(q3[:,2]-.06)-.045)
        return np.stack([ho,sk,cb,wh,ru,gl,fl,st,case,dial],1),q
    F.inv=inv; F.watch=(WC,WR); F.arm=(sr,er,wr,sl,el,wL)
    return F
MID=[0,1,2,3,4,5,6,7]

SK=cv2.imread('up.png'); K=.0042; OX,OY=478,570
P=lambda L:np.array(L,np.int32)
def pm(L,th=0,closed=True,blur=0):
    th=int(round(th*LW))
    m=np.zeros((1000,900),np.uint8)
    if th: cv2.polylines(m,[P(L)],closed,255,th,cv2.LINE_AA)
    else: cv2.fillPoly(m,[P(L)],255,cv2.LINE_AA)
    return cv2.GaussianBlur(m,(0,0),blur) if blur else m
def curve(L,closed=False,n=14):
    Q=[np.array(q,float) for q in L]; Q=[Q[-1]]+Q+[Q[0],Q[1]] if closed else [Q[0]]+Q+[Q[-1]]; o=[]
    for i in range(1,len(Q)-2):
        for u in np.linspace(0,1,n,endpoint=False):
            a,b,c,d=Q[i-1:i+3]; o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    if not closed:o.append(Q[-2])
    return np.round(o).astype(int)
LR=curve([(420,472),(440,452),(500,435),(560,434),(593,447),(592,490),(578,540),(540,558),(480,560),(445,545),(425,505)],True)
LL=curve([(206,487),(250,464),(330,458),(358,472),(356,505),(345,545),(325,565),(270,577),(230,573),(212,545)],True)
BR=curve([(356,492),(371,475),(395,474),(416,492)])
frames=np.maximum.reduce([pm(LR,9),pm(LL,9),pm(BR,9,False)])
shine=np.maximum.reduce([pm([(470,440),(500,434),(540,433)],7,False),pm([(262,461),(296,459)],7,False),pm([(593,452),(593,478)],6,False)])
temple=pm(curve([(596,449),(625,476),(656,522)]),9,False)
face=pm(curve([(284,470),(290,380),(330,300),(450,260),(580,290),(626,400),(640,520),(642,640),(632,715),(600,765),(540,808),(480,826),(420,815),(368,790),(320,725),(285,660),(268,600),(274,530)],True))
ear=pm(curve([(645,570),(662,543),(692,534),(716,556),(722,590),(708,630),(690,662),(665,670),(645,655)],True))
neck0=pm([(368,780),(384,900),(392,995),(668,995),(676,905),(646,810),(632,700)])
flare=pm(np.vstack([curve([(392,850),(386,895),(376,925),(360,948),(338,966)]),P([(338,1000),(706,1000)]),curve([(706,966),(690,948),(680,925),(672,895),(656,850)])]))
neck=np.maximum(neck0,flare)
sil=np.maximum(face,ear)   # the mini body draws its own neck
# smooth form shading measured from the photo, features removed first
im=cv2.cvtColor(SK,cv2.COLOR_BGR2LAB)
hole=np.maximum.reduce([cv2.dilate(frames,np.ones((13,13))),cv2.dilate(temple,np.ones((13,13))),pm([(262,440),(300,428),(400,415),(480,398),(535,402),(562,432),(562,505),(500,512),(430,500),(420,450),(365,470),(355,530),(280,530)])*1])
hole=((hole>40)*255).astype(np.uint8)
hole=np.maximum(hole,np.maximum(pm([(498,585),(548,588),(552,672),(505,672)]),pm([(296,600),(345,612),(345,672),(300,672)])));hole=((hole>40)*255).astype(np.uint8)
frng=pm([(270,440),(270,280),(620,280),(630,430),(600,385),(500,392),(400,392),(320,402)]); 
lum=im[...,0].copy(); 
base=cv2.inpaint(lum,np.maximum(hole,(frng>0).astype(np.uint8)*255),7,cv2.INPAINT_TELEA)
base=cv2.bilateralFilter(cv2.medianBlur(base,15),0,38,12); base=cv2.GaussianBlur(base,(0,0),5).astype(f)
VS=np.clip((base-22)/(172-22),0,1)**.92
VS=VS*.93+.03
beard=np.maximum(pm(curve([(622,500),(642,560),(642,640),(630,716),(600,768),(540,812),(480,830),(420,818),(366,792),(320,728),(284,662),(300,650),(322,690),(352,712),(400,735),(450,728),(500,722),(540,694),(562,640),(590,590),(608,540)],True),blur=9),
 pm(curve([(322,634),(345,612),(385,602),(430,600),(480,602),(520,614),(498,626),(450,622),(400,628),(345,645)],True),blur=4))/255.
soul=pm(curve([(360,672),(395,669),(430,664),(424,684),(385,690)],True),blur=5)/255.
nose=pm(curve([(376,486),(392,500),(388,545),(372,572),(346,574),(352,545),(366,520)],True),blur=6)/255.
sock=np.maximum(pm(curve([(432,470),(470,452),(520,452),(556,470),(540,502),(490,512),(440,500)],True),blur=8),pm(curve([(282,500),(310,482),(350,484),(362,505),(335,532),(290,530)],True),blur=8))/255.
VS=VS*.86; VS=VS*(1-.36*beard)*(1-.4*soul)*(1-.26*nose)*(1-.2*sock)-.05*beard
VS=np.where(neck>0,np.where(face>0,VS,VS*.82),VS)
VS=np.where(face>0,np.maximum(VS,.135),np.where(neck>0,VS-.03,VS))
for y_ in range(850,1000):          # the curve into the shoulders carries on the tone at the neck's edge
    c_=np.where(neck0[min(y_,960)]>0)[0]; VS[y_,:c_[0]+10]=VS[min(y_,940),c_[0]+14]; VS[y_,c_[-1]-10:]=VS[min(y_,940),c_[-1]-14]
SKV=np.where(sil>0,np.clip(VS*.9+.085,.02,1),0).astype(f)
# hair: overlapping curls as a height field, lit like everything else
HO=curve([(255,430),(222,385),(232,310),(285,235),(368,185),(465,165),(570,182),(652,248),(704,340),(716,430),(684,500),(662,520),(648,450),(618,372),(560,322),(500,318),(440,312),(380,318),(325,340),(292,385),(280,425)],True)
hm=pm(HO); rng=np.random.RandomState(11); yy,xx=np.mgrid[0:1000,0:900].astype(f)
hh=np.full((1000,900),-1e3,f); gr=np.zeros((1000,900),f); pts=[]
for _ in range(9000):
    x,y=rng.randint(215,735),rng.randint(160,565)
    if hm[y,x]>0 and all((x-a)**2+(y-b)**2>31**2 for a,b in pts): pts.append((x,y))
pts.sort(key=lambda q:q[1])
for x,y in pts:
    R=rng.uniform(30,56);dx,dy=xx-x,(yy-y)*rng.uniform(.75,1.1);d=np.hypot(dx,dy);ph=rng.uniform(0,6.28);sg=rng.choice([-1,1])
    dome=95*np.sqrt(np.clip(1-((x-475)/290)**2-((y-400)/290)**2,0,1))
    z=dome+y*.10+rng.uniform(-14,14)+np.sqrt(np.clip(R*R-d*d,0,None))*1.0
    sw=np.sin(sg*np.arctan2(dy,dx)+d*.2+ph); z=np.where(d<R,z+sw*4.5,-1e3)
    up=z>hh; hh=np.where(up,z,hh); gr=np.where(up,sw*np.clip(d/R*1.6,0,1),gr)
hair=((hh>-500)*255).astype(np.uint8); hf=cv2.GaussianBlur(np.where(hh>-500,hh,0).astype(f),(0,0),2.2)
gx,gy=cv2.Sobel(hf,cv2.CV_32F,1,0,ksize=3)/8,cv2.Sobel(hf,cv2.CV_32F,0,1,ksize=3)/8
nl=np.sqrt(gx*gx+gy*gy+1); hd=(-gx*.52+gy*.0-gy*.62+.58)/nl
HV=.10+.50*np.clip(hd,0,1)**1.5+.17*gr*np.clip(hd+.2,0,1)+.30*np.clip((xx-430)/300,0,1)*np.clip(hd,0,1)+.12*np.clip((330-yy)/160,0,1)
HV=cv2.GaussianBlur(HV.astype(f),(0,0),2)
STR=[pm(curve(q),w_,False) for q,w_ in [([(330,335),(322,365),(338,392),(362,398),(372,382)],11),([(400,325),(392,358),(408,384),(432,380),(434,362)],11),([(455,320),(462,352),(486,374),(512,366),(508,348)],11),([(545,325),(560,352),(552,378),(530,384)],10),([(292,380),(282,408),(292,430)],11),([(610,370),(628,400),(622,430)],10)]]
nape=pm(curve([(636,690),(658,670),(664,700),(650,732),(636,728)],True))
CUT=0   # frames below this get their pupils drawn live on the page
def eyes(kr,kl,x,live=False):
    L=[]
    for (A,B_),k,(cx,cy,r),shut in (
      (([(442,486),(465,468),(492,460),(522,466),(548,485)],[(520,499),(480,500)]),kr,(494,480,17),[(440,484),(468,496),(496,500),(522,496),(549,484)]),
      (([(289,514),(305,496),(329,488),(348,494),(354,508)],[(332,520),(306,520)]),kl,(327,504,16),[(289,512),(308,520),(330,521),(354,509)])):
        if k>=1: L.append((pm(curve(shut),9,False),(26,12,9))); continue
        op=x['op']*(1-.45*k)-max(x['gy'],0)*.03; mid=(A[0][1]+A[-1][1])/2
        T=[(a_,mid-(mid-y)*(op if 0<i<len(A)-1 else 1)) for i,(a_,y) in enumerate(A)]; Bt=[(a_,mid+(y-mid)*(.55+.45*min(op,1.4))) for a_,y in B_]
        w=pm(np.vstack([curve(T),P(Bt)])); L.append((w,(222,190,140) if op>1.15 else (206,170,118)))
        i_=np.zeros_like(w);cv2.circle(i_,(int(cx+x['gx']),int(cy+x['gy']*.7)),r if op<1.3 else r-2,255,-1,cv2.LINE_AA); L.append((np.minimum(i_,w)*(not live),(38,18,12)))
        if x['gy']<6 and k==0 and not live:
            g_=np.zeros_like(w);cv2.circle(g_,(int(cx+x['gx']+6),cy-7),5,255,-1); L.append((np.minimum(g_,w),(255,240,205)))
        L.append((pm(curve(T),9,False),(22,10,8)))
    return L
def brows(x):
    f_=lambda q,up,ix:[(a_,y-up+x['fu']*np.clip(1-abs(a_-ix)/70,0,1)*1.5) for a_,y in q]; c_=lambda q:curve(q).tolist()
    return [pm(c_(f_([(280,449),(300,431),(345,419),(400,421)],x['bl'],400))+c_(f_([(398,440),(350,441),(300,453)],x['bl'],400))),
            pm(c_(f_([(404,428),(440,415),(490,403),(530,410),(558,432)],x['br'],404))+c_(f_([(530,429),(480,425),(430,441)],x['br'],404)))]
def mouth(x):
    n_=np.array([(346,644),(364,644),(400,640),(440,637),(476,637),(494,640)],float); s_=np.array([(318,642),(345,649),(400,633),(450,627),(500,630),(523,613)],float)
    g_=np.array([(308,628),(338,640),(400,632),(450,625),(504,618),(533,596)],float)
    q=n_+(s_-n_)*x['sm']; q=q+(g_-q)*x['gr']; L=[]
    if x['oo']>.4:
        o=x['oo']; e_=lambda rx,ry:cv2.ellipse(np.zeros((1000,900),np.uint8),(412,647),(int(rx),int(ry)),-3,0,360,255,-1)
        return [(e_(42*o,30*o),(178,88,54)),(e_(28*o,18*o),(38,16,11))]
    d=6+26*x['gr']; low=[(q[1][0]+6,q[1][1]+6),(q[2][0],q[2][1]+d),(q[3][0],q[3][1]+d),(q[4][0]-12,q[4][1]+d*.7)]
    lip=[(a_,y+20) for a_,y in low[1:3]]
    L.append((pm(curve(low+[(low[-1][0]-12,low[-1][1]+9)]+lip[::-1]+[(low[0][0]+8,low[0][1]+9)],True)),(178,88,54)))
    if x['gr']>.2:
        L.append((pm(np.vstack([curve(q),P(low[::-1])])),(38,16,11)))
        tq=[q[2]+(q[1]-q[2])*.2,q[2],q[3],q[3]+(q[4]-q[3])*.35]; t_=[(a_,y+d*.72) for a_,y in tq]; L.append((pm(np.vstack([curve(tq),P(t_[::-1])])),(226,204,168)))
    else: L.append((pm(curve([(low[1][0]-20,low[1][1]+11),(low[2][0]-4,low[2][1]+10)]),6,False),(219,130,84)))
    L.append((pm(curve(q),9 if x['gr']<.2 else 7,False),(38,16,11)))
    c=q[-1]
    if x['sm']>.35: L.append((pm(curve([(c[0]-4,c[1]-34*x['sm']),(c[0]+14,c[1]-6),(c[0]+12,c[1]+22),(c[0]+3,c[1]+44*x['sm'])]),9,False),(72,34,17)))
    if x['sm']>.35: c=q[0]; L.append((pm(curve([(c[0]+4,c[1]-36*x['sm']),(c[0]-9,c[1]-10),(c[0]-5,c[1]+14)]),8,False),(52,23,14)))
    if x['sm']<=.35: L.append((pm([(c[0],c[1]-3),(c[0]+8,c[1]+5)],8,False),(97,50,26)))
    return L
FEAT=[ (pm(curve([(338,560),(332,574),(342,586)]),8,False),(72,34,17)),(pm(curve([(384,547),(398,543),(410,549),(404,558),(390,558)],True)),(250,214,140)),(pm(curve([(364,592),(384,600),(404,596)]),8,False),(97,50,26)),(pm(curve([(440,540),(461,553),(463,572),(450,583)]),8,False),(97,50,26)),
 (pm(curve([(338,590),(350,582),(366,592),(352,597)],True)),(40,17,11)),(pm(curve([(394,584),(420,574),(446,580),(430,592),(402,594)],True)),(40,17,11))]
def warp(t,m,o=(0,0)):
    M=M_(t); M[:,2]+=M[:,:2]@np.array(o,float)
    big=cv2.warpAffine(m,M,(W*8,H*8),flags=cv2.INTER_LINEAR); return cv2.resize(big,(W,H),interpolation=cv2.INTER_AREA)
def lookk(t): return ss(.05,.2,t)*(1-ss(.5,.64,t))
def Mk(ang,dx,dy,sc=1.):
    M=cv2.getRotationMatrix2D((510,860),ang,K*U*8*sc)
    M[0,2]+=(W/2+((510-OX)*K+dx)*U)*8-510; M[1,2]+=(H/2-((OY-860)*K+dy-CY)*U)*8-860
    return M
EYE0=eyeat(Mk(-8,.05,-.05))
def M_(t):
    x=ex(t); return Mk(-6+x['ti']+np.degrees(x['ro']),-x['ro']*4.6,-.05*x['pi']+x['sh']*.55-.155*max(x['le'],0),1+.05*x['le'])
HR=np.array(hx('0d0807 1c110c 2f1c12 4c2e1b 7a4d29 b98243'))
def head(t,wink,blink,shade):
    """returns rgb, alpha drawn on the pixel grid"""
    ii,jj=np.mgrid[0:H,0:W]; dt=B[ii%4,jj%4]; x=ex(t); w8=lambda m,o=(0,0):warp(t,m,o); fo=(x['ya']*13,x['pi']*11); no=(x['ya']*17,x['pi']*13); ho=(x['ya']*4,x['pi']*7)
    rgb=np.zeros((H,W,3),int);al=np.zeros((H,W),bool)
    def ramp(mask,v,R,d):
        a=mask>127; ix=np.clip(np.floor(v*6+dt*d),0,5).astype(int); rgb[a]=np.array(R)[ix][a]; al[a]=1
    def flat(m,c,th=105,o=(0,0)): a=w8(m,o)>th; rgb[a]=c; al[a]=1
    flat(nape,HR[1])
    s_=w8(sil); v=w8(SKV)*255/np.maximum(s_,1); v=v*shade; ramp(s_,v,RAMP[1],.28); nm=(s_>127)&(w8(np.where((neck>0)&(face==0)&(ear==0),255,0).astype(np.uint8))>127); base_=rgb.copy(); nv=v
    flat(temple,(17,17,26),105,(fo[0]*.5,fo[1]))
    for m,c in FEAT: flat(m,c,105,no)
    for m,c in mouth(x): flat(m,c,100,fo)
    for m in brows(x): flat(m,(28,14,10),115,fo)
    for m,c in eyes(wink,blink,x,t<(CUT-.5)/(N-1)): flat(m,c,100,fo)
    flat(frames,(17,17,26),84,fo)
    for x,y in((468,456),(476,454),(566,447),(302,475)):
        g_=np.zeros((1000,900),np.uint8);cv2.circle(g_,(x,y),5,255,-1);flat(g_,(126,150,235),80,fo)
    g_=np.zeros((1000,900),np.uint8);cv2.circle(g_,(661,646),6,255,-1);flat(g_,(250,236,205),60)
    h_=w8(hair,ho); hv=w8(np.where(hair>0,HV,0).astype(f),ho)*255/np.maximum(h_,1); ramp(h_,hv*(.6+.4*shade),HR,.45)
    for q in STR: flat(q,HR[1],95,ho)
    return rgb,al,nm&(rgb==base_).all(-1),nv
def frame(a):
    t,wink,blink=a; F=scene(t)
    jj,ii=np.meshgrid(np.arange(W),np.arange(H)); X=(jj+.5-W/2)/U; Y=CY-(ii+.5-H/2)/U
    ro=np.array([0,CY,D],f); rd=np.stack([X,Y-CY,-D*np.ones_like(X)],-1).reshape(-1,3).astype(f); rd/=np.linalg.norm(rd,axis=1)[:,None]
    n=len(rd);T=np.full(n,10.5,f);act=np.arange(n);hit=np.zeros(n,bool);mat=np.zeros(n,int)
    for _ in range(90):
        p=ro+rd[act]*T[act][:,None]; d,_q=F(p); m=d.min(1); h=m<.006
        hit[act[h]]=1; mat[act[h]]=d[h].argmin(1); T[act]+=m*.85; act=act[(~h)&(T[act]<18.5)]
        if not len(act):break
    I=np.where(hit)[0]; p=ro+rd[I]*T[I][:,None]; m=np.array([0,1,2,3,4,5,6,7,10,11])[mat[I]]
    pb=F.inv(p); lm=layers(pb)[0]; sr,er,wr,sl,el,wL=[np.array(z_,f) for z_ in F.arm]
    def seg_(a_,b_):
        ba=b_-a_;h_=np.clip((p-a_)@ba/(ba@ba),0,1);w_=p-a_-h_[:,None]*ba;sd=np.cross(ba/np.linalg.norm(ba),[0,0,1.]);return np.linalg.norm(w_,axis=1),(p-a_)@ba/np.linalg.norm(ba),w_@sd,h_
    S4=[seg_(sr,er),seg_(er,wr),seg_(sl,el),seg_(el,wL)]; nd=np.stack([z_[0] for z_ in S4]); wh_=nd.argmin(0); onarm=(nd.min(0)<.60)&((np.abs(pb[:,0])>1.3)|(p[:,2]>.62))
    clo=m==0
    if O=='A':
        cuff=clo&onarm&((wh_%2)==1)&(np.choose(wh_,[z_[3] for z_ in S4])>.86)
    m=np.where(clo&~onarm,lm,m)
    if O=='A': m=np.where(cuff,8,m)
    tx=np.where(onarm,np.choose(wh_,[z_[2] for z_ in S4]),p[:,0]); ty=np.where(onarm,np.choose(wh_,[z_[1] for z_ in S4]),p[:,1])
    chk=(np.mod(tx+20,.235)<.032)|(np.mod(ty+20,.235)<.032)
    g=np.zeros_like(p)
    for k in range(3):
        o=np.zeros(3,f);o[k]=.02; g[:,k]=F(p+o)[0].min(1)-F(p-o)[0].min(1)
    g/=np.linalg.norm(g,axis=1)[:,None]+1e-6; q=F(p)[1]
    key=np.array([.52,.62,.58]);key/=np.linalg.norm(key)
    dif=np.clip(g@key,0,1); ao=np.clip(F(p+g*.22)[0].min(1)/.22,0,1)
    # shadow
    sh=np.ones(len(p));tt=np.full(len(p),.12)
    for _ in range(14):
        d=F((p+g*.04+key.astype(f)*tt[:,None]).astype(f))[0].min(1); sh=np.minimum(sh,np.clip(7*d/tt+.1,0,1)); tt+=np.clip(d,.06,.4)
    rim=np.clip(1-g[:,2],0,1)**2.2*np.clip(g[:,0]*.75+g[:,1]*.65,0,1)
    v=(.16+.62*dif*(.35+.65*sh))*(.45+.55*ao)+.75*rim
    hv=np.array([-.3,.5,1.]);hv/=np.linalg.norm(hv);sp=np.clip(g@hv,0,1)**30
    v=np.where(m==2,v*.8+.35*sp,v);v=np.where(m==3,v*1.05+.22,v);v=np.where(m==1,v*1.12+.05,v);v=np.where(m==6,.7+.3*sp,v);
    cr=((m==8)&(O in 'AC'))|((m==0)&(O in 'BC')); v=np.where(cr,v*.95+.24,v); v=np.where((m==0)&(O=='D'),v*1.05+.06,v); v=np.where(m==7,v*.6,v)
    if O=='B': v=np.where((m==0)&chk,v*.42,v)
    v=np.where((m==1)&(lm==1)&~onarm&(mat[I]==0),v*.74,v)
    ub,yb=uv(pb)
    if O in 'AB': v=np.where((m==(8 if O=='A' else 0))&~onarm&(np.abs(ub)<.04)&(np.mod(yb+20,.62)<.07)&(yb<-2.9),.2,v)
    if O=='A': v=np.where((m==8)&~onarm&(np.abs(ub-.12)<.015)&(yb<-2.85),v*.7,v);v=np.where(m==4,v*.7+.12*(np.sin(np.arctan2(q[:,1],q[:,0])*26)>0),v)
    wq=(p-F.watch[0])@F.watch[1].T; wr_=np.hypot(wq[:,0],wq[:,1]); wx,wy=wq[:,0],-wq[:,1]      # wx: towards 12, wy: towards the hand
    v=np.where(m==10,np.where(wr_>.222,.22,.62+.35*dif*sh),v)
    hand=lambda ang,L:(np.abs(wx*np.sin(ang)-wy*np.cos(ang))<.017)&(wx*np.cos(ang)+wy*np.sin(ang)>-.01)&(wx*np.cos(ang)+wy*np.sin(ang)<L)
    tick=(wr_>.135)&(wr_<.172)&((np.abs(wx)<.016)|(np.abs(wy)<.016))
    v=np.where(m==11,np.where(hand(np.radians(-58),.09)|hand(np.radians(62),.13)|(wr_<.022),.05,np.where(tick,.3,np.where(wr_>.165,.62,.93))),v)
    r=np.hypot(q[:,0],q[:,1]); an=np.arctan2(q[:,1],q[:,0])
    gv=np.select([r<.1,r<.17,r<.25,r<.33,r<.39],[.02,.36,.2,.52,.2],.02)
    gv=np.where((np.hypot(q[:,0]+.17,q[:,1]-.18)<.085),.97,gv); gv=np.where((np.hypot(q[:,0]-.16,q[:,1]+.17)<.06),.75,gv)
    v=np.where(m==5,gv,v)
    dit=B[ii%4,jj%4].reshape(-1)[I]*np.where(np.isin(m,(5,6,10,11)),0,.5)
    ix=np.clip(np.floor(v*6+dit),0,5).astype(int)
    out=np.zeros((n,4),np.uint8)
    for k in RAMP:
        s_=m==k; out[I[s_],:3]=np.array(RAMP[k])[ix[s_]]
    out[I,3]=255
    P=(ro+rd*T[:,None]); z=np.where(hit,P[:,2],-9).reshape(H,W); out=out.reshape(H,W,4); mt=np.where(hit,mat,-1).reshape(H,W)
    # depth-edge outline
    zz=np.pad(z,1,mode='edge'); nb=np.maximum.reduce([zz[1:-1,2:],zz[1:-1,:-2],zz[2:,1:-1],zz[:-2,1:-1]])
    ed=(nb-z>.32)&(z>-5)&(mt!=5); out[ed,:3]=(out[ed,:3]*.38).astype(np.uint8)//8*8+[3,3,8]
    front=(z>.6).astype(np.uint8); shd=cv2.warpAffine(front,np.float32([[1,0,-4],[0,1,5]]),(W,H)).astype(f)
    k=ss(.6,1,pose(t)[2]); hc,A,nm,nv=head(t,wink,blink,1-.42*k*shd*(Y<1.0))
    vis=A&(np.where(Y<-1.15,.05,.35)>z)
    out[vis,:3]=hc[vis]; out[vis,3]=255
    # neck and chest are one piece of skin: blend their shading across the join
    ch=np.zeros(n,bool); ch[I]=(m==1)&(lm==1)&~onarm&(mt.reshape(-1)[I]==0); ch=ch.reshape(H,W)&~vis; nk=nm&vis
    if ch.any() and nk.any():
        val=np.zeros(n,f); val[I]=v; val=np.where(nk,nv,val.reshape(H,W)).astype(f); cl=((mt==0)&~ch&~vis&(out[...,3]>0)).astype(np.uint8)      # stray collar pixels left on the join
        nc,lb,stt,_c=cv2.connectedComponentsWithStats(cl,connectivity=4); near=cv2.dilate((ch|nk).astype(np.uint8),np.ones((3,3)))>0
        for c_ in range(1,nc):
            if stt[c_,4]<30 and (near&(lb==c_)).any(): ch=ch|(lb==c_)
        un=(ch|nk).astype(f)
        dn=lambda q:cv2.distanceTransform((~q).astype(np.uint8),cv2.DIST_L2,5)
        d_=np.where(ch,dn(nk),dn(ch)); bl=cv2.GaussianBlur(val*un,(0,0),6)/np.maximum(cv2.GaussianBlur(un,(0,0),6),1e-3)
        w_=np.exp(-(d_/13)**2); vv=val*(1-w_)+bl*w_; u_=un>0
        out.reshape(H,W,4)[u_,:3]=np.array(RAMP[1])[np.clip(np.floor(vv*6+B[ii%4,jj%4]*.35),0,5).astype(int)][u_]
    eh=vis&(nb>.6); out[eh,:3]=(out[eh,:3]*.35).astype(np.uint8)
    return out
def jobs():
    J=[(i/(N-1),0,0) for i in range(N)]
    J=[(t,0 if t<.80 else (.6 if t<.83 else 1),0) for t,_,_ in J]
    return J+[(t,1,1) for t,_,_ in J]
if __name__=='__main__':
    J=jobs()
    if len(sys.argv)>1: J=[J[int(x)] for x in sys.argv[1].split(',')]
    with Pool() as P: R=P.map(frame,J,1)
    np.save('fr.npy',np.stack(R))
    bg=np.array([38,66,96]); v=[]
    for r in R: a=r[...,3:]/255; v.append((r[...,:3]*a+bg*(1-a)).astype(np.uint8))
    if len(sys.argv)>1:
        s=np.hstack(v); cv2.imwrite('p.png',cv2.resize(s,None,fx=3,fy=3,interpolation=0)[...,::-1])
