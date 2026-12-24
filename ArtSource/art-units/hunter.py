"""The Zealot. blender -b -P hunter.py -- <base|Skin[,Skin..]> <steps> [clips]   (see run)"""
import sys,os; sys.path[:0]=[(__import__('os').path.abspath(__file__).replace(chr(92),'/').split('/ArtSource/')[0]+"/ArtSource/art-common"),(__import__('os').path.abspath(__file__).replace(chr(92),'/').split('/ArtSource/')[0]+"/ArtSource/art-units")]; import ac, bpy, grim
from math import *
from mathutils import Vector, Matrix
import hunter_geo as hg
from hunter_geo import HIP,KNEE,ANK,BALL,SHO,ELB,WRI,HANDT,HEAD,BX,BROLL
OUT=os.environ.get('NF_ART',(__import__('tempfile').gettempdir().replace(chr(92),'/')+"/nightfall/nfart/Assets/Hunt/Art/Resources")); SC=(__import__('tempfile').gettempdir().replace(chr(92),'/')+"/nightfall/scratchpad/zealot/")
W0,E0,HT=Vector(WRI),Vector(ELB),Vector(HANDT)
with_out=Vector((1,0,0)); FD=(W0-E0).normalized(); FX=(with_out-FD*FD.dot(with_out)).normalized(); BB=E0+FD*.36+FX*BX; BT=BB+FD*.9
BONES={ 'Root':((0,0,0),(0,0,.2),None),'Hips':((0,.02,1.13),(0,.02,1.24),'Root'),'Spine':((0,.02,1.20),(0,.01,1.38),'Hips'),'Chest':((0,.01,1.38),(0,.03,1.78),'Spine'),
 'Neck':((0,-.05,1.80),(0,-.16,1.86),'Chest'),'Head':((0,-.17,1.87),(0,-.20,2.05),'Neck'),'Core':((0,-.34,1.61),(0,-.44,1.61),'Chest'),'Muzzle':((0,-.65,1.45),(0,-.85,1.45),'Chest',False),
 'TassetF':((0,-.18,1.055),(0,-.19,.86),'Hips'),'TassetF2':((0,-.19,.86),(0,-.20,.62),'TassetF'),'TassetB':((0,.195,1.075),(0,.22,.74),'Hips'),'TassetB2':((0,.22,.74),(0,.24,.42),'TassetB'),'Tasset_L':((.245,.02,1.15),(.32,.02,.88),'Hips'),
 'Shoulder_L':((.18,.02,1.71),SHO,'Chest'),'Pauldron_L':((.36,.02,1.80),(.62,.02,1.80),'Shoulder_L'),'PauldronLow_L':((.48,.03,1.68),(.57,.05,1.47),'UpperArm_L'),
 'UpperArm_L':(SHO,ELB,'Shoulder_L'),'Forearm_L':(ELB,WRI,'UpperArm_L'),'Hand_L':(WRI,tuple(W0.lerp(HT,.55)),'Forearm_L'),'Fingers_L':(tuple(W0.lerp(HT,.6)),tuple(HT),'Hand_L'),
 'Thumb_L':(tuple(W0.lerp(HT,.35)+Vector((-.04,-.03,0))),tuple(W0.lerp(HT,.8)+Vector((-.06,-.05,0))),'Hand_L'),'Blade_L':(tuple(BB),tuple(BT),'Forearm_L'),
 'Thigh_L':(HIP,KNEE,'Hips'),'Shin_L':(KNEE,ANK,'Thigh_L'),'Foot_L':(ANK,BALL,'Shin_L'),'Toe_L':(BALL,(BALL[0],BALL[1]-.22,.03),'Foot_L'),
 'Fin_L':((.115,.34,1.83),(.21,.62,2.20),'Chest'),'Fin2_L':((.215,.30,1.66),(.50,.55,1.92),'Chest') }
FO=Vector(ANK)-Vector(BALL)
def sym(P,b,x=0,y=0,z=0): P.rot(b+'_L',x,y,z); P.rot(b+'_R',x,-y,-z)
def foot(P,s,ball,pitch=0,yaw=0,knee=(.16,-1,0),toe=None):
    """plant the ball of the foot (x outward); pitch > 0 lifts the hock over the toes, < 0 lays the long foot down. Toes stay flat near the ground."""
    sx=1 if s=='L' else -1; q=ac.Euler([radians(pitch),0,radians(yaw*sx)],'XYZ').to_matrix(); a=Vector((ball[0]*sx,ball[1],ball[2]+BALL[2]))+q@Vector((FO.x*sx,FO.y,FO.z))
    P.ik('Thigh_'+s,'Shin_'+s,'Foot_'+s,a,(knee[0]*sx,knee[1],knee[2]),(pitch,0,yaw*sx)); g=max(0,1-ball[2]*2.2); P.rot('Toe_'+s,-pitch*g+(toe or 0))
