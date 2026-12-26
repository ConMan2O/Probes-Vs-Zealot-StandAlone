"""Arms of the second Oni, both sides: upper arm housing out of the sleeve, elbow with pivot discs, forearm of long sculpted shells over dark works, wrist cuff, machine fist round the sword grip.
The fist keeps the finger layout of gauntlets.py (bar of radius .0165 through HANDT along Y).   bl.sh parts/arms.py preview [views] [bend]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from omech import *
import gauntlets as GL
from hd import SHO, ELB, WRI, HANDT
UA, FA, HA, FI, TH = 'UpperArm_L', 'Forearm_L', 'Hand_L', 'Fingers_L', 'Thumb_L'; G = V(HANDT)
E_ = _nrm(np.cross(V(ELB)-V(SHO), V(WRI)-V(ELB))); E_ = E_*np.sign(E_[0])                         # hinge of the elbow, outwards
MU = hd.frame(ELB, V(SHO)-V(ELB), E_); MF = hd.frame(WRI, V(ELB)-V(WRI), E_); LU = float(np.linalg.norm(V(SHO)-V(ELB))); LF = float(np.linalg.norm(V(ELB)-V(WRI)))
W = lambda M, P: hd._xf(M, V(P).reshape(-1, 3)).reshape(np.shape(P))
side = lambda M, c, d, x=(0, 0, 1): M@hd.frame(c, d, x)
def loft(M, rows): return hd.loft(rows, M@Vector((0, 0, 0)), M@Vector((0, 0, 1)), M.to_3x3()@Vector((0, -1, 0)))
def shell(name, S, a, h, bone, mat='gunp', th=.006, corner=.010, res=.0026, keel=0., keel_w=1., relief=(), lift=0., cuts=(), **k):
    """sculpted shell on S: a0..a1 degrees, h = (top, bottom)"""
    F = hd.patch(S.lift(lift) if lift else S, hd.box(a[0], a[1], h[0], h[1], **k), keel, keel_w, relief); return hd.plate(name, F, bone, mat, th=th, rim='plain', rim_mat=mat+'_edge', corner=corner, res=res, inner='gun2', cuts=dict(v=list(cuts))), F
# ------------------------------------------------------------------ upper arm and elbow
def upper():
    L = []; M = MU
    def core(b):
        hd._lathe(b, [(0, .044), (.030, .044), (.034, .049), (.034, .062), (.030, .066), (.030, .074), (.036, .080), (.040, .100), (.044, .22), (.044, LU-.02), (0, LU-.01)], M, 'mechd', 40); hd._lathe(b, [(.052*cos(a), LU+.052*sin(a)) for a in np.linspace(-pi/2, pi/2, 21)], M, 'mechd', 40)
        for s, r in ((1, .0310), (-1, .0335)): disc(b, side(M, (s*.0500, 0, 0), (s, 0, 0)), r, .0135, bolts=5, glow=s < 0)
        hd._cyl(b, side(M, (-.050, 0, 0), (1, 0, 0)), .015, .100, 'mechd', 24)
        for i, x in enumerate((-.0085, .0085)): hd._cyl(b, side(M, (x, -.0425, .104), (0, 0, 1)), .0062, .050, 'mechd' if i else 'gun2', 18); hd._cyl(b, side(M, (x, -.0425, .118), (0, 0, 1)), .0070, .006, 'rustd', 18)
        hd._block(b, M@T((0, -.0445, .160)), (.017, .012, .012), 'rustd', .002)
    L.append(turned('arms_upper_core', UA, M, core))
    # front housing with its slot
    ring = lambda z, w, y, d: [(-w, y+d, z), (-w*.62, y, z), (w*.62, y, z), (w, y+d, z), (w*.94, y+d+.012, z), (-w*.94, y+d+.012, z)]
    B = solid([ring(.064, .023, -.044, .010), ring(.081, .034, -.056, .017), ring(.125, .0375, -.0585, .019), ring(.185, .0375, -.0570, .019), ring(.205, .033, -.050, .016)])
    slot = [prism([(.0165*cos(a), (.020 if sin(a) > 0 else -.020)+.0165*sin(a)) for a in np.linspace(.001, 2*pi-.001+.0, 33)[:-1]], -.02, .03, side(M, (0, -.052, .132), (0, -1, 0), (1, 0, 0)) if 0 else hd.frame((0, -.048, .132), (0, -1, 0), (1, 0, 0)))]
    L.append(hard('arms_housing', UA, 'gunp', B, slot+[box((s*.029, -.050, .13), (.0024, .012, .16)) for s in (-1, 1)], M, .0020, 3, 22))
    def bits(b):
        for s in (-1, 1):
            for z in (.090, .178): stud(b, side(M, (s*.0195, -.0565, z), (0, -1, 0)), .0032, .0030, 'mechd', 'rustd')
    L.append(turned('arms_housing_bits', UA, M, bits))
    L.append(hard('arms_fork', UA, 'gunq', [beam([(s*.0455, .002, -.010), (s*.0465, .003, .036), (s*.0480, .006, .085), (s*.0460, .010, .130)], [.036, .046, .052, .044], .0115, (s, 0, 0), .32) for s in (-1, 1)], M=M, bev=.0018))
    S = loft(M, [(.080, .049, .050), (.13, .0545, .0560), (.20, .0560, .0580), (.30, .0540, .0550)])
    for i, (a, h) in enumerate((((44, 100), (.300, .100)), ((-100, -44), (.300, .100)), ((108, 176), (.300, .078)), ((-176, -108), (.300, .078)), ((-40, 40), (.300, .214)))): L.append(shell(f'arms_upper{i}', S, a, h, UA, 'gunq' if i < 2 else 'gunp', corner=.008, res=.004, keel=.003, bot=lambda e: -.010*(1-abs(e)))[0])
    return L
def elbow():
    """drum on the hinge and the cap behind it: they belong to the forearm"""
    M = MF@T((0, 0, LF)); L = []
    def d(b): hd._lathe(b, [(0, -.0385), (.0360, -.0385), (.0385, -.0360), (.0385, -.0145), (.0345, -.0120), (.0345, .0120), (.0385, .0145), (.0385, .0360), (.0360, .0385), (0, .0385)], side(M, (0, 0, 0), (1, 0, 0)), 'mechd', 48); hd._lathe(b, [(0, -.062), (.033, -.062), (.033, -.020), (0, -.018)], M, 'gun2', 32); [hd._block(b, side(M, (0, -.0350*cos(a), .0350*sin(a)), (0, -cos(a), sin(a)), (1, 0, 0)), (.021, .007, .0040), 'gun2', .0010) for a in np.radians(range(-60, 250, 26))]
    L.append(turned('arms_elbow', FA, M, d)); L.append(hard('arms_olecranon', FA, 'gunp', [solid([[(-.020, .048, z0), (.020, .048, z0), (.017, y1, z0), (-.017, y1, z0)] if 0 else [(-w, y0, z), (w, y0, z), (w, y1-.010, z), (w*.55, y1, z), (-w*.55, y1, z), (-w, y1-.010, z)] for z, w, y0, y1 in ((-.070, .020, .038, .058), (-.040, .030, .036, .064), (.002, .031, .0400, .062), (.024, .022, .0410, .054))])], [box((0, .064, -.015), (.024, .010, .0030)), box((0, .064, -.023), (.024, .010, .0030))], M, .0024, 3)); return L
# ------------------------------------------------------------------ forearm
def forearm():
    L = []; M = MF; S = loft(M, [(.030, .0385, .0385), (.065, .0420, .0415), (.110, .0515, .0490), (.170, .0670, .0630), (.225, .0740, .0690), (.265, .0690, .0650), (.300, .0590, .0570)])
    L.append(hd.shell('arms_works', S.lift(-.0145), FA, 'soot', (0, 360), (.030, .278), lambda a, t: .0013*np.sin(t*760), .0035))
    bump = lambda u0, v0, su, sv, h: (lambda u, v, P: h*np.exp(-((u-u0)/su)**2-((v-v0)/sv)**2))
    rib_ = lambda pts, w=.012, h=.0035, k='groove': hd.flute(pts, w, h, k)
    # outside: one long muscle, a second one below it
    o, F1 = shell('arms_fore_out', S, (33, 112), (.274, .090), FA, 'gunp_t', .0075, .016, keel=.007, relief=[bump(.45, .35, .5, .35, .006), rib_([(.70, .04), (.62, .35), (.66, .70), (.78, .97)])], left=lambda e: 14*(e+1)/2+9*(1-e*e), right=lambda e: -8*(e+1)/2-4*(1-e*e), bot=lambda e: .026*e, top=lambda e: -.016*e+.004*(1-e*e), cuts=[.66]); L.append(o)
    o, _ = shell('arms_fore_out2', S, (46, 118), (.104, .040), FA, 'gunq_t', .0060, .008, keel=.003, bot=lambda e: .004*e, top=lambda e: .026*e-.002); L.append(o)
    o, F3 = shell('arms_fore_over', S, (50, 98), (.262, .176), FA, 'gunp_t', .0050, .006, keel=.004, lift=.0135, left=lambda e: 7*(e+1)/2, right=lambda e: -12*(e+1)/2, bot=lambda e: .010*e, top=lambda e: -.010*e); L.append(o)
    b = hd.Buf(); [stud(b, F.frame(u, v), .0032, .0026, 'mechd', 'rustd') for F, P in ((F3, ((.16, .10), (.84, .10), (.5, .90))), (F1, ((.16, .92),))) for u, v in P]; L.append(b.make('arms_fore_studs', FA, 35))
    # inside: crescent shell that wraps round the works
    o, F2 = shell('arms_fore_in', S, (-118, -38), (.270, .078), FA, 'gunp_t', .0075, .016, keel=.006, relief=[bump(.5, .32, .5, .30, .005), rib_([(.30, .05), (.40, .40), (.34, .75), (.22, .97)])], left=lambda e: 6*(e+1)/2, right=lambda e: -16*(e+1)/2-9*(1-e*e), bot=lambda e: -.030*e, top=lambda e: .014*e+.002*(1-e*e), cuts=[.70]); L.append(o)
    o, _ = shell('arms_fore_in2', S, (-118, -58), (.092, .040), FA, 'gunq_t', .0060, .008, keel=.003, top=lambda e: -.022*e); L.append(o)
    b = hd.Buf(); [stud(b, F2.frame(u, v), .0032, .0026, 'mechd', 'rustd') for u, v in ((.12, .10), (.88, .12), (.85, .90))]; hd._block(b, F2.frame(.62, .82, 6), (.0060, .020, .0024), 'rustd', .0008); L.append(b.make('arms_fore_studs2', FA, 35))
    # back: two slim shells beside a spine
    for s in (1, -1): a = (124, 170) if s > 0 else (-170, -124); o, _ = shell(f'arms_fore_back{s}', S, a, (.246, .045), FA, 'gunp_t', .0070, .012, keel=.005, left=lambda e, s=s: (7*(e+1)/2 if s > 0 else 0), right=lambda e, s=s: (0 if s > 0 else -7*(e+1)/2), top=lambda e: -.010*(1-abs(e))); L.append(o)
    # front: long slats that run into the cuff, the gap between them holds the red line
    for i, (a, h, m, kw) in enumerate((((3, 27), (.204, .036), 'gunp_t', dict(left=lambda e: 1.5*(1-e*e), right=lambda e: 9*(1-e*e))), ((-29, -7), (.204, .036), 'gunp_t', dict(left=lambda e: -5*(1-e*e), right=lambda e: -1.*(1-e*e))))): o, _ = shell(f'arms_slat{i}', S, a, h, FA, m, .0065, .006, keel=.0035, **kw); L.append(o)
    P = [tuple(S.lift(-.0055)(np.array(-2.+a), np.array(h))) for a, h in ((0, .165), (0, .14), (0, .11), (0, .085))]; L.append(hd.tube('arms_redline', P, .0022, FA, 'ember', 10))
    for i, (a, h, r, m) in enumerate((([-33, -44, -43, -40], [.240, .16, .09, .040], .0046, 'silk'), ([-37, -50, -49, -47], [.240, .16, .09, .040], .0040, 'soot'), ([31, 40, 42, 40], [.240, .16, .09, .040], .0046, 'soot'), ([34, 47, 46, 45], [.240, .16, .09, .040], .0036, 'soot'), ([117, 119, 120, 120], [.24, .16, .09, .04], .0042, 'soot'), ([-121, -121, -121, -121], [.24, .16, .09, .04], .0042, 'soot'))): L.append(hd.tube(f'arms_cable{i}', [tuple(S.lift(-.0075)(np.array(float(x)), np.array(z))) for x, z in zip(a, h)], r, FA, m, 12))
    a, e = W(M, (0, .058, .228)), W(M, (0, .043, .050)); L.append(hd.piston('arms_backpiston', tuple(a), tuple(e), FA, .0085, 'gun2', stroke=.6))
    # bracket with the round light at the crook of the elbow
    Y = [(-.012, .0), (.012, .0), (.0185, .016), (.0225, .038), (.0400, .064), (.0385, .076), (.0190, .070), (.0100, .080), (-.0100, .080), (-.0190, .070), (-.0385, .076), (-.0400, .064), (-.0225, .038), (-.0185, .016)]
    A = M@hd.frame((0, -.0675, .188), (0, -1, .12), (1, 0, 0)); B = prism(Y, -.009, .0065, None, .0030)
    for v in B.verts: v.co.z -= 9.*v.co.x**2+(1.6*(v.co.y-.05)**2)
    L.append(hard('arms_bracket', FA, 'gunp_t', B, [cyl((0, .043, 0), (0, 0, 1), .0150, .05), box((0, .0125, .008), (.010, .0026, .006)), box((0, .0185, .008), (.012, .0026, .006))], A, .0020, 3))
    def light(b):
        D = A@T((0, .043, -.0065)); disc(b, D, .0168, .0160, 'gun2', 'mechd', 'gun2'); [hd._block(b, D@T((x, 0, .0155)), (.0024, .0095, .0024), 'core_hot', .0005) for x in (-.0024, .0024)]
        for x in (-1, 1): stud(b, A@T((x*.0320, .0655, -.0035)), .0036, .0036, 'mechd', 'rustd')
    L.append(turned('arms_disc', FA, A, light)); return L
def cuff():
    """wrist ring: heavy octagon with raised clamps, ball inside"""
    L = []; M = MF; n = 8; oc = lambda r, z: [(r*cos(a), r*sin(a), z) for a in np.linspace(0, 2*pi, n, endpoint=False)+pi/n]; c = 1/cos(pi/n)
    B = solid([oc(.0440*c, .028), oc(.0490*c, .034), oc(.0500*c, .056), oc(.0455*c, .064)]); L.append(hard('arms_cuff', FA, 'gunp', B, [cyl((0, 0, .046), (0, 0, 1), .0375, .08, 40)]+[box((0, 0, .0462), (.2, .2, .0022))][:0]+[box((.0500*cos(a), .0500*sin(a), .0455), (.0060, .0060, .014)) for a in np.linspace(0, 2*pi, n, endpoint=False)+pi/n], M, .0022, 3))
    cl = []; ins = []
    for k in (0, 2, 4, 6):
        a = k*pi/4-pi/2; F = hd.frame((.0505*cos(a), .0505*sin(a), .0455), (cos(a), sin(a), 0), (0, 0, 1)); cl.append(prism([(-.0135, -.0130), (.0135, -.0130), (.0135, .0130), (-.0135, .0130)], -.004, .0050, F, .0022))
    L.append(hard('arms_cuff_clamps', FA, 'gunq', cl, [], M, .0014, 2, edge='gunp_edge'))
    def d(b):
        for k in (0, 2, 4, 6):
            a = k*pi/4-pi/2
            for q in (-1, 1): stud(b, side(M, (.0552*cos(a)-q*.0075*sin(a), .0552*sin(a)+q*.0075*cos(a), .0455), (cos(a), sin(a), 0)), .0030, .0024, 'mechd', 'rustd')
        hd._lathe(b, [(.0275*cos(a), .0275*sin(a)) for a in np.linspace(-pi/2, pi/2, 21)], M, 'mechd', 40); hd._lathe(b, [(.0300, .010), (.0335, .013), (.0335, .018), (.0300, .021), (.0335, .024), (.0375, .030), (.0375, .060)], M, 'soot', 40)
    L.append(turned('arms_wrist', FA, M, d)); return L
# ------------------------------------------------------------------ fist
def remat(o, m):
    for i, s in enumerate(o.data.materials): o.data.materials[i] = hd.mat(m.get(s.get('hd'), s.get('hd')))
    return o
def seg(name, S, a, t0, t1, bone, mat='gunp_t', l=.0006, th=.0026, corner=.0030, keel=.0010, relief=(), res=.0013, **k):
    F = hd.patch(S.lift(l), hd.box(*(a if isinstance(a, tuple) else (-a, a)), t0, t1, **k), keel, .8, relief); return hd.plate(name, F, bone, mat, th=th, rim='plain', rim_mat=mat+'_edge', corner=corner, res=res, inner='gun2_t'), F
def barrel(b, B, t, r, w, mat='mechd'):
    """hinge pin across a finger"""
    C, T_, S, D = [x[0] for x in B.at(np.array([t]))]; M = hd.frame(C+G+D*(B.sec(np.array([t]))[0][1]-r*.72), S, T_); hd._cyl(b, M@T((0, 0, -w)), r, 2*w, mat, 24); hd._cyl(b, M@T((0, 0, -w-.0010)), r*.55, 2*w+.0020, 'rustd', 12)
def pad(name, field, q, l, mat, ax=1, sg=1, **kw):
    """hard plate pressed onto the hand along axis ax (from the side -sg); q = four corners in the other two coordinates round the grip centre: top left, top right, bottom left, bottom right"""
    u, v = np.meshgrid(np.linspace(0, 1, 11), np.linspace(0, 1, 11)); q = V(q); X = ((1-v)*(1-u))[..., None]*q[0]+((1-v)*u)[..., None]*q[1]+(v*(1-u))[..., None]*q[2]+(v*u)[..., None]*q[3]; P = np.empty(u.shape+(3,)); P[..., 1-ax] = X[..., 0]; P[..., 2] = X[..., 1]; P[..., ax] = -.085*sg
    for _ in range(90): P[..., ax] += sg*np.clip(field(P)*.7, -.004, .004)
    Y = P[..., ax]*sg; Y = np.minimum(Y, np.median(Y)+.010); Z = Y; k = np.array([1, 4, 6, 4, 1])/16
    for _ in range(3):
        for a in (0, 1): Z = np.apply_along_axis(lambda w: np.convolve(np.pad(w, 2, 'reflect', reflect_type='odd'), k, 'valid'), a, Z)
    P[..., ax] = sg*(np.minimum(Z, Y+.0020)-l-.0030); inn = V((0, 0, .06)); inn[ax] = .04*sg; F = hd.patch(hd.net(P+G, G+inn), hd.box(0, 1, 0, 1, **kw), .0012, .8); return hd.plate(name, F, HA, mat, th=.0042, rim='plain', rim_mat=mat+'_edge', corner=.0024, res=.0014, inner='gun2_t')
def fist():
    Fs = [GL.finger(i) for i in range(4)]; Tm = GL.thumb(); B = GL.hand(); g, field = GL.core(Fs, Tm, B); L = []; g.name = 'arms_glove'; L.append(remat(g, dict(suit='soot', rubber='soot')))
    # palm: two rows of plates, heel of the hand, outer edge
    for n, (y0, y1) in enumerate(((-.0140, .0030), (.0055, .0215), (.0240, .0400))):
        L.append(pad(f'arms_palm{n}', field, [(y0, .0600), (y1, .0600), (y0, .0390), (y1, .0390)], .0014, 'gunp_t', 0))
    L.append(pad('arms_palm3', field, [(.0010, .0840), (.0135, .0850), (-.0050, .0630), (.0130, .0630)], .0014, 'gunq_t', 0)); L.append(pad('arms_palm4', field, [(.0165, .0880), (.0310, .0860), (.0155, .0630), (.0380, .0630)], .0014, 'gunq_t', 0))
    L.append(pad('arms_edge0', field, [(-.0060, .0850), (.0200, .0850), (-.0060, .0620), (.0230, .0620)], .0014, 'gunq_t', 1, -1)); L.append(pad('arms_edge1', field, [(-.0060, .0590), (.0230, .0590), (-.0040, .0390), (.0230, .0390)], .0014, 'gunp_t', 1, -1))
    b = hd.Buf()
    for i, f in enumerate(Fs):
        f.R[:, 3] = np.minimum(f.R[:, 3]+1.0, 3.7); p, d = f.marks[1:]; e = f.len; w = f.w
        for j, (t0, t1, a, m, kw) in enumerate(((.0075, p-.0065, 88, 'gunp_t', dict(relief=[hd.flute([(.5, .18), (.5, .85)], .0070, .0007, 'groove')])), (p+.0062, d-.0060, 88, 'gunp_t', {}), (d+.0056, e+.0055, 86, 'gunp_t', dict(corner=.0050)))): L.append(seg(f'arms_f{i}{j}', f.S, a, t0, t1, FI, m, **{'keel': .0012, **kw})[0])
        barrel(b, f, p, .0066*f.k, w*.93); barrel(b, f, d, .0058*f.k, w*.86)
    L.append(b.make('arms_fingerpins', FI, 35)); b = hd.Buf(); Tm.R[:, 3] = np.minimum(Tm.R[:, 3]+.8, 3.4); p = Tm.marks[1]; e = Tm.len
    L.append(seg('arms_t0', Tm.S, 92, .0065, p-.0060, TH)[0]); L.append(seg('arms_t1', Tm.S, 88, p+.0056, e+.0040, TH, corner=.005)[0]); barrel(b, Tm, p, .0066, .0098); barrel(b, Tm, .0015, .0076, .0108); L.append(b.make('arms_thumbpins', TH, 35))
    L.append(seg('arms_t2', Tm.S, 100, -.0400, -.0060, HA, 'gunp_t', .0014, .0036, .0024, .0026, [hd.flute([(x, .08), (x, .92)], .0060, .0010, 'groove') for x in (.27, .73)])[0])
    # back of the hand: framed plate, wrist lip, four knuckle blocks
    S = B.S; k = B.marks[1]; ys = [f.P[1][1] for f in Fs]; an = lambda y, t: B.ang(y, t)
    o, F = seg('arms_back', S, (-86, 86), .030, k-.0150, HA, 'gunp_t', .0035, .0042, .0035, .0030, [hd.flute([(x*.5+.25+(.02 if x < .5 else -.02), .12), (x, .97)], .0085, .0016, 'groove') for x in (.27, .50, .73)], res=.0016, top=lambda e: .010*e*e, bot=lambda e: .003*e*e); L.append(o)
    o, P = seg('arms_backpanel', S, (-40, 40), .034, .062, HA, 'gunp_t', .0085, .0042, .0022, .0004, res=.0016, bot=lambda e: .007*(1-abs(e))); L.append(o)
    b = hd.Buf(); [stud(b, P.frame(u, .25), .0024, .0022, 'mechd', 'rustd') for u in (.12, .88)]; [stud(b, F.frame(u, .45), .0026, .0022, 'mechd', 'rustd') for u in (.07, .93)]; hd._block(b, P.frame(.5, .30), (.013, .0040, .0024), 'rustd', .0007); L.append(b.make('arms_back_bits', HA, 35))
    # thumb side: hard plates pressed onto the web of the hand
    for i, (q, l, kw) in enumerate((([(.0040, .0850), (.0215, .0820), (-.0010, .0560), (.0225, .0540)], .0016, dict(bot=lambda e: .06*(1-abs(e)))), ([(-.0015, .0510), (.0255, .0490), (-.0020, .0290), (.0235, .0270)], .0016, dict(top=lambda e: .10*(1-abs(e)))), ([(-.0270, .0580), (-.0060, .0560), (-.0230, .0370), (-.0060, .0330)], .0016, {}))): L.append(pad(f'arms_web{i}', field, q, l, 'gunp_t' if i < 2 else 'gun2', **kw))
    o, _ = seg('arms_wristlip', S, 168, .0125, .0245, HA, 'gun2_t', .0012, .0040, .004, .0010, res=.002); L.append(o)
    for i, f in enumerate(Fs): L.append(seg(f'arms_knuckle{i}', f.S, 78, -.0145, .0050, HA, 'gunp_t', .0024, .0050, .0022, .0036, [hd.flute([(x, .05), (x, .95)], .0050, .0012, 'groove') for x in (.24, .76)], .0013, bot=lambda e: -.0022*e*e, top=lambda e: .003*e*e)[0])
    return L
KH = 1.22
def thick_hand(c):
    """bigger fist that still closes on the bar: round the bar everything moves out from the surface of the bar, near the wrist from the axis of the arm"""
    p = c-G; w0 = V(WRI)-G; L = np.linalg.norm(w0); d = w0/L; r = np.hypot(p[:, 0], p[:, 2]); k = (.0167+(r-.0167)*KH)/np.maximum(r, 1e-6); k = np.where(r > .0167, k, 1.); A = np.stack([p[:, 0]*k, p[:, 1]*KH, p[:, 2]*k], -1); f = GL.FZ; h = (p-w0)@f; ax = w0+h[:, None]*f; B = ax+(p-ax)*KH; t = step(.1, .72, (L-p@d)/L)[:, None]; return B*(1-t)+A*t+G
def girth(L):
    of = lambda *b: [o for o in L if o['bone'] in b and o.name != 'arms_glove']; hand = of(HA, FI, TH)+[o for o in L if o.name == 'arms_glove']
    fatten(of(UA), MU, [(.05, 1.24), (.11, 1.17), (.22, 1.15), (.29, 1.)], [(0, .040, 1.24, .13)]); fatten(of(FA), MF, [(.010, 1.22), (.028, 1.33), (.066, 1.33), (.085, 1.28), (.22, 1.27), (.27, 1.24)], [(LF, .040, 1.24, .13), (.046, .018, 1.25, .036)])
    for o in hand: o.data.vertices.foreach_set('co', thick_hand(co(o)).astype(np.float32).ravel()); o.data.update()
    return L
def build(): hd.part('arms'); return hd.mirror(girth(upper()+elbow()+forearm()+cuff()+fist()))
def dummy(): b = hd.Buf(); hd._cyl(b, hd.frame(G+V((0, .075, 0)), (0, -1, 0)), .0165, .165, 'leather', 48); return b.make('dummy', HA)
c = tuple((V(ELB)+V(WRI))/2+V((0, 0, .01))); h = tuple(G+V((0, .01, .04)))
VW = dict(front=(c, 1.95, 0, 4), q=(c, 1.95, 40, 8), out=(c, 1.95, 90, 4), back=(c, 1.95, 180, 6), inn=(c, 1.95, -90, 4), qi=(c, 1.95, -35, 4), hq=(h, .85, 45, 14), ho=(h, .85, 90, 4), hf=(h, .85, 0, 4), hi=(h, .85, -50, 10), ht=(h, .85, 30, 60), hz=(tuple(G+V((-.03, -.05, .06))), .4, -20, 8), hp=(h, .85, -90, 4), b1=(ELB, 1.7, 60, 4), b2=(ELB, 1.7, -60, 4), b3=(ELB, 1.7, 0, 50), w1=(WRI, 1.1, 0, 10), w2=(WRI, 1.1, 180, 10), w3=(WRI, 1.1, 90, 10), all=((0, 0, 1.4), 5, 0, 4))
def check(O):
    for o in O:
        q = co(o); r = np.hypot(np.abs(q[:, 0])-G[0], q[:, 2]-G[2]).min()
        if r < .0164: print('GRIP', o.name, round(float(r), 4))
if __name__ == '__main__' and 'preview' in sys.argv:
    sys.path.insert(0, hd.HERE); import ashi; al = (HA, FI, TH); ex = _nrm(np.cross((0, 1, 0), V(WRI)-V(ELB)))
    B = build if 'nobar' in sys.argv else (lambda: (lambda O: (check(O), O+[dummy()])[1])(build()))
    ashi.show(B, 'arms', VW, ('front', 'q', 'out', 'back'), [(al, WRI, (0, 1, 0), 60)] if 'wrist' in sys.argv else [((FA,)+al, ELB, tuple(E_), -90)])
