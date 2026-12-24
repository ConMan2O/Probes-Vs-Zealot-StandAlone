"""Automated mines: a gas condenser. Dark armour swirls up around a floating vessel, light runs in narrow channels.
make.py picks the two builders up through `import gas`."""
from common import *
import ac,os,sys
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../art-defence'))
import armour          # Kit, stud, clamp_ring: the same field-equipment parts as the defence set
from math import degrees
from mathutils import Vector,Matrix
from buildings import A,B
from theme import *
L=ac.hexlin
# ---- materials: the vessel (dark glass, drifting bright gas) and the restrained channel light
def _gas(N,c):
    l=N.n('ShaderNodeSeparateXYZ'); N.set(l.inputs[0],c['local'])     # three equal sectors: a third of a turn closes the loop, so the drift can be slow
    a=N.m('MULTIPLY',N.m('ARCTAN2',l.outputs[1],l.outputs[0]),3.); q=N.m('MULTIPLY',N.m('SQRT',N.m('ADD',N.m('MULTIPLY',l.outputs[0],l.outputs[0]),N.m('MULTIPLY',l.outputs[1],l.outputs[1]))),.45)
    v=N.n('ShaderNodeCombineXYZ'); N.set(v.inputs[0],N.m('MULTIPLY',q,N.m('COSINE',a))); N.set(v.inputs[1],N.m('MULTIPLY',q,N.m('SINE',a))); N.set(v.inputs[2],l.outputs[2])
    co=N.vm('ADD',v.outputs[0],(3.1,1.7,.6)); w=N.noise(co,5.,3,.55); s=N.n('ShaderNodeSeparateXYZ'); N.set(s.inputs[0],co)
    v=N.n('ShaderNodeCombineXYZ'); N.set(v.inputs[0],N.m('ADD',N.m('MULTIPLY',s.outputs[0],3.2),N.m('MULTIPLY',w,1.6))); N.set(v.inputs[1],N.m('MULTIPLY',s.outputs[1],3.2)); N.set(v.inputs[2],N.m('ADD',N.m('MULTIPLY',s.outputs[2],9.),N.m('MULTIPLY',w,3.)))
    b=N.noise(v.outputs[0],1.3,3,.5); f=N.ramp(b,.34,.72); hot=N.m('MULTIPLY',N.ramp(b,.50,.60),N.ramp(b,.72,.60))
    col=N.mix(hot,N.mix(f,L('062019'),L('0b5f40')),L('239468'))
    return dict(color=col,metal=0.,rough=.12,emis=N.vm('SCALE',N.mix(hot,L('14d880'),L('35e298')),scale=N.m('ADD',.05,N.m('ADD',N.m('MULTIPLY',f,.26),N.m('MULTIPLY',hot,.12)))),height=0.)
ac.CUSTOM['gas']=_gas
ac.CUSTOM['gas_line']=lambda N,c:dict(color=L('0a4a30'),metal=0.,rough=.4,emis=N.vm('SCALE',L('25f590'),scale=.14),height=0.)
ac.CUSTOM['gas_pulse']=lambda N,c:dict(color=L('4fd09a'),metal=0.,rough=.4,emis=N.vm('SCALE',L('9affcf'),scale=.28),height=0.)
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def at(a,r,z,p=2.6):
    """angle 0 = front, 90 = +X. p > 2 fills the square cell a little better than a circle"""
    s,c=sin(radians(a)),cos(radians(a)); q=(abs(s)**p+abs(c)**p)**(-1/p); return (r*s*q,-r*c*q,z)
