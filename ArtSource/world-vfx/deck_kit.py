"""Cliff, parapet and hull modules for the deck edges. Run: blender -b --factory-startup -P deck_kit.py -- out.bytes [preview.png]
Module space: x along the edge, y outward (over the lower ground), z up, top deck at z=0.
Vertex colour: r material id/16, g ambient occlusion, b edge wear, a random per part."""
import bpy,bmesh,sys,struct,math,random
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:]
HULL,PANEL,DARK,PAINT,TRIM,COPPER,RUBBER,GLOW,GLOW2,HAZ,ROCK=range(11)
rng=random.Random(5)
class Mod:
    def __init__(s,name):s.name=name;s.F=[]   # (verts, id, wear, rnd, smooth)
    def add(s,bm,mid,bevel=0,smooth=False,seg=1):
        wear=set();bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.normal_update()
        if bevel:
            es=[e for e in bm.edges if e.is_manifold and e.calc_face_angle(0)>.5]
            r=bmesh.ops.bevel(bm,geom=es,offset=bevel,segments=seg,affect='EDGES',profile=.5,clamp_overlap=True)
            wear={f for f in r['faces']}
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        bmesh.ops.triangulate(bm,faces=bm.faces)if False else None
        k=rng.random();bm.normal_update()
        for f in bm.faces:
            vs=[v.co.copy() for v in f.verts]
            ns=[(v.normal.copy() if smooth else f.normal.copy()) for v in f.verts] if not(smooth and abs(f.normal.x)>.99) else [f.normal.copy()]*len(vs)
            s.F.append((vs,ns,mid,1. if f in wear else 0.,k))
        bm.free()
    def box(s,x0,x1,y0,y1,z0,z1,mid,bevel=.02,top=None,bot=None):
        """top/bot: (dx,dy0,dy1) insets for tapering"""
        bm=bmesh.new();a=bot or(0,0,0);b=top or(0,0,0)
        v=[bm.verts.new(p) for p in((x0+a[0],y0+a[1],z0),(x1-a[0],y0+a[1],z0),(x1-a[0],y1-a[2],z0),(x0+a[0],y1-a[2],z0),(x0+b[0],y0+b[1],z1),(x1-b[0],y0+b[1],z1),(x1-b[0],y1-b[2],z1),(x0+b[0],y1-b[2],z1))]
        for q in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):bm.faces.new([v[i] for i in q])
        s.add(bm,mid,bevel)
    def cyl(s,p,q,r,mid,n=10,r2=None):
        p,q=Vector(p),Vector(q);bm=bmesh.new()
        bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=(q-p).length)
        bm.transform(Matrix.Translation((p+q)/2)@(q-p).to_track_quat('Z','Y').to_matrix().to_4x4())
        s.add(bm,mid,0,True)
    def prism(s,x0,x1,prof,mid,bevel=.015):
        bm=bmesh.new();a=[bm.verts.new((x0,y,z)) for y,z in prof];b=[bm.verts.new((x1,y,z)) for y,z in prof];n=len(prof)
        bm.faces.new(a);bm.faces.new(b[::-1])
        for i in range(n):bm.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n]))
        s.add(bm,mid,bevel)
M=[]
def mod(n):
    m=Mod(n);M.append(m);return m
R=-.30
def back(m,w,z0=-2,z1=-.1):m.box(0,w,R-.05,R,z0,z1,DARK,0)
def cap(m,w,light=True):
    m.prism(0,w,[(-.26,-.05),(-.26,.035),(-.20,.085),(.05,.085),(.125,.02),(.125,-.13),(.07,-.18),(-.05,-.18)],TRIM,.012)
    m.prism(.05,w-.05,[(-.17,.08),(-.17,.105),(-.02,.105),(-.02,.08)],PANEL,.008)
    for i in range(int(w)):m.box(i+.42,i+.58,.10,.145,-.11,-.02,PAINT if i%2 else HULL,.01)
    if light:m.box(.10,w-.10,-.02,.055,-.215,-.185,GLOW,0)
def foot(m,w):
    m.prism(0,w,[(R,-2),(R,-1.70),(-.02,-1.70),(.09,-1.82),(.13,-2)],HULL,.015)
for w in(1,2):
    m=mod(f'Cap{w}');cap(m,w)
def bay(name,w,fn):
    m=mod(name);back(m,w);fn(m,w);foot(m,w);return m
