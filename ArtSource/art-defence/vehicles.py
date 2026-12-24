"""Nightfall probe vehicles: TransportTruck, TransportCar, TransportTrain (front -Y).
blender -b --factory-startup -P vehicles.py -- <Model> [draft|raw] [bake] [export] [shots] [verify]
Code spins every Wheel* bone (pivot height = radius) and bends Car1/Car2; clips leave those channels alone."""
import sys, math, os
sys.dont_write_bytecode = True
sys.path[:0] = [(__import__('os').path.abspath(__file__).replace(chr(92),'/').split('/ArtSource/')[0]+"/ArtSource/art-common"), (__import__('os').path.abspath(__file__).replace(chr(92),'/').split('/ArtSource/')[0]+"/ArtSource/art-defence")]
import ac
sys.path.append((__import__('os').path.abspath(__file__).replace(chr(92),'/').split('/ArtSource/')[0]+"/ArtSource/art-units")); import nightout
from defence import spin, clamp, pop, ease, slam, drop
from math import sin, cos, pi, radians
from mathutils import Vector
from armour import *          # Kit, plates, studs, clamps: same field equipment as the defence set

# ------------------------------------------------------------------ paint: light armour on top, black running gear below, one teal accent
import grim
grim.PAINT.update({
 'plate':  ('787e7d', .50, '34393b', .95, .60, .60), 'plate_mid': ('4d575e', .52, '1f2427', .95, .65, .6),
 'accent': ('167585', .46, '102a30', .7, .50, .45), 'pad': ('747d7e', .62, '2a2f32', .35, .45, .2),
})
def _light(c, e, k): return lambda N, d: dict(color=ac.hexlin(c), metal=0., rough=.35, emis=N.vm('SCALE', ac.hexlin(e), scale=k), height=0.)
ac.CUSTOM['headlamp'] = _light('fff0d0', 'ffe2b0', 1.); ac.CUSTOM['reactor'] = _light('1c8a9c', '3fe0f0', .75); ac.CUSTOM['tail'] = _light('8a2a14', 'ff5a28', .6)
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
        k.box('pad', b, (.185, .170, .044), (0, -.004, .056), bevel=.014, detail=False)
        for u in (-1, 1): k.box('pad', b, (.084, .042, .17), (u*.047, .094, .150), (-10, 0, 0), bevel=.010, detail=False)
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
        k.cyl('plate_mid', b, .150, .040, (0, 0, z-.082), bevel=.010, verts=22); k.ring('steel_worn', b, .156, .132, .016, (0, 0, z-.058), bevel=.004, verts=22)
        k.cyl('char', b, .128, .046, (0, 0, z-.034), bevel=.012, verts=20)
        k.box('plate', b, (.046, .19, .062), (.146, 0, z-.022), (0, 14, 0), bevel=.012, mirror=True); k.box('gunmetal', b, (.10, .030, .05), (0, .142, z-.028), bevel=.008)
def wheel(k, bone, x, y, r, w, lugs=14, solid=False, size=None):
    """run-flat tyre with chevron lugs, dished rim, bolted hub guard. solid = both wheels on one bone"""
    m = not solid; z = r; r = size or r
    with k.group(loc=(0, y, z)):
        for s in ((1, -1) if solid else (1,)):
            a = dict(axis='X', mirror=m, detail=False)
            k.lathe('tyre', bone, [(r*.60, -w*.46), (r*.90, -w*.50), (r*.965, -w*.36), (r*.965, w*.36), (r*.90, w*.50), (r*.60, w*.46)], (s*x, 0, 0), verts=18 if solid else 24, bevel=0, **a)
            for i in range(lugs):
                t = 2*pi*i/lugs+(.0 if i % 2 else .02); o = w*.23*(1 if i % 2 else -1)
                k.box('tyre', bone, (w*.50, r*.20, r*.10), (s*(x+o), r*.955*sin(t), r*.955*cos(t)), (-math.degrees(t), 0, 14*(1 if i % 2 else -1)), bevel=0, mirror=m, detail=False)
            k.ring('plate_mid', bone, r*.66, r*.47, w*.98, (s*x, 0, 0), bevel=0 if solid else .006, verts=18 if solid else 22, **a); k.cyl('char', bone, r*.50, w*.70, (s*x, 0, 0), bevel=0, verts=14, **a)
            k.lathe('plate', bone, [(0, 0), (r*.40, 0), (r*.40, w*.12), (r*.24, w*.24), (0, w*.24)], (s*(x+w*.32), 0, 0), rot=(0, 0, 0) if s > 0 else (0, 0, 180), verts=18, bevel=0, **a)
            for i in range(0 if solid else 6):
                t = 2*pi*i/6+.3; k.cyl('steel_worn', bone, r*.055, .014, (s*(x+w*.35), r*.325*sin(t), r*.325*cos(t)), verts=6, bevel=0, **a); t += .52
                k.box('gunmetal', bone, (w*.30, r*.10, r*.24), (s*(x+w*.24), r*.44*sin(t), r*.44*cos(t)), (-math.degrees(t), 0, 0), bevel=0, mirror=m, detail=False)
            k.cyl('steel_worn', bone, r*.12, .03, (s*(x+w*.58), 0, 0), bevel=.004, verts=10, **a)
