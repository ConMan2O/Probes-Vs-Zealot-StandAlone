"""Hunter: ember blade warrior. blender -b -P hunter.py -- [geo|bake|anim|all]"""
import sys; sys.path[:0]=["C:/Users/maker/Desktop/PvZStandAlone/ArtSource/art-common","C:/Users/maker/Desktop/PvZStandAlone/ArtSource/art-units"]; import ac, bpy
from math import *
from mathutils import Vector
SC="C:/Users/maker/AppData/Local/Temp/claude/s/287424207824/scratchpad/art-units/"
V,C,D,T,G,S,X='vermilion','carbon','dark_metal','titanium','gold','steel','crimson'
HIP,KNEE,ANK=(.165,.0,.97),(.235,-.075,.555),(.270,.055,.15)
SHO,ELB,WRI=(.395,.02,1.565),(.575,.075,1.215),(.625,-.085,.925)
BL=.86
import grim
from hunter_geo import geo
def m2(p): return (-p[0],p[1],p[2])
W0=Vector(WRI); E0=Vector(ELB); FD=(W0-E0).normalized(); BB=E0+FD*.43+Vector((.115,0,0)); BT=E0+FD*1.25+Vector((.115,0,0)); HT=W0+Vector((.005,-.10,-.13))
BONES={ 'Root':((0,0,0),(0,0,.2),None),'Hips':((0,0,.97),(0,0,1.08),'Root'),'Spine':((0,.01,1.08),(0,.01,1.26),'Hips'),'Chest':((0,.01,1.26),(0,.01,1.62),'Spine'),
 'Neck':((0,.0,1.66),(0,-.03,1.77),'Chest'),'Head':((0,-.04,1.77),(0,-.04,1.97),'Neck'),'Core':((0,-.245,1.44),(0,-.345,1.44),'Chest'),'Muzzle':((0,-.55,1.25),(0,-.75,1.25),'Chest',False),
 'TassetF':((0,-.17,.95),(0,-.18,.68),'Hips'),'TassetB':((0,.16,.97),(0,.21,.62),'Hips'),'Tasset_L':((.24,.01,1.06),(.31,.01,.78),'Hips'),
 'Shoulder_L':((.16,.02,1.54),SHO,'Chest'),'Pauldron_L':((.33,.02,1.60),(.62,.02,1.66),'Shoulder_L'),'PauldronLow_L':((.44,.02,1.56),(.52,.02,1.30),'UpperArm_L'),
 'UpperArm_L':(SHO,ELB,'Shoulder_L'),'Forearm_L':(ELB,WRI,'UpperArm_L'),'Hand_L':(WRI,tuple(W0.lerp(HT,.55)),'Forearm_L'),'Fingers_L':(tuple(W0.lerp(HT,.55)),tuple(HT),'Hand_L'),
 'Thumb_L':(tuple(W0.lerp(HT,.35)+Vector((-.035,-.02,0))),tuple(W0.lerp(HT,.8)+Vector((-.06,-.04,0))),'Hand_L'),'Blade_L':(tuple(BB),tuple(BT),'Forearm_L'),
 'Thigh_L':(HIP,KNEE,'Hips'),'Shin_L':(KNEE,ANK,'Thigh_L'),'Foot_L':(ANK,(ANK[0],ANK[1]-.186,.04),'Shin_L'),'Toe_L':((ANK[0],ANK[1]-.186,.03),(ANK[0],ANK[1]-.36,.02),'Foot_L'),
 'Fin_L':((.115,.27,1.62),(.21,.55,2.05),'Chest'),'Fin2_L':((.17,.27,1.50),(.42,.48,1.78),'Chest') }
R3=lambda p:Vector(p)
def sym(P,b,x=0,y=0,z=0): P.rot(b+'_L',x,y,z); P.rot(b+'_R',x,-y,-z)
def foot(P,s,ball,pitch=0,yaw=0,knee=(0,-1,0)):
    """plant the ball of the foot at `ball` (x outward for side s); heel lifts by pitch, toes stay flat while on the ground"""
    sx=1 if s=='L' else -1; q=ac.Euler([radians(pitch),0,radians(yaw*sx)],'XYZ').to_matrix(); a=Vector((ball[0]*sx,ball[1],ball[2]+.03))+q@Vector((0,.186,.12))
    P.ik('Thigh_'+s,'Shin_'+s,'Foot_'+s,a,(knee[0]*sx,knee[1],knee[2]),(pitch,0,yaw*sx)); P.rot('Toe_'+s,-max(0,min(pitch,60))*max(0,1-ball[2]*5))
