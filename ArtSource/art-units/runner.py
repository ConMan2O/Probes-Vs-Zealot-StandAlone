"""Runner: hovering builder drone"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from unit import *; import nightout
SC=(__import__('tempfile').gettempdir().replace(chr(92),'/')+"/nightfall/scratchpad/night-probe/"); S0=1.19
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
    """4 s: hovers, looks left and right with quick head turns, tests one hand, then the other"""
    a=2*pi*t; K=lambda *k:ac.curve(t,[(0,0),*k,(1,0)]); rotors(P,t,12)
    look=K((.08,0),(.14,20,'out'),(.20,17),(.33,20),(.39,-24,'out'),(.46,-20),(.60,-24),(.66,6,'out'),(.80,3),(.86,0)); nod=K((.10,0),(.16,7,'out'),(.30,4),(.38,-3),(.44,9,'out'),(.58,6),(.68,0))
    tl=K((.16,0),(.22,1,'out'),(.36,1),(.42,0)); tr=K((.46,0),(.52,1,'out'),(.66,1),(.72,0)); dip=K((.70,0),(.76,1),(.84,0))
    P.loc('Body',.006*sin(a),0,.014*sin(2*a)-.012*dip); P.rot('Body',1.4*sin(2*a+1)+2.5*dip,1.8*sin(a)-1.5*(tl-tr),.18*look); P.rot('Eye',nod+1.5*sin(4*a),0,look)
    for s,o,w in(('L',0,tl),('R',1.3,tr)):
        k=w*sin(2*pi*t*22); hand(P,s,(.205+.01*sin(a+o)-.045*w,-.445+.012*sin(a+o)-.015*w,.315+.012*sin(2*a+o)+.070*w),4*sin(a+o)-18*w,5*sin(a+o)-22*w)
        claws(P,8+5*sin(2*a+o)+w*(14+15*k),s)
    tick=K((.12,0),(.14,1,'out'),(.20,0),(.37,0),(.39,1,'out'),(.46,0),(.64,0),(.66,-1,'out'),(.73,0))
    sym(P,'Pod',2*sin(2*a)+5*dip,3*sin(a+.7)); sym(P,'Shell',0,-1.5-1.5*sin(2*a)-3*dip); sym(P,'Fin',0,3*sin(2*a+.6)+4*dip); P.rot('Antenna',4*sin(2*a-.8)-9*tick,3*sin(4*a)+7*tick); P.scale('Core',1+.09*sin(4*a))
def move(P,t,f):
    """1 s: leans in, arms trail in the slipstream one after the other, tail blades steer"""
    a=2*pi*t; rotors(P,t,5); P.loc('Body',.005*sin(a),0,.009*sin(2*a)); P.rot('Body',17+1.3*sin(2*a),1.8*sin(a),0); P.rot('Eye',-13-1.0*sin(2*a),-1.4*sin(a),3*sin(a+.6))
    for s,o in(('L',0),('R',pi)): hand(P,s,(.225+.010*sin(a+o),.02+.018*sin(a+o),.215+.014*sin(a+o+.9)),-6,62+6*sin(a+o-.5),(.9,-.6,.2))
    claws(P,-6+2*sin(2*a)); sym(P,'Pod',20+2.5*sin(2*a+.5),2*sin(a)); sym(P,'Shell',0,-1+sin(2*a)); sym(P,'Fin',10+3*sin(2*a+1),6+3*sin(a)); P.rot('Antenna',22+6*sin(2*a-1),4*sin(a-.6)); P.scale('Core',1.06+.03*sin(2*a))
def work(P,t,f):
    """1.3 s: one hand holds, the other welds in three strokes, then they swap"""
    a=2*pi*t; rotors(P,t,8); sw=.5+.5*tanh(3.2*sin(a))/tanh(3.2); P.loc('Body',.018*(2*sw-1),-.02+.008*sin(2*a),.02+.007*sin(4*a)); P.rot('Body',10+1.5*sin(2*a),3*(2*sw-1),5*(1-2*sw)); P.rot('Eye',13+2*sin(6*a),0,11*(2*sw-1))
    for s,w in(('L',sw),('R',1-sw)):
        u=sin(6*a)*w; v=cos(6*a)*w; hand(P,s,(.165-.050*w+.030*u,-.470-.030*w+.016*v,.375-.075*w+.022*v),-10-10*w+7*u,8+26*w+6*v); claws(P,26-16*w+8*w*sin(12*a),s)
    sym(P,'Shell',0,-9-2.5*sin(2*a)); sym(P,'Pod',-4+2.5*sin(2*a),2*(2*sw-1)); P.rot('Antenna',-6+5*sin(4*a),5*(2*sw-1)); P.scale('Core',1.08+.09*sin(6*a)); sym(P,'Fin',0,10+3*sin(2*a))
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
CLIPS=[('Idle',120,idle,True),('Move',30,move,True),('Build',40,work,True),('Hit',9,hit,False),('Cast',22,cast,False),('Death',36,death,False),('Spawn',26,spawn,False),('Ride',60,ride,True)]
CLIPS=[(n,k,sized(fn),lp) for n,k,fn,lp in CLIPS]
def portrait(ob,arm,name):
    """512 three quarter view on a clear background, lit like the unit icons, drawn from the full procedural paint"""
    import numpy as np; from mathutils import Vector
    ac.use(arm,'Idle',0); s=bpy.context.scene; ac.cycles(160); s.cycles.use_denoising=True; s.render.film_transparent=True; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.55; keep=[]
    w=bpy.data.worlds.new('P'); old=s.world; s.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.42,.55,.68,1); b.inputs[1].default_value=.55
    az,el=-34,24
    def sun(a,e,p,c,ang=5):
        l=bpy.data.lights.new('P','SUN'); l.energy=p; l.color=c; l.angle=radians(ang); o=bpy.data.objects.new('P',l); bpy.context.collection.objects.link(o); keep.append(o); d=Vector((sin(radians(a))*cos(radians(e)),-cos(radians(a))*cos(radians(e)),sin(radians(e)))); o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    sun(az+48,46,4.2,(1,.95,.88)); sun(az+200,28,2.6,(.55,.82,1),3); sun(az+140,12,1.5,(.3,.85,1),3); sun(az-60,14,.9,(.6,.78,1))
    d=Vector((sin(radians(az))*cos(radians(el)),-cos(radians(az))*cos(radians(el)),sin(radians(el)))); q=d.to_track_quat('Z','Y'); X,Y=q@Vector((1,0,0)),q@Vector((0,1,0)); ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); V=[ob.matrix_world@v.co for v in ev.to_mesh().vertices]
    u=[p.dot(X) for p in V]; v=[p.dot(Y) for p in V]; c=bpy.data.cameras.new('P'); c.lens=70; o=bpy.data.objects.new('P',c); bpy.context.collection.objects.link(o); keep.append(o); s.camera=o; o.rotation_euler=q.to_euler(); size=max(max(u)-min(u),max(v)-min(v))/.94; c.type='ORTHO'; c.ortho_scale=size; o.location=X*(max(u)+min(u))/2+Y*(max(v)+min(v))/2+d*20
    out=os.path.dirname(ac.RES)+'/../Resources/Portraits/'+name+'.png'; t=SC+name+'_p.png'; s.render.resolution_x=s.render.resolution_y=1024; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.render.filepath=t; bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(t); im.colorspace_settings.name='Non-Color'; im.alpha_mode='CHANNEL_PACKED'; a=np.empty(1024*1024*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(1024,1024,4); al=a[...,3:]; k=np.concatenate([a[...,:3]*al,al],2).reshape(512,2,512,2,4).mean((1,3)); k[...,:3]/=np.maximum(k[...,3:],1e-4); os.remove(t)
    ac.write_png(os.path.normpath(out),ac._u8(k)); print('PORTRAIT',os.path.normpath(out))
    for x in keep: bpy.data.objects.remove(x)
    s.world=old; s.render.film_transparent=False; s.view_settings.exposure=0; s.render.image_settings.color_mode='RGB'
def skin(id,mode):
    """blender -b -P runner.py -- <skin id|Base> look|make|portrait     make = portrait, 1024 bake, export"""
    base=id=='Base'; name='Runner' if base else 'Runner_'+id; o=geo(None if base else id); r=ac.rig(o,BONES,name)
    for n,fr,fn,lp in CLIPS: ac.action(r,n,fr,fn,lp)
    if mode!='look': portrait(o,r,name)
    if mode=='make':
        r.animation_data.action=None
        for pb in r.pose.bones: pb.matrix_basis.identity()
        bpy.context.view_layer.update(); ac.bake(o,name,1024); ac.export_fbx(name,r,o)
    ac.use(r,'Idle',0); c=(0,.05,.62); ac.tiles(SC+name.lower()+'_look.png',[(c,2.7,35,30),(c,2.7,155,35),(c,2.7,0,53),(c,2.7,-90,8)],560,560,4)
if len(sys.argv)>1 and sys.argv[-1] in('look','make','portrait'): skin(*sys.argv[-2:])
else: run("Runner",geo,BONES,CLIPS,(0,0,.60),3.0,size=4096,close=[((0,-.1,.62),1.6,30,22),((0,.05,.62),1.7,155,30)],sheets=(('Idle',35,20,6),('Move',90,8,6),('Build',35,25,6),('Cast',25,25,6),('Death',35,25,12),('Spawn',30,20,6),('Hit',35,20,9),('Ride',35,30,6)))
