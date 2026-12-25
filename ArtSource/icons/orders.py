"""Standard orders and signs: solid bevelled metal over a seam of light, one family.  bl.sh orders.py <out dir> [names...|all]"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from stage import *
def pt(a,r,x=0,z=0):return (x+r*math.cos(R(a)),z+r*math.sin(R(a)))
def ngon(r,n,a=90,x=0,z=0):return [pt(a+i*360/n,r,x,z) for i in range(n)]
def circ(r,x=0,z=0,n=40):return ngon(r,n,0,x,z)
def rect(x0,z0,x1,z1,c=.03):return [(x0+c,z0),(x1-c,z0),(x1,z0+c),(x1,z1-c),(x1-c,z1),(x0+c,z1),(x0,z1-c),(x0,z0+c)]
def band(r0,r1,a0,a1,x=0,z=0,n=28):return [pt(a0+(a1-a0)*i/n,r1,x,z) for i in range(n+1)]+[pt(a1+(a0-a1)*i/n,r0,x,z) for i in range(n+1)]
def move_(L,x=0,z=0,a=0,s=1):
    c,n=math.cos(R(a))*s,math.sin(R(a))*s;return [(x+p*c-q*n,z+p*n+q*c) for p,q in L]
ARROW=[(.80,0),(.10,.58),(.10,.24),(-.74,.24),(-.58,0),(-.74,-.24),(.10,-.24),(.10,-.58)]
CHEV=[(-.34,.62),(-.02,.62),(.46,0),(-.02,-.62),(-.34,-.62),(.14,0)]
SHIELD=[(0,.92),(.34,.78),(.76,.68),(.74,.10),(.52,-.42),(0,-.92),(-.52,-.42),(-.74,.10),(-.76,.68),(-.34,.78)]
WRENCH=[(-.16,-.62),(-.16,.20),(-.40,.40),(-.40,.80),(-.18,.94),(-.18,.60),(0,.50),(.18,.60),(.18,.94),(.40,.80),(.40,.40),(.16,.20),(.16,-.62),(.24,-.76),(.16,-.94),(-.16,-.94),(-.24,-.76)]
CROSS=[(-.17,.17),(-.17,.60),(.17,.60),(.17,.17),(.60,.17),(.60,-.17),(.17,-.17),(.17,-.60),(-.17,-.60),(-.17,-.17),(-.60,-.17),(-.60,.17)]
DROP=[(0,1.0),(.20,.62)]+[pt(28-236*i/24,.56,0,-.28) for i in range(25)]+[(-.20,.62)]
def circle_arrow(a0,a1,r=.74,w=.10,h=.26):
    """A bent arrow running clockwise from a0 down to a1."""
    t=R(a1);c=V((r*math.cos(t),r*math.sin(t)));d=V((math.sin(t),-math.cos(t)));u=V((math.cos(t),math.sin(t)));A=[pt(a0+(a1-a0)*i/24,r+w) for i in range(25)];B=[pt(a1+(a0-a1)*i/24,r-w) for i in range(25)]
    return A+[tuple(c+u*h),tuple(c+d*.40),tuple(c-u*h)]+B
S={}
def scene(col,**k):
    def f(fn):S[fn.__name__.rstrip('_')]=(fn,col,k);return fn
    return f
def steel():return mat('8d98a3',1,.26,wear=.6)
def dark():return mat('1a1e24',1,.38,wear=.6)
def gun():return mat('3c4650',1,.32,wear=.6)
def gold():return plate_('f0a02a',.06)
def redm():return plate_('dc2c1c',.08)
def greenm():return plate_('30c878',.06)
def sign(*a,tilt=(8,0,-14),**k):
    with put(rot(*tilt)):emblem(*a,**k)
BG=dict(deep='1a6f8c',glow=.8)
@scene(CYAN,**BG)
def move():aim(2.45);sign([[move_(ARROW,-.02,-.02,45,1.12)]])
@scene(CYAN,**BG)
def stop():aim(2.45);sign([[ngon(.98,8,22.5),ngon(.62,8,22.5)[::-1]]]);sign([[ngon(.34,8,22.5)]],face=lum('48d4ff',3),power=3)
@scene(CYAN,**BG)
def hold():
    aim(2.4)
    with put(rot(8,0,-14)):emblem([[SHIELD]]);[(slab([(s*.08,-.42),(s*.40,-.34),(s*.40,.48),(s*.08,.48)],-.215,-.10,dark(),.01),slab([(s*.14,-.34),(s*.34,-.28),(s*.34,.42),(s*.14,.42)],-.24,-.10,lum('28c8ff',4),0)) for s in(-1,1)]
@scene(CYAN,**BG)
def patrol():aim(2.45);A=[(.92,0),(.42,.40),(.42,.15),(-.80,.15),(-.80,-.15),(.42,-.15),(.42,-.40)];sign([[move_(A,.04,.42)],[move_(A,-.04,-.42,180)]])
@scene(EMBER,deep='c8300a',glow=.7)
def attack():
    aim(2.4)
    with put(rot(8,0,-14)):
        emblem([[band(.56,.78,a+14,a+76)] for a in(0,90,180,270)]+[[move_([(.42,0),(.60,.13),(1.04,.10),(1.04,-.10),(.60,-.13)],0,0,a)] for a in(0,90,180,270)],EMBER,power=6);cut((0,-.22,0),.20,lum('ff7a20',7),h=.20,n=4)
@scene(GREEN,deep='1a8c50',glow=.7)
def rally():
    aim(2.45,10)
    ring(.60,.09,.06,lum('2cff7a',4),at(-.36,0,-.88,rx=90));ring(.34,.05,.06,lum('2cff7a',3),at(-.36,0,-.88,rx=90));lathe([(.0,-.05),(.22,-.05),(.16,.06),(.0,.08)],gun(),12,at(-.36,0,-.86),False,.01)
    pipe([(-.36,0,-.85),(-.36,0,1.0)],.062,mat('d3dde4',1,.24),14);cut((-.36,0,1.04),.10,gold(),n=6)
    n=14;f=lambda i:(-.30+1.22*i/n,.10*math.sin(i/n*5.2)*(.3+i/n));v=[];q=[]
    for i in range(n+1):
        x,y=f(i);k=i/n;top=.94-.10*k;bot=.06+.10*k
        if i==n:pass
        v+=[(x,y,top),(x-(.26 if i==n else 0)*0,y,(top+bot)/2),(x,y,bot)]
    for i in range(n):
        for j in range(2):q.append([i*3+j,i*3+j+1,i*3+j+4,i*3+j+3])
    o=obj(v,q,mat('25c86a',.1,.42,wear=.1),0,smooth=True);m=o.modifiers.new('s','SOLIDIFY');m.thickness=.05
def block(T,s,m,m2,led=None):
    """One building module: chamfered plinth, body, roof plate with a hatch."""
    with put(T):
        b=lambda x,y,z,mm,bev=.04:obj([(a*x,c*y,d) for d in z for a,c in((-1,-1),(1,-1),(1,1),(-1,1))],[[0,1,2,3],[7,6,5,4]]+[[j,(j+1)%4,(j+1)%4+4,j+4] for j in range(4)],mm,bev)
        b(s,s,(0,.10),m2);b(s*.88,s*.88,(.08,s*.98),m);b(s*.96,s*.96,(s*.90,s*1.08),m2);b(s*.52,s*.52,(s*1.05,s*1.18),m,.03)
        for q in(-1,1):
            for t in(0,90):
                with put(rot(z=t)):b2=slab([(-s*.50,s*.24),(s*.50,s*.24),(s*.50,s*.72),(-s*.50,s*.72)],-s*.94,-s*.80,m2,.02);slab([(-s*.34,s*.38),(s*.34,s*.38),(s*.34,s*.54),(-s*.34,s*.54)],-s*.98,-s*.84,led or m,.0)
def holo(T,s,h,col='22c8ff'):
    with put(T):
        c=[V((a*s,b*s,z)) for z in(0,h) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];E=[(i,(i+1)%4) for i in range(4)]+[(i+4,(i+1)%4+4) for i in range(4)]+[(i,i+4) for i in range(4)]
        for a,b in E:pipe([c[a],c[b]],.026,lum(col,5),6);
        for p in c:cut(p,.055,lum('b8f0ff',6),n=6)
        o=obj(c,[[0,1,2,3],[7,6,5,4]]+[[j,(j+1)%4,(j+1)%4+4,j+4] for j in range(4)],veil(col,1.0,.16,1.0),0)
        for k in(1,2):z=h*k/3;[pipe([V((c[i].x,c[i].y,z)),V((c[(i+1)%4].x,c[(i+1)%4].y,z))],.010,lum(col,2.4),6) for i in(0,1)]
def plus(x,z,s,m,y=-1.0):slab(move_(CROSS,x,z,0,s),y-.05,y+.05,m,.012)
@scene(CYAN,**BG)
def build():
    aim(2.5,30,-38,(0,0,.02));block(at(0,0,-.86),.70,plate_('a4b4c0',.04),gun(),lum('28c8ff',4));holo(at(0,0,-.02),.62,.86)
def gear_(r,n=8,hole=.44,x=0,z=0):
    L=[]
    for i in range(n):
        a=i*360/n;w=360/n
        L+=[pt(a-w*.32,r*.76,x,z),pt(a-w*.20,r,x,z),pt(a+w*.20,r,x,z),pt(a+w*.32,r*.76,x,z)]
    return [L,circ(r*hole,x,z)[::-1]]
@scene(GOLD,deep='8c6420',glow=.8)
def advanced():
    aim(2.5,30,-38,(0,0,.02))
    with put(rot(z=-38)@at(0,.75,.10,rx=-24)):emblem([gear_(1.06,10,.66)],GOLD,gold(),power=5)
    block(at(0,0,-.90),.60,plate_('8c9cac',.03),dark(),lum('ffb020',4));holo(at(0,0,-.18),.50,.62,'ffb428');holo(at(0,0,.50),.28,.42,'ffb428')
@scene(GREEN,deep='1a8c50',glow=.7)
def repair():
    aim(2.4);sign([[move_(WRENCH,-.02,-.02,-45,1.06)]],GREEN);sparks(20,lum('80ffb0',7),(.40,.2,.40),(.014,.034),4,(.62,-.3,.62),.12)
def cycle(col,face=None):emblem([[circle_arrow(150,42)],[circle_arrow(330,222)]],col,face,power=5)
@scene(GREEN,deep='1a8c50',glow=.7)
def autorepair():
    aim(2.4)
    with put(rot(8,0,-14)):cycle(GREEN,greenm());emblem([[move_(WRENCH,0,0,-45,.60)]],GREEN,thick=.2,seam=.03,plate=.07,y=-.10)
@scene(GOLD,deep='8c6420',glow=.7)
def auto():
    aim(2.4)
    with put(rot(8,0,-14)):cycle(GOLD,gold());emblem([[[(-.22,.36),(.40,0),(-.22,-.36)]]],GOLD,thick=.2,seam=.04,plate=.08,y=-.10)
@scene(GREEN,deep='1a8c50',glow=.7)
def salvage():
    aim(2.4)
    with put(rot(8,0,-14)):emblem([[circle_arrow(a,a-76,.76,.10,.25)] for a in(140,20,260)],GREEN,greenm(),power=5)
    crystal(at(0,-.10,-.42),.20,.86,facet('2a7cff',.8),3);crystal(at(-.20,-.12,-.40,ry=-16),.12,.46,facet('2a7cff',.8),5);crystal(at(.20,-.12,-.40,ry=16),.12,.52,facet('2a7cff',.8),6)
@scene(CYAN,deep='285870',glow=.7)
def back():aim(2.45);sign([[move_(ARROW,-.02,0,180,1.16)]])
@scene(CYAN,deep='285870',glow=.7)
def next():aim(2.45);sign([[move_(CHEV,-.42,0,0,1.18)],[move_(CHEV,.34,0,0,1.18)]])
def power_core(col,pale,seed):
    """An empty socket of steel claws and the raw power waiting in it."""
    aim(2.35,10)
    lathe([(.0,-.20),(.62,-.20),(.74,-.10),(.70,.04),(.46,.10),(.40,.0),(.0,.0)],gun(),10,at(z=-.80),False,.02);ring(.52,.05,.05,lum(col,5),at(z=-.68,rx=90))
    for i in range(4):
        with put(rot(z=45+90*i+8)):ridge([(z,x-.07*w) for z,x,w in((-.80,.60,1),(-.45,.78,1.3),(.0,.80,1.2),(.35,.64,1),(.62,.40,.2))],[(z,x+.09*w) for z,x,w in((-.80,.60,1),(-.45,.78,1.3),(.0,.80,1.2),(.35,.64,1),(.62,.40,.2))],steel() if i%2 else mat('b8c4cc',1,.24),.10)
    n=6;r=.40;v=[(q*math.cos(i*pi/3+.3),q*math.sin(i*pi/3+.3),z) for q,z in((r*.84,-.22),(r,.20)) for i in range(n)]+[(0,0,.98),(0,0,-.66)];obj(v,[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]+[[i+n,(i+1)%n+n,2*n] for i in range(n)]+[[(i+1)%n,i,2*n+1] for i in range(n)],facet(col,1.7),.012,1)
    cut((0,-.42,.10),.10,lum(pale,9),h=.26,n=4)
    for k in range(3):a=k*2*pi/3+.6;taper([(.62*math.cos(a+1.3*i/16),.62*math.sin(a+1.3*i/16)-.1,.05+.34*k/2-.1) for i in range(17)],.032,lum(col,5),.6)
@scene(CYAN,rays=1)
def learn():power_core('1cb4ff','d0f4ff',1)
@scene(VIOLET,rays=1)
def learn_control():power_core('8a3cff','ead8ff',1)
@scene(CYAN,rays=1)
def learn_mobility():power_core('12c4f0','d0f8ff',1)
@scene(RED,deep='a01c14',glow=.6)
def cancel():aim(2.5);X=[(.20,0),(.92,.62),(.62,.92),(0,.20),(-.62,.92),(-.92,.62),(-.20,0),(-.92,-.62),(-.62,-.92),(0,-.20),(.62,-.92),(.92,-.62)];sign([[X]],RED,redm(),power=4)
@scene(RED,deep='a01c14',glow=.6)
def dismantle():
    aim(2.45);rd=random.Random(3);m=mat('8792a0',1,.30,wear=.4)
    for s,P in((-1,[(-.92,-.72),(-.20,-.72),(-.06,-.40),(-.24,-.12),(-.04,.16),(-.92,.16)]),(1,[(.10,-.72),(.92,-.72),(.92,.16),(.24,.16),(.06,-.12),(.24,-.40)])):
        with put(at(s*.06,0,-.08,ry=s*7,rz=-12)):slab(P,-.34,.30,m,.04);slab([(p*1.02+(-.02 if s<0 else .02),q*.18+.20) for p,q in((-.92,-.4),(-.10,-.4),(-.10,.4),(-.92,.4))] if s<0 else [(.24,.12),(.95,.12),(.95,.27),(.24,.27)],-.38,.34,gun(),.03)
    taper([(-.02,-.05,-.86),(.02,-.05,-.4),(-.08,-.05,-.1),(.05,-.05,.2)][::-1],.10,lum('ff5a18',8),.6);sparks(16,lum('ffa030',7),(.5,.2,.22),(.02,.05),4,(0,-.4,.42))
    with put(at(0,-.42,.62)):emblem([[move_([(.46,0),(.02,.42),(.02,.18),(-.42,.18),(-.42,-.18),(.02,-.18),(.02,-.42)],0,0,-90,.92)]],RED,redm(),thick=.14,seam=.045,plate=.09)
@scene(GOLD,deep='8c6420',glow=.7)
def upgrade():aim(2.5);A=[(0,.62),(.80,-.14),(.80,-.48),(0,.24),(-.80,-.48),(-.80,-.14)];sign([[move_(A,0,.36)],[move_(A,0,-.22)],[move_(A,0,-.80,0,.0001)]][:2]+[],GOLD,gold(),tilt=(10,0,-12));sparks(12,lum('ffd070',6),(.7,.1,.25),(.014,.03),8,(0,-.2,-.78))
@scene(CYAN,deep='285870',glow=.7)
def options():aim(2.45);sign([gear_(1.0,8,.40)])
@scene(CYAN,deep='285870',glow=.7)
def menu():aim(2.45);sign([[rect(-.86,z-.16,.86,z+.16,.08)] for z in(.58,0,-.58)],tilt=(6,0,-10))
def gun_(T,m,m2):
    with put(T):
        lathe([(.62,-.12),(.62,.02),(.44,.12),(.0,.14)],m2,12,at(z=-.70),False,.02);lathe([(.30,-.70),(.24,-.30),(.0,-.30)],m2,10,None,False,.01)
        with put(at(0,0,-.10,ry=-28)):
            slab([(-.46,-.30),(.30,-.30),(.40,-.10),(.34,.22),(-.30,.30),(-.52,.10)],-.28,.28,m,.05);slab([(-.30,-.10),(.10,-.10),(.10,.10),(-.30,.10)],-.32,-.2,m2,.02)
            for y in(-.13,.13):lathe([(.085,0),(.085,.62),(.12,.64),(.12,.82),(.06,.82),(.05,.60)],m2,14,at(.32,y,.02,ry=90),False,.008)
@scene(CYAN,**BG)
def holdfire():
    # The gun with its muzzle barred: quiet steel like the other orders, one dull red bar.
    aim(2.45,4,0,(.10,0,0));gun_(at(-.26,.1,-.10),plate_('a4b4c0',.04),dark())
    with put(rot(6,0,-8)@at(x=.62,y=-.62,z=.34)):emblem([[rect(-.13,-.52,.13,.52,.04)]],RED,plate_('a8261a',.05),thick=.1,seam=.02,plate=.06,power=1.5)
@scene(GOLD,deep='8c6420',glow=.7)
def freefire():
    aim(2.45,4,0,(.10,0,0));gun_(at(-.26,.1,-.10),plate_('a4b4c0',.04),dark());c=V((.74,-.05,.42));rd=random.Random(2)
    for i in range(9):a=R(28+(i-4)*36+rd.uniform(-8,8));l=.62 if i==4 else rd.uniform(.26,.44);streak(c,c+V((math.cos(a),0,math.sin(a)))*l,.10 if i==4 else .07,lum('ff9a20',5))
    cut(c+V((0,-.1,0)),.15,lum('ffe0a0',12),n=8)
def truck(T,h=1.0):lamp((-1.5,-4,2.5),420,'fff4e4',1.2);show('TransportTruck',T,None,None,height=h)
def way(x,z,a,col,m,s=.62,y=-1.1):
    with put(at(x,y,z)):emblem([[move_(ARROW,0,0,a,s)]],col,m,thick=.12,seam=.05,plate=.10)
@scene(GREEN,deep='1a8c50',glow=.7)
def board():aim(2.4,18,0,(0,0,.18));truck(at(.10,.2,-.26,rz=-38),.98);way(-.30,.74,-60,GREEN,greenm())
@scene(GOLD,deep='8c6420',glow=.7)
def leave():aim(2.4,18,0,(0,0,.18));truck(at(-.10,.2,-.26,rz=-38),.98);way(.36,.76,42,GOLD,gold())
@scene(CYAN,rays=.8)
def speedup():aim(2.4,18,0,(0,0,.18));truck(at(.06,.3,-.10,rz=-38),1.0);[streak((x,-.9,z),(x-.8,-.9,z+.2),r,lum('20c8ff',5)) for x,z,r in((-.12,.62,.032),(-.30,-.20,.036),(-.22,.24,.026),(.1,-.62,.028))]
def coin(T,r=.44):
    with put(T):lathe([(.0,-.07),(r*.96,-.07),(r,-.04),(r,.04),(r*.96,.07),(r*.80,.07),(r*.76,.03),(.0,.03)],gold(),40);slab([(-r*.30,0),(0,r*.46),(r*.30,0),(0,-r*.46)],-.02,.02,mat('f0b848',1,.2),.008,at=at(z=.05,rx=-90))
@scene(GOLD,deep='8c6420',glow=.7)
def sell():
    aim(2.4,24,0,(0,0,-.02))
    for x,y,n in((-.42,.05,6),(.40,.20,4),(.05,-.52,2)):[coin(at(x+random.Random(i+n).uniform(-.03,.03),y,-.80+.145*i)) for i in range(n)]
    coin(at(.62,-.7,-.50,rx=62,rz=20),.40);way(.42,.62,-90,RED,redm(),.62)
def drop_(x,z,s,m,y=-.2):
    lathe([(max(.002,abs(a)*s),b*s) for a,b in [(0,1.0),(.07,.86),(.20,.60)]+[pt(28-118*i/16,.56,0,-.28) for i in range(17)]][::-1],m,40,at(x,y,z))
def gasm():return facet('16e070',.55,.10)
@scene(GREEN,deep='1a8c50',glow=.8)
def gas():aim(2.3);drop_(0,.0,1.0,gasm());taper([(.36*math.cos(R(a)),-.72,-.28+.36*math.sin(R(a))) for a in range(196,262,6)],.05,lum('d8ffe8',7))
def shards(x,z,s,m,y=0):
    with put(at(x,y,z,s)):
        for q in((0,0,.30,1.86,0,1),(-.42,-.06,.21,1.16,-20,2),(.42,-.04,.22,1.34,17,3),(-.20,-.32,.15,.70,-13,4),(.24,-.34,.15,.62,20,5)):crystal(at(q[0],q[1],-.92,rx=0,ry=q[4]),q[2],q[3],m,q[5],tip=.34)
@scene('2a80ff',rim=ICE)
def minerals():aim(2.3,6);shards(0,0,1.0,facet('2a7cff',.7))
@scene(GOLD,deep='8c6420',glow=.8)
def mines():
    aim(2.4,22,-30,(0,0,-.04));show('Mine',at(0,0,0),None,None,height=1.5) if 0 else None
    shards(0,.30,.86,facet('ff9a18',.7),.25)
    lathe([(.98,-.92),(1.06,-.80),(.94,-.66),(.76,-.66),(.72,-.80),(.98,-.92)],gun(),10,None,False,.02);ring(.86,.05,.05,lum('ffb020',5),at(z=-.65,rx=90));[slab([(-.13,-.94),(.13,-.94),(.09,-.50),(-.09,-.50)],-1.08,-.86,steel(),.03,at=M.Rotation(i*pi/2.5+.6,4,'Z')) for i in range(5)]
@scene(GOLD,deep='6a5a3c',glow=.8)
def trade():
    aim(2.4);shards(-.52,.10,.60,facet('2a7cff',.7));drop_(.54,.04,.62,gasm())
    A=[(.92,0),(.46,.34),(.46,.12),(-.80,.12),(-.80,-.12),(.46,-.12),(.46,-.34)]
    for z,a in((.86,0),(-.86,180)):
        with put(at(0,-.2,z)):emblem([[move_(A,0,0,a,.70)]],GOLD,gold(),thick=.10,seam=.04,plate=.08)
@scene(GREEN,deep='1a8c50',glow=.8)
def vespene():aim(2.35);drop_(-.24,-.02,.92,gasm());shards(.60,-.52,.42,facet('2a7cff',.7),-.3);way(.52,.52,180,GOLD,gold(),.50,-.4)
@scene('2a80ff',rim=ICE)
def buyore():aim(2.35);shards(-.26,-.02,.80,facet('2a7cff',.7));drop_(.66,-.48,.42,gasm(),-.3);way(.56,.52,180,GOLD,gold(),.50,-.4)
@scene(EMBER,deep='c8300a',glow=.7)
def feed():
    import abilities;aim(2.1,-2)
    with put(at(0,0,.03,1.12,rz=-14)):abilities.skull(mat('8c7a6a',.2,.42,wear=.7),lum('ff5a18',8))
@scene(ICE,**BG)
def detect():
    aim(2.4);E=lambda w,h:[(w*math.cos(u),h*math.sin(u)*(1-.30*math.cos(u)**2)) for u in [i*pi/18 for i in range(36)]]
    for q,p in((.80,4),(1.02,2.6)):
        for a in(48,228):ring(q,.05,.05,lum('30b8ff',p),at(y=.1),a0=a,a1=a+84,bev=0)
    slab(E(.98,.58),-.06,.16,dark(),.03);slab(E(.88,.50),-.16,.0,mat('b8c4cc',1,.24),.03,inset=.05);slab(E(.74,.39),-.20,-.08,mat('060a10',.4,.3),.0);lathe([(.0,.0),(.35,.0),(.32,.06),(.20,.12),(0,.13)],lum('18a0ff',2.6),40,at(0,-.20,0,rx=90));ring(.34,.035,.06,lum('a0e4ff',5),at(y=-.24));lathe([(0,0),(.13,0),(.12,.03),(0,.04)],mat('02060c',0,.2),24,at(0,-.34,0,rx=90));cut((-.13,-.42,.13),.05,lum('f0fcff',10),n=6)
def turret_(n):
    aim(2.4,20,-20,(0,0,0));show('Turret',at(0,0,0),None,None,height=1.5)
@scene(CYAN,**BG)
def turrets():aim(2.4,4,0,(.10,0,0));gun_(at(-.14,.1,-.02,1.22),plate_('a4b4c0',.04),dark());cut((-.27,-.34,-.06),.11,lum('28c8ff',7),n=6)
@scene(CYAN,**BG)
def supply():aim(2.45);sign([[circ(.34,0,.50)],[[(-.76,-.82),(-.70,-.34),(-.44,-.02),(-.20,.06),(0,-.04),(.20,.06),(.44,-.02),(.70,-.34),(.76,-.82)]]])
@scene(GOLD,deep='8c6420',glow=.7)
def event():aim(2.45);sign([[[(0,.98),(.12,.92),(1.0,-.66),(.90,-.84),(-.90,-.84),(-1.0,-.66),(-.12,.92)],[(-.20,.40),(.20,.40),(.11,-.22),(-.11,-.22)][::-1],circ(.16,0,-.50,16)[::-1]]],GOLD,gold())
@scene(RED,deep='a01c14',glow=.6)
def alert():aim(2.45);sign([[ngon(1.02,4),[(-.20,.52),(.20,.52),(.11,-.10),(-.11,-.10)][::-1],circ(.16,0,-.40,16)[::-1]]],RED,redm())
@scene(CYAN,**BG)
def play():aim(2.45);sign([[[(-.60,.90),(.90,.0),(-.60,-.90)]]])
@scene(CYAN,**BG)
def help():
    import mathutils;aim(2.45);P=[pt(200-236*i/22,.44,0,.42) for i in range(23)];Q=[pt(-36+236*i/22,.16,0,.42) for i in range(23)]
    sign([[P+[(.16,.0),(.16,-.24),(-.14,-.24),(-.14,.10)]+Q],[circ(.19,.01,-.66)]])
@scene(GOLD,deep='8c6420',glow=.7)
def crown():
    aim(2.4);sign([[[(-.92,.56),(-.46,.10),(0,.86),(.46,.10),(.92,.56),(.72,-.46),(-.72,-.46)]],[rect(-.72,-.82,.72,-.58,.04)]],GOLD,gold())
    with put(rot(8,0,-14)):[cut((x,-.24,z),.10,facet('ff2a1c',1.2),n=6) for x,z in((-.40,-.14),(0,-.08),(.40,-.14))]
@scene(CYAN,**BG)
def clock():
    aim(2.45)
    with put(rot(8,0,-14)):emblem([[circ(.98),circ(.74)[::-1]],[move_([(-.08,-.08),(-.08,.58),(.08,.58),(.08,-.08)],0,0)],[move_([(-.08,-.08),(-.08,.44),(.08,.44),(.08,-.08)],0,0,-120)]])
if __name__=='__main__':
    A=sys.argv[sys.argv.index('--')+1:];out=A[0];os.makedirs(out,exist_ok=True);setup()
    for n,(f,c,k) in S.items():
        if len(A)<2 or 'all' in A or n in A:
            try:render(n,f,c,out,**k)
            except Exception as e:import traceback;traceback.print_exc();print('FAILED',n,e)
    print('done')
