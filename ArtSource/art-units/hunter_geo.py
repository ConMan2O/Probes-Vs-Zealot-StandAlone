"""The Zealot as a hunting machine: dried-blood armour in overlapping plates on a bare black frame, slit visor, molten blades."""
import grim, ac
from math import *
from mathutils import Vector
HIP,KNEE,ANK=(.165,.0,.97),(.235,-.075,.555),(.270,.055,.15)
SHO,ELB,WRI=(.395,.02,1.565),(.575,.075,1.215),(.625,-.085,.925)
BL=.86
V,X,C,D,S,G='blood','blood_dark','char','gunmetal','steel_worn','brass'
def _molten(N,c):      # black crust over hot metal; cracks and the cutting edge glow
    n=N.noise(c['co'],9,6,.7); crack=N.ramp(N.m('ABSOLUTE',N.m('SUBTRACT',N.noise(c['co'],5,5,.6),.5)),.11,.01); edge=N.m('SUBTRACT',1.,N.ao(.020,True)); hot=N.m('MAXIMUM',N.m('MULTIPLY',crack,.85),N.ramp(N.m('ADD',edge,N.m('MULTIPLY',N.m('SUBTRACT',n,.5),.30)),.02,.30))
    col=N.mix(hot,(.30,.018,.0),(1.,.30,.045)); return dict(color=N.mix(hot,(.012,.010,.010),(.25,.05,.01)),metal=.4,rough=.55,emis=N.vm('SCALE',col,scale=N.m('ADD',.10,N.m('MULTIPLY',hot,.95))),height=N.m('MULTIPLY',hot,-.5))
ac.CUSTOM['molten']=_molten
def rows(R,p=2.5):
    """profile rows (z, rx, ry[, yoff[, xoff]]) -> surface fn(u = angle/360 from -180, v = 0..1 along the rows)"""
    K=[tuple(r)+(0,)*(5-len(r)) for r in R]; n=len(K)-1
    def f(u,v):
        t=min(max(v,0),1)*n; i=min(int(t),n-1); t-=i; a,b,c,d=K[max(i-1,0)],K[i],K[i+1],K[min(i+2,n)]
        z,rx,ry,yo,xo=[.5*(2*q+(r-p0)*t+(2*p0-5*q+4*r-s)*t*t+(3*q-p0-3*r+s)*t**3) for p0,q,r,s in zip(a,b,c,d)]
        an=radians(-180+360*u); s_,c_=sin(an),cos(an); k=(abs(s_)**p+abs(c_)**p)**(-1/p); return (xo+max(rx,.004)*s_*k,yo-max(ry,.004)*c_*k,z)
    f.mid=Vector((0,0,(K[0][0]+K[-1][0])/2)); return f
