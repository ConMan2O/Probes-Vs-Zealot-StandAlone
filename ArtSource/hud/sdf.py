"""Original Nightfall icon renderer: signed-distance shapes, bevel lit. numpy only, no external art."""
import numpy as np, zlib, struct
from numpy import pi
from scipy.ndimage import gaussian_filter as blur
N=256
a_=(np.arange(N)+.5)/N*2-1
X,Y=np.meshgrid(a_,-a_)
def png(path,img):
    a=(np.clip(img,0,1)*255+.5).astype(np.uint8); h,w,c=a.shape
    raw=np.concatenate([np.zeros((h,1),np.uint8),a.reshape(h,-1)],1).tobytes()
    ch=lambda t,d:struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d))
    open(path,"wb").write(b"\x89PNG\r\n\x1a\n"+ch(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6 if c==4 else 2,0,0,0))+ch(b"IDAT",zlib.compress(raw,7))+ch(b"IEND",b""))
def hexc(s): return np.array([int(s[i:i+2],16)/255 for i in (0,2,4)])
def circ(x=0,y=0,r=.5): return np.hypot(X-x,Y-y)-r
def ring(x,y,r,w): return abs(np.hypot(X-x,Y-y)-r)-w
def rot(px,py,cx,cy,a):
    c,s=np.cos(a),np.sin(a); dx,dy=px-cx,py-cy
    return dx*c+dy*s,-dx*s+dy*c
def box(x,y,w,h,r=0,a=0):
    u,v=rot(X,Y,x,y,np.radians(a)); qx=abs(u)-w+r; qy=abs(v)-h+r
    return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
def seg(ax,ay,bx,by,r,r2=None):
    dx,dy=bx-ax,by-ay; t=np.clip(((X-ax)*dx+(Y-ay)*dy)/(dx*dx+dy*dy+1e-9),0,1)
    return np.hypot(X-ax-t*dx,Y-ay-t*dy)-(r if r2 is None else r+(r2-r)*t)
def path(pts,r):
    d=seg(*pts[0],*pts[1],r)
    for a,b in zip(pts[1:],pts[2:]): d=np.minimum(d,seg(*a,*b,r))
    return d
def poly(pts,r=0):
    P=np.array(pts,float); d=np.full(X.shape,1e9); s=np.ones(X.shape); n=len(P); j=n-1
    for i in range(n):
        ex,ey=P[j]-P[i]; wx,wy=X-P[i][0],Y-P[i][1]
        t=np.clip((wx*ex+wy*ey)/(ex*ex+ey*ey+1e-12),0,1)
        d=np.minimum(d,(wx-ex*t)**2+(wy-ey*t)**2)
        c1=Y>=P[i][1];c2=Y<P[j][1];c3=ex*wy>ey*wx
        s=np.where((c1&c2&c3)|(~c1&~c2&~c3),-s,s); j=i
    return s*np.sqrt(d)-r
def arc(x,y,r,w,a0,a1):
    """arc from a0 to a1 degrees counterclockwise, round caps"""
    A=np.degrees(np.arctan2(Y-y,X-x)); span=(a1-a0)%360 or 360; inside=((A-a0)%360)<=span
    d=np.where(inside,abs(np.hypot(X-x,Y-y)-r),9)
    for q in (a0,a1): d=np.minimum(d,np.hypot(X-x-r*np.cos(np.radians(q)),Y-y-r*np.sin(np.radians(q))))
    return d-w
def star(x,y,r1,r2,n,a=90,r=0):
    return poly([(x+(r1 if i%2==0 else r2)*np.cos(np.radians(a+i*180/n)),y+(r1 if i%2==0 else r2)*np.sin(np.radians(a+i*180/n))) for i in range(2*n)],r)
def ngon(x,y,r,n,a=90,rr=0): return poly([(x+r*np.cos(np.radians(a+i*360/n)),y+r*np.sin(np.radians(a+i*360/n))) for i in range(n)],rr)
def U(*s): return np.minimum.reduce(s)
def I(*s): return np.maximum.reduce(s)
def D(a,*b):
    for q in b: a=np.maximum(a,-q)
    return a
def ell(x,y,a,b,ang=0):
    u,v=rot(X,Y,x,y,np.radians(ang)); k=np.hypot(u/a,v/b); g=np.hypot(u/a/a,v/b/b)+1e-6
    return k*(k-1)/g
L=np.array([-.45,.7,.56]); L/=np.linalg.norm(L)
def cover(d,soft=1.1): return np.clip(.5-d*(N/2)/soft,0,1)
def shade(d,c,bevel=.09,gloss=.55,emit=0):
    c=hexc(c)
    h=np.clip(-d/bevel,0,1); h=np.sqrt(np.clip(1-(1-h)**2,0,1))*bevel*1.1
    h=blur(h,1.6*N/256); gy,gx=np.gradient(h,2/N); nx,ny=-gx,gy
    nz=np.ones_like(nx)*.85; l=np.sqrt(nx*nx+ny*ny+nz*nz); nx/=l;ny/=l;nz/=l
    dif=np.clip(nx*L[0]+ny*L[1]+nz*L[2],0,1); spec=np.clip(nx*L[0]*.75+ny*L[1]*.75+nz*.62,0,1)**26
    grad=.82+.3*(Y+.2)
    out=c[None,None,:]*((.26+1.05*dif)*grad)[...,None]*(1-emit)+c[None,None,:]*emit*1.12
    return out+(spec*gloss)[...,None]*np.array([.95,.98,1])+(np.clip(-ny,0,1)*.13)[...,None]*np.array([.4,.7,.9])
def over(img,rgb,a):
    img[...,:3]=img[...,:3]*(1-a[...,None])+rgb*a[...,None]
def tile(hue,dark="060a12",seed=0):
    """One quiet backdrop for every command, teal for the builders and red for the hunter, so the symbol is all you read."""
    red=hue=="e8481e"; a=hexc("2a1210" if red else "0f2e34"); b=hexc("0e0606" if red else "061318")
    t=np.clip(.5+.5*Y,0,1)[...,None]*.75+.25*np.exp(-(X*X+Y*Y))[...,None]
    return b*(1-t)+a*t
def glow(img,d,hue,amt=.6,size=16):
    a=blur(cover(d),size*N/256); a=a/max(a.max(),1e-6); img+=hexc(hue)*(a*amt)[...,None]
def layer(img,d,c,bevel=.09,gloss=.55,emit=0,outline=.035):
    s=blur(cover(np.roll(np.roll(d,int(.03*N),0),int(.012*N),1)-.03),5*N/256); over(img,np.zeros(3),s*.6)
    if outline: over(img,hexc("04070d"),cover(d-outline)*.92)
    if emit: glow(img,d,c,.55*emit,9)
    over(img,shade(d,c,bevel,gloss,emit),cover(d))
