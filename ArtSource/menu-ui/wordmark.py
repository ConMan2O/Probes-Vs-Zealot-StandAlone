"""Stencilled steel words in the game's own typeface -> Resources/Panels: wordmark, victory, defeat, each with a _hot twin (the lit version the glint shows). numpy + scipy."""
import numpy as np,pathlib,sys,zlib,struct
from scipy.ndimage import gaussian_filter as blur,distance_transform_edt as edt
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent)); import typeface
OUT=pathlib.Path(__file__).resolve().parents[2]/"Assets/Hunt/Resources/Panels"
def png(path,img):
    a=(np.clip(img,0,1)*255+.5).astype(np.uint8); h,w,c=a.shape
    raw=np.concatenate([np.zeros((h,1),np.uint8),a.reshape(h,-1)],1).tobytes()
    ch=lambda t,d:struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d))
    open(path,"wb").write(b"\x89PNG\r\n\x1a\n"+ch(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6 if c==4 else 2,0,0,0))+ch(b"IDAT",zlib.compress(raw,7))+ch(b"IEND",b""))
FACE=typeface.Cut("Word","Regular",s=128,t=106,W=1.03,side=30,weight=800); typeface.draw(FACE)
CAPPX,H,BASE,PAD=200,352,88,46
smooth=lambda a,b,q:(lambda t:t*t*(3-2*t))(np.clip((q-a)/(b-a),0,1))
def make(word,name,top,low,glow,seed,view=None):
    SS=3; k=CAPPX/typeface.CAP*SS; x=PAD*SS; put=[]
    for c in word:
        adv,cs=FACE.glyphs[c]; put+=[[(px*k+x,(H-BASE)*SS-py*k) for px,py in q] for q in cs]; x+=adv*k
    W=int(np.ceil(x/SS))+PAD; W+=W%2; X,Y=np.meshgrid(np.arange(W*SS)+.5,np.arange(H*SS)+.5); wind=np.zeros(X.shape,np.int16)
    for q in put:                                                     # non-zero winding, so overlapping strokes stay solid
        y0,y1=int(min(p[1] for p in q))-1,int(max(p[1] for p in q))+2; x0,x1=int(min(p[0] for p in q))-1,int(max(p[0] for p in q))+2
        xx,yy=X[y0:y1,x0:x1],Y[y0:y1,x0:x1]; w=wind[y0:y1,x0:x1]
        for (ax,ay),(bx,by) in zip(q,q[1:]+q[:1]):
            if ay==by: continue
            hit=(xx<(bx-ax)*(yy-ay)/(by-ay)+ax); w+=np.where((ay<=yy)&(yy<by)&hit,1,0).astype(np.int16); w-=np.where((by<=yy)&(yy<ay)&hit,1,0).astype(np.int16)
    m=wind!=0; rng=np.random.default_rng(seed)
    def noise(sx,sy=None): n=blur(rng.normal(size=(H,W)).astype(np.float32),(sy or sx,sx),mode="wrap"); n/=n.std(); return np.kron(n,np.ones((SS,SS),np.float32))
    cloud=noise(26)*.6+noise(9)*.4; fine=noise(1.3); drip=noise(2.2,34)
    # chips bite into the edges where the metal is tired
    din=edt(m)/SS; bite=np.clip(noise(2.6)*.8+cloud*.8-1.15,0,3)*2.0; m&=din>bite; din=edt(m)/SS; dout=edt(~m)/SS
    soft=blur(np.minimum(din,5.5),1.3*SS); gy,gx=np.gradient(soft*SS); nx,ny=-gx,-gy; nz=np.full(nx.shape,1.35); l=np.sqrt(nx*nx+ny*ny+nz*nz); nx/=l; ny/=l; nz/=l
    v=np.clip(((H-BASE)*SS-Y)/(CAPPX*SS),0,1); t=np.clip((X-PAD*SS)/(x-PAD*SS),0,1)
    mix=lambda a,b,q:np.asarray(a)[None,None]*(1-q[...,None])+np.asarray(b)[None,None]*q[...,None]
    rgb=mix(low,top,smooth(-.05,.85,v)); light=np.clip(nx*-.35-ny*-.80*-1+nz*.75,0,1.6)       # ny grows downwards: the sky lights upper edges
    rgb=rgb*(.34+.78*light)[...,None]
    grime=smooth(.15,1.7,cloud*.8+drip*.55-.9*(v-.35)); rgb*=(1-.50*grime)[...,None]; rgb*=(1+.030*fine)[...,None]
    pit=smooth(2.5,3.2,noise(1.1)+cloud*.55); rgb*=(1-.45*pit)[...,None]
    for _ in range(int(W/22)):                                       # a few long scratches
        cx,cy,a,ln=rng.uniform(0,W*SS),rng.uniform((H-BASE-CAPPX)*SS,(H-BASE)*SS),rng.normal(-.5,.28),rng.uniform(20,90)*SS; dx,dy=np.cos(a),np.sin(a); u=(X-cx)*dx+(Y-cy)*dy; d=np.abs(-(X-cx)*dy+(Y-cy)*dx); q=np.exp(-(d/(.42*SS))**2)*np.clip(1-np.abs(u)/ln,0,1); rgb*=(1+q*rng.choice([-.42,.26]))[...,None]
    down=lambda a:a.reshape(H,SS,W,SS,*a.shape[2:]).mean((1,3)); a=down(m.astype(np.float32)); face=down(rgb*m[...,None])/np.maximum(a,1e-4)[...,None]; d=down(dout.astype(np.float32))
    im=np.zeros((H,W,4)); im[...,:3]=np.asarray(glow)*.5
    def over(c,q): q=np.clip(q,0,1); A=q+im[...,3]*(1-q); im[...,:3]=np.where(A[...,None]>1e-5,(np.asarray(c)*q[...,None]+im[...,:3]*(im[...,3]*(1-q))[...,None])/np.maximum(A,1e-5)[...,None],im[...,:3]); im[...,3]=A
    over([.0,.004,.008],np.exp(-(d/15)**1.3)*.50); over([.0,.003,.006],blur(np.roll(a,5,0),4)*.75); over(face,a); png(OUT/(name+".png"),im)
    hot=np.zeros((H,W,4)); hot[...,:3]=np.asarray(glow)*.45+.55; hot[...,3]=np.clip(a*(.35+.65*down((light*m).astype(np.float32)))+blur(a,8)*.35*(1-a),0,1); png(OUT/(name+"_hot.png"),hot)
    if view: bg=np.array([.02,.045,.065])[None,None]*np.ones((H,W,1)); png(view,bg*(1-im[...,3:])+im[...,:3]*im[...,3:])
    print(name,W,H)
if __name__=="__main__":
    v=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else None
    make("NIGHTFALL","wordmark",[.98,.95,.90],[.60,.57,.54],[1,.42,.16],3,v and v/"w.png")
    make("VICTORY","victory",[1,.88,.62],[.62,.45,.22],[1,.72,.30],5,v and v/"v.png")
    make("DEFEAT","defeat",[.86,.36,.26],[.42,.11,.08],[1,.25,.12],8,v and v/"d.png")
