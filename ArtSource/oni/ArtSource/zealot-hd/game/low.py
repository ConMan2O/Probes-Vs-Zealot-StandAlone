"""game mesh of the HD knight: one light object per plate, unseen faces removed, mirrored halves share their texture, colour groups for a clean bake"""
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)).replace(chr(92),'/'))
from common import *; import bpy,bmesh,numpy as np,json,re,time,math
from mathutils import Vector; from mathutils.bvhtree import BVHTree; from mathutils.kdtree import KDTree
T0=time.time(); say=lambda *a:print(f'[{time.time()-T0:.0f}]',*a,flush=True); K=knight(); D=bpy.data
for o in K.objs:
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
_o=next(o for o in K.objs if o.name=='kabuto_slit'); _c=np.empty(len(_o.data.vertices)*3,np.float32); _o.data.vertices.foreach_get('co',_c); _c=_c.reshape(-1,3); _z=_c[:,2].mean(); _c[:,2]=_z+(_c[:,2]-_z)*1.8; _c[:,1]-=.0025; _o.data.vertices.foreach_set('co',_c.ravel())     # the burning slit has to be seen from the game camera
say('all faces point outward')
K.pose('bind'); bpy.ops.wm.save_as_mainfile(filepath=G+'/high.blend',compress=False,copy=True); say('high saved'); D=bpy.data; N={o.name:o for o in K.objs}
DET=re.compile(r'(rivets?|bolts\d?|_rv\d?|_r\d?|_riv[AB]|_lrv\d|_saddlerv|_crestb|_b|_seam\d?|_lseam\d|_line|_saddleline|_armline|_fringe|_wire|_crests|_ribs\d?(_[oi])?|_slots\d|_threads|_band[A2]?|_pivot1?|_keel|_cop_keel|_visor_crease|_crest|_collarb|_capbolts|_portbolts_[lr]|_light|_emitters|_etch|_trim_[rf]|_panel_rim)$')
KEEP={'kabuto_horn_r','kabuto_hornroot_r','kabuto_slit','kabuto_crest','hakama_buckle_light','hakama_tassel_b','hakama_cord_b','hakama_loop_r','hakama_loop_r2'}
DROP=re.compile(r'(undersuit_spine|undersuit_knee|undersuit_hipj|undersuit_elbow|undersuit_ankle|undersuit_neck|legs_upper_act|threads)')
co=lambda o:(lambda c:(o.data.vertices.foreach_get('co',c),c.reshape(-1,3))[1])(np.empty(len(o.data.vertices)*3,np.float32))
area=lambda o:(lambda a:(o.data.polygons.foreach_get('area',a),float(a.sum())*1e4)[1])(np.empty(len(o.data.polygons),np.float32))
C={o.name:co(o) for o in K.objs}; mirror={}; own=[]
for o in K.objs:
    b=N.get(o.name[:-2]) if o.name.endswith('_m') else None
    if b and len(b.data.vertices)==len(o.data.vertices) and np.abs(C[b.name]*(-1,1,1)-C[o.name]).max()<.0015: mirror[o.name]=b.name
    else: own.append(o)
say('own',len(own),'mirrored',len(mirror))
base=lambda n:re.sub(r'_m$','',n); lows=[]; det=[]
for o in own:
    n=base(o.name); a=area(o)
    if 'threads' in n: continue
    (det if (n not in KEEP and (DET.search(n) or a<6)) else lows).append(o)
say('meshes',len(lows),'details',len(det))
# ---- light copies
DENS=dict(undersuit=.40,cloth=1.15,kabuto=2.5,bushi=1.3,arms=2.0,hakama=.75,ashi=1.45,cape=.5,katana=2.6)
def unwrap_ring(m):
    """the last column of a closed tube joins u = .95 with u = 0: give those corners the far value"""
    u=np.empty(len(m.loops)*2,np.float32); q=m.uv_layers[0].data; q.foreach_get('uv',u); u=u.reshape(-1,2); st=np.empty(len(m.polygons),np.int32); m.polygons.foreach_get('loop_start',st)
    f=u[st[:,None]+np.arange(4),0]; w=np.ptp(f,axis=1)>.5; k=(st[w,None]+np.arange(4)).ravel(); k=k[u[k,0]<.3]; u[k,0]+=.95; q.foreach_set('uv',u.ravel())
