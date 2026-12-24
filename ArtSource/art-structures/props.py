from common import *
from buildings import asset,A,B
import ac
from calm import *      # panel, on, pbolts, hatch, lampbox .. and the grim paints
import bmesh,bpy
from mathutils import Vector,noise,Matrix
class Small(grim.Kit):
    """props: one bevel step, two only on the big soft edges"""
    fine=1
    def _put(self,bm,role,bone,loc,rot,bevel,segs,mirror,detail,angle=25): return ac.Kit._put(self,bm,role,bone,loc,rot,bevel if bevel>.0035 else 0,2 if bevel>.0125 else 1,mirror,detail,angle)
def GP(s=.55,g=.005): return dict(kit=Small,kw=dict(scale=s,wear=.6,groove=g),size=1024)
def V(*p): return [Vector(q) for q in p]
def spin(b,n=120,amp=.04):
    def f(ac,arm): ac.action(arm,"Idle",n,lambda P,t,fr:(P.rot(b,0,0,360*t),P.loc(b,0,0,amp*sin(2*pi*t))),loop=True)
    return f
@asset(bones=B(Root=(0,0,0,None),Head=(0,0,1.35,"Root")),anim=lambda ac,arm:ac.action(arm,"Idle",360,lambda P,t,f:P.rot("Head",0,0,360*t),loop=True),**GP(.5))
def Beacon(k):                               # lane light: braced tripod, steel mast, hooded lamp that slowly turns
    k.prism("black_steel",R,ngon(.285,6),.05,(0,0,.026),bevel=.010,axis='Z',detail=False); k.prism("char",R,ngon(.215,6),.05,(0,0,.070),bevel=.010,axis='Z',detail=False)
    for i in range(3):
        with k.group(rot=(0,0,120*i)):
            k.prism("gunmetal",R,[(.335,.0),(.335,.075),(.150,.44),(.055,.52),(.055,.40),(.215,.05),(.215,0)],.055,bevel=.008,axis='Y',detail=False)
            sl=V((.335,-.036,.075),(.335,.036,.075),(.150,.036,.44),(.150,-.036,.44)); panel(k,"slate" if i!=1 else "blood_dark",R,sl,(0,1,.10,.94),th=.016,cuts=.016,gap=0)
            with on(k,sl,.5,.20,.016): pbolts(k,R,[(-.018,0),(.018,0)],.007)
            k.box("black_steel",R,(.075,.10,.030),(.302,0,.017),bevel=.007,detail=False)
    k.cyl("char",R,.075,.36,(0,0,.27),bevel=.010,verts=12,detail=False); k.box("black_steel",R,(.072,.072,.78),(0,0,.80),bevel=.010,taper=(.82,.82),detail=False)
    for z,r in((.50,.070),(.80,.056),(1.10,.062)): k.box("gunmetal",R,(r*1.65,r*1.65,.036),(0,0,z),bevel=.008,detail=False)
    with k.group(loc=(0,-.043,.66)): k.box("slate_dark",R,(.075,.045,.13),(0,-.012,0),bevel=.008,detail=False); k.box("black_steel",R,(.045,.008,.05),(0,-.037,.022),bevel=.003,detail=False)
    k.hose(R,[(.0,-.055,.58),(.030,-.075,.50),(.050,-.070,.40),(.045,-.050,.30)],.010)
    k.cyl("gunmetal",R,.085,.040,(0,0,1.185),bevel=.008,verts=14,detail=False)
    # head: hexagonal armoured block with one narrow window under a heavy hood
    k.prism("black_steel","Head",ngon(.135,6),.045,(0,0,1.240),bevel=.009,axis='Z',detail=False); k.prism("char","Head",ngon(.112,6),.25,(0,0,1.385),bevel=.006,axis='Z',detail=False)
    H=.112*cos(pi/6)
    for i in range(6):
        with k.group(rot=(0,0,60*i)):
            fq=V((-.052,-H,1.27),(.052,-H,1.27),(.052,-H,1.50),(-.052,-H,1.50))
            if i: panel(k,"slate_dark" if i%2 else "slate","Head",fq,(0,1,.04,.96),th=.022,cuts=.016,gap=0)
            else:
                k.box("l_amber","Head",(.066,.010,.045),(0,-H,1.405),bevel=0,detail=False); panel(k,"slate","Head",fq,(0,1,.04,.44),th=.022,cuts=.014,gap=0)
                for x in(-.046,.046): k.box("gunmetal","Head",(.018,.050,.125),(x,-H-.010,1.425),bevel=.004,detail=False)
                k.box("black_steel","Head",(.008,.012,.075),(0,-H-.012,1.410),bevel=0,detail=False)
    k.prism("black_steel","Head",ngon(.162,6),.040,(0,0,1.520),bevel=.010,axis='Z',detail=False); k.prism("slate","Head",ngon(.138,6),.036,(0,0,1.556),bevel=.008,axis='Z',scale2=.80,detail=False); k.box("gunmetal","Head",(.060,.036,.022),(.020,.012,1.584),bevel=.005,detail=False)
    k.box("black_steel","Head",(.125,.080,.020),(0,-.155,1.505),(-12,0,0),bevel=.006,detail=False)