def drive(k, bone, core, y, z, r, lamp='lamp', paint='slate_dark'):
    """Blink drive in the tail: clamped housing outside, six vanes and one dim eye turning inside (60 degree symmetry)"""
    k.ring(paint, bone, r, r*.80, .10, (0, y, z), bevel=.012, verts=26, axis='Y'); k.cyl('black_steel', bone, r*.84, .05, (0, y-.045, z), bevel=0, verts=20, axis='Y', detail=False)
    for a in (35, 90, 145, 215, 270, 325):
        with k.group(loc=(0, y, z), rot=(0, a, 0)): k.box('gunmetal', bone, (r*.26, .125, r*.24), (0, 0, r*.94), bevel=.008); stud(k, bone, [(0, .064, r*.95)], (0, 1, 0), .009)
    k.cyl('gunmetal', core, r*.50, .08, (0, y, z), bevel=.012, verts=18, axis='Y'); k.ring('steel_worn', core, r*.36, r*.24, .10, (0, y, z), bevel=.006, verts=18, axis='Y'); k.cyl(lamp, core, r*.24, .09, (0, y, z), bevel=0, verts=12, axis='Y', detail=False)
    for i in range(6):
        with k.group(loc=(0, y, z), rot=(0, i*60, 0)): k.box('steel_worn' if i % 3 == 0 and False else 'gunmetal', core, (r*.12, .060, r*.30), (0, 0, r*.61), (0, 0, 24), bevel=.004, detail=False)
def lamp_box(k, bone, lb, loc, w=.10, role='lamp', back=False):
    x, y, z = loc; f = 1 if back else -1
    k.box('char', bone, (w, .05, .052), (x, y, z), bevel=.008, mirror=True, detail=False); k.box(role, lb, (w*.50, .012, .014), (x, y+f*.024, z), bevel=0, mirror=True, detail=False); k.box('gunmetal', bone, (w*1.12, .064, .012), (x, y+f*.006, z+.032), bevel=0, mirror=True, detail=False)

# ------------------------------------------------------------------ Transport Truck: six big wheels, light snub cab, open bed with ten seats
WY = (-.77, .28, .86); WR = .27
def rail(k, bone, x, y0, y1, z, w=.062, role='plate', n=3):
    """pale top rail: draws the outline of an open bed from above. Cut into n lengths"""
    L = (y1-y0)/n
    for i in range(n): k.box(role, bone, (w, L-.014, .046), (x, y0+(i+.5)*L, z), bevel=.007, mirror=True)
def fender(k, bone, y, x0, x1, z, L, drop, role='plate_mid', top='plate'):
    """flat shelf over one wheel with sloped ends"""
    xm = (x0+x1)/2; w = x1-x0; a = math.degrees(math.atan2(drop, L*.25))
    k.box(top, bone, (w, L*.52, .034), (xm, y, z), bevel=.010, mirror=True)
    for s in (1, -1): k.box(role, bone, (w, math.hypot(L*.25, drop)*.97, .032), (xm, y+s*(L*.26+L*.125), z-drop/2), (-s*a, 0, 0), bevel=.008, mirror=True)
    k.box('gunmetal', bone, (.020, L*.52, .050), (x1-.004, y, z-.022), bevel=0, mirror=True, detail=False)
def headlight(k, bone, lb, loc, w=.15, h=.040):
    x, y, z = loc
    k.box('char', bone, (w*1.25, .06, h*1.4), (x, y+.012, z), bevel=.012, mirror=True, detail=False); k.box('headlamp', lb, (w, .016, h), (x, y-.022, z), bevel=0, mirror=True, detail=False)
    k.box('gunmetal', bone, (w*1.35, .085, .016), (x, y, z+h*.78), bevel=0, mirror=True, detail=False)
