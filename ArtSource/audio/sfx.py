"""All sound effects. Each maker takes (r, v): random stream and variation index; returns mono or stereo."""
import sys; from dsp import *
FX={}
def fx(name,count=1,lufs=-18,mono=True,ceil=-1.5,room=None,loop=False,cut=30,cat='sfx'):
    def w(f): FX[name]=dict(f=f,n=count,lufs=lufs,mono=mono,ceil=ceil,room=room,loop=loop,cut=cut); return f
    return w
def click(r,f=3000,n=.05): k=N(n); return band(noise(k,r),f*.5,f*2)*dec(k,.004,.0003)+.4*sine(sweep(k,f,f*.6),k)*dec(k,.005,.0003)
def thump(a,b,tau,dur=None,drive=1.6,p=.04): n=N(dur or tau*5); return sat(sine(sweep(n,a,b,p),n)*dec(n,tau,.0012),drive)
def burst(r,a,b,tau,dur=None,slope=0,att=.001): n=N(dur or tau*6); return band(noise(n,r,slope),a,b)*dec(n,tau,att)*2
def whoosh(r,dur,f0,f1,f2,q=1.6,peak_=.45):
    n=N(dur); t=np.linspace(0,1,n); e=np.interp(t,[0,peak_,1],[0,1,0])**2; c=np.interp(t,[0,peak_,1],np.log([f0,f1,f2])); return svf(noise(n,r,-1.5),np.exp(c),q,'bp')*e*4
def chime(ms,step,dur,r,ratio=2.0,idx=1.4,tau=.35,bright=.5):
    y=np.zeros((N(dur+step*len(ms)),2)); n=N(dur)
    for i,m in enumerate(ms):
        f=float(hz(m)); x=fm(f,ratio,idx*dec(n,.09),n)*dec(n,tau,.002)+bright*.4*sine(f*2.001,n)*dec(n,tau*.5)+.12*sine(f*4.02,n)*dec(n,.05); put(y,pan(x,(-.35 if i%2 else .35)*r.uniform(.5,1)),N(i*step),.8)
    return y
def knell(ms,step,dur,r,tau=.35,bright=.35,cut=2600):
    """the dark answer to chime: the same gesture an octave or so lower, hollow and slightly out of tune, with a soft edge"""
    y=np.zeros((N(dur+step*len(ms)),2)); n=N(dur)
    for i,m in enumerate(ms):
        f=float(hz(m)); x=sine(f,n)*dec(n,tau,.006)+.55*sine(f*1.006,n)*dec(n,tau*.8,.006)+bright*fm(f*1.483,1.41,1.1*dec(n,.08),n)*dec(n,tau*.45,.004)+.22*sine(f*2.76,n)*dec(n,.07,.003)+.3*sine(f*.5,n)*dec(n,tau*.7,.01)
        put(y,pan(lp(x,cut),(-.35 if i%2 else .35)*r.uniform(.5,1)),N(i*step),.8)
    return y
def crackle(r,dur,rate,a=1500,b=9000,tau=.006):
    y=np.zeros(N(dur)+N(.1))
    for _ in range(int(dur*rate)): put(y,burst(r,a*r.uniform(.7,1.4),b,tau*r.uniform(.4,1.8),.05),N(r.uniform(0,dur)),r.uniform(.15,1)**2)
    return y
def debris(r,dur,count,base=600,tau=.12):
    y=np.zeros(N(dur+.6))
    for _ in range(count):
        t=dur*r.uniform(0,1)**1.7; put(y,metal(N(.5),base*r.uniform(.6,3),r,8,tau*r.uniform(.4,1.4)),N(t),r.uniform(.1,.6)*(1-t/dur*.7)*.5); put(y,burst(r,300,5000,.012,.08),N(t),r.uniform(.1,.6))
    return y
# ------------------------------------------------------------------ interface
P=[1,1.06,.945,1.12]
@fx('ui_hover',3,-34,False,-12,cut=200)
def _(r,v): n=N(.07); return pan(sine(sweep(n,1850*P[v],2150*P[v]),n)*dec(n,.012,.003)+.25*burst(r,4000,11000,.004,.07),r.uniform(-.1,.1))
@fx('ui_click',3,-25,False,-5,(.10,.35),cut=90)
def _(r,v): n=N(.12); return mix(.16,(0,.7,click(r,2700*P[v])),(.004,.7,sine(sweep(n,980*P[v],620*P[v],.02),n)*dec(n,.022)),(0,.5,thump(260,130,.018)),(.028,.25,click(r,4600*P[v],.03)))
@fx('ui_error',2,-23,False,-5,(.12,.4),cut=90)
def _(r,v):
    y=np.zeros(N(.36))
    for i,f in enumerate((233,196) if v==0 else (220,185)): n=N(.17); put(y,svf(pulse(f,n,.4)+.8*pulse(f*1.059,n,.3),1500*np.exp(-T(n)/.12)+400,1.2)*adsr(n,.004,.05,.6,.05),N(.11*i),.6)
    return y+.3*np.pad(click(r,1800),(0,len(y)-N(.05)))
@fx('ui_open',1,-25,False,-5,(.2,.7),cut=90)
def _(r,v): return mix(.55,(0,.35,whoosh(r,.30,500,3800,2500,2)),(.02,.5,knell([62,65],.055,.35,r,.11)),(0,.4,thump(140,90,.03)))
@fx('ui_close',1,-26,False,-5,(.2,.6),cut=90)
def _(r,v): return mix(.5,(0,.35,whoosh(r,.26,3000,1500,400,2,.3)),(0,.45,knell([65,62],.05,.3,r,.09)),(.08,.4,thump(170,85,.03)))
@fx('ui_toggle',2,-26,False,-5,(.1,.3),cut=90)
def _(r,v): return mix(.2,(0,.7,click(r,2000)),(.045,.6,click(r,3300)),(.045,.5,sine(1320*P[v],N(.09))*dec(N(.09),.02)))
@fx('ui_mode',1,-25,False,-5,(.18,.6),cut=90)
def _(r,v): return mix(.5,(0,.6,knell([62,65,68],.04,.3,r,.08)),(0,.3,whoosh(r,.2,800,5000,6000,3)))
@fx('ui_ping',1,-21,False,-4,(.35,1.6),cut=90)
def _(r,v): return chime([86,86],.16,.8,r,1.5,1.2,.22)
@fx('ui_learn',1,-19,False,-3,(.35,2.2),cut=50)
def _(r,v): return mix(2.0,(0,.5,knell([50,57,62,63,69],.08,1.3,r,.40)),(0,.4,whoosh(r,.6,200,1800,2600,2,.75)),(.42,.7,thump(150,55,.16)),(.42,.18,burst(r,800,5000,.14)))
@fx('menu_page',2,-27,False,-6,(.25,1.1),cut=70)
def _(r,v): return mix(.8,(0,.4,whoosh(r,.42,260*P[v],1700,500,1.8,.35)),(.10,.45,thump(120*P[v],58,.06)),(.12,.22,lp(metal(N(.5),190*P[v],r,9,.12),2400)),(.12,.25,knell([50,57],.05,.4,r,.12)))
@fx('menu_go',1,-18,False,-2,(.5,3.4),cut=26)
def _(r,v): return mix(3.6,(0,.35,whoosh(r,1.0,120,900,2600,1.7,.92)),(0,.7,thump(170,60,.08)),(.92,1.1,thump(120,29,.6)),(.92,.4,metal(N(2.2),74,r,15,.7)),(.92,.35,burst(r,180,2400,.12)),(.95,.45,knell([38,45,50,57],.07,1.6,r,.6)))
# ------------------------------------------------------------------ non-verbal unit voices
def probe_v(r,notes,d=.075,gap=.062,glide=1.12,idx=1.8):
    y=np.zeros(N(gap*len(notes)+d+.12))
    for i,m in enumerate(notes):
        n=N(d+(.05 if i==len(notes)-1 else 0)); f=sweep(n,hz(m)*glide,hz(m),.018)*(1+.012*np.sin(2*np.pi*34*T(n))); x=fm(f,1.004,idx*dec(n,.05),n)+.35*fm(f*2,.5,1.2,n); x=x*adsr(n,.004,.04,.65,.03); x=.75*x+.5*formant(x,(1150+250*r.uniform(-1,1),2700),(5,6),(1,.7)); put(y,x,N(i*gap),r.uniform(.8,1))
    put(y,click(r,5200),0,.18); return y
