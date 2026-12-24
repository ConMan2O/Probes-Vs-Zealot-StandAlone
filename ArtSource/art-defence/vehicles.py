"""Nightfall probe vehicles: TransportTruck, TransportCar, TransportTrain (front -Y).
blender -b --factory-startup -P vehicles.py -- <Model> [draft|raw] [bake] [export] [shots] [verify]
Code spins every Wheel* bone (pivot height = radius) and bends Car1/Car2; clips leave those channels alone."""
import sys, math, os
sys.dont_write_bytecode = True
sys.path[:0] = [r"C:\Users\maker\Desktop\PvZStandAlone\ArtSource\art-common", r"C:\Users\maker\Desktop\PvZStandAlone\ArtSource\art-defence"]
import ac
from defence import spin, clamp, pop, ease, slam, drop
from math import sin, cos, pi, radians
from mathutils import Vector
from armour import *          # Kit, plates, studs, clamps: same field equipment as the defence set

# ------------------------------------------------------------------ parts
ac.CUSTOM['visor'] = lambda N, c: dict(color=ac.hexlin('0b1318'), metal=0., rough=.10, height=0.)
def _tyre(N, c):
    n = N.noise(c['local'], 9., 3, .6); return dict(color=N.mix(N.ramp(n, .45, .72), ac.hexlin('15171a'), ac.hexlin('201f1f')), metal=0., rough=.86, height=0.)
ac.CUSTOM['tyre'] = _tyre
def side_bone(b, s): return b[:-1]+'R' if s < 0 and b.endswith('_L') else b
def flank(k, role, bone, poly, hw, lift=0., **a):
    """plate on both flanks. poly [(y, z)] front low, up, over, back down; hw(z) = half width"""
    out = []
    for s in (1, -1):
        q = [Vector((s*hw(z), y, z)) for y, z in poly]; q = q[::-1] if s > 0 else q
        plate(k, role, side_bone(bone, s), q, lift=lift, **a); out.append(q)
    return out
def wedge(k, bone, prof, hw, skins, d=.022, th=.028, gap=.016, cut=.10, bevel=.006):
    """plated hull from a side profile: dark core, then one row of loose plates per profile segment.
    skins: per segment None or [(role, u0, u1), ...]; returns the segment quads for fittings"""
    cy = sum(p[0] for p in prof)/len(prof); cz = sum(p[1] for p in prof)/len(prof); V = []; n = len(prof); quads = []
    for s in (1, -1):
        for y, z in prof: v = Vector((cy-y, cz-z)).normalized()*d*1.4; V.append((s*(hw(z)-d), y+v.x, z+v.y))
    k.mesh('black_steel', bone, V, [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, i+n, (i+1) % n+n, (i+1) % n) for i in range(n)], bevel=0, detail=False)
    for (a, b), sk in zip(zip(prof, prof[1:]), skins):
        q = [Vector((-hw(a[1]), *a)), Vector((hw(a[1]), *a)), Vector((hw(b[1]), *b)), Vector((-hw(b[1]), *b))]; quads.append(q)
        for role, u0, u1 in sk or (): plate(k, role, bone, sub(q, u0, u1), th=th, gap=gap, cut=cut, bevel=bevel)
    return quads
def guard(k, role, bone, pts, x0, x1, th=.022, mirror=True, odd=None):
    """mudguard: a run of flat plates over the wheel, lipped on the outer edge"""
    for s in ((1, -1) if mirror else (1,)):
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            l, r = (x0, x1) if s > 0 else (-x1, -x0)
            plate(k, odd if odd and i == 1 and s < 0 else role, bone, [Vector((l, *a)), Vector((r, *a)), Vector((r, *b)), Vector((l, *b))], th=th, gap=.010, cut=.10, bevel=.004)
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        with k.along((x1-.006, a[0], a[1]-.022), (x1-.006, b[0], b[1]-.022)): k.box('gunmetal', bone, (.014, .034, math.dist(a, b)*.96), (0, 0, math.dist(a, b)/2), bevel=0, detail=False)
        if mirror:
            with k.along((-x1+.006, a[0], a[1]-.022), (-x1+.006, b[0], b[1]-.022)): k.box('gunmetal', bone, (.014, .034, math.dist(a, b)*.96), (0, 0, math.dist(a, b)/2), bevel=0, detail=False)
def boards(k, bone, ys, z0, z1, x0, x1, roles, th=.030):
    """bay side: separate armour boards on dark posts, bolted at the foot"""
    m = (z0+z1)/2; a = math.degrees(math.atan2(x1-x0, z1-z0))
    for s in (1, -1):
        b = side_bone(bone, s)
        k.box('black_steel', b, (.026, ys[-1]-ys[0]-.03, z1-z0-.03), (s*((x0+x1)/2-.036), (ys[0]+ys[-1])/2, m), (0, s*a, 0), bevel=0, detail=False)
        for i, (p, q) in enumerate(zip(ys, ys[1:])):
            poly = [Vector((s*x0, p, z0)), Vector((s*x1, p, z1)), Vector((s*x1, q, z1)), Vector((s*x0, q, z0))]; poly = poly[::-1] if s > 0 else poly
            r = roles[i % len(roles)]; r = r if isinstance(r, str) else r[s < 0]
            plate(k, r, b, poly, th=th, gap=.016, cut=(.16, .16, .16, .16), bevel=.007)
            for y in (p+.055, q-.055): stud(k, b, [(s*(x0+(x1-x0)*.13+.002), y, z0+(z1-z0)*.13)], (s, 0, -.1), .0085)
            k.box('gunmetal', b, (.030, .034, z1-z0+.05), (s*((x0+x1)/2-.046), q-.004, m), (0, s*a, 0), bevel=0, detail=False)
        k.tube('steel_worn', b, [(s*(x1-.02), ys[0]+.02, z1+.034), (s*(x1-.02), ys[-1]-.02, z1+.034)], .013, smooth=False)
        for y in ys[1:-1]+[ys[0]+.05, ys[-1]-.05]: k.box('gunmetal', b, (.020, .024, .05), (s*(x1-.022), y, z1+.012), bevel=0, detail=False)
def seat(k, i, x, y, z, yaw, s=1.):
    """yaw 0 = passenger looks to -Y. Bare jump seat: pan, split back, belt"""
    b = 'Seat%d' % i
    with k.group(loc=(x, y, z), rot=(0, 0, yaw), scale=s):
        k.box('black_steel', b, (.12, .12, .05), (0, 0, .012), bevel=0, detail=False)
        k.box('slate_dark', b, (.185, .175, .040), (0, 0, .056), bevel=.012, detail=False)
        for u in (-1, 1): k.box('slate_dark', b, (.084, .036, .17), (u*.047, .094, .150), (-10, 0, 0), bevel=.010, detail=False)
        k.box('gunmetal', b, (.17, .022, .20), (0, .118, .145), (-10, 0, 0), bevel=0, detail=False); k.box('char', b, (.10, .034, .036), (0, .112, .252), (-10, 0, 0), bevel=.008, detail=False)
        k.box('burnt', b, (.022, .185, .006), (.052, 0, .078), bevel=0, detail=False)
def perch(k, par, y, z, base):
    """turntable the commander rides on (bone SeatDriver); z = pivot, base = deck height"""
    with k.group(loc=(0, y+.10, 0)):          # the rider's mass sits behind its pivot
        h = z-.10-base
        if h > .06:
            k.cyl('gunmetal', par, .070, h, (0, 0, base+h/2), bevel=.006, verts=14); k.cyl('char', par, .125, .024, (0, 0, base+.012), bevel=.005, verts=16)
            for a in range(3):
                with k.group(rot=(0, 0, 120*a+30)): k.piston(par, par, (.112, 0, base+.02), (.080, 0, base+h*.86), .013)
            stud(k, par, [(.105*cos(radians(60*a)), .105*sin(radians(60*a)), base+.024) for a in range(6)], r=.008)
        b = 'SeatDriver'
        k.cyl('slate_dark', b, .150, .040, (0, 0, z-.082), bevel=.010, verts=22); k.ring('steel_worn', b, .156, .132, .016, (0, 0, z-.058), bevel=.004, verts=22)
        k.cyl('char', b, .128, .046, (0, 0, z-.034), bevel=.012, verts=20)
        k.box('slate', b, (.046, .19, .062), (.146, 0, z-.022), (0, 14, 0), bevel=.012, mirror=True); k.box('gunmetal', b, (.10, .030, .05), (0, .142, z-.028), bevel=.008)
