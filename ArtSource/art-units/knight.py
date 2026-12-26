"""The Zealot, a knight of the far future. blender -b -P knight.py -- <base|Skin[,Skin..]> <steps> [clips]   (see run)
Swords are aimed by hand: `sword` puts the wrist somewhere and points the blade along a direction in the world."""
import sys,os; sys.path[:0]=[(__import__('os').path.abspath(__file__).replace(chr(92),'/').split('/ArtSource/')[0]+"/ArtSource/art-common"),(__import__('os').path.abspath(__file__).replace(chr(92),'/').split('/ArtSource/')[0]+"/ArtSource/art-units")]; import ac,bpy,arms,numpy as np
from math import *
from mathutils import Vector, Matrix
import knight_geo as hg, knight_grip as kg
from knight_geo import HIP,KNEE,ANK,BALL,SHO,ELB,WRI,HANDT,HEAD
OUT=os.environ.get('NF_ART',(__import__('tempfile').gettempdir().replace(chr(92),'/')+"/nightfall/nfart/Assets/Hunt/Art/Resources")); SC=os.environ.get("NF_SHEETS",(__import__('tempfile').gettempdir().replace(chr(92),'/')+"/nightfall/scratchpad/zealot/"))
W0,E0,HT=Vector(WRI),Vector(ELB),Vector(HANDT)
BONES={ 'Root':((0,0,0),(0,0,.2),None),'Hips':((0,.0,1.08),(0,.0,1.18),'Root'),'Spine':((0,.0,1.16),(0,.0,1.34),'Hips'),'Chest':((0,.0,1.34),(0,.0,1.70),'Spine'),
 'Neck':((0,.0,1.73),(0,-.005,1.80),'Chest'),'Head':((0,-.010,1.80),(0,-.010,2.0),'Neck'),'Core':((0,-.215,1.62),(0,-.30,1.62),'Chest'),'Muzzle':((0,-.65,1.45),(0,-.85,1.45),'Chest',False),
 'TassetF':((0,-.150,1.09),(0,-.170,.80),'Hips'),'Tasset_L':((.150,-.03,1.06),(.200,-.04,.80),'Hips'),
 'Shoulder_L':((.10,.01,1.71),SHO,'Chest'),'Pauldron_L':((.18,.01,1.77),(.40,.01,1.74),'Shoulder_L'),'PauldronLow_R':((-.29,.01,1.70),(-.45,.02,1.52),'UpperArm_R'),
 'UpperArm_L':(SHO,ELB,'Shoulder_L'),'Forearm_L':(ELB,WRI,'UpperArm_L'),'Hand_L':(WRI,HANDT,'Forearm_L'),'Fingers_L':(HANDT,(HT.x,HT.y-.05,HT.z-.03),'Hand_L'),'Thumb_L':((HT.x-.03,HT.y-.02,HT.z+.05),(HT.x-.03,HT.y-.05,HT.z-.02),'Hand_L'),
 'Blade_L':((HT.x,HT.y-.15,HT.z),(HT.x,HT.y-1.2,HT.z),'Hand_L'),
 'Thigh_L':(HIP,KNEE,'Hips'),'Shin_L':(KNEE,ANK,'Thigh_L'),'Foot_L':(ANK,BALL,'Shin_L'),'Toe_L':(BALL,(BALL[0],BALL[1]-.12,.02),'Foot_L') }
kg.bone(BONES)
FO=Vector(ANK)-Vector(BALL)
def add(a,b): return tuple(x+y for x,y in zip(a,b))
DROP=dict(Shoulder=4,Pauldron=3)       # in every clip the shoulders are down and the plates lie on them
def sym(P,b,x=0,y=0,z=0): y+=DROP.get(b,0); P.rot(b+'_L',x,y,z); P.rot(b+'_R',x,-y,-z)
def foot(P,s,ball,pitch=0,yaw=0,knee=(.12,-1,0),toe=None):
    """plant the ball of the foot (x outward); pitch > 0 lifts the heel, the toes stay flat near the ground"""
    sx=1 if s=='L' else -1; q=ac.Euler([radians(pitch),0,radians(yaw*sx)],'XYZ').to_matrix(); a=Vector((ball[0]*sx,ball[1],ball[2]+BALL[2]))+q@Vector((FO.x*sx,FO.y,FO.z))
    P.ik('Thigh_'+s,'Shin_'+s,'Foot_'+s,a,(knee[0]*sx,knee[1],knee[2]),(pitch,0,yaw*sx)); g=max(0,1-ball[2]*2.2); P.rot('Toe_'+s,-pitch*g+(toe or 0))
def axes(a,b): a=a.normalized(); b=(b-a*b.dot(a)).normalized(); return Matrix((a,b,a.cross(b))).transposed()
ARMS={}
TRUNK=dict(c=(0,0,.45),r=(.31,.26))
def arm(P,s):
    if s not in ARMS: a=ARMS[s]=arms.Arm(P,s,HANDT); a.H0=arms._ax(kg.ROD*(a.sx,1,1),a.f0)
    return ARMS[s]
def sword(P,s,wrist,d,pole=(.6,.8,-.2),roll=0):
    """x outward for both sides. The edge lies in the plane of forearm and blade; roll turns it round the blade"""
    a=arm(P,s); sx=a.sx; C=arms.A3(P.world('Chest')[0]); F=a.fan(np.array(P.world('UpperArm_'+s)[1]),C,np.array((wrist[0]*sx,wrist[1],wrist[2])),np.array((d[0]*sx,d[1],d[2]),float),pole,roll,True); arms.put(P,a,F)
