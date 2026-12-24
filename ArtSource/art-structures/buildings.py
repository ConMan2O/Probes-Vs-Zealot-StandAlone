from common import *
A={}
from theme import petal,inlay,gem
def asset(**m):
    def w(f): A[f.__name__]=dict(build=f,**m); return f
    return w
def B(**k): return {n:((x,y,z),(x,y,z+.15),p) for n,(x,y,z,p) in k.items()}

from calm import *
# Low field structures. Sizes below are true proportions for a building one unit wide; see calm.py for the z factor.

# ------------------------------------------------------------------ Depot: bunker with one wide ramp mouth
def depot_an(ac,arm):
    life(arm,[("Door",(0,0,-.3)),("Vent",(0,0,-.12))],240,lambda P,t:P.loc("Door",0,0,-.05*breathe(t)),lambda P,t:P.loc("Door",0,0,-.46*ac.curve(t,[(0,0),(.3,1),(.6,1),(.95,0),(1,0)])))
class Lean(grim.Kit):
    """grim with two bevel steps at most: for models with many small plates"""
    def _put(self,bm,role,bone,loc,rot,bevel,segs,mirror,detail,angle=25): return ac.Kit._put(self,bm,role,bone,loc,rot,bevel,2 if bevel>.0045 else 1,mirror,detail,angle)
GRIM=dict(kit=grim.Kit,kw=dict(scale=.42,wear=.55,groove=.0030))
@asset(bones=bones(4,Root=(0,0,0,None),Body=(0,0,.08,R),Door=(0,-.10,.22,"Body"),Vent=(-.09,.24,.52,"Body"),Core=(0,-.2,.40,"Body")),anim=depot_an,**GRIM)
def Depot(k):
    B_="Body"; M=dict(mirror=True)
    with true(k,4):
        skid(k)
        # ---- inner hull: dark, shows in every gap
        mass(k,"char",B_,.86,.44,.05,.455,ch=.09,top=.86,at=(0,.22)); k.box("char",B_,(.53,.20,.38),(0,.03,.25),bevel=.006,detail=False)
        prof=[(-.455,.05),(-.455,.14),(-.195,.385),(.12,.485),(.34,.43),(.40,.05)]
        k.prism("black_steel",B_,prof,.165,(.345,0,0),bevel=.008,axis='X',detail=False,**M)
        # ---- flank walls. Left and right are cut differently: the right one has been repaired
        for s in(1,-1):
            x0,x1=(.263,.427) if s>0 else (-.427,-.263)
            nose=strip(prof[0],prof[1],x0,x1); slope=strip(prof[1],prof[2],x0,x1); top=strip(prof[2],prof[3],x0,x1); rear=strip(prof[3],prof[4],x0,x1)
            panel(k,"slate_dark",B_,nose,(0,1,.0,1),th=.016,cuts=.02)
            if s<0: panel(k,"slate",B_,slope,(0,1,.02,.98),th=.020,cuts=(.03,.03,.045,.012),detail=True)
            else: panel(k,"slate",B_,slope,(0,1,.02,.46),th=.020,cuts=.02); panel(k,"bone_dark",B_,slope,(.02,1,.48,.98),th=.016,cuts=(.012,.05,.02,.02)); panel(k,"slate_dark",B_,slope,(.30,.86,.56,.86),th=.008,lift=.016,cuts=.012)
            panel(k,"slate",B_,top,(0,1,.0,.70),th=.022,cuts=(.02,.02,.04,.04),detail=s>0); panel(k,"gunmetal",B_,top,(.08,.92,.74,.98),th=.010,cuts=.008); panel(k,"slate_dark",B_,rear,(0,1,.03,.97),th=.018,cuts=.03)
            with on(k,slope,.5,.08,.020): pbolts(k,B_,[(-.055,0),(.055,0)])
            with on(k,top,.5,.62,.022): pbolts(k,B_,[(-.055,0),(.055,0)])
            for v in(.80,.92):
                with on(k,top,.5,v,.012): k.box("c_void",B_,(.09,.010,.008),(0,0,0),bevel=0,detail=False)
            # outer side: two plates over the hull, a dark service bay between them
            side=[Vector((.4275,y,z)) for y,z in((-.455,.05),(.40,.05),(.40,.485),(-.455,.485))]
            if s<0: side=[Vector((-p.x,p.y,p.z)) for p in(side[1],side[0],side[3],side[2])]
            Y=lambda y:(y+.455)/.855 if s>0 else 1-(y+.455)/.855
            Z=lambda z:(z-.05)/.435
            f=lambda *P:[(Y(y),Z(z)) for y,z in(P if s>0 else P[::-1])]
            panel(k,"slate",B_,side,f((-.45,.07),(-.13,.07),(-.13,.385),(-.20,.36),(-.45,.125)),th=.024,cuts=.016,detail=True)
            panel(k,"slate",B_,side,f((.10,.07),(.385,.07),(.33,.42),(.115,.465),(.10,.46)),th=.024,cuts=.022)
            panel(k,"gunmetal",B_,side,f((-.115,.30),(.085,.30),(.085,.45),(-.115,.39)),th=.012,cuts=.012)
            if s>0:
                with on(k,side,Y(-.015),Z(.18),.002): k.louvre(B_,(.150,.150,.030),(0,-.006,0),(0,0,0),5)
                with on(k,side,Y(.235),Z(.23),.024): hatch(k,B_,.11,.17,"slate_dark")
            else:
                with on(k,side,Y(-.015),Z(.175),.0): bottles(k,B_,3,.026,.17,"deep_teal")
                with on(k,side,Y(-.29),Z(.15),.024): k.box("slate_dark",B_,(.12,.010,.07),(0,0,0),bevel=.004,detail=False); pbolts(k,B_,[(-.05,-.02),(.05,-.02),(-.05,.02),(.05,.02)],.005)
        # ---- the mouth: deep frame, rams on both sides, lamps under the hood
        k.box("c_void",B_,(.52,.03,.34),(0,-.062,.24),bevel=0,detail=False)
        for s in(1,-1):
            k.box("gunmetal",B_,(.030,.11,.30),(.247*s,-.14,.22),bevel=.006,detail=False)
            for z in(.14,.22,.30): k.box("black_steel",B_,(.012,.13,.018),(.262*s,-.30,z-.05),(0,0,0),bevel=.003,detail=False) if z<.3 else None
            ram(k,B_,B_,(.236*s,-.375,.115),(.236*s,-.205,.335),.013)
        hood=[(-.315,.355),(-.285,.425),(-.07,.505),(.10,.505),(.10,.36),(-.05,.36)]
        k.prism("black_steel",B_,hood,.515,bevel=.008,axis='X',detail=False)
        lip=strip(hood[0],hood[1],-.258,.258); sl=strip(hood[1],hood[2],-.258,.258); tp=strip(hood[2],hood[3],-.258,.258)
        panel(k,"slate_dark",B_,lip,(0,1,.0,1),th=.016,cuts=.014)
        panel(k,"slate",B_,sl,[(0,.02),(.64,.02),(.64,.55),(.70,.68),(.70,.98),(0,.98)],th=.022,cuts=(.03,.004,.004,.004,.012,.02),detail=True)
        panel(k,"deep_teal",B_,sl,[(.66,.02),(1,.02),(1,.98),(.72,.98),(.72,.66),(.66,.53)],th=.022,cuts=(.004,.03,.02,.012,.004,.004))
        panel(k,"slate_dark",B_,tp,(0,1,.04,.96),th=.016,cuts=.018)
        with on(k,sl,.33,.5,.022): panel(k,"slate",B_,[Vector((-.13,0,-.07)),Vector((.10,0,-.07)),Vector((.10,0,.045)),Vector((-.13,0,.045))],th=.007,cuts=.014,bevel=.003); pbolts(k,B_,[(-.155,-.085),(-.155,.075),(.150,-.085)],.0075)
        with on(k,sl,.85,.5,.022): pbolts(k,B_,[(.050,-.085),(.050,.080),(-.035,.080)],.0075)
        k.box("gunmetal",B_,(.49,.05,.030),(0,-.235,.350),bevel=.006,detail=False)
        for x in(-.16,.16):
            with k.group(loc=(x,-.268,.342),rot=(18,0,0)): lampbox(k,B_,"l_cyan",.045,.013,"Core")
        k.hose(B_,[(-.215,-.235,.335),(-.222,-.20,.27),(-.232,-.17,.20),(-.225,-.16,.125)],.009)
        # ---- shutter
        k.box("gunmetal","Door",(.455,.022,.235),(0,-.108,.23),bevel=.005,detail=False)
        for i in range(4): k.box("slate_dark","Door",(.44,.022,.046),(0,-.120,.143+.056*i),(-9,0,0),bevel=.006,detail=False)
        k.box("steel_worn","Door",(.10,.014,.012),(0,-.136,.135),bevel=.003,detail=False)
        # ---- ramp
        k.prism("gunmetal",R,[(-.482,.056),(-.12,.13),(-.02,.13),(-.02,.03),(-.482,.03)],.47,bevel=.005,axis='X',detail=False)
        rp=strip((-.482,.056),(-.12,.13),-.235,.235)
        with small(k):
            for i in range(9):
                with on(k,rp,.5,.07+.105*i,.0): k.box("steel_worn" if i%4 else "black_steel",R,(.37,.010,.012),(0,-.003,0),bevel=.003,detail=False)
        for u in(.045,.955): panel(k,"slate_dark",R,rp,(u-.045,u+.045,.02,.98),th=.018,cuts=.008,gap=.004)
        # ---- roof: intake cowl to the left, fan to the right, and the pipe that joins them
        rf=faces(.86,.44,.05,.455,.09,.86,(0,.22))["T"]
        panel(k,"slate_dark",B_,rf,(.03,.97,.42,.97),th=.012,cuts=.05)
        with k.group(loc=(-.10,.255,.472)):
            mass(k,"gunmetal",B_,.25,.19,-.01,.022,ch=.02,top=.98); mass(k,"slate","Vent",.215,.155,.012,.070,ch=.03,top=.90)
            with k.group(loc=(0,-.082,.040),rot=(-8,0,0)): k.louvre("Vent",(.15,.034,.014),(0,0,0),(0,0,0),2)
            for i in range(4): k.box("c_void","Vent",(.12,.010,.004),(0,-.036+.026*i,.0705),bevel=0,detail=False)
        with k.group(loc=(.155,.27,.465)):
            k.ring("gunmetal",B_,.082,.062,.040,(0,0,.012),bevel=.006,verts=22,detail=False); k.cyl("c_void",B_,.063,.006,(0,0,.005),bevel=0,verts=16,detail=False); k.cyl("black_steel",B_,.018,.030,(0,0,.014),bevel=.004,verts=12,detail=False)
            with small(k):
                for i in range(7):
                    with k.group(rot=(0,0,360/7*i)): k.box("steel_worn",B_,(.046,.022,.003),(.038,0,.012),(28,0,0),bevel=.001,detail=False)
                for a in(0,90): k.box("black_steel",B_,(.145,.008,.006),(0,0,.032),(0,0,a+20),bevel=.002,detail=False)
        k.hose(B_,[(.02,.30,.488),(.055,.325,.495),(.085,.33,.488)],.013)
        # ---- back: louvre, ladder, locker
        bk=faces(.86,.44,.05,.455,.09,.86,(0,.22))["B"]
        panel(k,"slate",B_,bk,(.02,.35,.04,.96),th=.018,cuts=.03,detail=True); panel(k,"slate_dark",B_,bk,(.37,.98,.60,.96),th=.018,cuts=.02)
        with on(k,bk,.68,.33,.0): k.louvre(B_,(.26,.16,.034),(0,-.008,0),(0,0,0),5)
        with on(k,bk,.19,.52,.018): ladder(k,B_,.075,.33,7)

