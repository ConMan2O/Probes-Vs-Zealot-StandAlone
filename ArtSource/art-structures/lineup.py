"""blender -b --factory-startup -P lineup.py : re-imports every exported FBX with its shipped textures and renders one scene"""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'../art-common')]
import ac,bpy,json
ac.GLOW=2.2; OUT=(__import__('tempfile').gettempdir().replace(chr(92),'/')+"/nightfall/scratchpad/art-structures")
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps=30
P={"Shop":(0,2.6),"Market":(-4,-1),"Depot":(-2.4,-1),"Library":(-.8,-1),"Detector":(.8,-1),"MercCenter":(2.4,-1),"Repository":(4,-1),"Mine":(-3.2,-2.8),"Mine2":(-1.6,-2.8),"Tower":(0,-2.8),"Beacon":(1.4,-2.8),"Crate":(2.6,-2.8),"Pallet":(3.8,-2.8),
"Crystal":(-4.6,4.6),"Crystal_B":(-4.9,3.4),"Crystal_C":(-4.7,2.2),"CrystalRich":(4.6,4.6),"CrystalRich_B":(4.9,3.4),"CrystalRich_C":(4.7,2.2),
"RockA":(-5.6,.4),"RockB":(5.8,.4),"PipeA":(-5.8,-1.6),"AntennaA":(5.6,-1),"LampA":(5.6,-2.4),"ContainerA":(-6,-3.2),"VentA":(-3,1)}
for n,(x,y) in P.items():
    if not os.path.exists(f'{ac.RES}/{n}.fbx') or not os.path.exists(f'{ac.TEX}/{n}_Mask.png'): print('missing',n); continue
    old=set(bpy.data.objects); acts=set(bpy.data.actions); bpy.ops.import_scene.fbx(filepath=f'{ac.RES}/{n}.fbx'); new=[o for o in bpy.data.objects if o not in old]; m=ac.atlas(n)
    for o in new:
        if o.type=='MESH': o.data.materials.clear(); o.data.materials.append(m)
        if o.parent is None: o.location.x+=x; o.location.y+=y
        if o.type=='ARMATURE':
            a=[q for q in bpy.data.actions if q not in acts]; idle=[q for q in a if q.name.split('|')[-1].startswith('Idle')]
            print('takes',n,sorted(q.name.split('|')[-1] for q in a))
            if idle: o.animation_data.action=idle[0]; o.animation_data.action_slot=idle[0].slots[0]
bpy.context.scene.frame_set(20)
ac.shot(f'{OUT}/lineup.png',(0,.6,.5),15,0,42,38,1800,1100)
ac.shot(f'{OUT}/lineup_rts.png',(0,.6,0),27,0,53,40,1920,1080)
ac.shot(f'{OUT}/title.png',(0,2.6,1.1),7.5,28,28,40,1400,900)