def torso(P,hip,pitch,yaw,roll=(0,0,0),look=(0,0),tilt=0,neck=.5):
    """hip offset, then (hips, spine, chest) pitch and yaw; the head keeps its own direction in the world"""
    P.loc('Hips',*hip); [P.rot(b,pitch[i],roll[i],yaw[i]) for i,b in enumerate(('Hips','Spine','Chest'))]
    w=sum(yaw); lean=sum(pitch); P.rot('Neck',-lean*neck*.55,0,(look[1]-w)*.45); P.aim('Head',(look[0],tilt,look[1]))
def lean(P,b='Chest'): v=P.world(b)[0]@Vector((0,0,1)); return degrees(atan2(-v.y,v.z)) if v.z>-.2 else 90
def leg(P,s): v=P.world('Thigh_'+s)[0]@(Vector(KNEE)-Vector(HIP)); return degrees(atan2(v.y,-v.z))
def drape(P,fly=8,wave=2.,ph=0.,side=0.,lift=0.,skirt=None):
    """everything that hangs. Angles in the world: 0 straight down, positive trails behind; the cape never passes through the back or a leg"""
    ln=lean(P); hp=lean(P,'Hips'); tl,tr=leg(P,'L'),leg(P,'R'); back=max(tl,tr); yaw=degrees(atan2(*(lambda v:(v.x,-v.y))(P.world('Chest')[0]@Vector((0,-1,0)))))
    for i,c in enumerate('ABC'):
        w=[wave*(.5+.45*j)*sin(ph-.95*j-.8*i) for j in range(4)]; a=[max(fly*.55,ln-4)+w[0],max(fly*.9,ln*.75,(ln+hp)*.4)+w[1],max(fly*1.1,hp*.6,back*.70)+w[2],max(fly*1.15,back*.85)+w[3]]
        for j in range(4): P.aim(f'Cape{c}{j+1}',(min(a[j]+lift*(1-.12*j),165),side*(.4+.3*j)+wave*.35*cos(ph*.5-.7*j-i),yaw*(.9-.25*j)))
    f=fly*.75 if skirt is None else skirt
    for c,t,o in(('A',tl,1),('B',back,0),('C',tr,-1)):
        for j in range(3): P.aim(f'Skirt{c}{j+1}',(max(f*(.6+.3*j),t*(.85 if c=='B' else .75),min(t,0)*(.55 if c!='B' else 0))+wave*.8*(.4+.4*j)*sin(ph-.9*j+o+.6),-o*(3+2*j),0))
    for s,t in(('L',tl),('R',tr)): P.rot('Tasset_'+s,(.80*(t-(-hp)*0+hp) if t+hp<0 else .20*(t+hp)),0,0)
    P.rot('TassetF',min(0,.80*(min(tl,tr)+hp)))
def clear(P,gap=.115):
    """the cape makes way for the arms: each strip swings back as far as the forearm in front of it needs"""
    A=[]
    for s in 'LR':
        e,w=[Vector(P.world(b+s)[1]) for b in('Forearm_','Hand_')]; A+=[e.lerp(w,k/5) for k in range(-1,6)]
    for c in 'ABC':
        H=[Vector(P.world(f'Cape{c}{j+1}')[1]) for j in range(4)]; D,h=P.world(f'Cape{c}4'); r4=P.b[f'Cape{c}4']; H.append(Vector(h)+D@(Vector(r4.tail_local)-Vector(r4.head_local))); top=H[0]; need=0.
        R=[(q-top).length for q in H]
        for p in A:
            v=p-top; r=hypot(v.y,v.z)
            if r<.05 or r>R[4]: continue
            i=next(j for j in range(4) if r<=R[j+1]); k=(r-R[i])/max(R[i+1]-R[i],1e-4); q=H[i].lerp(H[i+1],k); w=1-min(1,max(0,(abs(p.x-q.x)-.16)/.16))
            if v.z>.05: continue
            need=max(need,w*(atan2(v.y,-v.z)+asin(min(1,gap/r))-atan2(q.y-top.y,-(q.z-top.z))))
        if need>0: n=f'Cape{c}1'; U=P.world(P.b[n].parent.name)[0]; P.q[n]=U.transposed()@Matrix.Rotation(min(need,1.6),3,'X')@P.world(n)[0]
def core(P,v): P.scale('Core',v)
def blades(P,s): [P.scale('Blade_'+b,(1.05 if s>1 else max(s,.10),s,1.05 if s>1 else max(s,.10))) for b in'LR']
def seq(f,*k): return float(arms.hermite(f,[q[0] for q in k],[[q[1]] for q in k],[i for i,q in enumerate(k) if len(q)>2])[0])      # a third value = dead stop
def free(clip,P,f):
    """a key (frame, hold) stands for the arm exactly as that hold has it: there the clips meet"""
    arm(P,'L'); arm(P,'R')
    if clip.t is None:
        for s,K in clip.keys.items():
            for i,k in enumerate(K):
                if isinstance(k[1],dict): G=arms.ghost(P); clip.body(G,k[0]); W,d,p,r=hang(G,s,k[1]); rz=G.d['Root'].z if 'Root' in G.d else 0; K[i]=(k[0],(W[0],W[1],W[2]-rz),d,dict(pole=p,roll=r,stop=1))
    clip.pose(P,f,ARMS)