def arm(P,s,wrist,pole=(.7,.6,-.1)):
    sx=1 if s=='L' else -1; P.ik('UpperArm_'+s,'Forearm_'+s,'Hand_'+s,(wrist[0]*sx,wrist[1],wrist[2]),(pole[0]*sx,pole[1],pole[2]),None,(.55,.83,0) if s=='L' else (-.55,.83,0))
def torso(P,hip,pitch,yaw,roll=(0,0,0),look=(0,0),tilt=0,neck=.5):
    """hip offset, then (hips, spine, chest) pitch and yaw; the head keeps its own direction in the world, like a hunting cat"""
    P.loc('Hips',*hip); [P.rot(b,pitch[i],roll[i],yaw[i]) for i,b in enumerate(('Hips','Spine','Chest'))]
    w=sum(yaw); lean=sum(pitch); P.rot('Neck',-lean*neck*.55,0,(look[1]-w)*.45); P.aim('Head',(look[0],tilt,look[1]))
def cloth(P,f=(0,0),b=(0,0),z=0,side=0,y=0):
    """hanging strips in world angles (first, second bone): front negative = forward, back positive = trailing"""
    P.aim('TassetF',(f[0],y,z)); P.rot('TassetF2',f[1]); P.aim('TassetB',(b[0],y,z)); P.rot('TassetB2',b[1]); sym(P,'Tasset',0,side)
FL,FR=((.31,-.43,0),8),((.42,.30,0),30)            # planted feet of the hunting stance
GL,GR=(.56,-.60,1.22),(.88,-.02,1.18); PL,PR=(.95,.45,-.10),(.70,.75,.25)
HP,PI,YA=(0,.0,-.170),(14,9,8),(-10,-5,-7)         # hips, pitches and yaws of the stance
def add(a,b): return tuple(x+y for x,y in zip(a,b))
def feet(P,l=0,r=6): foot(P,'L',FL[0],l,FL[1]); foot(P,'R',FR[0],r,FR[1],(.30,-1,0))
def idle(P,t,f):
    """weight low, left blade out in front, right blade cocked; slow breath, one slow sweep of the head, one quick check"""
    a=2*pi*t; br=sin(2*a); lag=sin(2*a-.7); sway=sin(a)
    look=ac.curve(t,[(0,-6),(.16,-30),(.34,-32),(.42,4),(.47,10),(.60,30),(.76,31),(.90,0),(1,-6)]); dip=ac.curve(t,[(0,0),(.38,0),(.44,4),(.50,0),(1,0)])
    torso(P,add(HP,(.028*sway,.012*cos(a),.012*br)),(PI[0]-.6*br,PI[1]-1.0*br,PI[2]-1.8*br),(YA[0]+1.5*sway,YA[1]+look*.05,YA[2]+look*.12),(1.6*sway,-.8*sway,-.8*sway),(-4+dip+.8*lag,look),look*.10)
    feet(P); arm(P,'L',add(GL,(.012*sway,.016*lag,.024*lag)),PL); arm(P,'R',add(GR,(.012*lag,-.014*lag,.030*sin(2*a-1.0))),PR)
    sym(P,'Shoulder',0,-1.6*br); sym(P,'Pauldron',0,-3.0*sin(2*a-.35)); sym(P,'Fin',-4+3.5*sin(2*a-1.0),2*lag); sym(P,'Fin2',-4+4*sin(2*a-1.4),3*lag); sym(P,'Fingers',0,-8+7*sin(2*a-1.2)); sym(P,'Thumb',0,4*lag)
    cloth(P,(-7-1.5*lag,-3+2*sin(2*a-1.4)),(7+2.0*lag,3+3*sin(2*a-1.4)),-8,-4-1.5*br,2*sin(a-.6)); core(P,1+.12*br)
def stalk(P,t,f):
    """title screen watch: deeper, heavier, weight rolling from leg to leg"""
    a=2*pi*t; br=sin(2*a); lag=sin(2*a-.7); sway=sin(a); look=sin(a-.5)
    torso(P,(.045*sway,-.02,-.215+.018*br),(17-.8*br,11-1.2*br,9-2.2*br),(-8+2*sway,-3,-4+3*look),(2.4*sway,-1.2*sway,-1.4*sway),(-3+1.2*lag,3+12*look),2.5*look)
    foot(P,'L',(.33,-.44,0),-4,9,(.24,-1,0)); foot(P,'R',(.40,.26,0),4,28,(.36,-1,0))
    arm(P,'L',(.70+.014*lag,-.56,1.06+.028*lag),(.95,.50,.10)); arm(P,'R',(.80,-.30-.016*lag,1.04+.030*sin(2*a-1.0)),(.85,.65,.15))
    sym(P,'Shoulder',0,-3-2*br); sym(P,'Pauldron',0,-4-3.4*sin(2*a-.35)); sym(P,'Fin',2+4*sin(2*a-1),3+2*lag); sym(P,'Fin2',2+4.5*sin(2*a-1.4),5+2*lag); sym(P,'Fingers',0,-14+9*sin(2*a-1.2)); cloth(P,(-9-2*lag,-3+2*lag),(9+2.5*lag,4+3*sin(2*a-1.4)),-6,-7-1.5*br,2.5*sin(a-.6)); core(P,1+.14*lag)