def hunter_v(r,notes,d=.15,gap=.13,grit=2.4):
    y=np.zeros(N(gap*len(notes)+d+.25))
    for i,m in enumerate(notes):
        n=N(d+(.12 if i==len(notes)-1 else 0)); f=sweep(n,hz(m)*.86,hz(m),.03)*(1+.02*np.sin(2*np.pi*27*T(n))); x=saw(f,n)+.8*saw(f*.5,n)+.5*pulse(f*1.498,n,.3)+.3*noise(n,r,-3); e=adsr(n,.012,.06,.7,.08); x=formant(x*(1+.45*np.sin(2*np.pi*f.mean()*.25*T(n))),(330+80*r.uniform(-1,1),880+160*r.uniform(-1,1),2250),(5,7,8),(1.2,1,.5))+.22*lp(x,500); put(y,sat(x*e,grit),N(i*gap),r.uniform(.85,1))
    put(y,thump(130,55,.05),0,.6); put(y,metal(N(.3),510*r.uniform(.9,1.1),r,8,.07),0,.12); return y
@fx('select_probe',3,-23,False,-5,(.14,.5),cut=120)
def _(r,v): return probe_v(r,[[81,86],[83,81],[79,86]][v],idx=1.2)
@fx('ack_probe',4,-22,False,-5,(.14,.5),cut=120)
def _(r,v): return probe_v(r,[[81,86,88],[86,83,86],[79,81,86],[88,86,91]][v])
@fx('ack_probe_attack',3,-21,False,-4,(.14,.5),cut=120)
def _(r,v): return probe_v(r,[[86,89,86,93],[84,89,93],[89,86,89,91]][v],.06,.05,1.25,2.8)
@fx('select_hunter',3,-22,False,-5,(.2,.8),cut=50)
def _(r,v): return hunter_v(r,[[45],[43],[41]][v],.24,.16)
@fx('ack_hunter',4,-21,False,-4,(.2,.8),cut=50)
def _(r,v): return hunter_v(r,[[43,50],[45,41],[41,46],[50,45]][v])
@fx('ack_hunter_attack',3,-19.5,False,-3,(.22,.9),cut=50)
def _(r,v): return hunter_v(r,[[38,45,50],[41,48],[43,46,51]][v],.13,.10,4)
# ------------------------------------------------------------------ construction
@fx('build_place',3,-19,ceil=-2,room=(.16,.7))
def _(r,v): return mix(.9,(0,.9,thump(170*P[v],58,.09)),(0,.55,burst(r,250,3500,.04)),(.006,.38,metal(N(.7),340*P[v],r,12,.14)),(.05,.4,svf(saw(sweep(N(.35),110,440*P[v]),N(.35)),2400,2)*dec(N(.35),.10,.02)),(.10,.35,debris(r,.25,5,900,.05)))
@fx('build_done',3,-18,ceil=-2,room=(.24,1.4))
def _(r,v): return mix(1.5,(0,.6,thump(150,62,.09)),(0,.35,metal(N(.9),420*P[v],r,12,.2)),(.05,.50,knell([[50,57,62],[50,56,62],[45,57,62]][v],.075,.8,r,.22).mean(1)),(.02,.2,burst(r,900,5000,.09,.5,att=.03)),(.20,.3,thump(95,60,.12)))
@fx('build_cancel',1,-20,ceil=-3,room=(.18,.7))
def _(r,v): n=N(.4); return mix(.7,(0,.5,svf(saw(sweep(n,420,90),n),1500,2)*dec(n,.13)),(.02,.4,burst(r,500,4000,.06)),(.2,.6,thump(110,50,.07)))
@fx('upgrade_start',2,-20,ceil=-3,room=(.2,.9))
def _(r,v): n=N(.7); t=T(n); return mix(1,(0,.5,svf(saw(sweep(n,110*P[v],330*P[v]),n)+saw(sweep(n,110.7*P[v],332*P[v]),n),400+2600*t/.7,2)*np.interp(t,[0,.5,.7],[.1,1,0])),(0,.4,click(r,1700)),(.08,.35,metal(N(.3),700*P[v],r,8,.05)),(.16,.35,metal(N(.3),780*P[v],r,8,.05)),(.24,.35,metal(N(.3),860*P[v],r,8,.05)))
@fx('upgrade_done',3,-17,ceil=-2,room=(.3,1.9))
def _(r,v): return mix(2,(0,.8,thump(190,52,.13)),(0,.4,burst(r,700,6000,.09)),(.0,.4,whoosh(r,.5,300,2600,900,2,.2)),(.03,.6,knell([[38,50,57,62,69],[38,50,56,62,68],[38,45,57,62,65]][v],.055,1.2,r,.36).mean(1)),(.02,.25,metal(N(1),560*P[v],r,13,.25)))
@fx('salvage_start',1,-19,ceil=-3,room=(.25,1.2))
def _(r,v): n=N(1); return mix(1.3,(0,.55,svf(pulse(sweep(n,520,95,.35),n,.35),1800,2)*np.interp(T(n),[0,.02,.7,1],[0,1,.6,0])),(0,.5,thump(120,48,.15)),(.1,.35,debris(r,.6,8,500,.08)))
@fx('salvage_tick',2,-23,ceil=-5,room=(.15,.5))
def _(r,v): return mix(.3,(0,.6,metal(N(.25),900*P[v],r,9,.05)),(0,.5,click(r,2100)),(0,.4,thump(160,90,.03)))
@fx('salvage_done',2,-17,ceil=-2,room=(.25,1.6))
def _(r,v): return mix(1.9,(0,.55,whoosh(r,.7,3500,900,120,1.3,.15)),(0,.6,debris(r,.8,16,420,.12)),(.05,.8,thump(130,40,.16)),(.35,.4,knell([69,65,62,57],.06,.6,r,.18).mean(1)))
def explode(r,size,met):
    n=N(1.2+size); b=svf(noise(n,r,-2),4200*np.exp(-T(n)/(.10*size+.05))+170,.8)*dec(n,.22*size+.1,.002)*2.6
    return mix(1.6+size*1.4,(0,.9,burst(r,900,12000,.02)),(0,1.1,sat(b,2.2)),(0,1.1,thump(140,34 if size>1 else 46,.16*size+.06,p=.06)),(.02,.42,metal(N(1.5),met,r,15,.35*size)),(.09,.5,debris(r,.9*size,int(16*size),met*1.7,.12)),(.05,.3,crackle(r,.7*size,45)),(.07*size,.55,burst(r,60,600,.18*size)))