class Blade:
    """One arm of the swirl: starts low and wide, climbs along its arc and ends as a free point leaning over the vessel."""
    def __init__(s,a0,span,r0,r1,h0,h1,z0,th=.10,lean=.10,p0=2.8,p1=2.,lift=.50):
        s.__dict__.update(a0=a0,span=span,r0=r0,r1=r1,h0=h0,h1=h1,z0=z0,th=th,lean=lean,p0=p0,p1=p1,lift=lift)
    def key(s,t):
        e=ease(t); r=s.r0+(s.r1-s.r0)*t**1.6; h=s.h0+(s.h1-s.h0)*(.45*t+.55*t*t*(1.6-.6*t))
        u=max(0,(t-s.lift)/(1-s.lift)); z=s.z0+(h-.02-s.z0)*u**1.35; w=min(1,(t+.01)/.22)**.8*(1-.86*u**1.2)
        return s.a0+s.span*t,r,h,z,max(.10,w),s.p0+(s.p1-s.p0)*t
    def sect(s,t):
        a,r,h,z,w,p=s.key(t); zb=z+(h-z)*.40; k=s.lean*(.30+.70*t)*(h-z)/(s.h1-s.z0)*1.6
        return a,p,dict(foot=(r-.02*w,z),belly=(r+.012*w,zb),ridge=(r-k-.02*w,h),inridge=(r-k-.052*w,h-.004),inbelly=(r-s.th*w,zb),infoot=(r-s.th*w-.012*w,z))
    def loft(s,k,role,bone,f,t0=0,t1=1,n=26,bevel=.006,detail=False):
        V=[];F=[]; m=0
        for i in range(n+1):
            t=t0+(t1-t0)*i/n; a,p,S=s.sect(t); P=f(S,(i/n),t); m=len(P); V+=[at(a,r,z,p) for r,z in P]
        for i in range(n):
            for j in range(m): q=(j+1)%m; F.append((i*m+j,i*m+q,(i+1)*m+q,(i+1)*m+j))
        F.append(tuple(range(m))[::-1]); F.append(tuple(n*m+j for j in range(m)))
        k.mesh(role,bone,V,F,bevel=bevel,detail=detail)
    def body(s,k,bone,role="slate",low="slate_dark",trim="steel_worn",line="gas_line"):
        """dark spine, armour in separate lengths over it, a worn steel edge, bolts beside every joint"""
        s.loft(k,"black_steel",bone,lambda S,u,t:[(S['foot'][0]-.012,S['foot'][1]),(S['belly'][0]-.010,S['belly'][1]),(S['ridge'][0]-.008,S['ridge'][1]-.012),(S['inridge'][0],S['inridge'][1]-.012),S['inbelly'],S['infoot']],bevel=0,n=12)
        def up(S,u,t):
            b,r,j=S['belly'],S['ridge'],S['inbelly']; return [(b[0]+.006,b[1]+.004),(b[0]+.008,b[1]+.018),(r[0],r[1]-.004),(r[0]-.020,r[1]-.004),(b[0]-.020,b[1]+.004)]
        def dn(S,u,t):
            f,b=S['foot'],S['belly']; return [(f[0]+.004,f[1]+.012*min(1,(b[1]-f[1])*8)),(b[0]+.010,b[1]-.010),(b[0]-.018,b[1]-.010),(f[0]-.020,f[1]+.012*min(1,(b[1]-f[1])*8))]
        for a,b in((.0,.235),(.25,.50),(.515,.74),(.755,1)): s.loft(k,role,bone,up,a,b,n=5,bevel=.005)
        for a,b in((.02,.33),(.345,.62),(.635,.86)): s.loft(k,low,bone,dn,a,b,n=4,bevel=.004)
        s.loft(k,trim,bone,lambda S,u,t:[(S['ridge'][0]+.006,S['ridge'][1]-.014),(S['ridge'][0]+.001,S['ridge'][1]+.007),(S['inridge'][0]-.004,S['inridge'][1]+.007),(S['inridge'][0]-.006,S['inridge'][1]-.014)],0,1,n=14,bevel=0)
        s.slit(k,line,bone,.20,.88)
        for t in(.05,.20,.28,.47,.545,.71):
            a,p,S=s.sect(t); x,z,_,_=s.mark(S,.80); q=Vector(at(a,x,z,p)); armour.stud(k,bone,[q],Vector((q.x,q.y,.25*q.length)).normalized(),.0085)
    def mark(s,S,f=.42):
        b,r=S['belly'],S['ridge']; x,z=b[0]+.008+(r[0]-b[0]-.008)*f,b[1]+.012+(r[1]-b[1]-.012)*f; d=(r[0]-b[0],r[1]-b[1]); m=max(1e-5,(d[0]**2+d[1]**2)**.5); return x,z,d[0]/m,d[1]/m
    def slit(s,k,role,bone,t0,t1,w=.020):
        def q(g,o):
            def f(S,u,t):
                x,z,dx,dz=s.mark(S); h=max(.0015,g*min(1,sin(pi*u)*2.2)); n=(dz,-dx)
                return [(x-dx*h-n[0]*.02,z-dz*h-n[1]*.02),(x-dx*h+n[0]*o,z-dz*h+n[1]*o),(x+dx*h+n[0]*o,z+dz*h+n[1]*o),(x+dx*h-n[0]*.02,z+dz*h-n[1]*.02)]
            return f
        s.loft(k,"char",bone,q(w*.80,.008),t0-.03,min(1,t1+.03),bevel=0,n=14); s.loft(k,role,bone,q(w*.28,.011),t0,t1,bevel=0,n=14)
    def path(s,t):
        a,p,S=s.sect(t); x,z,_,_=s.mark(S); return at(a,x+.004,z,p),a
    def pulse(s,k,bone,t=.2,w=.020):
        """short dash of light that travels along the slit; modelled at t, thin tail behind a full head"""
        def f(S,u,_):
            x,z,dx,dz=s.mark(S); h=w*.62*(.15+.85*u**.7)*(1 if u<.97 else .5); n=(dz,-dx); o=.016
            return [(x-dx*h,z-dz*h),(x-dx*h*.7+n[0]*o,z-dz*h*.7+n[1]*o),(x+dx*h*.7+n[0]*o,z+dz*h*.7+n[1]*o),(x+dx*h,z+dz*h)]
        s.loft(k,"gas_pulse",bone,f,t-.075,t+.02,n=5,bevel=0)
    def frame(s,t):
        p=Vector(s.path(t)[0]); x=(Vector(s.path(t+.01)[0])-Vector(s.path(t-.01)[0])).normalized(); a,q,S=s.sect(t); b=Vector(at(a,S['belly'][0]+.008,S['belly'][1]+.012,q)); u=p-b; n=x.cross(u).normalized(); return p,Matrix((x,n,x.cross(n))).transposed()
    def run(s,P,bone,u,t0=.2,t1=.88):
        o,A0=s.frame(t0); q,A1=s.frame(t0+(t1-t0)*u); e=(A1@A0.transposed()).to_euler('XYZ'); P.loc(bone,*(q-o)); P.rot(bone,*[degrees(x) for x in e]); P.scale(bone,max(.02,min(1,8*u,8*(1-u))))
