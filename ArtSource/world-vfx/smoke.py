"""Flipbooks from a small 2-D fluid solver: 8x8 frames of 256 px. R density, G heat, B key-light transmission, A opacity."""
import sys;from texlib import *
def bil(a,x,y):
    n=a.shape[0];x=np.clip(x,0,n-1.001);y=np.clip(y,0,n-1.001);i=x.astype(int);j=y.astype(int);u=x-i;v=y-j
    if a.ndim==3:u=u[...,None];v=v[...,None]
    return (a[j,i]*(1-u)+a[j,i+1]*u)*(1-v)+(a[j+1,i]*(1-u)+a[j+1,i+1]*u)*v
def run(seed,heat,burst,up,name):
    n=256;r=np.random.default_rng(seed);Y,X=np.mgrid[0:n,0:n].astype(np.float32);t=T(n,seed)
    k=np.fft.rfftfreq(n)*2*np.pi;l=np.fft.fftfreq(n)*2*np.pi;K=k[None]**2+l[:,None]**2;K[0,0]=1
    U=np.zeros((n,n,2),np.float32);D=np.zeros((n,n),np.float32);H=D.copy();cx,cy=n/2,n*(.5 if up<.3 else .30)
    for i in range(13):
        a=i*2.39996+r.random()*.5;d=(i/13)**.5*24;s=7+9*r.random();g=np.exp(-((X-cx-np.cos(a)*d)**2+(Y-cy-np.sin(a)*d)**2)/(2*s*s));D+=g*.8;H+=g*(.6+.6*r.random())
        q=burst*(1.+1.2*r.random());U[...,0]+=g*np.cos(a)*q;U[...,1]+=g*np.sin(a)*q
    dx,dy=X-cx,Y-cy;rr=np.hypot(dx,dy)+1;g=np.exp(-(rr/24)**2);U[...,0]+=dx/rr*g*burst*2.2;U[...,1]+=dy/rr*g*burst*2.2
    S=np.zeros((2048,2048,4),np.float32)
    for f in range(64):
        for _ in range(2):
            U[...,1]+=(H*.10*up+D*.012*up);c=t.noise(5,26,1.0)-.5;U[...,0]+=(np.roll(c,-1,0)-np.roll(c,1,0))*2.4*np.minimum(D,1);U[...,1]-=(np.roll(c,-1,1)-np.roll(c,1,1))*2.4*np.minimum(D,1)
            w=(np.roll(U[...,1],-1,1)-np.roll(U[...,1],1,1)-np.roll(U[...,0],-1,0)+np.roll(U[...,0],1,0))*.5;aw=np.abs(w);gx=(np.roll(aw,-1,1)-np.roll(aw,1,1));gy=(np.roll(aw,-1,0)-np.roll(aw,1,0));m=np.hypot(gx,gy)+1e-4
            U[...,0]+=gy/m*w*.16;U[...,1]-=gx/m*w*.16
            x=X-U[...,0]*.6;y=Y-U[...,1]*.6;U=bil(U,x,y).astype(np.float32)*.982
            F=np.fft.rfft2(U[...,0]);G=np.fft.rfft2(U[...,1]);P=(k[None]*F+l[:,None]*G)/K;U[...,0]=np.fft.irfft2(F-k[None]*P,(n,n));U[...,1]=np.fft.irfft2(G-l[:,None]*P,(n,n))
            x=X-U[...,0]*.6;y=Y-U[...,1]*.6;D=bil(D,x,y).astype(np.float32)*.9965;H=np.maximum(0,bil(H,x,y)*(.990 if heat else .9)-.0022).astype(np.float32)
        q=f/63;fade=(1-ss(.62,1,q))*ss(0,.03,q+.02);e=1-ss(.82,.99,np.maximum(np.abs(X/n*2-1),np.abs(Y/n*2-1)))
        D0,H0=D,H;zo=1/1.75;cyy=cy+up*f*.55;D=bil(D,(X-cx)*zo+cx,(Y-n/2)*zo+cyy).astype(np.float32);H=bil(H,(X-cx)*zo+cx,(Y-n/2)*zo+cyy).astype(np.float32)
        L=np.ones_like(D);acc=np.zeros_like(D)
        for s in range(1,15):acc+=np.roll(np.roll(D,int(s*2.2),1),-int(s*3),0)
        L=np.exp(-acc*.16);det=np.clip(D-t.blur(D,5),-.5,.5)
        lit=np.clip(L*.85+.15+det*.6,0,1);op=(1-np.exp(-D*2.2))*fade*e
        j,i=divmod(f,8);D1,H1=D,H;S[(7-j)*n:(8-j)*n,i*n:(i+1)*n]=np.dstack([np.clip(D,0,1)*e*fade,np.clip(H*1.05,0,1)*e*fade,lit,op])
        D,H=D0,H0
    png(f'{sys.argv[1]}/{name}.png',S);png(f'{sys.argv[2]}/{name}_view.png',(S[...,3:4]*S[...,2:3]*.7+np.dstack([S[...,1],S[...,1]**2,S[...,1]**4]))[::2,::2])
if sys.argv[3]=='smoke':run(3,False,2.2,.55,'VfxSmoke')
else:run(8,True,6.5,.20,'VfxFire')
