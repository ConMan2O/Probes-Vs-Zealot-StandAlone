"""MercMech (Strider): tall four-legged gun walker. Skeleton and clips; the model is in mech_geo.py. blender -b -P mech.py -- geo|bake|anim|export"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from unit import *
from mathutils import Vector
LEG={'F':((.30,-.27,1.08),(.62,-.50,1.40),(.80,-.70,.17)),'B':((.30,.27,1.08),(.62,.50,1.40),(.80,.70,.17))}
GUN=(0,-.38,1.02)
from mech_geo import geo
BONES={'Root':((0,0,0),(0,0,.2),None),'Hips':((0,0,1.0),(0,0,1.12),'Root'),'Chest':((0,0,1.14),(0,0,1.45),'Hips'),'Core':((0,-.05,1.545),(0,-.05,1.65),'Chest'),'Head':((0,-.38,1.40),(0,-.52,1.40),'Chest'),'Halo':((0,.42,1.44),(0,.42,1.80),'Chest'),
 'Gun':((0,-.27,1.03),(0,-.45,1.03),'Chest'),'Barrels':((0,-.54,GUN[2]),(0,-.70,GUN[2]),'Gun'),'Muzzle':((0,-1.20,GUN[2]),(0,-1.30,GUN[2]),'Gun',False)}
for q,(h,n,a) in LEG.items(): BONES['Thigh'+q+'_L']=(h,n,'Hips'); BONES['Shin'+q+'_L']=(n,a,'Thigh'+q+'_L'); BONES['Foot'+q+'_L']=(a,(a[0],a[1],.03),'Shin'+q+'_L')
def foot(P,q,s,dx=0,dy=0,dz=0,tilt=0):
    x=1 if s=='L' else -1; h,n,a=LEG[q]; sg=-1 if q=='F' else 1; w=Vector((.55*x,sg*.40,1)); P.ik(f'Thigh{q}_{s}',f'Shin{q}_{s}',f'Foot{q}_{s}',((a[0]+dx)*x,a[1]+dy,a[2]+dz),w,(tilt,0,0),w)
def feet(P,**k): [foot(P,q,s,**k) for q in'FB' for s in'LR']
def idle(P,t,f):
    a=2*pi*t; P.loc('Hips',.012*sin(a),0,-.02+.014*sin(2*a)); P.rot('Hips',.8*sin(2*a+.5),1.0*sin(a),0); y=ac.spline(t,[(0,0),(.2,1),(.42,1),(.62,-1),(.82,-1),(1,0)]); P.rot('Chest',0,0,13*y); P.rot('Head',2*sin(a),0,9*y); P.rot('Gun',2+1.5*sin(2*a),0,0); P.rot('Halo',2*sin(2*a),0,0); P.scale('Core',1+.12*sin(2*a)); feet(P)
VM=3.35; FM=18
def move(P,t,f):
    a=2*pi*t; TT=FM/30; s=.5; L=VM*TT*s; v=VM*TT; P.loc('Hips',.012*sin(a),0,-.05-.028*cos(2*a-.9)); P.rot('Hips',4+1.6*sin(2*a),2.2*sin(a),2*cos(a)); P.rot('Chest',1.2*sin(2*a-.7),-1.4*sin(a),-2*cos(a)); P.rot('Gun',-3+2.5*sin(2*a-1),0,0); P.rot('Halo',4*sin(2*a-1.2),0,0); P.rot('Head',-3,0,0)
    for q in'FB':
        for sd in'LR':
            o=0 if (q,sd) in(('F','L'),('B','R')) else .5; p=(t+o+(.04 if q=='B' else 0))%1; c=.02 if q=='F' else -.02
            if p<s: y,z,tl=c-L/2+v*p,0,0
            else: y,z,tl=ac.spline(p,[(s,(c+L/2,0.,0.)),(.62,(c+L*.45,.15,20.)),(.78,(c-.05,.25,6.)),(.92,(c-L*.52,.09,-9.)),(1,(c-L/2,0.,0.))],tan={0:(v,.5,60),4:(v,-.5,40)}); z=max(z,0)
            foot(P,q,sd,0,y,z,tl)
def attack(P,t,f):
    r=max(ac.curve(f,[(b-.01,0),(b+.4,1),(b+2.6,0)]) if f>=b else 0 for b in(2,5,8)); u=ac.curve(f,[(0,.3),(2,1),(10,1),(16,0)]); P.loc('Hips',0,.05*r+.02*u,-.05*u); P.rot('Hips',-3*r,0,0); P.rot('Chest',-3.5*r+1*u,0,1.2*r*(1 if int(f/3)%2 else -1)); P.loc('Gun',0,.09*r,0); P.rot('Gun',-3*r,0,0); P.rot('Barrels',0,ac.curve(f,[(0,0),(10,360),(16,480,'out')]),0); P.rot('Halo',7*r,0,0); P.rot('Head',2*r,0,0); P.scale('Core',1+.5*r); feet(P)
def death(P,t,f):
    C=lambda *k:ac.curve(f,list(k)); hz=C((0,-.02),(4,.05,'out'),(8,.03),(16,-.42,'in'),(19,-.38,'out'),(26,-.72,'in'),(29,-.695,'out'),(32,-.72),(44,-.72)); P.loc('Hips',C((0,0),(16,.05),(26,.12),(44,.12)),C((0,0),(4,.10),(26,-.05),(44,-.05)),hz)
    P.rot('Hips',C((0,0),(4,-9,'out'),(16,12,'in'),(26,5),(44,5)),C((0,0),(6,5),(16,-6),(26,11,'in'),(29,8),(32,10),(44,10)),0); P.rot('Chest',C((0,0),(4,-7),(16,8),(26,2),(44,2)),0,C((0,0),(4,8),(16,-14),(26,-20),(44,-20))); P.rot('Gun',C((0,0),(4,-14),(16,6),(26,-7),(44,-7)),0,0); P.rot('Barrels',0,C((0,0),(30,300,'out'),(44,310)),0); P.rot('Head',C((0,0),(8,-10),(26,18),(44,18)),0,0); P.rot('Halo',C((0,0),(4,-10),(16,16),(26,-18,'in'),(30,-12),(44,-14)),0,0); P.scale('Core',C((0,1),(5,1.7),(14,.7),(26,.1),(44,.1)))
    k=C((6,0),(16,.6,'in'),(26,1),(44,1)); lift=sin(pi*min(1,max(0,(f-6)/12)))*.05
    foot(P,'F','L',.30*k,-.16*k,lift); foot(P,'F','R',.22*k,-.26*k,lift); foot(P,'B','L',.26*k,.18*k,0); foot(P,'B','R',.34*k,.10*k,lift)
def qa(r,o):
    pts=[]
    for f in range(FM+1): ac.use(r,'Move',f); pts.append(tuple(r.pose.bones['FootF_L'].head))
    print('SLIDE speed m/s',[round((b[1]-a[1])*30,2) for a,b in zip(pts[:9],pts[1:])])
if __name__=='__main__':
    c=(0,-.15,.95); run("MercMech",geo,BONES,[('Idle',90,idle,True),('Move',FM,move,True),('Attack',16,attack,False),('Death',44,death,False)],c,4.6,size=2048,close=[((0,-.2,1.25),2.6,35,22),((0,.1,1.2),2.8,150,30)],qa=qa,sheets=(('Idle',35,20,6),('Move',90,8,9),('Attack',50,18,6),('Death',40,22,12)))
