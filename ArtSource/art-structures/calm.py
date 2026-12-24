"""Calm field structures: shared parts and motion for Depot, Library, Market, MercCenter, Repository, Detector, Shop.
Low armoured blocks: a dark inner hull with separate chipped plates hung on it, fine parts gathered in two or three places.
The game scales a building by .93*w across but only sqrt(w) upwards (AimCursor.ModelScale). Builders here work in TRUE
proportions; `true(k,w)` stretches z so that the squash cancels. Bone heights go through the same factor (`bones`).
Paint and metal come from art-common/grim.py. Bake 2048, one unit = one building width (Shop: one metre)."""
from math import sin,cos,pi,radians
from contextlib import contextmanager
from mathutils import Vector,Matrix
import ac, grim
from common import cut,octo
R="Root"; L=ac.hexlin
def lamp(name,col,power):
    ac.CUSTOM[name]=lambda N,c:dict(color=N.vm('SCALE',L(col),scale=.35),metal=0.,rough=.4,emis=N.vm('SCALE',L(col),scale=power),height=0.)
lamp('l_cyan','4fc0d6',.62); lamp('l_violet','8f78e0',.62); lamp('l_amber','f09a3c',.62); lamp('l_red','e0442e',.62); lamp('l_green','5cc88c',.62); lamp('l_white','a8d4e4',.60); lamp('l_ember','ff5a14',.75)
ac.CUSTOM['c_void']=lambda N,c:dict(color=L('050608'),metal=0.,rough=.9,height=0.)
def factor(w): return .93*w/w**.5
def true(k,w): return k.group(scale=(1,1,factor(w)))
def bones(w,**b):
    f=factor(w) if w else 1; return {n:((x,y,z*f),(x,y,z*f+.15),p) for n,(x,y,z,p) in b.items()}
# ---- blocks and the plates that hang on them
@contextmanager
def small(k):
    """fine parts: fewer bevel steps"""
    f=k.fine; k.fine=1
    try: yield
    finally: k.fine=f
def mass(k,role,bone,w,d,z0,z1,ch=.08,top=.86,at=(0,0),bevel=.010,**kw):
    """heavy chamfered block with battered sides"""
    kw.setdefault('detail',False); return k.prism(role,bone,cut(w/2,ch,d/2),z1-z0,(at[0],at[1],(z0+z1)/2),bevel=bevel,axis='Z',scale2=top,**kw)
def quads(P,z0,z1,top=1,at=(0,0)):
    """outward faces of a battered polygon block"""
    s=top if isinstance(top,(tuple,list)) else (top,top); n=len(P); o=[]
    for i in range(n):
        p,q=P[i],P[(i+1)%n]; o.append([Vector((at[0]+x*u,at[1]+y*v,z)) for (x,y),u,v,z in((p,1,1,z0),(q,1,1,z0),(q,*s,z1),(p,*s,z1))])
    return o
def faces(w,d,z0,z1,ch,top=.86,at=(0,0)):
    Q=dict(zip(('R','BR','B','BL','L','FL','F','FR'),quads(cut(w/2,ch,d/2),z0,z1,top,at))); s=top if isinstance(top,(tuple,list)) else (top,top)
    Q['T']=[Vector((at[0]+x*w/2*s[0],at[1]+y*d/2*s[1],z1)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]; return Q
def strip(a,b,x0,x1):
    """face over a profile edge a->b given as (y,z), from x0 to x1; b lies up/back from a"""
    return [Vector((x0,*a)),Vector((x1,*a)),Vector((x1,*b)),Vector((x0,*b))]
def _bil(q,u,v): return (q[0]*(1-u)+q[1]*u)*(1-v)+(q[3]*(1-u)+q[2]*u)*v
def _frame(q):
    ex=(q[1]-q[0]).normalized(); n=ex.cross((q[3]+q[2]-q[0]-q[1])).normalized(); return ex,n.cross(ex),n
def panel(k,role,bone,q,shape=(0,1,0,1),th=.014,lift=0,cuts=.018,gap=.010,bevel=.004,detail=False,mirror=False):
    """armour plate on a flat face q (bottom left, bottom right, top right, top left seen from outside).
    shape: (u0,u1,v0,v1) or a counter-clockwise outline [(u,v)..]; cuts: corner chamfer, one number or one per corner"""
    pts=[(shape[i],shape[j]) for i,j in((0,2),(1,2),(1,3),(0,3))] if not isinstance(shape[0],(tuple,list)) else shape
    ex,ey,n=_frame(q); o=q[0]; P=[_bil(q,*p)-o for p in pts]; P=[Vector((p.dot(ex),p.dot(ey))) for p in P]; m=len(P); I=[]
    for i in range(m):                                   # shrink by half a gap, then cut the corners
        a,b,c=P[i-1],P[i],P[(i+1)%m]; d1=(b-a).normalized(); d2=(c-b).normalized(); n1=Vector((-d1.y,d1.x)); n2=Vector((-d2.y,d2.x)); I.append(b+(n1+n2)*(gap/2/max(.25,1+n1.dot(n2))))
    C=cuts if isinstance(cuts,(tuple,list)) else [cuts]*m; O=[]
    for i in range(m):
        a,b,c=I[i-1],I[i],I[(i+1)%m]; e=min(C[i],.45*(a-b).length,.45*(c-b).length)
        O+= [b] if e<=0 else [b+(a-b).normalized()*e,b+(c-b).normalized()*e]
    m=len(O); at=lambda p,h:tuple(o+ex*p.x+ey*p.y+n*h)
    V=[at(p,lift-.006) for p in O]+[at(p,lift+th) for p in O]
    with small(k): return k.mesh(role,bone,V,[tuple(range(m,2*m))]+[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)],bevel=min(bevel,th*.45),detail=detail,mirror=mirror)
