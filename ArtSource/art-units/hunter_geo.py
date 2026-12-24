"""The Zealot: a hunched, horned hunting suit on raptor legs. One body, eight more suits (hunter_skins.py) made from the same parts:
helm, shoulder, blade, back, cloth and leg variants plus a palette. Faceted plates, dark steel, blood red, ember."""
import grim, ac, contextlib
from math import *
from mathutils import Vector, Matrix
HIP,KNEE,ANK,BALL=(.17,.02,1.13),(.255,-.170,.775),(.285,.165,.435),(.300,-.050,.060)
SHO,ELB,WRI=(.430,.02,1.735),(.625,.120,1.395),(.680,-.080,1.085)
HEAD=(0,-.215,1.885); BX,BROLL=.120,-32      # blade: distance from the forearm axis, roll of its flat side
BASE=dict(id='',helm='horned',shoulder='lames',blade='falx',back='fins',cloth='torn',leg='claw',glow=('ff3a05','ffb45c'),
 A=('5e0d0a',.42,'1c0b0a',.62,.70,.35), B=('330a0a',.46,'140809',.62,.70,.35), C=('1d2025',.50,'0c0d0f',.75,.55,.3), L=('330a0b',.86,'1a0707',.0,.80,.6), T=('7d848b',.32,'d4dade',.55))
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
# ---------------------------------------------------------------- blades (local frame of the forearm: +Z to the hand, +Y edge side)
def rim(st,a,b): return [(z,ya+(yb-ya)*a,ya+(yb-ya)*b) for z,ya,yb,*_ in st]
def blade(k,kind):
    W='Blade_L'; B='Forearm_L'
    k.box(D,B,(.060,.150,.200),(0,.0,.300),bevel=.012,**M); k.plate('zC',B,[(.17,.055,.095),(.30,.062,.105),(.415,.045,.085)],[-20,35,90,145,200],top=[.0,-.02,-.03,-.02,0],th=.016,**M); k.box('zT',B,(.075,.055,.050),(0,-.045,.385),bevel=.006,**MN); k.bolts(F,B,[(.060,.030,.26),(.060,.030,.33)],.010,(1,0,0),**M)
    if kind=='falx':      # wide scimitar, back barb, tonfa spike behind the elbow
        st=smooth([(.36,-.055,.050),(.52,-.062,.105),(.74,-.070,.125),(.98,-.092,.085),(1.20,-.135,-.010),(1.40,-.215,-.200)])
        k.edge('zC',W,st,.050,a=0,b=.46,t0=.22,t1=.5,**M); k.edge('zM',W,st,.050,a=.44,b=1,t0=.46,t1=.03,**M); k.edge('zT',W,rim(st[:-3],-.10,.07),.052,t0=.18,t1=.30,**M)
        k.prism('zC',W,[(-.060,.60),(-.066,.76),(-.150,.83),(-.115,.68)],.022,axis='X',bevel=.006,**MN)
        k.edge('zM',W,rim(st[3:-6],.20,.27),.062,t0=.42,t1=.42,**M)
        k.edge('zC',B,smooth([(.22,-.05,.055),(.05,-.045,.080),(-.12,-.02,.090),(-.32,.075,.085)]),.040,t0=.4,t1=.08,**M)
    if kind=='glaive':    # Sovereign: long straight royal sword with a cross guard
        st=smooth([(.36,-.045,.045),(.50,-.070,.070),(.80,-.062,.062),(1.10,-.058,.058),(1.32,-.045,.045),(1.50,-.001,.001)])
        k.edge('zC',W,st,.05,a=.30,b=.70,t0=.5,t1=.5,**M)
        for a,b in((.31,-.02),(.69,1.02)): k.edge('zM',W,st,.05,a=a,b=b,t0=.44,t1=.03,**M)
        k.prism('zT',B,[(-.045,.40),(.045,.40),(.165,.50),(.120,.40),(.050,.33),(-.050,.33),(-.120,.40),(-.165,.50)],.050,axis='X',bevel=.008,**M); k.edge('zE',W,rim(st[2:-6],.47,.53),.06,t0=.48,t1=.48,**M)
        k.edge('zT',B,smooth([(.18,-.03,.03),(.0,-.035,.035),(-.30,-.002,.002)]),.05,t0=.4,t1=.4,**M)
    if kind=='saber':     # Ash: thin broken twin sabres
        for x,l,s in((-.030,1.0,0),(.040,.82,.03)):
            st=smooth([(.36,-.03+s,.045+s),(.60,-.035+s,.060+s),(.36+.62*l,-.055+s,.030+s),(.36+.95*l,-.13+s,-.09+s),(.36+1.02*l,-.17+s,-.165+s)]); k.edge('zC',W,st,.034,a=0,b=.5,t0=.25,t1=.5,x=x,**M); k.edge('zM',W,st,.034,a=.48,b=1,t0=.48,t1=.03,x=x,**M)
        k.edge('zC',B,smooth([(.20,-.03,.05),(.0,-.02,.06),(-.22,.05,.052)]),.036,t0=.4,t1=.08,**M)
    if kind=='shard':     # Frost: faceted ice crystals
        for x,y,l,w,tilt in((0,0,1.02,.095,0),(.035,.055,.62,.060,7),(-.030,-.060,.50,.055,-8)):
            with k.group(loc=(x,y,.34),rot=(-tilt,0,0)):
                st=[(0,-w*.5,w*.5),(l*.25,-w,w*.9),(l*.72,-w*.72,w*.62),(l,-.002,.002)]; k.edge('zM',W,st,.085,a=.5,b=1,t0=.5,t1=.05,**M); k.edge('zM',W,st,.085,a=.5,b=0,t0=.5,t1=.05,**M)
        k.edge('zM',B,[(.18,-.04,.04),(-.04,-.05,.05),(-.26,.03,.034)],.06,t0=.4,t1=.1,**M)
    if kind=='needle':    # Phantom: long thin rapier fork
        for y,l in((-.050,1.12),(.050,.98)): st=smooth([(.36,y-.022,y+.022),(.70,y-.026,y+.026),(.36+l*.8,y-.018,y+.018),(.36+l,y-.001,y+.001)]); k.edge('zC',W,st,.040,a=0,b=.42,t0=.1,t1=.5,**M); k.edge('zM',W,st,.040,a=.40,b=1,t0=.5,t1=.05,**M)
        k.edge('zC',B,smooth([(.18,-.03,.03),(-.05,-.028,.028),(-.40,-.001,.001)]),.040,t0=.4,t1=.3,**M)
    if kind=='cleaver':   # Warlord: brutal slab with teeth
        st=[(.36,-.075,.075),(.46,-.085,.150),(.98,-.085,.185),(1.16,-.080,.120),(1.25,-.075,-.040)]; k.edge('zC',W,st,.066,a=0,b=.62,t0=.42,t1=.5,**M); k.edge('zM',W,st,.066,a=.60,b=1,t0=.48,t1=.03,**M)
        for i in range(4): k.prism('zT',W,[(-.080,.52+.13*i),(-.080,.62+.13*i),(-.150,.545+.13*i)],.030,axis='X',bevel=.006,**MN)
        for z in(.55,.80): k.cyl(F,W,.026,.075,(0,-.02,z),axis='X',bevel=.005,verts=14,**MN)
        k.box('zC',B,(.055,.120,.16),(0,.01,.05),bevel=.010,**M); k.horn('zT',B,[(0,.0,.0),(0,.02,-.14),(0,.07,-.24)],[.05,.035,.002],flat=.8,**M)
    if kind=='crescent':  # Eclipse: open crescent moon
        O=[];n=22
        for i in range(n+1):
            t=i/n; a=radians(-68+150*t); r=.47; w=.105*sin(pi*min(1,max(0,.06+.92*t)))**.8+.002; O.append((a,r,w))
        def moon(role,f0,f1,h0,h1):
            G=[]
            import bmesh; bm=bmesh.new(); R=[]
            for a,r,w in O:
                p=lambda f:(.30-(r-w*f)*cos(a)*1.0-.06,.80+(r-w*f)*sin(a)*1.18)
                (y0,z0),(y1,z1)=p(f0),p(f1); k_=min(1,w/.05); R.append([bm.verts.new(v) for v in((-h0*k_-.0008,-y0+.07,z0),(h0*k_+.0008,-y0+.07,z0),(h1*k_+.0008,-y1+.07,z1),(-h1*k_-.0008,-y1+.07,z1))])
            for u,v in zip(R,R[1:]):
                for i in range(4): bm.faces.new((u[i],u[(i+1)%4],v[(i+1)%4],v[i]))
            bm.faces.new(R[0]); bm.faces.new(R[-1]); k._put(bm,role,W,(0,0,0),(0,0,0),.002,1,True,False,angle=16)
        moon('zM',0,.52,.0015,.021); moon('zC',.5,1.35,.024,.010); k.box('zC',W,(.05,.075,.20),(0,-.030,.45),bevel=.01,**M)
        k.edge('zC',B,smooth([(.20,-.04,.04),(.0,-.02,.05),(-.28,.09,.095)]),.040,t0=.4,t1=.08,**M)
    if kind=='monolith':  # Obsidian: heavy angular volcanic glass
        st=[(.34,-.070,.070),(.50,-.100,.110),(.95,-.080,.130),(1.12,-.060,.080),(1.36,-.095,-.092)]; k.edge('zA',W,st,.075,a=0,b=.72,t0=.18,t1=.5,**M); k.edge('zM',W,st,.075,a=.71,b=1,t0=.44,t1=.03,**M)
        k.edge('zE',W,[(.50,-.02,-.010),(.70,.02,.030),(.86,-.01,.0),(1.02,.0,.004)],.086,t0=.42,t1=.42,**M); k.edge('zA',B,[(.20,-.05,.06),(-.02,-.06,.075),(-.30,.05,.055)],.060,t0=.4,t1=.1,**M)
    if kind=='infinite':  # layered royal glaive of pure light, three floating segments
        for z0,z1,w0,w1,s in((.36,.70,.070,.110,0),(.73,1.06,.115,.085,.0),(1.09,1.52,.082,.001,-.06)):
            st=[(z0,-w0*.8,w0),(z0*.5+z1*.5,-(w0+w1)*.40,(w0+w1)*.52+.012),(z1,-w1*.8+s,w1+s)]; k.edge('zC',W,st,.055,a=0,b=.40,t0=.2,t1=.5,**M); k.edge('zM',W,st,.055,a=.39,b=1,t0=.46,t1=.03,**M); k.edge('zT',W,rim(st,-.12,.05),.055,t0=.15,t1=.30,**M)
        k.edge('zE',W,[(.40,-.012,.012),(.9,-.012,.012),(1.30,-.02,-.004)],.030,t0=.5,t1=.5,**M)
        k.edge('zM',B,smooth([(.18,-.04,.05),(-.05,-.035,.065),(-.36,.05,.054)]),.044,t0=.4,t1=.08,**M); k.prism('zT',B,[(-.05,.40),(.05,.40),(.150,.47),(.07,.33),(-.07,.33),(-.150,.47)],.060,axis='X',bevel=.008,**M)
