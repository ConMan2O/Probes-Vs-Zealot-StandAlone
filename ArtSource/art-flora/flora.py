"""Trees, undergrowth and wall lights for the arenas, modelled as real geometry.
Run: blender -b -P flora.py            -> FloraKit.bytes, flora.blend, preview.png
Vertex colour: rgb = shade and tint, a = part (0 wood or metal, .33 leaf, .66 light)."""
import bpy,math,random,struct,os
from mathutils import Vector as V,Matrix as M,Quaternion as Q
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.abspath(HERE+'/../..')
WOOD,LEAF,GLOW=0,.33,.66
Z=V((0,0,1))
class Mesh:
    def __init__(s):s.p=[];s.n=[];s.c=[];s.t=[]
    def add(s,pts,nrm,col,tris):
        k=len(s.p);s.p+=pts;s.n+=nrm;s.c+=col;s.t+=[(a+k,b+k,c+k) for a,b,c in tris]
def frame(d):
    d=d.normalized();a=d.cross(Z if abs(d.z)<.95 else V((1,0,0))).normalized();return a,d.cross(a).normalized()
def tube(m,path,radii,sides=7,tone=1,rough=.12,rng=random):
    """A limb with ridged bark: every ring is knobbly and darker in its grooves."""
    pts,nr,co,tr=[],[],[],[];off=[rng.random() for _ in range(sides)]
    for i,(p,r) in enumerate(zip(path,radii)):
        d=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]);a,b=frame(d)
        for j in range(sides):
            t=2*math.pi*j/sides;k=1+rough*(2*off[j]-1)+rough*.6*(rng.random()-.5);o=a*math.cos(t)+b*math.sin(t)
            pts.append(p+o*r*k);nr.append(o);v=tone*(.55+.55*off[j])*(.85+.3*rng.random());co.append((v,v*.93,v*.86,WOOD))
    for i in range(len(path)-1):
        for j in range(sides):
            q=i*sides+j;w=i*sides+(j+1)%sides;tr+=[(q,w,w+sides),(q,w+sides,q+sides)]
    m.add(pts,nr,co,tr)
def blade(m,root,way,up,length,width,shade,tint,soft,part=LEAF,fold=.25):
    """One leaf: folded along its rib, pointed, lit with a normal borrowed from the crown so the crown reads as one body."""
    way=way.normalized();side=way.cross(up).normalized();up=side.cross(way).normalized()
    mid=root+way*length*.45;tip=root+way*length-up*length*.12
    pts=[root,mid-side*width-up*width*fold,tip,mid+side*width-up*width*fold,mid+up*width*fold*.4]
    n=[(soft*.75+up*.5-side*.25).normalized() if soft.length else up for _ in range(5)]
    n[1]=(n[1]-side*.45).normalized();n[3]=(n[3]+side*.45).normalized()
    lo=shade*.62;hi=shade*1.12
    c=[(lo*tint[0],lo*tint[1],lo*tint[2],part)]+[(shade*tint[0],shade*tint[1],shade*tint[2],part)]*1+[(hi*tint[0],hi*tint[1],hi*tint[2],part)]+[(shade*tint[0],shade*tint[1],shade*tint[2],part)]+[(shade*.86*tint[0],shade*.86*tint[1],shade*.86*tint[2],part)]
    m.add(pts,n,c,[(0,4,1),(1,4,2),(0,3,4),(4,3,2)])
def tintof(rng,k=.10):return (1+k*(rng.random()-.5)*1.6,1+k*(rng.random()-.5),1+k*(rng.random()-.5)*1.4)