hump=lambda f,a,b:sin(pi*min(1,max(0,(f-a)/(b-a))))
# ---------------------------------------------------------------- the stances
def hang(P,s,h):
    """an arm that hangs from its own shoulder. h: out (degrees the elbow stands off the body), back (degrees the upper arm leans behind), bend (elbow),
    fan (degrees the forearm turns outwards), d (blade, x outward), roll. -> wrist, blade, elbow side, all with x outward"""
    a=arm(P,s); S=np.array(P.world('UpperArm_'+s)[1])*(a.sx,1,1); o,b,n,k=[radians(h[q]) for q in('out','back','bend','fan')]
    up=np.array((sin(o),cos(o)*sin(b),-cos(o)*cos(b))); fw=np.array((sin(k),-cos(k)*sin(n-b),-cos(k)*cos(n-b))); W=S+up*a.l1+fw*a.l2; E=S+up*a.l1; u=arms._n(W-S); return W,np.array(h['d'],float),arms._n(E-S-u*((E-S)@u)),h.get('roll',0)
def hold(P,s,h,**k): W,d,p,r=hang(P,s,{**h,**k}); sword(P,s,W,d,p,r)
def nudge(h,d=(0,0,0),**k): return {**h,'d':add(h['d'],d),**{q:h[q]+v for q,v in k.items()}}
FL,FR=((.17,-.34,0),4),((.24,.27,0),34); HP=(0,-.01,-.085); PI,YA=(4.7,4.15,4.15),(-7.4,-5.5,-7.1)
# on guard in the field: elbows at the ribs, both points at the enemy, the left hand leads
GL=dict(out=12,back=-4,bend=60,fan=2,d=(-.24,-.96,-.10),roll=-25); GR=dict(out=14,back=24,bend=50,fan=3,d=(.14,-.86,-.49),roll=-25)
def feet(P,l=0,r=16): foot(P,'L',FL[0],l,FL[1]); foot(P,'R',FR[0],r,FR[1],(.30,-1,0))
def idle(P,t,f):
    """still as a statue but for the breath; one slow turn of the visor, one tilt of the left wrist"""
    a=2*pi*t; br=sin(2*a); lag=sin(2*a-.8)+sin(.8); sway=sin(a); look=ac.curve(t,[(0,0),(.18,-22),(.36,-23),(.46,4),(.62,26),(.78,27),(.92,2),(1,0)]); tw=ac.curve(t,[(0,0),(.40,0),(.47,1),(.56,1),(.66,0),(1,0)])
    torso(P,add(HP,(.018*sway,.006*(cos(a)-1),.008*br)),(PI[0]-.4*br,PI[1]-.7*br,PI[2]-1.3*br),(YA[0]+sway,YA[1]+look*.04,YA[2]+look*.10),(1.1*sway,-.6*sway,-.5*sway),(6+.6*lag,look)); feet(P)
    sym(P,'Shoulder',0,-1.2*br); sym(P,'Pauldron',0,-1.0*lag); P.rot('PauldronLow_R',0,1.2*lag)
    hold(P,'L',nudge(GL,(.02*lag,0,.012*lag+.10*tw),bend=1.5*lag+2*tw)); hold(P,'R',nudge(GR,(0,0,.012*lag),bend=1.2*lag)); drape(P,9+1.5*lag,2.6,2*a,1.5*sway); core(P,1+.10*br)
# at ease: the arms hang, the points rest low before him
KL=dict(out=12,back=3,bend=24,fan=5,d=(.04,-.70,-.69),roll=-25); KR=dict(out=13,back=12,bend=24,fan=6,d=(.20,-.67,-.70),roll=-25)
def stand(P,br=0.,lag=0.,sway=0.,look=0.,nod=0.,crouch=0.,open_=0.,yaw=0.):
    """at ease and dangerous: the weight on the right leg, that hip high, the shoulders the other way; chin down. crouch gathers, open_ throws the chest out"""
    e=1-min(1,max(0,crouch))
    torso(P,(-.028*e+.010*sway,-.005+.02*crouch,-.030+.0035*br-.080*crouch-.012*open_),(1+5*crouch-1*open_,2-.5*br+6*crouch-3*open_,-1.5*br+6*crouch-5*open_),(-6+.4*sway+yaw*.4,-1+yaw*.3,2+look*.10+yaw*.3),(3.2*e+.7*sway,-2.2*e-.4*sway,-2.6*e-.4*sway),(7+.5*lag+nod,3+look),1.5*e)
    foot(P,'L',(.165,-.215,0),0,14,(.20,-1,0)); foot(P,'R',(.165,.075,0),0,30,(.32,-1,0)); sym(P,'Shoulder',0,-1.6*br+3*crouch-6*open_); sym(P,'Pauldron',0,-1.0*lag+3*crouch-6*open_); P.rot('PauldronLow_R',0,1.2*lag)
def stalk(P,t,f):
    """title screen and hangar: a statue that is alive. Planted feet, slow breath, the visor turns a little and rests; cape in a slow wind"""
    a=2*pi*t; br=sin(2*a); lag=sin(2*a-.9)+sin(.9); sway=sin(a); look=ac.curve(t,[(0,0),(.10,0),(.26,-5),(.44,-5),(.60,4),(.80,4),(.96,0),(1,0)])
    stand(P,br,lag,sway,look); hold(P,'L',nudge(KL,(.004*lag,0,.006*lag),bend=.6*lag)); hold(P,'R',nudge(KR,(.004*lag,0,.006*lag),bend=.5*lag)); wind(P,2*a); core(P,1+.16*br)