def arm(P,s,wrist,pole=(.7,.6,-.1)):
    sx=1 if s=='L' else -1; P.ik('UpperArm_'+s,'Forearm_'+s,'Hand_'+s,(wrist[0]*sx,wrist[1],wrist[2]),(pole[0]*sx,pole[1],pole[2]),None,(.55,.83,0) if s=='L' else (-.55,.83,0))
STANCE=dict(L=((.33,-.34,0),8),R=((.33,-.02,0),24)); GW=(.80,-.27,1.04); GP=(.75,.65,-.05)
def guard(P,b=0,hip=(0,0,0),lean=6,twist=0):    # lean 6 stands for the everyday hunch below
    """combat-ready base pose shared by every clip so they blend"""
    P.loc('Hips',hip[0],hip[1]+.02,-.095+hip[2]); P.rot('Hips',lean*.4+4,0,-6+twist*.3); P.rot('Spine',lean*.4+5,0,3+twist*.3); P.rot('Chest',lean*.3+4+b,0,3+twist*.4); P.rot('Head',-lean*.6-12-b,0,-twist*.7)
def feet(P):
    for s,(p,y) in STANCE.items(): foot(P,s,p,0,y,(.18,-1,0))
def idle(P,t,f):
    a=2*pi*t; b=sin(a); w=sin(a+.6); guard(P,1.3*b,(.018*w,0,.010*sin(a*1)),6,1.5*w); P.rot('Neck',0,0,7*sin(a+2.2)*max(0,sin(a)))
    feet(P); q=sin(a-.5)
    arm(P,'L',(GW[0]+.012*q,GW[1],GW[2]+.022*q),GP); arm(P,'R',(GW[0]+.012*q,GW[1]+.10,GW[2]-.02+.022*q),GP)
    sym(P,'Pauldron',0,-2.2*b); sym(P,'Shoulder',0,-1.4*b); sym(P,'Fin',3*sin(a-.9),2*sin(a-.9)); sym(P,'Fin2',3*sin(a-1.3),2.5*sin(a-1.3)); sym(P,'Fingers',0,0,0)
    P.rot('TassetF',-4-1.5*w); P.rot('TassetB',4+1.5*w); sym(P,'Tasset',0,-3-1*b); P.scale('Core',1+.10*sin(2*a))
def stalk(P,t,f):
    """Portal watch. Two actuator cycles, a slow tracking glance and planted feet."""
    a=2*pi*t
    lift=.83*sin(2*a)+.17*sin(4*a-.5)
    load=sin(2*a-.46)
    look=sin(a-.4)
    P.loc('Hips',.022*look,-.012,-.143+.037*lift)
    P.rot('Hips',10,0,-10+1.2*look)
    P.rot('Spine',8-1.55*load,-.8*look,4)
    P.rot('Chest',8-1.6*load,1.2*look,4+1.5*look)
    P.rot('Neck',-5+.8*load,0,2.3*look)
    P.rot('Head',-10+.9*sin(2*a-.9),-1.6*look,3+5*look)
    foot(P,'L',(.38,-.42,0),0,11,(.25,-1,0))
    foot(P,'R',(.42,.075,0),0,27,(.35,-1,0))
    for side,sign in [('L',1),('R',-1)]:
        q=sin(2*a-.65+.16*sign)
        arm(P,side,(.766+.016*q,-.48+.065*sign+.014*load,.855+.037*q+.024*sign),(.68,.82,.06))
    sym(P,'Pauldron',0,-5-2.5*load)
    sym(P,'Shoulder',0,-3-1.7*lift)
    sym(P,'Fin',7+3*sin(2*a-.9),4+2*load)
    sym(P,'Fin2',6+3*sin(2*a-1.3),6+2*load)
    sym(P,'Fingers',0,-12+4*sin(2*a-1))
    P.rot('TassetF',-17-2*lift); P.rot('TassetB',12+2*lift)
    sym(P,'Tasset',-8,-8-1.5*lift); P.scale('Core',1+.085*load)