def comet(k,role,bone,a0,span,r,w,z,h=.012,n=10):
    """arc of light in a ring channel: thin tail, full head"""
    V=[];F=[]
    for i in range(n+1):
        a=radians(a0+span*i/n); q=w*(.12+.88*(i/n)**.8)*(.35 if i==n else 1)*.5
        for rr,zz in((r-q,z),(r+q,z),(r+q,z+h),(r-q,z+h)): V.append((rr*cos(a),rr*sin(a),zz))
    for i in range(n):
        for j in range(4): m=(j+1)%4; F.append((i*4+j,i*4+m,i*4+4+m,i*4+4+j))
    F+=[(3,2,1,0),tuple(n*4+j for j in range(4))]; k.mesh(role,bone,V,F,bevel=0,detail=False)
def plinth(k,a=.475,line=True):
    """bolted footing: dark tub, loose rim plates, one conduit box"""
    k.prism("char",R,cut(a,.16),.07,(0,0,.035),bevel=.014,axis='Z',detail=False); H=armour.Hull([(.045,a-.008,a-.008,.155),(.092,a-.012,a-.012,.155),(.122,a-.055,a-.055,.145)]); H.core(k,"black_steel",R,.012,.008)
    for f in armour.FACE:
        for i in(0,1):
            for u,v in(((0,.5),(.5,1)) if len(f)==1 else((0,1),)): armour.plate(k,"slate_dark" if len(f)==1 else "slate",R,armour.sub(H.f(f,i),u,v),th=.02,gap=.009,cut=.08,bevel=.004,detail=False)
        if len(f)==2: armour.studs(k,R,H.f(f,0),[(.2,.5),(.8,.5)],.004,.010)
    armour.plate(k,"slate_dark",R,H.top(),th=.02,gap=.016,cut=0,bevel=.005)

# ------------------------------------------------------------------ Mine: two arms, one vessel
M1=[Blade(53+180*i,200,.485,.35,.17,.80,.09,th=.10,lean=.15) for i in(0,1)]
def mine_an(ac,arm):
    def b(P,t,n,g):
        P.rot("Core",0,0,120*t)          # only the gas drifts; arms and rings stand still
        for i,q in enumerate("LR"): M1[i].run(P,"Pulse_"+q,(t+.5*i)%1)
    ac.action(arm,"Idle",300,lambda P,t,f:b(P,t,1,0),loop=True); ac.action(arm,"Work",240,lambda P,t,f:b(P,t,1,0),loop=True)
    spawn_death(ac,arm,[("Root",0,'rise'),("Arm_L",.14,(.35,.1,.25)),("Arm_R",.2,(-.35,-.1,.25)),("Flow",.36,'grow'),("Core",.44,'grow'),("Ring",.56,'grow'),("Pulse_L",.6,'grow'),("Pulse_R",.6,'grow')],13)