@asset(**GP())
def Crate(k):                                # hunter-side drop: black iron strongbox, worn red lid plates
    a=(.64,.56,.045,.555,.05,.97); mass(k,"char",R,*a,bevel=.010); q=faces(*a)
    for sx in(1,-1):
        for sy in(1,-1): k.box("black_steel",R,(.095,.095,.54),(.315*sx,.280*sy,.275),bevel=.014,detail=False); k.box("gunmetal",R,(.12,.12,.05),(.325*sx,.290*sy,.027),bevel=.012,detail=False)
    for c in("L","R"):
        panel(k,"blood_dark",R,q[c],(.12,.88,.06,.94),th=.022,cuts=.03,bevel=.006,detail=c=="R")
        with on(k,q[c],.5,.60,.022): k.box("black_steel",R,(.20,.012,.06),(0,0,0),bevel=.006,detail=False); k.box("steel_worn",R,(.15,.018,.016),(0,-.012,.006),bevel=.005,detail=False)
    panel(k,"blood_dark",R,q["B"],(.12,.88,.06,.94),th=.022,cuts=.03,bevel=.006); panel(k,"blood",R,q["F"],(.12,.88,.06,.52),th=.022,cuts=.03,bevel=.006); panel(k,"blood_dark",R,q["F"],(.12,.88,.56,.94),th=.022,cuts=.02,bevel=.006)
    with on(k,q["F"],.5,.55,.022): k.box("black_steel",R,(.15,.035,.17),(0,-.008,0),bevel=.012,detail=False); k.box("l_ember",R,(.060,.006,.014),(0,-.027,.035),bevel=.002,detail=False); k.box("steel_worn",R,(.03,.014,.05),(0,-.028,-.03),bevel=.005,detail=False)
    k.box("black_steel",R,(.66,.58,.045),(0,0,.575),bevel=.012,detail=False); tq=V((-.30,-.255,.597),(.30,-.255,.597),(.30,.255,.597),(-.30,.255,.597))
    panel(k,"blood",R,tq,(0,.60,0,1),th=.022,cuts=(.05,.012,.012,.05),bevel=.006,detail=True); panel(k,"char",R,tq,(.62,1,0,1),th=.022,cuts=(.012,.05,.05,.012),bevel=.006)
    with on(k,tq,.30,.5,.022): pbolts(k,R,[(-.13,-.20),(-.13,.20),(.13,-.20),(.13,.20)],.013)
    for y in(-.19,.17): k.box("gunmetal",R,(.70,.050,.016),(0,y,.622),bevel=.005,detail=False)
@asset(bones=B(Root=(0,0,0,None),Core=(0,0,.62,"Root"),Ring=(0,0,.42,"Root")),
       anim=lambda ac,arm:ac.action(arm,"Idle",120,lambda P,t,f:(P.loc("Core",0,0,.025*sin(2*pi*t))),loop=True),**GP(.5))
