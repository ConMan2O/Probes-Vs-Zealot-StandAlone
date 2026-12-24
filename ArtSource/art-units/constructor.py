"""Constructor: heavy-drill rig that plants automated mines: skeleton and clips. The model itself is in constructor_geo.py."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from unit import *
from constructor_geo import geo
BONES={'Root':((0,0,0),(0,0,.12),None),'Body':((0,0,.48),(0,0,.62),'Root'),'Core':((0,0,.568),(0,0,.64),'Body'),'Chest':((0,0,.48),(0,-.08,.48),'Body',False),'Muzzle':((0,0,.12),(0,0,.04),'Drill',False),'Drill':((0,0,.60),(0,0,.40),'Body'),'Head':((0,-.22,.50),(0,-.33,.50),'Body'),'Cargo':((0,.25,.50),(0,.35,.50),'Body'),
 'PadF_L':((.165,-.154,.46),(.30,-.27,.33),'Body'),'PadB_L':((.165,.154,.46),(.30,.27,.33),'Body')}
def pads(P,x,y): [sym(P,b,x,y) for b in('PadF','PadB')]
def idle(P,t,f):
    a=2*pi*t; P.loc('Body',0,0,.014*sin(a)); P.rot('Body',1.4*sin(a+1),1.6*sin(a),0); P.rot('Head',3*sin(a),0,16*ac.spline(t,[(0,0),(.2,1),(.4,1),(.6,-1),(.8,-1),(1,0)])); pads(P,2*sin(a+.6),3*sin(a)); P.rot('Drill',0,0,120*t); P.scale('Core',1+.05*sin(2*a))
def move(P,t,f):
    a=2*pi*t; P.loc('Body',0,0,.03+.010*sin(2*a)); P.rot('Body',17+1.5*sin(2*a),2.5*sin(a),0); P.rot('Head',-12,0,0); pads(P,16+3*sin(2*a+.5),0); P.loc('Drill',0,0,.06); P.rot('Drill',0,0,120*t); P.rot('Cargo',2*sin(2*a),0,0)
def build(P,t,f):
    # plunges the auger into the ground and shudders; loops
    a=2*pi*t; d=.5-.5*cos(a); j=sin(f*2.5)*d; P.loc('Body',.004*j,0,-.10-.02*d+.004*j); P.rot('Body',1.2*j,1.2*cos(f*2.1)*d,3*sin(a)); P.loc('Drill',0,0,-.06-.12*d); P.rot('Drill',0,0,360*4*t); pads(P,0,-14-4*d); P.rot('Head',20+3*j,0,0); P.scale('Core',1+.12*d); P.rot('Cargo',2*j,0,0)
def death(P,t,f):
    C=lambda *k:ac.curve(f,list(k)); P.loc('Body',C((0,0),(12,-.08),(28,-.11)),C((0,0),(12,.06),(28,.08)),C((0,0),(4,.12,'out'),(12,-.150,'in'),(15,-.11,'out'),(18,-.185,'in'),(28,-.185))); P.rot('Body',C((0,0),(4,-16,'out'),(12,18),(18,12),(28,12)),C((0,0),(4,-8),(12,30),(15,20),(18,26),(28,26)),C((0,0),(12,-80),(18,-96,'out'),(28,-98)))
    P.loc('Drill',0,0,C((0,0),(6,.10),(14,.19),(28,.19))); P.rot('Drill',0,0,C((0,0),(22,420,'out'),(28,425))); P.rot('Head',C((0,0),(4,-20),(14,26),(28,30)),0,0); P.scale('Core',C((0,1),(4,1.2),(18,1),(28,1))); P.rot('PadF_L',0,C((4,0),(12,-46),(28,-42))); P.rot('PadB_R',0,C((4,0),(12,40),(28,38))); P.rot('PadB_L',0,C((4,0),(12,-46),(28,-42))); k=C((5,0),(12,1),(28,1)); P.loc('Cargo',0,.05*k,-.03*k); P.rot('Cargo',-30*k,18*k,0)
if __name__=='__main__': run("Constructor",geo,BONES,[('Idle',60,idle,True),('Move',16,move,True),('Build',30,build,True),('Death',28,death,False)],(0,0,.42),2.1,size=2048,sheets=(('Idle',35,25,6),('Move',90,10,6),('Build',35,20,6),('Death',35,30,6)))
