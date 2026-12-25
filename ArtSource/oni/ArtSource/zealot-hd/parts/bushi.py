"""Body armour: cuirass of laced rows, engraved chest plate with the core, shoulder straps, back plate with vents and the knotted cord, large shoulder boards, sleeves with splints, hand guards.
bl.sh parts/bushi.py preview [close|arm]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from okit import *
from hd import SHO, ELB, WRI, HANDT
g = lambda x, c, w: np.exp(-((x-c)/w)**2)
DO = [(1.080, .186, .148), (1.140, .174, .140), (1.210, .168, .137), (1.300, .177, .145), (1.400, .194, .158), (1.500, .206, .168), (1.580, .208, .166, 0, .002), (1.640, .196, .152, 0, .004), (1.700, .168, .128, 0, .004), (1.750, .138, .108, 0, .000)]
_d = _nrm(_nrm(V(ELB)-V(SHO))+_nrm(V(WRI)-V(ELB))); hd.REGION['elbow'] = (ELB, tuple(V(ELB)+_d), (0, -1, 0), ('arm',), (-.10, .11))
bone_z = lambda z: 'Chest' if z > 1.345 else 'Spine' if z > 1.19 else 'Hips'
def cuirass():
    S = hd.loft(DO, (0, .010, 0), (0, .010, 1)); L = []; n = 6; zt, zb = 1.572, 1.185; p = (zt-zb)/(n-1+1/.66); B = lambda i: bone_z(zt-p*i-.04); M = lambda i: 'blood' if i in (0, 3) else 'urushi'
    for nm, c, A in (('front', 0, lambda i: (-88, 88) if i > 1 else ((-62, 62) if i == 0 else (-78, 78))), ('back', 180, lambda i: (92, 268) if i > 1 else ((116, 244) if i == 0 else (102, 258)))):
        k = lambda i: int(round((A(i)[1]-A(i)[0])/176*30)); us = lambda i: .5+np.linspace(-1, 1, (5, 7, 7, 7, 7, 7)[i])*.44*(1. if i else .92)
        o, F = rows('do_'+nm, S, n, A, (zt, zb), M, B, k, up=.0062, lacing=us, th=.0040, bot=lambda e: -.006*(1-abs(e)**2), res=.0023, scale_h=.0034, knots=False); L += o
    # chest plate: two hammered swells, engraved border, inlaid red field round the core
    e2 = lambda e: .030*hd.step(.18, .62, abs(e))-.040*max(0, abs(e)-.78)
    O = hd.box(-60, 60, 1.668, 1.553, top=e2, bot=lambda e: -.012*(1-abs(e)**2)+.004); rel = lambda u, v, P: .0085*g(np.abs(2*u-1), .50, .30)*g(v, .60, .42)+.0035*np.maximum(0, 1-np.abs(2*u-1)/.07)-.0018*g(np.abs(2*u-1), .90, .02)
    h = [(.5+s*.30-.075, .5+s*.30+.075, .60, .80) for s in (-1, 1)]; F = hd.patch(S.lift(.0115), O, relief=[rel]); L.append(hd.plate('do_chest', F, 'Chest', 'urushi', th=.0055, rim_r=.0042, rim_mat='silver', corner=.012, res=.0019, inner='urushi2', holes=h)); L += [hd.vent(f'do_chestvent{i}', F, q, 'Chest', 5, 'silver', .009, .005, across='u') for i, q in enumerate(h)]
    L.append(hd.seam('do_chest_seam', F, [[(.5+s*x, y) for x, y in ((.07, .20), (.20, .16), (.36, .22), (.42, .50), (.40, .86), (.22, .92), (.09, .94))] for s in (-1, 1)], 'Chest', .0011, 'urushi')); L.append(hd.rivets('do_chest_rivets', F, [(.5+s*x, y) for s in (-1, 1) for x, y in ((.46, .30), (.46, .80), (.24, .10))], 'Chest', .0034, 'silver', None))
    G = hd.patch(S.lift(.0205), hd.sides([(-13, 1.655), (0, 1.662), (13, 1.655)], [(13, 1.655), (17, 1.615), (9, 1.578)], [(-9, 1.578), (0, 1.566), (9, 1.578)], [(-13, 1.655), (-17, 1.615), (-9, 1.578)]), keel=.004, keel_w=.9); L.append(hd.plate('do_corefield', G, 'Chest', 'crimson', th=.0060, rim='step', rim_r=.0017, rim_mat='silver', corner=.004, res=.0016)); L.append(hd.bolts('do_corefield_bolts', G, [(.14, .16), (.86, .16), (.5, .90)], 'Chest', .0024))
    b = hd.Buf(); m = G.frame(.5, .43, 0, .0008); hd._lathe(b, [(.0235, -.004), (.0235, .0020), (.0220, .0040), (.0190, .0046), (.0178, .0030), (.0158, .0030), (.0150, .0060), (.0132, .0066), (.0118, .0050), (.0112, .0010), (0, .0010)], m, 'silver', 56); [hd._block(b, m@R(a, 4, 'Z')@T((.0170, 0, .0036)), (.0040, .0022, .0026), 'mech', .0005) for a in np.linspace(0, 2*pi, 12, endpoint=False)]; L.append(b.make('do_corering', 'Chest', 40))
    b = hd.Buf(); a = np.linspace(0, pi/2, 7); hd._lathe(b, [(.0104, .000)]+[(.0104*cos(x), .001+.0042*sin(x)) for x in a[:-1]]+[(0, .0052)], m, 'oni_glow', 32); L.append(b.make('do_core_gem', 'Core', 60))
    # waist: two plain riveted hoops under the belt
    for i, (a, c) in enumerate(((1.205, 1.145), (1.160, 1.100))):
        for nm, r in (('f', (-88, 88)), ('b', (92, 268))): F = hd.patch(S.lift(-.001+.002*i), hd.box(*r, a, c)); L.append(hd.plate(f'do_hoop{i}{nm}', F, 'Hips' if i else 'Spine', 'urushi', th=.0036, rim_r=.0026, rim_mat='silver', edges='b', corner=.004, res=.0028, inner='urushi2'))
    # back plate
    O = hd.box(118, 242, 1.716, 1.548, top=lambda e: .012*(1-abs(e)**2)-.030*max(0, abs(e)-.70), bot=lambda e: -.016*(1-abs(e)**2)); h = [(.5+s*.27-.085, .5+s*.27+.085, .36, .74) for s in (-1, 1)]
    F = hd.patch(S.lift(.0110), O, relief=[lambda u, v, P: .0050*g(np.abs(2*u-1), .55, .26)*g(v, .55, .38)+.004*np.maximum(0, 1-np.abs(2*u-1)/.10)]); L.append(hd.plate('do_backplate', F, 'Chest', 'urushi', th=.0055, rim_r=.0040, rim_mat='silver', corner=.012, res=.0021, inner='urushi2', holes=h)); L += [hd.vent(f'do_backvent{i}', F, q, 'Chest', 7, 'silver', .010, .005) for i, q in enumerate(h)]
    L.append(hd.seam('do_back_seam', F, [[(.5+s*x, y) for x, y in ((.11, .16), (.30, .16), (.42, .28), (.42, .80), (.30, .90), (.11, .92))] for s in (-1, 1)], 'Chest', .0011, 'urushi')); L.append(hd.light('do_back_light', F, (.5, .84), 'Chest', (.026, .0024)))
    m = F.frame(.5, .30, 0, .001); b = hd.Buf(); hd._lathe(b, [(.0150, -.002), (.0150, .003), (.0130, .0045), (.0080, .0050), (.0075, .012), (0, .013)], m, 'silver', 32); a = np.linspace(0, 2*pi, 33)[:-1]; c = m@T((0, -.016, .010)); b.grid(hd._xf(c, np.stack([np.stack([(.0135+.0030*np.cos(k))*np.cos(a), (.0135+.0030*np.cos(k))*np.sin(a), .0030*np.sin(k)+0*a], -1) for k in np.linspace(0, 2*pi, 11)[:-1]]).reshape(-1, 3)).reshape(10, 32, 3)[[*range(10), 0]], 'silver', loop_u=True, flip=True); L.append(b.make('do_backring', 'Chest', 40))
    # the knotted cord on the ring: two loops, a cross and two tasselled ends
    W = lambda x, z, y=0.: tuple(V((x, .010+.128+.0165+.018+y+np.interp(z, [1.35, 1.60], [.022, .012]), z)))
    o = 1.622; L.append(rope('age_loop_a', [W(.000, o+.010, .006), W(.030, o-.010, .010), W(.068, o+.004, .004), W(.074, o-.026), W(.036, o-.036, .006), W(0, o-.030, .012), W(-.036, o-.036, .006), W(-.074, o-.026), W(-.068, o+.004, .004), W(-.030, o-.010, .010), W(0, o+.010, .006)], .0068, 'Age1', 3, mats=('ropered',)))
    L.append(rope('age_wrap', [W(-.014, o-.016, .017), W(0, o-.013, .022), W(.014, o-.018, .017), W(.012, o-.034, .017), W(0, o-.036, .022), W(-.014, o-.032, .017)], .0060, 'Age1', 3, mats=('ropered',)))
    for s in (1, -1): L.append(rope(f'age_end{s}', [W(s*.004, o-.030, .010), W(s*.012, o-.080, .008), W(s*.018, o-.140, .010), W(s*.022, o-.190, .012)], .0064, 'Age1', 3, mats=('ropered',))); L.append(tassel(f'age_tassel{s}', W(s*.022, o-.196, .012), (s*.05, .06, -1), 'Age1', .095, .0165, 'ropered', 34, s+5))
    # side clasps
    q = [];  H = hd.patch(S.lift(.0085), hd.box(74, 106, 1.46, 1.20))
    for i, v in enumerate((.18, .50, .82)): q.append(hd.latch(f'do_clasp{i}', H, (.5, v), bone_z(1.46-.26*v), .036, 90, .001))
    # straps over the shoulders, a hinge block and a buckle clasp on each
    P = hd.band([(.098, -.158, 1.640), (.112, -.112, 1.728), (.118, -.030, 1.778), (.116, .055, 1.778), (.106, .128, 1.722), (.100, .160, 1.640)], .064, .026, 40); F = hd.patch(P, relief=[lambda u, v, Q: .0040*np.maximum(0, 1-np.abs(2*v-1)/.5)]); q.append(hd.plate('do_strap', F, 'Chest', 'urushi', th=.0070, rim_r=.0040, rim_mat='silver', corner=.010, res=.0022, inner='gi', cuts=dict(u=[.24, .76]))); q.append(hd.rivets('do_strap_rivets', F, [(x, y) for x in (.30, .42, .58, .70) for y in (.16, .84)], 'Chest', .0030, 'silver', None)); q.append(hd.latch('do_strapclasp', F, (.155, .5), 'Chest', .040, 90, .001)); q.append(hd.hinge('do_straphinge', F, (.76, .5), 'Chest', .046, .0040, 90, .001))
    return L+hd.mirror(q)

# ------------------------------------------------------------------ shoulder boards
SB, TH = V((.350, .012, 1.812)), radians(25)
def _board(y, t): d, n = V((sin(TH), 0, -cos(TH))), V((cos(TH), 0, sin(TH))); r = .046; f = np.where(t < 0, -t/r, 0); q = np.where(t < 0, 0, t); return SB+d*(q-r*np.sin(f))[..., None]+n*(-r*(1-np.cos(f))-2.3*y*y-.10*q*q)[..., None]+V((0, 1, 0))*y[..., None]
def boards():
    S = hd.Surf(_board, .002, .001, lambda a, t: V((.10, 0, 1.55))+0*a[..., None], (.02, .1)); L = []; W = .158; bn = lambda i: 'Sode_L' if i < 3 else 'SodeLow_L'
    o, F = rows('sode', S, 6, (-W, W), (.004, .352), lambda i: 'blood' if i in (1, 2, 4) else 'urushi', bn, 13, up=.0075, lacing=np.linspace(.085, .915, 6), th=.0042, res=.0022, scale_h=.0040, left=lambda e: -.004*(e+1), right=lambda e: .004*(e+1)); L += o
    C = hd.patch(S.lift(.0045), hd.box(-W-.004, W+.004, -.062, .026, top=lambda e: .010*abs(e)**3), relief=[lambda u, v, P: .0028*g(np.abs(2*u-1), .0, .85)*g(v, .5, .4)]); L.append(hd.plate('sode_cap', C, 'Sode_L', 'urushi', th=.0060, rim_r=.0044, rim_mat='silver', corner=.014, res=.0021, inner='urushi2')); L.append(hd.seam('sode_cap_seam', C, [(.06, .22), (.30, .20), (.70, .20), (.94, .22)], 'Sode_L', .0012, 'urushi')); L.append(hd.rivets('sode_cap_rivets', C, [(u, .80) for u in np.linspace(.06, .94, 9)], 'Sode_L', .0034, 'silver', None))
    # inlaid machined plate with a tiny light, corner fittings
    Q = hd.patch(S.lift(.0118), hd.box(-.034, .034, -.034, .012)); L.append(hd.plate('sode_inlay', Q, 'Sode_L', 'silver', th=.0045, rim='step', rim_r=.0014, corner=.006, res=.0016, cuts=dict(u=[.22, .78]))); L.append(hd.light('sode_light', Q, (.5, .5), 'Sode_L', (.022, .0026), 0, .0004)); L.append(hd.bolts('sode_inlay_bolts', Q, [(.10, .25), (.10, .75), (.90, .25), (.90, .75)], 'Sode_L', .0019))
    for s in (-1, 1): L.append(rope(f'sode_cord{s}', [tuple(S.lift(.004)(np.array(s*.085), np.array(-.052))), (.300, .010+s*.080, 1.816), (.240, .010+s*.066, 1.800), (.165, .010+s*.050, 1.800)], .0050, 'Shoulder_L', 3, mats=('cord',)))
    # two small lames that close the joint under the board
    U = hd.wrap('upperarm', .0125, 14); o, F = rows('shoulder', U, 3, lambda i: (-12+6*i, 196-4*i), (-.066, .058), lambda i: 'urushi', 'UpperArm_L', 18, up=.0045, lacing=np.linspace(.1, .9, 6), th=.0032, res=.0026, knots=False); L += o
    return hd.mirror(L)

def yoke():
    """what fills the gap between shoulder strap and board: a quilted collar piece and four curved lames that follow the shoulder"""
    S = hd.loft([(.060, .098, .098, 0, .000), (.110, .110, .106, 0, .002), (.170, .110, .104, 0, .004), (.230, .104, .100, 0, .002), (.300, .096, .088, 0, -.004), (.335, .086, .070, 0, -.012)], (0, .010, 1.688), (1, .010, 1.688), (0, 0, 1)); L = []
    quilt = lambda a, t: .0042*np.sqrt(np.abs(np.sin(np.pi*(t/.026+a/26))*np.sin(np.pi*(t/.026-a/26))))-.002; o = hd.shell('yoke_quilt', S.lift(-.002), 'Shoulder_L', 'gi', (-128, 128), (.070, .318), quilt, .0040); x = co(o)[:, 0]; w = hd.step(.13, .21, x); L.append(group(o, {'Chest': 1-w, 'Shoulder_L': w}))
    for i in range(4):
        a, b_ = .136+.040*i, .188+.040*i; k = 13; F = hd.patch(S.lift(.0040+.0022*(3-i)), hd.box(-96+4*i, 96-4*i, a, b_, bot=lambda e: .005*(1-abs(e)**2)), relief=[lambda u, v, P: .0045*v-.002, kozane(k, .0030)]); L.append(hd.plate(f'yoke_lame{i}', F, 'Shoulder_L', 'blood' if i == 1 else 'urushi', th=.0036, rim_r=.0024, rim_mat='silver', edges='b', corner=.006, res=.0022, inner='urushi2'))
        for q in (.10, .5, .90): L.append(hd.rivets(f'yoke_lame{i}_{int(q*100)}_rivets', F, [(q, .55)], 'Shoulder_L', .0026, 'silver', None))
    # a standing collar of small scales between the straps, front and back open to the throat guard
    C = hd.loft([(1.690, .128, .118, 0, .006), (1.735, .112, .102, 0, .006), (1.775, .102, .096, 0, .004), (1.800, .100, .096, 0, .004)], (0, .004, 0), (0, .004, 1)); F = hd.patch(C, hd.box(30, 172, 1.800, 1.705, top=lambda e: -.018*abs(e)**2), relief=[kozane(17, .0030), lambda u, v, P: .006*v]); L.append(hd.plate('yoke_collar', F, 'Chest', 'urushi', th=.0036, rim_r=.0028, rim_mat='silver', edges='tb', corner=.006, res=.0022, inner='urushi2'))
    return hd.mirror(L)

# ------------------------------------------------------------------ arms
def arms():
    L = []; W = hd.wrap('upperarm', .0100, 14); fold = lambda a, t: .0036*np.sin(t*150+.05*a+1.5*np.sin(np.radians(2*a)))*hd.step(.05, .09, t)*(1-hd.step(.250, .275, t))+.0055*np.sin(np.pi*np.clip((t-.04)/.24, 0, 1)); L.append(hd.weights(hd.shell('kote_sleeve', W, 'UpperArm_L', 'gi', (0, 360), (.035, .285), fold, .0032)))
    C = hd.patch(W.lift(.0045), hd.box(0, 359.9, .262, .290)); L.append(hd.plate('kote_sleeveband', C, 'UpperArm_L', 'urushi', th=.0030, rim_r=.0022, rim_mat='silver', edges='tb', corner=0, res=.0028))
    # elbow: six sided dome with radiating flutes
    E = hd.wrap('elbow', .0195, 16); flu = [[(.5+.08*cos(a), .5+.10*sin(a)), (.5+.27*cos(a), .5+.27*sin(a)), (.5+.43*cos(a), .5+.43*sin(a))] for a in np.linspace(0, 2*pi, 10, endpoint=False)]
    F = hd.patch(E, hd.sides([(118, -.046), (152, -.060), (186, -.046)], [(186, -.046), (208, .0), (186, .050)], [(118, .050), (152, .064), (186, .050)], [(118, -.046), (96, .0), (118, .050)]), relief=[lambda u, v, P: .0090*np.clip(1-((u-.5)/.5)**2-((v-.5)/.5)**2, 0, 1)]+[hd.flute(c, .013, .0030) for c in flu]); L.append(hd.plate('kote_elbow', F, 'Forearm_L', 'urushi', th=.0042, rim_r=.0032, rim_mat='silver', corner=.010, res=.0017, inner='urushi2'))
    b = hd.Buf(); hd._lathe(b, [(.0125, -.003), (.0125, .0012), (.0112, .0024), (.0080, .0026), (.0070, .0050), (.0040, .0064), (0, .0066)], F.frame(.5, .5, 0, .0002), 'silver', 32); L.append(b.make('kote_elbow_bolts', 'Forearm_L', 40))
    # splints on the forearm, tied by two red cross plates
    A = hd.wrap('forearm', .0135, 14)
    for k, a in enumerate((-8, 22, 52, 82, 112, 142, 172, 202)):
        w = 12.6; F = hd.patch(A, hd.box(a-w, a+w, .052+.012*abs(k-4)/4, .262, left=lambda e: 1.2*e, right=lambda e: -1.2*e, top=lambda e: -.007*(1-abs(e)**1.5), bot=lambda e: .008*(1-abs(e)**1.5)), keel=.0036, keel_w=.9); L.append(hd.plate(f'kote_splint{k}', F, 'Forearm_L', 'urushi' if k not in (3, 4) else 'blood', th=.0040, rim_r=.0022, rim_mat='silver', edges='tb', corner=.005, res=.0020)); L.append(hd.rivets(f'kote_splint{k}_rivets', F, [(.5, .06), (.5, .94)], 'Forearm_L', .0028, 'silver', None))
    for i, t in enumerate((.104, .216)):
        F = hd.patch(A.lift(.0062), hd.box(-24, 218, t-.0105, t+.0105), relief=[lambda u, v, P: .0014*np.cos(2*np.pi*u*8)]); L.append(hd.plate(f'kote_cross{i}', F, 'Forearm_L', 'urushi', th=.0032, rim_r=.0022, rim_mat='silver', edges='tb', corner=.004, res=.0020)); L.append(hd.rivets(f'kote_cross{i}_rivets', F, [((k+.5)/8, .5) for k in range(8)], 'Forearm_L', .0024, 'silver', None))
        X = hd.patch(A.lift(.004), hd.box(214, 340, t-.011, t+.011)); L.append(hd.strap(f'kote_strap{i}', X, [(0, .5), (.5, .5), (1, .5)], 'Forearm_L', .015, .0026, .5, 3, 'leather', metal='silver', stitch=False))
    V_ = hd.patch(A.lift(.0072), hd.box(80, 114, .128, .192)); h = (.20, .80, .20, .62); L.append(hd.plate('kote_module', V_, 'Forearm_L', 'silver', th=.0060, rim='step', rim_r=.0015, corner=.006, res=.0015, holes=[h])); L.append(hd.vent('kote_modulevent', V_, h, 'Forearm_L', 5, 'mech', .007, .0055)); L.append(hd.light('kote_light', V_, (.5, .80), 'Forearm_L', (.013, .0022)))
    # hands: glove and jointed fingers, over them one domed guard to the knuckles
    import gauntlets as G; Fi = [G.finger(i) for i in range(4)]; Th = G.thumb(); H = G.hand(); gl, field = G.core(Fi, Th, H); keep = [o for o in G.back(H, Fi) if any(k in o.name for k in ('wrist0', 'wrist1', 'wrist2'))]; drop = [o for o in list(__import__('bpy').data.objects) if o.name.startswith(('gauntlets_back', 'gauntlets_tend', 'gauntlets_knuck', 'gauntlets_studs', 'gauntlets_krib', 'gauntlets_cuff', 'gauntlets_latch', 'gauntlets_light'))]; [__import__('bpy').data.objects.remove(o) for o in drop]
    L += [gl]+G.palm(field)+G.fingers(Fi)+G.pivots(Fi)+G.thumbs(Th)+keep; S = H.S; k = H.marks[1]; ys = [f.P[1][1] for f in Fi]
    dome = lambda u, v, P: .0062*np.clip(1-(2*u-1)**2, 0, 1)*np.sin(np.pi*np.clip(v*.86+.10, 0, 1))+.0032*np.max([g(P[..., 1]-HANDT[1], y, .0075) for y in ys], 0)*hd.step(.55, .92, v)
    F = hd.patch(S.lift(.0052), hd.box(-96, 96, .004, k+.0065, top=lambda e: .010*(1-abs(e)**2), bot=lambda e: -.010*abs(e)**2.5), relief=[dome]); L.append(hd.plate('tekko', F, 'Hand_L', 'urushi', th=.0030, rim_r=.0022, rim_mat='silver', corner=.012, res=.0013, inner='urushi2')); L.append(hd.seam('tekko_seam', F, [[(.18, .20), (.30, .55), (.32, .84)], [(.82, .20), (.70, .55), (.68, .84)]], 'Hand_L', .0009, 'urushi')); q = F.frame(.5, .40, 0, .0002); b = hd.Buf(); hd._lathe(b, [(.0105, -.002), (.0105, .0010), (.0094, .0022), (.0064, .0022), (.0058, .0036), (.0030, .0046), (0, .0047)], q, 'silver', 30); L.append(b.make('tekko_bolts', 'Hand_L', 40)); L.append(hd.rivets('tekko_rivets', F, [(.10, .30), (.90, .30), (.12, .72), (.88, .72)], 'Hand_L', .0020, 'silver', None))
    return hd.mirror(L)
def build(): hd.part('bushi'); return cuirass()+yoke()+boards()+arms()
if __name__ == '__main__' and 'preview' in sys.argv:
    import time, undersuit, kabuto; t = time.time(); hd.reset(); U = undersuit.cached(); import gauntlets; U = gauntlets.hide_hand(U); hd.part('bushi'); O = build(); print('build', round(time.time()-t)); hd.stats(O); K = kabuto.build(); [setattr(o, 'hide_render', False) for o in K]
    if 'check' in sys.argv: hd.clearance([o for o in O if not o.name.endswith('_m') and o.name[:4] in ('yoke','do_c','do_s','do_b','do_f','do_h','sode','shou','kote')])
    if 'close' in sys.argv: hd.render('bushi_close.png', U+K+O, [((0, -.10, 1.55), 1.5, -20, 5), ((.38, 0, 1.62), 1.3, 60, 10), ((0, .1, 1.52), 1.5, 170, 8)], 700, 900, 48)
    elif 'arm' in sys.argv: hd.render('bushi_arm.png', U+K+O, [((.40, 0, 1.22), 1.3, 70, 5), ((.40, 0, 1.22), 1.3, 0, 5), ((.40, 0, 1.22), 1.3, 170, 8)], 600, 900, 48)
    elif 'check' in sys.argv: pass
    else: hd.render('bushi.png', U+K+O, [((0, 0, 1.6), 3.4, a, e) for a, e in ((0, 3), (-35, 8), (90, 4), (180, 10), (15, 55))], 500, 620, 40)
