"""Nine-slice metal, glass and button art plus the title logo -> Assets/Hunt/Resources/Panels. 2 px per HUD unit."""
from sdf import png,hexc,blur
import numpy as np,pathlib
import os
OUT=pathlib.Path(os.environ.get("NF_OUT") or pathlib.Path(__file__).resolve().parents[2]/"Assets/Hunt/Resources")/"Panels"; OUT.mkdir(parents=True,exist_ok=True)
def G(w,h): return np.meshgrid(np.arange(w)+.5,np.arange(h)+.5)
def cham(x,y,x0,y0,x1,y1,c):
    """distance (negative inside) of a box with cut corners c=(tl,tr,br,bl)"""
    d=np.maximum(np.maximum(x0-x,x-x1),np.maximum(y0-y,y-y1))
    for k,(u,v) in zip(c,((x-x0,y-y0),(x1-x,y-y0),(x1-x,y1-y),(x-x0,y1-y))): d=np.maximum(d,(k-u-v)*.70710678)
    return d
cv=lambda d:np.clip(.5-d,0,1)
band=lambda d,a,b:cv(d-b)*(1-cv(d-a))   # a<d<b
def noise(h,w,sx,sy,seed):
    n=blur(np.random.default_rng(seed).normal(size=(h,w)),(sy,sx),mode="wrap"); return n/n.std()
def comp(w,h): return np.zeros((h,w,4))
def put(im,rgb,a):
    a=np.clip(a,0,1); rgb=np.asarray(rgb); rgb=rgb if rgb.ndim==3 else rgb[None,None,:]
    A=a+im[...,3]*(1-a)
    im[...,:3]=np.where(A[...,None]>1e-5,(rgb*a[...,None]+im[...,:3]*(im[...,3]*(1-a))[...,None])/np.maximum(A,1e-5)[...,None],rgb); im[...,3]=A
def console(name,metal,trim,lightc,w=256,h=256,c=(30,30,30,30),seed=1):
    x,y=G(w,h); d=cham(x,y,4,4,w-4,h-4,c); im=comp(w,h); m=hexc(metal)
    put(im,np.zeros(3),np.exp(-np.maximum(d,0)/3)*.6*(d<4))
    br=noise(h,w,9,.6,seed)*.022+noise(h,w,22,22,seed+1)*.02
    put(im,m[None,None,:]*(1.12-.34*y/h+br)[...,None],cv(d))
    lit=np.clip(1-y/h,0,1)
    put(im,m*2.6+.06,band(d,-3,0)*(.25+.6*lit)); put(im,np.zeros(3),band(d,-3,0)*(1-lit)*.55)
    put(im,hexc("020408"),band(d,-6,-3.6)*.85)
    put(im,m*1.9+.03,band(d,-7.4,-6)*(.25+.45*lit))
    put(im,hexc("04080e"),cv(d+15)*.62); put(im,np.zeros(3),band(d,-24,-15)*np.clip((d+24)/9,0,1)*.5)
    put(im,hexc(trim),band(d,-16.2,-15)*.5)
    for k,(u,v) in enumerate(((x,y),(w-x,y),(w-x,h-y),(x,h-y))):
        if c[k]<16: continue
        q=(u+v)*.7071-(c[k]+8)*.7071; s=abs((u-v)*.7071)
        put(im,hexc(lightc),np.exp(-np.maximum(abs(q-10)-1.4,0)/2.2)*np.clip((c[k]*.62-s)/3,0,1)*.95)
    png(OUT/f"{name}.png",im)
def bar(name,metal,trim,w=128,h=512):
    """the bottom bar: one piece of dark steel from edge to edge, lit along its upper rim"""
    x,y=G(w,h); im=comp(w,h); m=hexc(metal); im[...,3]=1
    im[...,:3]=np.clip(m[None,None,:]*(.92-.42*y/h+noise(h,w,9,.7,4)*.02)[...,None],0,1)
    put(im,np.zeros(3),cv(y-2)); put(im,m*2.4+.05,cv(abs(y-3.4)-1.1)*.9); put(im,hexc("020408"),cv(abs(y-5.6)-.8)*.8); put(im,hexc(trim),cv(abs(y-7.4)-.7)*.55)
    png(OUT/f"{name}.png",im)