def wind(P,ph,fly=0.,side=0.): drape(P,13+2*(sin(ph-.6)+sin(.6))+fly,4.5,ph,4+1.2*sin(ph*.5)+side)
def show_body(P,f): stand(P,0,0,0,0,seq(f,(0,0),(22,5),(30,7),(35,-3),(42,-1),(60,0)),seq(f,(0,0),(20,.75),(30,1,1),(34.5,-.05),(39,.18),(60,0)),seq(f,(0,0),(30,0,1),(34,1),(43,.75),(60,0)),seq(f,(0,0),(22,8),(30,9,1),(35,2),(60,0)))
SHOW=arms.Free('Show',show_body,TRUNK,
 R=[(0,KR),(10,(.37,-.30,1.12),(.12,-.86,-.36)),(17,(.23,-.52,1.31),(-.22,-.80,.42)),(23,(.19,-.50,1.40),(-.50,-.36,.78),dict(stop=1)),(30,(.17,-.47,1.39),(-.54,-.30,.78),dict(stop=1)),(32.2,(.32,-.50,1.33),(.30,-.90,.16)),(34,(.50,-.24,1.13),(.52,-.66,-.50),dict(stop=1)),(43,(.47,-.19,1.10),(.47,-.64,-.56),dict(stop=1)),(60,KR)],
 L=[(0,KL),(10,(.37,-.34,1.12),(.10,-.88,-.34)),(17,(.23,-.64,1.31),(-.22,-.82,.42)),(23,(.19,-.60,1.38),(-.50,-.36,.78),dict(stop=1)),(30,(.17,-.57,1.37),(-.54,-.30,.78),dict(stop=1)),(32.2,(.32,-.58,1.33),(.30,-.92,.16)),(34,(.50,-.30,1.13),(.46,-.72,-.50),dict(stop=1)),(43,(.47,-.25,1.10),(.40,-.70,-.56),dict(stop=1)),(60,KL)])
def show(P,t,f):
    """picked in the menu: both blades rise and cross before the visor, he gathers (23-30), tears them apart and stops dead on 34"""
    free(SHOW,P,f); wind(P,0,seq(f,(0,0),(30,-4),(36,26),(44,12),(60,0))); core(P,1+seq(f,(0,0),(30,.5),(34,1.0),(60,0))); blades(P,1+.05*hump(f,28,46))
V_RUN=4.1; N_RUN=24; T_RUN=N_RUN/30; DUTY=.34
MV=dict(out=20,back=43,bend=18,fan=10,d=(.48,.80,-.36),roll=0)      # the trunk leans: arms along it trail behind the hips, points back and low
def move(P,t,f):
    """a charge in full plate: long low strides, swords carried back, cape flat in the wind"""
    a=2*pi*t; s=DUTY; v=V_RUN*T_RUN; y0=-.540; mid=s/2+.015; c2=cos(2*(a-2*pi*mid)); lat=cos(a-2*pi*mid); pump=cos(a+.25)
    torso(P,(.028*lat,-.03,-.150-.045*c2),(17+2.5*sin(2*a-.6),9+1.5*sin(2*a-1.2),6+2*sin(2*a-1.7)),(-13*pump,9*pump,15*cos(a+.05)),(-4*lat,2.6*lat,3*lat),(5+2.5*sin(2*a-1.5),3*pump),-1.5*lat,.8)
    for sd,o in(('L',0),('R',.5)):
        p=(t+o)%1
        if p<=s: u=p/s; y,z,pt=y0+v*p,.014,-9+9*min(1,u*3)+58*max(0,(u-.42)/.58)**1.5
        else:
            y,z,pt=ac.spline(p,[(s,(y0+v*s,.014,58.)),(.44,(.78,.26,96.)),(.57,(.46,.42,94.)),(.72,(-.16,.36,40.)),(.86,(-.66,.20,-8.)),(.95,(-.66,.07,-14.)),(1,(y0,0.014,-9.))],tan={0:(v,1.5,300),6:(v*.7,-1.1,60)}); z=max(z,0)
        foot(P,sd,(.115+.02*min(1,z*3),y,z),pt,3,(.06,-1,.12),toe=(-14*sin(pi*min(1,max(0,(p-s)/(1-s)))) if p>s else 0))
    for sd,o in(('L',pi),('R',0)): q=cos(a+o+.05); hold(P,sd,MV,back=MV['back']+10*q,bend=MV['bend']-7*q,d=(MV['d'][0],MV['d'][1],MV['d'][2]-.10*q))
    sym(P,'Shoulder',2,-1,0); P.rot('Pauldron_L',5*cos(a+pi-.5),-3+3*sin(2*a+.3),0); P.rot('Pauldron_R',5*cos(a-.5),3-3*sin(2*a+.3),0); P.rot('PauldronLow_R',4*cos(a-.9),3*sin(2*a),0)
    drape(P,68+4*sin(2*a-.4),7,2*a,5*sin(a-.4),skirt=44); core(P,1.12)
def attack_body(P,f):
    p=seq(f,(0,13),(1.8,9),(4,27),(6,24),(8,18),(10,29),(12,25),(20,13)); y=seq(f,(0,-20),(1.8,-50),(4,24),(5.8,42),(7.4,40),(10,-26),(12,-42),(20,-20))
    d=seq(f,(0,0),(1.8,.05),(4,-.24),(7,-.25),(10,-.33),(13,-.25),(20,0)); h=seq(f,(0,0),(1.8,-.025),(4,-.10),(7,-.075),(10,-.12),(14,-.05),(20,0)); r=seq(f,(0,0),(1.8,-3),(4,4),(7,3),(10,-4),(13,-2),(20,0))
    torso(P,add(HP,(0,d,h)),(p*.36,p*.32,p*.32),(y*.34,y*.30,y*.36),(0,r,r),(6+(p-13)*.15,y*.16),y*.04)
    k=ac.curve(f,[(0,0),(1.0,0),(4,1,'out'),(12.5,1),(18.5,0)]); up=hump(f,1,4)+.8*hump(f,12.5,18.5); foot(P,'L',(.17,-.34-.27*k,.07*up),-6*hump(f,2,4.6),4); foot(P,'R',(.24,.27-.01*k,0),16+26*k,34,(.28,-1,0))
    sym(P,'Pauldron',0,-2-4*hump(f,0,16)); P.rot('Shoulder_R',0,-DROP['Shoulder'],seq(f,(0,0),(1.8,10),(4.5,-14),(8,-10),(13,4),(20,0))); P.rot('Shoulder_L',0,DROP['Shoulder'],seq(f,(0,0),(4,-4),(7,-10),(10.4,14),(13,8),(20,0)))