def geo():
    k=grim.Kit("Hunter",seed=21,groove=.006,scale=1.0,wear=.7); M=dict(mirror=True); N=dict(detail=False); MN=dict(mirror=True,detail=False)
    def plates(role,bone,fn,cells,th=.022,gap=.010,**kw):      # cells in degrees: (a0,a1,v0,v1[,role[,lift[,cut]]]); 0 = front, 90 = outside
        k.centre=fn.mid; k.surface(role,bone,fn,[((c[0]+180)/360,(c[1]+180)/360,*c[2:]) for c in cells],th=th,gap=gap,res=kw.pop('res',.042),**kw)
    def tube(role,bone,R,p=2.5,**kw): k.shell(role,bone,[(z,rx,ry,-180,180,(q+(0,0))[0],(q+(0,0))[1]) for z,rx,ry,*q in [(*r[:3],*r[3:]) for r in R] for q in [tuple(q)]],.02,14,power=p,**kw)
    # ---------------- waist: bare spine, hydraulics, hoses
    for i in range(5): z=1.075+.042*i; k.cyl(D if i%2 else 'black_steel','Spine',.098-.006*abs(i-2),.034,(0,.02,z),bevel=.008,verts=20)
    k.piston('Hips','Chest',(.105,-.060,1.060),(.135,-.090,1.275),.019,**M); k.piston('Hips','Chest',(.120,.075,1.060),(.150,.085,1.280),.019,**M)
    k.cables('Spine',[(.045,-.085,1.05),(.060,-.125,1.15),(.055,-.115,1.27)],4,.010,.014,seed=1,**M); k.hose('Spine',[(.080,.10,1.06),(.120,.165,1.16),(.090,.16,1.28)],.015,**M)
    # ---------------- pelvis and hanging plates
    tube('black_steel','Hips',[(.86,.075,.085),(.93,.145,.110),(1.02,.165,.120),(1.07,.120,.095)]); k.cyl(D,'Hips',.092,.115,(.170,0,.97),axis='X',bevel=.014,verts=22,**M); k.ring(S,'Hips',.080,.050,.018,(.232,0,.97),axis='X',bevel=.004,verts=24,**MN)
    pel=rows([(.84,.080,.100),(.93,.165,.140),(1.03,.190,.150),(1.09,.165,.135)]); plates(V,'Hips',pel,[(-24,24,.30,.98,None,.012,.20),(28,72,.52,.98,X,.004,.16),(108,152,.45,.98,X,.004,.16)],**M) if False else None
    plates(V,'Hips',pel,[(-26,26,.28,.98,None,.014,.22)]); plates(X,'Hips',pel,[(30,74,.50,.98,None,.006,.16),(106,150,.45,.98,None,.006,.16)],**M); k.louvre('Hips',(.10,.075,.03),(0,-.168,1.015),(6,0,0),4)
    def drape(w0,w1,h,b,tip):     # hanging plate: u across, v downwards, belly outwards (-Y)
        return lambda u,v:((u-.5)*(w0+(w1-w0)*v),-b*sin(pi*(.12+.72*v))-.018*(1-(2*u-1)**2),-h*v-tip*v*(1-abs(2*u-1)))
    for bone,loc,rot,h in(('TassetF',(0,-.165,.955),(-4,0,0),.235),('TassetB',(0,.150,.975),(5,0,180),.30)):
        with k.group(loc=loc,rot=rot):
            k.centre=Vector((0,.3,-h/2)); f=drape(.155,.095,h,.030,.075); k.surface(C,bone,f,[(.0,1,.0,1,None,0,.16)],th=.018,res=.04); k.surface(V,bone,f,[(.10,.90,.05,.52,None,.014,.14),(.16,.84,.55,.90,X,.010,.18)],th=.014,gap=.008,res=.04); k.bolts(S,bone,[(x*.050,-.045,-.030) for x in(-1,1)],.0085,(0,-1,0))
    with k.group(loc=(.250,.01,1.045),rot=(0,-13,90)):
        k.centre=Vector((0,.3,-.1)); f=drape(.235,.120,.255,.030,.050); k.surface(C,'Tasset_L',f,[(0,1,0,1,None,0,.18)],th=.02,res=.04,**M); k.surface(V,'Tasset_L',f,[(.07,.93,.05,.44,None,.016,.14),(.12,.88,.47,.86,X,.011,.18)],th=.016,gap=.008,res=.04,**M); k.bolts(S,'Tasset_L',[(-.075,-.050,-.035),(.075,-.050,-.035)],.009,(0,-1,0),**M)
    # ---------------- ribcage
    tube('black_steel','Chest',[(1.225,.140,.125),(1.34,.235,.180),(1.46,.300,.225),(1.56,.290,.210),(1.65,.190,.150)],2.6)
    rib=rows([(1.205,.165,.150),(1.32,.268,.215),(1.45,.338,.262),(1.565,.335,.248),(1.680,.225,.180)],2.6)
    plates(V,'Chest',rib,[(14,46,.52,.97,None,.022,.16),(49,84,.52,.95,None,.014,.16),(14,58,.335,.50,X,.014,.16),(62,100,.34,.50,X,.008,.14),(16,52,.17,.315,C,.006,.16),(100,150,.52,.95,X,.008,.12),(106,150,.18,.49,C,.004,.14)],**M)
    plates(X,'Chest',rib,[(20,40,.60,.72,None,.030,.14),(54,78,.60,.80,V,.020,.12)],th=.034,gap=.0,**MN)
    for i in range(3): plates('black_steel','Chest',rib,[(66,96,.375+.034*i,.392+.034*i,None,.016,.2)],th=.008,gap=0,**MN)
    k.bolts(S,'Chest',[(.105,-.262,1.63),(.250,-.215,1.62),(.110,-.300,1.47)],.0085,(0,-1,.25),**M)
    # sunken furnace behind bars
    k.box(D,'Chest',(.125,.12,.270),(0,-.212,1.465),(-3,0,0),.016); k.box(C,'Chest',(.086,.03,.215),(0,-.268,1.468),(-3,0,0),.008,**N); k.box('ember_line','Core',(.046,.014,.160),(0,-.280,1.470),(-3,0,0),.005,**N)
    for i in range(6): k.box('black_steel','Chest',(.094,.022,.014),(0,-.292,1.392+.031*i),(-28,0,0),.003,**N)
    for s in(-1,1): k.box(S,'Chest',(.014,.040,.215),(s*.056,-.282,1.468),(-3,s*2,0),.004)
    # collar and throat
    tube('black_steel','Chest',[(1.60,.150,.130,.01),(1.67,.125,.115),(1.71,.105,.100,-.005)]); col=rows([(1.62,.235,.195),(1.72,.215,.190),(1.84,.200,.195)]); plates(X,'Chest',col,[(52,104,.05,.62,None,0,.2),(108,160,.05,.98,None,0,.24)],**M); k.cables('Chest',[(.06,-.12,1.64),(.10,-.155,1.60),(.15,-.16,1.61)],3,.010,.012,seed=4,**M)
    # ---------------- back: furnace pack, stacks, spine blades
    k.box(D,'Chest',(.300,.150,.330),(0,.225,1.455),(-6,0,0),.022,taper=(.82,.8)); k.box(C,'Chest',(.115,.05,.29),(0,.305,1.455),(-6,0,0),.012); k.louvre('Chest',(.078,.225,.034),(0,.335,1.455),(6,0,180),8,glow='ember_line')
    k.centre=Vector((0,.1,1.45)); pk=lambda u,v:(.070+.105*u,.318-.055*u**2-.020*abs(v-.5),1.30+.32*v); k.surface(V,'Chest',pk,[(.02,.98,.52,.98,None,0,.2),(.02,.98,.02,.48,X,0,.2)],th=.022,**M)
    for x,y,z,h in((.150,.262,1.62,.20),(.205,.235,1.58,.15)):
        with k.group(loc=(x,y,z),rot=(-24,16,0)): k.lathe('burnt','Chest',[(.034,-.08),(.036,h*.55),(.044,h*.60),(.046,h),(.036,h),(.030,h*.5)],verts=18,**M); k.ring(D,'Chest',.046,.034,.016,(0,0,h*.25),bevel=.003,**MN)
    k.hose('Chest',[(.105,.250,1.320),(.215,.265,1.285),(.262,.175,1.350),(.235,.100,1.415)],.019,**M); k.hose('Chest',[(.090,.265,1.330),(.190,.300,1.265),(.255,.215,1.300),(.225,.110,1.350)],.014,**M)
    for bone,(px,pz,ry,sc) in {'Fin_L':(.115,1.62,17,1.0),'Fin2_L':(.17,1.50,43,.80)}.items():
        with k.group(loc=(px,.27,pz),rot=(-30,ry,0),scale=sc):
            k.prism(C,bone,[(-.040,-.05),(.040,-.05),(.060,.14),(.030,.42),(-.030,.60),(-.024,.36),(-.044,.12)],.026,bevel=.006,**M); k.prism(X,bone,[(-.026,.0),(.030,.0),(.042,.14),(.018,.36),(-.012,.46),(-.012,.30),(-.028,.10)],.044,bevel=.007,**M)
            k.prism(V,bone,[(-.018,.04),(.022,.04),(.032,.14),(.014,.27),(-.006,.30),(-.018,.12)],.056,bevel=.005,**M); k.cyl('black_steel',bone,.036,.088,(0,0,-.03),axis='X',bevel=.007,verts=18,**M); k.bolts(S,bone,[(0,-.030,.075)],.010,(0,-1,0),**M)
    # ---------------- head: narrow helm, heavy brow, two slits
    k.cyl('black_steel','Neck',.058,.15,(0,-.01,1.72),(14,0,0),0,verts=18,detail=False)
    for i in range(3): k.ring(D,'Neck',.068,.050,.016,(0,-.004-.008*i,1.695+.032*i),(14,0,0),.004,**N)
    k.cables('Neck',[(.045,.06,1.66),(.062,.075,1.73),(.045,.045,1.79)],3,.009,.010,seed=8,**M)
    with k.group(loc=(0,-.075,1.80)):
        tube(C,'Head',[(-.085,.036,.055,-.030),(-.03,.066,.094,-.004),(.05,.080,.108),(.115,.066,.092,.012),(.158,.026,.046,.032)],2.4)
        hd=rows([(-.100,.042,.066,-.040),(-.045,.076,.108,-.006),(.030,.093,.126),(.100,.083,.114,.010),(.155,.048,.074,.030),(.180,.012,.030,.042)],2.4)
        plates(V,'Head',hd,[(3,58,.520,.90,None,.012,.18),(62,120,.44,.86,None,.006,.18),(124,177,.36,.84,X,.004,.16)],th=.016,gap=.006,res=.03,**M)           # brow, temple, nape
        plates(X,'Head',hd,[(30,78,.09,.375,None,.006,.24),(82,130,.12,.40,C,.002,.2)],th=.014,gap=.006,res=.03,**M); plates(C,'Head',hd,[(-24,24,.06,.36,None,.010,.22)],th=.014,res=.03)
        k.louvre('Head',(.034,.050,.016),(0,-.124,-.045),(-14,0,0),4)
        with k.group(loc=(.047,-.112,.022),rot=(0,-20,24)): k.box('black_steel','Head',(.092,.030,.034),bevel=.005,**MN); k.box('ember_line','Head',(.074,.014,.0095),(0,-.014,0),bevel=.002,**MN)
        k.prism(X,'Head',[(-.140,.050),(-.150,.078),(-.085,.165),(.040,.215),(.150,.200),(.090,.150),(-.030,.150),(-.100,.095)],.026,axis='X',bevel=.006); k.box(S,'Head',(.010,.012,.050),(0,-.146,.062),(-16,0,0),.003,**N)
        with k.group(loc=(.080,.010,.080),rot=(-40,16,0)): k.prism(C,'Head',[(-.024,-.02),(.022,-.02),(.018,.12),(-.004,.33),(-.014,.14)],.022,bevel=.005,**M); k.prism(X,'Head',[(-.014,.0),(.014,.0),(.012,.11),(-.002,.21),(-.008,.12)],.034,bevel=.005,**M); k.cyl('black_steel','Head',.024,.046,(0,0,-.015),axis='X',bevel=.004,verts=16,**M)
        k.tube('black_steel','Head',[(-.088,.045,.085),(-.100,.075,.200),(-.108,.120,.360)],lambda t:.0060*(1-t*.6))
    # ---------------- shoulders: big lames stepping outwards
    k.sphere(D,'Shoulder_L',.105,(.345,.02,1.56),seg=18,**M); k.cyl('black_steel','Shoulder_L',.070,.13,(.385,.02,1.565),axis='X',bevel=.012,verts=22,**M); k.piston('Chest','Shoulder_L',(.215,-.205,1.565),(.345,-.110,1.600),.015,**M)
    with k.group(loc=(.462,.02,1.600),rot=(0,12,0)):
        def dome(u,v):
            t=(u-.5)*2*radians(88); a=radians(-42+146*v); c=abs(cos(t))**.42; r=1-.10*max(0,v-.6); return (.232*sin(a)*c*r+.018*v,.248*sin(t),.205*cos(a)*c)
        k.centre=Vector((0,0,-.05)); P='Pauldron_L'
        k.sphere('black_steel',P,.175,(.0,0,.0),scale=(1.05,1.18,.95),seg=16,**M); k.cyl(D,P,.120,.10,(-.150,0,-.02),axis='X',bevel=.012,verts=24,**M); k.cables(P,[(-.12,-.155,.07),(.02,-.215,.02),(.12,-.150,-.10)],4,.012,.012,seed=14,**M)
        k.surface(C,P,dome,[(.02,.98,.0,.99,None,-.024,.10)],th=.016,res=.05,**M)
        k.surface(V,P,dome,[(.03,.97,.02,.400,None,.030,.10)],th=.026,res=.040,bevel=.009,**M); k.surface(X,P,dome,[(.05,.95,.385,.690,None,.016,.10)],th=.022,res=.040,**M); k.surface(V,P,dome,[(.08,.92,.675,.98,None,.002,.14)],th=.020,res=.040,**M)
        k.surface('bone_dark',P,dome,[(.13,.42,.14,.185,None,.0325,.06),(.13,.36,.225,.27,None,.0325,.06)],th=.036,gap=0,**MN)                    # old unit stripes
        k.surface(V,P,dome,[(.56,.86,.10,.34,None,.036,.12)],th=.034,gap=.004,**MN); k.surface(X,P,dome,[(.12,.44,.44,.64,None,.021,.12)],th=.036,gap=.004,**MN)
        for i in range(4): k.surface('black_steel',P,dome,[(.60+.055*i,.622+.055*i,.45,.62,None,.0205,.2)],th=.008,gap=0,**MN)
        
        for u,v,l in((.085,.33,.030),(.915,.33,.030),(.10,.62,.016),(.90,.62,.016)):
            q=Vector(dome(u,v)); n=(Vector(dome(u+.01,v))-q).cross(Vector(dome(u,v+.01))-q).normalized(); n=n if n.dot(q-k.centre)>0 else -n; k.bolts(S,P,[q+n*(l+.003)],.0115,n,**M)
        with k.group(loc=(.030,.030,.235),rot=(-16,24,0)): k.prism(C,P,[(-.055,-.05),(.050,-.05),(.046,.06),(.020,.25),(-.012,.10)],.070,bevel=.010,axis='Y',**M); k.prism(X,P,[(-.030,-.01),(.034,-.01),(.030,.06),(.014,.16),(-.008,.08)],.086,bevel=.008,axis='Y',**M)
        L='PauldronLow_L'; lo=rows([(-.33,.128,.135),(-.24,.176,.180),(-.14,.205,.205),(-.05,.200,.200)],2.7); plates(X,L,lo,[(18,90,.40,.98,None,.004,.14),(94,162,.40,.98,None,.004,.14),(34,146,.03,.38,C,0,.20)],th=.018,**M)
    # ---------------- arms
    with k.along(SHO,ELB):
        B='UpperArm_L'; k.cyl('black_steel',B,.048,.34,(0,0,.18),bevel=0,verts=18,**MN);
        for z in(.13,.19,.25): k.ring(D,B,.058,.044,.022,(0,0,z),bevel=.004,**MN)
        k.piston(B,B,(-.060,-.020,.08),(-.056,-.012,.31),.016,**M); k.cables(B,[(.0,.055,.06),(-.015,.085,.18),(.0,.060,.31)],3,.010,.012,seed=6,**M)
        up=rows([(.09,.082,.085),(.19,.100,.100),(.30,.082,.084)]); plates(V,B,up,[(26,150,.08,.92,None,.004,.20)],**M); plates(X,B,up,[(52,122,.22,.74,None,.012,.16)],th=.034,**MN)
    k.cyl('black_steel','Forearm_L',.066,.150,ELB,axis='X',bevel=.012,verts=24,**M); k.ring(S,'Forearm_L',.052,.030,.166,ELB,axis='X',bevel=.004,verts=24,**MN); k.bolts('black_steel','Forearm_L',[(ELB[0]+.084,ELB[1],ELB[2])],.022,(1,0,0),**M)
    with k.along(ELB,WRI):
        B='Forearm_L'; W='Blade_L'
        tube('black_steel',B,[(.03,.060,.066),(.13,.078,.084),(.26,.074,.080),(.335,.058,.062)])
        fo=rows([(.035,.092,.104),(.13,.128,.142),(.24,.120,.130),(.350,.084,.094)],2.7); plates(V,B,fo,[(20,86,.02,.70,None,.012,.16),(90,160,.02,.70,None,.012,.16)],**M); plates(X,B,fo,[(20,160,.74,.99,None,.006,.10),(-70,14,.12,.80,C,.0,.18),(-170,-76,.12,.80,C,.0,.18)],**M)
        plates(X,B,fo,[(34,74,.18,.52,None,.019,.14)],th=.034,**MN)
        for i in range(4): plates('black_steel',B,fo,[(102,148,.18+.09*i,.215+.09*i,None,.0165,.2)],th=.008,gap=0,**MN)
        k.hose(B,[(-.02,.070,.03),(-.045,.115,.15),(-.02,.085,.31)],.013,**M); k.prism(C,B,[(-.045,-.02),(.050,-.02),(.024,-.17),(-.012,-.25),(-.026,-.13)],.034,(.098,.03,0),bevel=.008,axis='X',**M)      # elbow spur
        # blade: fuller, molten edge, clamp
        k.box(D,B,(.070,.125,.165),(.115,0,.365),bevel=.012,**M); k.box('black_steel',B,(.086,.145,.030),(.115,0,.425),bevel=.006,**MN); k.box(S,B,(.094,.050,.050),(.115,-.030,.385),bevel=.006,**M); k.bolts('black_steel',B,[(.153,.040,.335),(.153,.040,.385)],.010,(1,0,0),**M)
        z0=.43; b0=.115
        k.prism('black_steel',W,[(-.050,z0),(.036,z0),(.056,z0+.16),(.040,z0+.42),(-.034,z0+BL-.12),(-.046,z0+.40)],.028,(b0,0,0),axis='X',bevel=.007,**M)
        k.prism('molten',W,[(.030,z0+.015),(.066,z0+.03),(.108,z0+.17),(.084,z0+.45),(-.055,z0+BL),(-.044,z0+BL-.14),(.034,z0+.42),(.050,z0+.17)],.015,(b0,0,0),axis='X',bevel=.0055,**MN)
        k.prism('molten',W,[(-.026,z0+.05),(-.012,z0+.05),(.008,z0+.20),(.0,z0+.40),(-.026,z0+.56),(-.024,z0+.38)],.0325,(b0,0,0),axis='X',bevel=.002,**MN)
    with k.along(WRI,(WRI[0]+.005,WRI[1]-.10,WRI[2]-.13)):
        k.cyl('black_steel','Hand_L',.040,.05,(0,0,.005),bevel=.006,verts=18,**M); k.box(D,'Hand_L',(.068,.095,.095),(0,0,.050),bevel=.014,**M); k.box(X,'Hand_L',(.028,.090,.082),(.040,0,.048),bevel=.009,taper=(1,.8),**M)
        for y in(-.034,0,.034): k.cyl('black_steel','Fingers_L',.015,.026,(.008,y,.096),axis='Y',bevel=.003,verts=14,**MN); k.box(D,'Fingers_L',(.030,.025,.070),(.012,y,.128),(0,-14,0),.006,**MN); k.box(X,'Fingers_L',(.014,.024,.050),(.030,y,.130),(0,-14,0),.004,**MN); k.prism('black_steel','Fingers_L',[(-.013,-.03),(.013,-.03),(.008,.012),(-.004,.050)],.020,(-.022,y,.168),(0,-62,0),.004,axis='Y',**MN)
        k.box(D,'Thumb_L',(.030,.028,.085),(-.045,-.045,.082),(20,-24,0),.006,**MN)
    # ---------------- legs
    with k.along(HIP,KNEE):
        B='Thigh_L'; tube('black_steel',B,[(.02,.070,.075),(.14,.088,.094),(.30,.072,.078),(.39,.055,.060)]); k.piston(B,B,(-.020,-.098,.07),(-.012,-.085,.38),.018,**M); k.cables(B,[(.01,.080,.04),(.02,.125,.18),(.0,.078,.37)],4,.011,.014,seed=9,**M)
        th=rows([(.02,.108,.112),(.13,.142,.146),(.26,.126,.130),(.37,.090,.096)],2.6); plates(V,B,th,[(-8,58,.02,.62,None,.012,.16),(62,122,.02,.66,None,.008,.16)],**M); plates(X,B,th,[(-6,64,.655,.96,None,.004,.18),(68,120,.69,.96,C,.002,.18),(126,176,.10,.70,C,.0,.18)],**M)
        plates(X,B,th,[(72,112,.16,.48,None,.0155,.14)],th=.034,**MN); k.bolts(S,B,[(.158,-.030,.065),(.158,-.030,.250)],.0095,(1,-.15,0),**M)
    k.cyl('black_steel','Shin_L',.070,.170,KNEE,axis='X',bevel=.012,verts=24,**M); k.ring(S,'Shin_L',.056,.032,.186,KNEE,axis='X',bevel=.004,verts=24,**MN); k.bolts('black_steel','Shin_L',[(KNEE[0]+.094,KNEE[1],KNEE[2])],.024,(1,0,0),**M)
    with k.along(KNEE,ANK):
        B='Shin_L'; tube('black_steel',B,[(.02,.064,.068),(.13,.082,.098,.018),(.27,.068,.076,.008),(.40,.052,.056)]); k.piston(B,'Foot_L',(.0,.130,.10),(.0,.085,.40),.020,**M); k.cables(B,[(-.05,.06,.04),(-.085,.075,.18),(-.05,.05,.36)],3,.010,.012,seed=12,**M)
        sh=rows([(.035,.104,.122),(.14,.130,.148,.012),(.27,.106,.118,.006),(.415,.080,.088)],2.6); plates(V,B,sh,[(-60,-3,.10,.66,None,.014,.16),(3,62,.10,.66,None,.014,.16)],**M); plates(X,B,sh,[(-52,52,.70,.99,None,.008,.14),(68,128,.06,.60,None,.004,.18),(68,120,.64,.94,C,.0,.18),(-128,-68,.06,.62,C,.0,.18)],**M)
        kn=lambda u,v:((u-.5)*(.205-.080*v),-.105-.062*(1-(2*u-1)**2)-.026*sin(pi*v),.085-.245*v+.0*u); k.centre=Vector((0,.2,0)); k.surface(X,B,kn,[(.0,1,.0,.98,None,0,.20)],th=.024,res=.035,**M); k.surface(V,B,kn,[(.16,.84,.12,.76,None,.012,.18)],th=.014,res=.035,**M); k.bolts(S,B,[(.0,-.196,-.005)],.013,(0,-1,.1),**M)
        for i in range(4): plates('black_steel',B,sh,[(80,116,.16+.08*i,.19+.08*i,None,.0085,.2)],th=.008,gap=0,**MN)
    az=.15/1.28
    with k.group(loc=(ANK[0],ANK[1],0),scale=1.28):
        BX=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)]
        k.cyl('black_steel','Foot_L',.052,.135,(0,0,az-.01),axis='X',bevel=.010,verts=22,**M); k.ring(S,'Foot_L',.042,.022,.146,(0,0,az-.01),axis='X',bevel=.003,**MN)
        k.mesh(D,'Foot_L',[(-.072,.06,.0),(.072,.06,.0),(.092,-.16,.0),(-.092,-.16,.0),(-.048,.05,.105),(.048,.05,.105),(.066,-.15,.066),(-.066,-.15,.066)],BX,bevel=.010,**M)
        ft=lambda u,v:((u-.5)*(.125+.050*v),-.010-.155*v,.150-.062*v-.030*(2*u-1)**2); k.centre=Vector((0,-.05,0)); k.surface(V,'Foot_L',ft,[(.02,.98,.0,.52,None,.004,.16),(.04,.96,.56,1,X,.0,.16)],th=.020,gap=.010,**M); k.bolts(S,'Foot_L',[(x*.052,-.045,.128) for x in(-1,1)],.0075,(0,-.3,1),**M)
        for sx in(-1,1):
            k.mesh('black_steel','Toe_L',[(sx*.052-.040,-.145,.0),(sx*.052+.040,-.145,.0),(sx*.066+.028,-.305,.0),(sx*.066-.028,-.305,.0),(sx*.052-.033,-.145,.075),(sx*.052+.033,-.145,.075),(sx*.066+.014,-.285,.028),(sx*.066-.014,-.285,.028)],BX,bevel=.008,**M)
            k.prism(X,'Toe_L',[(-.150,.082),(-.215,.074),(-.285,.034),(-.262,.034),(-.150,.050)],.050,(sx*.059,0,0),axis='X',bevel=.006,**M)
        k.mesh('black_steel','Foot_L',[(-.03,.05,.0),(.03,.05,.0),(-.03,.05,.09),(.03,.05,.09),(0,.16,.0),(0,.15,.030)],[(0,1,3,2),(0,2,5,4),(1,4,5,3),(2,3,5),(0,4,1)],bevel=.006,**MN)
    return k.build()
LOOK=(0,0,1.05)
VIEWS=[(LOOK,4.3,30,10),((0,-.1,1.55),1.9,22,12),(LOOK,4.3,155,18),(LOOK,4.6,20,53)]