def wheel(k, bone, x, y, r, w, lugs=14, solid=False):
    """run-flat tyre with chevron lugs, dished rim, bolted hub guard. solid = both wheels on one bone"""
    m = not solid
    with k.group(loc=(0, y, r)):
        for s in ((1, -1) if solid else (1,)):
            a = dict(axis='X', mirror=m, detail=False)
            k.lathe('tyre', bone, [(r*.60, -w*.46), (r*.90, -w*.50), (r*.965, -w*.36), (r*.965, w*.36), (r*.90, w*.50), (r*.60, w*.46)], (s*x, 0, 0), verts=18 if solid else 24, bevel=0, **a)
            for i in range(lugs):
                t = 2*pi*i/lugs+(.0 if i % 2 else .02); o = w*.23*(1 if i % 2 else -1)
                k.box('tyre', bone, (w*.50, r*.20, r*.10), (s*(x+o), r*.955*sin(t), r*.955*cos(t)), (-math.degrees(t), 0, 14*(1 if i % 2 else -1)), bevel=0, mirror=m, detail=False)
            k.ring('gunmetal', bone, r*.66, r*.47, w*.96, (s*x, 0, 0), bevel=0 if solid else .006, verts=18 if solid else 22, **a); k.cyl('char', bone, r*.50, w*.70, (s*x, 0, 0), bevel=0, verts=14, **a)
            k.lathe('slate', bone, [(0, 0), (r*.40, 0), (r*.40, w*.12), (r*.24, w*.24), (0, w*.24)], (s*(x+w*.32), 0, 0), rot=(0, 0, 0) if s > 0 else (0, 0, 180), verts=18, bevel=0, **a)
            for i in range(0 if solid else 6):
                t = 2*pi*i/6+.3; k.cyl('steel_worn', bone, r*.055, .014, (s*(x+w*.35), r*.325*sin(t), r*.325*cos(t)), verts=6, bevel=0, **a); t += .52
                k.box('gunmetal', bone, (w*.30, r*.10, r*.24), (s*(x+w*.24), r*.44*sin(t), r*.44*cos(t)), (-math.degrees(t), 0, 0), bevel=0, mirror=m, detail=False)
            k.cyl('steel_worn', bone, r*.12, .03, (s*(x+w*.58), 0, 0), bevel=.004, verts=10, **a)
def drive(k, bone, core, y, z, r, lamp='lamp'):
    """Blink drive in the tail: clamped housing outside, six vanes and one dim eye turning inside (60 degree symmetry)"""
    k.ring('slate_dark', bone, r, r*.80, .10, (0, y, z), bevel=.012, verts=26, axis='Y'); k.cyl('black_steel', bone, r*.84, .05, (0, y-.045, z), bevel=0, verts=20, axis='Y', detail=False)
    for a in (35, 90, 145, 215, 270, 325):
        with k.group(loc=(0, y, z), rot=(0, a, 0)): k.box('gunmetal', bone, (r*.26, .125, r*.24), (0, 0, r*.94), bevel=.008); stud(k, bone, [(0, .064, r*.95)], (0, 1, 0), .009)
    k.cyl('gunmetal', core, r*.50, .08, (0, y, z), bevel=.012, verts=18, axis='Y'); k.ring('steel_worn', core, r*.36, r*.24, .10, (0, y, z), bevel=.006, verts=18, axis='Y'); k.cyl(lamp, core, r*.17, .09, (0, y, z), bevel=0, verts=12, axis='Y', detail=False)
    for i in range(6):
        with k.group(loc=(0, y, z), rot=(0, i*60, 0)): k.box('steel_worn' if i % 3 == 0 and False else 'gunmetal', core, (r*.12, .060, r*.30), (0, 0, r*.61), (0, 0, 24), bevel=.004, detail=False)
def lamp_box(k, bone, lb, loc, w=.10, role='lamp', back=False):
    x, y, z = loc; f = 1 if back else -1
    k.box('char', bone, (w, .05, .052), (x, y, z), bevel=.008, mirror=True, detail=False); k.box(role, lb, (w*.50, .012, .014), (x, y+f*.024, z), bevel=0, mirror=True, detail=False); k.box('gunmetal', bone, (w*1.12, .064, .012), (x, y+f*.006, z+.032), bevel=0, mirror=True, detail=False)