V_RUN=4.1; N_RUN=24; T_RUN=N_RUN/30; DUTY=.34
def move(P,t,f):
    """bounding sprint: contact .34 of the cycle per foot, two flights of .16, blades swept behind"""
    a=2*pi*t; s=DUTY; v=V_RUN*T_RUN; y0=-.56; mid=s/2+.015
    c2=cos(2*(a-2*pi*mid)); lat=cos(a-2*pi*mid)             # c2 = 1 mid stance (lowest), lat = +1 over the left foot
    pump=cos(a-2*pi*.0+.25); tw=pump                          # +1 left leg reaches forward
    torso(P,(.035*lat,-.10,-.150-.060*c2),(27+3.0*sin(2*a-.6),9+2*sin(2*a-1.2),7+3*sin(2*a-1.7)),(-14*tw,10*tw,17*cos(a+.05)),(-4.5*lat,3*lat,3.5*lat),(-1+3*sin(2*a-1.5),4*tw),-2*lat,.8)
    for sd,o in(('L',0),('R',.5)):
        p=(t+o)%1
        if p<=s: u=p/s; y,z,pt=y0+v*p,0,-10+10*min(1,u*3)+62*max(0,(u-.42)/.58)**1.5
        else:
            y,z,pt=ac.spline(p,[(s,(y0+v*s,0.,62.)),(.44,(.86,.32,100.)),(.57,(.50,.50,96.)),(.72,(-.22,.48,38.)),(.86,(-.76,.28,-8.)),(.95,(-.70,.10,-14.)),(1,(y0,0.,-10.))],tan={0:(v,1.7,320),6:(v*.7,-1.3,60)}); z=max(z,0)
        foot(P,sd,(.155+.03*(z>0)*min(1,z*3),y,z),pt,3,(.10,-1,.12),toe=(-16*sin(pi*min(1,max(0,(p-s)/(1-s)))) if p>s else 0))
    for sd,o in(('L',pi),('R',0)):
        q=cos(a+o+.05); arm(P,sd,(.82-.05*max(q,0)+.03*sin(a+o),.14-.34*q,1.18+.10*q*q-.03*q),(.90,.05+.22*q,.45))
    sym(P,'Shoulder',5,-4,0); P.rot('Pauldron_L',6*cos(a+pi-.5),-6+4*sin(2*a+.3),0); P.rot('Pauldron_R',6*cos(a-.5),6-4*sin(2*a+.3),0); sym(P,'Fin',20+7*sin(2*a-1.2),-3); sym(P,'Fin2',18+8*sin(2*a-1.7),4); sym(P,'Fingers',0,-30)
    cloth(P,(14+16*sin(2*a+.2),18+12*sin(2*a-1.0)),(52+9*sin(2*a-.4),16+16*sin(2*a-1.5)),0,-6,7*sin(a-.4)); P.rot('Tasset_L',-22*max(0,-0+pump),-12); P.rot('Tasset_R',-22*max(0,-pump),12); core(P,1.12)
def core(P,v): P.scale('Core',(1+(v-1)*.9,1,1+(v-1)*.22) if v>1 else v)
def seq(f,*k): return ac.spline(f,list(k))
def mixarm(P,s,f,keys): v=ac.spline(f,[(k[0],(*k[1],*k[2])) for k in keys]); arm(P,s,v[:3],v[3:])
def finish(P,f,pitch,yaw,k=1.):
    """parts that hang on the body follow late: `pitch`, `yaw` are functions of the frame"""
    dp=pitch(f)-pitch(max(0,f-1.6)); dy=yaw(f)-yaw(max(0,f-1.6)); dq=pitch(f-.8)-pitch(max(0,f-3)); c=lambda x,m:max(-m,min(m,x))
    sym(P,'Fin',c(-dp*.9*k,26)-4); sym(P,'Fin2',c(-(dp+dq)*.55*k,28)-4); P.rot('Pauldron_L',0,c(-3-dp*.35,14),c(-dy*.15,10)); P.rot('Pauldron_R',0,c(3+dp*.35,14),c(-dy*.15,10)); cloth(P,(-7-c(dp*.8,24),c(-dq*.9,24)),(9+c(dp*.8+abs(dy)*.35,38),c(dq*.9+abs(dy)*.25,30)),-8,-4,c(-dy*.4,24))
