"""The Probe as a field machine: low armoured carapace, sunken eye under a heavy brow, piston arms, swept blades."""
import grim, ac
from math import *
from mathutils import Vector
S0=1.19
A,B,C=(.150,-.170,.430),(.285,-.255,.365),(.205,-.455,.315)
POD=(.332,.110,.470)
def mixk(v,K):
    for a,b in zip(K,K[1:]):
        if v<=b[0]: t=(v-a[0])/(b[0]-a[0]); t=t*t*(3-2*t); return a[1]+(b[1]-a[1])*t
    return K[-1][1]
def back(u,v):       # upper shell: u 0..1 left to right over the top, v 0..1 front to back
    a=(u-.5)*2*radians(98); y=-.300+.660*v
    w=mixk(v,[(0,.135),(.28,.222),(.55,.236),(1,.120)]); top=mixk(v,[(0,.565),(.22,.632),(.50,.668),(1,.585)]); low=mixk(v,[(0,.455),(.5,.440),(1,.500)])
    s,c=sin(a),cos(a); p=2.7; q=(abs(s)**p+abs(c)**p)**(-1/p); return (w*s*q,y+.035*abs(s)**3,low+(top-low)*c*q)
def keel(u,v):       # lower hull
    a=(u-.5)*2*radians(94); y=-.225+.500*v; w=mixk(v,[(0,.105),(.45,.178),(1,.105)]); d=mixk(v,[(0,.400),(.4,.300),(1,.385)]); s,c=sin(a),cos(a); p=2.5; q=(abs(s)**p+abs(c)**p)**(-1/p)
    return (w*s*q,y,.462-(.462-d)*c*q)
class Lite(grim.Kit):      # skins: same shapes, half the triangles
    fine=1
    def _put(s,bm,role,bone,loc,rot,bevel,segs,mirror,detail,angle=25): return ac.Kit._put(s,bm,role,bone,loc,rot,bevel,1,mirror,detail,angle)
    def surface(s,*a,res=.028,**k): return super().surface(*a,res=max(res,.042),**k)