# ------------------------------------------------------------------ Transport Truck: armoured six-wheel hauler
WY = (-.74, .30, .78)
def TransportTruck(k):
    r = .225
    for i, y in enumerate(WY):
        wheel(k, 'Wheel%d_L' % i, .49, y, r, .20)
        k.cyl('black_steel', 'Hubs', .042, .80, (0, y, r), verts=10, axis='X'); k.lathe('gunmetal', 'Hubs', [(0, -.12), (.07, -.10), (.095, 0), (.07, .10), (0, .12)], (0, y, r), axis='X', verts=16, bevel=0)
        k.piston('Hubs', 'Body', (.33, y+.05, r+.02), (.30, y+.11, .52), .022, mirror=True)
    # ladder chassis, tanks, lockers
    k.box('black_steel', 'Body', (.46, 2.06, .13), (0, 0, .36), bevel=.012); k.box('gunmetal', 'Body', (.055, 2.12, .11), (.265, .01, .40), bevel=.010, mirror=True)
    for s, y0, n in ((1, -.42, 3), (-1, -.42, 2)):
        k.lathe('deep_teal' if s > 0 else 'slate_dark', 'Body', [(0, 0), (.055, .006), (.088, .035), (.092, .06), (.092, .33), (.088, .355), (.055, .384), (0, .39)], (.42*s, y0, .36), axis='Y', rot=(0, 0, 0), verts=18, bevel=0) if s > 0 else box_lid(k, 'slate_dark', 'Body', (.18, .36, .20), (-.43, -.22, .37), (0, 0, -90) if False else (0, 0, 0))
    for y in (-.36, -.10): clamp_ring(k, 'Body', .092, .030, (.42, y, .36))
    k.hose('Body', [(.40, -.43, .36), (.36, -.50, .37), (.28, -.50, .42), (.20, -.46, .42)], .012)
    # cab: plated wedge with a slit windscreen
    hw = lambda z: .425 if z < .74 else .425-(z-.74)*.26
    P = [(-1.10, .37), (-1.16, .55), (-1.05, .73), (-.90, .79), (-.735, 1.03), (-.47, 1.065), (-.455, .37)]
    Q = wedge(k, 'Cab', P, hw, [[('slate_dark', 0, 1)], [('slate', 0, .24), ('slate', .76, 1)], [('slate', 0, .47), ('slate', .53, 1)], [('slate_dark', 0, 1)], None, [('slate_dark', 0, 1)]])
    q = Q[1]; n = normal(q); k.louvre('Cab', (.40, .185, .05), on(q, .5, .5, .010), (-31, 0, 0), n=5)
    studs(k, 'Cab', Q[2], [(.06, .5), (.94, .5), (.43, .5), (.57, .5)], .003, .009)
    q = Q[3]; plate(k, 'char', 'Cab', sub(q, .06, .94, .34, .86), th=.02, gap=0, lift=.008, cut=.16, bevel=.003, detail=False)
    for a, b in ((.10, .475), (.525, .90)): plate(k, 'visor', 'Cab', sub(q, a, b, .46, .76), th=.02, gap=0, lift=.014, cut=.12, bevel=0, detail=False)
    plate(k, 'slate', 'Cab', sub(q, .03, .97, .80, 1.06), th=.05, gap=0, lift=.036, cut=.12, bevel=.006)          # brow over the glass
    flank(k, 'slate', 'Cab', [(-1.09, .39), (-1.14, .55), (-1.04, .715), (-.885, .74), (-.80, .74), (-.80, .56), (-.86, .56), (-.98, .50), (-1.02, .39)], hw, th=.026, gap=.010, cut=.08, bevel=.005)
    f = flank(k, 'slate', 'Cab', [(-.785, .60), (-.785, .93), (-.725, 1.01), (-.485, 1.04), (-.475, .60)], hw, lift=.008, th=.034, gap=.010, cut=.10, bevel=.006)
    flank(k, 'visor', 'Cab', [(-.735, .83), (-.735, .93), (-.69, .965), (-.52, .985), (-.52, .83)], hw, lift=.013, th=.01, gap=0, cut=.10, bevel=0, detail=False)
    k.box('steel_worn', 'Cab', (.014, .075, .016), (.440, -.55, .72), bevel=.003, mirror=True, detail=False); k.box('gunmetal', 'Cab', (.022, .035, .05), (.434, -.495, .70), bevel=.004, mirror=True, detail=False)
    for z in (.67, .90): k.cyl('gunmetal', 'Cab', .013, .06, (.428 if z < .8 else .392, -.792, z), verts=8, mirror=True)
    k.box('gunmetal', 'Cab', (.05, .15, .024), (.47, -.60, .47), bevel=.004, mirror=True)
    # roof: plate, hatch, one sensor, two lamps
    plate(k, 'slate', 'Roof', [Vector((-.32, -.735, 1.072)), Vector((.32, -.735, 1.072)), Vector((.32, -.47, 1.10)), Vector((-.32, -.47, 1.10))], th=.04, gap=0, cut=.18, bevel=.010)
    k.cyl('slate_dark', 'Roof', .098, .030, (-.12, -.60, 1.104), (6, 0, 0), bevel=.008, verts=18); k.box('steel_worn', 'Roof', (.020, .09, .014), (-.12, -.60, 1.127), (6, 0, 28), bevel=.003, detail=False)
    k.box('gunmetal', 'Roof', (.13, .10, .07), (.17, -.63, 1.13), bevel=.010); eye(k, 'Roof', .024, (.17, -.692, 1.135)); k.tube('gunmetal', 'Roof', [(.28, -.50, 1.09), (.28, -.49, 1.24), (.285, -.47, 1.36)], .006)
    lamp_box(k, 'Roof', 'Lights', (.235, -.745, 1.078), .11)
    # bumper: beam, winch, tow hooks, bull bar
    k.box('slate_dark', 'Body', (.98, .10, .12), (0, -1.15, .325), bevel=.018); k.box('gunmetal', 'Body', (.34, .05, .085), (0, -1.205, .325), bevel=.008); k.cyl('steel_worn', 'Body', .026, .26, (0, -1.222, .325), verts=10, axis='X')
    k.box('burnt', 'Body', (.06, .05, .05), (.27, -1.215, .315), bevel=.010, mirror=True); k.tube('gunmetal', 'Body', [(.33, -1.19, .36), (.33, -1.225, .50), (.31, -1.20, .64), (-.31, -1.20, .64), (-.33, -1.225, .50), (-.33, -1.19, .36)], .018, steps=2)
    lamp_box(k, 'Cab', 'Lights', (.345, -1.165, .565), .11)
    # mudguards
    guard(k, 'slate', 'Body', [(-1.03, .42), (-.955, .535), (-.80, .575), (-.66, .575), (-.51, .52), (-.45, .42)], .415, .615, odd='deep_teal'); guard(k, 'slate_dark', 'Body', [(.02, .44), (.09, .52), (.32, .54), (.54, .505), (.76, .54), (.99, .52), (1.06, .44)], .40, .610)
    # bay
    k.box('char', 'Body', (1.02, 1.36, .06), (0, .28, .570), bevel=.006)
    for i in range(4): k.box('slate_dark', 'Body', (.40, .315, .014), (0, -.225+i*.335, .604), bevel=.004); stud(k, 'Body', [(x, -.225+i*.335+y, .612) for x in (-.17, .17) for y in (-.125, .125)], r=.007)
    boards(k, 'Side_L', [-.36, .055, .47, .90], .575, .845, .555, .600, ['slate', ('slate_dark', 'deep_teal'), 'slate'])
    k.box('lamp', 'Side_L', (.008, .07, .010), (.606, .262, .80), (0, 9, 0), bevel=0, mirror=True, detail=False)
    k.box('gunmetal', 'Body', (1.04, .045, .34), (0, -.415, .74), bevel=.008); plate(k, 'slate_dark', 'Body', [Vector((x, -.388, z)) for x, z in ((.44, .62), (-.44, .62), (-.44, .89), (.44, .89))], th=.02, gap=0, cut=.10, bevel=.005)
    for i in range(5):
        for s in (0, 1): seat(k, i*2+s, (.375 if s else -.375), -.24+i*.255, .60, 90 if s == 0 else -90, .95)
    perch(k, 'Body', -.12, .95, .60)
    # roll hoop, one stout stanchion per side, shoulder rail
    k.tube('gunmetal', 'Cage', [(.52, -.38, .84), (.515, -.38, 1.08), (.42, -.38, 1.19), (-.42, -.38, 1.19), (-.515, -.38, 1.08), (-.52, -.38, .84)], .028, steps=2)
    k.box('slate', 'Cage', (.50, .05, .055), (0, -.385, 1.20), bevel=.012); k.tube('gunmetal', 'Cage', [(.555, -.36, 1.02), (.572, .88, 1.02), (.572, .915, .98), (.572, .92, .86)], .017, steps=2, mirror=True); k.tube('gunmetal', 'Cage', [(.572, .27, .85), (.572, .27, 1.02)], .015, smooth=False, mirror=True)
    for y in (-.36, .27): clamp_ring(k, 'Cage', .019, .05, (.560 if y < 0 else .565, y+.02, 1.02), mirror=True)
    # exhausts
    k.cyl('burnt', 'Exhaust', .042, .42, (.455, -.50, .96), bevel=.006, verts=14, mirror=True); k.ring('gunmetal', 'Exhaust', .050, .034, .05, (.455, -.50, 1.18), bevel=.004, mirror=True); k.cyl('char', 'Exhaust', .034, .02, (.455, -.50, 1.175), bevel=0, verts=10, mirror=True, detail=False)
    k.cyl('gunmetal', 'Body', .060, .24, (.455, -.50, .80), bevel=.008, verts=12, mirror=True)
    for z in (.74, .88): clamp_ring(k, 'Body', .060, .022, (.455, -.50, z), 'Z', mirror=True)
    # tail: drive between two armoured posts
    k.box('char', 'Body', (.80, .14, .44), (0, 1.02, .66), bevel=.012)
    for s in (1, -1):
        H = Hull([(.46, .085, .10, .03), (.80, .085, .115, .03), (1.02, .070, .085, .03)], (s*.47, 1.05)); H.core(k, 'black_steel', 'Body', .012, 0)
        for i in (0, 1):
            for g in ('B', 'R' if s > 0 else 'L'): plate(k, 'slate' if i else 'slate_dark', 'Body', H.f(g, i), th=.02, gap=.012, cut=.12, bevel=.005)
        plate(k, 'slate', 'Body', H.top(), th=.02, gap=.01, cut=0, bevel=.005)
    drive(k, 'Body', 'Core', 1.10, .70, .265)
    k.box('slate', 'Body', (.52, .12, .055), (0, 1.045, .975), bevel=.012); k.hose('Body', [(.30, .96, .96), (.33, 1.06, .98), (.33, 1.13, .90), (.26, 1.12, .80)], .013); k.hose('Body', [(.26, .96, .95), (.27, 1.08, .97), (.27, 1.14, .92), (.21, 1.13, .86)], .013)
    lamp_box(k, 'Body', 'Lights', (.34, 1.115, .475), .10, 'amber', True); k.box('gunmetal', 'Body', (.14, .10, .07), (0, 1.11, .38), bevel=.010)