def panel(m,w):
    m.box(.035,w-.035,R,-.02,-1.0,-.24,PANEL,.045);m.box(.035,w-.035,R,-.05,-1.66,-1.05,HULL,.045)
    m.box(.16,w-.16,-.03,.012,-.88,-.38,HULL,.02);m.box(.24,w-.24,0,.03,-.80,-.62,TRIM,.012)
    for x in(.10,w-.10):
        for z in(-.31,-.93,-1.13,-1.58):m.cyl((x,-.06,z),(x,-.005,z),.022,TRIM,8)
    m.box(.2,w*.5-.05,-.06,-.02,-1.52,-1.2,DARK,.012);m.box(w*.5+.05,w-.2,-.06,-.015,-1.52,-1.2,PAINT,.012)
def pipes(m,w):
    xs=[.16+i*.225 for i in range(int((w-.2)/.225)+1)]
    for i,x in enumerate(xs):
        r=[.085,.055,.07][i%3];y=-.14+(i%2)*.02;m.cyl((x,y,-1.75),(x,y,-.15),r,[COPPER,HULL,RUBBER,PANEL][i%4],12)
        for z in(-.5,-1.42):m.cyl((x,y,z-.03),(x,y,z+.03),r+.02,TRIM,12)
    m.box(.02,w-.02,-.28,-.09,-1.02,-.90,TRIM,.02);m.box(.4,.62,-.12,.03,-1.12,-.80,HULL,.025);m.box(.45,.57,.02,.04,-1.0,-.92,GLOW2,0)
def vent(m,w):
    m.box(0,.09,R,.02,-1.7,-.2,HULL,.02);m.box(w-.09,w,R,.02,-1.7,-.2,HULL,.02)
    m.box(.05,w-.05,R,.0,-.34,-.2,PANEL,.02);m.box(.05,w-.05,R,.0,-1.7,-1.55,PANEL,.02)
    for i in range(7):
        z=-.44-i*.165;m.prism(.08,w-.08,[(-.24,z+.02),(-.20,z+.05),(-.02,z-.075),(-.05,z-.105)],TRIM,.006)
    m.box(.1,w-.1,-.29,-.28,-1.5,-.4,GLOW2,0)
def tubes(m,w):
    m.box(.03,w-.03,R,-.06,-.44,-.22,HULL,.03);m.box(.03,w-.03,R,-.06,-1.68,-1.44,HULL,.03)
    n=int(w*3)
    for i in range(n):
        x=(i+.5)*w/n;m.cyl((x,-.17,-1.46),(x,-.17,-.42),.042,GLOW if i%3==1 else COPPER,10)
        m.box(x-w/n/2-.02,x-w/n/2+.02,R,-.07,-1.46,-.42,PANEL,.012)
    m.box(w-.02,w,R,-.07,-1.46,-.42,PANEL,.01)
def machine(m,w):
    m.box(.06,w*.45,R,.03,-1.05,-.26,HULL,.04);m.box(.12,w*.45-.06,.02,.05,-.62,-.36,DARK,.015);m.box(.14,w*.45-.08,.045,.055,-.58,-.52,GLOW2,0)
    m.cyl((w*.45,-.15,-.40),(w,-.15,-.40),.07,COPPER,12);m.cyl((w*.45,-.15,-.60),(w,-.15,-.60),.07,PANEL,12);m.cyl((w*.45,-.15,-.80),(w,-.15,-.80),.05,RUBBER,12)
    m.box(w*.72,w*.72+.08,R,-.04,-.92,-.28,TRIM,.015);m.box(w*.52,w-.05,R,-.0,-1.66,-1.0,PANEL,.04)
    m.cyl((w*.76,-.02,-1.33),(w*.76,.045,-1.33),.21,TRIM,20);m.cyl((w*.76,.03,-1.33),(w*.76,.06,-1.33),.15,DARK,20)
    for a in range(6):
        c=Vector((w*.76,.06,-1.33));d=Vector((math.cos(a*math.pi/3),0,math.sin(a*math.pi/3)));m.cyl(c+d*.03,c+d*.15,.014,TRIM,6)
    m.box(.06,w*.45,R,-.05,-1.66,-1.12,PAINT,.03);m.box(.16,w*.45-.1,-.06,-.02,-1.54,-1.24,HULL,.015)