@fx('destroy_small',4,-15,ceil=-1.2,room=(.2,1.4))
def _(r,v): return explode(r,.75,410*P[v])
@fx('destroy_big',3,-13,ceil=-1.2,room=(.28,2.4))
def _(r,v): return explode(r,1.5,235*P[v])
@fx('repair',3,-24,ceil=-6,room=(.1,.5),cut=200)
def _(r,v): n=N(.4); return mix(.5,(0,.7,crackle(r,.28,110,2500,12000,.003)),(0,.3,band(saw(118*P[v],n)*noise(n,r)*3,900,7000)*np.interp(T(n),[0,.03,.3,.4],[0,1,.7,0])))
# ------------------------------------------------------------------ weapons
def shot(r,f0,f1,tau,body,drive,air,low,idx=3,dur=None,ring=0):
    n=N(dur or tau*7); e=dec(n,tau,.0008); c=sweep(n,f0,f1,tau*.45); x=fm(c,1.51,idx*dec(n,tau*.6),n)*e+.6*svf(saw(c*.5,n)+saw(c*.503,n),4500*np.exp(-T(n)/tau)+300,2)*e
    y=mix(n/SR+.05,(0,.8,sat(x,drive)),(0,air,burst(r,2200,15000,tau*.16)),(0,body,burst(r,250,2600,tau*.45)),(0,low,thump(f1*2.2,max(34,f1*.55),tau*.8)))
    if ring: put(y,metal(n,ring,r,9,tau),0,.22)
    return y
@fx('turret_1',4,-21,ceil=-4,room=(.12,.6),cut=60)
def _(r,v): return shot(r,2100*P[v],260*P[v],.045,.35,1.8,.5,.35)
@fx('turret_2',4,-19,ceil=-3,room=(.14,.8),cut=45)
def _(r,v): return shot(r,1700*P[v],150*P[v],.075,.55,2.4,.6,.7,4)+0
@fx('turret_3',4,-17,ceil=-2,room=(.18,1.1),cut=35)
def _(r,v): y=shot(r,1250*P[v],95*P[v],.12,.8,3,.75,1.0,5,ring=620*P[v]); put(y,burst(r,500,5000,.03),N(.05),.45); return y
@fx('turret_4',4,-15.5,ceil=-1.5,room=(.24,1.7),cut=28)
def _(r,v): y=mix(1.7,(0,1,shot(r,2600*P[v],62*P[v],.2,1,4,.9,1.3,7,ring=310*P[v])),(.03,.5,crackle(r,.5,70,1800,11000,.004)),(.02,.5,lp(burst(r,50,700,.25),500))); return y
@fx('turret_final',4,-19,ceil=-3,room=(.10,.6),cut=45)
def _(r,v): return shot(r,3000*P[v],190*P[v],.040,.7,3.6,.8,.9,8,.26)
@fx('merc_1',4,-22,ceil=-4,room=(.1,.5),cut=70)
def _(r,v): return mix(.4,(0,.9,burst(r,700,9000,.012)),(0,.42,thump(320*P[v],90,.03)),(.002,.3,metal(N(.15),1500*P[v],r,6,.02)),(.01,.4,burst(r,300,2500,.05)))
@fx('merc_2',4,-20,ceil=-3,room=(.14,.8),cut=50)
def _(r,v): return mix(.6,(0,.9,burst(r,500,8000,.02)),(0,1,thump(260*P[v],62,.06)),(.004,.3,metal(N(.3),840*P[v],r,8,.05)),(.01,.6,burst(r,150,1800,.09)))
@fx('merc_3',4,-17.5,ceil=-2,room=(.2,1.3),cut=35)
def _(r,v): return mix(1.1,(0,.9,burst(r,400,10000,.03)),(0,1.2,thump(210*P[v],44,.12)),(.0,.4,shot(r,900,120,.09,.3,3,.3,.5)),(.02,.7,burst(r,90,1200,.16)))
@fx('swing',4,-17,ceil=-2,room=(.16,.9),cut=60)
def _(r,v):
    n=N(.5); t=T(n); f=150*P[v]*(1+.35*np.exp(-((t-.12)/.05)**2)); hum=svf(saw(f,n)+saw(f*1.007,n)+.5*pulse(f*2.02,n,.3),600+3800*np.exp(-((t-.12)/.06)**2),2.2)*np.exp(-((t-.13)/.075)**2)*1.1
    return mix(.6,(0,1.2,whoosh(r,.30,500,3600*P[v],700,1.5,.42)),(0,.9,sat(hum,2.2)),(.1,.35,metal(N(.4),1900*P[v],r,8,.07)),(.12,.3,crackle(r,.12,120,3000,12000,.003)))[N(.065):]*bp(N(.6)-N(.065),(0,0),(.012,1))