# ------------------------------------------------------------------ Passenger Car: light hover scout, X silhouette
PODS = ((1, -.56), (-1, -.56), (1, .60), (-1, .60))
CARSEATS = ((-.14, .11, .31), (.14, .11, .31), (-.14, .41, .45), (.14, .41, .45))        # miners; the player rides SeatDriver
def TransportCar(k):
    for i, (s, y) in enumerate(PODS):
        b = 'Drive%d' % i; o = 1 if y > 0 else -1
        with k.group(loc=(.315*s, y, .24), rot=(0, 9*s, 0)):
            k.ring('black_steel', b, .176, .146, .125, bevel=.006, verts=26); k.ring('gunmetal', b, .150, .134, .10, bevel=.004, verts=26)
            for j in range(6):          # shroud: six armour segments with gaps, one repainted
                k.ring('deep_teal' if (i, j) == (2, 1) else 'slate' if j % 2 == 0 else 'slate_dark', b, .192, .168, .085, (0, 0, .012), bevel=.007, verts=30, arc=(60*j+4, 60*j+56))
            stud(k, b, [(.180*cos(radians(60*j)), .180*sin(radians(60*j)), .052) for j in range(6)], r=.008)
            for j in range(3):
                with k.group(rot=(0, 0, 60*j+15)): k.box('gunmetal', b, (.29, .012, .018), (0, 0, .052), bevel=0, detail=False)
            k.cyl('slate_dark', b, .036, .034, (0, 0, .056), bevel=.006, verts=12)
            k.ring('seam', 'Glow%d' % i, .132, .085, .012, (0, 0, -.040), bevel=0, verts=20, detail=False); k.cyl('char', 'Glow%d' % i, .085, .010, (0, 0, -.044), bevel=0, verts=14, detail=False)
            for j in spin(k, 8): k.box('steel_worn', 'Fan%d' % i, (.092, .040, .007), (.078, 0, .012), (26, 0, 0), bevel=0, detail=False)
            k.cyl('gunmetal', 'Fan%d' % i, .034, .06, (0, 0, .010), bevel=.006, verts=12)
        k.prism('gunmetal', 'Body', [(-.05, -.035), (.05, -.035), (.035, .035), (-.035, .035)], .15, (.165*s, y*.93, .235), axis='X', bevel=.008); k.piston('Body', b, (.17*s, y*.93-o*.11, .30), (.235*s, y-o*.135, .27), .015)
        k.hose('Body', [(.11*s, y*.93+o*.02, .275), (.16*s, y*.95+o*.04, .32), (.21*s, y+o*.03, .30)], .009)
    k.box('black_steel', 'Body', (.46, 1.06, .07), (0, .03, .18), bevel=.012); k.box('gunmetal', 'Body', (.06, 1.0, .05), (.13, .03, .135), bevel=.008, mirror=True)
    # nose: split wedge with a cut chin
    hw = lambda z: .150-(z-.16)*.12
    P = [(-.70, .150), (-.835, .20), (-.825, .262), (-.60, .365), (-.40, .430), (-.335, .42), (-.335, .155)]
    Q = wedge(k, 'Nose', P, hw, [None, [('gunmetal', 0, 1)], [('slate', 0, .47), ('slate', .53, 1)], [('slate_dark', 0, .30), ('slate_dark', .70, 1)], None, None], gap=.010, th=.02, bevel=.005)
    flank(k, 'slate', 'Nose', [(-.80, .20), (-.80, .262), (-.60, .345), (-.60, .165), (-.69, .165)], hw, th=.02, gap=.008, cut=.08, bevel=.004); flank(k, 'slate_dark', 'Nose', [(-.59, .165), (-.59, .35), (-.40, .41), (-.345, .405), (-.345, .165)], hw, th=.02, gap=.008, cut=.08, bevel=.004)
    q = Q[3]; k.louvre('Nose', (.095, .17, .03), on(q, .5, .5, .004), (-72, 0, 0), n=5); studs(k, 'Nose', Q[2], [(.08, .15), (.92, .15), (.08, .85), (.92, .85)], .003, .0075)
    lamp_box(k, 'Nose', 'Lights', (.075, -.838, .232), .075)
    k.tube('gunmetal', 'Nose', [(.13, -.80, .175), (.12, -.875, .185), (-.12, -.875, .185), (-.13, -.80, .175)], .012, steps=2)
    # sills: plates over a dark beam
    prof = [(-.41, .165), (-.41, .36), (-.33, .415), (.34, .415), (.44, .34), (.44, .165)]
    for s in (1, -1):
        with k.group(loc=(.288*s, 0, 0)): wedge(k, 'Body', prof, lambda z: .040, [[('slate', 0, 1)], [('slate', 0, 1)], None, [('slate', 0, 1)], [('slate_dark', 0, 1)]], d=.008, th=.014, gap=.006, bevel=.004)
        for a, b, role in ((-.33, -.02, 'slate'), (-.01, .34, 'slate_dark' if s > 0 else 'slate')): plate(k, role, 'Body', [Vector((.288*s+u, y, .418)) for u, y in ((-.044, a), (.044, a), (.044, b), (-.044, b))], th=.02, gap=.008, cut=.18, bevel=.005)
    o = lambda z: .330
    flank(k, 'slate', 'Body', [(-.40, .175), (-.40, .355), (-.33, .40), (-.07, .40), (-.07, .175)], o, th=.02, gap=.010, cut=.10, bevel=.005); flank(k, 'slate_dark', 'Body', [(-.06, .175), (-.06, .40), (.16, .40), (.16, .175)], o, th=.02, gap=.010, cut=.14, bevel=.005); flank(k, 'slate', 'Body', [(.17, .175), (.17, .40), (.335, .40), (.43, .33), (.43, .175)], o, th=.02, gap=.010, cut=.10, bevel=.005)
    k.box('lamp', 'Lights', (.006, .06, .009), (.332, .05, .36), bevel=0, mirror=True, detail=False); box_lid(k, 'burnt', 'Body', (.10, .055, .085), (-.352, .30, .26), (0, 0, 90))
    k.piston('Body', 'Body', (.338, -.30, .24), (.338, -.10, .24), .012)
    # visor: armoured frame, dark slit
    with k.group(loc=(0, -.345, .475), rot=(-42, 0, 0)):
        k.box('gunmetal', 'Nose', (.40, .022, .17), bevel=.006); k.box('visor', 'Nose', (.33, .026, .055), (0, 0, .015), bevel=.003, detail=False); k.box('slate', 'Nose', (.42, .034, .040), (0, -.004, .080), bevel=.008); k.box('slate_dark', 'Nose', (.40, .032, .050), (0, -.004, -.055), bevel=.008)
        for x in (-1, 1): stud(k, 'Nose', [(x*.18, -.022, .080)], (0, -1, 0), .007)
    k.box('char', 'Body', (.50, .80, .03), (0, .02, .215), bevel=.004); k.box('slate_dark', 'Body', (.40, .20, .012), (0, -.21, .234), bevel=.003)
    perch(k, 'Body', -.22, .54, .22)
    k.box('gunmetal', 'Body', (.49, .21, .17), (0, .41, .29), bevel=.010); k.louvre('Body', (.30, .09, .03), (0, .302, .30), n=4)
    for i, (x, y, z) in enumerate(CARSEATS): seat(k, i, x, y, z-.075*.8, 0, .80)
    # tail: engine block, cooler, twin short fins with a low bar
    P = [(.44, .165), (.44, .43), (.56, .465), (.74, .42), (.82, .30), (.80, .165)]; ht = lambda z: .150-(z-.16)*.10
    Q = wedge(k, 'Tail', P, ht, [None, [('slate', 0, 1)], [('slate', 0, .22), ('slate', .78, 1)], [('slate_dark', 0, 1)], None], gap=.010, th=.02, bevel=.005)
    k.louvre('Tail', (.135, .165, .04), on(Q[2], .5, .5, .006), (-104, 0, 0), n=5); flank(k, 'slate_dark', 'Tail', [(.45, .175), (.45, .42), (.56, .45), (.73, .41), (.80, .30), (.79, .175)], ht, th=.02, gap=.008, cut=.08, bevel=.004)
    for s in (1, -1): k.prism('slate', 'Tail', [(.60, .40), (.74, .38), (.905, .60), (.905, .645), (.80, .645)], .028, (.165*s, 0, 0), bevel=.007, axis='X'); stud(k, 'Tail', [(s*.181, .69, .43), (s*.181, .74, .47)], (s, 0, 0), .007)
    k.box('gunmetal', 'Tail', (.56, .095, .022), (0, .85, .640), (10, 0, 0), bevel=.007); k.box('slate_dark', 'Tail', (.10, .125, .032), (.255, .85, .640), (10, 0, 0), bevel=.010, mirror=True)
    k.ring('gunmetal', 'Tail', .118, .090, .05, (0, .825, .28), bevel=.007, verts=22, axis='Y'); k.cyl('black_steel', 'Core', .088, .04, (0, .825, .28), bevel=.006, verts=18, axis='Y'); k.cyl('lamp', 'Core', .026, .055, (0, .828, .28), bevel=0, verts=12, axis='Y', detail=False)
    for i in range(4):
        with k.group(loc=(0, .845, .28), rot=(0, i*90, 0)): k.box('steel_worn', 'Core', (.020, .02, .044), (0, 0, .056), (0, 0, 24), bevel=0, detail=False)
    k.cyl('burnt', 'Exhaust', .034, .13, (.10, .82, .19), bevel=.005, verts=12, axis='Y', mirror=True); k.cyl('char', 'Exhaust', .024, .02, (.10, .878, .19), bevel=0, verts=10, axis='Y', mirror=True, detail=False)
    k.tube('gunmetal', 'Hoop', [(.285, .54, .36), (.285, .56, .70), (.22, .56, .785), (-.22, .56, .785), (-.285, .56, .70), (-.285, .54, .36)], .021, steps=2); k.box('slate', 'Hoop', (.30, .045, .05), (0, .555, .790), bevel=.010)
    k.box('gunmetal', 'Hoop', (.075, .07, .05), (.09, .545, .838), bevel=.008); eye(k, 'Hoop', .017, (.09, .500, .84)); k.tube('gunmetal', 'Hoop', [(-.21, .57, .78), (-.215, .60, .95), (-.22, .64, 1.08)], .0055)

