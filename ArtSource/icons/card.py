"""card.py out.png icons-dir panels-dir names...  A command card as the HUD draws it: 76 px buttons, five across; prefix + active, ! locked, ? hovered, - empty."""
import sys,numpy as np;from sheet import rd,scale;import sdf
o,ic,pa,ns=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4:];s=76;g=6;c=5;r=-(-len(ns)//c);b=np.zeros((r*(s+g)+g,c*(s+g)+g,3))+np.array((.025,.04,.055))
for i,n in enumerate(ns):
    st={'+':'slot_on','!':'slot_off','?':'slot_hover','-':'slot_empty','_':'slot_down'}.get(n[0]);n=n[1:] if st else n;y,x=i//c*(s+g)+g,i%c*(s+g)+g;t=b[y:y+s,x:x+s]
    if n:q=scale(rd(f'{ic}/{n}.png'),s-2)[...,:3];t[1:-1,1:-1]=q*(np.array((.64,.67,.70)) if st=='slot_off' else 1)
    f=rd(f"{pa}/{st or 'slot'}.png");k=20;h=np.zeros((s*2,s*2,4));e=lambda n_:np.concatenate([np.arange(k),np.linspace(k,95-k,n_-2*k),np.arange(96-k,96)]).round().astype(int);h=f[np.ix_(e(s*2),e(s*2))];h=scale(np.dstack([h[...,:3]*h[...,3:],h[...,3]]),s);t[:]=t*(1-h[...,3:])+h[...,:3]
sdf.png(o,np.kron(b,np.ones((2,2,1))))