def light(o):
    m=o.data.copy(); o.name.startswith('cloth') and unwrap_ring(m); m.name='L_'+o.name; l=D.objects.new('L_'+o.name,m); bpy.context.scene.collection.objects.link(l); a=area(o); p=o['part']
    bm=bmesh.new(); bm.from_mesh(m); left=set(bm.verts); comps=[]
    while left:
        x=left.pop(); st=[x]; c=[x]
        while st:
            y=st.pop()
            for e in y.link_edges:
                z=e.other_vert(y)
                if z in left: left.discard(z); st.append(z); c.append(z)
        cs=np.array([v.co for v in c]); comps.append((float(np.linalg.norm(np.ptp(cs,axis=0))),c))
    big=max(c[0] for c in comps); kill=[v for d,c in comps if d<.013 and d<big*.5 for v in c]
    if kill: bmesh.ops.delete(bm,geom=kill,context='VERTS'); bm.to_mesh(m)
    bm.free(); a=area(l); q=36+.72*(2.4 if re.search('cord|_tie|age_loop|age_wrap|age_end',o.name) else 1.)*(4. if o.name=='kabuto_mask' else 6. if o.name=='kabuto_slit' else 1.)*DENS.get('cloth' if o.name.startswith('cloth') else p,1.6)*a
    for g in o.vertex_groups: (l.vertex_groups.get(g.name) or l.vertex_groups.new(name=g.name))
    tri=sum(len(f.vertices)-2 for f in m.polygons)
    if o.get('bones')=='weights' or o.name.startswith('cloth'): pass
    if q<tri: x=l.modifiers.new('D','DECIMATE'); x.ratio=q/tri; x.use_collapse_triangulate=True
    else: l.modifiers.new('T','TRIANGULATE')
    dg=bpy.context.evaluated_depsgraph_get(); e=D.meshes.new_from_object(l.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); l.modifiers.clear(); l.data=e; D.meshes.remove(m); return l
L={}
for o in lows: L[o.name]=light(o)
say('light tris',sum(len(l.data.polygons) for l in L.values()))
# ---- which faces can ever be seen: rays to the outside in several poses, both halves; cloth never hides armour
rng=np.random.default_rng(4); dirs=rng.normal(size=(56,3)); dirs/=np.linalg.norm(dirs,axis=1)[:,None]
ents=[(n,None) for n in L]+[(b,m) for m,b in mirror.items() if b in L]; seen={n:np.zeros(len(l.data.polygons),bool) for n,l in L.items()}
def mats(name):
    K.pose(name); pb=K.arm.pose.bones; return {b.name:np.array(b.matrix@K.arm.data.bones[b.name].matrix_local.inverted()) for b in pb}
geo={n:(co(l),np.array([p.vertices[:] for p in l.data.polygons])) for n,l in L.items()}
wts={}
for n,l in L.items():
    if N[n].get('bones')=='weights': wts[n]=[[(l.vertex_groups[g.group].name,g.weight) for g in v.groups] for v in l.data.vertices]
sw=lambda b:b[:-2]+{'_L':'_R','_R':'_L'}.get(b[-2:],b[-2:])
def place(n,m,M):
    v=geo[n][0].astype(float)*((-1,1,1) if m else 1); h=np.c_[v,np.ones(len(v))]
    if n in wts:
        r=np.zeros_like(v); t=np.zeros(len(v))
        B={}
        for i,w in enumerate(wts[n]):
            for b,x in w: B.setdefault(sw(b) if m else b,[]).append((i,x))
        for b,q in B.items():
            if b not in M: continue
            i=np.array([a for a,_ in q]); x=np.array([z for _,z in q]); r[i]+=(h[i]@M[b].T)[:,:3]*x[:,None]; t[i]+=x
        return r/np.maximum(t,1e-6)[:,None]
    return (h@M[N[m or n]['bone']].T)[:,:3]