@fx('step_hunter',4,-22,ceil=-4,room=(.20,1.3),cut=28)
def _(r,v): return mix(.6,(0,1.1,thump(104*P[v],35,.085)),(0,.6,burst(r,160,1500,.034)),(.012,.40,metal(N(.45),270*P[v],r,10,.09)),(.055,.14,burst(r,900,3600,.018)),(.07,.45,thump(80,40,.045)))
# ------------------------------------------------------------------ impacts
@fx('hit_metal',4,-17,ceil=-1.8,room=(.18,1.0),cut=40)
def _(r,v): return mix(1.1,(0,.95,burst(r,700,11000,.012)),(0,.9,thump(210*P[v],66,.055)),(.001,.62,metal(N(1),355*P[v],r,15,.24)),(.004,.4,metal(N(.6),1270*P[v],r,10,.08)),(.02,.4,debris(r,.25,6,1600,.04)))
@fx('hit_shield',4,-18,ceil=-2,room=(.22,1.2),cut=50)
def _(r,v): n=N(.8); f=sweep(n,900*P[v],420*P[v],.06); return mix(1,(0,.7,fm(f,2.76,3.2*dec(n,.1),n)*dec(n,.17)),(0,.5,sine(f*.5*(1+.03*np.sin(2*np.pi*40*T(n))),n)*dec(n,.22)),(0,.6,burst(r,1800,13000,.02)),(0,.7,thump(170,72,.05)),(.01,.35,crackle(r,.3,90,2500,12000,.003)))
@fx('hit_light',3,-20,ceil=-3,room=(.12,.6),cut=60)
def _(r,v): return mix(.4,(0,.9,burst(r,900,9000,.012)),(0,.42,thump(260*P[v],100,.03)),(.002,.4,metal(N(.3),980*P[v],r,9,.05)))
@fx('hit_hunter',4,-21,ceil=-3,room=(.12,.6),cut=50)
def _(r,v): n=N(.3); return mix(.45,(0,.7,svf(noise(n,r),5000*np.exp(-T(n)/.04)+500,1.4)*dec(n,.05)*2),(0,.7,thump(230*P[v],80,.04)),(.003,.35,metal(N(.3),690*P[v],r,9,.055)),(.01,.35,crackle(r,.15,100,2500,10000,.003)))
@fx('runner_hurt',2,-17,ceil=-2,room=(.16,.8),cut=60)
def _(r,v): return mix(.8,(0,.8,burst(r,600,9000,.02)),(0,.9,thump(240,60,.07)),(.02,.6,probe_v(r,[[90,84,78],[88,83,76]][v],.07,.055,1.4,4.5)),(.02,.4,crackle(r,.35,80)))
@fx('shield_break',2,-15,ceil=-1.5,room=(.28,1.8),cut=40)
def _(r,v):
    y=mix(1.6,(0,1,burst(r,1200,14000,.04)),(0,1,thump(300,45,.13)),(0,.6,svf(noise(N(.9),r),sweep(N(.9),7000,300),2.5,'bp')*dec(N(.9),.22)*2))
    for i in range(18): put(y,modal(N(.5),[(r.uniform(1800,7000),r.uniform(.03,.14),1)]),N(.5*r.uniform(0,1)**1.8),.16)
    return y
@fx('unit_death',3,-17,ceil=-2,room=(.18,1.1))
def _(r,v): return explode(r,.45,620*P[v])
@fx('runner_death',1,-13,ceil=-1.2,room=(.35,2.6))
def _(r,v): return mix(3,(0,.7,probe_v(r,[91,88,84,79,72,64],.10,.085,1.3,5)),(0,.6,burst(r,500,9000,.05)),(.52,1.1,explode(r,1.1,520)),(.5,.4,whoosh(r,.9,6000,1200,90,1.3,.12)))
@fx('hunter_death',1,-12.5,ceil=-1.2,room=(.35,3))
def _(r,v): return mix(3.8,(0,.9,hunter_v(r,[50,46,41,34],.22,.19,5)),(.75,1.1,explode(r,1.7,190)),(.2,.4,crackle(r,.9,60)))
# ------------------------------------------------------------------ economy
@fx('mineral',3,-26,ceil=-6,room=(.18,.9),cut=120)
def _(r,v):
    y=mix(.7,(0,.5,thump(170,85,.035)),(0,.14,burst(r,1500,5000,.010)))
    for i in range(3): put(y,modal(N(.4),[(f*r.uniform(.96,1.05),q,a) for f,q,a in ((880*P[v],.085,1),(1470*P[v],.05,.5),(2610*P[v],.02,.22))]),N(.034*i+r.uniform(0,.012)),.36*(1-.22*i))
    return y
@fx('pallet_drop',1,-18,ceil=-2.5,room=(.25,1.4))
def _(r,v): return mix(1.4,(0,.5,whoosh(r,.4,3000,900,200,1.5,.6)),(.33,1,thump(150,50,.1)),(.33,.5,metal(N(.8),270,r,13,.16)),(.36,.4,debris(r,.35,7,900,.06)),(.42,.40,knell([57,63],.08,.6,r,.2).mean(1)))
@fx('pallet_pickup',2,-18,ceil=-3,room=(.25,1.2),cut=60)
def _(r,v): return mix(1.3,(0,.5,thump(140,70,.06)),(0,.4,whoosh(r,.3,300,2200,3200,2,.6)),(.05,.7,knell([[57,62,65,69],[57,60,65,69]][v],.055,.8,r,.24,.45).mean(1)),(.05,.35,metal(N(.5),900,r,9,.09)))
@fx('market_buy',2,-19,ceil=-3,room=(.2,1),cut=70)
def _(r,v): return mix(1,(0,.5,click(r,2400)),(.03,.55,knell([[62,69],[60,67]][v],.07,.6,r,.18,.5).mean(1)),(0,.5,svf(noise(N(.35),r),sweep(N(.35),700,3800),2.5,'bp')*dec(N(.35),.1,.03)*1.5),(.08,.4,modal(N(.4),[(1180*P[v],.08,1),(1960*P[v],.05,.4)])))
@fx('market_sell',2,-19,ceil=-3,room=(.2,1),cut=70)
def _(r,v): return mix(1,(0,.5,click(r,2000)),(.03,.55,knell([[69,62],[67,60]][v],.07,.6,r,.18,.5).mean(1)),(.04,.45,debris(r,.18,6,2300,.04)),(0,.45,thump(190,95,.05)))
@fx('purchase',3,-17,False,ceil=-2.5,room=(.25,1.4),cut=45)
def _(r,v): return mix(1.4,(0,.8,thump(180,60,.09)),(0,.45,metal(N(1.2),310*P[v],r,14,.28)),(.05,.28,metal(N(.6),830*P[v],r,10,.12)),(.09,.4,svf(saw(hz(38),N(.7))+saw(hz(45)*1.003,N(.7)),2200*np.exp(-T(N(.7))/.2)+200,1.5)*dec(N(.7),.2,.01)),(.02,.25,burst(r,900,5000,.05)))
@fx('sell',2,-19,False,ceil=-3,room=(.2,1),cut=60)
def _(r,v): return mix(1,(0,.6,debris(r,.3,9,1500,.05)),(0,.5,thump(160,70,.06)),(.08,.4,knell([[57,50],[56,50]][v],.08,.7,r,.2)))
@fx('hire',2,-20,ceil=-3,room=(.18,.9),cut=60)
def _(r,v): return mix(.9,(0,.5,click(r,1800)),(.03,.5,knell([[57,57,62],[57,57,63]][v],.075,.5,r,.12,.45).mean(1)),(.02,.4,metal(N(.4),640*P[v],r,9,.07)))
@fx('trained',2,-19,ceil=-3,room=(.2,1),cut=50)
def _(r,v): return mix(1.1,(0,.5,whoosh(r,.35,300,1600,900,1.5,.3)),(.18,.8,thump(150,62,.08)),(.18,.35,metal(N(.5),480*P[v],r,11,.09)),(.24,.5,probe_v(r,[79,86],.06,.06)))
# ------------------------------------------------------------------ abilities: runner
def tone_pad(ms,dur,r,cut=1800,a=.05,rel=.5):
    n=N(dur); y=np.zeros((n,2))
    for m in ms:
        for k in range(4): y+=pan(saw(hz(m)*2**(r.uniform(-11,11)/1200),n,r.uniform()),r.uniform(-.9,.9))
    y=lp(y/len(ms)/2.5,cut); return y*adsr(n,a,.2,.8,rel)[:,None]