# ------------------------------------------------------------------ Library: archive vault, an armoured core between two banks of data stacks
def lib_an(ac,arm):
    life(arm,[("Slab",(0,0,-.28)),("Cap",(0,0,-.2))],270,lambda P,t:P.loc("Cap",0,0,.035*breathe(t)),lambda P,t:P.loc("Cap",0,0,.09*breathe(t)))
@asset(bones=bones(4,Root=(0,0,0,None),Body=(0,0,.08,R),Slab=(0,.03,.33,"Body"),Cap=(0,.06,.54,"Slab"),Core=(0,-.2,.45,"Slab")),anim=lib_an,**{**GRIM,"kit":Lean})
def Library(k):
    B_="Body"
    with true(k,4):
        skid(k)
        # ---- base slab: long thick plates, the seams never line up from side to side
        a1=(.86,.84,.05,.262,.12,.95); mass(k,"char",B_,*a1,bevel=.008); q=faces(*a1)
        panel(k,"slate_dark",B_,q["F"],(0,.40,.05,.97),th=.024,gap=.006,cuts=.005,detail=True); panel(k,"slate_dark",B_,q["F"],(.60,1,.05,.97),th=.024,gap=.006,cuts=.005)
        panel(k,"slate",B_,q["R"],(0,.56,.05,.97),th=.024,gap=.006,cuts=.005,detail=True); panel(k,"slate",B_,q["R"],(.80,1,.05,.97),th=.024,gap=.006,cuts=.005)
        panel(k,"slate",B_,q["L"],(0,.30,.05,.97),th=.024,gap=.006,cuts=.005); panel(k,"slate",B_,q["L"],[(.32,.05),(1,.05),(1,.97),(.46,.97),(.46,.60),(.32,.60)],th=.024,cuts=(.016,.016,.016,.004,.004,.012),detail=True)
        panel(k,"slate_dark",B_,q["B"],(0,.26,.05,.97),th=.024,gap=.006,cuts=.005); panel(k,"slate_dark",B_,q["B"],(.74,1,.05,.97),th=.024,gap=.006,cuts=.005)
        for c in("FL","FR"):                                     # intakes in the front corners
            with on(k,q[c],.5,.5,.0): k.louvre(B_,(.115,.125,.040),(0,-.006,0),(0,0,0),4)
        for c in("BR",): panel(k,"slate",B_,q[c],(.02,.98,.05,.97),th=.022,gap=.006,cuts=.005)
        panel(k,"bone_dark",B_,q["BL"],(.02,.98,.05,.97),th=.022,gap=.006,cuts=.005)
        # entrance: three steps up to a plain steel door
        for a,b in((.04,.36),(.64,.96)):
            with on(k,q["F"],(a+b)/2,.72,.024): k.box("c_void",B_,(.17,.008,.012),(0,.001,0),bevel=0,detail=False); pbolts(k,B_,[(-.105,0),(.105,0)],.007)
        with on(k,q["F"],.5,.90,.030): lampbox(k,B_,"l_violet",.040,.009,"Core")
        with on(k,q["F"],.5,.46,.0): hatch(k,B_,.115,.150,"gunmetal"); k.box("black_steel",B_,(.165,.050,.016),(0,-.020,.092),(-10,0,0),bevel=.004,detail=False)
        for i in range(2): k.box("gunmetal",R,(.15-.0*i,.030,.018),(0,-.452+.024*i,.062+.018*i),bevel=.004,detail=False)
        # deck, and the dark well the core stands in
        k.prism("slate_dark",B_,cut(.402,.115,.392),.016,(0,0,.268),bevel=.005,axis='Z',detail=False)
        mass(k,"char","Slab",.34,.64,.20,.385,ch=.03,top=1,at=(0,.0),bevel=.004)
        # ---- data stacks: two banks of thick cartridges in a dark rack; one is a spare in other paint, one stands half drawn, one is out
        prof=[(.162,.278),(.396,.278),(.396,.425),(.322,.560),(.162,.560)]
        def fq(s,a,b,y0,y1): A=[Vector((s*a[0],y0,a[1])),Vector((s*a[0],y1,a[1])),Vector((s*b[0],y1,b[1])),Vector((s*b[0],y0,b[1]))]; return A if s>0 else [A[1],A[0],A[3],A[2]]
        for s in(1,-1):
            k.prism("char","Slab",[(x*s,z) for x,z in((.165,.27),(.360,.27),(.360,.405),(.300,.515),(.165,.515))][::s],.66,(0,0,0),bevel=.004,axis='Y',detail=False)
            for i in range(6):
                y=-.2625+.105*i; out=s>0 and i==3; up=.030 if s<0 and i==4 else 0
                if out:                                          # empty slot: two rails and a small lamp
                    for x in(.20,.29): k.box("steel_worn","Slab",(.012,.075,.012),(x,y,.518),bevel=0,detail=False)
                    k.box("l_violet","Core",(.030,.010,.005),(.245,y,.5185),bevel=0,detail=False); continue
                P=[(x,z+up) for x,z in prof]; role="bone_dark" if s<0 and i==1 else "slate"
                k.prism("black_steel","Slab",[(x*s,z) for x,z in P][::s],.066,(0,y,0),bevel=.005,axis='Y',detail=False)
                panel(k,role,"Slab",fq(s,P[3],P[4],y-.033,y+.033),(0,1,.04,.97),th=.014,cuts=.008,gap=.004); panel(k,role if role!="slate" else "slate_dark","Slab",fq(s,P[2],P[3],y-.033,y+.033),(0,1,.05,.95),th=.014,cuts=.008,gap=.004); panel(k,role,"Slab",fq(s,P[1],P[2],y-.033,y+.033),(0,1,.30,.95),th=.012,cuts=.008,gap=.004)
                with on(k,fq(s,P[3],P[4],y-.033,y+.033),.5,.70,.014),small(k): k.box("black_steel","Slab",(.030,.014,.012),(0,-.004,0),bevel=.003,detail=False)
            k.box("gunmetal","Slab",(.020,.66,.026),(s*.405,0,.318),bevel=.005,detail=False)      # retaining bar
            for y in(-.342,.342):                                # end frames
                pr=[(.150,.270),(.408,.270),(.408,.435),(.332,.580),(.150,.580)]; k.prism("gunmetal","Slab",[(x*s,z) for x,z in pr][::s],.036,(0,y,0),bevel=.006,axis='Y',detail=False)
                e=1 if y>0 else -1; x0,x1=(.150*s,.408*s); lr=(x0,x1) if (s>0)==(e<0) else (x1,x0); q_=[Vector((lr[0],y+.018*e,.285)),Vector((lr[1],y+.018*e,.285)),Vector((lr[1],y+.018*e,.580)),Vector((lr[0],y+.018*e,.580))]
                o=[(.04,.04),(.96,.04),(.96,.50),(.70,.96),(.04,.96)]
                if lr[0]==x1: o=[(1-u,v) for u,v in o][::-1]
                panel(k,"slate" if e<0 else "slate_dark","Slab",q_,o,th=.018,cuts=.012,detail=e<0)
                U=(lambda u:u) if lr[0]==x0 else (lambda u:1-u)
                with on(k,q_,U(.5),.5,.018): pbolts(k,"Slab",[((U(.14)-.5)*.258,-.115),((U(.86)-.5)*.258,-.115),((U(.14)-.5)*.258,.105)],.0085)
        # ---- armoured core: one long casket standing in the well, slit in front, held by four clamps
        c1=(.244,.56,.27,.700,.055,(.84,.94),(0,.015)); mass(k,"black_steel","Cap",*c1[:4],ch=.055,top=(.84,.94),at=(0,.015),bevel=.007); f=faces(*c1)
        for c in("R","L"):
            for a,b in((0,.36),(.37,.74),(.75,1)): panel(k,"slate","Cap",f[c],(a,b,.40,.97),th=.016,gap=.006,cuts=.008,detail=a==.37)
        for c in("FR","FL","BR","BL"): panel(k,"slate_dark" if c!="BL" else "slate","Cap",f[c],(.03,.97,.36,.97),th=.016,gap=.004,cuts=.008)
        panel(k,"slate_dark","Cap",f["B"],(.04,.96,.40,.97),th=.016,gap=.004,cuts=.010)
        for a,b in((.02,.38),(.62,.98)): panel(k,"slate","Cap",f["F"],(a,b,.30,.97),th=.022,gap=.004,cuts=.008)
        with on(k,f["F"],.5,.64,.0):
            k.box("c_void","Cap",(.030,.006,.255),(0,-.002,0),bevel=0,detail=False); k.box("l_violet","Cap",(.011,.006,.170),(0,-.006,0),bevel=0,detail=False)
            for z in(-.055,0,.055): k.box("black_steel","Cap",(.032,.012,.009),(0,-.012,z),bevel=.002,detail=False)
        t=f["T"]
        panel(k,"slate","Cap",t,[(.02,.13),(.24,.01),(.76,.01),(.98,.13),(.98,.27),(.02,.27)],th=.018,cuts=.008,detail=True); panel(k,"slate_dark","Cap",t,[(.02,.75),(.98,.75),(.98,.87),(.76,.99),(.24,.99),(.02,.87)],th=.018,cuts=.008)
        for a,b,r in((.02,.27,"slate"),(.73,.98,"slate")): panel(k,r,"Cap",t,(a,b,.285,.735),th=.018,cuts=.008)
        # lid in a shallow recess on top: worn plate, two hinges, pull bar
        k.box("c_void","Cap",(.094,.225,.004),(0,.022,.702),bevel=0,detail=False); lid=[Vector((-.040,-.080,.702)),Vector((.040,-.080,.702)),Vector((.040,.124,.702)),Vector((-.040,.124,.702))]
        panel(k,"deep_teal","Cap",lid,(0,1,0,.60),th=.024,cuts=.010,detail=True); panel(k,"gunmetal","Cap",lid,(0,1,.62,1),th=.018,cuts=.010)
        k.box("steel_worn","Cap",(.050,.012,.016),(0,-.020,.732),bevel=.004,detail=False)
        for x in(-.024,.024): k.cyl("black_steel","Cap",.009,.018,(x,.086,.724),bevel=.002,verts=12,detail=False)
        with on(k,t,.5,.14,.018): pbolts(k,"Cap",[(-.055,.012),(.055,.012)],.0085)
        with on(k,t,.5,.87,.018): pbolts(k,"Cap",[(-.055,-.010),(.055,-.010)],.0085)
        for s in(1,-1):
            for y in(-.155,.175): k.box("gunmetal","Slab",(.052,.056,.040),(s*.146,y,.545),bevel=.007,detail=False); k.box("black_steel","Slab",(.018,.040,.075),(s*.128,y,.545),bevel=.004,detail=False)
            k.cables("Slab",[(s*.146,-.235,.372),(s*.148,-.19,.396),(s*.150,.02,.398),(s*.148,.22,.396),(s*.146,.27,.372)],2,.0065,.006,seed=4+s)
        # ---- service side (right): louvre and two hoses climbing into the rack; back: big louvre, ladder and a locker
        with on(k,q["R"],.68,.5,.0): k.louvre(B_,(.13,.13,.034),(0,-.004,0),(0,0,0),5)
        k.hose(B_,[(.424,.19,.20),(.436,.19,.27),(.430,.19,.33),(.398,.19,.365)],.013); k.hose(B_,[(.424,.23,.20),(.434,.23,.27),(.428,.23,.35),(.394,.23,.40)],.010)
        with on(k,q["B"],.5,.5,.0): k.louvre(B_,(.34,.15,.036),(0,-.006,0),(0,0,0),6)
        with on(k,q["L"],.39,.40,.024): pbolts(k,B_,[(-.10,-.07),(-.10,.0),(.12,-.07)],.0075)
        with k.group(loc=(0,.335,.44),rot=(0,0,180)): ladder(k,"Slab",.075,.24,5); k.box("gunmetal","Slab",(.13,.012,.30),(0,.0,0),bevel=.004,detail=False)

