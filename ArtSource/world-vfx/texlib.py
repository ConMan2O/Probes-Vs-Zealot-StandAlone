"""Shared numpy helpers for tileable texture synthesis (original procedural art)."""
import numpy as np, zlib, struct
def png(path,a):
    """a: HxWx(3|4) float 0..1 or HxW, origin bottom-left"""
    a=np.asarray(a)
    if a.ndim==2:a=a[...,None].repeat(3,2)
    a=(np.clip(a,0,1)*255+.5).astype(np.uint8)[::-1]
    h,w,c=a.shape
    raw=np.zeros((h,1+w*c),np.uint8);flat=a.reshape(h,w*c)
    raw[:,0]=1;raw[:,1:1+c]=flat[:,:c];raw[:,1+c:]=flat[:,c:]-flat[:,:-c]
    ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,{3:2,4:6}[c],0,0,0))+ch(b'IDAT',zlib.compress(raw.tobytes(),4))+ch(b'IEND',b''))
class T:
    def __init__(s,n,seed):
        s.n=n;s.r=np.random.default_rng(seed)
        f=np.fft.rfftfreq(n)*n;g=np.fft.fftfreq(n)*n
        s.k=np.sqrt(f[None]**2+g[:,None]**2).astype(np.float32);s.fx=f[None].astype(np.float32);s.fy=g[:,None].astype(np.float32)
        a=(np.arange(n)+.5)/n;s.u,s.v=np.meshgrid(a.astype(np.float32),a.astype(np.float32))
    def norm(s,a):
        lo,hi=np.percentile(a[::8,::8],[.5,99.5]);return np.clip((a-lo)/(hi-lo),0,1).astype(np.float32)
    def noise(s,lo,hi=None,slope=1.8):
        """periodic 1/f^slope noise with band [lo,hi] cycles per tile; uniform-ish 0..1"""
        w=s.r.standard_normal((s.n,s.n)).astype(np.float32)
        F=np.fft.rfft2(w);k=np.maximum(s.k,1e-3)
        m=1/(1+(lo/k)**6)*k**(-slope/1.)
        if hi:m=m/(1+(k/hi)**4)
        return s.norm(np.fft.irfft2(F*m,(s.n,s.n)))
    def streak(s,ax,ay,slope=1.2,lo=2):
        """anisotropic noise: ax, ay stretch factors"""
        w=s.r.standard_normal((s.n,s.n)).astype(np.float32)
        k=np.sqrt((s.fx*ax)**2+(s.fy*ay)**2)+1e-3
        return s.norm(np.fft.irfft2(np.fft.rfft2(w)*k**-slope/(1+(lo/k)**6),(s.n,s.n)))
    def blur(s,a,px):
        sig=px/s.n
        return np.fft.irfft2(np.fft.rfft2(a)*np.exp(-2*(np.pi*sig*s.k)**2),(s.n,s.n)).astype(np.float32)
    def vor(s,cells,jit=.9):
        """tileable voronoi: returns F1,F2,id (distances in cell units)"""
        c=cells;P=s.r.random((c,c,2)).astype(np.float32)*jit+(1-jit)/2
        x=s.u*c;y=s.v*c;ix=x.astype(int);iy=y.astype(int)
        f1=np.full((s.n,s.n),9,np.float32);f2=f1.copy();I=np.zeros((s.n,s.n),int)
        for dy in(-1,0,1):
            for dx in(-1,0,1):
                jx=(ix+dx);jy=(iy+dy);q=P[jy%c,jx%c]
                d=np.hypot(jx+q[...,0]-x,jy+q[...,1]-y)
                m=d<f1
                f2=np.where(m,f1,np.minimum(f2,d));I=np.where(m,(jy%c)*c+jx%c,I);f1=np.where(m,d,f1)
        return f1,f2,I
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def mix(a,b,t):
    a=np.asarray(a,np.float32);b=np.asarray(b,np.float32)
    if a.ndim==1 or b.ndim==1 or a.ndim==3 or b.ndim==3:t=np.asarray(t)[...,None]
    return a*(1-t)+b*t
def normal(h,scale):
    """h in metres, scale = pixels per metre"""
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5*scale;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5*scale
    z=1/np.sqrt(gx*gx+gy*gy+1)
    return np.stack([-gx*z*.5+.5,-gy*z*.5+.5,z*.5+.5],2)
def ao(t,h,ppm,strength=1):
    o=np.ones_like(h)
    for r,w in((.02,.8),(.06,.8),(.18,.6)):
        d=t.blur(h,r*ppm)-h
        o*=1-np.clip(d/(r*.9)*w,0,.75)
    return np.clip(1-(1-o)*strength,0,1)
