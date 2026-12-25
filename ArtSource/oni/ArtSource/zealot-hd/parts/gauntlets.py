"""Gauntlets, both sides: a complete armoured hand in a firm grip (own glove core, lamed fingers and thumb, back plate, knuckle row, wrist lames, cuff).
bl.sh parts/gauntlets.py preview [full]      The undersuit's own hand must go: call hide_hand(undersuit_objects) before rendering or export."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hd, numpy as np, bpy, bmesh
from math import *
from mathutils import Vector, Matrix
from hd import V, ELB, WRI, HANDT, step, _nrm, _cone, _prim, _smin
G = V(HANDT); FZ = _nrm(V(WRI)-V(ELB)); W0 = V(WRI)-G
H, FI, TH, FA = 'Hand_L', 'Fingers_L', 'Thumb_L', 'Forearm_L'
RES = .0013
class _Thin:
    """hd's metals find worn edges by looking 4.5 mm into the solid; a 1.7 mm lame is then "edge" everywhere and turns white. Same recipes, shorter look"""
    def __init__(s, N, d): s.N, s.d = N, d
    def __getattr__(s, k): return getattr(s.N, k)
    def ao(s, dist, inside=False, samples=8): return s.N.ao(min(dist, s.d) if inside else dist, inside, samples)
for _k, _d in (('steel', .0012), ('steel2', .0012), ('bronze', .0007)): hd.RECIPE[_k+'_thin'] = lambda N, co, k=_k, d=_d: hd.RECIPE[k](_Thin(N, d), co)

# ------------------------------------------------------------------ bent tubes: finger, thumb and hand share one kind of surface
class Bend:
    """tube along a polyline with rounded corners. S(a,t): a = 0 on the back, +-90 on the sides, t = metres from corner `zero`.
    rows (t, half width, height on the back, power)"""
    def __init__(s, pts, fil, rows, zero=1, side=None, back=None):
        P = [V(p) for p in pts]; C = [P[0]]; marks = []
        for i in range(1, len(P)-1):
            d = fil[i-1]; a, b = P[i]-_nrm(P[i]-P[i-1])*d, P[i]+_nrm(P[i+1]-P[i])*d; q = np.linspace(0, 1, 40)[:, None]; C += list((1-q)**2*a+2*q*(1-q)*P[i]+q*q*b); marks.append(len(C)-20)
        C.append(P[-1]); C = np.array(C); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); s.len = L[-1]-L[marks[zero-1]]; s.marks = [L[m]-L[marks[zero-1]] for m in marks]; L -= L[marks[zero-1]]
        t = np.arange(L[0], L[-1], .0005); C = np.stack([np.interp(t, L, C[:, k]) for k in range(3)], -1); k = np.exp(-.5*(np.arange(-8, 9)/3.)**2); k /= k.sum(); C = np.stack([np.convolve(np.pad(C[:, i], 8, 'reflect', reflect_type='odd'), k, 'valid') for i in range(3)], -1)
        T = _nrm(np.gradient(C, axis=0))
        if side is not None: B = _nrm(V(side)-T*(T@V(side))[:, None]); D = np.cross(T, B)
        else: D = _nrm(V(back)-T*(T@V(back))[:, None]); B = np.cross(D, T)
        s.t, s.C, s.T, s.B, s.D = t, C, T, B, D; s.R = np.array(rows, float)
        S = hd.Surf(s.f, .5, .0008); S.sgn = 1.; z = np.array([0.]); S.sgn = 1. if (S.n(z, z+.004)[0]@s.at(z+.004)[3][0]) > 0 else -1.; s.S = S
    def at(s, t):
        o = []
        for X in (s.C, s.T, s.B, s.D):
            Y = np.stack([np.interp(t, s.t, X[:, k]) for k in range(3)], -1)
            if X is s.C: Y = Y+s.T[0]*np.minimum(t-s.t[0], 0)[..., None]+s.T[-1]*np.maximum(t-s.t[-1], 0)[..., None]
            o.append(Y)
        return o
    def sec(s, t):
        R = s.R; i = np.clip(np.searchsorted(R[:, 0], t)-1, 0, len(R)-2); q = np.clip((t-R[i, 0])/(R[i+1, 0]-R[i, 0]), 0, 1); m = np.gradient(R[:, 1:], R[:, 0], axis=0); h = (R[i+1, 0]-R[i, 0])[..., None]; q = q[..., None]
        return (1+2*q)*(1-q)**2*R[i, 1:]+q*(1-q)**2*h*m[i]+q*q*(3-2*q)*R[i+1, 1:]+q*q*(q-1)*h*m[i+1]
    def f(s, a, t):
        C, T, B, D = s.at(t); r = s.sec(t); p = 2/r[..., 2]; a = np.radians(a); se = lambda v: np.sign(v)*(np.abs(v)+1e-9)**p
        return C+G+B*(r[..., 0]*se(np.sin(a)))[..., None]+D*(r[..., 1]*se(np.cos(a)))[..., None]
    def ang(s, y, t):
        """angle of the point that lies y beside the middle"""
        r = s.sec(np.array([float(t)]))[0]; k = min(1, abs(y)/r[0]); return copysign(degrees(asin(k**(r[2]/2))), y)

