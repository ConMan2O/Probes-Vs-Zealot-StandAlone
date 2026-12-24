"""Miner / MinerElite: brutal road header. Slab armour bolted over a dark tub, cleated steel drums, boom with a picked cutter head."""
from worker_kit import *
import unit
RC=.112
grim.PAINT.update({'rig':('4a4b48',.60,'34302a',1.0,1.,1.),'rig_dark':('2b3238',.60,'1c1e20',1.0,1.,1.),'tier':('114650',.52,'14211f',.10,.7,.5)})
grim.METAL.update({'cleat':('4a4f54',.40,'a9b0b5',.9)})
def cutter(k,x,L,s,M,paint='rig',N=7):
    A,D='Arm'+L,'Drill'+L
    with k.group(loc=(x,0,0)):
        # boom: two cheek plates round a gearbox, a jack underneath, hoses over the top
        for q in(-1,1): k.prism('gunmetal',A,[(-.445,.150),(-.445,.220),(-.400,.245*s+.02),(-.290,.225),(-.270,.170),(-.330,.135)],.020,(q*.058*s,0,0),axis='X',bevel=.005,**M)
        k.box('black_steel',A,(.095*s,.150,.075*s),(0,-.350,.185),bevel=.012,**M)
        k.surface(paint,A,quad((-.046*s,-.420,.236),(.046*s,-.420,.236),(.058*s,-.300,.252),(-.058*s,-.300,.252),.004),[(0,1,0,1,None,0,.16)],th=.014,gap=0,res=.06,**M)
        k.cyl('steel_worn',A,.020,.150*s,(0,-.312,.185),axis='X',bevel=.004,verts=9,**M)
        k.cyl('gunmetal',A,.082*s,.040,(0,-.432,.185),axis='Y',bevel=.008,verts=16,**M); k.ring('steel_worn',A,.070*s,.052*s,.014,(0,-.456,.185),axis='Y',bevel=.003,verts=16,**M)
        with k.low():
            for i in range(6): a=pi/3*i+.3; k.cyl('black_steel',A,.0085,.012,(.071*s*cos(a),-.410,.185+.071*s*sin(a)),axis='Y',bevel=0,verts=6,**M)
        k.piston(A,A,(.0,-.290,.118),(.0,-.418,.122),.013,mirror=bool(M))
        # cutter head: stepped steel drum, picks on three helices
        k.lathe('gunmetal',D,[(0,0),(.066*s,0),(.090*s,.018),(.090*s,.042),(.078*s,.050),(.078*s,.078),(.058*s,.090),(.056*s,.114),(.034*s,.126),(.030*s,.146),(0,.152)],(0,-.462,.185),(180,0,0),verts=12,axis='Y',**M)
        for h in range(3):
            for j in range(N):
                u=j/(N-1); d=.010+.128*u; r=(.090 if d<.046 else .078 if d<.082 else .058 if d<.118 else .031)*s+.002; a=2*pi*(h/3+u*.72); n=(cos(a),-.25-.9*u*u,sin(a)); t=(-sin(a),0,cos(a)); k.pick(D,(r*cos(a),-.462-d,.185+r*sin(a)),n,.0135*s*(1-.30*u),.029*s,t,mirror=bool(M))
