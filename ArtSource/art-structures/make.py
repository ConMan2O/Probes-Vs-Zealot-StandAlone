"""blender -b --factory-startup -P make.py -- A,B,C [draft|motion]   draft: 1/2 res, no export to the game   motion: keep the textures (same geometry), redo rig, clips and export"""
import sys,os,subprocess,traceback,time
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'../art-common')]
S=(__import__('tempfile').gettempdir().replace(chr(92),'/')+r"/nightfall/scratchpad"); OUT=S+"/art-structures"
import ac,theme,mats,shop,buildings,props,statue
import bpy
ac.GLOW=2.4
from buildings import A; import gas
A["Shop"]=dict(build=shop.build,bones=shop.BONES,anim=shop.anims,size=2048,kit=shop.KIT,kw=shop.KW)
names,*fl=sys.argv[sys.argv.index('--')+1:]; draft='draft' in fl; motion='motion' in fl
def lock(op):
    for _ in range(6):
        if subprocess.run([sys.executable if 'python' in sys.executable.lower() else 'python',S+'/tools/lock.py',op,'gpu','art-structures'],capture_output=True).returncode==0: return
    raise SystemExit('gpu busy')
for n in names.split(','):
    d=A[n]; t=time.time()
    k=d.get('kit',ac.Kit)(n,seed=sum(map(ord,n)),**d.get('kw',dict(scale=d.get('scale',1)))); d['build'](k); o=k.build()
    out=OUT+'/tex' if draft else ac.TEX
    if motion: ac.finish(o,n)
    else: lock('acquire')
    try:
        if not motion: ac.bake(o,n,size=d.get('size',2048)//(2 if draft else 1),samples=16 if draft else 40,out=out,ground=True)
    finally:
        if not motion: lock('release')
    arm=None
    if 'bones' in d: arm=ac.rig(o,d['bones']); d['anim'](ac,arm)
    if not draft: ac.save('art-structures',n); ac.export_fbx(n,arm,o)
    if arm: ac.use(arm,'Idle',0)
    h=o.dimensions.z; w=max(o.dimensions.x,o.dimensions.y); D=max(h,w*.8)*2.6
    ac.tiles(f'{OUT}/{n}_close.png',[((0,0,h*.47),D,35,25),((0,0,h*.47),D,-40,50),((0,0,h*.47),D,150,35)],800,800,3)
    ac.shot_rts(f'{OUT}/{n}_rts.png',crop=(320,320),zoom=2)
    if arm:
        if 'Spawn' in bpy.data.actions: ac.sheet(f'{OUT}/{n}_spawn.png',arm,'Spawn',6,(0,0,h/2),D*1.3,30,30); ac.sheet(f'{OUT}/{n}_death.png',arm,'Death',6,(0,0,h/2),D*1.3,30,30)
        ac.sheet(f'{OUT}/{n}_idle.png',arm,'Work' if 'Work' in bpy.data.actions else 'Idle',6,(0,0,h/2),D,30,30)
    if not draft: ac.verify(n)
    print('MAKE',n,round(time.time()-t),'s',flush=True)