bay('Panel1',1,panel);bay('Panel2',2,panel);bay('Pipes1',1,pipes);bay('Pipes2',2,pipes);bay('Vent1',1,vent);bay('Vent2',2,vent);bay('Tubes1',1,tubes);bay('Tubes2',2,tubes);bay('Machine2',2,machine)
m=mod('Rib1');back(m,1)
m.box(.22,.78,R,.10,-1.75,-.17,HULL,.05,top=(0,0,.02),bot=(0,0,0));m.box(.12,.88,R,.14,-2,-1.62,TRIM,.05,top=(.06,0,.05));m.box(.34,.66,.05,.135,-1.45,-.42,PANEL,.03)
m.box(.455,.545,.125,.142,-1.3,-.6,GLOW,0);m.box(.02,.2,R,-.1,-1.95,-.2,HULL,.03);m.box(.8,.98,R,-.1,-1.95,-.2,HULL,.03);m.box(.30,.70,.0,.15,-.38,-.2,PAINT,.025)
# square corner pillar around the origin; one two metre storey, plus its head
m=mod('Post');m.box(-.21,.21,-.21,.21,-2,-.12,HULL,.05)
for a in range(4):
    p=Mod('t');p.box(-.12,.12,.19,.235,-1.72,-.42,PANEL,.02);p.box(-.02,.02,.22,.245,-1.5,-.7,GLOW,0);p.box(-.19,.19,.15,.25,-2,-1.84,TRIM,.03);r=Matrix.Rotation(a*math.pi/2,3,'Z')
    m.F+=[([r@v for v in f[0]],[r@n for n in f[1]],*f[2:]) for f in p.F]
m=mod('PostHead');m.box(-.27,.27,-.27,.27,-.2,.13,TRIM,.05);m.box(-.19,.19,-.19,.19,.11,.20,PANEL,.03);m.box(-.09,.09,-.09,.09,.19,.215,GLOW,0)
# underside of the station, 4 m wide, falls 9 m and tapers back under the deck
m=mod('Hull4')
m.box(0,4,-1.2,-.12,-3.2,-2,HULL,.10,bot=(0,0,.15));m.box(.1,3.9,-1.4,-.35,-5.6,-3.25,DARK,.1,bot=(0,0,.7))
for i in range(4):
    x=i+.5;m.box(x-.16,x+.16,-1.2,.05,-3.9,-2.02,TRIM,.05,bot=(0,0,.35));m.box(x-.09,x+.09,-1.6,-.3,-6.4,-3.8,HULL,.04,bot=(.02,0,.9))
    m.box(x+.26,x+.74,-.4,-.10,-2.9,-2.35,PANEL if i%2 else PAINT,.03)
    m.box(x+.32,x+.68,-.2,-.09,-2.72,-2.60,GLOW if i%2 else GLOW2,0)
m.cyl((0,-.55,-3.6),(4,-.55,-3.6),.18,COPPER,14);m.cyl((0,-.62,-4.2),(4,-.62,-4.2),.24,PANEL,14);m.cyl((0,-.95,-5.1),(4,-.95,-5.1),.15,RUBBER,12)
for x in(1,3):
    m.cyl((x,-1.2,-8.2),(x,-1.0,-5.2),.42,HULL,16,.5);m.cyl((x,-1.22,-8.6),(x,-1.2,-8.15),.30,GLOW,16,.38);m.cyl((x,-1.1,-6.9),(x,-1.08,-6.6),.52,TRIM,16)
# ramp gate marker: a low light bollard beside the entrance
m=mod('Gate');m.box(-.2,.2,-.2,.2,-.1,.16,TRIM,.05);m.box(-.13,.13,-.13,.13,.14,.92,HULL,.045,top=(.03,.03,.03))
for a in range(4):
    p=Mod('t');p.box(-.035,.035,.115,.128,.30,.72,GLOW2,0);r=Matrix.Rotation(a*math.pi/2,3,'Z');m.F+=[([r@v for v in f[0]],[r@n for n in f[1]],*f[2:]) for f in p.F]
m.box(-.15,.15,-.15,.15,.88,1.0,PAINT,.03);m.box(-.07,.07,-.07,.07,.99,1.05,GLOW2,0)
# rocks, jagged and layered
from mathutils import noise
for k,(sx,sy,sz,cut) in enumerate([(1,.8,.75,6),(.8,.95,1.25,8),(1.25,.7,.55,7),(.5,.5,.4,5)]):
    m=mod(f'Rock{k}');bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1);rr=random.Random(40+k)
    pl=[(Vector((rr.gauss(0,1),rr.gauss(0,1),rr.gauss(0,.7)+.2)).normalized(),rr.uniform(.55,.85)) for _ in range(cut*2)]
    for v in bm.verts:
        p=v.co.copy()
        for n,d in pl:
            e=p.dot(n)-d
            if e>0:p-=n*e*.96
        q=p*2.1+Vector((k*7,0,0));p*=1+.16*noise.fractal(q,1,2,4)+.05*round(noise.noise(q*.8)*4)/4
        v.co=Vector((p.x*sx,p.y*sy,(p.z+.35)*sz))
    m.add(bm,ROCK,0,True)
