"""The Zealot's gear and powers as rendered 3D icons.  blender -b -P gear.py -- [names... | all] [--out dir]
Every kind has its own silhouette per tier: more edges, spikes and light the further it goes."""
import bpy,math,sys,os,random
from mathutils import Vector as V,Matrix as M
HERE=os.path.dirname(os.path.abspath(__file__));A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['all']
OUT=A[A.index('--out')+1] if '--out' in A else os.path.join(HERE,'icons');NAMES=[a for a in A if not a.startswith('--') and a!=OUT]
os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)];return tuple(((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in c)+(1,)
MATS={}
def mat(col,metal=1,rough=.32,emit=0,wear=.35,name=None):
    key=(col,metal,rough,emit,wear)
    if key in MATS:return MATS[key]
    m=bpy.data.materials.new('m');n=m.node_tree;b=n.nodes['Principled BSDF'];L=n.links;N=n.nodes.new
    if emit:
        b.inputs['Base Color'].default_value=lin(col);b.inputs['Emission Color'].default_value=lin(col);b.inputs['Emission Strength'].default_value=emit;b.inputs['Roughness'].default_value=.3
    else:
        # Brushed, scratched metal: dirt sits in the grooves, edges are worn bright.
        nz=N('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=7;nz.inputs['Detail'].default_value=9;fine=N('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=60;fine.inputs['Detail'].default_value=4
        ao=N('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.22;ao.samples=8
        ge=N('ShaderNodeBevel');ge.samples=6;ge.inputs['Radius'].default_value=.035;geo=N('ShaderNodeNewGeometry');dot=N('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';L.new(ge.outputs[0],dot.inputs[0]);L.new(geo.outputs['Normal'],dot.inputs[1])
        edge=N('ShaderNodeMapRange');edge.inputs[1].default_value=.995;edge.inputs[2].default_value=.90;L.new(dot.outputs['Value'],edge.inputs[0])
        r1=N('ShaderNodeMapRange');r1.inputs[1].default_value=.35;r1.inputs[2].default_value=.7;r1.inputs[3].default_value=.62;r1.inputs[4].default_value=1.12;L.new(nz.outputs[0],r1.inputs[0])
        base=N('ShaderNodeMix');base.data_type='RGBA';base.blend_type='MULTIPLY';base.inputs[0].default_value=1;base.inputs[6].default_value=lin(col);L.new(r1.outputs[0],base.inputs[7])
        occ=N('ShaderNodeMix');occ.data_type='RGBA';occ.blend_type='MULTIPLY';occ.inputs[0].default_value=.85;L.new(base.outputs[2],occ.inputs[6]);L.new(ao.outputs[0],occ.inputs[7])
        worn=N('ShaderNodeMix');worn.data_type='RGBA';c=lin(col);worn.inputs[7].default_value=tuple(min(1,x*1.7+.12) for x in c[:3])+(1,);k=N('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=wear*1.6;L.new(edge.outputs[0],k.inputs[0]);L.new(k.outputs[0],worn.inputs[0]);L.new(occ.outputs[2],worn.inputs[6])
        L.new(worn.outputs[2],b.inputs['Base Color']);b.inputs['Metallic'].default_value=metal
        r2=N('ShaderNodeMapRange');r2.inputs[3].default_value=max(.05,rough-.10);r2.inputs[4].default_value=rough+.18;L.new(nz.outputs[0],r2.inputs[0]);L.new(r2.outputs[0],b.inputs['Roughness'])
        bu=N('ShaderNodeBump');bu.inputs['Strength'].default_value=.10;bu.inputs['Distance'].default_value=.02;L.new(fine.outputs[0],bu.inputs['Height']);L.new(bu.outputs[0],b.inputs['Normal'])
    MATS[key]=m;return m
def gem(col,power=1.2):
    key=('gem',col,power)
    if key in MATS:return MATS[key]
    m=bpy.data.materials.new('gem');n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=lin(col);b.inputs['Roughness'].default_value=.05;b.inputs['Transmission Weight'].default_value=.35;b.inputs['IOR'].default_value=1.75;b.inputs['Coat Weight'].default_value=1
    lw=n.nodes.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.45;r=n.nodes.new('ShaderNodeMapRange');r.inputs[3].default_value=min(1.5,power*.30);r.inputs[4].default_value=min(1.5,power*.30)*.10;n.links.new(lw.outputs[1],r.inputs[0]);b.inputs['Emission Color'].default_value=lin(col);n.links.new(r.outputs[0],b.inputs['Emission Strength']);MATS[key]=m;return m
def obj(verts,faces,m,bev=.02,seg=2,smooth=False,at=None):
    me=bpy.data.meshes.new('o');me.from_pydata([tuple(v) for v in verts],[],faces);me.validate();o=bpy.data.objects.new('o',me);sc.collection.objects.link(o);me.materials.append(m)
    import bmesh;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=smooth
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;b.limit_method='ANGLE';b.angle_limit=.5
    if at is not None:o.matrix_world=at
    return o
def slab(pts,y0,y1,m,bev=.02,at=None,inset=0):
    """An outline in x/z, extruded in y. inset narrows the front for a chamfered plate."""
    n=len(pts);c=V((sum(p[0] for p in pts)/n,sum(p[1] for p in pts)/n));f=[V((p[0]+(c.x-p[0])*inset,y0,p[1]+(c.y-p[1])*inset)) for p in pts];b=[V((p[0],y1,p[1])) for p in pts]
    return obj(f+b,[list(range(n)),list(range(2*n-1,n-1,-1))]+[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)],m,bev,at=at)
def ridge(left,right,m,thick=.09,at=None,bev=.006):
    """A ground blade: a spine down the middle, bevels to a sharp edge on both sides. left/right: x per height."""
    n=len(left);v=[];f=[]
    for (z,l),(_,r) in zip(left,right):
        mid=(l+r)/2;t=thick*min(1,abs(r-l)/.28);v+=[(l,0,z),(mid,-t,z),(r,0,z),(mid,t,z)]
    for i in range(n-1):
        for j in range(4):a=i*4+j;b=i*4+(j+1)%4;f.append([a,b,b+4,a+4])
    f+=[[0,1,2,3],[4*n-1,4*n-2,4*n-3,4*n-4]];return obj(v,f,m,bev,1,at=at)
def lathe(prof,m,n=40,at=None,smooth=True,bev=0,squash=1):
    v=[(r*math.cos(j*2*math.pi/n),r*math.sin(j*2*math.pi/n)*squash,z) for r,z in prof for j in range(n)];f=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(len(prof)-1) for j in range(n)]
    f+=[list(range(n)),list(range((len(prof)-1)*n,len(prof)*n))];o=obj(v,f,m,bev,at=at,smooth=smooth)
    if smooth:e=o.modifiers.new('e','EDGE_SPLIT');e.split_angle=.7
    return o
def pipe(pts,r,m,n=10,r1=None,closed=False,squash=1):
    pts=[V(p) for p in pts];k=len(pts);v=[];f=[];prev=None
    for i,p in enumerate(pts):
        a=pts[(i-1)%k] if closed or i else p;b=pts[(i+1)%k] if closed or i<k-1 else p;d=(b-a).normalized();s=d.cross(V((0,1,0)) if abs(d.y)<.9 else V((1,0,0))).normalized();u=s.cross(d).normalized();q=r if r1 is None else r+(r1-r)*i/(k-1)
        v+=[p+(s*math.cos(j*2*math.pi/n)+u*math.sin(j*2*math.pi/n)*squash)*q for j in range(n)]
    for i in range(k if closed else k-1):
        for j in range(n):f.append([i*n+j,i*n+(j+1)%n,((i+1)%k)*n+(j+1)%n,((i+1)%k)*n+j])
    if not closed:f+=[list(range(n)),list(range((k-1)*n,k*n))]
    return obj(v,f,m,0,smooth=True)
def cut(at,r,m,h=None,n=8,turn=0,flat=.55):
    """A brilliant: table, crown and pavilion, facing the viewer (-y)."""
    at=V(at);h=h or r;P=[(.02,.50),(flat,.42),(1,.05),(.96,-.05),(.55,-.55),(.02,-.9)]
    v=[];f=[]
    for i,(q,y) in enumerate(P):v+=[at+V((q*r*math.cos(turn+(j+.5*(i%2))*2*math.pi/n),-y*r*.75,q*h*math.sin(turn+(j+.5*(i%2))*2*math.pi/n))) for j in range(n)]
    for i in range(len(P)-1):
        for j in range(n):
            a,b,c,d=i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j
            f+=([[a,b,d],[b,c,d]] if i%2==0 else [[a,b,c],[a,c,d]])
    f+=[list(range(n)),list(range((len(P)-1)*n,len(P)*n))];return obj(v,f,m,0)
def spike(a,b,r,m,n=5,flat=1):
    a,b=V(a),V(b);d=(b-a).normalized();s=d.cross(V((0,1,0))).normalized();u=s.cross(d);v=[a+(s*math.cos(j*2*math.pi/n)+u*flat*math.sin(j*2*math.pi/n))*r for j in range(n)]+[b];return obj(v,[list(range(n))]+[[j,(j+1)%n,n] for j in range(n)],m,.008,1)
def turn(deg,axis='Y',p=(0,0,0)):return M.Translation(p)@M.Rotation(math.radians(deg),4,axis)
def bez(p,n=14):
    p=[V(q) for q in p];o=[]
    for i in range(n):
        t=i/(n-1);q=list(p)
        while len(q)>1:q=[a.lerp(b,t) for a,b in zip(q,q[1:])]
        o.append(q[0])
    return o
DARK='14171b';GRIP='241a16'
# main metal, second metal, light (or None), light power
TIER={'Copper':('9a5230','4a3026',None),'Iron':('565b61','2f3338',None),'Steel':('8d98a3','3b434b',None),'Silver':('c3ccd4','4c5662',None),'Golden':('c98f2e','4d3514',None),'Platinum':('b9c4c6','2e4a50','7fe3e8'),
 'Mithril':('8fb7c9','26414f','6fd0ff'),'Diamond':('b8d8e6','2b4757','a8ecff'),'Pro':('3a4048','191d22','ff7a2a'),'Energizer':('34404a','12181e','38c8ff'),'Pulverizer':('4a3a34','1c1512','ff5a1c'),
 'Atomizer':('3a4638','141b14','8dff3a'),'Elucidator':('2c2f36','0d0f13','e8f4ff'),'Ultimate':('4a2f55','170f1e','c65cff'),'Plutonium':('33423a','0f1713','3affb0'),'Radiant':('caa45a','4a3416','ffd25a'),'Final':('1c1517','0a0708','ff2414')}
def blade(t,name):
    a,b,g=TIER[name];main=mat(a,1,.24,wear=.6);dark=mat(b,1,.42);grip=mat(GRIP,.1,.75);hot=mat(g,0,.3,4.2 if t<17 else 5) if g else None;w=.20+.011*min(t,14);top=1.28+.012*t
    # Zealot blades: broad, slightly curved, mounted on a forearm bracket instead of a sword hilt.
    n=16;L=[];R=[]
    for i in range(n):
        s=i/(n-1);z=-.42+(top+.42)*s;bow=.13*math.sin(s*2.6)-.05*s;half=w*(1-.18*s)*(1 if s<.72 else max(.0,(1-s)/.28)**.62)+.004
        notch=0
        if t>=5 and .10<s<.24:notch=.05
        if t in(3,6,7,11,13,14,17) and .30<s<.62 and i%2==0:notch=-.045-.03*(t>=11)
        L.append((z,bow-half-(-notch)));R.append((z,bow+half*(.92 if t<9 else 1.0)))
    if t>=9:
        # Split energy blade: two steel rails with light burning between them.
        ridge([(z,l) for z,l in L],[(z,l+(r-l)*.36) for (z,l),(_,r) in zip(L,R)],main,.08);ridge([(z,l+(r-l)*.60) for (z,l),(_,r) in zip(L,R)],[(z,r) for z,r in R],main,.07)
        ridge([(z*.985,l+(r-l)*.35) for (z,l),(_,r) in zip(L,R)],[(z*.985,l+(r-l)*.61) for (z,l),(_,r) in zip(L,R)],hot,.045)
        for k in range(2+(t-9)//3):
            z=-.10+.27*k;x=.13*math.sin((z+.42)/(top+.42)*2.6)-.02;slab([(x-.13,z-.035),(x+.13,z+.0),(x+.13,z+.05),(x-.13,z+.02)],-.10,.10,dark,.012)
    else:
        ridge(L,R,main,.085)
        if t>=4:pipe([((l+r)/2,-.085,z) for (z,l),(_,r) in list(zip(L,R))[2:11]],.018,dark if not hot else hot)
        if t>=6:pipe([((l+r)/2,.085,z) for (z,l),(_,r) in list(zip(L,R))[2:11]],.018,hot)
        if t==8:
            for k in range(4):cut((.05+.05*k-.02,-.10,-.05+.26*k),.055,gem('bff2ff',2),h=.09,n=6)
    # bracket
    slab([(-.27,-.40),(-.33,-.58),(-.22,-.76),(.20,-.76),(.33,-.60),(.29,-.40),(.12,-.30),(-.12,-.30)],-.15,.15,dark,.03,inset=.10)
    slab([(-.15,-.44),(-.17,-.60),(-.10,-.68),(.10,-.68),(.17,-.60),(.15,-.44)],-.20,-.12,main,.02,inset=.12)
    pipe([(0,0,-.72),(0,0,-1.22)],.082,grip,14);[lathe([(.095,-.012),(.105,0),(.095,.012)],dark,20,turn(0,p=(0,0,-.80-.09*k))) for k in range(5)]
    lathe([(.05,-.10),(.12,-.07),(.13,0),(.10,.05),(.06,.06)],main,8,turn(0,p=(0,0,-1.27)),False,.01)
    for s in(-1,1):
        q=.18+.018*t;spike((s*.25,0,-.52),(s*(.36+q),0,-.40+q*(.9 if t>=6 else -.25)),.085,main if t%2 else dark,5,.6)
        if t>=11:spike((s*.27,0,-.62),(s*(.42+q*.7),0,-.86),.07,dark,5,.6)
        if t>=14:spike((s*.18,0,-.36),(s*(.30+q*.5),0,-.02+q*.5),.055,main,4,.6)
    if hot:cut((0,-.22,-.56),.085,gem(g,5),n=6)
    elif t>=3:cut((0,-.21,-.56),.07,gem({3:'4b88c8',4:'5aa0ff',5:'ff5a30'}[t],1),n=6)
    if t>=15:
        for k in range(10):
            an=k*.628+.3;r=.55+.1*(k%3);cut((r*math.cos(an)*.8+.06,.12,.35+r*math.sin(an)),.022+.012*(k%2),mat(g,0,.3,9),n=4)
AR=[('Wooden','6b4a2e','35241a',None),('Reinforced','6b4a2e','6d747b',None),('Iron','5b6066','2d3136',None),('Steel','8d98a3','39424a',None),('Silver','c3ccd4','4c5662',None),('Gold','c98f2e','4d3514',None),('Platinum','b9c4c6','2e4a50','7fe3e8'),('Titanium','7d8894','262d35','58b8ff'),
 ('Chromite','4e5a63','171c21','38c8ff'),('Pyrite','a87f35','2e2412','ffb02e'),('Tungsten','3f4348','131518','ff7a2a'),('Nano','2f3a44','0f151b','44f0ff'),('Uranium','3b4a37','121a12','8dff3a'),('Rubidium','4a2326','160b0c','ff2f22')]
def armor(t):
    _,a,b,g=AR[t-1];metal=0 if t<=1 else 1;main=mat(a,0 if t<=2 else 1,.6 if t<=2 else .30,wear=.5);dark=mat(b,1 if t>1 else 0,.45);hot=mat(g,0,.3,3.6) if g else None;under=mat(DARK,.6,.6)
    slab([(-.52,.50),(-.62,.12),(-.44,-.52),(-.20,-.80),(.20,-.80),(.44,-.52),(.62,.12),(.52,.50),(.20,.62),(-.20,.62)],-.10,.30,under,.05)
    for s in(-1,1):
        slab([(s*.035,.40),(s*.24,.56),(s*.54,.46),(s*.62,.14),(s*.42,-.10),(s*.035,-.17)],-.38,-.06,main,.035,inset=.16)
        for k in range(3):z=-.24-.19*k;w=.44-.085*k;slab([(s*.03,z),(s*w,z+.07),(s*(w-.05),z-.10),(s*.03,z-.15)],-.31+.035*k,-.04,main if (k+t)%2 else dark,.022,inset=.12)
        # pauldron: overlapping lames
        for k in range(3 if t>=3 else 2):
            q=.36-.055*k;c=V((s*(.70+.045*k),-.02,.44-.17*k));slab([(c.x+q*math.cos(u)*.95,c.z+q*.72*math.sin(u)) for u in [i*math.pi/9 for i in range(-1,11)]],-.34+.05*k,.24,main if k%2==0 else dark,.035,inset=.22)
        n=0 if t<4 else 1 if t<8 else 2 if t<12 else 3
        for k in range(n):spike((s*(.72+.12*k),-.02,.62-.10*k),(s*(.86+.24*k),0,1.02-.20*k+.02*t),.085,dark if t<10 else main,5,.7)
        slab([(s*.05,.52),(s*.30,.56),(s*.36,.82),(s*.22,.90),(s*.12,.66)],-.24,.16,dark,.03,inset=.12)
        if t>=2:[lathe([(.0,-.02),(.032,-.015),(.032,.015),(.0,.03)],dark if t>2 else mat('9aa3ab'),10,turn(90,'X',(s*x,-.37,z))) for x,z in((.46,.36),(.50,.12),(.14,.40))]
        if hot:pipe([(s*.30,-.375,.36),(s*.40,-.365,.12),(s*.22,-.36,-.06)],.018,hot,8);pipe([(s*.80,-.33,.52),(s*.96,-.20,.36)],.02,hot,8)
    slab([(-.14,.52),(.14,.52),(.10,.36),(-.10,.36)],-.36,-.1,dark,.02);r=.135+.004*t;lathe([(r+.05,-.04),(r+.06,0),(r+.02,.05),(r-.01,.05)],dark,8 if t>=6 else 24,turn(90,'X',(0,-.36,.14)),t<6,.01)
    cut((0,-.41,.14),r,gem(g or {1:'6a4a2a',2:'77818a',3:'3f6ea0',4:'4b88c8',5:'5aa0ff',6:'ff5a30'}[t],4 if g else .5),n=6 if t>=6 else 8)
GL=[('Cloth','6a5a48','3a3026'),('Leather','6e3f24','2e1b12'),('Hide','57452f','8a7658'),('Scale','3f5a4a','1e2c26'),('Bone','cfc4a6','4a4030'),('Electronic','38434e','38c8ff'),('Mega','8a5a22','ff9a2a'),('Super','3b2448','c65cff')]
def gloves(t):
    _,a,b=GL[t-1];tech=t>=6;main=mat(a,1 if t in(4,6,7,8) else 0,.34 if t>=6 else .62,wear=.45);sec=mat('15191e',1,.4) if tech else mat(b,0,.6);hot=mat(b,0,.3,3.6) if tech else None
    # A clawed gauntlet, palm away, seen on its back.
    lathe([(.36,-1.0),(.42,-.96),(.40,-.80),(.30,-.42),(.27,-.30)],main,10 if tech else 28,squash=.72,smooth=not tech,bev=.012);lathe([(.44,-.03),(.46,0),(.44,.04)],sec,28,turn(0,p=(0,0,-.86)),squash=.72)
    slab([(-.30,-.34),(-.37,.04),(-.33,.24),(.30,.26),(.35,.02),(.28,-.34)],-.17,.15,main,.07,inset=.10);slab([(-.22,-.26),(-.27,.05),(-.22,.16),(.20,.17),(.25,.03),(.20,-.26)],-.25,-.13,sec,.035,inset=.16)
    for i,(x,l,lean) in enumerate(((-.27,.80,-.16),(-.09,.93,-.05),(.09,.90,.06),(.26,.74,.18))):
        p=V((x,-.02,.20));d=V((lean,0,1)).normalized()
        for k,(q,r) in enumerate(((.40,.100),(.33,.088),(.27,.074))):
            q*=l;e=p+d*q;pipe([p,p+d*q*.12,e-d*q*.12,e],r,main,10);lathe([(r*1.0,-.03),(r*1.22,0),(r*1.0,.03)],sec,12,M.Translation(p)@V((0,0,1)).rotation_difference(d).to_matrix().to_4x4())
            if t>=4 and k<2:c=p+d*q*.5;slab([(-.075,-.10*l),(-.055,.10*l),(.055,.10*l),(.075,-.10*l),(0,-.15*l)],-.135,-.06,main if t!=5 else sec,.014,at=M.Translation((c.x,0,c.z))@M.Rotation(math.atan2(d.x,d.z),4,'Y'),inset=.2)
            p=e;d=(d+V((-lean*.35,-.10,0))).normalized()
        if t>=3:spike(p-d*.03,p+d*(.16+.022*t)+V((0,-.05,0)),.062,hot or mat('cfc4a6' if t in(3,5) else '9aa3ab',0 if t in(3,5) else 1,.3),6)
        cut((x,-.21,.20),.062+.004*t,gem(b,4) if tech else sec,n=6)
    p=V((.31,-.04,-.16))
    for q,r,d in((.34,.105,(.85,-.1,.55)),(.28,.088,(.55,-.15,.85))):d=V(d).normalized();e=p+d*q;pipe([p,p+d*q*.12,e-d*q*.12,e],r,main,10);p=e
    if t>=3:spike(p,p+V((.06,-.04,.20)),.06,hot or mat('cfc4a6' if t in(3,5) else '9aa3ab',0,.4),6)
    if t>=4:
        for k in range(3):slab([(-.33+.03*k,-.50-.15*k),(0,-.62-.15*k),(.33-.03*k,-.50-.15*k),(.36,-.40-.15*k),(0,-.50-.15*k),(-.36,-.40-.15*k)],-.36+.02*k,-.24,main,.016)
    if tech:
        pipe([(-.14,-.262,-.20),(-.17,-.262,.06),(0,-.262,.10),(.15,-.262,.05),(.12,-.262,-.20)],.016,hot,8);[spike((s*.36,0,-.74),(s*(.52+.05*(t-5)),0,-.40),.07,sec,5,.6) for s in(-1,1)]
        cut((0,-.29,-.08),.10,gem(b,5),n=6)
AM=[('Zircon','5cc8d8'),('Amethyst','8b3fd0'),('Topaz','ff9a22'),('Spinel','e0407a'),('Sapphire','2a5cff'),('Emerald','18c060'),('Ruby','ff1f2a'),('Corundum','ff6a3a'),('Titanium','7ec8ff'),('Obsidian','a040ff'),('Diamond','dff6ff')]
FR=['6f4a30','565b61','8d98a3','8d98a3','c3ccd4','c3ccd4','c98f2e','c98f2e','4e5a63','1c1a22','b8d8e6']
def amulet(t):
    main=mat(FR[t-1],1,.28,wear=.55);dark=mat('1d2126',1,.45);g=gem(AM[t-1][1],1.3+.28*t);hot=mat(AM[t-1][1],0,.3,3);r=.33+.010*t
    for i in range(22):
        s=(i+.5)/22;x=.80*math.cos(math.pi*(1-s));z=.30+.86*math.sin(math.pi*s)**.8 if True else 0;q=M.Translation((x,.10,z))@M.Rotation(-math.atan2(.86*math.cos(math.pi*s),.8*math.sin(math.pi*s)+.01)*1.0,4,'Y')@M.Rotation(math.radians(90*(i%2)),4,'X')
        o=pipe([(.075*math.cos(u*math.pi/6),0,.045*math.sin(u*math.pi/6)) for u in range(12)],.017,main,6,closed=True);o.matrix_world=q
    c=V((0,0,-.30));n=6 if t%3 else 8
    lathe([(r+.05,-.09),(r+.12,-.03),(r+.12,.05),(r+.03,.10),(r-.03,.08)],main,n,turn(90,'X',c)@M.Rotation(math.pi/n,4,'Z'),False,.018);lathe([(r+.02,-.12),(r+.10,-.05),(r-.02,-.05)],dark,n,turn(90,'X',c)@M.Rotation(math.pi/n,4,'Z'),False,.008)
    cut(c+V((0,-.09,0)),r,g,n=n,turn=math.pi/n,flat=.5)
    k=0 if t<3 else 4 if t<6 else 6 if t<9 else 8
    for i in range(k):a=i*2*math.pi/k+math.pi/k;d=V((math.cos(a),0,math.sin(a)));spike(c+d*(r+.07),c+d*(r+.22+.018*t),.07,main if i%2 else dark,4,.6)
    for s in(-1,1):pipe(bez([(s*.80,.08,.30),(s*.80,.0,.0),(s*(r+.10),0,-.10)]),.03,main,8);slab([(s*.70,.20),(s*.86,.34),(s*.90,.16),(s*.76,.06)],-.05,.12,dark,.015)
    if t>=7:
        for i in range(n):a=(i)*2*math.pi/n;cut(c+V(((r+.075)*math.cos(a),-.10,(r+.075)*math.sin(a))),.038,hot,n=4)
    spike(c+V((0,0,-r-.06)),c+V((0,0,-r-.30-.01*t)),.075,main,4,.6)
PO=['b03028','c23a26','d8402a','d83c78','9a48e0','5a60f0','2f9cf0','28d8e8','38f090','b0f038','ffc030','ffe8b0']
def potion(t):
    """An injector cell: armoured glass with a glowing charge, not a round flask."""
    col=PO[t-1];main=mat(['565b61','8d98a3','c98f2e','2c3138'][min(3,(t-1)//3)],1,.3,wear=.5);dark=mat('1a1e23',1,.42);r=.33;tall=.52+.012*t
    glow=bpy.data.materials.new('fluid');n=glow.node_tree;b=n.nodes['Principled BSDF'];nz=n.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=3.2;nz.inputs['Detail'].default_value=5;nz.inputs['Distortion'].default_value=1.6;rm=n.nodes.new('ShaderNodeMapRange');rm.inputs[1].default_value=.35;rm.inputs[2].default_value=.7;rm.inputs[3].default_value=.05;rm.inputs[4].default_value=.9+.10*t;n.links.new(nz.outputs[0],rm.inputs[0])
    b.inputs['Base Color'].default_value=lin(col);b.inputs['Emission Color'].default_value=lin(col);n.links.new(rm.outputs[0],b.inputs['Emission Strength'])
    glass=bpy.data.materials.new('glass');b=glass.node_tree.nodes['Principled BSDF'];b.inputs['Transmission Weight'].default_value=1;b.inputs['Roughness'].default_value=.04;b.inputs['IOR'].default_value=1.18;b.inputs['Base Color'].default_value=(.92,.97,1,1)
    lathe([(r*.86,-tall),(r*.86,tall*.72)],glow,32,smooth=True);lathe([(r,-tall-.02),(r,tall+.02)],glass,40)
    for z,s in((tall,1),(-tall,-1)):
        T=M.Translation((0,0,z))@(M.Identity(4) if s>0 else M.Rotation(math.pi,4,'X'));lathe([(r+.07,-.10),(r+.10,-.06),(r+.10,.08),(r+.02,.16),(r-.10,.19)],main,8,T,False,.018);lathe([(r+.03,-.17),(r+.05,-.15),(r+.05,-.10),(r+.02,-.09)],dark,8,T,False,.008);lathe([(r-.10,.18),(r-.10,.26),(r-.19,.33),(.02,.33)],dark,8,T,False,.014)
    k=3+(t>=5)+(t>=9)
    for i in range(k):
        a=-math.pi/2+(i+.5)*2*math.pi/k+.25;x,y=math.cos(a)*(r+.055),math.sin(a)*(r+.055);obj([(x+dx*.045,y+dy*.045,z) for z in(-tall,tall) for dx,dy in((-1,-1),(1,-1),(1,1),(-1,1))],[[0,1,2,3],[7,6,5,4]]+[[j,(j+1)%4,(j+1)%4+4,j+4] for j in range(4)],main,.012)
    if t>=4:lathe([(.05,.33),(.05,.52),(.015,.56),(.012,.86)],mat('c3ccd4',1,.2),14,turn(0,p=(0,0,tall)))
    else:lathe([(.13,.33),(.15,.36),(.15,.46),(.11,.50)],main,12,turn(0,p=(0,0,tall)),False,.012)
    if t>=7:[spike((s*(r+.06),0,-tall*.9),(s*(r+.26+.01*t),0,-tall*.35),.08,main,5,.6) or spike((s*(r+.06),0,tall*.9),(s*(r+.26+.01*t),0,tall*.35),.08,main,5,.6) for s in(-1,1)]
    if t>=10:[lathe([(r+.05,-.02),(r+.075,0),(r+.05,.02)],mat(col,0,.3,3),40,turn(0,p=(0,0,z))) for z in(-tall*.35,tall*.35)]
BO=[('6e4a2e','35241a',None),('565b61','2f3338',None),('8d98a3','3b434b',None),('c3ccd4','4c5662',None),('c98f2e','4d3514',None),('38434e','12181e','38c8ff'),('3b3550','14111e','9a6cff'),('33423a','0f1713','3affb0'),('4a3a34','1c1512','ff7a2a'),('8a5a22','241708','ffb02e'),('caa45a','2b1f10','ffe07a'),('1f1719','0a0708','ff2f1c')]
def boots(t):
    a,b,g=BO[t-1];main=mat(a,0 if t==1 else 1,.55 if t==1 else .30,wear=.5);dark=mat(b,1 if t>1 else 0,.5);hot=mat(g,0,.3,3.6) if g else None;sole=mat(DARK,.5,.55)
    # Side view of a clawed greave, toes to the right.
    lathe([(.24,-.62),(.27,-.40),(.33,.05),(.38,.50),(.36,.74)],dark,20,turn(6,p=(-.24,.0,.22)),squash=.8)
    slab([(-.52,-.62),(-.56,-.80),(.62,-.80),(.80,-.70),(.74,-.60),(.20,-.56)],-.27,.27,sole,.03)
    slab([(-.52,-.62),(-.50,-.36),(-.36,-.22),(-.04,-.26),(.30,-.46),(.62,-.60),(.60,-.66)],-.25,.25,main,.05)
    for k in range(3):x=.02+.18*k;z=-.30-.085*k;slab([(x-.13,z+.07),(x+.11,z-.03),(x+.17,z-.17),(x-.09,z-.10)],-.30+.012*k,.30-.012*k,dark if k%2 else main,.024)
    for k,(z,w) in enumerate(((.62,.36),(.28,.32),(-.03,.27))):
        x=-.20+.03*k;slab([(x-w*.75,z+.24),(x+w*.95,z+.30),(x+w*1.12,z+.02),(x+w*.72,z-.16),(x-w*.62,z-.13)],-.38+.03*k,-.10,main if k%2==0 else dark,.03,inset=.13)
    slab([(.08,.94),(.26,1.08+.01*t),(.30,.72),(.22,.44),(.06,.52)],-.22,.12,main,.03)
    for y in(-.16,.0,.16):spike((.70,y,-.68),(1.0+.014*t,y,-.76),.085,dark if t<6 else main,5,.8)
    spike((-.50,0,-.52),(-.80-.012*t,0,-.44+.02*t),.09,dark,5,.7)
    n=0 if t<3 else 2 if t<6 else 3 if t<10 else 4
    for k in range(n):
        q=.34+.03*t-.07*k;z=.66-.25*k;p=[(-.40,z),(-.52-q*.55,z+.26+q*.35),(-.60-q,z+.36+q*.55),(-.50-q*.45,z+.02+q*.12),(-.38,z-.13)];slab(p,-.05-.03*k,.02,main if not hot else dark,.012)
        if hot:pipe([(p[0][0]-.02,-.09-.03*k,p[0][1]-.05),((p[1][0]+p[3][0])/2,-.08-.03*k,(p[1][1]+p[3][1])/2),(p[2][0]+.10,-.06-.03*k,p[2][1]-.08)],.02,hot,8,.006)
    if hot:pipe([(.02,-.375,.82),(.06,-.36,.44),(-.04,-.335,.02)],.018,hot,8);cut((-.10,-.41,.60),.10,gem(g,5),n=6);pipe([(-.44,-.262,-.70),(.40,-.262,-.70)],.018,hot,8)
    elif t>=2:cut((-.10,-.40,.60),.08,gem({2:'77818a',3:'3f6ea0',4:'5aa0ff',5:'ff5a30'}[t],.8),n=6)
RI=[('6f4a30','5cc8d8'),('565b61','5aa0ff'),('8d98a3','38f090'),('c3ccd4','c65cff'),('c98f2e','ff7a2a'),('2a2e35','ff2f22')]
def ring(t):
    """Ring of Sight: the stone is an eye."""
    a,g=RI[t-1];main=mat(a,1,.26,wear=.55);dark=mat('1a1e23',1,.45);hot=mat(g,0,.3,3.6);c=V((0,0,-.36));R=.52
    o=lathe([(R-.09,-.13),(R,-.16),(R+.08,-.10),(R+.10,0),(R+.08,.10),(R,.16),(R-.09,.13),(R-.09,-.13)],main,48,M.Translation(c)@M.Rotation(math.radians(90),4,'X')@M.Rotation(math.radians(24),4,'Y')@M.Identity(4))
    T=M.Translation(V((0,-.10,.34)));w=.56+.02*t;E=lambda k,h:[(k*w*math.cos(u),h*.36*math.sin(u)*(1-.15*abs(math.cos(u)))) for u in [i*math.pi/12 for i in range(24)]]
    slab(E(1.12,1.2),-.05,.14,dark,.03,at=T);slab(E(1,1),-.13,.02,main,.03,at=T,inset=.08);slab(E(.80,.76),-.16,-.04,mat('0b0d10',.5,.3),.01,at=T,inset=.1)
    cut((0,-.27,.34),.225,gem(g,2.4+.5*t),n=10,flat=.62);slab([(-.022,.20),(.022,.20),(.036,.34),(.022,.48),(-.022,.48),(-.036,.34)],-.41,-.36,mat('050608',0,.2),.005)
    for s in(-1,1):
        spike((s*w*.98,-.1,.34),(s*(w+.26+.02*t),-.05,.34),.075,main,4,.7);pipe(bez([(s*.40,-.05,.14),(s*.55,-.06,-.02),(s*.50,-.02,-.22)]),.05,dark,10)
        if t>=3:[spike((s*x,-.1,.34+.30*q),(s*(x+.12),-.05,.34+q*(.52+.02*t)),.055,main,4,.7) for x in(.22,.44) for q in(1,-.55) if q>0 or t>=5]
    if t>=4:spike((0,-.1,.62),(0,-.05,.94+.02*t),.07,main,4,.7);[cut((s*.36,-.22,.34),.045,hot,n=6) for s in(-1,1)]
KINDS={'blade':(17,lambda t:blade(t,list(TIER)[t-1])),'armor':(14,armor),'gloves':(8,gloves),'amulet':(11,amulet),'potion':(12,potion),'boots':(12,boots),'ring':(6,ring)}
LIGHT={'blade':lambda t:list(TIER.values())[t-1][2],'armor':lambda t:AR[t-1][3],'gloves':lambda t:GL[t-1][2] if t>=6 else None,'amulet':lambda t:AM[t-1][1],'potion':lambda t:PO[t-1],'boots':lambda t:BO[t-1][2],'ring':lambda t:RI[t-1][1]}
VIEW={'blade':(turn(41)@M.Rotation(math.radians(-14),4,'Z'),(0,0,.02),2.36),'armor':(M.Rotation(math.radians(-15),4,'Z'),(0,0,0),2.62),'gloves':(turn(14)@M.Rotation(math.radians(-16),4,'Z'),(.02,0,-.12),2.95),'amulet':(M.Rotation(math.radians(-12),4,'Z'),(0,0,.02),2.45),
 'potion':(turn(24),(0,0,-.04),2.45),'boots':(M.Rotation(math.radians(-22),4,'Z'),(.02,0,-.06),2.75),'ring':(M.Rotation(math.radians(-14),4,'Z'),(0,0,-.03),2.0)}
def light(kind,p,power,col,size,to=(0,0,0)):
    l=bpy.data.lights.new('l','AREA');l.energy=power;l.color=lin(col)[:3];l.size=size;o=bpy.data.objects.new('l',l);o.location=p;o.rotation_euler=(V(to)-V(p)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o);return o
def setup():
    sc.render.engine='CYCLES';sc.cycles.samples=40;sc.cycles.use_denoising=True;sc.render.resolution_x=sc.render.resolution_y=256;sc.render.film_transparent=False;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.55
    try:
        p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices();[setattr(d,'use',d.type!='CPU') for d in p.devices];sc.cycles.device='GPU'
    except Exception as e:print('cpu',e)
    w=bpy.data.worlds.new('w');sc.world=w;n=w.node_tree;bg=n.nodes['Background'];tc=n.nodes.new('ShaderNodeTexCoord');gr=n.nodes.new('ShaderNodeTexGradient');mp=n.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,math.radians(90),0);cr=n.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=(.012,.018,.026,1);cr.color_ramp.elements[1].color=(.20,.27,.34,1)
    n.links.new(tc.outputs['Generated'],mp.inputs[0]);n.links.new(mp.outputs[0],gr.inputs[0]);n.links.new(gr.outputs[0],cr.inputs[0]);n.links.new(cr.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.8
    c=bpy.data.cameras.new('c');c.type='ORTHO';o=bpy.data.objects.new('c',c);o.location=(0,-8,0);o.rotation_euler=(math.pi/2,0,0);sc.collection.objects.link(o);sc.camera=o
    # glow in the picture itself
    try:
        t=bpy.data.node_groups.new('comp','CompositorNodeTree');sc.compositing_node_group=t;t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');rl=t.nodes.new('CompositorNodeRLayers');gl=t.nodes.new('CompositorNodeGlare');go=t.nodes.new('NodeGroupOutput')
        for k,v in(('Type','Bloom'),('Threshold',1.1),('Strength',.55),('Size',.45)):
            if k in gl.inputs:gl.inputs[k].default_value=v
        t.links.new(rl.outputs['Image'],gl.inputs['Image']);t.links.new(gl.outputs['Image'],go.inputs[0])
    except Exception as e:print('no glare',e)
def back(col):
    """The tile behind: dark steel, a breath of the item's colour in the middle."""
    m=bpy.data.materials.new('back');n=m.node_tree;[n.nodes.remove(x) for x in list(n.nodes)];o=n.nodes.new('ShaderNodeOutputMaterial');e=n.nodes.new('ShaderNodeEmission');tc=n.nodes.new('ShaderNodeTexCoord');mp=n.nodes.new('ShaderNodeMapping');mp.inputs['Location'].default_value=(-.5,-.5,0);g=n.nodes.new('ShaderNodeTexGradient');g.gradient_type='SPHERICAL';mp.inputs['Scale'].default_value=(1.5,1.5,1.5);mp.vector_type='POINT';mp.inputs['Location'].default_value=(-.75,-.78,0)
    cr=n.nodes.new('ShaderNodeValToRGB');c=lin(col);cr.color_ramp.elements[0].color=(.0035,.0045,.006,1);cr.color_ramp.elements[1].color=(.012+c[0]*.075,.014+c[1]*.075,.018+c[2]*.075,1)
    n.links.new(tc.outputs['UV'],mp.inputs[0]);n.links.new(mp.outputs[0],g.inputs[0]);n.links.new(g.outputs[0],cr.inputs[0]);n.links.new(cr.outputs[0],e.inputs[0]);n.links.new(e.outputs[0],o.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=6,location=(0,3,0),rotation=(math.pi/2,0,0));p=bpy.context.object;p.data.materials.append(m);p.visible_glossy=p.visible_diffuse=p.visible_shadow=p.visible_transmission=False;return p
def render(name,make,view,col,warm=False):
    keep=set(bpy.data.objects);make();T,off,size=view;new=[o for o in bpy.data.objects if o not in keep];R=M.Translation(off)@T
    bpy.context.view_layer.update()
    for o in new:o.matrix_world=R@o.matrix_world
    sc.camera.data.ortho_scale=size;b=back(col or ('7a3a20' if warm else '35505c'));k=size/2.4;b.scale=(size/6,)*3
    light('k',(-2.6,-3.6,3.4),470,'fff0dc',1.4);light('r',(3.0,1.6,1.6),420,col or '9fc4e0',.9);light('l',(-3.0,1.8,-.8),260,'ff8a50' if warm else '6fb0d8',1.0);light('f',(1.6,-4,-2.2),120,'a8c4dc',3)
    sc.render.filepath=os.path.join(OUT,name+'.png');bpy.ops.render.render(write_still=True)
    for o in [o for o in bpy.data.objects if o not in keep]:bpy.data.objects.remove(o)
# ------------------------------------------------------------------ powers of the Zealot
EM='ff6a24'
def helm(main,dark,eye,crest=1):
    """His face: a narrow mask, a heavy brow, burning slits and the crown of blades."""
    slab([(-.44,.42),(-.52,.10),(-.40,-.38),(-.16,-.80),(.16,-.80),(.40,-.38),(.52,.10),(.44,.42),(.18,.58),(-.18,.58)],-.12,.34,dark,.05)
    for s in(-1,1):
        slab([(s*.03,.10),(s*.40,.30),(s*.50,.52),(s*.22,.68),(s*.03,.56)],-.44,-.08,main,.03,inset=.16)
        slab([(s*.10,-.12),(s*.46,.08),(s*.50,-.14),(s*.34,-.52),(s*.13,-.76)],-.38,-.06,main,.03,inset=.16)
        slab([(s*.09,-.04),(s*.42,.17),(s*.44,.10),(s*.14,-.10)],-.30,-.20,eye,.004)
        slab([(s*.48,.34),(s*.66,.22),(s*.62,-.24),(s*.46,-.42)],-.22,.20,dark,.03,inset=.1)
        for k in range(3):
            if crest:spike((s*(.16+.18*k),.02,.50-.10*k),(s*(.24+.36*k),.10,1.10-.17*k),.095,main if k%2==0 else dark,5,.6)
    slab([(-.055,.60),(.055,.60),(.075,.02),(.03,-.60),(-.03,-.60),(-.075,.02)],-.47,-.15,main,.02,inset=.2)
    if crest:spike((0,0,.52),(0,.05,1.22),.10,main,5,.6)
def wheel(c,r,y,hot,dim,base,sweep):
    """A scan lying on the ground: rim, inner rings, a lit wedge and what it found."""
    T=M.Translation(c)@M.Rotation(math.radians(y),4,'X');P=lambda q,a:T@V((q*math.cos(a),q*math.sin(a),0))
    for q,m,w in((1,hot,.026),(.68,dim,.013),(.36,dim,.013)):pipe([P(r*q,i*math.pi/36) for i in range(72)],w,m,8,closed=True)
    pipe([P(r*1.09,i*math.pi/36) for i in range(72)],.035,base,8,closed=True)
    for i in range(24):a=i*math.pi/12;pipe([P(r*1.0,a),P(r*(.90 if i%6 else .82),a)],.010,dim,6)
    n=20;v=[T@V((0,0,.004))]+[P(r*.97,sweep+i*.95/n)+V((0,0,.004)) for i in range(n+1)];obj(v,[[0,i+1,i+2] for i in range(n)],glowing('ff8a30',.75),0)
    pipe([T@V((0,0,0)),P(r*.98,sweep+.95)],.018,hot,8)
def glowing(col,p):
    m=bpy.data.materials.new('sheet');n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Emission Color'].default_value=lin(col);b.inputs['Emission Strength'].default_value=p;b.inputs['Alpha'].default_value=.55;return m
def power(n):
    main=mat('7a2a20',1,.30,wear=.6);dark=mat('1a1c20',1,.42);steel=mat('8d98a3',1,.26,wear=.6);hot=mat(EM,0,.3,4.5);dim=mat(EM,0,.3,1.4);gold=mat('c98f2e',1,.28)
    if n=='scan':
        wheel((0,0,-.10),.98,62,hot,dim,dark,.35);spike((0,0,-.10),(0,0,.62),.05,steel,8);cut((0,-.02,.66),.13,gem('ffb040',4),n=6);cut((.42,-.45,.10),.07,mat('fff0d0',0,.3,6),n=4)
    if n=='scan2':
        wheel((-.38,-.4,-.42),.62,62,hot,dim,dark,.4);wheel((.30,.4,.30),.78,62,hot,dim,dark,2.2);cut((.05,-.1,.42),.07,mat('fff0d0',0,.3,6),n=4);cut((-.24,-.8,-.36),.06,mat('fff0d0',0,.3,6),n=4)
    if n=='recall':
        lathe([(.62,-.08),(.74,-.12),(.84,-.06),(.84,.08),(.74,.14),(.62,.10),(.62,-.08)],dark,8,turn(90,'X',(0,0,.08))@M.Rotation(math.pi/8,4,'Z'),False,.02)
        for i in range(8):a=i*math.pi/4;d=V((math.cos(a),0,math.sin(a)));slab([(-.09,.0),(.09,.0),(.06,.20),(-.06,.20)],-.20,.14,main,.02,at=M.Translation(V((0,0,.08))+d*.72)@M.Rotation(math.pi/2-a,4,'Y'),inset=.12)
        m=bpy.data.materials.new('veil');t=m.node_tree;b=t.nodes['Principled BSDF'];w=t.nodes.new('ShaderNodeTexWave');w.wave_type='RINGS';w.rings_direction='Y';w.inputs['Scale'].default_value=1.5;w.inputs['Distortion'].default_value=7;w.inputs['Detail'].default_value=3;rr=t.nodes.new('ShaderNodeValToRGB');rr.color_ramp.elements[0].color=(.03,.004,.0,1);rr.color_ramp.elements[1].color=(.55,.075,.006,1);tc=t.nodes.new('ShaderNodeTexCoord');t.links.new(tc.outputs['Object'],w.inputs[0]);t.links.new(w.outputs[1],rr.inputs[0]);t.links.new(rr.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.1;b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Roughness'].default_value=.8;b.inputs['Specular IOR Level'].default_value=0
        lathe([(.64,-.01),(.64,.01)],m,40,turn(90,'X',(0,.06,.08)));slab([(-.24,.30),(.24,.30),(0,-.02)],-.20,-.10,steel,.02);slab([(-.24,.02),(.24,.02),(0,-.30)],-.20,-.10,steel,.02)
        slab([(-.80,-.74),(-.62,-.62),(.62,-.62),(.80,-.74),(.70,-.90),(-.70,-.90)],-.38,.26,dark,.03,inset=.06)
    if n in('stealth','shadow','hunter'):
        if n=='shadow':
            for s in(-1,1):
                L=[(z,-.085*(1 if z<.9 else max(.02,(1.45-z)/.55))) for z in [-.1+.155*i for i in range(11)]];T=M.Translation((-s*.46,.40,-.62))@M.Rotation(math.radians(s*56),4,'Y');ridge(L,[(z,-x) for z,x in L],steel,.05,at=T);pipe([T@V((0,-.055,0)),T@V((0,-.055,1.1))],.014,hot,8);pipe([T@V((0,0,-.1)),T@V((0,0,-.42))],.06,dark,10)
        if n=='stealth':
            m=bpy.data.materials.new('veil');b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.02,.03,.05,1);b.inputs['Metallic'].default_value=.6;b.inputs['Roughness'].default_value=.2;lw=m.node_tree.nodes.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.35;b.inputs['Emission Color'].default_value=lin('8a50ff');mr=m.node_tree.nodes.new('ShaderNodeMapRange');mr.inputs[3].default_value=.02;mr.inputs[4].default_value=1.6;m.node_tree.links.new(lw.outputs[1],mr.inputs[0]);m.node_tree.links.new(mr.outputs[0],b.inputs['Emission Strength']);helm(m,m,mat('b070ff',0,.3,6))
        else:helm(mat('26181c',1,.35,wear=.5) if n=='shadow' else main,dark,mat('ff2a14',0,.3,6) if n=='shadow' else hot)
    if n=='shop':
        slab([(-.80,-.20),(-.70,.06),(.70,.06),(.80,-.20),(.74,-.78),(-.74,-.78)],-.42,.40,main,.05,inset=.05);slab([(-.86,.04),(-.70,.24),(.70,.24),(.86,.04),(.80,-.08),(-.80,-.08)],-.48,.44,dark,.04,inset=.05)
        for s in(-1,1):slab([(s*.44,-.80),(s*.62,-.80),(s*.62,.0),(s*.44,.0)],-.47,.42,dark,.02)
        slab([(-.17,-.10),(.17,-.10),(.20,-.32),(0,-.50),(-.20,-.32)],-.54,-.36,gold,.02,inset=.12);cut((0,-.58,-.27),.10,gem('ffb040',5),n=6)
        for x,a,m2 in((-.40,-20,steel),(.02,3,steel),(.42,22,gold)):
            L=[(z,-.10*(1 if z<.62 else max(.02,(1.05-z)/.43))) for z in [.105*i for i in range(11)]];ridge(L,[(z,-q) for z,q in L],m2,.05,at=M.Translation((x,.05,.10))@M.Rotation(math.radians(a),4,'Y'))
POWERS={'scan':(M.Identity(4),(0,0,0),2.35),'scan2':(M.Identity(4),(0,0,0),2.35),'recall':(M.Rotation(math.radians(-14),4,'Z'),(0,0,.0),2.2),'stealth':(M.Rotation(math.radians(-16),4,'Z'),(0,0,-.16),2.35),'shadow':(M.Rotation(math.radians(-12),4,'Z'),(0,0,-.10),2.45),'hunter':(M.Rotation(math.radians(-16),4,'Z'),(0,0,-.16),2.35),'shop':(M.Rotation(math.radians(-16),4,'Z')@M.Rotation(math.radians(8),4,'X'),(0,0,-.16),2.3)}
if __name__=='__main__':
    setup();todo=[]
    for k,(n,f) in KINDS.items():
        for t in range(1,n+1):
            if NAMES==['all'] or k in NAMES or f'{k}{t}' in NAMES:todo.append((k,t))
    for k,t in todo:render(f'{k}{t}',lambda:KINDS[k][1](t),VIEW[k],LIGHT[k](t),k=='blade')
    for n,v in POWERS.items():
        if NAMES==['all'] or 'power' in NAMES or n in NAMES:render(n,lambda:power(n),v,{'stealth':'8a50ff'}.get(n),True)
    print('RENDERED',len(todo))
