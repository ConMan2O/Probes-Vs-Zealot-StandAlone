"""Ground material families. 8 m tiles, 2048 px. Writes <name>_C (rgb, a=height), _N, _M (metal, ao, paint 0-.45 / glow .6-1, smoothness)."""
import numpy as np, sys
from texlib import *
N=2048;PPM=N/8
out=sys.argv[1];only=sys.argv[2:]
def rects(t,size,minr=1,maxr=3):
    """partition the periodic size x size lattice into rectangles"""
    g=-np.ones((size,size),int);R=[]
    for idx in t.r.permutation(size*size):
        y,x=divmod(int(idx),size)
        if g[y,x]>=0:continue
        w,h=(int(i) for i in t.r.integers(minr,maxr+1,2))
        while w>1 and any(g[y,(x+i)%size]>=0 for i in range(w)):w-=1
        while h>1 and any(g[(y+j)%size,(x+i)%size]>=0 for i in range(w) for j in range(h)):h-=1
        for j in range(h):
            for i in range(w):g[(y+j)%size,(x+i)%size]=len(R)
        R.append((x,y,w,h))
    R=np.array(R);X=t.u*size;Y=t.v*size
    I=g[Y.astype(int),X.astype(int)]
    x=(X-R[I,0])%size;y=(Y-R[I,1])%size;m=8/size
    return I,len(R),(x*m).astype(np.float32),(y*m).astype(np.float32),(R[I,2]*m).astype(np.float32),(R[I,3]*m).astype(np.float32)
def cham(lx,ly,w,h,c=.12):
    ax=np.minimum(lx,w-lx);ay=np.minimum(ly,h-ly)
    return np.minimum(np.minimum(ax,ay),(ax+ay-c)*.7071)
def save(name,t,col,h,metal,smooth,paint,glow,aos=1,nrm=1):
    a=ao(t,h,PPM,aos)
    png(f'{out}/{name}_C.png',np.dstack([col,t.norm(h)]));png(f'{out}/{name}_N.png',normal(h*nrm,PPM))
    B=np.where(glow>.02,.6+.4*np.clip(glow,0,1),np.clip(paint,0,1)*.45)
    png(f'{out}/{name}_M.png',np.dstack([np.clip(metal,0,1),a,B,np.clip(smooth,0,1)]));print(name,flush=True)
def finish(t,h,base,rough,wear=.5,grime=.6,bare=(.62,.65,.68)):
    """edge wear, scratches, grime over a base colour; returns col, wear, dirt, smooth"""
    n1=t.noise(3,200,1.2);n2=t.noise(30,None,.9);fine=t.noise(200,None,.3)
    cv=h-t.blur(h,.022*PPM);edge=ss(.0012,.0045,cv)*ss(.62-wear*.4,.78-wear*.3,n1*.5+n2*.5)
    scr=ss(.86,.95,t.streak(1,14,.9,20))*ss(.55,.8,n1)+ss(.87,.96,t.streak(16,1,.9,20))*ss(.55,.8,1-n1)
    chip=ss(.80,.86,n2*.75+.25*n1)*.55*wear
    W=np.clip(edge+scr*.35+chip*.6,0,1)
    cav=ss(.0008,.012,t.blur(h,.05*PPM)-h)
    D=np.clip(cav*.9+ss(.45,.9,t.noise(2,60,1.6))*.5+.25*n2-.12,0,1)*grime
    col=mix(base,np.array(bare,np.float32),W*.8)
    col=col*(.86+.22*n1+.10*(fine-.5))[...,None]
    col=mix(col,np.array([.085,.08,.075],np.float32),D*.72)
    return col,W,D,rough*(1-.55*D)+.10*(n2-.5)+W*.12