def occl(m):
    V=[];P=[]
    for f in m.F:P.append(list(range(len(V),len(V)+len(f[0]))));V+=f[0]
    t=BVHTree.FromPolygons(V,P);r=random.Random(3);D=[]
    for i in range(28):
        z=(i+.5)/28;a=i*2.39996;D.append(Vector((math.cos(a)*math.sqrt(1-z*z),math.sin(a)*math.sqrt(1-z*z),z)))
    C={}
    def at(p,n):
        key=(round(p.x,3),round(p.y,3),round(p.z,3),round(n.x,1),round(n.y,1),round(n.z,1))
        if key not in C:
            q=n.to_track_quat('Z','Y');h=0;w=0
            for d in D:
                w+=d.z;hit=t.ray_cast(p+n*.004,q@d,.9)
                if hit[0]is not None:h+=d.z*(1-hit[3]/.9*.7)
            C[key]=1-h/w
        return C[key]
    return at
out=open(args[0],'wb');out.write(struct.pack('<i',len(M)))
for m in M:
    at=occl(m);V=[];I=[]
    for vs,ns,mid,wear,k in m.F:
        c=sum(vs,Vector())/len(vs);b=len(V)
        for p,n in zip(vs,ns):
            o=at(p+(c-p)*.04,n);V.append((p.x,p.z,p.y,n.x,n.z,n.y,mid/16,o,wear,k))
        for i in range(1,len(vs)-1):I+=[b,b+i+1,b+i]
    nm=m.name.encode();out.write(struct.pack('<i',len(nm))+nm+struct.pack('<ii',len(V),len(I)))
    for v in V:out.write(struct.pack('<10f',*v))
    out.write(struct.pack(f'<{len(I)}i',*I));print('KIT',m.name,len(V),len(I)//3)
out.close()
if len(args)>1:
    COL=[(.16,.19,.23),(.42,.46,.5),(.02,.025,.03),(.6,.16,.05),(.3,.33,.36),(.5,.25,.12),(.03,.03,.035),(.05,.7,1),(1,.5,.1),(.8,.6,.05),(.3,.27,.24)]
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
    mats=[]
    for i,c in enumerate(COL):
        a=bpy.data.materials.new(str(i));a.use_nodes=True;b=a.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=.5 if i<6 else 0;b.inputs['Roughness'].default_value=.5
        if i in(7,8):b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=4
        mats.append(a)
    def put(m,loc):
        V=[];P=[];K=[]
        for f in m.F:P.append(list(range(len(V),len(V)+len(f[0]))));V+=f[0];K.append(f[2])
        me=bpy.data.meshes.new(m.name);me.from_pydata(V,[],P)
        for a in mats:me.materials.append(a)
        for p,k in zip(me.polygons,K):p.material_index=k
        o=bpy.data.objects.new(m.name,me);o.location=loc;bpy.context.collection.objects.link(o)
    D={m.name:m for m in M};x=0
    for n in['Panel2','Pipes2','Rib1','Vent2','Tubes2','Rib1','Machine2','Panel1','Pipes1','Vent1','Tubes1']:
        put(D[n],(x,0,0));w=int(n[-1]);put(D[f'Cap{w}'],(x,0,0));x+=w
    put(D['Post'],(0,0,0));put(D['PostHead'],(0,0,0));put(D['Gate'],(-1,.8,-1.9))
    for i in range(4):put(D['Hull4'],(i*4,0,0));put(D[f'Rock{i}'],(2+i*3,1.6,-2))
    s=bpy.context.scene;s.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in[e.identifier for e in s.render.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
    s.world=bpy.data.worlds.new('w');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.12,.15,.2,1)
    l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));l.data.energy=4;l.rotation_euler=(-.8,.5,0);bpy.context.collection.objects.link(l)
    c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));bpy.context.collection.objects.link(c);c.location=(8,13,7);c.rotation_euler=(Vector((8,0,-2.6))-c.location).to_track_quat('-Z','Y').to_euler();s.camera=c;c.data.angle=1.05
    s.render.resolution_x=1800;s.render.resolution_y=1000;s.render.filepath=args[1];bpy.ops.render.render(write_still=True)
