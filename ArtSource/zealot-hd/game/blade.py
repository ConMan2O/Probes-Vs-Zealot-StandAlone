import bpy,numpy as np; G=__import__('os').path.dirname(__import__('os').path.abspath(__file__)).replace(chr(92),'/')
bpy.ops.wm.open_mainfile(filepath=G+'/Hunter_mesh.blend'); o=bpy.data.objects['Hunter']; me=o.data; me.calc_loop_triangles(); g=o.vertex_groups['Blade_R'].index
ok=np.array([any(x.group==g for x in v.groups) for v in me.vertices]); co=np.array([v.co for v in me.vertices]); uv=np.array([l.uv for l in me.uv_layers[0].data])
T=[(t.vertices[:],t.loops[:]) for t in me.loop_triangles if ok[t.vertices[0]]]; P=co[ok]; c=P.mean(0); w,v=np.linalg.eigh(np.cov((P-c).T)); ax=v[:,::-1]
np.savez(G+'/blade.npz',p=np.array([[(co[i]-c)@ax for i in a] for a,_ in T],np.float32),uv=np.array([[uv[i] for i in b] for _,b in T],np.float32)); q=(P-c)@ax; print('blade',len(T),q.min(0),q.max(0)); h=np.histogram(q[:,0],16); print(h); print([round(float(np.abs(q[(q[:,0]>=a)&(q[:,0]<b),1]).max()),3) for a,b in zip(h[1],h[1][1:]) if ((q[:,0]>=a)&(q[:,0]<b)).any()])
