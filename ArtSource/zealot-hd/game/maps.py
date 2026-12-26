"""raw bakes -> BaseColor, Normal, Mask (metal, occlusion, -, smoothness), Emission. python maps.py outdir [size]"""
import sys,numpy as np,zlib,struct,json,time
G=__import__('os').path.dirname(__import__('os').path.abspath(__file__)).replace(chr(92),'/')
def png(path,a):
    h,w,c=a.shape; a=a[::-1]; f=np.zeros((h,w*c+1),np.uint8); b=a.reshape(h,-1).astype(np.int16); up=b.copy(); up[1:]-=b[:-1]; f[:,0]=2; f[:,1:]=(up&255).astype(np.uint8)
    k=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)); open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+k(b'IHDR',struct.pack('>IIBBBBB',w,h,8,{3:2,4:6}[c],0,0,0))+k(b'IDAT',zlib.compress(f.tobytes(),6))+k(b'IEND',b''))
srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.power(np.maximum(x,1e-8),1/2.4)-.055); u8=lambda x:(np.clip(x,0,1)*255+.5).astype(np.uint8)
HEAT=(.50,.30,.24)      # hotter than this and the screen turns every colour into white
def raw():
    A=np.load(G+'/raw_a.npz'); B=np.load(G+'/raw_b.npz'); R={}
    for k in 'CPEIN':
        a,b=A[k],B[k]; R[k]=np.where(a[...,3:]>0,a,b).astype(np.float32)
    R['E']=halo(R); seams(R); R['E'][...,:3]=np.minimum(R['E'][...,:3],1.5)*np.array(HEAT,np.float32); return R
def box(x,r):
    for a in(0,1):
        c=np.cumsum(np.pad(x,[(r+1,r) if i==a else (0,0) for i in range(x.ndim)]),a,dtype=np.float64); x=((np.take(c,range(2*r+1,c.shape[a]),a)-np.take(c,range(0,c.shape[a]-2*r-1),a))/(2*r+1)).astype(np.float32)
    return x
def halo(R):
    """the burning lines are hair thin: from the game camera they would vanish, so the blades and the visor carry a wider glow"""
    ids=json.load(open(G+'/ids.json')); I=np.rint(R['I'][...,0]*64); E=R['E'].copy(); e=np.clip(E[...,:3],0,3)
    for pat,rad,gain in(('sword_flat sword_core blade',9,2.6),('helm_burn helm_black helm_steel2 glow',7,2.0)):
        q=np.isin(I,[ids[n] for n in pat.split() if n in ids])&(R['C'][...,3]>0); h=box(box(e*q[...,None],rad),rad); E[...,:3]=np.where(q[...,None],np.maximum(E[...,:3],h*gain),E[...,:3])
    # the blades: heat runs through the whole flat, strongest along the split, steel stays cold at the edge (blade.npz: length, width of every texel)
    b=np.load(G+'/blade.npz'); n=I.shape[0]; X=np.full(I.shape,np.nan,np.float32); Y=X.copy()
    for p,u in zip(b['p'],b['uv']*n-.5):
        lo=np.floor(u.min(0)).astype(int); hi=np.ceil(u.max(0)).astype(int)+1; x,y=np.meshgrid(np.arange(lo[0],hi[0]),np.arange(lo[1],hi[1])); d=(u[1,1]-u[2,1])*(u[0,0]-u[2,0])+(u[2,0]-u[1,0])*(u[0,1]-u[2,1])
        if abs(d)<1e-9: continue
        k=((u[1,1]-u[2,1])*(x-u[2,0])+(u[2,0]-u[1,0])*(y-u[2,1]))/d; l=((u[2,1]-u[0,1])*(x-u[2,0])+(u[0,0]-u[2,0])*(y-u[2,1]))/d; w=1-k-l; q=(k>-.05)&(l>-.05)&(w>-.05)
        X[y[q],x[q]]=(k*p[0,0]+l*p[1,0]+w*p[2,0])[q]; Y[y[q],x[q]]=(k*p[0,1]+l*p[1,1]+w*p[2,1])[q]
    q=np.isfinite(X)&(I!=ids['sword_edge'])&(R['C'][...,3]>0); x=X[q]; W=np.interp(x,[-.56,-.45,0,.3,.5,.55],[.040,.041,.031,.022,.011,.008]); g=np.exp(-(Y[q]/(W*.29))**2)*np.clip((x+.53)/.07,0,1); core=np.exp(-(Y[q]/(W*.13))**2)*np.clip((x+.53)/.07,0,1)
    E[...,:3][q]=np.maximum(E[...,:3][q],g[:,None]*np.array([1.5,.10,.02],np.float32)+core[:,None]*np.array([1.5,.75,.28],np.float32)); print('blade texels',int(q.sum())); return E
def smooth(X,r=9):
    """the path without the ripple of the flutes below it"""
    k=np.exp(-(np.arange(-2*r,2*r+1)/r)**2); k/=k.sum(); a=2*X[0]-X[2*r:0:-1]; b=2*X[-1]-X[-2:-2*r-2:-1]; Y=np.concatenate([a,X,b]); return np.stack([np.convolve(Y[:,i],k,'valid') for i in range(3)],1).astype(np.float32)
