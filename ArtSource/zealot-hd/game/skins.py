"""the eight other suits: the same HD armour in their own colours. python skins.py texdir"""
import sys,re,json,numpy as np; sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.abspath(__file__)).replace(chr(92),'/'),__import__('os').path.dirname(__import__('os').path.abspath(__file__)).replace(chr(92),'/')+'/../../art-units']; sys.dont_write_bytecode=True
from maps import *; from knight_skins import SKINS
ROLE=[(r'sword_|^blade','S'),(r'bronze','T'),(r'steel2|helm_black','B'),(r'steel','A'),(r'carbon|mech|dark|rubber|suit','C'),(r'lining','L'),(r'cloth|fray','K'),(r'glow|burn|core','G')]
lin=lambda h:np.array([(lambda c:c/12.92 if c<=.04045 else((c+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in(0,2,4)],np.float32)
R=raw(); m=R['C'][...,3]>0; ids=json.load(open(G+'/ids.json')); I=np.where(m,np.rint(R['I'][...,0]*64),0).astype(np.uint8); c=np.maximum(R['C'][...,:3],0); e=np.maximum(R['E'][...,:3],0); l=c@np.array([.2126,.7152,.0722],np.float32); inten=np.clip(e.max(-1)/1.5,0,1); hot=np.clip((e.max(-1)-1.2)/3,0,1)[...,None]
half=lambda x:x.reshape(x.shape[0]//2,2,x.shape[1]//2,2,-1).mean((1,3))
def role(n):
    for r,k in ROLE:
        if re.search(r,n): return k
W={}
for n,i in ids.items(): W.setdefault(role(n),[]).append((i,n))
only=sys.argv[2].split(',') if len(sys.argv)>2 else SKINS
for s in only:
    st=SKINS[s]; o=c.copy()
    for k,L in W.items():
        if k in(None,'G'): continue
        p=st[k]; gl=p[0]=='gloss'; p=p[1:] if gl else p; base=lin(p[0])*(.62 if k in'AB' else .55 if k in 'TS' else .42 if k=='C' else .40); edge=lin(p[2])*.75 if len(p)>2 else base*2.2
        for i,n in L:
            q=I==i
            if q.sum()<50: continue
            r=l[q]/max(float(np.median(l[q])),1e-4); x=base*np.clip(r,.12,2.2)[:,None]**.75; t=np.clip((r-2.4)/4,0,1)[:,None]*(.75 if k in'ABST' else .15); o[q]=x*(1-t)+edge*t
    g0,g1=lin(st['glow'][0]),lin(st['glow'][1]); g0=g0/g0.max(); k=.22+.6*hot; em=np.clip((g0*(1-k)+g1*k)*np.power(inten,.7)[...,None]*1.1,0,1)
    png(f'{sys.argv[1]}/Hunter_{s}_BaseColor.png',u8(srgb(half(fill(np.clip(o,0,1),m))))); png(f'{sys.argv[1]}/Hunter_{s}_Emission.png',u8(srgb(half(fill(em,m))))); print(s)