def pine(seed,tall=3.3,wide=1.0,rows=11):
    rng=random.Random(seed);m=Mesh();lean=V((rng.random()-.5,rng.random()-.5,0))*.22
    P=lambda t:lean*t*t*tall+Z*(tall*t)+V((math.sin(t*5+seed)*.03,math.cos(t*4+seed)*.03,0))
    tube(m,[P(i/9)-Z*(.1 if i==0 else 0) for i in range(10)],[.115*(1-i/9)**.8+.012+(.06 if i==0 else 0) for i in range(10)],8,rng=rng)
    for i in range(5): # roots
        a=i*1.26+rng.random();d=V((math.cos(a),math.sin(a),0));tube(m,[Z*.14+d*.06,d*.2+Z*.05,d*.36-Z*.05],[.055,.04,.012],5,.8,rng=rng)
    for r in range(rows):
        t=.17+.80*r/(rows-1);reach=wide*(1-t)**.72*(.86+.28*rng.random())+.06;n=max(4,int(8-4*t));spin=rng.random()*6.28
        for b in range(n):
            if rng.random()<.07 and t<.6:continue
            a=spin+b*6.283/n+(rng.random()-.5)*.5;out=V((math.cos(a),math.sin(a),0));L=reach*(.78+.4*rng.random());base=P(t+(rng.random()-.5)*.03)
            droop=.10+.38*(1-t);at=lambda s:base+out*L*s+Z*(.10*s-droop*s*s)*L*1.1
            tube(m,[at(0),at(.5),at(.96)],[.022*(1.3-t),.013,.004],4,.7,rng=rng)
            k=max(4,int(11*L/wide+3))
            for q in range(k):
                s=.16+.84*q/(k-1);p=at(s);d=(at(min(1,s+.05))-at(s-.05)).normalized();size=L*(.36-.20*s)+.05
                for sgn in(-1,1):
                    w=(d*.75+out.cross(Z)*sgn*(.95-.25*s)-Z*.10).normalized()
                    soft=(p-(P(t)-Z*.35)).normalized();shade=.42+.62*s+.10*(rng.random()-.5)
                    blade(m,p,w,Z,size,size*.17,shade,tintof(rng),soft)
            blade(m,at(.95),d,Z,.12+.10*L,.024,1.12,tintof(rng),out)
    for q in range(5):
        a=q*1.256;blade(m,P(.985),V((math.cos(a),math.sin(a),2.2)),V((math.cos(a),math.sin(a),0)),.24,.03,1.1,tintof(rng),Z)
    return m

def limbs(m,rng,p,d,length,r,depth,tips,crook=.45,split=(2,3),shrink=.72,lift=.18,sides=7):
    path=[p];rad=[r];n=4
    for i in range(n):
        d=(d+V((rng.random()-.5,rng.random()-.5,rng.random()-.5))*crook+Z*lift*.4).normalized();p=p+d*length/n;path.append(p);rad.append(r*(1-.42*(i+1)/n))
    if depth==0:rad[-1]=.006
    tube(m,path,rad,max(4,sides),1,.16,rng)
    if depth==0:tips.append((p,d));return
    if depth==1:tips.append((p,d))
    n=rng.choice(split);spin=rng.random()*6.28;a,b=frame(d)
    for i in range(n):
        t=spin+i*6.283/n+(rng.random()-.5)*.6;out=(d*.62+(a*math.cos(t)+b*math.sin(t))*(.75+.3*rng.random())+Z*lift).normalized()
        limbs(m,rng,p,out,length*shrink*(.8+.4*rng.random()),rad[-1]*.86,depth-1,tips,crook,split,shrink,lift,sides-1)
def roots(m,rng,r,n=6,reach=.5):
    for i in range(n):
        a=i*6.283/n+rng.random()*.6;d=V((math.cos(a),math.sin(a),0));s=V((-d.y,d.x,0))*(rng.random()-.5)*.3;L=reach*(.7+.6*rng.random())
        tube(m,[Z*.24+d*r*.4,d*(r+.35*L*.6)+Z*.07,d*(r+L*.7)+s*.6+Z*.015,d*(r+L)+s-Z*.05],[r*.62,r*.42,r*.26,.01],6,.85,.18,rng)