def TransportTruck(k):
    r = WR
    for i, y in enumerate(WY):
        wheel(k, 'Wheel%d_L' % i, .515, y, r, .23, 12)
        k.cyl('black_steel', 'Hubs', .045, .84, (0, y, r), verts=10, axis='X'); k.lathe('gunmetal', 'Hubs', [(0, -.12), (.08, -.10), (.105, 0), (.08, .10), (0, .12)], (0, y, r), axis='X', verts=16, bevel=0)
        k.piston('Hubs', 'Body', (.34, y+.05, r+.02), (.31, y+.11, .56), .024, mirror=True)
    k.box('black_steel', 'Body', (.46, 2.10, .13), (0, .02, .42), bevel=.012); k.box('gunmetal', 'Body', (.055, 2.14, .11), (.265, .02, .46), bevel=.010, mirror=True)
    k.lathe('accent', 'Body', [(0, 0), (.055, .006), (.092, .035), (.096, .06), (.096, .29), (.092, .315), (.055, .344), (0, .35)], (.46, -.44, .43), axis='Y', verts=18, bevel=0); box_lid(k, 'plate_mid', 'Body', (.19, .32, .20), (-.45, -.27, .43))
    for y in (-.36, -.18): clamp_ring(k, 'Body', .096, .030, (.46, y, .43))
    # cab
    hw = lambda z: .440 if z < .82 else .440-(z-.82)*.28
    P = [(-1.10, .42), (-1.17, .62), (-1.08, .80), (-.93, .87), (-.745, 1.15), (-.45, 1.18), (-.435, .42)]
    Q = wedge(k, 'Cab', P, hw, [[('slate_dark', 0, 1)], [('plate_mid', 0, .22), ('plate_mid', .78, 1)], [('plate', 0, .38), ('accent', .40, .60), ('plate', .62, 1)], [('slate_dark', 0, 1)], None, [('slate_dark', 0, 1)]], bevel=.008)
    q = Q[1]; k.louvre('Cab', (.44, .17, .05), on(q, .5, .5, .010), (-21, 0, 0), n=4)
    q = Q[3]
    for a, b in ((.04, .485), (.515, .96)): plate(k, 'visor', 'Cab', sub(q, a, b, .22, .74), th=.02, gap=0, lift=.012, cut=.16, bevel=0, detail=False)
    plate(k, 'plate_mid', 'Cab', sub(q, .0, 1., .80, 1.04), th=.05, gap=0, lift=.034, cut=.10, bevel=.007); plate(k, 'plate_mid', 'Cab', sub(q, .0, 1., -.02, .16), th=.03, gap=0, lift=.018, cut=.10, bevel=.005)
    flank(k, 'plate_mid', 'Cab', [(-1.08, .44), (-1.15, .62), (-1.07, .785), (-.92, .845), (-.80, .845), (-.80, .62), (-.88, .60), (-1.0, .53), (-1.02, .44)], hw, th=.028, gap=.010, cut=.08, bevel=.006)
    flank(k, 'plate', 'Cab', [(-.785, .64), (-.785, 1.05), (-.735, 1.13), (-.465, 1.155), (-.455, .64)], hw, lift=.008, th=.036, gap=.010, cut=.10, bevel=.008)
    flank(k, 'visor', 'Cab', [(-.735, .90), (-.735, 1.03), (-.69, 1.085), (-.51, 1.10), (-.51, .90)], hw, lift=.014, th=.01, gap=0, cut=.10, bevel=0, detail=False)
    k.box('steel_worn', 'Cab', (.014, .075, .016), (.456, -.55, .80), bevel=.003, mirror=True, detail=False); k.box('gunmetal', 'Cab', (.022, .035, .05), (.450, -.495, .76), bevel=.004, mirror=True, detail=False)
    # roof: one pale plate, teal band at the front edge, hatch, sensor
    T = lambda x0, x1, y0, y1: [Vector((x0, y0, 1.18+(y0+.745)*.11)), Vector((x1, y0, 1.18+(y0+.745)*.11)), Vector((x1, y1, 1.18+(y1+.745)*.11)), Vector((x0, y1, 1.18+(y1+.745)*.11))]
    plate(k, 'plate', 'Roof', T(-.345, .345, -.70, -.45), th=.05, gap=0, cut=.14, bevel=.012); plate(k, 'plate', 'Roof', T(-.36, .36, -.815, -.70), th=.05, gap=.008, lift=.008, cut=.20, bevel=.010)
    k.cyl('plate_mid', 'Roof', .098, .034, (-.15, -.575, 1.206), (6, 0, 0), bevel=.008, verts=18); k.box('steel_worn', 'Roof', (.020, .09, .014), (-.15, -.575, 1.230), (6, 0, 28), bevel=.003, detail=False)
    k.box('gunmetal', 'Roof', (.14, .11, .08), (.17, -.60, 1.235), bevel=.012); eye(k, 'Roof', .028, (.17, -.668, 1.24)); k.tube('gunmetal', 'Roof', [(.30, -.50, 1.19), (.30, -.49, 1.36), (.305, -.47, 1.50)], .008)
    for x in (-.24, -.08, .08, .24): k.box('char', 'Roof', (.10, .05, .055), (x, -.832, 1.205), bevel=.008, detail=False); k.box('headlamp', 'Lights', (.070, .010, .030), (x, -.861, 1.205), bevel=0, detail=False)
    # bumper
    k.box('plate_mid', 'Body', (1.10, .11, .13), (0, -1.18, .40), bevel=.022); k.box('gunmetal', 'Body', (.36, .05, .09), (0, -1.24, .40), bevel=.008); k.cyl('steel_worn', 'Body', .028, .27, (0, -1.262, .40), verts=10, axis='X')
    k.box('burnt', 'Body', (.06, .05, .05), (.28, -1.25, .385), bevel=.010, mirror=True); headlight(k, 'Cab', 'Lights', (.355, -1.175, .645))
    fender(k, 'Body', WY[0], .44, .655, .625, .66, .12)
    for y in WY[1:]: fender(k, 'Body', y, .575, .665, .60, .56, .05, 'gunmetal', 'plate_mid')
    # bed: black floor, pale rails
    k.box('char', 'Body', (1.04, 1.38, .06), (0, .29, .600), bevel=.006)
    for i in range(4): k.box('slate_dark', 'Body', (.40, .315, .014), (0, -.225+i*.335, .634), bevel=.004)
    boards(k, 'Side_L', [-.36, .055, .47, .90], .605, .885, .565, .605, ['plate_mid', 'accent', 'plate_mid'])
    rail(k, 'Side_L', .590, -.36, .93, .930)
    k.box('gunmetal', 'Body', (1.06, .05, .36), (0, -.415, .78), bevel=.008); plate(k, 'plate_mid', 'Body', [Vector((x, -.385, z)) for x, z in ((.46, .65), (-.46, .65), (-.46, .94), (.46, .94))], th=.02, gap=0, cut=.10, bevel=.005)
    for i in range(5):
        for s in (0, 1): seat(k, i*2+s, (.385 if s else -.385), -.24+i*.255, .63, 90 if s == 0 else -90, 1.)
    perch(k, 'Body', -.12, .98, .63)
    # one stout hoop behind the cab
    k.tube('gunmetal', 'Cage', [(.535, -.40, .90), (.53, -.40, 1.16), (.43, -.40, 1.28), (-.43, -.40, 1.28), (-.53, -.40, 1.16), (-.535, -.40, .90)], .032, steps=2)
    k.box('plate', 'Cage', (.56, .070, .050), (0, -.40, 1.296), bevel=.008)
    k.cyl('burnt', 'Exhaust', .050, .46, (.500, -.52, 1.04), bevel=.006, verts=14, mirror=True); k.ring('gunmetal', 'Exhaust', .060, .040, .06, (.500, -.52, 1.28), bevel=.004, mirror=True); k.cyl('char', 'Exhaust', .040, .02, (.500, -.52, 1.275), bevel=0, verts=10, mirror=True, detail=False)
    k.cyl('gunmetal', 'Body', .070, .26, (.500, -.52, .86), bevel=.008, verts=12, mirror=True)
    for z in (.80, .94): clamp_ring(k, 'Body', .070, .024, (.500, -.52, z), 'Z', mirror=True)
    # tail: Blink drive between two armoured posts
    k.box('char', 'Body', (.82, .14, .46), (0, 1.02, .70), bevel=.012)
    for s in (1, -1):
        H = Hull([(.48, .095, .10, .03), (.84, .095, .115, .03), (1.10, .080, .085, .03)], (s*.495, 1.05)); H.core(k, 'black_steel', 'Body', .012, 0)
        for i in (0, 1):
            for g in ('B', 'R' if s > 0 else 'L', 'F'): plate(k, 'plate' if i else 'plate_mid', 'Body', H.f(g, i), th=.02, gap=.012, cut=.12, bevel=.006)
        plate(k, 'plate', 'Body', H.top(), th=.03, gap=.0, lift=.01, cut=0, bevel=.008)
    drive(k, 'Body', 'Core', 1.10, .73, .275, 'reactor', 'plate_mid')
    k.box('plate_mid', 'Body', (.72, .11, .050), (0, 1.045, 1.035), bevel=.008); k.hose('Body', [(.30, .96, 1.0), (.33, 1.06, 1.03), (.33, 1.13, .95), (.26, 1.12, .84)], .014)
    lamp_box(k, 'Body', 'Lights', (.38, 1.135, .515), .13, 'tail', True); k.box('gunmetal', 'Body', (.14, .10, .07), (0, 1.11, .42), bevel=.010)