ATT=arms.Free('Attack',attack_body,TRUNK,
 R=[(0,GR),(1.9,(.50,.16,1.18),(.86,-.22,-.28)),(3.1,(.52,-.40,1.24),(.74,-.66,-.05)),(4,(.18,-.82,1.28),(-.10,-.99,.02)),(5.2,(-.08,-.84,1.32),(-.80,-.58,.10)),(7,(-.14,-.78,1.33),(-.92,-.34,.16)),(9.2,(.12,-.70,1.20),(-.42,-.88,-.15)),(11.5,(.38,-.34,1.08),(.30,-.80,-.50)),(14,(.40,-.10,1.03),(.24,-.82,-.52)),(20,GR)],
 L=[(0,GL),(3,(.40,-.26,1.12),(.14,-.90,-.24)),(5.4,(.52,.0,1.30),(.62,-.40,.50)),(7.4,(.55,-.16,1.52),(.42,-.10,.88)),(8.9,(.52,-.64,1.54),(.28,-.66,.66)),(9.5,(.32,-.90,1.47),(.08,-.92,.30)),(10,(.18,-.99,1.35),(-.14,-.98,-.08)),(11.3,(-.02,-.92,1.11),(-.70,-.66,-.30)),(13,(-.04,-.68,1.06),(-.62,-.68,-.40)),(16,(.24,-.52,1.08),(-.18,-.90,-.36)),(20,GL)])
def attack(P,t,f):
    """right sword cuts level from its own side (frame 4), the hips turn back and the left falls across (frame 10), then on guard. The hips lead, the blades follow"""
    free(ATT,P,f); yw=lambda f:seq(f,(0,-20),(1.8,-50),(4,24),(5.8,42),(7.4,40),(10,-26),(12,-42),(20,-20)); dy=yw(f)-yw(max(0,f-2.2)); drape(P,12+min(30,abs(dy)*.45),3,f*.5,max(-26,min(26,-dy*.4))); blades(P,1+.08*hump(f,0,14)); core(P,1+.4*sin(pi*t))
def attack2_body(P,f):
    p=seq(f,(0,13),(2,3),(4,34),(6,36),(9,10),(11.5,6),(20,13)); y=seq(f,(0,-20),(2,-12),(4,0),(9,0),(20,-20)); d=seq(f,(0,0),(2,.05),(4,-.34),(6.5,-.38),(9,-.36),(13,-.25),(20,0)); h=seq(f,(0,0),(2,-.03),(3,.01),(4.4,-.16),(6.5,-.18),(9,-.05),(13,-.03),(20,0))
    torso(P,add(HP,(0,d,h)),(p*.36,p*.32,p*.32),(y*.4,y*.25,y*.35),(0,0,0),(5+(p-13)*.2,0)); k=ac.curve(f,[(0,0),(1,0),(4,1,'out'),(12.5,1),(18.5,0)]); u=hump(f,1,4)+.6*hump(f,12.5,18.5)
    foot(P,'L',(.17,-.34-.30*k,.12*u),-6*hump(f,2,4.6),6,(.16,-1,0)); foot(P,'R',(.24,.27-.03*k,.03*hump(f,1.4,4)),16+30*k,30,(.28,-1,0)); sym(P,'Pauldron',0,-2-5*hump(f,0,16)); sym(P,'Shoulder',0,0,seq(f,(0,0),(2,-9),(4.4,13),(6.5,14),(9,-9),(13,-4),(20,0)))
def shear(G,e): return [(0,G),(2,(.56,-.16,1.22),(.84,-.30,-.05)),(3.1,(.50,-.54,1.28+e),(.60,-.80,.02)),(4,(.24,-.90,1.25+e),(-.20,-.97,.0)),(5.2,(.10,-1.00,1.23+e),(-.74,-.66,-.04)),(6.8,(.10,-1.00,1.22+e),(-.80,-.59,-.06),dict(stop=1)),(8.1,(.32,-.90,1.28+e*.6),(.20,-.97,.04)),(9,(.55,-.50,1.32),(.78,-.62,.08)),(10.8,(.58,-.16,1.28),(.86,-.36,.0)),(14.5,(.42,-.16,1.12),(.36,-.84,-.34)),(20,G)]
SHEAR=arms.Free('Attack2',attack2_body,TRUNK,R=shear(GR,.19),L=shear(GL,.045))
def attack2(P,t,f):
    """a long step, both blades close like shears (frame 4), lie crossed for a breath and tear open (frame 9)"""
    free(SHEAR,P,f); drape(P,14+seq(f,(0,0),(2.4,4),(4.6,34),(7.5,14),(10,30),(15,10),(20,0)),3,f*.5); blades(P,1+.10*hump(f,0,15)); core(P,1+.6*sin(pi*t))
