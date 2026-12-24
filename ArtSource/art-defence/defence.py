"""Nightfall defence set: generators, walls, turrets as low armoured field equipment (kit: ../art-common/ac.py, look: armour.py).
blender -b --factory-startup -P defence.py -- <Model> [bake] [export] [shots] [verify]     no flags: procedural draft"""
import sys, os
sys.dont_write_bytecode = True
sys.path[:0] = [(__import__('os').path.abspath(__file__).replace(chr(92),'/').split('/ArtSource/')[0]+"/ArtSource/art-defence"), (__import__('os').path.abspath(__file__).replace(chr(92),'/').split('/ArtSource/')[0]+"/ArtSource/art-common")]
import ac, theme, grim          # theme: vehicles.py relies on these roles through this import
from armour import *
from math import sin, cos, pi, radians

QUAD = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
SIZE = {'Wal': (2., 2., 2**.5), 'Tur': (1.86, 1.86, 2**.5), 'Gen': (3.72, 3.72, 2.)}      # AimCursor.ModelScale (x, y, up)

# ------------------------------------------------------------------ walls
# A plain block that fills its cell, so a row reads as one parapet. The game turns each cell at random, so the four sides
# differ a little: plain, louvre, patched plate, conduit. A barely lit line runs under the cap.
def wall_side(k, H, w, i, heavy):
    """one side: two leaves of armour between posts, dark machine behind"""
    y = -.945; t = H-.44; z = .11
    q = [Vector(p) for p in ((-.88, y, z), (.88, y, z), (.88, y, t), (-.88, y, t))]
    if i == 1: plate(k, 'slate_dark', 'Body', sub(q, 0, .56), th=.05, bevel=.014); k.louvre('Body', (.60, t-z-.10, .06), (.44, y+.01, (z+t)/2), n=3)
    elif i == 2: plate(k, 'slate_dark', 'Body', sub(q, 0, .34), th=.05, bevel=.014); plate(k, 'slate', 'Body', sub(q, .34, 1), th=.05, lift=.008, bevel=.014)
    elif i == 3:
        plate(k, 'slate_dark', 'Body', sub(q, 0, 1, 0, 1), th=.05, bevel=.014)
        k.tube('black_steel', 'Body', [(-.80, y-.012, z+.10), (-.30, y-.012, z+.10), (-.20, y-.012, t-.08), (.80, y-.012, t-.08)], .017, steps=2)
    else: plate(k, 'slate_dark', 'Body', sub(q, 0, .5), th=.05, bevel=.014); plate(k, 'slate_dark', 'Body', sub(q, .5, 1), th=.05, bevel=.014)
    for x in (-.52, .52)[:2 if heavy else 1] if i != 1 else (): k.box('gunmetal', 'Body', (w, .05, t-z-.02), (x, y-.012, (z+t)/2), bevel=.016, detail=False); stud(k, 'Body', [(x, y-.034, t-.08), (x, y-.034, z+.08)], (0, -1, 0), .014)
    k.box('seam', 'Body', (1.24, .02, .026), (0, -.930, H-.405), bevel=0, detail=False)
def wall_body(k, H, w, heavy=True):
    k.wide = .021; k.cheap = True
    mass(k, 'char', 'Root', [(0, .995, .995, .06), (.10, .995, .995, .06)], bevel=.02, detail=False)
    mass(k, 'black_steel', 'Body', [(.08, .925, .925, .06), (H-.06, .925, .925, .06)], bevel=.015, detail=False)
    for i in spin(k, 4): wall_side(k, H, w, i, heavy)
def coping(k, H, role, d=.26):
    """thick edge stones of the lid: four mitred beams"""
    for i in spin(k, 4):
        for z0, z1, a, b, c in ((H-d, H, .995, .995, .74),):
            V = [(-a, -a, z0), (a, -a, z0), (a, -a, z1-.10), (-a, -a, z1-.10), (-a+.13, -a+.13, z1), (a-.13, -a+.13, z1), (-c, -c, z1), (c, -c, z1), (-c, -c, z0), (c, -c, z0)]
            V = [(x*(.994 if abs(x) > .5 else 1), y, z) for x, y, z in V]
            k.mesh(role, 'Body', V, [(0, 1, 2, 3), (3, 2, 5, 4), (4, 5, 7, 6), (6, 7, 9, 8), (8, 9, 1, 0), (0, 3, 4, 6, 8), (1, 9, 7, 5, 2)], bevel=.018)

def wall_latch(k, bone, z, tier):
    # An inset lock on the lid. The amber tabs are countable from above, even on a rotated wall.
    radius = .145 if tier == 3 else .225
    k.cyl('black_steel', bone, radius, .052, (0,0,z+.017), bevel=.008, verts=8, detail=False)
    k.ring('steel_worn', bone, radius, radius-.026, .023, (0,0,z+.045), verts=8, bevel=0, detail=False)
    pitch = (radius-.05)*1.55/tier
    for i in range(tier):
        x = (i-(tier-1)/2)*pitch
        k.box('amber', bone, (min(.072,pitch*.62),radius*.82,.014), (x,0,z+.047), bevel=0, detail=False)
    # Two short turquoise safety strips set flush in opposite edge beams.
    h = (.82, .85, .94, 1.08)[tier-1]
    for i in spin(k,2):
        k.box('black_steel','Body',(.52,.106,.054),(0,-.802,h+.005),bevel=.012,detail=False)
        k.box('lamp','Body',(.34,.043,.016),(0,-.802,h+.034),bevel=0,detail=False)
        for side in (-1,1):
            k.box('gunmetal','Body',(.058,.11,.065),(side*.215,-.802,h+.008),bevel=.009,detail=False)

def Wall(k):
    """edge beams round one large lid"""
    H = .82; wall_body(k, H, .20, False); coping(k, H, 'slate')
    q = [Vector(p) for p in ((-.75, -.75, H-.005), (.75, -.75, H-.005), (.75, .75, H-.005), (-.75, .75, H-.005))]
    plate(k, 'slate', 'Body', sub(q, 0, 1, 0, .70), th=.08, gap=.03, cut=.12, bevel=.018); plate(k, 'slate_dark', 'Body', sub(q, 0, .62, .70, 1), th=.08, gap=.03, cut=.18, bevel=.016)
    k.louvre('Body', (.46, .32, .06), (.475, .525, H-.035), (-90, 0, 0), n=4)
    for i, (x, y) in enumerate(QUAD): stud(k, 'Cap%d' % i, [(x*.80, y*.80, H+.008)], r=.034)
    plate(k, 'gunmetal', 'Body', sub(q, .40, .60, .10, .20), th=.03, lift=.016, cut=.2, bevel=.008, detail=False)
    wall_latch(k, 'Body', .815, 1)

def corner(k, i, x, y, h, c, z0, z1, role, top=.09):
    """corner block: slab with a sloped shoulder and its own loose top plate"""
    B = 'Cap%d' % i; rows = [(z0, h, h, .07), (z1-.11, h, h, .07), (z1, h-top, h-top, .06)]; H = Hull(rows, (x*c, y*c))
    mass(k, role, B, rows, H.at, .022); plate(k, role, B, H.top(), th=.03, gap=.05, lift=.016, cut=0, bevel=.012)
    stud(k, B, [(x*(c+h*.42), y*(c+h*.42), z1+.022)], r=.030)