# ------------------------------------------------------------------ Market: squat vault, one round hatch
def market_an(ac,arm):
    life(arm,[("Hatch",(0,0,-.10))],240,lambda P,t:P.loc("Hatch",0,0,.03*breathe(t)),lambda P,t:P.loc("Hatch",0,0,.09*breathe(t)))
@asset(bones=bones(4,Root=(0,0,0,None),Body=(0,0,.08,R),Hatch=(0,.0,.40,"Body"),Core=(0,-.4,.2,"Body")),anim=market_an,**GRIM)
def Market(k):
    B_="Body"
    with true(k,4):
        skid(k,feet=False)
        k.prism("char",B_,octo(.425),.285,(0,0,.193),bevel=.008,axis='Z',scale2=.78,detail=False); k.prism("black_steel",B_,octo(.31),.05,(0,0,.345),bevel=.008,axis='Z',scale2=.96,detail=False)
        Q=quads(octo(.425),.05,.335,.78)
        Q={n:max(Q,key=lambda f,a=a:(f[0]+f[1]).x*cos(a)+(f[0]+f[1]).y*sin(a)) for n,a in(("R",0),("B",pi/2),("L",pi),("F",pi*1.5))}
        # ---- four leaning corner buttresses, each a dark frame under two plates
        for n,a in enumerate((45,135,225,315)):
            with k.group(rot=(0,0,a)):
                pr=[(.500,.055),(.500,.125),(.372,.345),(.265,.368),(.265,.055)]
                k.prism("black_steel",B_,pr,.27,bevel=.008,axis='Y',detail=False)
                low=[Vector((x,y,z)) for x,y,z in((.500,-.135,.055),(.500,.135,.055),(.500,.135,.125),(.500,-.135,.125))]; sl=[Vector((x,y,z)) for x,y,z in((.500,-.135,.125),(.500,.135,.125),(.372,.135,.345),(.372,-.135,.345))]; tp=[Vector((x,y,z)) for x,y,z in((.372,-.135,.345),(.372,.135,.345),(.265,.135,.368),(.265,-.135,.368))]
                panel(k,"gunmetal",B_,low,(.05,.95,.05,1),th=.016,cuts=.018)
                if n==3: panel(k,"slate",B_,sl,(0,.60,.02,.98),th=.024,cuts=(.03,.004,.004,.045),detail=True); panel(k,"bone_dark",B_,sl,(.62,1,.02,.98),th=.018,cuts=(.004,.03,.045,.004))
                elif n==1: panel(k,"slate",B_,sl,(0,1,.02,.44),th=.024,cuts=(.03,.03,.006,.006)); panel(k,"slate",B_,sl,(0,1,.46,.98),th=.024,cuts=(.006,.006,.045,.045),detail=True)
                else: panel(k,"slate",B_,sl,(0,1,.02,.98),th=.024,cuts=(.03,.03,.045,.045),detail=True)
                panel(k,"slate_dark",B_,tp,(.06,.94,.05,.95),th=.018,cuts=.016)
                with on(k,sl,.5,.13,.024): pbolts(k,B_,[(-.10,0),(.10,0)],.0085)
                with on(k,sl,.5,.88,.024): pbolts(k,B_,[(-.085,0),(.085,0)],.0075)
                if n in(0,2):
                    with on(k,sl,.5,.52,.024): k.box("c_void",B_,(.10,.008,.010),(0,.001,.02),bevel=0,detail=False); k.box("c_void",B_,(.10,.008,.010),(0,.001,-.005),bevel=0,detail=False)
                # the ram that takes the load of the leaning plate
                for y in(-.152,.152): ram(k,B_,B_,(.455,y,.075),(.355,y,.290),.012)
        # ---- roof: collar, eight dogs, armoured lid
        for i in range(8):
            with k.group(rot=(0,0,45*i)):
                if i%2==0: panel(k,"slate_dark" if i!=4 else "deep_teal",B_,[Vector((.302,-.12,.372)),Vector((.302,.12,.372)),Vector((.225,.09,.372)),Vector((.225,-.09,.372))],(0,1,0,1),th=.012,cuts=.010)
        k.ring("gunmetal",B_,.246,.196,.042,(0,0,.386),bevel=.008,verts=30,detail=False); k.cyl("c_void",B_,.20,.006,(0,0,.378),bevel=0,verts=20,detail=False)
        with small(k):
            for i in range(8):
                with k.group(rot=(0,0,45*i+22.5)): k.box("black_steel",B_,(.060,.040,.020),(.222,0,.414),bevel=.005,detail=False); k.box("steel_worn",B_,(.030,.014,.012),(.205,0,.425),bevel=.003,detail=False)
        k.lathe("slate","Hatch",[(0,.380),(.186,.380),(.190,.392),(.186,.408),(.150,.424),(.146,.418),(.132,.420),(.128,.432),(.06,.442),(0,.442)],verts=28,detail=False)
        k.cyl("gunmetal","Hatch",.060,.018,(0,0,.446),bevel=.004,verts=18,detail=False); k.box("steel_worn","Hatch",(.17,.024,.016),(0,0,.462),(0,0,24),bevel=.005,detail=False)
        for a in(24,204): 
            with k.group(rot=(0,0,a)): k.box("black_steel","Hatch",(.024,.044,.030),(.080,0,.452),bevel=.004,detail=False)
        for i in range(6):
            with k.group(rot=(0,0,60*i+8)): k.box("c_void","Hatch",(.040,.010,.004),(.100,0,.4375),(0,14,0),bevel=0,detail=False)
        k.box("gunmetal",B_,(.13,.070,.055),(0,.262,.400),bevel=.010,detail=False); k.box("gunmetal","Hatch",(.07,.13,.020),(0,.190,.438),bevel=.006,detail=False)
        for s in(1,-1): ram(k,B_,"Hatch",(.085*s,.285,.392),(.075*s,.165,.436),.010)
        # ---- front: a service door in a heavy frame with one lamp
        with on(k,Q["F"],.5,.40,.0):
            k.box("gunmetal",B_,(.235,.060,.215),(0,.004,-.004),bevel=.012,detail=False)
            with k.group(loc=(0,-.028,-.012)): hatch(k,B_,.145,.150,"slate")
            k.box("slate_dark",B_,(.255,.075,.034),(0,-.006,.110),(-12,0,0),bevel=.008,detail=False)
            with k.group(loc=(.0,-.038,.078)): lampbox(k,B_,"l_amber",.065,.011,"Core")
            k.box("black_steel",B_,(.026,.014,.040),(.100,-.030,.0),bevel=.003,detail=False)
        k.box("gunmetal",R,(.21,.060,.022),(0,-.452,.062),bevel=.005,detail=False)
        # ---- sides: right carries gas bottles, left a plated wall with a locker, back the machinery
        with on(k,Q["R"],.5,.40,.0): bottles(k,B_,4,.028,.17,"slate_dark"); k.box("black_steel",B_,(.27,.05,.02),(0,-.022,-.10),bevel=.004,detail=False)
        panel(k,"slate_dark",B_,Q["R"],(.10,.90,.82,.98),th=.016,cuts=.010)
        panel(k,"slate_dark",B_,Q["L"],(.08,.92,.04,.96),th=.018,cuts=.022,detail=True)
        with on(k,Q["L"],.44,.30,.018): locker(k,B_,.13,.095,.045,"gunmetal")
        with on(k,Q["B"],.5,.45,.0): k.louvre(B_,(.23,.17,.040),(0,-.008,0),(0,0,0),6)
        k.hose(B_,[(.13,.365,.30),(.17,.33,.36),(.13,.285,.40),(.07,.268,.405)],.011)