ARM=(0,0,1)
def _pb(bl): return bl.path(.2)[0]
def Mine(k):
    k.cheap=True
    plinth(k)
    k.ring("slate",R,.335,.285,.05,(0,0,.14),bevel=.012,verts=27,detail=False); k.cyl("char",R,.29,.03,(0,0,.128),bevel=0,verts=27,detail=False)
    for i in range(3): comet(k,"gas_line","Flow",120*i,82,.245,.050,.141)
    k.lathe("slate_dark",R,[(0,.12),(.19,.12),(.175,.19),(.10,.23),(.085,.27),(0,.25)],verts=24,detail=False); k.ring("brass",R,.112,.07,.03,(0,0,.262),bevel=.008,verts=24,detail=False)
    k.lathe("gas","Core",[(0,.30),(.075,.315),(.135,.37),(.165,.46),(.155,.55),(.105,.635),(.05,.67),(0,.675)],verts=22,detail=False)
    k.lathe("slate_dark","Core",[(0,.60),(.118,.606),(.112,.648),(.06,.69),(0,.695)],verts=22,detail=False); k.ring("steel_worn","Core",.075,.045,.022,(0,0,.69),bevel=.006,verts=24,detail=False); k.ring("gas_line","Core",.046,.030,.014,(0,0,.694),bevel=0,verts=24)
    for i in range(3):          # feed pipes and bolted neck: the plumbing gathers under the vessel
        with k.group(rot=(0,0,120*i+30)): k.tube("burnt",R,[(.235,0,.135),(.215,0,.215),(.150,0,.235),(.095,0,.215)],.013,steps=3); armour.clamp_ring(k,R,.014,.018,(.228,0,.165),'Z')
    armour.stud(k,"Core",[(.108*cos(radians(60*i)),.108*sin(radians(60*i)),.650) for i in range(6)],r=.0075); k.ring("brass","Core",.150,.120,.022,(0,0,.612),bevel=.005,verts=22,detail=False); k.ring("black_steel","Core",.128,.080,.030,(0,0,.338),bevel=.006,verts=24,detail=False)
    for i in range(3):
        k.ring("steel_worn","Ring",.262,.215,.035,(0,0,.475),bevel=.009,verts=24,arc=(120*i+9,120*i+111),detail=False); k.ring("gas_line","Ring",.217,.208,.014,(0,0,.475),bevel=0,verts=24,arc=(120*i+20,120*i+100),detail=False)
    for i,q in enumerate("LR"): M1[i].body(k,"Arm_"+q); M1[i].pulse(k,"Pulse_"+q)
A["Mine"]=dict(build=Mine,anim=mine_an,size=2048,kit=armour.Kit,kw=dict(scale=.55,wear=.55,groove=.0035),bones=B(Root=(0,0,0,None),Core=(0,0,.47,"Root"),Ring=(0,0,.475,"Root"),Flow=(0,0,.14,"Root"),Arm_L=(0,0,.12,"Root"),Arm_R=(0,0,.12,"Root"),Pulse_L=(*_pb(M1[0]),"Arm_L"),Pulse_R=(*_pb(M1[1]),"Arm_R")))

# ------------------------------------------------------------------ Mine2: four arms in two tiers, a tall vessel, corner condensers
M2=[Blade(53+180*i,196,.49,.40,.20,.98,.12,th=.085,lean=.13) for i in(0,1)]+[Blade(77+180*i,176,.375,.245,.26,1.30,.16,th=.07,lean=.10,p0=2.2) for i in(0,1)]
def mine2_an(ac,arm):
    def b(P,t,n,g):
        P.rot("Core",0,0,120*t)
        for i in range(4): M2[i].run(P,"Pulse_"+"ABCD"[i],(t+.25*i)%1)
    ac.action(arm,"Idle",300,lambda P,t,f:b(P,t,1,0),loop=True); ac.action(arm,"Work",240,lambda P,t,f:b(P,t,1,0),loop=True)
    spawn_death(ac,arm,[("Root",0,'rise'),("Fin_L",.12,(.2,-.2,.4)),("Fin_R",.18,(-.2,.2,.4)),("Arm_L",.26,(.35,.1,.25)),("Arm_R",.32,(-.35,-.1,.25)),("Flow",.4,'grow'),("Core",.44,'grow'),("Ring",.52,'grow'),("Halo",.58,'grow')]+[("Pulse_"+q,.6,'grow') for q in "ABCD"],15)
