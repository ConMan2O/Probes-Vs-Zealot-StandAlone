"""Shape kit of the Zealot: faceted plates, horns, blade bodies, molten and polished materials. The body is in knight_geo.py."""
import grim, ac, contextlib
from math import *
from mathutils import Vector, Matrix
def gloss(col,rough,edge,metal=.5):
    """polished dark plate: every facet its own value, a clean bright line on the edges, no dirt"""
    def fn(N,c):
        a=ac.hexlin(col); e=N.ramp(N.m('SUBTRACT',1.,N.ao(.014,True)),.10,.34); n=N.noise(c['co'],3,3); k=N.m('ADD',.62,N.m('ADD',N.m('MULTIPLY',c['frand'],.55),N.m('MULTIPLY',n,.5)))
        dark=N.ramp(N.ao(.10),.35,.9,.25,1.); return dict(color=N.mix(N.m('MULTIPLY',e,.75),N.vm('SCALE',N.vm('SCALE',a,scale=k),scale=dark),ac.hexlin(edge)),metal=metal,rough=N.m('ADD',rough,N.m('MULTIPLY',N.noise(c['co'],24,4),.14)),height=N.m('MULTIPLY',c['h'],1.))
    return fn
def palette(st):
    for n in 'ABCLT':
        v=st[n]; ac.CUSTOM.pop('z'+n,None)
        if v[0]=='gloss': [d.pop('z'+n,None) for d in(grim.PAINT,grim.METAL)]; ac.CUSTOM['z'+n]=gloss(*v[1:]); continue
        (grim.PAINT if len(v)==6 else grim.METAL)['z'+n]=v; (grim.METAL if len(v)==6 else grim.PAINT).pop('z'+n,None)
    ac.GLOWS['zE']=st['glow']; a,b=map(ac.hexlin,st['glow'])
    gem=st.get('gem',1); second=[list(map(ac.hexlin,st['glow2']))] if 'glow2' in st else []
    def tint(N,c,t):      # colour of the glow at heat t
        q=N.mix(t,[x*.55 for x in a],N.mix(.45,a,b))
        if second: s=N.n('ShaderNodeSeparateXYZ'); N.set(s.inputs[0],c['geo'].outputs['Position']); w=N.ramp(N.m('ADD',s.outputs[2],N.m('MULTIPLY',s.outputs[1],.5)),.35,1.25,1.,0.); q=N.mix(w,q,N.mix(t,[x*.7 for x in second[0][0]],N.mix(.45,*second[0])))
        return q
    def molten(N,c):      # darker towards the spine, hot along the edge; gem < 1 = lit crystal
        n=N.noise(c['co'],11,6,.7); e=N.ramp(N.m('SUBTRACT',1.,N.ao(.03,True)),.05,.5)
        hot=N.m('ADD',.62,N.m('ADD',N.m('MULTIPLY',e,.30),N.m('MULTIPLY',N.m('SUBTRACT',n,.5),.9)),clamp=True); col=tint(N,c,N.ramp(hot,.25,1.))
        if gem==1: return dict(color=N.vm('SCALE',col,scale=.12),metal=0.,rough=.5,emis=N.vm('SCALE',col,scale=N.ramp(hot,.1,.8,.25,1.)),height=N.m('MULTIPLY',n,-.3))
        k=N.m('ADD',N.m('MULTIPLY',N.m('ADD',.35,N.m('MULTIPLY',c['frand'],.65)),gem),N.m('MULTIPLY',e,.55)); return dict(color=N.vm('SCALE',N.mix(.4,col,(.5,.7,.85)),scale=N.m('ADD',.25,N.m('MULTIPLY',c['frand'],.5))),metal=0.,rough=.10,emis=N.vm('SCALE',col,scale=k),height=0.)
    ac.CUSTOM['zM']=molten
