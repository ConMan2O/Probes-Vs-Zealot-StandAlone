"""Constructor (Automated Miner): a flatbed drilling rig on four grav trucks. Cab in front, open derrick over the bed, mine kit strapped on the tail."""
from worker_kit import *
import miner_geo                      # worker paints
def geo():
    k=Kit("Constructor",seed=21,groove=.004,scale=.62,wear=.55); M=dict(mirror=True); k.centre=Vector((0,0,.47)); k.lo=True
    P0,P1='rig','rig_dark'; S=lambda role,q,cells=((0,1,0,1),),th=.016,lift=0,cut=.14,b='Body',m=True: k.surface(role,b,q,[(*a[:4],None,lift+(a[4] if len(a)>4 else 0),cut) for a in cells],th=th,gap=.006,mirror=m)
    # ---- chassis: two box rails, cross members, a well for the drill
    k.prism('gunmetal','Body',[(-.255,.425),(-.235,.400),(.235,.400),(.262,.425),(.262,.480),(-.255,.480)],.050,(.128,0,0),axis='X',bevel=.006,**M)
    with k.low():
        for y in(-.185,-.125,.125,.185): k.cyl('black_steel','Body',.013,.030,(.152,y,.440),axis='X',bevel=.002,verts=10,**M)
        for y in(-.235,.240): k.box('gunmetal','Body',(.26,.036,.060),(0,y,.442),bevel=.006)
    k.lathe('black_steel','Body',[(.098,-.080),(.132,-.080),(.140,-.070),(.140,.060),(.128,.075),(.098,.075),(.098,-.080)],(0,0,.475),verts=24); k.fine=2
    k.lathe('steel_worn','Body',[(.092,.0),(.104,.0),(.110,.006),(.110,.014),(.092,.016)],(0,0,.549),verts=24)
    k.bolts('steel_worn','Body',[(.124*cos(a),.124*sin(a),.549) for a in(pi*q/4+pi/8 for q in range(8))],.0062,(0,0,1))
    k.ring('glow_dim','Core',.097,.090,.006,(0,0,.560),bevel=.001,verts=24)                                                             # thin work light inside the well
    # ---- bed armour: deck plates round the well, sloped flanks
    for sg in(-1,1):
        S(P0,quad((.012,sg*.150,.556),(.190,sg*.112,.546),(.196,sg*.262,.536),(.012,sg*.262,.548),.003))
        S(P0,quad((.200,sg*.020,.540),(.200,sg*.255,.534),(.262,sg*.235,.470),(.262,sg*.030,.474),.004))
        S(P0 if sg<0 else P1,quad((.264,sg*.034,.462),(.264,sg*.150,.462),(.246,sg*.140,.402),(.246,sg*.034,.402),.002))
    S(P1,quad((.150,-.095,.552),(.196,-.095,.545),(.196,.095,.545),(.150,.095,.552)))
    k.box('gunmetal','Body',(.052,.050,.120),(.232,0,.468),bevel=.008,**M); k.bolts('steel_worn','Body',[(.258,0,.500),(.258,0,.440)],.0070,(1,0,0),**M)
    k.surface('tier','Body',quad((.030,-.160,.559),(.050,-.157,.558),(.050,-.250,.549),(.030,-.250,.550)),[(0,1,0,1,None,.004,.05)],th=.005,gap=0,**M)
    k.bolts('steel_worn','Body',[(x,sg*y,z) for sg in(-1,1) for x,y,z in((.172,.135,.550),(.178,.245,.541))],.0062,(0,0,1),**M)
    k.vent('Body',(.085,.070,.014),(.100,.195,.556),(-88,0,0),5); k.surface(P1,'Body',quad((-.150,.150,.553),(-.060,.150,.556),(-.060,.240,.553),(-.150,.240,.549)),[(0,1,0,1,None,.005,.18)],th=.008,gap=0); k.cyl('steel_worn','Body',.0075,.014,(-.075,.195,.564),bevel=.001,verts=8)
    k.hose('Body',[(.110,-.105,.548),(.150,-.040,.585),(.155,.050,.580),(.115,.110,.545)],.0085); k.hose('Body',[(-.120,-.110,.545),(-.165,-.030,.570),(-.160,.060,.566),(-.120,.115,.545)],.0085); k.hose('Body',[(-.105,-.112,.548),(-.142,-.030,.582),(-.138,.060,.577),(-.105,.118,.548)],.0065)
    # side stowage, different on each side: a fuel drum on the left, tool roll and pipes on the right
    k.cyl('burnt','Body',.036,.165,(.296,0,.440),axis='Y',bevel=.007,verts=16); k.lathe('gunmetal','Body',[(.036,-.006),(.040,-.004),(.040,.004),(.036,.006)],(.296,-.048,.440),verts=16,axis='Y'); k.lathe('gunmetal','Body',[(.036,-.006),(.040,-.004),(.040,.004),(.036,.006)],(.296,.048,.440),verts=16,axis='Y'); k.cyl('steel_worn','Body',.012,.012,(.296,-.088,.440),axis='Y',bevel=.002,verts=8)
    k.box(P1,'Body',(.052,.120,.060),(-.292,.022,.442),bevel=.008); k.box('gunmetal','Body',(.056,.014,.064),(-.292,-.012,.442),bevel=.003); k.box('gunmetal','Body',(.056,.014,.064),(-.292,.056,.442),bevel=.003)
    for z in(.488,.504): k.cyl('steel_worn','Body',.0075,.200,(-.285,0,z),axis='Y',bevel=.001,verts=8)
    # ---- derrick: two leaning masts, a crown block with an open throat, cable drum behind
    for sg in(-1,1):
        k.tube('gunmetal','Body',[(.118,sg*.075,.540),(.100,sg*.052,.780)],.0125,8,**M)
    with k.low():
        for z,x in((.625,.112),(.705,.106)): k.tube('black_steel','Body',[(x,-.070+(z-.54)*.09,z),(x,.070-(z-.54)*.09,z)],.0075,6,**M)
        k.tube('black_steel','Body',[(.114,-.066,.600),(.107,.056,.725)],.0055,6,**M)
    k.prism('gunmetal','Body',[(-.118,-.046),(-.092,-.074),(.092,-.074),(.118,-.046),(.118,.046),(.092,.074),(.082,.074),(.082,-.050),(-.082,-.050),(-.082,.074),(-.092,.074),(-.118,.046)],.034,(0,0,.780),axis='Z',bevel=.004)
    k.box(P0,'Body',(.034,.110,.040),(.112,0,.786),bevel=.008,**M); k.bolts('steel_worn','Body',[(.112,-.036,.806),(.112,.036,.806)],.0062,(0,0,1),**M)
    k.box('lamp_amber','Body',(.014,.010,.012),(.112,-.066,.786),bevel=.002); k.box('black_steel','Body',(.022,.014,.022),(.112,-.060,.786),bevel=.003)
    k.cyl('black_steel','Body',.024,.110,(0,.125,.600),axis='X',bevel=.003,verts=14); 
    for x in(-.058,.058): k.cyl('gunmetal','Body',.036,.010,(x,.125,.600),axis='X',bevel=.002,verts=16); k.box('gunmetal','Body',(.012,.030,.070),(x*1.22,.125,.572),bevel=.003)
    with k.low(): k.lathe('steel_worn','Body',[(.0275,-.048)]+[(q,x) for i in range(8) for q,x in((.031,-.045+.0115*i),(.0275,-.040+.0115*i))]+[(.0275,.050)],(0,.125,.600),verts=12,axis='X')
    k.tube('steel_worn','Body',[(.010,.102,.608),(.020,.078,.790)],.0035,5,smooth=False)
    # ---- drill string: kelly, chuck, stepped auger
    k.cyl('steel_worn','Drill',.034,.330,(0,0,.605),bevel=.004,verts=10); 
    for i in range(3): a=2*pi*i/3; k.box('gunmetal','Drill',(.012,.016,.300),(.036*cos(a),.036*sin(a),.605),(0,0,degrees(a)),.003)
    k.cyl('gunmetal','Drill',.066,.040,(0,0,.780),bevel=.007,verts=8); k.cyl('steel_worn','Drill',.040,.026,(0,0,.803),bevel=.005,verts=6)
    k.lathe('gunmetal','Drill',[(0,.470),(.050,.470),(.082,.455),(.086,.440),(.086,.415),(.074,.400),(.060,.394),(0,.394)],verts=14)
    k.bolts('steel_worn','Drill',[(.086*cos(a),.086*sin(a),.428) for a in(2*pi*q/6 for q in range(6))],.0065,(0,0,1)) if False else None
    k.lathe('black_steel','Drill',[(0,.150),(.012,.158),(.030,.200),(.036,.300),(.048,.396),(0,.396)],verts=10)
    # flighting: a real helical blade that narrows to the tip
    V=[];F=[];n=34
    for i in range(n+1):
        u=i/n; a=2*pi*2.6*u; z=.392-.225*u; r=.084*(1-u**2.2*.72); c,q=cos(a),sin(a); V+=[(.024*c,.024*q,z+.004),(r*c,r*q,z+.002),(r*c,r*q,z-.007),(.024*c,.024*q,z-.010)]
    for i in range(n):
        for j in range(4): F.append((4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j))
    F+=[(0,1,2,3),(4*n+3,4*n+2,4*n+1,4*n)]; k.mesh('cleat','Drill',V,F)
    for i in range(9): u=.12+i/9*.86; a=2*pi*2.6*u; r=.084*(1-u**2.2*.72); k.pick('Drill',(r*cos(a),r*sin(a),.392-.225*u-.003),(cos(a),sin(a),-.9),.0062,.017,(-sin(a),cos(a),0))
    k.lathe('steel_worn','Drill',[(0,.128),(.012,.150),(.022,.166),(.018,.180),(0,.182)],verts=6)
    # ---- cab: slab brow over a dark slot, off-centre lens, bull bar
    H=dict(b='Head')
    with k.core(0,-.24,.49):
        k.prism('black_steel','Head',[(-.345,.455),(-.325,.430),(-.235,.430),(-.235,.550),(-.300,.550),(-.345,.505)],.170,axis='X',bevel=.007)
        S(P0,quad((-.092,-.352,.536),(.092,-.352,.536),(.084,-.235,.566),(-.084,-.235,.566),.005),th=.020,cut=.20,m=False,**H)                          # brow
        S(P0,quad((.092,-.330,.440),(.092,-.235,.440),(.090,-.235,.548),(.090,-.300,.548),.003),**H)                                                     # cheeks
        S(P1,quad((-.084,-.350,.434),(.084,-.350,.434),(.086,-.352,.478),(-.086,-.352,.478),.003),((0,.40,0,1),(.42,1,0,1,.001)),m=False,**H)
    k.eye('Head',.0185,(.036,-.347,.506),(-6,0,0)); k.eye('Head',.0100,(.066,-.347,.504),(-6,0,0)); k.cyl('gunmetal','Head',.0135,.016,(-.046,-.348,.505),axis='Y',bevel=.003,verts=10); k.box('gunmetal','Head',(.030,.010,.010),(-.012,-.348,.505),bevel=.002)
    k.tube('steel_worn','Head',[(-.088,-.345,.420),(-.085,-.374,.445),(0,-.380,.448),(.085,-.374,.445),(.088,-.345,.420)],.0075,8)
    k.vent('Head',(.070,.034,.012),(0,-.262,.566),(-100,0,0),3); k.bolts('steel_worn','Head',[(-.066,-.330,.548),(.066,-.330,.548)],.0058,(0,-.2,1)); k.tube('black_steel','Head',[(-.074,-.245,.560),(-.080,-.238,.640),(-.086,-.220,.720)],lambda t:.0040*(1-t*.6),6)
    k.cyl('gunmetal','Body',.040,.050,(0,-.218,.478),axis='Y',bevel=.006,verts=14)
    k.cables('Body',[(.060,-.215,.440),(.075,-.225,.415),(.060,-.200,.402)],2,.005,.006,mirror=True) if False else None
    # ---- mine kit on the tail: two flat charges in an armoured cradle, strapped down
    k.box('gunmetal','Body',(.150,.030,.080),(0,.256,.470),bevel=.006)
    k.box('black_steel','Cargo',(.176,.100,.130),(0,.312,.495),bevel=.010)
    with k.core(0,.31,.495):
        S(P0,quad((-.092,.366,.430),(.092,.366,.430),(.086,.362,.562),(-.086,.362,.562),.002),((0,.30,0,1),(.70,1,0,1)),b='Cargo',m=False); S(P1,quad((.092,.268,.434),(.092,.358,.434),(.090,.358,.556),(.090,.268,.556)),b='Cargo')
        S(P0,quad((-.086,.262,.566),(.086,.262,.566),(.086,.360,.566),(-.086,.360,.566)),((0,.47,0,1),(.53,1,0,1)),b='Cargo',m=False)
    k.lathe('gunmetal','Cargo',[(0,.016),(.018,.016),(.022,.006),(.036,.006),(.042,-.004),(.042,-.020)],(0,.362,.520),verts=14,axis='Y'); k.cyl('lamp_amber','Cargo',.0085,.006,(0,.379,.520),axis='Y',bevel=0,verts=8)
    with k.low():
        for x in(-.062,.062): k.box('black_steel','Cargo',(.018,.118,.150),(x,.314,.497),bevel=.003); k.box('steel_worn','Cargo',(.026,.012,.022),(x,.376,.470),bevel=.003)
        k.tube('steel_worn','Cargo',[(-.045,.315,.572),(-.040,.315,.602),(.040,.315,.602),(.045,.315,.572)],.0065,6)
    # ---- grav trucks: armoured boxes on swing arms, lift coils underneath
    for y,b in((-.205,'PadF_L'),(.205,'PadB_L')):
        sg=-1 if y<0 else 1; cy=y*1.33
        k.cyl('gunmetal',b,.034,.060,(.165,sg*.154,.455),axis='X',bevel=.005,verts=12,**M)
        for dz in(-.016,.020): k.tube('gunmetal',b,[(.170,sg*.158,.455+dz),(.232,sg*.212,.436+dz),(.292,cy,.372+dz*.6)],.0115,8,**M)
        k.piston(b,b,(.185,sg*.128,.500),(.285,sg*.238,.392),.0095,mirror=True)
        with k.group(loc=(.305,cy,.322)):
            with k.core(.305*0,0,-.01):
                k.box('black_steel',b,(.098,.142,.052),(0,0,0),bevel=.010,**M)
                q=.062; S(P0,quad((-.050,-.040,.052),(.040,-.040,.050),(.040,.040,.050),(-.050,.040,.052),.003),b=b)                                 # lid
                S(P1,quad((-.050,-.094,.004),(.046,-.094,.004),(.040,-.046,.050),(-.050,-.046,.052),.002),b=b); S(P1,quad((-.050,.094,.004),(.046,.094,.004),(.040,.046,.050),(-.050,.046,.052),.002),b=b)
                S(P0,quad((.062,-.066,-.030),(.062,.066,-.030),(.046,.056,.046),(.046,-.056,.046),.003),((0,.64,0,1),(.67,1,0,1,.002)),b=b)
            k.lathe('gunmetal',b,[(.020,-.020),(.058,-.020),(.062,-.028),(.060,-.040),(.048,-.044),(.044,-.034),(.020,-.034)],verts=16,**M); k.cyl('glow_dim',b,.040,.004,(0,0,-.036),bevel=0,verts=14,**M); k.cyl('black_steel',b,.022,.020,(0,0,-.036),bevel=.003,verts=10,**M)
            k.bolts('steel_worn',b,[(.026,-.030,.051),(.026,.030,.051)],.0056,(0,0,1),**M); k.cyl('gunmetal',b,.022,.030,(-.020,0,.058),bevel=.004,verts=10,**M)
    k.box('tier','PadF_L',(.030,.014,.006),(.302,-.272,.377),bevel=.001,**M)
    return k.build()