def Mine2(k):
    k.cheap=True
    plinth(k,.476); k.prism("slate",R,cut(.40,.13),.05,(0,0,.14),bevel=.014,axis='Z',detail=False)
    k.ring("brass",R,.268,.25,.03,(0,0,.172),bevel=.006,verts=22,detail=False); k.cyl("char",R,.255,.02,(0,0,.166),bevel=0,verts=22,detail=False)
    for i in range(3): comet(k,"gas_line","Flow",120*i,80,.222,.036,.176)
    k.lathe("slate_dark",R,[(0,.15),(.18,.15),(.165,.25),(.10,.30),(.085,.36),(0,.34)],verts=22,detail=False); k.ring("brass",R,.112,.07,.035,(0,0,.35),bevel=.008,verts=22,detail=False)
    k.lathe("gas","Core",[(0,.40),(.06,.42),(.115,.50),(.145,.64),(.148,.80),(.125,.96),(.08,1.09),(.04,1.14),(0,1.15)],verts=24,detail=False)
    k.lathe("slate_dark","Core",[(0,1.03),(.112,1.035),(.106,1.09),(.058,1.16),(0,1.165)],verts=22,detail=False); k.ring("brass","Core",.074,.044,.03,(0,0,1.16),bevel=.007,verts=24,detail=False); k.ring("gas_line","Core",.045,.030,.018,(0,0,1.164),bevel=0,verts=24)
    for i in range(3): k.shell("slate_dark","Core",[(.44,.10,.10,120*i-9,120*i+9),(.64,.153,.153,120*i-6,120*i+6),(.80,.156,.156,120*i-6,120*i+6),(.96,.133,.133,120*i-7,120*i+7),(1.06,.108,.108,120*i-9,120*i+9)],th=.02,n=1,bevel=0,detail=False)
    for z,b,r,o in((.62,"Ring",.225,0),(.92,"Halo",.205,40)):
        for i in range(3):
            k.ring("steel_worn",b,r,r-.035,.045,(0,0,z),bevel=.009,verts=27,arc=(120*i+o+9,120*i+o+111),detail=False); k.ring("gas_line",b,r-.033,r-.040,.016,(0,0,z),bevel=0,verts=27,arc=(120*i+o+20,120*i+o+100),detail=False)
    for i in range(3):
        with k.group(rot=(0,0,120*i+30)): k.tube("burnt",R,[(.200,0,.175),(.190,0,.290),(.140,0,.320),(.090,0,.300)],.013,steps=3)
    armour.stud(k,"Core",[(.100*cos(radians(60*i)),.100*sin(radians(60*i)),1.085) for i in range(6)],r=.0075); k.ring("black_steel","Core",.108,.070,.030,(0,0,.440),bevel=.006,verts=24,detail=False)
    for i in range(4):          # corner condensers: small vials sunk in the plinth
        with k.group(rot=(0,0,90*i+45)):
            k.cyl("slate_dark",R,.062,.10,(.545,0,.13),bevel=.006,verts=14,detail=False); k.lathe("gas",R,[(0,.17),(.036,.17),(.036,.27),(.022,.30),(0,.305)],(.545,0,0),verts=14,detail=False); k.ring("brass",R,.050,.030,.02,(.545,0,.185),bevel=0,verts=14,detail=False)
    for i,q in enumerate(("Arm_L","Arm_R","Fin_L","Fin_R")): M2[i].body(k,q,role="slate" if i<2 else "slate_dark",trim="steel_worn" if i<2 else "brass"); M2[i].pulse(k,"Pulse_"+"ABCD"[i],w=.017)
A["Mine2"]=dict(build=Mine2,anim=mine2_an,size=2048,kit=armour.Kit,kw=dict(scale=.55,wear=.55,groove=.0035),bones=B(Root=(0,0,0,None),Core=(0,0,.78,"Root"),Ring=(0,0,.62,"Root"),Halo=(0,0,.92,"Root"),Flow=(0,0,.17,"Root"),Arm_L=(0,0,.12,"Root"),Arm_R=(0,0,.12,"Root"),Fin_L=(0,0,.16,"Root"),Fin_R=(0,0,.16,"Root"),
  **{"Pulse_"+"ABCD"[i]:(*_pb(M2[i]),("Arm_L","Arm_R","Fin_L","Fin_R")[i]) for i in range(4)}))