@contextmanager
def on(k,q,u=.5,v=.5,lift=0,rot=0):
    """local frame on a face: x along it, z up it, -y out of it (as k.louvre expects)"""
    ex,ey,n=_frame(q); M=Matrix((ex,-n,ey)).transposed().to_4x4(); M.translation=_bil(q,u,v)+n*lift
    k.stack.append(k.stack[-1]@M@Matrix.Rotation(radians(rot),4,'Y'))
    try: yield
    finally: k.stack.pop()
# ---- small fittings, all in an `on` frame
def pbolts(k,bone,pts,r=.0065,role='steel_worn',mirror=False):
    with small(k):
        for x,z in pts: k.cyl('black_steel',bone,r*1.5,r*.5,(x,-r*.2,z),axis='Y',bevel=0,verts=9,mirror=mirror,detail=False); k.cyl(role,bone,r,r*1.1,(x,-r*.6,z),(0,(x*917+z*533)%60,0),axis='Y',bevel=r*.2,verts=6,mirror=mirror,detail=False)
def lampbox(k,bone,role,w=.05,h=.014,glowbone=None):
    with small(k):
        k.box('black_steel',bone,(w+.022,.030,h+.020),(0,-.006,0),bevel=.004,detail=False); k.box(role,glowbone or bone,(w,.006,h),(0,-.021,0),bevel=.0015,detail=False); k.box('gunmetal',bone,(w+.026,.022,.006),(0,-.020,h/2+.011),bevel=.002,detail=False)
def hatch(k,bone,w,h,role='slate_dark',side=1):
    with small(k):
        k.box('c_void',bone,(w,.004,h),(0,-.002,0),bevel=0,detail=False)
        for s in(1,-1): k.box('gunmetal',bone,(.014,.022,h+.028),(s*(w/2+.007),-.007,0),bevel=.004,detail=False); k.box('gunmetal',bone,(w+.028,.022,.014),(0,-.007,s*(h/2+.007)),bevel=.004,detail=False)
        k.box(role,bone,(w-.012,.014,h-.012),(0,-.006,0),bevel=.004,detail=False)
        for z in(-.30,.30): k.cyl('black_steel',bone,.006,.026,(-side*(w/2-.004),-.017,z*h),bevel=.0015,verts=12,detail=False)
        k.box('steel_worn',bone,(.008,.010,h*.30),(side*w*.32,-.019,0),bevel=.0025,detail=False)
def ladder(k,bone,w,h,n):
    with small(k):
        for s in(1,-1):
            k.box('gunmetal',bone,(.009,.012,h),(s*w/2,-.026,0),bevel=.003,detail=False)
            for z in(-.42,.42): k.box('black_steel',bone,(.012,.028,.012),(s*w/2,-.010,z*h),bevel=.002,detail=False)
        for i in range(n): k.cyl('steel_worn',bone,.0045,w,(0,-.027,h*((i+.5)/n-.5)),axis='X',bevel=0,verts=8,detail=False)
def locker(k,bone,w,h,d,role='gunmetal'):
    with small(k):
        k.box(role,bone,(w,d,h),(0,-d/2,0),bevel=.007,detail=False); k.box('black_steel',bone,(w*1.01,d*.9,.005),(0,-d/2-.002,h*.18),bevel=0,detail=False)
        for s in(1,-1): k.box('steel_worn',bone,(.014,.008,.026),(s*w*.28,-d-.002,h*.16),bevel=.002,detail=False); k.box('black_steel',bone,(.010,d+.012,h*.94),(s*w*.42,-d/2,0),bevel=.002,detail=False)
def bottles(k,bone,n,r,h,role='slate_dark'):
    """strapped gas bottles standing against a face"""
    for i in range(n):
        x=(i-(n-1)/2)*r*2.25
        k.lathe(role,bone,[(0,-h/2),(r*.9,-h/2),(r,-h/2+r*.2),(r,h/2-r*.7),(r*.75,h/2-r*.2),(r*.3,h/2),(0,h/2)],(x,-r*1.05,0),verts=12,detail=False)
        with small(k): k.cyl('brass',bone,r*.24,r*.8,(x,-r*1.05,h/2+r*.3),bevel=.001,verts=10,detail=False)
    with small(k):
        for z in(-.25,.22): k.box('gunmetal',bone,(n*r*2.25+.012,.007,.013),(0,-r*2.08,z*h),bevel=.002,detail=False)
