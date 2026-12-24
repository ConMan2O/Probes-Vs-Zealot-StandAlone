"""MercMech: four-legged gun walker. Hunched armoured hull on a turntable, chin-mounted rotary cannon, blade crest, knee spikes, clawed feet."""
from worker_kit import *
import miner_geo
LEG={'F':((.30,-.27,1.08),(.62,-.50,1.40),(.80,-.70,.17)),'B':((.30,.27,1.08),(.62,.50,1.40),(.80,.70,.17))}
GUN=(0,-.38,1.02)
U=lambda a:.5+a/360
def geo():
    k=Kit("MercMech",seed=41,groove=.006,scale=1.0,wear=.55); M=dict(mirror=True); A,B,Cc,G,K='bone_dark','slate_dark','slate','gunmetal','black_steel'
    def S(role,bone,fn,cells=((0,1,0,1),),th=.030,lift=0,cut=.14,m=True,gap=.010,res=.07,back=False,bevel=.008):
        k.surface(role,bone,fn,[(*a[:4],a[4] if len(a)>4 else None,lift+(a[5] if len(a)>5 else 0),a[6] if len(a)>6 else cut) for a in cells],th=th,gap=gap,res=res,mirror=m,back=back,bevel=min(bevel,th*.35))
    deg=lambda c:[(U(q[0]),U(q[1]),*q[2:]) for q in c]
    # ================= hips: turntable over a drum hull, four hip forks
    k.centre=Vector((0,0,1.0)); k.lo=True
    k.lathe(K,'Hips',[(0,.860),(.115,.860),(.150,.880),(.205,.930),(.262,.965),(.275,1.000),(.275,1.090),(.250,1.105),(0,1.105)],verts=28)
    k.lathe('steel_worn','Hips',[(.236,1.100),(.246,1.100),(.250,1.108),(.250,1.122),(.236,1.126)],verts=28); k.ring(G,'Hips',.105,.070,.030,(0,0,.856),bevel=.006,verts=20); k.cyl('glow_dim','Hips',.040,.008,(0,0,.852),bevel=0,verts=14)
    belly=wrap([(0,1.085,.300,.300),(.5,1.010,.306,.306),(1,.930,.228,.228)],2.6)
    S(A,'Hips',belly,deg([(-24,24,.05,.95,None,0,.18),(156,204,.05,.95,None,0,.18)]),m=False); S(B,'Hips',belly,deg([(70,110,.05,.95,None,0,.18)]))
    k.bolts('steel_worn','Hips',[(x,-.304,1.055) for x in(-.085,.085)],.011,(0,-1,.1)); k.vent('Hips',(.10,.05,.02),(0,.306,1.020),(8,0,180),3)
    for i in range(8):
        a=pi/4*i+pi/8; k.box(G,'Hips',(.030,.020,.034),(.262*cos(a),.262*sin(a),1.100),(0,0,degrees(a)),.004)
    for q,(h,n,a) in LEG.items():
        sg=-1 if q=='F' else 1
        with k.group(loc=(0,0,0),rot=(0,0,0)):
            for o in(-1,1):
                k.prism(G,'Hips',[(-.14,-.075),(-.02,-.085),(.055,-.050),(.070,.010),(.040,.065),(-.03,.075),(-.14,.050)],.028,(h[0]-.030+o*.052*.70*-sg,h[1]-sg*.028+o*.052*.70,h[2]-.005),(0,0,sg*42),axis='Y',bevel=.007,**M)
    # ================= hull
    k.centre=Vector((0,.02,1.28)); C='Chest'
    k.cyl(K,C,.205,.080,(0,0,1.155),bevel=.012,verts=28)
    k.shell(K,C,[(1.165,.19,.22,-180,180,.03),(1.23,.280,.315,-180,180,.05),(1.38,.290,.325,-180,180,.05),(1.47,.205,.250,-180,180,.06),(1.505,.07,.10,-180,180,.06)],.03,22,power=3); k.prism(K,C,[(-.140,-.432),(.140,-.432),(.280,-.255),(.296,-.080),(-.296,-.080),(-.280,-.255)],.215,(0,0,1.325),axis='Z',bevel=.012,scale2=(.95,.97))
    f=keyed([(0,.150,1.345,1.250),(.16,.215,1.452,1.215),(.42,.352,1.560,1.205),(.72,.345,1.550,1.215),(1,.225,1.430,1.255)])
    def hull(u,v):      # u across the top from the right side to the left, v front to back
        w,t,l=f(v); a=(u-.5)*2*radians(100); s,c=sin(a),cos(a); p=3.0; q=(abs(s)**p+abs(c)**p)**(-1/p); return (w*s*q,-.500+.960*v+.05*abs(s)**3*(1-2*v),l+(t-l)*c*q)
    S(A,C,hull,[(.545,.745,.185,.480,None,.010,.16),(.545,.745,.500,.800,None,.004,.14),(.765,.925,.225,.500,B,.004,.18),(.765,.925,.520,.830,B,.000,.18),(.560,.730,.820,.985,B,-.004,.20),(.740,.880,.850,.975,B,-.006,.20)],th=.034)
    S(A,C,hull,[(.40,.60,.030,.170,None,.020,.24)],m=False,th=.034)                                          # brow, hangs over the sensors
    S(B,C,hull,[(.615,.695,.030,.170,None,.004,.20)],th=.030); S(Cc,C,hull,[(.462,.538,.190,.330,None,.000,.12),(.462,.538,.720,.960,None,-.004,.12)],m=False,th=.030)
    # cheeks: two slabs a side closing the front quarter, a grab step between them
    S(A,C,quad((.150,-.452,1.262),(.292,-.268,1.232),(.318,-.262,1.430),(.196,-.418,1.446),.004),th=.032,cut=.18); S(B,C,quad((.128,-.430,1.196),(.270,-.250,1.178),(.292,-.262,1.222),(.150,-.446,1.250),.0),th=.026,cut=.2)
    k.bolts('steel_worn',C,[(.196,-.412,1.300),(.290,-.292,1.275)],.0105,(.76,-.62,.05),**M); S(Cc,C,quad((.205,-.402,1.330),(.262,-.328,1.318),(.274,-.322,1.400),(.222,-.390,1.410)),th=.012,lift=.010,m=False)
    # second skin and hatches, not the same left and right
    S(Cc,C,hull,[(.585,.700,.235,.345,None,.021,.16),(.600,.710,.560,.720,None,.015,.14)],th=.012,m=False); S(Cc,C,hull,[(.295,.400,.545,.640,None,.015,.16)],th=.012,m=False); S('tier',C,hull,[(.570,.590,.370,.465,None,.0165,.04)],th=.008,gap=0); S('tier',C,hull,[(.475,.500,.045,.155,None,.0265,.04)],th=.008,gap=0,m=False)
    for i in range(5): S('char',C,hull,[(.325,.415,.265+.026*i,.279+.026*i,None,.0115,.2)],th=.006,gap=0,m=False,res=.2)
    k.bolts('steel_worn',C,[Vector(hull(u,v))+Vector((0,0,e)) for u,v,e in((.565,.215,.010),(.720,.215,.010),(.565,.455,.010),(.725,.775,.003),(.565,.775,.003))],.0110,(0,-.1,1),**M)
    # spine trench: reactor bars under a guard, thick hoses
    k.box('char',C,(.070,.360,.040),(0,.045,1.515),bevel=.004); k.cyl('lens_cyan','Core',.017,.120,(0,-.02,1.533),axis='Y',bevel=.004,verts=10); k.cyl('steel_worn','Core',.026,.026,(0,-.085,1.533),axis='Y',bevel=.004,verts=12); k.cyl('steel_worn','Core',.026,.026,(0,.045,1.533),axis='Y',bevel=.004,verts=12)
    for i in range(5): k.box(G,C,(.092,.022,.018),(0,-.085+.066*i,1.566),(0,0,0),.005,taper=(.75,.8))
    for x in(-1,1): k.box(G,C,(.016,.370,.040),(x*.043,.045,1.545),(0,x*12,0),.005)
    # flanks: open machinery between hull and hips
    for i in range(5): k.box(G,C,(.022,.040,.075),(.285,-.170+.075*i,1.215),(0,-14,0),.005,**M)
    k.hose(C,[(.215,-.330,1.225),(.310,-.180,1.195),(.318,.050,1.190),(.235,.270,1.215)],.017,**M); k.cables(C,[(.20,-.30,1.185),(.285,-.12,1.165),(.285,.10,1.165),(.20,.29,1.190)],3,.0095,.014,seed=3,**M)
    k.vent(C,(.230,.095,.030),(0,.455,1.325),(-8,0,180),5); k.box(G,C,(.150,.070,.120),(0,.425,1.420),(-14,0,0),.012)
    # ================= sensor head: deep slot, one big lens low and off centre, three small ones
    k.centre=Vector((0,-.36,1.34)); H='Head'
    k.prism(K,H,[(-.500,1.300),(-.470,1.262),(-.330,1.250),(-.330,1.415),(-.440,1.415),(-.500,1.375)],.235,axis='X',bevel=.012)
    for x in(-1,1):
        S(A,H,quad((x*.036,-.512,1.258),(x*.112,-.480,1.250),(x*.128,-.455,1.318),(x*.036,-.512,1.310),.003),th=.026,m=False); S(B,H,quad((x*.132,-.470,1.262),(x*.142,-.330,1.250),(x*.142,-.330,1.405),(x*.136,-.440,1.400),.003),th=.026,m=False)
    k.eye(H,.030,(.046,-.505,1.348),(-4,0,0),n=22); k.eye(H,.0135,(-.022,-.505,1.362),(-4,0,0)); k.eye(H,.0135,(-.060,-.502,1.352),(-4,0,8)); k.eye(H,.0100,(-.040,-.505,1.330),(-4,0,4),'lamp_amber')
    k.box(G,H,(.050,.040,.040),(0,-.505,1.272),bevel=.006); k.bolts('steel_worn',H,[(.082,-.500,1.272),(-.082,-.500,1.272)],.0085,(0,-1,.1))
    # ================= shoulders: missile box on the left, ammunition drum on the right
    k.centre=Vector((.44,.02,1.38))
    k.box(G,C,(.110,.150,.070),(.370,.02,1.385),bevel=.012,**M)
    k.box(K,C,(.150,.300,.150),(.462,.000,1.400),(0,6,0),.010)
    with k.group(loc=(.462,0,1.400),rot=(0,6,0)):
        with k.core(0,0,0):
            S(A,C,quad((-.086,-.170,.078),(.086,-.170,.078),(.086,.130,.086),(-.086,.130,.086),.004),[(0,1,0,.66),(0,1,.68,1,B)],m=False,th=.026,back=True); S(A,C,quad((.086,-.160,-.080),(.086,.150,-.080),(.092,.140,.070),(.092,-.170,.070),.004),[(0,.60,0,1),(.62,1,0,1,B)],m=False,th=.024)
            S(B,C,quad((-.075,.158,-.070),(.075,.158,-.070),(.070,.150,.076),(-.070,.150,.076)),m=False,th=.022); S('tier',C,quad((-.060,-.130,.090),(-.034,-.130,.090),(-.034,.010,.093),(-.060,.010,.093)),m=False,th=.008,lift=.004,gap=0)
        for i in range(2):
            for j in range(3): x,z=-.036+.072*i,-.046+.046*j; k.ring(G,C,.0215,.0165,.020,(x,-.152,z),axis='Y',bevel=.002,verts=12); k.cyl('char',C,.0165,.006,(x,-.146,z),axis='Y',bevel=0,verts=10); k.lathe('burnt',C,[(0,-.012),(.007,-.006),(.011,.004)],(x,-.146,z),(180,0,0),verts=8,axis='Y') if (i+j)%2 else None
    k.cyl(G,C,.092,.180,(-.458,-.005,1.395),axis='Y',bevel=.012,verts=22); k.cyl(K,C,.060,.200,(-.458,-.005,1.395),axis='Y',bevel=.006,verts=16); k.cyl('steel_worn',C,.024,.216,(-.458,-.005,1.395),axis='Y',bevel=.005,verts=10)
    with k.core(-.458,0,1.395):
        dr=wrap([(0,-.085,.104,.104),(1,.085,.104,.104)],2.0); k.surface(A,C,lambda u,v:(-.458+Vector(dr(u,v)).x,-.005+Vector(dr(u,v)).z,1.395-Vector(dr(u,v)).y),[(U(-62),U(48),.02,.98,None,0,.14),(U(-122),U(-68),.02,.98,B,0,.16)],th=.022,gap=.008,res=.06,back=True,bevel=.007)
    chute=[(-.440,-.085,1.330),(-.400,-.190,1.215),(-.290,-.270,1.110),(-.130,-.310,1.050)]
    k.tube(K,C,chute,.022,8)
    for i in range(9):
        t=(i+.5)/9*3; j=min(int(t),2); w=t-j; a,b=Vector(chute[j]),Vector(chute[j+1]); p0,p3=Vector(chute[max(j-1,0)]),Vector(chute[min(j+2,3)]); P=lambda w:.5*((2*a)+(b-p0)*w+(2*p0-5*a+4*b-p3)*w*w+(3*a-p0-3*b+p3)*w**3)
        with k.along(P(w),P(w+.02),(0,0,1)): k.box(G,C,(.056,.044,.024),(0,0,0),bevel=.004)
    # ================= blade crest behind the hull
    k.box(G,'Halo',(.300,.060,.090),(0,.430,1.480),(-12,0,0),.012); k.cyl(K,'Halo',.030,.340,(0,.425,1.445),axis='X',bevel=.006,verts=14)
    for x,rl,e,brk in((.085,7,1.0,0),(-.085,-7,1.0,0),(.200,19,.74,0),(-.200,-19,.74,1)):       # one tip is broken off short
        with k.group(loc=(x,.400,1.470),rot=(0,rl,0),scale=e):
            top=[(.205,.300),(.330,.455),(.215,.235)] if not brk else [(.200,.292),(.236,.318),(.228,.268),(.262,.290),(.215,.235)]
            k.prism(B,'Halo',[(-.075,-.02),(-.040,.060),(.060,.165)]+top+[(.150,.060),(.120,-.02)],.018,(0,0,0),axis='X',bevel=.006)
            k.prism(A,'Halo',[(-.045,.015),(-.022,.060),(.070,.150),(.165,.245),(.160,.190),(.118,.075),(.090,.015)],.034,axis='X',bevel=.007)
            k.box(G,'Halo',(.046,.150,.040),(0,.020,.0),bevel=.007); k.bolts('steel_worn','Halo',[(.0175,-.005,.040),(.0175,.075,.040)],.0095,(1,0,0)); k.bolts('steel_worn','Halo',[(-.0175,-.005,.040),(-.0175,.075,.040)],.0095,(-1,0,0))
            for y,z in((.045,.085),(.066,.108),(.087,.131)): k.box('char','Halo',(.038,.050,.009),(0,y,z),(24,0,0),0)
    k.box('lamp_amber','Halo',(.012,.010,.020),(.140,.392,1.512),bevel=.002)
    # ================= rotary cannon under the chin
    gx,gy,gz=GUN; k.centre=Vector((gx,gy,gz))
    k.box(K,C,(.110,.150,.150),(0,-.265,1.125),bevel=.014); k.box(G,C,(.034,.130,.170),(.082,-.300,1.080),bevel=.010,**M); k.cyl('steel_worn',C,.030,.215,(0,-.300,1.045),axis='X',bevel=.005,verts=12)
    g='Gun'; XP=lambda role,pts,d,x=0,b=.007,**q: k.prism(role,g,pts,d,(x,0,0),axis='X',bevel=b,**q)
    XP(G,[(-.555,.965),(-.260,.945),(-.225,.985),(-.235,1.080),(-.290,1.105),(-.520,1.095),(-.560,1.070)],.130); XP(A,[(-.535,.985),(-.330,.970),(-.300,1.005),(-.330,1.082),(-.515,1.080),(-.538,1.055)],.020,.072,**M); XP(B,[(-.318,.968),(-.250,.962),(-.236,.990),(-.244,1.070),(-.300,1.086),(-.284,1.010)],.018,.070,**M)
    k.cyl(K,g,.050,.150,(-.085,gy+.010,gz+.020),axis='Y',bevel=.008,verts=14); k.cyl(G,g,.036,.180,(.060,gy-.010,gz-.070),axis='Y',bevel=.007,verts=12)      # motor, recoil cylinder
    k.lathe(G,g,[(.070,-.020),(.098,-.020),(.104,-.010),(.104,.030),(.092,.044),(.070,.044)],(0,-.585,gz),verts=22,axis='Y'); k.hose(g,[(.075,-.270,.985),(.110,-.340,.955),(.105,-.430,.950),(.070,-.500,.965)],.012); k.bolts('steel_worn',g,[(.084,y,z) for y,z in((-.500,1.060),(-.500,1.000),(-.350,.990))],.0085,(1,0,0),**M)
    b='Barrels'; k.cyl(K,b,.062,.100,(0,-.630,gz),axis='Y',bevel=.006,verts=18); k.cyl('steel_worn',b,.016,.480,(0,-.900,gz),axis='Y',bevel=.003,verts=8)
    for i in range(6): a=pi/3*i; x,z=.046*cos(a),.046*sin(a); k.lathe('steel_worn' if i%2 else G,b,[(0,-.52),(.010,-.52),(.010,-.535),(.0185,-.535),(.0185,-.47),(.0145,-.455),(.0145,0),(0,0)],(x,-.650,gz+z),verts=9,axis='Y')
    for y,r in((-.760,.078),(-.930,.074),(-1.095,.072)):
        k.lathe(K,b,[(.024,-.014),(r-.006,-.014),(r,-.008),(r,.008),(r-.006,.014),(.024,.014)],(0,y,gz),verts=18,axis='Y')
    # ================= legs
    for q,(h,n,a) in LEG.items():
        sg=-1 if q=='F' else 1; h,n,a=map(Vector,(h,n,a)); t,s,ft='Thigh'+q+'_L','Shin'+q+'_L','Foot'+q+'_L'; L=(n-h).length; N=(a-n).length; o=Vector((.8,sg*.62,0)); side=Vector((-sg*.62,.8,0)); MM=dict(mirror=True)
        def pin(role,bone,p,r,d,b=.006,v=18):
            with k.along(p-side*d/2,p+side*d/2,(0,0,1)): k.cyl(role,bone,r,d,(0,0,d/2),bevel=b,verts=v,**MM)
        pin(K,t,h,.078,.150); pin('steel_worn',t,h,.036,.205,.005,10); pin(G,t,h,.056,.180,.006,14)
        with k.along(h,n,o):
            for y in(-.052,.052): k.box(G,t,(.075,.026,L*.92),(0,y,L*.50),bevel=.008,**MM)
            k.box(K,t,(.060,.090,L*.70),(0,0,L*.50),bevel=.006,**MM)
            k.piston(t,t,(-.062,.0,L*.10),(-.050,.0,L*.90),.020,mirror=True)
            k.centre=Vector((0,0,L*.5)); th=wrap([(0,L*.06,.086,.090),(.4,L*.34,.108,.108),(1,L*.86,.082,.088)],3,.0)
            S(A,t,th,[(U(18),U(162),.02,.62,None,.004,.16),(U(24),U(156),.65,.98,B,-.004,.18)],th=.026,back=True)
            S(Cc,t,th,[(U(60),U(120),.12,.46,None,.018,.18)],th=.012); k.bolts('steel_worn',t,[Vector(th(U(x),.55))+Vector((.010,0,0)) for x in(45,135)],.0105,(1,0,0),**M)
            k.cables(t,[(-.01,.075,L*.05),(.02,.090,L*.40),(-.01,.075,L*.95)],2,.009,.010,seed=7,**M)
        pin(K,s,n,.088,.130,.010,20); pin(G,s,n,.064,.170,.008,16); pin('steel_worn',s,n,.030,.195,.005,10)
        with k.along(n,a,o):
            # knee: armoured cap running up into a spike
            k.prism(A,s,[(.060,.150),(.100,.085),(.112,.010),(.105,-.075),(.150,-.205),(.070,-.120),(.030,-.095),(.045,.0)],.120,axis='Y',bevel=.010,mirror=True); k.prism(B,s,[(.072,.130),(.112,.070),(.124,.0),(.112,-.070),(.098,-.060),(.100,.0),(.090,.070)],.056,axis='Y',bevel=.007,mirror=True)
            k.prism('steel_worn',s,[(.100,-.110),(.135,-.165),(.172,-.262),(.118,-.200),(.082,-.130)],.040,axis='Y',bevel=.007,mirror=True)
            # shin: bulky upper armour, bare strut with twin pistons, plated ankle
            k.lathe(G,s,[(.052,.03),(.056,N*.40),(.040,N*.46),(.034,N*.78),(.046,N*.82),(.046,N*.96)],verts=12,**MM)
            k.centre=Vector((0,0,N*.25)); sh=wrap([(0,N*.06,.098,.094),(.32,N*.17,.112,.104),(1,N*.50,.062,.064)],3,0)
            S(A,s,sh,[(U(24),U(156),.02,.70,None,.002,.13),(U(38),U(142),.72,.99,B,-.004,.20)],th=.028,back=True); S(B,s,sh,[(U(-64),U(14),.10,.82,None,-.004,.16),(U(166),U(244),.10,.82,None,-.004,.16)],th=.026,back=True)
            S(Cc,s,sh,[(U(62),U(118),.20,.52,None,.017,.16)],th=.012); S('tier',s,sh,[(U(82),U(98),.76,.92,None,.010,.06)],th=.008,gap=0); k.bolts('steel_worn',s,[Vector(sh(U(x),v))+Vector((.006,0,0)) for x,v in((44,.10),(136,.10),(50,.62),(130,.62))],.0105,(1,0,0),**M)
            for y in(-.050,.050): k.piston(s,s,(-.030,y,N*.42),(-.022,y*.86,N*.84),.0155,mirror=True)
            k.hose(s,[(-.070,0,N*.10),(-.088,.0,N*.26),(-.062,.0,N*.46),(-.034,.0,N*.62)],.013,**M)
            k.centre=Vector((0,0,N*.8)); an=wrap([(0,N*.70,.054,.054),(.5,N*.79,.066,.064),(1,N*.90,.056,.056)],3); S(A,s,an,[(U(26),U(154),0,1,None,.0,.18)],th=.022,back=True); S(B,s,an,[(U(-80),U(16),.1,.9,None,-.004,.2),(U(164),U(260),.1,.9,None,-.004,.2)],th=.020,back=True)
        # foot: ankle ball, pad, three hooked toes and a heel spur
        k.sphere(K,ft,.056,a,seg=14,**MM); k.lathe(G,ft,[(0,.018),(.088,.018),(.098,.030),(.092,.062),(.064,.100),(.040,.128),(0,.128)],(a.x,a.y,0),verts=16,**MM)
        bdeg=degrees(atan2(a.y,a.x))
        for d in(-52,0,52,180):
            with k.group(loc=(a.x,a.y,0),rot=(0,0,bdeg+d)):
                e=1 if d!=180 else .72
                k.prism(K,ft,[(.050*e,.018),(.135*e,.010),(.150*e,.050),(.105*e,.088),(.050*e,.090)],.062,axis='Y',bevel=.006,mirror=True); k.prism('steel_worn',ft,[(.125*e,.0),(.232*e,.0),(.205*e,.034),(.150*e,.062),(.118*e,.050)],.044,axis='Y',bevel=.006,mirror=True)
                if d!=180: k.prism(A if d==0 else B,ft,[(.052,.088),(.112,.090),(.162,.062),(.170,.046),(.182,.056),(.120,.112),(.052,.112)],.072,axis='Y',bevel=.006,mirror=True)
    return k.build()