def Wall2(k):
    """corner blocks around a sunken lid"""
    H = .88; wall_body(k, H, .30)
    mass(k, 'black_steel', 'Body', [(H-.28, .97, .97, .07), (H-.10, .97, .97, .07), (H-.05, .90, .90, .09)], bevel=.02, detail=False)
    q = [Vector(p) for p in ((-.97, -.33, H-.03), (.97, -.33, H-.03), (.97, .33, H-.03), (-.97, .33, H-.03))]; r = [Vector((-p.y, p.x, p.z)) for p in q]
    plate(k, 'slate_dark', 'Body', sub(q, .33, .67, -.12, 1.12), th=.05, lift=.03, cut=.22, bevel=.018)
    for a, b in ((.03, .32), (.68, .97)): plate(k, 'slate_dark', 'Body', sub(q, a, b), th=.05, cut=.12, bevel=.014); plate(k, 'slate_dark', 'Body', sub(r, a, b), th=.05, cut=.12, bevel=.014)
    for i, (x, y) in enumerate(QUAD): corner(k, i, x, y, .325, .67, H-.31, H+.08, 'slate')
    wall_latch(k, 'Body', .88, 2)

def Wall3(k):
    """four thick slabs locked by a bolted boss"""
    H = .98; wall_body(k, H, .38); mass(k, 'black_steel', 'Body', [(H-.28, .97, .97, .07), (H-.04, .97, .97, .07)], bevel=.02, detail=False)
    for i, (x, y) in enumerate(QUAD): corner(k, i, x, y, .455, .54, H-.31, H+.12, 'slate' if i != 2 else 'slate_dark')
    k.cyl('gunmetal', 'Node', .27, .20, (0, 0, H+.06), bevel=.03, verts=12, detail=False); k.cyl('black_steel', 'Node', .17, .05, (0, 0, H+.17), bevel=.012, verts=12, detail=False)
    stud(k, 'Node', [(.215*cos(radians(60*i)), .215*sin(radians(60*i)), H+.165) for i in range(6)], r=.018)
    wall_latch(k, 'Node', 1.175, 3)

def Wall4(k):
    """thicker slabs under a second stepped block"""
    H = 1.10; wall_body(k, H, .50); mass(k, 'black_steel', 'Body', [(H-.28, .97, .97, .07), (H-.02, .97, .97, .07)], bevel=.02, detail=False)
    for i, (x, y) in enumerate(QUAD): corner(k, i, x, y, .465, .53, H-.33, H+.10, 'slate_dark' if i != 1 else 'slate')
    R = [(H-.02, .60, .60, .22), (H+.15, .58, .58, .22), (H+.26, .44, .44, .16)]; h = Hull(R); h.core(k, 'black_steel', 'Node', .04)
    for f in FACE:
        for j in (0, 1): plate(k, 'slate', 'Node', h.f(f, j), th=.05, gap=.022, cut=.10 if j else 0, bevel=.012, detail=False)
    plate(k, 'slate_dark', 'Field', h.top(), th=.05, gap=.05, cut=0, bevel=.016); stud(k, 'Field', [(x*.27, y*.27, H+.265) for x, y in QUAD], r=.022)
    wall_latch(k, 'Field', 1.36, 4)

def wall_bones(H, *top):
    b = {'Root': ((0, 0, 0), None), 'Body': ((0, 0, .08), 'Root')}
    for i, (x, y) in enumerate(QUAD): b['Cap%d' % i] = ((x*.6, y*.6, H-.2), 'Body')
    for n in top: b[n] = ((0, 0, H), 'Body')
    return b

# ------------------------------------------------------------------ turrets
PIVOT = .54
def turret_base(k, tier):
    """anchored skirt: dark body, loose slope plates, four bolted legs with jacks, geared ring"""
    w = .015*tier; R = [(.07, .87, .87, .30), (.20, .85, .85, .30), (.42, .56, .56, .22)]; h = Hull(R)
    mass(k, 'char', 'Root', [(0, .93, .93, .32), (.08, .93, .93, .32)], bevel=.02, detail=False); h.core(k, 'black_steel', 'Root', .04)
    for f in 'RBLF':
        q = h.f(f, 1); plate(k, 'slate_dark', 'Root', h.f(f, 0), th=.05, bevel=.014)
        if f in 'RL': plate(k, 'slate_dark', 'Root', sub(q, 0, 1, 0, 1), th=.05, cut=.18, bevel=.014)
        elif f == 'F': plate(k, 'slate_dark', 'Root', sub(q, 0, .30), th=.05, bevel=.014); plate(k, 'slate_dark', 'Root', sub(q, .70, 1), th=.05, bevel=.014)
    n = normal(h.f('F', 1)); c = on(h.f('F', 1), .5, .5); k.louvre('Root', (.40, .24, .06), (0, c.y-.005, c.z), (-52.8, 0, 0), n=4)
    # service side: junction box and hose run
    k.box('gunmetal', 'Root', (.34, .16, .20), (.06, .70, .31), (28, 0, 0), bevel=.025); k.hose('Root', [(-.08, .74, .34), (-.28, .74, .30), (-.36, .60, .38), (-.30, .46, .47)], .026); k.hose('Root', [(-.08, .77, .27), (-.34, .80, .22), (-.46, .64, .32), (-.38, .42, .47)], .020)
    k.box('amber', 'Root', (.05, .012, .018), (.13, .795, .335), (28, 0, 0), bevel=.003, detail=False)
    for i in spin(k, 4, 45):
        F = 'Foot%d' % i; d = .15+w
        k.prism('gunmetal', F, [(1.05+w, .02), (1.03+w, .12), (.71, .365+w), (.42, .40), (.42, .03)], 2*d-.03, bevel=.025, detail=False)
        q = [Vector(p) for p in ((1.06+w, -d, .155), (1.06+w, d, .155), (.72, d, .405+w), (.72, -d, .405+w))]; plate(k, 'slate', F, q, th=.06, gap=0, cut=(.22, .22, .1, .1), bevel=.018)
        q2 = [Vector(p) for p in ((1.085+w, -d, .02), (1.085+w, d, .02), (1.07+w, d, .145), (1.07+w, -d, .145))]; plate(k, 'slate_dark', F, q2, th=.05, gap=.01, cut=.12, bevel=.014, detail=False)
        studs(k, F, q, [(.24, .22), (.76, .22)], .004, .030); k.box('gunmetal', F, (.13, .14, .09), (.80, 0, .385+w), (0, 35, 0), bevel=.018, detail=False); k.piston('Root', F, (.44, 0, .49), (.80, 0, .425+w), .028)
        # Recessed running lights on the four outriggers. Keep the gearbox in shadow.
        plate(k,'black_steel',F,sub(q,.13,.87,.34,.53),th=.021,gap=0,lift=.018,cut=.12,bevel=.005,detail=False)
        plate(k,'lamp',F,sub(q,.22,.78,.38,.49),th=.010,gap=0,lift=.024,cut=0,bevel=0,detail=False)
    # Split indexing collar, machined ridges around the stationary side of the bearing.
    k.ring('deep_teal','Root',.542+w,.50+w,.065,(0,0,.452),verts=24,bevel=.008,detail=False)
    for i in spin(k, 4):
        k.box('black_steel','Root',(.25,.052,.067),(0,-.537-w,.455),bevel=.008,detail=False)
        for j in range(tier):
            k.box('amber','Root',(.033,.015,.033),((j-(tier-1)/2)*.05,-.566-w,.455),bevel=0,detail=False)
    k.cyl('black_steel', 'Root', .47+w, .10, (0, 0, .455), bevel=.02, verts=22, detail=False)
    for i in range(20):
        with k.group(rot=(0, 0, 18*i)): ac.Kit.box(k, 'gunmetal', 'Root', (.05, .055, .05), (.475+w, 0, .465), bevel=.008, detail=False)
    k.ring('steel_worn', 'Yaw', .49+w, .30, .05, (0, 0, PIVOT-.02), bevel=.014, verts=24, detail=False)
