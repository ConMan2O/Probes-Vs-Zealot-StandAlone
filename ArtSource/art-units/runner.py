"""Runner: hovering builder drone"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from unit import *
S0=1.19
P0,T,H,D,S,X,G='porcelain','teal','hull','dark_metal','steel','titanium','gold'
A,B,C=(.150,-.170,.430),(.285,-.255,.365),(.205,-.455,.315)       # shoulder, elbow, wrist
POD=(.332,.110,.470)
import grim
from runner_geo import geo
Q=lambda p:tuple(c*S0 for c in p)
def cl(i):
    a=radians((90,210,330)[i]); return lambda y,z:(C[0]+z*sin(a),C[1]+y,C[2]+z*cos(a))
BONES={'Root':((0,0,0),(0,0,.15),None),'Body':((0,0,.47),(0,0,.62),'Root'),'Core':((0,-.01,.664),(0,-.01,.75),'Body'),'Chest':((0,0,.47),(0,-.1,.47),'Body',False),'Eye':((0,-.21,.475),(0,-.33,.475),'Body'),'Muzzle':((0,-.60,.32),(0,-.70,.30),'Body',False),
 'Shell_L':((.05,0,.625),(.15,0,.60),'Body'),'Pod_L':((.20,.10,.47),(.33,.11,.47),'Body'),'Rotor_L':(POD,(POD[0],POD[1],POD[2]+.08),'Pod_L'),'Fin_L':((.105,.150,.61),(.30,.33,.70),'Body'),'Antenna':((.05,.20,.63),(.065,.31,.79),'Body'),
 'ArmA_L':(A,B,'Body'),'ArmB_L':(B,C,'ArmA_L'),'Hand_L':(C,(C[0],C[1]-.05,C[2]),'ArmB_L')}
for i in range(3): BONES[f'Claw{i+1}_L']=(cl(i)(-.022,.026),cl(i)(-.11,.03),'Hand_L')
BONES={b:(Q(d[0]),Q(d[1]),*d[2:]) for b,d in BONES.items()}
def claws(P,o,s='LR',ph=0):
    for q in s:
        sg=1 if q=='L' else -1
        for i,a in enumerate((90,210,330)): r=radians(a); P.rot(f'Claw{i+1}_{q}',-o*cos(r),0,sg*o*sin(r)*1)    # hinge outward around the palm
def hand(P,s,p,yaw=0,pitch=0,pole=(.8,.3,.35)):
    sx=1 if s=='L' else -1; P.ik('ArmA_'+s,'ArmB_'+s,'Hand_'+s,(p[0]*sx*S0,p[1]*S0,p[2]*S0),(pole[0]*sx,pole[1],pole[2]),(pitch,0,yaw*sx),rest_pole=(.8*sx,.3,.35))
def rotors(P,t,n): P.rot('Rotor_L',0,0,360*n*t); P.rot('Rotor_R',0,0,-360*n*t)
def idle(P,t,f):
    a=2*pi*t; rotors(P,t,9); P.loc('Body',0,0,.012*sin(a)); P.rot('Body',1.2*sin(a+1),1.4*sin(a),0); P.rot('Eye',4*sin(a+.5),0,14*ac.spline(t,[(0,0),(.18,1),(.38,1),(.55,-1),(.78,-.9),(1,0)]))
    for s,o in(('L',0),('R',1.3)): hand(P,s,(.205+.01*sin(a+o),-.445+.014*sin(a+o),.315+.016*sin(a*2+o)),4*sin(a+o),5*sin(a+o))
    claws(P,8+8*sin(2*a)); sym(P,'Pod',2*sin(a),3*sin(a+.7)); sym(P,'Shell',0,-1.5-1.5*sin(a)); P.rot('Antenna',5*sin(a-.8),4*sin(2*a)); P.scale('Core',1+.08*sin(2*a))
def move(P,t,f):
    a=2*pi*t; rotors(P,t,4); P.loc('Body',0,0,.006*sin(a)); P.rot('Body',17+1.2*sin(a),0,0); P.rot('Eye',-13,0,0)
    for s,o in(('L',0),('R',pi*.6)): hand(P,s,(.225+.008*sin(a+o),.02+.012*sin(a+o),.215+.010*sin(a+o+.8)),-6,62+4*sin(a+o),(.9,-.6,.2))
    claws(P,-6); sym(P,'Pod',20+2*sin(a),0); sym(P,'Shell',0,0); sym(P,'Fin',10+3*sin(a),6); P.rot('Antenna',22+5*sin(2*a),0); P.scale('Core',1.05)
def work(P,t,f):
    a=2*pi*t; rotors(P,t,6); P.loc('Body',.008*sin(a),-.02,.02+.006*sin(2*a)); P.rot('Body',9+1.5*sin(a),2*sin(a),3*sin(a)); P.rot('Eye',12+2*sin(2*a),0,8*sin(a))
    for s,o in(('L',0),('R',pi)): hand(P,s,(.150+.045*sin(a+o),-.485+.022*cos(a*2+o),.330+.045*cos(a+o)),-14+8*sin(a+o),16+8*cos(a+o))
    claws(P,24+5*sin(3*a)); sym(P,'Shell',0,-10-2*sin(2*a)); sym(P,'Pod',-3+2*sin(a),0); P.rot('Antenna',-6+4*sin(3*a),0); P.scale('Core',1.08+.07*sin(3*a)); sym(P,'Fin',0,10)
def hit(P,t,f):
    k=ac.curve(f,[(0,0),(2,1,'out'),(9,0)]); j=k*sin(f*2.3); rotors(P,t,1); P.loc('Body',0,.10*k,-.03*k); P.rot('Body',-20*k,14*j,10*k)
    P.rot('Eye',-8*k,0,-10*k); [hand(P,s,(.205+.07*k,-.445+.05*k,.315+.09*k),20*k,-25*k) for s in'LR']; claws(P,8+30*k); sym(P,'Shell',0,-12*k); sym(P,'Pod',-14*k,10*k); P.rot('Antenna',-30*k)
def cast(P,t,f):
    g=ac.curve(f,[(0,0),(6,1),(9,0,'in')]); o=ac.curve(f,[(6,0),(9,1,'out'),(14,1),(22,0)]); rotors(P,t,3); P.loc('Body',0,0,-.05*g+.09*o); P.rot('Body',12*g-14*o,0,0)
    for s in'LR': hand(P,s,ac.spline(f,[(0,(.205,-.445,.315)),(6,(.10,-.36,.36)),(9.5,(.40,-.42,.46)),(14,(.40,-.41,.46)),(22,(.205,-.445,.315))]),40*o,-30*o)
    claws(P,8-12*g+42*o); sym(P,'Shell',0,6*g-34*o); symloc(P,'Shell',.03*o,0,.02*o); sym(P,'Pod',0,-16*o+8*g); P.scale('Core',1-.25*g+.32*o); P.rot('Eye',-10*o); sym(P,'Fin',-10*o,22*o); P.rot('Antenna',-20*o)
def death(P,t,f):
    C=lambda *k:ac.curve(f,list(k)); z=C((0,0),(5,.10,'out'),(17,-.20,'in'),(20,-.15,'out'),(23,-.272,'in'),(36,-.272)); sp=C((0,0),(5,30),(17,250),(23,285,'out'),(36,290)); rotors(P,1,2.2*C((0,0),(18,1,'out')))
    P.loc('Body',C((0,0),(17,.10),(36,.13)),C((0,0),(6,.12),(36,.16)),z); P.rot('Body',C((0,0),(5,-24,'out'),(17,12),(20,-6),(23,3),(36,2)),C((0,0),(5,12),(17,-18),(20,-6),(23,-9),(36,-9)),sp)
    for s,q in(('L',1),('R',0)): P.rot('ArmA_'+s,C((0,0),(5,-30),(17,-34),(23,-24),(36,-20)),0,0); P.rot('ArmB_'+s,C((0,0),(5,-40),(17,-46),(23,-34),(36,-28)),0,0)
    claws(P,C((0,8),(5,45),(20,20),(36,-10))); k=C((3,0),(17,1),(36,1)); P.rot('Pod_L',C((5,0),(17,-40),(23,-12),(36,-10)),C((5,0),(17,-12),(23,12),(36,14))); P.rot('Pod_R',C((5,0),(17,30),(23,6),(36,6)),C((5,0),(17,20),(23,-10),(36,-8)))
    sym(P,'Shell',0,-34*k); P.loc('Shell_L',.03*k,0,.01*k); P.rot('Eye',C((0,0),(17,-10),(23,24),(36,26))); P.scale('Core',C((0,1),(5,1.25),(12,.5),(15,1.1),(20,.3),(27,.6),(33,.12),(36,.1))); P.rot('Antenna',C((0,0),(17,40),(20,-30),(26,24),(36,18)))
def spawn(P,t,f):
    C=lambda *k:ac.curve(f,list(k)); s=C((0,.04),(9,1.12,'out'),(13,.97),(17,1),(26,1)); rotors(P,t,5); P.scale('Root',s); P.loc('Body',0,0,C((0,.35),(12,-.05),(18,.03),(26,0))); P.rot('Body',C((0,0),(12,10),(26,0)),0,C((0,-300),(14,0,'out'),(26,0)))
    u=C((5,1),(16,0),(26,0)); [hand(P,q,(.205-.09*u,-.445+.20*u,.315+.05*u),0,-70*u) for q in'LR']; claws(P,8+C((12,0),(17,34),(26,0))); sym(P,'Shell',0,C((0,-30),(8,-38),(15,4),(20,0),(26,0))); sym(P,'Pod',0,C((0,70),(6,70),(15,-8),(20,2),(26,0))); P.scale('Core',C((0,1.3),(10,1.25),(20,1),(26,1))); sym(P,'Fin',0,C((0,-40),(15,8),(26,0)))
def ride(P,t,f):
    """seated in a vehicle: belly on the origin (= Seat bone), reclined so the eye clears a windscreen, pods folded up, wings upright, hands in the lap"""
    a=2*pi*t; P.scale('Root',.70); P.loc('Body',0,.085,-.268+.004*max(0,sin(4*a))); P.rot('Body',-32+1.2*sin(2*a),1.5*sin(a),0); P.rot('Eye',26+2*sin(2*a),0,16*ac.spline(t,[(0,0),(.15,1),(.35,1),(.55,-1),(.75,-1),(1,0)])); rotors(P,t,1)
    for s,o in(('L',0),('R',pi)): hand(P,s,(.135,-.085+.006*sin(a+o),.215+.014*sin(a+o)),25,20,(1,-.5,-.2))
    claws(P,-6); sym(P,'Pod',0,-72+1.5*sin(2*a)); symloc(P,'Pod',-.055,0,.0); sym(P,'Fin',104+1.5*sin(2*a)); [P.rot('Fin_'+q,0,0,g*48,add=True) for q,g in(('L',1),('R',-1))]      # sweep back first, then stand up; P.rot('Antenna',26+6*sin(4*a),3*sin(2*a)); P.scale('Core',1+.06*sin(2*a))
def sized(fn):        # clips keep their base-size numbers; offsets are scaled here
    def g(P,t,f):
        loc=type(P).loc; P.loc=lambda b,x=0,y=0,z=0: loc(P,b,x*S0,y*S0,z*S0)
        try: fn(P,t,f)
        finally: del P.loc
    return g
CLIPS=[('Idle',90,idle,True),('Move',24,move,True),('Build',30,work,True),('Hit',9,hit,False),('Cast',22,cast,False),('Death',36,death,False),('Spawn',26,spawn,False),('Ride',60,ride,True)]
CLIPS=[(n,k,sized(fn),lp) for n,k,fn,lp in CLIPS]
run("Runner",geo,BONES,CLIPS,(0,0,.60),3.0,size=4096,close=[((0,-.1,.62),1.6,30,22),((0,.05,.62),1.7,155,30)],sheets=(('Idle',35,20,6),('Move',90,8,6),('Build',35,25,6),('Cast',25,25,6),('Death',35,25,12),('Spawn',30,20,6),('Hit',35,20,9),('Ride',35,30,6)))
