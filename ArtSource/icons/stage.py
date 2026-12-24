"""One lighting stage for every command icon: same camera, same three lamps, same painted finish.
A scene builds meshes round the origin (x right, z up, camera at -y, picture is about 2.4 units wide), render() lights it in one energy
colour, then finish() paints the backdrop, bloom, tone curve and brush work in numpy and writes a 256 px opaque PNG."""
import bpy,sys,os,math,random
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));ART=os.path.dirname(HERE)
sys.path[:0]=[os.path.join(ART,'art-gear'),os.path.join(ART,'art-common')]
from mathutils import Vector as V,Matrix as M
_a=sys.argv;sys.argv=['x'];import gear,ac;sys.argv=_a                 # gear.py empties the scene and brings the mesh helpers
from gear import mat,gem,obj,slab,ridge,lathe,pipe,cut,spike,turn,bez,lin,helm
sys.path.append(os.path.join(ART,'art-units'))
def helm(main,dark,light,kind='kettle'):
    """the Zealot's own helm, straight from the game model: main plates, dark parts, burning visor"""
    import knight_geo as kg;k=kg.Kit('helm',clear=False);T=M.Rotation(math.radians(7),4,'X')@M.Scale(3.75,4)@M.Translation((0,0,-1.925));trim=mat('c8b8a0',1,.24,wear=.5)
    kg.helm(k,kind);use={'zA':main,'zB':main,'zT':trim,'zE':light,'zM':light}
    for q in k.parts:
        me=bpy.data.meshes.new('helm');me.from_pydata([T@V(w) for _,w in q['v']],[],q['f']);o=bpy.data.objects.new('helm',me);bpy.context.collection.objects.link(o);me.materials.append(use.get(q['role'],dark))
        for f in me.polygons:f.use_smooth=q['role']!='zC'
sc=bpy.context.scene;R=math.radians;pi=math.pi
CYAN,GOLD,VIOLET,GREEN,EMBER,ICE,RED,STEEL='1cc8ff','ffb020','8a3cff','2cff7a','ff4a14','6cb8ff','ff1e12','8fb4c8'
SIDE,SS=256,2
def rot(x=0,y=0,z=0):return M.Rotation(R(z),4,'Z')@M.Rotation(R(y),4,'Y')@M.Rotation(R(x),4,'X')
def at(x=0,y=0,z=0,s=1,rx=0,ry=0,rz=0):return M.Translation((x,y,z))@rot(rx,ry,rz)@M.Scale(s,4)
class put:
    """with put(at(...)): everything built inside is moved by that matrix."""
    def __init__(s,m):s.m=m
    def __enter__(s):s.k=set(bpy.data.objects)
    def __exit__(s,*_):
        bpy.context.view_layer.update()
        for o in bpy.data.objects:
            if o not in s.k and o.parent is None:o.matrix_world=s.m@o.matrix_world
_m={}
def lum(col,p=6):
    """Solid light. Keeps its colour: the tone curve lets only the strongest core go pale."""
    k=(col,p)
    if k not in _m:
        m=bpy.data.materials.new('lum');n=m.node_tree;n.nodes.clear();e=n.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=lin(col);e.inputs[1].default_value=p;o=n.nodes.new('ShaderNodeOutputMaterial');n.links.new(e.outputs[0],o.inputs[0]);_m[k]=m
    return _m[k]