# ------------------------------------------------------------------ Dominion Train: engine + two articulated wagons
C1, C2 = -.36, .92          # coupling pivots
AX = ((-1.74, 'Root'), (-1.27, 'Root'), (-.80, 'Root'), (-.03, 'Car1'), (.53, 'Car1'), (1.23, 'Car2'), (1.79, 'Car2'))
WAG = (('Car1', -.25, .84), ('Car2', 1.01, 2.08))
def skirt(k, bone, y, role, w=.40):
    """swinging armour apron over one wheel, hung on two hinges"""
    f = lambda z: .628-(z-.24)*.05
    flank(k, role, bone, [(y-w*.42, .25), (y-w/2, .32), (y-w/2, .505), (y+w/2, .505), (y+w/2, .32), (y+w*.42, .25)], f, th=.030, gap=.008, cut=.06, bevel=.007)
    k.cyl('gunmetal', bone, .014, .07, (.622, y-w*.28, .515), verts=8, axis='Y', mirror=True); k.cyl('gunmetal', bone, .014, .07, (.622, y+w*.28, .515), verts=8, axis='Y', mirror=True)
    for s in (1, -1): stud(k, bone, [(s*.626, y+u*w*.36, .345) for u in (-1, 1)], (s, 0, 0), .009)
def TransportTrain(k):
    hubs = {'Root': 'Hubs', 'Car1': 'Hubs1', 'Car2': 'Hubs2'}
    for i, (y, par) in enumerate(AX):          # solid axles: both wheels share the bone
        wheel(k, 'Wheel%d' % i, .48, y, .21, .18, 12, True); k.cyl('gunmetal', 'Wheel%d' % i, .045, .90, (0, y, .21), verts=10, axis='X')
        k.box('black_steel', hubs[par], (.10, .15, .13), (.31, y, .235), bevel=.010, mirror=True)
    k.box('black_steel', 'Body', (.68, 1.56, .24), (0, -1.25, .40), bevel=.012)
    # engine hull
    hw = lambda z: .485 if z < .76 else .485-(z-.76)*.30
    P = [(-2.03, .46), (-2.04, .66), (-1.90, .82), (-1.70, .90), (-1.545, 1.13), (-1.20, 1.165), (-1.10, .93), (-.46, .90), (-.44, .46)]
    Q = wedge(k, 'Body', P, hw, [[('slate_dark', 0, .32), ('slate_dark', .68, 1)], [('slate', 0, .32), ('slate', .34, .66), ('slate', .68, 1)], [('slate', 0, .49), ('slate', .51, 1)], [('slate_dark', 0, 1)], [('slate', 0, .60), ('slate_dark', .62, 1)], [('slate_dark', 0, 1)], None, None], th=.034, gap=.018, bevel=.008)
    k.louvre('Body', (.32, .19, .05), on(Q[0], .5, .5, .008), (2, 0, 0), n=5); studs(k, 'Body', Q[1], [(.05, .5), (.27, .5), (.73, .5), (.95, .5)], .003, .010)
    q = Q[3]; plate(k, 'visor', 'Body', sub(q, .08, .92, .30, .80), th=.02, gap=0, lift=.008, cut=.16, bevel=0, detail=False); plate(k, 'slate', 'Body', sub(q, .02, .98, .78, 1.05), th=.06, gap=0, lift=.042, cut=.12, bevel=.008)
    for a, b in ((.12, .36), (.39, .61), (.64, .88)): plate(k, 'gunmetal', 'Body', sub(q, a, b, .38, .40), th=.02, gap=0, lift=.014, cut=0, bevel=0, detail=False)
    flank(k, 'slate', 'Body', [(-2.01, .54), (-2.02, .655), (-1.89, .80), (-1.72, .87), (-1.72, .54)], hw, th=.034, gap=.012, cut=.08, bevel=.007); flank(k, 'slate_dark', 'Body', [(-1.71, .54), (-1.71, .875), (-1.55, 1.10), (-1.36, 1.12), (-1.36, .54)], hw, th=.034, gap=.012, cut=.08, bevel=.007)
    F = flank(k, 'slate', 'Body', [(-1.35, .54), (-1.35, 1.12), (-1.215, 1.14), (-1.11, .91), (-1.02, .905), (-1.02, .54)], hw, th=.034, gap=.012, cut=.08, bevel=.007)
    flank(k, 'slate', 'Body', [(-1.01, .54), (-1.01, .905), (-.75, .895), (-.75, .54)], hw, th=.034, gap=.012, cut=.10, bevel=.007); flank(k, 'slate_dark', 'Body', [(-.74, .54), (-.74, .895), (-.47, .885), (-.455, .54)], hw, lift=.004, th=.034, gap=.012, cut=.10, bevel=.007)
    flank(k, 'visor', 'Body', [(-1.57, .93), (-1.51, 1.03), (-1.38, 1.05), (-1.38, .93)], hw, lift=.006, th=.01, gap=0, cut=.08, bevel=0, detail=False)
    for y in (-1.63, -.88): k.louvre('Body', (.16, .13, .03), (.488, y, .66), (0, 0, 90), n=4); k.louvre('Body', (.16, .13, .03), (-.488, y, .66), (0, 0, -90), n=4)
    k.box('gunmetal', 'Body', (.13, 1.46, .032), (.545, -1.25, .535), bevel=.006, mirror=True); k.tube('steel_worn', 'Body', [(.52, -1.72, .73), (.535, -1.68, .73), (.535, -1.42, .73), (.52, -1.38, .73)], .009, steps=2, mirror=True)
    k.cyl('slate_dark', 'Body', .105, .032, (-.20, -1.37, 1.165), (6, 0, 0), bevel=.008, verts=18); k.box('steel_worn', 'Body', (.022, .10, .014), (-.20, -1.37, 1.19), (6, 0, 35), bevel=.003, detail=False)
    k.box('gunmetal', 'Body', (.14, .11, .08), (.23, -1.44, 1.18), bevel=.010); eye(k, 'Body', .028, (.23, -1.508, 1.185)); k.tube('gunmetal', 'Body', [(.34, -1.26, 1.13), (.345, -1.25, 1.30), (.35, -1.22, 1.44)], .007)
    # plough: two layered blades on rams
    for s in (1, -1):
        with k.group(loc=(0, -2.17, .30), rot=(0, 0, 20*s)):
            k.box('gunmetal', 'Plough', (.66, .06, .40), (.32*s, .02, .03), (12, 0, 0), bevel=.010)
            for a, b, role in ((.02, .215, 'slate'), (.225, .43, 'slate_dark' if s > 0 else 'slate'), (.44, .655, 'slate')): k.box(role, 'Plough', (b-a, .045, .30), (s*(a+b)/2, -.020, .055), (12, 0, 0), bevel=.012)
            k.box('steel_worn', 'Plough', (.70, .055, .085), (.325*s, -.040, -.165), (12, 0, 0), bevel=.012)
            for x in (.10, .325, .55): stud(k, 'Plough', [(s*x, -.075, -.155)], (0, -1, .2), .012); k.box('gunmetal', 'Plough', (.034, .12, .30), (s*(x+.02), .075, .02), (12, 0, 0), bevel=.005, detail=False)
        k.piston('Plough', 'Body', (.24*s, -2.10, .36), (.24*s, -1.92, .42), .030)
    k.box('gunmetal', 'Plough', (.46, .20, .12), (0, -2.02, .33), bevel=.010)
    lamp_box(k, 'Body', 'Lights', (.33, -2.055, .60), .13)
    for y, r in ((-1.74, 'slate_dark'), (-1.27, 'slate'), (-.80, 'slate_dark')): skirt(k, 'Body', y, r)
    # reactor deck: drum in a clamped ring (quarter symmetry)
    k.cyl('char', 'Body', .33, .10, (0, -.77, .92), bevel=.010, verts=26); k.ring('slate_dark', 'Body', .335, .285, .07, (0, -.77, .975), bevel=.010, verts=30); stud(k, 'Body', [(.31*cos(radians(30*i+15)), -.77+.31*sin(radians(30*i+15)), 1.01) for i in range(12)], r=.010)
    k.lathe('gunmetal', 'Core', [(0, -.10), (.20, -.10), (.215, -.06), (.215, .02), (.19, .045), (.19, .075), (.15, .105), (0, .11)], (0, -.77, 1.10), verts=26, bevel=0); k.cyl('lamp', 'Core', .036, .02, (0, -.77, 1.215), bevel=0, verts=12, detail=False); k.ring('steel_worn', 'Core', .085, .040, .024, (0, -.77, 1.213), bevel=.005, verts=20)
    for i in range(4):
        with k.group(loc=(0, -.77, 1.10), rot=(0, 0, 90*i)):
            k.box('slate', 'Core', (.075, .13, .15), (.212, 0, -.005), bevel=.014); stud(k, 'Core', [(.252, u*.04, .035) for u in (-1, 1)], (1, 0, 0), .009)
        with k.group(loc=(0, -.77, 1.10), rot=(0, 0, 90*i+45)): k.ring('burnt', 'Core', .040, .022, .05, (.185, 0, .04), bevel=0, axis='X', detail=False)
    for i, s in enumerate((45, 135, 225, 315)):
        with k.group(loc=(0, -.77, 0), rot=(0, 0, s)): k.prism('slate' if i != 2 else 'deep_teal', 'Body', [(.31, .90), (.43, .90), (.44, 1.06), (.36, 1.23), (.30, 1.24), (.345, 1.05)], .085, bevel=.010); stud(k, 'Body', [(.436, 0, .98)], (1, 0, 0), .011)
    k.hose('Body', [(.30, -.50, .93), (.36, -.44, 1.0), (.30, -.42, 1.06), (.22, -.50, .99)], .016); k.hose('Body', [(-.30, -.50, .93), (-.38, -.45, .99), (-.36, -.42, .86), (-.30, -.42, .74)], .016)
    k.cyl('burnt', 'Exhaust', .046, .32, (.37, -1.08, 1.04), bevel=.006, verts=14, mirror=True); k.ring('gunmetal', 'Exhaust', .056, .038, .05, (.37, -1.08, 1.21), bevel=.004, mirror=True); k.cyl('char', 'Exhaust', .038, .02, (.37, -1.08, 1.205), bevel=0, verts=10, mirror=True, detail=False)
    for c, (bone, y0, y1) in enumerate(WAG):
        m = (y0+y1)/2; L = y1-y0; li = 'Lights%d' % (c+1)
        for i in range(4): k.ring('rubber', bone, .150-.012*(i % 2), .10, .036, (0, y0-.125+i*.036, .46), bevel=.008, verts=14, axis='Y', detail=False)
        k.ring('gunmetal', bone, .180, .12, .04, (0, y0-.005, .46), bevel=.008, verts=18, axis='Y')
        for s in (1, -1): k.hose(bone, [(.24*s, y0+.02, .50), (.27*s, y0-.05, .44), (.26*s, y0-.12, .46)], .013)
        k.box('black_steel', bone, (.70, L-.04, .20), (0, m, .39), bevel=.010); k.box('char', bone, (1.12, L-.02, .07), (0, m, .53), bevel=.008); k.box('gunmetal', bone, (.13, L-.04, .032), (.55, m, .535), bevel=.006, mirror=True)
        for i in range(3): k.box('slate_dark', bone, (.42, (L-.16)/3-.012, .014), (0, y0+.08+(i+.5)*(L-.16)/3, .572), bevel=.004)
        for y, r in ((m-.28, 'slate'), (m+.28, 'slate_dark' if c else 'slate')): skirt(k, bone, y, r, .46)
        boards(k, bone, [y0+.07, m, y1-.07], .575, .865, .585, .612, [('slate', 'slate') if c else ('slate', 'deep_teal'), ('slate_dark', 'slate') if c else 'slate'], .036)
        k.box('lamp', li, (.008, .08, .010), (.614, m-.14, .82), bevel=0, mirror=True, detail=False)
        for j, y in enumerate((y0+.035, y1-.035)):          # end bulkheads
            f = -1 if j == 0 else 1
            k.prism('black_steel', bone, [(-.585, .56), (.585, .56), (.585, .86), (.47, .965), (-.47, .965), (-.585, .86)], .045, (0, y, 0), bevel=0, detail=False)
            for a, b, r in ((-.585, -.205, 'slate'), (-.195, .195, 'slate_dark'), (.205, .585, 'slate')):
                t = lambda x: .955 if abs(x) < .47 else .955-(abs(x)-.47)*.87
                pts = [(a, .565), (b, .565), (b, t(b))]+([(.47, .955)] if b > .47 else [])+([(-.47, .955)] if a < -.47 else [])+[(a, t(a))]; pts = pts if f < 0 else pts[::-1]
                plate(k, r, bone, [Vector((x, y+f*.034, z)) for x, z in pts], th=.024, gap=.012, cut=.08, bevel=.006)
            k.box('slate_dark', bone, (.94, .012, .26), (0, y-f*.026, .76), bevel=.004, detail=False); k.box('gunmetal', bone, (.90, .085, .030), (0, y, .972), bevel=.008)
        for s in (1, -1):
            k.tube('gunmetal', bone, [(s*.590, y0+.05, .90), (s*.590, y0+.06, 1.05), (s*.590, y0+.12, 1.09), (s*.590, y1-.12, 1.09), (s*.590, y1-.06, 1.05), (s*.590, y1-.05, .90)], .017, steps=2); k.tube('gunmetal', bone, [(s*.590, m, .89), (s*.590, m, 1.09)], .015, smooth=False); clamp_ring(k, bone, .019, .05, (s*.590, m, 1.09))
        for i in range(4):
            for s in (0, 1): seat(k, c*8+i*2+s, (.385 if s else -.385), y0+.17+i*(L-.34)/3, .565, 90 if s == 0 else -90, .92)
    box_lid(k, 'burnt', 'Car2', (.15, .20, .13), (.0, 1.17, .645))
    perch(k, 'Car1', .02, .95, .57)
    drive(k, 'Car2', 'Blink', 2.13, .64, .235); lamp_box(k, 'Car2', 'Lights2', (.42, 2.115, .66), .11, 'amber', True)