def housing(k, rows, roof='slate', belt='slate', skip=(), bone='Yaw', th=.055, swap={}):
    """plated turret house over a dark machine. storeys: 0 undercut, 1 belt, 2 roof slopes; swap {(face, storey): role}"""
    h = Hull(rows); h.core(k, 'black_steel', bone, .045)
    for f in FACE:
        for i in range(len(rows)-1):
            if (f, i) in skip: continue
            r = swap.get((f, i), 'gunmetal' if i == 0 else belt if i == 1 else roof); c = len(f) == 2
            plate(k, r, bone, h.f(f, i), th=th, gap=.026, cut=.06 if c else (.14, .14, .10, .10), bevel=.018, detail=not c and i > 0)
    return h
def sight(k, bone, loc, s=1., glow='lens_cyan'):
    """hooded gun sight"""
    with k.group(loc=loc, scale=s):
        k.box('gunmetal', bone, (.15, .20, .13), bevel=.022, detail=False); k.box('slate_dark', bone, (.19, .25, .035), (0, -.02, .078), bevel=.012, detail=False)
        eye(k, bone, .042, (0, -.105, 0), glow=glow); 
        for x in (-1, 1): k.box('slate_dark', bone, (.022, .16, .11), (x*.088, -.03, .01), bevel=.008, detail=False)
def hatch(k, bone, r, loc):
    k.cyl('gunmetal', bone, r*1.16, .035, loc, bevel=.010, verts=18, detail=False); k.cyl('slate_dark', bone, r*.94, .045, (loc[0], loc[1], loc[2]+.022), bevel=.014, verts=18, detail=False)
    k.tube('steel_worn', bone, [(loc[0]-r*.5, loc[1], loc[2]+.04), (loc[0]-r*.4, loc[1], loc[2]+.075), (loc[0]+r*.4, loc[1], loc[2]+.075), (loc[0]+r*.5, loc[1], loc[2]+.04)], .010, steps=1)
    k.box('black_steel', bone, (r*.7, .06, .05), (loc[0], loc[1]+r*1.12, loc[2]+.02), bevel=.012, detail=False)

def Turret(k):
    """light twin gun: small faceted house, belt fed from a drum on the left"""
    turret_base(k, 1); S = [(.56, .36, .42, .10, .06), (.74, .45, .54, .12, .06), (.92, .45, .53, .12, .06), (1.14, .29, .33, .09, .12)]
    h = housing(k, S, skip={('F', 1), ('L', 1), ('B', 1)}, swap={('BR', 2): 'slate_dark'}); plate(k, 'slate', 'Yaw', h.top(), th=.05, gap=.04, cut=0, bevel=.018)
    q = h.f('R', 1); plate(k, 'deep_teal', 'Yaw', sub(q, .10, .90, .02, .98), th=.05, gap=.0, lift=.030, cut=.2, bevel=.014); studs(k, 'Yaw', q, [(.20, .5), (.80, .5)], .034, .018)
    hatch(k, 'Yaw', .12, (-.04, .20, 1.145)); sight(k, 'Yaw', (.19, -.06, 1.19), .85); k.louvre('Yaw', (.46, .15, .07), (0, .565, .83), (0, 0, 180), n=3)
    # cradle, guns, recoil gear
    k.box('gunmetal', 'Yaw', (.52, .22, .24), (0, -.46, .84), bevel=.035); k.cyl('black_steel', 'Yaw', .075, .60, (0, -.44, .84), axis='X', bevel=.012, verts=14, detail=False); stud(k, 'Yaw', [(s*.303, -.44, .84) for s in (1, -1)], (1, 0, 0), .026)
    cannon(k, 'Barrel_L', .15, .84, -.52, -1.32, .058, brake=.17, mirror=True, rings=2)
    k.piston('Yaw', 'Barrel_L', (.15, -.50, .965), (.15, -.90, .935), .026, mirror=True); k.box('black_steel', 'Barrel_L', (.10, .07, .16), (.15, -.905, .88), bevel=.014, mirror=True, detail=False)
    # drum and belt
    k.cyl('slate_dark', 'Yaw', .17, .20, (-.52, .20, .80), axis='X', bevel=.025, verts=16, detail=False); clamp_ring(k, 'Yaw', .17, .03, (-.55, .20, .80), 'X', 'gunmetal'); stud(k, 'Yaw', [(-.625, .20, .80)], (-1, 0, 0), .035)
    k.box('gunmetal', 'Yaw', (.06, .30, .20), (-.44, .20, .80), bevel=.015, detail=False); chain(k, 'burnt', 'Yaw', [(-.52, .06, .92), (-.54, -.14, .98), (-.46, -.36, .96), (-.27, -.46, .90)], 11, (.10, .034))
    k.box('lamp', 'Yaw', (.12, .012, .022), (-.08, h.p(2, 6).y-.045, .985), (-47, 0, 0), bevel=.004, detail=False)

def Turret2(k):
    """one heavy cannon in a wedge house"""
    turret_base(k, 2); S = [(.57, .46, .54, .12, .10), (.76, .58, .70, .14, .10), (.94, .57, .68, .14, .10), (1.22, .34, .40, .10, .20)]
    h = housing(k, S, skip={('F', 1), ('F', 2), ('B', 1)}, swap={('L', 2): 'slate_dark'}); t = h.top(); plate(k, 'slate', 'Yaw', t, th=.05, gap=.04, cut=0, bevel=.02)
    q = h.f('F', 2); plate(k, 'slate', 'Yaw', sub(q, 0, .27), th=.055, cut=.12, bevel=.018); plate(k, 'slate', 'Yaw', sub(q, .73, 1), th=.055, cut=.12, bevel=.018); plate(k, 'gunmetal', 'Yaw', sub(q, .27, .73, .55, 1), th=.05, cut=.12, bevel=.014, detail=False)
    for s in 'RL':
        q = h.f(s, 1); plate(k, 'deep_teal' if s == 'R' else 'slate_dark', 'Yaw', sub(q, .06, .60, 0, 1), th=.06, gap=0, lift=.036, cut=.2, bevel=.016); plate(k, 'slate', 'Yaw', sub(q, .64, .96, 0, 1), th=.06, gap=0, lift=.036, cut=.2, bevel=.016); studs(k, 'Yaw', q, [(.12, .5), (.54, .5)], .040, .020)
    hatch(k, 'Yaw', .14, (.06, .36, 1.225)); sight(k, 'Yaw', (-.25, .06, 1.24), 1.); k.box('lamp', 'Yaw', (.10, .012, .022), (.33, -.455, 1.03), (-42, 0, 0), bevel=.004, detail=False)
    # mantlet: trunnion drum, collar, cannon with twin recoil cylinders
    k.cyl('black_steel', 'Yaw', .20, .56, (0, -.50, .92), axis='X', bevel=.02, verts=18, detail=False)
    for s in (1, -1): k.cyl('gunmetal', 'Yaw', .15, .07, (s*.30, -.52, .92), axis='X', bevel=.018, verts=16, detail=False); stud(k, 'Yaw', [(s*.337, -.52, .92)], (s, 0, 0), .034)
    k.box('slate', 'Barrel', (.44, .26, .36), (0, -.70, .92), bevel=.07); k.box('gunmetal', 'Barrel', (.36, .10, .30), (0, -.86, .92), bevel=.04, detail=False); stud(k, 'Barrel', [(x*.15, -.834, .92+z*.11) for x in (1, -1) for z in (1, -1)], (0, -1, 0), .020)
    cannon(k, 'Barrel', 0, .92, -.86, -1.72, .098, brake=.27, sleeve=.40)
    for s in (1, -1): k.piston('Yaw', 'Barrel', (s*.13, -.42, 1.13), (s*.13, -1.04, 1.055), .034)
    k.box('black_steel', 'Barrel', (.36, .08, .12), (0, -1.05, 1.02), bevel=.02, detail=False)
    # engine deck at the back, tool box and spare hose on the left
    k.box('gunmetal', 'Yaw', (.72, .18, .30), (0, .87, .88), bevel=.05); k.louvre('Yaw', (.50, .20, .06), (.05, .965, .88), (0, 0, 180), n=4)
    box_lid(k, 'slate_dark', 'Yaw', (.34, .16, .16), (-.69, .30, .86), (0, 0, -90)); k.hose('Yaw', [(.30, .92, 1.0), (.46, .86, 1.06), (.44, .60, 1.11), (.30, .48, 1.17)], .026)