def armor():
    t=T(N,11);I,k,x,y,w,h=rects(t,8,1,3)
    d=cham(x,y,w,h,.16);v=t.r.random(k)[I];v2=t.r.random(k)[I]
    H=.030*ss(.012,.040,d)+.010*(v-.5)*ss(.02,.03,d)
    H-=.012*ss(.115,.125,d)*(1-ss(.137,.147,d))
    H-=.010*ss(.27,.285,d)*(v2>.62)
    ribs=(v2<.22)*ss(.25,.27,d);H+=ribs*.014*ss(.35,.55,np.abs(((x*4)%1)-.5)*2)
    vent=((v2>.62)&(v>.5)&(np.minimum(w,h)>1.5));slot=vent*ss(.42,.44,d);H-=slot*.03*ss(.35,.5,np.abs(((y*6)%1)-.5)*2)
    ax=np.minimum(x,w-x);ay=np.minimum(y,h-y);b=np.hypot(ax-.175,ay-.175);H+=.012*(1-ss(.026,.036,b))-.006*(1-ss(.003,.008,np.abs(b-.045)))
    H-=.008*(1-ss(.006,.012,np.abs(ax-.175)))*(b<.022)
    base=mix(np.array([.30,.325,.35]),np.array([.44,.46,.48]),v)
    base=mix(base,np.array([.17,.185,.205],np.float32),((v>.80)*1.)*ss(.01,.03,d))
    paint=((v2>.30)&(v2<.40))*ss(.15,.155,d)
    col,W,D,sm=finish(t,H,base,.50)
    save('Armor',t,col,H,.55+.4*W-.4*D,sm+.12*(v-.5),paint*(1-W)*(1-.7*D),t.u*0)
def tech():
    t=T(N,22);I,k,x,y,w,h=rects(t,16,1,4);d=cham(x,y,w,h,.07);v=t.r.random(k)[I];v2=t.r.random(k)[I]
    H=.028*ss(.008,.022,d)+.022*(v-.5)*ss(.008,.02,d)
    cab=v2<.20;horiz=w>=h;q=np.where(horiz,y/h,x/w)*3;cy=np.abs(q%1-.5)*2
    L=np.minimum(w,h)
    H=np.where(cab,-.035+.05*np.sqrt(np.clip(1-(cy*1.12)**2,0,1))*ss(.0,.02,d)+.028*(1-ss(.03,.04,np.abs(((np.where(horiz,x,y)*2)%1)-.5)/2)),H)
    ven=(v2>.20)&(v2<.36);r=np.abs((np.where(horiz,x,y)*8)%1-.5)*2;H=np.where(ven&(d>.055),H-.032*ss(.3,.5,r),H)
    box=(v2>.72)&(L>.9);H=H+box*.028*ss(.13,.15,d);H-=box*.016*ss(.24,.25,d)
    lit=(v2>.52)&(v2<.60);c=np.where(horiz,np.abs(y-h/2),np.abs(x-w/2));e=np.where(horiz,np.minimum(x,w-x),np.minimum(y,h-y))
    strip=lit*(1-ss(.028,.034,c))*ss(.14,.15,e);H-=lit*.014*(1-ss(.05,.055,c))*ss(.10,.11,e)
    base=mix(np.array([.20,.22,.245]),np.array([.36,.385,.41]),v);base=mix(base,np.array([.11,.115,.125],np.float32),cab*1.)
    base=mix(base,np.array([.55,.42,.22],np.float32),(cab&(q.astype(int)==1))*.55)
    paint=((v2>.60)&(v2<.68))*ss(.05,.055,d)
    col,W,D,sm=finish(t,H,base,.52,.55,.7)
    save('Tech',t,col,H,np.where(cab,.1,.62)+.3*W-.4*D,sm,paint*(1-W)*(1-.7*D),strip)
def grate():
    t=T(N,33);n=4;x=(t.u*n)%1*2;y=(t.v*n)%1*2;d=cham(x,y,2,2,.10)
    fr=1-ss(.14,.155,d);bx=np.abs((x*8)%1-.5)*2;by=np.abs((y*4)%1-.5)*2
    bar=np.maximum(ss(.62,.72,bx),.8*ss(.80,.88,by))
    H=np.where(d<.15,.03*ss(.008,.03,d),.024*bar-.10*(1-bar))
    p=np.abs(((t.u*4+.13)%1)-.5)*2;pipe=np.sqrt(np.clip(1-(p*2.4)**2,0,1))*(d>.15)
    H=np.where((bar<.3)&(d>.15),np.maximum(H,-.10+.06*pipe),H)
    ax=np.minimum(x,2-x);ay=np.minimum(y,2-y);b=np.hypot(ax-.08,ay-.4);H=H+.01*(1-ss(.02,.03,b))
    col,W,D,sm=finish(t,H,mix(np.array([.30,.31,.33]),np.array([.36,.38,.40]),fr),.55,.65,.55)
    deep=ss(-.01,-.05,H);col=mix(col,np.array([.022,.026,.032],np.float32),deep*.85)
    save('Grate',t,col,H,.8-.4*D-.6*deep,sm*(1-.5*deep),t.u*0,t.u*0,1.1)