# ---------------------------------------------------------------- helms (origin = middle of the skull, front -Y)
def face(k,brow='zA',mask='zC',cheek='zB',v=.055,slit=.024,w=.115,chin=-.175,glowrole='zE'):
    """brow shell over a V slit over a pointed mask"""
    k.frametube('Head',[(-.12,.050,.070,-.02),(-.04,.080,.105,.0),(.05,.090,.120,.01),(.11,.070,.095,.02),(.15,.03,.045,.03)],role='zC')
    X=[-w,-w*.86,-w*.42,0,w*.42,w*.86,w]; Y=[.02,-.075,-.150,-.185,-.150,-.075,.02]; Z=[v,v*.80,v*.30,-.008,v*.30,v*.80,v]
    k.slab(brow,'Head',[[(x*.42,y*.10+.075,.172-.012*abs(x/w)) for x,y in zip(X,Y)],[(x*.80,y*.62+.01,.135-.030*abs(x/w)) for x,y in zip(X,Y)],[(x*1.02,y*1.06,z+.030) for x,y,z in zip(X,Y,Z)],[(x,y,z+.006) for x,y,z in zip(X,Y,Z)]],th=.018,c=(0,.02,.02))
    k.slab(glowrole,'Head',[[(x*.93,y*.93+.006,z+.014) for x,y,z in zip(X,Y,Z)],[(x*.93,y*.93+.006,z-slit-.008) for x,y,z in zip(X,Y,Z)]],th=.010,bevel=.001,c=(0,.05,0),detail=False)
    k.slab(mask,'Head',[[(x*f,y*g,z*h-slit+dz) for x,y,z in zip(X[1:-1],Y[1:-1],Z[1:-1])] for f,g,h,dz in((1.0,1.0,1,0),(.92,1.03,.6,-.045),(.62,1.0,.3,-.10),(.26,.92,0,chin+slit))],th=.018,c=(0,.02,-.05))
    k.slab(cheek,'Head',[[(w*1.03,.045,v-.02),(w*1.06,-.04,v-.030),(w*.90,-.105,v*.6-.032)],[(w*1.02,.055,-.045),(w*1.04,-.04,-.060),(w*.84,-.120,-.062)],[(w*.70,.02,-.110),(w*.74,-.070,-.135),(w*.58,-.140,-.165)]],th=.016,c=(0,0,0),**M)
    k.slab('zC','Head',[[(0,.115,.10),(.05,.105,.10),(.095,.05,.10)],[(0,.150,.02),(.065,.130,.02),(.108,.05,.02)],[(0,.135,-.08),(.06,.115,-.08),(.090,.05,-.07)]],th=.016,c=(0,0,0),**M)
