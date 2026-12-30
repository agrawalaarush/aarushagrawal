import json,numpy as np
import act
R=np.load('fr.npy');out=[]
for n in range(act.CUT):
    t=n/(act.N-1);x=act.ex(t);M=act.M_(t);f=R[n][...,:3].astype(int)
    w=((f==[206,170,118]).all(-1)|(f==[222,190,140]).all(-1)); E=[]
    for cx,cy,r,hw in((327,504,16,40),(494,480,17,62)):
        ox,oy=x['ya']*13,x['pi']*11
        c=M@[cx+ox,cy+oy,1]/8-.5; g=M[:,:2]@[x['gx'],x['gy']*.7]/8
        ii,jj=np.where(w); k=np.hypot((jj-c[0]),(ii-c[1])*1.4)<hw*.146*1.25
        runs=[]
        for i in sorted(set(ii[k])):
            J=sorted(jj[k][ii[k]==i]); a=J[0];p=a
            for j in J[1:]+[None]:
                if j is None or j!=p+1: runs.append([int(a),int(i),int(p-a+1)]); a=j
                p=j
        E.append(dict(c=[round(float(v),2) for v in c],g=[round(float(v),2) for v in g],m=runs))
    out.append(E)
open('site2/eyes.js','w').write('// where the pupils may be drawn: c = eye centre, g = scripted gaze, m = eye pixels as [x, y, length]\nconst EYES='+json.dumps(out,separators=(',',':'))+';\n')
print([sum(q[2] for q in e['m']) for E in out[::7] for e in E])