# index, middle, ring, little: y at the knuckle, y at the tip, half width, size, knuckle shift (x, z)
FING = [(-.0370, -.0335, .0106, 1.00, (-.0010, .0010)), (-.0125, -.0115, .0108, 1.04, (.0012, -.0005)), (.0118, .0105, .0104, 1.00, (-.0004, .0010)), (.0348, .0315, .0097, .93, (-.0040, .0050))]
KN = (.0365, .0095)
def finger(i):
    y0, y1, w, k, (dx, dz) = FING[i]; m = np.array([(KN[0]+dx, KN[1]+dz), (.0100, -.0345*(.5+.5*k)), (-.0215, -.0205), (-.0270, .0050*k)]); y = [y0, y0*.75+y1*.25, y0*.35+y1*.65, y1]; P = [(m[0][0]-.018, y0*.93, m[0][1]+.036)]+[(q[0], yy, q[1]) for q, yy in zip(m, y)]; h = .0122*k
    B = Bend(P, (.010, .0105, .0085), [(-.02, w, h, 2.7), (.0, w, h, 2.7), (.028, w*.97, h*.95, 2.8), (.050, w*.96, h*.98, 2.7), (.070, w*.91, h*.90, 2.6), (.092, w*.86, h*.84, 2.4), (.110, w*.50, h*.50, 2.2)], 1, side=(0, 1, 0)); B.w, B.k, B.P = w, k, P; return B
def thumb():
    P = [(-.006, -.004, .086), (-.0275, -.0345, .047), (-.0520, -.0335, .0125), (-.0535, -.0110, -.0065)]
    B = Bend(P, (.012, .0095), [(-.05, .0150, .0150, 2.2), (-.02, .0142, .0142, 2.3), (0, .0128, .0130, 2.5), (.018, .0112, .0116, 2.6), (.036, .0112, .0118, 2.6), (.052, .0106, .0106, 2.5), (.064, .0092, .0085, 2.3), (.074, .0050, .0045, 2.2)], 1, back=(-1, -.45, .15)); B.P = P; return B
def hand():
    K = V((KN[0], -.001, KN[1])); d = V((-.0265, 0, -.044)); return Bend([W0-FZ*.06, W0, K, K+d], (.030, .013), [(-.050, .0525, .0525, 2), (-.034, .0475, .0475, 2), (-.014, .0395, .0390, 2.05), (.008, .0375, .0335, 2.2), (.036, .0425, .0275, 2.5), (.070, .0480, .0215, 2.8), (.1, .0500, .0165, 3.0), (.125, .0490, .0140, 3.0)], 1, side=(0, 1, 0))