# ------------------------------------------------------------------ rigs. Seat pivots sit on the cushion, +up is up.
def seats(pos, par): return {'Seat%d' % i: (p, par) for i, p in enumerate(pos)}
def lr(n, p, par): return {n+'_L': (p, par), n+'_R': ((-p[0], p[1], p[2]), par)}
R0 = {'Root': ((0, 0, 0), None)}
TRUCK = {**R0, 'Hubs': ((0, 0, .22), 'Root'), 'Body': ((0, 0, .34), 'Root'), 'Chest': ((0, -.6, .8), 'Body'), 'Cab': ((0, -.50, .40), 'Body'), 'Roof': ((0, -.50, 1.06), 'Cab'), 'Lights': ((0, 0, .5), 'Body'),
 **lr('Side', (.53, .28, .58), 'Body'), 'Cage': ((0, .30, .84), 'Body'), 'Exhaust': ((0, -.50, .90), 'Body'), 'Core': ((0, 1.13, .70), 'Body'),
 **{b: v for i, y in enumerate(WY) for b, v in lr('Wheel%d' % i, (.49, y, .225), 'Root').items()},
 **seats([((.375 if s else -.375), -.24+i*.255, .675) for i in range(5) for s in (0, 1)], 'Body'), 'SeatDriver': ((0, -.12, .95), 'Body')}
