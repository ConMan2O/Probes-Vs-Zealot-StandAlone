"""Legs of the second Oni: machine shin (faceted front shield with a light slit, knee block, pivot discs, struts, piston, calf shells), ankle collar, silk rope, heavy split-toe boots, plain thigh.
bl.sh parts/ashi.py preview [views]      Local frames: SH origin ankle, z up the bone; FO origin on the floor under the ankle, y back."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from omech import *
from hd import HIP, KNEE, ANK, BALL
Sh, Ft, To, Tg = 'Shin_L', 'Foot_L', 'Toe_L', 'Thigh_L'
SH = hd.frame(ANK, V(KNEE)-V(ANK)); H = float(np.linalg.norm(V(KNEE)-V(ANK))); TH_ = hd.frame(KNEE, V(HIP)-V(KNEE)); HT = float(np.linalg.norm(V(HIP)-V(KNEE)))
_t = np.arctan2(BALL[0]-ANK[0], ANK[1]-BALL[1]); FO = T((ANK[0], ANK[1], 0))@R(float(_t), 4, 'Z'); YB = -float(np.hypot(BALL[0]-ANK[0], BALL[1]-ANK[1])); ZB = BALL[2]; ZA = ANK[2]
W = lambda M, P: hd._xf(M, V(P).reshape(-1, 3)).reshape(np.shape(P))
def wtube(name, pts, r, bone, M, mat='soot', n=12): return hd.tube(name, [tuple(p) for p in W(M, pts)], r, bone, mat, n)
def side(M, c, d, x=(0, 0, 1)): return M@hd.frame(c, d, x)
# ------------------------------------------------------------------ thigh and knee joint
def thigh():
    L = []; M = TH_; h = HT
    def core(b):
        hd._lathe(b, [(0, .046), (.040, .046), (.046, .054), (.046, .100), (.041, .104), (.041, .120), (.050, .126), (.056, .30), (.060, .37), (.055, .376), (.055, .39), (.061, .396), (.060, h-.03), (.050, h-.005), (0, h)], M, 'gun2', 40)
        hd._lathe(b, [(.068*cos(a), h+.068*sin(a)) for a in np.linspace(-pi/2, pi/2, 17)], M, 'mechd', 40)
        for s in (-1, 1): disc(b, side(M, (s*.056, 0, 0), (s, 0, 0)), .036, .014)
    L.append(turned('ashi_thigh_core', Tg, M, core)); L.append(hard('ashi_thigh_fork', Tg, 'gun2', [beam([(s*.055, .004, -.006), (s*.055, .004, .060), (s*.046, .004, .110)], [.050, .052, .060], .014, (s, 0, 0)) for s in (-1, 1)], M=M, edge='gunq'))
    S = hd.loft([(.075, .052, .054), (.16, .061, .064), (.28, .069, .074), (.40, .070, .074)], M@Vector((0, 0, 0)), M@Vector((0, 0, 1)))
    for i, (a, b_, t0, t1) in enumerate(((-34, 34, .10, .40), (42, 128, .13, .38), (-128, -42, .13, .38), (138, 222, .15, .40))): F = hd.patch(S, hd.box(a, b_, t1, t0, bot=lambda e: .016*(1-abs(e))), keel=.005, keel_w=.8); L.append(hd.plate(f'ashi_thigh{i}', F, Tg, 'gunq_t', th=.005, rim='plain', corner=.012, res=.006, inner='gun2_t'))
    return L
# ------------------------------------------------------------------ shin
def shield():
    """front shield: central panel, two wings folded back"""
    th = .013
    def sec(wo, wi, hw, yw, p, hp, yp):                       # half widths outside / inside of the wings, their height, depth; panel
        f = [(-wi, yw, hw), (-p, yp, hp), (p, yp, hp), (wo, yw, hw)]; return f+[(wo-.004, yw+th, hw), (p*.9, yp+th, hp), (-p*.9, yp+th, hp), (-wi+.004, yw+th, hw)]
    r = [sec(.058, .068, .440, -.036, .0265, .404, -.064), sec(.073, .084, .392, -.030, .0345, .370, -.091), sec(.070, .081, .322, -.028, .0335, .310, -.093), sec(.034, .038, .232, -.044, .0205, .226, -.078), sec(.026, .029, .217, -.046, .0155, .209, -.070)]
    S = solid(r); n = V((0, -1, .03)); y = -.0925; cuts = [box((0, y, .292), (.0125, .010, .064)), box((0, y, .3365), (.0125, .006, .0050))]
    for s in (-1, 1): cuts += [beam([(s*.0405, -.093, .415), (s*.0400, -.0915, .300), (s*.026, -.081, .205)], .0024, .010, (s*.25, -1, 0), 0)]                    # panel line along the fold
    cuts += [beam([(-.088, -.050, .322), (-.043, -.0890, .306)], .0022, .010, (-.7, -1, 0), 0), beam([(.078, -.048, .322), (.041, -.0890, .306)], .0022, .010, (.7, -1, 0), 0)]
    L = [hard('ashi_shield', Sh, 'gunp', S, cuts, SH, .0027, 3, 14)]
    def bits(b):
        hd._block(b, SH@T((0, -.0885, .292)), (.0086, .004, .058), 'core_hot', .001); hd._block(b, SH@T((0, -.0900, .3365)), (.0100, .003, .0032), 'ember', .0006)
        A = side(SH, (0, -.0862, .2505), (0, -1, -.15)); hd._block(b, A, (.010, .010, .0030), 'rustd', .0010); A = side(SH, (0, -.0775, .3870), (0, -.034, .027), (1, 0, 0)); hd._block(b, A, (.018, .013, .0032), 'rustd', .0010); hd._cyl(b, A, .0030, .0032, 'gun2', 12)
        for s, x in ((-1, .076), (1, .067)):
            for z, q in ((.402, -.043), (.335, -.044)): stud(b, side(SH, (s*(x-.010), q, z), (s*.75, -1, 0)), .0032, .0030, 'mechd', 'rustd')
    L.append(turned('ashi_shield_bits', Sh, SH, bits)); return L
def knee():
    L = []; k = H
    B = [solid([[(-.030, -.052, .385), (.030, -.052, .385), (.030, -.010, .385), (-.030, -.010, .385)], [(-.033, -.064, .425), (.033, -.064, .425), (.033, -.010, .425), (-.033, -.010, .425)], [(-.029, -.060, .468), (.029, -.060, .468), (.029, -.010, .468), (-.029, -.010, .468)], [(-.022, -.046, .485), (.022, -.046, .485), (.022, -.010, .485), (-.022, -.010, .485)]])]
    L.append(hard('ashi_kneeblock', Sh, 'gunq', B, [box((0, -.066, .447), (.034, .010, .022)), box((-.024, -.065, .415), (.003, .010, .040)), box((.024, -.065, .415), (.003, .010, .040))], SH, .0022, 3))
    L.append(hard('ashi_kneerails', Sh, 'gunp', [beam([(s*.041, -.036, .395), (s*.045, -.044, .440), (s*.041, -.036, .487)], [.018, .017, .012], .024, (s*.35, -1, 0)) for s in (-1, 1)], M=SH, bev=.0018, edge='gunq_edge'))
    def bits(b):
        hd._block(b, SH@T((0, -.0615, .447)), (.028, .004, .016), 'gunq', .0012); [hd._cyl(b, side(SH, (s*.009, -.063, .447), (0, -1, 0)), .0028, .0024, 'rustd', 12) for s in (-1, 1)]
        hd._block(b, SH@T((0, -.0660, .416)), (.024, .008, .009), 'rustd', .0018)
        hd._lathe(b, [(0, -.047), (.040, -.047), (.043, -.044), (.043, -.016), (.039, -.013), (.039, .013), (.043, .016), (.043, .044), (.040, .047), (0, .047)], side(SH, (0, 0, k), (1, 0, 0)), 'mechd', 48)
    L.append(turned('ashi_kneebits', Sh, SH, bits)); return L
def discs():
    """pivot discs beside the knee and the struts that run from them to the ankle"""
    L = []; hi = .318
    def d(b):
        disc(b, side(SH, (-.080, .004, hi), (-1, -.20, 0)), .054, .026, glow=True, bolts=6); disc(b, side(SH, (.074, .006, hi), (1, -.14, 0)), .045, .021, bolts=6); hd._cyl(b, side(SH, (-.070, .004, hi), (1, 0, 0)), .032, .144, 'mechd', 32)
    L.append(turned('ashi_discs', Sh, SH, d))
    # inner strut: a bracket that hugs the disc, a kink, then the long bar
    P = [(-.0900, -.022, .374), (-.0900, -.050, .350), (-.0790, -.064, .292), (-.0600, -.063, .232), (-.0460, -.055, .160), (-.0420, -.050, .106)]; N = [(-1, -.45, 0), (-1, -.6, 0), (-.8, -.9, 0), (-.7, -1, 0), (-.6, -1, 0), (-.6, -1, 0)]
    L.append(hard('ashi_strut', Sh, 'gunp', [beam(P, [.026, .038, .044, .036, .029, .036], [.013, .021, .024, .021, .018, .018], N, .42)], [beam([(-.0895, -.0745, .278), (-.0695, -.0765, .222), (-.0580, -.0675, .172)], .0050, .008, [(-.8, -1, 0)]*3, 0), box((-.092, -.056, .340), (.03, .056, .0026), None)], SH, .0026, 3, 20))
    P = [(.0790, -.022, .366), (.0800, -.036, .328), (.0730, -.042, .270), (.0510, -.044, .165), (.0450, -.042, .106)]; N = [(1, -.5, 0)]*5
    L.append(hard('ashi_strut2', Sh, 'gunp', [beam(P, [.022, .028, .025, .020, .026], [.012, .016, .016, .015, .016], N, .4)], [], SH, .0018, 3, 20, 'gunq_edge'))
    L.append(hard('ashi_rail', Sh, 'gunq', [beam([(.0600, .010, .455), (.0820, .008, .410), (.0880, .020, .345)], [.024, .036, .026], .011, (1, 0, 0), .4), beam([(.0800, .040, .300), (.0700, .036, .220), (.0480, .022, .108)], [.020, .017, .014], .012, (1, .15, 0), .4), beam([(-.0600, .010, .455), (-.0820, .010, .410), (-.0860, .024, .360)], [.024, .034, .026], .011, (-1, 0, 0), .4)], M=SH, bev=.0017, edge='gunq_edge')); return L
def calf():
    L = []; o = SH@Vector((0, 0, 0)); u = SH@Vector((0, 0, 1))
    def core(b):
        hd._lathe(b, [(0, .050), (.026, .050), (.028, .060), (.028, .130), (.024, .136), (.024, .150), (.027, .154), (.031, .25), (.040, .33), (.042, .42), (.036, .440), (0, .440)], SH, 'mechd', 36)
        # front piston: head, chromed rod, foot
        A = SH@hd.frame((0, -.0450, .236), (0, .06, -1), (1, 0, 0)); hd._lathe(b, [(0, -.03), (.0200, -.03), (.0200, .012), (.0215, .014), (.0215, .028), (.0195, .031), (.0150, .031), (.0150, .034), (0, .034)], A, 'gunp', 32); hd._lathe(b, [(.0216, .0165), (.0224, .0180), (.0224, .0245), (.0216, .0260)], A, 'rustd', 32)
        hd._lathe(b, [(.0132, .030), (.0132, .110), (0, .110)], A, 'mechd', 28); hd._lathe(b, [(.0150, .072), (.0162, .0735), (.0162, .0790), (.0150, .0805)], A, 'gun2', 28); hd._lathe(b, [(.0140, .094), (.0175, .096), (.0190, .099), (.0190, .118), (.0210, .121), (.0210, .134), (0, .134)], A, 'gunp', 32); hd._lathe(b, [(.0191, .102), (.0197, .1035), (.0197, .1095), (.0191, .111)], A, 'rustd', 32)
    L.append(turned('ashi_core', Sh, SH, core))
    # sculpted calf: two long shells and a tail plate over dark works
    S = hd.loft([(.128, .037, .036, 0, -.012), (.18, .047, .051, 0, -.016), (.26, .062, .070, 0, -.022), (.335, .070, .078, 0, -.022), (.400, .064, .068, 0, -.012), (.430, .056, .057, 0, -.008)], o, u)
    L.append(hd.shell('ashi_calf_in', S.lift(-.010), Sh, 'soot', (70, 290), (.135, .425), lambda a, t: .0016*np.sin(t*620), .0035))
    rel = [hd.flute([(.42, .10), (.40, .5), (.52, .92)], .010, .0030, 'groove')]
    for i, s in enumerate((1, -1)):
        F = hd.patch(S, hd.box(*((180+9, 180+62) if s < 0 else (180-62, 180-9)), .418, .200, top=lambda e: -.012*(1-abs(e)), bot=lambda e, s=s: -.030*s*e), keel=.007, keel_w=1., relief=rel); L.append(hd.plate(f'ashi_calf{i}', F, Sh, 'gunp', th=.007, rim='plain', rim_mat='gunp_edge', corner=.012, res=.0030, inner='gun2'))
        F = hd.patch(S, hd.box(*((180+12, 180+56) if s < 0 else (180-56, 180-12)), .205-.012, .135, top=lambda e, s=s: -.030*s*e), keel=.004, keel_w=1.); L.append(hd.plate(f'ashi_calflow{i}', F, Sh, 'gunq', th=.006, rim='plain', corner=.008, res=.0030, inner='gun2'))
    F = hd.patch(S.lift(.006), hd.box(172, 188, .395, .150)); L.append(hd.plate('ashi_spine', F, Sh, 'mechd', th=.006, rim='step', rim_r=.0012, corner=.003, res=.003, cuts=dict(v=[.2, .4, .6, .8]), inner='gun2'))
    # shock absorber of the inner side and the cables of both flanks
    a, e = W(SH, (-.058, .030, .285)), W(SH, (-.040, .022, .122)); L.append(hd.piston('ashi_shock', tuple(a), tuple(e), Sh, .0125, 'gun2', stroke=.62))
    a, e = W(SH, (.056, -.012, .270)), W(SH, (.040, -.008, .122)); L.append(hd.piston('ashi_shock2', tuple(a), tuple(e), Sh, .0090, 'gun2', stroke=.60))
    for i, (r, p, m) in enumerate(((.0052, [(-.040, -.036, .300), (-.041, -.028, .230), (-.032, -.026, .160), (-.026, -.028, .108)], 'soot'), (.0042, [(-.050, -.012, .290), (-.050, -.010, .220), (-.036, -.012, .150), (-.030, -.016, .108)], 'soot'), (.0030, [(-.044, -.022, .300), (-.0465, -.018, .225), (-.035, -.020, .150), (-.028, -.022, .108)], 'silk'),
        (.0050, [(.030, -.044, .240), (.032, -.040, .200), (.028, -.036, .150), (.026, -.034, .108)], 'soot'), (.0040, [(.050, -.028, .310), (.044, -.030, .230), (.034, -.026, .160), (.032, -.024, .108)], 'soot'), (.0045, [(.052, .010, .300), (.050, .012, .220), (.036, .008, .150), (.030, .004, .108)], 'soot'), (.0040, [(-.026, -.042, .240), (-.029, -.040, .200), (-.026, -.036, .150), (-.024, -.034, .108)], 'soot'))): L.append(wtube(f'ashi_cable{i}', p, r, Sh, SH, m))
    return L
def ankle():
    """collar with round bolts, side plates down to the ankle axis, ball"""
    L = []; oc = lambda x0, x1, yf, yb, c: [(-x0+c, yf), (x1-c, yf), (x1, yf+c*1.1), (x1, yb-c), (x1-c, yb), (-x0+c, yb), (-x0, yb-c), (-x0, yf+c*1.1)]
    ring = lambda q, z: [(x, y, z) for x, y in q]; c = .024
    S = solid([ring(oc(.040, .040, -.060, .036, c), .060), ring(oc(.050, .050, -.071, .046, c), .068), ring(oc(.052, .052, -.073, .048, c), .093), ring(oc(.044, .044, -.064, .040, c), .113)])
    L.append(hard('ashi_collar', Sh, 'gunp', S, [box((0, -.071, .081), (.050, .008, .0030)), box((0, -.066, .113), (.030, .020, .012)), box((-.052, .012, .087), (.010, .030, .012)), box((.052, .012, .087), (.010, .030, .012))], SH, .0023, 3))
    L.append(hard('ashi_collar_in', Sh, 'mechd', solid([ring(oc(.034, .034, -.046, .030, .016), z) for z in (.040, .134)]), [], SH, .0015))
    def d(b):
        for s in (-1, 1): stud(b, side(SH, (s*.0445, -.0610, .080), (s*.85, -1, 0)), .0205, .0130, 'gunp', 'rustd')
        for s in (-1, 1): stud(b, side(SH, (s*.0445, .0380, .080), (s, .9, 0)), .0120, .0080, 'gun2', 'mechd')
        hd._lathe(b, [(.036*cos(a), .036*sin(a)) for a in np.linspace(-pi/2, pi/2, 21)], SH, 'mechd', 40); hd._lathe(b, [(.034, .012), (.034, .044)], SH, 'soot', 32)
        for s in (-1, 1): disc(b, side(SH, (s*.0585, 0, 0), (s, 0, 0)), .0232, .0155, glow=s < 0); hd._cyl(b, side(SH, (s*.030, 0, 0), (s, 0, 0)), .012, .030, 'mechd', 20)
        for s in (-1, 1): hd._block(b, SH@T((s*.012, -.0690, .1105)), (.010, .004, .004), 'rustd', .001)
    L.append(turned('ashi_anklebits', Sh, SH, d)); L.append(hard('ashi_ankle_arm', Sh, 'gunq', [beam([(s*.0560, .020, .082), (s*.0600, .016, .050), (s*.0600, .002, .008)], [.030, .024, .026], .0095, (s, 0, 0), .35) for s in (-1, 1)], M=SH, bev=.0016)); return L
# ------------------------------------------------------------------ boot
ROWS_ = np.array([(-.030, .150, .046, .124, .0460, .92), (-.046, .135, .044, .092, .0495, .88), (-.070, .1215, .036, .058, .0540, .86), (-.097, .1100, .008, .036, .0590, .84), (-.124, .1000, -.050, .031, .0620, .82), (-.147, .0915, -.110, .031, .0640, .80), (-.168, .0830, -.150, .031, .0645, .79)])
_l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ROWS_[:, :2], axis=0), axis=1))]); SL = float(_l[-1])
_FM = np.array(FO)
def _foot(a, s):
    k = np.interp(s, _l, np.arange(len(_l))); q = hd._bl(ROWS_[:, None, :].repeat(2, 1), np.zeros_like(k), k); cy, cz, by, bz, w, p = np.moveaxis(q, -1, 0); an = np.radians(a); si = np.sign(an)*np.abs(np.sin(an))**p; c = np.abs(np.cos(an))**p; P = np.stack([w*si, by+(cy-by)*c, bz+(cz-bz)*c], -1); return P@_FM[:3, :3].T+_FM[:3, 3]
FOOT = hd.Surf(_foot, .4, .0008, lambda a, s: np.stack([0*a+ANK[0], 0*a-.02, 0*a+.03], -1), (20, .08))
def outline(y0, y1, n=20, heel=False, toe=False):
    """sole contour (x, y back) between two places, y0 front < y1 back"""
    yy = [-.243, -.232, -.205, -.160, -.110, -.050, .010, .050, .078, .090]; wo = [.030, .048, .061, .0675, .066, .060, .0555, .0540, .042, .026]; wi = [-.040, -.057, -.0670, -.0665, -.060, -.053, -.0520, -.0520, -.042, -.026]
    y = np.unique(np.concatenate([[y0], [q for q in yy if y0 < q < y1], [y1]])); return [(float(np.interp(q, yy, wo)), float(q)) for q in y]+[(float(np.interp(q, yy, wi)), float(q)) for q in y[::-1]]
def boot():
    L = []; M = FO
    # soles: toe, ball, heel; deep tread from the edge inwards
    def lugs(ys, w=.0085, d=.0125, inn=.020): return [box((s*.064, y, d/2-.002), (2*inn, w, d+.004)) for y in ys for s in (-1, 1)]
    mid = lambda y0, y1: box((0, (y0+y1)/2, .002), (.010, y1-y0-.012, .012))
    L.append(hard('kutsu_sole_toe', To, 'gunq', prism(outline(-.243, -.166), 0, .0290, None, .0016), lugs((-.222, -.196))+[mid(-.25, -.15), box((-.020, -.240, .003), (.008, .030, .016)), box((.022, -.240, .003), (.008, .030, .016))], M, .0024, 3, edge='gunq'))
    L.append(hard('kutsu_sole', Ft, 'gunq', prism(outline(-.146, -.012), 0, .0290, None, .0016), lugs((-.122, -.092, -.062, -.034))+[mid(-.15, -.005)], M, .0024, 3, edge='gunq')); L.append(hard('kutsu_sole_heel', Ft, 'gunq', prism(outline(-.030, .090), .0, .0370, None, .0018), lugs((.004, .034, .062))+[mid(-.02, .08), box((0, -.024, .004), (.2, .016, .020))], M, .0026, 3, edge='gunq'))
    b = hd.Buf(); hd._lathe(b, [(0, -.060), (.0255, -.060), (.0275, -.057), (.0275, .057), (.0255, .060), (0, .060)], side(M, (0, YB, ZB-.001), (1, 0, 0)), 'soot', 36); L.append(b.make('kutsu_flex', Ft, 35))
    L.append(hard('kutsu_flex2', Ft, 'soot', cyl((0, YB, ZB+.001), (1, 0, 0), .0445, .112, 64, x=(0, 0, 1)), [box((0, YB, -.020), (.3, .3, .052))], M, 0))
    # three toes: rounded caps whose heels turn on the axis of the ball
    def toe(x0, w, tip, zt, g=0., y0=None):
        """cage of a rounded block (smoothed by subdivision): blunt front, its heel is a drum on the axis of the ball; g = grown by, y0 = starts there"""
        z0 = .0290; G = []; R_ = [(YB+.014, 1., zt-.007), (YB+.012, 1., zt-.006), (YB-.006, 1., zt), (-.186, 1.02, zt-.001), (-.208, 1.0, zt-.006), (tip+.014, .97, zt-.013), (tip+.003, .88, zt-.021), (tip, .74, zt-.026), (tip, .60, zt-.031)]
        if y0: R_ = [(y0, 1.02, zt-.0015), (y0-.0008, 1.02, zt-.0015)]+[r for r in R_ if r[0] < y0-.004]
        for y, kw, z in R_: a = w*kw+g; z += g; c = min(.009, a*.5); G.append([(x0-a, y-g, z0), (x0+a, y-g, z0), (x0+a, y-g, z0+.004), (x0+a, y-g, z-c), (x0+a-c*.55, y-g, z-.0008), (x0-a+c*.55, y-g, z-.0008), (x0-a, y-g, z-c), (x0-a, y-g, z0+.004)])
        return solid(G)
    for nm, x0, w, tip, zt in (('big', -.0375, .0262, -.2400, .0835), ('mid', .0050, .0125, -.2385, .0815), ('out', .0410, .0200, -.2310, .0790)):
        L.append(hard(f'kutsu_toe_{nm}', To, 'gunq_t', toe(x0, w, tip, zt), [], M, sub=3)); L.append(hard(f'kutsu_cap_{nm}', To, 'gunq_cap' if nm == 'big' else 'gunq_t', toe(x0, w, tip, zt, .0019, tip+.036), [], M, sub=3))
    # liner and segmented plates of the instep
    L.append(hd.shell('kutsu_liner', FOOT.lift(-.0080), Ft, 'soot', (-92, 92), (.004, SL-.004), lambda a, t: .0010*np.sin(t*900), .0035)); FF = {}
    def f(n, a0, a1, s0, s1, m='gunq_t', l=0., th=.0065, corner=.0025, **k):
        F = FF[n] = hd.patch(FOOT.mod(l) if callable(l) else FOOT.lift(l), hd.box(a0, a1, s0, s1, **{q: k.pop(q) for q in ('top', 'bot', 'left', 'right') if q in k}), **{q: k.pop(q) for q in ('keel', 'keel_w', 'relief') if q in k}); L.append(hd.plate('kutsu_'+n, F, Ft, m, th=th, rim='plain', rim_mat=m+'_edge', corner=corner, res=.0022, inner='gun2', **k))
    lb = lambda a, t: .0035+.0045*np.maximum(np.cos(np.radians(a)), 0)**.6
    e1 = SL-.026
    f('c0', -17, 17, .018, .056, l=.004, keel=.001, keel_w=1.); f('c1', -17, 17, .060, .092, l=.005, keel=.001, keel_w=1.); f('c2', -17, 17, .096, e1, l=.004, keel=.001, keel_w=1.)
    for s in (1, -1):
        g = lambda a, b_: tuple(sorted((s*a, s*b_)))
        f(f's0{s}', *g(21, 56), .020, .062, 'gunq_t', keel=.001, keel_w=1.); f(f's1{s}', *g(21, 56), .066, .102, 'gunq_t', .001, keel=.001, keel_w=1.); f(f's2{s}', *g(21, 90), .106, e1, 'gunq_t', keel=.001, keel_w=1.); f(f's3{s}', *g(60, 91), .036, .102, 'gunq_t', keel=.002, keel_w=1.)
    # arched bands over the instep and over the ball
    f('band0', -90, 90, .0585-.006, .0585+.0065, 'gunq_t', lb, .0065, .003, bot=lambda e: .010*(1-abs(e)**1.5), top=lambda e: .010*(1-abs(e)**1.5)); f('band1', -88, 88, SL-.032, SL+.001, 'gunp_t', lb, .0065, .004, bot=lambda e: .006*(1-abs(e)**1.5), top=lambda e: .008*(1-abs(e)**1.5), relief=[hd.flute([(x, .02), (x, .98)], .007, .0024, 'groove') for x in (.36, .64)])
    b = hd.Buf(); [stud(b, FF[n].frame(u, v), r, .0028, 'mechd', 'rustd') for n, P, r in (('band0', ((.10, .5), (.90, .5)), .0036), ('band1', ((.07, .5), (.93, .5), (.20, .6), (.80, .6)), .0042), ('s01', ((.5, .5),), .0024), ('s21', ((.2, .3),), .0026), ('s2-1', ((.8, .3),), .0026)) for u, v in P]; L.append(b.make('kutsu_studs', Ft, 35))
    # shaft and heel counter
    o, u = M@Vector((0, 0, 0)), M@Vector((0, 0, 1)); S = hd.loft([(.028, .0510, .0660, 0, -.012, 2.6), (.060, .0515, .0640, 0, -.010, 2.6), (.095, .0480, .0560, 0, -.006, 2.4), (.125, .0465, .0510, 0, -.003, 2.3), (.157, .0480, .0520, 0, -.001, 2.3)], o, u)
    L.append(hd.shell('kutsu_shaft', S.lift(-.0045), Ft, 'soot', (0, 360), (.030, .153), lambda a, z: .0016*np.sin(z*560), .0035)); Q = lambda n, a0, a1, z0, z1, m, l=0., **k: L.append(hd.plate('kutsu_'+n, hd.patch(S.lift(l), hd.box(a0, a1, z1, z0, **{q: k.pop(q) for q in ('top', 'bot', 'left', 'right') if q in k}), keel=k.pop('keel', 0), keel_w=1.), Ft, m, th=.006, rim='plain', corner=.006, res=.0026, inner='gun2'))
    Q('heel', 142, 218, .034, .094, 'gunq_t', .0050, keel=.005, top=lambda e: -.014*abs(e)**1.5); Q('cuff', 128, 232, .100, .156, 'gunq_t', .0020, keel=.003, bot=lambda e: -.012*(1-abs(e)))
    for s in (1, -1): g = lambda a, b_: tuple(sorted((s*a, s*b_))); Q(f'heelside{s}', *g(86, 138), .034, .078, 'gunq', .0030, keel=.004, top=lambda e, s=s: -.012*s*e)
    return L
def ropes():
    """thick red silk rope: two turns that fall from the knot in front to the heel, below the ankle discs; coordinates of the finished, thick boot"""
    L = []; q = np.linspace(0, 2*pi, 41); m = ('silkrope',)
    def turn(rx, yf, yb, zs, zf, k):                           # half width, front and back reach, height at the side and in front
        return [tuple(p) for p in W(FO, [(sin(a)*rx, -.004-cos(a)*(yf if cos(a) > 0 else yb), zs+zf*max(cos(a), 0)**1.25+.0025*sin(3*a+k)) for a in q])]
    L.append(rope('kutsu_rope0', turn(.0770, .072, .100, .0775, .090, 0), .0115, Ft, 3, mats=m)); L.append(rope('kutsu_rope1', turn(.0880, .090, .110, .0560, .100, 1.4), .0115, Ft, 3, mats=m))
    K = V((0, -.0930, .1640)); k = lambda P: [tuple(p) for p in W(FO, V(P)*1.42+K)]
    L.append(rope('kutsu_knot0', k([(-.020, .004, -.006), (-.010, -.008, .008), (.004, -.012, .012), (.014, -.008, .002), (.008, -.012, -.012), (-.006, -.014, -.010), (-.014, -.008, .002), (-.004, -.012, .014), (.010, -.003, .014)]), .0105, Ft, 3, mats=m))
    L.append(rope('kutsu_knot1', k([(.022, .004, -.004), (.012, -.006, .006), (.0, -.018, .002), (-.012, -.008, -.008), (-.022, .003, -.004)]), .0100, Ft, 3, mats=m)); return L
def girth(L):
    """thickness of the finished leg: broad shin, high heavy boot; the joints keep their places"""
    of = lambda *b: [o for o in L if o['bone'] in b]
    def inn(c): x = c[:, 0]; c[:, 0] = np.where(x < -.092, -.092+(x+.092)*.5, x); return c                 # the inner discs stay clear of the other leg
    fatten(of(Tg), TH_, [(.05, 1.22), (.17, 1.)], [(0, .045, 1.22, .15)]); fatten(of(Sh), SH, [(.10, 1.28), (.30, 1.36), (.40, 1.34), (.45, 1.22)], [(0, .034, 1.28, .20), (H, .045, 1.22, .13)], inn)
    def b(c): c[:, 0] *= 1.22; c[:, 2] = np.interp(c[:, 2], [0, .030, .095, .157], [0, .0365, .1165, .1700]); return c
    fatten(of(Ft, To), FO, [(0, 1.)], (), b); return L
def build(): hd.part('ashi'); return hd.mirror(girth(thigh()+shield()+knee()+discs()+calf()+ankle()+boot())+ropes())
c = (.145, -.02, .27); VW = dict(front=(c, 2.0, 0, 4), q=(c, 2.0, 40, 8), out=(c, 2.0, 90, 4), back=(c, 2.0, 180, 6), inn=(c, 2.0, -90, 4), qi=(c, 2.0, -35, 4), foot=((.15, -.09, .09), 1.0, 28, 26), footi=((.15, -.09, .09), 1.0, -40, 12), wide=((0, -.02, .35), 2.6, 0, 4), ref=((.145, -.02, .29), 1.8, -28, 2), top=((.145, -.02, .40), 1.0, -20, 10), bend=((.14, .1, .55), 2.4, 60, 4), bendi=((.14, .1, .55), 2.4, -60, 4), ank=((.145, .43, .56), 1.2, 60, 4), anki=((.145, .43, .56), 1.2, -60, 10), wideb=((0, -.02, .35), 2.6, 150, 6), ankt=((.145, .43, .56), 1.2, 20, 60), bendb=((.14, .1, .55), 2.4, 150, 4), all=((.14, 0, .56), 4.0, 25, 5))
def show(build, name, VW, dflt, bend=()):
    """preview with the blackened metals of assemble.py. args: preview [view ...] [size WxH]"""
    import time, assemble; a = sys.argv[sys.argv.index('preview')+1:]; t = time.time(); hd.reset(); assemble.blacken(hd); hd.GLOW = 1.5; O = build(); print('build', round(time.time()-t)); hd.stats(O); print('low', min(co(o)[:, 2].min() for o in O), 'x', min(np.abs(co(o)[:, 0]).min() for o in O)); v = [k for k in a if k in VW]; z = next((k for k in a if k[0].isdigit() and 'x' in k), '500x860').split('x')
    for o in O:
        n = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', n)
        if not np.isfinite(n).all(): print('NAN', o.name)
    if 'bend' in a: O = [o for o in O if not o.name.endswith('_m')]; posed(O, bend)
    P = O if any(k in ('all', 'wide') for k in v) else [o for o in O if not o.name.endswith('_m')]; hd.render(name+('_'+next((k[2:] for k in a if k[:2] == 'n='), 'x') if v else '')+'.png', P, [VW[k] for k in v or dflt], int(z[0]), int(z[1]), 40, exposure=1.3)
if __name__ == '__main__' and 'preview' in sys.argv: sys.path.insert(0, hd.HERE); show(build, 'ashi', VW, ('ref', 'q', 'out', 'back'), [((To,), BALL, (1, 0, 0), -35), ((To, Ft), ANK, (1, 0, 0), 35 if 'up' in sys.argv else -38), ((To, Ft, Sh), KNEE, (1, 0, 0), 90)])
