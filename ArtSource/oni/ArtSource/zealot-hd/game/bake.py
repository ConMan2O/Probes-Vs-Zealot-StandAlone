import bpy,sys,json,re,time,numpy as np
G=__import__('os').path.dirname(__import__('os').path.abspath(__file__)).replace(chr(92),'/'); A=sys.argv[sys.argv.index('--')+1:]; part=A[0]; groups=[int(x) for x in A[1].split(',')]; SIZE=int(A[2]) if len(A)>2 else 4096
T0=time.time(); LOG=open(f'{G}/log_{part}.txt','w'); say=lambda *a:print(f'[{time.time()-T0:.0f}]',*a,file=LOG,flush=True); bpy.ops.wm.open_mainfile(filepath=G+'/high.blend'); D=bpy.data; s=bpy.context.scene
J=json.load(open(G+'/groups.json'))
with D.libraries.load(G+'/low.blend') as (a,b): b.objects=list(a.objects)
low=[o for o in b.objects if o]
for o in low: s.collection.objects.link(o); o.hide_render=True; o.parent=None; o.modifiers.clear()
s.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices()
for d in pr.devices: d.use=d.type=='OPTIX'
s.cycles.device='GPU'; s.cycles.use_denoising=False; s.render.use_persistent_data=True
bk=s.render.bake; bk.use_selected_to_active=True; bk.cage_extrusion=.006; bk.max_ray_distance=.015; bk.margin=0; bk.use_clear=False; bk.normal_space='TANGENT'
IDS={}
def prep(m):
    nt=m.node_tree; p=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None); out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    if not p: say('no principled',m.name); return None
    def src(k):
        i=p.inputs[k]
        if i.is_linked: return i.links[0].from_socket
        v=nt.nodes.new('ShaderNodeRGB' if hasattr(i.default_value,'__len__') else 'ShaderNodeValue'); v.outputs[0].default_value=i.default_value; return v.outputs[0]
    E={}
    def em(col,st=None):
        e=nt.nodes.new('ShaderNodeEmission'); nt.links.new(col,e.inputs[0])
        if st is not None: nt.links.new(st,e.inputs[1])
        return e.outputs[0]
    E['C']=em(src('Base Color')); ao=nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples=12; ao.inputs['Distance'].default_value=.10; c=nt.nodes.new('ShaderNodeCombineColor'); nt.links.new(src('Metallic'),c.inputs[0]); nt.links.new(src('Roughness'),c.inputs[1]); nt.links.new(ao.outputs['AO'],c.inputs[2]); E['P']=em(c.outputs[0])
    E['E']=em(src('Emission Color'),src('Emission Strength')); r=nt.nodes.new('ShaderNodeRGB'); k=IDS.setdefault(m.get('hd') or m.name.split('.')[0],len(IDS)+1); r.outputs[0].default_value=(k/128,0,0,1); E['I']=em(r.outputs[0]); E['N']=p.outputs[0]; E['out']=out.inputs[0]; E['nt']=nt; return E
names=sorted({(m.get('hd') or m.name.split('.')[0]) for o in D.objects if o.type=='MESH' and o.parent for m in o.data.materials if m}); IDS.update({n:i+1 for i,n in enumerate(names)}); json.dump(IDS,open(G+'/ids.json','w'))
M={m:prep(m) for m in {m for o in D.objects if o.type=='MESH' and o not in low for m in o.data.materials if m}}
lm=D.materials.new('LOW'); lm.use_nodes=True; tn=lm.node_tree.nodes.new('ShaderNodeTexImage'); lm.node_tree.nodes.active=tn
im={k:D.images.new('B'+k,SIZE,SIZE,alpha=True,float_buffer=True,is_data=True) for k in 'CPEIN'}
for i in im.values(): i.pixels.foreach_set(np.zeros(SIZE*SIZE*4,np.float32))
jobs=[]
for g in groups:
    for cl in (False,True):
        L=[o for o in low if J['grp'][o['src']]==g and o['src'].startswith(('cloth','cape_l','cape_m','cape_s'))==cl]
        if L: jobs.append((g,cl,L))
act=[]
for g,cl,L in jobs:
    bpy.context.view_layer.update()
    for o in list(s.objects): o.select_set(False)
    for o in L: o.select_set(True); o.vertex_groups.clear()
    bpy.context.view_layer.objects.active=L[0]
    H=[D.objects[n] for o in L for n in [o['src']]+J['host'].get(o['src'],[])]
    if len(L)>1: bpy.ops.object.join()
    a=bpy.context.view_layer.objects.active; a.data.materials.clear(); a.data.materials.append(lm); a.data.polygons.foreach_set('material_index',[0]*len(a.data.polygons)); act.append((g,cl,a,H))
cloth=[o for o in D.objects if o.name.startswith(('cloth','cape_l','cape_m','cape_s'))]
used={h for x in act for h in x[3]}
for n in J['mirror']:
    if n in D.objects and D.objects[n] not in used: D.objects.remove(D.objects[n])
from mathutils import Matrix
taken=set(); new=[]; sets=[]
for g,cl,a,H in act:                       # one source object per bake: Blender syncs the whole scene once for every source
    Q=[]
    for h in H:
        if h.name in taken: q=h.copy(); q.data=h.data.copy(); s.collection.objects.link(q)
        else: q=h; taken.add(h.name)
        q.modifiers.clear(); q.vertex_groups.clear(); q.parent=None; q.matrix_world=Matrix(); q.data.uv_layers.active and setattr(q.data.uv_layers.active,'name','UVMap'); Q.append(q)
    sets.append(Q)
for (g,cl,a,H),Q in zip(act,sets):
    bpy.context.view_layer.update()
    for o in list(s.objects): o.select_set(False)
    for q in Q: q.select_set(True)
    bpy.context.view_layer.objects.active=Q[0]
    if len(Q)>1: bpy.ops.object.join()
    new.append((g,cl,a,[bpy.context.view_layer.objects.active]))
act=new; cloth=[x[3][0] for x in act if x[1]]+[o for o in s.objects if o.name.startswith(('cloth','cape_l','cape_m','cape_s')) and o not in [x[3][0] for x in act]]
bpy.context.view_layer.update(); say('ready',len(act),'bakes per pass, GPU',[d.name for d in pr.devices if d.use])
for cl in (False,True):
    for o in cloth: o.hide_render=not cl
    for ps in 'CPEIN':
        for m,E in M.items():
            if E: E['nt'].links.new(E[ps],E['out'])
        s.cycles.samples={'C':12,'P':12,'E':8,'I':1,'N':16}[ps]; tn.image=im[ps]
        for g,c,a,H in act:
            if c!=cl: continue
            for o in list(s.objects): o.select_set(False)
            for h in H: h.hide_set(False); h.select_set(True)
            a.hide_render=False; a.select_set(True); bpy.context.view_layer.objects.active=a
            bpy.ops.object.bake(type='NORMAL' if ps=='N' else 'EMIT',use_selected_to_active=True,cage_extrusion=.006,max_ray_distance=.015,margin=0,use_clear=False); a.hide_render=True; say('  group',g,ps)
        say('cloth' if cl else 'armour','pass',ps)
R={}
for k,i in im.items(): x=np.empty(SIZE*SIZE*4,np.float32); i.pixels.foreach_get(x); R[k]=x.reshape(SIZE,SIZE,4).astype(np.float16)
np.savez(f'{G}/raw_{part}.npz',**R); say('BAKED',part,{k:round(float((v[...,3]>0).mean()),3) for k,v in R.items()})