CAR = {**R0, 'Body': ((0, 0, .20), 'Root'), 'Chest': ((0, 0, .45), 'Body'), 'Nose': ((0, -.34, .20), 'Body'), 'Tail': ((0, .44, .20), 'Body'), 'Hoop': ((0, .54, .38), 'Body'), 'Lights': ((0, 0, .26), 'Body'),
 'Core': ((0, .84, .30), 'Tail'), 'Exhaust': ((0, .80, .21), 'Tail'), **{'Drive%d' % i: ((.315*s, y, .24), 'Body') for i, (s, y) in enumerate(PODS)},
 **{n+'%d' % i: ((.315*s, y, .24), 'Drive%d' % i) for n in ('Fan', 'Glow') for i, (s, y) in enumerate(PODS)},
 **seats(CARSEATS, 'Body'), 'SeatDriver': ((0, -.22, .54), 'Body')}
TRAIN = {**R0, 'Hubs': ((0, -1.27, .21), 'Root'), 'Body': ((0, -1.25, .40), 'Root'), 'Chest': ((0, -1.3, .9), 'Body'), 'Plough': ((0, -2.0, .30), 'Body'), 'Lights': ((0, -1.25, .6), 'Body'), 'Core': ((0, -.77, 1.10), 'Body'), 'Exhaust': ((0, -1.08, .95), 'Body'),
 'Car1': ((0, C1, .46), 'Root'), 'Car2': ((0, C2, .46), 'Car1'), 'Hubs1': ((0, .25, .21), 'Car1'), 'Hubs2': ((0, 1.51, .21), 'Car2'), 'Lights1': ((0, .3, .5), 'Car1'), 'Lights2': ((0, 1.5, .5), 'Car2'), 'Blink': ((0, 2.10, .64), 'Car2'),
 **{'Wheel%d' % i: ((0, y, .21), p) for i, (y, p) in enumerate(AX)},
 **{'Seat%d' % (c*8+i*2+s): (((.385 if s else -.385), y0+.17+i*(y1-y0-.34)/3, .635), b) for c, (b, y0, y1) in enumerate(WAG) for i in range(4) for s in (0, 1)}, 'SeatDriver': ((0, .02, .95), 'Car1')}
MODELS = {'TransportTruck': (TransportTruck, TRUCK, 4.5), 'TransportCar': (TransportCar, CAR, 3.5), 'TransportTrain': (TransportTrain, TRAIN, 5.)}

