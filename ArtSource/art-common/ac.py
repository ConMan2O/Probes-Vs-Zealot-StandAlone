"""art-common: shared mesh / material / bake / rig / anim / export / render kit (Blender 5.2, headless). See README.md."""
import bpy, bmesh, math, os, random, struct, zlib, contextlib, time
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion

ROOT = (__import__('os').path.abspath(__file__).replace(chr(92),'/').split('/ArtSource/')[0]+"")
RES = ROOT + "/Assets/Hunt/Art/Resources"
TEX = RES + "/Tex"
FPS = 30
GLOW = 1.3     # preview emission strength; Unity should use a similar HDR multiplier

# ------------------------------------------------------------------ materials
# color (sRGB hex), metal, rough, wear color, wear amount, grime amount, variation, extra
ROLES = {
 'porcelain':  ('cfdcda', .10, .34, '5d6a70', .75, .75, .10, None),
 'teal':       ('0f7f8c', .35, .36, 'a9c6c8', .80, .70, .12, None),
 'hull':       ('27374c', .55, .42, '8fa3b5', .80, .60, .14, None),
 'carbon':     ('323948', .55, .40, '8d97a8', .85, .45, .16, None),
 'vermilion':  ('c42a12', .30, .34, 'f0b890', .85, .75, .12, None),
 'crimson':    ('5e130f', .45, .38, 'c98a70', .85, .60, .14, None),
 'titanium':   ('77869a', .85, .36, 'd5dde4', .70, .75, .12, None),
 'gold':       ('d8942c', .90, .30, 'ffe0a0', .70, .70, .10, None),
 'dark_metal': ('1b2029', .75, .46, '7c8794', .80, .50, .18, None),
 'steel':      ('9aa7b2', .95, .28, 'e8eef2', .60, .75, .10, None),
 'rubber':     ('10131a', .00, .72, '2c323c', .50, .40, .10, 'ribs'),
 'copper':     ('b56a3c', .95, .34, 'ffc9a0', .70, .80, .12, None),
 'white_paint':('e6e2d6', .05, .45, '4d545c', 1.0, .80, .06, None),
 'hazard':     ('e8a21c', .05, .45, '50565e', 1.0, .80, .06, 'hazard'),
 'vent':       ('151a23', .70, .50, '6e7a88', .50, .30, .05, 'slats'),
 'glass':      ('07131c', .10, .08, '30404c', .20, .20, .00, None),
}
GLOWS = {'glow_cyan':('18d8ff','d8fbff'), 'glow_ember':('ff4e0a','ffc070'), 'glow_hot':('ff9632','fff0c8'), 'glow_gold':('ffa61e','fff0b8'), 'glow_violet':('9a5cff','e6d8ff'),
         'glow_white':('dfeaff','ffffff'), 'glow_red':('ff1410','ff9080'), 'glow_green':('28ff70','d8ffe0')}
# own materials: ac.CUSTOM['crystal_blue'] = fn(N, c) -> dict(color=, metal=, rough=, emis=, height=)
#   N = node DSL (N.noise/ramp/mix/fmix/m/vm/ao/attr/n), c = dict(local,rand,inner,h,frand,co,z,geo). values: socket or constant.
CUSTOM = {}

def _lin(h):
    c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]
hexlin=_lin

def _issock(v): return isinstance(v,bpy.types.NodeSocket)