def Turret3(k):
    """long rail gun: capacitor banks on both flanks feed two armoured rails"""
    k.wide = .019; turret_base(k, 3); c = .98; S = [(.57, .50, .60, .14, .12), (.78, .60, .82, .16, .12), (.98, .59, .80, .16, .12), (1.24, .36, .50, .12, .24)]
    h = housing(k, S, skip={('F', 1), ('F', 2), ('B', 1), ('R', 1), ('L', 1)}, swap={('FL', 2): 'slate_dark'}); plate(k, 'slate', 'Yaw', sub_top(h, 0), th=.05, gap=.03, cut=.10, bevel=.02); plate(k, 'slate_dark', 'Yaw', sub_top(h, 1), th=.05, gap=.03, cut=.10, bevel=.018)
    q = h.f('F', 2); plate(k, 'slate', 'Yaw', sub(q, 0, .24), th=.055, bevel=.018); plate(k, 'slate', 'Yaw', sub(q, .76, 1), th=.055, bevel=.018); plate(k, 'gunmetal', 'Yaw', sub(q, .24, .76, .5, 1), th=.05, bevel=.014, detail=False)
    for s in (1, -1):        # capacitor drums between end caps
        for j, y in enumerate((-.22, .06, .34)):
            k.cyl('gunmetal', 'Yaw', .095, .30, (s*.64, y+.06, .885), bevel=.016, verts=14, detail=False)
            for z in (.79, .885, .98): clamp_ring(k, 'Yaw', .095, .026, (s*.64, y+.06, z), 'Z', 'burnt' if z == .885 else 'black_steel')
            stud(k, 'Yaw', [(s*.64, y+.06, 1.045)], r=.028)
        k.box('slate', 'Yaw', (.20, .10, .30), (s*.655, -.29, .885), bevel=.03, detail=False); k.box('slate', 'Yaw', (.20, .10, .30), (s*.655, .54, .885), bevel=.03, detail=False)
        k.cables('Yaw', [(s*.64, .34, 1.05), (s*.60, .10, 1.10), (s*.50, -.30, 1.10), (s*.22, -.62, 1.13)], 3, .017, .020, seed=3+s)
    plate(k, 'deep_teal', 'Yaw', [Vector(p) for p in ((.765, -.12, .80), (.765, .34, .80), (.765, .34, .97), (.765, -.12, .97))], th=.03, gap=0, cut=.2, bevel=.010)
    mass(k, 'gunmetal', 'Yaw', [(.72, .40, .16, .08), (1.06, .40, .16, .08), (1.16, .32, .10, .06)], at=(0, 1.02), bevel=.035); k.louvre('Yaw', (.56, .22, .06), (0, 1.18, .90), (0, 0, 180), n=4)
    sight(k, 'Yaw', (.24, -.04, 1.27), 1.); hatch(k, 'Yaw', .13, (-.08, .46, 1.245))
    # gun: breech block, two layered rails, insulators, dim charge line
    k.box('gunmetal', 'Rails', (.50, .34, .42), (0, -.76, c), bevel=.06); k.box('slate_dark', 'Rails', (.42, .20, .07), (0, -.76, c+.23), bevel=.025, detail=False); stud(k, 'Rails', [(x*.16, y, c+.272) for x in (1, -1) for y in (-.69, -.83)], r=.018)
    for s in (1, -1):
        k.prism('gunmetal', 'Rails', [(-1.98, c-.09), (-1.90, c-.14), (-.86, c-.17), (-.86, c+.17), (-1.90, c+.12), (-1.98, c+.07)], .075, (s*.115, 0, 0), bevel=.012, axis='X', detail=False)
        for y0, y1, r in ((-.96, -1.30, 'slate'), (-1.33, -1.62, 'slate' if s > 0 else 'slate_dark'), (-1.65, -1.88, 'slate')):
            k.prism(r, 'Rails', [(y1, c-.115), (y1+.03, c-.150), (y0-.03, c-.165), (y0, c-.13), (y0, c+.13), (y0-.03, c+.165), (y1+.03, c+.145), (y1, c+.11)], .05, (s*.182, 0, 0), bevel=.014, axis='X')
        k.box('steel_worn', 'Rails', (.03, 1.04, .05), (s*.066, -1.42, c), bevel=.008, detail=False); k.piston('Yaw', 'Rails', (s*.19, -.46, c+.22), (s*.19, -1.02, c+.19), .030)
    for y in (-1.315, -1.635): k.box('black_steel', 'Rails', (.44, .055, .40), (0, y, c), bevel=.02, detail=False); stud(k, 'Rails', [(x*.16, y, c+.205) for x in (1, -1)], r=.016)
    k.box('char', 'Rails', (.10, .90, .10), (0, -1.36, c-.02), bevel=0, detail=False); k.box('lamp', 'Plasma', (.022, .34, .014), (0, -1.47, c+.036), bevel=0, detail=False)
def sub_top(h, i):
    t = h.top(); return [t[7], t[0], (t[0]+t[1])/2, (t[5]+t[4])/2, t[5], t[6]] if i == 0 else [(t[0]+t[1])/2, t[1], t[2], t[3], t[4], (t[5]+t[4])/2]

