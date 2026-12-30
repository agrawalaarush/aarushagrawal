import os; os.environ['O']='C'
import numpy as np,cv2,sys
from multiprocessing import Pool
import mini_act as A
from mini_act import cap,ell,box,smin,ik,ss,hx,RAMP,B
W,H,U=112,136,10.; f=np.float32
CX,TOP=58,1.95          # column of the body centre, height of the top edge in units
A.W,A.H,A.U=W,H,U; A.CY=TOP-H/U/2
R=dict(RAMP); R[8]=hx('1f2430 343b4b 525b6d 747e8e 9aa3ad c9c6bb'); R[9]=hx('6d6470 a39a9c cfc6bd ebe3d4 fbf5e6 ffffff'); R[0]=RAMP[0]
BASE=dict(gx=0,gy=0,op=1.25,bl=4,br=4,fu=0,sm=.9,oo=0,gr=0,ti=0,ya=0,pi=0,le=0,ro=0,sh=0)
CUR={}
A.ex=lambda t:CUR['x']
def M_(t):
    x=CUR['x'];M=cv2.getRotationMatrix2D((510,860),-6+x['ti'],A.K*U*8)
    M[0,2]+=(CX+(510-478)*A.K*U+(CUR['hx']+.02)*U)*8-510; M[1,2]+=((TOP-(570-860)*A.K-CUR['hy']+.20)*U)*8-860
    return M