for pose in ('bind','idle','attack@4','move@8','death@50','spawn@10'):
    M=mats(pose); V=[];F=[];own_=[];k=0;solid=[]
    for n,m in ents:
        v=place(n,m,M); f=geo[n][1]; f=f[:,::-1] if m else f
        V.append(v);F.append(f+k);k+=len(v);own_.append((n,len(f)))
    V=np.concatenate(V);F=np.concatenate(F); isc=np.concatenate([np.full(c,n.startswith(('cloth','cape_'))) for n,c in own_]); tr=BVHTree.FromPolygons(V.tolist(),F[~isc].tolist()); tc=BVHTree.FromPolygons(V.tolist(),F.tolist())
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; nn=np.cross(b-a,c-a); nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-12)[:,None]; ce=(a+b+c)/3; i=0
    for n,cnt in own_:
        s=seen[n]
        for j in range(cnt):
            if s[j]: continue
            q=i+j; w=nn[q]; p=Vector(ce[q]+w*.0012)
            hit=0
            for d in dirs:
                if d@w<=.08: continue
                if tr.ray_cast(p,Vector(d),1.2)[0] is None:
                    hit+=1
                    if hit>=4: s[j]=True; break
        i+=cnt
    say(pose,'seen',sum(int(s.sum()) for s in seen.values()),'of',sum(map(len,seen.values())))
K.pose('bind')
for n,l in list(L.items()):
    bm=bmesh.new(); bm.from_mesh(l.data); bm.faces.ensure_lookup_table(); s=seen[n].copy()
    # keep a ring round seen faces so that no hole opens at a grazing view
    for f in bm.faces:
        if seen[n][f.index]:
            for e in f.edges:
                for g in e.link_faces: s[g.index]=True
    drop=[f for f in bm.faces if not s[f.index]]
    if DROP.search(n) and s.mean()<.10: drop=list(bm.faces)
    bmesh.ops.delete(bm,geom=drop,context='FACES'); bmesh.ops.dissolve_degenerate(bm,dist=1e-5,edges=bm.edges); bmesh.ops.triangulate(bm,faces=bm.faces)
    if len(bm.faces)<4: bm.free(); D.objects.remove(l); del L[n]; continue
    bm.to_mesh(l.data); bm.free()
say('kept',len(L),'objects',sum(len(l.data.polygons) for l in L.values()),'tris without mirrored halves')
json.dump(dict(mirror=mirror,det=[o.name for o in det]),open(G+'/names.json','w'))
import collections; pc=collections.Counter()
for n,l in L.items(): pc[N[n]['part']]+=len(l.data.polygons)
say(dict(pc)); m2={b for b in mirror.values()}; say('whole knight',sum(len(l.data.polygons)*(2 if n in m2 else 1) for n,l in L.items()))
# ---- small things belong to the plate they sit on
tree={n:BVHTree.FromPolygons([v.co for v in l.data.vertices],[p.vertices[:] for p in l.data.polygons]) for n,l in L.items()}; boxes={n:(co(l).min(0)-.02,co(l).max(0)+.02) for n,l in L.items()}; host={}
for o in det:
    c=C[o.name]; s=c[rng.integers(0,len(c),40)]; best=collections.Counter()
    for p in s:
        r=[(d,n) for n in L if (p>=boxes[n][0]).all() and (p<=boxes[n][1]).all() for d in [tree[n].find_nearest(Vector(p),.02)[3]] if d is not None]
        if r: best[min(r)[1]]+=1
    for n,k in best.items():
        if k>=4: host.setdefault(n,[]).append(o.name)
