"""Adaptive score: dark, sparse, slow. 120 s = 5,760,000 samples, one length for all stems so they loop in step.
Centre is a low D rubbed by E flat and A flat; there is no chord progression and no beat grid faster than a heart.
Time is counted in seconds. The only shared pulse is 1.5 s (a resting heart); a "bar" is 6 s.
  mus_calm     presence: drones that come and go, breath, far-off single tones, silence
  mus_pulse    something with a heart: lub-dub every 3 s, sub swells
  mus_tension  unease: an endless slow rise, bowed metal, shivering clusters
  mus_combat   weight: low hits, grinding bass, closing-in surges
  mus_late     the end: faster heart, low voices, falling moans
python music.py <out folder> <stem name>"""
import sys; from dsp import *
L=120*SR; BAR=6.
D1,Eb1,Ab1,A1,D2,Eb2,F2,Ab2,A2,Bb2,D3,Eb3,F3,Ab3,A3,Bb3,D4,Eb4,F4,Ab4,A4=26,27,32,33,38,39,41,44,45,46,50,51,53,56,57,58,62,63,65,68,69
def zeros(): return np.zeros((L,2))
def lfo(c,p=0): return np.sin(2*np.pi*(np.arange(L)/L*c+p))
def q(f): return round(f*120)/120                      # whole cycles in the loop
def curve(*pts):
    """smooth circular breakpoints (seconds, value)"""
    t,v=zip(*pts); y=np.interp(np.arange(L//480)/100,t,v,period=120); k=np.hanning(301); k/=k.sum()
    y=np.convolve(np.concatenate([y[-150:],y,y[:150]]),k,'valid'); return np.interp(np.arange(L)/480,np.arange(len(y)+1),np.append(y,y[0]))
def drone(r,notes,harm=5,roll=1.3,beat=.10,move=.8):
    """additive, each partial breathing on its own slow cycle, left and right slightly apart"""
    y=zeros()
    for m,a in notes:
        for h in range(1,harm+1):
            for c in (0,1):
                f=q(float(hz(m))*h+(c-.5)*beat*h**.5); e=1+move*np.sin(2*np.pi*(np.arange(L)/L*int(r.integers(1,6))+r.uniform()))
                y[:,c]+=a/h**roll*e*np.sin(2*np.pi*f*np.arange(L)/SR+r.uniform(0,6.3))
    return y*.2
def swell(y,r,notes,t,dur,g,cut=480,rise=.55,cents=16):
    """detuned pad that grows out of nothing and leaves again"""
    n=N(dur); u=np.linspace(0,1,n); e=np.interp(u,[0,rise,1],[0,1,0]); e=e*e*(3-2*e); x=np.zeros((n,2))
    for m in notes:
        for k in range(4):
            d=(k-1.5)/1.5*cents*(1+.4*np.sin(2*np.pi*r.uniform(.04,.11)*T(n)+r.uniform(0,6))); x+=pan(saw(hz(m)*2**(d/1200),n,r.uniform()),(-1)**k*.3*(k+1)*.7)
    x=.5*lp(x,cut)+.5*lp(x,cut*.5); put(y,x*e[:,None]/len(notes)**.6*.3,N(t),g,True)
def breath(r,times,a,b,g=1.):
    """a long inhale and a longer exhale of filtered air"""
    y=zeros()
    for t,dur in times:
        n=N(dur); u=np.linspace(0,1,n); e=np.interp(u,[0,.38,.46,1],[0,1,.75,0])**1.7; x=np.stack([band(noise(n,r,-3),a,b),band(noise(n,r,-3),a*.9,b*1.1)],1); c=np.interp(u,[0,.4,1],[.35,1,.25])
        x=c[:,None]*x+(1-c)[:,None]*lp(x,a*1.6); put(y,x*e[:,None],N(t),g,True)
    return y
def dust(r,g):
    """thin high air that comes and goes, so the dark has an edge to it"""
    e=np.clip(.35+.5*lfo(3,r.uniform())+.35*lfo(7,r.uniform())+.25*lfo(17,r.uniform()),0,None)**1.5; x=np.stack([clp(chp(noise(L,r,-3),1500),5200) for _ in (0,1)],1); return g*x*e[:,None]
def far(r,m,dur=7.,fall=.25,att=.35):
    """a single tone from a long way off, sagging in pitch"""
    n=N(dur); f=hz(m)*2**(-fall/12*np.linspace(0,1,n)**1.5); e=np.minimum(1,T(n)/att)**2*np.exp(-T(n)/(dur*.26)); return tail((sine(f,n)+.35*sine(f*1.004,n,.3)+.13*sine(f*2.41,n)*np.exp(-T(n)/.8)+.10*sine(f*.5,n))*e,200)
def iron(r,base,dur=6.,cut=2200):
    """struck hull plate heard through walls"""
    n=N(dur); return lp(metal(n,base,r,13,dur*.34,1.6,.70),cut)*np.minimum(1,T(n)/.06)
def bow(r,m,dur,cut=900):
    """bowed metal: rough, unsteady inharmonic partials"""
    n=N(dur); u=np.linspace(0,1,n); x=np.zeros(n); rough=1+.5*lp(r.standard_normal(n),7)/.02*.35
    for k,h in enumerate((1,1.483,2.09,2.76,3.52)): x+=.62**k*sine(hz(m)*h*(1+.004*np.sin(2*np.pi*r.uniform(.2,.6)*T(n))),n,r.uniform())
    return lp(x*np.clip(rough,.2,2),cut)*np.sin(np.pi*u**.8)**2
def lub(deep=1.):
    n=N(.7); return lp(sine(sweep(n,92,44,.06),n)*dec(n,.16,.012)+.85*sine(sweep(n,190,104,.05),n)*dec(n,.12,.010)+.42*sine(sweep(n,330,215,.04),n)*dec(n,.07,.008),900)*deep
def heart(y,r,times,g):
    for t,v in times: put(y,lub(),N(t+r.uniform(0,.012)),g*v,True); put(y,lub(.68)*1.,N(t+.33),g*v,True)
def boom(r,f=36,tau=1.0,cut=360,dur=4.5):
    n=N(dur); return lp(sat(sine(sweep(n,f*2.5,f,.13),n)*dec(n,tau,.008)+.35*sine(sweep(n,f*4.4,f*2,.10),n)*dec(n,tau*.4,.006)+.5*lp(noise(n,r,-3),cut)*dec(n,tau*.4,.010),1.8),cut*2.2)
def drumlow(r,f): n=N(1.6); return lp(sat(sine(sweep(n,f*1.6,f,.05),n)*dec(n,.30,.005)+.4*sine(f*1.593,n)*dec(n,.15,.004)+.4*band(noise(n,r),120,800)*dec(n,.05,.004),1.6),900)
def voices(y,r,notes,t,dur,g):
    """low wordless choir, closed vowel, no vibrato to speak of"""
    n=N(dur); u=np.linspace(0,1,n); vow=r.uniform(230,430); e=np.sin(np.pi*u**.75)**2; x=np.zeros((n,2))
    for m in notes:
        for k in range(4):
            f=hz(m)*2**((r.uniform(-14,14)+5*np.sin(2*np.pi*r.uniform(.1,.3)*T(n)+r.uniform(0,6)))/1200); s=saw(f,n,r.uniform())+.25*noise(n,r,-3); x+=pan(formant(s,(vow,vow*2.1,2300),(2.2,4,6),(1,.42,.06))+.12*lp(s,260),r.uniform(-.8,.8))
    put(y,x*e[:,None]/len(notes)**.6,N(t),g,True)
def climb(r,notes,span=4,octave=60.,centre=165.,width=1.05,g=.1):
    """endless rise: every voice climbs an octave a minute, fading in below hearing and out above"""
    y=zeros(); n=N(span*octave); u=np.linspace(0,1,n,endpoint=False); f=centre*2**((u-.5)*span); e=np.exp(-(np.log2(f/centre)/width)**2)*np.sin(np.pi*u)**.5
    for i,off in enumerate(notes):
        for d,p in ((-7,-.6),(6,.6)): x=sine(f*2**(d/1200),n,r.uniform())+.30*sine(f*2*2**(-d/1200),n,r.uniform())+.10*sine(f*3,n); put(y,pan(x*e,p),N(off),g,True)
    return y
def room(y,wet,length,damp=2600,pre=.05,hpf=110,seed=5): return y+wet*cconv(chp(y,hpf),ir(length,damp=damp,pre=pre,seed=seed,early=4,size=1.6))

def calm():
    r=rng('dread calm'); d=drone(r,[(D1,.55),(D2,1),(A2,.45)],6,1.0)*curve((0,.35),(14,1),(30,.75),(43,.12),(55,.9),(72,1),(86,.2),(100,.7),(114,.35))[:,None]
    s=zeros(); swell(s,r,(D2,A2,F3),6,26,.8,360); swell(s,r,(D2,Ab2,D3),50,28,.9,420); swell(s,r,(Bb2,F3),88,22,.6,380)
    b=breath(r,[(2,9),(24,10),(47,9),(66,11),(91,10),(108,9)],240,1300,.60)
    f=zeros()
    for t,m,g,p in ((11.5,A4,.8,-.6),(33,Eb4,1,.5),(38.6,D4,.7,.2),(63,Ab4,.7,.7),(81,D4,1,-.4),(97.5,F4,.6,.3),(103,Eb4,.8,-.7)): put(f,pan(far(r,m),p),N(t),.10*g,True)
    for t,b0,g,p in ((19,118,.8,.6),(44,93,1,-.5),(76,141,.6,.8),(112,104,.8,-.7)): put(f,pan(iron(r,b0),p),N(t),.10*g,True)
    return d+room(s,.5,6)+room(b,.3,5)+.45*f+room(f,1.1,9,2800)+dust(r,0.056)
def pulse_():
    r=rng('dread pulse'); h=zeros()
    shape=lambda t:float(np.interp(t%60,[0,20,42,54,59],[.45,.75,1,.8,.4]))
    heart(h,r,[(3*i,shape(3*i)) for i in range(40) if i not in (9,19,29,38,39)],.75)
    s=drone(r,[(D1,1),(Eb1,.25),(D2,.35)],7,.95,.16)*(.12+.88*np.clip(lfo(10,-.25),0,1)**2)[:,None]
    b=breath(r,[(6*i+1.2,4.8) for i in (1,3,4,6,8,11,13,14,16,18)],180,800,.34); k=zeros()
    for t,b0,p in ((27,82,.6),(57,74,-.6),(87,88,.4),(114,70,-.3)): put(k,pan(iron(r,b0,7,1300),p),N(t),.10,True)
    return h+.16*cconv(chp(h,60),ir(2.6,damp=900,pre=.03,early=3))+.55*s+room(b,.3,4)+room(k,.9,8,2000)+dust(r,0.028)
def tension():
    r=rng('dread tension'); y=climb(r,(0,60,30.),g=.13)+.6*climb(r,(4,64),g=.10)
    y*=curve((0,.55),(25,.8),(52,1.05),(60,.6),(85,.85),(112,1.1),(119,.6))[:,None]
    c=zeros(); swell(c,r,(D3,Eb3,A3),4,30,.75,700,.8,24); swell(c,r,(Ab2,A2,Eb3),38,24,.8,620,.8,24); swell(c,r,(D3,Eb3,Ab3),64,28,.85,760,.8,26); swell(c,r,(Bb2,A3,Bb3),95,23,.7,720,.8,28)
    c*=(1+.22*lfo(960))[:,None]*(1+.18*lfo(660,.3))[:,None]                      # an 8 Hz shiver that drifts against a slower one
    m=zeros()
    for t,n,d,p in ((13,D3,9,.6),(31,Ab2,10,-.6),(55,Eb3,9,.3),(74,A2,11,-.7),(92,D3,8,.7),(107,Eb3,10,-.2)): put(m,pan(bow(r,n,d),p),N(t),.075,True)
    b=breath(r,[(20,8),(46,9),(80,8),(104,10)],260,1100,.32); k=zeros()
    for i,v in enumerate((1,0,.6,0,.9,0,.5,.7,1,0,.6,0,.9,0,.7,.8,1,.5,.8,0)): 
        if v: put(k,boom(r,34,.8,220),N(6*i+(0 if i%2==0 else 1.5)),.20*v,True)
    return y+room(c,.55,6)+room(m,.8,7)+room(b,.35,5)+room(k,.3,5,900)+dust(r,0.064)
def combat():
    r=rng('dread combat'); g=zeros(); n=N(7.5)
    for i in range(20):                                                       # grinding bass that leans into every other bar line
        m=[D1,D1,Eb1,D1,Ab1-0,D1,D1,Eb1,D1,A1][i%10]+12; x=sum(saw(hz(m)*2**(c/1200),n,r.uniform()) for c in (-13,-4,5,14))+.8*saw(hz(m-12),n); t=T(n); e=np.interp(t,[0,.4,4.2,5.8,7.5],[0,.75,.6,1 if i%2 else .7,0]); f=np.interp(t,[0,3,5.7,7.5],[150,190,520 if i%2 else 300,110]); x=svf(sat(x*.35,1.8),f,1.1)*e; put(g,pan(x,.0),N(6*i),.42,True)
    g=.8*g+.2*np.roll(g,N(.017),0)[:,::-1]; d=zeros()
    pats=([(0,1,0),(3.0,.55,1),(4.5,.7,2)],[(0,.85,0),(2.25,.5,1),(5.25,.6,1)],[(0,1,0),(3.0,.6,2),(3.75,.45,1),(5.25,.65,1)],[(0,.8,0),(4.5,.85,0),(5.25,.55,2)])
    for i in range(20):
        for t,v,k in pats[[0,1,0,2,0,1,3,2,0,3][i%10]]: x=boom(r,38,.75,420) if k==0 else drumlow(r,[62,54][k-1]*r.uniform(.98,1.02)); put(d,pan(x,0 if k==0 else (-.3,.3)[k-1]),N(6*i+t),(.62 if k==0 else .50)*v,True)
    c=zeros()
    for t,ns in ((3,(D3,Eb3,Ab3)),(21,(A2,Eb3,Bb3)),(39,(D3,Ab3,A3)),(57,(Eb3,F3,A3)),(75,(D3,Eb3,Ab3)),(93,(Bb2,A3,Eb3)),(108,(D3,Ab3,Bb3))): swell(c,r,ns,t,15,.8,900,.92,22)
    k=zeros()
    for t,b0,p in ((4.5,150,.6),(16.5,190,-.7),(34.5,128,.5),(51,170,-.5),(64.5,150,.7),(82.5,205,-.6),(99,136,.4),(112.5,176,-.4)): put(k,pan(iron(r,b0,4,1700),p),N(t),.17,True)
    return g+room(d,.30,3.2,1600,.03,70)+room(c,.5,5)+room(k,.8,6)+dust(r,0.072)
def late():
    r=rng('dread late'); h=zeros(); heart(h,r,[(1.5*i,(1,.62)[i%2]*float(np.interp(i%40,[0,30,39],[.75,1,.7]))) for i in range(80) if i%40 not in (38,)],.50)
    v=zeros()
    for i,ns in enumerate(((D2,A2,Eb3),(D2,Ab2,D3),(Eb2,Bb2,D3),(D2,A2,Ab3-12),(D2,F2,Eb3),(Eb2,A2,Eb3),(D2,Ab2,F3),(D2,A2,Eb3),(Bb2-12,F2,A2),(D2,Eb3,Ab2))): voices(v,r,ns,12*i,17,.55)
    m=zeros(); n=N(7.)
    for t,a,b,p in ((9,A3,F3,.5),(33,Bb3,Eb3,-.5),(57,A3,D3,.3),(81,F4,Bb3,-.4),(105,Eb4,A3,.4)):  # moans that fall away
        u=np.linspace(0,1,n); f=hz(a+(b-a)*u**1.8); x=svf(saw(f,n)+saw(f*1.007,n),900-450*u,2.2)*np.sin(np.pi*u**.6)**1.5; put(m,pan(x,p),N(t),.075,True)
    hi=zeros(); swell(hi,r,(D4,Eb4),26,34,.30,1000,.85,26); swell(hi,r,(A3,Bb3,Eb4),84,34,.32,1000,.85,28); hi*=(1+.3*lfo(840))[:,None]; k=zeros()
    for i in range(10): put(k,boom(r,31,1.3,260,6),N(12*i+(0 if i%3 else 1.5)),.55,True)
    return h+dust(r,0.072)+room(v,.6,6)+room(m,1.0,7)+room(hi,.6,6)+room(k,.35,6,900)
def title():
    r=rng('dread title'); d=drone(r,[(D1,.6),(D2,1),(A2,.35)],5,1.35)*curve((0,.35),(20,.8),(40,.6),(62,1),(90,1),(108,.55),(118,.35))[:,None]
    s=zeros(); swell(s,r,(D2,A2,F3),10,30,.9,420); swell(s,r,(D2,Ab2,D3,Eb3),44,32,1,560); swell(s,r,(Bb2,D3,A3),76,30,.9,640)
    v=zeros(); voices(v,r,(D2,A2),40,24,.30); voices(v,r,(D2,Ab2,Eb3),66,26,.40)
    f=zeros()
    for t,m,g,p in ((5,D4,1,-.5),(9.5,Eb4,.8,.4),(27,A4,.8,.6),(37,Ab4,.7,-.6),(58,D4,1,.2),(62.5,F4,.8,-.4),(67,Eb4,.9,.5),(89,Ab4,.6,-.7),(96,D4,.9,.3),(111,Eb4,.6,-.3)): put(f,pan(far(r,m,8),p),N(t),.13*g,True)
    for t,b0,p in ((17,104,.7),(50,90,-.6),(84,126,.6),(103,82,-.5)): put(f,pan(iron(r,b0),p),N(t),.13,True)
    h=zeros(); heart(h,r,[(3*i,float(np.interp(i,[14,28,33],[.3,1,.3]))) for i in range(14,34)],.34); k=zeros(); put(k,boom(r,34,1.4,260,6),0,.4,True); put(k,boom(r,34,1.4,260,6),N(72),.5,True)
    b=breath(r,[(1,10),(22,10),(53,11),(79,10),(99,11)],240,1300,.55)
    return d+room(s,.5,6)+room(v,.6,7)+.4*f+room(f,1.1,9,2300)+h+room(k,.35,6,900)+room(b,.3,5)+dust(r,0.072)
# target loudness (LUFS, louder three-second windows)
STEMS=dict(mus_calm=(calm,-28),mus_pulse=(pulse_,-29),mus_tension=(tension,-27.5),mus_combat=(combat,-24.5),mus_late=(late,-25.5),mus_title=(title,-25))
if __name__=='__main__':
    out,name=sys.argv[1],sys.argv[2]; f,target=STEMS[name]; y=f(); assert y.shape==(L,2)
    y=chp(y-y.mean(0),29,3); y=cbell(y,45,-3,.6); y=cshelf(y,3500,-3)
    for _ in range(3):
        y*=db(target-loud(np.concatenate([y,y[:3*SR]]),3)[1]); y=limit(np.concatenate([y[-SR:],y,y[:SR]]),-6)[SR:-SR]
    write(f'{out}/{name}.wav',y); print(name,'peak %.2f dB'%(20*np.log10(np.abs(y).max())),'lufs %.1f/%.1f'%loud(y,3),flush=True)