V_RUN=5.6; T_RUN=18/30
def move(P,t,f):
    a=2*pi*t; s=.27; v=V_RUN*T_RUN; y0=-.50
    P.loc('Root',0,0,0); P.loc('Hips',.012*sin(a),-.02,-.125-.045*cos(2*(a-2*pi*(s/2+.03)))); lean=17+2*cos(2*a)
    P.rot('Hips',lean,-3.5*sin(a),-11*cos(a)); P.rot('Spine',5,2.5*sin(a),9*cos(a)); P.rot('Chest',4,2*sin(a),13*cos(a)); P.rot('Neck',-9,0,-5*cos(a)); P.rot('Head',-12,0,-5*cos(a))
    K=[(0,(y0,0.,0.)),(s,(y0+v*s,0.,52.)),(.40,(.66,.30,96.)),(.58,(.24,.44,86.)),(.78,(-.42,.30,18.)),(.92,(-.62,.10,-14.)),(1,(y0,0.,0.))]
    for sd,o in(('L',0),('R',.5)):
        p=(t+o)%1
        if p<=s: u=p/s; y,z,pt=y0+v*p,0,52*max(0,(u-.35)/.65)**1.6
        else: y,z,pt=ac.spline(p,K[1:],tan={0:(v,.6,200),5:(v*.75,-.9,40)}); z=max(z,0)
        foot(P,sd,(.17,y,z),pt,4,(.10,-1,.0))
    for sd,o in(('L',0),('R',pi)):
        c=cos(a+o); arm(P,sd,(.80+.03*c,.36+.20*c,1.02-.06*c),(.85,.1,.5))
    sym(P,'Pauldron',0,-5+3*sin(2*a+.5)); sym(P,'Shoulder',8,0,-6); sym(P,'Fin',24+5*sin(2*a-.6),0); sym(P,'Fin2',20+6*sin(2*a-1.1),6)
    P.rot('TassetF',-20+10*sin(2*a+1)); P.rot('TassetB',30+9*sin(2*a)); P.rot('Tasset_L',14*cos(a),-13); P.rot('Tasset_R',-14*cos(a),13); P.scale('Core',1.1)
def mixarm(P,s,t,keys): 
    v=ac.spline(t,[(k[0],(*k[1],*k[2])) for k in keys]); arm(P,s,v[:3],v[3:])
GL,GR=GW,(GW[0],GW[1]+.10,GW[2]-.02)
def attack(P,t,f):
    # hit 1 (right blade) on frame 3, hit 2 (left blade) on frame 9 of 17
    c=ac.spline(f,[(0,0),(1.2,-34),(3,28),(5,50),(6.6,44),(9,-34),(11,-54),(13,-44),(17,0)]); d=ac.spline(f,[(0,0),(1,.04),(3,-.17),(6,-.12),(9,-.24),(12,-.18),(17,0)]); l=ac.spline(f,[(0,6),(1,0),(3,18),(6,12),(9,22),(12,14),(17,6)])
    guard(P,0,(0,d,-.03*sin(pi*t)),l,c)
    foot(P,'L',(.33,-.34,0),0,8,(.18,-1,0)); k=ac.curve(f,[(0,0),(1,0),(3.2,1,'out'),(12,1),(16,0)]); foot(P,'R',(.33+.05*k,-.02+.10*k,0),18*k,24,(.18,-1,0))
    mixarm(P,'R',f,[(0,GR,GP),(1.2,(1.02,.20,1.50),(.2,.6,.6)),(3,(.28,-.80,1.20),(1,.1,.35)),(4.8,(-.42,-.62,1.02),(.9,-.5,.3)),(8,(-.30,-.40,1.02),(.9,-.2,-.1)),(12,(.55,-.30,1.0),GP),(17,GR,GP)])
    mixarm(P,'L',f,[(0,GL,GP),(3,(.95,.16,1.10),GP),(6.4,(1.02,.28,1.55),(.2,.6,.6)),(9,(.24,-.82,1.22),(1,.1,.35)),(10.8,(-.45,-.60,1.02),(.9,-.5,.3)),(13.4,(-.10,-.45,1.02),(.9,0,0)),(17,GL,GP)])
    sym(P,'Fin',14*sin(pi*t),0); sym(P,'Fin2',18*sin(pi*t),0); sym(P,'Pauldron',0,-9*sin(pi*t)); P.rot('TassetF',-14*sin(pi*t)); P.rot('TassetB',18*sin(pi*t)); s=1+.16*sin(pi*min(1,t*1.15)); P.scale('Blade_L',(1.1,s,1.1)); P.scale('Blade_R',(1.1,s,1.1)); P.scale('Core',1+.35*sin(pi*t))