@fx('prison',1,-14.5,ceil=-1.5,room=(.35,2.6))
def _(r,v): n=N(3.6); t=T(n); w=sine(sweep(n,58,41),n)*(1+.4*np.sin(2*np.pi*6*t))*np.interp(t,[0,.05,2.8,3.6],[0,1,.6,0]); s=svf(noise(n,r,-2),500+350*np.sin(2*np.pi*.9*t),5,'bp')*np.interp(t,[0,.1,3,3.6],[0,1,.5,0]); return mix(4,(0,.9,burst(r,700,12000,.05)),(0,1.1,thump(420,38,.2,p=.09)),(0,.5,w),(0,.9,s),(.02,.22,fm(sweep(n,740,365,.3),1.414,2.5,n)*dec(n,.6)),(0,.3,metal(N(2),205,r,14,.6)))
@fx('chrono',1,-17,ceil=-2,room=(.3,1.9),cut=45)
def _(r,v):
    y=mix(1.9,(0,.5,whoosh(r,.8,200,2600,4500,2,.8)),(.62,.7,thump(170,60,.1)),(.62,.7,knell([62,69,72,77],.045,.9,r,.28,.5).mean(1)))
    for i in range(14): put(y,click(r,2400+120*i,.03),N(.62*(1-(1-i/14)**1.0)**.6),.25+.02*i)
    return y
@fx('field',1,-16,ceil=-1.8,room=(.28,1.8),cut=40)
def _(r,v): n=N(1.4); t=T(n); return mix(1.8,(0,.8,burst(r,900,11000,.04)),(0,1,thump(260,52,.14)),(.01,.5,svf(saw(110,n)+saw(110.9,n)+saw(165.3,n),300+2600*np.minimum(1,t/.25)*np.exp(-t/.7),4)*np.interp(t,[0,.06,.8,1.4],[0,1,.6,0])),(.05,.3,modal(N(1.3),[(1174,.35,1),(1760,.25,.6),(2637,.18,.4)])))
@fx('psi_shield',1,-17,ceil=-2,room=(.32,2.0),cut=60)
def _(r,v): n=N(1.6); t=T(n); return mix(2,(0,.6,knell([50,57,62,65,69],.03,1.4,r,.45,.5).mean(1)),(0,.4,tone_pad([50,57,65],1.6,r,2000,.12,.8).mean(1)),(0,.4,whoosh(r,.9,900,6000,2500,3,.35)),(.05,.6,thump(140,73,.18)))
@fx('cloak',1,-19,ceil=-3,room=(.3,1.6),cut=80)
def _(r,v): n=N(.9); return mix(1.4,(0,.8,whoosh(r,.9,5500,1800,250,3,.18)),(0,.4,fm(sweep(n,1500,180),1.007,2.2,n)*np.interp(T(n),[0,.05,.9],[0,1,0])),(0,.4,thump(170,80,.06)))
@fx('uncloak',1,-20,ceil=-3,room=(.25,1.2),cut=80)
def _(r,v): n=N(.55); return mix(.9,(0,.8,whoosh(r,.55,300,2200,6000,3,.8)),(0,.4,fm(sweep(n,200,1500),1.007,2.0,n)*np.interp(T(n),[0,.48,.55],[0,1,0])),(.46,.5,click(r,2600)))
@fx('teleport_channel',1,-19,ceil=-3,room=(.25,1.4),cut=50)
def _(r,v): n=N(2.0); t=T(n); u=t/2; f=110*2**(2.5*u*u); return mix(2.02,(0,.6,svf(saw(f,n)+saw(f*1.5,n)+saw(f*2.01,n),300+5000*u**2,3)*(.15+.85*u**2)*(1-.5*u*(np.sin(2*np.pi*np.cumsum(5+22*u)/SR)>0))*np.interp(t,[0,.05,1.97,2],[0,1,1,0])),(0,.6,whoosh(r,2,250,7000,9000,2.5,.96)))
@fx('teleport',1,-15.5,ceil=-1.5,room=(.32,2.0),cut=40)
def _(r,v): return mix(1.8,(0,1,burst(r,900,14000,.05)),(0,1.1,thump(380,48,.13,p=.05)),(.01,.5,whoosh(r,.7,8000,2200,200,2,.06)),(.02,.5,chime([86,81,74],.035,1,r,1.5,2.4,.24).mean(1)))
@fx('blink',3,-17.5,ceil=-2,room=(.22,1.1),cut=60)
def _(r,v): n=N(.3); return mix(.8,(0,.8,burst(r,1500,14000,.018)),(0,.6,fm(sweep(n,2600*P[v],330*P[v],.05),1.5,3*dec(n,.06),n)*dec(n,.07)),(0,.8,thump(300,75,.06)),(.03,.6,whoosh(r,.28,6500,2500,500,2,.1)))
@fx('doom_charge',1,-14,False,ceil=-1.5,room=(.4,2.6))
def _(r,v): n=N(2.05); t=T(n); u=t/2.05; f=hz(26)*2**(2*u*u); return mix(2.1,(0,.7,sat(svf(saw(f,n)+saw(f*1.01,n)+saw(f*1.498,n)+saw(f*2,n),200+6500*u**3,2.5)*(.2+.8*u),2.5)),(0,.6,whoosh(r,2.05,150,3500,10000,1.8,.98)),(0,.9,thump(90,30,.5)),(0,.35,tone_pad([50,51,57],2.05,r,2500,1.6,.03)))
@fx('doom',1,-9.5,False,ceil=-1,room=(.45,4.0))
def _(r,v): a=explode(r,2.4,120); b=explode(rng('d2'),2.4,146); return mix(5.5,(0,1,pan(a,-.35)),(.012,1,pan(b,.35)),(0,1.2,thump(120,24,.9,3,2.5,.12)),(.08,.4,tone_pad([26,33,38,45],4,r,900,.05,3)))
@fx('sacrifice',1,-14.5,ceil=-1.5,room=(.4,3.2))
def _(r,v): return mix(3.4,(0,.6,whoosh(r,.55,200,3000,8000,2,.9)),(.5,1,thump(160,36,.35)),(.5,.7,burst(r,700,12000,.08)),(.5,.6,metal(N(2.2),180,r,16,.7)),(.52,.45,chime([50,57,62,69,74],.05,2,r,2,2.2,.7).mean(1)))
@fx('ninja_on',1,-19,False,ceil=-3,room=(.35,2.2),cut=60)
def _(r,v): return mix(2,(0,.6,whoosh(r,1.6,5000,1500,200,3,.3)),(0,.5,tone_pad([38,50,57,63],1.8,r,1200,.3,1)),(0,.5,knell([69,65,63,57],.12,.9,r,.28)))
@fx('ninja_off',1,-20,False,ceil=-3,room=(.3,1.6),cut=60)
def _(r,v): return mix(1.4,(0,.6,whoosh(r,.9,200,1500,5000,3,.75)),(0,.5,knell([57,62,65,69],.10,.7,r,.22)))
# ------------------------------------------------------------------ abilities: hunter
@fx('scan',1,-17.5,ceil=-2.5,room=(.35,2.4),cut=50)
def _(r,v):
    y=mix(2.6,(0,.6,whoosh(r,1.0,200,2400,900,2.5,.5)),(0,.6,thump(110,52,.18)))
    for i in range(4): n=N(.7); put(y,(sine(1318*(1-.002*i),n)+.4*sine(1976,n)+.3*fm(659,2,2*dec(n,.05),n))*dec(n,.13,.004),N(.12+.42*i),.55*.72**i)
    return y