def slab():
    t=T(N,44);x=(t.u*2)%1*4;y=(t.v*2)%1*4;c=(t.u*2).astype(int)+2*(t.v*2).astype(int);d=cham(x,y,4,4,.5)
    v=np.array([.1,.8,.6,.35])[c]
    H=.02*ss(.012,.03,d)-.009*(1-ss(.008,.016,np.abs(d-.22)))
    rr=np.hypot(x-2,y-2);seam=np.minimum(np.abs(x-2),np.abs(y-2));H-=.010*(1-ss(.008,.015,seam))*ss(.9,.92,rr)
    H-=.010*(1-ss(.010,.018,np.abs(rr-.9)))
    H+=.004*ss(.0,.02,.9-rr)
    for q in range(8):
        th=q*np.pi/4+.39;b=np.hypot(x-2-.74*np.cos(th),y-2-.74*np.sin(th));H-=.010*(1-ss(.03,.04,b))
    base=mix(np.array([.46,.475,.485]),np.array([.54,.55,.55]),v);base=mix(base,np.array([.27,.29,.31],np.float32),(1-ss(.215,.225,d)))
    base=mix(base,np.array([.33,.35,.37],np.float32),(rr<.9)*1.)
    paint=(np.abs(d-.36)<.045)*(np.abs(((x+y)*1.25)%1-.5)<.33)
    crack=ss(.93,.985,1-np.abs(t.noise(3,120,1.7)-.5)*2)*ss(.55,.75,t.noise(2,8,1));H-=.004*crack
    col,W,D,sm=finish(t,H,base,.44,.28,.62,(.66,.67,.66));col=col*(1-.35*crack)[...,None]
    save('Slab',t,col,H,.12+.5*W,sm,paint*(1-W)*(1-.8*D),t.u*0)
def rock():
    t=T(N,55);f1,f2,i=t.vor(5);g1,g2,j=t.vor(17);n=t.noise(2,None,1.75);r=1-np.abs(t.noise(3,None,1.6)-.5)*2
    v=t.r.random(400)[i]
    H=.17*n+.10*ss(0,.16,f2-f1)*(.5+.5*v)+.03*ss(0,.15,g2-g1)+.05*r**2+.02*t.noise(60,None,1)
    H+=.06*np.round((n*.8+v*.2)*6)/6
    c1=t.noise(4,None,1.3);col=mix(np.array([.24,.225,.215]),np.array([.44,.42,.395]),t.norm(H)*.65+.35*c1);cv=t.norm(H-t.blur(H,20))
    col=col*(.62+.7*cv)[...,None];col=mix(col,np.array([.30,.235,.17],np.float32),ss(.6,.85,t.noise(2,30,1.5))*.5)
    save('Rock',t,col,H,t.u*0,.20+.18*c1,t.u*0,t.u*0,1.1,.75)
def soil():
    t=T(N,66);n=t.noise(1,None,1.7);H=.07*n+.016*t.noise(40,None,1.1);S=np.zeros_like(H)
    u,v0=t.u.copy(),t.v.copy();wx=t.noise(6,60,1.4)-.5;wy=t.noise(6,60,1.4)-.5
    for c,a,th in((11,.050,.80),(26,.026,.76),(60,.013,.70)):
        t.u=(u+wx*.35/c)%1;t.v=(v0+wy*.35/c)%1
        f1,f2,i=t.vor(c);v=t.r.random(c*c)[i];tl=t.r.random((c*c,2))[i]-.5
        m=(v>th)*ss(.10+.25*(1-v),.45,f2-f1);H=np.maximum(H,H*.75+a*m*(1+.5*tl[...,0]));S=np.maximum(S,m*(.55+.45*t.r.random(c*c)[i]))
    t.u=(u+wx*.05)%1;t.v=(v0+wy*.05)%1;f1,f2,i=t.vor(8);crack=1-ss(0,.035,f2-f1);w=ss(.45,.7,1-n);H=H-.02*crack*w*(S<.05);t.u,t.v=u,v0
    c1=t.noise(5,None,1.2);col=mix(np.array([.20,.155,.115]),np.array([.34,.28,.215]),c1*.6+n*.4);col=mix(col,np.array([.37,.345,.315],np.float32),ss(.05,.5,S)*.7)
    col=col*(.62+.7*t.norm(H-t.blur(H,10)))[...,None]
    save('Soil',t,col,H,t.u*0,.16+.35*(1-ss(.1,.4,n)),t.u*0,t.u*0,1.1)