def crestline(k,role,pts,w=.018,bone='Head'): k.prism(role,bone,pts,w,axis='X',bevel=.006,detail=False)
def helm(k,kind):
    H='Head'
    if kind=='horned':
        face(k); crestline(k,'zB',[(-.196,.028),(-.202,.060),(-.110,.165),(.050,.232),(.190,.235),(.080,.170),(-.060,.120),(-.150,.040)],.030); crestline(k,'zT',[(-.206,.02),(-.211,.052),(-.168,.105),(-.165,.06)],.016)
        k.horn('zC',H,[(.075,.0,.085),(.165,.02,.130),(.235,.085,.205),(.245,.150,.330),(.205,.175,.470)],[.044,.042,.034,.021,.001],flat=.72,**M)
        for t,(p,r) in enumerate((((.128,.008,.108),.047),((.180,.03,.142),.044))): k.horn('zT',H,[p,(p[0]+.018,p[1]+.007,p[2]+.012)],[r,r],flat=.74,steps=1,**M)
        k.horn('zC',H,[(.095,-.035,-.050),(.125,-.090,-.120),(.095,-.170,-.175),(.045,-.215,-.190)],[.026,.023,.014,.001],flat=.7,**M)      # mandibles
    if kind=='crown':     # Sovereign: closed king's helm, tall five point crown
        face(k,mask='zA',cheek='zA',v=.040,slit=.020)
        for a,h in((0,.30),(34,.25),(70,.20),(108,.17)):
            for s in((1,) if a==0 else(1,-1)):
                b=radians(a*s); d=Vector((sin(b),-cos(b),0)); c=Vector((0,.01,.09)); q=Vector((cos(b),sin(b),0)); rr=Vector((.112,.150,0)); o=c+Vector((d.x*rr.x,d.y*rr.y,0)); k.slab('zT',H,[[o-q*.036,o+d*.012,o+q*.036],[o-q*.026+d*.025+Vector((0,0,h*.45)),o+d*.040+Vector((0,0,h*.45)),o+q*.026+d*.025+Vector((0,0,h*.45))],[o-q*.001+d*.045+Vector((0,0,h)),o+d*.047+Vector((0,0,h)),o+q*.001+d*.045+Vector((0,0,h))]],th=.014,c=(0,.01,.10),detail=False)
        k.box('zE',H,(.020,.012,.055),(0,-.172,.125),(-14,0,0),.004,**N)
    if kind=='hood':      # Ash: ragged hood over a burnt mask
        face(k,brow='zC',cheek='zC',v=.03,slit=.030)
        A=[-150,-95,-55,-25,0,25,55,95,150]; k.plate('zL',H,[(-.22,.215,.150,.05),(-.06,.165,.165,.03),(.08,.150,.205,.02),(.17,.105,.190,.04),(.235,.02,.06,.10)],[a for a in A],[1.05,1,.97,1.02,1.12,1.02,.97,1,1.05],top=[-.05,.03,.12,.22,.27,.22,.12,.01,-.06],th=.016,c=(0,.04,0))
        k.horn('zC',H,[(.10,.05,.13),(.150,.13,.21),(.140,.24,.24)],[.026,.018,.001],**M)
    if kind=='ice':       # Frost: swept crown of icicles
        face(k,v=.065)
        for x,y,z,dx,dy,l,r in((0,.0,.15,0,.45,.36,.034),(.050,.02,.14,.20,.5,.31,.030),(.095,.04,.10,.50,.55,.27,.028),(.110,.06,.03,.80,.6,.20,.024)):
            d=Vector((dx,dy,1)).normalized(); o=Vector((x,y,z)); [k.horn('zM' if l>.3 else 'zT',H,[o,o+d*l*.4,o+d*l],[r,r*.85,.001],n=5,flat=.8,mirror=x>0)]
        k.slab('zT',H,[[(.045,-.165,-.10),(.075,-.13,-.09),(.10,-.07,-.07)],[(.040,-.165,-.24),(.065,-.13,-.20),(.09,-.07,-.15)]],th=.014,**M)
    if kind=='veil':      # Phantom: tall narrow blank mask, single vertical fin
        k.frametube(H,[(-.12,.050,.070,-.02),(.0,.085,.11),(.11,.070,.10,.02),(.18,.03,.05,.05)],role='zC')
        X=[-1,-.55,0,.55,1]; k.slab('zA',H,[[(x*w,y0+(1-abs(x))*-d,z) for x in X] for z,w,y0,d in((.30,.012,.10,.02),(.16,.075,.0,.10),(.02,.105,-.03,.145),(-.12,.075,-.06,.115),(-.27,.010,-.12,.03))],th=.018,c=(0,.08,0))
        k.box('zE',H,(.060,.010,.016),(.044,-.132,.035),(0,-24,34),.002,**MN); k.box('zE',H,(.010,.012,.10),(0,-.180,-.055),(-8,0,0),.002,**N)
        k.slab('zB',H,[[(.03,.03,.22),(.07,.10,.20),(.05,.20,.24)],[(.105,.0,.03),(.120,.09,.02),(.085,.24,.06)],[(.085,.0,-.16),(.110,.08,-.20),(.08,.20,-.24)]],th=.014,c=(0,.05,0),**M)
        k.horn('zT',H,[(0,.06,.16),(0,.05,.33),(0,.11,.47),(0,.24,.56)],[.085,.062,.036,.001],flat=.24,out=(0,1,0))
    if kind=='bull':      # Warlord: heavy helm, wide forward bull horns
        face(k,brow='zC',mask='zB',cheek='zC',v=.045,slit=.026,w=.130); k.box('zT',H,(.05,.04,.17),(0,-.165,-.045),(-6,0,0),.008,**N)
        k.horn('zT',H,[(.09,.02,.07),(.24,.05,.085),(.345,-.02,.15),(.355,-.15,.25),(.31,-.23,.33)],[.056,.052,.042,.026,.001],flat=.85,**M)
        k.horn('zC',H,[(.125,.028,.075),(.165,.035,.078)],[.064,.064],flat=.9,steps=1,**M); crestline(k,'zA',[(-.17,.07),(-.10,.19),(.10,.22),(.16,.10),(.0,.13)],.060)
    if kind=='halo':      # Eclipse: smooth dark helm in front of a sun ring
        face(k,brow='zA',mask='zA',cheek='zA',v=.03,slit=.018); k.ring('zT',H,.285,.262,.022,(0,.135,.10),(-14,0,0),.004,verts=36,axis='Y',**N); k.ring('zM',H,.262,.246,.014,(0,.135,.10),(-14,0,0),.002,verts=36,axis='Y',**N)
        for i in range(12):
            a=radians(30*i); l=.13 if i%3==0 else .07; d=Vector((sin(a),0,cos(a))); 
            with k.group(loc=(0,.135,.10),rot=(-14,0,0)): k.horn('zT',H,[d*.280,d*(.280+l)],[.018,.001],n=4,flat=.6,steps=1,out=(0,1,0)) if abs(i-6)>1 else None
        k.box(F,H,(.03,.13,.03),(0,.09,.10),bevel=.004,**N)
    if kind=='prow':      # Obsidian: faceted wedge, swept slab horns
        face(k,brow='zA',mask='zA',cheek='zA',v=.075,slit=.018); 
        k.slab('zA',H,[[(.02,-.17,.10),(.075,-.09,.115),(.120,.01,.10)],[(.03,.05,.24),(.09,.10,.22),(.140,.13,.16)],[(.10,.30,.34),(.14,.30,.31),(.165,.29,.26)]],th=.030,c=(0,.05,.0),**M); crestline(k,'zE',[(-.150,.105),(-.02,.205),(.12,.265),(.10,.245),(-.01,.18),(-.14,.09)],.012)
    if kind=='infinite':  # horned crown before a burning halo
        face(k,brow='zA',mask='zT',cheek='zA',v=.060,slit=.028)
        k.horn('zT',H,[(.075,.0,.085),(.175,.01,.135),(.250,.05,.235),(.235,.09,.390),(.160,.09,.540)],[.040,.040,.033,.022,.001],flat=.75,**M); k.horn('zA',H,[(.05,.0,.14),(.085,.03,.25),(.075,.06,.40)],[.030,.022,.001],**M)
        crestline(k,'zT',[(-.200,.02),(-.205,.09),(-.12,.21),(-.055,.42),(-.02,.24),(.06,.17),(-.10,.12)],.024); k.box('zE',H,(.018,.014,.060),(0,-.178,.115),(-22,0,0),.003,**N)
        with k.group(loc=(0,.17,.16),rot=(-14,0,0)):
            k.ring('zM',H,.330,.312,.016,(0,0,0),bevel=.002,verts=40,axis='Y',**N); k.ring('zT',H,.352,.336,.026,(0,0,0),bevel=.004,verts=40,axis='Y',arc=(-200,20),**N)
            for i in range(-4,5): a=radians(25*i); d=Vector((sin(a),0,cos(a))); k.horn('zM' if i%2 else 'zT',H,[d*.350,d*(.44 if i%2 else .50)],[.020,.001],n=4,flat=.6,steps=1,out=(0,1,0))
