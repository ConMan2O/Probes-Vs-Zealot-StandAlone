"""Shop: the Zealot's forge. One heavy stepped block, a deep furnace mouth in front (-Y), short stacks behind. Scale 1, four units wide.
Dark red plates over a black iron frame; the fire behind the grate is the only light."""
from calm import *
BONES=bones(0,Root=(0,0,0,None),Core=(0,-.75,.62,R),Vent=(0,.55,1.45,R),Muzzle=(0,-1.45,.62,R))
class KIT(grim.Kit):
    """bevel steps chosen for a model built in metres"""
    def _put(self,bm,role,bone,loc,rot,bevel,segs,mirror,detail,angle=25): return ac.Kit._put(self,bm,role,bone,loc,rot,bevel,(3 if bevel>.045 else 2 if bevel>.021 else 1),mirror,detail,angle)
KW=dict(scale=1.55,wear=.55,groove=.011)
X_=dict(gap=.035,bevel=.016)
# brighter paint than the other calm sets: the forge must stand out from dark ground
grim.PAINT.update(blood=('7a1a13',.48,'2c1512',.8,.60,.5),blood_dark=('541511',.50,'200e0c',.8,.60,.5),char=('24272c',.60,'121315',.8,.5,.4)); grim.METAL.update(gunmetal=('444a52',.42,'a4adb5',.6),black_steel=('20242a',.48,'747c84',.5))
def build(k):
    def pl(role,q,shape=(0,1,0,1),th=.06,cuts=.06,bone=R,**kw): panel(k,role,bone,q,shape,th=th,cuts=cuts,**{**X_,**kw})
    V=lambda *p:[Vector(q) for q in p]
    # ---- deck: iron raft with plates bolted on, worn bright where he stands
    mass(k,"black_steel",R,3.86,3.86,0,.15,ch=.62,top=.97,bevel=.03); mass(k,"char",R,3.60,3.60,.13,.22,ch=.56,top=.985,bevel=.02)
    dq=V((-1.78,-1.78,.22),(1.78,-1.78,.22),(1.78,1.78,.22),(-1.78,1.78,.22)); D=lambda *P:[((x+1.78)/3.56,(y+1.78)/3.56) for x,y in P]
    pl("gunmetal",dq,D((-.62,-1.74),(.62,-1.74),(.62,-1.10),(-.62,-1.10)),th=.045,cuts=.03,detail=True)
    pl("blood_dark",dq,D((.65,-1.74),(1.20,-1.74),(1.74,-1.20),(1.74,-.62),(.65,-.62)),th=.05,cuts=.03); pl("blood_dark",dq,D((-1.20,-1.74),(-.65,-1.74),(-.65,-.62),(-1.74,-.62),(-1.74,-1.20)),th=.05,cuts=.03,detail=True)
    for s in(1,-1):
        pl("char",dq,D(*[(x*s,y) for x,y in((1.46,-.58),(1.74,-.58),(1.74,.34),(1.46,.34))][::s]),th=.05,cuts=.03); pl("blood_dark",dq,D(*[(x*s,y) for x,y in((1.46,.38),(1.74,.38),(1.74,1.22),(1.22,1.74),(1.0,1.74),(1.0,1.40),(1.46,1.40))][::s]),th=.05,cuts=.02)
        with on(k,dq,(s*1.62+1.78)/3.56,(-1.02+1.78)/3.56,.05): pbolts(k,R,[(0,-.20),(0,.30)],.030)
        with on(k,dq,(s*.50+1.78)/3.56,(-1.64+1.78)/3.56,.045): pbolts(k,R,[(0,0)],.026)
    # ---- main block: black iron, blood-red plates of uneven size
    a1=(2.84,2.16,.24,1.02,.34,.88,(0,.42)); mass(k,"char",R,*a1[:4],ch=.34,top=.88,at=(0,.42),bevel=.03); Q=faces(*a1)
    for c in("BR","BL"): pl("blood",Q[c],(.02,.98,.04,.96),th=.07,cuts=.08)
    pl("blood",Q["FR"],(.02,.98,.04,.96),th=.07,cuts=.08); pl("burnt",Q["FL"],(.02,.98,.04,.96),th=.05,cuts=.08)
    pl("char",Q["T"],(.03,.97,.03,.97),th=.03,cuts=.30)
    with on(k,Q["R"],.51,.5,.0): k.louvre(R,(.50,.46,.11),(0,-.02,0),(0,0,0),5)
    with on(k,Q["L"],.51,.42,.0): bottles(k,R,3,.085,.56,"blood_dark")
    pl("blood_dark",Q["B"],(.02,.98,.62,.97),th=.06,cuts=.05)
    with on(k,Q["B"],.5,.30,.0): k.louvre(R,(.86,.36,.12),(0,-.02,0),(0,0,0),5)
    # ---- upper step
    a2=(1.90,1.36,1.0,1.36,.24,.86,(0,.55)); mass(k,"char",R,*a2[:4],ch=.24,top=.86,at=(0,.55),bevel=.03); U=faces(*a2)
    pl("blood",U["R"],(.0,.55,.05,.95),th=.06,cuts=.03,detail=True); pl("blood_dark",U["R"],(.57,1,.05,.95),th=.06,cuts=.03); pl("blood",U["L"],(.0,1,.05,.95),th=.06,cuts=.03,detail=True)
    pl("blood",U["F"],(0,.36,.05,.95),th=.06,cuts=.03); pl("blood",U["F"],(.64,1,.05,.95),th=.06,cuts=.03); pl("blood_dark",U["B"],(0,1,.05,.95),th=.06,cuts=.03)
    for c in("FL","FR","BL","BR"): pl("blood_dark",U[c],(.02,.98,.05,.95),th=.055,cuts=.03)
    # ---- buttresses
    pr=[(1.76,.24),(1.76,.50),(1.42,1.08),(1.06,1.15),(1.06,.24)]
    for i,(s,y) in enumerate(((1,-.25),(-1,-.25),(1,.95),(-1,.95))):
        with k.group(loc=(0,y,0),rot=(0,0,0 if s>0 else 180)):
            k.prism("black_steel",R,pr,.44,bevel=.03,axis='Y',detail=False); f=lambda a,b:V((a[0],-.23,a[1]),(a[0],.23,a[1]),(b[0],.23,b[1]),(b[0],-.23,b[1]))
            pl("gunmetal",f(pr[0],pr[1]),(.05,.95,.08,1),th=.05,cuts=.05); sl=f(pr[1],pr[2])
            if i==1: pl("blood",sl,(0,1,.02,.50),th=.075,cuts=(.09,.09,.02,.02),gap=.03); pl("burnt",sl,(0,1,.52,.98),th=.055,cuts=(.02,.02,.10,.10),gap=.03)
            else: pl("blood",sl,(0,1,.02,.98),th=.075,cuts=(.09,.09,.12,.12),detail=True)
            pl("blood_dark",f(pr[2],pr[3]),(.04,.96,.04,.96),th=.06,cuts=.05)
            with on(k,sl,.5,.12,.075): pbolts(k,R,[(-.14,0),(.14,0)],.034)
            with on(k,sl,.5,.88,.055 if i==1 else .075): pbolts(k,R,[(-.11,0),(.11,0)],.030)
            for t in(-.24,.24): ram(k,R,R,(1.62,t,.32),(1.36,t,.92),.034)
    # ---- furnace mouth: heavy jambs, visor hood, grate, fire
    hood=[(-1.04,.88),(-.98,1.03),(-.62,1.24),(-.12,1.24),(-.12,.92),(-.70,.92)]; k.prism("black_steel",R,hood,1.46,bevel=.03,axis='X',detail=False)
    lip=strip(hood[0],hood[1],-.73,.73); sl=strip(hood[1],hood[2],-.73,.73); tp=strip(hood[2],hood[3],-.73,.73)
    pl("gunmetal",lip,(0,1,.02,1),th=.05,cuts=.05); pl("blood",sl,(0,.60,.03,.97),th=.08,cuts=(.06,.02,.02,.06),detail=True); pl("blood",sl,[(.62,.03),(1,.03),(1,.97),(.70,.97),(.70,.62),(.62,.50)],th=.08,cuts=(.02,.06,.06,.02,.01,.01)); pl("blood_dark",tp,(0,1,.03,.97),th=.06,cuts=.06)
    with on(k,sl,.30,.5,.08): pbolts(k,R,[(-.36,-.17),(-.36,.17),(.36,.17)],.030); [k.box("c_void",R,(.34,.03,.036),(0,.006,z),bevel=0,detail=False) for z in(-.05,.04)]
    with on(k,sl,.85,.5,.08): pbolts(k,R,[(.16,-.17),(.16,.17)],.030)
    jm=[(-1.30,.24),(-1.24,.48),(-1.0,.95),(-.5,.95),(-.5,.24)]
    for s in(1,-1):
        k.prism("black_steel",R,jm,.27,(.68*s,0,0),bevel=.03,axis='X',detail=False); x0,x1=.68*s-.14,.68*s+.14
        pl("gunmetal",strip(jm[0],jm[1],x0,x1),(.0,1,.05,1),th=.05,cuts=.04); pl("blood" if s>0 else "blood_dark",strip(jm[1],jm[2],x0,x1),(0,1,.02,.98),th=.07,cuts=.05)
        with on(k,strip(jm[1],jm[2],x0,x1),.5,.12,.07): pbolts(k,R,[(-.07,0),(.07,0)],.026)
    k.box("c_void",R,(1.10,.05,.70),(0,-.68,.58),bevel=0,detail=False); k.box("char",R,(1.08,.52,.10),(0,-.94,.29),bevel=.02,detail=False)
    k.box("l_ember","Core",(1.02,.30,.03),(0,-.86,.355),(14,0,0),bevel=0,detail=False); [k.lathe("char",R,[(0,-.05),(r,-.02),(r*.8,.05),(0,.07)],(x,y,.385+.25*(y+.86)),(13*x*9,20*y,x*300),verts=6,detail=False) for x,y,r in((-.44,-.93,.075),(-.33,-.80,.10),(-.20,-.95,.08),(-.10,-.80,.075),(.03,-.90,.10),(.17,-.78,.09),(.24,-.95,.075),(.36,-.84,.10),(.46,-.95,.065))]
    for x in(-.42,-.28,-.14,0,.14,.28,.42): k.box("black_steel",R,(.040,.045,.56),(x,-1.045,.58),(-4,0,3 if x==.14 else 0),bevel=.012,detail=False)
    for z in(.42,.74): k.box("gunmetal",R,(1.02,.034,.045),(0,-1.070,z),bevel=.010,detail=False)
    # ---- anvil on a stump of plate, tongs and a cooling blade beside it
    mass(k,"black_steel",R,.60,.40,.25,.46,ch=.08,top=.78,at=(0,-1.45),bevel=.025); k.box("steel_worn",R,(.46,.26,.13),(.03,-1.45,.53),bevel=.030,detail=False); k.prism("steel_worn",R,[(-.20,.47),(-.20,.59),(-.42,.575),(-.42,.555)],.20,(0,-1.45,0),bevel=.016,axis='Y',detail=False)
    with small(k):
        k.box("gunmetal",R,(.34,.030,.022),(.02,-1.42,.606),(0,0,28),bevel=.006,detail=False); k.box("gunmetal",R,(.34,.030,.022),(.02,-1.44,.612),(0,0,18),bevel=.006,detail=False)
    # ---- right bin: quench trough. left bin: tool chest with a blade rack
    mass(k,"black_steel",R,.52,.62,.25,.54,ch=.09,top=.92,at=(1.12,-1.18),bevel=.025); k.ring("gunmetal",R,.20,.165,.05,(1.12,-1.18,.55),bevel=.012,verts=22,detail=False); k.cyl("c_void",R,.17,.01,(1.12,-1.18,.548),bevel=0,verts=18,detail=False)
    for h in V((1.12,-1.50,.36),): 
        with on(k,V((.90,-1.482,.27),(1.34,-1.482,.27),(1.34,-1.47,.52),(.90,-1.47,.52)),.5,.5,.0): panel(k,"blood_dark",R,V((-.17,0,-.10),(.17,0,-.10),(.17,0,.10),(-.17,0,.10)),th=.035,cuts=.04,bevel=.010); pbolts(k,R,[(-.12,0),(.12,0)],.022)
    k.hose(R,[(1.34,-1.05,.40),(1.46,-.95,.36),(1.50,-.72,.36),(1.44,-.52,.40)],.036)
    mass(k,"gunmetal",R,.54,.62,.25,.50,ch=.05,top=.96,at=(-1.12,-1.18),bevel=.025); mass(k,"blood_dark",R,.50,.58,.50,.575,ch=.06,top=.90,at=(-1.12,-1.18),bevel=.020)
    for x in(-1.26,-.98): k.box("steel_worn",R,(.050,.030,.090),(x,-1.49,.49),bevel=.008,detail=False)
    for i,(x,h,r) in enumerate(((-1.36,.62,4),(-1.27,.74,-3),(-1.17,.56,2))):      # raw blades stand in a rack against the chest
        with k.group(loc=(x,-.80,.30),rot=(-12,r,0)): k.prism("blade",R,[(-.030,0),(.030,0),(.036,h*.72),(.004,h),(-.034,h*.80)],.022,bevel=.008,axis='Y',detail=False)
    k.box("black_steel",R,(.34,.06,.05),(-1.27,-.83,.50),bevel=.012,detail=False)
    # ---- roof: bellows plate on four rams
    rq=(0,.55); mass(k,"black_steel",R,1.10,.76,1.33,1.40,ch=.12,top=.97,at=rq,bevel=.02)
    for x in(-.40,.40):
        for y in(-.24,.24): k.cyl("steel_worn","Vent",.040,.16,(x,.55+y,1.42),bevel=.006,verts=12,detail=False)
    mass(k,"char","Vent",.92,.58,1.42,1.49,ch=.10,top=.98,at=rq,bevel=.02); tq=V((-.45,.27,1.49),(.45,.27,1.49),(.45,.83,1.49),(-.45,.83,1.49)); pl("blood",tq,(0,.62,0,1),th=.06,cuts=(.10,.02,.02,.10),bone="Vent",detail=True); pl("blood_dark",tq,(.64,1,0,1),th=.06,cuts=(.02,.10,.10,.02),bone="Vent")
    with on(k,tq,.30,.5,.06): pbolts(k,"Vent",[(-.19,-.17),(-.19,.17),(.20,-.17),(.20,.17)],.026)
    k.hose(R,[(.50,.42,1.38),(.64,.36,1.42),(.80,.42,1.34),(.92,.52,1.16)],.040); k.hose(R,[(.48,.62,1.38),(.62,.62,1.44),(.82,.66,1.34),(.96,.68,1.14)],.030)
    # ---- stacks: burnt pipe in a braced jacket, the left one cut shorter
    for s,h in((1,2.45),(-1,2.10)):
        with k.group(loc=(.78*s,1.42,0)):
            mass(k,"black_steel",R,.44,.44,.24,.95,ch=.09,top=.92,bevel=.025); W=faces(.44,.44,.24,.95,.09,.92)
            for c in("R","L","B","F"): pl("blood_dark" if c!="B" else "blood",W[c],(0,1,.30 if c!="B" else .04,.96),th=.045,cuts=.03)
            k.lathe("burnt",R,[(0,.90),(.165,.90),(.165,h-.10),(.195,h-.06),(.195,h),(.135,h),(.130,h-.25),(0,h-.25)],verts=18,detail=False); k.cyl("l_ember",R,.13,.01,(0,0,h-.14),bevel=0,verts=16,detail=False)
            for z in(1.06,1.26,h-.45): k.ring("gunmetal",R,.185,.155,.050,(0,0,z),bevel=.010,verts=18,detail=False)
            k.box("gunmetal",R,(.055,.32,.055),(0,-.22,1.18),(-16,0,0),bevel=.012,detail=False)
def anims(ac,arm): ac.action(arm,"Idle",240,lambda P,t,f:P.loc("Vent",0,0,.075*breathe(t)),loop=True)
