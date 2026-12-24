"""shared driver for the unit scripts: blender -b -P <unit>.py -- geo|bake|anim|export"""
import sys; sys.path.insert(0,(__import__('os').path.abspath(__file__).replace(chr(92),'/').split('/ArtSource/')[0]+"/ArtSource/art-common")); import ac, bpy, grim, nightout
from math import *
SC=(__import__('tempfile').gettempdir().replace(chr(92),'/')+"/nightfall/scratchpad/art-units/")
def _crystal(N,c):      # faceted raw crystal: value per facet, bright tips, not a flat glow
    a=N.mix(c['frand'],(.0,.10,.30),(.02,.55,.85));
    s=N.n('ShaderNodeSeparateXYZ'); N.set(s.inputs[0],c['local']); g=N.ramp(s.outputs[2],.0,.17); col=N.mix(N.m('MULTIPLY',g,.55),a,(.45,.95,1.)); col=N.mix(N.m('MULTIPLY',N.ramp(N.noise(c['co'],14,4),.45,.7),.35),col,(.0,.16,.4))
    return dict(color=col,metal=0.,rough=.12,emis=N.vm('SCALE',col,scale=.34),height=0.)
ac.CUSTOM['crystal']=_crystal
# utilitarian paint for the workers, so porcelain + teal belongs to the Runner alone
ac.ROLES['worker']=('6f7873',.20,.52,'3c4448',.95,.95,.12,None); ac.ROLES['drab']=('3f4a4c',.35,.50,'8a969a',.90,.90,.14,None); ac.GLOWS['glow_dim']=('0f7f9c','5fc4d8')
def sym(P,b,x=0,y=0,z=0): P.rot(b+'_L',x,y,z); P.rot(b+'_R',x,-y,-z)
def symloc(P,b,x=0,y=0,z=0): P.loc(b+'_L',x,y,z); P.loc(b+'_R',-x,y,z)
# workers and hired guns are small: their paint is lifted so they stand off the dark deck at the furthest zoom
LIFT={'Miner':1.75,'MinerElite':1.75,'Constructor':1.45,'MercLight':1.45,'MercHeavy':1.45,'MercMech':1.45}
def lift(name):
    k=LIFT.get(name)
    if not k: return
    up=lambda h,k:''.join('%02x'%min(235,round(int(h[i:i+2],16)*k)) for i in(0,2,4))
    for r,p in grim.PAINT.items():
        if r not in('char','slate_dark','rig_dark'): grim.PAINT[r]=(up(p[0],k if r not in('mark_teal','tier','deep_teal') else 1.7),*p[1:])
def run(name,geo,bones,clips,c,d,size=2048,close=None,sheets=(),qa=None,check=True):
    mode=sys.argv[-1]; low=name.lower(); lift(name)
    views=[(c,d,a,14) for a in(25,90,180)]+[(c,d,-35,53)]; close=close or [(c,d*.5,35,25),(c,d*.5,150,30)]
    if mode=='geo':
        o=geo(); r=ac.rig(o,bones,name); ac.tiles(SC+low+"_geo.png",views+close,600,560,3)
    if mode=='bake':
        o=geo(); ac.bake(o,name,size); ac.save("art-units",name+"_mesh"); ac.tiles(SC+low+"_bake.png",views+close,600,560,3); ac.shot_rts(SC+low+"_rts.png",c,(200,150),5)
    if mode in('anim','export','qa'):
        ac.load("art-units",name+"_mesh"); o=bpy.data.objects[name]; r=ac.rig(o,bones,name)
        for n,fr,fn,lp in clips: ac.action(r,n,fr,fn,lp)
        if qa: qa(r,o)
        if check: ac.ground_check(r,o,-.02,3)
        if mode=='anim':
            for n,az,el,k in sheets: ac.sheet(SC+f"{low}_{n}.png",r,n,k,c,d*1.25,az,el,330,300,min(k,6))
        if mode=='export': ac.save("art-units",name); ac.export_fbx(name,r,o); ac.verify(name)