# ------------------------------------------------------------------ glove core: one signed distance field, carved round the grip
def core(F, T, hb):
    pal = []; add = lambda a, b, ra, rb: pal.append(_cone(a, b, ra, rb))
    add(W0-FZ*.034, W0, .0315, .0290); add(W0, W0*.62+V((.014, 0, .012)), .0280, .0215)
    for i, B in enumerate(F): add(W0*.72+V((.006, B.P[1][1]*.45, 0)), B.P[1], .0125, .0098)
    for y in (-.034, -.012, .012, .034): add((.012, y, .046), (.010, y, .0300), .0145, .0128)
    add((-.004, -.012, .070), (-.024, -.030, .043), .0185, .0150); add((-.002, .022, .066), (-.003, .036, .034), .0180, .0150)
    add((-.018, -.026, .046), (-.0125, -.036, .0335), .0165, .0150); add((-.0125, -.036, .0335), (.012, -.037, .032), .0140, .0140); [add((-.0125, y, .0325), (.006, y, .034), .0140, .0140) for y in (-.012, .012, .033)]
    fin = [[_cone(a, b, r0*B.w/.0106, r1*B.w/.0106) for a, b, r0, r1 in zip(B.P[1:], B.P[2:], (.0096, .0092, .0088), (.0092, .0088, .0080))] for B in F]; thu = [_cone(a, b, r0, r1) for a, b, r0, r1 in zip(T.P, T.P[1:], (.0165, .0118, .0102), (.0118, .0102, .0088))]
    def fold(P, pr, k):
        d = None
        for q in pr: e = _prim(P, q); d = e if d is None else _smin(d, e, k)
        return d
    def parts(P): return fold(P, pal, .012), np.min([fold(P, f, .002) for f in fin], 0), fold(P, thu, .003)
    def field(P):
        a, b, c = parts(P); d = _smin(_smin(a, b, .004), c, .006); g = .0169-np.hypot(P[..., 0], P[..., 2]); d = -_smin(-d, -g, .0015); return d
    import openvdb; vx = .0014; lo, hi = V((-.075, -.066, -.062)), V((.066, .096, .150)); n = np.ceil((hi-lo)/vx).astype(int); X = np.stack(np.meshgrid(*[lo[i]+vx*np.arange(n[i]) for i in range(3)], indexing='ij'), -1)
    g = openvdb.FloatGrid(1.); g.copyFromArray(np.clip(np.concatenate([field(X[i:i+16]) for i in range(0, n[0], 16)]), -.004, .004).astype(np.float32)); v, f = (g.convertToQuads(0.) if hasattr(g, 'convertToQuads') else g.convertToPolygons(0.)[::2]); v = np.asarray(v, float)*vx+lo; f = np.asarray(f, int)
    e = 3e-4; gr = lambda v: _nrm(np.stack([field(v+V(d)*e)-field(v-V(d)*e) for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], -1))
    for _ in range(2): v = v-gr(v)*np.clip(field(v), -.001, .001)[:, None]
    q = v[f]; nn = np.cross(q[:, 2]-q[:, 0], q[:, 3]-q[:, 1]); nv = gr(v)
    if (nn*nv[f[:, 0]]).sum() < 0: f = f[:, ::-1]
    a, b, c = parts(v); wt = (v-W0)@FZ; h = np.zeros(len(v)); h += .0011*(1-np.abs(np.sin(pi*wt/.0068))**2.2)*-1*(1-step(.004, .014, wt))                # bellows at the wrist
    for B in F:                                              # folds of the glove at the inside of each finger joint
        for m in B.marks[1:]:
            C, Tn = [x[0] for x in B.at(np.array([m]))[:2]]; r = np.linalg.norm(v-C, axis=1); h -= .0007*np.exp(-(((v-C)@Tn)/.0011)**2)*(r < .013)
    v = v+nv*h[:, None]; cen = v[f].mean(1); a2, b2, c2 = parts(cen); inner = (b2 < a2) | ((c2 < a2) & ((cen-T.P[1])@_nrm(V(T.P[2])-V(T.P[1])) > -.002)); mi = np.where(inner, 1, 0)
    bu = hd.Buf(); bu.add(v+G, f, (mi, ['suit', 'rubber']), np.stack([v[:, 1]+v[:, 0]*.5, v[:, 2]+v[:, 0]*.5], -1)); o = bu.make('gauntlets_glove', H, sharp=180, weld=0)
    wF, wT = step(-.003, .003, a-b), step(-.003, .003, a-c)*(c < b); wF = wF*(1-wT); wA = (1-step(-.014, .010, wt))*(1-wF)*(1-wT); W = {FI: wF, TH: wT, FA: wA, H: 1-wF-wT-wA}
    for k, w in W.items():
        gp = o.vertex_groups.new(name=k); w = np.round(w, 2)
        for x in np.unique(w[w > .01]): gp.add(np.nonzero(w == x)[0].tolist(), float(x), 'REPLACE')
    o['bones'] = 'weights'; return o, field