def Turret4(k):
    """siege turret: two short heavy cannons, ammunition shoulders, stepped roof"""
    k.wide = .0205; k.cheap = True; turret_base(k, 4); c = 1.04; S = [(.57, .54, .62, .16, .14), (.82, .62, .84, .18, .16), (1.10, .61, .82, .18, .16), (1.34, .44, .56, .14, .26)]
    h = housing(k, S, skip={('F', 1), ('F', 2), ('B', 1), ('R', 1), ('L', 1)}); plate(k, 'slate', 'Yaw', h.top(), th=.05, gap=.04, cut=0, bevel=.02)
    q = h.f('F', 2); plate(k, 'slate', 'Yaw', sub(q, 0, 1, .42, 1), th=.055, cut=.16, bevel=.018); studs(k, 'Yaw', q, [(.10, .72), (.90, .72)], .004, .022)
    R = [(1.33, .34, .32, .10), (1.44, .33, .31, .10), (1.52, .25, .23, .08)]; r = Hull(R, (0, .36)); r.core(k, 'black_steel', 'Core', .03)
    for f in FACE: plate(k, 'slate_dark', 'Core', r.f(f, 0), th=.04, gap=.016, cut=0, bevel=.010, detail=False); plate(k, 'deep_teal', 'Core', r.f(f, 1), th=.04, gap=.016, cut=0, bevel=.010, detail=False)
    hatch(k, 'Core', .15, (0, .36, 1.525)); sight(k, 'Yaw', (.30, -.10, 1.38), 1.1); k.tube('black_steel', 'Yaw', [(-.34, .62, 1.30), (-.36, .66, 1.55), (-.40, .74, 1.78)], .012)
    for s in (1, -1):
        B = 'Gun_L' if s > 0 else 'Gun_R'; P = Hull([(.70, .15, .48, .06), (.78, .19, .54, .08), (1.14, .19, .54, .08), (1.30, .10, .40, .05)], (s*.79, .16)); P.core(k, 'black_steel', B, .035)
        for f in FACE:
            for i in range(3):
                if f == ('R' if s > 0 else 'L') and i == 1: continue
                if len(f) == 2 and i == 0: continue
                plate(k, ('slate', 'slate_dark')[i == 0], B, P.f(f, i), th=.045, gap=.022, cut=.04 if len(f) == 2 else .12, bevel=.014, detail=len(f) == 1)
        q = P.f('R' if s > 0 else 'L', 1); plate(k, 'slate', B, sub(q, 0, .40), th=.045, gap=.022, bevel=.014); m = on(q, .70, .5); k.louvre(B, (.50, .26, .06), (m.x-s*.01, m.y, m.z), (0, 0, 90 if s > 0 else -90), n=5)
        # cradle and cannon
        k.box('gunmetal', 'Lance', (.36, .34, .38), (s*.24, -.78, c), bevel=.06); k.box('slate', 'Lance', (.30, .24, .07), (s*.24, -.78, c+.21), bevel=.025, detail=False); stud(k, 'Lance', [(s*.24+x*.10, -.952, c+z*.12) for x in (1, -1) for z in (1, -1)], (0, -1, 0), .020)
        cannon(k, 'Lance', s*.24, c, -.94, -1.46, .108, brake=.23, sleeve=.44, rings=2); k.piston('Yaw', 'Lance', (s*.24, -.52, c+.33), (s*.24, -1.12, c+.20), .036)
        k.cyl('black_steel', 'Yaw', .17, .10, (s*.49, -.62, c), axis='X', bevel=.02, verts=16, detail=False); stud(k, 'Yaw', [(s*.545, -.62, c)], (s, 0, 0), .040)
        chain(k, 'burnt', 'Yaw', [(s*.74, -.36, 1.10), (s*.72, -.58, 1.20), (s*.56, -.74, 1.24), (s*.40, -.78, 1.20)], 9, (.13, .036))
    k.box('black_steel', 'Lance', (.62, .10, .16), (0, -1.02, c-.02), bevel=.025, detail=False); k.box('lamp', 'Plasma', (.12, .012, .022), (0, h.p(2, 6).y-.03, 1.135), (-45, 0, 0), bevel=.004, detail=False)
    mass(k, 'gunmetal', 'Halo', [(.80, .52, .18, .08), (1.20, .50, .17, .08), (1.32, .40, .10, .06)], at=(0, 1.10), bevel=.04); k.louvre('Halo', (.60, .28, .07), (-.10, 1.285, 1.00), (0, 0, 180), n=5)
    k.hose('Halo', [(.34, 1.26, .92), (.46, 1.30, 1.02), (.44, 1.18, 1.24), (.30, .98, 1.30)], .030); k.hose('Halo', [(.40, 1.24, .88), (.56, 1.26, 1.02), (.52, 1.12, 1.24), (.38, .94, 1.28)], .024)

FEET = {'Foot%d' % i: ((.8*cos(radians(45+90*i)), .8*sin(radians(45+90*i)), .05), 'Root') for i in range(4)}
def pair(n, p, par): return {n+'_L': (p, par), n+'_R': ((-p[0], p[1], p[2]), par)}
def turret_bones(muzzle, **b): return {'Root': ((0, 0, 0), None), 'Yaw': ((0, 0, PIVOT), 'Root'), 'Glow': ((0, 0, PIVOT), 'Root'), **FEET, **b, 'Muzzle': (muzzle, 'Yaw')}

# ------------------------------------------------------------------ generators
def gen_base(k):
    """heavy skid: dark tub, plated rim, tie-down corners, tread deck"""
    R = [(.10, 1.80, 1.80, .46), (.28, 1.76, 1.76, .45), (.38, 1.62, 1.62, .42)]; h = Hull(R)
    mass(k, 'char', 'Root', [(0, 1.86, 1.86, .46), (.12, 1.86, 1.86, .46)], bevel=.03, detail=False); h.core(k, 'black_steel', 'Root', .05)
    for f in 'RBLF':
        for a, b in ((0, .30), (.30, .70), (.70, 1)): plate(k, 'slate_dark', 'Root', sub(h.f(f, 0), a, b), th=.06, cut=.10, bevel=.016); plate(k, 'gunmetal', 'Root', sub(h.f(f, 1), a, b), th=.05, cut=.10, bevel=.014, detail=False)
    for f in ('FR', 'FL', 'BR', 'BL'):
        q = h.f(f, 0); plate(k, 'slate', 'Root', q, th=.07, lift=.012, cut=.12, bevel=.020); plate(k, 'slate', 'Root', h.f(f, 1), th=.06, lift=.012, cut=.10, bevel=.016, detail=False); studs(k, 'Root', q, [(.14, .5), (.86, .5)], .016, .032)
    for i in spin(k, 4): plate(k, 'slate_dark', 'Root', [Vector(p) for p in ((-1.14, -1.60, .375), (1.14, -1.60, .375), (.94, -1.20, .375), (-.94, -1.20, .375))], th=.04, gap=.03, cut=.08, bevel=.012)
    for i in spin(k, 4, 45): plate(k, 'gunmetal', 'Root', [Vector(p) for p in ((1.98, -.26, .375), (1.98, .26, .375), (1.52, .30, .375), (1.52, -.30, .375))], th=.04, cut=.12, bevel=.012); k.tube('steel_worn', 'Root', [(1.78, -.10, .38), (1.80, -.08, .47), (1.80, .08, .47), (1.78, .10, .38)], .022, steps=2)
