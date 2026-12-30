import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont
W,H=428,240
BY=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16-.5
Y,X=np.mgrid[0:H,0:W].astype(float); D=np.tile(BY,(H//4+1,W//4+1))[:H,:W]
hx=lambda s:np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()])
def ramp(v,r,d=1.): return hx(r)[np.clip(np.floor(np.nan_to_num(v)+D*d),0,len(r.split())-1).astype(int)]
def glow(x,y,r,a,sy=1.): return a*np.exp(-np.hypot(X-x,(Y-y)*sy)/r)
def ridge(seed,base,amp,rough=.55,n=9):
    g=np.random.RandomState(seed);p=np.array([0.,0.]) + g.uniform(-.4,.4,2);s=1.
    for _ in range(n):
        m=(p[1:]+p[:-1])/2+g.uniform(-s,s,len(p)-1)*.5; q=np.empty(len(p)*2-1);q[::2]=p;q[1::2]=m;p=q;s*=rough
    return base-amp*np.interp(np.linspace(0,1,W),np.linspace(0,1,len(p)),p)
def put(im,mask,col): im[mask]=col if np.ndim(col)==1 else col[mask]
C=lambda s:hx(s)[0]
class Dr:
    def __init__(s,im): s.i=Image.fromarray(im.astype(np.uint8)); s.d=ImageDraw.Draw(s.i)
    def r(s,x,y,w,h,c): s.d.rectangle([x,y,x+w-1,y+h-1],fill='#'+c)
    def p(s,pts,c): s.d.polygon([tuple(q) for q in pts],fill='#'+c)
    def l(s,pts,c,w=1): s.d.line([tuple(q) for q in pts],fill='#'+c,width=w)
    def e(s,x,y,rx,ry,c): s.d.ellipse([x-rx,y-ry,x+rx,y+ry],fill='#'+c)
    def a(s): return np.array(s.i).astype(int)
def concert():
    R='0b0a20 17123a 2e1a52 5b2560 9a3b56 dd7443 ffb85c ffe9ae'
    v=.6+glow(128,150,60,3.6,1.3)+glow(330,140,80,3.0)+.5*Y/H
    L=[(30,.35),(78,.62),(126,-.25),(174,.2),(222,-.45),(270,.32),(318,-.12),(366,-.5),(410,-.3)]
    for x,a in L:
        dy=np.clip(Y-24,0,None); c=x+dy*a; w=2+dy*.13; v=v+np.where(Y>24,3.3*np.exp(-((X-c)/w)**2*1.3)*np.exp(-dy/170),0)+glow(x,26,9,3.6)
    im=ramp(v,R); d=Dr(im)
    d.r(0,14,W,2,'070716');d.r(0,22,W,2,'070716')
    for x in range(-6,W,10): d.l([(x,22),(x+5,15),(x+10,22)],'070716')
    for x,a in L: d.r(x-4,22,9,6,'070716');d.r(x-2,27,5,2,'fffbe6')
    d.r(0,150,W,12,'0d0a20'); d.r(0,150,W,1,'ffb85c')
    for x in(18,46,196,226): d.r(x,122,20,28,'0d0a20');d.r(x+3,126,14,9,'1f1638');d.r(x+3,138,14,9,'1f1638')
    # singer
    d.e(127,113,4,5,'0b0818');d.p([(120,120),(134,120),(133,136),(121,136)],'0b0818');d.r(121,136,4,14,'0b0818');d.r(129,136,4,14,'0b0818');d.l([(133,121),(143,114),(132,111)],'0b0818',3);d.l([(121,121),(110,108),(107,97)],'0b0818',3)
    g=np.random.RandomState(4)
    for row,(y,s,c,rim) in enumerate([(166,4,'2a1740','9a3b56'),(180,6,'1c1032','dd7443'),(200,9,'100a22','5b2560'),(226,13,'080614','2e1a52')]):
        x=-5
        while x<W+10:
            yy=y+g.randint(-3,4);hs=s*g.uniform(.85,1.1)
            if g.rand()<.42:
                k=g.choice([-1,1]);t=hs*g.uniform(2.6,3.8);d.l([(x+k*hs,yy+hs*1.6),(x+k*hs*1.5,yy-hs*.4),(x+k*hs*1.1,yy-t)],c,max(2,int(hs*.6)))
                if g.rand()<.35: d.r(int(x+k*hs*1.1-hs*.4),int(yy-t-hs*.7),max(3,int(hs*.7)),max(4,int(hs*1.1)),'d9ecff')
            d.e(x,yy-1,hs,hs*1.15,rim);d.e(x,yy+1,hs,hs*1.15,c);d.e(x,yy+hs*2.7,hs*2,hs*1.8,c);x+=hs*g.uniform(2.3,3.1)
    return d.a()
