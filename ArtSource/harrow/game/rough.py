"""quick stand-in mesh for animating: every part thinned out, plain colours -> game/rough.blend"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
K = Figure(); C = dict(cape_cloth=(.05, .055, .055), cape_lining=(.03, .07, .055), bone=(.5, .5, .46), bone2=(.25, .25, .23), edge_burn=(.1, 1, .5), glow=(.1, 1, .5), eye=(.2, 1, .6), leather=(.10, .06, .04), black=(.13, .14, .16), quill=(.12, .13, .15), black2=(.07, .075, .085), mech=(.2, .21, .23), blade=(.4, .42, .45), carbon=(.03, .03, .035), suit=(.02, .02, .022))
S = {}
def simple(n):
    if n not in S: m = bpy.data.materials.new('s_'+n); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; c = (*C.get(n.replace('_thin', ''), (.1, .1, .11)), 1); p.inputs['Base Color'].default_value = c; p.inputs['Metallic'].default_value = .0 if 'cape' in n else .6; p.inputs['Roughness'].default_value = .5; g = n in ('edge_burn', 'glow', 'eye'); p.inputs['Emission Color'].default_value = c; p.inputs['Emission Strength'].default_value = 1.5 if g else 0; S[n] = m
    return S[n]
L = []
for o in K.objs:
    if o.get('det'): continue
    o.parent = None; o.modifiers.clear(); o.matrix_world = hd.Matrix(); 
    if o.get('bones') != 'weights': o.vertex_groups.clear(); g = o.vertex_groups.new(name=o['bone']); g.add(range(len(o.data.vertices)), 1, 'REPLACE')
    for i, m in enumerate(o.data.materials): o.data.materials[i] = simple(m['hd'])
    n = len(o.data.polygons); a = sum(p.area for p in o.data.polygons)*1e4; q = min(n*1.5, 60+a*(1.0 if o['part'] == 'cloth' else 1.6)); d = o.modifiers.new('D', 'DECIMATE'); d.ratio = min(1, q/(2*n)); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); o.modifiers.clear(); o.data = me; L.append(o)
for o in list(bpy.data.objects):
    if o not in L: bpy.data.objects.remove(o)
for o in L: o.select_set(True)
bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = o.data.name = 'Hunter_Harrow'
for k in list(o.keys()): del o[k]
bpy.data.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=G+'/rough.blend', compress=True); print('ROUGH', len(o.data.polygons), 'groups', len(o.vertex_groups))
