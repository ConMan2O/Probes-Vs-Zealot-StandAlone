"""The closed fist of the knight. In the modelled mesh the hilt lies square across the hand, like a hammer. A sword that hangs at the side lies
diagonally: over the crook of the first finger, back to the heel of the palm. `mesh` lays the hilt that way and slides the fingers along with it
(no vertex is added, UVs stay); `bone` gives the blade bone the same turn. Everything in metres, left hand, x mirrored for the right."""
import numpy as np
from math import *
from mathutils import Vector
TILT,YAW=31.,7.                      # the point drops towards the hand's own line; the pommel comes off the wrist, to the palm side
HEM=1.56
KNEE=.585                           # height of the knee hinge
C0=np.array((.425,-.075,1.000))      # the middle of the fist
_a,_b=radians(TILT),radians(YAW)
RX=np.array(((1,0,0),(0,cos(_a),-sin(_a)),(0,sin(_a),cos(_a)))); RZ=np.array(((cos(_b),-sin(_b),0),(sin(_b),cos(_b),0),(0,0,1)))
ROD=RX@RZ@np.array((0,-1.,0))        # where the blade points in the bind pose
def turn(p): return C0+(np.asarray(p,float)-C0)@(RX@RZ).T
def pommel(y): return np.where(y>-.014,-.014+(y+.014)*.62,y)     # shorter behind the fist, or it would knock against the cuff
def _s(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def bone(B):
    t=lambda p:tuple(turn(p)); h,e,par=B['Blade_L']; B['Blade_L']=(t(h),t(e),par)
def mesh(o):
    me=o.data; n=len(me.vertices); V=np.empty(n*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3).astype(float); N=[g.name for g in o.vertex_groups]; W=np.zeros((n,len(N)))
    for v in me.vertices:
        for g in v.groups: W[v.index,g.group]=g.weight
    par=np.arange(n)
    def f(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    E=np.empty(len(me.edges)*2,int); me.edges.foreach_get('vertices',E)
    for a,b in E.reshape(-1,2): par[f(a)]=f(b)
    seen={}
    for i,k in enumerate(map(tuple,np.round(V*2e4).astype(int))): par[f(i)]=f(seen.setdefault(k,i))
    R=np.array([f(i) for i in range(n)])
    for s,sx in(('L',1),('R',-1)):
        w={b:W[:,N.index(b+'_'+s)] for b in('Hand','Fingers','Thumb','Blade','Forearm')}; L=V*(sx,1,1); hand=w['Hand']+w['Fingers']+w['Thumb']+w['Blade']; hilt=np.zeros(n,bool)
        for r in np.unique(R[hand>.5]):
            q=R==r; c=(L[q].min(0)+L[q].max(0))/2
            if w['Blade'][q].min()>.5 or (w['Hand'][q].min()>.5 and (L[q][:,1].max()<-.131 or hypot(c[0]-C0[0],c[2]-C0[2])<.0135)): hilt|=q
        H=L.copy(); H[hilt,1]=pommel(H[hilt,1]); H=turn(H); out=L.copy(); out[hilt]=H[hilt]
        m=(hand>.01)&~hilt; d=L[m]-C0; k=(1-_s(1.030,1.105,L[m][:,2]))*np.minimum(1,hand[m])      # the wrist stays, the knuckles go all the way
        u=np.clip(d[:,1],-.055,.055); out[m]+=np.stack((-tan(_b)*u,0*u,tan(_a)*u),1)*k[:,None]
        V=np.where((hand>.01)[:,None],out*(sx,1,1),V); print('GRIP',s,'hilt',int(hilt.sum()),'hand',int(m.sum()))
    # small parts at the elbow hung on the wrong bone: clips below the hinge go with the forearm, push rods that span it end on the upper arm
    fixed=0
    for s,sx in(('L',1),('R',-1)):
        a,b=o.vertex_groups['UpperArm_'+s],o.vertex_groups['Forearm_'+s]; wa,wb=W[:,a.index],W[:,b.index]
        for r in np.unique(R[(V[:,0]*sx>.24)&(V[:,2]>.90)&(V[:,2]<1.54)&(wa+wb>.99)]):
            q=np.nonzero(R==r)[0]; z=V[q,2]
            if len(q)>60: continue
            if wa[q].min()>.99 and z.max()<1.37: a.remove(q.tolist()); b.add(q.tolist(),1.,'REPLACE'); fixed+=1
            elif wb[q].min()>.99 and z.max()>1.46 and z.max()-z.min()>.12: t=q[z>1.40].tolist(); b.remove(t); a.add(t,1.,'REPLACE'); fixed+=1
        a,b=o.vertex_groups['Thigh_'+s],o.vertex_groups['Shin_'+s]; wa,wb=W[:,a.index],W[:,b.index]; legs=0        # the same at the knee
        for r in np.unique(R[(V[:,0]*sx>.02)&(V[:,2]<KNEE+.12)&(wa+wb>.99)]):
            q=np.nonzero(R==r)[0]; z=V[q,2]
            if len(q)>60: continue
            if wa[q].min()>.99 and z.max()<KNEE-.015: a.remove(q.tolist()); b.add(q.tolist(),1.,'REPLACE'); legs+=1
            elif wb[q].min()>.99 and z.min()>KNEE+.05: b.remove(q.tolist()); a.add(q.tolist(),1.,'REPLACE'); legs+=1
            elif wa[q].min()>.99 and z.min()<KNEE-.03: V[q,2]=np.maximum(z,KNEE+.03); legs+=1        # rods end at the hinge, they do not reach through it
            elif wb[q].min()>.99 and z.max()>KNEE+.055: V[q,2]=np.minimum(z,KNEE+.005); legs+=1
        wf=W[:,o.vertex_groups['Foot_'+s].index]
        for r in np.unique(R[(wf>.99)&(V[:,2]>.21)]):
            q=np.nonzero(R==r)[0]
            if len(q)<=60: V[q,2]=np.minimum(V[q,2],.180); legs+=1          # the heel rod ends in the cuff
        fixed+=legs
    print('JOINT parts moved to the right bone',fixed)
    # the cloth over the left shoulder ends above the elbow, or its hem pokes through the plates when the arm bends
    cape=W[:,[i for i,b in enumerate(N) if b.startswith('Cape')]].sum(1); q=np.isin(R,np.unique(R[cape>.3]))&(V[:,2]<HEM)&(V[:,0]>.05); k=np.clip(1-cape/.25,0,1)*q; V[:,2]+=(HEM-V[:,2])*.55*k
    print('HEM',int((k>0).sum()),'lowest',round(float(V[k>.9][:,2].min()),3) if (k>.9).any() else None)
    me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.update()