def geo(skin=None):
    import runner_skins as RS
    SK=RS.SK.get(skin,{}); skip=SK.get('skip',()); has=lambda n:n not in skip
    if skin: RS.dye(skin)
    k=(Lite if skin else grim.Kit)("Runner"+("_"+skin if skin else ""),seed=11,groove=.0040,scale=.62,wear=.55); k.back=back; M=dict(mirror=True); N=dict(detail=False); MN=dict(mirror=True,detail=False)
    with k.group(scale=S0):
        k.centre=Vector((0,.02,.47))
        # ---- inner machine: a dark hull that shows in every gap
        k.shell('black_steel','Body',[(.352,.07,.15,-180,180,.02),(.40,.135,.225,-180,180,.02),(.49,.185,.285,-180,180,.02),(.575,.165,.265,-180,180,.02),(.630,.09,.17,-180,180,.02)],.03,18,power=2.6)
        for i in range(6): k.box('gunmetal','Body',(.012,.030,.105),(.176,-.115+.058*i,.468),(0,-6,0),.003,**MN)            # side ribs
        k.hose('Body',[(.172,-.16,.505),(.196,-.05,.488),(.198,.08,.492),(.165,.20,.512)],.0105,**M); k.cables('Body',[(.16,-.17,.42),(.186,-.04,.415),(.180,.10,.418),(.13,.23,.45)],3,.0055,.010,seed=2,**M)
        # ---- carapace: overlapping plates on one curved surface, parted along the spine
        k.surface('bone','Shell_L',back,[(.560,.745,.045,.330,None,.010,.16),(.560,.770,.345,.655,None,.016,.10),(.560,.735,.670,.930,None,.008,.20)],th=.020,gap=.007,**M)
        k.surface('bone_dark','Shell_L',back,[(.752,.905,.120,.330,None,.006,.18),(.778,.930,.345,.640,None,.012,.14),(.742,.880,.655,.860,None,.004,.22)],th=.018,gap=.007,**M)
        if has('bands'): k.surface('mark_teal','Shell_L',back,[(.602,.626,.385,.610,None,.0185,.05),(.602,.626,.095,.290,None,.0125,.05)],th=.006,gap=.002,res=.02,**MN)                       # painted band
        if has('pads'): k.surface('bone','Shell_L',back,[(.655,.735,.385,.500,None,.0195,.10),(.655,.735,.515,.610,None,.0195,.10),(.650,.715,.095,.200,None,.0135,.12),(.650,.710,.735,.850,None,.0115,.12),(.800,.900,.385,.470,'bone_dark',.0150,.12),(.800,.890,.200,.290,'bone_dark',.0090,.12)],th=.008,gap=.004,res=.03,**MN)
        for i in range(4): k.surface('black_steel','Shell_L',back,[(.815,.900,.510+.026*i,.524+.026*i,None,.0145,.2)],th=.006,gap=0,res=.04,**MN)          # side vents
        k.louvre('Shell_L',(.050,.030,.012),(.148,.190,.590),(52,0,30),3,mirror=True)
        k.surface('slate_dark','Body',keel,[(.10,.355,.06,.48,None,.006,.14),(.10,.355,.52,.94,None,.004,.14),(.375,.625,.10,.90,'gunmetal',.002,.10),(.645,.90,.06,.48,None,.006,.14),(.645,.90,.52,.94,None,.004,.14)],th=.018,gap=.010)
        k.bolts('steel_worn','Shell_L',[Vector(back(u,v))+Vector((0,0,.0135+e)) for u,v,e in((.585,.365,.006),(.585,.635,.006),(.590,.075,.0),(.590,.300,.0),(.585,.700,-.003),(.590,.895,-.003))],.0058,(0,0,1),**M)
        k.bolts('steel_worn','Shell_L',[Vector(back(u,v))+Vector((.010,0,.006)) for u,v in((.90,.375),(.90,.610),(.875,.300))],.0055,(.85,0,.5),**M)
        # ---- spine: armoured channel, sunken reactor under three guards
        k.surface('slate','Body',back,[(.455,.545,.050,.280,None,.004,.10),(.455,.545,.700,.930,None,.004,.10)],th=.022,gap=.005)
        k.box('char','Body',(.082,.275,.03),(0,.0,.640),bevel=.004,**N); k.box('lens_cyan','Core',(.034,.205,.012),(0,.0,.657),bevel=.004,segs=2,**N)
        for x in(-1,1): k.box('gunmetal','Body',(.014,.280,.030),(x*.043,.0,.663),(0,x*10,0),.004)
        for i in range(5): k.box('gunmetal','Body',(.088,.024,.014),(0,-.104+.052*i,.676),(0,0,0),.004,taper=(.8,.8),**N)
        k.bolts('steel_worn','Body',[(x*.034,-.104+.052*i,.684) for x in(-1,1) for i in(0,2,4)],.0048)
        k.louvre('Body',(.074,.075,.022),(0,.268,.610),(64,0,0),4,mirror=False)
        # ---- head: deep barrel between cheek armour, brow plate shading the eye
        k.cyl('gunmetal','Eye',.078,.15,(0,-.235,.466),axis='Y',bevel=.012,verts=24); k.box('black_steel','Eye',(.140,.110,.060),(0,-.225,.484),bevel=.016)
        k.lens('Eye',.056,(0,-.322,.466),depth=1.1)
        for q,z,r in((1,.497,-24),(-1,.427,20)): k.shell('gunmetal','Eye',[(-.020*q,.066,.050,-78,78),(.0,.069,.054,-80,80),(.020*q,.060,.044,-76,76)],.010,10,loc=(0,-.318,z),rot=(r,0,0),bevel=.003,detail=False)      # heavy lids
        brow=lambda u,v:((u-.5)*.255*(1-.16*v)*(1+.0*v),-.392+.215*v-.030*(1-abs(u-.5)*2)*(1-v)+.050*(abs(u-.5)*2)**2*(1-v),.556+.064*v**.8-.040*(abs(u-.5)*2)**2.0-.014*(1-v)-.030*(1-abs(u-.5)*2)*(1-v)-.010)
        k.surface('bone','Eye',brow,[(.02,.98,.02,.62,None,0,.22),(.10,.90,.64,.98,'slate',-.002,.20)],th=.024,gap=.006)
        if has('bands'): k.surface('mark_teal','Eye',brow,[(.455,.545,.10,.58,None,.003,.05)],th=.005,gap=0,**N)
        k.bolts('steel_worn','Eye',[(x*.070,-.300,.584) for x in(-1,1)],.0058,(0,-.3,1))
        cheek=lambda u,v:(.086+.030*sin(pi*min(1,u*.9+.1))-.030*v,-.372+.190*u+.030*v,.525-.120*v)
        k.surface('bone_dark','Eye',cheek,[(.02,.98,.04,.60,None,.004,.20),(.10,.90,.64,.98,'slate_dark',.002,.20)],th=.018,gap=.006,**M)
        k.prism('gunmetal','Eye',[(-.060,-.055),(.060,-.055),(.045,.0),(-.045,.0)],.060,(0,-.300,.405),(14,0,0),.006,axis='Y')          # jaw
        k.louvre('Eye',(.066,.030,.014),(0,-.338,.386),(16,0,0),3)
        for x,z,r in((.052,.430,.0125),(.076,.446,.0085)): k.lens('Eye',r,(x,-.345,z),(0,0,8))                                         # small range finders, one side only
        k.box('lamp_amber','Eye',(.020,.006,.006),(-.062,-.352,.433),bevel=.001,**N)
        k.cables('Eye',[(.070,-.235,.415),(.105,-.205,.390),(.115,-.140,.395)],3,.0060,.010,seed=5,**M)
        # ---- thrusters: armoured cowls hanging off a stub wing
        k.prism('gunmetal','Body',[(-.050,-.026),(.055,-.022),(.045,.024),(-.040,.026)],.150,(.235,.085,.470),(0,0,0),.008,axis='X',**M); k.tube('steel_worn','Body',[(.150,.030,.495),(.225,.030,.505),(.290,.060,.500)],.012,**M); k.cables('Body',[(.165,.130,.500),(.225,.150,.515),(.285,.150,.500)],3,.006,.009,seed=9,**M)
        with k.group(loc=POD,rot=(0,0,0)):
            k.lathe('gunmetal','Pod_L',[(.084,-.070),(.098,-.064),(.104,-.030),(.102,.036),(.092,.052),(.082,.052),(.080,.030),(.086,-.040),(.076,-.066)],verts=24,**MN)
            k.cyl('char','Pod_L',.082,.010,(0,0,-.010),bevel=0,verts=20,**MN); k.ring('lens_cyan','Pod_L',.070,.060,.008,(0,0,-.046),bevel=.002,verts=24,**MN); k.ring('black_steel','Pod_L',.050,.020,.020,(0,0,-.050),bevel=.004,verts=20,**MN)
            k.lathe('steel_worn','Rotor_L',[(0,-.044),(.012,-.040),(.022,-.030),(.024,-.018)],verts=16,**MN)
            for i in range(9):
                with k.group(rot=(0,0,40*i)): k.box('gunmetal','Rotor_L',(.050,.020,.004),(.048,0,-.026),(34,0,0),.001,**MN)
            def cap(u,v):        # closed armoured nacelle; the lift fan only shows from below
                a=(u-.5)*2*radians(100); y=-.165+.375*v; w=mixk(v,[(0,.070),(.35,.118),(.70,.110),(1,.058)]); t=mixk(v,[(0,.018),(.35,.074),(.65,.080),(1,.030)]); s,c=sin(a),cos(a); p=2.8; q=(abs(s)**p+abs(c)**p)**(-1/p); return (w*s*q,y,-.018+(t+.018)*c*q)
            k.centre=Vector((0,0,-.02)); k.shell('black_steel','Pod_L',[(-.030,.085,.125,-180,180,.01),(.015,.095,.140,-180,180,.012),(.050,.070,.105,-180,180,.02)],.012,14,power=2.6,**MN)
            k.surface('bone','Pod_L',cap,[(.30,.70,.03,.30,None,.004,.18),(.22,.485,.315,.70,None,.009,.12),(.515,.78,.315,.70,None,.009,.12),(.30,.70,.80,.98,None,.003,.22)],th=.016,gap=.006,**M)
            k.surface('slate','Pod_L',cap,[(.02,.20,.20,.74,None,.005,.16),(.80,.98,.20,.74,None,.005,.16),(.30,.70,.71,.79,'gunmetal',.0,.05)],th=.014,gap=.006,**M)
            for i in range(4): k.surface('black_steel','Pod_L',cap,[(.56,.72,.40+.055*i,.425+.055*i,None,.0115,.2)],th=.006,gap=.0,res=.03,**MN)
            if has('bands'): k.surface('mark_teal','Pod_L',cap,[(.32,.36,.36,.66,None,.0115,.05)],th=.005,gap=0,**MN)
            if has('wraps'): k.bolts('steel_worn','Pod_L',[(x,y,.080) for x,y in((-.030,-.030),(.030,-.030),(-.030,.080),(.030,.080))],.0050,**M)
            k.box('lens_cyan','Pod_L',(.005,.060,.006),(.114,.020,-.020),bevel=.001,**MN); k.louvre('Pod_L',(.070,.030,.020),(0,-.150,.002),(-20,0,0),3,mirror=True)
            for i in range(4): k.box('black_steel','Pod_L',(.010,.016,.050),(.085-.02*i,.150-.004*i*i,-.012),(8,0,20+8*i),.002,**MN) if False else None
            k.centre=Vector((0,.02,.47))
        # ---- tail: twin nozzles, radiator, swept blades
        k.box('gunmetal','Body',(.150,.075,.075),(0,.300,.520),(-6,0,0),.010);
        for x in(-1,1):
            k.lathe('burnt','Body',[(.030,-.035),(.036,-.02),(.038,.02),(.046,.050),(.040,.050),(.030,.020)],(x*.043,.350,.516),(0,0,0),20,axis='Y',**N) if False else None
            with k.group(loc=(x*.043,.338,.518),rot=(-90,0,0)): k.lathe('burnt','Body',[(.024,-.02),(.034,-.012),(.036,.018),(.043,.048),(.037,.048),(.028,.012)],verts=20,**N); k.cyl('lens_cyan','Body',.023,.004,(0,0,.012),bevel=0,verts=18,**N)
        for i in range(6): k.box('black_steel','Body',(.118,.006,.050),(0,.262+.012*i,.572-.004*i),(-8,0,0),.0015,**N)
        if has('fins'):
         with k.group(loc=(.112,.165,.612),rot=(0,-30,0)):
            k.cyl('gunmetal','Fin_L',.024,.115,(.0,.02,0),axis='Y',bevel=.005,verts=16,**MN); k.bolts('steel_worn','Fin_L',[(.0,-.040,.0)],.010,(0,-1,0),**M)
            k.prism('gunmetal','Fin_L',[(-.010,-.030),(.045,-.030),(.150,.160),(.250,.420),(.170,.300),(.060,.120),(-.010,.075)],.016,axis='Z',bevel=.005,**M)
            k.prism('bone','Fin_L',[(.030,-.045),(.062,-.040),(.168,.140),(.292,.470),(.205,.310),(.085,.095)],.024,(0,0,.002),axis='Z',bevel=.006,**M)
            k.prism('mark_teal','Fin_L',[(.150,.150),(.180,.200),(.205,.262),(.172,.212)],.027,(0,0,.002),axis='Z',bevel=.002,**MN); k.piston('Body','Fin_L',(-.045,.045,-.045),(.060,.085,-.006),.0085,**M)
        if has('antenna'): k.tube('black_steel','Antenna',[(-.062,.215,.620),(-.070,.255,.720),(-.078,.330,.850)],lambda t:.0052*(1-t*.6)); k.cyl('gunmetal','Antenna',.012,.040,(-.063,.220,.638),bevel=.003,verts=12,**N); k.sphere('lamp_amber','Antenna',.0055,(-.078,.331,.853),seg=8)
        # ---- belly: tool rack and skid
        k.box('gunmetal','Body',(.110,.230,.040),(0,.02,.305),bevel=.010,taper=(1.2,1.1)); k.cyl('black_steel','Body',.048,.030,(0,.03,.280),bevel=.006,verts=22,**N); k.cyl('lens_cyan','Body',.026,.006,(0,.03,.263),bevel=0,verts=18,**N)
        k.tube('steel_worn','Body',[(.070,-.130,.335),(.085,-.110,.268),(.085,.130,.268),(.070,.160,.335)],.0085,**M)
        # ---- arms: heavy joints, open frame, armour outside, pistons inside
        k.sphere('gunmetal','ArmA_L',.050,A,seg=18,**M); k.ring('black_steel','ArmA_L',.062,.040,.030,A,(0,90,-30),bevel=.006,verts=20,**MN); k.shell('bone','ArmA_L',[(-.045,.050,.055,20,160,0,A[0]),(.0,.070,.074,5,175,0,A[0]),(.045,.050,.055,20,160,0,A[0])],.014,8,loc=(0,A[1],A[2]),bevel=.004,**M)
        with k.along(A,B):
            for y in(-.020,.020): k.box('gunmetal','ArmA_L',(.030,.014,.145),(0,y,.080),bevel=.004,**M)
            k.shell('bone','ArmA_L',[(.032,.036,.046,5,175),(.080,.046,.054,-6,186),(.128,.036,.044,8,172)],.012,8,power=2.8,bevel=.004,**M); k.cables('ArmA_L',[(-.02,0,.01),(-.034,.004,.08),(-.02,0,.15)],3,.0050,.006,seed=3,**M)
        k.cyl('black_steel','ArmB_L',.044,.076,B,bevel=.008,verts=20,**M); k.cyl('steel_worn','ArmB_L',.027,.090,B,bevel=.005,verts=16,**MN); k.bolts('black_steel','ArmB_L',[(B[0],B[1],B[2]+.045)],.012,**M)
        with k.along(B,C):
            k.box('gunmetal','ArmB_L',(.034,.036,.190),(0,0,.105),bevel=.006,taper=(.8,.8),**M)
            k.shell('bone','ArmB_L',[(.022,.036,.040,-5,185),(.075,.056,.060,-22,202),(.150,.044,.046,-10,190),(.185,.034,.036,20,160)],.014,9,power=2.9,bevel=.004,**M); k.shell('slate','ArmB_L',[(.060,.0605,.0645,60,120),(.110,.0605,.0640,55,125),(.150,.050,.052,65,115)],.008,5,bevel=.002,**MN)
            k.piston('ArmB_L','ArmB_L',(-.028,-.020,.015),(-.022,-.018,.180),.0095,**M); k.hose('ArmB_L',[(-.006,.026,.02),(-.018,.052,.09),(-.004,.030,.185)],.0075,**M)
        # ---- hands: three steel claws round a cutting torch
        with k.group(loc=C):
            k.cyl('gunmetal','Hand_L',.040,.052,(0,-.006,0),axis='Y',bevel=.007,verts=20,**M); k.ring('black_steel','Hand_L',.046,.032,.016,(0,-.012,0),axis='Y',bevel=.003,verts=22,**MN)
            k.lathe('burnt','Hand_L',[(.014,0),(.016,.020),(.010,.052),(.006,.066)],(0,-.030,0),(180,0,0),verts=14,axis='Y',**MN); k.cyl('lens_cyan','Hand_L',.0052,.012,(0,-.098,0),axis='Y',bevel=.001,verts=10,**MN)
            for i,a in enumerate((90,210,330)):
                with k.group(rot=(0,a,0)):
                    n=f'Claw{i+1}_L'; k.cyl('black_steel',n,.013,.034,(0,-.022,.030),axis='X',bevel=.003,verts=14,**MN)
                    k.prism('steel_worn',n,[(-.012,.022),(-.050,.052),(-.092,.046),(-.140,.004),(-.096,.026),(-.056,.032),(-.018,.012)],.022,axis='X',bevel=.004,**M); k.prism('bone_dark',n,[(-.018,.038),(-.050,.060),(-.088,.054),(-.080,.044),(-.050,.046)],.028,axis='X',bevel=.004,**MN)
        if skin: k.centre=Vector((0,.02,.47)); SK['fn'](k)
    return k.build()