# ---------------------------------------------------------------- shoulders (frame: +Z out along the arm, -Y up, +X forward)
def shoulder(k,kind):
    P='Pauldron_L'; f=radians(38); c,s=cos(f),sin(f)
    k.sphere(D,'Shoulder_L',.105,(.365,.02,1.725),seg=14,**M); k.cyl(F,'Shoulder_L',.075,.14,(.405,.02,1.725),axis='X',bevel=.012,verts=16,**M); k.piston('Chest','Shoulder_L',(.225,-.240,1.70),(.375,-.115,1.755),.016,**M)
    A7=[-118,-78,-38,0,38,78,118]
    with k.frame((.470,.02,1.800),(0,-1,0),(-s,0,-c),(c,0,-s)):
        def lame(role,rows,A=A7,mul=None,rimrole='zT',**kw):
            k.plate(role,P,rows,A,mul,**kw,**M)
            if rimrole: z,rx,ry,*q=rows[-1]; b=kw.get('bot') or [0]*len(A); k.plate(rimrole,P,[(z-.026,rx+.002,ry+.002,*q),(z+.006,rx+.007,ry+.007,*q)],A,mul,top=b,bot=b,th=.020,bevel=.003,**MN)
        core=lambda r=1: k.sphere('zC',P,.135*r,(0,0,-.02),scale=(1.1,1,1.15),seg=10,**M) and None or k.frametube(P,[(-.12,.10*r,.09*r),(.0,.165*r,.150*r),(.12,.170*r,.155*r),(.22,.12*r,.11*r)],**M)
        if kind=='lames':
            core(); mu=[1,.98,1.03,1.10,1.03,.98,1]
            lame('zB',[(.17,.196,.172),(.25,.200,.176),(.330,.180,.158)],mul=mu,bot=[-.05,-.01,.02,.055,.02,-.01,-.05]); lame('zA',[(.05,.222,.196),(.14,.236,.210),(.215,.226,.200)],mul=mu,bot=[-.04,0,.02,.05,.02,0,-.04])
            lame('zA',[(-.185,.140,.120),(-.085,.236,.205),(.02,.258,.236),(.095,.262,.238)],mul=mu,top=[.05,.02,0,-.03,0,.02,.05],bot=[-.05,0,.02,.055,.02,0,-.05]); 
            k.patch('zB',[(1.12,1.88,1.2,2.55),(4.12,4.88,1.2,2.55)],.006,.014); k.patch(F,[(2.25,2.8,2.0+.18*i,2.08+.18*i) for i in range(3)]+[(3.2,3.75,2.0+.18*i,2.08+.18*i) for i in range(3)],.003); k.patch('zT',[(2.2,2.86,1.35,1.52),(2.2,2.7,1.64,1.80)],.003,.010)
            k.horn('zC',P,[(0,-.215,-.05),(0,-.330,-.060),(0,-.455,-.02),(0,-.560,.07)],[.070,.056,.034,.001],n=6,flat=.42,out=(0,.3,1),**M); k.horn('zT',P,[(0,-.232,.0),(0,-.250,-.002)],[.084,.080],flat=.46,out=(0,.3,1),steps=1,**M)
            for x in(-.115,.115): k.horn('zC',P,[(x,-.185,.02),(x*1.35,-.262,.04),(x*1.7,-.325,.12)],[.034,.025,.001],flat=.6,out=(0,.3,1),**M)
        if kind=='throne':    # Sovereign: tall upright winged shoulders
            core(); lame('zA',[(-.16,.15,.13),(-.03,.235,.215),(.10,.250,.235)],bot=[-.04,0,0,.03,0,0,-.04]); lame('zB',[(.07,.215,.19),(.20,.215,.195),(.30,.185,.17)],bot=[-.04,0,0,.03,0,0,-.04])
            for i,(l,o) in enumerate(((.46,-.10),(.36,.0),(.26,.10))): k.slab('zT' if i==0 else 'zA',P,[[(-.10+.02*i,-.20,o-.02),(0,-.235,o+.01),(.10-.02*i,-.20,o-.02)],[(-.085,-.20-l*.5,o-.06),(0,-.21-l*.5,o-.03),(.085,-.20-l*.5,o-.06)],[(-.006,-.20-l,o-.02),(0,-.205-l,o-.015),(.006,-.20-l,o-.02)]],th=.020,c=(0,-.2,-.6),**M)
        if kind=='tatter':    # Ash: one cracked shell and a cloth mantle
            core(); lame('zA',[(-.17,.13,.11),(-.05,.215,.19),(.08,.225,.205)],bot=[-.02,.03,-.03,.04,-.01,.05,-.03],rimrole=None); k.plate('zL',P,[(.03,.232,.205),(.18,.245,.215),(.34,.225,.19)],[-125,-90,-55,-20,15,50,85,125],[1,1.04,.98,1.05,.98,1.04,.98,1.02],bot=[.03,.12,-.03,.16,.0,.18,.02,.08],th=.012,**M)
            for x,l in((-.10,.13),(.02,.20),(.11,.10)): k.horn('zC',P,[(x,-.18,.0),(x*1.2,-.22-l*.6,.0),(x*1.3,-.22-l,.05)],[.030,.022,.001],**M)
        if kind=='glacier':   # Frost: ice growing out of the plates
            core(); lame('zA',[(-.16,.14,.12),(-.03,.225,.20),(.10,.24,.215)],bot=[-.04,0,.02,.05,.02,0,-.04]); lame('zB',[(.08,.205,.18),(.20,.205,.18),(.30,.18,.155)],bot=[-.03,0,0,.04,0,0,-.03])
            for x,z,l,r,dx,dz in((0,-.04,.42,.058,0,.10),(-.09,-.02,.30,.045,-.35,.05),(.09,.0,.28,.043,.35,.15),(.0,.10,.24,.040,.05,.55),(-.12,.10,.17,.032,-.5,.5),(.13,-.09,.18,.032,.5,-.2)):
                d=Vector((dx,-1,dz)).normalized(); o=Vector((x,-.17,z)); k.horn('zM',P,[o,o+d*l*.62,o+d*l],[r,r*.9,.001],n=5,flat=.85,steps=1,**M)
        if kind=='wing':      # Phantom: sleek layered feather blades going back
            core(.9)
            for i,(x,z,l,w) in enumerate(((.10,-.09,.60,.070),(.02,.0,.68,.078),(-.06,.09,.56,.070),(-.12,.17,.42,.058))):      # four feather blades swept up and back
                k.horn('zA' if i%2==0 else 'zB',P,[(x,-.135,z),(x-.10,-.225-.06*l,z+.01),(x-.22-.25*l,-.24-.36*l,z+.01),(x-.30-.55*l,-.22-.72*l,z-.03)],[w,w*1.05,w*.72,.001],flat=.26,out=(0,0,1),**M); k.horn('zE',P,[(x-.06,-.205-.05*l,z+.018),(x-.20-.22*l,-.245-.34*l,z+.022)],[.011,.004],flat=.8,out=(0,0,1),**M)
            k.plate('zA',P,[(.02,.205,.185),(.16,.205,.185),(.30,.165,.150)],[-20,20,60,100],bot=[.06,.02,0,-.04],**M)
        if kind=='bastion':   # Warlord: boxy siege plates with studs and tusks
            core(1.1); mu=[1.05,1.08,1.16,1.0,1.16,1.08,1.05]
            lame('zA',[(-.20,.18,.16),(-.12,.255,.230),(.06,.275,.250),(.12,.275,.250)],mul=mu); lame('zC',[(.09,.235,.21),(.24,.235,.21)],mul=mu); lame('zB',[(.21,.205,.185),(.36,.19,.17)],mul=mu)
            for x in(-.17,0,.17): k.horn('zT',P,[(x,-.225,-.03),(x*1.05,-.300,-.03),(x*1.15,-.415,.02)],[.044,.036,.001],flat=.9,**M)
            k.bolts('steel_worn',P,[(x,-.262+abs(x)*.12,.085) for x in(-.09,.09)],.016,(0,-1,0),**M)
        if kind=='moon':      # Eclipse: round discs with a glowing rim
            core(); A=[-125,-95,-65,-35,-5,25,55,85,120]; lame('zA',[(-.17,.10,.09),(-.10,.20,.185),(.02,.255,.240),(.12,.262,.246)],A=A); lame('zM',[(.10,.225,.205),(.150,.226,.206)],A=A,rimrole=None,th=.012,bevel=.002,detail=False); lame('zA',[(.13,.222,.20),(.24,.21,.19),(.33,.17,.15)],A=A)
            for a0,a1,r in((200,340,.34),): k.ring('zT',P,r,r-.030,.022,(0,-.04,-.05),(0,0,0),.005,verts=30,arc=(a0,a1),**M)
            k.horn('zT',P,[(0,-.36,-.05),(0,-.50,-.03)],[.028,.001],n=4,flat=.6,steps=1,**M)
        if kind=='block':     # Obsidian: huge raw facets
            core(); k.slab('zA',P,[[(-.10,-.08,-.20),(0,-.12,-.22),(.10,-.08,-.20)],[(-.255,-.10,-.04),(-.03,-.300,-.08),(.235,-.13,-.02)],[(-.280,-.03,.12),(.03,-.265,.14),(.265,-.04,.10)],[(-.20,.03,.24),(.0,-.17,.31),(.20,.02,.22)]],th=.05,bevel=.010,c=(0,.1,.05),**M)
            k.slab('zB',P,[[(-.215,.0,.20),(0,-.185,.24),(.205,.0,.18)],[(-.17,.05,.34),(.0,-.14,.40),(.17,.05,.33)]],th=.035,c=(0,.1,.2),**M)
            for q in(((-.03,-.29,-.09),(-.10,-.50,-.05),.075),((.09,-.22,-.02),(.17,-.36,.06),.052)): o,e=map(Vector,q[:2]); k.horn('zA',P,[o,o.lerp(e,.55),e],[q[2],q[2]*.8,.002],n=5,flat=.7,steps=1,**M)
            k.slab('zE',P,[[(-.13,-.205,.02),(-.12,-.215,.03)],[(.035,-.272,.135),(.045,-.268,.150)]],th=.02,bevel=.001,c=(0,.2,0),**MN)
        if kind=='infinite':  # rising wings of light over golden lames
            core(); mu=[1,.98,1.03,1.10,1.03,.98,1]
            lame('zA',[(-.18,.14,.12),(-.07,.236,.21),(.09,.262,.24)],mul=mu,bot=[-.05,0,.02,.06,.02,0,-.05]); lame('zB',[(.05,.222,.20),(.20,.226,.20)],mul=mu,bot=[-.04,0,.02,.05,.02,0,-.04]); lame('zA',[(.17,.196,.172),(.33,.178,.156)],mul=mu,bot=[-.05,0,.02,.055,.02,0,-.05])
            for i,(x,l,z) in enumerate(((0,.56,-.06),(-.10,.47,-.10),(.09,.40,.0),(-.18,.34,-.12))):
                o=Vector((x,-.20,z)); t=Vector((x*2.1-.05,-.20-l,z+.10)); m=o.lerp(t,.5)+Vector((0,0,-.05)); k.horn('zT',P,[o,m,t],[.050,.040,.001],flat=.36,out=(0,.3,1),**M); k.horn('zM',P,[o.lerp(t,.2)+Vector((0,-.01,.012)),m+Vector((0,-.01,.022)),o.lerp(t,.86)+Vector((0,0,.010))],[.020,.022,.001],flat=.5,out=(0,.3,1),**M)
    k.plate('zC','PauldronLow_L',[(1.60,.115,.120,.05,.505),(1.52,.120,.125,.065,.545),(1.45,.105,.110,.08,.580)],[10,55,100,145],bot=[.02,-.02,-.02,.02],th=.018,**M)
