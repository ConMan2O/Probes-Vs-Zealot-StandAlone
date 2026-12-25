"""arms.py: arms that never flip. An arm with a given hand has one free angle, the swing of the elbow round the line shoulder - wrist.
`route` tries all of them for a whole clip and keeps the cheapest smooth course: wrist straight, forearm not wrung, elbow out of the body.
`Free` blends the joints between solved keys (natural arcs for a free arm with a sword), `Two` leads a two-handed weapon along a course and lets the arms follow."""
import numpy as np
from math import *
from mathutils import Vector, Matrix, Quaternion
A3=lambda M:np.array(M,float).reshape(3,3)
def _n(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def _ax(a,b): a=_n(a); b=_n(b-a*(a*b).sum(-1,keepdims=True)); return np.stack(np.broadcast_arrays(a,b,np.cross(a,b)),-1)
def hermite(f,T,V,stop=()):
    """C1 curve through the keys. Three-point tangents weigh the nearer key more; keys in `stop` are dead stops"""
    n=len(T); V=np.asarray(V,float); f=min(max(f,T[0]),T[-1]); i=max(0,min(n-2,int(np.searchsorted(T,f,side='right'))-1)); h=T[i+1]-T[i]; u=(f-T[i])/h
    def m(k):
        if k in(0,n-1) or k in stop: return V[0]*0.
        a,b=T[k]-T[k-1],T[k+1]-T[k]; return ((V[k]-V[k-1])/a*b+(V[k+1]-V[k])/b*a)/(a+b)
    return (2*u**3-3*u*u+1)*V[i]+(u**3-2*u*u+u)*h*m(i)+(3*u*u-2*u**3)*V[i+1]+(u**3-u*u)*h*m(i+1)
def hemi(Q):
    Q=[np.array(q,float) for q in Q]
    for i in range(1,len(Q)):
        if Q[i]@Q[i-1]<0: Q[i]=-Q[i]
    return np.array(Q)
class Arm:
    """rest geometry of one arm. hand: rest place of the closed fist (left side). mech: the wrist is a turning joint, its roll costs nothing; slide: how far the shoulder follows a far hand"""
    mech=False; slide=0.
    def __init__(s,P,side,hand,rest_pole=(.45,.90,0)):
        s.side=side; s.sx=1 if side=='L' else -1; s.n=['UpperArm_'+side,'Forearm_'+side,'Hand_'+side]; s.S0,s.E0,s.W0=[np.array(P.h[b],float) for b in s.n]; s.off=np.array((hand[0]*s.sx,hand[1],hand[2]))-s.W0
        s.l1=np.linalg.norm(s.E0-s.S0); s.l2=np.linalg.norm(s.W0-s.E0); s.f0=_n(s.W0-s.E0); ru=_n(s.W0-s.S0); n0=np.cross(ru,np.array((rest_pole[0]*s.sx,rest_pole[1],rest_pole[2]))); s.A0=_ax(s.E0-s.S0,n0); s.B0=_ax(s.W0-s.E0,n0); s.H0=_ax(np.array((0,-1.,0)),s.f0)
    def fan(s,S,D,at,d,pole=None,roll=0.,wrist=False,K=48,hint=(.45,.45,-.80)):
        """all elbow positions for one frame. S shoulder, D rotation of the chest, at = fist (or wrist), d = direction of the rod"""
        h=D@np.array((hint[0]*s.sx,hint[1],hint[2])) if pole is None else np.array((pole[0]*s.sx,pole[1],pole[2]),float); w=np.tile(np.array(at,float),(K if pole is None else 1,1)); d=_n(np.array(d,float)); ph=np.arange(len(w))*2*pi/len(w)
        if s.slide: v=np.array(at)-S; r=np.linalg.norm(v); S=S+v/r*min(s.slide,max(0,r-.84*(s.l1+s.l2)))
        for it in range(1 if wrist else 7):
            v=w-S; r=np.linalg.norm(v,axis=1,keepdims=True); q=np.clip(r,abs(s.l1-s.l2)+1e-3,(s.l1+s.l2)*.9995); u=v/r; e1=_n(h-u*(u@h)[:,None]); e2=np.cross(u,e1); p=e1*np.cos(ph)[:,None]+e2*np.sin(ph)[:,None]; W=S+u*q
            x=(s.l1**2-s.l2**2+q*q)/(2*q); E=S+u*x+p*np.sqrt(np.maximum(0,s.l1**2-x*x)); f1=_n(W-E); H=_ax(np.broadcast_to(d,f1.shape),f1)@s.H0.T
            if roll: c,k=cos(radians(roll*s.sx)),sin(radians(roll*s.sx)); X=np.array(((0,-d[2],d[1]),(d[2],0,-d[0]),(-d[1],d[0],0))); H=(np.eye(3)+k*X+(1-c)*X@X)@H
            if not wrist: w=at-(H@s.off)
        n1=np.cross(u,p); A=_ax(E-S,n1)@s.A0.T; B=_ax(W-E,n1)@s.B0.T; m=np.swapaxes(B,1,2)@H; hf=m@s.f0; bend=np.degrees(np.arccos(np.clip(hf@s.f0,-1,1)))
        # twist of the hand about the forearm
        ref=_n(np.cross(s.f0,np.array((1.,0,0)))); ax=np.cross(s.f0,hf); c=np.clip(hf@s.f0,-1,1); K_=np.zeros((len(hf),3,3)); K_[:,0,1]=-ax[:,2];K_[:,0,2]=ax[:,1];K_[:,1,0]=ax[:,2];K_[:,1,2]=-ax[:,0];K_[:,2,0]=-ax[:,1];K_[:,2,1]=ax[:,0]
        sw=np.eye(3)+K_+K_@K_/np.maximum(1+c,1e-3)[:,None,None]; t=np.swapaxes(sw,1,2)@m@ref; tw=np.degrees(np.arctan2(np.cross(np.broadcast_to(ref,t.shape),t)@s.f0,t@ref)); err=np.linalg.norm(w-W,axis=1)
        return dict(S=S,D=D,E=E,W=W,H=H,A=A,B=B,p=p,bend=bend,tw=tw,err=err,u=u)
    def cost(s,F,body,hint=(.45,.45,-.80)):
        """body = (x half width, y half depth, centre z of the chest, y centre) in the chest frame"""
        q=(F['E']-body['h'])@F['D']; m=((F['E']+F['W'])/2-body['h'])@F['D']; c=body['c']; rx,ry=body['r']; ins=lambda v:np.maximum(0,1-np.sqrt(((v[:,0]-c[0])/rx)**2+((v[:,1]-c[1])/ry)**2))*(v[:,2]<c[2])
        h=_n(F['D']@np.array((hint[0]*s.sx,hint[1],hint[2]))); up=((F['E']-F['S'])@F['D'])[:,2]
        return (np.maximum(0,F['bend']-30)/18)**2+(0 if s.mech else (F['tw']/75)**2+(np.maximum(0,np.abs(F['tw'])-85)/14)**2)+1.3*(1-F['p']@h)+60*ins(q)**2+25*ins(m)**2+(np.maximum(0,up-.02)/.14)**2
def route(fans,costs,dt=None,wE=1.,mech=False):
    """cheapest smooth course through the fans; -> index per sample"""
    n=len(fans); best=costs[0]; back=[]
    for i in range(1,n):
        g=1/max(dt[i-1] if dt else 1,1e-3); a,b=fans[i-1],fans[i]; dE=((a['E'][:,None]-b['E'][None])**2).sum(-1)/.09**2; dt_=np.abs((b['tw'][None]-a['tw'][:,None]+180)%360-180); wrap=np.abs(b['tw'][None]-a['tw'][:,None])>200
        T=best[:,None]+(dE*.30+(0 if mech else (dt_/45)**2*.5+wrap*40))*g*wE+costs[i][None]; k=T.argmin(0); back.append(k); best=T[k,np.arange(T.shape[1])]
    k=int(best.argmin()); R=[k]
    for b in back[::-1]: k=int(b[k]); R.append(k)
    return R[::-1]
def twist(P,arm,share=.45,most=48):
    """the forearm takes its part of the turn of the hand, as radius and ulna do; the wrist joint only bends"""
    h,f=arm.n[2],arm.n[1]; Hq=P.world(h)[0].copy(); ax=Vector(arm.f0); m=P.q[h]; v=(m@ax).normalized(); sw=ax.rotation_difference(v).to_matrix(); q=(sw.transposed()@m).to_quaternion(); a=degrees(2*atan2(Vector((q.x,q.y,q.z)).dot(ax),q.w)); a=(a+180)%360-180
    P.q[f]=P.q[f]@Matrix.Rotation(radians(max(-most,min(most,a*share))),3,ax); D=P.world(f)[0]; P.q[h]=D.transposed()@Hq; return a
def ghost(P):
    """an empty pose of the same skeleton"""
    G=object.__new__(type(P)); G.b,G.h,G.R=P.b,P.h,P.R; G.clear(); return G
def m3(a): return Matrix([list(r) for r in a])
def put(P,arm,F,k=0,share=.45):
    """writes one candidate of a fan into the pose"""
    u,f,h=arm.n; Dp=P.world(P.b[u].parent.name)[0]; A,B,H=m3(F['A'][k]),m3(F['B'][k]),m3(F['H'][k]); P.q[u]=Dp.transposed()@A; P.q[f]=A.transposed()@B; P.q[h]=B.transposed()@H; return twist(P,arm,share)
class Free:
    """a one-shot of two free arms. keys per side: (frame, wrist (x outward), direction of the blade[, options]); options: pole, roll, stop"""
    def __init__(s,name,body,trunk,**keys): s.name,s.body,s.trunk,s.keys=name,body,trunk,keys; s.t=None
    def solve(s,P,arms):
        s.t={}
        for side,K in s.keys.items():
            arm=arms[side]; sx=arm.sx; fans=[]; cs=[]; gs=[]
            for k in K:
                G=ghost(P); s.body(G,k[0]); o=k[3] if len(k)>3 else {}; C,ch=G.world('Chest'); body=dict(h=np.array(ch),**s.trunk); rz=G.d['Root'].z if 'Root' in G.d else 0; at=np.array((k[1][0]*sx,k[1][1],k[1][2]+rz)); d=np.array((k[2][0]*sx,k[2][1],k[2][2]),float); S=np.array(G.world(arm.n[0])[1]); hint=o.get('hint',(.45,.45,-.80))
                F=arm.fan(S,A3(C),at,d,o.get('pole'),o.get('roll',0),True,hint=hint); fans.append(F); cs.append(arm.cost(F,body,hint)); gs.append(G)
            R=route(fans,cs,[b[0]-a[0] for a,b in zip(K,K[1:])]); Q=[]
            for k,F,i,G in zip(K,fans,R,gs): put(G,arm,F,i); Q.append([np.array(G.q[b].to_quaternion()) for b in arm.n])
            s.t[side]=([k[0] for k in K],[hemi([q[j] for q in Q]) for j in range(3)],[i for i,k in enumerate(K) if len(k)>3 and k[3].get('stop')])
            print('X ARM',s.name,side,' '.join(f"{k[0]:g}:b{F['bend'][i]:.0f}/t{F['tw'][i]:.0f}/{F['err'][i]*100:.0f}/{F['p'][i][0]*sx:.1f},{F['p'][i][1]:.1f},{F['p'][i][2]:.1f}" for k,F,i in zip(K,fans,R)))
    def pose(s,P,f,arms):
        if s.t is None: s.solve(P,arms)
        s.body(P,f)
        for side,(T,Q,stop) in s.t.items():
            for b,q in zip(arms[side].n,Q): v=hermite(f,T,q,stop); P.q[b]=Quaternion(v/np.linalg.norm(v)).to_matrix()
def best(P,arm,at,d,trunk,wrist=True,hint=(.45,.45,-.80),n=4):
    """cheapest elbow directions for one pose (x outward), to choose a pole by"""
    C,ch=P.world('Chest'); F=arm.fan(np.array(P.world(arm.n[0])[1]),A3(C),np.array((at[0]*arm.sx,at[1],at[2])),np.array((d[0]*arm.sx,d[1],d[2]),float),None,0,wrist); c=arm.cost(F,dict(h=np.array(ch),**trunk),hint); return [(round(float(c[i]),1),round(float(F['bend'][i])),round(float(F['tw'][i])),(F['p'][i]*(arm.sx,1,1)).round(2).tolist()) for i in np.argsort(c)[:n]]
class Two:
    """the course of a two-handed weapon. keys: (frame, right fist, haft towards the head, side of the blade, sR = place of that fist on the haft, distance to the left fist[, options]).
    Options: stop (dead stop), poleR / poleL (fixed elbows in world directions, for the poses where clips meet), lk (0 the left hand is free, 1 it holds the haft)"""
    def __init__(s,name,N,body,trunk,keys,free=None,hint=(.45,.45,-.80)): s.name,s.N,s.body,s.trunk,s.keys,s.free,s.hint=name,N,body,trunk,keys,free,hint; s.t=None; o=lambda k:k[6] if len(k)>6 else {}; s.o=[o(k) for k in keys]
    def at(s,f):
        T=[k[0] for k in s.keys]; stop=[i for i,o in enumerate(s.o) if o.get('stop')]
        if not hasattr(s,'Q'):
            s.Q=hemi([np.array(m3(_ax(np.array(k[2],float),np.array(k[3],float))).to_quaternion()) for k in s.keys]); s.V=[[*k[1],k[4],k[5],o.get('lk',1)] for k,o in zip(s.keys,s.o)]
        q=hermite(f,T,s.Q,stop); M=Quaternion(q/np.linalg.norm(q)).to_matrix(); v=hermite(f,T,s.V,stop); return Vector(v[:3]),M.col[0].copy(),M.col[1].copy(),float(v[3]),float(v[4]),max(0.,min(1.,float(v[5])))
    def left(s,f,g,h,sep,lk):
        """place and direction for the left fist: on the haft, or on its way there from the free hand"""
        p=g-h*sep
        if lk>=1 or not s.free: return p,h
        fp,fd=s.free(f); fp,fd=Vector(fp),Vector(fd).normalized(); k=lk*lk*(3-2*lk); return fp.lerp(p,k)+Vector((.05,-.05,0))*sin(pi*k),(fd*(1-k)+h*k).normalized()
    def solve(s,P,arms):
        s.t={}; s.k={}; G=ghost(P); F={k:[] for k in 'RL'}; C={k:[] for k in 'RL'}; pin={round(k[0]):o for k,o in zip(s.keys,s.o)}
        for f in range(s.N+1):
            G.clear(); s.body(G,f); g,h,b,sR,sep,lk=s.at(f); rz=Vector((0,0,G.d['Root'].z if 'Root' in G.d else 0)); D,ch=G.world('Chest'); body=dict(h=np.array(ch),**s.trunk); L=s.left(f,g,h,sep,lk)
            for sd,(p,d) in(('R',(g,h)),('L',L)):
                a=arms[sd]; po=pin.get(f,{}).get('pole'+sd); po=po and (po[0]*a.sx,po[1],po[2]); x=a.fan(np.array(G.world(a.n[0])[1]),A3(D),np.array(p+rz),np.array(d),po,0,False,hint=s.hint); F[sd].append(x); C[sd].append(a.cost(x,body,s.hint))
        for sd in 'RL':
            R=route(F[sd],C[sd],None,2.5 if arms[sd].mech else 1.,arms[sd].mech); p=np.array([x['p'][i] for x,i in zip(F[sd],R)]); q=p.copy()
            for i in range(len(p)):
                if 'pole'+sd in pin.get(i,{}): continue
                sg=.9 if s.N<30 else 1.8; w=[(j,exp(-(j-i)**2/(2*sg**2))) for j in range(max(0,i-6),min(len(p),i+7))]; q[i]=_n(sum(p[j]*k for j,k in w))
            m=3. if s.N<30 else 8.                               # towards a fixed elbow without a jolt
            for a in(a for a,o in pin.items() if 'pole'+sd in o):
                for i in range(len(q)):
                    k=max(0.,1-abs(i-a)/m); k=k*k*(3-2*k); q[i]=_n(q[i]*(1-k)+p[a]*k)
            s.t[sd]=q; s.k[sd]=back(F[sd],R,arms[sd],[a for a,o in pin.items() if 'pole'+sd in o]); print('X TWO',s.name,sd,' '.join(f"{i}:b{F[sd][i]['bend'][R[i]]:.0f}/t{F[sd][i]['tw'][R[i]]:.0f}/{F[sd][i]['err'][R[i]]*100:.0f}" for i in range(0,s.N+1,1 if s.N<30 else 3)))
    def poles(s,f): i=min(s.N,max(0,int(round(f)))); fix={round(k[0]):o for k,o in zip(s.keys,s.o)}.get(i,{}); return tuple(tuple(fix.get('pole'+x) or s.t[x][i]) for x in 'RL')
    def backs(s,f):
        """None where the elbow is fixed: there the pose is exactly that of the clip next to it"""
        i=min(s.N,max(0,int(round(f)))); fix={round(k[0]):o for k,o in zip(s.keys,s.o)}.get(i,{}); return tuple(None if 'pole'+x in fix else Vector(s.k[x][i]) for x in 'RL')
def back(F,R,arm,pins=(),sg=1.1):
    """the way the back of the hand points round the haft. Where the forearm lies along the haft it is not defined: the neighbours decide, so the hand never spins"""
    b=np.array([(x['H'][i]@arm.H0)[:,1] for x,i in zip(F,R)]); w=np.array([sin(radians(max(3.,min(177.,90-x['bend'][i]))))**2 for x,i in zip(F,R)]); n=len(b)
    Q=[_n(sum(b[j]*w[j]*exp(-(j-i)**2/(2*sg**2)) for j in range(max(0,i-4),min(n,i+5)))) for i in range(n)]
    for a in pins:
        for i in range(n): k=max(0.,1-abs(i-a)/3.); Q[i]=_n(Q[i]*(1-k)+b[a]*k)
    return Q