def blades(P,s): [P.scale('Blade_'+b,(1.06 if s>1 else max(s,.10),s,1.06 if s>1 else max(s,.10))) for b in'LR']
def attack(P,t,f):
    """right blade tears down across (frame 4), left backhand rips up through it (frame 10), blades drag the body round, settle"""
    pit=lambda f:seq(f,(0,31),(1.8,20),(4,52),(6,50),(8,40),(10,47),(12.5,40),(20,31)); yw=lambda f:seq(f,(0,-22),(1.8,-58),(4,44),(5.6,56),(7.4,50),(10,-46),(12,-62),(15,-44),(20,-22))
    d=seq(f,(0,0),(1.8,.07),(4,-.24),(7,-.22),(10,-.34),(13,-.26),(20,0)); h=seq(f,(0,0),(1.8,.03),(4,-.10),(7,-.05),(10,-.09),(14,-.05),(20,0)); p,y=pit(f),yw(f)
    torso(P,add(HP,(0,d,h)),(p*.42,p*.30,p*.28),(y*.32,y*.30,y*.38),(0,seq(f,(0,0),(1.8,-6),(4,8),(10,-8),(20,0)),seq(f,(0,0),(1.8,-7),(4,9),(10,-9),(20,0))),(-3+(p-31)*.25,y*.22),y*.08)
    k=ac.curve(f,[(0,0),(1.2,0),(4,1,'out'),(13,1),(19,0)]); up=sin(pi*min(1,max(0,(f-1.2)/2.8)))+sin(pi*min(1,max(0,(f-13)/6)))
    foot(P,'L',(.31,-.43-.24*k,.09*max(0,up)),0,6); foot(P,'R',(.42,.30-.02*k,0),6+34*k,30,(.30,-1,0))
    mixarm(P,'R',f,[(0,GR,PR),(1.8,(.92,.26,2.02),(.7,.5,.5)),(3.2,(.62,-.62,1.62),(1,.0,.4)),(4,(.08,-.92,1.20),(1,-.2,.4)),(5.6,(-.46,-.56,.98),(.9,-.5,.35)),(8.5,(-.30,-.36,1.06),(.9,-.2,.1)),(12.5,(.62,-.02,1.10),(.8,.6,.2)),(20,GR,PR)])
    mixarm(P,'L',f,[(0,GL,PL),(2.4,(.82,-.10,1.22),(.8,.6,.1)),(5.5,(.62,.02,1.20),(.7,.8,.2)),(7.6,(.32,-.42,1.08),(.9,.3,.2)),(9.2,(.50,-.92,1.22),(1,.1,-.1)),(10,(.86,-.76,1.52),(.8,.4,-.3)),(12,(1.05,-.05,1.78),(.6,.7,-.3)),(15,(.90,-.24,1.46),(.8,.6,-.1)),(20,GL,PL)])
    finish(P,f,pit,yw); sym(P,'Fingers',0,-30*sin(pi*t)); blades(P,1+.16*sin(pi*min(1,t*1.2))); core(P,1+.45*sin(pi*t))
def attack2(P,t,f):
    """coil, hop in, both blades scissor down from overhead (frame 4), then tear open to the sides (frame 9)"""
    pit=lambda f:seq(f,(0,31),(2,6),(4,66),(6,68),(9,34),(11.5,28),(20,31)); yw=lambda f:seq(f,(0,-22),(2,-8),(4,0),(9,0),(20,-22))
    d=seq(f,(0,0),(2,.06),(4,-.34),(7,-.36),(9,-.40),(13,-.28),(20,0)); h=seq(f,(0,0),(2,.10),(3,.10),(4.3,-.16),(7,-.20),(9.5,-.02),(13,-.03),(20,0)); p,y=pit(f),yw(f)
    torso(P,add(HP,(0,d,h)),(p*.40,p*.30,p*.30),(y*.4,y*.25,y*.35),(0,0,0),(-4+(p-31)*.35,0))
    k=ac.curve(f,[(0,0),(1,0),(4,1,'out'),(13,1),(19,0)]); u=sin(pi*min(1,max(0,(f-1)/3)))+.6*sin(pi*min(1,max(0,(f-13)/6)))
    foot(P,'L',(.31,-.43-.28*k,.16*u),14*u,8,(.22,-1,0)); foot(P,'R',(.42,.30-.10*k,.05*sin(pi*min(1,max(0,(f-1)/3)))),6+36*k,30,(.30,-1,0))
    for s,g,q,z in(('L',GL,PL,0),('R',GR,PR,.05)): mixarm(P,s,f,[(0,g,q),(2,(.60,.02,2.26-z),(.9,.4,.3)),(3.1,(.40,-.72,1.86-z),(1,.1,.4)),(4.2,(-.02,-1.00,1.06+z),(1,-.2,.4)),(6,(-.22,-.78,.90+z),(.95,-.4,.4)),(7.6,(.24,-.86,1.04),(1,.0,.2)),(9,(.92,-.62,1.40),(.7,.6,-.2)),(11,(1.10,-.02,1.60),(.5,.8,-.3)),(14.5,(.94,-.16,1.34),(.75,.65,0)),(20,g,q)])
    finish(P,f,pit,yw,1.1); sym(P,'Fingers',0,-30*sin(pi*t)); blades(P,1+.20*sin(pi*min(1,t*1.2))); core(P,1+.6*sin(pi*t))