# ------------------------------------------------------------------ MercCenter: ribbed hangar, flat door
def merc_an(ac,arm):
    life(arm,[("Gate",(0,0,-.3)),("Vent",(0,0,-.12))],240,lambda P,t:P.loc("Gate",0,0,-.025*breathe(t)),lambda P,t:P.loc("Gate",0,0,-.50*ac.curve(t,[(0,0),(.3,1),(.6,1),(.95,0),(1,0)])))
@asset(bones=bones(3,Root=(0,0,0,None),Body=(0,0,.08,R),Gate=(0,-.40,.2,"Body"),Vent=(-.09,.17,.50,"Body"),Core=(.29,-.44,.25,"Body")),anim=merc_an,**GRIM)
def MercCenter(k):
    B_="Body"
    with true(k,3):
        skid(k)
        hull=[(-.425,.05),(-.425,.20),(-.262,.448),(.262,.448),(.425,.20),(.425,.05)]; k.prism("char",B_,hull,.79,(0,.02,0),bevel=.008,axis='Y',detail=False)
        # ---- three frames carry the shell; the front one is the heaviest
        rib=lambda g:[(-.455-g,.05),(-.455-g,.215),(-.275-g*.6,.482+g),(.275+g*.6,.482+g),(.455+g,.215),(.455+g,.05)]
        for y,w,g in((-.365,.075,.012),(-.015,.050,.0),(.375,.065,.006)): k.prism("gunmetal",B_,rib(g),w,(0,y,0),bevel=.009,axis='Y',detail=False)
        with small(k):
            for s in(1,-1):
                for y in(-.365,.375):
                    for a,b,n in(((.480,.10),(.480,.17),(1,0,0)),((.42,.285),(.35,.39),(.83,0,.56))):
                        for (x,z) in(a,b): k.bolts("steel_worn",B_,[((x-.006)*s,y,z)],.009,(n[0]*s,0,n[2]))
        # ---- shell plates between the frames: lower wall, shoulder, roof
        def bay(e,y0,y1,s):      # e: edge index from the ground up; s: side
            (x0,z0),(x1,z1)=[(.425,.05),(.425,.20),(.262,.448)][e:e+2]
            return [Vector((x0,y0,z0)),Vector((x0,y1,z0)),Vector((x1,y1,z1)),Vector((x1,y0,z1))] if s>0 else [Vector((-x0,y1,z0)),Vector((-x0,y0,z0)),Vector((-x1,y0,z1)),Vector((-x1,y1,z1))]
        F,A_=(-.325,-.042),(.012,.340)
        for s in(1,-1):
            panel(k,"slate",B_,bay(1,*F,s),(0,1,.02,.98),th=.026,cuts=.020,detail=s>0)
            if s>0: panel(k,"slate",B_,bay(1,*A_,s),(0,.60,.02,.98),th=.026,cuts=.020); panel(k,"deep_teal",B_,bay(1,*A_,s),(.62,1,.02,.98),th=.026,cuts=.020)
            else: panel(k,"bone_dark",B_,bay(1,*A_,s),(0,1,.02,.44),th=.020,cuts=.012); panel(k,"slate",B_,bay(1,*A_,s),(0,1,.46,.98),th=.026,cuts=.020,detail=True)
            panel(k,"slate_dark",B_,bay(0,*(F if s>0 else A_),s),(0,1,.04,.96),th=.022,cuts=.016,detail=True)
            with on(k,bay(1,*F,s),.5,.80,.026): pbolts(k,B_,[(-.11,0),(.11,0)],.0085); k.box("c_void",B_,(.10,.008,.011),(0,.001,0),bevel=0,detail=False)
        with on(k,bay(0,*A_,1),.5,.5,.0): k.louvre(B_,(.26,.105,.034),(0,-.004,0),(0,0,0),5)
        with on(k,bay(0,*F,-1),.30,.46,.0): locker(k,B_,.115,.115,.050,"slate_dark")
        with on(k,bay(0,*F,-1),.76,.46,.0): locker(k,B_,.095,.090,.040,"gunmetal")
        with on(k,bay(1,*F,-1),.30,.30,.026): panel(k,"slate_dark",B_,[Vector((-.055,0,-.05)),Vector((.055,0,-.05)),Vector((.055,0,.05)),Vector((-.055,0,.05))],th=.008,cuts=.014,bevel=.003); pbolts(k,B_,[(-.042,.036),(.042,-.036)],.005)
        rf=lambda y0,y1:[Vector((-.262,y0,.448)),Vector((.262,y0,.448)),Vector((.262,y1,.448)),Vector((-.262,y1,.448))]
        panel(k,"slate",B_,rf(*F),(0,.36,.0,1),th=.026,cuts=.018); panel(k,"slate",B_,rf(*F),(.38,1,.0,1),th=.026,cuts=.018,detail=True)
        panel(k,"slate_dark",B_,rf(*A_),(.70,1,.0,1),th=.024,cuts=.018); panel(k,"black_steel",B_,rf(*A_),(.0,.68,.0,1),th=.010,cuts=.010)
        # ---- roof machinery: slow vent cowl, exhaust duct running forward over the frame, one coiled hose
        with k.group(loc=(-.09,.175,.458)):
            mass(k,"gunmetal",B_,.29,.24,-.005,.020,ch=.02,top=.98); mass(k,"slate","Vent",.25,.20,.012,.070,ch=.035,top=.90)
            for i in range(5): k.box("c_void","Vent",(.150,.012,.004),(0,-.056+.028*i,.0705),bevel=0,detail=False)
            with k.group(loc=(0,-.106,.040),rot=(-6,0,0)): k.louvre("Vent",(.17,.034,.014),(0,0,0),(0,0,0),2)
        k.tube("burnt",B_,[(.19,.27,.47),(.19,.24,.512),(.19,.12,.520),(.19,-.04,.522),(.19,-.17,.516),(.19,-.21,.47)],.024,verts=12)
        for y in(.18,.05,-.10): k.ring("gunmetal",B_,.031,.022,.018,(.19,y,.520),axis='Y',bevel=.003,verts=14,detail=False)
        k.hose(B_,[(.045,.12,.478),(.09,.10,.488),(.135,.13,.484),(.18,.20,.480)],.010)
        # ---- front: deep frame, rails, flat sectional door, one red lamp
        fr=[(-.29,.05),(-.29,.33),(-.25,.375),(.25,.375),(.29,.33),(.29,.05)]; hole=[(.232,.05),(.232,.325),(-.232,.325),(-.232,.05)]
        k.box("char",B_,(.60,.02,.36),(0,-.395,.22),bevel=0,detail=False); k.box("c_void",B_,(.47,.010,.29),(0,-.402,.19),bevel=0,detail=False)
        k.prism("black_steel",B_,fr+hole,.052,(0,-.420,0),bevel=.006,axis='Y',detail=False)
        k.box("slate_dark",B_,(.53,.060,.036),(0,-.432,.362),(-14,0,0),bevel=.009,detail=False)
        fq=[Vector((-.44,-.4025,.05)),Vector((.44,-.4025,.05)),Vector((.44,-.4025,.482)),Vector((-.44,-.4025,.482))]; X=lambda x:(x+.44)/.88; Z=lambda z:(z-.05)/.432
        for s in(1,-1): panel(k,"slate",B_,fq,[(X(x*s),Z(z)) for x,z in((.300,.06),(.425,.06),(.425,.20),(.300,.385))][::s],th=.026,cuts=.012,detail=s<0)
        panel(k,"slate",B_,fq,[(X(-.29),Z(.395)),(X(.29),Z(.395)),(X(.255),Z(.468)),(X(-.255),Z(.468))],th=.024,cuts=.010)
        with on(k,fq,X(.355),Z(.235),.026):
            k.box("black_steel",B_,(.045,.018,.095),(0,-.004,0),bevel=.005,detail=False); k.box("l_red","Core",(.016,.010,.050),(0,-.014,.008),bevel=.003,detail=False); k.box("gunmetal",B_,(.050,.030,.010),(0,-.012,.047),bevel=.003,detail=False)
        with on(k,fq,X(-.355),Z(.12),.026): pbolts(k,B_,[(-.035,-.035),(.035,-.035),(-.035,.10)],.0075)
        for i in range(4):
            z=.093+.066*i; k.box("slate" if i!=1 else "slate_dark","Gate",(.452,.018,.060),(0,-.414,z),bevel=.005,detail=False)
            for x in(-.14,.14): k.box("black_steel","Gate",(.012,.008,.040),(x,-.424,z),bevel=.002,detail=False)
        k.box("steel_worn","Gate",(.09,.014,.014),(0,-.426,.108),bevel=.004,detail=False)
        k.box("gunmetal",R,(.50,.070,.022),(0,-.442,.060),bevel=.005,detail=False)
        for i in range(8): k.box("steel_worn",R,(.012,.055,.006),(-.21+.06*i,-.442,.072),bevel=.002,detail=False)
        # ---- back wall
        bq=[Vector((.42,.415,.05)),Vector((-.42,.415,.05)),Vector((-.42,.415,.44)),Vector((.42,.415,.44))]
        panel(k,"slate_dark",B_,bq,[(.0,.02),(.30,.02),(.30,.95),(.19,.95),(.0,.42)],th=.018,cuts=.014,detail=True); panel(k,"slate_dark",B_,bq,[(.70,.02),(1,.02),(1,.42),(.81,.95),(.70,.95)],th=.018,cuts=.014)
        with on(k,bq,.5,.62,.0): k.louvre(B_,(.29,.15,.030),(0,-.004,0),(0,0,0),5)
        with on(k,bq,.5,.18,.0): k.box("gunmetal",B_,(.28,.05,.075),(0,-.012,0),bevel=.010,detail=False)
        with on(k,bq,.15,.42,.018): ladder(k,B_,.070,.27,6)