# ------------------------------------------------------------------ Passenger Car: light hover scout. An arrow between four big rings
PODS = ((1, -.60), (-1, -.60), (1, .62), (-1, .62)); PX = .42
CARSEATS = ((-.155, .12, .33), (.155, .12, .33), (-.155, .43, .47), (.155, .43, .47))        # miners; the player rides SeatDriver
def TransportCar(k):
    for i, (s, y) in enumerate(PODS):
        b = 'Drive%d' % i; o = 1 if y > 0 else -1
        with k.group(loc=(PX*s, y, .27), rot=(0, 9*s, 0)):
            k.ring('black_steel', b, .236, .200, .135, bevel=.006, verts=30); k.ring('gunmetal', b, .206, .186, .10, bevel=.004, verts=30)
            for j in range(4): k.ring('plate', b, .258, .214, .085, (0, 0, .018), bevel=.008, verts=36, arc=(90*j+5, 90*j+85))          # four pale shroud plates
            for j in range(4):
                with k.group(rot=(0, 0, 90*j)): k.box('gunmetal', b, (.075, .040, .115), (.236, 0, .010), bevel=.008)
            for j in range(3):
                with k.group(rot=(0, 0, 60*j+15)): k.box('gunmetal', b, (.40, .014, .022), (0, 0, .056), bevel=0, detail=False)
            k.cyl('plate_mid', b, .050, .040, (0, 0, .062), bevel=.008, verts=14)
            k.ring('reactor', 'Glow%d' % i, .190, .160, .012, (0, 0, -.030), bevel=0, verts=26, detail=False); k.cyl('char', 'Glow%d' % i, .160, .010, (0, 0, -.040), bevel=0, verts=18, detail=False)
            for j in spin(k, 7): k.box('steel_worn', 'Fan%d' % i, (.140, .052, .008), (.110, 0, .014), (28, 0, 0), bevel=0, detail=False)
            k.cyl('gunmetal', 'Fan%d' % i, .044, .06, (0, 0, .012), bevel=.006, verts=12)
        k.prism('plate_mid', 'Body', [(-.075, -.035), (.075, -.035), (.050, .040), (-.050, .040)], .16, (.215*s, y*.95, .262), axis='X', bevel=.012); k.piston('Body', b, (.17*s, y*.93-o*.13, .32), (.285*s, y-o*.175, .29), .016)
    k.box('black_steel', 'Body', (.48, 1.10, .07), (0, .03, .20), bevel=.012); k.box('gunmetal', 'Body', (.06, 1.04, .05), (.14, .03, .150), bevel=.008, mirror=True)
    # nose: long split wedge, teal spine
    hw = lambda z: .185-(z-.18)*.18
    P = [(-.80, .165), (-1.02, .215), (-1.01, .275), (-.70, .395), (-.42, .475), (-.335, .465), (-.335, .170)]
    Q = wedge(k, 'Nose', P, hw, [None, [('gunmetal', 0, 1)], [('plate', 0, .38), ('accent', .40, .60), ('plate', .62, 1)], [('plate', 0, .30), ('plate', .70, 1)], None, None], gap=.010, th=.022, bevel=.007)
    flank(k, 'plate_mid', 'Nose', [(-.98, .215), (-.98, .275), (-.70, .378), (-.70, .180), (-.79, .180)], hw, th=.02, gap=.008, cut=.08, bevel=.004); flank(k, 'slate', 'Nose', [(-.69, .180), (-.69, .380), (-.42, .455), (-.345, .450), (-.345, .180)], hw, th=.02, gap=.008, cut=.08, bevel=.004)
    q = Q[3]; k.louvre('Nose', (.110, .22, .03), on(q, .5, .5, .004), (-72, 0, 0), n=5)
    k.box('char', 'Nose', (.32, .05, .055), (0, -1.022, .245), bevel=.010, detail=False); k.box('headlamp', 'Lights', (.115, .012, .034), (.080, -1.050, .245), bevel=0, mirror=True, detail=False)
    for s in (1, -1): k.prism('plate', 'Nose', [(.10, -.96), (.205, -.76), (.215, -.60), (.13, -.62)], .024, (0, 0, .225), (0, 0, 0), .006, axis='Z') if s > 0 else k.prism('plate', 'Nose', [(-.10, -.96), (-.13, -.62), (-.215, -.60), (-.205, -.76)], .024, (0, 0, .225), (0, 0, 0), .006, axis='Z')
    # sills
    prof = [(-.41, .185), (-.41, .40), (-.33, .455), (.40, .455), (.50, .38), (.50, .185)]
    for s in (1, -1):
        with k.group(loc=(.305*s, 0, 0)): wedge(k, 'Body', prof, lambda z: .046, [[('plate', 0, 1)], [('plate', 0, 1)], None, [('plate', 0, 1)], [('slate_dark', 0, 1)]], d=.008, th=.014, gap=.006, bevel=.004)
        for a, b in ((-.33, .02), (.03, .40)): plate(k, 'plate', 'Body', [Vector((.305*s+u, y, .458)) for u, y in ((-.052, a), (.052, a), (.052, b), (-.052, b))], th=.026, gap=.008, cut=.18, bevel=.007)
    o = lambda z: .353
    for poly, role in (([(-.40, .195), (-.40, .395), (-.33, .44), (-.12, .44), (-.12, .195)], 'plate_mid'), ([(-.11, .195), (-.11, .44), (.17, .44), (.17, .195)], 'accent'), ([(.18, .195), (.18, .44), (.395, .44), (.49, .37), (.49, .195)], 'plate_mid')): flank(k, role, 'Body', poly, o, th=.02, gap=.010, cut=.10, bevel=.005)
    # windscreen
    with k.group(loc=(0, -.345, .525), rot=(-42, 0, 0)):
        k.box('gunmetal', 'Nose', (.46, .022, .19), bevel=.006); k.box('visor', 'Nose', (.40, .026, .110), (0, 0, .015), bevel=.003, detail=False); k.box('plate', 'Nose', (.49, .038, .045), (0, -.004, .092), bevel=.010); k.box('plate_mid', 'Nose', (.46, .034, .050), (0, -.004, -.068), bevel=.008)
    k.box('char', 'Body', (.52, .86, .03), (0, .04, .235), bevel=.004); k.box('slate_dark', 'Body', (.42, .20, .012), (0, -.21, .254), bevel=.003)
    perch(k, 'Body', -.22, .57, .24)
    k.box('gunmetal', 'Body', (.51, .21, .17), (0, .43, .31), bevel=.010)
    for i, (x, y, z) in enumerate(CARSEATS): seat(k, i, x, y, z-.075*.92, 0, .92)
    # tail: engine block, twin fins, light bar
    P = [(.50, .185), (.50, .47), (.62, .505), (.80, .46), (.90, .34), (.88, .185)]; ht = lambda z: .165-(z-.18)*.10
    Q = wedge(k, 'Tail', P, ht, [None, [('plate', 0, 1)], [('plate', 0, .22), ('plate', .78, 1)], [('plate_mid', 0, 1)], None], gap=.010, th=.022, bevel=.006)
    k.louvre('Tail', (.15, .165, .04), on(Q[2], .5, .5, .006), (-104, 0, 0), n=5); flank(k, 'slate', 'Tail', [(.51, .195), (.51, .46), (.62, .49), (.79, .45), (.88, .34), (.87, .195)], ht, th=.02, gap=.008, cut=.08, bevel=.004)
    for s in (1, -1): k.prism('plate', 'Tail', [(.64, .43), (.80, .40), (1.00, .70), (1.00, .76), (.87, .76)], .034, (.185*s, 0, 0), bevel=.008, axis='X')
    k.box('plate_mid', 'Tail', (.66, .115, .028), (0, .945, .755), (10, 0, 0), bevel=.008); k.box('accent', 'Tail', (.12, .145, .040), (.31, .945, .755), (10, 0, 0), bevel=.012, mirror=True); k.box('tail', 'Lights', (.26, .010, .016), (0, 1.004, .744), bevel=0, detail=False)
    k.ring('plate_mid', 'Tail', .125, .095, .05, (0, .905, .31), bevel=.007, verts=22, axis='Y'); k.cyl('black_steel', 'Core', .092, .04, (0, .905, .31), bevel=.006, verts=18, axis='Y'); k.cyl('reactor', 'Core', .040, .055, (0, .908, .31), bevel=0, verts=12, axis='Y', detail=False)
    for i in range(4):
        with k.group(loc=(0, .925, .31), rot=(0, i*90, 0)): k.box('steel_worn', 'Core', (.020, .02, .040), (0, 0, .066), (0, 0, 24), bevel=0, detail=False)
    k.cyl('burnt', 'Exhaust', .038, .14, (.115, .90, .21), bevel=.005, verts=12, axis='Y', mirror=True); k.cyl('char', 'Exhaust', .027, .02, (.115, .962, .21), bevel=0, verts=10, axis='Y', mirror=True, detail=False)
    k.tube('gunmetal', 'Hoop', [(.315, .60, .38), (.315, .62, .76), (.25, .62, .86), (-.25, .62, .86), (-.315, .62, .76), (-.315, .60, .38)], .024, steps=2); k.box('plate', 'Hoop', (.36, .055, .045), (0, .615, .868), bevel=.007)
    k.box('gunmetal', 'Hoop', (.085, .08, .055), (.10, .605, .920), bevel=.008); eye(k, 'Hoop', .020, (.10, .555, .92)); k.tube('gunmetal', 'Hoop', [(-.23, .63, .85), (-.235, .66, 1.04), (-.24, .70, 1.18)], .007)