class _NT:
    """tiny node-building DSL"""
    def __init__(s,nt): s.nt=nt; s.i=0
    def n(s,t,**kw):
        n=s.nt.nodes.new(t); s.i+=1; n.location=(s.i%12*180,-(s.i//12)*220)
        for k,v in kw.items(): setattr(n,k,v)
        return n
    def set(s,sock,v):
        if _issock(v): s.nt.links.new(v,sock)
        else:
            if sock.type=='RGBA' and len(v)==3: v=(*v,1)
            sock.default_value=v
    def m(s,op,a,b=0.,c=0.,clamp=False):
        n=s.n('ShaderNodeMath',operation=op,use_clamp=clamp)
        for i,v in enumerate((a,b,c)): s.set(n.inputs[i],v)
        return n.outputs[0]
    def vm(s,op,a,b=(0,0,0),scale=None):
        n=s.n('ShaderNodeVectorMath',operation=op); s.set(n.inputs[0],a); s.set(n.inputs[1],b)
        if scale is not None: s.set(n.inputs['Scale'],scale)
        return n.outputs['Value'] if op in('DOT_PRODUCT','LENGTH') else n.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        n=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode,clamp_factor=True)
        s.set(n.inputs[0],f); s.set(n.inputs[6],a); s.set(n.inputs[7],b); return n.outputs[2]
    def fmix(s,f,a,b):
        n=s.n('ShaderNodeMix',data_type='FLOAT',clamp_factor=True); s.set(n.inputs[0],f); s.set(n.inputs[2],a); s.set(n.inputs[3],b); return n.outputs[0]
    def ramp(s,v,lo,hi,a=0.,b=1.):
        n=s.n('ShaderNodeMapRange',clamp=True,interpolation_type='SMOOTHSTEP')
        for i,x in enumerate((v,lo,hi,a,b)): s.set(n.inputs[i],x)
        return n.outputs[0]
    def attr(s,name,vec=False):
        n=s.n('ShaderNodeAttribute',attribute_name=name); return n.outputs['Vector'] if vec else n.outputs['Fac']
    def noise(s,co,scale,detail=4,rough=.55):
        n=s.n('ShaderNodeTexNoise'); s.set(n.inputs['Vector'],co); n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=rough; return n.outputs[0]
    def ao(s,dist,inside=False,samples=12):
        n=s.n('ShaderNodeAmbientOcclusion',inside=inside,only_local=True,samples=samples)
        if inside: n.name='AO_IN'
        n.inputs['Distance'].default_value=dist; return n.outputs['AO']

def material(role, height=1.0, scale=1.0):
    """Procedural material. height = model height in m (top-light gradient, ground dust); scale = detail size multiplier."""
    name='AC_'+role
    if name in bpy.data.materials: return bpy.data.materials[name]
    mat=bpy.data.materials.new(name); mat.use_nodes=True; nt=mat.node_tree; nt.nodes.clear(); N=_NT(nt)
    local=N.attr('ac_local',True); rand=N.attr('ac_rand'); inner=N.attr('ac_in'); h=N.attr('ac_h'); frand=N.attr('ac_frand')
    co=N.vm('ADD',local,N.vm('SCALE',(17.3,5.1,9.7),scale=rand))
    n_big=N.noise(co,4.5/scale,3); n_mid=N.noise(co,16/scale,5,.65); n_fine=N.noise(co,75/scale,4,.7)
    geo=N.n('ShaderNodeNewGeometry'); pos=N.n('ShaderNodeSeparateXYZ'); N.set(pos.inputs[0],geo.outputs['Position']); z=N.m('DIVIDE',pos.outputs[2],height)
    if role in CUSTOM:
        d=CUSTOM[role](N,dict(local=local,rand=rand,inner=inner,h=h,frand=frand,co=co,z=z,geo=geo))
        base=d['color']; metal=d.get('metal',0.); rough=d.get('rough',.5); emis=d.get('emis',(0.,0.,0.)); hgt=d.get('height',0.)
    elif role in GLOWS:
        a,b=map(_lin,GLOWS[role])
        edge=N.ramp(N.ao(.03*scale,True),.45,.95)              # hot centre, coloured rim
        col=N.mix(N.m('MULTIPLY',edge,.32),a,b)
        col=N.mix(N.m('MULTIPLY',N.ramp(n_mid,.35,.7),.25),col,a)
        base=N.mix(.75,col,(0,0,0)); metal=0.; rough=.35; emis=col; hgt=N.m('MULTIPLY',h,.5)
    else:
        c,metal0,rough0,wc,wear,grime,var,extra=ROLES[role]; c=_lin(c); wc=_lin(wc)
        vary=N.m('ADD',1.,N.m('MULTIPLY',N.m('SUBTRACT',N.m('ADD',N.m('MULTIPLY',rand,.7),N.m('MULTIPLY',n_big,.8)),.75),var*2.6))
        base=N.mix(1.,c,N.vm('SCALE',(1,1,1),scale=vary),'MULTIPLY')
        shift=N.fmix(N.m('GREATER_THAN',frand,.55),.78,1.16)   # recessed panel interiors shift value so plating reads
        base=N.mix(N.m('MULTIPLY',inner,.85),base,N.vm('SCALE',base,scale=shift))
        if extra=='hazard':
            s=N.n('ShaderNodeSeparateXYZ'); N.set(s.inputs[0],local)
            f=N.m('FRACT',N.m('MULTIPLY',N.m('ADD',N.m('ADD',s.outputs[0],s.outputs[1]),s.outputs[2]),9./scale))
            base=N.mix(N.m('GREATER_THAN',f,.5),base,(.012,.014,.02))
        metal=metal0; rough=N.m('ADD',rough0,N.m('MULTIPLY',N.m('SUBTRACT',n_mid,.5),.30)); hgt=N.m('MULTIPLY',h,1.)
        if extra in('slats','ribs'):
            s=N.n('ShaderNodeSeparateXYZ'); N.set(s.inputs[0],local); w=(.016 if extra=='slats' else .012)*scale
            f=N.ramp(N.m('DIVIDE',N.m('PINGPONG',s.outputs[2],w),w),.25,.75)
            hgt=N.m('ADD',hgt,N.m('MULTIPLY',f,.9)); base=N.mix(N.m('MULTIPLY',f,.8),N.vm('SCALE',base,scale=.35),N.vm('SCALE',base,scale=2.2))
        scr=N.noise(N.vm('MULTIPLY',co,(9,60,9)),1.3/scale,2,.6); scr=N.ramp(scr,.70,.74)
        # wear on convex edges
        convex=N.m('SUBTRACT',1.,N.ao(.022*scale,True)); wm=N.ramp(N.m('ADD',convex,N.m('MULTIPLY',N.m('SUBTRACT',n_mid,.5),.75)),.30,.50)
        chips=N.m('MULTIPLY',N.ramp(n_fine,.62,.68),N.ramp(n_big,.50,.66))
        wm=N.m('MULTIPLY',N.m('MAXIMUM',wm,N.m('MULTIPLY',N.m('MAXIMUM',chips,scr),.45)),wear,clamp=True)
        base=N.mix(wm,base,wc); metal=N.fmix(wm,metal,.9 if metal0>.02 else metal0); rough=N.fmix(wm,rough,.30)
        # grime in cavities + low down
        cav=N.m('SUBTRACT',1.,N.ao(.10*scale)); g=N.ramp(N.m('ADD',cav,N.m('MULTIPLY',N.m('SUBTRACT',n_mid,.5),.7)),.18,.75)
        low=N.m('MULTIPLY',N.ramp(z,.28,.0),N.ramp(n_big,.25,.65)); g=N.m('MULTIPLY',N.m('MAXIMUM',g,N.m('MULTIPLY',low,.7)),grime,clamp=True)
        base=N.mix(g,base,N.mix(.35,(.016,.015,.017),base)); rough=N.fmix(g,rough,.82); metal=N.fmix(g,metal,.1)
        # grooves
        gr=N.ramp(N.m('MULTIPLY',h,-1.),.15,.75); base=N.mix(N.m('MULTIPLY',gr,.9),base,(.006,.007,.010)); rough=N.fmix(gr,rough,.8)
        # painterly top light so units read from the RTS camera
        up=N.n('ShaderNodeSeparateXYZ'); N.set(up.inputs[0],geo.outputs['Normal'])
        lit=N.m('MULTIPLY',N.ramp(z,.0,1.,.74,1.12),N.ramp(up.outputs[2],-1.,1.,.80,1.12)); base=N.mix(1.,base,N.vm('SCALE',(1,1,1),scale=lit),'MULTIPLY')
        emis=(0.,0.,0.); hgt=N.m('ADD',hgt,N.m('ADD',N.m('MULTIPLY',n_fine,.05),N.m('MULTIPLY',wm,-.10)))
    bv=N.n('ShaderNodeBevel',samples=8); bv.inputs[0].default_value=.007*scale
    bp=N.n('ShaderNodeBump'); bp.name='BUMP'; bp.inputs['Strength'].default_value=1.; bp.inputs['Distance'].default_value=.006*scale; N.set(bp.inputs['Height'],hgt); N.set(bp.inputs['Normal'],bv.outputs[0])
    p=N.n('ShaderNodeBsdfPrincipled'); N.set(p.inputs['Base Color'],base); N.set(p.inputs['Metallic'],metal); N.set(p.inputs['Roughness'],rough); N.set(p.inputs['Normal'],bp.outputs[0])
    N.set(p.inputs['Emission Color'],emis); p.inputs['Emission Strength'].default_value=GLOW
    out=N.n('ShaderNodeOutputMaterial'); out.name='OUT'; nt.links.new(p.outputs[0],out.inputs[0]); p.name='BSDF'
    e=N.n('ShaderNodeEmission'); e.name='EMIT'
    for key,val in (('color',base),('metal',metal),('rough',rough),('emis',emis),('height',hgt)):     # named taps for the baker
        if _issock(val):
            r=N.n('ShaderNodeVectorMath',operation='ADD'); nt.links.new(val,r.inputs[0])
        elif isinstance(val,(int,float)): r=N.n('ShaderNodeValue'); r.outputs[0].default_value=val
        else: r=N.n('ShaderNodeRGB'); r.outputs[0].default_value=(*val[:3],1)
        r.name='CH_'+key
    return mat

# ------------------------------------------------------------------ geometry kit
def _axis(axis): return {'Z':Matrix.Identity(4),'X':Matrix.Rotation(math.pi/2,4,'Y'),'Y':Matrix.Rotation(-math.pi/2,4,'X')}[axis]
def _eul(r): return Euler([math.radians(a) for a in r],'XYZ').to_matrix().to_4x4()

class Kit:
    def __init__(self,name,seed=0,groove=.006,scale=1.0,clear=True,wear=1.0):   # wear: edge-wear width multiplier (use ~.4 for thin plates on small models)
        if clear: bpy.ops.wm.read_factory_settings(use_empty=True)
        self.name=name; self.rng=random.Random(seed); self.parts=[]; self.stack=[Matrix.Identity(4)]; self.groove=groove; self.scale=scale; self.wear=wear
        bpy.context.scene.render.fps=FPS
    @contextlib.contextmanager
    def group(self,rot=(0,0,0),loc=(0,0,0),scale=1):
        s=(scale,)*3 if isinstance(scale,(int,float)) else scale
        self.stack.append(self.stack[-1]@Matrix.Translation(loc)@_eul(rot)@Matrix.Diagonal((*s,1)))
        try: yield self
        finally: self.stack.pop()
    # -- core
    def _put(self,bm,role,bone,loc,rot,bevel,segs,mirror,detail,angle=25):
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        if bevel:
            ed=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>math.radians(angle)]
            if ed: bmesh.ops.bevel(bm,geom=ed,offset=bevel,segments=segs,profile=.6,affect='EDGES',clamp_overlap=True,harden_normals=False)
            bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
        M=self.stack[-1]@Matrix.Translation(loc)@_eul(rot); r=self.rng.random(); bm.verts.index_update()
        flip=M.determinant()<0
        vs=[(tuple(v.co),tuple(M@v.co)) for v in bm.verts]
        fs=[[v.index for v in (reversed(f.verts) if flip else f.verts)] for f in bm.faces if f.calc_area()>1e-9]
        bm.free(); self.parts.append(dict(role=role,bone=bone,v=vs,f=fs,rand=r,mirror=mirror,detail=detail)); return len(self.parts)-1
    def box(self,role,bone,size,loc=(0,0,0),rot=(0,0,0),bevel=.012,taper=(1,1),shear=(0,0),segs=1,mirror=False,detail=True):
        bm=bmesh.new(); x,y,z=[s/2 for s in size]
        v=[bm.verts.new((sx*x*(taper[0] if sz>0 else 1)+(shear[0] if sz>0 else 0),sy*y*(taper[1] if sz>0 else 1)+(shear[1] if sz>0 else 0),sz*z)) for sz in(-1,1) for sy in(-1,1) for sx in(-1,1)]
        for q in((0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)): bm.faces.new([v[i] for i in q])
        return self._put(bm,role,bone,loc,rot,min(bevel,min(size)*.35),segs,mirror,detail)
    def cyl(self,role,bone,r,depth,loc=(0,0,0),rot=(0,0,0),bevel=.008,r2=None,verts=20,axis='Z',segs=1,mirror=False,detail=True):
        bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=verts,radius1=r,radius2=r if r2 is None else r2,depth=depth); bm.transform(_axis(axis))
        return self._put(bm,role,bone,loc,rot,min(bevel,depth*.35,r*.35),segs,mirror,detail,angle=40)
    def lathe(self,role,bone,prof,loc=(0,0,0),rot=(0,0,0),verts=20,axis='Z',bevel=0,segs=1,mirror=False,detail=True):
        bm=bmesh.new(); rings=[]
        for r,z in prof:
            rings.append([bm.verts.new((0,0,z))] if r<1e-6 else [bm.verts.new((r*math.cos(2*math.pi*i/verts),r*math.sin(2*math.pi*i/verts),z)) for i in range(verts)])
        for a,b in zip(rings,rings[1:]):
            for i in range(verts):
                j=(i+1)%verts
                q=[a[i%len(a)],a[j%len(a)],b[j%len(b)],b[i%len(b)]]; q=[x for n,x in enumerate(q) if x not in q[:n]]
                if len(q)>2: bm.faces.new(q)
        for g in(rings[0],rings[-1]):
            if len(g)>1: bm.faces.new(g)
        bm.transform(_axis(axis)); return self._put(bm,role,bone,loc,rot,bevel,segs,mirror,detail,angle=40)
    def ring(self,role,bone,r_out,r_in,depth,loc=(0,0,0),rot=(0,0,0),bevel=.008,verts=28,axis='Z',arc=(0,360),segs=1,mirror=False,detail=True):
        bm=bmesh.new(); full=abs(arc[1]-arc[0])>=359.9; n=verts if full else max(2,int(verts*abs(arc[1]-arc[0])/360))+1; R=[]
        for i in range(n):
            a=math.radians(arc[0]+(arc[1]-arc[0])*i/(n if full else n-1)); c,s=math.cos(a),math.sin(a)
            R.append([bm.verts.new((r*c,r*s,z)) for r,z in((r_out,-depth/2),(r_out,depth/2),(r_in,depth/2),(r_in,-depth/2))])
        for i in range(n if full else n-1):
            a,b=R[i],R[(i+1)%n]
            for q in range(4): bm.faces.new((a[q],b[q],b[(q+1)%4],a[(q+1)%4]))
        if not full: bm.faces.new(R[0]); bm.faces.new(R[-1])
        bm.transform(_axis(axis)); return self._put(bm,role,bone,loc,rot,min(bevel,depth*.35,(r_out-r_in)*.35),segs,mirror,detail,angle=40)
    def prism(self,role,bone,pts,depth,loc=(0,0,0),rot=(0,0,0),bevel=.012,axis='Y',scale2=1,segs=1,mirror=False,detail=True):
        bm=bmesh.new(); s2=(scale2,scale2) if isinstance(scale2,(int,float)) else scale2
        cx=sum(p[0] for p in pts)/len(pts); cy=sum(p[1] for p in pts)/len(pts)
        def at(a,b,d): return {'Y':(a,d,b),'X':(d,a,b),'Z':(a,b,d)}[axis]
        A=[bm.verts.new(at(a,b,-depth/2)) for a,b in pts]; B=[bm.verts.new(at(cx+(a-cx)*s2[0],cy+(b-cy)*s2[1],depth/2)) for a,b in pts]; n=len(pts)
        bm.faces.new(A); bm.faces.new(B)
        for i in range(n): bm.faces.new((A[i],A[(i+1)%n],B[(i+1)%n],B[i]))
        return self._put(bm,role,bone,loc,rot,min(bevel,depth*.4),segs,mirror,detail)
    def sphere(self,role,bone,r,loc=(0,0,0),rot=(0,0,0),scale=(1,1,1),seg=16,mirror=False,detail=False):
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=max(6,seg*5//8),radius=r); bm.transform(Matrix.Diagonal((*scale,1)))
        return self._put(bm,role,bone,loc,rot,0,1,mirror,detail)
    def tube(self,role,bone,pts,r,verts=8,smooth=True,loc=(0,0,0),rot=(0,0,0),mirror=False,detail=False,steps=4):
        P=[Vector(p) for p in pts]
        if smooth and len(P)>2:
            Q=[]
            for i in range(len(P)-1):
                p0,p1,p2,p3=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
                for s in range(steps):
                    t=s/steps; Q.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
            P=Q+[P[-1]]
        bm=bmesh.new(); rings=[]; prev=None; rad=r if callable(r) else (lambda t:r)
        for i,p in enumerate(P):
            d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized()
            x=d.orthogonal().normalized() if prev is None else (prev-d*prev.dot(d)).normalized()
            prev=x; y=d.cross(x); rr=rad(i/(len(P)-1))
            rings.append([bm.verts.new(p+(x*math.cos(2*math.pi*k/verts)+y*math.sin(2*math.pi*k/verts))*rr) for k in range(verts)])
        for a,b in zip(rings,rings[1:]):
            for k in range(verts): bm.faces.new((a[k],a[(k+1)%verts],b[(k+1)%verts],b[k]))
        bm.faces.new(rings[0]); bm.faces.new(rings[-1]); return self._put(bm,role,bone,loc,rot,0,1,mirror,detail)
    def mesh(self,role,bone,verts,faces,loc=(0,0,0),rot=(0,0,0),bevel=0,segs=1,mirror=False,detail=True):
        bm=bmesh.new(); v=[bm.verts.new(p) for p in verts]
        for f in faces: bm.faces.new([v[i] for i in f])
        return self._put(bm,role,bone,loc,rot,bevel,segs,mirror,detail)
    @contextlib.contextmanager
    def along(self,a,b,out=(1,0,0)):
        """local frame for limbs: origin a, +Z towards b, +X = `out` side, +Y = the remaining (back) side for limbs pointing down"""
        a,b=Vector(a),Vector(b); z=(b-a).normalized(); x=Vector(out); x=(x-z*x.dot(z)).normalized(); y=z.cross(x)
        if y.y<0: y=-y
        M=Matrix((x,y,z)).transposed().to_4x4(); M.translation=a; self.stack.append(self.stack[-1]@M)
        try: yield self
        finally: self.stack.pop()
    def shell(self,role,bone,rows,th=.02,n=6,loc=(0,0,0),rot=(0,0,0),bevel=.006,mirror=False,detail=True,power=2.0):
        """curved armour plate. rows: [(z, rx, ry, a0, a1[, yoff[, xoff]])]; angle 0 = front (-Y), +90 = +X. power>2 = boxier section"""
        bm=bmesh.new(); G=[[],[]]
        for r in rows:
            z,rx,ry,a0,a1=r[:5]; yo=r[5] if len(r)>5 else 0; xo=r[6] if len(r)>6 else 0
            for g,t in((G[0],0),(G[1],th)):
                row=[]
                for i in range(n+1):
                    a=math.radians(a0+(a1-a0)*i/n); s,c=math.sin(a),math.cos(a); q=(abs(s)**power+abs(c)**power)**(-1/power)
                    row.append(bm.verts.new((xo+max(rx-t,.002)*s*q,yo-max(ry-t,.002)*c*q,z)))
                g.append(row)
        m=len(rows)
        for g in G:
            for j in range(m-1):
                for i in range(n): bm.faces.new((g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]))
        A,B=G
        for i in range(n): bm.faces.new((A[0][i],A[0][i+1],B[0][i+1],B[0][i])); bm.faces.new((A[-1][i],A[-1][i+1],B[-1][i+1],B[-1][i]))
        for j in range(m-1): bm.faces.new((A[j][0],A[j+1][0],B[j+1][0],B[j][0])); bm.faces.new((A[j][-1],A[j+1][-1],B[j+1][-1],B[j][-1]))
        return self._put(bm,role,bone,loc,rot,min(bevel,th*.35),1,mirror,detail,angle=48)
    def adopt(self,obj,role,bone,mirror=False,detail=True):
        dg=bpy.context.evaluated_depsgraph_get(); ev=obj.evaluated_get(dg); bm=bmesh.new(); bm.from_mesh(ev.to_mesh()); bm.transform(obj.matrix_world); bpy.data.objects.remove(obj)
        return self._put(bm,role,bone,(0,0,0),(0,0,0),0,1,mirror,detail)
    # -- assemble
    def build(self,uv_margin=.0016):
        P=self.parts; roles=sorted({p['role'] for p in P}); top=max(w[2] for p in P for _,w in p['v'])
        def make(parts,mir):
            V=[];F=[];mi=[];loc=[];rnd=[];det=[];bn=[]; self._pid=[]
            for j,p in enumerate(parts):
                o=len(V); b=p['bone']
                if mir and b.endswith('_L'): b=b[:-2]+'_R'
                elif mir and b.endswith('_R'): b=b[:-2]+'_L'
                for l,w in p['v']: V.append((-w[0],w[1],w[2]) if mir else w); loc.append(l); rnd.append(p['rand']); bn.append(b); self._pid.append(j)
                for f in p['f']: F.append([o+i for i in f]); mi.append(roles.index(p['role'])); det.append(1 if p['detail'] else 0)
            return V,F,mi,loc,rnd,det,bn
        V,F,mi,loc,rnd,det,bn=make(P,False); pid=self._pid
        me=bpy.data.meshes.new(self.name); me.from_pydata(V,[],F); ob=bpy.data.objects.new(self.name,me); bpy.context.collection.objects.link(ob)
        for r in roles: me.materials.append(material(r,max(top,.3),self.scale))
        me.uv_layers.new(name='UVMap'); _select(ob)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=uv_margin,area_weight=0,correct_aspect=True,scale_to_bounds=False)
        bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
        if getattr(self,'coarse',None):           # {role: factor}: joints and hoses take less of the texture, so the armour gets more
            bpy.ops.object.mode_set(mode='OBJECT'); u=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',u); u=u.reshape(-1,2)
            for p,m in zip(me.polygons,mi): u[p.loop_start:p.loop_start+p.loop_total]*=self.coarse.get(roles[m],1.)
            me.uv_layers[0].data.foreach_set('uv',u.ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.pack_islands(rotate=True,margin_method='ADD',shape_method='CONVEX',margin=uv_margin); bpy.ops.object.mode_set(mode='OBJECT')
        uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
        starts=[p.loop_start for p in me.polygons]; UV=[[tuple(uv[s+i]) for i in range(len(f))] for s,f in zip(starts,F)]
        mp=[p for p in P if p['mirror']]           # mirrored copies share UVs at u+1
        if mp:
            keep=[];n=0
            for p in P:
                if p['mirror']: keep+=range(n,n+len(p['f']))
                n+=len(p['f'])
            a=make(mp,True); o=len(V); V+=a[0]
            for f,k in zip(a[1],keep): F.append([o+i for i in reversed(f)]); UV.append([(u+1,v) for u,v in reversed(UV[k])])
            mi+=a[2]; loc+=a[3]; rnd+=a[4]; det+=a[5]; bn+=a[6]; pid=pid+[len(P)+j for j in self._pid]
        mats=list(me.materials); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
        me=bpy.data.meshes.new(self.name); me.from_pydata(V,[],F); ob=bpy.data.objects.new(self.name,me); bpy.context.collection.objects.link(ob)
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set('material_index',mi); lay=me.uv_layers.new(name='UVMap'); lay.data.foreach_set('uv',[c for f in UV for q in f for c in q])
        a=me.attributes.new('ac_local','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',[c for l in loc for c in l])
        a=me.attributes.new('ac_rand','FLOAT','POINT'); a.data.foreach_set('value',rnd)
        a=me.attributes.new('ac_part','INT','POINT'); a.data.foreach_set('value',pid)
        a=me.attributes.new('ac_det','INT','FACE'); a.data.foreach_set('value',det)
        for g in sorted(set(bn)): ob.vertex_groups.new(name=g)
        gi={g.name:g for g in ob.vertex_groups}; by={}
        for i,b in enumerate(bn): by.setdefault(b,[]).append(i)
        for b,ix in by.items(): gi[b].add(ix,1.,'REPLACE')
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
        bm=bmesh.new(); bm.from_mesh(me)
        for e in bm.edges: e.smooth=len(e.link_faces)==2 and e.calc_face_angle(0)<math.radians(50)
        bm.to_mesh(me); bm.free(); _select(ob)
        w=ob.modifiers.new('WN','WEIGHTED_NORMAL'); w.keep_sharp=True; w.weight=80; bpy.ops.object.modifier_apply(modifier='WN')
        ob['ac_groove']=self.groove; ob['ac_scale']=self.scale; ob['ac_wear']=self.wear; ob['ac_seed']=self.rng.randrange(1<<20)
        print('AC build',self.name,'parts',len(P),'tris',sum(len(p.vertices)-2 for p in me.polygons),'dims',tuple(round(x,3) for x in ob.dimensions)); return ob

def _select(*obs):
    if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[-1]

def _detail_mesh(ob):
    """copy with flat inset panels carrying height / panel attributes; same UV plane so it bakes 1:1"""
    me=ob.data.copy(); g=ob['ac_groove']; rng=random.Random(ob['ac_seed'])
    n=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',n); a=me.attributes.new('ac_n','FLOAT_VECTOR','CORNER'); a.data.foreach_set('vector',n)
    for nme,t in(('ac_h','POINT'),('ac_in','FACE'),('ac_frand','FACE')): me.attributes.new(nme,'FLOAT',t)
    bm=bmesh.new(); bm.from_mesh(me); H=bm.verts.layers.float['ac_h']; I=bm.faces.layers.float['ac_in']; R=bm.faces.layers.float['ac_frand']; D=bm.faces.layers.int['ac_det']; UVL=bm.loops.layers.uv[0]
    big=[]
    for f in list(bm.faces):
        f[R]=rng.random()
        if not f[D] or f.loops[0][UVL].uv.x>1: continue
        if sum(1 for e in f.edges if e.smooth for o in e.link_faces if o is not f and o.calc_area()>.4*f.calc_area())>=2: continue   # curved strips stay clean
        ar=f.calc_area(); per=f.calc_perimeter(); w=2*ar/per if per else 0      # ~ inradius
        if w>g*4.5: big.append((f,w))
    faces=[]
    for f,w in big:
        cur=[f]; e=max(f.edges,key=lambda e:e.calc_length()); L=e.calc_length()
        if len(f.verts)<=6 and L>g*32 and rng.random()<.6:            # split long plates into panels
            d=(e.verts[1].co-e.verts[0].co).normalized(); c=f.calc_center_median(); t=rng.choice((0,-.16,.16,.22))*L
            r=bmesh.ops.bisect_plane(bm,geom=[f,*f.edges,*f.verts],plane_co=c+d*t,plane_no=d,dist=1e-5)
            cur=[x for x in r['geom'] if isinstance(x,bmesh.types.BMFace) and x.is_valid]
        faces+=cur
    faces=[f for f in dict.fromkeys(faces) if f.is_valid]
    def inset(fs,t): bmesh.ops.inset_individual(bm,faces=fs,thickness=t,depth=0,use_even_offset=True,use_interpolate=True)
    small=[f for f in faces if 2*f.calc_area()/max(f.calc_perimeter(),1e-6)>g*3.6]
    if small:
        for f in small: f[R]=rng.random()
        inset(small,g*1.6); inset(small,g*.55)
        for f in small:
            for v in f.verts: v[H]=-1.
        inset(small,g*.55)
        for f in small:
            for v in f.verts: v[H]=0.
            f[I]=1. if rng.random()<.62 else 0.
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.to_mesh(me); bm.free()
    n=np.empty(len(me.loops)*3,np.float32); me.attributes['ac_n'].data.foreach_get('vector',n); n=n.reshape(-1,3); l=np.linalg.norm(n,axis=1,keepdims=True); l[l<1e-6]=1
    me.normals_split_custom_set((n/l).tolist())
    hi=bpy.data.objects.new(ob.name+'_bake',me); bpy.context.collection.objects.link(hi); hi.matrix_world=ob.matrix_world; return hi

# ------------------------------------------------------------------ bake
def write_png(path,arr):
    """arr HxWxC uint8, row 0 = bottom (Blender order)"""
    h,w,c=arr.shape; raw=np.concatenate([np.zeros((h,1),np.uint8),arr[::-1].reshape(h,-1)],1).tobytes()
    ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    os.makedirs(os.path.dirname(path),exist_ok=True)
    with open(path,'wb') as f: f.write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,{1:0,3:2,4:6}[c],0,0,0))+ch(b'IDAT',zlib.compress(raw,3))+ch(b'IEND',b''))
