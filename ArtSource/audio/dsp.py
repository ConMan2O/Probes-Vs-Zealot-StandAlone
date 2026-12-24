"""Synthesis toolkit for Nightfall. Everything is generated from oscillators, noise and resonators."""
import numpy as np, zlib, struct, wave
from scipy import signal as sg
SR=48000
def rng(seed): return np.random.default_rng(zlib.crc32(seed.encode()) if isinstance(seed,str) else seed)
def N(s): return int(round(s*SR))
def T(n): return np.arange(n)/SR
def hz(m): return 440*2**((np.asarray(m,float)-69)/12)
def db(x): return 10**(x/20)

# ---- envelopes
def dec(n,tau,att=.001):
    t=T(n); e=np.exp(-t/tau); a=max(1,N(att)); e[:a]*=np.sin(np.linspace(0,np.pi/2,a))[:len(e)] if a<=n else 1
    return tail(e)
def tail(e,ms=6):
    k=min(len(e),N(ms/1000)); e=e.copy(); e[-k:]*=np.linspace(1,0,k) if e.ndim==1 else np.linspace(1,0,k)[:,None]; return e
def bp(n,*pts):
    """breakpoints (seconds,value)"""
    t,v=zip(*pts); return np.interp(T(n),t,v)
def sweep(n,a,b,tau=None):
    t=T(n)
    if tau: return b+(a-b)*np.exp(-t/tau)
    return a*(b/a)**(t/max(t[-1],1e-9))
def adsr(n,a,d,s,r):
    a,d,r=N(a),N(d),N(r); h=max(0,n-a-d-r)
    e=np.concatenate([np.sin(np.linspace(0,np.pi/2,max(1,a)))**1.3,s+(1-s)*np.exp(-np.linspace(0,5,max(1,d))),np.full(h,s),s*np.cos(np.linspace(0,np.pi/2,max(1,r)))**1.5])
    return np.pad(e,(0,max(0,n-len(e))))[:n]

# ---- sources
def ph(f,n,p0=0):
    f=np.broadcast_to(np.asarray(f,float),(n,)); return (np.cumsum(f)-f[0])/SR+p0
def sine(f,n,p0=0): return np.sin(2*np.pi*ph(f,n,p0))
def _blep(p,dt):
    y=np.zeros_like(p); a=p<dt; t=p[a]/dt[a]; y[a]=2*t-t*t-1
    b=p>1-dt; t=(p[b]-1)/dt[b]; y[b]=t*t+2*t+1; return y
def saw(f,n,p0=0):
    f=np.broadcast_to(np.asarray(f,float),(n,)); p=ph(f,n,p0)%1; return 2*p-1-_blep(p,f/SR)
def pulse(f,n,w=.5,p0=0):
    return (saw(f,n,p0)-saw(f,n,p0+w))*.5
def tri(f,n,p0=0): 
    p=ph(f,n,p0)%1; return 4*np.abs(p-.5)-1
def fm(f,ratio,index,n,fb=0,p0=0):
    c=ph(f,n,p0); m=np.sin(2*np.pi*c*ratio); return np.sin(2*np.pi*c+np.asarray(index)*m)
def noise(n,r,slope=0,lo=20,hi=22000):
    """slope dB/oct: 0 white, -3 pink, -6 brown. Circular, so it also loops."""
    X=np.fft.rfft(r.standard_normal(n)); f=np.fft.rfftfreq(n,1/SR); g=np.maximum(f,lo)**(slope/6.0206)
    g=g/np.sqrt(np.mean(g[(f>lo)&(f<hi)]**2)+1e-20); g*=1/(1+(lo/np.maximum(f,1e-3))**8)/(1+(f/hi)**8); y=np.fft.irfft(X*g,n); return y/np.std(y)*.3
def modal(n,parts,strike=None):
    """parts: (freq, tau, amp)."""
    t=T(n); y=np.zeros(n)
    for f,tau,a in parts:
        if f<SR*.46: y+=a*np.sin(2*np.pi*f*t)*np.exp(-t/tau)
    k=N(.0006); y[:k]*=np.linspace(0,1,k); return tail(y)