# ------------------------------------------------------------------ Dominion Train: tracked engine with a plough, two open wagons
C1, C2 = -.36, .92          # coupling pivots
AX = ((-1.80, 'Root'), (-1.30, 'Root'), (-.80, 'Root'), (-.03, 'Car1'), (.53, 'Car1'), (1.23, 'Car2'), (1.79, 'Car2'))
WAG = (('Car1', -.25, .84), ('Car2', 1.01, 2.08))
TY0, TY1, TZ, TR, LINKS = -1.88, -.74, .285, .225, 28; TL = 2*(TY1-TY0)+2*pi*TR; TX, TW = .545, .27
def track(s):
    """point on the track loop -> y, z, roll in degrees. Bottom run first, moving to the rear"""
    s %= TL; a = TY1-TY0; h = pi*TR
    if s < a: return TY0+s, TZ-TR, 0.
    if s < a+h: t = (s-a)/TR; return TY1+TR*sin(t), TZ-TR*cos(t), math.degrees(t)
    if s < 2*a+h: return TY1-(s-a-h), TZ+TR, 180.
    t = (s-2*a-h)/TR; return TY0-TR*sin(t), TZ+TR*cos(t), 180.+math.degrees(t)
def TransportTrain(k):
    hubs = {'Root': 'Hubs', 'Car1': 'Hubs1', 'Car2': 'Hubs2'}
    for i, (y, par) in enumerate(AX):          # solid axles: both wheels share the bone
        if par == 'Root': wheel(k, 'Wheel%d' % i, TX, y, TZ, .17, 0, True, .185)
        else: wheel(k, 'Wheel%d' % i, .545, y, .245, .21, 12, True)
        k.cyl('gunmetal', 'Wheel%d' % i, .045, .90, (0, y, TZ if par == 'Root' else .245), verts=10, axis='X')
        k.box('black_steel', hubs[par], (.10, .15, .13), (.33, y, .27), bevel=.010, mirror=True)
    p = TL/LINKS
    for i in range(LINKS):
        y, z, a = track(i*p)
        with k.group(loc=(0, y, z), rot=(a, 0, 0)):
            k.box('gunmetal', 'Link%d' % i, (TW, p*.90, .036), (TX, 0, 0), bevel=0, mirror=True, detail=False); k.box('steel_worn', 'Link%d' % i, (TW*.98, p*.30, .030), (TX, 0, -.028), bevel=0, mirror=True, detail=False)
    k.box('black_steel', 'Body', (.66, 1.62, .30), (0, -1.27, .42), bevel=.012)
    for y in (-1.55, -1.05): k.box('gunmetal', 'Hubs', (.05, .09, .10), (TX, y, .43), bevel=0, mirror=True, detail=False)
    # engine hull: a pale armoured wedge, low nose, cab, open reactor deck
    hw = lambda z: .425 if z < .80 else .425-(z-.80)*.28
    P = [(-2.05, .48), (-2.07, .70), (-1.94, .87), (-1.72, .95), (-1.55, 1.20), (-1.20, 1.235), (-1.10, .97), (-.44, .95), (-.42, .48)]
    Q = wedge(k, 'Body', P, hw, [[('slate_dark', 0, .30), ('slate_dark', .70, 1)], [('plate', 0, .36), ('accent', .38, .62), ('plate', .64, 1)], [('plate', 0, .36), ('accent', .38, .62), ('plate', .64, 1)], [('slate_dark', 0, 1)], [('plate', 0, .60), ('plate_mid', .62, 1)], [('slate_dark', 0, 1)], None, None], th=.036, gap=.016, bevel=.010)
    k.louvre('Body', (.32, .19, .05), on(Q[0], .5, .5, .008), (2, 0, 0), n=5)
    q = Q[3]
    for a, b in ((.04, .32), (.345, .655), (.68, .96)): plate(k, 'visor', 'Body', sub(q, a, b, .22, .72), th=.02, gap=0, lift=.012, cut=.12, bevel=0, detail=False)
    plate(k, 'plate', 'Body', sub(q, -.01, 1.01, .84, 1.06), th=.06, gap=0, lift=.036, cut=.12, bevel=.010)
    flank(k, 'plate_mid', 'Body', [(-2.03, .56), (-2.05, .695), (-1.93, .85), (-1.73, .92), (-1.73, .56)], hw, th=.034, gap=.012, cut=.08, bevel=.007); flank(k, 'plate_mid', 'Body', [(-1.72, .56), (-1.72, .925), (-1.56, 1.17), (-1.36, 1.19), (-1.36, .56)], hw, th=.034, gap=.012, cut=.08, bevel=.007)
    flank(k, 'plate', 'Body', [(-1.35, .56), (-1.35, 1.19), (-1.215, 1.205), (-1.11, .95), (-1.02, .945), (-1.02, .56)], hw, th=.034, gap=.012, cut=.08, bevel=.007); flank(k, 'plate_mid', 'Body', [(-1.01, .56), (-1.01, .945), (-.45, .93), (-.435, .56)], hw, th=.034, gap=.012, cut=.10, bevel=.007)
    flank(k, 'visor', 'Body', [(-1.58, .99), (-1.52, 1.10), (-1.38, 1.12), (-1.38, .99)], hw, lift=.006, th=.01, gap=0, cut=.08, bevel=0, detail=False)
    # track guards: pale shelf over the middle, the ends stay open so the links show
    for y0, y1, r in ((-1.70, -1.33, 'plate'), (-1.32, -.95, 'plate')): k.box(r, 'Body', (.25, y1-y0-.014, .036), (.540, (y0+y1)/2, .600), bevel=.012, mirror=True)
    k.box('gunmetal', 'Body', (.022, .74, .060), (.660, -1.325, .580), bevel=0, mirror=True, detail=False)
    for y in (-1.66, -.99): k.box('gunmetal', 'Body', (.22, .05, .05), (.50, y, .575), bevel=0, mirror=True, detail=False)
    k.cyl('plate_mid', 'Body', .110, .036, (-.19, -1.38, 1.235), (6, 0, 0), bevel=.008, verts=18); k.box('steel_worn', 'Body', (.022, .10, .014), (-.19, -1.38, 1.262), (6, 0, 35), bevel=.003, detail=False)
    k.box('gunmetal', 'Body', (.15, .12, .09), (.20, -1.44, 1.265), bevel=.012); eye(k, 'Body', .030, (.20, -1.512, 1.27)); k.tube('gunmetal', 'Body', [(.29, -1.26, 1.21), (.295, -1.25, 1.40), (.30, -1.22, 1.56)], .008)
    # plough: two layered blades on rams, bare steel edge
    for s in (1, -1):
        with k.group(loc=(0, -2.24, .32), rot=(0, 0, 22*s)):
            k.box('gunmetal', 'Plough', (.74, .06, .44), (.36*s, .02, .03), (12, 0, 0), bevel=.010)
            for a, b, role in ((.02, .245, 'plate'), (.255, .49, 'plate'), (.50, .735, 'plate_mid')): k.box(role, 'Plough', (b-a, .050, .33), (s*(a+b)/2, -.020, .070), (12, 0, 0), bevel=.014)
            k.box('steel_worn', 'Plough', (.78, .060, .095), (.365*s, -.045, -.175), (12, 0, 0), bevel=.012)
            for x in (.12, .37, .62): stud(k, 'Plough', [(s*x, -.082, -.165)], (0, -1, .2), .013); k.box('gunmetal', 'Plough', (.034, .12, .32), (s*(x+.02), .075, .02), (12, 0, 0), bevel=.005, detail=False)
        k.piston('Plough', 'Body', (.24*s, -2.16, .38), (.24*s, -1.95, .46), .032)
    k.box('gunmetal', 'Plough', (.46, .20, .12), (0, -2.09, .35), bevel=.010)
    headlight(k, 'Body', 'Lights', (.31, -2.075, .635), .18, .045)
    # reactor deck: glowing drum in a pale clamped ring (quarter symmetry)
    k.cyl('char', 'Body', .345, .10, (0, -.78, .97), bevel=.010, verts=26); k.ring('plate', 'Body', .355, .285, .08, (0, -.78, 1.03), bevel=.014, verts=32)
    k.ring('reactor', 'Core', .270, .215, .03, (0, -.78, 1.055), bevel=0, verts=28, detail=False)
    k.lathe('gunmetal', 'Core', [(0, -.10), (.20, -.10), (.215, -.06), (.215, .02), (.19, .045), (.19, .075), (.15, .105), (0, .11)], (0, -.78, 1.15), verts=26, bevel=0); k.cyl('reactor', 'Core', .060, .02, (0, -.78, 1.265), bevel=0, verts=14, detail=False); k.ring('steel_worn', 'Core', .100, .062, .028, (0, -.78, 1.263), bevel=.005, verts=20)
    for i in range(4):
        with k.group(loc=(0, -.78, 1.15), rot=(0, 0, 90*i)): k.box('plate_mid', 'Core', (.075, .13, .15), (.212, 0, -.005), bevel=.014)
        with k.group(loc=(0, -.78, 1.15), rot=(0, 0, 90*i+45)): k.ring('burnt', 'Core', .040, .022, .05, (.185, 0, .04), bevel=0, axis='X', detail=False)
    for s in (45, 135, 225, 315):
        with k.group(loc=(0, -.78, 0), rot=(0, 0, s)): k.prism('plate', 'Body', [(.31, .95), (.43, .95), (.44, 1.11), (.36, 1.27), (.30, 1.28), (.345, 1.10)], .095, bevel=.012)
    k.hose('Body', [(.30, -.50, .98), (.36, -.44, 1.05), (.30, -.42, 1.11), (.22, -.50, 1.04)], .017); k.hose('Body', [(-.30, -.50, .98), (-.38, -.45, 1.04), (-.36, -.42, .91), (-.30, -.42, .79)], .017)
    k.cyl('burnt', 'Exhaust', .052, .36, (.345, -1.09, 1.11), bevel=.006, verts=14, mirror=True); k.ring('gunmetal', 'Exhaust', .064, .042, .06, (.345, -1.09, 1.30), bevel=.004, mirror=True); k.cyl('char', 'Exhaust', .042, .02, (.345, -1.09, 1.295), bevel=0, verts=10, mirror=True, detail=False)
    for c, (bone, y0, y1) in enumerate(WAG):
        m = (y0+y1)/2; L = y1-y0; li = 'Lights%d' % (c+1)
        for i in range(4): k.ring('rubber', bone, .150-.012*(i % 2), .10, .036, (0, y0-.125+i*.036, .46), bevel=.008, verts=14, axis='Y', detail=False)
        k.ring('gunmetal', bone, .180, .12, .04, (0, y0-.005, .46), bevel=.008, verts=18, axis='Y')
        for s in (1, -1): k.hose(bone, [(.24*s, y0+.02, .50), (.27*s, y0-.05, .44), (.26*s, y0-.12, .46)], .013)
        k.box('black_steel', bone, (.66, L-.04, .20), (0, m, .41), bevel=.010); k.box('char', bone, (1.08, L-.02, .07), (0, m, .56), bevel=.008)
        for i in range(3): k.box('slate_dark', bone, (.42, (L-.16)/3-.012, .014), (0, y0+.08+(i+.5)*(L-.16)/3, .602), bevel=.004)
        for y in (m-.28, m+.28): fender(k, bone, y, .585, .690, .585, .50, .07, 'gunmetal', 'plate_mid')
        boards(k, bone, [y0+.07, m, y1-.07], .600, .885, .565, .600, ['plate_mid', 'accent'] if c == 0 else ['accent', 'plate_mid'], .036)
        rail(k, bone, .588, y0+.03, y1-.03, .930, .062, 'plate', 2)
        for j, y in enumerate((y0+.040, y1-.040)):          # end bulkheads
            f = -1 if j == 0 else 1
            k.prism('black_steel', bone, [(-.57, .58), (.57, .58), (.57, .90), (.47, 1.01), (-.47, 1.01), (-.57, .90)], .050, (0, y, 0), bevel=0, detail=False)
            for a, b, r in ((-.57, -.20, 'plate_mid'), (-.19, .19, 'slate'), (.20, .57, 'plate_mid')):
                t = lambda x: 1.0 if abs(x) < .47 else 1.0-(abs(x)-.47)*1.1
                pts = [(a, .59), (b, .59), (b, t(b))]+([(.47, 1.0)] if b > .47 else [])+([(-.47, 1.0)] if a < -.47 else [])+[(a, t(a))]; pts = pts if f < 0 else pts[::-1]
                plate(k, r, bone, [Vector((x, y+f*.036, z)) for x, z in pts], th=.024, gap=.012, cut=.08, bevel=.006)
            k.box('plate', bone, (.96, .090, .042), (0, y, 1.028), bevel=.008)
        for i in range(4):
            for s in (0, 1): seat(k, c*8+i*2+s, (.385 if s else -.385), y0+.17+i*(L-.34)/3, .595, 90 if s == 0 else -90, 1.)
    perch(k, 'Car1', .02, .98, .60)
    drive(k, 'Car2', 'Blink', 2.13, .68, .245, 'reactor', 'plate_mid'); lamp_box(k, 'Car2', 'Lights2', (.42, 2.115, .70), .13, 'tail', True)

