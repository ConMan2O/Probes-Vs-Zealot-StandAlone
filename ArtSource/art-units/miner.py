"""Miner / MinerElite: skeleton and clips. The model itself is in miner_geo.py.
blender -b -P miner.py -- [elite] geo|bake|anim|export"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from unit import *
EL='elite' in sys.argv; S0=1.0
from miner_geo import geo as _geo, RC      # RC = drum axle height
geo=lambda el=None: _geo(EL if el is None else el)
def bones(el):
    q='_L' if el else ''; X=.120 if el else 0
    return {'Root':((0,0,0),(0,0,.12),None),'Body':((0,0,.18),(0,0,.30),'Root'),'Core':((0,-.249,.318),(0,-.249,.38),'Body'),'Chest':((0,0,.27),(0,-.08,.27),'Body',False),'Muzzle':((0,-.62,.185),(0,-.70,.185),'Body',False),
      'Cargo':((0,.262,.212),(0,.262,.33),'Body'),'Skid_L':((.30,0,.20),(.40,0,.20),'Body'),'RollF_L':((.385,-.262,RC),(.485,-.262,RC),'Skid_L'),'RollB_L':((.385,.262,RC),(.485,.262,RC),'Skid_L'),
      'Arm'+q:((X,-.30,.185),(X,-.42,.185),'Body'),'Drill'+q:((X,-.452,.185),(X,-.60,.185),'Arm'+q)}
BONES=bones(EL); SIDE=('_L','_R') if EL else ('',)
def spin(P,t,n):
    for q in SIDE: P.rot('Drill'+q,0,(-360 if q=='_R' else 360)*n*t,0)
def roll(P,t,n):
    for b in('RollF_L','RollF_R','RollB_L','RollB_R'): P.rot(b,360*n*t,0,0)
def idle(P,t,f):
    a=2*pi*t; P.loc('Body',0,0,.004+.004*sin(a)); spin(P,t,0); w=ac.spline(t,[(0,0),(.2,1),(.4,1),(.6,-1),(.8,-1),(1,0)])
    for i,q in enumerate(SIDE): P.rot('Arm'+q,-3+2.5*sin(a+i),0,5*w)
    P.scale('Core',1+.05*sin(a))
def move(P,t,f):
    a=2*pi*t; P.loc('Body',0,0,.005+.004*sin(2*a)); P.rot('Body',.8*sin(2*a+.6),.7*sin(a),0); roll(P,t,1); spin(P,t,0)
    for q in SIDE: P.rot('Arm'+q,-11+1.5*sin(2*a),0,0)
    P.rot('Cargo',1.5*sin(2*a+1),1.5*sin(a),0)
def work(P,t,f):
    # brace, then lean the cutter in twice per loop while it spins
    a=2*pi*t; p=max(0,sin(2*a)); j=sin(f*2.4); P.loc('Body',.003*j,-.035*p,.004+.002*j); P.rot('Body',1.2*p,.6*j,2*sin(a)); spin(P,t,4)
    for i,q in enumerate(SIDE): e=max(0,sin(2*a+(pi if i else 0))) if EL else p; P.rot('Arm'+q,-5+9*sin(a+(pi if i else 0))+1.2*j,0,4*cos(a)); P.loc('Arm'+q,0,-.035*e,0)
    P.scale('Core',1.05+.08*p); P.rot('Cargo',1.5*j,1.2*j,0)
def death(P,t,f):
    C=lambda *k:ac.curve(f,list(k)); P.loc('Body',C((0,0),(12,.06),(28,.07)),C((0,0),(12,.06),(28,.07)),C((0,0),(5,.17,'out'),(12,.088,'in'),(15,.092,'out'),(18,.062,'in'),(28,.062)))
    P.rot('Body',C((0,0),(5,-14,'out'),(12,5),(18,3),(28,3)),C((0,0),(5,9),(12,-9),(15,-5),(18,-7),(28,-7)),C((0,0),(12,26),(18,30,'out'),(28,30))); spin(P,C((0,0),(20,1,'out')),2)
    for q in SIDE: P.rot('Arm'+q,C((0,0),(5,-22),(12,4),(28,4)),0,C((0,0),(12,14),(28,16)))
    P.rot('Skid_L',0,C((4,0),(12,-10),(28,-9)),0); P.loc('Skid_L',C((4,0),(12,.03),(28,.03)),0,0); P.scale('Core',C((0,1),(4,1.4),(9,.5),(12,1.1),(18,.3),(28,.05)))
    k=C((4,0),(11,1,'out'),(28,1)); P.loc('Cargo',0,.03*k,.05*sin(pi*min(1,k))); P.rot('Cargo',-20*k,14*k,0); P.scale('Cargo',C((12,1),(26,.75)))
def ride(P,t,f):
    """parked on a seat (origin = Seat bone): shrunk to the seat, wings drawn in under the deck, cutter raised"""
    a=2*pi*t; P.scale('Root',.47); P.loc('Body',0,.03,-.002+.005*max(0,sin(4*a))); P.rot('Body',1.0*sin(2*a),1.2*sin(a),0); spin(P,t,0)
    for q in SIDE: P.rot('Arm'+q,-62+2*sin(4*a),0,0); P.loc('Arm'+q,0,.05,.05); P.scale('Arm'+q,.8)
    symloc(P,'Skid',-.135,0,.015)
CLIPS=[('Idle',60,idle,True),('Move',16,move,True),('Work',30,work,True),('Death',28,death,False),('Ride',60,ride,True)]
if __name__=='__main__':
    N="MinerElite" if EL else "Miner"
    run(N,geo,BONES,CLIPS,(0,-.06,.17),1.9,size=2048,sheets=(('Move',35,30,3),('Work',50,25,3),('Death',35,35,6),('Ride',35,30,3)))