def mountains():
    R='1c2454 38396f 6d4a80 b5627a ea8a62 ffbf6e ffe7a8 fff8dc'
    v=Y/118*3.3+glow(330,112,46,3.6)+glow(330,112,130,1.6)
    im=ramp(v,R); put(im,np.hypot(X-330,Y-112)<15,C('fffbe8'))
    g=np.random.RandomState(3)
    for _ in range(9):
        x,y,w=g.randint(0,W),g.randint(18,74),g.randint(24,60); m=(np.abs(Y-y-2*np.sin(X/9))<2.2*(1-np.abs(X-x)/w))
        put(im,m,C('f3a274' if y>40 else '8d5785'))
    far=np.interp(np.arange(W),[0,28,62,92,128,158,196,226,262,300,352,390,428],[104,88,98,62,92,74,46,84,96,112,116,98,104])+(ridge(21,0,9,.62)-0); slope=np.gradient(cv2.GaussianBlur(far[None].astype(np.float32),(0,0),1.6)[0])
    m=Y>far; dep=Y-far; n=cv2.resize(np.random.RandomState(1).rand(30,54).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
    lit=np.sin((X*1.0-dep*1.1)/7+n*5)+slope[None]*1.6
    snow=dep<20+20*n+5*np.sin(X/4)
    put(im,m,ramp(1.4+lit*.9+dep*.012,'4a4279 6c5489 95658c c27f88'))
    put(im,m&snow,ramp(1.5+lit*1.1,'8a78a8 b996ae f0b795 ffe3ba fff6de'))
    for sd,b,a,r,mist in((8,150,34,'5a4a7e 7c5c88 a87488',.9),(15,172,30,'3a3a66 55507a 80628a',.8),(5,196,24,'22304e 2f4160 4b5674',.7)):
        q=ridge(sd,b,a,.55);m=Y>q;put(im,m,ramp(.3+(Y-q)/26*mist*1.6,r))
    d=Dr(im)
    for i in range(60):
        x=g.randint(-4,W+4);q=ridge(5,196,24,.55);y=int(q[min(max(x,0),W-1)])+3;h=g.randint(7,15)
        d.p([(x,y-h),(x-h*.3,y+2),(x+h*.3,y+2)],'1b2844')
    q=ridge(33,222,12,.5);im=d.a();put(im,Y>q,ramp(3.2-(Y-q)/9+.8*np.sin(X/13),'10202c 18303a 27463f 4a6a45 a08a4a'))
    d=Dr(im)
    for x,h in((14,92),(38,70),(408,104),(384,74),(60,46)):
        yb=230
        for k in range(8):
            f=k/8;w=h*.27*(1-f)+2;y=yb-h*f*.93;d.p([(x,y-h*.24),(x-w,y),(x+w,y)],'0d1826' if k%2 else '132233')
            if x>200 or k%2: d.l([(x+1,y-h*.2),(x+w-1,y-1)],'8a6f52' if x<200 else 'd39a5a')
    # prayer flags
    pts=[(x,62+22*((x-60)/160*2-1)**2*-1+40) for x in range(40,214,2)]
    d.l([(x,149+18*(1-((x-124)/88)**2)) for x in range(36,218,4)],'2a2440')
    for i,x in enumerate(range(44,210,11)):
        y=150+ (18*(1-((x-124)/88)**2)); c=['4f86d6','f4f0e4','d6483f','4f9a5a','f0bd45'][i%5]; d.r(x,int(y)-1,7,8,c);d.r(x,int(y)+5,7,2,'00000'+'0' if 0 else {'4f86d6':'35609f','f4f0e4':'c4b8b4','d6483f':'9c2e30','4f9a5a':'34703f','f0bd45':'b98530'}[c])
    return d.a()
def lucknow():
    R='151b48 29296a 51397c 8e4c7c d06a62 f59f58 ffd488 fff0c6'
    v=Y/170*4.6+glow(360,150,70,2.0)+glow(60,165,60,.7); im=ramp(v,R)
    g=np.random.RandomState(8); d=Dr(im)
    for _ in range(46): x,y=g.randint(0,W),g.randint(0,60);d.r(x,y,1,1,'ffe9c4')
    def arch(x,y,w,h,c):
        d.r(int(x-w/2),int(y-h*.55),int(w)+1,int(h*.55)+1,c);d.p([(x-w/2,y-h*.55),(x-w*.40,y-h*.78),(x-w*.18,y-h*.93),(x,y-h),(x+w*.18,y-h*.93),(x+w*.40,y-h*.78),(x+w/2,y-h*.55)],c)
    def dome(x,y,r,c,hi):
        d.e(x,y-r*.72,r*1.08,r*.95,c);d.r(int(x-r*.86),int(y-r*.4),int(r*1.72),int(r*.42)+1,c);d.l([(x,y-r*1.6),(x,y-r*2.25)],c,1);d.e(x,y-r*1.9,1,1,'ffd488')
        d.d.arc([x-r*1.08+1,y-r*1.67+1,x+r*1.08-1,y+r*.23-1],290,20,fill='#'+hi)
    def minar(x,y,h,w,c,hi):
        d.p([(x-w,y),(x-w*.7,y-h),(x+w*.7,y-h),(x+w,y)],c);d.l([(x+w*.75,y),(x+w*.5,y-h)],hi)
        for f in(.36,.68,1): d.r(int(x-w-1),int(y-h*f),int(2*w+3),2,hi if f==1 else c);d.r(int(x-w-1),int(y-h*f)+2,int(2*w+3),1,c)
        for k in(-1,0,1): d.r(int(x+k*w*.6),int(y-h-7),1,7,c)
        dome(x,y-h-6,w*.95,c,hi)
    far,mid,hi='5b3b6e','3a2656','e08a5c'
    for x,w,h in((0,50,22),(52,40,30),(250,60,26),(312,50,34),(364,70,24)): 
        d.r(x,178-h,w,h+4,far)
        for k in range(x+5,x+w-6,9): arch(k+2,176,5,12,'8e4c7c')
        dome(x+w/2,178-h,7,far,'c0667a')
    # imambara facade on the right
    d.r(268,140,170,46,mid)
    for k in range(276,430,17): arch(k+4,186,12,32,'1d1640');arch(k+4,186,8,26,'f2a04e' if (k//17)%2 else 'c86f4a')
    d.r(268,138,170,2,hi)
    for k in range(272,430,17): dome(k,138,4,mid,hi)
    minar(300,186,92,6,mid,hi);minar(404,186,92,6,mid,hi)
    for x,r in((335,13),(352,17),(371,13)): dome(x,138,r,mid,hi)
    # the great gate on the left, after Rumi Darwaza
    d.r(58,96,120,92,mid);d.p([(58,96),(72,78),(164,78),(178,96)],mid)
    for r_,c in((50,hi),(47,'4a2f62'),(42,'c86f4a'),(39,'5b3a6c'),(33,'a7584f'),(30,'2b1d4a')): arch(118,188,r_*2,r_*1.98,c)
    for a in np.linspace(.12,np.pi-.12,15): d.l([(118+31*np.cos(a),142-40*np.sin(a)),(118+41*np.cos(a),142-50*np.sin(a))],'f2a04e')
    arch(118,188,26,42,'f7b75e');arch(118,188,18,34,'ffe0a0')
    for x in(66,170):
        d.r(x-8,92,17,96,'2e1f4a');d.l([(x+8,92),(x+8,187)],hi)
        for y in(108,130,152,174): arch(x,y+4,7,12,'f2a04e')
        dome(x,92,9,'2e1f4a',hi)
    for x in range(80,160,10): d.p([(x-3,78),(x,71),(x+3,78)],mid)
    d.r(108,58,21,20,mid);arch(113,78,6,13,'f2a04e');arch(123,78,6,13,'f2a04e');dome(118,58,10,mid,hi)
    im=d.a();m=Y>=187;put(im,m,ramp(1.0+(Y-187)/60*1.2+glow(118,190,34,3.6,1.6)+glow(352,190,60,2.2,1.6)+.5*(np.floor((X-214)/(5+(Y-180)*.35))%2)+.4*(np.floor(np.log(np.maximum(Y-180,1))*7)%2),'1c1a40 2c2652 463463 7a4a68 bf6e58 f5a95c')); d=Dr(im)
    for x in(26,206,246): d.r(x,160,2,42,'171433');d.r(x-3,156,8,6,'171433');d.r(x-1,157,4,4,'fff0c6')
    for x,y,c,c2 in((206,40,'e2483f','ffb85c'),(52,34,'f0bd45','e2483f'),(262,74,'5fb7c4','f4f0e4'),(26,84,'f4f0e4','e2483f')):
        d.p([(x,y-8),(x+7,y),(x,y+8),(x-7,y)],c);d.p([(x,y-8),(x+7,y),(x,y)],c2);d.l([(x,y+8),(x-3,y+13),(x+1,y+18)],c);d.l([(x,y),(x+14,y+40),(x+34,y+95)],'9a7a8e')
    return d.a()
def ganga():
    R='101a3e 1c2c5a 3a3f74 74527c bd6a68 f09a58 ffd082'
    v=Y/128*3.6+glow(350,122,60,2.6);im=ramp(v,R)
    for sd,b,a,r in((12,112,40,'46467a 5e5484 87668a'),(27,128,30,'2a3462 3b426e'),(9,142,18,'172449 22305a')):
        q=ridge(sd,b,a,.5);put(im,Y>q,ramp((Y-q)/24,r))
    d=Dr(im);g=np.random.RandomState(6)
    # far bank ghats and temples
    x=-4
    while x<W:
        w=g.randint(16,34);h=g.randint(12,30);c=['4b3560','5d3f62','3b2c58'][g.randint(3)];d.r(x,150-h,w,h+2,c);d.r(x,150-h,w,1,'c77a62')
        for a in range(x+3,x+w-3,6):
            for b_ in range(150-h+4,146,7):
                if g.rand()<.62:d.r(a,b_,2,3,'ffcf7a')
        x+=w+g.randint(0,4)
    for x,h in((96,60),(116,40),(316,66),(338,44),(228,46)):
        for k in range(h): 
            f=k/h;ww=h*.2*(1-f**2.2)+1;d.r(int(x-ww),150-k,int(2*ww)+1,1,'7a4560' if (k//4)%2 else '8f5266');d.r(int(x+ww)-1,150-k,2,1,'f0a060')
        d.r(x-3,150-h-3,7,3,'f0a060');d.r(x,150-h-10,1,8,'2a1c40');d.p([(x+1,150-h-10),(x+9,150-h-8),(x+1,150-h-5)],'e8573f');d.r(x-3,138,7,12,'ffcf7a')
    # river: reflection of everything above, broken by ripples
    im=d.a();y0=151
    for y in range(y0,H):
        k=y-y0;s=max(0,int(y0-1-k*1.25+1.5*np.sin(y*1.7)));sh=int(round(np.sin(y*.9)*(1+k*.05)));row=np.roll(im[s],sh,0);im[y]=row*.62+np.array([14,26,62])*.38
    rip=(np.sin(X/(6+(Y-140)*.25)+Y*2.1)+np.sin(X/17+Y*1.3))>1.35; put(im,rip&(Y>y0+3),C('e79a64')); 
    q=hx('0f1a3c 1a2850 2c3a68 54487a 8d5a78 c6786a f3ab66 ffd890');m=Y>=y0;t=im[m].astype(int);im[m]=q[((t[:,None]+(D[m]*26)[:,None,None]-q[None])**2).sum(-1).argmin(1)]
    d=Dr(im)
    # suspension bridge
    c='141a38';x1,x2=46,300
    cab=lambda x:58+ (1-((x-(x1+x2)/2)/((x2-x1)/2))**2)*42
    for x in range(x1,x2,2): 
        d.r(x,int(cab(x)),2,2,c)
        if (x-x1)%10==0:d.r(x,int(cab(x)),1,int(112-cab(x)),c)
        if (x-x1)%10==4:d.r(x,int(cab(x))-1,1,1,'fff0b8')
    d.r(0,111,W,3,c);d.r(0,106,W,1,c);d.r(0,110,W,1,'e08a5c')
    for x in range(0,W,5):d.r(x,106,1,5,c)
    d.l([(0,92),(x1,58)],c,2);d.l([(x2,58),(W,112)],c,2)
    for x in(x1,x2): d.r(x-5,52,4,102,c);d.r(x+3,52,4,102,c);d.r(x-8,48,18,5,c);d.r(x-5,72,12,3,c);d.r(x-5,92,12,3,c);d.r(x+6,52,1,60,'e08a5c')
    for x in(80,92,104,170,196,240,262): d.r(x,99,3,8,c);d.e(x+1,98,1,1,c)
    im=d.a();dy=[(22,196),(70,178),(108,208),(150,184),(196,224),(58,226),(236,196),(392,192),(410,222),(368,212),(330,184),(136,230),(278,220)]
    gl=sum(glow(x,y,7+(y-170)*.06,3.2,2.0) for x,y in dy);put(im,(gl+D*.9>1.1),C('b9614e'));put(im,(gl+D*.9>1.9),C('f3a050'));d=Dr(im)
    for x,y in dy: s=1 if y<195 else 2;d.e(x,y+1,3*s,1*s,'5a3a2a');d.r(x-2*s,y-s,1+s,s,'e8573f');d.r(x+s,y-s,1+s,s,'f0bd45');d.p([(x-s,y-1),(x,y-3-3*s),(x+s,y-1)],'fff3c0')
    return d.a()
def rain():
    R='0a1024 131a3a 262452 4b2f66 8a3f68 d8665a ffae62 ffe3a4'
    v=.4+glow(225,128,60,3.4)+glow(330,60,60,1.6)+glow(80,80,50,1.0);im=ramp(v,R);d=Dr(im);g=np.random.RandomState(12)
    hz=150
    for x,w,h in((150,26,70),(178,22,92),(202,18,60),(236,20,80),(258,26,64)):
        d.r(x,hz-h,w,h,'2c2550');[d.r(a,b,2,2,'e58a5c') for a in range(x+3,x+w-3,5) for b in range(hz-h+4,hz-4,6) if g.rand()<.45]
    def side(x0,x1,t0,t1,c,n,lit):  # facade receding to the vanishing point
        d.p([(x0,t0),(x1,t1),(x1,hz+4),(x0,H-52 if abs(x0-214)>150 else hz+14)],c)
        bot=lambda f:(hz+14+(H-66-hz)*0)*(1-f)+hz*f; top=lambda f:t0*(1-f)+t1*f
        for i in range(n):
            f=(i+.25)/n;f2=(i+.72)/n;xa=x0+(x1-x0)*f;xb=x0+(x1-x0)*f2
            for j in range(7):
                a,b=(j+.3)/8.2,(j+.72)/8.2
                if g.rand()<lit:
                    p=lambda ff,s:top(ff)+(bot(ff)-top(ff))*s;cc=['ffcf7a','f59a55','8fd0d8','d8665a'][g.choice(4,p=[.45,.3,.15,.1])]
                    d.p([(xa,p(f,a)),(xb,p(f2,a)),(xb,p(f2,b)),(xa,p(f,b))],cc)
    side(-30,96,-90,34,'161534',6,.45);side(96,156,20,66,'1f1b42',4,.4);side(458,346,-80,30,'181636',6,.45);side(346,284,14,62,'221d46',4,.4)
    # signs (abstract glyph bars)
    def sign(x,y,w,h,c,c2):
        d.r(x-2,y-2,w+4,h+4,'0a0c1e');d.r(x,y,w,h,c)
        for k in range(y+4,y+h-5,9): d.r(x+3,k,w-6,2,c2);d.r(x+3,k+3,max(2,(w-6)//2),2,c2)
    sign(70,40,17,60,'e0486a','ffe3d0');sign(112,66,12,42,'3fb0b8','e6fff6');sign(352,48,16,56,'f2a03e','5a1f2a');sign(312,74,11,38,'e0486a','ffe3d0')
    for x,s in((30,1.5),(140,.8),(296,.8),(400,1.5)):
        y=hz+16*s;d.r(int(x),int(y-62*s),max(1,int(2*s)),int(62*s),'0a0c1e');d.r(int(x-5*s),int(y-64*s),int(12*s),int(3*s),'0a0c1e');d.r(int(x-3*s),int(y-61*s),int(8*s),max(1,int(2*s)),'fff3c8')
    im=d.a();fl=sum(glow(x,hz+16*s-60*s,13*s,2.6) for x,s in((30,1.5),(140,.8),(296,.8),(400,1.5)));put(im,fl+D>1.5,C('ffc777'))
    src=cv2.GaussianBlur(im[:hz].astype(np.float32),(0,0),sigmaX=1.2,sigmaY=7)
    for y in range(hz,H):
        k=y-hz;im[y]=np.roll(src[max(0,hz-1-int(k*1.5))],int(round(1.6*np.sin(y*1.1))),0)*.82+np.array([8,12,34])*.3
    q=hx('0a1024 131a3a 241f4a 43305e 7a3f62 b9585a e88a58 ffc173 3a8890');m=Y>=hz;t=im[m].astype(int);im[m]=q[((t[:,None]+(D[m]*30)[:,None,None]-q[None])**2).sum(-1).argmin(1)]
    d=Dr(im)
    for x,s,c in((186,1.,'e0486a'),(246,.8,'2b3a6a'),(168,.6,'f2a03e'),(118,1.5,'3fb0b8')):
        y=hz+10*s+6;d.p([(x-3*s,y-14*s),(x+3*s,y-14*s),(x+4*s,y-4*s),(x+2*s,y),(x-2*s,y),(x-4*s,y-4*s)],'0a0c1e');d.e(x,y-17*s,2.4*s,2.6*s,'0a0c1e');d.d.pieslice([x-10*s,y-29*s,x+10*s,y-13*s],180,360,fill='#'+c);d.l([(x,y-28*s),(x,y-12*s)],'0a0c1e')
    for _ in range(330):
        x,y,l=g.randint(0,W+30),g.randint(-8,H),g.randint(5,12);d.l([(x,y),(x-l*.28,y+l)],['5a6a9a','8492b8','3c4878'][g.randint(3)])
    for _ in range(60): x,y=g.randint(0,W),g.randint(hz+12,H);d.l([(x-2,y),(x+2,y)],'aab4d0')
    return d.a()
def darkroom(minis):
    R='120507 280a0d 4c1012 7e1b16 b8301d e95b2e ffa062 ffdba6'
    v=.5+glow(352,40,85,5.2)+glow(352,40,22,2.0)+.25*(np.floor(X/24)%2);im=ramp(v,R);d=Dr(im)
    d.r(351,0,2,20,'120507');d.p([(338,20),(366,20),(374,36),(330,36)],'2a0a0c');d.r(334,36,37,7,'ffdba6');d.r(338,43,29,2,'ff8a4a')
    # shelf
    d.r(0,128,196,4,'1c0708');d.r(0,127,196,1,'b8301d')
    for x,w,h,c in((8,14,30,'3a0d0e'),(26,12,24,'561414'),(42,18,34,'2a0a0c'),(64,10,20,'6a1a16'),(80,15,28,'3a0d0e'),(150,16,26,'2a0a0c'),(172,12,32,'561414')):
        d.r(x,128-h,w,h,c);d.r(x+w//2-3,128-h-5,6,5,c);d.r(x+w-2,128-h+1,1,h-2,'d8462a');d.r(x+2,128-h+9,w-5,9,'d9785a')
    for i,x in enumerate(range(100,146,9)): d.r(x,100,7,28,['4c1012','7e1b16','3a0d0e'][i%3]);d.r(x+1,106,5,3,'e8a07a')
    # drying lines with prints
    q=hx('1a0608 4c1012 9a2a1c e2603a ffb884 fff0d2')
    for y0,xs,sag,big in((22,[14,72,130,188,246],9,1),):
        pts=[(x,y0+sag*(1-((x-160)/170)**2)) for x in range(-10,331,6)];d.l(pts,'120507')
        im=d.a()
        for i,x in enumerate(xs):
            y=int(y0+sag*(1-((x+22-160)/170)**2));w,h=46,32;t=cv2.resize(minis[i%len(minis)].astype(np.float32),(w-6,h-6),interpolation=cv2.INTER_AREA).mean(2)
            t=(t-t.min())/(t.max()-t.min()+1e-3);im[y+2:y+2+h,x:x+w]=C('ffd9b0');im[y+5:y+5+h-6,x+3:x+3+w-6]=q[np.clip(t*6+D[:h-6,:w-6]*.8,0,5).astype(int)]
        d=Dr(im)
        for x in xs: y=int(y0+sag*(1-((x+22-160)/170)**2));[d.r(x+k,y-3,3,8,'120507') for k in(6,36)]
    # bench, trays, enlarger
    d.r(0,186,W,54,'1a0608');d.r(0,186,W,2,'b8301d')
    for x in(10,82,300,372):
        d.p([(x,204),(x+8,194),(x+60,194),(x+66,204)],'e2603a');d.p([(x+4,202),(x+10,196),(x+57,196),(x+61,202)],'4c1012');d.r(x,204,67,7,'5a1614');d.l([(x+18,199),(x+38,199)],'ff9a5a')
    d.r(396,84,5,104,'120507');d.r(376,184,50,6,'120507');d.p([(372,76),(402,76),(402,102),(394,116),(380,116),(372,102)],'1e0709');d.r(382,116,10,8,'120507');d.r(400,80,1,100,'d8462a')
    im=d.a();cone=(np.abs(X-387)<3+(Y-124)*.30)&(Y>124)&(Y<184);put(im,cone&(D>-.12),C('ff9a5a'));return im
S={'1  Live concert':concert(),'2  Himalayan sunrise':mountains(),'3  Lucknow at dusk':lucknow(),'4  Ganga aarti, Rishikesh':ganga(),'5  Rainy city night':rain()}
S['6  Photo darkroom']=darkroom(list(S.values()))
fr=np.load('fr.npy')[50]; cy,cx=H-216,W//2+72-156
def withme(b):
    o=b.copy();x0=cx;w=min(312,W-x0);f=fr[:,:w];m=f[...,3]>0;o[cy:cy+216,x0:x0+w][m]=f[...,:3][m];return o.astype(np.uint8)
np.savez('bgs.npz',**{k[:1]:v for k,v in S.items()})
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
k=3;L=Image.new('RGB',(2*W*k+24,3*(H*k+76)),(244,240,232));d=ImageDraw.Draw(L)
for i,(n,b) in enumerate(S.items()):
    x,y=(i%2)*(W*k+24),(i//2)*(H*k+76);d.text((x+20,y+14),n,font=F(38),fill=(22,26,51));L.paste(Image.fromarray(withme(b)).resize((W*k,H*k),0),(x,y+68))
L.save('background-options.png');print(L.size)
