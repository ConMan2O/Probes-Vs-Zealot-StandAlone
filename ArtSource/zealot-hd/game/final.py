"""joins the light plates and their mirrored twins into one skinned mesh 'Hunter' and saves it where knight.py expects it"""
import bpy,sys,json,re,numpy as np,bmesh
G=__import__('os').path.dirname(__import__('os').path.abspath(__file__)).replace(chr(92),'/'); OUT=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True); D=bpy.data; s=bpy.context.scene
with D.libraries.load(G+'/low.blend') as (a,b): b.objects=list(a.objects)
low={o['src']:o for o in b.objects if o}; bone={r['n']:r['b'] for r in json.load(open(G+'/list.json'))}; mir=json.load(open(G+'/groups.json'))['mirror']; sw=lambda n:n[:-2]+{'_L':'_R','_R':'_L'}.get(n[-2:],n[-2:])
al=[]; m=D.materials.new('Hunter_Atlas')
for n,o in low.items(): s.collection.objects.link(o); o.parent=None; o.modifiers.clear(); o.matrix_world.identity()
def tag(o,n):
    if bone[n]!='soft': o.vertex_groups.clear(); g=o.vertex_groups.new(name=bone[n]); g.add(range(len(o.data.vertices)),1,'REPLACE')
for x,n in mir.items():
    if n not in low: continue
    q=low[n].copy(); q.data=low[n].data.copy(); q.name='M_'+x; s.collection.objects.link(q); me=q.data; c=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',c); c[0::3]*=-1; me.vertices.foreach_set('co',c); me.flip_normals(); me.update()
    if bone[x]=='soft':
        nm=[g.name for g in q.vertex_groups]
        for i in range(len(nm)): q.vertex_groups[i].name=f't{i}'
        for i,z in enumerate(nm): q.vertex_groups[i].name=sw(z)
    tag(q,x); al.append(q)
for n,o in low.items(): tag(o,n); al.append(o)
al=[o for o in al if 'legs_upper_act' not in o.name]
for o in al: o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons)); o.select_set(True)
o=al[0]; bpy.context.view_layer.objects.active=o; bpy.ops.object.join(); o.name=o.data.name='Hunter'
for x in list(D.objects):
    if x!=o: D.objects.remove(x)
used={g.group for v in o.data.vertices for g in v.groups if g.weight>.004}
for g in [g for g in o.vertex_groups if g.index not in used]: o.vertex_groups.remove(g)
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL',limit=4); bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL',lock_active=False)
sys.path.insert(0,G); import facing; facing.check(o,True); facing.check(o)
z=[v.index for v in o.data.vertices if not v.groups]; print('without bone',len(z),'verts',len(o.data.vertices),'tris',len(o.data.polygons),'uv',[u.name for u in o.data.uv_layers],'groups',len(o.vertex_groups))
for k in list(o.keys()): del o[k]
D.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True); print('FINAL OK')