# ------------------------------------------------------------------ Repository: three container blocks under two bands
def rep_an(ac,arm):
    life(arm,[("Lid",(0,0,-.08))],240,lambda P,t:P.loc("Lid",0,0,.02*breathe(t)),lambda P,t:P.loc("Lid",0,0,.07*breathe(t)))
@asset(bones=bones(2,Root=(0,0,0,None),Drum=(0,0,.08,R),Lid=(0,0,.45,"Drum"),Core=(0,-.43,.36,"Drum")),anim=rep_an,kit=grim.Kit,kw=dict(scale=.60,wear=.55,groove=.0045))
def Repository(k):
    D="Drum"
    with true(k,2):
        skid(k,feet=False)
        # ---- three containers of different age: ribbed steel walls, separate roof plates
        for i,(x,h,y1,paint,roof) in enumerate(((-.297,.350,.005,"slate","slate"),(0,.415,.0,"slate_dark","slate_dark"),(.297,.350,.015,"slate","bone_dark"))):
            w,d=.262,.80 if i!=1 else .83; m=dict(ch=.022,top=1,at=(x,y1)); mass(k,"char",D,w-.012,d-.012,.05,h,bevel=.006,**m); Q=faces(w-.012,d-.012,.05,h,.022,1,(x,y1))
            for a in(1,-1):                                          # corner posts
                for b in(1,-1): k.box("gunmetal",D,(.036,.036,h-.045),(x+a*(w/2-.016),y1+b*(d/2-.016),.05+(h-.045)/2),bevel=.007,detail=False)
            for a in(1,-1): k.box("gunmetal",D,(.030,d-.05,.030),(x+a*(w/2-.014),y1,h-.010),bevel=.007,detail=False)
            cuts_=((0,.30),(.32,.98)) if i==0 else ((0,.52),(.54,.98)) if i==2 else ((0,.24),(.76,1))
            for j,(a,b) in enumerate(cuts_): panel(k,roof if not(i==2 and j==0) else "slate",D,[Vector((x-w/2+.03,y1-d/2+.02,h)),Vector((x+w/2-.03,y1-d/2+.02,h)),Vector((x+w/2-.03,y1+d/2-.02,h)),Vector((x-w/2+.03,y1+d/2-.02,h))],(0,1,a,b),th=.022,cuts=.022,detail=j==1)
            # doors: two leaves, lock rods with handles
            fq=[Vector((x-w/2+.036,y1-d/2+.006,.075)),Vector((x+w/2-.036,y1-d/2+.006,.075)),Vector((x+w/2-.036,y1-d/2+.006,h-.02)),Vector((x-w/2+.036,y1-d/2+.006,h-.02))]
            if i!=1:
                panel(k,paint,D,fq,(0,.5,0,1),th=.016,cuts=.010); panel(k,paint,D,fq,(.5,1,0,1),th=.016,cuts=.010)
                with small(k):
                    for u in(.36,.64):
                        with on(k,fq,u,.5,.016): k.cyl("steel_worn",D,.0065,h-.11,(0,-.012,0),bevel=0,verts=8,detail=False); [k.box("black_steel",D,(.024,.016,.016),(0,-.008,z*(h-.12)),bevel=.003,detail=False) for z in(-.42,0,.42)]; k.box("steel_worn",D,(.050,.009,.012),(.022 if u<.5 else -.022,-.022,-.03),bevel=.003,detail=False)
            else:
                panel(k,"deep_teal",D,fq,(0,1,.66,1),th=.018,cuts=.016)
                with on(k,fq,.5,.30,.0): hatch(k,D,.135,.165,"slate")
                with on(k,fq,.5,.80,.018): lampbox(k,D,"l_green",.060,.014,"Core")
        # outer walls: pressed ribs, one side plated over after a hit
        for s in(1,-1):
            with small(k):
                for j in range(8):
                    y=-.335+.096*j
                    if s>0 and j in(3,4): continue
                    k.box("slate" ,D,(.022,.052,.235),(s*.428,y,.205),bevel=.008,taper=(1,.8),detail=False)
        sq=[Vector((.426,-.10,.08)),Vector((.426,.115,.08)),Vector((.426,.115,.33)),Vector((.426,-.10,.33))]
        panel(k,"bone_dark",D,sq,[(0,0),(1,.04),(1,.96),(.08,1)],th=.026,cuts=(.03,.02,.045,.02))
        with on(k,sq,.5,.5,.026): pbolts(k,D,[(-.075,-.085),(.075,-.078),(.075,.070),(-.070,.085),(0,-.088)],.0095)
        # ---- two clamping bands with tensioners
        band=[(-.470,.05),(-.470,.335),(-.435,.385),(-.185,.392),(-.158,.452),(.158,.452),(.185,.392),(.435,.385),(.470,.335),(.470,.05)]; inn=[(.440,.05),(.440,.325),(.422,.355),(.170,.362),(.142,.424),(-.142,.424),(-.170,.362),(-.422,.355),(-.440,.325),(-.440,.05)]
        for y in(-.235,.265):
            k.prism("gunmetal",D,band+inn,.075,(0,y,0),bevel=.007,axis='Y',detail=False)
            for x,z in((-.31,.390),(.31,.390),(0,.453)): panel(k,"slate_dark",D,[Vector((x-(.105),y-.024,z)),Vector((x+.105,y-.024,z)),Vector((x+.105,y+.024,z)),Vector((x-.105,y+.024,z))],(0,1,0,1),th=.010,cuts=.010,gap=0)
            for s in(1,-1):
                k.box("black_steel",D,(.026,.050,.085),(s*.466,y,.20),bevel=.006,detail=False); ram(k,D,D,(s*.468,y,.075),(s*.468,y,.165),.012)
                with small(k): k.bolts("steel_worn",D,[(s*.404,y-.0,.396)],.012)
        # ---- lid on the middle block
        lq=[Vector((-.095,-.155,.418)),Vector((.095,-.155,.418)),Vector((.095,.185,.418)),Vector((-.095,.185,.418))]
        k.box("gunmetal",D,(.215,.365,.022),(0,.015,.418),bevel=.006,detail=False); panel(k,"slate","Lid",lq,(0,1,0,1),th=.034,cuts=.030,bevel=.006,detail=True)
        with on(k,lq,.5,.5,.034): k.box("gunmetal","Lid",(.040,.022,.150),(0,-.008,0),bevel=.007,detail=False); k.box("steel_worn","Lid",(.018,.018,.110),(0,-.026,0),bevel=.005,detail=False); pbolts(k,"Lid",[(-.065,-.135),(.065,-.135),(-.065,.135),(.065,.135)],.0085)
        for y in(-.10,.13): k.cyl("black_steel",D,.013,.045,(-.112,y,.436),axis='Y',bevel=.003,verts=12,detail=False)
        # ---- back: cooling unit and the cable that feeds it
        with k.group(loc=(0,.415,.23),rot=(0,0,180)): k.louvre(D,(.165,.19,.045),(0,-.012,0),(0,0,0),6)
        k.hose(D,[(.09,.425,.13),(.15,.455,.11),(.22,.455,.13),(.26,.425,.19)],.013)
        for x in(-.297,.297): panel(k,"slate_dark",D,[Vector((x+.09,.399+(.01 if x>0 else 0),.075)),Vector((x-.09,.399+(.01 if x>0 else 0),.075)),Vector((x-.09,.399+(.01 if x>0 else 0),.325)),Vector((x+.09,.399+(.01 if x>0 else 0),.325))],(0,1,0,1),th=.016,cuts=.020,detail=x<0)