def inset(name,metal,trim,w=128,h=128,c=14):
    """a window cut into the bar: bevelled lip, thin trim, dark glass"""
    x,y=G(w,h); d=cham(x,y,2,2,w-2,h-2,(c,)*4); im=comp(w,h); m=hexc(metal); lit=y/h
    put(im,np.zeros(3),np.exp(-np.maximum(d,0)/1.3)*.55*(d<3))
    put(im,hexc("060a10")[None,None,:]*(1.25-.5*y/h)[...,None],cv(d))
    put(im,m*2.1+.04,band(d,-1.6,0)*(.10+.75*lit)); put(im,np.zeros(3),band(d,-1.6,0)*(1-lit)*.7)
    put(im,np.zeros(3),band(d,-16,-1.6)*np.clip((d+16)/14,0,1)**2*.55)
    put(im,hexc(trim),band(d,-3.6,-2.2)*.42)
    png(OUT/f"{name}.png",im)
def glass(name,fill,edge,w=96,h=96,c=(14,14,14,14),a=.9,edgea=.8,shade=.25,inner=0,top=0):
    x,y=G(w,h); d=cham(x,y,2,2,w-2,h-2,c); im=comp(w,h); f=hexc(fill)
    put(im,f[None,None,:]*(1+shade*(1-2*y/h))[...,None],cv(d)*a)
    if inner: put(im,np.zeros(3),cv(d)*np.clip((d+inner)/inner,0,1)**2*.6)
    put(im,hexc(edge),band(d,-2,0)*edgea)
    if top: put(im,np.ones(3),cv(d+2)*np.exp(-np.maximum(y-3,0)/top)*.10)
    png(OUT/f"{name}.png",im)
def frame(name,edge,glowc=None,w=96,h=96,cut=9,thick=3,ga=.0,tint=None):
    """rim drawn over a square icon; the corners outside the cut are dark"""
    x,y=G(w,h); d=cham(x,y,2,2,w-2,h-2,(cut,)*4); im=comp(w,h)
    put(im,hexc("05080d"),np.clip(cv(-d+1),0,1)*.9)
    if tint: put(im,hexc(tint[0]),cv(d)*tint[1])
    lit=np.clip(1-y/h,0,1)
    put(im,np.zeros(3),band(d,-thick-2,-thick)*.7)
    if glowc: put(im,hexc(glowc),cv(d)*np.exp((np.minimum(d,0)+thick)/9)*ga)
    put(im,np.clip(hexc(edge)[None,None,:]*(.62+.75*lit)[...,None],0,1),band(d,-thick,0))
    put(im,np.zeros(3),band(d,0,1.4)*.9)
    png(OUT/f"{name}.png",im)
def slot(name,metal,seam,sa=1.,glowc=None,ga=0.,tint=None,tabs=None,press=0,w=96,cut=11):
    """Command button rim: a milled steel bezel, a groove, a seam of light and four corner clasps. Drawn over the picture."""
    x,y=G(w,w); d=cham(x,y,1.5,1.5,w-1.5,w-1.5,(cut,)*4); im=comp(w,w); m=hexc(metal)
    put(im,hexc("04070b"),cv(-d-.5)*cv(d-3)*.95)
    if tint: put(im,hexc(tint[0]),cv(d)*tint[1])
    put(im,np.zeros(3),cv(d)*np.exp(np.minimum(d+8,0)/5.5)*.55)                      # the picture lies deeper than the rim
    if glowc: put(im,hexc(glowc),cv(d)*np.exp(np.minimum(d+7,0)/8)*ga)
    gy,gx=np.gradient(d); lit=np.clip(-(gx*.45+gy*.89),-1,1)*(-1 if press else 1)       # light from above and a little left
    prof=np.clip((-d)/5.5,0,1); bev=np.where(prof<.5,lit,-lit*.55)
    put(im,np.clip(m[None,None,:]*(1.0+.75*bev+.18*(1-2*y/w))[...,None]+.05*np.clip(bev,0,1)[...,None],0,1),band(d,-5.5,-.6))
    put(im,np.zeros(3),band(d,-.6,1)*.95); put(im,hexc("020407"),band(d,-7,-5.5)*.9)
    put(im,hexc(seam),band(d,-8.4,-7)*sa)
    for a,b in ((x,y),(w-x,y),(w-x,w-y),(x,w-y)):                                        # clasps
        q=(a+b)*.7071-(cut+3)*.7071; t=abs((a-b)*.7071); k=cv(t-9)*cv(abs(q-4.6)-3.4)
        put(im,np.clip(m*(1.5 if b is y and not press else 1.05)+.04,0,1),k); put(im,hexc(tabs or seam),cv(t-5.5)*cv(abs(q-5.2)-1.0)*(1 if tabs else sa))
    png(OUT/f"{name}.png",im)