@fx('recall',1,-15.5,ceil=-1.5,room=(.32,2.4),cut=35)
def _(r,v): n=N(.34); return mix(1.9,(0,.7,sat(svf(saw(sweep(n,55,330),n)+saw(sweep(n,55.6,334),n),sweep(n,250,5000),2.5)*np.interp(T(n),[0,.31,.34],[.1,1,0]),2.5)),(0,.5,whoosh(r,.36,150,2500,7000,2,.95)),(.33,1.1,thump(190,40,.2)),(.33,.8,burst(r,500,10000,.06)),(.34,.4,metal(N(1.2),240,r,14,.35)))
@fx('cloak_hunter',1,-18,ceil=-3,room=(.3,1.8),cut=50)
def _(r,v): n=N(1.1); return mix(1.6,(0,.8,whoosh(r,1.1,3500,900,120,2.5,.15)),(0,.45,sat(svf(saw(sweep(n,260,62),n)*(1+.5*np.sin(2*np.pi*31*T(n))),sweep(n,3000,200),3)*dec(n,.4,.01),2)),(0,.6,thump(140,48,.12)))
@fx('uncloak_hunter',1,-18,ceil=-3,room=(.25,1.4),cut=50)
def _(r,v): n=N(.5); return mix(1.1,(0,.7,whoosh(r,.5,200,1800,4500,2.5,.85)),(0,.4,sat(svf(saw(sweep(n,62,250),n),sweep(n,300,3500),3)*np.interp(T(n),[0,.45,.5],[0,1,0]),2)),(.45,.6,thump(150,55,.07)),(.45,.35,metal(N(.5),480,r,10,.1)))
@fx('shadow',1,-15.5,ceil=-1.5,room=(.38,2.8),cut=30)
def _(r,v): return mix(2.8,(0,.8,hunter_v(r,[38,33],.45,.3,4)),(0,.8,whoosh(r,1.5,3000,700,80,2,.12)),(0,1,thump(130,34,.3)),(.05,.4,tone_pad([38,39,45],2.2,r,900,.1,1.4).mean(1)))
@fx('pad',1,-17,ceil=-2,room=(.2,1.2),cut=45)
def _(r,v): n=N(.8); return mix(1.3,(0,.9,whoosh(r,.8,300,3800,1200,1.6,.3)),(0,.5,svf(saw(sweep(n,110,520,.25),n),2800,2)*dec(n,.22,.01)),(0,.8,thump(210,60,.09)))
@fx('heal',2,-22,ceil=-5,room=(.3,1.6),cut=120)
def _(r,v): return mix(1.3,(0,.6,knell([[57,62,69],[57,60,65]][v],.10,1.1,r,.32).mean(1)),(0,.3,whoosh(r,.8,600,2200,1500,3,.5)))
# ------------------------------------------------------------------ match
@fx('count_tick',2,-19,False,ceil=-3,room=(.3,1.6),cut=40)
def _(r,v): n=N(.4); return mix(.6,(0,.8,thump(130,62,.07)),(0,.45,(sine(293.7*[1,1.06][v],n)+.5*sine(293.7*2.76*[1,1.06][v],n)*dec(n,.03)+.4*sine(587.3*[1,1.06][v],n))*dec(n,.12,.002)),(0,.3,click(r,1500)))
@fx('release',1,-13,False,ceil=-1,room=(.4,4.0))
def _(r,v):
    n=N(3.4); t=T(n); g=sum(pan(saw(hz(m)*2**(c/1200),n,r.uniform()),p) for m in (26,38,39,44,50) for c,p in ((-9,-.7),(8,.7),(0,0)))/5
    c=220+2300*np.exp(-t/.6); g=np.stack([svf(g[:,i],c,1.4) for i in(0,1)],1)*np.interp(t,[0,.03,1,3.4],[0,1,.7,0])[:,None]
    return mix(5,(0,.8,sat(g,2.5)),(0,1.3,thump(130,28,.7,3,2.4,.1)),(0,.6,burst(r,300,5000,.10)),(0,.6,metal(N(3),98,r,17,1.3)),(.05,.6,debris(r,1.2,14,300,.2)),(.35,.7,hunter_v(r,[34,33],.7,.5,5)))
@fx('alarm',1,-17,False,ceil=-3,room=(.25,1.4),cut=80)
def _(r,v):
    y=np.zeros(N(1.5))
    for i in range(3):
        for j,m in enumerate((63,57)): n=N(.17); put(y,svf(pulse(hz(m),n,.35)+.6*pulse(hz(m)*1.012,n,.5)+.35*pulse(hz(m)*2,n,.3),2400,1.8)*adsr(n,.006,.05,.75,.04),N(.38*i+.16*j),.55*(1-.18*i))
    return y+mix(1.5,(0,.8,thump(110,42,.2)))