def attack2(P,t,f):
    # double overhead cross cleave, impact on frame 3.5 of 17
    l=ac.spline(f,[(0,6),(1.4,-15),(3.5,34),(6,38),(10,28),(17,6)]); d=ac.spline(f,[(0,0),(1.4,.07),(3.5,-.22),(8,-.22),(17,0)]); h=ac.spline(f,[(0,0),(1.4,.05),(3.5,-.13),(8,-.12),(17,0)])
    guard(P,0,(0,d,h),l,0); foot(P,'L',(.33,-.34,0),0,8,(.18,-1,0)); k=ac.curve(f,[(0,0),(1.5,0),(3.5,1,'out'),(11,1),(16,0)]); foot(P,'R',(.35,-.02+.06*k,0),26*k,24,(.18,-1,0))
    for s,g in(('L',GL),('R',GR)): mixarm(P,s,f,[(0,g,GP),(1.4,(.62,.05,1.98),(.9,.4,.2)),(3.5,(.16,-.86,1.02),(1,-.1,.4)),(5.6,(.50,-.66,.98),(.9,.3,.6)),(10,(.72,-.45,.98),(.8,.5,.3)),(17,g,GP)])
    sym(P,'Fin',22*sin(pi*t),4*sin(pi*t)); sym(P,'Fin2',26*sin(pi*t),6*sin(pi*t)); sym(P,'Pauldron',0,-16*sin(pi*min(1,t*1.6))); P.rot('TassetF',-20*sin(pi*t)); P.rot('TassetB',30*sin(pi*t)); s=1+.18*sin(pi*min(1,t*1.2)); P.scale('Blade_L',(1.1,s,1.1)); P.scale('Blade_R',(1.1,s,1.1)); P.scale('Core',1+.4*sin(pi*t))
def hit(P,t,f):
    k=ac.curve(f,[(0,0),(2,1,'out'),(9,0)]); guard(P,0,(0,.09*k,-.03*k),6-20*k,16*k); P.rot('Neck',-10*k,8*k,14*k); feet(P)
    arm(P,'L',(GL[0]+.10*k,GL[1]+.22*k,GL[2]+.16*k),GP); arm(P,'R',(GR[0]+.14*k,GR[1]+.18*k,GR[2]+.10*k),GP); sym(P,'Fin',-14*k); sym(P,'Fin2',-18*k); sym(P,'Pauldron',0,-10*k); P.rot('TassetF',-18*k)
def cast(P,t,f):
    # gather, then burst open on frame 9 of 26
    g=ac.curve(f,[(0,0),(6,1),(9,0,'in')]); o=ac.curve(f,[(6,0),(9.5,1,'out'),(17,1),(26,0)]); guard(P,0,(0,.02*g-.05*o,-.12*g+.02*o),6+20*g-20*o,0); feet(P); P.rot('Neck',10*g-16*o)
    for s,G0 in(('L',GL),('R',GR)): mixarm(P,s,f,[(0,G0,GP),(6,(.16,-.50,1.22),(1,-.1,-.2)),(9.5,(1.02,-.12,1.62),(.3,.7,-.5)),(17,(1.04,-.06,1.64),(.3,.7,-.5)),(26,G0,GP)])
    j=.5*sin(f*2.6)*o; sym(P,'Fin',-10*g+16*o+j,-26*o); sym(P,'Fin2',-10*g+10*o+j,-30*o); sym(P,'Pauldron',0,6*g-20*o); P.scale('Core',1+.9*o-.3*g); s=1-.5*g+.22*o; P.scale('Blade_L',(1+.15*o,s,1+.15*o)); P.scale('Blade_R',(1+.15*o,s,1+.15*o)); P.rot('TassetF',-16*o); P.rot('TassetB',18*o); sym(P,'Tasset',0,-14*o); sym(P,'Fingers',0,-30*o)