def hit(P,t,f):
    """struck: the chest gives, the guard stays; two frames in, a slow recovery"""
    k=seq(f,(0,0),(2,1,1),(5,.40),(10,0)); j=seq(f,(0,0),(3,1,1),(6,.36),(10,0)); p,y=13-17*k,-20+17*k
    torso(P,add(HP,(-.015*k,.07*k,-.035*j)),(p*.40,p*.30,p*.30),(y*.45,y*.23,y*.32),(0,-3*k,-4*k),(6-9*j,8*j),-6*j); feet(P,-4*k,16-6*k)
    hold(P,'L',nudge(GL,(.14*k,0,.16*j),out=9*k,back=5*k,bend=9*j)); hold(P,'R',nudge(GR,(.12*k,0,.15*j),out=17*k,back=-5*k,bend=8*j)); drape(P,9-4*k+11*j,2.6,f*.5,6*j); sym(P,'Shoulder',0,5*k); sym(P,'Pauldron',0,-5*j); core(P,1+.5*k)
def cast_body(P,f):
    g=seq(f,(0,0),(5.5,1),(6.6,1),(9,0),(28,0)); o=seq(f,(0,0),(6.6,0),(9,1),(18,.92),(28,0)); p=13+13*g-13*o; y=-20*(1-seq(f,(0,0),(6,1),(18,1),(28,0)))
    torso(P,add(HP,(0,.03*g-.03*o,-.07*g+.005*o)),(p*.36,p*.32,p*.32),(y*.4,y*.25,y*.35),(0,0,0),(6+9*g-9*o,0)); feet(P,-5*g,16-6*g+5*o); sym(P,'Shoulder',0,3*g-5*o); sym(P,'Pauldron',0,4*g-9*o)
def ward(G,z): return [(0,G),(2.6,(.38,-.44-z,1.19),(.0,-.92,-.05)),(5.4,(.19,-.52-z,1.38),(-.46,-.38,.78),dict(stop=1)),(6.6,(.17,-.50-z,1.37),(-.50,-.34,.78),dict(stop=1)),(7.9,(.36,-.56-z*.5,1.33),(.32,-.86,.30)),(9.2,(.54,-.30,1.24),(.70,-.66,-.10),dict(stop=1)),(18,(.52,-.26,1.20),(.66,-.66,-.20),dict(stop=1)),(28,G)]
CAST=arms.Free('Cast',cast_body,TRUNK,R=ward(GR,.0),L=ward(GL,.085))
def cast(P,t,f):
    """blades crossed before the visor, thrown open on frame 9 of 28"""
    free(CAST,P,f); o=seq(f,(0,0),(6.6,0),(9,1),(18,.92),(28,0)); drape(P,10+seq(f,(0,0),(7,0),(11,40),(18,28),(28,0)),3+3*o,f*.5); core(P,1+1.0*o-.3*hump(f,0,8)); blades(P,1+.10*o)
def death_body(P,f):
    G=-.765
    hz=seq(f,(0,-.085),(7,-.06),(18,-.425),(20.5,-.40),(24,-.415,1),(30,-.42),(39,G+.01),(41.5,G+.045,1),(45,G,1),(58,G))+.055*hump(f,30,38.5); hy=seq(f,(0,0),(8,.15),(18,-.02),(24,-.05),(30,-.07),(39,-.42),(44,-.44,1),(58,-.44)); pit=seq(f,(0,13),(7,-10),(18,24),(23,17),(30,31),(39,91),(41.5,86,1),(45,90,1),(58,90))
    P.loc('Hips',seq(f,(0,0),(24,.03),(39,0)),hy,hz); w=seq(f,(0,.36),(18,.34),(30,.38),(39,.92),(45,.94,1),(58,.94)); P.rot('Hips',pit*w,seq(f,(0,0),(24,4),(32,-2),(39,-4,1),(58,-4)),seq(f,(0,-9),(8,5),(24,-5),(39,2),(58,3))); q=pit*(1-w)*.5; P.rot('Spine',q,0,seq(f,(0,-5),(8,5),(58,0))); P.rot('Chest',q,seq(f,(0,0),(24,4),(39,0)),seq(f,(0,-6),(8,8),(24,-7),(58,3)))
    P.rot('Neck',seq(f,(0,-3),(8,-8),(18,12),(24,6),(30,18),(39,-20),(45,-12,1),(58,-10)),0,seq(f,(0,6),(30,0),(41,10),(58,12))); P.rot('Head',seq(f,(0,-6),(8,-12),(18,14),(24,8),(30,24),(39,-24),(45,-14,1),(58,-14)),0,seq(f,(0,10),(30,0),(41,20),(58,26)))
    k=ac.curve(f,[(9,0),(18,1)]); g=ac.curve(f,[(30,0),(39,1)]); s1=ac.curve(f,[(1,0),(6.5,1)]); s2=ac.curve(f,[(5.5,0),(10.5,1)])
    foot(P,'L',(.17-.02*s1,-.34+.52*s1+.32*g,.07*hump(f,1,6.5)+.05*k+.03*g),10*hump(f,1,6.5)+72*k+10*g,4+2*k,(.14+.5*g,-1,-.3*k+.25*g)); foot(P,'R',(.24-.06*s2,.27+.10*s2+.26*g,.05*hump(f,5.5,10.5)+.05*k+.03*g),16+58*k+8*g,34-24*k,(.16+.4*g,-1,-.3*k+.25*g)); sym(P,'Shoulder',0,seq(f,(0,0),(8,-3),(18,5),(30,9),(39,0),(58,0)))