def hit(P,t,f):
    k=ac.curve(f,[(0,0),(1.6,1,'out'),(5,.45),(10,0)]); j=ac.curve(f,[(0,0),(2.6,1,'out'),(6,.4),(10,0)]); pit=lambda f:31-34*ac.curve(max(f,0),[(0,0),(1.6,1,'out'),(5,.45),(10,0)]); yw=lambda f:-22+26*ac.curve(max(f,0),[(0,0),(1.6,1,'out'),(10,0)]); p,y=pit(f),yw(f)
    torso(P,add(HP,(-.03*k,.13*k,-.04*j)),(p*.45,p*.29,p*.26),(y*.45,y*.23,y*.32),(0,-5*k,-7*k),(-4-14*j,16*j),-10*j); feet(P,-6*k,6-8*k)
    arm(P,'L',add(GL,(.20*k,.22*k,.20*j)),PL); arm(P,'R',add(GR,(.10*k,.16*k,.18*j)),PR); finish(P,f,pit,yw,1.2); sym(P,'Fingers',0,-34*k)
def cast(P,t,f):
    """gather over the core, then roar open on frame 9 of 28"""
    C=lambda *k:ac.curve(f,list(k)); g=C((0,0),(6,1),(9,0,'in')); o=C((6.4,0),(9.4,1,'out'),(18,.92),(28,0)); pit=lambda f:31+ac.curve(max(f,0),[(0,0),(6,26),(9.4,-40,'out'),(18,-34),(28,0)]); yw=lambda f:-22*(1-ac.curve(max(f,0),[(0,0),(6,1),(18,1),(28,0)])); p,y=pit(f),yw(f); tr=.8*sin(f*2.7)*o
    torso(P,add(HP,(0,.03*g-.04*o,-.11*g+.10*o)),(p*.40,p*.30,p*.30+tr),(y*.4,y*.25,y*.35),(0,0,0),(-4+22*g-26*o+tr,0)); feet(P,-10*g,6-6*g+10*o)
    for s,G0,Q in(('L',GL,PL),('R',GR,PR)): mixarm(P,s,f,[(0,G0,Q),(6,(.10,-.62,1.30),(1,-.1,-.1)),(9.4,(.98,-.34,1.40),(.75,.45,-.45)),(18,(1.02,-.26,1.38),(.75,.45,-.45)),(28,G0,Q)])
    finish(P,f,pit,yw); P.rot('Fin_L',-8*g-22*o+tr,-24*o); P.rot('Fin_R',-8*g-22*o-tr,24*o); P.rot('Fin2_L',-8*g-20*o,-20*o); P.rot('Fin2_R',-8*g-20*o,20*o); sym(P,'Pauldron',0,8*g-20*o); core(P,1+1.0*o-.35*g); s=1-.45*g+.22*o; blades(P,s); sym(P,'Fingers',0,-40*g+35*o)