# ---------------------------------------------------------------- back
def back(k,kind):
    k.box(D,'Chest',(.32,.17,.36),(0,.260,1.62),(-10,0,0),.024,taper=(.85,.8)); 
    for i in range(5): z=1.47+.075*i; k.slab('zC','Chest',[[(-.055,.345+.028*sin(i),z+.02),(0,.385,z+.035),(.055,.345+.028*sin(i),z+.02)],[(-.045,.355,z-.035),(0,.405,z-.030),(.045,.355,z-.035)]],th=.03,c=(0,.2,z)); 
    for i in range(4): k.box('zE','Chest',(.050,.016,.012),(0,.362,1.500+.075*i),bevel=.002,**N)
    k.slab('zA','Chest',[[(.045,.300,1.905),(.150,.255,1.895),(.255,.150,1.845)],[(.070,.385,1.77),(.195,.335,1.765),(.310,.205,1.745)],[(.075,.385,1.62),(.200,.330,1.60),(.300,.215,1.59)]],th=.030,c=(0,0,1.65),**M); k.patch(F,[(1.16,1.84,1.14+.18*i,1.22+.18*i) for i in range(4)],.003); k.patch('zB',[(.14,.86,.18,.86)],.007,.014)      # carapace hump
    k.slab('zB','Chest',[[(.075,.372,1.60),(.190,.318,1.585),(.285,.205,1.575)],[(.060,.315,1.42),(.150,.270,1.41),(.225,.180,1.40)]],th=.024,c=(0,0,1.55),**M)
    k.hose('Chest',[(.12,.32,1.44),(.235,.29,1.40),(.29,.19,1.47),(.245,.10,1.52)],.018,**M)
    fins={'Fin_L':((.115,.34,1.83),(-38,20,0),1),'Fin2_L':((.215,.30,1.66),(-50,48,0),.85)}
    for b,(o,r,sc) in fins.items():
        with k.group(loc=o,rot=r,scale=sc):
            k.cyl(F,b,.036,.075,(0,0,0),axis='X',bevel=.006,verts=12,**M)
            if kind=='fins': k.horn('zC',b,[(0,0,-.04),(0,-.035,.14),(0,-.030,.34),(0,.075,.56)],[.066,.060,.040,.001],flat=.5,out=(0,1,0),**M); k.horn('zB',b,[(0,-.012,.03),(0,-.042,.15),(0,-.042,.27)],[.062,.050,.020],flat=.78,out=(0,1,0),**M); k.horn('zT',b,[(0,-.012,.030),(0,-.018,.050)],[.070,.070],flat=.76,out=(0,1,0),steps=1,**M)
            if kind=='banner' : st=[(-.03,-.03,.03),(.30,-.036,.036),(.66,-.022,.022),(.78,-.001,.001)]; k.edge('zT',b,st,.034,t0=.4,t1=.4,**M); k.slab('zL',b,[[(.0,.03+.02*i,.62-.10*j-(.04 if j==5 and i%2 else 0)+.0*i) for i in range(5)] for j in range(6)],th=.010,bevel=.002,c=(-1,0,.3),**M) if b=='Fin_L' else None
            if kind=='pipes': k.lathe('burnt',b,[(.036,-.05),(.038,.20),(.048,.22),(.050,.34),(.038,.34),(.032,.2)],verts=12,**M); k.cyl('zE',b,.034,.01,(0,0,.27),bevel=0,verts=12,**MN)
            if kind=='ice': [k.horn('zM',b,[(x,y,-.02),(x*1.2,y,l*.6),(x*1.3,y,l)],[r_,r_*.9,.001],n=5,flat=.8,steps=1,**M) for x,y,l,r_ in((0,0,.56,.050),(.045,.03,.34,.034),(-.04,.02,.28,.03))]
            if kind=='wisps': st=smooth([(-.03,-.03,.03),(.20,-.035,.030),(.50,.0,.045),(.80,.11,.114)],3); k.edge('zA',b,st,.026,t0=.45,t1=.12,**M); k.edge('zE',b,rim(st[2:-2],.40,.55),.030,t0=.46,t1=.46,**M)
            if kind=='spikes': k.horn('zC',b,[(0,0,-.03),(0,-.01,.18),(0,.03,.44)],[.062,.050,.001],flat=.8,**M); k.horn('zT',b,[(0,-.003,.10),(0,-.004,.13)],[.066,.064],flat=.82,steps=1,**M)
            if kind=='slabs': st=[(-.03,-.07,.06),(.22,-.09,.07),(.52,-.02,.05),(.60,.03,.034)]; k.edge('zA',b,st,.070,t0=.45,t1=.2,**M)
            if kind=='arcs': st=smooth([(-.03,-.03,.03),(.18,-.055,.0),(.40,-.05,-.005),(.62,.045,.05)],3); k.edge('zA',b,st,.036,t0=.45,t1=.15,**M); k.edge('zM',b,rim(st,1.0,1.25),.02,t0=.4,t1=.05,**M)
            if kind=='infinite':
                st=smooth([(-.03,-.04,.04),(.22,-.060,.050),(.55,-.02,.055),(.92,.10,.104)],3); k.edge('zT',b,st,.036,a=0,b=.5,t0=.15,t1=.5,**M); k.edge('zM',b,st,.036,a=.49,b=1,t0=.48,t1=.05,**M)