def _srgb(x): x=np.clip(x,0,1); return np.where(x<=.0031308,x*12.92,1.055*np.power(np.maximum(x,1e-8),1/2.4)-.055)
def _u8(x): return (np.clip(x,0,1)*255+.5).astype(np.uint8)

def cycles(samples=32):
    s=bpy.context.scene; s.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences
    for t in('OPTIX','CUDA'):
        try: p.compute_device_type=t; p.get_devices(); break
        except Exception: pass
    for d in p.devices: d.use=d.type!='CPU'
    s.cycles.device='GPU'; s.cycles.samples=samples; s.cycles.use_denoising=False; s.cycles.use_adaptive_sampling=False

def _down(a,ss):
    """coverage-weighted downsample (anti-aliasing) -> rgb, coverage"""
    if ss==1: return a[...,:3].copy(),a[...,3]>.5
    h=a.shape[0]//ss; w=(a[...,3:]>.5).astype(np.float32); c=np.zeros((h,h,3),np.float32); n=np.zeros((h,h,1),np.float32)
    for y in range(ss):
        for x in range(ss): ww=w[y::ss,x::ss]; c+=a[y::ss,x::ss,:3]*ww; n+=ww
    return c/np.maximum(n,1),n[...,0]>0
def _dilate(c,m,px=0):
    """push-pull fill of every uncovered texel (fast, mip-safe)"""
    C=[c*m[...,None]]; W=[m.astype(np.float32)[...,None]]
    while C[-1].shape[0]>1:
        a,w=C[-1],W[-1]; h=a.shape[0]//2; a=a.reshape(h,2,h,2,-1).sum((1,3)); w=w.reshape(h,2,h,2,1).sum((1,3)); k=np.maximum(w,1e-6); a=np.where(w>0,a/k,0); w=(w>0).astype(np.float32); C.append(a*w); W.append(w)
    f=C[-1]
    for a,w in zip(C[-2::-1],W[-2::-1]): f=a+f.repeat(2,0).repeat(2,1)*(1-w)
    return f