def Pallet(k):                               # mineral reward clamped above a small steel cradle
    k.prism("black_steel",R,octo(.33),.06,(0,0,.032),bevel=.010,axis='Z',detail=False); k.prism("char",R,octo(.27),.05,(0,0,.08),bevel=.010,axis='Z',detail=False)
    for i in range(4):
        with k.group(rot=(0,0,90*i+45)):
            k.prism("gunmetal",R,[(.20,.06),(.345,.02),(.345,.12),(.275,.30),(.225,.30)],.075,bevel=.008,axis='Y',detail=False); sl=V((.345,-.045,.12),(.345,.045,.12),(.275,.045,.30),(.275,-.045,.30)); panel(k,"slate" if i!=2 else "bone_dark",R,sl,(0,1,.04,.96),th=.014,cuts=.016,gap=0); 
            with on(k,sl,.5,.2,.014): pbolts(k,R,[(-.026,0),(.026,0)],.008)
    k.cyl("l_cyan",R,.045,.010,(0,0,.108),bevel=0,verts=14,detail=False)
    k.ring("black_steel","Ring",.290,.245,.035,(0,0,.30),bevel=.006,verts=20,detail=False)
    for x,y,z,r,h,a,b in((0,0,.62,.13,.60,4,3),(.13,.04,.54,.08,.4,-6,18),(-.12,.06,.55,.075,.42,8,-16),(.03,-.13,.52,.07,.34,20,6),(-.04,.13,.53,.065,.32,-18,-4)): gem(k,"crystal_blue","Core",r,h,(x,y,z),(a,b,0))
def gem(k,role,b,r,h,loc,rot=(0,0,0),n=6):
    k.lathe(role,b,[(0,-h/2),(r*.7,-h*.3),(r,-h*.05),(r*.92,h*.24),(0,h/2)],loc,rot,verts=n,detail=False)
def shard(rnd,r,h,n):
    """one crystal: irregular n-gon column, off-axis chisel tip"""
    an=[360*i/n+rnd.uniform(-15,15) for i in range(n)]; rs=[r*rnd.uniform(.8,1.12) for _ in an]
    c=lambda s,z,ox=0,oy=0:[(ox+q*s*cos(radians(a)),oy+q*s*sin(radians(a)),z) for a,q in zip(an,rs)]
    ox,oy=rnd.uniform(-.3,.3)*r,rnd.uniform(-.3,.3)*r
    top=[(x,y,h*(.76+.09*(x*.8+y*.6)/r)) for x,y,_ in c(.96,0)]
    V=c(.8,0)+top+[(ox,oy,h)]
    F=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[(n+i,n+(i+1)%n,2*n) for i in range(n)]+[tuple(range(n))[::-1]]
    return V,F