# ---------------------------------------------------------------- cloth at the waist (two bones each)
CLOTH=dict(torn=(.40,.66),royal=(.46,.78),rag=(.46,.74),short=(.26,.40),none=(0,0),veil=(.48,.80),mail=(.36,.48))      # length in front, behind
def cloth(k,kind):
    def strip(b1,b2,w,h,split,cut,role='zL',y=1,seed=0):
        n=len(cut)-1; X=[-w+2*w*i/n for i in range(n+1)]; fold=[.014*(1 if i%2 else -1) for i in range(n+1)]
        g=lambda z,s,e=0:[(x*s,-y*(.012+abs(x)*-.25+f*min(1,-z*4))-y*.05*(-z),z-(e*c if e else 0)) for x,f,c in zip(X,fold,cut)]
        k.slab(role,b1,[g(.03,.92),g(-split*.5,1.0),g(-split,1.06)],th=.012,bevel=.003,c=(0,y,-.2),detail=False); k.slab(role,b2,[g(-split+.015,1.055),g(-(split+h)*.5,1.10),g(-h+.10,1.12,1)],th=.012,bevel=.003,c=(0,y,-.2),detail=False)
        return g
    long=CLOTH[kind]
    cuts=dict(torn=(.02,.16,.05,.20,.08,.13),royal=(.0,.05,.12,.16,.12,.05,.0),rag=(.10,.22,.0,.18,.05,.24,.02),short=(0,.05,.10,.05,0),veil=(.0,.10,.20,.26,.20,.10,0),mail=(0,.03,0,.03,0,.03,0),none=())[kind]
    if long[0]:
        with k.group(loc=(0,-.180,1.055),rot=(-3,0,0)): strip('TassetF','TassetF2',.088,long[0],long[0]*.5,cuts)
        with k.group(loc=(0,.195,1.075),rot=(6,0,0)): strip('TassetB','TassetB2',.135,long[1],long[1]*.5,cuts,y=-1)
    if kind in('royal','veil'):
        with k.group(loc=(0,-.186,1.045),rot=(-3,0,0)): k.slab('zT','TassetF',[[(-.020,-.012,0),(0,-.020,0),(.020,-.012,0)],[(-.030,-.030,-.17),(0,-.045,-.19),(.030,-.030,-.17)]],th=.014,c=(0,1,-.1))
    with k.group(loc=(0,-.190,1.060),rot=(-6,0,0)): k.slab('zA','TassetF',[[(-.085,.02,.035),(0,-.028,.050),(.085,.02,.035)],[(-.080,.012,-.05),(0,-.042,-.05),(.080,.012,-.05)],[(-.030,-.006,-.145),(0,-.030,-.185),(.030,-.006,-.145)]],th=.022,c=(0,.4,0)); k.box('zE','TassetF',(.012,.012,.050),(0,-.040,-.030),bevel=.002,**N)
    with k.group(loc=(0,.200,1.080),rot=(6,0,0)): k.slab('zC','TassetB',[[(-.10,-.03,.03),(0,.02,.04),(.10,-.03,.03)],[(-.085,-.02,-.10),(0,.03,-.15),(.085,-.02,-.10)]],th=.022,c=(0,-.4,0))
    # hip plates: two lames each side
    with k.group(loc=(.245,.02,1.15),rot=(0,-16,90)):
        for r,z0,z1,w,l in(('zB',-.13,-.29,.105,.0),('zA',.03,-.17,.125,.020)): k.slab(r,'Tasset_L',[[(-w,.018-l,z0),(-w*.4,-.022-l,z0+.01),(w*.4,-.022-l,z0+.01),(w,.018-l,z0)],[(-w*1.04,.0-l,z1+.06),(-w*.42,-.050-l,z1+.02),(w*.42,-.050-l,z1+.02),(w*1.04,.0-l,z1+.06)],[(-w*.50,-.012-l,z1-.01),(-w*.2,-.045-l,z1-.045),(w*.2,-.045-l,z1-.045),(w*.50,-.012-l,z1-.01)]],th=.022,c=(0,.4,-.1),**M)