def death(P,t,f):
    """struck upright, blades gutter out, knees go, sways, falls on its face"""
    S=lambda *k:ac.spline(f,list(k)); C=lambda *k:ac.curve(f,list(k)); yw=lambda f:-22*(1-ac.curve(max(f,0),[(0,0),(8,1)]))
    hz=C((0,-.17),(7,-.04),(18,-.58,'in'),(21,-.55),(24,-.57),(30,-.57),(39,-.755,'in'),(42,-.725,'out'),(45,-.75)); hy=C((0,0),(8,.16),(18,.10),(30,.06),(39,-.28),(58,-.28)); pit=C((0,31),(8,-22),(18,34),(23,16),(30,34),(39,96,'in'),(42,90,'out'),(46,97),(58,97))
    P.loc('Hips',C((0,0),(24,.05),(39,0)),hy,hz); P.rot('Hips',pit*C((0,.45),(18,.40),(30,.45),(39,.82),(58,.82)),C((0,0),(18,0),(24,7),(32,-4),(39,-6),(58,-6)),C((0,-10),(8,10),(24,-6),(58,4))); q=pit*C((0,.29),(18,.32),(30,.30),(39,.10),(58,.10)); P.rot('Spine',q,0,C((0,-5),(8,8),(58,0))); P.rot('Chest',q*.9,C((0,0),(24,6),(39,-3)),C((0,-7),(8,14),(24,-8),(58,5)))
    P.rot('Neck',C((0,-9),(8,-14),(18,16),(24,4),(30,22),(39,-28),(44,-14),(58,-12)),0,C((0,8),(30,0),(40,12),(58,14))); P.rot('Head',C((0,-20),(8,-26),(18,18),(24,6),(30,26),(39,-40),(43,-24),(58,-22)),0,C((0,12),(30,0),(41,22),(58,26)))
    k=C((7,0),(18,1,'in')); g=C((30,0),(39,1,'in'))
    for s,(p,y) in(('L',FL),('R',FR)): by=p[1]+(-.02-p[1])*k+.02*g; foot(P,s,(p[0]+.02*k,by,.05*k+.10*g),(0 if s=='L' else 6)*(1-k)-58*k-10*g,y*(1-k)+8*k,(.22,-1,0))
    for s,G0,Q in(('L',GL,PL),('R',GR,PR)):
        q=.06 if s=='R' else 0; mixarm(P,s,f,[(0,G0,Q),(8,(1.02,.22,1.72-q),(.3,.6,-.6)),(18,(.78,-.02,.66+q),(.9,.5,0)),(24,(.74,.0,.58+q),(.9,.5,0)),(30,(.68,-.10,.54+q),(.9,.5,0)),(39,(.86,-1.02+q*4,.30),(.8,.4,.7)),(43,(.86,-1.00+q*4,.25),(.8,.4,.7)),(58,(.86,-1.00+q*4,.25),(.8,.4,.7))])
    blades(P,max(.02,C((0,1),(8,1.18),(13,.55),(15,.85),(18,.25),(21,.40),(26,.12),(30,.02)))); core(P,C((0,1),(8,1.9),(18,.8),(23,1.2),(30,.9),(41,.3),(56,.05)))
    sym(P,'Fin',C((0,-4),(8,16),(18,-24),(22,4),(30,6),(39,-26),(43,2),(58,-2)),C((30,0),(43,14),(58,14))); sym(P,'Fin2',C((0,-4),(8,18),(18,-26),(23,6),(39,-26),(44,4),(58,0)),C((30,0),(43,16),(58,16))); sym(P,'Pauldron',0,C((0,-3),(8,-18),(18,12),(22,-2),(39,10),(43,-8),(58,-4))); sym(P,'Tasset',C((7,0),(18,-34),(30,-34),(39,0)),C((0,-4),(18,-14),(58,-8))); sym(P,'Fingers',0,C((0,-8),(8,30),(20,-10),(58,8)))
    P.rot('TassetF',C((0,-20),(8,14),(18,-62),(30,-62),(35,4),(39,10),(58,8))); P.rot('TassetF2',C((0,0),(10,14),(18,30),(30,26),(34,0))); P.rot('TassetB',C((0,-6),(8,-2),(18,34),(23,20),(30,22),(39,22),(43,4),(58,0))); P.rot('TassetB2',C((0,0),(8,-10),(18,44),(30,38),(39,34),(44,4),(58,0)))
