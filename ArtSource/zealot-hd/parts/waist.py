"""Waist: articulated lames, two crossing belts, tech module and pouch, faulds, tassets on straps, pointed front plate.
bl.sh parts/waist.py preview | close | check"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hd, bpy, numpy as np
from math import *
from mathutils import Matrix
from hd import V, step
P = 'waist_'; KEEL = 48.                                     # angle of the crease that runs down all faulds into the tasset
_k = {}
def hips(off):
    """taut surface round hips and both thighs (convex in plan, never narrower further down); off = fn(z) distance from the body. S(angle, z)"""
    if 'R' not in _k:
        Z = np.linspace(.74, 1.37, 158); A = np.radians(np.arange(0, 360, 2.)); d = np.stack([np.sin(A), -np.cos(A)], -1); r = np.full((len(Z), len(A)), .34)
        for _ in range(45):
            q = np.empty(r.shape+(3,)); q[..., :2] = d[None]*r[..., None]+(0, .008); q[..., 2] = Z[:, None]; r = np.maximum(r-.9*hd.sdf(q, ('torso', 'leg')), 1e-3)
        c = np.cos(A[:, None]-A[None]); h = np.max(r[:, :, None]*c[None], 1); ci = np.where(c > .05, 1/np.maximum(c, .05), 1e3); r = np.min(h[:, :, None]*ci[None], 1)
        for i in range(len(Z)-2, -1, -1):
            if Z[i] < 1.11: r[i] = np.maximum(r[i], r[i+1]-.0002)
        _k['R'] = np.maximum(hd._blur(r, 3, 4), r-.002); _k['Z'] = Z
    R, Z = _k['R'], _k['Z']; M = np.concatenate([R[:, -3:], R, R[:, :4]], 1)
    def f(a, t): rr = hd._bl(M, np.mod(a, 360)/2+3, (t-Z[0])/(Z[1]-Z[0])); w = np.radians(a); return np.stack([rr*np.sin(w), .008-rr*np.cos(w), t], -1)
    return hd.Surf(f, .5, .001, lambda a, t: np.stack([0*t, 0*t+.008, t], -1), (20, 1.)).mod(lambda a, t: off(t)+.0055*np.exp(-((np.abs(np.mod(a+180, 360)-180)-90)/17)**2)*step(1.005, 1.035, t)*(1-step(1.095, 1.13, t)))     # room for the hip actuator
band = lambda u, v, X: .0013*step(.735, .765, v)             # stepped second edge above the rim
OFF = lambda z: np.interp(z, [.76, .80, .90, 1.00, 1.08, 1.14, 1.21, 1.30], [.066, .065, .058, .044, .0305, .0245, .0225, .0215])
def K(d=0.):
    """hips() at the armour distance + d, baked into a table (fast)"""
    if d not in _k: S = hips(lambda z: OFF(z)+d); A, Z = np.meshgrid(np.arange(-3, 364, 1.), np.linspace(.745, 1.365, 208)); _k[d] = S(A, Z)
    M = _k[d]; return hd.Surf(lambda a, t: hd._bl(M, np.mod(a, 360)+3, (t-.745)/(.62/207)), .5, .001, lambda a, t: np.stack([0*t, 0*t+.008, t], -1), (20, 1.))
def out(a0, a1, top, bot):
    """outline from functions: a0(v), a1(v) angles; top(a), bot(a) heights"""
    w = lambda g: g if callable(g) else (lambda x: x*0+g); a0, a1, top, bot = map(w, (a0, a1, top, bot))
    def f(u, v): a = a0(v)+(a1(v)-a0(v))*u; return np.stack([a, top(a)+(bot(a)-top(a))*v], -1)
    return f
cusp = lambda a, c=KEEL, w=44., p=1.6: np.maximum(0, 1-np.abs(np.abs(a)-c)/w)**p     # pointed drop of an edge
tilt = lambda a, b: (lambda u, v, X: a+(b-a)*v)               # shingle: tucked in at the top, standing out at the bottom
def uv_of(O, a, t):
    """(u,v) on outline O that hits angle a and height t"""
    q = np.linspace(0, 1, 121); U, W = np.meshgrid(q, q); X = O(U, W); i = np.argmin(((X[..., 0]-a)/60)**2+((X[..., 1]-t)/.15)**2); return float(U.flat[i]), float(W.flat[i])

def crease(a0, a1, top, bot, w=.032, h=.0030):
    """forged crease that runs right across a lame and out over both edges"""
    def f(u, v, X): x, y = X[..., 0], .008-X[..., 1]; c = a1+(a0-a1)*np.clip((X[..., 2]-bot)/(top-bot), 0, 1); return h*np.maximum(0, 1-np.radians(np.abs(np.mod(np.degrees(np.arctan2(x, y))-c+180, 360)-180))*np.hypot(x, y)/(w/2))**2
    return f
# ------------------------------------------------------------------ waist lames
def lames():
    L = []; S = hd.wrap('torso', .0132, 10); ln = lambda c, m, s: (lambda a: np.interp(np.abs(a), [0, 40, 85, 180], [c, m, s, s]))
    side = lambda a, t: .0045*step(66, 80, np.abs(a))*(1-step(130, 142, np.abs(a)))*(1-step(1.300, 1.322, t))
    rows = [(ln(1.298, 1.324, 1.330), ln(1.231, 1.262, 1.284)), (ln(1.250, 1.280, 1.300), ln(1.197, 1.224, 1.243)), (ln(1.214, 1.240, 1.258), ln(1.158, 1.176, 1.196))]
    for i, (t, b) in enumerate(rows):
        O = out(-158+3*i, 158-3*i, t, b); rel = [lambda u, v, X: .0092*step(.52, .80, v)*(i < 2)]
        for a in (14, 30, 48, 68):
            for s in (-1, 1): rel.append(crease(s*(a+3), s*a, t(a), b(a), .030))
        F = hd.patch(S.mod(side), O, (.003, .006, .003)[i], .10, rel); L.append(hd.plate(f'{P}lame{i}', F, 'Spine', 'steel' if i % 2 == 0 else 'steel2', th=.0048, rim_r=.0032, rim_mat='bronze', edges='blr' if i < 2 else 'lr', corner=.010, res=.0026))
        L.append(hd.rivets(f'{P}lame{i}_r', F, [uv_of(O, s*a, b(a)+.012) for a in (90, 150) for s in (-1, 1)], 'Spine', .0030))
    return L

# ------------------------------------------------------------------ faulds and tassets (left side)
def fauld():
    S = K(); L = []; top = lambda a: 1.176+0*a; bot = lambda a: 1.088-.004*step(0, 30, np.abs(a))-.023*cusp(a)+.010*step(80, 112, np.abs(a))
    O = out(-112, 112, top, bot); fl = [30, 38.5, 59, 71, 84, 97]
    F = hd.patch(S, O, .006, .10, [tilt(-.003, .0034)]+[crease(s*a, s*a, 1.176, float(bot(a))) for a in fl for s in (-1, 1)]+[band]+[crease(s*KEEL, s*KEEL, 1.176, float(bot(KEEL)), .034, .0045) for s in (-1, 1)])
    L += [hd.plate(P+'fauld0', F, 'Hips', 'steel', th=.0048, rim_r=.0033, rim_mat='bronze', edges='blr', corner=.012, res=.0026), hd.rivets(P+'fauld0_r', F, [uv_of(O, s*a, float(bot(a))+.013) for a in (20, 100) for s in (-1, 1)], 'Hips', .0034)]
    B = hd.patch(K(-.004), hd.box(114, 246, 1.166, 1.122), relief=[hd.flute([(.03, .5), (.97, .5)], .012, .002, 'groove')]); L.append(hd.plate(P+'hoop', B, 'Hips', 'steel2', th=.0048, rim='step', rim_r=.0016, corner=.006, res=.003)); L.append(hd.bolts(P+'hoop_b', B, [(x, y) for x in (.06, .20, .34, .66, .80, .94) for y in (.5,)], 'Hips', .0030)); return L
ROWS = [(1.112, 1.026, 15, 18, 112), (1.050, .965, 17, 22, 110)]
def rows():
    L = []; S = K()
    for i, (t0, t1, a0, b0, a1) in enumerate(ROWS):
        bone = 'Hips' if i == 0 else 'Tasset_L'; top = lambda a: t0-.024*cusp(a); bot = lambda a: t1-.028*cusp(a)+.016*step(78, 112, a)+.006*(1-step(16, 30, a)); O = out(lambda v: a0+(b0-a0)*v, a1, top, bot)
        rel = [tilt(-.0076, .0046), crease(KEEL, KEEL, t0-.024, t1-.028, .034, .0045)]+[crease(a, a, t0, float(bot(a))) for a in (30, 38.5, 59, 71, 84, 97)]+[band]
        F = hd.patch(S, O, relief=rel); L.append(hd.plate(f'{P}fauld{i+1}', F, bone, 'steel' if i else 'steel2', th=.0048, rim_r=.0034, rim_mat='bronze', edges='blr', corner=.014, res=.0024)); L.append(hd.rivets(f'{P}fauld{i+1}_r', F, [uv_of(O, a, float(bot(a))+.013) for a in (b0+4, 106)], bone, .0036))
    return L
def tasset():
    L = []; B = 'Tasset_L'; S = K()
    # side tasset, slides under the front one
    bs = lambda a: .872+.028*step(84, 110, a)-.004*(1-step(70, 84, a)); O = out(lambda v: 66+2*v, lambda v: 109-7*v, .995, bs); F = hd.patch(K(-.0085), O, relief=[tilt(-.0070, .0015)]+[hd.flute([uv_of(O, a, .985), uv_of(O, a-4, .905-.004*(100-a)/8)], .036, .0036, taper=.05) for a in (84, 92, 100)])
    L += [hd.plate(P+'tasset_side', F, B, 'steel2', th=.0048, rim_r=.0034, rim_mat='bronze', edges='blr', corner=.016, res=.0024), hd.rivets(P+'tasset_side_r', F, [uv_of(O, 99, .905)], B, .0034)]
    # the large one over the thigh
    bt = lambda a: .846-.050*cusp(a, KEEL, 30, 1.25); tt = lambda a: .990-.024*cusp(a); O = out(lambda v: 22+4.5*v**1.4, lambda v: 77-6*v**1.4, tt, bt)
    fan = [[(KEEL+s*(3.2+2.4*i+(3.6+4.2*i)*q**.8), .838-.004*i+(.092+.010*i)*q**1.0) for q in np.linspace(0, 1, 6)] for i in range(3) for s in (-1, 1)]; fan = [[uv_of(O, *p) for p in c] for c in fan]; kl = [uv_of(O, KEEL, z) for z in (.965, .90, .78)]
    F = hd.patch(S, O, relief=[tilt(-.0076, .0045), hd.flute(kl, .050, .0085, taper=.22), *[hd.flute([(x(.075), .30), (x(.075), .80), (x(.20), .890), (x(.44), .915)], .010, .0017, 'groove', .06) for x in (lambda q: q, lambda q: 1-q)]]+[hd.flute(c, .022, .0034) for c in fan]); L.append(hd.plate(P+'tasset', F, B, 'steel', th=.0050, rim_r=.0038, rim_mat='bronze', edges='blr', corner=.016, res=.0022))
    L.append(hd.rib(P+'tasset_ribs', F, fan, B, .0011, 'steel2')); L.append(hd.rib(P+'tasset_keel', F, [kl[1], uv_of(O, KEEL, .806)], B, .0017, 'bronze', lift=.0002))
    L.append(hd.rivets(P+'tasset_r', F, [(.055, .86), (.945, .86)], B, .0036))
    # straps that carry it: riveted to the lame above, buckled on the plate
    for i, a in enumerate((32.5, 64.5)):
        T = S.mod(lambda aa, t: .0098+(.0032-.0098)*(1-step(.910, .952, t)))
        hw = degrees(.0135/np.hypot(*(T(a, 1.0)[:2]-(0, .008)))); st = [(a, 1.004), (a, .955), (a, .902)]
        L.append(hd.strap(f'{P}tstrap{i}', T, st, B,   .019, .0028, .52, 2, metal='steel2')); L.append(chape(f'{P}tchape{i}', T, a, .9035, B, .0205))
        L.append(hd.plate(f'{P}tclip{i}', hd.patch(T.lift(.0042), hd.box(a-hw, a+hw, 1.013, .991)), B, 'steel2', th=.0042, rim='step', rim_r=.0011, corner=.004, res=.0016)); L.append(hd.rivets(f'{P}tclip{i}_r', T.lift(.0042), [(a-hw*.55, 1.002), (a+hw*.55, 1.002)], B, .0024))
    return L
def chape(name, S, a, z, bone, w, long=.020, mat='steel2'):
    """pointed metal end of a strap hanging down at angle a, height z"""
    r = np.hypot(*(S(a, z)[:2]-(0, .008))); h = degrees(w/2/r); O = out(a-h, a+h, z+.004, lambda x: z-long+(long-.004)*np.abs((x-a)/h)**1.4)
    return hd.plate(name, hd.patch(S.lift(.0042), O, .0012, .7), bone, mat, th=.0042, rim='step', rim_r=.0010, rim_mat='bronze', corner=.002, res=.0014)

# ------------------------------------------------------------------ front plate
def front():
    B = 'TassetF'; L = []; S = K(-.001); bt = lambda a: .872-.052*np.maximum(0, 1-np.abs(a)/11.)**1.15; O = out(lambda v: -12.5+1.0*v-1.5*np.sin(pi*v), lambda v: 12.5-1.0*v+1.5*np.sin(pi*v), 1.104, bt)
    fan = [[(.5+s*(.035+.045*i+(.07+.075*i)*q**1.3), .86-.05*i-(.56-.07*i)*q) for q in np.linspace(0, 1, 7)] for i in range(3) for s in (-1, 1)]
    F = hd.patch(S, O, .0085, .8, [tilt(-.0040, .003)]+[hd.flute(c, .013, .0026) for c in fan]); L.append(hd.plate(P+'front', F, B, 'steel', th=.0050, rim_r=.0036, rim_mat='bronze', edges='blr', corner=.012, res=.0020))
    L += [hd.rib(P+'front_ribs', F, fan, B, .0010, 'steel2'), hd.rib(P+'front_keel', F, [(.5, .30), (.5, .6), (.5, .955)], B, .0017, 'bronze', lift=.0002), hd.rivets(P+'front_r', F, [(.12, .84), (.88, .84)], B, .0032)]
    # keystone on the fauld: hides the hinge of the front plate under the crossing belts
    k = hd.patch(K(.0122), out(lambda v: -9.5+3.2*v, lambda v: 9.5-3.2*v, 1.109, lambda a: 1.074-.022*np.maximum(0, 1-np.abs(a)/6.3)), .0062, .9); L += [hd.plate(P+'key', k, 'Hips', 'steel2', th=.0048, rim='step', rim_r=.0014, rim_mat='bronze', corner=.004, res=.0014), hd.bolts(P+'key_b', k, [(.16, .22), (.84, .22)], 'Hips', .0024), hd.light(P+'key_light', k, (.5, .60), 'Hips', (.012, .0018), 90)]
    # short torn cloth behind it
    b = hd.Buf(); rng = np.random.default_rng(4); n, m = 150, 90; u = np.linspace(-1, 1, n); no = np.interp(np.arange(n), np.arange(0, n+9, 5), rng.random(len(np.arange(0, n+9, 5)))); n2 = np.interp(np.arange(n), np.arange(0, n+3, 2), rng.random(len(np.arange(0, n+3, 2)))); ln = .285-.070*no-.022*n2-.05*np.abs(u)**3; v = np.linspace(0, 1, m)[:, None]
    z = 1.070-ln[None]*v; a = u[None]*(17+3*v)+1.2*np.sin(v*7)*v; Q = K(-.0185); fo = (.0045*np.sin(u*9+.8*np.sin(v*4))+.0022*np.sin(u*21+1+v*3))*np.minimum(1, v*3)
    X = Q(a, z)+Q.n(a, z)*fo[..., None]; N = Q.n(a, z); uv = np.stack([a*.0032, z], -1); b.grid(X, 'cloth', uv, flip=True); b.grid(X-N*.0022, 'cloth', uv); e = lambda A: np.concatenate([A[-1], A[::-1, -1][1:], A[0, ::-1][1:], A[1:, 0]]); b.grid(np.stack([e(X), e(X-N*.0022)]), 'cloth', flip=False); L.append(b.make(P+'front_cloth', B, 60)); return L

# ------------------------------------------------------------------ belts and what hangs on them
BA = [(-180, 1.140), (-130, 1.160), (-85, 1.186), (-50, 1.182), (-20, 1.166), (8, 1.142), (38, 1.114), (70, 1.096), (105, 1.098), (145, 1.122), (180, 1.140)]
BB = [(-180, 1.148), (-130, 1.120), (-90, 1.104), (-55, 1.104), (-20, 1.120), (8, 1.142), (38, 1.164), (75, 1.180), (110, 1.178), (145, 1.162), (180, 1.148)]
zA = lambda a: float(np.interp(a, *zip(*BA))); zB = lambda a: float(np.interp(a, *zip(*BB)))
def belts():
    L = []; H = 'Hips'; S = K(.0074); up = lambda a, t: .0062*np.exp(-((a-8)/25.)**4)+.0064*np.maximum(np.exp(-((a-180)/54.)**4), np.exp(-((a+180)/54.)**4))
    A = S.mod(up); L.append(hd.strap(P+'beltA', A, BA, H, .031, .0036, .447, 6, metal='steel2')); L.append(hd.strap(P+'beltB', S, BB, H, .027, .0034, .625, 5, metal='steel2'))
    # hanging end on the left hip: slide on belt A, buckle, long tip
    a = 48.; T = K(.0150); z = zA(a); L.append(hd.strap(P+'hang', T, [(a, z+.006), (a+.4, 1.02), (a+.2, .92), (a-.6, .806)], H, .0235, .0032, .20, 9, metal='steel2')); L.append(chape(P+'hang_tip', T, a-.6, .8075, H, .0250, .026, 'steel2'))
    G = hd.patch(K(.0196), hd.box(a-6.2, a+6.2, z+.020, z-.018, bot=lambda e: -.006*(1-abs(e)))); L.append(hd.plate(P+'slide', G, H, 'steel2', th=.0046, rim='step', rim_r=.0014, rim_mat='bronze', corner=.005, res=.0015)); L.append(hd.rivets(P+'slide_r', G, [(.18, .18), (.82, .18), (.18, .74), (.82, .74)], H, .0024))
    return L
def pillow(w, h, d, r, u0=0., u1=1., v0=0., v1=1.):
    """height of a soft box: w,h size, d depth, r edge radius; u0..v1 = which part of the box this sheet covers"""
    def f(u, v, X):
        x = u0+(u1-u0)*u; y = v0+(v1-v0)*v; g = lambda q: np.sqrt(np.clip(1-(1-np.clip(q/r, 0, 1))**2, 0, 1)); return d*np.minimum(g(np.minimum(x, 1-x)*w), g(np.minimum(y, 1-y)*h))
    return f
def pouch():
    """slim leather pouch on belt A, left hip"""
    L = []; H = 'Hips'; c = 66.; z0, z1 = 1.079, 1.017; S = K(.0118); w, h, d = .062, z0-z1, .019; hw = 7.4; bx = lambda x, y0, y1, bot=None: hd.box(c-x, c+x, y0, y1, bot=bot)
    crease = lambda u, v, X: .0010*np.sin(9*u+5*v)*np.sin(pi*u)*np.sin(pi*v)
    F = hd.patch(S, bx(hw, z0, z1), relief=[pillow(w, h, d, .011), crease]); L.append(hd.plate(P+'pouch', F, H, 'leather', th=.003, rim='plain', corner=.012, res=.0016, inner='leather'))
    f1 = .56; G = hd.patch(S, bx(hw+.35, z0+.002, z0-(z0-z1)*f1, lambda e: -.012*(1-abs(e)**2.2)), relief=[pillow(w, h, d+.0030, .012, v1=f1), crease]); L.append(hd.plate(P+'pouch_flap', G, H, 'leather', th=.0028, rim='step', rim_r=.0010, corner=.010, res=.0015, inner='leather'))
    Q = S.lift(d+.0034); L.append(hd.strap(P+'pouch_strap', Q, [(c, z0-.012), (c, z0-.030), (c, z1+.008)], H, .013, .0022, .50, 0, metal='steel2', stitch=False))
    for s in (-1, 1): L.append(loop(f'{P}pouch_loop{s}', c+s*5, zA(c+s*5), z0-.004, H))
    return L
def loop(name, a, zb, z, bone, mat='leather', w=.013, over=.0137):
    """belt loop: starts at the case, passes over the belt and turns in behind its upper edge"""
    T = K(); q = [(z, .016), (zb-.019, over), (zb, over+.0008), (zb+.016, over), (zb+.0205, .009), (zb+.018, .0062)]; c = hd.curve([(x*1., y) for x, y in q])(np.linspace(0, 1, 40)); X = np.array([T(a, x)+T.n(a, x)*y for x, y in c]); t = hd._nrm(np.gradient(X, axis=0)); side = hd._nrm(T(a+.5, z)-T(a-.5, z)); N = hd._nrm(np.cross(side, t)); N = N*np.sign((N[5]@T.n(a, z)))
    b = hd.Buf(); h = w/2; hd._sweep(b, X, [(-h, -.001), (-h, .0006), (-h+.0008, .0013), (h-.0008, .0013), (h, .0006), (h, -.001)][::-1], mat, N); return b.make(name, bone, 40)
def module():
    """slim tech module on belt B, right hip: machined case, vent, status light, latch, cable up under the breastplate"""
    L = []; H = 'Hips'; c = -58.; z0, z1 = 1.086, 1.016; S = K(.0154); w, h, d = .070, z0-z1, .017; hw = 8.6
    F = hd.patch(S, hd.box(c-hw, c+hw, z0, z1, left=lambda e: 1.1*max(0, e), right=lambda e: -1.1*max(0, e)), relief=[lambda u, v, X: d*np.minimum(1, np.minimum(np.minimum(u, 1-u)*w, np.minimum(v, 1-v)*h)/.0055)]); L.append(hd.plate(P+'module', F, H, 'mech', th=.0050, rim='plain', corner=0, res=.0014))
    hole = (.16, .60, .55, .87); O = hd.box(c-hw+1.3, c+hw-1.3, z0-.008, z1+.009, left=lambda e: 1.*max(0, e), right=lambda e: -1.*max(0, e)); G = hd.patch(S.lift(d+.0046), O, .0012, .9); L.append(hd.plate(P+'module_lid', G, H, 'steel', th=.0050, rim='step', rim_r=.0013, corner=.009, holes=[hole], cuts=dict(v=[.42]), res=.0015)); L.append(hd.vent(P+'module_vent', G, hole, H, 4, th=.0050, depth=.0052))
    L += [hd.light(P+'module_light', G, (.80, .70), H, (.013, .0022), 90), hd.bolts(P+'module_b', G, [(.13, .10), (.87, .10), (.87, .92)], H, .0024), hd.latch(P+'module_latch', G, (.5, .22), H, .019, 90)]
    for s in (-1, 1): L.append(loop(f'{P}module_loop{s}', c+s*5, zB(c+s*5), z0-.004, H, 'steel2'))
    T = K(); q = lambda a, z, e: tuple(T(a, z)+T.n(a, z)*e); L.append(hd.cable(P+'module_cable', [q(c+.5, 1.076, .021), q(c+.3, 1.092, .0275), q(c-.6, 1.112, .0245), q(c-2.5, 1.150, .0215), q(c-4.2, 1.180, .0235), q(c-5.2, 1.203, .0195), q(c-5.8, 1.219, .0080), q(c-6.0, 1.224, -.0100)], H, 4, .0021, .0036, (.12, .40, .93), seed=11)); return L
def build():
    hd.part('waist'); return lames()+fauld()+hd.mirror(rows()+tasset())+front()+belts()+pouch()+module()
def check(o):
    """prints pairs of my objects (and undersuit) whose surfaces cross"""
    from mathutils.bvhtree import BVHTree; sys.path.insert(0, hd.HERE+'/parts'); import undersuit; U = undersuit.cached(); T = {}
    for q in list(o)+U: v = [x.co.copy() for x in q.data.vertices]; T[q.name] = (BVHTree.FromPolygons(v, [tuple(p.vertices) for p in q.data.polygons]), v)
    N = [q.name for q in o]; A = N+[q.name for q in U]
    N = [n for n in N if not n.endswith('_m')]; A = N+[q.name for q in U]; small = ('ribs', 'keel', '_r', '_b', 'seam', 'light', 'latch', 'vent', 'tip', 'chape')
    for i, n in enumerate(N):
        for m in A[i+1:]:
            if n.endswith(small) or m.endswith(small): continue
            r = T[n][0].overlap(T[m][0])
            if len(r) > 0: q = bpy_faces(n, [x for x, _ in r]); print(f'X {n} | {m}: {len(r)} at ({q[0]:.3f},{q[1]:.3f},{q[2]:.3f}) a {degrees(atan2(q[0], .008-q[1])):.0f}')
def bpy_faces(n, f): me = bpy.data.objects[n].data; return np.mean([me.polygons[i].center for i in f[:200]], 0)
if __name__ == '__main__':
    import time; C = [((0, 0, 1.06), 1.45, -30, 6), ((0, 0, 1.06), 1.45, 34, 6), ((0, 0, 1.06), 1.45, 88, 4), ((0, 0, 1.06), 1.45, 180, 6)]
    VW = dict(close=(C, 560, 'waist_close'), macro=([((0, -.12, 1.12), .72, -14, 8), ((.10, -.10, .93), .72, 30, 6), ((-.17, -.05, 1.05), .72, -66, 8)], 720, 'waist_macro'))
    made = []; keep = lambda: made.extend(build()) or list(made)
    for k, (v, w, n) in VW.items():
        if k in sys.argv: hd.preview((lambda: list(made)) if made else keep, n, views=v, w=w, samples=48) if not made else hd.render(n+'.png', [o for o in bpy.data.objects if o.type == 'MESH' and o.name != 'HD_floor'], v, w, samples=48)
    if 'preview' in sys.argv and not made: hd.preview(keep, 'waist', close=((0, 0, 1.06), 1.5))
    if 'check' in sys.argv:
        if not made: hd.reset(); t = time.time(); keep(); print('build s', time.time()-t); hd.stats(made)
        hd.clearance(made); check(made)