def rotor(k, z, r):
    """Contained turbine with a raised, three-fold rotating iris and fixed vanes."""
    tier=1 if z<1.3 else 2 if z<1.7 else 3
    top=z+.38+.105*tier
    k.lathe('black_steel','Cap',[(0,z-.12),(.73,z-.12),(.79,z+.06),(.72,z+.16),(.57,z+.20),(.50,top-.12),(.46,top-.06),(0,top-.06)],verts=40,detail=False)
    for i in range(tier+1):
        h=z+.17+i*(top-z-.27)/tier
        k.ring('lamp','Core',.566,.47,.042,(0,0,h),verts=40,bevel=.006,detail=False)
        k.ring('gunmetal','Core',.59,.47,.047,(0,0,h+.046),verts=40,bevel=.008,detail=False)
    for i in spin(k,8,22.5):
        shoulder=top-(.07 if i%2 else .20)
        k.prism('slate' if i%2 else 'slate_dark','Cap',[(.57,z+.04),(.86,z+.04),(.86,z+.16),(.72,shoulder),(.58,shoulder)],.235,(0,0,0),axis='Y',bevel=.024,detail=True)
        k.box('steel_worn','Cap',(.135,.20,.045),(.65,0,shoulder),bevel=.009,detail=False)
        k.box('amber','Cap',(.074,.105,.015),(.65,0,shoulder+.027),bevel=.003,detail=False)
    k.ring('black_steel','Ring1',.62,.21,.12,(0,0,top),verts=48,bevel=.018,detail=False)
    k.ring('lamp','Ring1',.54,.43,.021,(0,0,top+.066),verts=48,bevel=.005,detail=False)
    for i in range(3):
        a=120*i
        k.ring('steel_worn','Ring1',.62,.54,.08,(0,0,top+.05),verts=48,arc=(a+3,a+117),bevel=.011,detail=False)
        k.ring('slate','Ring1',.435,.285,.092,(0,0,top+.068),verts=48,arc=(a+5,a+115),bevel=.014,detail=True)
        with k.group(rot=(0,0,a)):
            k.box('gunmetal','Ring1',(.31,.085,.068),(.464,0,top+.10),bevel=.014,detail=False)
    k.cyl('gunmetal','Core',.27,.22,(0,0,top+.06),verts=16,bevel=.022,detail=False)
    k.cyl('lamp','Core',.207,.045,(0,0,top+.173),verts=16,bevel=.013,detail=False)
    k.cyl('black_steel','Core',.117,.046,(0,0,top+.19),verts=12,bevel=.01,detail=False)
def tanks(k, h=.24):
    """pressure bottles in bolted cradles, plumbed into the block"""
    for s in (1, -1):
        B = 'Tank_L' if s > 0 else 'Tank_R'; x = s*1.44; z = .40+h; e = .84
        k.lathe('deep_teal', B, [(0, -e), (h*.40, -e+.012), (h*.80, -e+.07), (h, -e+.19), (h, e-.19), (h*.80, e-.07), (h*.40, e-.012), (0, e)], (x, 0, z), axis='Y', verts=16, detail=False)
        for y in (-.44, .44):
            k.ring('gunmetal', B, h+.055, h-.02, .20, (x, y, z), axis='Y', bevel=.022, verts=22, detail=False); k.box('gunmetal', B, (h*2+.18, .24, .20), (x, y, .43), bevel=.03, detail=False)
            for d in (1, -1): k.box('steel_worn', B, (.05, .10, .12), (x+d*(h+.055), y, z), bevel=.012, detail=False); stud(k, B, [(x+d*(h+.055), y, z+.065)], r=.020)
        for y in (-1, 1): k.cyl('gunmetal', B, h*.34, .06, (x, y*(e+.01), z), axis='Y', bevel=.012, verts=14, detail=False)
        k.box('gunmetal', B, (.16, .20, .09), (x, 0, z+h+.02), bevel=.02, detail=False); k.cyl('steel_worn', B, .055, .03, (x, 0, z+h+.09), bevel=.008, verts=12, detail=False)
        for y in (-.07, .07)[:2 if s > 0 else 1]: k.hose('Root', [(x-s*.05, y, z+h+.02), (x-s*.20, y, z+h+.10), (s*1.10, y, z+h+.04), (s*.98, y, z+h-.06)], .034)
def block(k, rows, bone='Cap', role='slate', belt=None, skip=(), cols=3, swap={}):
    """the plated power block"""
    h = Hull(rows); h.core(k, 'black_steel', bone, .06, .03); n = len(rows)-1
    for f in FACE:
        for i in range(n):
            if (f, i) in skip: continue
            q = h.f(f, i); r = belt if belt and i < n-1 else role
            for j, (a, b) in enumerate(((0, 1),) if len(f) == 2 or cols == 1 else ((0, .5), (.5, 1)) if cols == 2 else ((0, .28), (.28, .72), (.72, 1))):
                plate(k, swap.get((f, i, j), r), bone, sub(q, a, b), th=.075, gap=.034, cut=.08 if len(f) == 2 else .10, bevel=.024, detail=True)
    q = h.top(); plate(k, 'gunmetal', bone, q, th=.06, gap=.05, cut=0, bevel=.02, detail=False); return h
def service(k, x, y, a=0):
    """control box with a lamp, conduit and a tool box: the side the crew works on"""
    with k.group(loc=(x, y, .38), rot=(0, 0, a)):
        k.box('gunmetal', 'Root', (.34, .22, .40), (0, 0, .20), bevel=.03, detail=False); k.box('slate_dark', 'Root', (.28, .04, .30), (0, -.115, .22), bevel=.014, detail=False); k.box('amber', 'Root', (.07, .014, .022), (.05, -.140, .30), bevel=.004, detail=False)
        for i in range(3): k.box('black_steel', 'Root', (.16, .014, .016), (-.02, -.140, .20-.045*i), bevel=.003, detail=False)
        stud(k, 'Root', [(-.10, -.135, .33)], (0, -1, 0), .014)

def Generator(k):
    """squat power block, bearing disc in the roof, two lying bottles"""
    gen_base(k); tanks(k); R = [(.34, 1.04, 1.34, .44), (.80, 1.02, 1.31, .44), (1.10, .88, .96, .36)]
    h = block(k, R, skip={('F', 0), ('B', 0)}, swap={('BL', 1, 0): 'slate_dark', ('F', 1, 2): 'slate_dark'}); rotor(k, 1.14, .56)
    for i in spin(k, 2): k.louvre('Cap', (1.02, .32, .10), (0, -1.32, .60), n=5); k.box('slate_dark', 'Cap', (1.18, .07, .08), (0, -1.335, .81), bevel=.02, detail=False)
    q = h.f('F', 1); k.box('lamp', 'Glow', (.30, .016, .028), on(q, .5, .16, .012), (-50, 0, 0), bevel=.005, detail=False); studs(k, 'Cap', q, [(.33, .82), (.67, .82), (.33, .18), (.67, .18)], .004, .026)
    service(k, 1.12, -1.42, 0); box_lid(k, 'slate_dark', 'Pylon1', (.44, .26, .24), (-1.12, 1.44, .52), (0, 0, 184))
    for i, (x, y) in enumerate(QUAD[:1]+QUAD[2:3]): mass(k, 'gunmetal', 'Pylon%d' % (0, 2)[i], [(.36, .20, .15, .06), (.52, .18, .13, .05)], at=(x*1.14, y*1.44), bevel=.03, detail=False); k.cyl('black_steel', 'Pylon%d' % (0, 2)[i], .07, .10, (x*1.14, y*1.44, .56), bevel=.014, verts=14, detail=False)
    k.hose('Root', [(-1.14, -1.44, .60), (-1.02, -1.42, .70), (-.90, -1.30, .72), (-.80, -1.16, .72)], .032); k.hose('Root', [(1.12, -1.30, .62), (1.10, -1.16, .74), (1.04, -1.02, .72), (.94, -.96, .72)], .028)

