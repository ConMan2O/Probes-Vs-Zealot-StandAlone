"""Effect sprites. Atlas 'Spark' 4x4 of 256 px (additive masks) and helpers. Original procedural art."""
import sys;from texlib import *
out=sys.argv[1];n=256;y,x=np.mgrid[0:n,0:n];x=(x+.5)/n*2-1;y=(y+.5)/n*2-1;r=np.hypot(x,y);a=np.arctan2(y,x);edge=ss(1,.80,r) if False else 1-ss(.80,.98,r)
R=np.random.default_rng(4)
def per(k,seed):
    g=np.random.default_rng(seed);v=np.zeros_like(a)
    for f in range(1,k):v+=g.normal()/f**.6*np.cos(f*a+g.random()*6.28)
    return (v-v.min())/(np.ptp(v))
nz=T(256,3);N=nz.noise(2,None,1.5);N2=nz.noise(6,None,1.2)
C=[]
C.append(np.exp(-r*r*5.5)*edge)                                                          #0 soft glow
C.append((np.exp(-r*r*60)+.30*np.exp(-r*r*7))*edge)                                       #1 hot core
star=np.exp(-np.abs(x)*26)*np.exp(-np.abs(y)*2.6)+np.exp(-np.abs(y)*26)*np.exp(-np.abs(x)*2.6)
C.append((star*.8+np.exp(-r*r*40))*edge)                                                  #2 star flare
b=per(40,1);C.append(np.clip(np.exp(-r*r*30)+ss(.25,.9,b)*np.exp(-r*3.2)*1.3,0,1)*edge)    #3 burst flash
C.append(np.exp(-((r-.80)/.035)**2)+.35*np.exp(-((r-.74)/.10)**2)*(r<.82))                #4 thin ring
C.append((ss(.35,.88,r)*(1-ss(.88,.93,r)))**2)                                            #5 shock front
C.append(np.exp(-(y*7)**2)*np.exp(-(x*1.5)**4)*edge)                                      #6 streak (horizontal)
C.append(np.clip(N*1.6-.35,0,1)*np.exp(-r*r*3.2)*edge)                                    #7 wispy puff
h=np.maximum(np.abs(x)*.866+np.abs(y)*.5,np.abs(y));C.append((np.exp(-((h-.80)/.03)**2)+.15*(h<.8))*1.0)  #8 hexagon
seg=(np.floor((a/np.pi+1)*6)%2==0);C.append(np.exp(-((r-.82)/.04)**2)*seg+np.exp(-((r-.62)/.015)**2)*.6)   #9 segmented reticle
C.append(np.clip(1-np.abs(y)/(.14*(1-np.clip(np.abs(x),0,1))+1e-3),0,1)*(np.abs(x)<1))     #10 needle
arc=np.exp(-((r-.78)/.10)**2)*ss(-.2,1.2,a)*(a<2.6)*(a>-.3);C.append(np.clip(arc+np.exp(-((r-.86)/.02)**2)*ss(0,1.8,a)*(a<2.6),0,1))  #11 blade arc
el=np.zeros_like(r)
for k in range(5):
    px,py=0.,0.;th=k*1.257+R.random()
    for s in range(26):
        th+=R.normal()*.42;w=.013*(1-s/30)
        for _ in range(4):px+=np.cos(th)*.009;py+=np.sin(th)*.009;el=np.maximum(el,np.exp(-(((x-px)**2+(y-py)**2)/(2*w*w)))*(1-s/34))
C.append(np.clip(el+.35*np.exp(-r*r*14),0,1))                                              #12 electric crackle
C.append(np.exp(-((np.abs(x)+np.abs(y)-.6)/.05)**2)+np.exp(-r*r*40)*.8)                    #13 diamond glint
C.append(np.clip((1-ss(.0,.95,r))*(.45+.55*per(26,5))*(.5+.8*N2)*1.3,0,1)*edge)            #14 scorch mask
C.append((r<.8)*ss(.9,.3,1-r)*0+np.exp(-((r-.5)/.30)**2)*(np.sin(r*46)*.5+.5)*edge)        #15 ripples
A=np.zeros((1024,1024),np.float32)
for i,c in enumerate(C):
    j,k=divmod(i,4);c=np.asarray(c,np.float32)*(np.maximum(np.abs(x),np.abs(y))<.985);A[(3-j)*256:(4-j)*256,k*256:(k+1)*256]=np.clip(c,0,1)
png(out+'/VfxSprites.png',np.dstack([A,A,A,A]));png(sys.argv[2]+'/sprites.png',A)
# scrolling beam body: core profile across v, turbulence along u
t=T(512,9);v=np.abs(t.v*2-1);w=t.streak(1.,3.2,1.3,3);w2=t.streak(1,6,1.0,8)
core=np.exp(-(v/(.10+.05*w))**2);sheath=np.exp(-(v/.42)**2)*(.35+.9*w*w2)
fil=np.exp(-((t.v*2-1-(w-.5)*.9)/.05)**2)+np.exp(-((t.v*2-1+(w2-.5)*1.1)/.04)**2)
f=1-ss(.8,1,v);png(out+'/VfxBeam.png',np.dstack([core*f,sheath*f,fil*f,np.clip(core+sheath,0,1)*f]))