def death(P,t,f):
    S=lambda *k:ac.spline(f,list(k)); C=lambda *k:ac.curve(f,list(k))
    # 0-9 arch back, 9-20 crash to the knees, 20-29 sway, 29-40 topple forward, bounce, still
    hz=C((0,-.065),(8,.0),(19,-.42,'in'),(22,-.39),(24,-.42),(29,-.42),(39,-.725,'in'),(42,-.70,'out'),(45,-.725)); hy=C((0,0),(8,.13),(19,.02),(29,0),(39,-.42),(56,-.42)); pit=C((0,2),(8,-16),(19,6),(24,-4),(29,8),(39,80,'in'),(42,76,'out'),(45,81),(56,81))
    P.loc('Hips',0,hy,hz); P.rot('Hips',pit,C((0,0),(19,0),(24,4),(39,-3),(56,-3)),C((0,-6),(8,12),(24,-4),(56,3)))
    P.rot('Spine',C((0,2),(8,-14),(19,16),(24,4),(29,14),(39,2),(56,3)),0,C((0,3),(8,10),(56,0))); P.rot('Chest',C((0,2),(8,-16),(19,14),(24,2),(29,14),(39,3),(56,4)),0,C((0,3),(8,12),(24,-6),(56,4))); P.rot('Neck',C((0,0),(8,-16),(19,14),(29,22),(39,-14),(56,-8)),0,C((0,0),(29,0),(40,14),(56,14))); P.rot('Head',C((0,-4),(8,-22),(19,16),(29,24),(39,-20),(56,-12)),0,C((29,0),(40,18),(56,20)))
    k=C((8,0),(19,1,'in')); g=C((29,0),(39,1,'in'))
    for s,(p,y) in STANCE.items():
        by=p[1]+(.46-p[1])*k+.12*g; foot(P,s,(p[0]-.07*k,by,(.150+.0*(1-g))*k),(80+14*(1-g))*k,y*(1-k)+6*k,(.12,-1,-.45*k))
    for s,G0 in(('L',GL),('R',GR)):
        q=.05 if s=='R' else 0; mixarm(P,s,f,[(0,G0,GP),(8,(.98,.20,1.52-q),(.3,.6,-.6)),(19,(.62,-.05,.62+q),(.9,.5,0)),(29,(.56,-.12,.52+q),(.9,.5,0)),(39,(.74,-.98+q*3,.22),(.8,.5,.7)),(43,(.74,-.96+q*3,.215),(.8,.5,.7)),(56,(.74,-.96+q*3,.215),(.8,.5,.7))])
    b=max(.02,C((0,1),(10,1.15),(16,.4),(19,.18),(23,.10),(26,.3),(30,.02))); [P.scale('Blade_'+s,(max(b,.1),b,max(b,.1))) for s in'LR']; P.scale('Core',C((0,1),(8,1.6),(20,.8),(29,1.1),(40,.3),(56,.05)))
    sym(P,'Fin',C((0,0),(8,-14),(19,12),(29,0),(39,-16),(42,-4),(56,-8)),C((0,0),(29,0),(42,16),(56,16))); sym(P,'Fin2',C((0,0),(8,-18),(19,16),(39,-14),(42,0),(56,-4)),C((29,0),(42,14),(56,14))); P.rot('TassetF',C((0,0),(19,-46),(29,-46),(38,14),(56,14))); P.rot('TassetB',C((0,0),(8,-6),(19,30),(29,30),(39,6),(56,2))); sym(P,'Tasset',C((8,0),(19,-30),(29,-30),(39,0),(56,0)),C((8,0),(19,-12),(56,-6))); sym(P,'Pauldron',0,C((0,0),(8,-14),(19,8),(42,-6),(56,-4)))