# ---------------------------------------------------------------- whole suit
def geo(st=None):
    st={**BASE,**(st or {})}; k=Kit("Hunter"+('_'+st['id'] if st['id'] else ''),seed=21,groove=.0055,scale=1.1,wear=.55); palette(st)
    # waist: narrow, stacked lames over a hydraulic spine
    k.frametube('Spine',[(1.12,.105,.090,.02),(1.22,.090,.080,.02),(1.36,.120,.105,.01)]); 
    for i,z in enumerate((1.20,1.265,1.33)): k.plate('zC','Spine',[(z+.045,.128+.012*i,.118+.012*i,.01),(z-.030,.116+.010*i,.110+.012*i,.01)],[-100,-55,-22,0,22,55,100],[1,1,1,1.12,1,1,1],bot=[0,0,-.01,-.03,-.01,0,0],th=.018)
    k.piston('Hips','Chest',(.120,.095,1.10),(.165,.120,1.42),.020,**M); k.cables('Spine',[(.03,.12,1.12),(.05,.16,1.24),(.04,.17,1.40)],3,.012,.014,seed=1,**M)
    # pelvis
    k.frametube('Hips',[(.99,.085,.090,.02),(1.06,.150,.120,.02),(1.14,.170,.125,.02),(1.19,.120,.095,.02)]); k.cyl(D,'Hips',.098,.125,(.185,.02,1.13),axis='X',bevel=.014,verts=16,**M); k.ring('zT','Hips',.084,.054,.020,(.252,.02,1.13),axis='X',bevel=.004,verts=16,**MN)
    k.plate('zT','Hips',[(1.185,.195,.180,.02),(1.135,.202,.188,.02)],[-150,-100,-60,-22,0,22,60,100,150],[1,1,1,1,1.05,1,1,1,1],bot=[0,0,0,-.02,-.04,-.02,0,0,0],th=.022)
    # ribcage: deep keel chest
    k.frametube('Chest',[(1.36,.145,.135,.0),(1.48,.245,.200,.0),(1.62,.315,.240,.01),(1.74,.300,.215,.03),(1.84,.180,.140,.02)])
    A=[9,34,66,98]; k.slab('zA','Chest',[[(.050,-.225,1.800),(.150,-.215,1.830),(.265,-.115,1.815)],[(.056,-.330,1.700),(.185,-.315,1.720),(.340,-.165,1.700)],[(.052,-.365,1.570),(.170,-.330,1.560),(.325,-.170,1.560)],[(.050,-.300,1.480),(.110,-.285,1.465),(.235,-.185,1.480)]],th=.034,bevel=.009,c=(0,.05,1.62),**M); k.patch(F,[(1.22,1.80,1.98+.17*i,2.06+.17*i) for i in range(4)],.003); k.patch('zB',[(.14,.86,1.12,1.92)],.007,.014)
    k.slab('zB','Chest',[[(.052,-.292,1.462),(.120,-.272,1.448),(.250,-.155,1.462)],[(.046,-.240,1.385),(.105,-.220,1.372),(.190,-.130,1.385)],[(.020,-.170,1.300),(.070,-.158,1.300),(.130,-.090,1.320)]],th=.026,c=(0,.05,1.45),**M)
    k.slab('zB','Chest',[[(.345,-.130,1.66),(.350,.02,1.665),(.315,.165,1.66)],[(.325,-.140,1.55),(.340,.02,1.545),(.295,.175,1.55)],[(.225,-.130,1.42),(.240,.01,1.41),(.200,.145,1.42)]],th=.024,c=(0,0,1.55),**M)
    k.slab('zT','Chest',[[(.120,-.327,1.700),(.185,-.322,1.712),(.300,-.212,1.700)],[(.120,-.350,1.672),(.182,-.332,1.680),(.305,-.215,1.672)]],th=.02,bevel=.003,c=(0,.05,1.62),**MN)
    # furnace: burning keel slit
    k.slab('zC','Chest',[[(-.060,-.215,1.80),(0,-.250,1.81),(.060,-.215,1.80)],[(-.066,-.318,1.68),(0,-.345,1.68),(.066,-.318,1.68)],[(-.060,-.345,1.55),(0,-.362,1.55),(.060,-.345,1.55)],[(-.030,-.265,1.42),(0,-.275,1.40),(.030,-.265,1.42)]],th=.05,c=(0,.1,1.6),detail=False)
    k.slab('zE','Core',[[(-.004,-.340,1.715),(0,-.345,1.725),(.004,-.340,1.715)],[(-.026,-.362,1.625),(0,-.378,1.625),(.026,-.362,1.625)],[(-.003,-.352,1.485),(0,-.354,1.475),(.003,-.352,1.485)]],th=.02,bevel=.002,c=(0,.1,1.6),detail=False)
    for z,w in((1.675,.034),(1.625,.044),(1.575,.036)): k.box('zT','Chest',(w*2,.030,.010),(0,-.372 if z<1.66 else -.362,z),(-8,0,0),.003,**N)
    # gorget rising behind the jaw, throat
    k.plate('zB','Chest',[(1.795,.225,.205,.0),(1.870,.215,.215,.0),(1.950,.225,.230,.02)],[48,88,128,172],bot=[-.03,.03,.05,.03],top=[0,0,0,0],th=.024,**M); k.frametube('Chest',[(1.78,.165,.135,-.01),(1.85,.120,.110,-.05)])
    with k.along((0,-.06,1.80),(0,-.20,1.875)):
        k.cyl(F,'Neck',.066,.20,(0,0,.08),bevel=0,verts=14,**N); [k.ring(D,'Neck',.078,.055,.020,(0,0,.02+.040*i),bevel=.004,verts=14,**N) for i in range(4)]
    with k.group(loc=HEAD,rot=(10,0,0),scale=1.08): helm(k,st['helm'])
    back(k,st['back']); shoulder(k,st['shoulder']); cloth(k,st['cloth'])
    # arms
    with k.along(SHO,ELB):
        B='UpperArm_L'; k.frametube(B,[(.02,.070,.070),(.14,.078,.080),(.30,.066,.068),(.38,.056,.058)],**M); k.plate('zB',B,[(.12,.100,.105),(.22,.112,.115),(.345,.086,.090)],[-15,30,75,120,160],[1,1.05,1.08,1.05,1],bot=[-.03,0,.03,0,-.03],**M); k.piston(B,B,(-.070,-.02,.08),(-.064,-.012,.35),.017,**M)
    k.cyl(F,'Forearm_L',.074,.165,ELB,axis='X',bevel=.012,verts=16,**M); k.ring('zT','Forearm_L',.060,.034,.182,ELB,axis='X',bevel=.004,verts=16,**MN)
    with k.along(ELB,WRI):
        B='Forearm_L'; k.frametube(B,[(.03,.066,.072),(.14,.088,.094),(.28,.080,.086),(.375,.062,.066)],**M)
        k.plate('zC',B,[(-.035,.125,.140,-.01),(.09,.142,.155),(.21,.128,.138),(.375,.094,.104)],[-75,-35,5,45],[1,1.08,1.08,1],top=[.06,-.03,-.03,.06],bot=[0,.02,.02,0],**M); k.patch(F,[(.18,.80,1.10+.20*i,1.20+.20*i) for i in range(4)],.003); k.patch('zA',[(1.10,1.90,.30,2.4)],.007,.016); k.plate('zB',B,[(.05,.118,.128),(.20,.120,.128),(.36,.088,.096)],[130,165,200,240],top=[0,.02,.02,0],**M)
        k.plate('zT',B,[(.335,.108,.118),(.385,.104,.114)],[-78,-35,5,48],[1,1.08,1.08,1],th=.018,bevel=.004,**MN)
        with k.group(loc=(BX,0,0),rot=(0,0,BROLL)): blade(k,st['blade'])
    with k.along(WRI,HANDT):
        k.cyl(F,'Hand_L',.046,.06,(0,0,.005),bevel=.006,verts=12,**M); k.box(D,'Hand_L',(.075,.105,.100),(0,0,.055),bevel=.014,**M); k.slab('zB','Hand_L',[[(.044,-.05,.0),(.060,0,-.01),(.044,.05,.0)],[(.044,-.055,.09),(.056,0,.10),(.044,.055,.09)]],th=.018,c=(0,0,.05),**M)
        for y in(-.040,0,.040): k.box(D,'Fingers_L',(.034,.030,.080),(.010,y,.135),(0,-14,0),.007,**MN); k.horn('zT','Fingers_L',[(.0,y,.165),(-.030,y,.215),(-.070,y,.235)],[.016,.013,.001],flat=.9,**M)
        k.horn(D,'Thumb_L',[(-.04,-.045,.04),(-.062,-.070,.10),(-.050,-.085,.17)],[.022,.018,.002],flat=.9,**M)
    # legs: thigh, shin, long raised foot, claws
    with k.along(HIP,KNEE):
        B='Thigh_L'; k.frametube(B,[(.02,.080,.088),(.14,.100,.110),(.30,.080,.088),(.40,.060,.066)],**M); k.piston(B,B,(-.050,.090,.06),(-.040,.080,.38),.020,**M)
        k.plate('zB',B,[(.03,.132,.148),(.15,.156,.172),(.30,.132,.150),(.405,.098,.118)],[-48,-12,30,72,108],[1,1.10,1.06,1.08,1],top=[.04,-.01,-.02,0,.05],bot=[-.04,.01,.02,0,-.05],th=.028,**M); k.patch(F,[(2.18,2.82,1.18+.17*i,1.26+.17*i) for i in range(4)],.003); k.patch('zA',[(1.12,1.88,.25,1.0)],.006,.014); k.plate('zC',B,[(.08,.118,.126),(.22,.122,.130),(.36,.090,.098)],[115,150,190],**M)
        k.plate('zT',B,[(.345,.128,.147),(.375,.118,.138)],[-46,-12,30,72,106],[1,1.10,1.06,1.08,1],top=[-.04,.01,.02,0,-.05],bot=[-.04,.01,.02,0,-.05],th=.018,bevel=.003,**MN)
    k.cyl(F,'Shin_L',.074,.180,KNEE,axis='X',bevel=.012,verts=16,**M); k.ring('zT','Shin_L',.060,.034,.196,KNEE,axis='X',bevel=.004,verts=16,**MN)
    with k.along(KNEE,ANK):
        B='Shin_L'; k.frametube(B,[(.02,.068,.074),(.15,.080,.095,.015),(.32,.062,.072,.005),(.44,.050,.056)],**M); k.piston(B,'Foot_L',(0,.115,.10),(0,.085,.44),.020,**M)
        k.plate('zC',B,[(-.02,.118,.138),(.12,.136,.160),(.29,.104,.124),(.43,.080,.092)],[-75,-34,0,34,75],[1,1.0,1.18,1.0,1],top=[.08,.0,-.06,.0,.08],bot=[-.03,0,.035,0,-.03],th=.028,**M); k.patch('zA',[(1.12,1.93,.45,2.3),(2.07,2.88,.45,2.3)],.006,.014); k.patch(F,[(3.2,3.8,.9+.22*i,1.0+.22*i) for i in range(4)],.003); k.plate('zC',B,[(.06,.112,.125,.01),(.20,.112,.128,.01),(.36,.080,.092,.005)],[84,120,155],bot=[-.03,0,.04],**M); k.plate('zC',B,[(.06,.112,.125,.01),(.20,.112,.128,.01),(.36,.080,.092,.005)],[-155,-120,-84],bot=[.04,0,-.03],**M)
        if st['leg'] in('claw','spike','infinite'): k.horn('zC' if st['leg']!='infinite' else 'zT',B,[(0,-.150,.02),(0,-.215,-.05),(0,-.235,-.17)],[.046,.036,.001],flat=.6,**M)
        if st['leg']=='slab': k.slab('zA',B,[[(-.075,-.13,-.13),(0,-.18,-.17),(.075,-.13,-.13)],[(-.095,-.14,.04),(0,-.225,.03),(.095,-.14,.04)],[(-.03,-.15,.15),(0,-.195,.20),(.03,-.15,.15)]],th=.03,c=(0,.2,0),**M)
        if st['leg']=='round': k.sphere('zT',B,.075,(0,-.115,-.01),scale=(1,.8,1.2),seg=12,**M)
    k.cyl(F,'Foot_L',.064,.150,ANK,axis='X',bevel=.010,verts=16,**M); k.ring('zT','Foot_L',.050,.028,.164,ANK,axis='X',bevel=.004,verts=16,**MN)
    with k.along(ANK,BALL):
        B='Foot_L'; k.frametube(B,[(.02,.056,.062),(.16,.056,.064),(.32,.060,.060),(.42,.062,.050)],**M); k.plate('zC',B,[(-.01,.090,.092),(.14,.092,.100),(.30,.088,.092),(.40,.092,.080)],[-70,-30,0,30,70],[1,1,1.14,1,1],top=[.05,0,-.04,0,.05],bot=[-.02,0,.02,0,-.02],th=.024,**M)
        k.horn('zC',B,[(0,.045,.02),(0,.120,-.03),(0,.185,-.13)],[.036,.028,.001],flat=.6,**M); k.cables(B,[(-.03,.055,.08),(-.03,.075,.22),(-.02,.05,.36)],2,.012,.01,seed=12,**M)
    bx,by=BALL[0],BALL[1]; k.cyl(F,'Toe_L',.052,.170,(bx,by,.062),axis='X',bevel=.010,verts=14,**M)
    for a,l,w in((-20,.27,.052),(6,.31,.056),(34,.25,.050)):
        with k.group(loc=(bx+.0016*a,by,0),rot=(0,0,a)):
            k.slab('zC' if a!=6 else 'zB','Toe_L',[[(-w,.01,.045),(-w*.5,.0,.105),(w*.5,.0,.105),(w,.01,.045)],[(-w*.95,-l*.45,.030),(-w*.45,-l*.45,.088),(w*.45,-l*.45,.088),(w*.95,-l*.45,.030)],[(-w*.6,-l*.72,.018),(-w*.3,-l*.72,.055),(w*.3,-l*.72,.055),(w*.6,-l*.72,.018)]],th=.02,c=(0,-.1,-.05),**M); k.box(F,'Toe_L',(w*1.5,l*.72,.045),(0,-l*.36,.024),bevel=.010,**MN)
            k.horn('zT','Toe_L',[(0,-l*.62,.045),(0,-l*.88,.050),(0,-l*1.18,.006)],[.030,.024,.001],flat=.9,**M)
    k.horn('zC','Toe_L',[(bx,by+.03,.06),(bx+.005,by+.11,.055),(bx+.01,by+.175,.006)],[.034,.026,.001],flat=.9,**M)
    return k.build()
HANDT=(WRI[0]+.005,WRI[1]-.10,WRI[2]-.13)
VIEWS=[((0,0,1.2),4.9,30,10),((0,-.2,1.8),2.2,24,10),((0,0,1.2),4.9,155,20),((0,0,1.2),4.9,20,53)]