def broad(seed,tall=1.15,clumps=1.0):
    rng=random.Random(seed);m=Mesh();tips=[];roots(m,rng,.15)
    limbs(m,rng,V((0,0,-.05)),V((rng.random()-.5,rng.random()-.5,2.4)).normalized(),tall,.17,2,tips,.42,(3,3),.62,.22,8)
    mid=sum((t[0] for t in tips),V())/len(tips)-Z*.35
    for p,d in tips:
        R=(.30+.13*rng.random())*clumps;n=46
        for i in range(n):
            z=1-2*(i+.5)/n;a=i*2.39996+rng.random()*.5;o=V((math.sqrt(1-z*z)*math.cos(a),math.sqrt(1-z*z)*math.sin(a),z*.62))
            if z<-.55:continue
            q=p+o*R*(.62+.5*rng.random());w=(o+V((rng.random()-.5,rng.random()-.5,rng.random()-.75))*.9).normalized()
            soft=((q-mid).normalized()+o*.8).normalized();shade=.46+.42*(z*.5+.5)+.22*max(0,min(1,(q.z-mid.z)/1.1))+.12*(rng.random()-.5)
            size=.15+.09*rng.random();blade(m,q,w,(o+Z*.6).normalized(),size,size*.34,shade,tintof(rng,.16),soft)
    return m
def dead(seed,tall=1.1):
    rng=random.Random(seed);m=Mesh();tips=[];roots(m,rng,.13,6,.45)
    limbs(m,rng,V((0,0,-.05)),V((rng.random()-.5,rng.random()-.5,2.2)).normalized(),tall,.145,3,tips,.62,(2,3),.66,.12,8);return m
def fern(seed,n=11,size=.55):
    rng=random.Random(seed);m=Mesh();spin=rng.random()*6
    for i in range(n):
        a=spin+i*2.39996;out=V((math.cos(a),math.sin(a),0));L=size*(.65+.5*rng.random());up=.9-.5*i/n
        at=lambda s:out*L*s*(1-.15*up)+Z*(L*(up*s*1.5-1.25*s*s*up-.12*s*s)+.01)
        for q in range(9):
            s=.12+.88*q/8;p=at(s);d=(at(min(1,s+.05))-at(s-.05)).normalized();w=L*(.30*math.sin(math.pi*min(1,s*.85+.12))+.03)
            for sgn in(-1,1):blade(m,p,d*.55+out.cross(Z)*sgn,Z,w,w*.20,.45+.6*s,tintof(rng),(Z+out*s*.6).normalized())
    return m
def shrub(seed):
    rng=random.Random(seed);m=Mesh();tips=[]
    for i in range(4):
        a=i*1.6+rng.random();limbs(m,rng,V((0,0,-.02)),V((math.cos(a),math.sin(a),1.1)).normalized(),.24,.028,1,tips,.4,(2,3),.7,.1,5)
    for p,d in tips:
        for i in range(16):
            o=V((rng.gauss(0,1),rng.gauss(0,1),rng.gauss(0,1)+.4)).normalized();q=p+o*.12*(.6+.7*rng.random());s=.10+.05*rng.random()
            blade(m,q,(o+d*.4),Z,s,s*.32,.45+.7*max(0,min(1,q.z/.5)),tintof(rng,.16),(q-Z*.05).normalized())
    return m
def bulb(m,p,d,r,rng):
    pts,nr,co,tr=[],[],[],[];a,b=frame(d);R=[(-.9,.35),(-.4,.95),(.3,.9),(1.1,.45),(1.7,.03)]
    for i,(h,w) in enumerate(R):
        for j in range(7):
            t=j*6.283/7;o=a*math.cos(t)+b*math.sin(t);pts.append(p+d*h*r+o*w*r);nr.append((o+d*(h*.5)).normalized());v=.25+.75*min(1,i/2.5);co.append((v,v,v,GLOW))
    for i in range(4):
        for j in range(7):q=i*7+j;w=i*7+(j+1)%7;tr+=[(q,w,w+7),(q,w+7,q+7)]
    m.add(pts,nr,co,tr)