F,D='black_steel','gunmetal'
class Kit(grim.Kit):
    fine=1
    @contextlib.contextmanager
    def frame(s,o,ex,ey,ez):
        M=Matrix((Vector(ex),Vector(ey),Vector(ez))).transposed().to_4x4(); M.translation=o; s.stack.append(s.stack[-1]@M)
        try: yield s
        finally: s.stack.pop()
    def slab(s,role,bone,G,th=.024,bevel=.006,c=(0,0,0),mirror=False,detail=None):
        """faceted plate over a grid of points G[row][col], thickness goes towards c"""
        import bmesh; G=[[Vector(p) for p in r] for r in G]; m,n=len(G),len(G[0]); c=Vector(c); bm=bmesh.new(); O=[];I=[]; s.last=(G,c,bone,mirror); detail=role=='zC' if detail is None else detail
        def way(i,j):
            a=G[j][min(i+1,n-1)]-G[j][max(i-1,0)]; b=G[min(j+1,m-1)][i]-G[max(j-1,0)][i]; return a.cross(b)
        for j in range(m):
            o=[];q=[]
            for i in range(n):
                v=way(i,j); p=G[j][i]; slim=(G[j][-1]-G[j][0]).length<.02      # pointed ends take the direction of the row before and thin out
                if slim: v=way(i,j-1 if j else 1)
                v=v.normalized() if v.length>1e-9 else Vector((0,0,1)); v=-v if v.dot(p-c)<0 else v
                o.append(bm.verts.new(p)); q.append(bm.verts.new(p-v*(th*.2 if slim else th)))
            O.append(o);I.append(q)
        for j in range(m-1):
            for i in range(n-1):
                for L in(O,I): bm.faces.new((L[j][i],L[j][i+1],L[j+1][i+1],L[j+1][i]))
        rim=[(0,i) for i in range(n-1)]+[(j,n-1) for j in range(m-1)]+[(m-1,i) for i in range(n-1,0,-1)]+[(j,0) for j in range(m-1,0,-1)]
        for a,b in zip(rim,rim[1:]+rim[:1]): bm.faces.new((O[a[0]][a[1]],O[b[0]][b[1]],I[b[0]][b[1]],I[a[0]][a[1]]))
        bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=4e-4); return s._put(bm,role,bone,(0,0,0),(0,0,0),min(bevel,th*.42),2,mirror,detail,angle=13)
    def patch(s,role,cells,lift=.004,th=.012,bevel=.0025):
        """small raised pieces lying on the last plate: cells (col0,col1,row0,row1) in grid units of that plate"""
        G,c,bone,mir=s.last; keep=s.last
        def at(u,v):
            i=min(int(u),len(G[0])-2); j=min(int(v),len(G)-2); a,b=u-i,v-j; return (G[j][i]*(1-a)+G[j][i+1]*a)*(1-b)+(G[j+1][i]*(1-a)+G[j+1][i+1]*a)*b
        for c0,c1,r0,r1 in cells:
            q=[[at(c0,v),at(c1,v)] for v in(r0,*[j for j in range(len(G)) if r0+.05<j<r1-.05],r1)]; n=(q[0][1]-q[0][0]).cross(q[-1][0]-q[0][0]).normalized(); n=n if n.dot(q[0][0]-c)>0 else -n; s.slab(role,bone,[[p+n*lift for p in w] for w in q],th=th,bevel=bevel,c=c,mirror=mir,detail=False)
        s.last=keep
    def plate(s,role,bone,rows,A,mul=None,top=None,bot=None,**k):
        """angular wrap: rows (z,rx,ry[,yo[,xo]]), A = angles of the edges (0 front, 90 outside), mul = radius factor per edge, top/bot = z offset per edge of first/last row"""
        n=len(A); mul=mul or [1]*n; top=top or [0]*n; bot=bot or [0]*n; G=[]; m=len(rows)-1
        for j,r in enumerate(rows):
            z,rx,ry,yo,xo=(*r,0,0)[:5]; t=j/m; G.append([(xo+rx*q*sin(radians(a)),yo-ry*q*cos(radians(a)),z+u*(1-t)+v*t) for a,q,u,v in zip(A,mul,top,bot)])
        r=rows[m//2]; yo,xo=(*r,0,0)[3:5]; return s.slab(role,bone,G,c=k.pop('c',(xo,yo,(rows[0][0]+rows[-1][0])/2)),**k)
    def horn(s,role,bone,pts,R,n=6,flat=.6,out=(1,0,0),mirror=False,steps=5,cap=True):
        """tapering faceted spike through points; R = radius at each point; flat = second radius factor"""
        import bmesh; P=grim._smooth([(*p,r) for p,r in zip(pts,R)],steps); bm=bmesh.new(); X=Vector(out); rings=[]
        for i,p in enumerate(P):
            a,b=P[max(i-1,0)],P[min(i+1,len(P)-1)]; d=(Vector(b[:3])-Vector(a[:3])).normalized(); x=(X-d*X.dot(d)).normalized(); y=d.cross(x); r=max(p[3],.0012)
            rings.append([bm.verts.new(Vector(p[:3])+x*cos(2*pi*(q+.5*(n%4==2))/n)*r+y*sin(2*pi*(q+.5*(n%4==2))/n)*r*flat) for q in range(n)])
        for a,b in zip(rings,rings[1:]):
            for q in range(n): bm.faces.new((a[q],a[(q+1)%n],b[(q+1)%n],b[q]))
        bm.faces.new(rings[0]); bm.faces.new(rings[-1]); return s._put(bm,role,bone,(0,0,0),(0,0,0),.0026,1,mirror,False,angle=30)
    def edge(s,role,bone,st,thick,mirror=False,detail=False,a=0.,b=1.,x=0,t0=.35,t1=.02):
        """blade body: stations (z,y_back,y_edge); covers a..b of the width, half thickness runs t0 -> t1 of `thick`, full in the middle for a=0"""
        import bmesh; bm=bmesh.new(); R=[]; wide=max(abs(q[2]-q[1]) for q in st)*.55
        for z,ya,yb,*_ in st:
            k=min(1,.06+abs(yb-ya)/wide); p,q=ya+(yb-ya)*a,ya+(yb-ya)*b; h0,h1=thick*t0*k+.0008,thick*t1*k+.0008; R.append([bm.verts.new(v) for v in((x-h0,p,z),(x+h0,p,z),(x+h1,q,z),(x-h1,q,z))])
        for u,v in zip(R,R[1:]):
            for i in range(4): bm.faces.new((u[i],u[(i+1)%4],v[(i+1)%4],v[i]))
        bm.faces.new(R[0]); bm.faces.new(R[-1]); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=3e-4); return s._put(bm,role,bone,(0,0,0),(0,0,0),.0022,1,mirror,detail,angle=16)
    def frametube(s,bone,R,role=F,p=2.4,n=12,**k): s.shell(role,bone,[(z,rx,ry,-180,180,(q+[0,0])[0],(q+[0,0])[1]) for z,rx,ry,*q in R],.02,n//2,power=p,detail=False,**k)
M=dict(mirror=True); MN=dict(mirror=True,detail=False); N=dict(detail=False)
def smooth(st,k=4): return grim._smooth(st,k)
def rim(st,a,b): return [(z,ya+(yb-ya)*a,ya+(yb-ya)*b) for z,ya,yb,*_ in st]