def button(name,fill,edge,accent,w=160,h=80,glowa=0,cut=18):
    x,y=G(w,h); d=cham(x,y,3,3,w-3,h-3,(0,cut,0,cut)); im=comp(w,h); f=hexc(fill)
    put(im,np.zeros(3),np.exp(-np.maximum(d,0)/1.6)*.5*(d<3))
    put(im,f[None,None,:]*(1.35-.7*y/h+noise(h,w,14,.5,5)*.03)[...,None],cv(d))
    if glowa: put(im,hexc(accent),cv(d)*np.exp(-x/46)*glowa); put(im,hexc(accent),cv(d)*np.exp(-(h-y)/9)*glowa*.5)
    put(im,np.ones(3),cv(abs(y-6)-1)*cv(d+3)*.12)
    put(im,hexc(edge),band(d,-2,0)*.9)
    put(im,hexc(accent),cv(d+2)*cv(x-10))
    png(OUT/f"{name}.png",im)
def simple():
    w,h=32,32; x,y=G(w,h); im=comp(w,h); d=cham(x,y,1,1,w-1,h-1,(4,)*4)
    put(im,hexc("020407"),cv(d)*.92); put(im,hexc("4a5b6b"),band(d,-1.5,0)*.7); png(OUT/"trough.png",im)
    im=comp(w,h); g=(.62+.55*np.exp(-((y-8)/6)**2)-.18*(y/h))[...,None]; im[...,:3]=np.clip(g,0,1); im[...,3]=1; png(OUT/"fill.png",im)
    n=256; x,y=G(n,n); u,v=(x/n-.5)*2,(y/n-.5)*2; r=(abs(u)**3+abs(v)**3)**(1/3)
    im=comp(n,n); im[...,:3]=1; im[...,3]=np.clip((r-.78)/.48,0,1)**1.8; png(OUT/"vignette.png",im)
    im=comp(n,n); im[...,:3]=1; im[...,3]=np.clip(1-np.hypot(u,v),0,1)**2; png(OUT/"glow.png",im)
    im=np.ones((8,256,4)); im[...,3]=np.clip(1-np.linspace(0,1,256)**1.6,0,1); png(OUT/"fade.png",im)
    im=np.ones((256,8,4)); im[...,3]=(np.linspace(0,1,256)**1.5)[:,None]; png(OUT/"rise.png",im)
    im=np.ones((4,256,4)); im[...,3]=np.clip(1-abs(np.linspace(-1,1,256)),0,1)**.8; png(OUT/"divider.png",im)