def metal():
    t=T(N,99);H=.004*t.noise(3,30,1.6)+.0015*t.noise(80,None,.8)
    col,W,D,sm=finish(t,H,mix(np.array([.46,.46,.46]),np.array([.54,.54,.54]),t.noise(2,40,1.4)),.5,.35,.35,(.8,.8,.8))
    run=ss(.55,.95,t.streak(14,1,1.3,3))*t.noise(2,20,1.4);col=mix(col,np.array([.16,.13,.11],np.float32),run*.55)
    save('Metal',t,col,H,t.u*0+.5+.5*W-.4*D,sm-.15*run,t.u*0,t.u*0)
def moss():
    t=T(N,77);H=.05*t.noise(2,60,1.6);C=np.zeros((N,N,3),np.float32)+np.array([.075,.085,.05],np.float32)
    clump=t.noise(3,26,1.3);tone=t.noise(2,12,1.2)
    n=150000;px=t.r.random((n,2))*N;keep=clump[px[:,1].astype(int),px[:,0].astype(int)]>t.r.random(n)*.62;px=px[keep];n=len(px)
    ang=t.r.random(n)*2*np.pi;ln=(18+34*t.r.random(n));top=.03+.06*t.r.random(n);hue=t.r.random(n);cur=(t.r.random(n)-.5)*1.6
    x=px[:,0].copy();y=px[:,1].copy();S=52
    for s in range(S):
        q=s/S;a=ang+cur*q;x+=np.cos(a)*ln/S;y+=np.sin(a)*ln/S;wd=2.6*(1-q)**.7;z=top*(q**.8)+.02
        for o in range(-3,4):
            if abs(o)>wd:continue
            ix=(x-np.sin(a)*o).astype(int)%N;iy=(y+np.cos(a)*o).astype(int)%N;zz=(z-.004*abs(o)).astype(np.float32)
            up=zz>H[iy,ix];ix,iy,zz=ix[up],iy[up],zz[up];np.maximum.at(H,(iy,ix),zz)
            win=H[iy,ix]<=zz+1e-6;hh=hue[up][win];lit=(.42+.75*q)*(1-.12*abs(o))
            C[iy[win],ix[win]]=np.stack([.24+.20*hh,.36+.12*hh,.115+.05*hh],1)*lit
    C=C*(.72+.5*tone)[...,None];C=mix(C,C*np.array([1.2,1.05,.75],np.float32),ss(.55,.8,t.noise(2,30,1.2)))
    save('Moss',t,C,t.blur(H,1.0),t.u*0,.26+.12*tone,t.u*0,t.u*0,.9,.7)
def tread():
    t=T(N,88);x=t.u*8;y=t.v*8;d=cham(x%2,y%2,2,2,.08)
    H=.02*ss(.008,.024,d);u=(x*5)%1-.5;v=(y*5)%1-.5;par=((x*5).astype(int)+(y*5).astype(int))%2
    a=np.where(par,(u+v)*.7071,(u-v)*.7071);b=np.where(par,(u-v)*.7071,(u+v)*.7071)
    lz=1-ss(.7,1.,np.sqrt((a/.42)**2+(b/.13)**2));H=H+.013*lz*ss(.09,.10,d)
    base=mix(np.array([.255,.27,.285]),np.array([.33,.34,.355]),t.noise(2,20,1))
    col,W,D,sm=finish(t,H,base,.5,.75,.6)
    save('Tread',t,col,H,.75+.2*W-.4*D,sm+.1*lz,t.u*0,t.u*0)
for f in(armor,tech,grate,slab,rock,soil,moss,tread,metal):
    if not only or f.__name__ in only:f()
