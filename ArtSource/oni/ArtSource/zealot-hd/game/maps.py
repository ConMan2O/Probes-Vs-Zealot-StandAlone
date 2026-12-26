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
    """the burning lines are hair thin: from the game camera they would vanish, so the blade, the eyes and the small seams carry a wider, weaker glow"""
    ids=json.load(open(G+'/ids.json')); I=np.rint(R['I'][...,0]*128); E=R['E'].copy(); e=np.clip(E[...,:3],0,3)
    BL=('oni_edge','oni_blade','blade')
    for n,i in ids.items():
        q=(I==i)&(R['C'][...,3]>0)
        if q.sum()<50 or e[q].max()<.4: continue
        rad,gain=(10,1.2) if n in BL else (4,.9); h=box(box(e*q[...,None],rad),rad); E[...,:3]=np.where(q[...,None],np.maximum(E[...,:3],h*gain),E[...,:3]); print('glow',n,int(q.sum()),float(e[q].mean()))
    return E
def fill(c,m):
    """grow the islands over the gaps, coarse to fine, so no mip level picks up black"""
    P=[(c*m[...,None],m.astype(np.float32))]
    while P[-1][0].shape[0]>4:
        x,w=P[-1]; h=x.shape[0]//2; P.append((x.reshape(h,2,h,2,-1).sum((1,3)),w.reshape(h,2,h,2).sum((1,3)))); q=np.maximum(P[-1][1],1e-6); P[-1]=(P[-1][0]/q[...,None]*(P[-1][1]>0)[...,None],(P[-1][1]>0).astype(np.float32))
    o=P[-1][0]
    for x,w in P[-2::-1]: o=np.where(w[...,None]>0,x,o.repeat(2,0).repeat(2,1))
    return o
if __name__=='__main__':
    out=sys.argv[1]; name='Hunter_Oni'; R=raw(); m=R['C'][...,3]>0; print('covered',m.mean()); ids=json.load(open(G+'/ids.json'))
    np.savez_compressed(G+'/id.npz',i=np.where(m,np.rint(R['I'][...,0]*128),0).astype(np.uint8))
    c=np.maximum(R['C'][...,:3],0); lum=np.array([.2126,.7152,.0722]); l=c@lum
    for n,i in ids.items():
        q=(np.rint(R['I'][...,0]*128)==i)&m
        if q.sum()>500: print(n,int(q.sum()),'lum %.4f'%l[q].mean(),'rough %.2f'%R['P'][...,1][q].mean(),'metal %.2f'%R['P'][...,0][q].mean(),'ao %.2f'%R['P'][...,2][q].mean())
    GAIN=float(sys.argv[2]) if len(sys.argv)>2 else 1.9     # Unity shows this steel darker than the studio
    TUNE=dict(gunp=(.46,.44,.42),gunp_edge=.6,gunp_t=.7,gunp_t_edge=(.62,.58,.54),gunq=(.64,.60,.56),mechp=(.62,.59,.55),trim=.5,agedb=.7,bronzed=.7,lamew=(.80,.50,.46),lamei=1.4,lamem=1.4,lamer=(1.1,.8,.8),urushi2=.72,lamed=1.4,slatr=1.0,maskred=(1.1,.82,.78),woolk=1.6,woolh=1.3,capewool=1.4,capefray=.55,capered=1.3,ropeh=1.0,silkrope=.95,silk=1.1,gun2=1.5,mechd=1.5,soot=1.4,shik=1.8,ironk=1.2,oni_blade=1.25)     # the reds stay lacquer dark, cords stay dull grey, black cloth does not drown
    for n,k in TUNE.items():
        if n in ids: c[np.rint(R['I'][...,0]*128)==ids[n]]*=np.array(k)     # one number, or red green blue
    # the blade is a thin closed body: the occlusion rays start inside it. Give it plain values
    q=np.isin(np.rint(R['I'][...,0]*128),[ids[n] for n in ('oni_edge','oni_blade','blade') if n in ids]); R['P'][...,2][q]=np.maximum(R['P'][...,2][q],.85); R['P'][...,2]=np.maximum(R['P'][...,2],0)**.65
    png(f'{out}/{name}_BaseColor.png',u8(srgb(fill(np.clip(c*GAIN,0,1),m))))
    n=R['N'][...,:3]*2-1; bad=(np.abs(n).sum(-1)<.05)|(n[...,2]<.02); n[bad]=(0,0,1); n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-5); print('steep normals',(bad&m).mean()/m.mean()); png(f'{out}/{name}_Normal.png',u8(fill(n,m)*.5+.5))
    p=R['P']; png(f'{out}/{name}_Mask.png',u8(fill(np.stack([p[...,0],p[...,2],np.zeros_like(p[...,0]),(1-p[...,1])*.84],-1),m)))
    e=np.maximum(R['E'][...,:3],0); print('emission max',e.max()); png(f'{out}/{name}_Emission.png',u8(srgb(fill(np.clip(e/1.5,0,1),m))[::1]))
