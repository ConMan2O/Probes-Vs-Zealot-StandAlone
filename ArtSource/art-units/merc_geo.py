"""MercLight / MercHeavy: hired armoured infantry. Sealed suit under separate plates; the heavy one is wider, carries a slab shield on one shoulder and a long rail gun."""
from worker_kit import *
import miner_geo                      # worker paints
HIP,KNEE,ANK=(.095,0,.555),(.120,-.045,.325),(.130,.030,.095)
SHO,ELB,WRI=(.195,.01,.885),(.265,.045,.700),(.250,-.080,.560)
GUN=(-.075,-.150,.735)
U=lambda a:.5+a/360                    # degrees from the front (+ = outward) -> u
def geo(hv=False):
    k=Kit("MercHeavy" if hv else "MercLight",seed=33 if hv else 31,groove=.004,scale=.62,wear=.5); M=dict(mirror=True); S0=1.24 if hv else 1.06
    A,B,Cc=('slate','slate_dark','bone_dark') if hv else ('bone_dark','slate_dark','slate'); W=1.13 if hv else 1.0; G='gunmetal'; K='black_steel'
    def plates(role,bone,fn,cells,th=.016,res=.052 if hv else .032,m=True,lift=0,cut=.16,gap=.006,back=False):
        """cells in degrees: (a0,a1,v0,v1[,role[,lift[,cut]]])"""
        k.surface(role,bone,fn,[(U(c[0]),U(c[1]),c[2],c[3],c[4] if len(c)>4 else None,lift+(c[5] if len(c)>5 else 0),c[6] if len(c)>6 else cut) for c in cells],th=th,gap=gap,res=res,mirror=m,back=back)
    with k.group(scale=S0):
        # ================= torso: black suit, then plates standing off it
        k.centre=Vector((0,0,.80))
        with k.low():
            k.shell('char','Chest',[(.660,.090*W,.074,-180,180),(.740,.128*W,.098,-180,180),(.855,.158*W,.110,-180,180),(.925,.120*W,.092,-180,180),(.945,.07,.07,-180,180)],.02,20,power=2.6)
            k.shell('rubber','Spine',[(.575,.092,.074,-180,180),(.62,.088,.072,-180,180),(.70,.098,.080,-180,180)],.02,18,power=2.4)
            for i in range(3): k.shell(G,'Spine',[(.602+.028*i,.094+.002*i,.080+.001*i,-52,52),(.620+.028*i,.095+.002*i,.082+.001*i,-52,52)],.012,8,bevel=.003,power=2.4)       # belly lames
        T=wrap([(0,.668,.108*W,.090),(.3,.748,.150*W,.116),(.62,.848,.180*W,.134 if not hv else .142),(.84,.905,.160*W,.118),(1,.945,.108*W,.092)],2.7,.10,46)
        plates(A,'Chest',T,[(5,60,.44,.90,None,.004,.18),(5,46,.20,.42,B,.0,.16)])
        plates(B,'Chest',T,[(64,112,.30,.78,None,.002,.20),(50,80,.08,.28,None,-.003,.2)])
        plates(A,'Chest',T,[(118,174,.40,.92,None,.004,.16),(122,170,.10,.38,B,.0,.16)])
        plates(B if not hv else A,'Chest',T,[(12,40,.60,.80,None,.010,.16)],th=.010,m=False); plates('tier','Chest',T,[(-26,-19,.50,.84,None,.0075,.05)],th=.005,m=False)
        k.bolts('steel_worn','Chest',[Vector(T(U(a),v))*1.0+Vector((0,-.004,0)) for a,v in((12,.50),(50,.52),(48,.82))],.0050,(.35,-1,.1),**M)
        k.prism(G,'Chest',[(-.026,.905),(.026,.905),(.032,.860),(.014,.800),(-.014,.800),(-.032,.860)],.030,(0,-.134,0),(-5,0,0),bevel=.005); k.eye('Core',.0125,(0,-.151,.853),(0,0,0),'lens_cyan' if not hv else 'lamp_amber')
        k.cables('Chest',[(.045,-.100,.700),(.100*W,-.085,.690),(.128*W,-.020,.715)],2,.0055,.006,seed=4,**M)
        plates(B,'Chest',T,[(7,64,.915,.995,None,.004,.2),(68,172,.935,.995,None,.004,.1)],gap=.004,back=True)
        # high collar
        k.centre=Vector((0,.01,.95)); L=wrap([(0,.918,.112*W,.100),(.5,.952,.112*W,.108),(1,.992+.012*hv,.104*W,.110)],2.3)
        plates(B,'Chest',L,[(58,116,0,.80,None,0,.2),(120,180,0,1,None,.002,.2)],th=.014,back=True); k.centre=Vector((0,0,.80))
        # ================= hips
        k.centre=Vector((0,0,.55))
        with k.low():
            k.shell('char','Hips',[(.485,.060,.058,-180,180),(.53,.100,.082,-180,180),(.60,.098,.080,-180,180)],.02,16,power=2.5); k.shell(G,'Hips',[(.578,.110,.092,-180,180),(.606,.110,.092,-180,180)],.012,20,bevel=.003,power=2.5)
            for x,y,sz,r in((.082,-.074,(.040,.026,.046),-34),(.112,.010,(.028,.050,.050),0),(.070,.092,(.050,.026,.046),32)): k.box('rig_dark' if y<0 else K,'Hips',sz,(x,y,.572),(0,0,-r),.006,**M); k.box(G,'Hips',(sz[0]*.5,sz[1]*1.12,.010),(x,y,.583),(0,0,-r),.002,**M)
            k.box(G,'Hips',(.044,.016,.030),(0,-.095,.592),bevel=.004)
        k.surface(A,'Hips',quad((-.040,-.098,.572),(.040,-.098,.572),(.022,-.070,.468),(-.022,-.070,.468),.004),[(0,1,0,.62,None,0,.14),(.0,1,.66,1,B,-.002,.2)],th=.014,gap=.004)
        P=wrap([(0,.592,.122*W,.100),(1,.505-.02*hv,.150*W,.112)],2.4); plates(A,'Hips',P,[(52,104,.02,.98,None,0,.18)],th=.014,back=True); plates(B,'Hips',P,[(112,160,.02,.80,None,0,.18)],th=.014,back=True)
        k.lo=hv
        # ================= power pack: two canisters, a radiator, a cable up to the helmet
        k.box(K,'Chest',(.170*W,.080,.200),(0,.158,.815),bevel=.012,taper=(.86,.75)); k.vent('Chest',(.070,.090,.018),(0,.205,.838),(174,0,0),5)
        with k.core(0,.1,.8): k.surface(A,'Chest',quad((-.062,.196,.735),(.062,.196,.735),(.056,.204,.785),(-.056,.204,.785),.003),[(0,1,0,1,None,.004,.2)],th=.012,gap=0)
        k.lathe(G,'Chest',[(0,-.092),(.022,-.092),(.030,-.084),(.031,-.040),(.027,-.036),(.027,-.028),(.031,-.024),(.031,.060),(.024,.076),(.012,.080),(.012,.092),(0,.092)],(.082*W,.186,.812),(8,0,0),verts=12,**M)
        k.ring('steel_worn','Chest',.035,.029,.012,(.082*W,.187,.830),(8,0,0),bevel=.002,verts=14,**M)
        k.hose('Chest',[(.030,.170,.905),(.042,.140,.965),(.052,.085,.985),(.050,.055,.975)],.0070)
        k.tube(K,'Chest',[(-.070*W,.190,.900),(-.074*W,.205,1.02),(-.080*W,.235,1.17)],lambda t:.0042*(1-t*.6),6) if not hv else None
        k.lo=False
        # ================= head
        hs=.86 if hv else .92
        with k.group(loc=(0,-.004,.955*(1-hs)-.004*hv),scale=hs):
            with k.low(): k.cyl('rubber','Head',.050,.060,(0,.005,.955),bevel=0,verts=16); k.shell('char','Head',[(.955,.050,.058,-180,180),(1.00,.068+.010*hv,.080+.006*hv,-180,180),(1.05,.076+.010*hv,.088+.006*hv,-180,180),(1.092,.066+.006*hv,.078+.004*hv,-180,180),(1.118,.02,.03,-180,180)],.02,18)
            k.centre=Vector((0,.005,1.03))
            if not hv:   # narrow helmet: overhanging brow, two slanted eye slits, breather with canisters
                H=wrap([(0,.960,.060,.068),(.25,.995,.080,.090),(.55,1.045,.088,.101),(.80,1.092,.074,.087),(1,1.126,.022,.028)],2.25,.05,40)
                plates(A,'Head',H,[(68,176,.26,.78,None,.0,.14)],res=.024,th=.014); plates(A,'Head',H,[(14,172,.80,.985,None,.0,.08)],res=.028,th=.012,gap=.003,back=True); k.prism(B,'Head',[(-.060,1.090),(-.030,1.124),(.030,1.130),(.082,1.092),(.098,1.040),(.084,1.040),(.060,1.088),(.0,1.108),(-.040,1.100)],.030,axis='X',bevel=.005)
                br=lambda u,v:((u-.5)*.172*(1-.18*v),-.112+.085*v+.075*(abs(u-.5)*2)**2.2*(1-.45*v),1.058+.046*v**.8-.012*(abs(u-.5)*2)**2+.004*(1-abs(u-.5)*2))
                k.surface(A,'Head',br,[(.02,.98,.0,.96,None,.003,.12)],th=.016,gap=0,res=.020); k.surface(B,'Head',br,[(.44,.56,.05,.95,None,.008,.10)],th=.008,gap=0,res=.03)
                k.box('char','Head',(.120,.030,.036),(0,-.078,1.040),bevel=.004)
                for x in(-1,1): k.box('lens_cyan','Head',(.030,.006,.0062),(x*.026,-.0965,1.0405),(0,x*-15,x*14),.0015); k.box(K,'Head',(.040,.012,.007),(x*.027,-.094,1.0325),(0,x*-15,x*14),.002)
                jaw=lambda u,v:((u-.5)*.118*(1-.30*(1-v)),-.106+.012*(1-v)+.060*(abs(u-.5)*2)**2,.966+.060*v)
                k.surface(B,'Head',jaw,[(.0,.36,.0,1,None,0,.18),(.64,1,.0,1,None,0,.18),(.38,.62,.10,1,G,.007,.16)],th=.014,gap=.003,res=.022)
                k.cyl(G,'Head',.0165,.030,(.040,-.092,.980),(20,0,24),axis='Y',bevel=.003,verts=10,**M); k.cyl(K,'Head',.0120,.008,(.047,-.108,.974),(20,0,24),axis='Y',bevel=.001,verts=10,**M)
                for z in(.984,.996,1.008): k.box(K,'Head',(.020,.006,.0045),(0,-.1155,z),bevel=0)
                k.cyl(G,'Head',.024,.018,(.086,.012,1.030),axis='X',bevel=.003,verts=12,**M); k.cyl('steel_worn','Head',.010,.008,(.097,.012,1.030),axis='X',bevel=.001,verts=8,**M)
                k.box(K,'Head',(.014,.040,.018),(-.100,-.010,1.040),bevel=.003); k.tube(K,'Head',[(-.100,.015,1.040),(-.102,.030,1.10),(-.104,.052,1.165)],lambda t:.0036*(1-t*.6),6); k.box('lamp_amber','Head',(.004,.010,.005),(-.108,-.018,1.042),bevel=0)
            else:        # sunk bucket helmet: flat face, one long optic off centre, armoured keel
                H=wrap([(0,.965,.072,.080),(.25,1.000,.092,.100),(.60,1.060,.096,.106),(.84,1.105,.080,.092),(1,1.135,.030,.040)],3.0,.02,30)
                plates(A,'Head',H,[(62,176,.10,.74,None,0,.14)],res=.026,th=.018); plates(A,'Head',H,[(16,172,.76,.985,None,0,.08)],res=.030,th=.014,gap=.003,back=True)
                k.prism(B,'Head',[(-.118,1.060),(-.112,1.092),(-.060,1.140),(.050,1.152),(.095,1.100),(.085,1.080),(.04,1.12),(-.05,1.112)],.032,axis='X',bevel=.006); k.prism('brass','Head',[(-.112,1.094),(-.060,1.142),(.000,1.150),(.000,1.143),(-.058,1.134),(-.108,1.090)],.012,axis='X',bevel=.002)
                for x in(-1,1): k.surface(A,'Head',quad((x*.012,-.112,.972),(x*.056,-.098,.976),(x*.076,-.090,1.030),(x*.012,-.116,1.030),.002),[(0,1,0,1,None,.004,.14)],th=.016,gap=0); k.surface(A,'Head',quad((x*.006,-.120,1.058),(x*.082,-.092,1.056),(x*.070,-.080,1.105),(x*.006,-.104,1.112),.002),[(0,1,0,1,None,.004,.12)],th=.018,gap=0)
                k.box('char','Head',(.150,.040,.034),(0,-.075,1.044),bevel=.003); k.box('char','Head',(.134,.060,.100),(0,-.064,1.052),bevel=.004); k.box('lamp_amber','Head',(.036,.006,.0055),(-.040,-.0975,1.043),(0,0,-8),.001)
                k.cyl(G,'Head',.0215,.060,(.036,-.106,1.044),axis='Y',bevel=.004,verts=14); k.eye('Head',.0145,(.036,-.136,1.044))
                for z in(.984,.998,1.012): k.box(K,'Head',(.032,.008,.005),(.036,-.112,z),(0,0,12),bevel=0,**M)
                k.cyl(G,'Head',.028,.022,(.097,.010,1.035),axis='X',bevel=.004,verts=12,**M); k.hose('Head',[(.050,-.085,.968),(.070,-.060,.945),(.070,.0,.935)],.008,**M)
        # ================= shoulders: three lames over a ball joint
        k.centre=Vector((.180,.01,.860)); q='Shoulder_L'; r=1.28 if hv else 1.0
        def dome(u,v):
            f=radians(-22+122*v); t=radians((u-.5)*128); return (.178+.014*hv+sin(f)*cos(t)*.104*r,.01+sin(t)*.098*r,.866+cos(f)*cos(t)**.7*.112*(1+.10*hv))
        k.surface(A,q,dome,[(.02,.98,.02,.49,None,.007,.18),(.05,.95,.43,.74,None,-.009,.16),(.10,.90,.69,.97,B,-.023,.18)],th=.015,gap=.002,res=.036+.010*hv,mirror=True,back=True)
        with k.low(): k.sphere(G,q,.060,(.185,.01,.880),seg=14,**M); k.cyl(K,q,.034,.060,(.150,.01,.885),axis='X',bevel=.005,verts=12,**M)
        k.surface('tier',q,dome,[(.30,.36,.08,.42,None,.0102,.05)],th=.005,gap=0,mirror=False); k.surface(B if not hv else Cc,q,dome,[(.56,.84,.10,.38,None,.013,.16)],th=.009,gap=0,res=.03,mirror=False)
        k.bolts('steel_worn',q,[Vector(dome(u,.60))+Vector((-.007,0,-.001)) for u in(.16,.84)],.0052,(1,0,.6),**M)
        if hv:
            # slab shield on the left arm side: thick curved plate, sight notch, second skin, chipped rim
            k.centre=Vector((.2,.0,.80))
            def sh(u,v): t=(u-.5)*2; y=t*(.172-.036*max(0,v-.62)/.38); return (.362+.030*(1-t*t)-.030*(v-.35)**2,y-.012,1.040-.500*v)
            k.surface(B,q,sh,[(0,1,0,1,None,0,.12)],th=.030,gap=0,res=.075); k.surface(A,q,sh,[(.05,.48,.05,.45,None,.012,.14),(.52,.95,.05,.45,None,.012,.14),(.05,.95,.48,.72,None,.014,.10),(.10,.90,.75,.95,Cc,.011,.18)],th=.014,gap=.006,res=.075)
            k.surface('tier',q,sh,[(.24,.32,.12,.42,None,.0150,.04)],th=.006,gap=0); k.surface('brass',q,sh,[(.40,.60,.565,.635,None,.0180,.3)],th=.006,gap=0)
            k.centre=Vector((2,0,.80)); k.surface(K,q,lambda u,v:Vector(sh(u,v))-Vector((.028,0,0)),[(0,1,0,1,None,0,.12)],th=.006,gap=0,res=.06); k.centre=Vector((.2,.0,.80))
            for z in(.930,.800,.665): k.box(G,q,(.018,.270,.026),(.345,-.012,z),bevel=.004)
            for y in(-.10,.075): k.box(G,q,(.014,.022,.330),(.342,y,.800),bevel=.004)
            k.bolts('steel_worn',q,[Vector(sh(u,v))+Vector((.013,0,0)) for u,v in((.10,.52),(.90,.52),(.10,.68),(.90,.68),(.16,.91),(.84,.91))],.0068,(1,0,0))
            for z in(.900,.800): k.box(G,q,(.070,.034,.026),(.322,.005,z),(0,0,0),.005)
            k.piston(q,q,(.250,.030,.905),(.352,.030,.700),.010)
            # mast and torn pennant
            k.tube(G,'Chest',[(-.100,.200,.88),(-.105,.215,1.10),(-.105,.22,1.305)],.0075,8); k.cyl(K,'Chest',.014,.060,(-.100,.202,.905),(-4,0,0),bevel=.003,verts=10); k.cyl('steel_worn','Chest',.011,.016,(-.105,.22,1.305),bevel=.002,verts=8)
            k.prism('tier','Flag',[(0,0),(.060,.004),(.150,-.018),(.182,-.030),(.140,-.050),(.168,-.082),(.120,-.092),(.140,-.128),(.075,-.120),(.060,-.142),(0,-.135)],.006,(-.105,.222,1.285),(0,0,62),axis='Y',bevel=.001); k.tube(K,'Flag',[(-.105,.222,1.290),(-.105,.222,1.145)],.0095,6,smooth=False)
        # ================= arms
        k.centre=Vector((0,0,.10)); w=1.14 if hv else 1.0
        with k.along(SHO,ELB):
            with k.low(): k.lathe('rubber','UpperArm_L',[(.036*w,0),(.042*w,.05),(.040*w,.12),(.034*w,.185)],verts=12,**M)
            a=wrap([(0,.060,.052*w,.052*w),(.5,.120,.056*w,.058*w),(1,.182,.048*w,.052*w)],2.5); plates(A,'UpperArm_L',a,[(20,160,.0,.72,None,0,.18)],th=.014); plates(B,'UpperArm_L',a,[(-75,10,.10,.60,None,-.002,.2)],th=.012)
            k.cables('UpperArm_L',[(-.030,.020,.03),(-.046*w,.022,.10),(-.030,.012,.17)],2,.0050,.005,seed=6,**M)
        k.cyl(K,'Forearm_L',.036*w,.074*w,ELB,axis='X',bevel=.006,verts=14,**M); k.cyl(G,'Forearm_L',.022*w,.090*w,ELB,axis='X',bevel=.004,verts=10,**M)
        LF=(Vector(WRI)-Vector(ELB)).length
        with k.along(ELB,WRI):
            with k.low(): k.lathe('char','Forearm_L',[(.036*w,.0),(.042*w,.06),(.032*w,LF)],verts=12,**M); k.ring(G,'Forearm_L',.040*w,.026*w,.018,(0,0,LF-.004),bevel=.003,verts=14,**M)
            k.centre=Vector((0,0,.08)); f=wrap([(0,.004,.052*w,.056*w),(.35,.060,.062*w,.066*w),(1,LF-.012,.044*w,.047*w)],2.8,.06,60)
            plates(A,'Forearm_L',f,[(10,150,.02,.98,None,0,.14)],th=.015); plates(B,'Forearm_L',f,[(-120,2,.18,.96,None,-.002,.16)],th=.013); plates(Cc,'Forearm_L',f,[(50,110,.30,.66,None,.006,.18)],th=.008)
            k.piston('Forearm_L','Forearm_L',(-.030*w,.040*w,.025),(-.026*w,.034*w,LF-.02),.0070,mirror=True)
            # glove: palm, knuckle guard, curled fingers, thumb
            with k.low():
                z=LF+.034; k.box('char','Hand_L',(.036,.050,.052),(.002,0,z),bevel=.008,**M); k.box(B,'Hand_L',(.016,.052,.040),(.020,0,z+.004),(0,-6,0),.005,**M)
                for i in range(4): y=-.0205+.0137*i; k.box(K,'Hand_L',(.030,.0118,.026),(.006,y,z+.035),(0,-14,0),.004,**M); k.box('char','Hand_L',(.018,.0112,.030),(-.014,y,z+.024),(0,30,0),.004,**M)
                k.box(K,'Hand_L',(.018,.016,.036),(-.014,-.030,z+.002),(18,20,0),.005,**M)
        # ================= legs
        LT=(Vector(KNEE)-Vector(HIP)).length; LS=(Vector(ANK)-Vector(KNEE)).length; w=1.10 if hv else 1.0
        with k.along(HIP,KNEE):
            with k.low(): k.lathe('rubber','Thigh_L',[(.046,-.01),(.060*w,.04),(.056*w,.12),(.044,LT)],verts=14,**M); k.sphere(K,'Thigh_L',.052,(0,0,0),seg=12,**M)
            k.centre=Vector((0,0,.12)); t=wrap([(0,.010,.074*w,.076*w),(.35,.080,.080*w,.084*w),(1,LT-.040,.060*w,.066*w)],2.6,.07,55)
            plates(A,'Thigh_L',t,[(-34,60,.03,.58,None,.002,.18),(-28,54,.61,.98,B,-.002,.18),(64,128,.10,.86,B,0,.16)],th=.016); plates(B,'Thigh_L',t,[(138,205,.12,.70,None,-.002,.2)],th=.014)
        with k.along(KNEE,ANK):
            with k.low(): k.lathe('char','Shin_L',[(.044,-.01),(.054*w,.06),(.048*w,.13),(.036,LS)],verts=14,**M)
            k.cyl(K,'Shin_L',.036,.096*w,(0,0,0),axis='X',bevel=.006,verts=14,**M); k.cyl('steel_worn','Shin_L',.018,.108*w,(0,0,0),axis='X',bevel=.003,verts=8,**M)
            k.centre=Vector((0,0,.10)); s=wrap([(0,.040,.064*w,.070*w),(.35,.095,.070*w,.082*w),(1,LS-.012,.050*w,.056*w)],2.7,.12,48)
            plates(A,'Shin_L',s,[(-66,66,.0,.97,None,.0,.14)],th=.016); plates(B,'Shin_L',s,[(76,150,.10,.72,None,-.002,.18),(156,208,.04,.60,None,-.002,.2)],th=.014); plates(Cc,'Shin_L',s,[(-20,20,.46,.90,None,.006,.2)],th=.008)
            kn=wrap([(0,-.050,.040,.056),(.45,-.004,.056*w,.078*w),(1,.044,.044,.068)],2.5,.14,60); k.centre=Vector((0,.02,0)); plates(A,'Shin_L',kn,[(-58,58,.0,1,None,.002,.26)],th=.018)
            k.bolts('steel_worn','Shin_L',[(.050*w,-.010,.0)],.0070,(1,0,0),**M); k.piston('Shin_L','Shin_L',(.028,.066,.055),(.022,.046,LS-.01),.0075,mirror=True)
        ax,ay,_=ANK
        with k.low():
            k.sphere('rubber','Foot_L',.042,ANK,seg=12,**M); k.lathe(G,'Foot_L',[(.050,.098),(.056,.092),(.056,.074),(.050,.070)],(ax,ay,0),verts=14,**M)
            k.prism('rubber','Foot_L',[(ax-.050,ay+.074),(ax+.050,ay+.074),(ax+.058,ay+.040),(ax+.060,ay-.094),(ax-.060,ay-.094),(ax-.058,ay+.040)],.022,(0,0,.011),axis='Z',bevel=.004,**M); k.prism('rubber','Toe_L',[(ax-.060,ay-.096),(ax+.060,ay-.096),(ax+.052,ay-.160),(ax+.030,ay-.182),(ax-.030,ay-.182),(ax-.052,ay-.160)],.022,(0,0,.011),axis='Z',bevel=.004,**M)
        k.centre=Vector((ax,ay-.02,.01))
        up=lambda u,v:(ax+cos(pi*u)*(.056-.014*sin(pi*u)*0)*(1-.10*v),ay+.078-.176*v,.020+sin(pi*u)**.72*(.084-.034*v**1.3))
        k.surface('char','Foot_L',up,[(0,1,0,1,None,-.006,0)],th=.010,gap=0,res=.035,mirror=True); k.surface(A,'Foot_L',up,[(.16,.84,.52,.98,None,.002,.16),(.0,1,.0,.20,B,.002,.10)],th=.012,gap=.004,res=.03,mirror=True); k.surface(B,'Foot_L',up,[(.0,.14,.24,.96,None,.001,.2),(.86,1,.24,.96,None,.001,.2)],th=.010,gap=.004,res=.04,mirror=True)
        k.box('char','Foot_L',(.090,.022,.066),(ax,ay+.066,.052),bevel=.008,**M); k.surface(B,'Foot_L',quad((ax-.038,ay+.080,.022),(ax+.038,ay+.080,.022),(ax+.030,ay+.074,.092),(ax-.030,ay+.074,.092)),[(0,1,0,1,None,.002,.2)],th=.012,gap=0,mirror=True)
        toe=lambda u,v:(ax+cos(pi*u)*(.057-.022*v**2),ay-.098-.082*v,.018+sin(pi*u)**.72*(.050-.030*v**1.4)); k.centre=Vector((ax,ay-.13,0)); k.surface(A,'Toe_L',toe,[(0,1,.0,1,None,.001,.14)],th=.012,gap=.004,res=.026,mirror=True)
        # ================= weapon
        k.lo=True
        with k.group(loc=GUN):
            k.centre=Vector((0,-.1,.04)); g='Gun'; B_=lambda role,sz,l,ro=(0,0,0),b=.005,**q: k.box(role,g,sz,l,ro,b,**q); X=lambda role,pts,d,b=.004,x=0: k.prism(role,g,pts,d,(x,0,0),axis='X',bevel=b)
            X(K,[(-.008,-.004),(.026,-.004),(.040,-.076),(.010,-.084)],.028); k.ring(G,g,.026,.020,.010,(0,-.034,-.012),axis='X',bevel=.002,verts=14)                  # grip, guard
            if not hv:   # short carbine: slab receiver, twin barrels under a slotted shroud, drum
                X(G,[(-.150,.006),(.105,.006),(.118,.030),(.105,.078),(-.120,.082),(-.150,.066)],.044); X(A,[(-.135,.030),(.060,.030),(.072,.044),(.060,.074),(-.110,.076),(-.135,.062)],.054,.004); X(B,[(-.050,.040),(.040,.040),(.040,.064),(-.040,.064)],.060,.003)
                X(K,[(.105,.030),(.205,.010),(.212,.058),(.200,.066),(.105,.062)],.026); X(A,[(.140,.018),(.205,.004),(.214,.064),(.150,.066)],.034,.005)
                k.cyl(G,g,.044,.044,(0,-.060,-.026),axis='X',bevel=.006,verts=14); k.cyl('steel_worn',g,.018,.050,(0,-.060,-.026),axis='X',bevel=.003,verts=8); B_(K,(.034,.040,.030),(0,-.060,.010))
                for x in(-.0135,.0135): k.cyl('steel_worn',g,.0098,.290,(x,-.285,.048),axis='Y',bevel=.002,verts=10); k.cyl(K,g,.0135,.034,(x,-.425,.048),axis='Y',bevel=.002,verts=10)
                X(A,[(-.320,.030),(-.150,.022),(-.150,.074),(-.300,.074),(-.325,.062)],.048,.005)
                with k.low():
                    for i in range(4): B_('char',(.050,.012,.022),(0,-.185-.030*i,.054),(18,0,0),0)
                X(K,[(-.265,.024),(-.175,.018),(-.180,-.012),(-.255,-.002)],.032); B_(K,(.016,.170,.010),(0,-.050,.086)); X(G,[(-.105,.090),(-.020,.090),(-.030,.116),(-.095,.116)],.028); k.cyl('glow_dim',g,.0085,.004,(0,-.103,.104),axis='Y',bevel=0,verts=10); B_('lens_cyan',(.004,.014,.005),(.029,.020,.052),b=0)
            else:        # rail gun: long split rails clamped in collars, coil blocks, shoulder pad
                X(G,[(-.170,.002),(.120,.002),(.140,.030),(.120,.096),(-.150,.100),(-.170,.080)],.056,.006); X(A,[(-.150,.030),(.085,.030),(.100,.050),(.085,.090),(-.130,.094),(-.150,.074)],.070,.006); X(B,[(-.080,.042),(.050,.042),(.050,.076),(-.070,.076)],.078,.004)
                X(K,[(.120,.030),(.280,.000),(.292,.074),(.120,.076)],.032); X(A,[(.200,.006),(.284,-.012),(.300,.086),(.215,.082)],.046,.006); X(K,[(-.090,.004),(-.020,.004),(-.030,-.072),(-.085,-.066)],.036)
                for z,h in((.084,.030),(.026,.030)): X(G,[(-.800,z-h*.35),(-.165,z-h*.5),(-.165,z+h*.5),(-.780,z+h*.5)],.034,.004); 
                B_('glow_dim',(.010,.560,.005),(0,-.480,.055),b=0)
                for x in(-.021,.021): X(A,[(-.740,.034),(-.180,.024),(-.180,.092),(-.700,.088)],.012,.004,x)
                for y in(-.225,-.385,-.545,-.700): B_(K,(.064,.030,.092),(0,y,.055)); B_('steel_worn',(.068,.010,.040),(0,y,.055),b=.002)
                X(G,[(-.862,.026),(-.780,.014),(-.780,.098),(-.862,.086)],.054,.006); B_('char',(.014,.012,.038),(0,-.862,.055),b=0); X(K,[(-.330,.014),(-.230,.008),(-.235,-.020),(-.320,-.008)],.034)
                k.cyl(G,g,.021,.170,(0,-.015,.134),axis='Y',bevel=.004,verts=14); k.ring(K,g,.026,.018,.034,(0,-.112,.134),axis='Y',bevel=.003,verts=16); k.cyl('lens_cyan',g,.015,.006,(0,-.104,.134),axis='Y',bevel=0,verts=12); B_(K,(.022,.070,.028),(0,-.020,.108))
                k.hose(g,[(.036,.060,.040),(.052,-.020,.026),(.050,-.120,.030),(.034,-.190,.050)],.0065); k.bolts('steel_worn',g,[(.040,y,.060) for y in(-.060,.030)],.0060,(1,0,0))
    return k.build()