# ------------------------------------------------------------------ rigs. Seat pivots sit on the cushion, +up is up.
def seats(pos, par): return {'Seat%d' % i: (p, par) for i, p in enumerate(pos)}
def lr(n, p, par): return {n+'_L': (p, par), n+'_R': ((-p[0], p[1], p[2]), par)}
R0 = {'Root': ((0, 0, 0), None)}
TRUCK = {**R0, 'Hubs': ((0, 0, .27), 'Root'), 'Body': ((0, 0, .40), 'Root'), 'Chest': ((0, -.6, .86), 'Body'), 'Cab': ((0, -.50, .46), 'Body'), 'Roof': ((0, -.50, 1.16), 'Cab'), 'Lights': ((0, 0, .5), 'Body'),
 **lr('Side', (.54, .28, .61), 'Body'), 'Cage': ((0, .30, .87), 'Body'), 'Exhaust': ((0, -.52, .96), 'Body'), 'Core': ((0, 1.13, .73), 'Body'),
 **{b: v for i, y in enumerate(WY) for b, v in lr('Wheel%d' % i, (.515, y, WR), 'Root').items()},
 **seats([((.385 if s else -.385), -.24+i*.255, .708) for i in range(5) for s in (0, 1)], 'Body'), 'SeatDriver': ((0, -.12, .98), 'Body')}
