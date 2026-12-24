import numpy as np,zlib,struct,sys
from texlib import png
def rd(p):
    b=open(p,'rb').read();i=8;d=b''
    while i<len(b):
        n,=struct.unpack('>I',b[i:i+4]);t=b[i+4:i+8]
        if t==b'IHDR':w,h,_,c=struct.unpack('>IIBB',b[i+8:i+18])
        if t==b'IDAT':d+=b[i+8:i+8+n]
        i+=12+n
    c={2:3,6:4}[c];r=np.frombuffer(zlib.decompress(d),np.uint8).reshape(h,1+w*c)
    assert (r[:,0]==1).all()
    a=np.cumsum(r[:,1:].reshape(h,w,c),1,dtype=np.uint32).astype(np.uint8);return a[::-1]/255.
if __name__=='__main__':
    D,o=sys.argv[1:3];R=[]
    for f in sys.argv[3:]:
        C=rd(f'{D}/{f}_C.png');N=rd(f'{D}/{f}_N.png')*2-1;M=rd(f'{D}/{f}_M.png')
        L=np.array([-.5,.45,.74]);L/=np.linalg.norm(L);H=L+[0,-.6,.8];H/=np.linalg.norm(H)
        c=C[...,:3]**2.2;c=c*np.clip(N@L,0,1)[...,None]*2+c*.35*M[...,1:2]
        c+=(np.clip(N@H,0,1)**(4+80*M[...,3])*M[...,3]*.5)[...,None]
        c+=np.where(M[...,2]>.55,1.,0)[...,None]*[0,.7,1.]
        p=np.where(M[...,2]<.5,M[...,2]*2,0)[...,None];c=c*(1-p*.7)+c*p*.7*np.array([3,1,.3])
        c=np.clip(c,0,1)**(1/2.2);c=c.reshape(1024,2,1024,2,3).mean((1,3));R.append(c)
    r=[np.concatenate(R[i:i+2],1) for i in range(0,len(R),2)];png(o,np.concatenate(r[::-1],0))