def rock(k,role,seed,loc,scale,sub=2,cuts=9,b=R):
    rnd=random.Random(seed); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)
    for v in bm.verts: v.co*=1+.22*noise.noise(v.co*1.3+Vector((seed*3.1,0,0)))
    for _ in range(cuts):                    # planar fracture faces
        d=Vector((rnd.uniform(-1,1),rnd.uniform(-1,1),rnd.uniform(-.15,1))).normalized(); o=rnd.uniform(.62,.84)
        for v in bm.verts:
            q=v.co.dot(d)-o
            if q>0: v.co-=d*q*.96
    bmesh.ops.scale(bm,vec=scale,verts=bm.verts)
    for v in bm.verts:
        v.co+=Vector(loc); v.co.z=max(v.co.z,-.03)
    me=bpy.data.meshes.new("rock"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("rock",me); bpy.context.scene.collection.objects.link(o); k.adopt(o,role,b,detail=False)
def cluster(role,seed,spec):
    def f(k):
        rnd=random.Random(seed)
        rock(k,"rock",seed,(-.3,.03,.0),(.6,.4,.2),2,12); rock(k,"rock",seed+3,(.36,-.02,.0),(.55,.38,.17),2,12)
        for i,(x,y,s) in enumerate(((-.62,.2,.2),(.6,-.22,.18),(.1,.3,.16),(-.25,-.32,.15))): rock(k,"rock",seed+i+5,(x,y,.05),(s,s*.8,s*.8),1,5)
        for x,y,r,h,ax,ay in spec:
            V,F=shard(rnd,r*1.08,h+.1,rnd.choice((5,6,6))); k.mesh(role,R,V,F,(x,y,-.08),(ax,ay,rnd.uniform(0,60)),detail=False,bevel=.011 if r>.09 else .007)
            for j in range(2 if r>.13 else 1):          # sister crystals hug each main shard
                a=rnd.uniform(0,2*pi); q=r*rnd.uniform(.42,.6); V,F=shard(rnd,q,h*rnd.uniform(.42,.66)+.1,5)
                k.mesh(role,R,V,F,(x+cos(a)*r*.95,min(.36,max(-.36,y+sin(a)*r*.95)),-.08),(ax-sin(a)*15,ay+cos(a)*15,0),detail=False,bevel=.007)
        for i in range(9):                   # rubble crystals round the foot
            a=rnd.uniform(0,2*pi); r=rnd.uniform(.03,.055); V,F=shard(rnd,r,rnd.uniform(.12,.24),5); x,y=.86*cos(a),.38*sin(a)
            k.mesh(role,R,V,F,(x,y,.0),(-y*70+rnd.uniform(-12,12),x*38,0),detail=False,bevel=.005)
    return f
S=[[(-.12,.04,.19,1.12,4,-7),(.27,.1,.16,.88,-8,13),(-.47,.02,.15,.78,4,-20),(.62,-.02,.125,.62,6,26),(.08,-.2,.13,.56,24,4),(-.3,-.2,.1,.44,28,-14),(.4,-.2,.09,.4,26,20),(-.72,.08,.09,.42,-6,-34),(-.05,.27,.12,.66,-18,2)],
   [(.3,.03,.2,1.02,3,8),(-.05,.12,.15,.92,-9,-4),(-.4,-.02,.18,.86,6,-16),(.66,.02,.12,.56,2,30),(.1,-.2,.12,.5,26,-4),(-.2,-.22,.09,.42,30,-8),(-.7,.0,.11,.5,3,-32),(.48,-.2,.1,.46,24,16),(.42,.24,.1,.6,-20,10)],
   [(-.36,.06,.2,1.06,-3,-10),(.02,.02,.16,.8,5,3),(.4,.08,.17,.96,-5,14),(-.7,-.04,.12,.54,6,-30),(.7,-.02,.1,.48,6,30),(-.14,-.21,.12,.52,28,-6),(.24,-.21,.11,.46,28,9),(-.5,-.2,.08,.36,28,-20),(.18,.26,.11,.68,-18,4)]]
for i,suf in enumerate(("","_B","_C")):
    A["Crystal"+suf]=dict(build=cluster("crystal_blue",11+i,S[i]),size=1024); A["CrystalRich"+suf]=dict(build=cluster("crystal_gold",31+i,S[(i+1)%3]),size=1024)
@asset(size=1024)
def RockA(k): rock(k,"rock",3,(0,0,.2),(.6,.5,.62),3,14); rock(k,"rock",4,(.5,-.22,.08),(.26,.24,.24),2,7); rock(k,"rock",8,(-.42,.34,.05),(.22,.18,.18),2,7)
@asset(size=1024)
def RockB(k): rock(k,"rock",12,(-.18,.05,.1),(.62,.36,.36),3,14); rock(k,"rock",15,(.42,-.05,.16),(.3,.32,.5),2,10); rock(k,"rock",16,(.05,-.4,.03),(.17,.15,.13),1,5)
@asset(**GP(.6))
def PipeA(k):
    for x in(-.70,.66):
        k.box("char",R,(.20,.62,.07),(x,0,.035),bevel=.010,detail=False); k.box("gunmetal",R,(.10,.52,.27),(x,0,.19),bevel=.012,taper=(1,.82),detail=False)
        for s in(1,-1): panel(k,"slate_dark",R,V((x+.05*s,-.25*s,.07),(x+.05*s,.25*s,.07),(x+.05*s,.21*s,.32),(x+.05*s,-.21*s,.32)),(.05,.95,.05,.95),th=.012,cuts=.025); pbolts_=[k.bolts("steel_worn",R,[(x+.075,.26*s,.07)],.016)]
    # big line: painted lagging in three lengths, bare pipe where one is missing; small line: burnt
    k.cyl("black_steel",R,.098,2.0,(0,-.13,.42),bevel=.006,verts=14,axis='X',detail=False); k.cyl("burnt",R,.072,2.0,(0,.15,.42),bevel=.006,verts=12,axis='X',detail=False)
    for x,l,r in((-.66,.56,"slate"),(-.12,.44,"slate"),(.68,.52,"bone_dark")): k.cyl(r,R,.121,l,(x,-.13,.42),bevel=.010,verts=16,axis='X',detail=False)
    for x in(-.97,-.36,.14,.40,.97): k.ring("gunmetal",R,.140,.090,.040,(x,-.13,.42),bevel=.003,verts=14,axis='X',detail=False)
    for x in(-.97,-.2,.5,.97): k.ring("gunmetal",R,.096,.065,.035,(x,.15,.42),bevel=.003,verts=12,axis='X',detail=False)
    k.box("black_steel",R,(.09,.10,.09),(.27,-.13,.53),bevel=.012,detail=False); k.cyl("steel_worn",R,.014,.09,(.27,-.13,.61),bevel=0,verts=9,detail=False); k.ring("blood_dark",R,.085,.064,.020,(.27,-.13,.655),bevel=.003,verts=12,detail=False); [k.box("blood_dark",R,(.13,.016,.012),(.27,-.13,.655),(0,0,a),bevel=.002,detail=False) for a in(15,105)]
    k.hose(R,[(.27,-.06,.50),(.30,.02,.53),(.33,.09,.50),(.33,.13,.47)],.016)
@asset(**GP(.55))
def AntennaA(k):
    k.prism("black_steel",R,octo(.295),.06,(0,0,.032),bevel=.010,axis='Z',detail=False)
    for a in(45,135,225,315):
        with k.group(rot=(0,0,a)): k.box("gunmetal",R,(.09,.07,.035),(.235,0,.075),bevel=.008,detail=False); k.bolts("steel_worn",R,[(.245,0,.092)],.014)
    a=(.27,.24,.06,.42,.03,.86,(0,.04)); mass(k,"char",R,*a[:4],ch=.03,top=.86,at=(0,.04),bevel=.008); q=faces(*a)
    panel(k,"slate",R,q["F"],(.04,.96,.05,.95),th=.016,cuts=.022,detail=True); panel(k,"slate",R,q["R"],(.04,.96,.05,.60),th=.016,cuts=.018); panel(k,"slate_dark",R,q["R"],(.04,.96,.64,.95),th=.016,cuts=.018); panel(k,"slate_dark",R,q["L"],(.04,.96,.05,.95),th=.016,cuts=.022)
    with on(k,q["B"],.5,.5,.0): k.louvre(R,(.17,.24,.03),(0,-.004,0),(0,0,0),4)
    with on(k,q["F"],.5,.74,.020): lampbox(k,R,"l_cyan",.055,.012)
    k.cyl("gunmetal",R,.048,.46,(0,.04,.62),bevel=.008,verts=12,detail=False); k.cyl("black_steel",R,.030,1.02,(0,.04,1.33),bevel=.004,verts=12,r2=.018,detail=False); k.ring("gunmetal",R,.058,.03,.05,(0,.04,.85),bevel=.008,verts=12,detail=False)
    for z,w in((1.06,.50),(1.30,.38),(1.54,.26)):
        k.box("gunmetal",R,(w,.026,.026),(0,.04,z),bevel=.005,detail=False)
        for s in(1,-1): k.box("black_steel",R,(.026,.034,.12),(s*w/2,.04,z),bevel=.005,detail=False)
    with k.group(loc=(.0,-.05,.78),rot=(68,0,24)):
        k.lathe("slate",R,[(0,-.03),(.13,-.012),(.24,.075),(.25,.095),(.235,.090),(.12,.012),(0,-.005)],verts=18,detail=False); k.tube("steel_worn",R,[(.16,0,.03),(.08,0,.13),(0,0,.17)],.007); k.cyl("gunmetal",R,.026,.05,(0,0,.165),bevel=.005,verts=12,detail=False); k.box("gunmetal",R,(.07,.07,.07),(0,0,-.05),bevel=.010,detail=False)
    for a in(100,220,340): k.tube("rubber",R,[(.25*cos(radians(a)),.25*sin(radians(a)),.09),(.12*cos(radians(a)),.04+.10*sin(radians(a)),.50),(0,.04,.92)],.006,steps=1)
    k.cyl("black_steel",R,.022,.03,(0,.04,1.85),bevel=.004,verts=9,detail=False); k.cyl("l_red",R,.014,.024,(0,.04,1.877),bevel=.004,verts=9,detail=False)
@asset(**GP(.5))
def LampA(k):                                # black steel work light: braced post, one hooded amber lamp
    k.prism("black_steel",R,ngon(.188,6),.05,(0,0,.026),bevel=.009,axis='Z',detail=False); k.prism("gunmetal",R,ngon(.150,6),.04,(0,0,.065),bevel=.008,axis='Z',detail=False)
    k.bolts("steel_worn",R,[(.160*cos(radians(60*i+30)),.160*sin(radians(60*i+30)),.050) for i in range(6)],.011)
    a=(.150,.170,.07,.50,.025,.78,(0,.02)); mass(k,"char",R,*a[:4],ch=.025,top=.78,at=(0,.02),bevel=.008); q=faces(*a)
    panel(k,"slate_dark",R,q["F"],(.04,.96,.04,.64),th=.014,cuts=.018); panel(k,"blood_dark",R,q["F"],(.04,.96,.68,.96),th=.014,cuts=.014)
    for c in("L","R","B"): panel(k,"slate_dark",R,q[c],(.04,.96,.04,.96),th=.014,cuts=.020,detail=c=="B")
    with on(k,q["F"],.5,.34,.014): pbolts(k,R,[(-.035,-.10),(.035,-.10),(-.035,.10),(.035,.10)],.007)
    k.box("black_steel",R,(.062,.066,1.16),(0,.02,1.06),bevel=.010,taper=(.80,.80),detail=False)
    for x in(1,-1): k.box("gunmetal",R,(.012,.040,.95),(.034*x,.02,1.0),(0,-.4*x,0),bevel=.003,detail=False)
    for z in(.62,.98,1.34): k.box("gunmetal",R,(.088,.088,.036),(0,.02,z),bevel=.008,detail=False)
    k.hose(R,[(.045,.075,.46),(.062,.085,.62),(.052,.070,.90),(.050,.065,1.28),(.035,.045,1.52)],.011)
    # arm, brace and the lamp head, tipped forward so the glass is seen
    k.box("black_steel",R,(.058,.36,.050),(0,-.10,1.655),(6,0,0),bevel=.009,detail=False); ram(k,R,R,(0,-.012,1.44),(0,-.17,1.625),.015); k.box("gunmetal",R,(.09,.09,.09),(0,.03,1.645),bevel=.012,detail=False)
    with k.group(loc=(0,-.285,1.635),rot=(-32,0,0)):
        k.box("char",R,(.190,.150,.125),(0,.02,0),bevel=.016,detail=False); k.box("black_steel",R,(.215,.200,.022),(0,-.012,.070),bevel=.007,detail=False); [k.box("black_steel",R,(.016,.150,.115),(.100*s,-.020,.005),bevel=.005,detail=False) for s in(1,-1)]
        k.box("l_amber",R,(.120,.008,.055),(0,-.058,.0),bevel=.002,detail=False); [k.box("black_steel",R,(.008,.012,.085),(x,-.068,.0),bevel=.002,detail=False) for x in(-.032,.032)]
        for i in range(4): k.box("gunmetal",R,(.150,.010,.030),(0,.040+.018*i-.01,.090),bevel=.002,detail=False)
@asset(**GP(.8,.007))
def ContainerA(k):
    k.box("char",R,(1.76,.78,.78),(0,0,.47),bevel=.010,detail=False)
    for sx in(1,-1):
        for sy in(1,-1):
            k.box("gunmetal",R,(.095,.095,.80),(.885*sx,.405*sy,.48),bevel=.014,detail=False)
            for z in(.075,.885): k.box("black_steel",R,(.125,.125,.105),(.882*sx,.402*sy,z),bevel=.014,detail=False)
    for sy in(1,-1):
        for z in(.10,.865): k.box("gunmetal",R,(1.66,.070,.075),(0,.415*sy,z),bevel=.012,detail=False)
        q=V((-.83,-.392,.14),(.83,-.392,.14),(.83,-.392,.825),(-.83,-.392,.825)) if sy<0 else V((.83,.392,.14),(-.83,.392,.14),(-.83,.392,.825),(.83,.392,.825))
        n=9
        for i in range(n):                   # pressed ribs; a flat repair plate covers three of them in front
            if sy<0 and i in(5,6,7): continue
            with on(k,q,(i+.5)/n,.5,.0): k.box("deep_teal" if i<4 or sy>0 else "slate",R,(.120,.050,.67),(0,-.006,0),bevel=.012,detail=False)
        if sy<0:
            panel(k,"bone_dark",R,q,[(.565,.05),(.875,.03),(.875,.95),(.60,.97),(.565,.86)],th=.040,cuts=(.05,.03,.06,.02,.02),bevel=.007,detail=True)
            with on(k,q,.72,.5,.040): pbolts(k,R,[(-.21,-.26),(.21,-.27),(.21,.26),(-.16,.28),(-.21,.0),(.21,.0)],.015)
    top=V((-.84,-.36,.86),(.84,-.36,.86),(.84,.36,.86),(-.84,.36,.86))
    panel(k,"slate_dark",R,top,(0,.36,0,1),th=.030,cuts=.05,bevel=.007,detail=True); panel(k,"slate_dark",R,top,(.38,.70,0,1),th=.030,cuts=.03,bevel=.007); panel(k,"slate",R,top,(.72,1,0,1),th=.024,cuts=.05,bevel=.007)
    with on(k,top,.53,.5,.030): k.box("gunmetal",R,(.26,.016,.36),(0,-.002,0),bevel=.006,detail=False); k.box("c_void",R,(.18,.012,.030),(0,-.008,.08),bevel=0,detail=False); k.box("c_void",R,(.18,.012,.030),(0,-.008,-.02),bevel=0,detail=False)
    # doors on +X: two leaves, lock rods
    e=V((.882,-.35,.14),(.882,.35,.14),(.882,.35,.825),(.882,-.35,.825)); panel(k,"deep_teal",R,e,(0,.5,0,1),th=.024,cuts=.02,bevel=.006); panel(k,"deep_teal",R,e,(.5,1,0,1),th=.024,cuts=.02,bevel=.006)
    for u in(.32,.68):
        with on(k,e,u,.5,.026): k.cyl("steel_worn",R,.012,.66,(0,-.012,0),bevel=0,verts=8,detail=False); k.box("steel_worn",R,(.11,.014,.020),(.05 if u<.5 else -.05,-.026,-.05),bevel=.004,detail=False); [k.box("black_steel",R,(.045,.030,.030),(0,-.010,z),bevel=.005,detail=False) for z in(-.28,.05,.28)]
    b=V((-.882,.35,.14),(-.882,-.35,.14),(-.882,-.35,.825),(-.882,.35,.825)); panel(k,"slate_dark",R,b,(0,1,0,1),th=.020,cuts=.05,bevel=.006,detail=True)
@asset(**GP(.55))
def VentA(k):
    mass(k,"black_steel",R,.95,.95,0,.07,ch=.07,top=.98,bevel=.010); a=(.82,.82,.06,.365,.08,.88); mass(k,"char",R,*a,bevel=.010); q=faces(*a)
    for i,c in enumerate("FRBL"):
        if i%2==0:
            with on(k,q[c],.5,.5,.0): k.louvre(R,(.46,.18,.035),(0,-.004,0),(0,0,0),4)
        else: panel(k,"slate",R,q[c],(.02,.62,.05,.95),th=.020,cuts=.025,bevel=.006,detail=True); panel(k,"slate_dark" if i==1 else "bone_dark",R,q[c],(.64,.98,.05,.95),th=.020,cuts=.025,bevel=.006)
    for c in("FL","FR","BL","BR"): panel(k,"slate_dark",R,q[c],(.04,.96,.05,.95),th=.018,cuts=.018,bevel=.005)
    t=V((-.36,-.36,.365),(.36,-.36,.365),(.36,.36,.365),(-.36,.36,.365))
    for s in((0,0),(1,0),(1,1),(0,1)): o=[(0,0),(.42,0),(.17,.17),(0,.42)]; o=[(x if not s[0] else 1-x,y if not s[1] else 1-y) for x,y in o]; o=o if s[0]==s[1] else o[::-1]; panel(k,"slate",R,t,o,th=.018,cuts=.03,bevel=.005)
    for s in(1,-1):
        for r in(1,-1): k.bolts("steel_worn",R,[(.285*s,.285*r,.386)],.014)
    k.ring("gunmetal",R,.325,.262,.070,(0,0,.395),bevel=.012,verts=22,detail=False); k.cyl("c_void",R,.265,.01,(0,0,.375),bevel=0,verts=20,detail=False)
    for i in range(7):
        with k.group(rot=(0,0,360/7*i)): k.box("steel_worn",R,(.20,.085,.008),(.155,0,.396),(26,0,0),bevel=.002,detail=False)
    k.cyl("black_steel",R,.062,.05,(0,0,.405),bevel=.010,verts=14,detail=False)
    for a in(25,115): k.box("black_steel",R,(.56,.024,.016),(0,0,.438),(0,0,a),bevel=.004,detail=False)
