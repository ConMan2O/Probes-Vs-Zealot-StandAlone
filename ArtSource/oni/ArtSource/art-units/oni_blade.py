"""A broader blade for the Oni, so it still reads from the game camera.  blender -b --factory-startup -P oni_blade.py -- <mesh in> <mesh out>
Run once, between final.py and oni.py."""
import bpy,sys,numpy as np
src,dst=sys.argv[sys.argv.index('--')+1:][:2];WIDE,THICK=2.3,8
bpy.ops.wm.open_mainfile(filepath=src)
o=next(o for o in bpy.data.objects if o.type=='MESH' and 'Blade_R' in o.vertex_groups);m=o.data;g=o.vertex_groups['Blade_R'].index
idx=np.array([v.index for v in m.vertices if any(q.group==g and q.weight>.5 for q in v.groups)])
co=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',co);co=co.reshape(-1,3);p=co[idx].astype('d');c=p.mean(0)
_,_,ax=np.linalg.svd(p-c,full_matrices=False);q=(p-c)@ax.T;print('BLADE verts',len(idx),'size',np.ptp(q,axis=0).round(4))
# The blade is curved: widen around its own middle line. A cubic is enough for the bend.
t=q[:,0];mid=[np.polyval(np.polyfit(t,q[:,k],3),t) for k in (1,2)]
u=(t-t.min())/np.ptp(t);u=u if abs(q[u<.05,1]).max()>=abs(q[u>.95,1]).max() else u
ease=np.clip(np.minimum(u,1-u)/.04,0,1)      # guard and point keep their place
for k,(f,l) in enumerate(((WIDE,mid[0]),(THICK,mid[1])),1):q[:,k]=l+(q[:,k]-l)*(1+(f-1)*ease)
co[idx]=(q@ax+c).astype('f');m.vertices.foreach_set('co',co.ravel());m.update()
print('BLADE now',np.ptp(q,axis=0).round(4));bpy.ops.wm.save_as_mainfile(filepath=dst,compress=True)