@fx('alert',1,-19,False,ceil=-3,room=(.3,1.6),cut=70)
def _(r,v): return mix(1.4,(0,.7,knell([69,69,70],.13,.8,r,.22,1.1,4500)),(0,.45,thump(120,55,.11)))
@fx('notice',1,-21,False,ceil=-4,room=(.3,1.8),cut=80)
def _(r,v): return mix(1.4,(0,.8,knell([57,62],.14,1.2,r,.34)),(0,.25,thump(110,60,.08)))
@fx('heart',2,-19,False,ceil=-3,cut=28)
def _(r,v): return mix(.62,(0,1,lp(thump(96,40,.10),240)),(.24,.72,lp(thump(84,36,.11),210)),(0,.38,lp(thump(230,125,.06),420)),(.24,.26,lp(thump(205,110,.06),380)),(0,.07,burst(r,200,700,.03)))
@fx('start',1,-19,False,ceil=-3,room=(.5,4.5),cut=28)
def _(r,v): return mix(5,(0,.40,whoosh(r,2.2,90,700,1600,1.6,.9)),(1.9,1.1,thump(105,31,.7)),(1.9,.55,tone_pad([26,38,45,51],3,r,700,.25,2.2)),(2.1,.35,metal(N(2.6),92,r,15,.9)),(1.9,.2,burst(r,200,1600,.15)))
def ending(r,chords,bells,low):
    y=np.zeros((N(8.2),2))
    for t,d,ms,c in chords:
        put(y,tone_pad(ms,d,r,c,.03,min(1.8,d*.6)),N(t),1.0); put(y,thump(120,float(hz(ms[0]))*1.0 if ms[0]>28 else 36,.35),N(t),.9); put(y,burst(r,700,9000,.05),N(t),.35)
    for t,m in bells: put(y,pan(fm(float(hz(m)),2,1.7*dec(N(1.6),.25),N(1.6))*dec(N(1.6),.5),r.uniform(-.5,.5)),N(t),low)
    return y
@fx('victory',1,-16.5,False,ceil=-1.2,room=(.45,3.6))
def _(r,v): return ending(r,[(0,1.6,[34,46,53,58],900),(1.4,1.6,[31,43,50,55],1000),(2.8,5.3,[26,38,45,50,57,64],2200)],[(.4,62),(1.4,65),(2.8,69),(4.4,74)],.16)
@fx('defeat',1,-17,False,ceil=-1.2,room=(.5,4.2))
def _(r,v): return ending(r,[(0,1.6,[38,45,53],900),(1.4,1.6,[34,41,50],750),(2.8,5.3,[27,33,38,45,51],600)],[(.2,65),(1.6,63),(3.4,57)],.14)
# ------------------------------------------------------------------ loops (exactly periodic: every partial completes whole cycles)
def q(f,s): return round(f*s)/s
def cyc(n,r,s,depth,k=(1,2,3)): return 1+depth*sum(np.sin(2*np.pi*c*T(n)/s+r.uniform(0,6)) for c in k)/len(k)
def cband(x,a,b): return clp(chp(x,a,3),b,3)
@fx('hover_loop',1,-25,ceil=-8,loop=True)
def _(r,v): s=3;n=N(s); f=q(147,s); a=sum(np.sin(2*np.pi*q(f*h*d,s)*T(n)+r.uniform(0,6))/h for h in range(1,9) for d in(1,1.012,.991)); return .4*clp(a,700)*cyc(n,r,s,.35,(7,11,4))+.35*cband(noise(n,r),900,3800)*cyc(n,r,s,.5,(9,5,14))+.16*np.sin(2*np.pi*q(440,s)*T(n)+1.4*np.sin(2*np.pi*q(6,s)*T(n)))*.3
@fx('generator_loop',1,-24,ceil=-7,loop=True)
def _(r,v): s=4;n=N(s); a=sum(np.sin(2*np.pi*q(73.4*h*d,s)*T(n)+r.uniform(0,6))/h**1.1 for h in range(1,12) for d in(1,1.007)); return .5*clp(a,900)*cyc(n,r,s,.25,(4,8,12))+.4*cband(noise(n,r,-3),200,1500)*cyc(n,r,s,.7,(4,8))+.10*np.sin(2*np.pi*q(311.1,s)*T(n))*cyc(n,r,s,.9,(4,6,2))
@fx('mine_loop',1,-22,ceil=-5,loop=True)
def _(r,v):
    s=4;n=N(s); y=.35*cband(noise(n,r,-3),120,1800)*cyc(n,r,s,.4,(8,16))+.3*clp(sum(np.sin(2*np.pi*q(55*h,s)*T(n)+h)/h for h in range(1,14)),800)*cyc(n,r,s,.4,(16,8))
    for i in range(8): put(y,thump(120,48,.06),N(.5*i),.8,True); put(y,metal(N(.6),330*r.uniform(.95,1.05),r,11,.09),N(.5*i+.01),.25,True); put(y,debris(r,.25,5,1500,.03),N(.5*i+.12),.25,True)
    return y
@fx('miner_loop',1,-25,ceil=-8,loop=True)
def _(r,v): s=2;n=N(s); return .5*clp(sum(np.sin(2*np.pi*q(98*h*d,s)*T(n)+r.uniform(0,6))/h for h in range(1,10) for d in(1,1.02)),1100)*cyc(n,r,s,.5,(12,18))+.35*cband(noise(n,r),1200,5000)*np.clip(np.sin(2*np.pi*9*T(n)),0,1)**2
@fx('transport_loop',1,-21,ceil=-5,loop=True)
def _(r,v): s=3;n=N(s); return np.tanh(.8*clp(sum(np.sin(2*np.pi*q(49*h*d,s)*T(n)+r.uniform(0,6))/h**.8 for h in range(1,16) for d in(1,1.013)),600)*cyc(n,r,s,.4,(24,36)))+.4*cband(noise(n,r,-3),150,2500)*cyc(n,r,s,.4,(24,6))
@fx('repair_loop',1,-24,ceil=-6,loop=True)
def _(r,v):
    s=3;n=N(s); y=.25*cband(noise(n,r)*np.sign(np.sin(2*np.pi*q(118,s)*T(n))),1200,7000)*cyc(n,r,s,.9,(5,8,13))
    for _ in range(60): put(y,burst(r,2500,12000,.003*r.uniform(.5,3),.04),N(r.uniform(0,s)),r.uniform(.1,.8),True)
    return y
@fx('build_loop',1,-23,ceil=-5,loop=True)
def _(r,v):
    s=4;n=N(s); y=.22*cband(noise(n,r,-3),300,3000)*cyc(n,r,s,.8,(4,7,10))+.2*clp(sum(np.sin(2*np.pi*q(130*h*d,s)*T(n))/h for h in range(1,9) for d in(1,1.01)),1500)*cyc(n,r,s,.9,(4,3))
    for i in range(8): put(y,metal(N(.35),[620,740][i%2]*r.uniform(.95,1.05),r,9,.05),N(.5*i+r.uniform(0,.08)),.4,True); put(y,thump(170,80,.03),N(.5*i),.4,True)
    for _ in range(30): put(y,burst(r,3000,12000,.004,.04),N(r.uniform(0,s)),r.uniform(.05,.4),True)
    return y
