"""sheet.py out.png cols size[,size..] files...  Contact sheet over the dark of the command card (area filtered like the HUD)."""
import sys,zlib,struct,os,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','hud'));import sdf
def rd(p):
    b=open(p,'rb').read();w,h,_,ct=struct.unpack('>IIBB',b[16:26]);i=8;z=b''
    while i<len(b):
        n=struct.unpack('>I',b[i:i+4])[0]
        if b[i+4:i+8]==b'IDAT':z+=b[i+8:i+8+n]
        i+=12+n
    c={6:4,2:3}[ct];q=np.frombuffer(zlib.decompress(z),np.uint8).reshape(h,w*c+1);o=np.zeros((h,w*c),np.uint8);pv=np.zeros(w*c,int)
    for y in range(h):
        f=q[y,0];r=q[y,1:].astype(int)
        if f==0:c_=r
        elif f==2:c_=(r+pv)&255
        else:
            c_=np.zeros(w*c,int)
            for x in range(w*c):
                a=c_[x-c] if x>=c else 0;u=pv[x];d=pv[x-c] if x>=c else 0
                if f==1:g=a
                elif f==3:g=(a+u)//2
                else:t=a+u-d;g=min(((abs(t-a),0,a),(abs(t-u),1,u),(abs(t-d),2,d)))[2]
                c_[x]=(r[x]+g)&255
        o[y]=c_;pv=c_
    return o.reshape(h,w,c)/255
def scale(a,n):
    h=a.shape[0];e=np.linspace(0,h,n+1);W=np.zeros((n,h))
    for i in range(n):W[i]=np.clip(np.minimum(np.arange(h)+1,e[i+1])-np.maximum(np.arange(h),e[i]),0,1)
    W/=W.sum(1,keepdims=True);return np.tensordot(W,np.tensordot(W,a,(1,0)),(1,1)).transpose(1,0,2)
if __name__=='__main__':
    out,cols,sizes,fs=sys.argv[1],int(sys.argv[2]),[int(x) for x in sys.argv[3].split(',')],sys.argv[4:];blocks=[]
    im=[rd(f) for f in fs]
    for s in sizes:
        g=s+max(4,s//12);rows=-(-len(fs)//cols);b=np.zeros((rows*g,cols*g,3))+np.array((.03,.045,.06))
        for i,a in enumerate(im):
            q=scale(a,s);y,x=i//cols*g,i%cols*g;t=b[y:y+s,x:x+s];b[y:y+s,x:x+s]=q if q.shape[2]==3 else q[...,:3]*q[...,3:]*np.array((.7,.85,.92))+t*(1-q[...,3:])
        blocks.append(b)
    w=max(b.shape[1] for b in blocks);sdf.png(out,np.concatenate([np.pad(b,((0,8),(0,w-b.shape[1]),(0,0))) for b in blocks]))