A.M_=M_
_eyes=A.eyes
A.eyes=lambda kr,kl,x,live=False:[q for q in _eyes(kr,kl,x) if tuple(q[1])==(26,12,9)]     # only shut lids; open eyes are placed by hand
def paint_eyes(out,vis,P):
    x=CUR['x'];M=M_(0)
    for cx,cy,w_,shut in((494,482,4,P.get('wr',0)),(327,506,3,P.get('wl',0))):
        if shut: continue
        c=M@[cx,cy,1]/8; x0=int(round(c[0]-w_/2));h_=3 if x['op']>1.45 else 2; y0=int(round(c[1]-1.5))-(h_-2)
        px=int(round(np.clip(x['gx']/6,-2,2)));py=0; p0=int(np.clip(x0+(w_-2)//2+np.sign(px),x0,x0+w_-2))
        def dot(i,j,c_):
            if 0<=i<H and 0<=j<W and vis[i,j]: out[i,j,:3]=c_
        for j in range(x0,x0+w_): dot(y0-1,j,(22,10,8))
        for i in range(y0,y0+h_):
            for j in range(x0,x0+w_):
                if h_>2 and i==y0+h_-1 and j in(x0,x0+w_-1): continue
                dot(i,j,(236,212,170))
        for i in range(y0+py,y0+h_):
            for j in(p0,p0+1): dot(i,j,(34,16,12))
        dot(y0+py,p0+1,(255,246,220))
def cyl2(p,a,b,r):   # capped cylinder between two points
    a=np.array(a,float);b=np.array(b,float);ax=(b-a)/np.linalg.norm(b-a);L=np.linalg.norm(b-a);q=p-a.astype(f);h=q@ax.astype(f);d=np.linalg.norm(q-h[:,None]*ax.astype(f),axis=1)
    k=np.stack([d-r,np.abs(h-L/2)-L/2],1);return np.minimum(k.max(1),0)+np.linalg.norm(np.maximum(k,0),axis=1)
def scene(P):
    hy=P['hy'];sh=np.array([0,hy,0.]);lean=P.get('lean',0.)
    sR,sL=np.array([-1.22,-2.02+.06*lean,0.])+sh,np.array([1.42,-2.02-.06*lean,0.])+sh
    hR,hL=np.array(P['R'],float)+sh,np.array(P['L'],float)+sh
    eR=ik(sR,hR,1.55,1.5,P.get('pR',[-1,-.4,.1]));eL=ik(sL,hL,1.55,1.5,P.get('pL',[1,-.4,.1]))
    hipR,hipL=np.array([-.42,-5.25,0])+sh,np.array([.62,-5.25,0])+sh; fR,fL=np.array(P['fR'],float),np.array(P['fL'],float)
    kR=ik(hipR,fR,2.62,2.62,[-.45,.05,1.]);kL=ik(hipL,fL,2.62,2.62,[-.45,.05,1.])
    cam=P.get('cam')
    def F(p):
        fold=.035*np.sin(p[:,1]*3.1+2*np.sin(p[:,0]*1.7))
        t=smin(cap(p,(-1.0,-2.08+hy,-.05),(1.2,-2.08+hy,-.05),.50),box(p,(.1,-3.75+hy,0),(1.18,1.72,.66),.5),.5)
        t=smin(t,cap(p,(-.45,-1.78+hy,-.1),(.65,-1.78+hy,-.1),.34),.35)
        sv=np.minimum(cap(p,sR,sR+(eR-sR)*.86,.50,.50),cap(p,sL,sL+(eL-sL)*.86,.50,.50)); tee=smin(t,sv,.16)+fold
        sk=np.minimum(smin(cap(p,sR,eR,.32,.29),cap(p,eR,hR,.30,.20),.1),smin(cap(p,sL,eL,.32,.29),cap(p,eL,hL,.30,.20),.1))
        sk=np.minimum(sk,np.minimum(ell(p,hR,(.29,.31,.27)),ell(p,hL,(.29,.31,.27))))
        sk=np.minimum(sk,smin(cap(p,(.16,-.7+hy,-.2),(.12,-1.62+hy,-.05),.53),ell(p,(.1,-1.86+hy,-.02),(.95,.34,.46)),.25))
        for h_,k in((hR,'gR'),(hL,'gL')):
            if k in P: sk=np.minimum(sk,cap(p,h_,h_+np.array(P[k])*2.2,.12))
        lg=np.minimum(smin(cap(p,hipR,kR,.60,.48),cap(p,kR,fR+[0,.28,0],.48,.43),.1),smin(cap(p,hipL,kL,.60,.48),cap(p,kL,fL+[0,.28,0],.48,.43),.1))
        lg=np.minimum(lg,box(p,(.1,-5.35+hy,0),(1.06,.5,.60),.35))+.02*np.sin(p[:,1]*5)
        so=np.minimum(smin(ell(p,fR+[-.22,-.02,.25],(.62,.26,.5)),ell(p,fR+[.05,.16,.05],(.42,.32,.42)),.1),smin(ell(p,fL+[-.22,-.02,.25],(.62,.26,.5)),ell(p,fL+[.05,.16,.05],(.42,.32,.42)),.1))
        big=np.full(len(p),9.,f);cb=wh=ru=gl=fl=big
        if cam is not None:
            c=np.array(cam[:3])+sh;d=np.array(cam[3]);d=d/np.linalg.norm(d);x=np.cross([0,1,0],d);x/=np.linalg.norm(x);y=np.cross(d,x);q=((p-c.astype(f))@np.stack([x,y,d]).T.astype(f)); s=cam[4]
            q=q/s
            cb=np.minimum(box(q,(0,0,0),(.42,.29,.2),.06),box(q,(0,.31,0),(.16,.1,.16),.04))*s
            wh=cyl2(q,(0,0,.2),(0,0,.62),.25)*s; ru=np.minimum(cyl2(q,(0,0,.34),(0,0,.46),.27),np.maximum(cyl2(q,(0,0,.60),(0,0,.76),.30),-cyl2(q,(0,0,.66),(0,0,.9),.235)))*s
            gl=cyl2(q,(0,0,.55),(0,0,.68),.24)*s
            if P.get('flash',1): fl=box(q,(0,.52,.12),(.22,.13,.05),.02)*s; cb=np.minimum(cb,box(q,(0,.52,0),(.26,.17,.13),.04)*s)
        a_=(eL-hL)/np.linalg.norm(eL-hL);w=hL+a_*.48;nn=np.array([-.1,.1,1.]);nn=nn-a_*(nn@a_);nn/=np.linalg.norm(nn)
        wb=np.maximum(np.linalg.norm(p-w.astype(f),axis=1)-.29,np.abs((p-w.astype(f))@a_.astype(f))-.12)
        wc=cyl2(p,w+nn*.18,w+nn*.34,.25)
        return np.stack([tee,sk,cb,wh,ru,gl,fl,wb,lg,so,wc],1)
    return F,hy
def render(P):
    CUR['x']={**BASE,**P.get('x',{})};CUR['hx']=P.get('hx',0);CUR['hy']=P['hy']
    F,hy=scene(P); ii,jj=np.mgrid[0:H,0:W]; X=(jj+.5-CX)/U;Y=TOP-(ii+.5)/U; n=W*H
    ro=np.stack([X,Y,np.full_like(X,6.)],-1).reshape(-1,3).astype(f);rd=np.array([0,0,-1],f);T=np.zeros(n,f);act=np.arange(n);hit=np.zeros(n,bool);mat=np.full(n,-1)
    for _ in range(110):
        d=F(ro[act]+rd*T[act][:,None]);m=d.min(1);h=m<.006;hit[act[h]]=1;mat[act[h]]=d[h].argmin(1);T[act]+=m*.8;act=act[(~h)&(T[act]<9)]
        if not len(act):break
    I=np.where(hit)[0];p=ro[I]+rd*T[I][:,None];m=np.where(mat[I]==10,10,mat[I]);g=np.zeros_like(p)
    for k in range(3):
        o=np.zeros(3,f);o[k]=.02;g[:,k]=F(p+o).min(1)-F(p-o).min(1)
    g/=np.linalg.norm(g,axis=1)[:,None]+1e-6;key=np.array([.52,.62,.58]);key/=np.linalg.norm(key);dif=np.clip(g@key,0,1)
    ao=np.clip(F(p+g*.3).min(1)/.3,0,1);sh=np.ones(len(p));tt=np.full(len(p),.18)
    for _ in range(10): d=F((p+g*.04+key.astype(f)*tt[:,None]).astype(f)).min(1);sh=np.minimum(sh,np.clip(7*d/tt+.15,0,1));tt+=np.clip(d,.1,.6)
    v=(.2+.62*dif*(.4+.6*sh))*(.5+.5*ao)+.5*np.clip(1-g[:,2],0,1)**2.2*np.clip(g[:,0]*.75+g[:,1]*.65,0,1)
    v=np.where(np.isin(m,(0,3,9)),v*.95+.24,v);v=np.where(m==1,v*1.1+.06,v);v=np.where(m==8,v*.95+.08,v);v=np.where(m==6,.95,v);v=np.where(m==10,.95,v); wm=m==10
    if wm.any(): wc_=p[wm].mean(0); v=np.where(wm&(np.linalg.norm(p-wc_,axis=1)>.19),.40,v); v=np.where(wm&(np.linalg.norm(p-wc_-[-.03,.03,0],axis=1)<.06),.05,v)
    # crew neck and strap
    x_,y_=p[:,0],p[:,1]-hy; nk=(m==0)&(((x_-.12)/.80)**2+((y_+1.62)/.56)**2<1)&(p[:,2]>-.2); m=np.where(nk,1,m); v=np.where(nk,.5,v); chin=np.clip((y_+1.72)/.35,0,1)*(np.abs(x_-.14)<.8)*(p[:,2]>-.5)*(m==1); v=np.where((chin>0)&(y_<-1.0)&(np.abs(x_-.14)<.62),v-.30*chin,v)
    Aa=np.array([.98,-1.7]);Dd=np.array([-1.35,-5.5])-Aa;dd=np.abs((x_-Aa[0])*Dd[1]-(y_-Aa[1])*Dd[0])/np.hypot(*Dd);st=(m==0)&(dd<.155)&(p[:,2]>0)&(np.abs(x_-.1)<1.35);m=np.where(st,7,m);v=np.where(st,.3+.2*dif,v)
    if P.get('cam') is not None:
        c=np.array(P['cam'][:3])+[0,hy,0];d=np.array(P['cam'][3],float);d/=np.linalg.norm(d);q=p-c;r=np.linalg.norm(q-(q@d)[:,None]*d,axis=1)/P['cam'][4];ax=q-(q@d)[:,None]*d
        v=np.where(m==5,np.select([r<.06,r<.13,r<.19],[.05,.40,.56],.2),v);v=np.where((m==5)&(np.hypot(ax[:,0]+.08,ax[:,1]-.08)<.05),.99,v)
    ix=np.clip(np.floor(v*6+B[ii%4,jj%4].reshape(-1)[I]*.25),0,5).astype(int);RP={0:R[0],1:R[1],2:R[2],3:R[3],4:R[4],5:R[5],6:R[6],7:R[2],8:R[8],9:R[9],10:R[10]}
    out=np.zeros((n,4),np.uint8)
    for k,rr in RP.items(): s_=m==k;out[I[s_],:3]=np.array(rr)[ix[s_]]
    out[I,3]=255;z=np.where(hit,6-T,-9).reshape(H,W);out=out.reshape(H,W,4)
    zz=np.pad(z,1,mode='edge');nb=np.maximum.reduce([zz[1:-1,2:],zz[1:-1,:-2],zz[2:,1:-1],zz[:-2,1:-1]]);ed=(nb-z>.42)&(z>-5);out[ed,:3]=(out[ed,:3]*.45).astype(np.uint8)
    rgb,al,_a,_b=A.head(.5,P.get('wr',0),P.get('wl',0),1.); hz=P.get('hz',.45); vis=al&((z<hz)|((z<.95)&(Y>-1.4+hy)&~np.isin(np.where(hit,mat,-1).reshape(H,W),(2,3,4,5,6))))
    out[vis,:3]=rgb[vis];out[vis,3]=255
    paint_eyes(out,vis,P)
    return out
G=-10.75   # ground
ST=dict(fR=[-.62,G,.15],fL=[.86,G,0],hy=0.,lean=1)
hang=dict(cam=(-1.42,-5.55,.75,[-.6,-.2,.8],1.15),flash=0)
P={}
P['snap']=dict(ST,R=[-.80,-3.25,1.35],L=[.80,-3.45,1.35],cam=(-.02,-3.12,1.2,[-.3,.05,1],1.5),x=dict(sm=1,gr=.3,bl=6,br=9,ti=-2))
P['wave']=dict(ST,**hang,R=[-2.75,-.55,.5],pR=[-.5,-1,.1],gR=[-.03,.15,0],L=[1.95,-4.85,.35],x=dict(sm=1,bl=7,br=7,ti=4))
P['wave2']=dict(P['wave'],R=[-3.05,-.95,.5],gR=[-.11,.11,0])
P['point']=dict(ST,**hang,R=[-4.05,-1.75,.7],gR=[-.17,.02,0],pR=[0,-1,0],L=[1.35,-4.75,.75],pL=[1,0,-.3],x=dict(sm=.8,bl=2,br=12,ti=3,gx=-12))
P['shoot']=dict(ST,R=[-1.02,-.62,1.5],pR=[-1,-.7,0],L=[.02,-.90,1.75],pL=[.9,-1,0],cam=(-.50,-.22,1.5,[-.15,0,1],1.5),flash=1,x=dict(sm=.8,fu=6,bl=-3,br=-3),wr=1)
P['laugh']=dict(ST,**hang,R=[-.35,-4.0,1.05],pR=[-1,-.2,0],L=[.75,-3.8,1.05],pL=[1,-.2,0],x=dict(sm=1,gr=.85,bl=9,br=9,ti=10),wr=1,wl=1,hy=-.1)
P['wow']=dict(ST,**hang,R=[-2.75,-2.95,.9],pR=[-.2,-1,-.2],gR=[-.11,.10,0],L=[2.95,-2.95,.9],pL=[.2,-1,-.2],gL=[.11,.10,0],x=dict(sm=0,oo=1.1,op=1.6,bl=13,br=13,gy=-3,ti=-3))
P['film']=dict(ST,R=[-1.75,-2.55,1.5],pR=[-1,-.7,0],L=[-.55,-2.95,1.6],pL=[1,-.8,0],cam=(-1.15,-2.25,1.45,[-.85,0,.6],1.5),flash=0,x=dict(sm=.45,gx=-10,gy=3,op=1.1,fu=4,br=6,ti=6,pi=.4))
P['shy']=dict(ST,**hang,R=[-1.75,-4.85,.35],L=[1.55,-.55,-.35],pL=[1,.0,0],x=dict(sm=1,op=1.1,gx=8,ti=-6,bl=6,br=3))
P['book']=dict(ST,**hang,R=[-2.55,.15,.4],pR=[-1,-.4,0],gR=[-.05,.14,0],L=[2.85,.15,.3],pL=[1,-.4,0],gL=[.05,.14,0],x=dict(sm=1,gr=.8,bl=9,br=9,op=1.4));P['book'].update(hy=.35,fR=[-.95,G+.55,.1],fL=[1.15,G+.95,-.3])
for i in range(8):
    a=2*np.pi*i/8;s,c=np.sin(a),np.cos(a)
    P[f'walk{i}']=dict(hang,hy=.12*abs(s)-.16,fR=[.05-1.45*c,G+max(0,s)*.75,.25],fL=[.15+1.45*c,G+max(0,-s)*.75,-.2],R=[-1.15+1.05*c,-4.75+.25*abs(c),.75],pR=[.7,-.3,-.6],L=[1.45-1.05*c,-4.75+.25*abs(c),.15],pL=[.8,-.2,-.6],x=dict(sm=.9,gx=-9,ti=2*s,bl=4,br=5))
ORDER=[]
for k in('snap','wave','point','shoot','laugh','wow','film','shy','book'):
    b=P[k];ORDER.append((k,b)); x=b.get('x',{})
    tk=dict(x);tk.update(dict(oo=.62,sm=.5,gr=0) if k!='wow' else dict(oo=0,sm=.3))
    if k in('laugh','book'): tk=dict(x,gr=.2)
    ORDER.append((k+'T',dict(b,x=tk)));ORDER.append((k+'B',dict(b,wr=1,wl=1)))
ORDER.append(('wave2',P['wave2']));ORDER+= [(f'walk{i}',P[f'walk{i}']) for i in range(8)]
def go(a): return render(a[1])
if __name__=='__main__':
    with Pool() as pl:F_=pl.map(go,ORDER,1)
    F_=np.stack(F_);np.save('mini/f.npy',F_);n=[k for k,_ in ORDER]
    show=['wave','point','shoot','laugh','wow','film','shy','book','snap','snapT','walk0','walk1','walk2','walk3','walk4','walk6']
    bg=np.array([51,72,60]);v=[np.where(F_[n.index(k)][...,3:]>0,F_[n.index(k)][...,:3],bg).astype(np.uint8) for k in show]
    cv2.imwrite('z.png',cv2.resize(np.vstack([np.hstack(v[:8]),np.hstack(v[8:])]),None,fx=3,fy=3,interpolation=0)[...,::-1])
