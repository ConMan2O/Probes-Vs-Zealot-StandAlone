"""game engines hide the back of a face, Blender shows it: finds pieces whose outside points inward"""
import bpy,sys,numpy as np,random,math; from mathutils import Vector; from mathutils.bvhtree import BVHTree
def check(o,flip=False,n=260000):
    me=o.data; me.calc_loop_triangles(); V=[v.co.copy() for v in me.vertices]; P=[tuple(p.vertices) for p in me.polygons]; N=[p.normal.copy() for p in me.polygons]; t=BVHTree.FromPolygons(V,P)
    par=list(range(len(V)))
    def f(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    key={}
    for i,v in enumerate(V):
        k=tuple(round(c,5) for c in v)
        if k in key: par[f(i)]=f(key[k])
        else: key[k]=i
    for p in P:
        a=f(p[0])
        for b in p[1:]: par[f(b)]=a
    comp=[f(p[0]) for p in P]; F={}; random.seed(1); c=Vector((0,0,1.05))
    for i in range(n):
        q=random.randrange(len(P)); p=me.polygons[q]; w=[random.random() for _ in p.vertices]; s=sum(w); a=sum((V[v]*x for v,x in zip(p.vertices,w)),Vector())/s; d=Vector([random.gauss(0,1) for _ in range(3)]).normalized()
        h=t.ray_cast(a+d*6,-d)
        if h[0] and h[2]==q: e=F.setdefault(comp[q],[0,0]); e[0 if N[q].dot(d)>0 else 1]+=1
    gn={g.index:g.name for g in o.vertex_groups}; size={}
    for x in comp: size[x]=size.get(x,0)+1
    bad=[k for k,(a,b) in F.items() if b>a and b>3]; tot=sum(a+b for a,b in F.values()); print('back hits %.2f%%'%(100*sum(b for a,b in F.values())/tot),'components',len(size),'inward',len(bad),'faces',sum(size[k] for k in bad))
    for k in sorted(bad,key=lambda k:-size[k])[:25]: print('  ',size[k],'faces',F[k],[gn[g.group] for g in me.vertices[k].groups],tuple(round(x,2) for x in V[k]))
    mixed=[(size[k],F[k],[gn[g.group] for g in me.vertices[k].groups],tuple(round(x,2) for x in V[k])) for k in F if k not in bad and F[k][1]>12 and F[k][1]>.15*F[k][0]]; print('mixed',len(mixed),sorted(mixed,key=lambda x:-x[1][1])[:14])
    if flip:                              # thin sheets seen from both sides (the burning cores of the split blades) get a second side
        import bmesh
        s=set(bad)|{k for k in F if F[k][1]>12 and F[k][1]>.15*F[k][0]}; bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); L=[q for q in range(len(P)) if comp[q] in s]; bk=[]
        for q in L:
            p=me.polygons[q]; a=p.center; e=[0,0]
            for _ in range(160):
                d=Vector([random.gauss(0,1) for _ in range(3)]).normalized(); h=t.ray_cast(a+d*6,-d)
                if h[0] and h[2]==q: e[0 if N[q].dot(d)>0 else 1]+=1
            if e[1]: bk.append(bm.faces[q])
        ge=bmesh.ops.duplicate(bm,geom=bk)['geom']; bmesh.ops.reverse_faces(bm,faces=[g for g in ge if isinstance(g,bmesh.types.BMFace)]); bm.to_mesh(me); bm.free(); me.update(); print('second side for',len(bk),'of',len(L),'faces')
    return len(bad)
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=__import__('os').path.dirname(__import__('os').path.abspath(__file__)).replace(chr(92),'/')+'/../../art-units/Hunter_Anvil_mesh.blend'); check(bpy.data.objects['Hunter_Anvil'])