def palm(field):
    """quilted leather palm patch, stitched, laid on the glove"""
    y, z = np.meshgrid(np.linspace(-.016, .040, 15), np.linspace(.088, .0365, 15)); P = np.stack([np.full_like(y, -.07), y, z], -1)
    for _ in range(60): P[..., 0] += np.clip(field(P)*.7, -.004, .004)
    X = P[..., 0]; k = np.array([1, 4, 6, 4, 1])/16
    for ax in (0, 1): X = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 2, 'reflect', reflect_type='odd'), k, 'valid'), ax, X)
    P[..., 0] = np.minimum(X, P[..., 0]+.0004)-.0016; F = hd.patch(hd.net(P+G, G+V((.02, .01, .06))), hd.box(0, 1, 0, 1, left=lambda e: .10*e*e, right=lambda e: -.16*(1+e)/2), relief=[hd.flute([(x, .10), (x-.04, .90)], .006, .0011, 'groove') for x in (.30, .50, .70)])
    L = [hd.plate('gauntlets_palm', F, H, 'leather', th=.0016, rim='roll', rim_r=.0011, corner=.010, res=.0014, inner='leather')]; b = hd.Buf(); c = hd.curve([(.09, .12), (.09, .88), (.09, .88), (.90, .88), (.90, .88), (.90, .12), (.90, .12), (.09, .12)])(np.linspace(0, 1, 61))
    for i in range(0, 60, 1):
        q = c[i]*(1-np.linspace(.15, .75, 5))[:, None]+c[i+1]*np.linspace(.15, .75, 5)[:, None]; A = F(q[:, 0], q[:, 1])+F.n(q[:, 0], q[:, 1])*.0002; hd._sweep(b, A, hd._circle(.00042, 6), 'bronze')
    L.append(b.make('gauntlets_palm_st', H, 60))
    # carbon web guard between thumb and first finger, seen from the front
    x, z = np.meshgrid(np.linspace(-.020, .020, 13), np.linspace(.086, .036, 15)); x = x*np.interp(z, (.036, .086), (.85, .55))+np.interp(z, (.036, .086), (-.001, .006)); P = np.stack([x, np.full_like(x, -.075), z], -1)
    for _ in range(60): P[..., 1] += np.clip(field(P)*.7, -.004, .004)
    X = P[..., 1]
    for ax in (0, 1): X = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 2, 'reflect', reflect_type='odd'), k, 'valid'), ax, X)
    P[..., 1] = np.minimum(X, P[..., 1]+.0004)-.0019; F = hd.patch(hd.net(P+G, G+V((.0, .02, .06))), hd.box(.05, .95, 0, 1, bot=lambda e: -.06*e*e), relief=[hd.flute([(.5, .12), (.5, .9)], .010, .0010, 'round')])
    L += [hd.plate('gauntlets_web', F, H, 'carbon', th=.0018, rim='step', rim_r=.0007, rim_mat='steel2_thin', corner=.007, res=.0014, cuts=dict(v=[.36, .68]), inner='dark'), hd.bolts('gauntlets_web_b', F, [(.16, .10), (.84, .10), (.5, .93)], H, .0013)]; return L
# ------------------------------------------------------------------ plates
def lame(name, S, a, t0, t1, bone, l0=0., l1=.0030, bot=None, top=None, keel=0., keel_w=.6, relief=(), mat='steel', rim_mat='steel2', edges='b', th=.0017, r=.0011, corner=.004, riv=None, rr=.0013, **k):
    """one lame of a lobster tail: its upper end slides under the neighbour, its lower edge stands proud"""
    mat += '_thin'; rim_mat += '_thin'; a = a if isinstance(a, tuple) else (-a, a); L = S.mod(lambda A, t: l0+(l1-l0)*step(0, 1, (t-t0)/(t1-t0))); F = hd.patch(L, hd.box(*a, t0, t1, top=top, bot=bot), keel, keel_w, relief); o = [hd.plate(name, F, bone, mat, th=th, rim='roll', rim_r=r, rim_mat=rim_mat, edges=edges, corner=corner, res=RES, inner='steel2_thin', **k)]
    if riv: o.append(hd.rivets(name+'_rv', F, riv, bone, rr, 'steel2', 'bronze'))
    return o, F
