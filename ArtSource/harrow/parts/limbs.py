"""Harrow's limbs: narrow blade-like plates over exposed actuators; clawed gauntlets, taloned sabatons."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hd, numpy as np
from math import *
from mathutils import Matrix, Vector
from hd import V, HIP, KNEE, ANK, BALL, SHO, ELB, WRI, HANDT, step, _nrm
import kit, shoulders
T = Matrix.Translation
def fin(b, P, up, w, th=.0045, mat='black', ridge=.0022, n=40):
    """free curved blade through points P; up = direction of its flat side; w(t) half width"""
    C = kit.smooth(P, n); Tn, S, N = kit.frames(C, up); kit.sheet(b, C, S, N, w, lambda x, t, s: ridge*(1-np.abs(s))**1.2, lambda s, t: th*(1-np.abs(s)**2)**.7*(1-.6*t), mat, 17); return C, S, N
tip = lambda W, a=.35, p=.8: (lambda t: W*(.55+.45*step(0, a, t))*np.maximum(1-np.clip((t-a)/(1-a), 0, 1)**2, 0)**p+.0004)
def upperarm():
    S = hd.wrap('upperarm', .011, 8); B = 'UpperArm_L'; q = []
    O = hd.sides([(38, .070), (85, .045), (128, .072)], [(128, .072), (134, .16), (104, .300)], [(72, .315), (88, .328), (104, .300)], [(38, .070), (34, .16), (72, .315)])
    F = hd.patch(S, O, relief=[hd.flute([(.5, .02), (.5, .97)], .026, .0060), hd.flute([(.22, .10), (.24, .45), (.42, .85)], .012, .0028, 'groove'), hd.flute([(.78, .10), (.76, .45), (.58, .85)], .012, .0028, 'groove')])
    q.append(hd.plate('limbs_rerebrace', F, B, 'black', th=.0042, rim_r=.0028, rim_mat='bronze', corner=.006, res=.0021)); q += kit.det(hd.rivets('limbs_rerebraceriv', F, [(.16, .12), (.84, .12), (.10, .40), (.90, .40)], B, .0030), hd.seam('limbs_rerebraceseam', F, [(.08, .26), (.5, .20), (.92, .26)], B, .0012, 'black'))
    F2 = hd.patch(S.lift(-.0035), hd.box(-122, 26, .115, .255, top=lambda e: .025*e, bot=lambda e: -.02*e), relief=[hd.flute([(.5, .1), (.5, .9)], .03, .003, 'round')]); q.append(hd.plate('limbs_bicep', F2, B, 'carbon', th=.003, rim='step', rim_r=.0014, rim_mat='steel2', corner=.012, res=.0026, inner='dark'))
    a = S.lift(.004); p = lambda an, t: V(a(np.array([float(an)]), np.array([float(t)]))[0]); q.append(hd.piston('limbs_armpiston', p(-150, .075), p(-165, .315), B, .0088, 'mech', stroke=.52)); q.append(hd.cable('limbs_armloom', [p(-178, .06), p(172, .14), p(176, .22), p(-176, .31)], B, 4, .0028, .0048, (.15, .5, .85), seed=7))
    for t, r in ((.050, .050), (.318, .041)):                 # clamps that carry the hardware
        P = hd.patch(S.lift(-.003), hd.box(-178, 178, t-.011, t+.011)); q.append(hd.plate(f'limbs_armband{t}', P, B, 'black2', th=.004, rim='step', rim_r=.0013, corner=.002, res=.0026)); q += kit.det(hd.bolts(f'limbs_armbandb{t}', P, [(x, .5) for x in (.08, .25, .42, .58, .75, .92)], B, .0024))
    return q
def elbow():
    ax = _nrm(np.cross(V(ELB)-V(SHO), V(WRI)-V(ELB))); ax = ax*np.sign(ax[0]); q = []; M = hd.frame(V(ELB)+ax*.036, ax, (0, 0, 1)); q.append(hd.joint('limbs_elbow', M, .030, .022, 'Forearm_L')); q.append(hd.joint('limbs_elbowin', hd.frame(V(ELB)-ax*.034, -ax, (0, 0, 1)), .024, .016, 'Forearm_L')); b = hd.Buf()
    bk = _nrm(_nrm(V(ELB)-V(SHO))+_nrm(V(ELB)-V(WRI))); e = V(ELB)+bk*.030; dn = _nrm(V(ELB)-V(SHO))
    fin(b, [e-dn*.055+bk*.004, e+bk*.022, e+bk*.052+dn*.050, e+bk*.066+dn*.120], bk, tip(.034, .40), .0055, 'quill', .010); fin(b, [e-dn*.030+bk*.012, e+bk*.031+dn*.010, e+bk*.060+dn*.052], bk, tip(.020, .4), .0040, 'bone2', .006); q.append(b.make('limbs_couter', 'Forearm_L', 38)); return q
def forearm():
    S = hd.wrap('forearm', .0115, 8); B = 'Forearm_L'; q = []
    O = hd.sides([(28, .070), (62, .050), (92, .034), (92, .034), (126, .052), (158, .075)], [(158, .075), (150, .16), (146, .262)], [(34, .262), (92, .284), (146, .262)], [(28, .070), (24, .16), (34, .262)]); hv = (.62, .74, .36, .66)
    F = hd.patch(S, O, relief=[hd.flute([(.50, .03), (.50, .97)], .024, .0080), hd.flute([(.24, .12), (.30, .5), (.34, .92)], .014, .0032, 'groove'), hd.flute([(.84, .14), (.84, .90)], .012, .0028, 'groove')])
    q += [hd.plate('limbs_vambrace', F, B, 'black', th=.0045, rim_r=.0030, rim_mat='bronze', corner=.006, res=.0020, holes=[hv]), hd.vent('limbs_vambracevent', F, hv, B, 7, 'bone2', .007, .004)]; q += kit.det(hd.rivets('limbs_vambraceriv', F, [(.10, .16), (.92, .18), (.09, .88), (.92, .88)], B, .0030), hd.seam('limbs_vambraceseam', F, [[(.06, .30), (.30, .24), (.47, .30)], [(.53, .22), (.80, .24), (.95, .30)]], B, .0012, 'black'))
    F2 = hd.patch(S.lift(-.004), hd.box(172, 380, .085, .245, top=lambda e: .012*e*e, bot=lambda e: -.012*e*e), relief=[hd.flute([(x, .08), (x, .92)], .018, .0024, 'groove') for x in (.3, .5, .7)]); q.append(hd.plate('limbs_underarm', F2, B, 'carbon', th=.003, rim='step', rim_r=.0014, rim_mat='steel2', corner=.010, res=.0026, inner='dark'))
    p = lambda an, t, l=0.: V(S.lift(l)(np.array([float(an)]), np.array([float(t)]))[0]); q.append(hd.piston('limbs_forepiston', p(196, .070, .004), p(188, .275, .001), B, .0068, 'mech', stroke=.55)); b = hd.Buf(); ax = _nrm(V(WRI)-V(ELB))
    for k, (t, ln, w) in enumerate(((.075, .165, .0155), (.125, .150, .0145), (.175, .130, .0130))):       # three blades on the outer edge, like flight feathers
        r = p(140, t, .002); n = _nrm(V(S.n(np.array([140.]), np.array([t]))[0])); fin(b, [r-n*.004, r+n*.018+ax*ln*.30, r+n*.030+ax*ln*.68, r+n*.028+ax*ln], np.cross(n, ax), tip(w, .35), .0040, 'quill', .0030)
    q.append(b.make('limbs_finblades', B, 38))
    C = hd.patch(S.lift(.001), hd.box(-176, 176, .262, .298, bot=lambda e: .012*abs(sin(3*pi*e/1.0))**1.5), relief=[lambda u, v, P: .0060*v*v]); q.append(hd.plate('limbs_cuff', C, B, 'black2', th=.0034, rim_r=.0022, rim_mat='bronze', edges='tb', corner=.003, res=.0021)); return q
def hand():
    import gauntlets as g
    fs = [g.finger(i) for i in range(4)]; th = g.thumb(); bk = g.hand(); glove, field = g.core(fs, th, bk); L = [glove]
    for i, B in enumerate(fs): p, d = B.marks[1:]; e = B.len; L += g.digit(f'limbs_f{i}', B, [(.004, .025, 's'), (.021, p-.0075, 'p'), (p-.0135, p+.0100, 'cop'), (p+.0060, d-.0030, 'p'), (d-.0080, d+.0075, 'cop')], g.FI, 92 if i in (0, 3) else 88, e)
    p = th.marks[1]; e = th.len; L += g.digit('limbs_t', th, [(-.0400, -.0180, 'r'), (-.0215, -.0040, 'r')], g.H, 92, e)+g.digit('limbs_u', th, [(-.0100, .0125, 'cop'), (.0085, p-.0045, 'p'), (p-.0100, p+.0095, 'cop')], g.TH, 94, e)
    for k, (B, ln, w, bone) in enumerate([(B, .046, .0098*B.k, g.FI) for B in fs]+[(th, .040, .0105, g.TH)]):      # talons: they grow out of the last joint and pass the haft
        b = hd.Buf(); d = B.marks[-1]; t0 = d-.004; C, Tn, Sd, D = [np.array([x[0] for x in [q]])[0] for q in B.at(np.array([t0]))]; C1, T1, _, D1 = [q[0] for q in B.at(np.array([B.len+.001]))]; c0 = C+V(HANDT); c1 = C1+V(HANDT); P = [c0+D*.0060, (c0+c1)/2+D*.0040+D1*.0040, c1+D1*.0046, c1+T1*ln*.45+D1*.0075, c1+T1*ln*.72+D1*.0165]
        X = kit.smooth(P, 40); Tn, S, N = kit.frames(X, D); u = _nrm(np.cross(np.broadcast_to(Sd, X.shape), Tn)); N = u*np.sign((u*D).sum(-1, keepdims=True)[0]); S = np.cross(Tn, N); kit.sheet(b, X, S, N, lambda t, w=w: w*(1-.25*t)*np.maximum(1-t**2.6, 0)**.8+.0003, lambda x, t, s: .0030*(1-np.abs(s))-.0042*s*s*(1-t), lambda s, t: .0072*(1-t)**.6*(1-.8*s*s)+.0006, 'bone2_thin', 15); L.append(b.make(f'limbs_talon{k}', bone, 35))
    L += [o for o in g.back(bk, fs) if not any(k in o.name for k in ('cuff', 'latch', 'light', 'wrist0'))]; L += g.cables(bk, th); kit.swap(L, steel_thin='black_thin', steel='black'); [kit.det(o) for o in L if o.name.endswith('_rv') or any(k in o.name for k in ('studs', 'kribs', 'tendons', 'bolts'))]; b = hd.Buf()
    for i, f in enumerate(fs):                                # knuckle thorns
        k = bk.marks[1]; a = bk.ang(f.P[1][1], k); c = V(bk.S(np.array([a]), np.array([k-.004]))[0]); n = V(bk.S.n(np.array([a]), np.array([k-.004]))[0]); t = bk.T[len(bk.T)//2]; fin(b, [c+n*.006-t*.010, c+n*.0135, c+n*.017+t*.014, c+n*.0145+t*.030], n, tip(.0062, .3), .0040, 'bone2_thin', .0035, 24)
    L.append(b.make('limbs_thorns', g.H, 35)); return L
for _k in ('black', 'black2', 'bone2'): hd.RECIPE[_k+'_thin'] = lambda N, co, k=_k: hd.RECIPE[k](__import__('gauntlets')._Thin(N, .0010), co)
def thigh():
    S = hd.wrap('thigh', .012, 8); B = 'Thigh_L'; q = []
    O = hd.sides([(-52, .100), (-8, .072), (40, .050), (96, .062)], [(96, .062), (88, .20), (60, .385)], [(-36, .385), (8, .425), (60, .385)], [(-52, .100), (-50, .22), (-36, .385)])
    F = hd.patch(S, O, relief=[hd.flute([(.44, .02), (.42, .5), (.46, .97)], .034, .0095), hd.flute([(.20, .08), (.20, .5), (.34, .92)], .018, .0036, 'groove'), hd.flute([(.70, .06), (.68, .5), (.60, .92)], .018, .0036, 'groove'), hd.flute([(.86, .10), (.84, .75)], .016, .0050)])
    q.append(hd.plate('limbs_cuisse', F, B, 'black', th=.0046, rim_r=.0034, rim_mat='bronze', corner=.008, res=.0026)); q += kit.det(hd.rivets('limbs_cuisseriv', F, [(.10, .12), (.92, .12), (.10, .80), (.90, .80)], B, .0036), hd.seam('limbs_cuisseseam', F, [(.06, .34), (.42, .28), (.94, .36)], B, .0014, 'black'))
    F2 = hd.patch(S.lift(-.004), hd.box(108, 206, .10, .36, top=lambda e: -.02*e, bot=lambda e: .02*e), relief=[hd.flute([(.5, .06), (.5, .94)], .05, .004, 'round')]); q.append(hd.plate('limbs_hamstring', F2, B, 'carbon', th=.003, rim='step', rim_r=.0016, rim_mat='steel2', corner=.014, res=.0032, cuts=dict(v=[.33, .66]), inner='dark'))
    p = lambda an, t, l=0.: V(S.lift(l)(np.array([float(an)]), np.array([float(t)]))[0]); q.append(hd.piston('limbs_thighpiston', p(100, .13, .010), p(98, .455, .008), B, .0115, 'mech', stroke=.55)); q.append(hd.cable('limbs_thighloom', [p(-80, .12, .002), p(-96, .22, .002), p(-92, .33, .002), p(-84, .44, .002)], B, 4, .0034, .0058, (.12, .5, .88), seed=9))
    P = hd.patch(S.lift(-.002), hd.box(-178, 178, .440, .466)); q.append(hd.plate('limbs_thighband', P, B, 'black2', th=.0045, rim='step', rim_r=.0015, corner=.002, res=.003)); q += kit.det(hd.bolts('limbs_thighbandb', P, [(x, .5) for x in (.08, .25, .42, .58, .75, .92)], B, .0028)); return q
def knee():
    q = [hd.joint('limbs_kneeout', hd.frame(V(KNEE)+V((.043, .006, 0)), (1, 0, 0), (0, 0, 1)), .032, .022, 'Shin_L'), hd.joint('limbs_kneein', hd.frame(V(KNEE)+V((-.041, .006, 0)), (-1, 0, 0), (0, 0, 1)), .028, .018, 'Shin_L')]
    def cop(name, k, zt, zb, w, out, off, mat):
        Z = np.linspace(zt, zb, 11); P = []
        for z in Z:
            e = (z-KNEE[2]); W = w(e); y = KNEE[1]-out(e); P.append([(KNEE[0]+s*W, y+abs(s)**1.7*(.052+off*0)+off, z+.0) for s in np.linspace(-1, 1, 9)])
        F = hd.patch(hd.net(P, (KNEE[0], KNEE[1]+.06, KNEE[2])), None, relief=[hd.flute([(.5, .02), (.5, .98)], .024, .0085)]); return hd.plate(name, F, 'Shin_L', mat, th=.0046, rim_r=.0030, rim_mat='bronze', corner=.004, res=.0022), F
    a, F = cop('limbs_poleyn', 0, KNEE[2]+.145, KNEE[2]-.050, lambda e: float(np.interp(e, (-.05, -.02, .03, .08, .145), (.026, .044, .048, .032, .003))), lambda e: float(np.interp(e, (-.05, 0, .05, .10, .145), (.056, .070, .073, .074, .080))), 0, 'black'); q.append(a); q += kit.det(hd.rivets('limbs_poleynriv', F, [(.10, .62), (.90, .62), (.12, .86), (.88, .86)], 'Shin_L', .0032))
    a, _ = cop('limbs_poleyn2', 1, KNEE[2]-.020, KNEE[2]-.105, lambda e: float(np.interp(e, (-.105, -.06, -.02), (.008, .036, .044))), lambda e: float(np.interp(e, (-.105, -.06, -.02), (.054, .057, .060))), 0, 'black2'); q.append(a); return q
def shin():
    S = hd.wrap('shin', .0120, 8); B = 'Shin_L'; q = []
    O = hd.sides([(-84, .110), (-40, .078), (0, .066), (0, .066), (40, .078), (92, .105)], [(92, .105), (84, .28), (66, .430)], [(-62, .430), (0, .470), (66, .430)], [(-84, .110), (-78, .28), (-62, .430)]); hv = (.80, .88, .28, .56)
    F = hd.patch(S, O, relief=[hd.flute([(.5, .01), (.5, .99)], .034, .0130), hd.flute([(.27, .07), (.28, .5), (.38, .95)], .018, .0040, 'groove'), hd.flute([(.73, .07), (.72, .5), (.62, .95)], .018, .0040, 'groove')])
    q += [hd.plate('limbs_greave', F, B, 'black', th=.0048, rim_r=.0034, rim_mat='bronze', corner=.008, res=.0024, holes=[hv]), hd.vent('limbs_greavevent', F, hv, B, 8, 'bone2', .008, .0045)]; q += kit.det(hd.rivets('limbs_greaveriv', F, [(.07, .10), (.93, .10), (.08, .90), (.92, .90), (.07, .5)], B, .0034), hd.seam('limbs_greaveseam', F, [[(.05, .22), (.30, .18), (.46, .26)], [(.54, .26), (.70, .18), (.95, .22)], [(.06, .80), (.30, .76), (.46, .84)], [(.54, .84), (.70, .76), (.94, .80)]], B, .0013, 'black'))
    F2 = hd.patch(S.lift(-.004), hd.box(112, 238, .085, .255, bot=lambda e: .05*(1-abs(e))), keel=.010, keel_w=.7, relief=[hd.flute([(.25, .1), (.4, .9)], .016, .003, 'groove'), hd.flute([(.75, .1), (.6, .9)], .016, .003, 'groove')]); q.append(hd.plate('limbs_calf', F2, B, 'black2', th=.004, rim_r=.0028, rim_mat='bronze', corner=.010, res=.0028))
    p = lambda an, t, l=0.: V(S.lift(l)(np.array([float(an)]), np.array([float(t)]))[0])
    for s in (-1, 1): q.append(hd.piston(f'limbs_achilles{s}', p(180+s*24, .285, .010), p(180+s*30, .485, .004), B, .0078, 'mech', stroke=.5))
    q.append(hd.tube('limbs_shinhose', [p(180, .24, -.004), p(180, .33, .018), p(180, .42, .016), p(180, .50, .002)], .0062, B, 'rubber')); P = hd.patch(S.lift(-.002), hd.box(-178, 178, .488, .512)); q.append(hd.plate('limbs_shinband', P, B, 'black2', th=.0042, rim='step', rim_r=.0014, corner=.002, res=.003)); return q
def foot():
    S = hd.wrap('foot', .009, 6); q = []; cuts = [(.050, .100), (.088, .132), (.120, .166), (.154, .200), (.190, .234)]
    for k, (a, e) in enumerate(cuts):                         # sabaton: overlapping keeled lames
        F = hd.patch(S.mod(lambda A, t, a=a, e=e: .0010+.0040*(t-a)/(e-a)), hd.box(-104, 104, a, e, bot=lambda x: .016*(1-abs(x))**1.3, top=lambda x: .010*(1-abs(x))), keel=.0075, keel_w=.45); q.append(hd.plate(f'limbs_sabaton{k}', F, 'Foot_L' if k < 4 else 'Toe_L', 'quill' if k % 2 == 0 else 'quill2', th=.0034, rim_r=.0022, rim_mat='bronze', edges='b', corner=.004, res=.0023)); q += kit.det(hd.rivets(f'limbs_sabatonriv{k}', F, [(.12, .5), (.88, .5)], q[-1]['bone'], .0026))
    F = hd.patch(S.lift(.002), hd.box(-112, 112, .222, .296, top=lambda x: .010*(1-abs(x))), keel=.008, keel_w=.4); q.append(hd.plate('limbs_toecap', F, 'Toe_L', 'quill2', th=.0036, rim_r=.0024, corner=.012, res=.0023)); b = hd.Buf(); x0, y0 = BALL[0]+.003, BALL[1]
    for dx, sp, ln, w in ((0, 0, .118, .0150), (.024, .012, .092, .0120), (-.024, -.010, .092, .0120)): fin(b, [(x0+dx, y0-.040, .050-abs(dx)*.3), (x0+dx+sp*.4, y0-.075, .056-abs(dx)*.5), (x0+dx+sp*.8, y0-.040-ln*.75, .036), (x0+dx+sp, y0-.040-ln, .006)], (0, 0, 1), tip(w, .30), .0110, 'black', .0065)
    q.append(b.make('limbs_toes', 'Toe_L', 38)); b = hd.Buf(); fin(b, [(ANK[0], ANK[1]+.040, .105), (ANK[0], ANK[1]+.066, .085), (ANK[0], ANK[1]+.098, .058), (ANK[0], ANK[1]+.128, .052)], (0, .4, 1), tip(.0135, .3), .0080, 'bone2', .005); q.append(b.make('limbs_spur', 'Foot_L', 38))
    H = hd.loft([(.012, .036, .048), (.05, .041, .052), (.09, .042, .050), (.115, .040, .046)], (ANK[0], ANK[1]+.020, 0), (ANK[0], ANK[1]+.020, 1)); F = hd.patch(H, hd.box(82, 278, .108, .012, bot=lambda e: 0), relief=[hd.flute([(.5, .05), (.5, .95)], .02, .005)]); q.append(hd.plate('limbs_heel', F, 'Foot_L', 'black', th=.004, rim_r=.0026, rim_mat='bronze', edges='tlr', corner=.006, res=.0026))
    for s, n in ((1, 'o'), (-1, 'i')): q.append(hd.joint('limbs_ankle'+n, hd.frame(V(ANK)+V((s*.040, .006, 0)), (s, 0, 0), (0, 0, 1)), .020, .012, 'Foot_L'))
    Y = np.linspace(ANK[1]+.055, BALL[1]-.10, 24); P = np.stack([np.stack([np.interp(Y, (-.22, -.15, -.05, .03, .1), (x0, x0, x0-.004, ANK[0]+.003, ANK[0]))+s*np.interp(Y, (-.22, -.16, -.10, .0, .06, .1), (.020, .036, .038, .029, .031, .020)), Y, np.full(24, .004)], -1) for s in (-1, -.5, 0, .5, 1)]); F = hd.patch(hd.net(P, (ANK[0], 0, .2)), None, relief=[lambda u, v, P: .0018*(np.abs(np.sin(u*pi*13)) > .5)]); q.append(hd.plate('limbs_sole', F, 'Foot_L', 'rubber', th=.005, rim='plain', corner=.02, res=.0035)); return q
def build(): hd.part('limbs'); return kit.mirror(upperarm()+elbow()+forearm()+hand()+thigh()+knee()+shin()+foot())