# ------------------------------------------------------------------ Detector: low dish sunk into a heavy collar
def det_an(ac,arm):
    # "Yaw" would be steered by ModelRig, so the turning part is called Dish
    life(arm,[("Dish",(0,0,-.25))],300,lambda P,t:P.rot("Dish",0,0,360*t))
@asset(bones=bones(2,Root=(0,0,0,None),Body=(0,0,.08,R),Dish=(0,0,.30,"Body"),Core=(0,0,.36,"Dish")),anim=det_an,kit=Lean,kw=dict(scale=.60,wear=.55,groove=.0045))
def Detector(k):
    B_="Body"
    with true(k,2):
        skid(k,feet=False)
        k.lathe("char",B_,[(0,.05),(.415,.05),(.415,.13),(.365,.272),(.335,.290),(.315,.275),(.295,.17),(0,.16)],verts=26,detail=False); k.cyl("c_void",B_,.292,.012,(0,0,.170),bevel=0,verts=24,detail=False)
        # ---- collar: curved plates between the four buttresses, no two gaps alike
        pr=[(.418,.062),(.420,.130),(.372,.270)]
        def col(u,v):
            a=2*pi*u; (r0,z0),(r1,z1)=(pr[0],pr[1]) if v<.32 else (pr[1],pr[2]); t=v/.32 if v<.32 else (v-.32)/.68; r=r0+(r1-r0)*t; return (r*cos(a),r*sin(a),z0+(z1-z0)*t)
        k.centre=Vector((0,0,.15)); H=lambda d:d/360
        with small(k):
            k.surface("slate",B_,col,[(H(-22),H(22),.36,.98,None,0,.10),(H(68),H(112),.52,.98,None,0,.08),(H(158),H(184),.36,.98,None,0,.10),(H(186),H(202),.36,.98,"deep_teal",0,.10),(H(248),H(292),.60,.98,None,0,.08)],th=.022,gap=.010,res=.09)
            k.surface("slate_dark",B_,col,[(H(-22),H(4),.02,.33,None,0,.10),(H(6),H(22),.02,.33,None,0,.10),(H(158),H(202),.02,.33,None,0,.10)],th=.018,gap=.010,res=.05)
        k.ring("gunmetal",B_,.362,.312,.030,(0,0,.288),bevel=.003,verts=24,detail=False)
        with small(k):
            for i in range(20):                                      # turning gear, seen in the gap under the dish
                with k.group(rot=(0,0,18*i)): k.box("steel_worn",B_,(.018,.024,.020),(.305,0,.262),bevel=0,detail=False)
        # ---- buttresses
        for n,a in enumerate((45,135,225,315)):
            with k.group(rot=(0,0,a)):
                p=[(.525,.045),(.525,.105),(.415,.298),(.350,.312),(.350,.045)]; k.prism("black_steel",B_,p,.195,bevel=.008,axis='Y',detail=False); V=lambda a,b:[Vector((a[0],-.098,a[1])),Vector((a[0],.098,a[1])),Vector((b[0],.098,b[1])),Vector((b[0],-.098,b[1]))]
                panel(k,"gunmetal",B_,V(p[0],p[1]),(.04,.96,.05,1),th=.014,cuts=.014); sl=V(p[1],p[2])
                if n==1: panel(k,"bone_dark",B_,sl,(0,1,.02,.52),th=.020,cuts=(.026,.026,.006,.006)); panel(k,"slate",B_,sl,(0,1,.54,.98),th=.026,cuts=(.006,.006,.034,.034))
                else: panel(k,"slate",B_,sl,(0,1,.02,.98),th=.026,cuts=(.026,.026,.034,.034),detail=True)
                panel(k,"slate_dark",B_,V(p[2],p[3]),(.05,.95,.05,.95),th=.018,cuts=.012)
                with on(k,sl,.5,.12,.026 if n!=1 else .020): pbolts(k,B_,[(-.066,0),(.066,0)],.010)
                with on(k,sl,.5,.88,.026): pbolts(k,B_,[(-.055,0),(.055,0)],.009)
                if n==3:
                    with on(k,sl,.5,.5,.026): [k.box("c_void",B_,(.09,.008,.011),(0,.001,z),bevel=0,detail=False) for z in(-.022,.0,.022)]
        # ---- front: control cabinet; right: cable run; back: vent
        with k.group(loc=(0,-.405,.125)):
            k.box("gunmetal",B_,(.22,.075,.150),(0,0,0),bevel=.012,detail=False)
            with k.group(loc=(-.028,-.038,-.004)): hatch(k,B_,.105,.105,"slate_dark")
            with small(k): [k.cyl("steel_worn",B_,.009,.012,(.070,-.040,z),axis='Y',bevel=.002,verts=12,detail=False) for z in(-.035,0,.035)]
        with k.group(loc=(0,.418,.108),rot=(0,0,180)): k.louvre(B_,(.20,.080,.040),(0,-.010,0),(0,0,0),4)
        k.hose(B_,[(.105,-.415,.10),(.17,-.440,.085),(.24,-.415,.075),(.30,-.375,.085)],.014); k.hose(B_,[(.105,-.405,.15),(.165,-.418,.150),(.22,-.375,.16),(.255,-.325,.175)],.010)
        # ---- turntable and dish: seven dark leaves on a steel spider, a gap where the feed arm folds in
        k.cyl("gunmetal","Dish",.215,.030,(0,0,.205),bevel=.006,verts=24,detail=False); k.cyl("black_steel","Dish",.085,.11,(0,0,.255),bevel=.008,verts=18,detail=False)
        for s in(1,-1): k.box("gunmetal","Dish",(.030,.12,.125),(.098*s,.0,.268),bevel=.008,taper=(1,.7),detail=False); k.cyl("steel_worn","Dish",.024,.018,(.118*s,0,.300),axis='X',bevel=.004,verts=14,detail=False)
        ram(k,"Dish","Dish",(0,.155,.215),(0,.170,.335),.015)
        with k.group(loc=(0,0,.330),rot=(16,0,0)):
            bow=lambda u,v:((.055+.250*v)*cos(2*pi*u),(.055+.250*v)*sin(2*pi*u),-.030+.098*v*v)
            k.lathe("black_steel","Dish",[(0,-.075),(.12,-.070),(.24,-.022),(.300,.040),(.296,.046),(.23,.004),(.12,-.040),(0,-.045)],verts=26,detail=False)
            k.centre=Vector((0,0,-9)); N_=9; cells=[]
            for i in range(N_): cells.append((i/N_+.002,(i+1)/N_-.002,.02,.56,"slate_dark",0,.08)); cells.append((i/N_+.002,(i+1)/N_-.002,.59,.97,"slate" if i not in(2,) else "bone_dark",0,.08))
            with small(k): k.surface("slate_dark","Dish",bow,cells,th=.010,gap=.009,res=.12)
            k.centre=Vector((0,0,.15)); k.ring("gunmetal","Dish",.318,.296,.030,(0,0,.056),bevel=.003,verts=24,detail=False)
            with small(k):
                for i in range(9):
                    with k.group(rot=(0,0,40*i)): k.box("black_steel","Dish",(.030,.040,.040),(.314,0,.054),bevel=.005,detail=False)
            # feed: tripod and receiver
            for a in(90,210,330): k.tube("steel_worn","Dish",[(.245*cos(radians(a)),.245*sin(radians(a)),.030),(.12*cos(radians(a)),.12*sin(radians(a)),.090),(.02*cos(radians(a)),.02*sin(radians(a)),.118)],.0085)
            k.lathe("gunmetal","Dish",[(0,.080),(.024,.084),(.036,.100),(.036,.128),(.022,.140),(0,.140)],verts=16,detail=False); k.cyl("l_white","Core",.015,.008,(0,0,.143),bevel=.002,verts=14,detail=False)
            k.cyl("gunmetal","Dish",.060,.030,(0,0,-.022),bevel=.006,verts=18,detail=False)