say('details with a host',len({x for v in host.values() for x in v}),'of',len(det))
# ---- bake groups: neighbours never share one
CE=.007; vox={}
for n in L:
    q=set()
    for x in [n]+host.get(n,[]): q|=set(map(tuple,np.unique(np.floor(C[x]/CE).astype(int),axis=0)))
    vox[n]=q
near={n:{(a+i,b+j,c+k) for a,b,c in vox[n] for i in(-1,0,1) for j in(-1,0,1) for k in(-1,0,1)} for n in L}
bb={n:(np.array(list(near[n])).min(0),np.array(list(near[n])).max(0)) for n in L}; order=sorted(L,key=lambda n:-len(vox[n])); grp={}
for n in order:
    used=set()
    for m,g in grp.items():
        if g in used or (bb[n][0]>bb[m][1]).any() or (bb[m][0]>bb[n][1]).any(): continue
        if not near[n].isdisjoint(vox[m]): used.add(g)
    g=0
    while g in used: g+=1
    grp[n]=g
say('bake groups',max(grp.values())+1,collections.Counter(grp.values()))
json.dump(dict(host=host,grp=grp,mirror=mirror),open(G+'/groups.json','w'))
# ---- shading and texture layout
me=[]
for n,l in L.items():
    l.data.materials.clear(); l.data.polygons.foreach_set('use_smooth',[True]*len(l.data.polygons)); l.data.set_sharp_from_angle(angle=math.radians(62))
    l['src']=n; me.append(l)
    if n.startswith('cloth') and l.data.uv_layers: continue
    for u in list(l.data.uv_layers): l.data.uv_layers.remove(u)
    l.data.uv_layers.new(name='UVMap')
bpy.ops.object.select_all(action='DESELECT') if bpy.context.object else None
for o in bpy.context.view_layer.objects: o.select_set(False)
cl=[l for l in me if l['src'].startswith('cloth')]; ot=[l for l in me if l not in cl]
for l in cl:                                # cloth is a closed bag: outside and lining lie on the same spot of the weave, move the lining away
    u=np.empty(len(l.data.loops)*2,np.float32); q=l.data.uv_layers[0].data; q.foreach_get('uv',u); u=u.reshape(-1,3,2); d1,d2=u[:,1]-u[:,0],u[:,2]-u[:,0]; neg=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]<0; u[neg]+=(50,0); q.foreach_set('uv',u.ravel()); print(l.name,'lining faces',int(neg.sum()),'of',len(neg))
import heapq
def charts(m,lim=.42):
    """connected patches that bend less than about 65 degrees from their mean direction; borders become seams"""
    bm=bmesh.new(); bm.from_mesh(m); bm.faces.ensure_lookup_table(); F=bm.faces; n=len(F); lab=[-1]*n; ar=[f.calc_area() for f in F]; k=0; S=[]
    for s0 in sorted(range(n),key=lambda i:-ar[i]):
        if lab[s0]>=0: continue
        lab[s0]=k; av=F[s0].normal*ar[s0]; h=[]; c=0
        def push(f):
            nonlocal c
            for e in f.edges:
                if not e.smooth and e.calc_face_angle(0)>1.4: continue
                for g in e.link_faces:
                    if lab[g.index]<0: c+=1; heapq.heappush(h,(1-g.normal.dot(av.normalized()),c,g.index))
        push(F[s0])
        while h:
            d,_,i=heapq.heappop(h)
            if lab[i]>=0 or F[i].normal.dot(av.normalized())<lim: continue
            lab[i]=k; av+=F[i].normal*ar[i]; push(F[i])
        S.append(av); k+=1
    for _ in range(3):                      # crumbs join the neighbour they share most border with
        cnt=collections.Counter(lab)
        for f in F:
            if cnt[lab[f.index]]>5: continue
            w=collections.Counter()
            for e in f.edges:
                for g in e.link_faces:
                    if lab[g.index]!=lab[f.index] and f.normal.dot(g.normal)>-.2 and S[lab[g.index]].normalized().dot(f.normal)>.1: w[lab[g.index]]+=e.calc_length()
            if w: cnt[lab[f.index]]-=1; lab[f.index]=w.most_common(1)[0][0]; cnt[lab[f.index]]+=1
    for e in bm.edges: e.seam=len(e.link_faces)!=2 or lab[e.link_faces[0].index]!=lab[e.link_faces[1].index]
    bm.to_mesh(m); bm.free(); return len(set(lab))
