"""White nine-slice parts of the menu, tinted and layered by MenuKit.cs -> Resources/Panels/m_*.png. 2 px per HUD unit."""
import numpy as np
import pathlib,zlib,struct
OUT=pathlib.Path(__file__).resolve().parents[2]/"Assets/Hunt/Resources/Panels"
def png(name,img):
    a=(np.clip(img,0,1)*255+.5).astype(np.uint8); h,w,c=a.shape
    raw=np.concatenate([np.zeros((h,1),np.uint8),a.reshape(h,-1)],1).tobytes()
    ch=lambda t,d:struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d))
    (OUT/(name+".png")).write_bytes(b"\x89PNG\r\n\x1a\n"+ch(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+ch(b"IDAT",zlib.compress(raw,7))+ch(b"IEND",b""))
def G(w,h): return np.meshgrid(np.arange(w)+.5,np.arange(h)+.5)
def cham(x,y,x0,y0,x1,y1,c):
    d=np.maximum(np.maximum(x0-x,x-x1),np.maximum(y0-y,y-y1))
    for k,(u,v) in zip(c,((x-x0,y-y0),(x1-x,y-y0),(x1-x,y1-y),(x-x0,y1-y))): d=np.maximum(d,(k-u-v)*.70710678)
    return d
cv=lambda d:np.clip(.5-d,0,1)
def white(a,l=1): return np.stack([np.ones_like(a)*l]*3+[a],-1)
W=96; x,y=G(W,W); C=(20,0,20,0)
d=cham(x,y,4,4,W-4,W-4,C)
png("m_fill",white(cv(d)))
png("m_edge",white(cv(d)*(1-cv(d+2.0))))
# Light that gathers along the rim: strong at the line, soft inwards.
png("m_rim",white(cv(d)*np.clip(1+d/22,0,1)**2.2))
W=160; x,y=G(W,W); d=cham(x,y,44,44,W-44,W-44,C)
png("m_halo",white(np.where(d>0,np.exp(-np.maximum(d,0)/11)*np.clip(1-d/42,0,1),0)))
# A key cap: dark bevelled block with a lighter dish.
W=64; x,y=G(W,W); r=lambda x0,y0,x1,y1,q:np.hypot(np.maximum(np.maximum(x0+q-x,x-x1+q),0),np.maximum(np.maximum(y0+q-y,y-y1+q),0))-q
im=np.zeros((W,W,4))
def put(c,a):
    c=np.asarray(c,float); c=c if c.ndim==3 else c[None,None]; a=np.clip(a,0,1); A=a+im[...,3]*(1-a)
    im[...,:3]=(c*a[...,None]+im[...,:3]*(im[...,3]*(1-a))[...,None])/np.maximum(A,1e-5)[...,None]; im[...,3]=A
o=r(2,2,W-2,W-1,9); t=r(8,5,W-8,W-14,7)
put([0,0,0],cv(o)); put(np.array([.085,.125,.155])[None,None]*(1.25-.75*y/W)[...,None],cv(o+1.6)); put([.38,.50,.56],cv(o+1.6)*(1-cv(o+3))*(.75-.6*y/W))
put([.0,.01,.015],cv(t-1.2)*.55); put(np.array([.15,.205,.24])[None,None]*(1.22-.45*y/W)[...,None],cv(t)); put([.62,.78,.84],cv(t)*(1-cv(t+1.4))*(.62-.55*y/W))
png("m_cap",im)
# Selected marker: a slim blade.
w,h=24,64; x,y=G(w,h); q=np.abs(x-12)/9+np.abs(y-32)/30; core=np.clip((1-q)*7,0,1); png("m_mark",white(np.clip(core+np.exp(-np.maximum(q-1,0)*9)*.35*np.clip((1.9-q)*2,0,1)*(core<1),0,1)))
# Tick and check box.
w=48; x,y=G(w,w)
def seg(ax,ay,bx,by):
    dx,dy=bx-ax,by-ay; t=np.clip(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy),0,1); return np.hypot(x-ax-t*dx,y-ay-t*dy)
png("m_tick",white(cv(np.minimum(seg(11,25,20,34),seg(20,34,38,13))-3)))
png("m_arrow",white(cv(np.minimum(seg(17,9,32,24),seg(32,24,17,39))-2.2)))
# Reset: an arrow that runs back round.
w=64; x,y=G(w,w); r=np.hypot(x-32,y-34); ang=np.degrees(np.arctan2(-(y-34),x-32))%360
arc=np.where((ang<128)|(ang>172),abs(r-19)-3.4,9.); c0=np.radians(128); hx,hy=32+19*np.cos(c0),34-19*np.sin(c0)
d=np.array([-np.sin(c0),-np.cos(c0)]); u=(x-hx)*d[0]+(y-hy)*d[1]; v=abs(-(x-hx)*d[1]+(y-hy)*d[0]); head=np.maximum(v*.80+u*.62-9,-u-3)
png("m_undo",white(cv(np.minimum(arc,head))))