@fx('field_loop',1,-23,ceil=-7,loop=True)
def _(r,v): s=3;n=N(s); return .5*clp(sum(np.sin(2*np.pi*q(110*h*d,s)*T(n)+r.uniform(0,6))/h for h in range(1,14) for d in(1,1.006,1.5)),2200)*cyc(n,r,s,.4,(6,9))+.25*cband(noise(n,r),2500,9000)*cyc(n,r,s,.8,(12,17,5))
@fx('shop_loop',1,-25,ceil=-8,loop=True)
def _(r,v): s=5;n=N(s); return .4*clp(sum(np.sin(2*np.pi*q(f*d,s)*T(n)+r.uniform(0,6))*a for f,a in((55,1),(110,.6),(164.8,.5),(220,.3),(329.6,.2)) for d in(1,1.005)),900)*cyc(n,r,s,.4,(2,3,5))+.3*cband(noise(n,r,-3),200,1200)*cyc(n,r,s,.5,(3,5))
@fx('steal_loop',1,-26,ceil=-8,loop=True)
def _(r,v): s=3;n=N(s); return .5*cband(noise(n,r,-3),250,1600)*cyc(n,r,s,.8,(2,5))+.3*np.sin(2*np.pi*q(82.4,s)*T(n)+2*np.sin(2*np.pi*q(41,s)*T(n)))*cyc(n,r,s,.6,(3,4))
# ------------------------------------------------------------------ arena beds, 40 s, stereo
def bed(seed,drone,wind,ev,rate,detail=0):
    @fx('amb_%d'%seed,1,-31,False,ceil=-10,loop=True,cut=0)
    def _(r,v):
        s=40;n=N(s); y=np.zeros((n,2))
        for c in(0,1):
            for f,a in drone:
                for h in(1,2,3): y[:,c]+=.16*a/h**1.5*np.sin(2*np.pi*q(f*h*(1+.0025*c),s)*T(n)+r.uniform(0,6))*cyc(n,r,s,.7,(1,2,3))
            for a,b,g in wind: y[:,c]+=g*cband(noise(n,r,-3),a,b)*np.maximum(.05,cyc(n,r,s,.95,(1,3,4,7)))
        e=np.zeros((n,2))
        for _ in range(rate): put(e,pan(ev(r),r.uniform(-.9,.9)),N(r.uniform(0,s)),r.uniform(.2,1)*.5,True)
        return y+.35*chp(e,90)+.55*cconv(chp(e,150),ir(4.5,damp=3200,pre=.04,seed=seed))
def moan(r,a,b,dur=5):  # something large shifting its weight, far away
    n=N(dur); u=np.linspace(0,1,n); f=hz(a+(b-a)*u**1.6); return lp(saw(f,n)+saw(f*1.008,n)+.6*sine(f*.5,n),520)*np.sin(np.pi*u**.7)**2*.5
def ping(r,m): n=N(3.5); f=float(hz(m)); return (sine(f*(1-.012*np.linspace(0,1,n)),n)+.3*sine(f*2.76,n)*dec(n,.12))*dec(n,.7,.05)*.22     # a lone instrument still answering
bed(1,[(36.7,.7),(73.4,1),(110,.4),(77.8,.12)],[(130,650,.6),(1500,3800,.05)],lambda r:crackle(r,.5,10,600,3000,.005)*.4 if r.uniform()<.6 else ping(r,r.choice([50,57,62,63])) if r.uniform()<.5 else moan(r,38,36)*.8,20)     # open camp: dying embers, a lone beacon
bed(2,[(55,1),(82.4,.6),(58.3,.3)],[(80,420,.85)],lambda r:lp(metal(N(3.2),r.uniform(65,170),r,14,1.1),1100)*.5 if r.uniform()<.5 else moan(r,33,31)*.9 if r.uniform()<.4 else lp(debris(r,.7,6,200,.12),2200)*.5,15)               # ruins: hollow groans, falling stone
bed(3,[(49,.8),(61.7,.9),(123.5,.4),(65.4,.3)],[(140,900,.7),(2200,5200,.05)],lambda r:mix(1.4,(0,.6,thump(80,38,.18)),(0,.35,lp(metal(N(1.2),r.uniform(140,360),r,11,.3),1500))) if r.uniform()<.5 else burst(r,700,3600,.5,1.9,att=.3)*.35,20)  # foundry: machines with nobody at them
bed(4,[(32.7,.8),(65.4,1),(98,.4),(69.3,.2)],[(180,1000,.8),(90,320,.6)],lambda r:whoosh(r,5,130,r.uniform(380,850),160,3,.5)*.8 if r.uniform()<.75 else moan(r,36,33,6)*.9,13)                                                      # plains: long low wind
bed(5,[(36.7,.6),(73.4,.9),(77.8,.4),(103.8,.3)],[(300,1200,.25),(50,200,.9)],lambda r:tone_pad([float(r.choice([50,51,56,57,62]))],5,r,650,2,2.5).mean(1)*.8 if r.uniform()<.75 else ping(r,r.choice([56,62,63])),13)                # aether: voices behind the wall
SOFT={'heart','hire','market_buy','market_sell','notice','alert','count_tick','ui_error','ui_hover','defeat','doom_charge','mineral','victory','start','step_hunter','build_done','upgrade_done','salvage_done','pallet_drop','pallet_pickup','purchase','sell','heal','chrono','psi_shield','ninja_on','ninja_off',
      'ui_open','ui_close','ui_mode','ui_learn','menu_page','menu_go'}
def make(name,out):
    d=FX[name]; o=[]
    for v in range(d['n']):
        r=rng(f'{name}{v}'); x=d['f'](r,v)
        if d['loop']:
            x=x-x.mean(0)
            if d['cut'] : x=chp(x,45,2)
            x=x*db(d['lufs']-loud(np.concatenate([x]*3),.4 if x.ndim==1 else 3)[1]); p=np.abs(x).max(); c=db(d['ceil'])
            if p>c: x=limit(np.concatenate([x]*3),d['ceil'])[len(x):2*len(x)]
        else:
            if d['room']: x=verb(x,*d['room'][:1],d['room'][1],size=min(1,d['room'][1]))
            if d['mono'] and x.ndim==2: x=x.mean(1)
            x=x-x.mean(0)
            if name not in SOFT:                              # keep attacks present on small speakers
                f,p=sg.welch(st(x).mean(1),SR,nperseg=min(len(x),4096)); h=10*np.log10(p[f>4000].sum()/p.sum()+1e-9); x=shelf(x,3200,np.clip(-15-h,0,8))
            x=trim(x); x=master(x,d['lufs'],d['ceil'],1.2,d['cut']); x=trim(x)
        f=f"{out}/{name}{'_%d'%(v+1) if d['n']>1 else ''}.wav"; write(f,x); o.append(f)
    return o
if __name__=='__main__':
    from multiprocessing import Pool
    out=sys.argv[1]; names=sys.argv[2:] or list(FX)
    with Pool(5) as p: r=p.starmap(make,[(n,out) for n in names],chunksize=1)
    print(sum(map(len,r)),'files')
