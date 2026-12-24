"""MercLight (Gunner) / MercHeavy (Marksman, Commander): hired infantry. Skeleton and clips; the model is in merc_geo.py. blender -b -P merc.py -- [heavy] geo|bake|anim|export"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from unit import *
from mathutils import Vector
HV='heavy' in sys.argv; S0=1.24 if HV else 1.06
HIP,KNEE,ANK=(.095,0,.555),(.120,-.045,.325),(.130,.030,.095)
SHO,ELB,WRI=(.195,.01,.885),(.265,.045,.700),(.250,-.080,.560)
GUN=(-.075,-.150,.735)                        # grip position at rest; barrel along -Y
FORE=(GUN[0],GUN[1]-(.30 if HV else .20),GUN[2]+.02)
MZ=GUN[1]-(.86 if HV else .47)
import merc_geo
geo=lambda: merc_geo.geo(HV)
Q=lambda p:tuple(c*S0 for c in p)
HT=Vector(WRI)+(Vector(WRI)-Vector(ELB)).normalized()*.10
BONES={'Root':((0,0,0),(0,0,.15),None),'Hips':(Q((0,0,.55)),Q((0,0,.62)),'Root'),'Spine':(Q((0,0,.62)),Q((0,0,.70)),'Hips'),'Chest':(Q((0,0,.70)),Q((0,0,.90)),'Spine'),'Head':(Q((0,0,.96)),Q((0,0,1.10)),'Chest'),'Core':(Q((0,-.15,.852)),Q((0,-.22,.852)),'Chest'),
 'Gun':(Q(GUN),Q((GUN[0],GUN[1]-.2,GUN[2])),'Chest'),'Muzzle':(Q((GUN[0],MZ,GUN[2]+.05)),Q((GUN[0],MZ-.08,GUN[2]+.05)),'Gun',False),
 'Shoulder_L':(Q((.12,.01,.89)),Q((.25,.01,.89)),'Chest'),'UpperArm_L':(Q(SHO),Q(ELB),'Shoulder_L'),'Forearm_L':(Q(ELB),Q(WRI),'UpperArm_L'),'Hand_L':(Q(WRI),Q(HT),'Forearm_L'),
 'Thigh_L':(Q(HIP),Q(KNEE),'Hips'),'Shin_L':(Q(KNEE),Q(ANK),'Thigh_L'),'Foot_L':(Q(ANK),Q((ANK[0],ANK[1]-.115,.03)),'Shin_L'),'Toe_L':(Q((ANK[0],ANK[1]-.095,.02)),Q((ANK[0],ANK[1]-.17,.015)),'Foot_L')}
if HV: BONES['Flag']=(Q((-.105,.225,1.29)),Q((-.03,.36,1.24)),'Chest')
def foot(P,s,b,pitch=0,yaw=0,knee=(0,-1,0)):
    sx=1 if s=='L' else -1; q=ac.Euler([radians(pitch),0,radians(yaw*sx)],'XYZ').to_matrix(); off=Vector((0,.095,.075))*S0; a=Vector((b[0]*sx,b[1],b[2]+.02))*S0+q@off
    P.ik('Thigh_'+s,'Shin_'+s,'Foot_'+s,a,(knee[0]*sx,knee[1],knee[2]),(pitch,0,yaw*sx)); P.rot('Toe_'+s,-max(0,min(pitch,55))*max(0,1-b[2]*8))
def hold(P,off=(0,0,0),rot=(0,0,0),fore=1):
    """aim the gun (offset/rotation relative to chest), then IK both hands to its grips"""
    P.loc('Gun',*[c*S0 for c in off]); P.rot('Gun',*rot); r=P.point('Gun',Q((GUN[0],GUN[1]+.035,GUN[2]-.055))); P.ik('UpperArm_R','Forearm_R','Hand_R',r,(-.9,.5,-.6),None,(-.6,.8,0))
    if fore: l=P.point('Gun',Q((FORE[0]+.02,FORE[1]+.05,FORE[2]-.055))); P.ik('UpperArm_L','Forearm_L','Hand_L',l,(.9,.2,-.8),None,(.6,.8,0))
ST=((('L'),(.135,-.165,0),6),(('R'),(.150,.06,0),26))
def feet(P):
    for s,b,y in ST: foot(P,s,b,0,y,(.2,-1,0))
READY=dict(off=(.045,.02,-.015),rot=(9,0,16)); AIM=dict(off=(.02,-.015,.10),rot=(0,0,12))
def pose(P,lean=5,tw=-12,h=-.035,d=0,b=0): P.loc('Hips',0,d*S0,h*S0); P.rot('Hips',lean*.3,0,tw*.35); P.rot('Spine',lean*.3,0,tw*.3); P.rot('Chest',lean*.4+b,0,tw*.35); P.rot('Head',-lean*.6-b,0,-tw*.8)
def idle(P,t,f):
    a=2*pi*t; pose(P,5,-12+1.5*sin(a+1),-.035+.006*sin(a),0,1.2*sin(a)); P.rot('Head',-3,0,10+24*ac.spline(t,[(0,0),(.18,1),(.38,1),(.55,-.7),(.8,-.6),(1,0)])); feet(P); hold(P,(.045,.02,-.015+.006*sin(a-.4)),(9+1.5*sin(a-.4),0,16)); sym(P,'Shoulder',0,-1.5*sin(a)); P.scale('Core',1+.15*sin(2*a))
    if HV: P.rot('Flag',4*sin(2*a),0,14*sin(a)+6*sin(2*a+1))
VM=3.2; FM=18 if HV else 16
def move(P,t,f):
    a=2*pi*t; TT=FM/30/S0; v=VM*TT; s=.34; y0=-.275; P.loc('Hips',.010*sin(a)*S0,-.01*S0,(-.050-.020*cos(2*(a-2*pi*(s/2+.02))))*S0); P.rot('Hips',9,-3*sin(a),-8*cos(a)); P.rot('Spine',4,1.5*sin(a),5*cos(a)); P.rot('Chest',3,1.5*sin(a),5*cos(a)-8); P.rot('Head',-10,0,6-2*cos(a))
    K=[(s,(y0+v*s,0.,48.)),(.50,(.44,.17,86.)),(.66,(.10,.21,66.)),(.82,(-.24,.14,8.)),(.93,(-.33,.045,-14.)),(1,(y0,0.,0.))]
    for sd,o in(('L',0),('R',.5)):
        p=(t+o)%1
        if p<=s: u=p/s; y,z,pt=y0+v*p,0,48*max(0,(u-.4)/.6)**1.6
        else: y,z,pt=ac.spline(p,K,tan={0:(v,.35,190),5:(v*.75,-.5,50)}); z=max(z,0)
        foot(P,sd,(.095,y,z),pt,5,(.1,-1,0))
    hold(P,(.055+.006*sin(a),.03,-.035+.010*sin(2*a)),(20+3*sin(2*a),0,24+3*cos(a))); sym(P,'Shoulder',4*sin(2*a),-3+2*sin(2*a+.6))
    if HV: P.rot('Flag',10*sin(2*a),0,-24+10*sin(2*a+1))
def attack(P,t,f):
    if HV:   # one heavy rail shot on frame 3
        r=ac.curve(f,[(0,0),(2.4,0),(3.2,1,'out'),(17,0)]); u=ac.curve(f,[(0,.4),(2,1),(9,1),(17,0)])
    else:    # three-round burst on frames 2, 5, 8
        r=max(ac.curve(f,[(b-.01,0),(b+.5,1),(b+3,0)]) if f>=b else 0 for b in(2,5,8)); u=ac.curve(f,[(0,.5),(1.6,1),(10,1),(15,0)])
    k=1 if HV else .45; pose(P,5+3*u-13*r*k,-12+4*u-5*r*k,-.035-.02*u,.055*r*k); feet(P); L=lambda a,b:tuple(x+(y-x)*u for x,y in zip(a,b)); o=L(READY['off'],AIM['off']); q=L(READY['rot'],AIM['rot']); hold(P,(o[0],o[1]+.09*r*k,o[2]+.02*r*k),(q[0]-(13 if HV else 7)*r,0,q[2])); P.scale('Core',1+.6*r); sym(P,'Shoulder',0,-8*r*k)
    if HV: P.rot('Flag',12*r,0,30*r)
def death(P,t,f):
    C=lambda *k:ac.curve(f,list(k)); hz=C((0,-.035),(4,-.01),(13,-.27,'in'),(16,-.26),(25,-.335,'in'),(28,-.315,'out'),(31,-.335),(40,-.335)); pit=C((0,2),(4,-14,'out'),(13,-10),(16,-14),(25,-80,'in'),(28,-76,'out'),(31,-82),(40,-82))
    P.loc('Hips',.02*C((0,0),(13,1))*S0,C((0,0),(4,.06),(13,.06),(25,.12),(40,.12))*S0,hz*S0); P.rot('Hips',pit,C((0,0),(4,8),(25,6),(40,6)),C((0,-4),(4,18),(25,26),(40,26))); P.rot('Spine',C((0,2),(4,-10),(13,14),(25,-2),(40,-1))); P.rot('Chest',C((0,2),(4,-12),(13,16),(25,-3),(28,3),(40,0)),0,C((0,-4),(4,16),(25,6),(40,6))); P.rot('Head',C((0,-3),(4,-20),(13,22),(25,-14),(28,12),(40,4)),0,C((0,10),(25,-20),(40,-26)))
    k=C((3,0),(13,1),(40,1)); g=C((16,0),(25,1,'in'),(40,1))
    for s,b,y in ST: d=1 if s=='L' else .75; foot(P,s,(b[0]+.05*k,b[1]*(1-k)+(-.20*d-.22*g)*k,(.02+.065*g)*k),-28*g,y+8*k,(.55-.2*g,-1,.5+.3*g))
    q=C((3,0),(12,1,'in'),(40,1)); a=C((4,0),(25,1)); P.loc('Gun',(.045+.02*q)*S0,.02*S0,(-.015-.05*q)*S0); gp=-14 if HV else 14; hold(P,(.045+.02*q,.02-.03*g,-.015-.02*q),(9+gp*q+(62-gp)*g,0,16+14*q-4*g),0)
    P.rot('UpperArm_L',C((0,-22),(4,-40),(13,8),(25,-20),(40,-14)),C((0,0),(4,-46),(13,-18),(25,-52),(40,-50)),0); P.rot('Forearm_L',C((0,-46),(4,-30),(13,-8),(40,-12)),0,0); P.scale('Core',C((0,1),(5,1.8),(13,.6),(25,.1),(40,.1)))
    if HV: P.rot('Flag',0,0,C((0,0),(13,-30),(25,-62),(40,-62)))
N="MercHeavy" if HV else "MercLight"
def qa(r,o):
    pts=[]
    for f in range(FM): ac.use(r,'Move',f); pts.append(tuple(r.pose.bones['Toe_L'].head))
    print('SLIDE speed m/s',[round((b[1]-a[1])*30,2) for a,b in zip(pts[:6],pts[1:7])],'z',[round(p[2],3) for p in pts[:7]])
if __name__=='__main__':
    c=(0,-.1*S0,.58*S0); run(N,geo,BONES,[('Idle',90,idle,True),('Move',FM,move,True),('Attack',17 if HV else 15,attack,False),('Death',40,death,False)],c,3.0*S0,size=2048,close=[((0,-.05,.85*S0),1.5*S0,30,20),((0,0,.75*S0),1.8*S0,150,30)],qa=qa,sheets=(('Idle',35,20,6),('Move',90,8,8),('Attack',50,20,6),('Death',50,20,12)))
