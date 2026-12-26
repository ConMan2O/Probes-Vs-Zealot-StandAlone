"""Strider: a low four-legged crab that walks. Three gait cycles in the one second Move clip = 4.5 m, so every planted foot runs back at exactly 4.5 m/s."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from probe_kit import *
A, B, C = (.125, -.260, .400), (.225, -.390, .330), (.120, -.520, .300)
LEG = {'F': ((.205, -.185, .455), (.450, -.405, .735), (.600, -.545, .085)), 'B': ((.205, .205, .455), (.450, .425, .735), (.600, .565, .085))}
EYE = (0, -.300, .515)
BONES = {'Root': ((0, 0, 0), (0, 0, .15), None), 'Body': ((0, 0, .46), (0, 0, .60), 'Root'), 'Core': ((0, .02, .64), (0, .02, .73), 'Body'), 'Chest': ((0, 0, .46), (0, -.1, .46), 'Body', False), 'Eye': (EYE, (0, -.42, .515), 'Body'), 'Muzzle': ((0, -.62, .30), (0, -.72, .28), 'Body', False),
 'Shell_L': ((.05, 0, .60), (.15, 0, .58), 'Body'), 'Antenna': ((-.10, .235, .60), (-.11, .30, .74), 'Body'), **arm_bones(A, B, C, .95)}
for e, (h, n, a) in LEG.items(): BONES.update({f'Leg{e}1_L': (h, n, 'Body'), f'Leg{e}2_L': (n, a, f'Leg{e}1_L'), f'Foot{e}_L': (a, (a[0], a[1], a[2]-.07), f'Leg{e}2_L')})
hand = Arms(A, B, C)
def leg(P, e, s, at, pitch=0):
    g = 1 if s == 'L' else -1; h, n, a = map(Vector, LEG[e]); u = (a-h).normalized(); p = n-h; p = (p-u*p.dot(u)).normalized(); f = lambda v: (v[0]*g, v[1], v[2])
    P.ik(f'Leg{e}1_{s}', f'Leg{e}2_{s}', f'Foot{e}_{s}', f(at), f(p), (pitch, 0, 0), rest_pole=f(p))
ALL = [(e, s) for e in 'FB' for s in 'LR']
def stand(P, k=0, only=ALL):         # k spreads (+) or draws in (-) the feet
    for e, s in only: a = LEG[e][2]; leg(P, e, s, (a[0]*(1+k), a[1]*(1+k), a[2]))
STEP = 4.5/3/2                       # metres a foot travels while planted: 3 cycles a second, on the ground half of each
def gait(p):
    """phase 0..1 -> (y offset, lift, foot pitch); planted for the first half"""
    p %= 1.
    if p <= .5+1e-6: return STEP*(p/.5-.5), 0, 0
    q = (p-.5)/.5; e = q*q*(3-2*q); return STEP*(.5-e), .17*sin(pi*q)**.8, 28*sin(pi*min(1, q*1.25))*(1-q)
def move(P, t, f):
    a = 2*pi*t*3; P.loc('Body', .010*sin(a), 0, -.030+.012*sin(2*a+.6)); P.rot('Body', 5+1.2*sin(2*a), 2.2*sin(a), 2.0*sin(a+.5)); P.rot('Eye', -4-1.2*sin(2*a), -2.*sin(a), -1.6*sin(a+.5))
    for e, s in ALL:
        y, z, p = gait(f/10+(0 if (e, s) in (('F', 'L'), ('B', 'R')) else .5)); h = LEG[e][2]; leg(P, e, s, (h[0]-.02, h[1]+y, h[2]+z), p)
    for s, o in (('L', 0), ('R', pi)): hand(P, s, (.004*sin(a+o), .05+.010*sin(a+o), .02+.008*sin(2*a+o)), 0, -8+4*sin(a+o))
    claws(P, 4+3*sin(2*a)); sym(P, 'Shell', 0, -1.5+sin(2*a)); P.rot('Antenna', 12+7*sin(2*a-1), 4*sin(a-.6)); P.scale('Core', 1.06+.03*sin(2*a))
def idle(P, t, f):
    """4 s: feet stay down, the body sways above them, the head searches; one forefoot feels the ground"""
    a = 2*pi*t; K = lambda *k: ac.curve(t, [(0, 0), *k, (1, 0)])
    look = K((.08, 0), (.14, 22, 'out'), (.20, 18), (.33, 21), (.39, -26, 'out'), (.46, -21), (.60, -25), (.66, 6, 'out'), (.80, 3), (.86, 0)); nod = K((.10, 0), (.16, 7, 'out'), (.30, 4), (.38, -3), (.44, 10, 'out'), (.58, 6), (.68, 0)); tap = K((.70, 0), (.75, 1, 'out'), (.79, .15), (.83, .8, 'out'), (.88, 0, 'in'))
    P.loc('Body', .010*sin(a)-.018*tap, .006*sin(a+1)+.012*tap, .010*sin(2*a)-.012); P.rot('Body', 1.2*sin(2*a+1), 1.4*sin(a)-1.5*tap, .16*look); P.rot('Eye', nod+1.0*sin(4*a), 0, look)
    stand(P, 0, [q for q in ALL if q != ('F', 'L')]); h = LEG['F'][2]; leg(P, 'F', 'L', (h[0], h[1]-.05*tap, h[2]+.09*tap), 14*tap)
    tl = K((.16, 0), (.22, 1, 'out'), (.36, 1), (.42, 0)); tr = K((.46, 0), (.52, 1, 'out'), (.66, 1), (.72, 0))
    for s, o, w in (('L', 0, tl), ('R', 1.3, tr)): hand(P, s, (.006*sin(a+o)-.02*w, .008*sin(a+o)-.025*w, .008*sin(2*a+o)+.045*w), 4*sin(a+o)-12*w, 5*sin(a+o)-18*w); claws(P, 6+4*sin(2*a+o)+w*(14+12*sin(2*pi*t*22)), s)
    sym(P, 'Shell', 0, -1.5-1.5*sin(2*a)); P.rot('Antenna', 4*sin(2*a-.8)-7*tap, 3*sin(4*a)); P.scale('Core', 1+.09*sin(4*a))
def work(P, t, f):
    a = 2*pi*t; sw = .5+.5*tanh(3.2*sin(a))/tanh(3.2); P.loc('Body', .022*(2*sw-1), -.045+.008*sin(2*a), -.055+.006*sin(4*a)); P.rot('Body', 9+1.2*sin(2*a), 3*(2*sw-1), 4*(1-2*sw)); P.rot('Eye', 9+2*sin(6*a), 0, 11*(2*sw-1)); stand(P)
    for s, w in (('L', sw), ('R', 1-sw)):
        u = sin(6*a)*w; v = cos(6*a)*w; hand(P, s, (-.03*w+.022*u, -.055-.025*w+.014*v, -.03-.05*w+.018*v), -6-10*w+7*u, 6+22*w+6*v); claws(P, 22-14*w+8*w*sin(12*a), s)
    sym(P, 'Shell', 0, -7-2.5*sin(2*a)); P.rot('Antenna', -6+5*sin(4*a), 5*(2*sw-1)); P.scale('Core', 1.08+.09*sin(6*a))
def hit(P, t, f):
    k = ac.curve(f, [(0, 0), (2, 1, 'out'), (9, 0)]); j = k*sin(f*2.3); P.loc('Body', 0, .09*k, -.07*k); P.rot('Body', -12*k, 9*j, 7*k); P.rot('Eye', -8*k, 0, -10*k); stand(P); [hand(P, s, (.04*k, .04*k, .05*k), 20*k, -25*k) for s in 'LR']; claws(P, 6+28*k); sym(P, 'Shell', 0, -10*k); P.rot('Antenna', -30*k)
def cast(P, t, f):
    g = ac.curve(f, [(0, 0), (6, 1), (9, 0, 'in')]); o = ac.curve(f, [(6, 0), (9, 1, 'out'), (14, 1), (22, 0)]); P.loc('Body', 0, .03*o, -.09*g+.09*o); P.rot('Body', 8*g-14*o); P.rot('Eye', -6*o); stand(P)
    for s in 'LR': hand(P, s, ac.spline(f, [(0, (0, 0, 0)), (6, (-.04, .05, .02)), (9.5, (.10, .02, .10)), (14, (.10, .02, .10)), (22, (0, 0, 0))]), 34*o, -26*o)
    claws(P, 6-10*g+36*o); sym(P, 'Shell', 0, 5*g-26*o); symloc(P, 'Shell', .02*o, 0, .015*o); P.scale('Core', 1-.25*g+.32*o); P.rot('Antenna', -20*o)
def death(P, t, f):
    """the legs give way one side first, the hull drops at frame 23"""
    C = lambda *k: ac.curve(f, list(k)); P.loc('Body', C((0, 0), (17, .03), (36, .05)), C((0, 0), (5, .06), (36, .05)), C((0, 0), (5, .05, 'out'), (14, -.10), (17, -.08), (23, -.285, 'in'), (26, -.265, 'out'), (30, -.285), (36, -.285))); P.rot('Body', C((0, 0), (5, -12, 'out'), (17, 8), (23, 2), (36, 2)), C((0, 0), (5, 6), (14, -13), (23, -4), (36, -4)), C((0, 0), (17, 9), (36, 11)))
    for i, (e, s) in enumerate(ALL):
        k = C((4+i, 0), (14+i, .10), (23, .20, 'in'), (36, .22)); up = .10*C((3+i, 0), (6+i, 1, 'out'), (11+i, 0)); h = LEG[e][2]; leg(P, e, s, (h[0]*(1+k*1.2), h[1]*(1+k), h[2]+up), 0)
    for s in 'LR': P.rot('ArmA_'+s, C((0, 0), (5, -30), (17, -20), (23, -8), (36, -8))); P.rot('ArmB_'+s, C((0, 0), (5, -40), (17, -26), (23, -32), (36, -34)))
    claws(P, C((0, 6), (5, 40), (20, 20), (36, 4))); k = C((3, 0), (17, 1), (36, 1)); sym(P, 'Shell', 0, -26*k); P.loc('Shell_L', .03*k, 0, .01*k); P.rot('Eye', C((0, 0), (17, -10), (23, 18), (36, 20))); P.scale('Core', C((0, 1), (5, 1.25), (12, .5), (15, 1.1), (20, .3), (27, .6), (33, .12), (36, .1))); P.rot('Antenna', C((0, 0), (17, 30), (20, -30), (26, 24), (36, 18)))
def spawn(P, t, f):
    """drops out of the light folded up, legs shoot out and catch it"""
    C = lambda *k: ac.curve(f, list(k)); P.scale('Root', C((0, .04), (9, 1.12, 'out'), (13, .97), (17, 1), (26, 1))); z = C((0, .35), (9, .16), (13, -.13), (19, .03), (26, 0)); P.loc('Body', 0, 0, z); P.rot('Body', C((0, 0), (13, 5), (26, 0)), 0, C((0, -240), (11, 0, 'out'), (26, 0)))
    q = C((0, 1), (4, 1), (11, 0), (26, 0)); r = radians(C((0, -240), (11, 0, 'out'), (26, 0)))
    for e, s in ALL:
        h = LEG[e][2]; g = 1 if s == 'L' else -1; x, y = h[0]*(1-.42*q)*g, h[1]*(1-.42*q); leg(P, e, s, ((x*cos(r)-y*sin(r))*g, x*sin(r)+y*cos(r), h[2]+C((0, .42), (9, .12), (12, 0), (26, 0))), 0)
    u = C((5, 1), (16, 0), (26, 0)); [hand(P, w, None, 0, 0) if False else (P.rot('ArmA_'+w, 30*u), P.rot('ArmB_'+w, -60*u)) for w in 'LR']; claws(P, 6+C((12, 0), (17, 30), (26, 0))); sym(P, 'Shell', 0, C((0, 0), (12, 0), (16, -26), (22, -4), (26, 0))); P.scale('Core', C((0, 1.3), (10, 1.25), (20, 1), (26, 1)))
def ride(P, t, f):
    a = 2*pi*t; P.scale('Root', .70); P.loc('Body', 0, .03, -.285+.004*max(0, sin(4*a))); P.rot('Body', -8+1.2*sin(2*a), 1.5*sin(a), 0); P.rot('Eye', 2+2*sin(2*a), 0, 16*ac.spline(t, [(0, 0), (.15, 1), (.35, 1), (.55, -1), (.75, -1), (1, 0)]))
    for e, s in ALL: leg(P, e, s, (.36, -.33 if e == 'F' else .40, .10), 0)
    for s, o in (('L', 0), ('R', pi)): hand(P, s, None, 14, 10, at=(.10, -.40+.006*sin(a+o), .06+.010*sin(a+o)))
    claws(P, -4); P.scale('Core', 1+.06*sin(2*a)); P.rot('Antenna', 6*sin(4*a), 3*sin(2*a))
def geo():
    dye(dict(bone='77716a', bone_dark='4a4742', slate='39434b', slate_dark='22282d', mark_teal='8a5a1c'), ('ff9a30', 'fff0d0'))
    k = Kit('Runner_Strider', seed=21, groove=.0040, scale=.62, wear=.55); k.centre = Vector((0, .02, .44))
    back = dome(-.265, .330, [(0, .150), (.30, .262), (.60, .250), (1, .120)], [(0, .575), (.30, .640), (.60, .655), (1, .560)], [(0, .470), (.5, .455), (1, .480)], p=3.2)
    k.shell('black_steel', 'Body', [(.335, .09, .15, -180, 180, .02), (.375, .16, .225, -180, 180, .02), (.47, .215, .275, -180, 180, .02), (.56, .195, .255, -180, 180, .02), (.615, .10, .16, -180, 180, .02)], .03, 14, power=2.8)
    # carapace: broad crab shell, three rows, open spine
    k.surface('bone', 'Shell_L', back, [(.555, .735, .03, .36, None, .010, .14), (.555, .760, .375, .70, None, .016, .10), (.555, .730, .715, .97, None, .008, .20)], th=.022, gap=.008, **M)
    k.surface('bone_dark', 'Shell_L', back, [(.745, .930, .06, .36, None, .006, .20), (.770, .940, .385, .69, None, .012, .14), (.740, .900, .705, .92, None, .004, .22)], th=.020, gap=.008, **M)
    k.surface('mark_teal', 'Shell_L', back, [(.605, .628, .42, .66, None, .0185, .05), (.605, .628, .09, .32, None, .0125, .05)], th=.006, gap=.002, **MN)
    k.surface('bone', 'Shell_L', back, [(.655, .735, .42, .54, None, .0205, .10), (.655, .735, .555, .66, None, .0205, .10)], th=.008, gap=.004, **MN)
    for i in range(4): k.surface('black_steel', 'Shell_L', back, [(.820, .905, .46+.034*i, .478+.034*i, None, .0150, .2)], th=.006, gap=0, res=.05, **MN)
    k.bolts('steel_worn', 'Shell_L', [Vector(back(u, v))+Vector((0, 0, .015+e)) for u, v, e in ((.58, .40, .006), (.58, .67, .006), (.585, .06, 0), (.585, .33, 0), (.735, .40, .003), (.735, .67, .003))], .0065, (0, 0, 1), **M)
    k.surface('slate', 'Body', back, [(.448, .552, .03, .26, None, .004, .10), (.448, .552, .73, .97, None, .004, .10)], th=.024, gap=.005)
    k.box('char', 'Body', (.082, .270, .03), (0, .02, .628), bevel=.004, **N); k.box('soulglow', 'Core', (.036, .200, .012), (0, .02, .645), bevel=.003, **N)
    for x in (-1, 1): k.box('gunmetal', 'Body', (.016, .285, .034), (x*.045, .02, .652), (0, x*10, 0), .004)
    for i in range(4): k.box('gunmetal', 'Body', (.092, .034, .016), (0, -.082+.068*i, .666), bevel=.004, taper=(.8, .8), **N)
    # chin, belly, tail pack with two canisters
    k.prism('slate_dark', 'Body', [(-.17, .47), (.17, .47), (.13, .355), (-.13, .355)], .050, (0, -.235, 0), axis='Y', bevel=.012); k.louvre('Body', (.13, .040, .016), (0, -.262, .395), n=3)
    k.box('gunmetal', 'Body', (.17, .30, .045), (0, .03, .335), bevel=.012, taper=(1.25, 1.1)); k.cyl('black_steel', 'Body', .055, .030, (0, .03, .305), bevel=.006, **N)
    k.box('gunmetal', 'Body', (.27, .080, .070), (0, .300, .520), (-10, 0, 0), .012)
    for x in (-1, 1):
        k.cyl('slate', 'Body', .046, .150, (x*.085, .345, .575), axis='X', bevel=.012); k.ring('steel_worn', 'Body', .050, .042, .016, (x*.085, .345, .575), axis='X', bevel=.002, **N); k.cyl('black_steel', 'Body', .030, .164, (x*.085, .345, .575), axis='X', bevel=.004, **N)
    k.louvre('Body', (.16, .050, .020), (0, .345, .500), (0, 0, 180), 3); k.box('lamp_amber', 'Body', (.030, .010, .010), (.115, .345, .497), bevel=.002, **N); k.box('lamp_amber', 'Body', (.030, .010, .010), (-.115, .345, .497), bevel=.002, **N)
    k.tube('black_steel', 'Antenna', [(-.110, .240, .600), (-.115, .280, .70), (-.125, .345, .83)], lambda t: .0055*(1-t*.6)); k.cyl('gunmetal', 'Antenna', .013, .040, (-.110, .243, .612), bevel=.003, verts=12, **N); k.sphere('lamp_amber', 'Antenna', .007, (-.125, .346, .832), seg=8)
    # head: one large eye in a ball between armoured lids
    X, Y, Z = EYE; H = (0, -.355, .515); k.cyl('black_steel', 'Eye', .062, .14, (0, -.270, .505), axis='Y', bevel=.008); k.cables('Body', [(.055, -.20, .47), (.075, -.255, .445), (.055, -.27, .46)], 2, .007, .006, **M)
    k.sphere('gunmetal', 'Eye', .102, H, seg=18); k.lens('Eye', .078, (0, -.472, .515), depth=.8); k.ring('soulglow', 'Eye', .060, .053, .008, (0, -.478, .515), axis='Y', bevel=.001, verts=26, **N)
    lid = lambda r0, a0, a1, b0, b1: (lambda u, v: tuple(Vector(H)+r0*Vector((sin(radians(a0+(a1-a0)*u))*cos(radians(b0+(b1-b0)*v)), -cos(radians(a0+(a1-a0)*u))*cos(radians(b0+(b1-b0)*v)), sin(radians(b0+(b1-b0)*v))))))
    k.centre = Vector(H)
    k.surface('bone', 'Eye', lid(.128, -98, 98, 34, 84), [(.0, .33, 0, 1, 'bone_dark', 0, .10), (.33, .67, 0, 1, None, .006, .10), (.67, 1, 0, 1, 'bone_dark', 0, .10)], th=.022, gap=.006, res=.03)
    k.surface('slate_dark', 'Eye', lid(.124, -88, 88, -72, -36), [(0, 1, 0, 1, None, 0, .12)], th=.020, res=.03); k.prism('bone', 'Eye', [(-.500, .575), (-.400, .650), (-.300, .655), (-.335, .625), (-.420, .610)], .044, axis='X', bevel=.007)
    for g in 'x': k.cyl('gunmetal', 'Eye', .040, .034, (.112, -.350, .515), axis='X', bevel=.007, **M); k.bolts('steel_worn', 'Eye', [(.130, -.350, .515)], .013, (1, 0, 0), **M)
    k.lens('Eye', .017, (.060, -.455, .595), (6, 0, 0), depth=1.2); k.centre = Vector((0, .02, .44))
    arm(k, A, B, C, .95); k.cyl('gunmetal', 'Body', .046, .06, (A[0]-.02, A[1]+.03, A[2]+.01), axis='Y', bevel=.008, **M)
    # legs
    for e, (h, n, a) in LEG.items():
        h, n, a = map(Vector, (h, n, a)); out = Vector((n.x-h.x, n.y-h.y, 0)).normalized(); g = 1 if e == 'B' else -1; L1, L2 = (n-h).length, (a-n).length; l1, l2, ft = f'Leg{e}1_L', f'Leg{e}2_L', f'Foot{e}_L'
        k.box('gunmetal', 'Body', (.10, .11, .11), h-out*.055, (0, 0, g*45), .018, **M); k.sphere('gunmetal', l1, .060, h, seg=16, **M)
        with k.along(h, n, out):
            k.cyl('black_steel', l1, .052, .100, axis='Y', bevel=.008, **M); k.cyl('steel_worn', l1, .028, .114, axis='Y', bevel=.005, verts=14, **MN)
            for y in (-.026, .026): k.box('gunmetal', l1, (.046, .016, L1), (0, y, L1/2), bevel=.005, **M)
            k.shell('bone', l1, [(L1*.16, .046, .052, -160, 160), (L1*.45, .066, .064, -172, 172), (L1*.80, .050, .054, -158, 158)], .013, 7, rot=(0, 0, -90), power=3.2, bevel=.005, **M)
            k.shell('slate', l1, [(L1*.30, .0725, .0705, -38, 38), (L1*.45, .0745, .0725, -42, 42), (L1*.64, .0665, .0675, -36, 36)], .010, 5, rot=(0, 0, -90), power=3.2, bevel=.002, **MN)
            k.piston(l1, l1, (.058, 0, L1*.05), (.060, 0, L1*.93), .012, **M)
        with k.along(n, a, out):
            k.cyl('black_steel', l2, .056, .092, axis='Y', bevel=.010, **M); k.cyl('steel_worn', l2, .034, .106, axis='Y', bevel=.005, verts=14, **MN)
            k.box('gunmetal', l2, (.050, .044, L2*.97), (0, 0, L2*.485), bevel=.007, taper=(.55, .62), **M)
            k.shell('bone', l2, [(-.055, .030, .034, -120, 120, 0, 0), (.02, .062, .052, -128, 128), (L2*.22, .064, .056, -128, 128), (L2*.60, .042, .040, -120, 120), (L2*.72, .030, .032, -90, 90)], .013, 7, rot=(0, 0, 90), power=3., bevel=.005, **M)
            k.shell('mark_teal', l2, [(L2*.28, .067, .060, -40, 40), (L2*.33, .066, .059, -40, 40)], .006, 5, rot=(0, 0, 90), power=3., bevel=.001, **MN)
            k.piston(l2, l2, (-.036, 0, L2*.30), (-.024, 0, L2*.90), .010, **M); k.cyl('steel_worn', l2, .024, .05, (0, 0, L2*.90), bevel=.004, verts=14, **MN)
        with k.group(loc=a, rot=(0, 0, g*47)):
            k.sphere('black_steel', ft, .033, seg=12, **M); k.lathe('gunmetal', ft, [(.026, .012), (.040, -.012), (.052, -.040), (.052, -.062)], verts=14, **M); k.cyl('rubber', ft, .048, .024, (0, 0, -.073), bevel=.005, verts=16, **MN)
            for d in (0, 128, 232):
                with k.group(rot=(0, 0, d)): k.prism('steel_worn', ft, [(.034, -.030), (.075, -.036), (.122, -.080), (.090, -.084), (.066, -.066), (.034, -.066)], .034, axis='Y', bevel=.006, **M); k.prism('bone_dark', ft, [(.040, -.022), (.076, -.026), (.104, -.054), (.074, -.040), (.040, -.036)], .042, axis='Y', bevel=.004, **MN)
    return k.build()
if __name__ == '__main__': main('Runner_Strider', geo, BONES, clips(idle, move, work, hit, cast, death, spawn, ride), (0, 2, 4, 5, 7, 9), (0, 0, .42), 2.9, (70, 16))
