"""The powers.  bl.sh abilities.py <out dir> [names...|all]"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from stage import *
import stage
W='eaffff'
def steel():return mat('8d98a3',1,.26,wear=.6)
def dark():return mat('1a1e24',1,.38,wear=.6)
def gun():return mat('3c4650',1,.32,wear=.6)
def gold():return mat('d08a22',1,.26,wear=.5)
S={}
def scene(col,**k):
    def f(fn):S[fn.__name__]=(fn,col,k);return fn
    return f
@scene(VIOLET,rays=.5)
def prison():
    aim(2.3,8)
    with put(at(0,.05,-.13,.80,rz=-14)):helm(mat('7a2a20',1,.30,wear=.6),dark(),lum('ff2a14',9),crest=1)
    for i in range(6):
        a=i*2*pi/6+.03;q=V((math.cos(a),math.sin(a),0));P=[q*(.96*math.sin(t)**.8)+V((0,0,.96*math.cos(t))) for t in [R(15+150*j/24) for j in range(25)]];front=q.y<.1;pipe(P,.046 if front else .034,lum('7a30ff',4.6 if front else 1.0),10)
        if front:pipe([V((p.x*1.0,p.y+.05,p.z)) for p in P],.066,dark(),10)
    for s in(1,-1):lathe([(.0,.0),(.36,.0),(.44,.05),(.40,.17),(.20,.24),(.0,.24)],gun(),8,at(0,0,s*.84,rx=0 if s>0 else 180),False,.018);ring(.40,.03,.03,lum('9a52ff',6),at(0,0,s*.87,rx=90))
    cut((0,-.30,1.0),.08,lum('b070ff',6),n=6)
@scene(GOLD)
def chrono():
    aim(2.45)
    with put(at(.04,0,-.02,rx=14,rz=24)):
        ring(.80,.20,.24,gold(),n=72,bev=.04);ring(.66,.07,.30,dark(),n=72);lathe([(.0,-.02),(.66,-.02),(.66,.02),(0,.02)],mat('0d1116',.8,.35),64,turn(90,'X'))
        for i in range(12):
            a=i*pi/6;big=i%3==0;slab([(-.035,-.09 if big else -.05),(.035,-.09 if big else -.05),(.025,.07),(-.025,.07)],-.12,-.03,lum('ffc040',6) if big else steel(),.006,at=M.Rotation(-a,4,'Y')@at(0,0,.54))
        for i in range(12):a=i*pi/6+pi/12;slab([(-.10,-.05),(.10,-.05),(.06,.10),(-.06,.10)],-.10,.10,gold(),.02,at=M.Rotation(a,4,'Y')@at(0,0,.94))
        slab([(-.055,-.12),(.055,-.12),(.03,.50),(0,.58),(-.03,.50)],-.24,-.14,lum('ffd070',9),.006,at=rot(y=8));slab([(-.06,-.10),(.06,-.10),(.035,.32),(0,.40),(-.035,.32)],-.22,-.12,lum('ffd070',9),.006,at=rot(y=112));cut((0,-.24,0),.12,gold(),n=8)
    for q,a,l,r in((1.10,205,150,.055),(1.02,20,120,.045)):taper([(q*math.cos(R(a-l*i/24)),-.34,q*math.sin(R(a-l*i/24))) for i in range(25)],r,lum('ffa818',7),.5)
@scene('18c8d8',deep='0a6a80',glow=.7)
def cloak():
    aim(1.56,17,-24,(0,0,0));m=veil('30dcff',2.3,.04,2.1).copy();t=next(q for q in m.node_tree.nodes if q.type=='BSDF_TRANSPARENT');x=t.outputs[0].links[0].to_socket;e=m.node_tree.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=lin('0a5468');e.inputs[1].default_value=.55;m.node_tree.links.new(e.outputs[0],x);show('Runner',at(),m,'Idle',height=1.06)
    for z,k in((-.36,.9),(-.06,1.1),(.26,.8)):streak((-.72*k,-.6,z),(.72*k,-.6,z+.10),.009,lum('a0f4ff',3))          # light slides round it
    sparks(16,lum('80f0ff',4),(.6,.2,.5),(.005,.012),3,(0,-.4,.05),.35)
@scene(CYAN,rays=.6,focus=(.35,.35))
def speed():
    aim(2.5)
    with put(at(.26,0,.26,1.0,ry=45)):          # nozzle up, exhaust down its own -z
        with put(rot(z=30,x=-16)):
            lathe([(.24,.86),(.34,.80),(.34,.62),(.26,.55),(.26,.42),(.34,.30),(.44,.02),(.50,-.14),(.46,-.16),(.38,.02),(.20,.26)],gun(),14,None,False,.012);ringz=lambda z,r,m,w=.05:lathe([(r-.02,-w),(r+.04,-w*.6),(r+.04,w*.6),(r-.02,w)],m,40,at(z=z));ringz(.71,.36,gold());ringz(.36,.32,steel(),.035);ringz(-.10,.49,lum('3adcff',7),.025)
            for i in range(8):a=i*pi/4;slab([(-.035,-.10),(.035,-.10),(.035,.34),(-.035,.42)],-.07,.02,steel() if i%2 else dark(),.01,at=M.Rotation(a,4,'Z')@at(0,-.40,.14,rx=-12))
            for k,(r,l,c,p) in enumerate(((.36,1.75,'0a8cff',2.2),(.25,1.45,'22d0ff',5),(.13,1.10,'d8ffff',14))):lathe([(r*.55,.02),(r,-.10),(r*.92,-.32),(r*.62,-.62*l/1.5),(r*.30,-.95*l/1.5),(.006,-l)],lum(c,p) if k==2 else veil(c,p,.45,1.1),32)
    for i,(x,z,l) in enumerate(((-.62,-.1,.62),(-.05,-.74,.55),(-.95,-.34,.34),(-.35,-1.0,.34),(-.86,.22,.40),(.28,-.98,.36))):streak((x,-.2,z),(x-l*.7,-.2,z-l*.7),.020,lum('2ad4ff',5))
@scene(CYAN)
def teleport():
    aim(2.4,14)
    for z,r,p in((-.86,.86,5),(1.0,.78,4)):ring(r,.055,.055,lum('20c4ff',p),at(z=z,rx=90));ring(r*.80,.03,.03,lum('1090ff',p*.6),at(z=z,rx=90))
    lathe([(.90,-.10),(1.06,-.10),(1.10,-.02),(.98,.03),(.90,.0)],gun(),16,at(z=-.90),False,.012);[slab([(-.12,-.05),(.12,-.05),(.08,.14),(-.08,.14)],-.16,.02,steel(),.02,at=M.Rotation(i*pi/4+pi/8,4,'Z')@at(0,-1.0,-.90)) for i in range(8)]
    lathe([(.78,-.84),(.74,1.0)],veil('0a9cff',1.6,.03,2.6),48)
    rd=random.Random(4)
    for i in range(14):
        a=i*2*pi/14+rd.uniform(-.1,.1);q=.72;z=rd.uniform(-.8,-.2)
        if abs(math.cos(a))>.45 or math.sin(a)>0:streak((q*math.cos(a),q*math.sin(a),z),(q*math.cos(a),q*math.sin(a),z+rd.uniform(.7,1.5)),.018,lum('30d0ff',4))
    lamp((0,-1.2,-1.4),60,'40d0ff',.6);lamp((-1,-3,2),160,'e8f6ff',1);show('Runner',at(0,-.1,.02,rz=-24,rx=0),None,'Idle',height=1.24)
def dash(col,ghosts):
    for i,(x,z,s,p) in enumerate(ghosts):show('Runner',at(x,.5+.2*i,z,1,rz=38,rx=4),veil(col,p,.10,1.2),'Move',height=s)
@scene(CYAN,focus=(.25,.2))
def blink():
    aim(2.15,10);[show('Runner',at(x,.5+.2*i,z,1,rz=38,rx=4),veil('10a4ff',p,.06,1.4),'Move',height=h) for i,(x,z,h,p) in enumerate(((-.16,-.16,1.12,1.5),(-.56,-.48,.88,.9)))];show('Runner',at(.26,-.2,.18,rz=38),None,'Move',height=1.34)
    c=V((-.62,-.1,-.52));[streak(c,c+V((math.cos(a),0,math.sin(a)))*l,.040,lum('30d0ff',5)) for a,l in [(i*pi/4+.4,.34 if i%2 else .52) for i in range(8)]];cut(c+V((0,-.1,0)),.11,lum('d8fbff',9),n=8)          # the flash it left
    for i,(x,z,l,r) in enumerate(((-.22,.52,.9,.034),(-.02,-.50,1.05,.040),(-.42,.06,.7,.030),(.42,-.62,.8,.028),(-.42,.66,.5,.020))):streak((x,-.35,z),(x-l*.82,-.35,z-l*.62),r,lum('20c8ff',5))
@scene('3a7cff',rays=1.2,rim=CYAN)
def blink2():
    aim(2.4,6);rd=random.Random(5);H=[(0,1.12)]+[(.44*(1-abs(z)/1.12)**.8*(1+rd.uniform(-.22,.22)),z) for z in(.72,.42,.12,-.2,-.5,-.8)]+[(0,-1.14)]+[(-.44*(1-abs(z)/1.12)**.8*(1+rd.uniform(-.22,.22)),z) for z in(-.8,-.5,-.2,.12,.42,.72)]
    with put(at(-.18,.45,0,ry=16)):slab([(x*1.32,z*1.03) for x,z in H],.06,.08,lum('1c50ff',2.4),0);slab([(x*.62,z*.92) for x,z in H],.0,.02,lum('48c8ff',5),0)
    for i in range(14):
        a=i*2*pi/14+rd.uniform(-.15,.15);r0=.62+rd.uniform(0,.12);l=rd.uniform(.3,.6);streak((r0*math.cos(a)-.18,-.2,r0*math.sin(a)*1.1),((r0+l)*math.cos(a)-.18,-.4,(r0+l)*math.sin(a)*1.1),.026,lum('38c4ff',7))
    show('Runner',at(.10,-.4,-.10,rz=32,rx=-6),None,'Move',height=1.42)
@scene(ICE)
def forcefield():
    aim(2.4,14,0,(0,0,.36));bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.98);o=bpy.context.object;import bmesh;bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,-.02),plane_no=(0,0,1),clear_inner=True);bm.to_mesh(o.data)
    ed=[(V(e.verts[0].co),V(e.verts[1].co)) for e in bm.edges];bm.free();o.data.materials.append(veil('3a90ff',1.3,.13,1.2))
    for a,b in ed:
        f=(a+b).y<.1;pipe([a,b],.020 if f else .010,lum('6cb8ff',3.4 if f else .8),6);cut(a,.045,lum('d8f0ff',6 if f else 1.5),n=6)
    lathe([(.94,-.16),(1.12,-.16),(1.16,-.06),(1.04,.02),(.94,.0)],gun(),24,at(z=-.02),False,.012);ring(1.03,.05,.05,lum('5ab4ff',7),at(z=.02,rx=90))
    with put(at(0,0,.36,.42,rz=-10)):cut((0,0,0),.5,lum('a8dcff',3),h=.7,n=6)
@scene(ICE,rays=.7)
def psishield():
    aim(2.4);O=[(0,1.02),(.36,.86),(.80,.74),(.76,.10),(.56,-.42),(0,-1.02),(-.56,-.42),(-.76,.10),(-.80,.74),(-.36,.86)];sc_=lambda k:[(x*k,z*k) for x,z in O]
    with put(rot(z=-16,x=4)):
        slab(sc_(1.0),-.10,.14,gun(),.05);slab(sc_(.86),-.16,-.02,lum('3a9cff',5),.0);slab(sc_(.80),-.22,-.04,facet('2a78e8',.8),.05,inset=.10)
        for s in(-1,1):slab([(s*.02,.72),(s*.58,.54),(s*.52,.12),(s*.02,.26)],-.34,-.12,facet('7cc4ff',1.0),.03,inset=.12);slab([(s*.02,.16),(s*.52,.02),(s*.40,-.34),(s*.02,-.72)],-.34,-.12,facet('58a8ff',.9),.03,inset=.12)
        cut((0,-.42,.18),.17,lum('e8f8ff',10),h=.24,n=6)
        for x,z in((.78,.74),(-.78,.74),(0,-1.0)):cut((x,-.14,z),.09,steel(),n=6)
    bolt((-1.05,-.5,.62),(-.50,-.5,-.86),.022,lum('b8e4ff',9),3);bolt((1.02,-.5,.70),(.60,-.5,-.80),.022,lum('b8e4ff',9),8)
@scene(RED,rays=1.4)
def sacrifice():
    aim(2.35);import bmesh;o=facet('ff2414',.8);hot=lum('ffb040',9)
    for s in(-1,1):          # one great core, torn in two
        n=6;r=.60;v=[V((q*math.cos(i*pi/3+.25),q*math.sin(i*pi/3+.25),z)) for q,z in((r*.80,-.42),(r,.30)) for i in range(n)]+[V((0,0,1.04)),V((0,0,-1.10))];f=[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]+[[i+n,(i+1)%n+n,2*n] for i in range(n)]+[[(i+1)%n,i,2*n+1] for i in range(n)]
        bm=bmesh.new();bv=[bm.verts.new(p) for p in v];[bm.faces.new([bv[i] for i in q]) for q in f];nr=V((1,.0,.42)).normalized();c=V((0,0,0));g=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=c,plane_no=nr*-s,clear_outer=True);e=[x for x in g['geom_cut'] if isinstance(x,bmesh.types.BMEdge)];cap=bmesh.ops.contextual_create(bm,geom=e)['faces']
        me=bpy.data.meshes.new('h');bm.to_mesh(me) if 0 else None
        for q in bm.faces:q.material_index=0
        for q in cap:q.material_index=1
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();x=bpy.data.objects.new('h',me);me.materials.append(o);me.materials.append(hot);sc.collection.objects.link(x);x.matrix_world=at(s*.20,0,-s*.05,ry=s*7,rz=-s*8)
    N=V((-.42,0,1)).normalized()
    slab([(-.075+.40*.0,.0)]+[(-.42*z+dx,z) for z,dx in((.95,.0),(.5,.09),(.1,.06),(-.3,.10),(-1.0,.0),(-.35,-.08),(.1,-.09),(.5,-.05))][::1],.02,.04,lum('ffd060',12),0) if 0 else taper([(-.42*z+.05*math.sin(z*9),0,z) for z in [1.05-.105*i for i in range(11)]],.10,lum('ffc850',10),.4)
    bolt((-.46,-.62,1.02),(.42,-.62,-1.0),.022,lum('ffe0a0',12),6,.12);rd=random.Random(3)
    for i in range(12):a=i*2*pi/12+.2;d=V((math.cos(a),0,math.sin(a)));p=d*rd.uniform(.86,1.04);cut(p+V((0,-.3,0)),rd.uniform(.04,.09),o,h=rd.uniform(.08,.15),n=4,turn=rd.random()*3)
# ------------------------------------------------------------------ the Zealot
def crim():return mat('a42a1c',1,.28,wear=.6)
def black():return mat('16181c',1,.36,wear=.7)
@scene(EMBER,deep='c8300a',glow=.7)
def scan():
    aim(2.16,46,0,(0,0,.10))
    ring(.96,.12,.10,gun(),at(rx=90),bev=.03);ring(.93,.030,.14,lum('ff5a18',8),at(rx=90));ring(.60,.026,.05,lum('ff4a14',5),at(rx=90));ring(.30,.026,.05,lum('ff4a14',5),at(rx=90))
    for i in range(4):slab([(-.07,-.02),(.07,-.02),(.05,.20),(-.05,.20)],-.10,.06,steel(),.02,at=M.Rotation(i*pi/2+pi/4,4,'Z')@at(0,-.98,.0,rx=62))
    n=24;a0=.45;v=[(0,0,.03)]+[(.90*math.cos(a0+1.15*i/n),.90*math.sin(a0+1.15*i/n),.03) for i in range(n+1)];obj(v,[[0,i+1,i+2] for i in range(n)],lum('ff5a10',1.8),0);pipe([(0,0,.05),(.92*math.cos(a0),.92*math.sin(a0),.05)],.026,lum('ffc060',12),8)
    lathe([(.20,.0),(.16,.10),(.07,.18),(.05,.44),(.10,.50),(.0,.54)],dark(),8,None,False,.01);lathe([(.0,-.18),(.12,0),(0,.18)],lum('ffb040',11),6,at(z=.66),False)
    for a,q in((1.0,.66),(1.35,.40)):cut((q*math.cos(a),q*math.sin(a),.12),.07,lum('fff0c8',12),n=6)
@scene(EMBER,deep='c8300a',glow=.7)
def scan2():
    aim(2.4);E=lambda w,h:[(w*math.cos(u),h*math.sin(u)*(1-.30*math.cos(u)**2)) for u in [i*pi/18 for i in range(36)]]
    for q,p in((.80,7),(1.02,4.5)):
        for a in(48,228):ring(q,.05,.05,lum('ff4a14',p),at(y=.1),a0=a,a1=a+84,bev=0)
    slab(E(.98,.58),-.06,.16,black(),.03);slab(E(.88,.50),-.16,.0,crim(),.03,inset=.05);slab(E(.74,.39),-.20,-.08,mat('0a0706',.4,.3),.0)
    lathe([(.0,.0),(.36,.0),(.33,.06),(.20,.12),(0,.13)],lum('ff6a18',4.5),40,at(0,-.20,0,rx=90));ring(.34,.035,.06,lum('ffd070',9),at(y=-.24));slab([(0,.30),(.055,0),(0,-.30),(-.055,0)],-.40,-.34,mat('050304',0,.3),0);cut((-.13,-.38,.13),.05,lum('fff4e0',14),n=6)
    for s in(-1,1):spike((s*.90,-.02,0),(s*1.16,0,0),.09,steel(),4,.7)
@scene(EMBER,deep='c8300a',glow=.7,rays=.7)
def recall():
    aim(2.2,6);n=8
    with put(rot(z=-14)):
        for i in range(n):a=i*2*pi/n+pi/n;slab([(-.36,-.0),(.36,-.0),(.30,.20),(-.30,.20)],-.24,.16,black() if i%2 else gun(),.03,at=M.Rotation(a,4,'Y')@at(0,0,.80),inset=.08)
        for i in range(n):a=i*2*pi/n;slab([(-.09,.0),(.09,.0),(.05,.28),(-.05,.28)],-.32,.18,crim(),.025,at=M.Rotation(a,4,'Y')@at(0,0,.80),inset=.12)
        ring(.80,.045,.30,lum('ff5a18',8))
        for k in range(5):
            t0=k*2*pi/5;P=[((.78*(1-i/30)**.75)*math.cos(t0+2.6*i/30),.10,(.78*(1-i/30)**.75)*math.sin(t0+2.6*i/30)) for i in range(29)][::-1];taper(P,.085,lum('ff3a08',2.2),.35)
        lathe([(0,.0),(.26,.0),(.12,.03),(0,.04)],lum('ffe0a0',14),24,at(0,.02,0,rx=90))
@scene('d02a50',rim=RED,deep='7a1438')
def stealth():
    aim(2.2,3);b=crim();a=(1,0,-.35);f=lambda m,p=2.4:dissolve(m,'ff2a4a',a,.02,p,.05,4)
    with put(at(0,0,-.16,.98,rz=-14)):helm(f(b),f(black()),lum('ffa030',11))
    sparks(34,lum('ff3a50',6),(.42,.3,.8),(.010,.030),5,(.72,-.2,-.05))
@scene(EMBER,rim=RED,deep='5a0c08')
def shadow():
    aim(2.2,0,0,(0,0,.02));lamp((-1.5,-4,1),260,'ffe8dc',1.2)
    for s in(-1,1):
        with put(at(0,.35,-.10,1.06,ry=s*50)):
            L=[(z,-.15*(1 if z<.95 else max(.02,(1.42-z)/.47))) for z in [-.42+.184*i for i in range(11)]];ridge(L,[(z,-x) for z,x in L],mat('b8c4cc',1,.20,wear=.5),.05);pipe([(0,-.06,-.3),(0,-.06,1.2)],.020,lum('ff3a14',9),8);slab([(-.26,-.40),(.26,-.40),(.18,-.54),(-.18,-.54)],-.10,.10,black(),.02);pipe([(0,0,-.5),(0,0,-.95)],.06,dark(),10)
    with put(at(0,-.12,-.14,.90)):helm(mat('3a3c44',1,.30,wear=.8),black(),lum('ff2210',16))
@scene(EMBER,deep='c8300a',glow=.7)
def shop():
    aim(2.45,14,-20,(0,0,.02))
    with put(at(z=-.18)):        # an anvil, a blade fresh from the fire on it
        slab([(-.98,.36),(-.52,.10),(-.30,.02),(-.22,-.18),(-.30,-.40),(-.62,-.56),(-.62,-.72),(.62,-.72),(.62,-.56),(.30,-.40),(.22,-.18),(.34,.02),(.74,.08),(.74,.40),(-.98,.44)],-.34,.34,gun(),.05);slab([(-.60,.40),(.76,.38),(.76,.46),(-.60,.48)],-.36,.36,steel(),.02);slab([(-.68,-.70),(.68,-.70),(.74,-.84),(-.74,-.84)],-.44,.44,black(),.03)
    with put(at(-.62,-.02,.42,1.02,ry=66)):
        L=[(z,-.15*(1 if z<1.0 else max(.02,(1.46-z)/.46))) for z in [.16*i for i in range(10)]];ridge(L,[(z,-x) for z,x in L],lum('ff6a18',5),.07);ridge([(z,x*.45) for z,x in L],[(z,-x*.45) for z,x in L],lum('ffd880',13),.085);slab([(-.26,.02),(.26,.02),(.20,-.12),(-.20,-.12)],-.10,.10,gold(),.02);pipe([(0,0,-.1),(0,0,-.42)],.06,dark(),12)
    sparks(24,lum('ffb040',10),(.6,.3,.42),(.010,.026),9,(.30,-.4,.72))
def skull(m,eye):
    import bmesh
    def ball(p,s):bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=p);o=bpy.context.object;o.scale=s;return o
    A=[ball((0,.06,.24),(.66,.66,.60)),ball((0,-.22,-.02),(.50,.36,.40)),ball((-.36,-.24,-.10),(.20,.26,.16)),ball((.36,-.24,-.10),(.20,.26,.16)),ball((-.27,-.46,.24),(.26,.14,.12)),ball((.27,-.46,.24),(.26,.14,.12))]
    bpy.ops.mesh.primitive_cube_add(location=(0,-.22,-.48));j=bpy.context.object;j.scale=(.27,.26,.24);A.append(j)
    bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in A];bpy.context.view_layer.objects.active=A[0];bpy.ops.object.join();b=bpy.context.object;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);r=b.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=.024;s=b.modifiers.new('s','SMOOTH');s.iterations=7
    cuts=[]
    for q in(-1,1):o=ball((q*.25,-.62,.06),(.20,.32,.15));o.rotation_euler=(0,R(-q*20),0);cuts.append(o)
    cuts.append(slab([(0,-.10),(.10,-.28),(.02,-.25),(-.02,-.25),(-.10,-.28)],-.9,-.36,m,0))
    for x in(-.18,-.06,.06,.18):cuts.append(slab([(x-.014,-.36),(x+.014,-.36),(x+.014,-.80),(x-.014,-.80)],-.9,-.40,m,0))
    cuts.append(slab([(-.5,-.50),(.5,-.50),(.5,-.535),(-.5,-.535)],-.9,-.40,m,0))
    for c in cuts:x=b.modifiers.new('b','BOOLEAN');x.operation='DIFFERENCE';x.object=c;x.solver='EXACT';c.hide_render=True;c.display_type='WIRE'
    b.data.materials.clear();b.data.materials.append(m);bpy.context.view_layer.update();e=b.evaluated_get(bpy.context.evaluated_depsgraph_get());me=bpy.data.meshes.new_from_object(e);b.modifiers.clear();b.data=me
    me.materials.clear();me.materials.append(m)
    for p in me.polygons:p.use_smooth=True;p.material_index=0
    for c in cuts:bpy.data.objects.remove(c)
    for q in(-1,1):cut((q*.245,-.42,.06),.085,eye,n=8)
@scene(RED,rays=1.0)
def doom():
    aim(2.15,-2)
    with put(at(0,0,.03,1.16,rz=-14)):skull(mat('8c7a6a',.2,.42,wear=.7),lum('ff3a10',9))
    rd=random.Random(2)
    for i in range(11):x=-1.0+.2*i;taper([(x+.10*math.sin(j*.7+i),.5,(-1.2+(1.0+.7*abs(x)+rd.uniform(0,.3))*(j/12))) for j in range(13)][::-1],.12,fade('ff3608',2.0,(0,0,1),-1.25,.45,1.3),.4)
@scene(EMBER,rim=RED,deep='c8300a',glow=.7)
def hunter():
    aim(2.25)
    with put(at(0,0,-.16,.98,rz=-16)):helm(crim(),black(),lum('ffa030',12))
@scene(CYAN)
def runner():
    aim(1.6,17,-24);show('Runner',at(),None,'Idle',height=1.02)
if __name__=='__main__':
    A=sys.argv[sys.argv.index('--')+1:];out=A[0];os.makedirs(out,exist_ok=True);setup()
    for n,(f,c,k) in S.items():
        if len(A)<2 or 'all' in A or n in A:
            try:render(n,f,c,out,**k)
            except Exception as e:import traceback;traceback.print_exc();print('FAILED',n,e)
    print('done')