def metal(n,base,r,count=14,tau=.5,spread=1.0,bright=.75):
    ratios=np.array([1,1.483,1.94,2.41,2.76,3.37,4.09,4.77,5.40,6.21,7.13,8.03,8.93,10.1,11.3,12.9,14.2])[:count]
    ratios=ratios*(1+spread*r.uniform(-.045,.045,len(ratios)))
    return modal(n,[(base*q,tau/(q**.62)*r.uniform(.7,1.3),bright**i*r.uniform(.6,1.2)) for i,q in enumerate(ratios)])

# ---- filters
def lp(x,f,o=2): return sg.sosfilt(sg.butter(o,min(f,SR*.47),'low',fs=SR,output='sos'),x,axis=0)
def hp(x,f,o=2): return sg.sosfilt(sg.butter(o,f,'high',fs=SR,output='sos'),x,axis=0)
def band(x,a,b,o=2): return sg.sosfilt(sg.butter(o,[a,min(b,SR*.47)],'band',fs=SR,output='sos'),x,axis=0)
def peak(x,f,g,q=1):
    A=10**(g/40); w=2*np.pi*f/SR; al=np.sin(w)/(2*q); b=[1+al*A,-2*np.cos(w),1-al*A]; a=[1+al/A,-2*np.cos(w),1-al/A]
    return sg.lfilter(np.array(b)/a[0],np.array(a)/a[0],x,axis=0)
def shelf(x,f,g):
    A=10**(g/40); w=2*np.pi*f/SR; c=np.cos(w); al=np.sin(w)/np.sqrt(2); k=2*np.sqrt(A)*al
    b=[A*((A+1)+(A-1)*c+k),-2*A*((A-1)+(A+1)*c),A*((A+1)+(A-1)*c-k)]; a=[(A+1)-(A-1)*c+k,2*((A-1)-(A+1)*c),(A+1)-(A-1)*c-k]
    return sg.lfilter(np.array(b)/a[0],np.array(a)/a[0],x,axis=0)
def svf(x,cut,q=1,mode='lp'):
    """Zero-delay state variable filter with audio-rate cutoff."""
    n=len(x); g=np.tan(np.pi*np.clip(np.broadcast_to(np.asarray(cut,float),(n,)),16,SR*.45)/SR); k=1/q
    a1=(1/(1+g*(g+k))); a2=g*a1; a3=(g*a2).tolist(); a1=a1.tolist(); a2=a2.tolist(); xs=x.tolist(); s1=s2=0.; L=[0.]*n; B=[0.]*n
    for i in range(n):
        v3=xs[i]-s2; v1=a1[i]*s1+a2[i]*v3; v2=s2+a2[i]*s1+a3[i]*v3; s1=2*v1-s1; s2=2*v2-s2; L[i]=v2; B[i]=v1
    L=np.array(L); B=np.array(B)
    return L if mode=='lp' else B*k if mode=='bp' else x-k*B-L
def formant(x,fs,qs,gs): return sum(g*sg.lfilter(*sg.iirpeak(f,q,fs=SR),x,axis=0) for f,q,g in zip(fs,qs,gs))
def sat(x,d=1.5): return np.tanh(x*d)/np.tanh(d)
def fold(x,d): return np.sin(x*d)

# ---- circular (seamless) processing for loops
def cfilt(x,gain):
    X=np.fft.rfft(x,axis=0); f=np.fft.rfftfreq(len(x),1/SR); g=gain(f); return np.fft.irfft(X*(g if x.ndim==1 else g[:,None]),len(x),axis=0)