def radiator(k, bone, n, w, y0=1.02, y1=1.64, z1=1.02, frame='slate', mid=.12):
    """bank of cooling fins between two armoured end plates, header pipe on top"""
    k.box('char', bone, (w*2, y1-y0-.16, z1-.46), (0, -(y0+y1)/2+.02, .36+(z1-.46)/2), bevel=.01, detail=False)
    for i in range(n): x = -w+2*w*(i+.5)/n; k.prism('gunmetal', bone, [(-y1+.02, .37), (-y1+.04, z1-.24), (-y1+.22, z1-.05), (-y0, z1-.05), (-y0, .37)], w/n*.62, (x, 0, 0), bevel=.010, axis='X', detail=False)
    for s in (-1, 1):
        k.prism(frame, bone, [(-y1-.05, .35), (-y1-.03, z1-.20), (-y1+.20, z1+.05), (-y0+.02, z1+.05), (-y0+.02, .35)], .15, (s*(w+.09), 0, 0), bevel=.03, axis='X'); stud(k, bone, [(s*(w+.17), -y1+.16, .52), (s*(w+.17), -y1+.24, z1-.16)], (s, 0, 0), .026)
    k.tube('burnt', bone, [(-w-.02, -y1+.13, z1-.04), (w+.02, -y1+.13, z1-.04)], .036, smooth=False)

def Generator2(k):
    """taller block, radiator banks front and back"""
    gen_base(k); tanks(k, .26); R = [(.34, 1.03, 1.10, .38), (1.08, 1.01, 1.06, .38), (1.44, .88, .88, .33)]
    h = block(k, R, skip={('F', 0), ('B', 0)}, cols=2, swap={('BR', 1, 0): 'slate_dark', ('L', 1, 0): 'slate_dark'}); rotor(k, 1.48, .58)
    for i in spin(k, 2): radiator(k, 'Pylon%d' % i, 8, .66)
    q = h.f('F', 1); k.box('lamp', 'Glow', (.30, .016, .028), on(q, .5, .30, .014), (-64, 0, 0), bevel=.005, detail=False); studs(k, 'Cap', q, [(.12, .5), (.88, .5)], .004, .028)
    service(k, 1.20, -1.38, 0); box_lid(k, 'slate_dark', 'Root', (.40, .24, .22), (-1.22, 1.40, .50), (0, 0, 176)); k.hose('Root', [(1.20, -1.26, .66), (1.16, -1.10, .84), (1.08, -.96, .86), (.96, -.90, .84)], .030)
    k.cables('Root', [(-1.10, -1.44, .40), (-1.18, -1.20, .46), (-1.12, -.98, .60), (-1.0, -.84, .66)], 3, .022, .02, seed=4)

def Generator3(k):
    """the same block doubled: a second storey and four braced corner buttresses"""
    k.wide = .0245
    gen_base(k); tanks(k, .26); R = [(.34, 1.06, 1.16, .40), (1.14, 1.04, 1.14, .40), (1.40, .96, .98, .38)]
    block(k, R, role='slate_dark', skip={('F', 0), ('B', 0), ('FR', 0), ('FL', 0), ('BR', 0), ('BL', 0), ('FR', 1), ('FL', 1), ('BR', 1), ('BL', 1)}, cols=2)
    T = [(1.38, .92, .92, .37), (1.72, .90, .90, .36), (1.92, .80, .80, .32)]; h = block(k, T, cols=2, swap={('L', 1, 1): 'slate_dark'}); rotor(k, 1.96, .52)
    for i in spin(k, 2): radiator(k, 'Root', 6, .44, 1.10, 1.64, .92, 'gunmetal')
    for i in spin(k, 4, 45):
        P = 'Pylon%d' % i
        k.prism('black_steel', P, [(2.12, .32), (2.10, .80), (1.66, 1.36), (1.08, 1.64), (.94, 1.64), (.94, .32)], .46, bevel=.03, detail=False)
        O = [(2.20, .32), (2.18, .86), (1.72, 1.44), (1.12, 1.73), (.96, 1.75)]; w = .31
        for j, (a, b) in enumerate(zip(O, O[1:])):
            plate(k, 'slate' if (i, j) != (1, 1) else 'slate_dark', P, [Vector((a[0], -w, a[1])), Vector((a[0], w, a[1])), Vector((b[0], w, b[1])), Vector((b[0], -w, b[1]))], th=.08, gap=.03, cut=.12, bevel=.024, detail=j in (0, 1, 2))
        for s in (1, -1):
            q = [Vector((x, s*.255, z)) for x, z in ((2.06, .42), (2.04, .82), (1.62, 1.32), (1.14, 1.54), (1.14, .42))]; plate(k, 'slate_dark', P, q if s < 0 else q[::-1], th=.05, gap=.0, cut=.06, bevel=.016)
        q = [Vector((O[1][0], -w, O[1][1])), Vector((O[1][0], w, O[1][1])), Vector((O[2][0], w, O[2][1])), Vector((O[2][0], -w, O[2][1]))]
        plate(k, 'deep_teal', P, sub(q, .24, .76, .14, .86), th=.03, gap=0, lift=.022, cut=.18, bevel=.010, detail=False); studs(k, P, q, [(.10, .12), (.90, .12), (.10, .88), (.90, .88)], .004, .028)
        k.piston('Root', P, (1.34, .36, .44), (1.44, .32, 1.10), .042) if i % 2 else k.piston('Root', P, (1.34, -.36, .44), (1.44, -.32, 1.10), .042)
    k.box('lamp', 'Glow', (.30, .016, .028), (0, -.935, 1.50), bevel=.005, detail=False)
    service(k, .86, -1.46, 0); box_lid(k, 'slate_dark', 'Root', (.36, .22, .22), (-.88, 1.48, .50), (0, 0, 180)); k.cables('Root', [(.86, -1.36, .72), (.84, -1.24, .92), (.74, -1.14, 1.02), (.62, -1.06, 1.12)], 3, .022, .018, seed=8)

def gen_bones(z): return {'Root': ((0, 0, 0), None), 'Cap': ((0, 0, .4), 'Root'), 'Core': ((0, 0, z), 'Cap'), 'Ring1': ((0, 0, z), 'Cap'), 'Glow': ((0, 0, .9), 'Cap'), **pair('Tank', (1.48, 0, .6), 'Root'), **{'Pylon%d' % i: ((0, 0, .4), 'Root') for i in range(4)}}

MODELS = {
 'Wall': (Wall, 1024, wall_bones(.82)), 'Wall2': (Wall2, 1024, wall_bones(.88)), 'Wall3': (Wall3, 1024, wall_bones(.98, 'Node')), 'Wall4': (Wall4, 1024, wall_bones(1.10, 'Node', 'Field')),
 'Turret': (Turret, 2048, turret_bones((0, -1.34, .84), **pair('Barrel', (.15, -.42, .84), 'Yaw'))),
 'Turret2': (Turret2, 2048, turret_bones((0, -1.74, .92), Barrel=((0, -.60, .92), 'Yaw'))),
 'Turret3': (Turret3, 2048, turret_bones((0, -2.0, .98), Rails=((0, -.60, .98), 'Yaw'), Plasma=((0, -.95, .98), 'Rails'))),
 'Turret4': (Turret4, 2048, turret_bones((0, -1.48, 1.04), Lance=((0, -.70, 1.04), 'Yaw'), Plasma=((0, -.65, 1.2), 'Yaw'), Core=((0, .30, 1.32), 'Yaw'), Halo=((0, 1.10, .85), 'Yaw'), **pair('Gun', (.80, .10, .90), 'Yaw'))),
 'Generator': (Generator, 2048, gen_bones(1.16)), 'Generator2': (Generator2, 2048, gen_bones(1.50)), 'Generator3': (Generator3, 2048, gen_bones(1.98)),
}