FALL=arms.Free('Death',death_body,dict(c=(0,0,.45),r=(.25,.20)),
 R=[(0,GR),(7,(.44,.0,1.16),(.40,-.76,-.36)),(13,(.38,-.34,1.02),(.24,-.80,-.55)),(18,(.28,-.44,.80),(.14,-.80,-.58),dict(stop=1)),(24,(.28,-.45,.78),(.14,-.81,-.57),dict(stop=1)),(30,(.28,-.50,.74),(.14,-.84,-.52)),(35,(.34,-.98,.48),(.24,-.95,-.14)),(39,(.36,-1.42,.17),(.34,-.94,-.03)),(41.5,(.37,-1.45,.15),(.36,-.93,.0),dict(stop=1)),(58,(.37,-1.45,.15),(.36,-.93,.0),dict(stop=1))],
 L=[(0,GL),(7,(.46,-.10,1.18),(.40,-.84,-.20)),(13,(.42,-.22,.96),(.34,-.82,-.42)),(18,(.42,-.20,.74),(.36,-.86,-.34)),(20.5,(.42,-.22,.72),(.36,-.86,-.34),dict(stop=1)),(30,(.42,-.26,.64),(.36,-.86,-.33)),(35,(.54,-.56,.38),(.60,-.78,-.16)),(39,(.58,-.72,.30),(.80,-.58,-.08)),(41.5,(.58,-.73,.26),(.80,-.58,-.11),dict(stop=1)),(58,(.58,-.73,.26),(.80,-.58,-.11),dict(stop=1))])
def death(P,t,f):
    """run through: two steps back, drops to its knees and holds itself up on the right sword, then goes down on its face; the lights go out"""
    C=lambda *k:ac.curve(f,list(k)); g=C((30,0),(39,1,'in')); free(FALL,P,f)
    core(P,C((0,1),(8,1.6),(18,.9),(23,1.1),(30,.9),(41,.4),(56,.05))); sym(P,'Pauldron',0,seq(f,(0,-2),(8,-7),(18,6),(22,-2),(39,6),(43,-4),(58,-2)))
    drape(P,C((0,9),(8,-2),(18,34),(24,10),(30,12),(39,60),(46,84),(58,84)),2*(1-g),f*.5)
    if g>0:
        for c in 'ABC':
            for j in range(4): P.aim(f'Cape{c}{j+1}',(C((30,12+6*j),(37,112-12*j),(45,76+3*j,'out'),(58,76+3*j)),0,{'A':-8,'B':0,'C':8}[c]*g))
            for j in range(3): P.aim(f'Skirt{c}{j+1}',(C((30,14),(38,110),(45,80),(58,80)),0,0))
def spawn_body(P,f):
    if f<9: P.loc('Root',0,0,ac.curve(f,[(0,4.2),(9,0,'in')]))
    c=seq(f,(0,.32),(6,.24),(9,.72),(10.6,1,1),(13,.93),(18,.96),(31,.02),(38,0)); p=13+seq(f,(0,6),(6,2),(10.4,24,1),(18,21),(29,-6),(38,0)); y=-20*ac.curve(f,[(20,0),(38,1)]); fl=1-ac.curve(f,[(6.5,0),(9,1)])
    torso(P,add(HP,(0,.06*c,-.40*c)),(p*.36,p*.32,p*.32),(y*.45,y*.23,y*.32),(0,0,0),(4+16*c-9*seq(f,(0,0),(20,0),(28,1),(38,0)),0)); u=ac.curve(f,[(0,1),(22,1),(28,0)]); v=ac.curve(f,[(0,1),(26,1),(33,0)])
    foot(P,'L',(.17+.05*u,-.34-.06*u,.10*fl+.045*hump(f,22,28)),20*fl+8*hump(f,22,28),4+8*u,(.20,-1,0)); foot(P,'R',(.24-.04*v,.27+.13*v,.16*fl+.05*hump(f,26,33)),16+44*c*v+10*fl,34-22*v,(.22,-1,-.1)); sym(P,'Shoulder',0,seq(f,(0,-8),(8,-5),(11,8),(18,4),(27,-3),(38,0))); sym(P,'Pauldron',0,seq(f,(0,-10),(9,-8),(11.5,7),(18,2),(27,-6),(38,0)))
LAND=arms.Free('Spawn',spawn_body,TRUNK,
 R=[(0,(.36,-.44,1.50),(.06,-.50,-.86)),(6.5,(.36,-.44,1.56),(.05,-.48,-.87),dict(stop=1)),(9,(.36,-.46,1.04),(.04,-.52,-.85)),(10.4,(.36,-.44,.90),(.04,-.55,-.83),dict(stop=1)),(19,(.36,-.44,.91),(.04,-.55,-.83),dict(stop=1)),(24,(.41,-.44,1.13),(.08,-.72,-.68)),(29,(.44,-.28,1.09),(.14,-.84,-.50)),(38,GR)],
 L=[(0,(.62,.12,1.56),(.70,.60,.20)),(6.5,(.64,.10,1.62),(.70,.60,.25),dict(stop=1)),(10.6,(.60,.08,1.00),(.74,.60,-.12),dict(stop=1)),(18,(.60,.08,.98),(.74,.60,-.14),dict(stop=1)),(27,(.46,-.12,1.13),(.40,-.80,-.30)),(38,GL)])
def spawn(P,t,f):
    """falls out of the sky behind the point of its sword, lands on frame 9 on one knee and drives it into the ground, rises on guard"""
    C=lambda *k:ac.curve(f,list(k)); free(LAND,P,f)
    drape(P,C((0,140),(8,150),(11,88,'out'),(16,34),(22,30),(30,14),(38,9)),3*C((0,1),(20,.5),(38,.6)),f*.7,0,skirt=C((0,95),(8,100),(12,50,'out'),(20,26),(38,7)))
    blades(P,C((0,.05),(3,.05),(8,1.10,'out'),(12,1))); core(P,C((0,.4),(9,2.0,'out'),(20,1.1),(27,1.7),(38,1)))
