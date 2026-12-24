"""checks that every clip in the exported FBX matches its source .blend: blender -b -P fbxcheck.py -- Runner Hunter ..."""
import bpy,sys
R=(__import__('os').path.abspath(__file__).replace(chr(92),'/').split('/ArtSource/')[0]+"/Assets/Hunt/Art/Resources/"); B=(__import__('os').path.abspath(__file__).replace(chr(92),'/').split('/ArtSource/')[0]+"/ArtSource/art-units/")
def unlink(arm):
    """Blender's FBX importer connects only-child bones; connected bones ignore translation. Undo it (import side only)."""
    n=[b.name for b in arm.data.bones if b.use_connect]
    bpy.context.view_layer.objects.active=arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for b in arm.data.edit_bones: b.use_connect=False
    bpy.ops.object.mode_set(mode='OBJECT'); return n
def meas():
    arm=next(o for o in bpy.data.objects if o.type=='ARMATURE'); me=next(o for o in bpy.data.objects if o.type=='MESH' and o.find_armature()); out={}
    ad=arm.animation_data or arm.animation_data_create()
    for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
    for a in bpy.data.actions:
        ad.action=a; ad.action_slot=a.slots[0]; k=a.name.split('|')[-1].split('.')[0]; L0=a.frame_range[0]; L=a.frame_range[1]-L0
        for f in(0,L/2,L):
            x=f+L0; bpy.context.scene.frame_set(int(x),subframe=x-int(x)); e=me.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); z=[(e.matrix_world@v.co).z for v in m.vertices]; out[k,round(f/L,1)]=(round(min(z),3),round(max(z),3)); e.to_mesh_clear()
    return out
for n in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.open_mainfile(filepath=B+n+'.blend'); s=meas(); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=R+n+'.fbx'); c=unlink(next(o for o in bpy.data.objects if o.type=='ARMATURE')); g=meas()
    bad=[(k,s[k],g.get(k)) for k in s if k not in g or max(abs(a-b) for a,b in zip(s[k],g[k]))>.01]; print('CMP',n,'frames',len(s),'bad',len(bad),bad,'importer-connected',c)