def digit(name, B, cuts, bone, wide, end, first=None):
    """lames along one finger. cuts: list of (t0, t1, kind)"""
    L = []; S = B.S
    for j, (t0, t1, kind) in enumerate(cuts):
        n = f'{name}_{j}'; pt = lambda e: .0024*(1-abs(e))**1.3
        if kind == 'cop': o, F = lame(n, S, wide+6, t0, t1, bone, .0004, .0032, bot=lambda e: .0030*(1-abs(e))-.0040*e*e, top=lambda e: .0045*e*e, keel=.0021, keel_w=.75, rim_mat='bronze', riv=[(.10, .55), (.90, .55)], relief=[lambda u, v, P: .0013*np.exp(-((v-.5)/.22)**2)*np.exp(-((u-.5)/.20)**2)])
        elif kind == 'tip': o, F = lame(n, S, wide-4, t0, t1, bone, 0, .0012, bot=lambda e: -.0045*e*e, keel=.0010, keel_w=.8, edges='tblr', corner=.0050, relief=[hd.flute([(.5, .30), (.5, .92)], .0075, .0009, 'round')])
        else: o, F = lame(n, S, wide, t0, t1, bone, 0, .0030, bot=pt, keel=.0012, keel_w=.7, riv=[(.09, .62), (.91, .62)] if kind == 'r' else None, relief=[hd.flute([(x, .15), (x*.7+.15, .95)], .0062, .0009, 'groove') for x in (.27, .73)] if kind != 's' else ())
        L += o
    return L
def fingers(F):
    L = []
    for i, B in enumerate(F):
        p, d = B.marks[1:]; e = B.len; L += digit(f'gauntlets_f{i}', B, [(.004, .025, 's'), (.021, p-.0075, 'r'), (p-.0135, p+.0100, 'cop'), (p+.0060, d-.0030, 'p'), (d-.0080, d+.0075, 'cop'), (d+.0035, e+.0055, 'tip')], FI, 92 if i in (0, 3) else 88, e)
    return L
def pivots(F):
    """hinge drums and a link bar on the open sides of the first and the little finger"""
    L = []
    for i, sg in ((0, -1), (3, 1)):
        B = F[i]; p, d = B.marks[1:]; pts = []
        for m, r in ((p, .0046), (d, .0038)):
            C, T, S, D = [x[0] for x in B.at(np.array([m]))]; c = C+G+S*sg*(B.w+.0030)+D*.0005; pts.append((c, S*sg)); L.append(hd.joint(f'gauntlets_piv{i}{m:.3f}', hd.frame(c, S*sg, T), r, .0032, FI))
        a, b = pts[0][0], pts[1][0]; z = pts[0][1]; x = _nrm(b-a); L.append(hd.block(f'gauntlets_link{i}', (.0034, float(np.linalg.norm(b-a)), .0016), hd.frame((a+b)/2+z*.0004, z, np.cross(x, z)), FI, 'mech', .0005))
    return L
def thumbs(B):
    p = B.marks[1]; e = B.len; return digit('gauntlets_t', B, [(-.0400, -.0180, 'r'), (-.0215, -.0040, 'r')], H, 92, e)+digit('gauntlets_u', B, [(-.0100, .0125, 'cop'), (.0085, p-.0045, 'r'), (p-.0100, p+.0095, 'cop'), (p+.0050, e+.0050, 'tip')], TH, 94, e)