def seams(R):
    """the light seams over chest, arms and legs (lines.npz): a burning line in a dark bed, wide enough for the game camera"""
    z=np.load(G+'/lines.npz'); E,C=R['E'],R['C']; n=E.shape[0]; ids=json.load(open(G+'/ids.json')); I=np.rint(R['I'][...,0]*64); metal=np.isin(I,[i for k,i in ids.items() if not k.startswith(('leather','cloth','cape','suit','rubber','sword','blade','helm'))])&(C[...,3]>0); total=0
    for i in range(int(z['n'])):
        X,N,dash=smooth(z[f'x{i}']),z[f'n{i}'],int(z[f'd{i}']); D=np.full((n,n),1.,np.float32) if i==0 else D; D[:]=1; F=np.zeros((n,n),np.float32) if i==0 else F
        for p,u in zip(z[f'p{i}'],z[f'u{i}']*n-.5):
            lo=np.maximum(np.floor(u.min(0)).astype(int)-1,0); hi=np.minimum(np.ceil(u.max(0)).astype(int)+2,n); x,y=np.meshgrid(np.arange(lo[0],hi[0]),np.arange(lo[1],hi[1])); d=(u[1,1]-u[2,1])*(u[0,0]-u[2,0])+(u[2,0]-u[1,0])*(u[0,1]-u[2,1])
            if abs(d)<1e-9: continue
            k=((u[1,1]-u[2,1])*(x-u[2,0])+(u[2,0]-u[1,0])*(y-u[2,1]))/d; l=((u[2,1]-u[0,1])*(x-u[2,0])+(u[0,0]-u[2,0])*(y-u[2,1]))/d; w=1-k-l; q=(k>-.02)&(l>-.02)&(w>-.02)
            if not q.any(): continue
            P=k[q][:,None]*p[0]+l[q][:,None]*p[1]+w[q][:,None]*p[2]; v=P[:,None]-X[None]; h=(v*N[None]).sum(2); r=np.sqrt(np.maximum((v**2).sum(2)-h*h,0))+np.where(np.abs(h)>.022,1,0); j=r.argmin(1); D[y[q],x[q]]=np.minimum(D[y[q],x[q]],r[np.arange(len(j)),j]); F[y[q],x[q]]=j/(len(X)-1)
        q=(D<.02)&metal; d=D[q]; t=F[q]; on=np.clip(np.minimum(t,1-t)/.03,0,1)
        if dash: a=np.abs((t*dash)%1-.5); on=on*np.clip((.36-a)/.04,0,1)
        g=np.exp(-(d/.0036)**2)*on; core=np.exp(-(d/.0018)**2)*on; C[...,:3][q]*=(1-.72*np.exp(-(d/.0075)**4))[:,None]; E[...,:3][q]=np.maximum(E[...,:3][q],g[:,None]*np.array([1.5,.10,.02],np.float32)+core[:,None]*np.array([1.5,.75,.28],np.float32)); total+=int((g>.3).sum())
    print('seam texels',total)
def fill(c,m):
    """grow the islands over the gaps, coarse to fine, so no mip level picks up black"""
    P=[(c*m[...,None],m.astype(np.float32))]
    while P[-1][0].shape[0]>4:
        x,w=P[-1]; h=x.shape[0]//2; P.append((x.reshape(h,2,h,2,-1).sum((1,3)),w.reshape(h,2,h,2).sum((1,3)))); q=np.maximum(P[-1][1],1e-6); P[-1]=(P[-1][0]/q[...,None]*(P[-1][1]>0)[...,None],(P[-1][1]>0).astype(np.float32))
    o=P[-1][0]
    for x,w in P[-2::-1]: o=np.where(w[...,None]>0,x,o.repeat(2,0).repeat(2,1))
    return o
if __name__=='__main__':
    out=sys.argv[1]; name='Hunter'; R=raw(); m=R['C'][...,3]>0; print('covered',m.mean()); ids=json.load(open(G+'/ids.json'))
    np.savez_compressed(G+'/id.npz',i=np.where(m,np.rint(R['I'][...,0]*64),0).astype(np.uint8))
    c=np.maximum(R['C'][...,:3],0); lum=np.array([.2126,.7152,.0722]); l=c@lum
    for n,i in ids.items():
        q=(np.rint(R['I'][...,0]*64)==i)&m
        if q.sum()>500: print(n,int(q.sum()),'lum %.4f'%l[q].mean(),'rough %.2f'%R['P'][...,1][q].mean(),'metal %.2f'%R['P'][...,0][q].mean(),'ao %.2f'%R['P'][...,2][q].mean())
    GAIN=float(sys.argv[2]) if len(sys.argv)>2 else 1.9     # Unity shows this steel darker than the studio
    png(f'{out}/{name}_BaseColor.png',u8(srgb(fill(np.clip(c*GAIN,0,1),m))))
    n=R['N'][...,:3]*2-1; bad=(np.abs(n).sum(-1)<.05)|(n[...,2]<.02); n[bad]=(0,0,1); n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-5); print('steep normals',(bad&m).mean()/m.mean()); png(f'{out}/{name}_Normal.png',u8(fill(n,m)*.5+.5))
    p=R['P']; png(f'{out}/{name}_Mask.png',u8(fill(np.stack([p[...,0],p[...,2],np.zeros_like(p[...,0]),(1-p[...,1])*.84],-1),m)))
    e=np.maximum(R['E'][...,:3],0); print('emission max',e.max()); png(f'{out}/{name}_Emission.png',u8(srgb(fill(np.clip(e/1.5,0,1),m))[::1]))