def lantern(seed,n=6,size=.62):
    """Night plant: broad dark leaves and curled stalks that end in a glowing bud."""
    rng=random.Random(seed);m=Mesh()
    for i in range(9):
        a=i*2.4+rng.random()*.4;out=V((math.cos(a),math.sin(a),.55+.5*rng.random()));L=.26+.18*rng.random();blade(m,V((0,0,.0)),out,Z,L,L*.24,.6+.3*rng.random(),tintof(rng),out.normalized(),fold=.6)
    for i in range(n):
        a=i*6.283/n+rng.random()*.7;out=V((math.cos(a),math.sin(a),0));L=size*(.6+.6*rng.random());at=lambda s:out*L*.55*s**1.6+Z*L*(1.15*s-.42*s**4)
        path=[at(j/6) for j in range(7)];tube(m,path,[.022,.018,.015,.012,.010,.009,.009],5,.55,.05,rng);d=(path[-1]-path[-2]).normalized();bulb(m,path[-1]+d*.03,d,.042+.016*rng.random(),rng)
    return m
def boxy(m,lo,hi,bev,shade,part,taper=0):
    """A chamfered block. taper pulls the front face in."""
    x0,y0,z0=lo;x1,y1,z1=hi;b=bev;out=[]
    front=[(x0+b,z0+b),(x1-b,z0+b),(x1-b,z1-b),(x0+b,z1-b)];rim=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
    F=[V((x,y1,z)) for x,z in front];R=[V((x,y1-b,z)) for x,z in rim];B=[V((x,y0,z)) for x,z in rim]
    def quad(q,k):
        n=(q[1]-q[0]).cross(q[2]-q[0]).normalized();c=sum(q,V())/4-V(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))
        if n.dot(c)<0:q=q[::-1];n=-n
        v=shade*k;m.add(list(q),[n]*4,[(v,v,v,part)]*4,[(0,1,2),(0,2,3)])
    quad(F,1)
    for i in range(4):j=(i+1)%4;quad([R[i],R[j],F[j],F[i]],1.35);quad([B[i],B[j],R[j],R[i]],.7)
def walllight():
    """Bolted to a cliff, facing +y: heavy frame, two louvres and a slim upright light."""
    m=Mesh();boxy(m,(-.26,0,-.62),(.26,.07,.62),.03,.55,WOOD);boxy(m,(-.20,.06,-.54),(-.09,.17,.54),.03,.85,WOOD);boxy(m,(.09,.06,-.54),(.20,.17,.54),.03,.85,WOOD)
    boxy(m,(-.065,.06,-.46),(.065,.125,.46),.022,1,GLOW)
    for z in(-.5,.5):boxy(m,(-.24,.06,z-.07),(.24,.20,z+.07),.03,1.0,WOOD)
    for z in(-.16,.16):boxy(m,(-.10,.10,z-.025),(.10,.165,z+.025),.012,.7,WOOD)
    return m
def post():
    """Path light: a short armoured bollard with a light band under its hood."""
    m=Mesh()
    def ring(prof,part,sh):
        n=8;pts,nr,co,tr=[],[],[],[]
        for (r0,z0),(r1,z1) in zip(prof,prof[1:]):
            for j in range(n):
                a,b=(j+.5)*6.283/n,(j+1.5)*6.283/n;A,B=V((math.cos(a),math.sin(a),0)),V((math.cos(b),math.sin(b),0));q=[A*r0+Z*z0,B*r0+Z*z0,B*r1+Z*z1,A*r1+Z*z1]
                nn=(A+B).normalized()*(z1-z0)-Z*(r1-r0)
                nn=nn.normalized() if nn.length>1e-6 else Z;v=sh*(.8+.35*max(0,nn.z));m.add(q,[nn]*4,[(v,v,v,part)]*4,[(0,1,2),(0,2,3)])
    ring([(.20,-.05),(.20,.07),(.165,.11),(.105,.13),(.095,.52),(.12,.55),(.12,.58),(.085,.585)],WOOD,.75);ring([(.082,.585),(.088,.60),(.088,.70),(.082,.715)],GLOW,1);ring([(.085,.715),(.155,.725),(.16,.755),(.10,.82),(.0,.835)],WOOD,.95)
    for i in range(4):
        a=i*math.pi/2;c,s=math.cos(a),math.sin(a);k=Mesh();boxy(k,(-.025,.08,.05),(.025,.17,.46),.012,.9,WOOD)
        R=M.Rotation(a,3,'Z');m.add([R@p for p in k.p],[R@n for n in k.n],k.c,k.t)
    return m
