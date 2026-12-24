"""The Zealot: a black steel knight from a far future. Rolled plate over exposed machinery, a burning visor under a brimmed helm,
one great layered pauldron, a torn cape over the other shoulder and two split swords with an energy core. Skins: knight_skins.py"""
import ac, grim, random
from math import *
from mathutils import Vector, Matrix, noise, kdtree
import hunter_kit as hk
from hunter_kit import F, D, M, MN, N, smooth
HIP,KNEE,ANK,BALL=(.110,.0,1.075),(.135,-.040,.595),(.145,.040,.120),(.160,-.115,.030)
SHO,ELB,WRI,HANDT=(.265,.010,1.690),(.365,.060,1.375),(.415,-.045,1.095),(.425,-.075,1.000)
HEAD=(0,-.010,1.800)
BASE=dict(id='',helm='kettle',sword='split',shoulder='lames',cape='torn',crest='none',glow=('ff0e06','ff3416'),
 A=('343942',.36,'8c96a4',.42), B=('22262d',.40,'6c7684',.45), C=('15171b',.46,'5c646e',.6), T=('756c60',.32,'b8ab98',.30), S=('8b939d',.22,'f4f8fc',.3),
 L=('8c0d1a',.80), K=('2b2d35',.86))
def palette(st):
    for n in 'KS':
        v=st[n]; ac.CUSTOM.pop('z'+n,None)
        if n=='K': ac.CUSTOM['zK']=weave(v[0],v[1]); continue
        if v[0]=='gloss': ac.CUSTOM['z'+n]=hk.gloss(*v[1:]); continue
        (grim.PAINT if len(v)==6 else grim.METAL)['z'+n]=v; (grim.METAL if len(v)==6 else grim.PAINT).pop('z'+n,None)
    hk.palette(st); grim.PAINT.pop('zL',None); grim.METAL.pop('zL',None); ac.CUSTOM['zL']=weave(st['L'][0],st['L'][1])
def weave(col,rough):
    def fn(N,c):
        a=ac.hexlin(col); n=N.noise(c['co'],3.5,4,.6); m=N.noise(c['co'],26,5,.7); w=N.noise(N.vm('MULTIPLY',c['co'],(160,160,26)),1.,3,.6)
        k=N.m('ADD',.40,N.m('ADD',N.m('MULTIPLY',n,.80),N.m('MULTIPLY',m,.45))); dark=N.ramp(N.ao(.09),.25,.95,.35,1.)
        return dict(color=N.vm('SCALE',N.vm('SCALE',a,scale=k),scale=dark),metal=0.,rough=N.m('ADD',rough,N.m('MULTIPLY',m,.12)),height=N.m('ADD',N.m('MULTIPLY',w,.35),N.m('MULTIPLY',m,.4)))
    return fn
def step(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
class Kit(hk.Kit):
    def surf(s,rows,a0,a1,top=None,bot=None,keel=0,kw=.45):
        """curved sheet: rows (z,rx,ry[,yo[,xo]]) from v=0 to v=1, angles a0..a1 (0 front, 90 outside); top/bot(s) shift the ends, s=-1..1"""
        R=grim._smooth([(*r,0,0)[:5] for r in rows],6) if len(rows)>2 else [(*r,0,0)[:5] for r in rows]; n=len(R)-1
        def f(u,v):
            q=min(max(v,0),1)*n; i=min(int(q),n-1); w=q-i; z,rx,ry,yo,xo=[a+(b-a)*w for a,b in zip(R[i],R[i+1])]; e=2*u-1; a=radians(a0+(a1-a0)*u); k=1+keel*max(0,1-abs(e)/kw)
            return Vector((xo+rx*k*sin(a),yo-ry*k*cos(a),z+(top(e)*(1-v)**2 if top else 0)+(bot(e)*v**2 if bot else 0)))
        f.c=lambda v:Vector((R[int(min(max(v,0),1)*n)][4],R[int(min(max(v,0),1)*n)][3],R[int(min(max(v,0),1)*n)][0])); return f
    def nor(s,f,u,v):
        e=1e-3; u=min(max(u,2*e),1-2*e); v=min(max(v,2*e),1-2*e); n=(f(u+e,v)-f(u-e,v)).cross(f(u,v+e)-f(u,v-e)); n=n.normalized() if n.length>1e-12 else Vector((0,0,1)); return -n if n.dot(f(u,v)-f.c(v))<0 else n
    def sheet(s,role,bone,f,th=.016,nu=14,nv=8,rim='zT',rr=.0055,edges='b',box=(0,1,0,1),lift=0,mirror=False,detail=False):
        import bmesh; bm=bmesh.new(); u0,u1,v0,v1=box; G=[{},{}]; P=lambda i,j:(u0+(u1-u0)*i/nu,v0+(v1-v0)*j/nv)
        for i in range(nu+1):
            for j in range(nv+1):
                u,v=P(i,j); p,n=f(u,v),s.nor(f,u,v); G[0][i,j]=bm.verts.new(p+n*lift); G[1][i,j]=bm.verts.new(p+n*(lift-th))
        for i in range(nu):
            for j in range(nv):
                for g in G: bm.faces.new((g[i,j],g[i+1,j],g[i+1,j+1],g[i,j+1]))
        loop=[(i,0) for i in range(nu)]+[(nu,j) for j in range(nv)]+[(i,nv) for i in range(nu,0,-1)]+[(0,j) for j in range(nv,0,-1)]
        for a,b in zip(loop,loop[1:]+loop[:1]): bm.faces.new((G[0][a],G[0][b],G[1][b],G[1][a]))
        bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=3e-4); s._put(bm,role,bone,(0,0,0),(0,0,0),0,1,mirror,detail)
        if rim:
            E=dict(b=[(i,nv) for i in range(nu+1)],t=[(i,0) for i in range(nu+1)],l=[(0,j) for j in range(nv+1)],r=[(nu,j) for j in range(nv+1)])
            for e in edges: s.bead(rim,bone,f,[P(*q) for q in E[e]],rr,lift,mirror)
    def bead(s,role,bone,f,uv,r=.005,lift=0,mirror=False):
        ac.Kit.tube(s,role,bone,[f(u,v)+s.nor(f,u,v)*lift for u,v in uv],r,verts=4,smooth=False,mirror=mirror)
    fine=1
    def cyl(s,*a,verts=20,bevel=.008,**k): return ac.Kit.cyl(s,*a,verts=verts,bevel=bevel if bevel>.0045 else 0,**k)
    def ring(s,*a,verts=28,bevel=.008,**k): return ac.Kit.ring(s,*a,verts=verts,bevel=bevel if bevel>.0045 else 0,**k)
    def lathe(s,*a,verts=20,**k): return ac.Kit.lathe(s,*a,verts=verts,**k)
    def tube(s,role,bone,pts,r,verts=6,smooth=True,steps=3,**k): return ac.Kit.tube(s,role,bone,pts,r,min(verts,6),smooth,steps=steps,**k)
    def frametube(s,bone,R,role=F,n=12,**k): s.sheet(role,bone,s.surf(R,-180,180),.004,14,6,rim=None,**k)
    def bolts(s,role,bone,pts,r=.008,n=(0,0,1),mirror=False,head=.5):
        q=Vector(n).to_track_quat('Z','Y').to_matrix().to_4x4()
        for p in pts: s.stack.append(s.stack[-1]@Matrix.Translation(p)@q); ac.Kit.cyl(s,role,bone,r,r*head*2,verts=6,bevel=0,mirror=mirror,detail=False); s.stack.pop()
    def rod(s,role,bone,a,b,r,mirror=False,verts=12,r2=None):
        a,b=Vector(a),Vector(b)
        with s.along(a,b): s.cyl(role,bone,r,(b-a).length,(0,0,(b-a).length/2),bevel=r*.2,verts=verts,r2=r2,mirror=mirror,detail=False)