say('charts',sum(charts(l.data) for l in ot))
for l in ot: l.select_set(True)
bpy.context.view_layer.objects.active=ot[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED',fill_holes=True,correct_aspect=False,margin=0)
bpy.ops.object.mode_set(mode='OBJECT'); say('unwrapped')
for l in me: l.data.uv_layers[0].name='UVMap'; l.data.uv_layers.active_index=0; l.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
W=dict(kabuto=1.6,bushi=1.1,arms=1.05,hakama=.92,ashi=.95,cape=.62,katana=1.5,undersuit=.55)
for l in me:
    u=l.data.uv_layers[0].data; a=np.empty(len(u)*2,np.float32); u.foreach_get('uv',a); a=a.reshape(-1,3,2); from bpy_extras import mesh_utils as MU; ar=np.empty(len(l.data.polygons),np.float32); l.data.polygons.foreach_get('area',ar)
    for isl in MU.mesh_linked_uv_islands(l.data):       # every island gets the same texels per metre: Blender leaves some tiny ones far too large
        x=a[isl]; d1,d2=x[:,1]-x[:,0],x[:,2]-x[:,0]; t=float(np.abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]).sum()/2); m=x.reshape(-1,2).min(0); k=math.sqrt(max(float(ar[isl].sum()),1e-9)/max(t,1e-12)); size=float(np.ptp(x.reshape(-1,2),axis=0).max())*k; far=float(np.ptp(np.array([v.co for f in isl[:400] for v in [l.data.vertices[i] for i in l.data.polygons[f].vertices]]),axis=0).max()); k*=min(1.,3*far/max(size,1e-9)) if len(isl)<400 else 1.; a[isl]=(x-m)*k
    a=a.ravel(); a*=.70 if l['src'].startswith('cloth') else (3. if l['src']=='kabuto_mask' else W.get(N[l['src']]['part'],1.)); u.foreach_set('uv',a)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM',rotate=True,rotate_method='ANY',scale=True,margin_method='FRACTION',margin=.0009,shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); say('packed')
from bpy_extras import mesh_utils; q=sorted(((len(mesh_utils.mesh_linked_uv_islands(l.data)),l.name) for l in me),reverse=True); say('islands',sum(x[0] for x in q),q[:12])
ua=wa=0
for l in me:
    u=np.empty(len(l.data.loops)*2,np.float32); l.data.uv_layers[0].data.foreach_get('uv',u); u=u.reshape(-1,3,2); ua+=np.abs(np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0])).sum()/2; wa+=area(l)/1e4
say('texture used %.2f, area %.2f m2, texels per metre at 4096: %.0f'%(ua,wa,math.sqrt(ua/wa)*4096))
st=[]
for l in ot:
    u=np.empty(len(l.data.loops)*2,np.float32); l.data.uv_layers[0].data.foreach_get('uv',u); u=u.reshape(-1,3,2); d=np.cross(np.c_[u[:,1]-u[:,0],np.zeros(len(u))],np.c_[u[:,2]-u[:,0],np.zeros(len(u))])[:,2]; st.append((int((d<0).sum()) if (d<0).sum()<len(d)/2 else int((d>0).sum()),l.name))
say('folded',sum(x[0] for x in st),sorted(st,reverse=True)[:6])
D.libraries.write(G+'/low.blend',set(me),compress=False); say('LOW OK')