def ram(k,ba,bb,a,b,r=.012):
    """k.piston with fewer sides, for the many small ones"""
    a,b=Vector(a),Vector(b); L=(b-a).length; o=dict(detail=False)
    with k.along(a,b,(1,0,.01)),small(k):
        k.cyl('gunmetal',ba,r,L*.58,(0,0,L*.29),bevel=r*.2,verts=10,**o); [k.cyl('black_steel',ba,r*1.28,L*.06,(0,0,L*t),bevel=0,verts=9,**o) for t in(.04,.56)]
        k.cyl('blade',bb,r*.55,L*.62,(0,0,L*.69),bevel=0,verts=9,**o); k.cyl('black_steel',bb,r*.95,r*1.6,(0,0,L),axis='X',bevel=r*.15,verts=9,**o)
def rack(k,bone,q,u,w,v=.5,h=.118):
    """open equipment bay: dark recess, rows of drawers with small pulls, one drawer missing"""
    with on(k,q,u,v,.0), small(k):
        k.box('c_void',bone,(w,.006,h),(0,-.002,0),bevel=0,detail=False)
        for s in(1,-1): k.box('gunmetal',bone,(.012,.030,h+.020),(s*(w/2+.004),-.011,0),bevel=.004,detail=False); k.box('gunmetal',bone,(w+.020,.030,.012),(0,-.011,s*(h/2+.004)),bevel=.004,detail=False)
        n=max(2,int(w/.036)); d=w/n
        for i in range(n):
            for j in range(3):
                if (i*3+j*2+n)%7==3: continue
                k.box('slate_dark' if (i+j)%4 else 'gunmetal',bone,(d-.006,.016,h/3-.006),(-w/2+d*(i+.5),-.008,h*((j+.5)/3-.5)),bevel=.002,detail=False); k.box('steel_worn',bone,(d*.45,.006,.004),(-w/2+d*(i+.5),-.018,h*((j+.5)/3-.5)),bevel=0,detail=False)
def skid(k,w=.95,d=.95,h=.055,feet=True):
    """foundation: a dark steel frame on four screwed-down pads"""
    mass(k,'black_steel',R,w,d,.012,h,ch=.12,top=.97,bevel=.008); mass(k,'char',R,w+.012,d+.012,0,.022,ch=.13,top=1,bevel=.004)
    if feet:
        for i,(x,y) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            with k.group(loc=(x*(w/2-.088),y*(d/2-.088),0),rot=(0,0,(45,135,225,315)[i])):
                k.box('gunmetal',R,(.075,.115,.046),(.030,0,.032),bevel=.009,taper=(.8,.86),detail=False); k.bolts('steel_worn',R,[(.036,0,.055)],.011)
# ---- motion. One part, a few percent of travel, long loop.
def breathe(t,lo=.0): return lo+(1-lo)*.5*(1-cos(2*pi*t))
def life(arm,parts,span,idle,work=None,w=.12):
    """Idle/Work from fn(P,t); Spawn: the block rises out of the ground, then its parts slide out of it. Death: it sags, tilts and sinks, parts drop inwards."""
    ac.action(arm,"Idle",span,lambda P,t,f:idle(P,t),loop=True)
    ac.action(arm,"Work",span*3//4,lambda P,t,f:(work or idle)(P,t),loop=True)
    top=max(b.head_local.z for b in arm.data.bones)+.5
    def sp(P,t,f):
        P.loc(R,0,0,-top*(1-ac.curve(t,[(0,0),(.7,1,'out')])))
        for i,(b,off) in enumerate(parts):
            q=1-ac.curve(t,[(0,0),(.45+.1*i,0,'hold'),(.85+.05*i,1,'smooth'),(1.2,1)]); P.loc(b,*[c*q for c in off])
    ac.action(arm,"Spawn",30,sp)
    def de(P,t,f):
        s=ac.curve(t,[(0,0),(.12,.03,'out'),(.4,.16,'smooth'),(1,1,'in')]); j=.006*sin(50*t)*(1-t)
        P.loc(R,j,-j,-top*s); P.rot(R,7*ac.curve(t,[(0,0),(.7,1,'smooth'),(1,1)]),-5*ac.curve(t,[(0,0),(.8,1,'smooth'),(1,1)]),0)
        for i,(b,off) in enumerate(parts):
            q=ac.curve(t,[(0,0),(.08,0),(.55,1,'in'),(1,1)]); P.loc(b,0,0,-abs(off[2])*.7*q); P.rot(b,5*(1-2*(i%2))*q,4*q,0)
    ac.action(arm,"Death",36,de)