def geo(el=False):
    k=Kit("MinerElite" if el else "Miner",seed=11 if el else 5,groove=.004,scale=.62,wear=.55); M=dict(mirror=True); k.centre=Vector((0,0,.15)); k.lo=True
    P0,P1='rig','rig_dark'
    if el: P0,P1='slate','slate_dark'
    # ---- drums: steel rollers with chevron cleats, dished hub
    for b,y in(('RollF_L',-.262),('RollB_L',.262)):
        with k.group(loc=(.385,y,RC)):
            k.lathe('black_steel',b,[(.040,-.070),(.086,-.070),(.094,-.062),(.094,.062),(.086,.070),(.062,.070),(.054,.056),(.030,.056),(.026,.074),(0,.076)],verts=14,axis='X',**M)
            with k.low():
                for i in range(10):
                    with k.group(rot=(36*i,0,0)):
                        for x,r in((-.032,20),(.032,-20)): k.box('cleat',b,(.070,.019,.026),(x,0,.098),(0,0,r),0,taper=(1,.55),**M)
                for i in range(5): a=2*pi*i/5; k.cyl('steel_worn',b,.0075,.012,(.062,.043*cos(a),.043*sin(a)),axis='X',bevel=0,verts=6,**M)
    # ---- track frames and mudguards
    k.box('gunmetal','Skid_L',(.080,.300,.070),(.372,0,.118),bevel=.010,**M)
    k.surface(P1,'Skid_L',quad((.418,-.128,.080),(.418,.128,.080),(.418,.150,.205),(.418,-.150,.205),.006),[(0,.60,.0,1,None,0,.14),(.62,1,.0,1,None,.002,.14)],th=.014,gap=.006,res=.07,**M)
    k.cyl('gunmetal','Skid_L',.030,.020,(.424,-.052,.135),axis='X',bevel=.004,verts=9,**M); k.cyl('steel_worn','Skid_L',.014,.016,(.436,-.052,.135),axis='X',bevel=.003,verts=8,**M)
    k.bolts('steel_worn','Skid_L',[(.427,.055,.170),(.427,.115,.170),(.427,.055,.105)],.0062,(1,0,0),**M)
    with k.core(.385,0,.10):
        F=[((-.392,.168),(-.300,.252)),((-.294,.256),(-.030,.268)),((-.022,.268),(.250,.262)),((.256,.260),(.372,.196))]
        for i,((y0,z0),(y1,z1)) in enumerate(F):
            xi,xo=.292,.470 if i in(1,2) else .456; k.surface(P0 if i in(1,2) else P1,'Skid_L',quad((xi,y0,z0),(xo,y0,z0-.006),(xo,y1,z1-.006),(xi,y1,z1),.004),[(0,1,0,1,None,0,.10)],th=.015,gap=.004,res=.07,**M)
        k.surface('tier','Skid_L',quad((.428,-.180,.262),(.448,-.180,.262),(.448,-.060,.267),(.428,-.060,.267)),[(0,1,0,1,None,.0035,.06)],th=.004,gap=0,res=.2,**M)
    k.box(P1,'Skid_L',(.092,.105,.034),(.372,.105,.282),bevel=.007,**M)                                                      # stowage bin
    with k.low():
        for y in(.075,.135): k.box('black_steel','Skid_L',(.012,.012,.030),(.420,y,.284),bevel=.002,**M)
        k.tube('steel_worn','Skid_L',[(.330,-.215,.262),(.332,-.205,.290),(.332,-.095,.294),(.330,-.085,.265)],.0055,6,**M)     # grab rail
    k.bolts('steel_worn','Skid_L',[(.310,-.270,.262),(.310,-.045,.272),(.310,.225,.268)],.0062,(0,0,1),**M)
    # ---- tub, belly and gathering apron
    k.prism('black_steel','Body',[(-.18,-.33),(.18,-.33),(.29,-.21),(.29,.30),(.22,.370),(-.22,.370),(-.29,.30),(-.29,-.21)],.150,(0,0,.165),axis='Z',bevel=.012)
    k.surface('cleat','Body',quad((-.285,-.470,.052),(.285,-.470,.052),(.235,-.335,.120),(-.235,-.335,.120),.0),[(0,.330,0,1,None,0,.08),(.335,.665,0,1,None,.001,.08),(.67,1,0,1,None,0,.08)],th=.016,gap=.004,res=.10)
    with k.low():
        for i in range(8): x=-.245+.07*i; k.prism('steel_worn','Body',[(-.500,.050),(-.455,.044),(-.455,.074)],.026,(x,0,0),axis='X',bevel=.003)
        for x in(.160,.245): k.box('gunmetal','Body',(.018,.130,.050),(x,-.375,.105),(26,0,0),.004,**M)
    # ---- superstructure: dark core, slabs on top
    k.prism('gunmetal','Body',[(-.100,-.300),(.100,-.300),(.120,-.215),(.205,-.180),(.232,.140),(-.232,.140),(-.205,-.180),(-.120,-.215)],.095,(0,0,.262),axis='Z',bevel=.010,scale2=(.93,.93))
    S=lambda role,q,c=((0,1,0,1),),th=.018,lift=0,cut=.14,m=True: k.surface(role,'Body',q,[(*a[:4],None,lift+(a[4] if len(a)>4 else 0),cut) for a in c],th=th,gap=.006,res=.07,mirror=m)
    S(P0,quad((.090,-.335,.232),(.185,-.318,.226),(.216,-.195,.322),(.095,-.205,.326),.004),lift=.007)                                       # brow slopes
    for g in(1,-1):                                                                                  # deck plates, built per side: they carry different fittings, so their baked shadows differ
        O=lambda *q: quad(*[(g*p[0],*p[1:]) for p in(q if g>0 else (q[1],q[0],q[3],q[2]))],.005)
        S(P0,O((.026,-.176,.334),(.222,-.172,.328),(.236,-.010,.342),(.026,-.010,.350)),m=False); S(P0,O((.026,.000,.350),(.236,.000,.342),(.232,.140,.322),(.050,.140,.330)),m=False)
    S(P1,quad((.196,-.310,.216),(.262,-.165,.236),(.236,-.172,.318),(.222,-.200,.316),.0))
    S(P1,quad((.268,-.155,.226),(.274,.135,.226),(.246,.135,.314),(.244,-.155,.322),.004),((0,.56,0,1),(.57,1,0,1,.002)))
    k.surface(P1,'Body',quad((.060,-.140,.340),(.160,-.140,.336),(.160,-.050,.344),(.060,-.050,.348)),[(0,1,0,1,None,.007,.16)],th=.008,gap=0,res=.1)          # hatch, one side only
    k.cyl('steel_worn','Body',.0085,.020,(.150,-.095,.352),bevel=.002,verts=8)
    k.vent('Body',(.110,.080,.014),(-.130,.068,.352),(-90,0,0),5); k.bolts('steel_worn','Body',[(.045,-.155,.346),(.205,-.155,.341),(.210,.115,.336),(.070,.118,.338)],.0065,(0,0,1),**M)
    k.box('char','Body',(.046,.310,.020),(0,-.010,.326),bevel=.003)
    with k.low():
        for i in range(6): k.box('gunmetal','Body',(.044,.012,.016),(0,-.145+.052*i,.340),(18,0,0),.003)
    k.hose('Body',[(.012,-.165,.342),(.018,-.06,.352),(.010,.05,.352),(.020,.135,.334)],.0075)
    # ---- sensor: a hooded slot, one good lens and a small spare
    k.surface(P0,'Body',quad((-.100,-.350,.250),(.100,-.350,.250),(.086,-.306,.305),(-.086,-.306,.305),.003),[(0,.64,0,1,None,.004,.16),(.66,1,0,1,None,.002,.20)],th=.014,gap=.004,res=.07)      # nose guard: closes the dark gap under the lens
    k.box('black_steel','Body',(.176,.075,.066),(0,-.232,.312),(-8,0,0),.009); k.surface(P0,'Body',quad((-.098,-.292,.342),(.098,-.292,.342),(.088,-.185,.366),(-.088,-.185,.366),.006),[(0,1,0,1,None,0,.20)],th=.018,gap=0,res=.06)
    k.eye('Core',.0205,(.034,-.272,.314),(-8,0,0)) if not el else [k.eye('Core',q,(x,-.272,.314),(-8,0,0)) for x,q in((.030,.0205),(.072,.0125))]
    if not el: k.cyl('gunmetal','Core',.013,.020,(-.026,-.272,.316),axis='Y',bevel=.003,verts=10)
    with k.low(): k.box('lamp_amber','Body',(.020,.010,.010),(-.068,-.270,.312),bevel=.002)
    # ---- hopper
    for y,z,h in((.262,.232,.105),): k.surface(P1,'Body',quad((.232,.160,.170),(.232,.372,.170),(.252,.380,.292),(.252,.160,.292),.0),[(0,.48,0,1,None,0,.08),(.50,1,0,1,None,0,.08)],th=.018,gap=.005,res=.08,**M)
    k.surface(P0,'Body',quad((-.215,.372,.150),(.215,.372,.150),(.232,.396,.276),(-.232,.396,.276),.0),[(0,.62,0,1,None,0,.08),(.63,1,0,1,None,.002,.10)],th=.018,gap=.005,res=.08)
    with k.low():
        for y in(.180,.270,.360): k.box('gunmetal','Body',(.020,.020,.120),(.256,y,.232),(0,10,0),.004,**M)
        k.box('gunmetal','Body',(.022,.235,.018),(.253,.268,.296),bevel=.004,**M); k.box('gunmetal','Body',(.480,.022,.018),(0,.394,.282),bevel=.004)
        k.box('char','Body',(.44,.22,.02),(0,.262,.240),bevel=0)
        for x in(.075,): k.ring('steel_worn','Body',.017,.009,.010,(x,.402,.180),axis='X',bevel=.002,verts=10,**M)
    k.bolts('steel_worn','Body',[(x,.396,.225) for x in(-.150,.150)],.0070,(0,1,.1))
    ore=((-.02,.255,8,4,.170,.044),(.095,.240,16,24,.125,.036),(-.115,.262,-4,-26,.135,.038),(.055,.325,-24,14,.105,.031),(-.070,.325,-26,-12,.100,.030),(.165,.300,-8,36,.090,.028),(-.170,.215,14,-30,.085,.026))
    for i,(x,y,a,b,h,r) in enumerate(ore):
        with k.low(): k.lathe('ore','Cargo',[(0,-.02),(r*.8,0),(r,h*.35),(r*.70,h*.75),(0,h)],(x,y,.236),(a,b,23*i),verts=6)
    with k.low():
        for i in range(7): k.box('burnt','Cargo',(.060,.052,.045),(-.175+.058*i,.215+.035*(i*5%4),.246),(20*i,33*i,47*i),0,taper=(.5,.7))   # broken rock between the crystals
    # ---- exhaust, and what the plain one carries: a spare pick rack; no two sides alike
    def stack(x,m):
        k.tube('burnt','Body',[(x,.120,.300),(x,.150,.352),(x,.205,.392)],.0165,10,mirror=m); k.ring('black_steel','Body',.0215,.0150,.026,(x,.196,.386),(-52,0,0),bevel=.003,verts=12,mirror=m); k.box('gunmetal','Body',(.058,.060,.030),(x,.110,.334),bevel=.007,mirror=m)
    stack(-.205,False) if not el else stack(.205,True)
    if not el:
        k.tube('black_steel','Body',[(.225,.135,.330),(.232,.150,.440),(.236,.185,.540)],lambda t:.0045*(1-t*.6),6)
        with k.low():
            for i in range(3): k.lathe('steel_worn','Skid_R',[(0,0),(.010,.006),(.010,.030),(.004,.052),(0,.056)],(-.350-.028*i,.080,.300),(-90,0,0),verts=7)
        cutter(k,0,'',1.12,{})
    else:
        cutter(k,.120,'_L',.88,M,'slate',6)
        # heavier: second skin on the deck, brass chevron, armoured shoulders over the front drums
        S('slate_dark',quad((.120,-.150,.345),(.214,-.148,.340),(.222,-.020,.352),(.120,-.020,.357),.002),th=.012,lift=.006); S('slate_dark',quad((.120,.012,.357),(.222,.012,.351),(.216,.112,.336),(.120,.112,.342),.002),th=.012,lift=.006,m=False)
        k.surface('brass','Body',quad((.040,-.120,.349),(.098,-.090,.347),(.098,-.060,.350),(.040,-.090,.353)),[(0,1,0,1,None,.007,.08)],th=.007,gap=0,res=.1); k.surface('brass','Body',quad((.040,-.072,.352),(.098,-.042,.350),(.098,-.026,.351),(.040,-.056,.354)),[(0,1,0,1,None,.007,.08)],th=.007,gap=0,res=.1)
        with k.core(.385,-.1,.1):
            k.surface('slate','Skid_L',quad((.300,-.340,.250),(.492,-.335,.226),(.486,-.170,.290),(.310,-.170,.318),.012),[(0,.52,0,1,None,0,.16),(.54,1,0,1,None,.003,.16)],th=.022,gap=.006,res=.05,**M); k.surface('slate_dark','Skid_L',quad((.486,-.300,.150),(.486,-.170,.150),(.492,-.165,.268),(.494,-.320,.222),.004),[(0,1,0,1,None,0,.16)],th=.016,gap=0,res=.06,**M)
        k.box('gunmetal','Skid_L',(.12,.09,.04),(.385,-.215,.250),(18,0,0),.008,**M); k.bolts('brass','Skid_L',[(.340,-.312,.264),(.462,-.312,.242)],.0062,(.1,-.35,1),**M)
        p=[(0,-.075),(.024,-.075)]
        for y in(-.055,-.012,.031): p+=[(.026,y),(.034,y+.004),(.034,y+.018),(.026,y+.022)]
        k.lathe('gunmetal','Body',p+[(.024,.075),(0,.075)],(.045,.150,.350),verts=12,axis='Y',**M); k.lathe('brass','Body',[(.0345,-.005),(.0355,-.003),(.0355,.003),(.0345,.005)],(.045,.149,.350),verts=12,axis='Y',**M)
    return k.build()