def logo():
    H,Wd=300,2100; x,y=G(Wd,H); d=np.full((H,Wd),1e9); T=17
    def seg(ax,ay,bx,by):
        dx,dy=bx-ax,by-ay; ln=np.hypot(dx,dy); dx/=ln;dy/=ln
        u=abs((x-ax)*dx+(y-ay)*dy-ln/2)-ln/2; v=abs(-(x-ax)*dy+(y-ay)*dx)
        return np.maximum(np.maximum(u,v),(u+v)*.76)-T
    t,b,m=62,238,150
    L={"N":(150,[(0,b,0,t),(0,t,150,b),(150,b,150,t)]),"I":(0,[(0,t,0,b)]),"G":(150,[(150,t,30,t),(30,t,0,t+30),(0,t+30,0,b-30),(0,b-30,30,b),(30,b,150,b),(150,b,150,m+8),(150,m+8,88,m+8)]),
       "H":(150,[(0,t,0,b),(150,t,150,b),(0,m,150,m)]),"T":(160,[(0,t,160,t),(80,t,80,b)]),"F":(136,[(0,b,0,t),(0,t,136,t),(0,m,108,m)]),"A":(170,[(0,b,72,t),(72,t,98,t),(98,t,170,b),(36,m+36,134,m+36)]),"L":(128,[(0,t,0,b),(0,b,128,b)])}
    cx=60
    for ch in "NIGHTFALL":
        wd,S=L[ch]
        for s in S: d=np.minimum(d,seg(cx+s[0],s[1],cx+s[2],s[3]))
        cx+=wd+76
    Wu=int(cx-76+60); print("logo",Wu,H)
    x,y,d=x[:,:Wu],y[:,:Wu],d[:,:Wu]; im=comp(Wu,H)
    f=x/Wu; hue=hexc("28d8ff")[None,None,:]*(1-f)[...,None]+hexc("ff5a24")[None,None,:]*f[...,None]
    put(im,hue,np.exp(-np.maximum(d,0)/16)*.42*np.clip(np.minimum(np.minimum(y,H-y),np.minimum(x,Wu-x))/40,0,1)); put(im,hexc("03060b"),cv(d-4)*.95)
    hh=blur(np.clip(-d/9,0,1)*9,1.0); gy,gx=np.gradient(hh); ln=np.sqrt(gx*gx+gy*gy+1); dif=np.clip((gx*.35+gy*.75+.6)/ln,0,1.2)
    met=(.30+.75*dif+.16*np.clip(1-(y-62)/176,0,1)+noise(H,Wu,30,.6,3)*.02)*np.where(y<150,1.0,.80)
    put(im,np.clip(np.stack([met*q for q in (.86,.93,1.0)],-1),0,1),cv(d)); put(im,hue,band(d,-1.8,0)*.55); put(im,hue,cv(abs(y-150)-1.4)*cv(d+4)*.9)
    png(OUT/"logo.png",im)
if __name__=="__main__":
    P=("31414f","2f8f9c","46efff"); Q=("3a3230","a04a28","ff7a30")

    bar("bar_probe","2c3945","2f8f9c"); bar("bar_hunter","37302f","a04a28"); inset("inset_probe","31414f","2f8f9c"); inset("inset_hunter","3a3230","a04a28")
    console("top_probe",*P,w=192,h=96,c=(0,0,26,26),seed=3); console("top_hunter",*Q,w=192,h=96,c=(0,0,26,26),seed=9)
    glass("well","050a11","22313f",inner=16,a=.95,edgea=1,shade=.1); glass("tip","0a121b","4a6a80",a=.965,shade=.35,top=10)
    glass("menu","070d15","2c4658",w=128,h=128,c=(0,28,0,28),a=.90,shade=.3,top=14)
    glass("tag","0c1722","3a5468",w=64,h=48,c=(8,0,8,0),a=.92); glass("tag_on","3a2408","ffb03c",w=64,h=48,c=(8,0,8,0),a=.95)
    glass("alert","2a0a08","ff5038",w=96,h=64,c=(0,14,0,14),a=.9)
    slot("slot","4c6474","2fb4c8",.55); slot("slot_hover","86aabc","8ef0ff",1,"46dcff",.50,tabs="e0fcff"); slot("slot_on","c89030","ffd060",1,"ff9a20",.62,tabs="fff0b0")
    slot("slot_off","2c363e","3a4a54",.6,tint=("06090d",.16)); slot("slot_empty","1c252c","101a20",.8,tint=("05080c",.94)); slot("slot_down","6a8c9c","ffffff",1,"46dcff",.38,tint=("000000",.28),press=1)
    slot("slot_ready","d8f4ff","ffffff",1,"a0ecff",.85,tabs="ffffff")          # one flash when a power is back: fade it out over .4 s
    button("btn","14202c","3b5264","2fc4d8"); button("btn_hover","1d3a4a","7fe6f6","6ff4ff",glowa=.55); button("btn_down","0d1c26","7fe6f6","ffffff",glowa=.35)
    button("btn_on","3a2a12","ffbe50","ffb030",glowa=.45); button("btn_off","0e141b","25303a","2a3640")
    button("btn_red","2a1210","8a3a28","ff5a30"); button("btn_red_hover","4a1c14","ff9a78","ff7a48",glowa=.55)
    if not os.environ.get('NF_OUT'): simple(); logo()