KIT={'PineA':pine(3),'PineB':pine(11,2.7,.85,9),'PineC':pine(23,3.9,1.1,13),'BroadA':broad(5),'BroadB':broad(17,.95,1.1),'DeadA':dead(4),'DeadB':dead(9,.9),
 'FernA':fern(2),'FernB':fern(8,8,.42),'ShrubA':shrub(6),'ShrubB':shrub(13),'LanternA':lantern(1),'LanternB':lantern(7,4,.48),'WallLight':walllight(),'Post':post()}
def write(path):
    with open(path,'wb') as f:
        f.write(struct.pack('<i',len(KIT)))
        for name,m in KIT.items():
            f.write(struct.pack('<i',len(name))+name.encode()+struct.pack('<ii',len(m.p),3*len(m.t)))
            for p,n,c in zip(m.p,m.n,m.c):f.write(struct.pack('<10f',p.x,p.z,p.y,n.x,n.z,n.y,*c))
            for a,b,c in m.t:f.write(struct.pack('<3i',a,c,b))
def preview():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat=bpy.data.materials.new('Flora');nt=mat.node_tree;b=nt.nodes['Principled BSDF'];at=nt.nodes.new('ShaderNodeVertexColor');at.layer_name='Tone'
    nt.links.new(at.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.8
    base={WOOD:(.10,.085,.075),LEAF:(.07,.15,.07),GLOW:(.15,.6,1)}
    for i,(name,m) in enumerate(KIT.items()):
        me=bpy.data.meshes.new(name);me.from_pydata([tuple(p) for p in m.p],[],m.t);l=me.color_attributes.new('Tone','FLOAT_COLOR','POINT')
        for k,c in enumerate(m.c):q=base[c[3]];l.data[k].color=(c[0]*q[0],c[1]*q[1],c[2]*q[2],1)
        me.normals_split_custom_set_from_vertices([tuple(n) for n in m.n]);me.materials.append(mat)
        o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);small=i>=7;j=i-7 if small else i;o.location=((j-3.2)*(1.35 if small else 2.5),-3.0 if small else 0,.62 if name=='WallLight' else 0)
        if small:o.scale=(1.5,)*3
        if name=='WallLight':o.rotation_euler[2]=math.pi
    bpy.ops.mesh.primitive_plane_add(size=60);g=bpy.data.materials.new('G');g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.035,.05,.03,1);bpy.context.object.data.materials.append(g)
    s=bpy.data.lights.new('S','SUN');s.energy=4;s.angle=.05;so=bpy.data.objects.new('S',s);so.rotation_euler=(.7,.2,.6);bpy.context.collection.objects.link(so)
    sc=bpy.context.scene;sc.world=bpy.data.worlds.new('W');sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.25,.32,.42,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.6
    c=bpy.data.cameras.new('C');c.lens=50;co=bpy.data.objects.new('C',c);bpy.context.collection.objects.link(co);co.location=(0,-22,15);co.rotation_euler=(V((0,-.6,.9))-co.location).to_track_quat('-Z','Y').to_euler();sc.camera=co
    sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True;sc.render.resolution_x=1800;sc.render.resolution_y=900;sc.render.filepath=HERE+'/preview.png';bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=HERE+'/flora.blend')
write(ROOT+'/Assets/Hunt/Resources/FloraKit.bytes');print({k:len(m.t) for k,m in KIT.items()});preview()
