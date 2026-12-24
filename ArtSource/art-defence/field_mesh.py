"""Export gameplay meshes from the full-detail defence masters without altering the .blend files.
From the project root run Blender -b -P ArtSource/art-defence/field_mesh.py after crown.py.
"""
import bpy, math, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'art-common'))
import ac

# One skinned mesh per structure. Spend detail on the isolated generator.
# Crowded turret and wall rows get smaller budgets.
budgets = {'Generator':(11000,12000,13600), 'Turret':(7200,7200,7600,9300), 'Wall':(1950,2200,2600,2850)}
for family, limits in budgets.items():
    for i,limit in enumerate(limits):
        name = family + (str(i+1) if i else '')
        ac.load('art-defence', name)
        arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
        obj = next(o for o in bpy.context.scene.objects if o.type == 'MESH' and o.find_armature() == arm)
        ac._select(obj)
        before = len(obj.data.loop_triangles)
        # Collapse in rest space before the skinning modifier. Preserve the rigid part assignments.
        mod = obj.modifiers.new('Field', 'DECIMATE')
        mod.ratio = min(1.,limit / before)
        bpy.ops.object.modifier_move_to_index(modifier=mod.name,index=0)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        assert all(len(v.groups)==1 and v.groups[0].weight>.999 for v in obj.data.vertices)
        assert len(obj.data.uv_layers)==1
        print('FIELD',name,before,len(obj.data.loop_triangles),flush=True)
        ac.export_fbx(name,arm,obj)
        ac.verify(name)
