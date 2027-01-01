// What comes after the flash. ?after=prints is the print of you, ?after=line is the drying line,
// ?after=walk is both as one shot: the print of you gets hung on the line, then we walk past the photos.
// The ground behind them all is the #world canvas, so it carries straight on into the sections.
{
const mode=new URLSearchParams(location.search).get('after');
if(['prints','line','walk'].includes(mode)){
const FL=.80;                             // the flash has filled the screen here, on the intro's own 0..1 scale
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches,walk=mode==='walk',line=walk||mode==='line';   // walk is the line with the print of you first
const intro=document.getElementById('intro'),stage=document.getElementById('stage');
const clamp=v=>Math.max(0,Math.min(1,v)),seg=(p,a,b)=>clamp((p-a)/(b-a)),smooth=t=>t*t*(3-2*t),out=t=>1-(1-t)**3,mix=(a,b,t)=>a+(b-a)*t;
const B=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5].map(v=>(v+.5)/16);
const cv=(w,h)=>{const k=document.createElement('canvas');k.width=w;k.height=h;return k};
document.getElementById('shot').remove();
const c=cv(1,1),g=c.getContext('2d');c.style.cssText='position:absolute;left:0;top:0;width:100%;height:100%';
c.setAttribute('role','img');stage.append(c);

const WANT=line?['papon-light','concert-crowd','fest-candles','comedy-dip','concert-gold','fest-jump','fest-violin','concert-bass']
               :['comedy-dip','fest-jump','fest-candles','concert-bass','concert-gold','concert-confetti','fest-violin','papon-light'];
c.setAttribute('aria-label',walk?'Your picture develops on a print: you in the crowd with both hands up. Pixel Aarush hangs it on a rope between floodlights, then walks past my photos hanging beside it.':line?'My photos hang like prints on a rope between floodlights, and pixel Aarush walks past them.':'Your picture develops on a print: you in the crowd with both hands up. My concert, comedy and festival photos land around it.');
const phone=()=>innerWidth<innerHeight;
let left=0,photos=[],thumb=[];
WANT.slice(0,!line&&phone()?5:8).forEach((n,k)=>{left++;const i=new Image();i.fetchPriority='high';i.src=n+'.jpg';
  i.decode().then(()=>{photos[k]=i},()=>0).finally(()=>{left--;thumb=[]})});

// walk, as shares of the scroll after the flash: print shrinks, develops, is held, goes to his hands, goes up, two pegs, he speaks, we walk
const T={blank:.085,dev:.165,hold:.212,hand:.292,up:.338,peg1:.353,peg2:.374,say:.380,go:.432};
const A=window.AFTER={mode,ext:0,q:0,live:false,rem:0,pan:0,shift:0,jump:0,free:false,side:false,size,frame,
  steps:walk?calm?[{pose:'wow',say:'You look great up there!'}]
      :[{pose:'snap',say:''},{pose:'snap',say:'Wait for it...',from:.095},{pose:'snap',say:'',from:T.hold},{pose:'book',say:'',from:T.hand-.008,still:1},{pose:'wow',say:'You look great up there!',from:T.say},{pose:'snap',say:'',from:T.go+.012},{pose:'wave',say:'',from:.985}]
    :line?[{pose:'snap',say:''},{pose:'wave',say:'',from:.925}]:[{pose:'snap',say:'Wait for it...'},{pose:'wow',say:'You look great up there!',from:.93}]};
let VW=0,VH=0,Q=1,px=1,open=0,when='',last='',you,veil=[],lampGlow,L={};

function size(){
  VW=stage.offsetWidth;VH=stage.offsetHeight;Q=Math.min(3,devicePixelRatio||1);
  px=Math.max(1,Math.floor(Math.min(innerHeight/222,innerWidth/150)*Q))/Q;
  c.width=Math.round(VW*Q);c.height=Math.round(VH*Q);thumb=[];veil=[];last='';
  A.ext=calm?0:walk?(phone()?430:500):line?(phone()?300:420):(phone()?270:310);
intro.style.height=760+A.ext+'vh';
  if(line)layLine();else layPrints();
  if(walk&&!calm)document.getElementById('concerts').style.cssText='margin-top:-'+(phone()?45:75)+'vh;z-index:3'}   // Concerts rises while the last photo is leaving

const rect=(x,y,w,h,f)=>{g.fillStyle=f;g.fillRect(x,y,w,h)};
const dots=(x,y,w,h,f)=>rect(Math.round(x/px)*px,Math.round(y/px)*px,w*px,h*px,f);   // w and h in art pixels
function pic(k,x,y,w,h){                  // photos are cut once to the size they are shown at, so they stay sharp and quick
  const key=k+'_'+Math.round(w);
  if(!thumb[key]){const i=photos[k],t=cv(Math.round(w*Q),Math.round(h*Q)),z=t.getContext('2d'),s=Math.max(t.width/i.width,t.height/i.height);
    z.imageSmoothingQuality='high';z.drawImage(i,(t.width-i.width*s)/2,(t.height-i.height*s)/2,i.width*s,i.height*s);thumb[key]=t}
  g.drawImage(thumb[key],x,y,w,h)}
function white(dis){                      // the flash clearing, in the same 4x4 dots the intro uses
  const n=Math.floor(dis*16);if(n>=16)return;
  if(!veil[n]){const s=Math.round(px*Q),k=cv(s*4,s*4),z=k.getContext('2d');z.fillStyle='#fff';B.forEach((b,i)=>{if(b>=n/16)z.fillRect((i&3)*s,(i>>2)*s,s,s)});veil[n]=g.createPattern(k,'repeat')}
  g.save();g.setTransform(1,0,0,1,0,0);g.fillStyle=veil[n];g.fillRect(0,0,c.width,c.height);g.restore()}

// ---- the print of you ----
function drawYou(w,h){                    // the visitor in the crowd, hands up, lit by the flash
  const k=cv(w,h),x=k.getContext('2d'),m=w>>1,d=x.createImageData(w,h),R=(a,b,p,q,f)=>{x.fillStyle=f;x.fillRect(a,b,p,q)};
  const sky=['#0d0e2c','#16274a','#24345a','#4a4560','#855c55','#c98a4b'].map(s=>[1,3,5].map(i=>parseInt(s.slice(i,i+2),16)));
  for(let j=0;j<h;j++)for(let i=0;i<w;i++){let v=1.9*j/h+B[(j&3)*4+(i&3)]-.5;
    for(const lx of[w*.13,w*.87]){const r=Math.hypot(i-lx,(j-9)*1.1);v+=3.4*Math.exp(-r/13)+1.1*Math.exp(-r/38)}
    d.data.set([...sky[Math.max(0,Math.min(5,Math.floor(v)))],255],(j*w+i)*4)}
  x.putImageData(d,0,0);
  for(const f of[.13,.87]){const a=Math.round(w*f);R(a-1,12,3,h,'#0f2039');R(a-9,4,19,10,'#0f2039');for(let i=0;i<3;i++)for(let j=0;j<2;j++){R(a-7+i*6,5+j*4,4,3,'#fff');R(a-7+i*6,7+j*4,4,1,'#ffd98c')}}
  // shaded ball: f holds colours from dark to light, light comes from the front left
  const ball=(cx,cy,rx,ry,f)=>{f=[].concat(f);for(let j=-ry;j<=ry;j++)for(let i=-rx;i<=rx;i++){const e=(i*i)/(rx*rx+.1)+(j*j)/(ry*ry+.1);if(e>1.02)continue;
    const l=(.62-.34*i/rx-.36*j/ry-.25*e)*f.length+(B[((j+99)&3)*4+((i+99)&3)]-.5)*.9;R(cx+i,cy+j,1,1,f[Math.max(0,Math.min(f.length-1,Math.floor(l)))])}};
  const SK=['#6b3a20','#94552e','#c98452','#e6ab74','#f6cf9c'],TL=['#12434f','#1c6673','#2b8f9a','#46b3b6','#86d9d0'],HR=['#160b0a','#241310','#38201a','#54332a'];
  // the crowd behind, two rows of heads with a few raised arms and phones
  const rnd=n=>{const s=Math.sin(n*127.1+3.7)*43758.5453;return s-Math.floor(s)};
  for(const[row,y,r,f]of[[0,h-34,6,['#1a2c50','#24395f']],[1,h-22,8,['#0f1c38','#182a4c']]])for(let i=-1;i*(r*2+3)<w+r;i++){
    const a=Math.round(i*(r*2+3)+rnd(i+row*50)*5+row*6),b=y+Math.round(rnd(i+row*90)*5);ball(a,b,r,r+1,f);ball(a,b+r+13,r+4,14,f);
    if(rnd(i+row*31)<.4&&Math.abs(a-m)>46){R(a+r,b-14,3,20,f[1]);if(rnd(i+7)<.6){R(a+r-1,b-21,5,8,'#0b1128');R(a+r,b-20,3,6,'#8fd0ee')}}}
  // camera flashes
  for(const[fx,fy,s]of[[.05,.5,3],[.22,.38,2],[.30,.60,2],[.72,.42,2],[.80,.62,3],[.95,.46,2]]){const a=Math.round(w*fx),b=Math.round(h*fy);
    R(a-s*2,b,s*4+1,1,'#ffd98c');R(a,b-s*2,1,s*4+1,'#ffd98c');R(a-s,b-1,s*2+1,3,'#ffe9b0');R(a-1,b-s,3,s*2+1,'#ffe9b0');R(a-1,b-1,3,3,'#fff')}
  const T=h-88,Y=v=>T+v,rim='#ffd98c';    // the figure is 88 pixels tall
  // sleeves, then hands
  for(const s of[-1,1]){for(let i=0;i<38;i++){const ax=m+s*(24+Math.round(Math.sin(i/38*1.6)*9)),y=Y(74)-i,wd=8-Math.round(i/14);
      for(let u=-wd-1;u<=wd;u++){const e=u===-wd-1||u===wd,l=(.55-u/wd*.35)*5+(B[(y&3)*4+((ax+u)&3)]-.5);R(ax+u,y,1,1,e?(s<0?'#46b3b6':'#12434f'):TL[Math.max(0,Math.min(4,Math.floor(l)))])}}
    const hx=m+s*33;R(hx-5,Y(35),11,3,'#1c6673');R(hx-5,Y(35),11,1,'#46b3b6');
    ball(hx,Y(29),5,6,SK);for(const[u,t]of[[-4,8],[-1,10],[2,9]]){R(hx+u,Y(25)-t,2,t,'#e6ab74');R(hx+u+1,Y(25)-t+1,1,t-1,'#c98452')}
    R(hx-s*7,Y(24),2,6,'#e6ab74');R(hx-s*6,Y(28),2,3,'#c98452')}
  ball(m,Y(97),29,37,TL);ball(m,Y(66),18,8,['#0d3540','#12434f','#1c6673','#2b8f9a']);
  R(m-6,Y(58),12,9,'#94552e');R(m-6,Y(61),12,2,'#6b3a20');
  // hair, face, fringe
  ball(m,Y(40),17,19,HR);ball(m,Y(45),13,15,SK);
  for(let i=-13;i<=13;i++){const t=Math.round(5+2*Math.sin(i*.9)+1.5*Math.sin(i*2.3)+Math.abs(i)*.12);R(m+i,Y(29),1,t,i%4===0?'#54332a':'#241310')}
  R(m-15,Y(37),3,13,'#241310');R(m+13,Y(37),3,13,'#160b0a');
  for(const s of[-6,6]){R(m+s-2,Y(40),5,1,'#38201a');                            // brows, then happy closed eyes
    R(m+s-1,Y(44),3,1,'#1d0f0a');R(m+s-2,Y(45),5,1,'#1d0f0a');R(m+s-3,Y(46),2,1,'#1d0f0a');R(m+s+2,Y(46),2,1,'#1d0f0a');R(m+s-1,Y(45),3,1,'#94552e')}
  R(m-1,Y(48),3,2,'#b87443');R(m-11,Y(49),4,2,'#e58f72');R(m+7,Y(49),4,2,'#c97b58');
  R(m-5,Y(52),11,1,'#5a2418');R(m-6,Y(51),1,1,'#5a2418');R(m+6,Y(51),1,1,'#5a2418');R(m-4,Y(53),9,1,'#fff');R(m-4,Y(54),9,1,'#8c2f2a');R(m-3,Y(55),7,1,'#d9685c');R(m-2,Y(56),5,1,'#5a2418');
  R(m-6,Y(73),1,11,'#fff8e6');R(m+6,Y(73),1,11,'#fff8e6');R(m-7,Y(84),3,2,'#ffd98c');R(m+5,Y(84),3,2,'#ffd98c');
  return k}
function layPrints(){
  const p=phone(),cols=Math.round((p?Math.min(VW*.62,VH*.36):Math.min(VW*.34,VH*.6))/px),rows=Math.round(cols*.76);
  you=drawYou(cols,rows);
  L={w:cols*px,h:rows*px,x:VW*.5,y:p?VH*.40:VH*.475,
    pw:p?Math.max(VW*.96,VH*.40):Math.max(VW*.375,VH*.56),
    // x, y, angle, in the order the photos land
    at:p?[[.30,.125,-.11],[.76,.26,.09],[.20,.60,.08],[.44,.86,-.05],[.84,.63,-.07]]
        :[[.15,.17,-.10],[.86,.16,.08],[.14,.83,.08],[.84,.86,-.07],[.50,.10,.03],[.115,.50,-.05],[.50,.92,-.04],[.87,.43,.06]]}}
function print(x,y,w,h,rot,sc,draw,cap){  // a print with a cream border and a deeper lip
  const b=Math.round(w*.045),lip=cap===undefined?b*2.2:b*3.6;g.save();g.translate(x,y);g.rotate(rot);g.scale(sc,sc);
  rect(-w/2-b+8,-h/2-b+12,w+2*b,h+b+lip,'rgba(6,10,26,.42)');rect(-w/2-b,-h/2-b,w+2*b,h+b+lip,'#fff8e6');draw(-w/2,-h/2);
  if(cap){g.fillStyle='#1c1636';g.font=`500 ${Math.round(w*.075)}px "Pixelify Sans",monospace`;g.textAlign='center';g.textBaseline='middle';g.fillText(cap,0,h/2+lip*.52)}g.restore()}
function prints(q){
  const a=smooth(seg(q,0,.17)),dev=seg(q,.17,.40),n=L.at.length,step=.50/n;
  for(let k=0;k<n;k++){const u=seg(q,.42+k*step,.42+k*step+.085);if(u<=0||!photos[k])continue;
    const e=out(u),[fx,fy,r]=L.at[k],h=L.pw*2/3;
    print(mix(VW*(.5+(fx-.5)*1.5),VW*fx,e),mix(-h,VH*fy,e),L.pw,h,r+(1-e)*(k%2?.5:-.5),mix(1.25,1,e),(x,y)=>pic(k,x,y,L.pw,h))}
  flashed(a,dev)}
function yours(x,y,rot,s,dev){            // the visitor's print: one drawing, from the flash to the rope
  print(x,y,L.w,L.h,rot,s,(x,y)=>{rect(x,y,L.w,L.h,'#fff');
    if(dev>0){g.save();g.imageSmoothingEnabled=false;const f=Math.ceil(dev*12)/12;   // comes up pale first, then the colour fills in
      g.globalAlpha=Math.min(1,f*1.5);g.drawImage(you,x,y,L.w,L.h);g.globalAlpha=(1-f)*.8;rect(x,y,L.w,L.h,'#f3e3c0');g.restore()}},dev>.45?'You, '+when:'')}
function flashed(a,dev){                  // the white of the flash shrinking into it
  const y=L.y0||L.y;yours(mix(VW/2,L.x,a),mix(VH/2,y,a),-.045*a,mix(Math.max(VW/L.w,VH/L.h)*1.06,1,a),dev)}

// ---- the drying line ----
function layLine(){
  const p=phone(),cs=Math.max(1,Math.round((innerWidth<=760?1.1:Math.min(2,innerHeight/390))*(devicePixelRatio||1)))/(devicePixelRatio||1);
  const mini=112*cs,right=innerWidth<=760?4:Math.max(12,(innerWidth-1400)/2),y=Math.round(p?VH*.29:Math.max(84,VH*.15));
  const w=p?Math.min(VW*.82,VH*.6):Math.min(VW*.46,(VH-132*cs-y+4)/.77),D=w+(walk?p?66:88:p?86:120),n=WANT.length;
  // c: where each print hangs along the rope, e: where the poles stand
  const c=WANT.map((_,i)=>i*D),e=[...c,n*D].map(v=>v-D/2);
  L={pw:w,ph:w*2/3,D,y,mini,right,c,e,half:VW/2-right-mini/2};
  if(walk){const cols=Math.round((p?Math.min(VW*.78,VH*.42):Math.min(VW*.34,VH*.6))/px),b=Math.round(cols*px*.045);
    L.w=cols*px;L.h=Math.round(cols*.76)*px;L.b=b;L.x=VW/2;L.y0=y+14*px+b+L.h/2;you=drawYou(cols,Math.round(cols*.76));
    const fit=(L.ph+w*.072)/(L.h+b*4.6),whole=Math.max(1,Math.floor(px*Q*fit+.3))/(px*Q);L.s=Math.abs(whole/fit-1)<.17?whole:fit;   // as tall as the photos, on whole screen pixels when that is close
    L.D0=p?VW*.72:Math.max(L.w+b*2+70,(L.w*L.s+b*2)*1.3);const s0=(L.D0+D)/2;L.c=[0,...c.map(v=>v+s0)];L.e=[-L.D0/2,L.D0/2,...e.slice(1).map(v=>v+s0)];
    L.cs=cs;L.hand=VH-127*cs-(L.h/2+b*3.6)*L.s}                                  // its centre when he holds it up, caption clear of his hair
  L.total=L.e[L.e.length-1]+VW/2+62*px;
  const G=60;lampGlow=cv(G*2,G*2);const z=lampGlow.getContext('2d');
  for(let j=0;j<G*2;j++)for(let i=0;i<G*2;i++){const v=2.6*Math.exp(-Math.hypot(i-G,(j-G)*1.1)/17)+(B[(j&3)*4+(i&3)]-.5)*.9;if(v>.75){z.fillStyle=v>1.9?'rgba(255,203,128,.9)':v>1.25?'rgba(214,146,84,.75)':'rgba(133,92,85,.6)';z.fillRect(i,j,1,1)}}}
function glow(x,y){g.imageSmoothingEnabled=false;g.drawImage(lampGlow,Math.round(x/px)*px-60*px,Math.round(y/px)*px-68*px,120*px,120*px);g.imageSmoothingEnabled=true}
function pole(x,y){
  x=Math.round(x/px)*px;y=Math.round(y/px)*px;const foot=innerHeight-44*px,D=(a,b,w,h,f)=>rect(x+a*px,y+b*px,w*px,h*px,f);
  rect(x-px,y-2*px,4*px,foot-y+2*px,'#0f2039');rect(x-px,y-2*px,px,foot-y+2*px,'#27405f');D(-4,Math.round((foot-y)/px)-2,10,3,'#0f2039');
  D(-17,-16,36,14,'#0f2039');for(let a=0;a<5;a++)for(let b=0;b<2;b++){D(-15+a*7,-14+b*5,5,4,'#fff');D(-15+a*7,-11+b*5,5,1,'#ffd98c')}}
function rope(a,b,sag){for(let x=Math.round(a[0]/px)*px;x<=b[0];x+=px){if(x<-px||x>VW)continue;const t=clamp((x-a[0])/(b[0]-a[0])),y=mix(a[1],b[1],t)+sag*4*t*(1-t);dots(x,y,1,2,'#8d7a5c');dots(x,y,1,1,'#efe2c0')}}
function hang(k,x,y,w,h,sway){            // one print on two pegs, returns where the pegs hold the rope
  const b=Math.round(w*.024),s=Math.sin(sway),o=Math.cos(sway),e=w/2-w*.07;
  if(x>-w&&x<VW+w&&photos[k]){g.save();g.translate(x,y);g.rotate(sway);
    const t=px*4;rect(-w/2-b+7,t+10,w+b*2,h+b*3,'rgba(6,10,26,.38)');rect(-w/2-b,t,w+b*2,h+b*3,'#fff8e6');pic(k,-w/2,t+b,w,h);g.restore()}
  return[[x-e*o,y-e*s],[x+e*o,y+e*s]]}
function peg(p,sway){g.save();g.translate(p[0],p[1]);g.rotate(sway);const P=(a,b,w,h,f)=>rect(a*px,b*px,w*px,h*px,f);
  P(-2,-4,4,11,'#8a4f22');P(-2,-4,3,10,'#dba14f');P(-2,0,4,1,'#5d3414');g.restore()}
let vel=0,seen=0,clock=0;
const dip=[{y:0,v:0,on:0},{y:0,v:0,on:0}],swing={y:0,v:0};
function spring(o,to,dt,w,z){for(let i=0;i<4;i++){o.v+=((to-o.y)*w*w-2*z*w*o.v)*dt/4;o.y+=o.v*dt/4}}
function pace(t){return t-.72*Math.sin(t*2*Math.PI)/(2*Math.PI)}            // slow at both ends, so each photo lingers in the middle
function drying(q,now){
  const dt=Math.min(.04,(now-clock)/1000||0);clock=now;let at,inn,back;
  if(walk){const n=L.c.length,u=seg(q,T.go,1)*(n-1+1.5),i=Math.min(n-1,Math.floor(u));   // one step per photo, and a longer one to leave
    back=i===n-1?pace(clamp((u-i)/1.5)):0;at=i<n-1?mix(L.c[i],L.c[i+1],pace(u-i)):mix(L.c[i],L.total,back)}
  else{const pan=smooth(seg(q,.05,.92))*.35+seg(q,.05,.92)*.65;at=pan*L.total;inn=out(seg(pan,0,.05));back=smooth(seg(pan,.87,1))}
  vel+=((at-seen)-vel)*.12;seen=at;A.rem=L.total-at;
  // he comes in from the right, keeps to the middle, and drops back to his corner at the end
  const gone=L.mini+L.right+20,mid=-L.half*(1-back);
  A.shift=walk?q<T.hold?gone*(1-smooth(seg(q,.05,.10))):mid*smooth(seg(q,T.hold+.022,T.hand-.006)):mix(gone,mid,inn);
  A.jump=walk?Math.sin(Math.PI*seg(q,T.hand+.006,T.up+.008))*9*L.cs:0;   // a small jump as he lifts it
  A.pan=at-A.shift;A.side=walk&&q>T.hold&&!back;
  const X=v=>VW/2+at-v,top=L.y-px*9,poles=L.e.map(X).filter(x=>x>-70*px&&x<VW+70*px);
  poles.forEach(x=>glow(x,top));          // behind the prints
  L.c.forEach((v,i)=>{const x=X(v);if(x<-L.D||x>VW+L.D)return;
    let sw=Math.sin(now/900+i*1.9)*.016+Math.max(-.05,Math.min(.05,vel*.0016)),D=L.D,a,b,up=[0,0];
    if(walk&&!i)[a,b,sw,up]=pegged(q,x,sw,dt),D=L.D0;else[a,b]=hang(walk?i-1:i,x,L.y,L.pw,L.ph,sw);
    rope([x-D/2,top],a,px*2);rope(a,b,px*2);rope(b,[x+D/2,top],px*2);peg([a[0],a[1]-up[0]],sw);peg([b[0],b[1]-up[1]],sw)});
  poles.forEach(x=>pole(x,top));
  if(!walk)white(seg(q,0,.05));else if(q<T.up)arriving(q)}
function pegged(q,x,sway,dt){             // the span for the visitor's print: bare rope, then the weight, one bounce, a small swing
  const e=L.w*L.s*.43,bare=L.y-px*5;
  dip.forEach((d,k)=>{const on=q>=(k?T.peg2:T.peg1);if(on!==!!d.on){d.on=+on;d.v+=(on?62:-40)*px;swing.v+=(k?-.34:.2)*(on?1:-.6)}spring(d,on?px*5:0,dt,13,.27)});
  spring(swing,0,dt,5.5,.16);
  sway=dip[1].on?sway*seg(q,T.peg2,T.go)+swing.y:0;
  const y1=bare+dip[0].y,y2=bare+dip[1].y,rot=Math.atan2(y2-y1,e*2)+sway,y=(y1+y2)/2,o=e*Math.cos(rot),s=e*Math.sin(rot);
  if(q>=T.up){const d=(L.h/2+L.b)*L.s+px*4;yours(x-Math.sin(rot)*d,y+Math.cos(rot)*d,rot,L.s,1)}
  // the pegs wait on the rope, open up as the print arrives, and snap down one after the other
  const lift=t=>px*10*Math.min(seg(q,T.up-.024,T.up-.006),1-seg(q,t-.006,t));
  return[[x-o,y-s],[x+o,y+s],rot,[lift(T.peg1),lift(T.peg2)]]}
function arriving(q){                     // from the flash, into his hands, and up to the rope
  if(q<T.hold)return void flashed(smooth(seg(q,0,T.blank)),seg(q,T.blank,T.dev));
  const u=smooth(seg(q,T.hold,T.hand)),w=smooth(seg(q,T.hand,T.up)),hung=L.y-px*5+(L.h/2+L.b)*L.s+px*4;
  yours(VW/2,mix(mix(L.y0,L.hand,u),hung,w),-.045*(1-u),mix(1,L.s,u),1)}
function still(){                         // reduced motion: everything hung at once, nothing moving
  const p=phone(),rows=walk?p?[1,2,2,2,2]:[5,4]:p?[2,2,2,2]:[4,4],most=Math.max(...rows),y0=VH*(walk&&p?.07:p?.10:.14),gap=(VH*(p?.80:.72)-y0)/rows.length,w=Math.min(VW/most*.84,(gap-px*14)*1.4),h=w*2/3;let k=0;
  rows.forEach((n,r)=>{const y=y0+r*(h+px*14);let from=[-px,y-px*5];
    for(let i=0;i<n;i++,k++){const x=VW/2+(i-(n-1)/2)*VW/most;let a,b;
      if(walk&&!k){const s=(h+w*.072)/(L.h+L.b*4.6),e=L.w*s*.43;yours(x,y+px*4+(L.h/2+L.b)*s,0,s,1);a=[x-e,y];b=[x+e,y]}
      else[a,b]=hang(walk?k-1:k,x,y,w,h,0);
      rope(from,a,px*2);rope(a,b,px);peg(a,0);peg(b,0);from=b}
    rope(from,[VW+px,y-px*5],px*2)});
  A.rem=A.shift=A.jump=0;A.side=walk&&!p}

// Called every frame by the intro. raw runs 0..1 over the original scroll, then on past 1 through the extra height.
function frame(raw,now,force){
  const end=calm?1:(intro.offsetHeight-stage.offsetHeight)/base();
  if(!left)open=Math.min(1,open+.02);     // nothing that needs a photo starts until every photo is ready
  let q=raw<=FL?0:calm?1:clamp((raw-FL)/(end-FL));
  q=Math.min(q,Math.max(open,line?0:.41));if(calm&&left&&raw>FL)q=0;
  A.q=q;A.live=q>0;A.free=line&&!calm;
  c.style.visibility=q>0?'visible':'hidden';['c','name','cue'].forEach(i=>document.getElementById(i).style.visibility=q>0?'hidden':'visible');
  if(!q){when='';A.rem=line&&!calm?L.total:0;return}
  if(!when)when=new Date().toLocaleTimeString('en-US',{hour:'numeric',minute:'2-digit'});
  if(intro.getBoundingClientRect().bottom<=0){A.rem=A.shift=A.jump=0;A.side=false;return}   // scrolled past, however fast
  const key=[q,photos.length,left,document.fonts.status].join();if((!line||calm)&&key===last)return;last=key;
  g.setTransform(Q,0,0,Q,0,0);g.clearRect(0,0,VW,VH);
  if(!line)prints(q);else if(calm)still();else drying(q,now)}
const base=A.base=()=>intro.offsetHeight*760/(760+A.ext)-stage.offsetHeight;
}
}
