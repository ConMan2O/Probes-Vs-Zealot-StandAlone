"""raw bakes -> BaseColor, Normal, Mask (metal, occlusion, -, smoothness), Emission. python maps.py outdir [size]"""
import sys,numpy as np,zlib,struct,json,time
G=__import__('os').path.dirname(__import__('os').path.abspath(__file__)).replace(chr(92),'/')
def png(path,a):
    h,w,c=a.shape; a=a[::-1]; f=np.zeros((h,w*c+1),np.uint8); b=a.reshape(h,-1).astype(np.int16); up=b.copy(); up[1:]-=b[:-1]; f[:,0]=2; f[:,1:]=(up&255).astype(np.uint8)
    k=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)); open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+k(b'IHDR',struct.pack('>IIBBBBB',w,h,8,{3:2,4:6}[c],0,0,0))+k(b'IDAT',zlib.compress(f.tobytes(),6))+k(b'IEND',b''))
srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.power(np.maximum(x,1e-8),1/2.4)-.055); u8=lambda x:(np.clip(x,0,1)*255+.5).astype(np.uint8)
def raw():
    A=np.load(G+'/raw_a.npz'); B=np.load(G+'/raw_b.npz'); R={}
    for k in 'CPEIN':
        a,b=A[k],B[k]; R[k]=np.where(a[...,3:]>0,a,b).astype(np.float32)
    R['E']=halo(R); return R
def box(x,r):
    for a in(0,1):
        c=np.cumsum(np.pad(x,[(r+1,r) if i==a else (0,0) for i in range(x.ndim)]),a,dtype=np.float64); x=((np.take(c,range(2*r+1,c.shape[a]),a)-np.take(c,range(0,c.shape[a]-2*r-1),a))/(2*r+1)).astype(np.float32)
    return x
def halo(R):
    """small lights would vanish from the game camera: lenses, furnace and seams carry a slightly wider glow"""
    ids=json.load(open(G+'/ids.json')); I=np.rint(R['I'][...,0]*64); E=R['E'].copy(); e=np.clip(E[...,:3],0,3)
    q=np.isin(I,[ids[n] for n in 'glow coal'.split() if n in ids])&(R['C'][...,3]>0); h=box(box(e*q[...,None],5),5); E[...,:3]=np.where(q[...,None],np.maximum(E[...,:3],h*1.5),E[...,:3]); return E
def fill(c,m):
    """grow the islands over the gaps, coarse to fine, so no mip level picks up black"""
    P=[(c*m[...,None],m.astype(np.float32))]
    while P[-1][0].shape[0]>4:
        x,w=P[-1]; h=x.shape[0]//2; P.append((x.reshape(h,2,h,2,-1).sum((1,3)),w.reshape(h,2,h,2).sum((1,3)))); q=np.maximum(P[-1][1],1e-6); P[-1]=(P[-1][0]/q[...,None]*(P[-1][1]>0)[...,None],(P[-1][1]>0).astype(np.float32))
    o=P[-1][0]
    for x,w in P[-2::-1]: o=np.where(w[...,None]>0,x,o.repeat(2,0).repeat(2,1))
    return o
if __name__=='__main__':
    out=sys.argv[1]; name='Hunter_Anvil'; R=raw(); m=R['C'][...,3]>0; print('covered',m.mean()); ids=json.load(open(G+'/ids.json'))
    np.savez_compressed(G+'/id.npz',i=np.where(m,np.rint(R['I'][...,0]*64),0).astype(np.uint8))
    c=np.maximum(R['C'][...,:3],0); lum=np.array([.2126,.7152,.0722]); l=c@lum
    for n,i in ids.items():
        q=(np.rint(R['I'][...,0]*64)==i)&m
        if q.sum()>500: print(n,int(q.sum()),'lum %.4f'%l[q].mean(),'rough %.2f'%R['P'][...,1][q].mean(),'metal %.2f'%R['P'][...,0][q].mean(),'ao %.2f'%R['P'][...,2][q].mean())
    GAIN=float(sys.argv[2]) if len(sys.argv)>2 else 1.9     # Unity shows this steel darker than the studio
    I=np.rint(R['I'][...,0]*64); paint=np.isin(I,[ids[n] for n in ('olive','olive2')]); g=np.where(paint,GAIN*.74,GAIN)*np.where(I==ids['blade'],.42,1); c=c*g[...,None]
    l=(c@lum)[...,None]; c=np.where(paint[...,None],l+(c-l)*.80,c); k=.15; w=np.where(l>k,(k+(1-np.exp(-(l-k)/.22))*.17)/np.maximum(l,1e-6),1); c=c*w       # paint a little greyer, bare edges never white
    png(f'{out}/{name}_BaseColor.png',u8(srgb(fill(np.clip(c,0,1),m))))
    n=R['N'][...,:3]*2-1; bad=(np.abs(n).sum(-1)<.05)|(n[...,2]<.02); n[bad]=(0,0,1); n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-5); print('steep normals',(bad&m).mean()/m.mean()); png(f'{out}/{name}_Normal.png',u8(fill(n,m)*.5+.5))
    p=R['P']; png(f'{out}/{name}_Mask.png',u8(fill(np.stack([p[...,0],p[...,2],np.zeros_like(p[...,0]),(1-p[...,1])*.84],-1),m)))
    e=np.maximum(R['E'][...,:3],0); print('emission max',e.max()); png(f'{out}/{name}_Emission.png',u8(srgb(fill(np.clip(e/1.5,0,1),m))[::1]))