# Mine and Mine2 live in gas.py

# ------------------------------------------------------------------ Tower: slim vision mast
def tower_an(ac,arm):
    ac.action(arm,"Idle",150,lambda P,t,f:(P.rot("Head",0,0,360*t),P.loc("Halo",0,0,.03*sin(2*pi*t)),P.rot("Halo",0,0,-120*t),P.scale("Core",1+.05*sin(4*pi*t))),loop=True)
    spawn_death(ac,arm,[("Root",0,'rise'),("Mast",.12,'rise'),("Head",.36,'drop'),("Core",.5,'grow'),("Halo",.56,'grow')],17)
@asset(bones=B(Root=(0,0,0,None),Mast=(0,0,.15,"Root"),Head=(0,0,1.72,"Mast"),Core=(0,0,1.86,"Mast"),Halo=(0,0,2.1,"Mast")),anim=tower_an)
def Tower(k):
    k.prism("dark_metal",R,ngon(.36,6,30),.07,(0,0,.035),bevel=.014,axis='Z'); k.prism("glow_cyan",R,ngon(.33,6,30),.02,(0,0,.078),bevel=0,axis='Z'); k.prism("hull",R,ngon(.315,6,30),.07,(0,0,.115),bevel=.014,axis='Z')
    k.lathe("dark_metal","Mast",[(0,.14),(.13,.14),(.1,.3),(.065,1.0),(.06,1.62),(.14,1.7),(.14,1.74),(0,1.74)],verts=12)
    for i in range(3):
        with k.group(rot=(0,0,120*i+30)):
            k.prism("porcelain","Mast",[(.1,.14),(.36,.12),(.36,.2),(.19,.42),(.125,1.05),(.1,1.55),(.05,1.6),(.06,.6)],.07,bevel=.014,axis='Y')
            k.box("teal","Mast",(.1,.11,.09),(.32,0,.15),bevel=.02); k.prism("glow_cyan","Mast",[(.21,.42),(.222,.44),(.145,1.05),(.133,1.05)],.022,bevel=0,axis='Y')
    for z in(.72,1.12): k.ring("teal","Mast",.115,.05,.05,(0,0,z),bevel=.012,verts=12)
    k.lathe("porcelain","Head",[(0,1.72),(.2,1.72),(.25,1.76),(.25,1.8),(.16,1.8),(0,1.79)],verts=20); k.ring("glow_cyan","Head",.255,.24,.015,(0,0,1.78),bevel=0,verts=24)
    k.ring("porcelain","Head",.255,.15,.07,(0,0,1.985),bevel=.018,verts=24); k.ring("teal","Head",.27,.245,.035,(0,0,1.985),bevel=.008,verts=24)
    for i in range(6):
        with k.group(rot=(0,0,60*i)): k.box("teal" if i%2 else "gold","Head",(.07,.05,.03),(.2,0,2.02),bevel=.008)
    for i in range(3):
        with k.group(rot=(0,0,120*i+30)): k.box("teal","Head",(.05,.09,.2),(.215,0,1.88),bevel=.014)
    k.box("gold","Head",(.13,.07,.09),(0,-.23,1.88),bevel=.018); k.cyl("glow_white","Head",.032,.02,(0,-.27,1.88),bevel=0,verts=12,axis='Y')
    k.sphere("glow_cyan","Core",.145,(0,0,1.9),scale=(1,1,.9),seg=20)
    k.ring("gold","Halo",.2,.175,.025,(0,0,2.16),bevel=.006,verts=24); k.lathe("glow_cyan","Halo",[(0,2.12),(.045,2.2),(0,2.33)],verts=6)
    for i in range(3):
        with k.group(rot=(0,0,120*i)): k.box("dark_metal","Halo",(.05,.05,.05),(.187,0,2.16),bevel=.01)