def veil(col,p=3,body=.10,power=2.2):
    """Energy skin: bright at the rim, almost clear in the middle."""
    k=('v',col,p,body,power)
    if k not in _m:
        m=bpy.data.materials.new('veil');n=m.node_tree;n.nodes.clear();N=n.nodes.new;L=n.links.new
        lw=N('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;pw=N('ShaderNodeMath');pw.operation='POWER';L(lw.outputs[1],pw.inputs[0]);pw.inputs[1].default_value=power
        mr=N('ShaderNodeMapRange');L(pw.outputs[0],mr.inputs[0]);mr.inputs[3].default_value=body;mr.inputs[4].default_value=1
        e=N('ShaderNodeEmission');e.inputs[0].default_value=lin(col);e.inputs[1].default_value=p;t=N('ShaderNodeBsdfTransparent');x=N('ShaderNodeMixShader');L(mr.outputs[0],x.inputs[0]);L(t.outputs[0],x.inputs[1]);L(e.outputs[0],x.inputs[2]);o=N('ShaderNodeOutputMaterial');L(x.outputs[0],o.inputs[0]);_m[k]=m
    return _m[k]
def fade(col,p,axis,a,b,pw=1.5):
    """Light that dies away along a world axis from a (full) to b (nothing)."""
    m=bpy.data.materials.new('fade');n=m.node_tree;n.nodes.clear();N=n.nodes.new;L=n.links.new
    g=N('ShaderNodeNewGeometry');d=N('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';ax=V(axis).normalized();L(g.outputs['Position'],d.inputs[0]);d.inputs[1].default_value=ax
    mr=N('ShaderNodeMapRange');L(d.outputs['Value'],mr.inputs[0]);mr.inputs[1].default_value=b;mr.inputs[2].default_value=a;q=N('ShaderNodeMath');q.operation='POWER';L(mr.outputs[0],q.inputs[0]);q.inputs[1].default_value=pw
    e=N('ShaderNodeEmission');e.inputs[0].default_value=lin(col);e.inputs[1].default_value=p;t=N('ShaderNodeBsdfTransparent');x=N('ShaderNodeMixShader');L(q.outputs[0],x.inputs[0]);L(t.outputs[0],x.inputs[1]);L(e.outputs[0],x.inputs[2]);o=N('ShaderNodeOutputMaterial');L(x.outputs[0],o.inputs[0]);return m
def dissolve(base,col,axis=(1,0,.25),edge=0,p=3,body=.10,grain=5):
    """A solid thing that turns into light beyond a ragged border: base material on one side, veil on the other, a hot seam between."""
    m=base.copy();n=m.node_tree;N=n.nodes.new;L=n.links.new;out=next(q for q in n.nodes if q.type=='OUTPUT_MATERIAL');old=out.inputs[0].links[0].from_socket
    g=N('ShaderNodeNewGeometry');d=N('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';L(g.outputs['Position'],d.inputs[0]);d.inputs[1].default_value=V(axis).normalized()
    nz=N('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=grain;nz.inputs['Detail'].default_value=3;L(g.outputs['Position'],nz.inputs[0]);s=N('ShaderNodeMath');s.operation='MULTIPLY_ADD';L(nz.outputs[0],s.inputs[0]);s.inputs[1].default_value=.9;s.inputs[2].default_value=-.45-edge
    a=N('ShaderNodeMath');L(d.outputs['Value'],a.inputs[0]);L(s.outputs[0],a.inputs[1]);st=N('ShaderNodeMapRange');L(a.outputs[0],st.inputs[0]);st.inputs[1].default_value=0;st.inputs[2].default_value=.05
    lw=N('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;pw=N('ShaderNodeMath');pw.operation='POWER';L(lw.outputs[1],pw.inputs[0]);pw.inputs[1].default_value=1.6;mr=N('ShaderNodeMapRange');L(pw.outputs[0],mr.inputs[0]);mr.inputs[3].default_value=body
    e=N('ShaderNodeEmission');e.inputs[0].default_value=lin(col);e.inputs[1].default_value=p;t=N('ShaderNodeBsdfTransparent');gx=N('ShaderNodeMixShader');L(mr.outputs[0],gx.inputs[0]);L(t.outputs[0],gx.inputs[1]);L(e.outputs[0],gx.inputs[2])
    x=N('ShaderNodeMixShader');L(st.outputs[0],x.inputs[0]);L(old,x.inputs[1]);L(gx.outputs[0],x.inputs[2])
    ab=N('ShaderNodeMath');ab.operation='ABSOLUTE';L(a.outputs[0],ab.inputs[0]);se=N('ShaderNodeMapRange');L(ab.outputs[0],se.inputs[0]);se.inputs[1].default_value=.055;se.inputs[2].default_value=.0
    e2=N('ShaderNodeEmission');e2.inputs[0].default_value=lin(col);e2.inputs[1].default_value=p*2.2;y=N('ShaderNodeMixShader');L(se.outputs[0],y.inputs[0]);L(x.outputs[0],y.inputs[1]);L(e2.outputs[0],y.inputs[2]);L(y.outputs[0],out.inputs[0]);return m
# ------------------------------------------------------------------ parts
_mesh={}
def model(name,clip=None,frame=1):
    """A frozen mesh of one of our own game models, with its atlas."""
    k=(name,clip,frame)
    if k in _mesh:return _mesh[k]
    old=set(bpy.data.objects);ac.GLOW=5;bpy.ops.import_scene.fbx(filepath=f'{os.environ.get("NF_ART",ac.RES)}/{name}.fbx');new=[o for o in bpy.data.objects if o not in old]
    for o in new:
        if o.type!='ARMATURE' or not o.animation_data:continue
        act=next((x for x in bpy.data.actions if clip and x.name.endswith(clip)),None)
        if act:o.animation_data.action=act;sc.frame_set(frame)
        else:o.animation_data_clear()
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();import bmesh;bm=bmesh.new()
    for o in new:
        if o.type=='MESH':
            e=o.evaluated_get(dg);me=e.to_mesh();me.transform(o.matrix_world);bm.from_mesh(me);e.to_mesh_clear()
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();me.materials.clear();me.materials.append(ac.atlas(name,f'{os.environ.get("NF_ART",ac.RES)}/Tex'))
    for p in me.polygons:p.material_index=0
    for o in new:bpy.data.objects.remove(o)
    _mesh[k]=me;return me
def show(name,T,m=None,clip=None,frame=1,height=1.0):
    """Put a game model down, scaled to a height and centred on its middle."""
    me=model(name,clip,frame);c=[V(v.co) for v in me.vertices];lo=V([min(p[i] for p in c) for i in range(3)]);hi=V([max(p[i] for p in c) for i in range(3)])
    o=bpy.data.objects.new(name,me.copy());sc.collection.objects.link(o)
    if m:o.data.materials[0]=m
    s=height/(hi.z-lo.z);o.matrix_world=T@M.Scale(s,4)@M.Translation(-(lo+hi)/2);return o
def streak(a,b,r,m,r1=0):
    """A spindle of light, thick at a, a needle at b."""
    a,b=V(a),V(b);return pipe([a,a.lerp(b,.04),a.lerp(b,.3),b],r,m,10,r1=r1)
def taper(pts,r,m,flat=1):
    """A comet along a path: nothing, then thicker and thicker."""
    k=len(pts);pts=[V(p) for p in pts];v=[];f=[];n=10
    for i,p in enumerate(pts):
        d=(pts[min(k-1,i+1)]-pts[max(0,i-1)]).normalized();s=d.cross(V((0,1,0))).normalized();u=V((0,1,0));q=r*max(.02,(i/(k-1))**.8)
        v+=[p+(s*math.cos(j*2*pi/n)+u*flat*math.sin(j*2*pi/n))*q for j in range(n)]
    for i in range(k-1):
        for j in range(n):f.append([i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j])
    f+=[list(range(n)),list(range((k-1)*n,k*n))];return obj(v,f,m,0,smooth=True)
def ring(r,w,h,m,T=None,n=64,bev=.02,a0=0,a1=360):
    """A flat band in the picture plane (axis y): radius r, width w, depth h."""
    k=n if a1-a0>=360 else max(4,int(n*(a1-a0)/360));full=a1-a0>=360;v=[];f=[]
    for i in range(k if full else k+1):
        a=R(a0+(a1-a0)*i/k);v+=[(q*math.cos(a),y,q*math.sin(a)) for q,y in((r-w/2,-h/2),(r+w/2,-h/2),(r+w/2,h/2),(r-w/2,h/2))]
    c=len(v)//4
    for i in range(k if full else k):
        for j in range(4):f.append([i*4+j,i*4+(j+1)%4,((i+1)%c)*4+(j+1)%4,((i+1)%c)*4+j])
    if not full:f+=[[0,1,2,3],[4*c-1,4*c-2,4*c-3,4*c-4]]
    return obj(v,f,m,bev,2,at=T)
def bolt(a,b,r,m,seed=0,wild=.16,n=7,fork=1):
    """Lightning."""
    rd=random.Random(seed);a,b=V(a),V(b);l=(b-a).length;P=[a]+[a.lerp(b,i/n)+V((rd.uniform(-1,1),rd.uniform(-.5,.5),rd.uniform(-1,1)))*wild*l*.6 for i in range(1,n)]+[b];pipe(P,r,m,6,r1=r*.35)
    if fork:
        for i in(2,4):q=P[i];d=(b-a)*.25+V((rd.uniform(-1,1),0,rd.uniform(-1,1)))*l*.22;pipe([q,q+d*.5+V((.04,0,-.03))*l,q+d],r*.5,m,5,r1=.002)
def sparks(n,m,box=(1.1,.4,1.1),size=(.012,.035),seed=1,c=(0,0,0),hole=0):
    rd=random.Random(seed);i=0
    while i<n:
        p=V((rd.uniform(-1,1)*box[0],rd.uniform(-1,1)*box[1],rd.uniform(-1,1)*box[2]))
        if math.hypot(p.x,p.z)<hole:continue
        i+=1;cut(V(c)+p,rd.uniform(*size),m,h=rd.uniform(*size)*1.8,n=4)
def crystal(T,r,h,m,seed=0,n=6,tip=.42):
    """A shard standing on z: prism with an off-centre point."""
    rd=random.Random(seed);a0=rd.random()*6;P=lambda q,z,k=.12:[V((q*r*math.cos(a0+j*2*pi/n)*(1+rd.uniform(-k,k)),q*r*math.sin(a0+j*2*pi/n)*(1+rd.uniform(-k,k)),z+rd.uniform(-1,1)*r*.12)) for j in range(n)]
    v=P(.72,0)+P(1,h*.16)+P(.92,h*(1-tip))+[V((rd.uniform(-.2,.2)*r,rd.uniform(-.2,.2)*r,h))];f=[list(range(n))]+[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(2) for j in range(n)]+[[2*n+j,2*n+(j+1)%n,3*n] for j in range(n)];return obj(v,f,m,.012,1,at=T)
def facet(col,p=.5,rough=.12):
    """Cut mineral: every facet its own tone, light inside, so it reads as crystal at 18 px."""
    k=('f',col,p)
    if k not in _m:
        m=bpy.data.materials.new('facet');n=m.node_tree;b=n.nodes['Principled BSDF'];N=n.nodes.new;L=n.links.new;b.inputs['Roughness'].default_value=rough;b.inputs['Coat Weight'].default_value=1;b.inputs['Metallic'].default_value=.35
        g=N('ShaderNodeNewGeometry');d=N('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';L(g.outputs['Normal'],d.inputs[0]);d.inputs[1].default_value=V((-.62,-.35,.70));mr=N('ShaderNodeMapRange');L(d.outputs['Value'],mr.inputs[0]);mr.inputs[1].default_value=-.5;c=lin(col)
        mx=N('ShaderNodeMix');mx.data_type='RGBA';L(mr.outputs[0],mx.inputs[0]);mx.inputs[6].default_value=tuple(x*.16 for x in c[:3])+(1,);mx.inputs[7].default_value=tuple(min(1,x*1.1+.10) for x in c[:3])+(1,);L(mx.outputs[2],b.inputs['Base Color']);L(mx.outputs[2],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=p;_m[k]=m
    return _m[k]
# ------------------------------------------------------------------ flat signs: emblem()
def poly_curve(loops,y,depth,off,bev,m):
    c=bpy.data.curves.new('s','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=depth/2;c.offset=off;c.bevel_depth=bev;c.bevel_resolution=2
    for L in loops:
        s=c.splines.new('POLY');s.points.add(len(L)-1);s.use_cyclic_u=True
        for p,q in zip(s.points,L):p.co=(q[0],q[1],0,1)
    c.materials.append(m);o=bpy.data.objects.new('s',c);sc.collection.objects.link(o);o.matrix_world=M.Translation((0,y,0))@M.Rotation(pi/2,4,'X');return o
def plate_(col,own=.05):
    """Clean bright plate for signs: satin metal, a soft light of its own from above, no stains."""
    k=('plate',col,own)
    if k not in _m:
        m=bpy.data.materials.new('plate');n=m.node_tree;b=n.nodes['Principled BSDF'];N=n.nodes.new;L=n.links.new;c=lin(col);b.inputs['Base Color'].default_value=c;b.inputs['Metallic'].default_value=.82;b.inputs['Roughness'].default_value=.36
        nz=N('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=3;mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,14);g=N('ShaderNodeNewGeometry');L(g.outputs['Position'],mp.inputs[0]);L(mp.outputs[0],nz.inputs[0]);mr=N('ShaderNodeMapRange');L(nz.outputs[0],mr.inputs[0]);mr.inputs[3].default_value=.28;mr.inputs[4].default_value=.46;L(mr.outputs[0],b.inputs['Roughness'])
        z=N('ShaderNodeSeparateXYZ');L(g.outputs['Position'],z.inputs[0]);q=N('ShaderNodeMapRange');L(z.outputs[2],q.inputs[0]);q.inputs[1].default_value=-1;q.inputs[3].default_value=0;q.inputs[4].default_value=own*2.2;L(q.outputs[0],b.inputs['Emission Strength']);b.inputs['Emission Color'].default_value=c;_m[k]=m
    return _m[k]
def emblem(shapes,col=CYAN,face=None,thick=.16,seam=.052,plate=.115,power=5,y=0):
    """The family of the standard orders. Each shape (a list of loops, holes included) gets a dark steel plate, a seam of light and a bright bevelled face."""
    face=face or plate_('b4c4d0');dark=mat('20272e',1,.40,wear=.5)
    for loops in shapes:
        poly_curve(loops,y+.10,.20,plate,.022,dark);poly_curve(loops,y-.02,.05,seam,.0,lum(col,power));poly_curve(loops,y-.09,thick,-.012,.036,face)
# ------------------------------------------------------------------ light, camera
def lamp(p,power,col,size,to=(0,0,0)):
    l=bpy.data.lights.new('l','AREA');l.energy=power;l.color=lin(col)[:3] if isinstance(col,str) else col;l.size=size;l.shape='DISK';o=bpy.data.objects.new('l',l);o.location=p;o.rotation_euler=(V(to)-V(p)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o);o.visible_camera=False
def setup(samples=96):
    sc.render.engine='CYCLES';sc.cycles.samples=samples;sc.cycles.use_denoising=True;sc.cycles.max_bounces=8;sc.cycles.transparent_max_bounces=24;sc.render.film_transparent=True;sc.render.resolution_x=sc.render.resolution_y=SIDE*SS;sc.render.resolution_percentage=100
    f=sc.render.image_settings
    if hasattr(f,'media_type'):f.media_type='IMAGE'
    f.file_format='OPEN_EXR';f.color_mode='RGBA';f.color_depth='16'
    try:
        p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices();[setattr(d,'use',d.type!='CPU') for d in p.devices];sc.cycles.device='GPU'
    except Exception as e:print('cpu',e)
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);sc.collection.objects.link(o);sc.camera=o;c.sensor_width=36
def aim(size=2.4,el=0,az=0,to=(0,0,0),dist=7):
    o=sc.camera;d=V((math.sin(R(az))*math.cos(R(el)),-math.cos(R(az))*math.cos(R(el)),math.sin(R(el))));o.location=V(to)+d*dist;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.data.lens=36*dist/size
def world(col,warm):
    w=bpy.data.worlds.get('w') or bpy.data.worlds.new('w');sc.world=w;n=w.node_tree;n.nodes.clear();N=n.nodes.new;L=n.links.new
    g=N('ShaderNodeTexCoord');z=N('ShaderNodeSeparateXYZ');L(g.outputs['Generated'],z.inputs[0]);r=N('ShaderNodeValToRGB');L(z.outputs[2],r.inputs[0]);mr=N('ShaderNodeMapRange');L(z.outputs[2],mr.inputs[0]);mr.inputs[1].default_value=-1;L(mr.outputs[0],r.inputs[0])
    e=r.color_ramp.elements;c=lin(col);e[0].color=(c[0]*.10+.004,c[1]*.10+.004,c[2]*.10+.006,1);e[0].position=.30;e[1].color=(.16,.19,.24,1);e[1].position=1
    x=e.new(.5);x.color=(.02,.025,.035,1);x=e.new(.66);x.color=(.75,.80,.88,1);x=e.new(.72);x.color=(.09,.11,.14,1)      # a bright band: long clean reflections on steel
    b=N('ShaderNodeBackground');L(r.outputs[0],b.inputs[0]);b.inputs[1].default_value=.85;o=N('ShaderNodeOutputWorld');L(b.outputs[0],o.inputs[0])
def render(name,make,col,out,rim=None,deep=None,key=1,glow=1,rays=0,focus=(0,0),warm=False):
    """make() builds the scene and may call aim(). col lights the rims and the backdrop."""
    keep=set(bpy.data.objects);aim();make();rim=rim or col;world(col,warm)
    lamp((-2.6,-3.8,3.8),620*key,'fff1de',1.5);lamp((3.2,1.9,1.9),900,rim,1.1);lamp((-3.2,2.0,.2),620,rim,1.1);lamp((.6,-3.4,-3.2),130,rim,2.4);lamp((2.4,-4,.6),90,'bcd4e6',3)
    t=os.path.join(out,name+'.exr');sc.render.filepath=t;bpy.ops.render.render(write_still=True)
    for o in [o for o in bpy.data.objects if o not in keep]:bpy.data.objects.remove(o)
    im=bpy.data.images.load(t);n=im.size[0];a=np.empty(n*n*4,np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im);os.remove(t)
    save(os.path.join(out,name+'.png'),finish(a.reshape(n,n,4)[::-1],lin(col)[:3],lin(deep or col)[:3],glow,rays,focus))
# ------------------------------------------------------------------ paint
def blur(a,s):
    f=np.fft.rfftfreq;n=a.shape[0];p=int(min(n//2,3*s))+1;b=np.pad(a,((p,p),(p,p))+((0,0),)*(a.ndim-2),mode='edge');h=np.exp(-2*(pi*s)**2*(np.fft.fftfreq(b.shape[0])[:,None]**2+f(b.shape[1])[None,:]**2))
    if a.ndim==3:h=h[...,None]
    return np.fft.irfft2(np.fft.rfft2(b,axes=(0,1))*h,s=b.shape[:2],axes=(0,1))[p:p+n,p:p+a.shape[1]].astype(np.float32)
def kuwahara(a,r=3):
    """Brush work: every pixel takes the calmest of its four neighbourhoods."""
    n=a.shape[0];pad=r;b=np.pad(a,((pad,pad),(pad,pad),(0,0)),mode='edge');l=b.mean(2,keepdims=True);S=lambda q:np.pad(q,((1,0),(1,0),(0,0))).cumsum(0).cumsum(1);A,B,C=S(b.astype(np.float64)),S(l.astype(np.float64)),S((l*l).astype(np.float64));k=r+1;best=None
    for dy in(0,r):
        for dx in(0,r):
            f=lambda q:(q[dy+k:dy+k+n,dx+k:dx+k+n]-q[dy:dy+n,dx+k:dx+k+n]-q[dy+k:dy+k+n,dx:dx+n]+q[dy:dy+n,dx:dx+n])/(k*k)
            m,v=f(A),f(C)-f(B)**2
            if best is None:best,bv=m,v
            else:w=v<bv;best=np.where(w,m,best);bv=np.where(w,v,bv)
    return best.astype(np.float32)
def finish(a,col,deep,glow,rays,focus):
    n=a.shape[0];c=np.array(col,np.float32);d=np.array(deep,np.float32);al=np.clip(a[...,3:],0,1);rgb=np.maximum(a[...,:3],0);y,x=np.mgrid[0:n,0:n];u=(x+.5)/n*2-1-focus[0];v=1-(y+.5)/n*2-focus[1];r=np.hypot(u,v)
    # backdrop: near black at the edge, the energy colour breathing behind the subject, faint diagonal strokes
    g=np.exp(-(r/.62)**2)*.20+np.exp(-(r/1.15)**2)*.055;rd=np.random.default_rng(7);st=blur(rd.normal(size=(n,n)).astype(np.float32),2.2);sh=np.zeros_like(st)
    for i in range(24):sh+=np.roll(st,(i*2,-i*3),(0,1))
    st=blur(sh,2);st/=st.std();bg=(g*(1+.09*st))[...,None]*d*glow+np.array((.0016,.0022,.0032))
    if rays:
        an=np.arctan2(v,u);q=sum(np.maximum(0,np.cos(an*k+p))**8 for k,p in((5,.4),(7,2.1),(11,4.)));bg+=(q*np.exp(-r*1.9)*.16*rays)[...,None]*d
    shade=blur(al[...,0],7*n/512);bg*=(1-.62*np.clip(shade*1.15,0,1))[...,None]          # the subject stands off its ground
    im=rgb+bg*(1-al)
    hot=np.maximum(rgb-np.minimum(1.1,rgb.max(2,keepdims=True)),0)*0+rgb*np.clip((rgb.max(2,keepdims=True)-1.0)/1.5,0,1);hot=np.minimum(hot,6);k=n/512
    im+=blur(hot,4*k)*.22+blur(hot,14*k)*.17+blur(hot,38*k)*.13
    # tone: the hue survives, only the hottest cores run to white
    im*=1.22;mx=im.max(2,keepdims=True)+1e-6;t=1-np.exp(-mx);im=im/mx*t*.80+(1-np.exp(-im))*.20;hue=(im/(im.max(2,keepdims=True)+1e-6));pale=np.clip(hue,.004,1)**np.array((.45,.30,.45));im+=np.clip((mx-2.2)/8,0,.85)*np.maximum(pale-im,0);im+=np.clip((mx-9)/9,0,.7)*(1-im)
    im=np.where(im<=.0031308,im*12.92,1.055*np.clip(im,0,None)**(1/2.4)-.055);im=im*.35+kuwahara(im.astype(np.float32),2)*.65
    im=np.clip(im,0,1);im=im+.16*(im-.42)*np.clip(im*(1-im)*4,0,1);l=im.mean(2,keepdims=True);im=l+(im-l)*1.14
    im=im.reshape(SIDE,n//SIDE,SIDE,n//SIDE,3).mean((1,3)).astype(np.float32);im+=(im-blur(im,1.1))*.55
    yy,xx=np.mgrid[0:SIDE,0:SIDE]/(SIDE-1)*2-1;vg=np.clip((np.maximum(abs(xx),abs(yy))-.80)/.20,0,1)**1.6;im*=(1-.45*vg)[...,None];return np.clip(im,0,1)
def save(path,im):
    import zlib,struct
    a=(np.clip(im,0,1)*255+.5).astype(np.uint8);h,w,c=a.shape;raw=np.concatenate([np.zeros((h,1),np.uint8),a.reshape(h,-1)],1).tobytes();ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6 if c==4 else 2,0,0,0))+ch(b'IDAT',zlib.compress(raw,9))+ch(b'IEND',b''))
