"""The Zealot's equipment. Every tier has a shape of its own first and a colour second.  bl.sh shop.py <out dir> [kind|kind7|all ...]"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from stage import *
def dark():return mat('1c2128',1,.36,wear=.7)
def grip():return mat('3a241a',.1,.7)
def m_(c,r=.24):return mat(c,1,r,wear=.6)
def prof(z0,z1,w,c=lambda s:0,tip=.75,pw=.7,n=26,lean=.5,l=None,r=None):
    """Left and right edge of a blade: w half width, c centre line, both over s 0..1; lean says where the point sits (0 left, 1 right)."""
    A,B=[],[]
    for i in range(n):
        s=i/(n-1);z=z0+(z1-z0)*s;k=1 if s<tip else max(.0,(1-s)/(1-tip))**pw;h=w(s)*k;x=c(s)+(lean-.5)*2*(w(s)-h);A.append((z,x-h-(l(s,i) if l else 0)-.003));B.append((z,x+h+(r(s,i) if r else 0)+.003))
    return A,B
def edge(A,B,a,b):return [(z,x+(y-x)*a) for (z,x),(_,y) in zip(A,B)],[(z,x+(y-x)*b) for (z,x),(_,y) in zip(A,B)]
def guard(m,w=.30,h=.10,up=.0,y=.12,z=-.36):slab([(-w,z+up),(-w*.5,z+h*.5),(w*.5,z+h*.5),(w,z+up),(w*.9,z+up-h),(w*.4,z-h),(-w*.4,z-h),(-w*.9,z+up-h)],-y,y,m,.025)
def handle(m,l=.52,r=.075,z=-.44,pm=None):
    pipe([(0,0,z),(0,0,z-l)],r,grip(),14);[lathe([(r*1.08,-.014),(r*1.22,0),(r*1.08,.014)],dark(),18,at(z=z-.07-.105*k)) for k in range(int(l/.105))];cut((0,0,z-l-.05),.12,pm or m,n=6)
BL=['ff7a3a','8a98a6','c8d8e4','f0f6ff','ffb428','9ad8dc','5cb8ff','c0f0ff','ff7a1c','18b8ff','ff3c10','7cff28','e0ecff','b048ff','18ff9a','ffd040','ff1a10']
def hoop(r,w,m,T=None):
    """A thin open ring lying on z."""
    o=pipe([(r*math.cos(i*pi/24),r*math.sin(i*pi/24),0) for i in range(48)],w,m,8,closed=True)
    if T is not None:o.matrix_world=T
    return o
def blade(t):
    hot=lum(BL[t-1],6);g=BL[t-1]
    if t==1:   # a short copper knife
        A,B=prof(-.25,.72,lambda s:.20-.05*s,lambda s:.05*s*s,.45,.9,lean=.85);ridge(A,B,m_('c8642c'),.07);guard(m_('6a3a24'),.22,.10);handle(m_('6a3a24'),.42)
    elif t==2: # iron cleaver with a clipped point
        A,B=prof(-.28,.92,lambda s:.17+.10*s,lambda s:.03*s,.80,.55,lean=0);ridge(A,B,m_('5c666e',.34),.07);[lathe([(.0,-.1),(.035,-.1),(.035,.1),(0,.1)],dark(),12,at(-.06,0,z,rx=90)) for z in(.62,)];guard(dark(),.20,.12);handle(dark(),.46)
    elif t==3: # straight steel sword
        A,B=prof(-.30,1.16,lambda s:.135-.03*s,tip=.84);ridge(A,B,m_('a8b6c2'),.07);pipe([(0,-.07,-.25),(0,-.07,.72)],.018,dark());guard(m_('56626e'),.46,.10,.0);handle(m_('56626e'),.48)
    elif t==4: # leaf blade in silver
        A,B=prof(-.30,1.10,lambda s:.11+.12*math.sin(min(1,s*1.15)*pi)**2,tip=.68,pw=.85);ridge(A,B,m_('e4ecf4',.16),.09);guard(m_('9aa8b6'),.30,.12,.14);handle(m_('c8d4de'),.46,pm=gem('4aa0ff',4))
    elif t==5: # golden scimitar
        A,B=prof(-.30,1.12,lambda s:.12+.14*s,lambda s:-.20*math.sin(s*pi*.9)+.10*s,.70,.6,lean=1);ridge(A,B,m_('f0a428',.2),.08);guard(m_('a86a18'),.40,.11,-.10);handle(m_('f0a428'),.44,pm=gem('ff3020',4))
    elif t==6: # platinum flame blade
        A,B=prof(-.30,1.18,lambda s:.20-.05*s,lambda s:.055*math.sin(s*17),.80,n=44);ridge(A,B,m_('c8dcdc',.18),.08);pipe([((a+b)/2,-.085,z) for (z,a),(_,b) in list(zip(A,B))[1:32]],.020,lum(g,3));guard(m_('6a8488'),.42,.10,.12);handle(m_('c8dcdc'),.46,pm=gem(g,4))
    elif t==7: # mithril: long, slim, one lit edge
        A,B=prof(-.30,1.32,lambda s:.115-.02*s,lambda s:.16*s*s-.04,.86,.8,lean=1);ridge(A,B,m_('88aac0',.18),.07);ridge(*edge(A,B,.80,1.12),hot,.03);lathe([(.0,-.03),(.24,-.03),(.27,0),(.24,.03),(0,.03)],m_('35566c'),8,at(z=-.34),False,.01);handle(m_('35566c'),.62)
    elif t==8: # diamond: grown, not forged
        f=facet('a8e4ff',.8);crystal(at(0,0,-.36),.21,1.62,f,3,5,.45);crystal(at(-.10,.03,-.30,ry=-15),.12,.88,f,4,5);crystal(at(.10,.03,-.30,ry=15),.12,.70,f,7,5);guard(m_('5c7c90'),.34,.14,.10);handle(m_('88aac0'),.44,pm=f)
    elif t==9: # pro: a machined single edge
        A,B=prof(-.30,1.18,lambda s:.20,lambda s:0,.80,1.0,lean=1);ridge(*edge(A,B,0,.62),m_('4c5660'),.10);ridge(*edge(A,B,.66,1.0),hot,.05);[slab([(-.16,z),(.02,z+.06),(.02,z+.12),(-.16,z+.06)],-.14,.14,dark(),.01) for z in(.05,.35,.65)];guard(dark(),.28,.20);handle(dark(),.48,pm=hot)
    elif t==10: # energizer: two prongs, lightning between them
        for s_ in(-1,1):A,B=prof(-.30,1.16,lambda s:.075,lambda s:s_*(.10+.15*math.sin(s*pi)**.8),.80,lean=.5+s_*.5);ridge(A,B,m_('5c7080'),.08)
        bolt((0,-.02,-.26),(0,-.02,1.14),.040,hot,4,.14,9,0);bolt((0,-.05,-.26),(.02,-.05,1.0),.018,lum('d8f6ff',12),7,.18,9,0);guard(dark(),.40,.14,.06);handle(dark(),.46,pm=hot)
    elif t==11: # pulverizer: a slab with molten cracks
        A,B=prof(-.30,1.06,lambda s:.26+.10*s,tip=.90,pw=.5);ridge(A,B,m_('54443e',.4),.14);bolt((-.05,-.17,-.22),(.05,-.17,1.0),.034,hot,5,.16,7);bolt((.18,-.13,.1),(-.16,-.14,.62),.024,hot,9,.2,5,0);[spike((s_*.28,0,z),(s_*.48,0,z+.12),.08,dark()) for s_ in(-1,1) for z in(.86,.52)];guard(dark(),.36,.18);handle(dark(),.46,pm=hot)
    elif t==12: # atomizer: a core with rings round the blade
        A,B=prof(-.30,1.22,lambda s:.15+.03*math.sin(s*9),tip=.72,pw=.9);ridge(*edge(A,B,0,.40),m_('4a5a48'),.09);ridge(*edge(A,B,.60,1),m_('4a5a48'),.09);ridge(*edge(A,B,.40,.60),hot,.05)
        for a,z in((22,.30),(-22,.30)):hoop(.40,.022,hot,at(0,0,z,ry=a,rx=20))
        guard(dark(),.32,.14,.12);handle(dark(),.46,pm=hot)
    elif t==13: # elucidator: black blade, white line
        A,B=prof(-.30,1.36,lambda s:.12,tip=.88);ridge(A,B,mat('0c0e12',1,.2,wear=.9),.08);ridge(*edge(A,B,-.10,.10),hot,.03);ridge(*edge(A,B,.90,1.1),hot,.03);slab([(-.56,-.34),(.56,-.34),(.50,-.44),(.10,-.40),(0,-.52),(-.10,-.40),(-.50,-.44)],-.09,.09,m_('c8d4de'),.02);handle(dark(),.60,pm=hot)
    elif t==14: # ultimate: three blades
        for s_,h in((0,1.30),(-1,.86),(1,.86)):A,B=prof(-.28,h,lambda s:.105,lambda s:s_*(.14+.20*s**.6),.70,lean=.5+s_*.4);ridge(*edge(A,B,0,.34),m_('6a4a80'),.08);ridge(*edge(A,B,.66,1),m_('6a4a80'),.08);ridge(*edge(A,B,.34,.66),hot,.05)
        guard(dark(),.42,.18,.10);handle(dark(),.46,pm=hot)
    elif t==15: # plutonium: a saw
        A,B=prof(-.30,1.18,lambda s:.20,lambda s:.03,.86,n=26,l=lambda s,i:.09*(i%3==0)*(.05<s<.88),r=lambda s,i:.09*(i%3==0)*(.05<s<.88));ridge(A,B,m_('3c5448'),.09);ridge(*edge(A,B,.38,.62),hot,.11);guard(dark(),.34,.16);handle(dark(),.46,pm=hot);sparks(10,hot,(.6,.2,.7),(.02,.04),4,(0,-.1,.4),.4)
    elif t==16: # radiant: the sun behind the guard
        A,B=prof(-.24,1.32,lambda s:.17-.03*s,tip=.80);ridge(*edge(A,B,0,.34),m_('f0b848'),.09);ridge(*edge(A,B,.66,1),m_('f0b848'),.09);ridge(*edge(A,B,.34,.66),lum('ffe890',9),.05);ring(.36,.05,.08,m_('f0a428'),at(z=-.30));cut((0,-.12,-.30),.17,lum('fff0b0',10),n=8)
        for i in range(12):a=i*pi/6+pi/12;d=V((math.cos(a),0,math.sin(a)));spike(V((0,0,-.30))+d*.36,V((0,0,-.30))+d*(.70 if i%2 else .54),.06,hot if i%2 else m_('f0a428'),4,.6)
        handle(m_('f0a428'),.50,z=-.62,pm=hot)
    else:      # final: too large for anyone else
        barb=lambda *C:lambda s,i:max([.17*(1-(s-c)/.17) for c in C if c<=s<c+.17]+[0]);A,B=prof(-.34,1.42,lambda s:.20-.03*s,lambda s:.05*math.sin(s*4),.74,.9,n=70,l=barb(.12,.42),r=barb(.27,.57));ridge(A,B,mat('5a4a4e',1,.24,wear=.9),.12);ridge(*edge(A,B,.38,.62),hot,.14);bolt((.0,-.17,.1),(.30,-.12,.62),.022,hot,3,.2,5,0);bolt((.0,-.17,.4),(-.28,-.12,.86),.022,hot,8,.2,5,0)
        for s_ in(-1,1):spike((s_*.22,0,-.36),(s_*.74,0,.04),.12,dark(),5,.6);spike((s_*.22,0,-.44),(s_*.56,0,-.70),.09,dark(),5,.6)
        cut((0,-.20,-.38),.15,lum('ff5030',10),n=6);handle(dark(),.46,z=-.48,pm=hot);sparks(9,hot,(.8,.2,.9),(.012,.028),6,(0,.1,.4),.6)
# --------------------------------------------------------------- armour
#      plate, trim, light, shoulder, chest, core, crown
AR=[('8a5c34','4a3020',None,'none','planks',0,0),('8a5c34','7c8a96',None,'cap','planks',0,0),('84909a','4a545e',None,'cap','plain',8,0),('a4b2be','4c5a66',None,'lames','ribs',8,0),('e6eef6','8494a4',None,'lames','scales',4,1),('f0a428','8a5414',None,'wing','ribs',6,2),('c8dcdc','4c7478','60f0ff','angle','ribs',4,1),
 ('7c98b4','2c3e50','3a9cff','angle','plain',3,2),('3c5a6c','16222c','18c8ff','lames','scales',6,3),('b87c1c','3c2808','ffb018','wing','plain',8,4),('4a4e54','16181c','ff6a14','block','planks',4,2),('34424e','0c1218','20f0e0','angle','scales',6,5),('4a6440','142014','80ff28','block','ribs',3,5),('5c1e22','160808','ff2014','horn','scales',4,6)]
def armor(t):
    a,b,g,sh,ch,core,crown=AR[t-1];wood=t<3;P=mat(a,0 if wood else 1,.55 if wood else .24,wear=.6);D=mat(b,0 if t==1 else 1,.4,wear=.6);H=lum(g,6) if g else None;U_=mat('14171c',.6,.6)
    slab([(-.50,.56),(-.62,.12),(-.46,-.52),(-.22,-.86),(.22,-.86),(.46,-.52),(.62,.12),(.50,.56),(.20,.66),(-.20,.66)],-.12,.30,U_,.05)
    if ch=='planks':
        for k in range(5):x=-.46+.23*k;h=.06*abs(k-2);slab([(x-.105,.52-h*.5),(x+.105,.52-h*.5),(x+.10,-.74+h*2.0),(x-.10,-.74+h*2.0)],-.34+.03*abs(k-2),-.08,P,.025)
        for z in(.30,-.34):slab([(-.60,z-.06),(.60,z-.06),(.60,z+.06),(-.60,z+.06)],-.40,-.05,D,.02);[lathe([(0,-.02),(.04,-.015),(.0,.03)],D,10,at(x,-.41,z,rx=90)) for x in(-.46,-.23,0,.23,.46)]
        if H:bolt((-.30,-.42,.40),(.05,-.42,-.70),.022,H,3);bolt((.34,-.42,.44),(.12,-.42,-.30),.020,H,5)
    else:
        for s in(-1,1):slab([(s*.03,.44),(s*.24,.60),(s*.56,.48),(s*.64,.14),(s*.44,-.12),(s*.03,-.20)],-.40,-.06,P,.04,inset=.16)
        if ch=='plain':
            slab([(-.38,-.18),(.38,-.18),(.26,-.80),(0,-.92),(-.26,-.80)],-.36,-.04,D,.04,inset=.10);slab([(-.10,-.20),(.10,-.20),(.05,-.84),(-.05,-.84)],-.42,-.20,P,.02)
        if ch=='ribs':
            for k in range(4):z=-.24-.16*k;w=.46-.075*k;[slab([(s*.03,z-.02),(s*w,z+.07),(s*(w-.04),z-.07),(s*.03,z-.14)],-.34+.03*k,-.04,P if k%2 else D,.02,inset=.10) for s in(-1,1)]
        if ch=='scales':
            for r in range(4):
                for k in range(4-r%2 if r<3 else 2):x=(k-(3-r%2 if r<3 else 1)/2)*.20;slab([(x-.10,-.16-.16*r),(x+.10,-.16-.16*r),(x+.09,-.30-.16*r),(x,-.38-.16*r),(x-.09,-.30-.16*r)],-.38+.02*r,-.05,P if (k+r)%2 else D,.015,inset=.12)
        if H:[pipe([(s*.18,-.42,.50),(s*.46,-.40,.34),(s*.50,-.38,.08),(s*.24,-.41,-.10)],.024,H,8) for s in(-1,1)]
    for s in(-1,1):
        slab([(s*.05,.56),(s*.30,.60),(s*.38,.88),(s*.24,.96),(s*.12,.70)],-.24,.16,D,.03,inset=.12)
        if sh=='none':slab([(s*.24,.62),(s*.50,.56),(s*.52,.40),(s*.28,.42)],-.36,.10,mat('5a3a22',0,.7),.03)
        if sh=='cap':o=lathe([(.0,.26),(.16,.22),(.27,.10),(.30,-.04),(.24,-.04)],P if t>2 else D,20,at(s*.74,0,.40,ry=s*24));lathe([(.29,-.05),(.33,-.02),(.29,.02)],D,20,at(s*.74,0,.40,ry=s*24))
        if sh=='lames':
            for k in range(3):c=V((s*(.70+.055*k),0,.46-.19*k));q=.36-.05*k;slab([(c.x+q*math.cos(u),c.z+q*.74*math.sin(u)) for u in [i*pi/9 for i in range(-1,11)]],-.36+.05*k,.24,P if k%2==0 else D,.035,inset=.22)
        if sh=='wing':
            for k in range(4):slab([(s*.52,.30-.12*k),(s*.60,.56-.10*k),(s*(1.22-.10*k),.86-.26*k),(s*(1.02-.10*k),.40-.20*k)],-.30+.06*k,-.10+.06*k,P if k%2==0 else D,.02,inset=.10)
        if sh=='angle':slab([(s*.48,.62),(s*.84,.78),(s*1.12,.44),(s*1.02,.02),(s*.70,.10)],-.34,.22,P,.04,inset=.18);slab([(s*.66,.20),(s*1.00,.10),(s*.92,-.20),(s*.72,-.12)],-.26,.18,D,.03,inset=.12)
        if sh=='block':slab([(s*.50,.70),(s*1.12,.66),(s*1.16,.10),(s*.96,-.06),(s*.58,.12)],-.38,.26,P,.06,inset=.10);slab([(s*.62,.52),(s*1.02,.50),(s*1.02,.36),(s*.62,.36)],-.42,-.30,H or D,.0)
        if sh=='horn':slab([(s*.48,.60),(s*.86,.70),(s*1.10,.36),(s*.96,.0),(s*.66,.12)],-.36,.22,P,.04,inset=.2);[spike((s*x,0,z),(s*x2,0,z2),.12,D,5,.7) for x,z,x2,z2 in((.72,.62,.86,1.20),(.92,.52,1.24,.98),(1.0,.28,1.36,.52))]
        if H and sh in('angle','wing','lames','horn'):pipe([(s*.66,-.37,.56),(s*.92,-.32,.46),(s*.98,-.30,.18)],.026,H,8)
        for k in range(crown//2):spike((s*(.20+.16*k),.1,.70),(s*(.30+.26*k),.1,1.14-.12*k),.07,H if H and t>=12 else D,4,.6)
    if core:
        lathe([(.17,-.05),(.23,0),(.20,.06),(.13,.06)],D,core if core>3 else 3,at(0,-.36,.16,rx=90)@M.Rotation(pi/2 if core!=4 else 0,4,'Z'),False,.012);cut((0,-.44,.16),.17,lum(g,7) if g else facet({3:'4c88c0',4:'5aa8ff',5:'3a78ff',6:'ff3a20'}[t],1.0),n=core,turn=pi/2 if core!=4 else 0)
# --------------------------------------------------------------- gloves: the old geometry, larger
gear.GL[:3]=[('Cloth','b4a88e','6a6050'),('Leather','a2481c','3c1c0e'),('Hide','6a5434','cdb48a')]
def gloves(t):gear.gloves(t)
# --------------------------------------------------------------- amulets: each stone has its own cut
AM=[('b89060','40d8e8'),('6c7884','9a30ff'),('a4b2be','ff9410'),('a4b2be','ff2a80'),('e6eef6','1a50ff'),('e6eef6','10d860'),('f0a428','ff1420'),('f0a428','ff5c20'),('5c7084','60c8ff'),('2c2834','a030ff'),('c8e4f4','d8f4ff')]
def amulet(t):
    a,g=AM[t-1];F=m_(a);D=dark();G=facet(g,1.1);H=lum(g,5);r=.40+.012*t;c=V((0,0,-.26));n=40
    O={1:[pt_(i*30,r*.88) for i in range(12)],2:[(0,r*1.25),(r*.80,r*.55),(r*.80,-r*.55),(0,-r*1.25),(-r*.80,-r*.55),(-r*.80,r*.55)],3:[(0,r*1.12),(r*1.12,0),(0,-r*1.12),(-r*1.12,0)],4:[(-r*1.10,r*.72),(r*1.10,r*.72),(r*.90,r*.30),(0,-r*1.20),(-r*.90,r*.30)],
       5:[(r*1.12*math.cos(i*pi/8),r*.86*math.sin(i*pi/8)) for i in range(16)],6:[(-r*.55,r*1.12),(r*.55,r*1.12),(r*.85,r*.80),(r*.85,-r*.80),(r*.55,-r*1.12),(-r*.55,-r*1.12),(-r*.85,-r*.80),(-r*.85,r*.80)],7:[(0,r*1.35),(r*.50,r*.45),(r*.90,-r*.20),(r*.72,-r*.80),(0,-r*1.12),(-r*.72,-r*.80),(-r*.90,-r*.20),(-r*.50,r*.45)],
       8:[pt_(90+i*30,r*(1.22 if i%2==0 else .74)) for i in range(12)],9:[pt_(90+i*60,r*.95) for i in range(6)],10:[(0,r*1.45),(r*.52,0),(0,-r*1.45),(-r*.52,0)],11:[(-r*.62,r*.78),(r*.62,r*.78),(r*1.12,r*.30),(0,-r*1.25),(-r*1.12,r*.30)]}[t]
    S_=lambda k,z=0:[(x*k,q*k+z) for x,q in O]
    with put(M.Translation(c)):
        slab(S_(1.26),-.06,.12,D,.03);slab(S_(1.20),-.13,.02,F,.035,inset=.05);slab(S_(1.02),-.15,-.04,mat('08090c',.4,.3),.0)
        m=len(O);v=[(x*.96,-.12,z*.96) for x,z in O]+[(x*.52,-.33,z*.52) for x,z in O];obj(v,[[i,(i+1)%m,m+(i+1)%m,m+i] for i in range(m)]+[list(range(m,2*m))],G,.006,1);cut((-r*.30,-.36,r*.32),.045,lum('ffffff',8),n=4)
        if t in(5,6):
            for i in range(8):p=V((math.cos(i*pi/4+pi/8)*r*1.38,-.08,math.sin(i*pi/4+pi/8)*r*(1.12 if t==5 else 1.40)));cut(p,.065,G if t==6 else F,n=6)
        if t in(7,8):
            for i in range(12):q=pt_(i*30+15,1);spike((q[0]*r*1.12,0,q[1]*r*1.16),(q[0]*r*1.62,0,q[1]*r*1.62),.07,F,4,.6)
        if t==9:
            for s in(-1,1):
                for k in range(3):slab([(s*r*.9,.20-.20*k),(s*r*1.2,.34-.20*k),(s*(1.05-.12*k),.52-.34*k),(s*r*1.25,.10-.20*k)],-.10+.03*k,.04,F,.015,inset=.1);pipe([(s*r*1.15,-.13,.24-.20*k),(s*(.92-.12*k),-.10,.42-.32*k)],.018,H,6)
        if t==10:
            for s in(-1,1):
                P=[pt_(a_,.62) for a_ in range(-70,75,10)];Q=[pt_(a_,.50) for a_ in range(70,-75,-10)];slab([(s*x*1.0+s*.10,z) for x,z in P]+[(s*x*1.0-s*.02+s*.06,z) for x,z in Q],-.08,.06,F,.02);pipe([(s*x*.56/.62+s*.10,-.12,z*.9) for x,z in P],.022,H,6)
        if t==11:
            for i in range(16):q=pt_(i*22.5,1);l=1.95 if i%4==0 else 1.55 if i%2==0 else 1.36;spike((q[0]*r*1.12,.04,q[1]*r*1.1),(q[0]*r*l,.04,q[1]*r*l),.055,lum('d8f4ff',5) if i%2==0 else F,4,.6)
    top=max(z for _,z in O)*1.26+c.z;pipe([(0,0,top-.05),(0,0,top+.10)],.06,F,10);k=9
    for s in(-1,1):
        P=bez([(0,.05,top+.08),(s*.34,.05,top+.16),(s*.62,.05,.78),(s*.86,.08,1.30)],k)
        for i in range(k-1):p=(V(P[i])+V(P[i+1]))/2;d=V(P[i+1])-V(P[i]);o=ring(.078,.036,.05,F,None,16,.008);o.matrix_world=M.Translation(p)@M.Rotation(math.atan2(d.x,d.z),4,'Y')@M.Rotation(R(68*(i%2)),4,'Z')@M.Diagonal((.72,1,1.28,1))
def pt_(a,r):return (r*math.cos(R(a)),r*math.sin(R(a)))
# --------------------------------------------------------------- injectors: one, two or three cells, then the cage round them
PO=['e02020','ff4a18','ff7a10','ff2a78','c030ff','6a3cff','1c78ff','10d0f0','10f080','a0f018','ffb010','fff0b8']
def potion(t):
    col=PO[t-1];stage=(t-1)%3;cells=1+(t-1)//4;F=m_(['7c8a96','a4b2be','f0a428'][cells-1]);D=dark();f=bpy.data.materials.new('fluid');n=f.node_tree;b=n.nodes['Principled BSDF'];nz=n.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=3.4;nz.inputs['Distortion'].default_value=1.8;q=n.nodes.new('ShaderNodeMapRange');q.inputs[1].default_value=.35;q.inputs[2].default_value=.7;q.inputs[3].default_value=.5;q.inputs[4].default_value=2.6;n.links.new(nz.outputs[0],q.inputs[0]);b.inputs['Base Color'].default_value=lin(col);b.inputs['Emission Color'].default_value=lin(col);b.inputs['Roughness'].default_value=.1;b.inputs['Coat Weight'].default_value=1;n.links.new(q.outputs[0],b.inputs['Emission Strength'])
    k_=(t-1)%4;r=(.34,.25,.215)[cells-1]*(1+.05*k_);h=(.44,.52,.56)[cells-1]*(1+.06*k_)
    for i in range(cells):
        x=(i-(cells-1)/2)*r*2.55;z=.14 if cells==3 and i==1 else 0;y=-.12 if i==1 or cells==2 and i==0 else 0
        with put(at(x,y,z-.06)):
            lathe([(r*.90,-h),(r*.90,h)],f,36);[lathe([(r*.92,-.02),(r*.99,0),(r*.92,.02)],F,36,at(z=h*q_)) for q_ in(-.45,.45)]
            streak((-r*.52,-r*.80,h*.80),(-r*.52,-r*.80,-h*.7),.030,lum('ffffff',2.4))
            for s in(1,-1):
                with put(at(z=s*h,rx=0 if s>0 else 180)):lathe([(r*1.02,-.08),(r*1.22,-.04),(r*1.22,.08),(r*.95,.17),(r*.5,.20),(0,.20)],F,8,None,False,.018);lathe([(r*.5,.18),(r*.5,.28),(0,.28)],D,8,None,False,.01)
            for i2 in range(4 if k_<2 else 6):a=i2*2*pi/(4 if k_<2 else 6)+.5;pipe([(r*1.10*math.cos(a),r*1.10*math.sin(a),-h),(r*1.10*math.cos(a),r*1.10*math.sin(a),h)],.026,D,6)
            if cells==1:lathe([(.07,.28),(.07,.42),(.035,.46),(.012,.50),(.006,.92)],m_('c8d4de'),14,at(z=h))
            elif i==cells//2 or cells==2:lathe([(.05,.26),(.05,.36),(.012,.42),(.006,.66)],m_('c8d4de'),12,at(z=h))
            if k_==3:cut((0,-r*1.25,0),.12,lum(col,5),n=6);[slab([(-.06,-h*.8),(.06,-h*.8),(.06,h*.8),(-.06,h*.8)],-r*1.22,-r*1.08,F,.015)]
    if cells>1:w=r*2.55*(cells-1)/2+r*1.1;[slab([(-w,z-.09),(w,z-.09),(w+.10,z),(w,z+.09),(-w,z+.09),(-w-.10,z)],-r*.6,r*.9,D,.03) for z in(-h*.98,h*.62)]
    if t>=10:[spike((s*(w+.05),0,z),(s*(w+.26+.05*(t-10)),0,z+.26),.08,F,5,.7) for s in(-1,1) for z in(-h*.95,h*.6)]
    if t==12:ring(1.02,.05,.05,lum(col,4),at(y=.4))
# --------------------------------------------------------------- boots
BO=[('7a4c2c','402818',None),('6c7884','363e46',None),('a4b2be','4c5a66',None),('e6eef6','8494a4',None),('f0a428','8a5414',None),('4c5c6c','161c24','18c0ff'),('54487c','1a1630','9a48ff'),('3c5c4c','122018','18ff90'),('6c4838','201410','ff6a14'),('b87c1c','3c2808','ffb818'),('d8e4ec','4c5662','e8f0ff'),('5c1e22','160808','ff2014')]
def boots(t):
    a,b,g=BO[t-1];P=mat(a,0 if t==1 else 1,.55 if t==1 else .24,wear=.6);D=mat(b,0 if t==1 else 1,.4,wear=.6);H=lum(g,6) if g else None;S_=mat('14171c',.5,.55);h=(.10,.34,.42,.50,.58)[t-1] if t<6 else .62        # shaft grows with the tier
    slab([(-.56,-.70),(-.58,-.86),(.66,-.86),(.86,-.74),(.78,-.64),(.20,-.62)],-.28,.28,S_,.03)
    lathe([(.26,-.66),(.28,-.40),(.31,0),(.36,h),(.38,h+.06),(.30,h+.06)],D,24,at(-.24,0,0),squash=.82)
    slab([(-.52,-.66),(-.52,-.36),(-.30,-.22),(.02,-.24),(.34,-.40),(.70,-.52),(.80,-.64),(.60,-.70)],-.27,.27,P,.06)
    if t==1:
        for k in range(3):pipe([(-.50,-.30,-.18+.12*k),(-.24,-.34,-.20+.12*k),(.04,-.30,-.18+.12*k)],.030,D,8)
        lathe([(.36,-.05),(.41,0),(.36,.05)],mat('b08a60',0,.8),24,at(-.24,0,h+.04),squash=.82)
    else:
        n=2 if t<4 else 3
        for k in range(n):x=.06+.19*k;z=-.30-.085*k;slab([(x-.14,z+.08),(x+.12,z-.03),(x+.18,z-.20),(x-.09,z-.11)],-.31+.012*k,.31-.012*k,D if k%2 else P,.024)
        for k in range(1+(t>2)+(t>4)):z=h-.14-.30*k;w=.38-.035*k;slab([(-.24-w*.8,z+.16),(-.24+w*.9,z+.24),(-.24+w*1.10,z-.02),(-.24+w*.6,z-.16),(-.24-w*.7,z-.12)],-.40+.03*k,-.10,P if k%2==0 else D,.03,inset=.13)
        slab([(.02,h-.02),(.22,h+.16+.02*min(t,8)),(.24,h-.10),(.12,h-.36),(-.02,h-.26)],-.22,.14,P,.03)
    if t in(3,4,5):         # heel wings of metal: one, two, three
        for k in range(t-2):z=.22-.24*k;slab([(-.50,z-.10),(-.60,z+.10),(-1.04+.08*k,z+.42),(-.84+.04*k,z+.02),(-.56,z-.16)],-.10-.03*k,.02,P if k%2==0 else D,.015,inset=.08)
    if t>=6:
        n=t-5 if t<10 else 4
        for k in range(n):       # wings of light: one feather per step
            z=.40-.24*k;l=.66-.06*k+(.10 if t>=10 else 0);p=[(-.44,z-.06),(-.52-l*.45,z+.20+l*.30),(-.50-l,z+.24+l*.42),(-.50-l*.50,z+.02+l*.08),(-.44,z-.18)];slab(p,-.10-.03*k,-.02,H,.0);slab([(-.40,z+.02),(-.52-l*.40,z+.24+l*.28),(-.50-l*.96,z+.30+l*.42),(-.52-l*.45,z+.14+l*.22)],-.13-.03*k,.02,D,.01)
        pipe([(.02,-.40,h+.04),(.06,-.38,.24),(-.04,-.35,-.10)],.024,H,8);pipe([(-.46,-.285,-.76),(.52,-.285,-.76)],.026,H,8);cut((-.14,-.44,h-.12),.13,H,n=6)
    if t>=10:               # legends leave fire behind
        for k in range(3+t-10):spike((.62-.36*k,-.02,-.55+.10*k*(k<2)),(.72-.36*k,-.02,-.28+.12*k),.075,H if k%2 else P,4,.6)
        [streak((-.58,-.2,-.80+.13*k),(-1.05-.05*(t-10)+.12*k,-.2,-.80+.13*k),.040,H) for k in range(t-8)]
    if t==11:ring(.98,.045,.05,H,at(-.10,.4,.0))
    if t==12:[spike((-.24+.18*k,0,h+.02),(-.30+.24*k,0,h+.44),.07,H,4,.6) for k in(-1,0,1)]
# --------------------------------------------------------------- rings of sight
RI=[('b87048','28d0e8'),('8494a4','2a80ff'),('c4d0dc','18f080'),('e6eef6','b040ff'),('f0a428','ff8a10'),('3c3438','ff2014')]
def band_(m,n=64):
    P=[(.50,-.15),(.60,-.17),(.67,-.10),(.69,0),(.67,.10),(.60,.17),(.50,.15),(.48,0)];k=len(P);v=[(r*math.cos(i*2*pi/n),y,r*math.sin(i*2*pi/n)) for i in range(n) for r,y in P];return obj(v,[[i*k+j,i*k+(j+1)%k,((i+1)%n)*k+(j+1)%k,((i+1)%n)*k+j] for i in range(n) for j in range(k)],m,0,smooth=True)
def ring_(t):
    a,g=RI[t-1];F=m_(a,.18);D=dark();H=lum(g,5)
    with put(at(0,.05,-.34)@rot(x=16,z=30)):band_(F);hoop(.672,.026,H if t>=3 else D,turn(90,'X'));[hoop(.655,.016,D,at(y=y)@turn(90,'X')) for y in(-.10,.10)]
    with put(at(0,-.16,.40)):
        w=.60;E=lambda k,h:[(k*w*math.cos(u),h*.40*math.sin(u)*(1-.22*abs(math.cos(u)))) for u in [i*pi/14 for i in range(28)]]
        slab([(-.26,-.52),(.26,-.52),(.40,-.10),(-.40,-.10)],-.06,.20,D,.04);slab(E(1.12,1.14),-.10,.14,D,.03);slab(E(1.02,1.0),-.18,.02,F,.03,inset=.06);slab(E(.80,.74),-.20,-.06,mat('060608',.4,.3),.0)
        lathe([(0,0),(.25,.0),(.23,.05),(.13,.10),(0,.11)],lum(g,2.4),36,at(0,-.20,0,rx=90));ring(.24,.03,.05,lum(g,8),at(y=-.23));slab([(0,.22),(.045,0),(0,-.22),(-.045,0)],-.36,-.32,mat('030304',0,.3),0);cut((-.09,-.36,.10),.035,lum('ffffff',9),n=6)
        for i in range(t-1):          # lashes: one more with every tier
            q=(i-(t-2)/2)*.24;spike((q*1.05,-.08,.34-.25*q*q),(q*1.65,-.04,.66-.34*q*q),.075,H if t>=4 and i%2==(t-2)%2 and 0 else F,4,.7)
        for s in(-1,1):spike((s*w*.98,-.06,0),(s*(w+.24+.03*t),-.02,0),.08,F,4,.7)
        if t>=5:[cut((s*.36,-.24,.0),.05,H,n=6) for s in(-1,1)]
    if t==6:ring(1.06,.035,.04,H,at(y=.4))
KINDS={'blade':(17,blade,(rot(y=42)@at(-.03,0,-.14),2.20),lambda t:BL[t-1]),'armor':(14,armor,(rot(z=-14,x=3)@at(z=-.02),2.48),lambda t:AR[t-1][2] or {1:'c07840',2:'8a98a6',3:'8a98a6',4:'a8c0d4',5:'c8e0f8',6:'ffa820'}[t]),'gloves':(8,gloves,(at(.02,0,-.10)@rot(y=12,z=-16),2.70),lambda t:['c08850','d86a30','a87c48','40a070','e0d0a0','18b8ff','ff8a10','b040ff'][t-1]),
 'amulet':(11,amulet,(rot(z=-12)@at(z=-.08),2.30),lambda t:AM[t-1][1]),'potion':(12,potion,(rot(y=20)@at(z=-.06),2.40),lambda t:PO[t-1]),'boots':(12,boots,(at(.10,0,.0)@rot(z=-22),2.42),lambda t:BO[t-1][2] or {1:'c07840',2:'8a98a6',3:'a8c0d4',4:'c8e0f8',5:'ffa820'}[t]),'ring':(6,ring_,(rot(z=-8)@at(z=.04),2.34),lambda t:RI[t-1][1])}
if __name__=='__main__':
    A=sys.argv[sys.argv.index('--')+1:];out=A[0];os.makedirs(out,exist_ok=True);setup()
    for k,(n,f,(T,size),col) in KINDS.items():
        for t in range(1,n+1):
            if not(len(A)<2 or 'all' in A or k in A or f'{k}{t}' in A):continue
            def make():
                aim(size)
                with put(T):f(t)
            c=col(t);low=t<=(5 if k in('blade','armor','boots','gloves') else 0)
            try:render(f'{k}{t}',make,c,out,rim='a8c4d8' if low and t!=1 else 'ffc0a0' if k=='blade' and t==17 else c,glow=.40 if k=='blade' and t==17 else .42 if low else .42+.26*t/n,rays=0 if t<n*.6 else .55*(t/n))
            except Exception as e:import traceback;traceback.print_exc();print('FAILED',k,t,e)
    print('done')