line=lambda u0,v0,u1,v1,n=8:[(u0+(u1-u0)*i/n,v0+(v1-v0)*i/n) for i in range(n+1)]
# ---------------------------------------------------------------- cloth: one sheet each, skinned to small chains
CU,CR=(.60,.78,.95),4; SU,SR=(.14,.50,.86),3
_top=[(.075,-.215,1.655),(.155,-.195,1.735),(.255,-.110,1.800),(.285,.040,1.810),(.215,.165,1.800),(.080,.205,1.795),(-.070,.200,1.785),(-.200,.150,1.745)]
_tops=grim._smooth(_top,10)
def _curve(P,u): q=min(max(u,0),1)*(len(P)-1); i=min(int(q),len(P)-2); return Vector(P[i]).lerp(Vector(P[i+1]),q-i)
CAPE=dict(torn=(1.44,.20,1.),royal=(1.52,.02,1.),short=(.80,.10,.9),rag=(1.20,.30,1.),split=(1.42,.10,1.))
SHAPE=['torn']
def cape(u,v,rag=True):
    L,j,w=CAPE[SHAPE[0]]; T=_curve(_tops,u); n=Vector((T.x*1.15-.02,T.y*1.0+.03,0)).normalized(); back=step(.40,.62,u)
    ln=(.10+.36*step(.0,.30,u))*(1-back)+L*back
    if rag: ln*=1-j*(abs(noise.noise(Vector((u*19,3.1,.7))))*1.7+1.3*max(0,noise.noise(Vector((u*52,1.7,.2))))+(.35 if int(u*72+.5)%3==1 else 0))-(.30*step(.10,.0,abs(u-.70)) if SHAPE[0]=='split' else 0)
    b=(.115*(1-back)+.105*back)*(1-exp(-7*v))+(.03*(1-back)+.26*back)*v**1.3*w
    fold=(.012+.030*back)*min(1,v*3.5)*(sin(u*38+.6*sin(v*3))+.45*sin(u*71+1.3)); side=Vector((-n.y,n.x,0)); drop=ln*(v-.045*sin(pi*min(1,v*4))*(1-.3*back))
    return T+n*(b+fold)+side*(.05*back*v*(u-.78)*4)-Vector((0,0,1))*drop
SKIRT=dict(torn=.66,royal=.80,short=.30,rag=.62,split=.72)
def skirt(u,v,rag=True):
    a=radians(78+212*u); L=SKIRT[SHAPE[0]]*(.72+.28*sin(pi*u)); r=.176+.030*v**.5+.085*v
    if rag: L*=1-.40*abs(noise.noise(Vector((u*15,9.3,.4))))-.35*max(0,noise.noise(Vector((u*37,5.1,.9))))-(.07 if int(u*48+.5)%3==1 else 0)
    f=.020*min(1,v*3)*(sin(u*52)+.5*sin(u*93+1)); return Vector(((r+f)*sin(a)*1.02,.012-(r+f)*cos(a),1.115-L*v))
def cloth_bones():
    B={}
    for f,U,R,n,par in((cape,CU,CR,'Cape','Chest'),(skirt,SU,SR,'Skirt','Hips')):
        for c,u in zip('ABC',U):
            for j in range(R): B[f'{n}{c}{j+1}']=(tuple(f(u,j/R,False)),tuple(f(u,(j+1)/R,False)),par if j==0 else f'{n}{c}{j}')
    return B