# ------------------------------------------------------------------ clips
def clips(arm, name, bones):
    fam = name.rstrip('0123456789'); tier = int(name[len(fam):] or 1); G = SIZE[name[:3]]
    still = lambda P, t, f: None
    if fam == 'Wall':
        caps = [('Cap%d' % i, .34+.05*i, (0, 0, .35)) for i in range(4)]; top = [n for n in ('Node', 'Field') if n in bones]
        if tier >= 3: ac.action(arm, 'Idle', 60, still, loop=True)
        spawn(arm, [('Body', .04, (0, 0, -.9)), *caps, *[(n, .52+.06*i, (0, 0, .4)) for i, n in enumerate(top)]], G)
        death(arm, [('Body', (0, .01), .30, 5), *[('Cap%d' % i, (x*.34, y*.34), .30+.06*tier, 42+6*i) for i, (x, y) in enumerate(QUAD)], *[(n, (.10, -.16-.1*i), .40, 16) for i, n in enumerate(top)]], G); return
    if fam == 'Turret':
        kick = {1: .20, 2: .34, 3: .28, 4: .40}[tier]/G[1]; guns = {1: ['Barrel_L', 'Barrel_R'], 2: ['Barrel'], 3: ['Rails'], 4: ['Lance']}[tier]
        def attack(P, t, f):
            r = ac.curve(t, [(0, .55), (.12, 1, 'out'), (.30, .85, 'smooth'), (.86, 0, 'smooth'), (1, 0)])
            for g in guns: P.loc(g, 0, kick*r, 0)
            if tier == 2: P.rot('Barrel', -2*r, 0, 0)
        ac.action(arm, 'Idle', 90, still, loop=True); ac.action(arm, 'Attack', 12, attack)
        rest = [b for b in ('Gun_L', 'Gun_R', 'Core', 'Halo') if b in bones]
        feet = [('Foot%d' % i, .10+.04*i, (.5*cos(radians(45+90*i)), .5*sin(radians(45+90*i)), 0)) for i in range(4)]
        spawn(arm, [('Root', 0, (0, 0, -.55)), *feet, ('Yaw', .28, (0, 0, .55)), *[(b, .46+.03*i, (0, 0, .3)) for i, b in enumerate(rest)], *[(b, .56, (0, .6, 0)) for b in guns], *([('Plasma', .60, (0, 0, 0))] if 'Plasma' in bones else [])], G)
        death(arm, [('Yaw', (.26, .16), .26, 20), *[('Foot%d' % i, (.22*cos(radians(45+90*i)), .22*sin(radians(45+90*i))), .03, 16) for i in range(4)], *[(b, (.10 if b[-1] == 'L' else -.10, -.12), .12, 14) for b in guns+rest]], G); return
    def run(P, t, f): P.rot('Ring1', 0, 0, 120*t)          # three plates: 120 degrees closes the loop
    ac.action(arm, 'Idle', 300, run, loop=True); ac.action(arm, 'Work', 240, run, loop=True)
    n = 2 if tier == 2 else 4
    pyl = [('Pylon%d' % i, .26+.05*i, ((0, -.7+1.4*i, 0) if n == 2 else (.6*(1 if i in (0, 3) else -1), .6*(1 if i < 2 else -1), 0))) for i in range(n)]
    spawn(arm, [('Root', 0, (0, 0, -.45)), ('Cap', .10, (0, 0, -1.2)), ('Tank_L', .30, (.7, 0, 0)), ('Tank_R', .34, (-.7, 0, 0)), *pyl, ('Ring1', .54, (0, 0, .4)), ('Glow', .60, (0, 0, 0))], G)
    death(arm, [('Cap', (.05, -.10), .30+.10*tier, 5), ('Tank_L', (.24, -.05), .12, 12), ('Tank_R', (-.24, .05), .12, 12), *[(b, (d[0]*.45, d[1]*.45), .10, 14) for b, _, d in pyl], ('Ring1', (.16, .10), .06, 9)], G)

# kept for vehicles.py
def pop(t, a, b): return ac.curve(clamp((t-a)/(b-a)), [(0, .001), (1, 1, 'back')])
def slam(t, a, b): return ac.curve(clamp((t-a)/(b-a)), [(0, 0), (1, 1, 'in')])
def drop(t, h, t0=0., v=0., g=9.8, dur=1.2):
    """ballistic fall in metres after t0 (normalised), one small bounce, clamped at -h"""
    s = max(0., (t-t0)*dur); z = v*s-g*s*s/2
    if z > -h: return z
    q = (v*v+2*g*h)**.5; u = s-(v+q)/g; return -h+max(0., .22*q*u-g*u*u/2)

# MAIN
S = (__import__('tempfile').gettempdir().replace(chr(92),'/')+"/nightfall/scratchpad")
def build(name, clear=True):
    f = name[:3]; k = Kit(name, seed=7+list(MODELS).index(name), groove=.009 if f == 'Gen' else .007, scale=1.7 if f == 'Gen' else 1.25, wear=.55, clear=clear); MODELS[name][0](k); return k.build()
def to_plot(obj, G):
    """metres -> unit plot (the game multiplies it back); keeps the authored normals"""
    import numpy as np
    me = obj.data; n = np.empty(len(me.loops)*3, np.float32); me.corner_normals.foreach_get('vector', n)
    v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', v); me.vertices.foreach_set('co', (v.reshape(-1, 3)/np.array(G, np.float32)).ravel()); me.update()
    me.normals_split_custom_set(n.reshape(-1, 3).tolist())
def rig(obj, name):
    G = SIZE[name[:3]]; b = {n: (tuple(c/g for c, g in zip(h, G)), p) for n, (h, p) in MODELS[name][2].items()}
    arm = ac.rig(obj, {n: (h, (h[0], h[1], h[2]+.12), p) for n, (h, p) in b.items()}); clips(arm, name, b); return arm
def main(name, flags):
    import bpy, subprocess
    obj = build(name); tex = S+'/defence/out/Tex' if 'test' in flags else ac.TEX
    if 'bake' in flags:
        lock = lambda op: subprocess.run(['python', S+'/tools/lock.py', op, 'gpu', 'art-defence'], capture_output=True).returncode
        while lock('acquire'): pass
        try: ac.bake(obj, name, size=MODELS[name][1], samples=24, out=tex, ground=True)
        finally: lock('release')
    else: ac.finish(obj, name, tex)
    to_plot(obj, SIZE[name[:3]]); arm = rig(obj, name)
    if 'export' in flags and 'test' in flags: bpy.ops.wm.save_as_mainfile(filepath=S+f'/defence/out/{name}.blend', compress=True); ac.export_fbx(name, arm, obj, out=S+'/defence/out')
    elif 'export' in flags: ac.save('art-defence', name); ac.export_fbx(name, arm, obj)
    if 'shots' in flags:
        D = S+'/defence/shots/'; G = SIZE[name[:3]]; arm.scale = (G[0], G[1], G[2]); w = G[0]; h = obj.dimensions.z*G[2]
        for c in ('Spawn', 'Death'): ac.sheet(D+name+'_'+c+'.png', arm, c, 6, (0, 0, h*.4), w*2.1+h, 30, 40, 300, 300)
        ac.use(arm, 'Spawn', 30)
        ac.tiles(D+name+'_close.png', [((0, 0, h*.42), w*1.7+h*.8, az, el) for az, el in ((35, 28), (0, 55), (205, 35))], 640, 640, 3)
    if 'verify' in flags: ac.verify(name, out=S+'/defence/out' if 'test' in flags else ac.RES)
if __name__ == '__main__' and '--' in sys.argv:
    a = sys.argv[sys.argv.index('--')+1:]; main(a[0], a[1:])