def back(B, F):
    S = B.S; k = B.marks[1]; L = []; ys = [f.P[1][1] for f in F]; X = lambda P: P-G; near = lambda y, r=.0125: max(0, max(1-((y-q)/r)**2 for q in ys))
    # back of the hand: four tendon flutes run from the wrist to the knuckles
    a0, a1, t0, t1 = -98, 98, .016, k-.010; uv = lambda y, v: ((B.ang(y, t0+(t1-t0)*v)-a0)/(a1-a0), v)
    ten = [[uv(y*(.40+.60*v**.8), v) for v in np.linspace(.20, .97, 8)] for y in ys]; val = [[uv((ys[i]+ys[i+1])/2*(.42+.58*v), v) for v in np.linspace(.42, .99, 7)] for i in range(3)]
    o, P = lame('gauntlets_back', S, (a0, a1), t0, t1, H, .0040, .0012, top=lambda e: -.010*(1-abs(e))**1.5+.012*e*e, bot=lambda e: .002*e*e, cuts=dict(v=[.155]), relief=[hd.flute(c, .015, .0030) for c in ten]+[hd.flute(c, .0075, .0012, 'groove') for c in val], rim_mat='bronze', edges='tlr', r=.0016, th=.0023, corner=.010, riv=[(.055, .32), (.945, .32), (.045, .72), (.955, .72)], rr=.0021); L += o
    L.append(hd.rib('gauntlets_tendons', P, [c[1:] for c in ten], H, .0008, 'bronze_thin', lift=.0002))
    L.append(hd.bolts('gauntlets_backbolts', P, [(.30, .085), (.70, .085)], H, .0021)); L.append(hd.light('gauntlets_light', P, (.5, .085), H, (.016, .0018)))
    # knuckle row: one plate with four sharp domes and a scalloped lower edge
    a0 = 90; f = lambda e: near(float(S(np.array([a0*e]), np.array([k]))[0][1]-G[1]))
    def dome(u, v, P): y = P[..., 1]-G[1]; v = np.asarray(v); r = np.max([np.maximum(0, 1-np.abs(y-q)/.0118)**1.25 for q in ys], 0); return .0070*r*np.maximum(0, 1-np.abs(v-.60)/.55)**1.3+.0014*r
    o, P = lame('gauntlets_knuckles', S, a0, k-.019, k+.0050, H, .0040, .0046, bot=lambda e: .0052*f(e)-.004*e*e-.002, top=lambda e: -.0040*f(e)+.003, relief=[dome], rim_mat='bronze', edges='tb', r=.0014, th=.0021, corner=.005); L += o
    ku = [(B.ang(y, k)+a0)/(2*a0) for y in ys]; L.append(hd.rivets('gauntlets_studs', P, [(x, .56) for x in ku], H, .0021, 'steel2', 'bronze')); L.append(hd.rib('gauntlets_kribs', P, [[(x, .10), (x, .27), (x, .43)] for x in ku]+[[(x, .70), (x, .80), (x, .92)] for x in ku], H, .0008, 'bronze_thin', lift=.0001))
    # wrist: three lames, the middle one lowest, then the cuff
    for j, (s0, s1, l0, l1, bone) in enumerate(((-.018, .001, .0012, .0022, FA), (-.003, .012, -.0008, -.0002, H), (.008, .026, .0004, .0012, H))):
        o, P = lame(f'gauntlets_wrist{j}', S, 152, s0, s1, bone, l0, l1, bot=lambda e: .0030*(1-abs(e)), top=lambda e: .0015*(1-abs(e)), keel=.0010, keel_w=.4, edges='tb', r=.0012, riv=[(.17, .5), (.83, .5)], rr=.0017); L += o
    fl = [hd.flute([(.5+s*x, .16), (.5+s*x*.86, .86)], .0090, .0016) for x in (.055, .125, .195, .265) for s in (1, -1)]
    o, P = lame('gauntlets_cuff', S, (-172, 172), -.040, -.010, FA, .0030, .0040, bot=lambda e: .009*(1-abs(e))**1.6, keel=.0030, keel_w=.14, relief=fl, rim_mat='bronze', edges='tb', r=.0021, th=.0025, corner=.006, cuts=dict(u=[.155, .845])); L += o; L += [hd.rib('gauntlets_cuffribs', P, [f['pts'] for f in fl], FA, .0007, 'bronze_thin', lift=.0001), hd.bolts('gauntlets_cuffbolts', P, [(x, y) for x in (.185, .815) for y in (.25, .75)], FA, .0019), hd.latch('gauntlets_latch', P, (.075, .5), FA, .017, 90), hd.latch('gauntlets_latch2', P, (.925, .5), FA, .017, -90)]
    return L