def spawn(P,t,f):
    """falls in, lands on frame 9 deep on its haunches with one fist down, blades catch fire, rises into the stance"""
    C=lambda *k:ac.curve(f,list(k)); P.loc('Root',0,0,C((0,4.2),(9,0,'in')) if f<9 else 0); c=C((8,.10),(10,1,'out'),(12,.90),(18,.96),(31,0),(38,0)); u=C((22,0),(28,1,'out'),(38,0)); w=C((8,1),(11,0)); pit=lambda f:31+ac.curve(max(f,0),[(0,-14),(8,-8),(10.4,34,'out'),(18,30),(26,-22),(38,0)]); yw=lambda f:-22*ac.curve(max(f,0),[(20,0),(38,1)]); p,y=pit(f),yw(f)
    torso(P,add(HP,(0,.10*c,-.40*c+.05*u+.10*w)),(p*.40,p*.31,p*.29),(y*.45,y*.23,y*.32),(0,0,0),(-6+20*c-22*u,0)); foot(P,'L',(.31+.08*c,-.43-.02*c+.12*w,0),34*w-24*c,8+10*c,(.40,-1,0)); foot(P,'R',(.42+.02*c,.30-.10*w,0),6+30*w-24*c,30,(.42,-1,0))
    mixarm(P,'R',f,[(0,(1.02,.16,1.96),(.3,.7,-.5)),(7,(1.00,.02,1.86),(.3,.7,-.5)),(10,(.52,-.66,.40),(1,.3,.5)),(18,(.52,-.66,.38),(1,.3,.5)),(23,(.94,-.28,1.16),(.7,.7,.2)),(27,(1.08,.02,1.36),(.5,.8,-.1)),(38,GR,PR)]); mixarm(P,'L',f,[(0,(1.02,.16,1.96),(.3,.7,-.5)),(7,(1.04,.10,1.90),(.3,.7,-.5)),(10,(1.04,.40,1.18),(.4,.7,.7)),(18,(1.04,.42,1.14),(.4,.7,.7)),(27,(1.08,.0,1.40),(.5,.8,-.1)),(38,GL,PL)])
    finish(P,f,pit,yw); blades(P,C((0,.05),(19,.05),(26,1.22,'out'),(32,1))); core(P,C((0,.2),(17,.3),(25,2.0,'out'),(36,1))); air=C((0,1),(9,1),(12,0)); P.rot('Fin_L',C((0,-30),(9,-24),(12,22,'out'),(20,8),(27,-16),(38,-4)),4); P.rot('Fin_R',C((0,-30),(9,-24),(12,22,'out'),(20,8),(27,-16),(38,-4)),-4)
    if c>0: P.aim('TassetB',(16+44*c,0,0)); P.rot('TassetB2',22*c); P.aim('TassetF',(-8-26*c,0,-8)); P.rot('TassetF2',-22*c)
    if air>0: P.aim('TassetB',(20+80*air*w,0,0)); P.aim('TassetF',(-10-70*air*w,0,0))
CLIPS=[('Idle',150,idle,True),('Stalk',180,stalk,True),('Move',N_RUN,move,True),('Attack',20,attack,False),('Attack2',20,attack2,False),('Hit',10,hit,False),('Cast',28,cast,False),('Death',58,death,False),('Spawn',38,spawn,False)]
LONG=[.40,.66]
def settle(P):
    """cloth never goes through the floor: it folds outwards instead"""
    for b,p,s in(('TassetF2',(0,-.21,1.055-LONG[0]-.12),-1),('TassetB2',(0,.27,1.075-LONG[1]-.12),1)):
        for _ in range(16):
            if P.point(b,p).z>.03: break
            P.rot(b,6*s,add=True)
SKULL=[]
def hull(o):
    """the outermost points of the helm, horns included: every suit lies down on its own face"""
    g=o.vertex_groups['Head'].index; V=[v.co.copy() for v in o.data.vertices if any(q.group==g and q.weight>.5 for q in v.groups)]
    D=[Vector((sin(a)*cos(b),cos(a)*cos(b),sin(b))) for a in[radians(20*i) for i in range(18)] for b in[radians(15*j) for j in range(-5,6)]]
    SKULL[:]=[max(V,key=lambda v:v.dot(d)) for d in D] if V else []
def lie(P):
    """the head turns up, and whatever is left lifts the body, until nothing of it is under the floor"""
    low=lambda:min((P.point('Head',v).z for v in SKULL),default=1)
    for _ in range(9):
        if low()>.0: return
        P.rot('Head',-4,add=True)
    z=low()
    if z<0: P.d['Hips']=P.d.get('Hips',Vector())+Vector((0,0,-z))
def animate(o,only=None):
    hull(o); r=ac.rig(o,BONES,'Hunter')
    for n,fr,fn,lp in CLIPS:
        if not only or n in only: ac.action(r,n,fr,lambda P,t,f,fn=fn:(fn(P,t,f),lie(P) if fn is death else None,settle(P)),lp)
    return r
def slide(r):
    pts=[]
    for f in range(N_RUN): ac.use(r,'Move',f); pts.append(tuple(r.pose.bones['Toe_L'].head))
    print('SLIDE y/z',[(round(p[1],2),round(p[2],2)) for p in pts],'m/s',[round((b[1]-a[1])*30,2) for a,b in zip(pts[:9],pts[1:9])])
def look(path,r,n,fr,target,dist,az,el,w=360,h=380,cols=6):
    ac.stage(); bpy.context.scene.view_settings.exposure=1.1; bpy.data.objects['AC_fill'].data.energy=1.2; ac.tiles(path,[(target,dist,az,el)]*len(fr),w,h,cols,setup=lambda i:ac.use(r,n,fr[i]))
def pose_portrait(P,t,f):
    torso(P,(0,0,-.10),(9,8,6),(-14,-9,-9),(0,-2,-3),(-14,8),-4); feet(P); arm(P,'L',(.80,-.42,1.12),(.95,.45,.0)); arm(P,'R',(.90,-.25,1.10),(.8,.7,.2)); sym(P,'Pauldron',0,-6); cloth(P,(-7,0),(7,0)); sym(P,'Fingers',0,-14)