def fabric(k,f,bone,nu,nv,u0,u1,holes,seed):
    """outer sheet and coloured lining; frayed hem, a few burnt holes"""
    import bmesh; rng=random.Random(seed); cut=set()
    for _ in range(holes): i,j=rng.randrange(int(nu*.5),nu-2),rng.randrange(int(nv*.60),nv-2); cut|={(i,j),(i+rng.choice((0,1)),j+1),(i,j+1)}
    for role,o0,o1 in(('zK',.0045,.0),('zL',-.0005,-.0050)):
        bm=bmesh.new(); G=[{},{}]
        for i in range(nu+1):
            for j in range(nv+1):
                u,v=u0+(u1-u0)*i/nu,j/nv; p=f(u,v); e=4e-3; q=(f(min(1,u+e),v,False)-f(max(0,u-e),v,False)).cross(f(u,min(1,v+e),False)-f(u,max(0,v-e),False)).normalized(); q=-q if q.dot(Vector((p.x,p.y+.02,.0)))<0 else q
                for g,o in zip(G,(o0,o1)): g[i,j]=bm.verts.new(p+q*o)
        used={}
        for i in range(nu):
            for j in range(nv):
                if (i,j) in cut: continue
                c=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                for g in G: bm.faces.new([g[x] for x in c])
                for a,b in zip(c,c[1:]+c[:1]): used[frozenset((a,b))]=used.get(frozenset((a,b)),0)+1
        for e,n in used.items():
            if n==1: a,b=tuple(e); bm.faces.new((G[0][a],G[0][b],G[1][b],G[1][a]))
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); k._put(bm,role,bone,(0,0,0),(0,0,0),0,1,False,False)
def skin(o):
    """soft weights: cloth follows its chains, the shoulder drape follows the arm"""
    at=o.data.attributes['ac_part'].data; gi={g.index:g.name for g in o.vertex_groups}; own=[gi[v.groups[0].group] for v in o.data.vertices]; need=set()
    for f,U,R,n,par in((cape,CU,CR,'Cape','Chest'),(skirt,SU,SR,'Skirt','Hips')):
        T=[(f(i/90,j/40),i/90,j/40) for i in range(91) for j in range(41)]; kd=kdtree.KDTree(len(T)); [kd.insert(p,i) for i,(p,_,_) in enumerate(T)]; kd.balance()
        for v,b in zip(o.data.vertices,own):
            if b!=n+'B1': continue
            _,i,_=kd.find(v.co); u,w=T[i][1:]; W={}
            def add(b,x):
                if x>.001: W[b]=W.get(b,0)+x
            s=1. if n=='Skirt' else step(.42,.60,u); q=min(max(w*R-.5,0),R-1.0001); r=int(q); c=0
            while c<len(U)-2 and u>U[c+1]: c+=1
            x=step(U[c],U[c+1],u); y=q-r; root=1-step(.0,.14,w); add(par,s*root)
            for cc,xx in((c,1-x),(c+1,x)):
                for rr,yy in((r,1-y),(r+1,y)): add(f"{n}{'ABC'[cc]}{rr+1}",s*(1-root)*xx*yy)
            if s<1: a=step(.10,.30,u)*step(.0,.7,w)*.75; add('UpperArm_L',(1-s)*a); add('Chest',(1-s)*(1-a))
            top=sorted(W.items(),key=lambda z:-z[1])[:4]; t=sum(z[1] for z in top); o.vertex_groups[n+'B1'].remove([v.index])
            for b,x in top: (o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([v.index],x/t,'REPLACE')
# ---------------------------------------------------------------- helm
def helm(k,kind):
    H='Head'; k.frametube(H,[(1.775,.078,.095,-.01),(1.84,.098,.122,-.012),(1.93,.112,.138,-.008),(1.98,.105,.128,0)])
    if kind=='kettle':
        cr=k.surf([(1.958,.131,.158,.0),(2.005,.132,.158,.002),(2.060,.114,.137,.006),(2.110,.078,.095,.012),(2.150,.036,.044,.018),(2.200,.003,.003,.024)],-180,180,keel=.05,kw=.10); k.sheet('zA',H,cr,.014,36,14,rim=None)
        k.bead('zT',H,cr,line(.5,.02,.5,.97,14),.0065); k.bead('zT',H,cr,line(0,.02,0,.97,14),.0055)
        for u in(.25,.75,.12,.88,.38,.62): k.bead('zB',H,cr,line(u,.05,u,.80,10),.0040)
        for u in(.465,.535): k.bead('zE',H,cr,line(u,.14,.5+(u-.5)*.8,.50,8),.0026,.001)
        br=k.surf([(1.968,.133,.160),(1.950,.158,.180),(1.915,.196,.212),(1.902,.206,.221)],-180,180,bot=lambda e:.034*step(.45,.0,abs(e))-.022*step(.25,.55,abs(e))*step(1,.6,abs(e))); k.sheet('zA',H,br,.012,40,6,rr=.0075,edges='b'); k.bead('zT',H,br,line(0,.05,1,.05,40),.0055)
        k.bolts('zT',H,[tuple(br(u,.30)+Vector((0,0,.004))) for u in(.10,.20,.30,.40,.60,.70,.80,.90)],.0062,(0,0,1))
    elif kind=='great':       # flat topped great helm with a crown of blades
        cr=k.surf([(1.930,.128,.156),(2.02,.134,.160),(2.085,.122,.146),(2.110,.080,.10),(2.118,.004,.004)],-180,180,keel=.10,kw=.10); k.sheet('zA',H,cr,.014,36,12,rim=None); k.bead('zT',H,cr,line(.5,.0,.5,.8,12),.007); k.bead('zT',H,cr,line(0,.06,1,.06,40),.008)
        for i in range(9):
            a=radians(-120+30*i); l=.15 if i==4 else .11-.02*(abs(i-4)%2); p=Vector((.128*sin(a),-.152*cos(a),2.06)); o=Vector((sin(a),-cos(a),0)); k.horn('zT',H,[p,p+o*.018+Vector((0,0,l*.55)),p+o*.006+Vector((0,0,l*1.15))],[.020,.015,.001],flat=.45,out=(cos(a),sin(a),0))
    elif kind=='visor':       # sleek pointed sallet, long tail over the neck
        cr=k.surf([(1.925,.128,.168,-.004),(1.99,.134,.172,.0),(2.06,.116,.156,.010),(2.115,.070,.105,.030),(2.135,.004,.006,.045)],-180,180,keel=.13,kw=.13,bot=None); k.sheet('zA',H,cr,.014,36,12,rim=None); k.bead('zE',H,cr,line(.5,.10,.5,.9,12),.0045)
        tl=k.surf([(1.955,.134,.170,.005),(1.90,.142,.186,.012),(1.850,.158,.220,.024)],78,282,bot=lambda e:-.030*(1-abs(e))); k.sheet('zB',H,tl,.012,24,6,edges='blr')
    elif kind=='horned':      # brimless, two swept horns
        cr=k.surf([(1.930,.130,.158),(2.01,.134,.160),(2.08,.108,.130,.006),(2.125,.055,.068,.012),(2.140,.004,.004,.014)],-180,180,keel=.09,kw=.12); k.sheet('zA',H,cr,.014,36,12,rim=None); k.bead('zT',H,cr,line(.5,.0,.5,.95,12),.008); k.bead('zT',H,cr,line(0,.05,1,.05,40),.007)
        k.horn('zT',H,[(.118,-.02,2.00),(.215,-.02,2.045),(.265,-.055,2.14),(.235,-.105,2.255)],[.040,.033,.022,.001],n=8,flat=.9,**M); k.ring('zB',H,.052,.036,.020,(.128,-.02,2.004),(0,65,0),bevel=.004,verts=14,**MN)
    elif kind=='hood':        # cloth hood over the mask
        cr=k.surf([(1.70,.150,.150,.03),(1.80,.150,.165,.03),(1.93,.158,.180,.015),(2.03,.140,.165,.01),(2.10,.090,.11,.02),(2.14,.004,.004,.04)],38,322); k.sheet('zK',H,cr,.014,30,16,edges='',rim=None); k.bead('zL',H,cr,line(0,.0,0,.96,16),.011); k.bead('zL',H,cr,line(1,.0,1,.96,16),.011)
        tp=k.surf([(1.995,.150,.176,.012),(2.05,.130,.150,.012),(2.11,.080,.10,.02),(2.142,.004,.004,.04)],-46,46); k.sheet('zK',H,tp,.014,12,8,rim='zL',edges='t',rr=.010)
    # visor: deep slot, burning line, armoured jaw with breathing slits
    k.sheet('zC',H,k.surf([(1.932,.122,.149),(1.858,.121,.148)],-96,96),.012,24,3,rim=None)
    vz=k.surf([(1.9085,.1265,.1545),(1.8850,.1265,.1545)],-66,66,top=lambda e:.010*abs(e),bot=lambda e:.006*abs(e)); k.sheet('zM',H,vz,.008,24,2,rim=None)
    jw=k.surf([(1.875,.126,.156,-.002),(1.83,.122,.156,-.004),(1.770,.100,.142,-.008),(1.715,.066,.110,-.014)],-92,92,top=lambda e:.012*abs(e)-.004,bot=lambda e:-.050*(1-abs(e))+.055*abs(e)**2,keel=.11,kw=.55); k.sheet('zA',H,jw,.014,26,10,edges='tblr',rr=.0058); k.bead('zT',H,jw,line(.5,.02,.5,.98,10),.006)
    for s in(1,-1):
        for i in range(4): k.sheet(F,H,jw,.006,3,2,rim=None,box=tuple(sorted((.5+s*.10,.5+s*.22)))+(.34+.12*i,.385+.12*i),lift=.003)
        k.cyl('zB',H,.034,.022,(s*.125,.012,1.860),axis='X',bevel=.005,verts=16,**N); k.ring('zE',H,.022,.015,.026,(s*.127,.012,1.860),axis='X',bevel=.002,verts=16,**N)
    k.sheet('zB',H,k.surf([(1.94,.128,.150,.004),(1.86,.126,.148,.006),(1.79,.110,.130,.006)],92,268),.012,20,6,rim='zT',edges='b')
    if kind in('kettle','visor'): k.rod('zC',H,(-.140,.035,1.90),(-.155,.055,2.16),.0055); k.sphere('zE',H,.0085,(-.155,.055,2.165),seg=8)      # field antenna
# ---------------------------------------------------------------- swords, frame: +Z along the blade, +Y edge, origin in the fist
def sword(k,kind):
    H,W='Hand_L','Blade_L'
    k.cyl('zC',H,.0165,.185,(0,0,-.010),bevel=.003,verts=12,**MN); [k.ring('zT' if i in(0,7) else F,H,.0195,.012,.009,(0,0,-.095+.024*i),bevel=.002,verts=12,**MN) for i in range(8)]
    k.lathe('zT',H,[(0,-.160),(.018,-.152),(.028,-.135),(.026,-.116),(.016,-.102)],verts=14,**MN); k.ring('zE',H,.0295,.022,.006,(0,0,-.134),bevel=.001,verts=16,**MN)
    k.prism('zB',H,[(-.034,.085),(.034,.085),(.044,.120),(.030,.175),(-.030,.175),(-.044,.120)],.040,axis='X',bevel=.007,**MN); k.box('zE',H,(.044,.012,.055),(0,0,.130),bevel=.002,**MN)
    L=dict(split=1.24,royal=1.34,saber=1.18,shard=1.16,needle=1.40,cleaver=1.12,moon=1.20,mono=1.22,star=1.34)[kind]
    if kind in('split','royal','star'):
        w=.058 if kind!='star' else .064
        k.prism('zT',H,[(-.150,.088),(-.128,.070),(-.040,.078),(.040,.078),(.128,.070),(.150,.088),(.128,.106),(.040,.104),(-.040,.104),(-.128,.106)],.030,axis='X',bevel=.006,**MN)
        st=hk.smooth([(.165,.040,.052),(.26,.0,w),(.70,.0,w*.88),(L-.20,.0,w*.62),(L,.0,.002)],5)
        for s in(1,-1):
            k.edge('zS',W,[(z,s*(.021 if z<L-.27 else .021*max(0,(L-z)/.27)),s*b) for z,a,b in st],.030,t0=.46,t1=.03,**M)
            k.edge('zM',W,[(z,s*b*.97,s*(b+.0045)) for z,a,b in st[1:-1]],.012,t0=.40,t1=.10,**M)
        k.edge('zM',W,[(.150,-.0175,.0175),(L-.27,-.0175,.0175),(L-.02,-.001,.001)],.017,t0=.5,t1=.5,**M)
        for z in(.30,.46,.62,.78): k.box('zC',W,(.026,.050,.014),(0,0,z),bevel=.003,**MN)
        if kind!='split': k.edge('zT',W,[(.17,-.068,.068),(.24,-.084,.084),(.36,-.050,.050),(.42,-.004,.004)],.036,t0=.45,t1=.2,**M)
    elif kind in('saber','moon','cleaver'):
        k.prism('zT',H,[(-.10,.080),(.10,.080),(.125,.100),(.05,.108),(-.05,.108),(-.125,.140)],.032,axis='X',bevel=.006,**MN)
        P=dict(saber=[(.165,-.034,.034),(.45,-.040,.052),(.80,-.065,.030),(1.05,-.125,-.050),(L,-.205,-.200)],moon=[(.165,-.030,.040),(.40,-.010,.100),(.75,-.030,.115),(1.0,-.100,.030),(L,-.225,-.215)],cleaver=[(.165,-.045,.050),(.28,-.060,.110),(.85,-.060,.135),(1.00,-.056,.085),(L,-.050,-.040)])[kind]
        st=hk.smooth(P,5); k.edge('zS',W,st,.030,a=0,b=.56,t0=.22,t1=.5,**M); k.edge('zM',W,st,.030,a=.54,b=1,t0=.46,t1=.03,**M); k.edge('zT',W,hk.rim(st[:-4],-.10,.10),.034,t0=.2,t1=.4,**M)
    elif kind=='needle':
        for y in(-.036,.036): st=hk.smooth([(.165,y-.012,y+.012),(.70,y*.8-.013,y*.8+.013),(L-.2,y*.35-.008,y*.35+.008),(L,-.001,.001)]); k.edge('zS',W,st,.022,a=0,b=1,t0=.4,t1=.4,**M)
        k.edge('zM',W,[(.150,-.012,.012),(.70,-.012,.012),(L-.1,-.003,.003)],.014,t0=.5,t1=.5,**M); k.ring('zT',H,.070,.058,.016,(0,0,.098),bevel=.004,verts=24,**MN)
    elif kind=='shard':
        for y,l,w,t in((0,L,.066,0),(.050,.74,.040,8),(-.050,.62,.036,-9)):
            with k.group(loc=(0,y,.150),rot=(-t,0,0)): st=[(0,0,w*.5),((l-.15)*.25,0,w),((l-.15)*.75,0,w*.72),(l-.15,0,.002)]; [k.edge('zM',W,[(z,s*a,s*b) for z,a,b in st],.052,t0=.5,t1=.04,**M) for s in(1,-1)]
    elif kind=='mono':
        k.box('zT',H,(.036,.240,.030),(0,0,.090),bevel=.006,**MN); st=[(.165,-.056,.056),(L-.10,-.056,.056),(L,-.056,.030)]; k.edge('zA',W,st,.036,a=.10,b=.90,t0=.5,t1=.5,**M)
        for a,b in((.12,-.03),(.88,1.03)): k.edge('zM',W,st,.036,a=a,b=b,t0=.44,t1=.04,**M)
        k.edge('zE',W,hk.rim(st[:-1],.46,.54),.042,t0=.5,t1=.5,**M)
# ---------------------------------------------------------------- the big right shoulder (built on +X, then turned over)
def shoulder(k,kind):
    B='Pauldron_R'; n=dict(lames=4,royal=5,tatter=3,slab=3,spike=4)[kind]
    with k.group(scale=(-1,1,1)):
        for i in range(n):
            t=i/(n-1); a=Vector((.150+.050*i,.010,1.785-.030*i)); b=a+Vector((.20,.006,-.045-.060*i)); b_=B if i<n-1 else 'PauldronLow_R'
            with k.along(a,b,out=(0,0,1)):
                r=.150-.010*i; f=k.surf([(-.02,r*.80,r*.94),(.045,r*1.0,r*1.08),(.105,r*1.02,r*1.12),(.142,r*1.10,r*1.20)],-22,202,bot=lambda e:.040*(1-abs(e))-.012); k.sheet('zA' if i%2==0 else 'zB',b_,f,.014,24,7,edges='b',rr=.0068)
                for u in(.30,.40,.50,.60,.70): k.bead('zB',b_,f,line(u,.22,.5+(u-.5)*1.12,.94,6),.0042)
                if i<n-1: k.bead('zE' if i==1 else 'zC',b_,f,line(.20,.62,.80,.62,20),.0030,.0015)
                k.bolts('zT',b_,[tuple(f(u,.78)+k.nor(f,u,.78)*.002) for u in(.06,.94)],.0085,(0,-1,0))
                if kind=='spike' and i<3: k.horn('zT',b_,[f(.5,.5),f(.5,.5)+Vector((.09,.01,.03)),f(.5,.5)+Vector((.19,.02,.10))],[.030,.020,.001],n=6)
        # standing neck guard
        g=k.surf([(1.800,.205,.180),(1.870,.222,.196),(1.955,.250,.216),(1.975,.262,.226)],38,118,bot=lambda e:-.075*abs(e)**1.6,top=lambda e:-.02); k.sheet('zA',B,g,.014,16,8,edges='blr',rr=.0068); [k.bead('zB',B,g,line(u,.08,.5+(u-.5)*1.1,.93,8),.0045) for u in(.24,.37,.5,.63,.76)]; k.bead('zE',B,g,line(.10,.90,.90,.90,14),.0034,.002)
# ---------------------------------------------------------------- whole knight
def geo(st=None):
    st={**BASE,**(st or {})}; SHAPE[0]=st['cape']; k=Kit("Hunter"+('_'+st['id'] if st['id'] else ''),seed=31,groove=.0045,scale=.9,wear=.5); palette(st)
    # ---- torso
    k.frametube('Spine',[(1.10,.128,.098,.01),(1.20,.120,.092,.01),(1.32,.140,.106,.006)])
    for i,z in enumerate((1.150,1.205,1.260)): k.sheet('zB' if i%2 else 'zC','Spine',k.surf([(z+.050,.146+.004*i,.122),(z,.150+.004*i,.126),(z-.020,.156+.004*i,.132)],-128,128,bot=lambda e:-.030*(1-min(1,abs(e)*2.2)),keel=.06,kw=.25),.012,28,4,rr=.0045)
    k.piston('Hips','Chest',(.105,.110,1.10),(.150,.130,1.40),.016,**M); k.cables('Spine',[(.03,.11,1.10),(.05,.15,1.22),(.04,.15,1.38)],4,.009,.014,seed=1,**M)
    k.frametube('Hips',[(.985,.095,.090,.0),(1.05,.160,.118,.0),(1.12,.165,.120,.004),(1.16,.135,.100,.004)]); k.cyl(D,'Hips',.080,.090,(.130,.0,1.075),axis='X',bevel=.012,verts=16,**M)
    k.frametube('Chest',[(1.28,.140,.108,.004),(1.40,.190,.140,.004),(1.55,.225,.160,.008),(1.68,.220,.145,.015),(1.77,.120,.105,.012)])
    bp=k.surf([(1.735,.150,.128,-.012),(1.690,.215,.172,-.010),(1.590,.238,.206,-.008),(1.470,.215,.200,-.004),(1.360,.175,.164,.0),(1.285,.160,.146,.002)],-88,88,top=lambda e:-.034*(1-min(1,abs(e)*2.4))+.010*abs(e),bot=lambda e:-.052*(1-min(1,abs(e)*1.8)),keel=.085,kw=.62)
    k.sheet('zA','Chest',bp,.020,40,22,edges='tblr',rr=.0068)
    for i in range(1,6):      # flutes fan out from the waist
        for s in(1,-1): q=[(.5+s*(.012*i+.064*i*sin(t*pi/2)),.97-.80*t+.050*i*t) for t in[j/12 for j in range(13)]]; k.bead('zE' if i==4 else 'zA','Chest',bp,q,.0050,.0015)
    k.bead('zT','Chest',bp,line(.5,.02,.5,.99,16),.0070)
    # reactor in the breastbone
    q=bp(.5,.27); k.group
    with k.group(loc=tuple(q),rot=(-14,0,0)):
        hexa=lambda r:[(r*sin(radians(60*i)),r*1.18*cos(radians(60*i))) for i in range(6)]
        k.prism('zC','Chest',hexa(.050),.040,(0,.004,0),bevel=.006,**N); k.prism('zT','Chest',hexa(.044),.050,(0,.002,0),bevel=.005,**N); k.prism('zC','Chest',hexa(.036),.054,(0,.002,0),bevel=.004,**N); k.prism('zM','Core',hexa(.029),.060,(0,.001,0),bevel=.005,**N)
        for a in(0,120,240): 
            with k.group(rot=(0,a,0)): k.box('zT','Chest',(.008,.014,.030),(0,-.028,.026),bevel=.002,**N)
    for s in(1,-1):
        f=k.surf([(1.70,.205,.150,.02),(1.58,.236,.178,.016),(1.44,.206,.166,.012),(1.31,.166,.142,.008)],92*s,150*s); k.sheet('zB','Chest',f,.016,12,14,edges='tblr',rr=.0055)
        for v in(.42,.52,.62): k.sheet(F,'Chest',f,.006,4,2,rim=None,box=(.12,.50,v,v+.045),lift=.003)
    # gorget: three stacked collars
    for i,(z,r) in enumerate(((1.725,.150),(1.760,.128),(1.793,.112))): k.sheet('zB' if i%2 else 'zA','Chest' if i<2 else 'Neck',k.surf([(z+.026,r*.93,r*.95,-.004),(z,r,r*1.02,-.004),(z-.022,r*1.16,r*1.18,-.004)],-180,180,bot=lambda e:-.030*(1-min(1,abs(e)*3))),.012,36,4,rr=.0052)
    k.cyl(F,'Neck',.074,.13,(0,.0,1.775),verts=16,bevel=0,**N)
    # power pack on the back: cells, vents, two lift jets
    k.box('zB','Chest',(.235,.085,.300),(0,.190,1.545),bevel=.016,taper=(.86,.9)); k.box('zA','Chest',(.120,.050,.250),(0,.232,1.55),bevel=.012); k.louvre('Chest',(.080,.105,.030),(0,.262,1.60),(0,0,180),5,glow='zE'); k.box('zE','Chest',(.012,.056,.090),(0,.234,1.465),bevel=.002,**N)
    for s in(1,-1):
        with k.group(loc=(s*.112,.232,1.50),rot=(8,s*9,0)): k.cyl('zC','Chest',.036,.205,(0,0,.02),bevel=.006,verts=16,**N); [k.ring('zT','Chest',.040,.030,.010,(0,0,z),bevel=.002,verts=16,**N) for z in(.10,.02,-.06)]; k.lathe('zB','Chest',[(.030,-.075),(.044,-.120),(.050,-.150),(.043,-.150),(.030,-.10)],verts=16,**N); k.cyl('zM','Chest',.034,.010,(0,0,-.128),bevel=0,verts=16,**N)
    k.cables('Chest',[(.09,.19,1.68),(.13,.12,1.76),(.08,.06,1.76)],3,.009,.010,seed=5,**M)
    # ---- shoulders and arms
    shoulder(k,st['shoulder'])
    for i in range(2):        # small one under the cape
        with k.along((.170+.045*i,.010,1.765-.020*i),(.36+.05*i,.015,1.690-.075*i),out=(0,0,1)): f=k.surf([(-.02,.100,.116),(.05,.118,.134),(.115,.122,.142)],-15,195,bot=lambda e:.030*(1-abs(e))); k.sheet('zB','Pauldron_L',f,.013,20,5)
    k.cyl(F,'UpperArm_L',.074,.110,SHO,axis='X',bevel=.012,verts=18,**M); k.ring('zE','UpperArm_L',.058,.050,.114,SHO,axis='X',bevel=.002,verts=20,**MN)
    with k.along(SHO,ELB):
        B='UpperArm_L'; k.cyl(F,B,.044,.27,(0,0,.165),bevel=.004,verts=14,**M); [k.ring('zC' if i%2 else D,B,.056,.036,.022,(0,0,.085+.036*i),bevel=.004,verts=16,**MN) for i in range(6)]; k.ring('zE',B,.054,.046,.008,(0,0,.067),bevel=.001,verts=20,**MN); k.ring('zE',B,.054,.046,.008,(0,0,.285),bevel=.001,verts=20,**MN)
        for x,y in((-.052,-.030),(-.048,.038),(.0,-.066),(.004,.066)): k.piston(B,B,(x,y,.055),(x*.95,y*.95,.305),.0115,**M)
        f=k.surf([(.060,.084,.090),(.150,.092,.098),(.235,.086,.092),(.262,.094,.100)],20,150,bot=lambda e:.034*(1-abs(e)),top=lambda e:-.02*(1-abs(e)),keel=.08,kw=.5); k.sheet('zA',B,f,.013,16,8,edges='btlr',rr=.0050,**M); k.bead('zT',B,f,line(.5,.12,.5,.86),.0045,.0015,True)
    k.cyl(F,'Forearm_L',.054,.118,ELB,axis='X',bevel=.008,verts=18,**M); k.ring('zT','Forearm_L',.042,.026,.130,ELB,axis='X',bevel=.003,verts=18,**MN); k.cyl('zE','Forearm_L',.016,.134,ELB,axis='X',bevel=.002,verts=12,**MN)
    with k.along(ELB,WRI):
        B='Forearm_L'
        f=k.surf([(-.092,.052,.060),(-.045,.078,.092),(.010,.088,.100),(.062,.082,.090)],98,262,top=lambda e:-.052*(1-abs(e))**1.5,keel=.16,kw=.6); k.sheet('zA',B,f,.013,18,9,edges='btlr',rr=.0055,**M)      # elbow cop, point behind
        w=k.surf([(-.050,.082,.094),(.000,.108,.104),(.055,.084,.094)],52,118,keel=.18,kw=.8); k.sheet('zB',B,w,.012,10,6,edges='btlr',rr=.0048,**M)
        k.frametube(B,[(.03,.044,.050),(.12,.058,.064),(.22,.050,.054),(.30,.040,.044)],**M)
        g=k.surf([(.050,.098,.100),(.075,.084,.088),(.150,.080,.084),(.235,.064,.068),(.285,.072,.076),(.305,.084,.088)],-150,150,top=lambda e:-.030*(1-min(1,abs(e)*2)),keel=.0); k.sheet('zA',B,g,.013,26,12,edges='btlr',rr=.0055,**M)
        for u in(.40,.50,.60,.70,.80): k.bead('zA',B,g,line(u,.16,.5+(u-.5)*.96,.84,8),.0036,.0015,True)
        k.box('zC',B,(.030,.052,.110),(.082,.0,.165),bevel=.007,**M); k.box('zE',B,(.034,.010,.070),(.083,.0,.168),bevel=.002,**MN)
    G=Vector(HANDT)
    k.cyl(F,'Hand_L',.034,.050,WRI,(0,0,0),bevel=.006,verts=14,**M)
    with k.along(WRI,HANDT): k.box(D,'Hand_L',(.052,.098,.080),(.008,0,.045),bevel=.014,**M); f=k.surf([(-.030,.066,.082),(.010,.050,.070),(.070,.052,.072),(.098,.050,.066)],20,160,keel=.05); k.sheet('zA','Hand_L',f,.011,14,8,edges='btlr',rr=.0042,**M)
    for i in range(4):
        y=G.y+.040-.0265*i
        for a0,a1,ro in((62,-22,.047),(-26,-108,.046),(-112,-190,.043)): k.ring('zB' if a0<60 else 'zA','Fingers_L',ro,.0185,.0235,(G.x,y,G.z),axis='Y',arc=(a0,a1),bevel=.004,verts=20,**MN)
    k.tube(D,'Thumb_L',[(G.x-.030,G.y-.020,G.z+.050),(G.x-.046,G.y-.044,G.z+.012),(G.x-.030,G.y-.052,G.z-.026)],.0145,**M)
    with k.along(G,G+Vector((0,-1,0))): sword(k,st['sword'])
    # ---- waist: belt, buckles, faulds
    wb=k.surf([(1.135,.178,.150),(1.092,.186,.158)],-180,180); k.sheet('zC','Hips',wb,.012,40,2,edges='tb',rr=.0045); k.box('zT','Hips',(.082,.022,.062),(0,-.158,1.113),bevel=.008); k.box('zC','Hips',(.058,.026,.040),(0,-.160,1.113),bevel=.005,**N); k.box('zE','Hips',(.044,.028,.010),(0,-.161,1.113),bevel=.002,**N)
    s2=k.surf([(1.120,.190,.162),(1.095,.198,.168)],-180,180,top=lambda e:-.055*sin(pi*e)-.02,bot=lambda e:-.055*sin(pi*e)-.02); k.sheet('zC','Hips',s2,.008,44,2,edges='tb',rr=.0032,rim=F)      # slung harness
    for a,b in((58,'zB'),(84,'zC'),(-64,'zB')):
        x=radians(a)
        with k.group(loc=(.205*sin(x),-.172*cos(x),1.045),rot=(0,0,a)): k.box(b,'Hips',(.062,.036,.074),(0,0,0),bevel=.008); k.box('zE','Hips',(.030,.040,.007),(0,-.001,.016),bevel=.001,**N); k.box('zT','Hips',(.066,.040,.008),(0,0,.036),bevel=.002,**N)
    for i in range(5):
        z=1.085-.062*i; r=.178+.0115*i; f=k.surf([(z+.012,r,r*.90,.004),(z-.040,r*1.03,r*.95,.004),(z-.078,r*1.09,r*1.02,.004)],13+1.6*i,112-3*i,bot=lambda e:.022*max(0,-e)-.020*max(0,e)); k.sheet('zA' if i%2==0 else 'zB','Hips' if i==0 else 'Tasset_L',f,.012,18,5,edges='blr',rr=.0052,**M); k.bolts('zT','Hips' if i==0 else 'Tasset_L',[tuple(f(.08,.62)+Vector((0,-.002,0)))],.0075,(0,-1,0),mirror=True)
        if i==3: k.bead('zE','Tasset_L',f,line(.16,.74,.90,.74,14),.0034,.0015,True)
    ft=k.surf([(1.085,.075,.172,.0),(.96,.070,.186,.0),(.84,.050,.190,.0)],-60,60,bot=lambda e:-.075*(1-abs(e)),keel=.06); k.sheet('zC','TassetF',ft,.010,12,8,edges='blr',rr=.0045); k.bead('zE','TassetF',ft,line(.5,.25,.5,.90),.0042,.0015)
    # ---- legs
    with k.along(HIP,KNEE):
        B='Thigh_L'; k.frametube(B,[(.00,.070,.076),(.12,.086,.094),(.30,.070,.078),(.44,.052,.058)],**M)
        f=k.surf([(.060,.106,.116),(.170,.108,.120),(.300,.092,.104),(.385,.080,.092)],-100,118,bot=lambda e:.032*(1-min(1,abs(e)*2)),keel=.07,kw=.5); k.sheet('zA',B,f,.014,24,12,edges='btlr',rr=.0055,**M)
        for u in(.26,.38,.50,.62,.74): k.bead('zB',B,f,line(u,.12,.5+(u-.5)*.7,.92,8),.0042,.0015,True)
        for i in range(2): z=.355+.040*i; k.sheet('zB',B,k.surf([(z-.02,.090-.004*i,.102-.004*i),(z+.030,.092-.004*i,.106-.004*i)],-95,95,bot=lambda e:.026*(1-min(1,abs(e)*2)),keel=.10,kw=.5),.011,20,3,rr=.0046,**M)
        k.piston(B,B,(-.020,.090,.08),(-.012,.074,.41),.015,**M)
    k.cyl(F,'Shin_L',.056,.130,KNEE,axis='X',bevel=.008,verts=18,**M); k.ring('zT','Shin_L',.042,.026,.142,KNEE,axis='X',bevel=.003,verts=18,**MN); k.cyl('zE','Shin_L',.015,.146,KNEE,axis='X',bevel=.002,verts=12,**MN)
    with k.along(KNEE,ANK):
        B='Shin_L'; f=k.surf([(-.085,.066,.078),(-.045,.084,.104),(.005,.090,.116),(.060,.082,.102),(.092,.074,.088)],-90,90,top=lambda e:-.030*(1-abs(e))+.012,bot=lambda e:.050*(1-abs(e)),keel=.16,kw=.75); k.sheet('zA',B,f,.014,22,12,edges='btlr',rr=.0058,**M); k.bead('zT',B,f,line(.5,.03,.5,.97),.0060,0,True)
        for a in(62,-118): w=k.surf([(-.060,.084,.096),(-.005,.122,.104),(.050,.086,.096)],a,a+56,keel=.14,kw=.9); k.sheet('zB',B,w,.012,10,6,edges='btlr',rr=.0046,**M)
        k.frametube(B,[(.02,.050,.056),(.14,.066,.078,.012),(.30,.052,.058,.004),(.45,.040,.046)],**M)
        g=k.surf([(.075,.086,.100,.002),(.160,.088,.108,.006),(.300,.070,.084,.002),(.400,.062,.074),(.440,.072,.086)],-112,112,top=lambda e:.055*(1-min(1,abs(e)*1.6))-.01,bot=lambda e:-.030*(1-min(1,abs(e)*1.8)),keel=.14,kw=.5); k.sheet('zA',B,g,.014,26,16,edges='btlr',rr=.0055,**M); k.bead('zT',B,g,line(.5,.02,.5,.98,12),.0062,0,True)
        for u in(.24,.36,.64,.76): k.bead('zA',B,g,line(u,.22,.5+(u-.5)*.75,.90,10),.0036,.0015,True)
        k.sheet('zB',B,k.surf([(.090,.080,.092,.008),(.200,.080,.096,.010),(.400,.058,.066,.004)],118,242),.012,16,10,edges='btlr',rr=.0045,**M); k.box('zE',B,(.010,.012,.120),(0,.102,.190),bevel=.002,**MN)
    k.cyl(F,'Foot_L',.040,.105,ANK,axis='X',bevel=.007,verts=16,**M); k.ring('zT','Foot_L',.030,.018,.114,ANK,axis='X',bevel=.003,verts=16,**MN)
    ax,ay=ANK[0],ANK[1]; bx,by=BALL[0],BALL[1]
    k.box('zC','Foot_L',(.092,.200,.030),(ax+.006,-.022,.016),(0,0,4),bevel=.007,taper=(.92,.96),**M); k.box('zB','Foot_L',(.078,.070,.070),(ax,.070,.052),bevel=.014,taper=(.8,.7),**M); k.box(D,'Foot_L',(.070,.150,.060),(ax+.004,-.030,.058),(-10,0,4),bevel=.012,**M)
    for i in range(4):
        t=i/3; y=ay+.004-.046*i; z=.128-.024*i; f=k.surf([(-.034,.054+.004*i,.050-.004*i),(.0,.058+.004*i,.056-.005*i),(.030,.061+.004*i,.060-.005*i)],-98,98,bot=lambda e:.016*(1-abs(e)),keel=.12,kw=.6)
        with k.group(loc=(ax+.004*i,y,z-.040),rot=(90,0,0)):
            with k.group(rot=(0,0,180)): k.sheet('zA' if i%2==0 else 'zB','Foot_L',f,.010,16,4,rr=.0044,**M)
    with k.group(loc=(bx,by,0)):
        k.box('zC','Toe_L',(.096,.125,.026),(0,-.050,.014),bevel=.007,taper=(.9,.95),**M)
        G2=[[(-.050,.030,.014),(-.034,.030,.056),(0,.030,.070),(.034,.030,.056),(.050,.030,.014)],[(-.050,-.040,.014),(-.034,-.040,.050),(0,-.040,.064),(.034,-.040,.050),(.050,-.040,.014)],[(-.036,-.095,.012),(-.022,-.100,.030),(0,-.106,.040),(.022,-.100,.030),(.036,-.095,.012)],[(-.012,-.128,.010),(-.006,-.132,.014),(0,-.136,.016),(.006,-.132,.014),(.012,-.128,.010)]]; k.slab('zA','Toe_L',G2,th=.012,bevel=.004,c=(0,-.03,.0),**M); ac.Kit.tube(k,'zT','Toe_L',[tuple(Vector(r[2])+Vector((0,0,.001))) for r in G2],.0052,verts=6,smooth=False,mirror=True)
    # ---- cloth and the ring that holds it
    k.fine=1; fabric(k,cape,'CapeB1',72,22,0,1,0,4); fabric(k,skirt,'SkirtB1',48,12,0,1,0,8)
    c=Vector(_top[0])+Vector((.012,-.020,.010))
    with k.group(loc=tuple(c),rot=(8,0,8)): k.ring('zT','Chest',.032,.023,.014,axis='Y',bevel=.004,verts=24,**N); k.cyl('zC','Chest',.017,.012,axis='Y',bevel=.003,verts=6,**N); k.box('zT','Chest',(.080,.008,.008),(0,-.003,0),(0,28,0),bevel=.002,**N)
    
    with k.group(loc=(0,-.010*.1,1.80*.1),scale=.90): helm(k,st['helm'])
    o=k.build(); skin(o); return o
VIEWS=[((0,0,1.08),4.3,24,6),((0,-.05,1.70),1.75,26,8),((0,0,1.08),4.3,155,14),((0,0,1.0),4.6,-28,50)]