def cables(B, T):
    p = lambda a, t, l=0.: tuple(B.S.lift(l)(a, t)); q = lambda a, t, l=0.: tuple(T.S.lift(l)(a, t)); L = []
    L.append(hd.cable('gauntlets_loom', [p(-172, -.020, -.006), p(-168, .000, -.0035), p(-160, .020, -.004), p(-150, .036, -.010)], H, 4, .0014, .0024, (.35, .8), seed=2)); L.append(hd.cable('gauntlets_loom2', [p(172, -.020, -.006), p(170, .000, -.0035), p(160, .022, -.004), p(150, .040, -.009)], H, 4, .0014, .0024, (.35, .8), seed=5)); return L
def build():
    hd.part('gauntlets'); F = [finger(i) for i in range(4)]; T = thumb(); B = hand(); g, field = core(F, T, B); L = hd.mirror([g]+palm(field)+fingers(F)+pivots(F)+thumbs(T)+back(B, F)+cables(B, T))
    for o in L:
        if 'glove' in o.name: o['bones'] = 'weights'
    return L
def hide_hand(objs):
    """removes the bare hand (everything past forearm t .283) from the undersuit's skin and its wrist ring; returns the objects that stay"""
    keep = []
    for o in objs:
        if 'wristring' in o.name: bpy.data.objects.remove(o); continue
        if o.name.startswith('undersuit_skin'):
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if abs(v.co.x) > .33 and (V((abs(v.co.x), v.co.y, v.co.z))-V(ELB))@FZ > .283], context='VERTS'); bm.to_mesh(o.data); bm.free()
        keep.append(o)
    return keep
def dummy():
    """stand-in for the sword hilt, previews only"""
    b = hd.Buf(); R = lambda y: hd.frame(G+V((0, y, 0)), (0, -1, 0)); hd._cyl(b, R(.075), .0165, .165, 'leather', 48); hd._cyl(b, R(.095), .022, .022, 'steel2', 32); hd._block(b, R(-.092), (.20, .026, .018), 'steel2', .004); return b.make('dummy', H)
if __name__ == '__main__' and 'preview' in sys.argv:
    a = sys.argv[sys.argv.index('preview')+1:]; hd.reset(); O = []
    sys.path.insert(0, hd.HERE+'/parts')
    if 'full' in a: import undersuit; O = hide_hand(undersuit.cached())
    M = build(); hd.stats(M); O += M; D = dummy() if 'full' not in a else None; O += hd.mirror([D]) if D else []
    if 'full' in a:                                          # neighbours: draw them and look for collisions
        from mathutils.bvhtree import BVHTree; tree = lambda o: BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]); mine = [(o, tree(o)) for o in M if not o.name.endswith('_m')]
        for n in ('arms', 'swords'):
            try: N = __import__(n).build()
            except Exception as e: print('no', n, e); continue
            O += N
            for o in N:
                if max(c[0] for c in o.bound_box) < .3 or min(c[2] for c in o.bound_box) > 1.16: continue
                t = tree(o); [print('HIT', o.name, m.name, len(h)) for m, tm in mine for h in [t.overlap(tm)] if h]
    for o in M: 
        if o.name.endswith('_L') or o['bone'].endswith('_L'):
            q = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', q); q = q.reshape(-1, 3); lo, hi = q.min(0), q.max(0)
            if (lo < (.355, -.150, .935)).any() or (hi[:2] > (.490, .030)).any(): print('BOX', o.name, lo.round(3), hi.round(3))
            if 'glove' not in o.name: r = np.hypot(q[:, 0]-G[0], q[:, 2]-G[2]).min(); (r < .0168) and print('GRIP', o.name, r)
    c = tuple(G+V((0, .01, .035))); d = .66; VW = dict(front=(c, d, 0, 4), out=(c, d, 90, 4), inn=(c, d, -90, 4), top=(c, d, 20, 62), q1=(c, d, 40, 12), q2=(c, d, -48, 12), low=(c, d, -30, -35), back=(c, d, 160, 10), arm=(tuple(G+V((-.01, -.02, .12))), 1.25, 35, 5), body='three', arm2=(tuple(G+V((-.01, -.02, .12))), 1.25, -45, 5))
    x = [k for k in a if k in VW]; hd.render('gauntlets.png' if not x else 'gauntlets_x.png', O, [VW[k] for k in (x or ('q1', 'out', 'front', 'q2', 'inn', 'top'))], 460 if not x else 1000//max(1, len(x)-1), 620 if not x else 900, 40)
