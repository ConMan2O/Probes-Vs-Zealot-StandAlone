"""Helpers for the miners, the Constructor and the mercenaries, on top of grim.py. Every plate and panel is placed by hand:
no automatic panel lines. `with k.low():` = plain one-step bevels and fewer sides, for small or repeated parts."""
import sys; sys.path.insert(0,(__import__('os').path.abspath(__file__).replace(chr(92),'/').split('/ArtSource/')[0]+"/ArtSource/art-common"))
import ac, grim, bmesh, contextlib
from math import *
from mathutils import Vector, Matrix
def keyed(rows):
    """rows [(v, a, b, ...)] -> f(v) = (a, b, ...), eased between keys"""
    def f(v):
        if v<=rows[0][0]: return rows[0][1:]
        for p,q in zip(rows,rows[1:]):
            if v<=q[0]: t=(v-p[0])/(q[0]-p[0]); t=t*t*(3-2*t)*.5+t*.5; return tuple(x+(y-x)*t for x,y in zip(p[1:],q[1:]))
        return rows[-1][1:]
    return f
def quad(a,b,c,d,crown=0):
    """flat plate a-b (front edge) to d-c (back edge), pushed out by `crown` in the middle"""
    a,b,c,d=map(Vector,(a,b,c,d)); n=(b-a+c-d).cross(d-a+c-b).normalized()
    if n.dot((a+b+c+d)/4-Kit.now.centre)<0: n=-n
    f=lambda u,v:(a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v+n*crown*2*(u*(1-u)+v*(1-v))
    f.n=n; return f
def wrap(rows,p=2.4,ridge=0,rw=50,back=0):
    """body of revolution-ish form along local Z. rows [(v 0..1, z, rx, ry, xo, yo)]. u .5 = front (-Y), .75 = +X, 0 / 1 = back.
    ridge: pushes a crease out along the front centre line, rw degrees wide; back: the same behind"""
    f=keyed([(*r,0,0)[:6] for r in rows])
    def g(u,v):
        z,rx,ry,xo,yo=f(v); a=(u-.5)*2*pi; s,c=sin(a),cos(a); q=(abs(s)**p+abs(c)**p)**(-1/p); d=abs(degrees(a)); q*=1+ridge*max(0,1-d/rw)+back*max(0,1-(180-d)/rw); return (xo+rx*s*q,yo-ry*c*q,z)
    return g
class Kit(grim.Kit):
    lo=False; now=None
    def __init__(s,*a,**k): super().__init__(*a,**k); Kit.now=s
    @contextlib.contextmanager
    def low(s):
        o=s.lo; s.lo=True
        try: yield s
        finally: s.lo=o
    @contextlib.contextmanager
    def core(s,*c):
        o=s.centre; s.centre=Vector(c)
        try: yield s
        finally: s.centre=o
    def _put(s,bm,role,bone,loc,rot,bevel,segs,mirror,detail,angle=25):
        if s.lo: return ac.Kit._put(s,bm,role,bone,loc,rot,bevel,1,mirror,False,angle)
        return ac.Kit._put(s,bm,role,bone,loc,rot,bevel,2 if bevel>.003 else 1,mirror,False,angle)
    # side counts are used as written (grim multiplies them)
    def cyl(s,*a,**k): return ac.Kit.cyl(s,*a,**k)
    def ring(s,*a,**k): return ac.Kit.ring(s,*a,**k)
    def lathe(s,*a,**k): return ac.Kit.lathe(s,*a,**k)
    def sphere(s,*a,**k): return ac.Kit.sphere(s,*a,**k)
    def shell(s,role,bone,rows,th=.02,n=6,**k): return ac.Kit.shell(s,role,bone,rows,th=th,n=n,**k) if s.lo else super().shell(role,bone,rows,th=th,n=n,**k)
    def tube(s,role,bone,pts,r,verts=8,smooth=True,steps=4,**k):
        return ac.Kit.tube(s,role,bone,pts,r,min(verts,8),smooth,steps=3 if s.lo else 5,**k)
    def surface(s,role,bone,fn,cells,th=.02,gap=.006,mirror=False,detail=False,bevel=None,res=.028,back=False,**_):
        """same cells as grim.Kit.surface: (u0,u1,v0,v1[,role[,lift[,cut[,bone]]]]). Undersides are left open where they hug the machine; back=True closes plates that can be seen from behind.
        Plates made with quad() become clean eight-sided slabs."""
        flat=getattr(fn,'n',None); f=lambda u,v:Vector(fn(min(max(u,0),1),min(max(v,0),1))); e=1e-3
        for c in cells:
            u0,u1,v0,v1=c[:4]; r=c[4] if len(c)>4 and c[4] else role; lift=c[5] if len(c)>5 else 0; cut=c[6] if len(c)>6 else .12; b=c[7] if len(c)>7 else bone
            um,vm=(u0+u1)/2,(v0+v1)/2; mid=f(um,vm); lu=(f(u1,vm)-mid).length+(f(u0,vm)-mid).length; lv=(f(um,v1)-mid).length+(f(um,v0)-mid).length
            gu,gv=gap/2/max(lu,1e-4),gap/2/max(lv,1e-4); cs=max(cut*min(lu,lv),1e-4); cu,cv=cs/lu,cs/lv; bw=bevel or min(th*.32,.006); bm=bmesh.new()
            P=lambda x,y:(u0+(u1-u0)*(gu+(1-2*gu)*x),v0+(v1-v0)*(gv+(1-2*gv)*y))
            def pos(x,y):
                u,v=P(x,y); p=f(u,v)
                if flat is not None: n=flat
                else:
                    a=f(u+e,v)-f(u-e,v); d=f(u,v+e)-f(u,v-e); n=a.cross(d); n=n.normalized() if n.length>1e-12 else Vector((0,0,1))
                    if n.dot(p-s.centre)<0: n=-n
                return p+n*lift,p+n*(lift-th)
            if flat is not None:
                R=[(cu,0),(1-cu,0),(1,cv),(1,1-cv),(1-cu,1),(cu,1),(0,1-cv),(0,cv)] if cut else [(0,0),(1,0),(1,1),(0,1)]
                Q=[pos(*q) for q in R]; A=[bm.verts.new(q[0]) for q in Q]; B=[bm.verts.new(q[1]) for q in Q]; bm.faces.new(A); bm.faces.new(B[::-1]); top=[bm.edges.get((A[i],A[i-1])) for i in range(len(A))]
            else:
                nu,nv=max(2,min(24,round(lu/res))),max(2,min(24,round(lv/res)))
                S=sorted({0,1,cu,1-cu,*[i/nu for i in range(1,nu) if cu*1.4<i/nu<1-cu*1.4]}) if cut else [i/nu for i in range(nu+1)]
                T=sorted({0,1,cv,1-cv,*[i/nv for i in range(1,nv) if cv*1.4<i/nv<1-cv*1.4]}) if cut else [i/nv for i in range(nv+1)]
                G={}; W={}; I,J=len(S)-1,len(T)-1
                for i,x in enumerate(S):
                    for j,t in enumerate(T):
                        k=cu*(1-min(t,1-t)/cv) if cut and min(t,1-t)<cv else 0; xx=min(max(x,k),1-k)
                        if cut and 0<i<I and k: xx=min(max(x,k+1e-4*i),1-k-1e-4*(len(S)-i))
                        a,d=pos(xx,t); G[i,j]=bm.verts.new(a)
                        if back or i in(0,I) or j in(0,J): W[i,j]=bm.verts.new(d)
                for i in range(I):
                    for j in range(J): bm.faces.new((G[i,j],G[i+1,j],G[i+1,j+1],G[i,j+1]))
                if back:
                    for i in range(I):
                        for j in range(J): bm.faces.new((W[i,j],W[i,j+1],W[i+1,j+1],W[i+1,j]))
                rim=[(i,0) for i in range(I)]+[(I,j) for j in range(J)]+[(i,J) for i in range(I,0,-1)]+[(0,j) for j in range(J,0,-1)]; A=[G[q] for q in rim]; B=[W[q] for q in rim]; top=[bm.edges.get((A[i],A[i-1])) for i in range(len(A))]
            for i in range(len(A)): bm.faces.new((A[i-1],A[i],B[i],B[i-1]))
            bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-4); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.normal_update()
            # face away from the machine
            # (a closed plate is already right)
            w=1. if back or flat is not None else sum(((q.normal.dot(q.calc_center_median()-s.centre) if flat is None else q.normal.dot(flat))*q.calc_area() for q in bm.faces),0.)
            if w<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
            top=[q for q in top if q and q.is_valid]
            if top: bmesh.ops.bevel(bm,geom=top,offset=bw,segments=1 if s.lo else 2,profile=.6,affect='EDGES',clamp_overlap=True)
            s._put(bm,r,b,(0,0,0),(0,0,0),0,1,mirror,False)
    def bolts(s,role,bone,pts,r=.008,n=(0,0,1),mirror=False,head=.5):
        """hex heads on a washer, cheap"""
        q=Vector(n).to_track_quat('Z','Y').to_matrix().to_4x4()
        for p in pts:
            s.stack.append(s.stack[-1]@Matrix.Translation(p)@q); ac.Kit.lathe(s,role,bone,[(r*1.45,-r*.2),(r*1.05,r*.42),(r*.95,r*1.15),(0,r*1.15)],verts=6,mirror=mirror); s.stack.pop()
    def eye(s,bone,r,loc=(0,0,0),rot=(0,0,0),glow='lens_cyan',mirror=False,n=16):
        """small deep-set lamp looking along local -Y"""
        a=dict(mirror=mirror,axis='Y')
        with s.group(loc=loc,rot=rot):
            ac.Kit.ring(s,'black_steel',bone,r*1.35,r*.86,r*1.0,(0,0,0),bevel=r*.10,verts=n,**a); ac.Kit.cyl(s,'glow_dim',bone,r*.88,r*.1,(0,r*.30,0),bevel=0,verts=n,**a); ac.Kit.ring(s,'black_steel',bone,r*.80,r*.56,r*.12,(0,r*.18,0),bevel=0,verts=n,**a); ac.Kit.sphere(s,glow,bone,r*.46,(0,r*.22,0),scale=(1,.7,1),seg=10,mirror=mirror)
    def vent(s,bone,size,loc=(0,0,0),rot=(0,0,0),n=5,frame='gunmetal',blade='black_steel',mirror=False):
        """recessed louvre opening towards local -Y"""
        w,h,d=size; t=min(w,h)*.10; B=lambda role,sz,l,ro=(0,0,0),b=0: ac.Kit.box(s,role,bone,sz,l,ro,b,mirror=mirror,detail=False)
        with s.group(loc=loc,rot=rot):
            B('char',(w,d*.3,h),(0,d*.35,0))
            for x in(-1,1): B(frame,(t,d,h+t),(x*w/2,0,0),(0,0,0),t*.25)
            for z in(-1,1): B(frame,(w+t,d,t),(0,0,z*h/2),(0,0,0),t*.25)
            for i in range(n): B(blade,(w-t*.6,d*.75,h/n*.34),(0,-d*.02,h*((i+.5)/n-.5)),(-38,0,0))
    def pick(s,bone,p,n,r,l,t=None,mirror=False,tip='steel_worn',base='black_steel'):
        """cutting tooth: block + cone, pointing along n (leaned towards t)"""
        n=Vector(n).normalized(); d=(n+Vector(t)*.7).normalized() if t is not None else n; p=Vector(p); ac.Kit.tube(s,base,bone,[p-n*l*.35,p+d*l*.40],lambda q:r*1.35,5,mirror=mirror); ac.Kit.tube(s,tip,bone,[p+d*l*.35,p+d*l*.75,p+d*l*1.15],lambda q:r*(1-.9*max(0,q-.3)/.7),6,smooth=False,mirror=mirror)
def _ore(N,c):      # raw crystal: deep blue body, facets of different value, only the tips catch light
    a=N.mix(c['frand'],(.002,.022,.085),(.010,.16,.36)); q=N.n('ShaderNodeSeparateXYZ'); N.set(q.inputs[0],c['local']); g=N.ramp(q.outputs[2],.02,.19)
    col=N.mix(N.m('MULTIPLY',g,.60),a,(.12,.55,.85)); col=N.mix(N.m('MULTIPLY',N.ramp(N.noise(c['co'],14,4),.45,.7),.45),col,(.0,.05,.16)); return dict(color=col,metal=0.,rough=.16,emis=N.vm('SCALE',col,scale=.20),height=0.)
ac.CUSTOM['ore']=_ore
