"""line-up of the exported FBX + maps. blender -b -P lineup.py -- <out.png> <ground hex> hero|rts|crowd"""
import sys; sys.path.insert(0,(__import__('os').path.abspath(__file__).replace(chr(92),'/').split('/ArtSource/')[0]+"/ArtSource/art-common")); import ac,bpy
from math import *
out,ground,mode=sys.argv[-3:]; R=(__import__('os').path.abspath(__file__).replace(chr(92),'/').split('/ArtSource/')[0]+"/Assets/Hunt/Art/Resources/")
bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(n):
    m=bpy.data.materials.new('L_'+n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']
    def im(k,srgb):
        i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f"{R}Tex/{n}_{k}.png",check_existing=True); i.image.colorspace_settings.name='sRGB' if srgb else 'Non-Color'; i.image.alpha_mode='CHANNEL_PACKED'; return i
    t.links.new(im('BaseColor',1).outputs[0],b.inputs['Base Color']); t.links.new(im('Emission',1).outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1
    k=im('Mask',0); s=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(k.outputs[0],s.inputs[0]); t.links.new(s.outputs[0],b.inputs['Metallic']); v=t.nodes.new('ShaderNodeMath'); v.operation='SUBTRACT'; v.inputs[0].default_value=1; t.links.new(k.outputs[1],v.inputs[1]); t.links.new(v.outputs[0],b.inputs['Roughness'])
    q=t.nodes.new('ShaderNodeNormalMap'); t.links.new(im('Normal',0).outputs[0],q.inputs[1]); t.links.new(q.outputs[0],b.inputs['Normal']); return m
def unlink(arm):
    """Blender's FBX importer connects only-child bones; connected bones ignore translation. Undo it (import side only)."""
    n=[b.name for b in arm.data.bones if b.use_connect]
    bpy.context.view_layer.objects.active=arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for b in arm.data.edit_bones: b.use_connect=False
    bpy.ops.object.mode_set(mode='OBJECT'); return n
M={}
def put(n,x,y,rot=0,clip='Idle',fr=0,z=0,size=1):
    old=set(bpy.data.objects); acts=set(bpy.data.actions); bpy.ops.import_scene.fbx(filepath=R+n+'.fbx'); new=[o for o in bpy.data.objects if o not in old]
    M.setdefault(n,None) or M.__setitem__(n,mat(n)); arm=next((o for o in new if o.type=='ARMATURE'),None)
    e=bpy.data.objects.new('P',None); bpy.context.collection.objects.link(e); e.location=(x,y,z); e.scale=(size,)*3; e.rotation_euler=(0,0,radians(rot))
    for o in new:
        if o.parent is None: o.parent=e
        if o.type=='MESH':
            for i in range(len(o.data.materials)): o.data.materials[i]=M[n]
    if arm:
        unlink(arm)
        a=next((a for a in bpy.data.actions if a not in acts and a.name.split('|')[-1].split('.')[0]==clip),None)
        if a: arm.animation_data.action=a; arm.animation_data.action_slot=a.slots[0]
        for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
    return arm
ac.stage(ground) if ground!='-' else ac.stage()
if mode=='crowd':
    import random; random.seed(4)
    for i in range(16): put('Miner',(i%4-1.5)*1.0+random.uniform(-.15,.15),(i//4-1.5)*1.05+random.uniform(-.15,.15),random.uniform(-60,60),'Move')
    put('Runner',-3.4,0,20); put('Hunter',3.6,-.3,-25)
elif mode=='army':      # Runner among 12 Miners, 2 MinerElite, 2 Constructors
    import random; random.seed(9); kinds=['Miner']*12+['MinerElite']*2+['Constructor']*2; random.shuffle(kinds); kinds.insert(8,'Runner')
    for i,n in enumerate(kinds): r,c=divmod(i,6) if i<6 else (1,i-6) if i<11 else (2,i-11); put(n,(c-(2.5 if r!=1 else 2))*1.12+random.uniform(-.12,.12),(1-r)*1.25+random.uniform(-.12,.12),random.uniform(-70,70),'Move' if n!='Runner' else 'Idle')
elif mode.startswith('ride'):      # riders on the real Seat bones with view's rider sizes
    v={'c':'TransportCar','t':'TransportTruck','r':'TransportTrain'}[mode[4]]; arm=put(v,0,0); bpy.context.view_layer.update()
    for b in sorted((b for b in arm.pose.bones if b.name.startswith('Seat')),key=lambda b:int(b.name[4:])):
        i=int(b.name[4:]); p=arm.matrix_world@b.head; put('Runner' if i==0 else 'Miner',p.x,p.y,0 if v=='TransportCar' else 90 if p.x<0 else -90,'Ride',0,p.z,.8 if i==0 else .85)
else:
    x=-6.2
    for n,w in(('Miner',.9),('MinerElite',1.1),('Constructor',1.1),('Runner',1.4),('MercLight',1.2),('MercHeavy',1.6),('MercMech',2.4),('Hunter',2.1),('Wall',2.0)): put(n,x+w/2,0,18 if n!='Wall' else 0); x+=w+.12
if mode.startswith('ride'): ac.tiles(out,[((0,.0,.45),*q) for q in (((2.6,35,28),(2.6,0,53),(2.6,90,8)) if mode[4]=='c' else ((4.4 if mode[4]=='t' else 6.5,35,28),(4.2 if mode[4]=='t' else 6.5,0,53),(4.4 if mode[4]=='t' else 6.5,90,8)))],660,560,3)
elif mode=='hero': ac.shot(out,(-.1,0,.75),10.5,0,14,30,2000,520)
else: ac.shot_rts(out,(0,0,.3),(860,240) if mode=='rts' else (520,330),2 if mode=='rts' else 3)