CAR = {**R0, 'Body': ((0, 0, .22), 'Root'), 'Chest': ((0, 0, .47), 'Body'), 'Nose': ((0, -.34, .22), 'Body'), 'Tail': ((0, .50, .22), 'Body'), 'Hoop': ((0, .60, .40), 'Body'), 'Lights': ((0, 0, .28), 'Body'),
 'Core': ((0, .92, .31), 'Tail'), 'Exhaust': ((0, .88, .22), 'Tail'), **{'Drive%d' % i: ((PX*s, y, .27), 'Body') for i, (s, y) in enumerate(PODS)},
 **{n+'%d' % i: ((PX*s, y, .27), 'Drive%d' % i) for n in ('Fan', 'Glow') for i, (s, y) in enumerate(PODS)},
 **seats(CARSEATS, 'Body'), 'SeatDriver': ((0, -.22, .57), 'Body')}
TRAIN = {**R0, 'Hubs': ((0, -1.27, .27), 'Root'), 'Body': ((0, -1.25, .42), 'Root'), 'Chest': ((0, -1.3, .95), 'Body'), 'Plough': ((0, -2.07, .32), 'Body'), 'Lights': ((0, -1.25, .6), 'Body'), 'Core': ((0, -.78, 1.15), 'Body'), 'Exhaust': ((0, -1.09, 1.0), 'Body'),
 'Car1': ((0, C1, .46), 'Root'), 'Car2': ((0, C2, .46), 'Car1'), 'Hubs1': ((0, .25, .24), 'Car1'), 'Hubs2': ((0, 1.51, .24), 'Car2'), 'Lights1': ((0, .3, .5), 'Car1'), 'Lights2': ((0, 1.5, .5), 'Car2'), 'Blink': ((0, 2.10, .68), 'Car2'),
 **{'Wheel%d' % i: ((0, y, TZ if p == 'Root' else .245), p) for i, (y, p) in enumerate(AX)}, **{'Link%d' % i: ((0, *track(i*TL/LINKS)[:2]), 'Root') for i in range(LINKS)},
 **{'Seat%d' % (c*8+i*2+s): (((.385 if s else -.385), y0+.17+i*(y1-y0-.34)/3, .673), b) for c, (b, y0, y1) in enumerate(WAG) for i in range(4) for s in (0, 1)}, 'SeatDriver': ((0, .02, .98), 'Car1')}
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
            for i, b in enumerate(wheels): P.loc(b, 0, 0, max(0., .030*S(t, 2, .17*(i//2)+(.5 if b.endswith('_R') else 0))))
        if car: P.loc('Body', 0, 0, .03+.014*S(t, 2)); P.rot('Body', 5+1.2*S(t, 2, .2), 1.6*S(t, 1), 0)
        else: P.loc('Body', 0, 0, .010+.016*S(t, 2)+.005*S(t, 5)); P.rot('Body', -1.2+1.1*S(t, 2, .2), 1.5*S(t, 1), 0)
        if train:
            for i in range(LINKS):
                a, b = track(i*TL/LINKS), track((i/LINKS+t)*TL); P.loc('Link%d' % i, 0, b[0]-a[0], b[1]-a[1]); P.rot('Link%d' % i, b[2]-a[2], 0, 0)
            for j, b in enumerate(('Car1', 'Car2')): P.loc(b, 0, 0, .008+.008*S(t, 2, .3*(j+1))); P.rot(b, .45*S(t, 2, .3*j+.1), 1.1*S(t, 1, .25*(j+1)), 0)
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
    SC = (__import__('tempfile').gettempdir().replace(chr(92),'/')+"/nightfall/scratchpad/"); D = SC+"night-probe/"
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
    if 'shots' in flags or 'raw' in flags or 'look' in flags:
        ac.use(arm, 'Idle', 0)
        ac.tiles(D+name+'_look.png', [((0, 0, .5), d, 35, 32), ((0, 0, .5), d, 205, 38), ((0, 0, .4), d, 0, 53), ((0, 0, .5), d, 90, 10)], 800, 700, 2)
    if 'shots' in flags:
        for a in ('Move', 'Cast', 'Death', 'Spawn'): ac.sheet(D+name+'_'+a+'.png', arm, a, 6, (0, 0, .5), d*1.15, 35, 32, 330, 300)
    if 'verify' in flags: ac.verify(name)
if __name__ == '__main__' and '--' in sys.argv:
    a = sys.argv[sys.argv.index('--')+1:]; main(a[0], a[1:])