def bake(obj,name=None,size=2048,samples=12,ss=2,out=TEX,ao_dist=.35,ground=False):
    """Bake procedural look to 4 maps and replace materials by '<name>_Atlas'. Returns material."""
    name=name or obj.name; t0=time.time(); cycles(samples); s=bpy.context.scene; final=size; size*=ss; pad=max(6,final//128)
    hi=_detail_mesh(obj); obj.hide_render=True; gp=None
    if not s.world: s.world=bpy.data.worlds.new('W')
    s.world.light_settings.distance=ao_dist
    if ground: bpy.ops.mesh.primitive_plane_add(size=20,location=(0,0,-.002)); gp=bpy.context.object
    _select(hi); mats=[m for m in hi.data.materials]; b=s.render.bake; b.margin=0; b.use_clear=True
    def run(kind,ch=None):
        img=bpy.data.images.new('bk',size,size,alpha=True,float_buffer=True,is_data=True)
        for m in mats:
            nt=m.node_tree; nd=nt.nodes.get('BK') or nt.nodes.new('ShaderNodeTexImage'); nd.name='BK'; nd.image=img; nt.nodes.active=nd
            if ch: nt.links.new(nt.nodes['CH_'+ch].outputs[0],nt.nodes['EMIT'].inputs[0]); nt.links.new(nt.nodes['EMIT'].outputs[0],nt.nodes['OUT'].inputs[0])
            else: nt.links.new(nt.nodes['BSDF'].outputs[0],nt.nodes['OUT'].inputs[0])
        kw=dict(normal_space='TANGENT',normal_r='POS_X',normal_g='POS_Y',normal_b='POS_Z') if kind=='NORMAL' else {}
        bpy.ops.object.bake(type=kind,margin=0,**kw); a=np.empty(size*size*4,np.float32); img.pixels.foreach_get(a); bpy.data.images.remove(img); a=a.reshape(size,size,4); a[...,3]=cov; c,m=_down(a,ss)
        if kind=='NORMAL': c=c*2-1; c/=np.maximum(np.linalg.norm(c,axis=2,keepdims=True),1e-4); c=c*.5+.5
        c=_dilate(c,m); print('   pass',kind,ch or '',round(time.time()-t0,1)); return c
    # convex-edge term from an exploded copy, so parts buried under a plate do not cause false wear
    ex=hi.copy(); ex.data=hi.data.copy(); bpy.context.collection.objects.link(ex); em=ex.data; n=len(em.vertices); co=np.empty(n*3,np.float32); em.vertices.foreach_get('co',co); pi=np.empty(n,np.int32); em.attributes['ac_part'].data.foreach_get('value',pi)
    ncs=np.empty(len(em.loops)*3,np.float32); em.corner_normals.foreach_get('vector',ncs); co=co.reshape(-1,3); g=max(1,math.ceil((pi.max()+1)**(1/3))); st=float(np.ptp(co,axis=0).max())+.5; co+=np.stack([pi%g,pi//g%g,pi//(g*g)],1)*st; em.vertices.foreach_set('co',co.ravel()); em.update()
    cm=bpy.data.materials.new('AC_convex'); cm.use_nodes=True; nt=cm.node_tree; nt.nodes.clear(); N=_NT(nt); aon=N.ao(.022*float(obj.get('ac_scale',1.))*float(obj.get('ac_wear',1.)),True,16); e=N.n('ShaderNodeEmission'); nt.links.new(aon,e.inputs[0]); e.name='EMIT'; nt.links.new(e.outputs[0],N.n('ShaderNodeOutputMaterial').inputs[0])
    cimg=bpy.data.images.new('ac_convex',size,size,alpha=True,float_buffer=True,is_data=True); ti=N.n('ShaderNodeTexImage'); ti.image=cimg; nt.nodes.active=ti; em.materials.clear(); em.materials.append(cm); em.polygons.foreach_set('material_index',[0]*len(em.polygons)); hi.hide_render=True; _select(ex); bpy.ops.object.bake(type='EMIT',margin=4)
    vi=bpy.data.images.new('ac_cov',size,size,alpha=True,float_buffer=True,is_data=True); ti.image=vi; [nt.links.remove(l) for l in list(e.inputs[0].links)]; e.inputs[0].default_value=(1,1,1,1); s.cycles.samples=1; bpy.ops.object.bake(type='EMIT',margin=0); s.cycles.samples=samples
    cov=np.empty(size*size*4,np.float32); vi.pixels.foreach_get(cov); cov=cov.reshape(size,size,4)[...,0].copy(); bpy.data.images.remove(vi)
    bpy.data.objects.remove(ex); hi.hide_render=False; _select(hi); relink=[]
    for m in mats:
        nt=m.node_tree
        for a in [x for x in nt.nodes if x.name.startswith('AO_IN')]:
            t=nt.nodes.new('ShaderNodeTexImage'); t.image=cimg
            for l in list(a.outputs['AO'].links): so=l.to_socket; nt.links.new(t.outputs[0],so); relink.append((nt,a,so,t))
    col=run('EMIT','color'); write_png(f'{out}/{name}_BaseColor.png',_u8(_srgb(col[...,:3]))); del col
    em=run('EMIT','emis'); write_png(f'{out}/{name}_Emission.png',_u8(_srgb(em[...,:3]))); del em
    # normals: bevel-rounded surface normal from Cycles + detail normal derived from the baked height (UV scale is uniform, so metres -> texels is constant)
    uvs=np.empty(len(obj.data.loops)*2,np.float32); obj.data.uv_layers[0].data.foreach_get('uv',uvs); uvs=uvs.reshape(-1,2); ua=wa=0.
    for p in obj.data.polygons:
        q=uvs[p.loop_start:p.loop_start+p.loop_total]; ua+=abs(float((q[:,0]*np.roll(q[:,1],1)-q[:,1]*np.roll(q[:,0],1)).sum()))/2; wa+=p.area
    ppm=math.sqrt(ua/wa)*final; hm=run('EMIT','height')[...,0]*.006*float(obj.get('ac_scale',1.))*ppm
    gx=(np.roll(hm,-1,1)-np.roll(hm,1,1))/2; gy=(np.roll(hm,-1,0)-np.roll(hm,1,0))/2; del hm
    for m in mats: m.node_tree.nodes['BUMP'].inputs['Strength'].default_value=0
    nm=run('NORMAL')*2-1; nm[nm[...,2]<.05]=(0,0,1)
    for m in mats: m.node_tree.nodes['BUMP'].inputs['Strength'].default_value=1
    nm/=nm[...,2:]; nm[...,0]-=np.clip(gx,-1.2,1.2); nm[...,1]-=np.clip(gy,-1.2,1.2); nm/=np.linalg.norm(nm,axis=2,keepdims=True); write_png(f'{out}/{name}_Normal.png',_u8(nm*.5+.5)); del nm,gx,gy
    me=run('EMIT','metal')[...,0].copy(); ro=run('EMIT','rough')[...,0].copy(); s.cycles.samples=samples*4; ao=run('AO')[...,0]
    write_png(f'{out}/{name}_Mask.png',_u8(np.stack([me,ao,np.zeros_like(me),1-ro],-1)))
    for nt,a,so,t in relink: nt.links.new(a.outputs['AO'],so)
    for nt,t in {(x[0],x[3]) for x in relink}: nt.nodes.remove(t)
    bpy.data.images.remove(cimg); bpy.data.objects.remove(hi); obj.hide_render=False
    if gp: bpy.data.objects.remove(gp)
    finish(obj,name,out); print('AC bake',name,final,round(time.time()-t0,1),'s'); return obj.data.materials[0]
def finish(obj,name,out=TEX):
    """swap the procedural materials for the baked atlas (use alone when textures are already baked and geometry is unchanged)"""
    m=atlas(name,out); obj.data.materials.clear(); obj.data.materials.append(m); obj.data.polygons.foreach_set('material_index',[0]*len(obj.data.polygons))
    for a in('ac_local','ac_rand','ac_det','ac_part'):
        if a in obj.data.attributes: obj.data.attributes.remove(obj.data.attributes[a])

def atlas(name,out=TEX):
    m=bpy.data.materials.new(name+'_Atlas'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=_NT(nt)
    def tex(k,data):
        t=N.n('ShaderNodeTexImage'); t.image=bpy.data.images.load(next(p for p in(f'{out}/{name}_{k}.png',f'{out}/{name.split("_")[0]}_{k}.png') if os.path.exists(p)),check_existing=False); t.image.colorspace_settings.name='Non-Color' if data else 'sRGB'
        if k=='Mask': t.image.alpha_mode='CHANNEL_PACKED'
        return t
    c,n,k,e=tex('BaseColor',0),tex('Normal',1),tex('Mask',1),tex('Emission',0); p=N.n('ShaderNodeBsdfPrincipled'); sp=N.n('ShaderNodeSeparateColor'); nt.links.new(k.outputs[0],sp.inputs[0])
    N.set(p.inputs['Base Color'],N.mix(.55,c.outputs[0],N.vm('SCALE',c.outputs[0],scale=sp.outputs[1]))); N.set(p.inputs['Metallic'],sp.outputs[0]); N.set(p.inputs['Roughness'],N.m('SUBTRACT',1.,k.outputs[1]))
    nn=N.n('ShaderNodeNormalMap'); nt.links.new(n.outputs[0],nn.inputs[1]); nt.links.new(nn.outputs[0],p.inputs['Normal']); nt.links.new(e.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=GLOW
    o=N.n('ShaderNodeOutputMaterial'); nt.links.new(p.outputs[0],o.inputs[0]); return m

# ------------------------------------------------------------------ rig + animation
def rig(obj,bones,name=None):
    """bones: {name:(head,tail,parent[,deform])}; `_L` bones get an automatic `_R` twin when missing."""
    B={}
    for b,d in bones.items():
        B[b]=d
        if b.endswith('_L') and b[:-2]+'_R' not in bones:
            f=lambda p:(-p[0],p[1],p[2]); q=d[2][:-2]+'_R' if d[2] and d[2].endswith('_L') else d[2]; B[b[:-2]+'_R']=(f(d[0]),f(d[1]),q,*d[3:])
    ad=bpy.data.armatures.new((name or obj.name)+'Rig'); arm=bpy.data.objects.new((name or obj.name)+'Rig',ad); bpy.context.collection.objects.link(arm); _select(arm); bpy.ops.object.mode_set(mode='EDIT')
    for b,d in B.items(): e=ad.edit_bones.new(b); e.head=d[0]; e.tail=d[1]; e.use_deform=d[3] if len(d)>3 else True
    for b,d in B.items():
        if d[2]: ad.edit_bones[b].parent=ad.edit_bones[d[2]]
    bpy.ops.object.mode_set(mode='OBJECT'); miss=[g.name for g in obj.vertex_groups if g.name not in B]
    if miss: raise ValueError('parts tagged with unknown bones: %s'%miss)
    obj.parent=arm; m=obj.modifiers.new('Armature','ARMATURE'); m.object=arm
    for pb in arm.pose.bones: pb.rotation_mode='QUATERNION'
    print('AC rig',arm.name,len(B),'bones'); return arm

class Pose:
    """rotations / offsets are in MODEL axes (x right, -y front, z up), relative to the parent bone."""
    def __init__(s,arm):
        s.b={b.name:b for b in arm.data.bones}; s.h={n:b.head_local.copy() for n,b in s.b.items()}; s.R={n:b.matrix_local.to_3x3() for n,b in s.b.items()}; s.clear()
    def clear(s): s.q={};s.d={};s.s={}
    def rot(s,b,x=0,y=0,z=0,add=False):
        m=Euler((math.radians(x),math.radians(y),math.radians(z)),'XYZ').to_matrix(); s.q[b]=s.q[b]@m if add and b in s.q else m
    def loc(s,b,x=0,y=0,z=0): s.d[b]=Vector((x,y,z))
    def scale(s,b,v): s.s[b]=(v,v,v) if isinstance(v,(int,float)) else tuple(v)
    def world(s,b):
        """-> (rotation delta 3x3, head position) in model space"""
        p=s.b[b].parent
        if p: D,h=s.world(p.name); h=h+D@(s.h[b]-s.h[p.name]+s.d.get(b,Vector()))
        else: D=Matrix.Identity(3); h=s.h[b]+s.d.get(b,Vector())
        return D@s.q.get(b,Matrix.Identity(3)),h
    def point(s,b,rest): D,h=s.world(b); return h+D@(Vector(rest)-s.h[b])
    def aim(s,b,euler):
        """set absolute (model-space) rotation of a bone regardless of its parents"""
        p=s.b[b].parent; D=s.world(p.name)[0] if p else Matrix.Identity(3); s.q[b]=D.transposed()@Euler([math.radians(q) for q in euler],'XYZ').to_matrix()
    def ik(s,a,b,c,target,pole=(0,-1,0),end_rot=None,rest_pole=(0,-1,0)):
        """two-bone IK: bones a->b->c, put head of c at target; pole = direction of the knee/elbow; end_rot = model-space euler of c"""
        s.q.pop(a,None); s.q.pop(b,None); par=s.b[a].parent; Dp=s.world(par.name)[0] if par else Matrix.Identity(3); H=s.world(a)[1]; T=Vector(target)
        l1=(s.h[b]-s.h[a]).length; l2=(s.h[c]-s.h[b]).length; v=T-H; d=max(abs(l1-l2)+1e-4,min(v.length,(l1+l2)*.9995)); u=v.normalized(); T=H+u*d
        pl=Vector(pole); pl=(pl-u*pl.dot(u)).normalized(); x=(l1*l1-l2*l2+d*d)/(2*d); K=H+u*x+pl*math.sqrt(max(0,l1*l1-x*x)); ru=(s.h[c]-s.h[a]).normalized()
        def frame(dr,hinge): dr=dr.normalized(); hinge=(hinge-dr*hinge.dot(dr)).normalized(); return Matrix((dr,hinge,dr.cross(hinge))).transposed()
        n0=ru.cross(Vector(rest_pole)); n1=u.cross(pl)
        Da=frame(K-H,n1)@frame(s.h[b]-s.h[a],n0).transposed(); Db=frame(T-K,n1)@frame(s.h[c]-s.h[b],n0).transposed(); s.q[a]=Dp.transposed()@Da; s.q[b]=Da.transposed()@Db
        if end_rot is not None: s.q[c]=Db.transposed()@Euler([math.radians(q) for q in end_rot],'XYZ').to_matrix()
    def basis(s,b):
        R=s.R[b]; Ri=R.transposed(); return Ri@s.d.get(b,Vector()),(Ri@s.q.get(b,Matrix.Identity(3))@R).to_quaternion(),s.s.get(b,(1,1,1))

def action(arm,name,frames,fn,loop=False):
    """Samples fn(P,t,f) on every frame 0..frames. loop=True makes last frame == first."""
    P=Pose(arm); names=list(P.b); L=np.zeros((len(names),frames+1,10)); prev={}
    for f in range(frames+1):
        P.clear(); t=f/frames; fn(P,(t%1. if loop else t),(f%frames if loop else f))
        for i,b in enumerate(names):
            l,q,sc=P.basis(b)
            if b in prev and prev[b].dot(q)<0: q=-q
            prev[b]=q; L[i,f]=(*l,*q,*sc)
    act=bpy.data.actions.new(name); act.use_fake_user=True; slot=act.slots.new('OBJECT',arm.name); st=act.layers.new('L').strips.new(type='KEYFRAME'); cb=st.channelbag(slot,ensure=True); fr=np.arange(frames+1)
    for i,b in enumerate(names):
        for path,o,n in(('location',0,3),('rotation_quaternion',3,4),('scale',7,3)):
            for k in range(n):
                fc=cb.fcurves.new(f'pose.bones["{b}"].{path}',index=k); fc.keyframe_points.add(frames+1); co=np.empty((frames+1)*2); co[0::2]=fr; co[1::2]=L[i,:,o+k]; fc.keyframe_points.foreach_set('co',co)
                for kp in fc.keyframe_points: kp.interpolation='LINEAR'
                fc.update()
    act.use_frame_range=True; act.frame_start=0; act.frame_end=frames; print('AC action',name,frames); return act

_E={'smooth':lambda x:x*x*(3-2*x),'lin':lambda x:x,'in':lambda x:x*x*x,'out':lambda x:1-(1-x)**3,'hold':lambda x:0.,'back':lambda x:1+2.70158*(x-1)**3+1.70158*(x-1)**2}
def curve(t,keys):
    """keys [(time,value[,ease into this key])]; value may be a tuple"""
    if t<=keys[0][0]: return keys[0][1]
    for a,b in zip(keys,keys[1:]):
        if t<=b[0]:
            e=_E[b[2] if len(b)>2 else 'smooth']((t-a[0])/max(b[0]-a[0],1e-9)); A,B=a[1],b[1]
            return tuple(x+(y-x)*e for x,y in zip(A,B)) if isinstance(A,(tuple,list)) else A+(B-A)*e
    return keys[-1][1]

def spline(t,keys,loop=False,tan=None):
    """C1 cubic through keys [(time, value|tuple)]; loop=True treats the last key as the first; tan={index: tangent per unit time}"""
    T=[k[0] for k in keys]; V=[np.atleast_1d(np.array(k[1],float)) for k in keys]; n=len(keys); per=T[-1]-T[0]
    def m(i):
        if tan and i in tan: return np.atleast_1d(np.array(tan[i],float))
        if loop and i in(0,n-1): return (V[1]-V[n-2])/((T[1]-T[0])+(T[n-1]-T[n-2]))
        if i==0 or i==n-1: return V[0]*0
        return (V[i+1]-V[i-1])/(T[i+1]-T[i-1])
    t=T[0]+(t-T[0])%per if loop else min(max(t,T[0]),T[-1]); i=max(j for j in range(n-1) if T[j]<=t+1e-9); h=T[i+1]-T[i]; u=(t-T[i])/h
    r=(2*u**3-3*u*u+1)*V[i]+(u**3-2*u*u+u)*h*m(i)+(3*u*u-2*u**3)*V[i+1]+(u**3-u*u)*h*m(i+1); return float(r[0]) if len(r)==1 else tuple(r)
def ground_check(arm,obj,limit=-.012,step=2):
    """prints the lowest vertex per action; flags ground penetration"""
    for act in bpy.data.actions:
        lo=[]
        for f in range(0,int(act.frame_range[1])+1,step):
            use(arm,act.name,f); ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=ev.to_mesh(); a=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',a); a=a.reshape(-1,3); i=a[:,2].argmin(); g=obj.data.vertices[int(i)].groups; lo.append((round(float(a[i,2]),3),f,obj.vertex_groups[g[0].group].name)); ev.to_mesh_clear()
        w=min(lo); print('GROUND',act.name,'lowest',w,'highest-min',max(lo)[0],'PENETRATES' if w[0]<limit else 'ok')
def load(folder,name): bpy.ops.wm.open_mainfile(filepath=f'{ROOT}/ArtSource/{folder}/{name}.blend')

def use(arm,name,frame=0):
    act=bpy.data.actions[name]; ad=arm.animation_data or arm.animation_data_create(); ad.action=act; ad.action_slot=act.slots[0]; bpy.context.scene.frame_set(int(frame))

# ------------------------------------------------------------------ io
def save(folder,name):
    p=f'{ROOT}/ArtSource/{folder}'; os.makedirs(p,exist_ok=True); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=f'{p}/{name}.blend',compress=True)
def export_fbx(name,arm,obj,out=RES):
    if arm: (arm.animation_data or arm.animation_data_create()).action=None
    if arm:
        for pb in arm.pose.bones: pb.matrix_basis=Matrix.Identity(4)
    a=list(bpy.data.actions)
    if a: bpy.context.scene.frame_start=0; bpy.context.scene.frame_end=int(max(x.frame_range[1] for x in a)); bpy.context.scene.frame_set(0)
    _select(*([arm] if arm else []),obj)
    bpy.ops.export_scene.fbx(filepath=f'{out}/{name}.fbx',use_selection=True,object_types={'ARMATURE','MESH'},axis_forward='-Z',axis_up='Y',apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',
        mesh_smooth_type='OFF',use_mesh_modifiers=False,use_tspace=False,use_triangles=True,add_leaf_bones=False,use_armature_deform_only=False,armature_nodetype='NULL',primary_bone_axis='Y',secondary_bone_axis='X',
        bake_anim=bool(a),bake_anim_use_all_bones=True,bake_anim_use_nla_strips=False,bake_anim_use_all_actions=True,bake_anim_force_startend_keying=True,bake_anim_step=1,bake_anim_simplify_factor=.05,path_mode='STRIP',embed_textures=False)
    print('AC fbx',name,os.path.getsize(f'{out}/{name}.fbx')//1024,'KB')
def verify(name,out=RES):
    """re-import into the current (emptied) scene and print scale / facing / takes / weights"""
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'{out}/{name}.fbx')
    for o in bpy.data.objects:
        if o.type=='MESH':
            c=[o.matrix_world@v.co for v in o.data.vertices]; un=sum(1 for v in o.data.vertices if abs(sum(g.weight for g in v.groups)-1)>.01) if o.vertex_groups else 'static'
            print('VERIFY',name,'x/y/z',[(round(min(v[i] for v in c),3),round(max(v[i] for v in c),3)) for i in range(3)],'tris',sum(len(p.vertices)-2 for p in o.data.polygons),'verts',len(o.data.vertices),'mats',[m.name for m in o.data.materials],'badweights',un,'uv',len(o.data.uv_layers))
        else: print('VERIFY',name,o.type,o.name,'scale',tuple(round(x,3) for x in o.scale),'bones',len(o.data.bones) if o.type=='ARMATURE' else '')
    print('VERIFY takes',sorted((a.name,round(a.frame_range[1]-a.frame_range[0])) for a in bpy.data.actions))

# ------------------------------------------------------------------ review renders (EEVEE)
def stage(ground='1c2836',key=4.0):
    s=bpy.context.scene; s.render.engine='BLENDER_EEVEE'; s.eevee.taa_render_samples=24; s.view_settings.view_transform='Khronos PBR Neutral'
    if 'AC_stage' in bpy.data.objects: return
    w=s.world or bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); N=_NT(nt)
    tc=N.n('ShaderNodeTexCoord'); b=N.n('ShaderNodeBackground'); no=N.noise(tc.outputs['Generated'],2.2,1)
    nt.links.new(N.mix(N.ramp(no,.42,.62),(.035,.055,.09),(.42,.55,.75)),b.inputs[0]); b.inputs[1].default_value=.75; o=N.n('ShaderNodeOutputWorld'); nt.links.new(b.outputs[0],o.inputs[0])
    def sun(n,rot,e,c):
        l=bpy.data.lights.new(n,'SUN'); l.energy=e; l.color=c; l.angle=.03; ob=bpy.data.objects.new(n,l); ob.rotation_euler=[math.radians(a) for a in rot]; bpy.context.collection.objects.link(ob)
    sun('AC_key',(38,14,28),key,(1,.95,.88)); sun('AC_rim',(-62,0,-25),2.2,(.55,.78,1)); sun('AC_fill',(60,0,-60),.8,(.7,.8,1))
    me=bpy.data.meshes.new('AC_stage'); me.from_pydata([(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],[],[(0,1,2,3)]); ob=bpy.data.objects.new('AC_stage',me); bpy.context.collection.objects.link(ob)
    m=bpy.data.materials.new('AC_ground'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*_lin(ground),1); p.inputs['Roughness'].default_value=.55; me.materials.append(m)
    c=bpy.data.objects.new('AC_cam',bpy.data.cameras.new('AC_cam')); bpy.context.collection.objects.link(c); s.camera=c
def _cam(target,dist,az,el,fov):
    c=bpy.data.objects['AC_cam']; a,e=math.radians(az),math.radians(el); T=Vector(target); c.location=T+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*dist
    c.rotation_euler=(T-c.location).to_track_quat('-Z','Y').to_euler(); c.data.sensor_fit='VERTICAL'; c.data.angle_y=math.radians(fov); c.data.clip_start=.05; c.data.clip_end=300
def _render(path,w,h):
    s=bpy.context.scene; s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'; s.render.filepath=path; os.makedirs(os.path.dirname(path),exist_ok=True); bpy.ops.render.render(write_still=True)
def _px(path):
    im=bpy.data.images.load(path); w,h=im.size; im.colorspace_settings.name='Non-Color'; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return _u8(a.reshape(h,w,4)[...,:3])
def _grid(tiles,cols):
    h,w,_=tiles[0].shape; rows=math.ceil(len(tiles)/cols); G=np.zeros((rows*h,cols*w,3),np.uint8)
    for i,t in enumerate(tiles): r,c=divmod(i,cols); G[(rows-1-r)*h:(rows-r)*h,c*w:(c+1)*w]=t
    return G
def shot(path,target=(0,0,1),dist=4,az=35,el=25,fov=35,w=1000,h=1000): stage(); _cam(target,dist,az,el,fov); _render(path,w,h)
def tiles(path,views,w=560,h=560,cols=4,fov=35,setup=None):
    """views: [(target,dist,az,el)]; setup(i) is called before each render"""
    stage(); T=[]
    for i,v in enumerate(views):
        if setup: setup(i)
        _cam(*v,fov); _render(path+'.tmp.png',w,h); T.append(_px(path+'.tmp.png'))
    os.remove(path+'.tmp.png'); write_png(path,_grid(T,cols))
def turntable(path,target=(0,0,1),dist=4,el=18,n=8,w=480,h=560,cols=4): tiles(path,[(target,dist,360*i/n,el) for i in range(n)],w,h,cols)
def sheet(path,arm,act,n=8,target=(0,0,1),dist=5,az=60,el=12,w=380,h=420,cols=None,frames=None):
    f1=bpy.data.actions[act].frame_range[1]; fr=frames or [f1*i/(n if act in('Idle','Move','Work') else n-1) for i in range(n)]
    tiles(path,[(target,dist,az,el)]*len(fr),w,h,cols or min(len(fr),6),setup=lambda i:use(arm,act,round(fr[i])))
def shot_rts(path,target=(0,0,0),crop=(480,360),zoom=2,az=0,dist=27.):
    """real in-game size: 1080p, FOV40, 53deg tilt, dist 27; writes a 1:1 crop enlarged `zoom`x (nearest)"""
    stage(); _cam(target,dist,az,53,40); _render(path+'.tmp.png',1920,1080); a=_px(path+'.tmp.png'); os.remove(path+'.tmp.png'); y,x=540-crop[1]//2,960-crop[0]//2
    write_png(path,a[y:y+crop[1],x:x+crop[0]].repeat(zoom,0).repeat(zoom,1))
