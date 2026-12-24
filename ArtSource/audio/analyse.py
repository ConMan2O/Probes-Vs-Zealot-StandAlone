import sys; from dsp import *
def bands(x):
    m=st(x).mean(1); f,p=sg.welch(m,SR,nperseg=min(len(m),8192)); tot=p.sum(); e=[(20,60),(60,120),(120,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000),(8000,20000)]
    return ' '.join('%4.0f'%(10*np.log10(p[(f>=a)&(f<b)].sum()/tot+1e-9)) for a,b in e)
def report(path,loop=False):
    x=read(path); s=st(x); mx,ig=loud(s,3 if loop else .4); c=np.corrcoef(s.T)[0,1] if s[:,0].std()>0 and x.ndim==2 else 1
    o='%-22s %6.2fs pk%6.2f mom%6.1f int%6.1f dc%.4f cor%5.2f | %s'%(path.replace('\\','/').split('/')[-1][:-4],len(x)/SR,20*np.log10(np.abs(x).max()),mx,ig,np.abs(s.mean(0)).max(),c,bands(x))
    if loop:
        d=np.abs(np.diff(s,axis=0)).max(1); j=np.abs(s[0]-s[-1]).max(); j2=np.abs((s[0]-s[-1])-(s[-1]-s[-2])).max(); dd=np.abs(np.diff(s,2,axis=0)).max(1)
        o+=' | seam step %.4f (p99.9 %.4f) curve %.4f (p99.9 %.4f)'%(j,np.quantile(d,.999),j2,np.quantile(dd,.999))
    return o
def sheet(paths,out,cols=3,w=520,h=200):
    im=[spectro(read(p),w,h) for p in paths]; H,W,_=im[0].shape; rows=-(-len(im)//cols); o=np.full((rows*(H+6),cols*(W+6),3),60,np.uint8)
    for i,a in enumerate(im): r,c=divmod(i,cols); o[r*(H+6):r*(H+6)+H,c*(W+6):c*(W+6)+W]=a
    png(out,o)
if __name__=='__main__':
    loop='--loop' in sys.argv; a=[x for x in sys.argv[1:] if x!='--loop']
    for p in a[1:]: print(report(p,loop))
    if a[0]!='-': sheet(a[1:],a[0],2 if loop else 6,700 if loop else 230,240 if loop else 130)