CLIPS=[('Idle',150,idle,True),('Stalk',180,stalk,True),('Show',60,show,False),('Move',N_RUN,move,True),('Attack',20,attack,False),('Attack2',20,attack2,False),('Hit',10,hit,False),('Cast',28,cast,False),('Death',58,death,False),('Spawn',38,spawn,False)]
def animate(o,only=None):
    r=ac.rig(o,{**BONES,**hg.cloth_bones()},'Hunter')
    for n,fr,fn,lp in CLIPS:
        if not only or n in only: ac.action(r,n,fr,fn if n=='Death' else (lambda P,t,f,fn=fn:(fn(P,t,f),clear(P))),lp)
    return r
def look(path,r,n,fr,target,dist,az,el,w=360,h=380,cols=6):
    ac.stage(); bpy.context.scene.view_settings.exposure=1.1; bpy.data.objects['AC_fill'].data.energy=1.2; ac.tiles(path,[(target,dist,az,el)]*len(fr),w,h,cols,setup=lambda i:ac.use(r,n,fr[i]))
def pose_portrait(P,t,f):
    torso(P,(0,0,-.05),(2,3,3),(8,5,5),(0,1,1),(2,-6),2); feet(P); hold(P,'L',GL); hold(P,'R',GR); drape(P,14,3,1.)
def portrait(r,o,name,glow):
    """chest up, three quarter, transparent, hard rim and a breath of the suit's own light from below"""
    ac.action(r,'Portrait',1,pose_portrait); ac.use(r,'Portrait',0); ac.stage(); s=bpy.context.scene; s.render.film_transparent=True; bpy.data.objects['AC_stage'].hide_render=True; s.eevee.taa_render_samples=128; s.view_settings.exposure=.55
    L=bpy.data.objects; L['AC_key'].data.energy=2.4; L['AC_key'].rotation_euler=[radians(a) for a in(52,8,-38)]; L['AC_rim'].data.energy=4; L['AC_rim'].rotation_euler=[radians(a) for a in(-64,0,-150+180)]; L['AC_fill'].data.energy=.25; col=ac.hexlin(glow)
    for n,at,e,c in(('p1',(.5,-1.6,.75),16,col),('p2',(-1.7,.9,2.5),60,(.55,.75,1)),('p3',(1.9,.7,2.3),40,(1,.86,.74))):
        l=bpy.data.lights.new(n,'AREA'); l.energy=e; l.color=c; l.size=.8; q=bpy.data.objects.new(n,l); bpy.context.collection.objects.link(q); q.location=at; q.rotation_euler=(Vector((0,-.2,1.75))-q.location).to_track_quat('-Z','Y').to_euler()
    h=r.pose.bones['Head'].head; ac._cam((h.x-.03,h.y+.02,h.z-.045),2.35,-21,-2,22); s.render.image_settings.color_mode='RGBA'; bpy.context.scene.render.image_settings.color_depth='8'; p=f'{OUT}/Portraits/{name}.png'; s.render.resolution_x=s.render.resolution_y=512; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'; s.render.filepath=p; os.makedirs(os.path.dirname(p),exist_ok=True); bpy.ops.render.render(write_still=True)
    s.render.film_transparent=False; bpy.data.objects['AC_stage'].hide_render=False
SHEETS=dict(Idle=(35,14),Stalk=(25,10),Show=(25,10),Move=(90,8),Attack=(35,40),Attack2=(35,30),Hit=(60,14),Cast=(30,14),Death=(60,16),Spawn=(35,14))
def sheets(r,names):
    for n in names:
        N=dict((c[0],c[1]) for c in CLIPS)[n]; fr=dict(Attack=[0,1,2,3,4,5,6,8,9,10,12,15],Attack2=[0,1,2,3,4,5,7,8,9,10,12,15],Hit=[0,1,2,3,4,5,6,7,8,9,10,10],Spawn=[4,8,9,10,12,15,19,22,24,26,30,38],Death=[0,4,8,12,16,18,22,27,32,36,39,58]).get(n) or [round(N*i/12) for i in range(12)]; look(SC+f"a_{n}.png",r,n,fr,(0,-.15,1.1),5.0,*SHEETS[n])
def run(sk,steps):
    """steps: letters of a(nimate, checked) e(xport) p(ortrait), then clip names for contact sheets. All suits share the one HD body
    (Hunter_mesh.blend, made by ArtSource/zealot-hd); a suit only brings its own BaseColor and Emission, so only the base is exported"""
    import knight_skins as hs; st=None if sk=='base' else hs.SKINS[sk]; name='Hunter' if sk=='base' else 'Hunter_'+sk; what=steps[0]
    ac.load("art-units",'Hunter_mesh'); o=bpy.data.objects['Hunter']; kg.mesh(o); [bpy.data.materials.remove(m) for m in list(bpy.data.materials)]; ac.finish(o,name,OUT+'/Tex')
    r=animate(o,None if 'a' in what or 'e' in what else ['Hit'])
    if 'a' in what: ac.ground_check(r,o,-.03,2)
    if 'e' in what and sk=='base': ac.save("art-units",name); ac.export_fbx(name,r,o,OUT)
    if sk=='base': sheets(r,steps[1:])
    if 'p' in what: portrait(r,o,name,(st or hg.BASE)['glow'][0])
    if 'e' in what and sk=='base': ac.verify(name,OUT)
if __name__=='__main__':
    A=sys.argv[sys.argv.index('--')+1:]
    for sk in A[0].split(','): run(sk,A[1:])