def portrait(r,o,name,glow):
    """chest up, three quarter, transparent, hard rim and a breath of the suit's own light from below"""
    ac.action(r,'Portrait',1,pose_portrait); ac.use(r,'Portrait',0); ac.stage(); s=bpy.context.scene; s.render.film_transparent=True; bpy.data.objects['AC_stage'].hide_render=True; s.eevee.taa_render_samples=128; s.view_settings.exposure=.15
    L=bpy.data.objects; L['AC_key'].data.energy=2.4; L['AC_key'].rotation_euler=[radians(a) for a in(52,8,-38)]; L['AC_rim'].data.energy=4; L['AC_rim'].rotation_euler=[radians(a) for a in(-64,0,-150+180)]; L['AC_fill'].data.energy=.25; col=ac.hexlin(glow)
    for n,at,e,c in(('p1',(.5,-1.6,.75),16,col),('p2',(-1.7,.9,2.5),60,(.55,.75,1)),('p3',(1.9,.7,2.3),40,(1,.86,.74))):
        l=bpy.data.lights.new(n,'AREA'); l.energy=e; l.color=c; l.size=.8; q=bpy.data.objects.new(n,l); bpy.context.collection.objects.link(q); q.location=at; q.rotation_euler=(Vector((0,-.2,1.75))-q.location).to_track_quat('-Z','Y').to_euler()
    h=r.pose.bones['Head'].head; ac._cam((h.x+.06,h.y+.08,h.z+.02),2.75,24,-3,27); s.render.image_settings.color_mode='RGBA'; bpy.context.scene.render.image_settings.color_depth='8'; p=f'{OUT}/Portraits/{name}.png'; s.render.resolution_x=s.render.resolution_y=512; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'; s.render.filepath=p; os.makedirs(os.path.dirname(p),exist_ok=True); bpy.ops.render.render(write_still=True)
    s.render.film_transparent=False; bpy.data.objects['AC_stage'].hide_render=False
SHEETS=dict(Idle=(35,14),Stalk=(25,10),Move=(90,8),Attack=(35,40),Attack2=(35,30),Hit=(60,14),Cast=(30,14),Death=(60,16),Spawn=(35,14))
def sheets(r,names):
    for n in names:
        N=dict((c[0],c[1]) for c in CLIPS)[n]; fr=dict(Attack=[0,1,2,3,4,5,6,8,9,10,12,15],Attack2=[0,1,2,3,4,5,7,8,9,10,12,15],Hit=[0,1,2,3,4,5,6,7,8,9,10,10],Spawn=[4,8,9,10,12,15,19,22,24,26,30,38],Death=[0,4,8,12,16,18,22,27,32,36,39,58]).get(n) or [round(N*i/12) for i in range(12)]; look(SC+f"a_{n}.png",r,n,fr,(0,-.15,1.1),5.0,*SHEETS[n])
def run(sk,steps):
    """steps: letters of g(eometry pictures) b(ake) a(nimate, checked) e(xport) p(ortrait), then clip names for contact sheets"""
    import hunter_skins as hs; st=None if sk=='base' else hs.SKINS[sk]; name='Hunter' if sk=='base' else 'Hunter_'+sk; what=steps[0]; o=None
    LONG[:]=hg.CLOTH[(st or hg.BASE)['cloth']]
    for m in list(bpy.data.materials): bpy.data.materials.remove(m)
    if 'g' in what or 'b' in what: o=hg.geo(st)
    if 'g' in what: ac.stage(); bpy.context.scene.view_settings.exposure=.8; ac.tiles(SC+f"g_{sk}.png",hg.VIEWS,560,680,4)
    if 'b' in what:
        ac.bake(o,name,2048 if sk=='base' else 1024,out=OUT+'/Tex'); ac.save("art-units",name+'_mesh'); ac.tiles(SC+f"b_{sk}.png",hg.VIEWS,560,680,4)
    if not set('aep')&set(what): return
    if 'b' not in what: ac.load("art-units",name+'_mesh'); o=bpy.data.objects[name]
    else: [bpy.data.objects.remove(x) for x in list(bpy.data.objects) if x.name.startswith('AC_')]
    r=animate(o,None if 'a' in what or 'e' in what else ['Hit'])
    if 'a' in what: slide(r); ac.ground_check(r,o,-.03,1)
    if 'e' in what:
        if sk=='base': ac.save("art-units",name)
        ac.export_fbx(name,r,o,OUT)
    sheets(r,steps[1:])
    if 'p' in what: portrait(r,o,name,(st or hg.BASE)['glow'][0])
    if 'e' in what: ac.verify(name,OUT)
if __name__=='__main__':
    A=sys.argv[sys.argv.index('--')+1:]
    for sk in A[0].split(','): run(sk,A[1:])
