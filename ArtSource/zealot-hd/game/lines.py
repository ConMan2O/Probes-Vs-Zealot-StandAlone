"""the light seams of parts/tech.py as paths, with every texel of the game mesh near them: lines.npz. maps.py paints the glow along them, because a raised
line that is thinner than a finger is lost in the bake. blender -b -P lines.py (after final.py)"""
import bpy,sys,os,numpy as np; G=os.path.dirname(os.path.abspath(__file__)).replace(chr(92),'/'); sys.path[:0]=[G+'/..',G+'/../parts']
import assemble,hd; hd.reset(); tech=assemble.imp('tech'); L=[]; own=tech.drape
def line(name,region,pts,bone,w=.0042,dash=0):
    X,N=own(region,pts); L.append((name,np.array(X,np.float32),np.array(N,np.float32),dash)); b=hd.Buf(); hd._block(b,hd.frame(X[0],N[0],X[1]-X[0]),(.002,.002,.002),'glow',0); return b.make(name,bone,40)
tech.line=line; tech.build(); out=[]
for n,X,N,d in L:
    out.append((X,N,d))
    if 'keel' not in n: out.append((X*(-1,1,1),N*(-1,1,1),d))
bpy.ops.wm.open_mainfile(filepath=G+'/Hunter_mesh.blend'); me=bpy.data.objects['Hunter'].data; me.calc_loop_triangles(); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); T=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3); K=np.empty(len(T)*3,int); me.loop_triangles.foreach_get('loops',K); K=K.reshape(-1,3)
P=co[T]; c=P.mean(1); r=np.linalg.norm(P-c[:,None],axis=2).max(1); nn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-12); R={}
for i,(X,N,d) in enumerate(out):
    D=np.linalg.norm(c[:,None]-X[None],axis=2); j=D.argmin(1); q=(D.min(1)<r+.022)&((nn*N[j]).sum(1)>.25); R[f'p{i}']=P[q].astype(np.float32); R[f'u{i}']=uv[K[q]].astype(np.float32); R[f'x{i}']=X; R[f'n{i}']=N; R[f'd{i}']=d; print('LINE',i,len(X),'triangles',int(q.sum()),'length %.2f'%np.linalg.norm(np.diff(X,axis=0),axis=1).sum())
np.savez_compressed(G+'/lines.npz',n=len(out),**R)