def spawn(P,t,f):
    # drops in, lands on frame 9, holds the crouch, ignites the blades and rises
    C=lambda *k:ac.curve(f,list(k)); z=C((0,4.2),(9,0,'in')) if f<9 else 0; c=C((8,.15),(10,1,'out'),(12,.92),(17,.96),(29,0),(36,0)); u=C((22,0),(27,1,'out'),(36,0)); P.loc('Root',0,0,z)
    guard(P,0,(0,.06*c,-.37*c),6+38*c-10*u,0); P.rot('Neck',-20*c)
    a=C((0,1),(9,0)); foot(P,'L',(.33+.08*c,-.34-.04*c,.0),26*a,8+14*c,(.4,-1,0)); foot(P,'R',(.33+.08*c,-.02+.24*c,.0),34*a+42*c*(1-a),24,(.35,-1,-.1))
    mixarm(P,'R',f,[(0,(.98,.18,1.72),(.3,.6,-.6)),(7,(.95,.05,1.62),(.3,.6,-.6)),(10,(.42,-.52,.36),(1,.3,.4)),(17,(.42,-.52,.36),(1,.3,.4)),(22,(.90,-.20,1.10),(.6,.6,.2)),(26,(.98,-.05,1.18),(.5,.6,.2)),(36,GR,GP)]); mixarm(P,'L',f,[(0,(.98,.18,1.72),(.3,.6,-.6)),(7,(.98,.10,1.66),(.3,.6,-.6)),(10,(.98,.42,.95),(.4,.5,.8)),(18,(.98,.42,.93),(.4,.5,.8)),(26,(.98,-.05,1.20),(.5,.6,.2)),(36,GL,GP)])
    b=C((0,.03),(19,.03),(25,1.2,'out'),(30,1)); [P.scale('Blade_'+s,(max(b,.12),b,max(b,.12))) for s in'LR']; sym(P,'Fin',C((0,-26),(9,-20),(12,24,'out'),(20,16),(26,-6),(36,0)),C((9,10),(20,10),(26,-14),(36,0))); sym(P,'Fin2',C((0,-22),(9,-20),(13,26,'out'),(20,16),(26,-6),(36,0)),C((9,12),(20,12),(26,-14),(36,0))); P.scale('Core',C((0,.2),(17,.3),(24,1.8,'out'),(34,1))); P.rot('TassetF',-40*c); P.rot('TassetB',30*c); sym(P,'Tasset',-16*c,-10*c); sym(P,'Pauldron',0,C((0,-18),(9,-10),(12,8),(20,0),(26,-12),(36,0)))
CLIPS=[('Idle',90,idle,True),('Stalk',180,stalk,True),('Move',18,move,True),('Attack',17,attack,False),('Attack2',17,attack2,False),('Hit',9,hit,False),('Cast',26,cast,False),('Death',56,death,False),('Spawn',36,spawn,False)]
def animate(o):
    r=ac.rig(o,BONES,'Hunter')
    for n,fr,fn,lp in CLIPS: ac.action(r,n,fr,fn,lp)
    return r
def slide(r):
    """measures stance-foot ground speed in Move"""
    pts=[]
    for f in range(18): ac.use(r,'Move',f); pts.append(tuple(r.pose.bones['Toe_L'].head))
    print('SLIDE Toe_L y/z',[(round(p[1],2),round(p[2],2)) for p in pts],'speed m/s',[round((b[1]-a[1])*30,2) for a,b in zip(pts[:5],pts[1:5])])
if __name__=='__main__':
    mode=sys.argv[-1]
    if mode=='geo':
        o=geo(); c=(0,0,1.05)
        ac.tiles(SC+"h_geo.png",[(c,4.6,a,12) for a in(0,45,90,180)]+[((0,-.1,1.5),2.1,30,20),(c,4.6,150,40),(c,4.6,20,53),((.4,0,.4),2.0,60,12)],520,620,4)
        ac.shot_rts(SC+"h_rts.png",(0,0,.8),(200,150),5)
    if mode=='bake':
        o=geo(); ac.bake(o,"Hunter",4096); ac.save("art-units","Hunter_mesh"); c=(0,0,1.05)
        ac.tiles(SC+"h_bake.png",[(c,4.4,30,14),((0,-.1,1.5),1.9,25,18),((.3,0,.5),2.0,50,14),((0,.1,1.5),2.2,160,22)],700,800,4); ac.shot_rts(SC+"h_rts.png",(0,0,.8),(200,150),5)
    if mode in('anim','export','qa'):
        ac.load("art-units","Hunter_mesh"); o=bpy.data.objects['Hunter']; r=animate(o); slide(r); ac.ground_check(r,o)
        if mode=='anim':
            for n,az in((('Idle',30),('Attack2',25),('Hit',40),('Cast',30),('Death',60)) if 'more' in sys.argv else (('Stalk',25),('Idle',30),('Move',90),('Attack',25),('Death',60),('Spawn',30))): ac.sheet(SC+f"h_{n}.png",r,n,12 if n!='Attack' else 9,(0,-.2,.95),5.6,az,14 if n!='Attack' else 50,360,380,6 if n!='Attack' else 5)
        if mode=='export':
            ac.save("art-units","Hunter"); ac.export_fbx("Hunter",r,o); ac.verify("Hunter")
