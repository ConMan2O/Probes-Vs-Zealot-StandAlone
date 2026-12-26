"""Orb: a floating ball with one large eye, armour petals that breathe and two rings that turn through clamps on its flanks."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from probe_kit import *
O = Vector((0, 0, .66)); R = .300; TILT = 14                          # centre, shell radius, how far the eye looks up
A, B, C = (.150, -.110, .430), (.255, -.255, .350), (.130, -.430, .330)
R1, R2 = .470, .395; T1, T2 = 30, -6                                  # ring radii and tilt: the large one rises over the eye, the small one stands like a collar
E0 = Matrix.Rotation(radians(-TILT), 3, 'X')
def at(th, ph, r): t, p = radians(th), radians(ph); return O+E0@(Vector((sin(t)*sin(p), -cos(t), sin(t)*cos(p)))*r)       # th from the eye axis, ph round it: 0 = top, 90 = +X
AX1 = Vector((0, sin(radians(-T1)), cos(radians(T1)))); AX2 = Vector((0, -cos(radians(T2)), sin(radians(T2))))
def bone(p, d, l=.1): return tuple(p), tuple(Vector(p)+Vector(d)*l)
EYE = at(0, 0, .13)
BONES = {'Root': ((0, 0, 0), (0, 0, .15), None), 'Body': (tuple(O), tuple(O+Vector((0, 0, .15))), 'Root'), 'Core': (tuple(O), tuple(O+Vector((0, .08, 0))), 'Body'), 'Chest': (tuple(O), tuple(O+Vector((0, -.1, 0))), 'Body', False), 'Eye': (tuple(EYE), tuple(at(0, 0, .30)), 'Body'), 'Muzzle': ((0, -.55, .34), (0, -.65, .32), 'Body', False),
 'Ring1': (*bone(O, AX1), 'Body'), 'Ring2': (*bone(O, AX2), 'Body'), 'PetalT': (*bone(at(84, 0, R), (0, 0, 1)), 'Body'), 'PetalD': (*bone(at(84, 180, R), (0, 0, -1)), 'Body'), 'PetalA_L': (*bone(at(84, 60, R), (1, 0, 0)), 'Body'), 'PetalB_L': (*bone(at(84, 120, R), (1, 0, 0)), 'Body'), 'Half_L': (*bone(O+Vector((.03, .1, 0)), (1, 0, 0)), 'Body'), **arm_bones(A, B, C, .95)}
hand = Arms(A, B, C)
def turn(P, b, ax, deg): P.q[b] = Matrix.Rotation(radians(deg), 3, ax)
def petals(P, o, wild=0):
    """o 0..1: every petal tips outward about its rear edge and lifts a little"""
    for i, (b, ph) in enumerate((('PetalT', 0), ('PetalD', 180), ('PetalA_L', 60), ('PetalB_L', 120), ('PetalA_R', -60), ('PetalB_R', -120))):
        n = E0@Vector((sin(radians(ph)), 0, cos(radians(ph)))); hinge = (E0@Vector((0, -1, 0))).cross(n); k = o*(1+wild*sin(i*2.4)); P.q[b] = Matrix.Rotation(radians(15*k), 3, hinge); P.d[b] = n*.016*k
    P.loc('Half_L', .012*o, .010*o, 0); P.loc('Half_R', -.012*o, .010*o, 0)
def own(P, n, t, f, o, k):
    s = {'Idle': 120*t, 'Move': 120*t, 'Build': 120*t, 'Ride': 120*t, 'Hit': 60*k, 'Cast': 240*t*t*(3-2*t), 'Spawn': 360*(1-(1-t)**2), 'Death': 200*(1-(1-min(1, f/26))**2)}[n]
    petals(P, max(0, o), .7 if n == 'Death' else 0); turn(P, 'Ring1', AX1, s); turn(P, 'Ring2', AX2, -s)
    if n == 'Death':
        w = ac.curve(f, [(6, 0), (17, 1), (23, 1), (36, 1)]); P.q['Ring1'] = Matrix.Rotation(radians(-T1*.0+9*w), 3, 'Y')@P.q['Ring1']
def geo():
    dye(dict(bone='7d858b', bone_dark='4c545b', slate=('252d38', .30, '12161b', .7, .5, .35), slate_dark=('181d25', .32, '0d1014', .7, .5, .35), deep_teal=('475360', .25, '1a2027', .7, .45, .35), mark_teal='1c6f86'), ('28b8ff', 'e0f6ff'))
    k = Kit('Runner_Orb', seed=31, groove=.0040, scale=.62, wear=.50); k.centre = O
    def plate(role, bone, ph, dph, a, b, r=R, th=.024, gap=.0, cut=.10, lift=0, m=True, res=.036, detail=True):       # curved piece of the shell between two angles from the eye axis
        k.surface(role, bone, lambda u, v: at(a+(b-a)*v, ph+(u-.5)*dph, r), [(0, 1, 0, 1, None, lift, cut)], th=th, gap=gap, mirror=m, res=res, detail=detail)
    # inside: dark ball, glowing seam, ribs that show between the petals
    k.sphere('black_steel', 'Body', .245, O, seg=26); q = (E0@Vector((0, -1, 0))).to_track_quat('Z', 'Y').to_matrix().to_4x4(); q.translation = O
    k.stack.append(q)
    k.ring('gunmetal', 'Body', .268, .225, .030, (0, 0, .030), bevel=.005, verts=40); k.ring('soulglow', 'Core', .262, .235, .010, (0, 0, .008), bevel=0, verts=40, **N); k.ring('gunmetal', 'Body', .268, .225, .020, (0, 0, -.014), bevel=.004, verts=40)
    for i in range(12):
        with k.group(rot=(0, 0, 30*i+15)): k.box('gunmetal', 'Body', (.030, .018, .150), (.236, 0, .095), (0, -24, 0), .004, **N)
    # iris collar the eye turns in
    k.lathe('gunmetal', 'Body', [(.168, .180), (.186, .200), (.196, .232), (.186, .254), (.174, .254), (.166, .232)], verts=34); k.ring('steel_worn', 'Body', .187, .176, .010, (0, 0, .256), bevel=.002, verts=34, **N)
    for i in range(18):
        with k.group(rot=(0, 0, 20*i)): k.box('black_steel' if i%3 else 'steel_worn', 'Body', (.016, .014, .020), (.193, 0, .238), (0, 14, 0), .003, **N)
    for i in range(6):
        with k.group(rot=(0, 0, 60*i+30)): k.ribs('steel_worn', 'Body', [(.200, .02, .205), (.226, .03, .165), (.240, .02, .110)], .0065)
    k.stack.pop()
    # shell: six petals round the eye, each with a second plate; dark gloss behind, split down the middle
    for b, ph, m in (('PetalT', 0, False), ('PetalD', 180, False), ('PetalA_L', 60, True), ('PetalB_L', 120, True)):
        plate('slate', b, ph, 55, 41, 82, m=m, cut=.16); plate('deep_teal', b, ph, 47, 43.5, 80, R+.012, .014, m=m, cut=.13); plate('soulglow', b, ph, 1.6, 66, 77, R+.0155, .005, m=m, cut=0, detail=False)
        q = 1 if m else 0; plate('slate_dark', b, ph, 21, 50, 63, R+.0185, .007, m=m, cut=.16); plate('bone_dark', b, ph, 26, 78.6, 80.6, R+.0165, .006, m=m, cut=0, detail=False); k.bolts('steel_worn', b, [at(th, ph+x, R+.019) for th in (51.6, 61.4) for x in (-7.5, 7.5)], .0042, at(56, ph, 1)-O, mirror=m)
        for x in (-19, 19):
            for i in range(3): plate('black_steel', b, ph+x, 6, 51+4*i, 52.6+4*i, R+.0145, .006, m=m, cut=0, detail=False)
        n = at(80, ph, R-.02); k.box('gunmetal', b, (.050, .050, .026), n, bevel=.006, mirror=m)
    k.bolts('steel_worn', 'PetalA_L', [at(75, 60+x, R+.013) for x in (-17, 17)], .0065, at(75, 60, 1)-O, **M); k.bolts('steel_worn', 'PetalT', [at(75, x, R+.013) for x in (-17, 17)], .0065, at(75, 0, 1)-O)
    for ph, w in ((32, 58), (94, 58), (151, 50)): plate('slate', 'Half_L', ph, w, 97, 128, cut=.12); plate('slate_dark', 'Half_L', ph, w-3, 131, 158, cut=.14)
    plate('bone_dark', 'Half_L', 32, 34, 101, 124, R+.010, .012, cut=.2); plate('bone_dark', 'Half_L', 151, 30, 101, 124, R+.010, .012, cut=.2); plate('mark_teal', 'Half_L', 32, 4, 104, 121, R+.0135, .005, cut=0, detail=False)
    for i in range(4): plate('black_steel', 'Half_L', 32, 22, 135+5*i, 137.4+5*i, R+.005, .008, cut=0, detail=False)
    for ph, w in ((32, 46), (94, 46), (151, 40)):
        for x in (-w/2, w/2): k.bolts('steel_worn', 'Half_L', [at(99.5, ph+x, R+.002), at(125.5, ph+x, R+.002)], .0052, at(112, ph+x, 1)-O, **M)
    plate('slate_dark', 'Half_L', 94, 34, 101, 124, R+.010, .012, cut=.2); plate('steel_worn', 'Half_L', 94, 20, 106, 107, R+.013, .005, cut=0, detail=False); plate('steel_worn', 'Half_L', 94, 20, 118, 119, R+.013, .005, cut=0, detail=False); plate('mark_teal', 'Half_L', 151, 3, 104, 121, R+.0135, .005, cut=0, detail=False)
    for i in range(3): plate('black_steel', 'Half_L', 94, 22, 136+6*i, 138.6+6*i, R+.005, .008, cut=0, detail=False)
    for ph in (62, 122): p = at(129.5, ph, R-.006); k.box('gunmetal', 'Half_L', (.030, .030, .020), p, bevel=.004, **M)
    # two short aerials behind the crown
    for l, x in ((.17, .070), (.11, .095)): p = at(112, degrees(atan2(x, .27)), R+.004); k.cyl('gunmetal', 'Half_L', .012, .026, p, (18, 12, 0), .003, verts=12, **MN); k.tube('black_steel', 'Half_L', [p, p+Vector((.012, .030, l*.5)), p+Vector((.030, .075, l))], lambda t: .0042*(1-t*.6), verts=6, **M); k.sphere('soulglow', 'Half_L', .005, p+Vector((.030, .075, l)), seg=8, **MN)
    # rear jet
    q = (E0@Vector((0, 1, 0))).to_track_quat('Z', 'Y').to_matrix().to_4x4(); q.translation = O; k.stack.append(q); k.lathe('gunmetal', 'Body', [(.105, .240), (.112, .285), (.096, .305), (.080, .300), (.076, .262)], verts=26); k.cyl('soulglow', 'Body', .070, .008, (0, 0, .268), bevel=0, verts=22, **N)
    for i in range(3): k.box('black_steel', 'Body', (.165, .014, .024), (0, -.040+.040*i, .288), bevel=.003, **N)
    for i in range(10):
        with k.group(rot=(0, 0, 36*i)): k.box('burnt', 'Body', (.012, .022, .046), (.109, 0, .270), (0, 10, 0), .003, **N)
    k.ring('steel_worn', 'Body', .116, .104, .008, (0, 0, .250), bevel=.002, verts=32, **N)
    k.stack.pop()
    # eye: ball with one big lens
    q = (E0@Vector((0, 1, 0))).to_track_quat('Y', 'Z').to_matrix().to_4x4(); q.translation = EYE; k.stack.append(q)
    k.lathe('black_steel', 'Eye', [(0, .070), (.122, .080)]+[(.160*sin(radians(x)), .160*cos(radians(x))) for x in range(52, 180, 16)]+[(0, -.160)], rot=(180, 0, 0), verts=30, axis='Y'); k.lens('Eye', .106, (0, -.126, 0), depth=.55); k.ring('soulglow', 'Eye', .086, .078, .008, (0, -.128, 0), axis='Y', bevel=.001, verts=30, **N)
    for a in (45, 135, 225, 315):
        with k.group(rot=(0, a, 0)): k.box('steel_worn', 'Eye', (.030, .034, .012), (.0, -.126, .139), (0, 0, 0), .003, **N)
    for a in range(24):
        with k.group(rot=(0, 15*a, 0)): k.box('steel_worn' if a%6 == 0 else 'gunmetal', 'Eye', (.004, .010, .016 if a%6 == 0 else .010), (0, -.1405, .1235), bevel=.0008, **N)
    k.ring('slate_dark', 'Eye', .158, .146, .016, (0, -.066, 0), axis='Y', bevel=.003, verts=40); k.ring('soulglow', 'Eye', .1505, .1475, .004, (0, -.0785, 0), axis='Y', bevel=0, verts=40, **N)
    k.stack.pop()
    # flank hubs carry the ring clamps
    k.lathe('gunmetal', 'Body', [(.085, .235), (.092, .290), (.070, .325), (.050, .335), (.050, .505), (.040, .520)], O, verts=22, axis='X', **M); k.box('gunmetal', 'Body', (.060, .110, .072), (R2, 0, O.z), bevel=.012, **M); k.box('bone', 'Body', (.078, .130, .086), (R1+.002, 0, O.z), (-T1, 0, 0), .016, **M); k.box('soulglow', 'Body', (.006, .060, .012), (R1+.042, 0, O.z), (-T1, 0, 0), .001, **MN)
    k.bolts('steel_worn', 'Body', [(R1+.041, y, O.z+z) for y, z in ((-.030, .035), (.030, -.035))], .007, (1, 0, 0), **M)
    for i in range(8): a = radians(45*i); k.box('steel_worn', 'Body', (.034, .012, .012), (.300, .082*cos(a), O.z+.082*sin(a)), bevel=.002, **MN)
    k.ring('slate', 'Body', .062, .044, .040, (.430, 0, O.z), axis='X', bevel=.005, verts=26, **M); k.ring('steel_worn', 'Body', .058, .046, .010, (.360, 0, O.z), axis='X', bevel=.002, verts=26, **MN)
    for y in (-1, 1): k.ribs('steel_worn', 'Body', [(.285, y*.060, O.z-.040), (.340, y*.078, O.z-.046), (.385, y*.050, O.z-.030)], .0070, mirror=True)
    for b, ax, r, w, parts in (('Ring1', AX1, R1, .026, 3), ('Ring2', AX2, R2, .020, 3)):
        q = ax.to_track_quat('Z', 'Y').to_matrix().to_4x4(); q.translation = O; k.stack.append(q); k.ring('gunmetal', b, r+w/2, r-w/2, w*1.1, bevel=.004, verts=56)
        for i in range(parts):
            a = 120*i+30; k.ring('bone' if b == 'Ring1' else 'slate', b, r+w*.85, r-w*.7, w*1.75, bevel=.006, verts=56, arc=(a, a+72)); k.ring('mark_teal', b, r+w*.92, r-w*.2, w*.7, bevel=.001, verts=56, arc=(a+28, a+44), **N)
            for x in range(a+80, a+115, 4):         # open track between the covers, with a toothed inner edge
                with k.group(rot=(0, 0, x)): k.box('steel_worn', b, (w*.34, .0085, w*.8), (r-w*.55, 0, 0), bevel=.001, **N)
            with k.group(rot=(0, 0, a+96)): k.box('slate_dark', b, (w*1.35, .050, w*1.5), (r+w*.12, 0, 0), bevel=.004); k.cyl('soulglow', b, w*.20, w*1.62, (r+w*.12, 0, 0), bevel=0, verts=10, **N)
            for x in (a+10, a+62):
                with k.group(rot=(0, 0, x)):
                    for z in (-1, 1): k.cyl('steel_worn', b, w*.20, w*.12, (r+w*.05, 0, z*w*.90), bevel=.0008, verts=6, **N)
            for x in (a-3, a+75):
                with k.group(rot=(0, 0, x)): k.box('steel_worn', b, (w*1.5, .016, w*1.5), (r, 0, 0), bevel=.003, **N)
        k.stack.pop()
    # belly: lift plate and tool arms
    k.lathe('gunmetal', 'Body', [(.055, -.330), (.105, -.318), (.120, -.285), (.110, -.225)], O, verts=26); k.cyl('soulglow', 'Body', .046, .008, O+Vector((0, 0, -.333)), bevel=0, verts=20, **N); k.ring('black_steel', 'Body', .090, .060, .018, O+Vector((0, 0, -.330)), bevel=.004, verts=24, **N)
    for i in range(10): a = radians(36*i); k.box('slate_dark', 'Body', (.034, .008, .030), O+Vector((.112*cos(a), .112*sin(a), -.300)), (0, 0, 36*i), .002, **N)
    k.cyl('gunmetal', 'Body', .044, .09, (A[0]-.012, A[1]+.012, A[2]+.028), (0, 25, 0), bevel=.008, **M); arm(k, A, B, C, .95, 'bone', 'slate')
    return k.build()
if __name__ == '__main__': main('Runner_Orb', geo, BONES, hover(hand, own, lean=14, low=(-.215, 4, 13), ride=(0, .03, -.25), ridelean=-10, armfall=(12, -50)), (0, 5, 10, 15, 20, 25), (0, 0, .60), 2.5, (50, 20), (('slate', 'deep_teal'), ('bone', 'bone_dark'), ('gunmetal', 'black_steel', 'rubber', 'char', 'slate_dark'), ('mark_teal', 'burnt')))