def clp(x,fc,o=2): return cfilt(x,lambda f:1/np.sqrt(1+(f/fc)**(2*o)))
def chp(x,fc,o=2): return cfilt(x,lambda f:1/np.sqrt(1+(fc/np.maximum(f,1e-6))**(2*o)))
def cshelf(x,fc,g): return cfilt(x,lambda f:(1+db(g)*(f/fc)**2)/(1+(f/fc)**2))
def cbell(x,fc,g,w=1.0): return cfilt(x,lambda f:db(g*np.exp(-(np.log2(np.maximum(f,1)/fc)/w)**2)))
def cconv(x,ir):
    n=len(x); 
    if len(ir)>n:
        k=-(-len(ir)//n); ir=np.pad(ir,((0,k*n-len(ir)),(0,0))).reshape(k,n,2).sum(0)
    X=np.fft.rfft(x if x.ndim==2 else np.stack([x,x],1),axis=0); return np.fft.irfft(X*np.fft.rfft(ir,n,axis=0),n,axis=0)
def csweep(x,cut,q=.9,win=2048):
    """STFT lowpass with a slowly moving cutoff, circular."""
    if x.ndim==2: return np.stack([csweep(x[:,i],cut,q,win) for i in range(2)],1)
    n=len(x); hop=win//4; k=-(-n//hop); w=np.hanning(win+1)[:win]; f=np.fft.rfftfreq(win,1/SR); y=np.zeros(n)
    for i in range(k):
        idx=(np.arange(win)+i*hop-win//2)%n; fc=cut[(i*hop)%n]; X=np.fft.rfft(x[idx]*w); r=f/fc
        np.add.at(y,idx,np.fft.irfft(X/np.sqrt((1-r*r)**2+(r/q)**2),win)*w/1.5)
    return y

# ---- space
_ir={}
def ir(length,damp=4500,pre=.012,seed=5,early=8,low=1.0,size=1.0):
    key=(length,damp,pre,seed,early,low,size)
    if key in _ir: return _ir[key]
    r=rng(seed); n=N(length*1.25); t=T(n); y=np.zeros((n,2))
    for lo,hi,mul in ((60,300,1.15*low),(300,1200,1.0),(1200,4000,.72),(4000,12000,.38)):
        if lo>damp*2: continue
        for c in range(2):
            y[:,c]+=band(r.standard_normal(n),lo,min(hi,20000),2)*np.exp(-6.9*t/(length*mul))*(1 if hi<=damp else min(1,damp/hi*1.6))
    y*=(1-np.exp(-t/(.012*size)))[:,None]
    for _ in range(early):
        k=N(r.uniform(.004,.045*size)); y[k,r.integers(2)]+=r.choice([-1,1])*r.uniform(.4,1)*4
    y=np.pad(y,((N(pre),0),(0,0))); y/=np.sqrt(np.sum(y**2)/2); _ir[key]=y; return y
def st(x): return x if x.ndim==2 else np.stack([x,x],1)
def verb(x,wet,length,**k):
    x=st(x); h=ir(length,**k); w=sg.fftconvolve(hp(x,170),h,axes=0); y=np.pad(x,((0,len(w)-len(x)),(0,0)))+wet*w; return y
def pan(x,p):
    a=(p+1)*np.pi/4; return np.stack([x*np.cos(a),x*np.sin(a)],1)*1.0
def put(buf,x,at,g=1,wrap=False):
    i=int(at); n=len(buf)
    if buf.ndim==2 and x.ndim==1: x=st(x)
    if wrap:
        i%=n
        while len(x):
            k=min(n-i,len(x)); buf[i:i+k]+=g*x[:k]; x=x[k:]; i=0
    else:
        k=min(n-i,len(x))
        if k>0: buf[i:i+k]+=g*x[:k]
def mix(length,*parts):
    """parts: (seconds, gain, signal)"""
    ste=any(p[2].ndim==2 for p in parts); y=np.zeros((N(length),2) if ste else N(length))
    for t,g,x in parts: put(y,x,N(t),g)
    return y

# ---- measuring
def kw(x):
    b,a=[1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585]
    y=sg.lfilter(b,a,x,axis=0); return sg.lfilter([1,-2,1],[1,-1.99004745483398,.99007225036621],y,axis=0)
def loud(x,win=.4):
    """max momentary loudness (LUFS) and gated-ish integrated loudness"""
    y=kw(st(x))**2; n=min(len(y),N(win)); p=y.sum(1); c=np.cumsum(np.concatenate([[0],p])); m=(c[n:]-c[:-n])[::max(1,n//8)]/N(win)
    L=-.691+10*np.log10(np.maximum(m,1e-12)); mx=L.max(); g=m[L>max(-70,mx-25)]; return mx,-.691+10*np.log10(g.mean()) if len(g) else -99
def tp(x): return np.max(np.abs(sg.resample_poly(st(x),4,1,axis=0)))
def trim(x,thr=-62):
    e=np.max(np.abs(st(x)),1); k=np.nonzero(e>e.max()*db(thr))[0]; x=x[:min(len(x),k[-1]+N(.01))]; return tail(x,20)
def master(x,lufs,ceil=-1.2,drive=0,cut=30):
    """high-pass, optional glue saturation, loudness target, soft peak limiting"""
    x=hp(x,cut,2) if cut else x
    x=x/np.max(np.abs(x))
    if drive: x=sat(x,drive)
    for _ in range(4):
        x=x*db(min(24,lufs-loud(x)[0])); x=limit(x,ceil)
    return x
def limit(x,ceil=-1.2,look=.003):
    c=db(ceil); p=np.max(np.abs(st(x)),1)
    if p.max()<=c: return x
    from scipy.ndimage import minimum_filter1d,gaussian_filter1d
    k=N(look); g=np.minimum(1,c/np.maximum(p,1e-9)); g=minimum_filter1d(g,2*k+1); g=gaussian_filter1d(g,k/3.2,truncate=3.1)
    y=x*(g if x.ndim==1 else g[:,None]); m=np.max(np.abs(y)); return y*(c/m) if m>c else y
def write(path,x):
    x=np.asarray(x); q=np.clip(np.round(x*32767+rng(1).uniform(-.5,.5,x.shape)*(np.abs(x)>0)),-32767,32767).astype('<i2')
    with wave.open(str(path),'wb') as w: w.setnchannels(1 if x.ndim==1 else 2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(q.tobytes())
def read(path):
    with wave.open(str(path),'rb') as w: c=w.getnchannels(); x=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768; return x.reshape(-1,2) if c==2 else x
def png(path,rgb):
    h,w,_=rgb.shape; raw=b''.join(b'\0'+rgb[i].tobytes() for i in range(h)); ck=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+ck(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ck(b'IDAT',zlib.compress(raw,6))+ck(b'IEND',b''))
def spectro(x,w=300,h=160,win=2048,floor=-80):
    """log-frequency spectrogram 40 Hz..20 kHz with a waveform strip on top"""
    m=st(x).mean(1); m=np.pad(m,(0,max(0,win*2-len(m)))); cen=np.linspace(0,len(m)-1,w).astype(int); p=np.pad(m,(win//2,win)); W=np.hanning(win); S=np.array([np.abs(np.fft.rfft(p[c:c+win]*W)) for c in cen])/(win/4)
    f=np.geomspace(40,20000,h); b=f/(SR/win); i=np.minimum(b.astype(int),win//2-1); fr=b-i; D=20*np.log10(S[:,i]*(1-fr)+S[:,i+1]*fr+1e-9); v=np.clip((D-floor)/-floor,0,1).T[::-1]
    rgb=np.stack([np.clip(v*2.2-.6,0,1),np.clip(v*1.8-.9,0,1)+.25*v,np.clip(np.sin(v*np.pi*.9)*.9,0,1)],2)
    s=np.zeros((36,w,3)); step=len(m)/w
    for c in range(w):
        a=np.max(np.abs(m[int(c*step):int((c+1)*step)+1])); k=int(a*17); s[18-k:19+k,c]=[.3,.9,.9]
    return (np.concatenate([s,rgb])*255).clip(0,255).astype(np.uint8)