# ------------------------------------------------------------------ clips
def clips(arm, name, B):
    truck, car, train = (name == n for n in ('TransportTruck', 'TransportCar', 'TransportTrain'))
    act = lambda n, fr, fn, loop=False: ac.action(arm, n, fr, fn, loop=loop)
    S = lambda t, n, p=0.: sin(2*pi*(n*t+p))
    wheels = [b for b in B if b.startswith('Wheel')]; ns = sum(b.startswith('Seat') for b in B); sn = ['Seat%d' % i for i in range(ns-1)]+['SeatDriver']
    lamps = [b for b in B if b.startswith(('Lights', 'Hubs', 'Glow'))]
    def core(P, turn, s=1.):
        if train: P.rot('Core', 0, 0, turn); P.rot('Blink', 0, turn*4/6, 0); P.scale('Blink', s)
        else: P.rot('Core', 0, turn, 0)
        P.scale('Core', s)
    def fans(P, turn, tilt=0., g=1.):
        if car:
            for i in range(4): P.rot('Fan%d' % i, 0, 0, turn*(1 if i in (0, 3) else -1)); P.rot('Drive%d' % i, tilt, 0, 0); P.scale('Glow%d' % i, (g, g, 1))
    step = 60 if truck else 90             # core symmetry
    def idle(P, t, f):
        if car: P.loc('Body', 0, 0, .018*S(t, 1)); P.rot('Body', .8*S(t, 1, .25), 1.2*S(t, 1), 0)
        else: P.loc('Body', .0015*S(t, 9), 0, .004*S(t, 12)+.002*S(t, 7)); P.rot('Body', .15*S(t, 6), .25*S(t, 9), 0)
        if train: P.loc('Car1', 0, 0, .002*S(t, 10)); P.loc('Car2', 0, 0, .002*S(t, 11))
        if truck: P.rot('Cage', .15*S(t, 11), 0, 0)
        core(P, step*(3 if train else 1)*t, 1+.04*S(t, 2)); fans(P, 360*t); P.scale('Exhaust', (1, 1, 1+.04*S(t, 6)))
    act('Idle', 60, idle, True)
    def move(P, t, f):
        if truck:
            for i, b in enumerate(wheels): P.loc(b, 0, 0, max(0., .016*S(t, 3, .13*(i//2)+(.5 if b.endswith('_R') else 0))))
        if car: P.loc('Body', 0, 0, .03+.014*S(t, 2)); P.rot('Body', 5+1.2*S(t, 2, .2), 1.6*S(t, 1), 0)
        else: P.loc('Body', 0, 0, .008+.012*S(t, 3)+.004*S(t, 7)); P.rot('Body', -1.2+.8*S(t, 3, .2), .9*S(t, 2), 0)
        if train:
            for j, b in enumerate(('Car1', 'Car2')): P.loc(b, 0, 0, .006+.006*S(t, 3, .3*(j+1))); P.rot(b, .3*S(t, 3, .3*j+.1), .7*S(t, 2, .25*(j+1)), 0)
        if truck: P.rot('Cage', .5*S(t, 5), 0, 0); P.rot('Roof', .4*S(t, 7), 0, 0)
        core(P, step*2*t, 1+.05*S(t, 3)); fans(P, 1440*t, 14, 1+.05*S(t, 4)); P.scale('Exhaust', (1, 1, 1.05+.06*S(t, 8)))
    act('Move', 30, move, True)
    def cast(P, t, f):                      # charge and squat, then kick forward
        c = ac.curve(t, [(0, 0), (.62, 1, 'smooth'), (.78, -.45, 'out'), (1, 0)]); g = ac.curve(t, [(0, 0), (.62, 1, 'in'), (.8, 0, 'out'), (1, 0)])
        core(P, step*6*ac.curve(t, [(0, 0), (.62, .62, 'in'), (1, 1, 'out')]), 1+.8*g)
        P.loc('Body', .006*g*S(t, 5), .07*c, -.03*max(0, c)+.05*max(0, -c)); P.rot('Body', -7*c, 0, 0)
        if train: P.loc('Car1', 0, 0, .008*g); P.loc('Car2', 0, 0, .008*g)
        fans(P, 720*t, -10*c, 1+.12*g); P.scale('Exhaust', (1+.15*g, 1+.15*g, 1+.10*g))
    act('Cast', 12, cast)
    def hit(P, t, f):
        r = ac.curve(t, [(0, 0), (.2, 1, 'out'), (.55, -.35, 'smooth'), (1, 0)])
        P.rot('Body', 2*r, 6*r, 0); P.loc('Body', .025*r, 0, .02*abs(r))
        if truck: P.rot('Cage', 0, 3*r, 0); P.rot('Side_L', 0, 5*max(0, r), 0); P.rot('Side_R', 0, -5*max(0, r), 0)
        if train: P.rot('Car1', 0, 3*r, 0)
        if car:
            for i in range(4): P.rot('Drive%d' % i, 0, 8*r, 0)
    act('Hit', 10, hit)
    def spawn(P, t, f):                    # wheels, chassis, armour, seats
        P.loc('Body', 0, 0, .55*(1-slam(t, .12, .40))+.03*sin(pi*clamp((t-.40)/.2))); P.scale('Body', pop(t, .10, .34))
        for i, b in enumerate(wheels): P.scale(b, pop(t, .02*i, .02*i+.22))
        for b in ('Hubs', 'Hubs1', 'Hubs2'):
            if b in B: P.scale(b, pop(t, .25, .45))
        late = {'Cab': .34, 'Nose': .34, 'Tail': .42, 'Roof': .52, 'Side_L': .46, 'Side_R': .50, 'Cage': .60, 'Hoop': .60, 'Exhaust': .62, 'Core': .66, 'Blink': .68, 'Plough': .38, 'Lights': .72, 'Lights1': .74, 'Lights2': .76}
        for b, a in late.items():
            if b in B: P.scale(b, pop(t, a, a+.22))
        for b, z in (('Cage', .4), ('Hoop', .3), ('Roof', .3)):
            if b in B: P.loc(b, 0, 0, z*(1-slam(t, late[b], late[b]+.18)))
        for b, a in (('Car1', .28), ('Car2', .36)):
            if b in B: P.scale(b, pop(t, a, a+.26)); P.loc(b, 0, .35*(1-ease(t, a, a+.28)), 0)
        for i in range(ns): a = .56+.24*i/ns; P.scale(sn[i], pop(t, a, a+.16))
        if car:
            for i in range(4): a = .26+.05*i; P.scale('Drive%d' % i, pop(t, a, a+.22))
            for i in range(4): P.rot('Fan%d' % i, 0, 0, 720*ease(t, .2, 1))
    act('Spawn', 30, spawn)
    def fly(P, b, t, h, dx, dy, rx, ry, rz, t0=0., v=1.8):
        g = ease(t, t0, t0+.6); P.loc(b, dx*g, dy*g, drop(t, h, t0, v)); P.rot(b, rx*g, ry*g, rz*g)
    def death(P, t, f):
        die = max(.001, 1-ease(t, .04, .22))
        for b in lamps: P.scale(b, die)
        k2 = ac.curve(t, [(0, 1), (.10, 1.5, 'out'), (.24, .001, 'in'), (1, .001)]); P.scale('Core', k2)
        if train: P.scale('Blink', k2)
        j = .10*sin(pi*clamp(t/.22))                                  # the blast lifts the hull once
        if truck:
            for i, b in enumerate(wheels):
                s = 1 if b.endswith('_L') else -1; w = ease(t, .03*i, .5)
                if b in ('Wheel0_L', 'Wheel2_R'): fly(P, b, t, .115, s*.42, -.25 if '0' in b else .25, 0, s*82, 0, .03, 2.2)
                else: P.rot(b, 0, s*16*w, 0); P.loc(b, s*.04*w, 0, 0)
            g = ease(t, .08, .5); P.loc('Body', 0, 0, j-.10*slam(t, .1, .45)); P.rot('Body', -4*g, 11*g, 0)
            P.rot('Side_L', 0, 104*slam(t, .06, .46), 0); P.rot('Side_R', 0, -98*slam(t, .10, .50), 0)
            P.rot('Cab', 15*g, 0, 7*g); fly(P, 'Roof', t, .92, -.60, -.28, 40, -150, 35, .02, 2.6)
            fly(P, 'Cage', t, .16, .12, .18, 13, 9, 8, .04, 2.0); P.rot('Exhaust', 18*g, 0, 0)
            for i in range(ns): P.rot(sn[i], (10+7*(i % 3))*g*(-1)**i, 14*g*(-1)**(i//2), 20*g*(-1)**i)
        if car:
            g = ease(t, .05, .5); P.loc('Body', 0, 0, j-.10*slam(t, .08, .35)); P.rot('Body', -4*g, 9*g, 12*g)
            for i, (s, y) in enumerate(PODS): fly(P, 'Drive%d' % i, t, .02, s*(.16+.05*i), y*.32, y*40, s*(24+20*(i % 2)), 30*s, .02*i, 1.6)
            P.rot('Nose', 16*g, 0, 10*g); P.rot('Tail', -18*g, 0, -12*g); fly(P, 'Hoop', t, .30, .1, .22, 70, 10, 20, .03, 2.0)
            for i in range(ns): P.rot(sn[i], 14*g*(-1)**i, 12*g, 16*g*(-1)**i)
        if train:
            g = ease(t, .06, .5); P.loc('Body', 0, 0, j-.12*slam(t, .1, .4)); P.rot('Body', 4*g, -6*g, 0)
            P.rot('Car1', 0, 17*g, 17*g); P.loc('Car1', 0, .10*g, .10*g+j*.7); P.rot('Car2', 0, -58*slam(t, .14, .60), -34*ease(t, .12, .65)); P.loc('Car2', -.10*g, .14*g, .06*g+.12*sin(pi*clamp((t-.1)/.4)))
            fly(P, 'Plough', t, .06, .10, -.22, 18, 0, 14, .02, 1.5); P.rot('Exhaust', 22*g, 0, 0)
            for i in range(ns): P.rot(sn[i], 14*g*(-1)**i, 10*g, 18*g*(-1)**(i//2))
    act('Death', 36, death)

def main(name, flags):
    import subprocess
    fn, bones, speed = MODELS[name]
    SC = "C:/Users/maker/AppData/Local/Temp/claude/s/287424207824/scratchpad/"; D = SC+"art-defence/"
    k = Kit(name, seed=31+list(MODELS).index(name), groove=.0055, scale=1.1, wear=.55); k.cheap = True; fn(k); obj = k.build()
    if 'draft' in flags: return
    if 'bake' in flags:
        L = ['python', SC+'tools/lock.py']
        while subprocess.run([*L, 'acquire', 'gpu', 'art-defence'], capture_output=True).returncode: pass
        try: ac.bake(obj, name, size=2048, samples=16)
        finally: subprocess.run([*L, 'release', 'gpu', 'art-defence'], capture_output=True)
    elif 'raw' not in flags: ac.finish(obj, name)
    arm = ac.rig(obj, {n: (p, (p[0], p[1], p[2]+.1), q) for n, (p, q) in bones.items()}); clips(arm, name, bones)
    if 'save' in flags: ac.save('art-defence', name)
    if 'export' in flags: ac.save('art-defence', name); ac.export_fbx(name, arm, obj)
    d = obj.dimensions.y*1.75+.8
    if 'shots' in flags or 'raw' in flags:
        ac.use(arm, 'Death', 0)
        ac.tiles(D+name+'_look.png', [((0, 0, .5), d, 35, 32), ((0, 0, .5), d, 205, 38), ((0, 0, .4), d, 0, 53), ((0, 0, .5), d, 90, 10)], 800, 700, 2)
    if 'shots' in flags:
        ac.shot_rts(D+name+'_rts.png', (0, 0, .4), (300, 220), 3)
        for a in ('Move', 'Cast', 'Death', 'Spawn'): ac.sheet(D+name+'_'+a+'.png', arm, a, 6, (0, 0, .5), d*1.15, 35, 32, 330, 300)
    if 'verify' in flags: ac.verify(name)
if __name__ == '__main__' and '--' in sys.argv:
    a = sys.argv[sys.argv.index('--')+1:]; main(a[0], a[1:])
