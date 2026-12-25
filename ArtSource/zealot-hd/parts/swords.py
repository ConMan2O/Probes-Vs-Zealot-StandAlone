"""The two split swords: dark tapering blades, honed edges, a red plasma core between emitter rails; faceted guard, wire-wrapped grip, turned pommel.
bl.sh parts/swords.py preview [final | fit]
Local frame: x = across the flat, e = towards an edge (world Z), d = along the blade (world -Y), origin in the fist (HANDT)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hd, numpy as np
from math import pi, sin, cos, radians
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon
H, W_ = 'Hand_L', 'Blade_L'; M0 = hd.frame(hd.HANDT, (0, -1, 0), (1, 0, 0)); T = Matrix.Translation; TIP = 1.245; I = np.interp; step = hd.step

# ---------------------------------------------------------------- own materials (registered in the hd library, so hd.mat finds them)
def _core(N, co):
    """plasma seen through a slit: white-hot thread, orange-red body, dark red towards the rails. u of the UV map = 0..1 across"""
    u, v = hd._uv(N, 1., 1.); q = N.vm('MULTIPLY', co, (1., 1., 1.)); wob = N.sub(N.noise(q, 26., 2, .5), .5); n = N.noise(N.vm('MULTIPLY', co, (420., 26., 420.)), 1., 3, .6); s = N.sub(N.mul(u, 2.), 1.)
    t = N.m('ABSOLUTE', N.add(s, N.mul(wob, .30))); e = N.m('ABSOLUTE', s); body = N.ramp(N.add(t, N.mul(N.sub(n, .5), .5)), .78, .05); hot = N.ramp(t, .17, .03); pulse = N.ramp(N.noise(q, 15., 2, .5), .35, .65, .75, 1.15)
    c = N.mix(body, (.42, .0010, .0008), (1., .010, .003)); c = N.mix(hot, c, (1., .17, .05)); p = N.mul(N.add(N.add(.035, N.mul(N.mul(body, body), .95)), N.mul(hot, 4.2)), N.mul(pulse, N.ramp(e, 1., .75, .25, 1.)))
    return dict(color=(.05, .002, .001), metal=0., rough=.4, emis=c, power=p, height=0., dist=.0001)
hd.RECIPE['sword_core'] = _core
def _honed(N, co):
    """freshly ground cutting edge: even bright steel with fine grinding marks"""
    r = hd._metal(N, co, 'c9ced6', 'ffffff', .26, .5, .3, ('8a8580', .06), 0.); r['color'] = N.mix(.50, r['color'], (.70, .73, .78)); g = N.noise(N.vm('MULTIPLY', co, (300., 3200., 300.)), 1., 2, .5); r['rough'] = N.add(.17, N.mul(g, .14)); r['height'] = N.mul(g, .02); return r
hd.RECIPE['sword_edge'] = _honed
hd.RECIPE['sword_flat'] = lambda N, co: hd._metal(N, co, '63676e', 'c4cad2', .33, .7, .9, ('1c1613', .24), .22)

# ---------------------------------------------------------------- helpers. Every Buf is in the local frame and is moved to the hand at the end
def done(b, name, bone, sharp=32, both=False):
    """to the hand; both = add the copy on the other flat"""
    if both:
        for i in range(len(b.v)): b.v.append(b.v[i]*(-1, 1, 1)); b.f.append(b.f[i][:, ::-1]+b.n); b.m.append(b.m[i]); b.uv.append(b.uv[i])
    b.v = [hd._xf(M0, v) for v in b.v]; return b.make(name, bone, sharp)
def slab(b, poly, x0, x1, mat, bv=.0008, holes=(), dx=None):
    """machined plate on the +x flat: outline poly [(e, d)], from x0 to x1, rounded upper edge; dx(e, d) bends it to a surface"""
    dx = dx or (lambda e, d: 0*e); loops = []
    for k, q in enumerate([poly, *holes]):
        q = np.array(q, float); a = .5*np.sum(q[:, 0]*np.roll(q[:, 1], -1)-np.roll(q[:, 0], -1)*q[:, 1])
        if (a < 0) != (k > 0): q = q[::-1]                  # outer counter-clockwise, holes clockwise
        t = hd._nrm(np.roll(q, -1, 0)-q); n = np.stack([-t[:, 1], t[:, 0]], -1); p = np.roll(n, 1, 0); m = (n+p)/np.maximum(1+(n*p).sum(1), .35)[:, None]; R = []
        for i, h in ((0, x0), (0, x1-bv), (bv, x1)): z = q+m*i; R.append(np.concatenate([(h+dx(z[:, 0], z[:, 1]))[:, None], z], 1))
        b.grid(np.stack(R), mat, np.stack(R)[..., 1:], loop_u=True); loops.append(R[-1])
    A = np.concatenate(loops); tr = np.array(tessellate_polygon([[Vector((p[1], p[2], 0)) for p in l] for l in loops])); a = A[tr]; s = np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0])[:, 0] < 0; tr[s] = tr[s][:, ::-1]
    b.add(A, np.concatenate([tr, tr[:, 2:]], 1), mat, A[:, 1:])
def chain(b, C, rows, mat, axis='e', groove=0., cap=True):
    """crisp faceted bar. rows (t, hx, hy, chamfer); C(t) = centre (x, e, d); section = octagon with tiny rounded corners and a groove down both flats"""
    G = []
    for t, hx, hy, c in rows:
        g = groove*hx; w = (hy-c)*.55; q = [(hx, -w), (hx-g, -w*.62), (hx-g, w*.62), (hx, w), (hx, hy-c), (hx-c, hy)]; q += [(-x, y) for x, y in q[::-1]]; full = q+[(-hx+c, -hy), (-hx, -hy+c)][::-1]+[(hx-c, -hy), (hx, -hy+c)]; o = C(t)
        G.append([(o[0]+x, o[1], o[2]+y) if axis == 'e' else (o[0]+x, o[1]+y, o[2]) for x, y in full])
    G = np.array(G); up = G[-1].mean(0)-G[0].mean(0); c = np.cross(G[0][3]-G[0].mean(0), G[0][5]-G[0].mean(0))@up; fl = c < 0; b.grid(G, mat, G[..., 1:], loop_u=True, flip=fl)
    if cap:
        n = G.shape[1]; i = np.arange(n)
        for k, f in ((0, not fl), (-1, fl)): b.add(np.concatenate([G[k], G[k].mean(0)[None]]), np.stack([i, (i+1) % n, np.full(n, n), np.full(n, n)], -1), mat, None, f)
def hexa(b, x, e, d, r, h, mat='mech', n=6):
    """socket screw lying on the +x flat at height x"""
    F = Matrix(((0, 0, 1, x), (1, 0, 0, e), (0, 1, 0, d), (0, 0, 0, 1))); hd._ring(b, F, r*1.45, r*1.02, h*.55, 'steel2', 18, z0=-.0004); hd._lathe(b, [(r, -.0004), (r, h*.75), (r*.84, h), (r*.52, h)], F, mat, 18); hd._lathe(b, [(r*.52, h), (r*.5, h*.3), (0, h*.3)], F, 'dark', n)
def etch(b, S, pts, w=.00042, lift=.00006, mat='dark'):
    """hairline engraving on a blade face, pts (d, e)"""
    p = np.array(pts, float); P = []
    for a, c in zip(p, p[1:]): n = max(2, int(np.linalg.norm(c-a)/.0025)+1); P.append(a+(c-a)*np.linspace(0, 1, n)[:, None])
    for q in P: X = S(q[:, 0], q[:, 1]); N = S.n(q[:, 0], q[:, 1]); hd._sweep(b, X+N*lift, [(w, -.0002), (w, 0), (-w, 0), (-w, -.0002)], mat, N, caps=False)

# ---------------------------------------------------------------- blade geometry as functions of d
Wd = lambda d: hd._bl(np.interp(np.linspace(.12, TIP, 226), *np.array([(.12, .0290), (.222, .0290), (.232, .0302), (.241, .0335), (.2475, .0398), (.250, .0418), (.255, .0416), (.40, .0384), (.60, .0338), (.80, .0282), (1.0, .0208), (1.10, .0156), (1.18, .0098), (1.225, .0046), (TIP, .0002)]).T)[None], (d-.12)/(TIP-.12)*225, 0*d)
gd = lambda d: I(d, [.12, .25, .80, 1.02, 1.055, 1.085], [.0076, .0076, .0056, .0038, .0021, 0])      # half width of the split
rng = np.random.default_rng(7); NICK = [(rng.uniform(.30, 1.17), rng.uniform(.0014, .0032), rng.uniform(.0002, .0006)) for _ in range(12)]
CUTS = (.395, .555, .715, .875)
def section(d, nick=0):
    """columns (e, x) from the split to the cutting edge, arrays over d"""
    W = Wd(d); g = gd(d); k = np.clip(W/.024, .02, 1); Tk = I(d, [.12, .30, .9, 1.12, TIP], [.0086, .0082, .0064, .0050, .0006]); R = Tk+.0014*k; rw = .0036*k; q = g+rw; S = Tk*.90
    if nick:
        for c, w, h in NICK[::2] if nick > 0 else NICK[1::2]: W = W-h*np.maximum(0, 1-np.abs(d-c)/w)**1.3
    sh = q+(W-q)*.60; hb = W-np.maximum(np.minimum(.0046*k, (W-q)*.30), (W-sh)*.97*step(1.08, 1.225, d)); gr = .0011*k; f = step(.262, .285, d)*(1-step(.93, .99, d)); fd = .0030*f
    C = [(g, 0*d), (g, R-.0008*k), (g+.0008*k, R), (q-.0006*k, R), (q, R-.0007*k), (q+.0001*k, Tk-gr), (q+.0009*k, Tk-gr), (q+.0011*k, Tk)]; a = q+.0022*k; C.append((a, Tk))
    for t in np.linspace(0, 1, 13)[1:-1]: C.append((a+(sh-.0012*k-a)*t, Tk+(S-Tk)*t-fd*(1-(2*t-1)**4)**.8*np.where(True, 1, 1)))      # fuller
    C += [(sh-.0012*k, S), (sh, S)]; xb = .0019*k
    for t in np.linspace(0, 1, 7)[1:-1]: C.append((sh+(hb-sh)*t, S+(xb-S)*t-.0009*k*4*t*(1-t)))                                                     # hollow ground bevel
    C += [(hb, xb), (hb+.0002*k, xb-.00012*k), ((hb+W)/2, xb*.5), (W, .00012+0*d)]; return C
NC = 8; NF = 8+1+11+1                                       # first column of the fuller, column of the shoulder
SL = lambda d: .55*step(.27, .36, d)*(1-step(.90, 1.04, d))      # chevron slant of the rows
def face(side=1):
    """the +x flat of the upper (side 1) or lower half as a Surf over (d, e)"""
    def f(d, e):
        sh = d.shape; d = d.ravel(); e = np.abs(e.ravel()); r = d+0.
        for _ in range(3): r = d+SL(r)*e
        C = section(r); E = np.stack([c[0] for c in C]); X = np.stack([c[1] for c in C]); i = np.clip((E <= e).sum(0)-1, 0, len(C)-2); j = np.arange(len(d)); t = np.clip((e-E[i, j])/np.maximum(E[i+1, j]-E[i, j], 1e-9), 0, 1); return np.stack([X[i, j]*(1-t)+X[i+1, j]*t, side*e, d], -1).reshape(*sh, 3)
    s = hd.Surf(f, .0004, .0004); s.sgn = -side*1.; q = np.array([.33]); s.sgn = 1.; s.sgn = 1. if s.n(q, q*0+.018)[0, 0] > 0 else -1.; return s
def blade():
    L = []; b = hd.Buf(); w = .0007; D = np.concatenate([np.arange(.140, TIP, .0022), [TIP]]+[[c-w*1.6, c-w, c-w*.55, c+w*.55, c+w, c+w*1.6] for c in CUTS]); D = np.unique(D); D = np.array([x for x in D if min(abs(x-c) for c in CUTS) > w*1.7 or any(abs(abs(x-c)-w*z) < 1e-9 for c in CUTS for z in (.55, 1, 1.6))])
    cut = np.zeros(len(D))
    for c in CUTS: cut = np.maximum(cut, np.abs(D-c) < w*.6)
    for side in (1, -1):
        C = section(D, side); E = np.stack([c[0] for c in C], 1); X = np.stack([c[1] for c in C], 1); z = np.zeros(E.shape[1]); z[7:NF+1] = 1; X = X-.0008*cut[:, None]*z; Z = D[:, None]-SL(D)[:, None]*E
        m = np.empty((len(D)-1, E.shape[1]-1), int); m[:] = 0; m[:, :5] = 1; m[:, 5] = 2; m[:, -3:] = 3; c2 = np.minimum(cut[:-1], cut[1:]) > 0; m[np.ix_(c2, np.arange(7, NF))] = 2
        n = E.shape[1]; idx = np.arange(len(D)*n).reshape(len(D), n); fq = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1); P = np.stack([X, side*E, Z], -1); b.add(P.reshape(-1, 3), fq.reshape(-1, 4), (m.ravel(), ['sword_flat', 'mech', 'dark', 'sword_edge']), P[..., 1:].reshape(-1, 2), side < 0)
        P0 = np.stack([P[0], P[0]*(0, 1, 1)]); b.grid(P0, 'dark', flip=side > 0)
    L.append(done(b, 'swords_blade', W_, 24, True))
    # plasma core: thin at the rails, a swollen thread in the middle
    b = hd.Buf(); d = np.arange(.142, 1.0845, .003); t = np.linspace(-1, 1, 25); G = gd(d)[:, None]+.0003; k = np.clip(G/.006, .1, 1); P = np.stack([(.0007+.0036*np.exp(-(t/.42)**2)[None])*k, G*t, d[:, None]*np.ones(25)], -1); UV = np.stack([np.ones((len(d), 1))*(t+1)/2, d[:, None]*np.ones(25)], -1); b.grid(P, 'sword_core', UV); L.append(done(b, 'swords_core', W_, 60, True))
    # emitter hardware in the split: bridges that tie the halves together, tines between them
    b = hd.Buf(); bars = np.arange(.300, 1.03, .052)
    for i, c in enumerate(bars):
        g = float(gd(c)); k = min(1, g/.006); R = float(section(np.array([c]))[2][1][0])
        hd._block(b, T((R*.36, 0, c)), (R*.72, 2*g+.001, .0021), 'steel2', .0005); hd._block(b, T((R*.70, 0, c)), (.0016, g*.62, .0034), 'mech', .0005)
        for s in (-1, 1): hd._block(b, T((R-.0004, s*(g+.0018*k), c)), (.0024, .0044*k, .0085), 'steel2', .0007); hd._cyl(b, Matrix(((0, 0, 1, R+.0007), (1, 0, 0, s*(g+.0018*k)), (0, 1, 0, c), (0, 0, 0, 1))), .0011*k, .0006, 'bronze', 12)
        for q in (1/6, 2/6, 3/6, 4/6, 5/6):
            c2 = c+.052*q; g2 = float(gd(c2))
            if c2 < 1.02:
                for s in (-1, 1): hd._block(b, T((R*.40, s*(g2-.0014*k), c2)), (R*.80, .0034*k, .0014), 'mech', .0004)
    L.append(done(b, 'swords_emitters', W_, 32, True))
    # fine engraving
    b = hd.Buf()
    for s in (1, -1):
        S = face(s); e0 = lambda d, f: float(I(f, [0, 1], [gd(d)+.0060, gd(d)+.0036+(Wd(np.array([d]))[0]-gd(d)-.0036)*.60-.0015])); p = lambda *q: [(d, e0(d, f)) for d, f in q]
        for q in (p((.292, .30), (.330, .30), (.342, .62), (.372, .62)), p((.292, .50), (.322, .50), (.334, .82), (.356, .82)), p((.292, .70), (.312, .70), (.318, .86), (.330, .86)), p((.300, .14), (.378, .14)), p((.412, .25), (.470, .25), (.478, .50), (.538, .50)), p((.412, .75), (.440, .75), (.448, .50), (.462, .50)),
                  p((.580, .5), (.690, .5)), p((.735, .5), (.850, .5)), p((.895, .5), (.955, .5))): etch(b, S, q)
        for q in (p((.268, 1.), (.390, 1.)), p((.401, 1.), (.549, 1.)), p((.561, 1.), (.709, 1.)), p((.721, 1.), (.869, 1.)), p((.881, 1.), (.985, 1.))): etch(b, S, q, .00050, .00010, 'bronze')
        for i in range(26): d = .425+.0045*i; etch(b, S, p((d, .90), (d, 1.0 if i % 5 else .74)), .00032)
    L.append(done(b, 'swords_etch', W_, 40, True)); return L

# ---------------------------------------------------------------- hilt
def hilt():
    L = []; cen = lambda t: (0, 0, t)
    # emitter housing round the ricasso
    b = hd.Buf(); chain(b, cen, [(.104, .0118, .0290, .006), (.1050, .0128, .0300, .006), (.1120, .0128, .0300, .006), (.1130, .0115, .0287, .006), (.1148, .0115, .0287, .006), (.1160, .0138, .0306, .0085), (.140, .0138, .0312, .0095), (.166, .0128, .0312, .0095), (.1770, .0116, .0303, .0085), (.1845, .0098, .0286, .0070)], 'steel', 'd')
    L.append(done(b, 'swords_housing', H, 25))
    b = hd.Buf(); X = lambda e, d: I(d, [.150, .176, .186, .262], [.0138, .0126, .0100, .0096])-.0138
    for s in (1, -1):
        slab(b, [(s*.0112, .158), (s*.0205, .152), (s*.0250, .166), (s*.0232, .196), (s*.0172, .222), (s*.0140, .262), (s*.0118, .268), (s*.0108, .240)], .0085, .0162, 'steel2', .0011, dx=X)          # prongs that grip the rails
        slab(b, [(s*.0135, .170), (s*.0195, .166), (s*.0220, .173), (s*.0200, .192), (s*.0148, .212)], .0150, .0172, 'steel', .0007, dx=X); hexa(b, .0168, s*.0178, .178, .0022, .0018)
        slab(b, [(s*.0190, .1195), (s*.0272, .1195), (s*.0272, .1290), (s*.0222, .1440), (s*.0190, .1440)], .0130, .0146, 'steel2', .0006); hexa(b, .0143, s*.0230, .1250, .0019, .0015)
        for i in range(4): slab(b, [(s*.0242, .1385+.0050*i), (s*.0280, .1365+.0050*i), (s*.0280, .1385+.0050*i), (s*.0242, .1405+.0050*i)], .0060, .0133-.0002*i, 'dark', .0002)
    slab(b, [(-.0118, .150), (.0118, .150), (.0122, .176), (.0104, .204), (.0070, .2010), (0, .1860), (-.0070, .2010), (-.0104, .204), (-.0122, .176)], .0085, .0150, 'steel', .0010, dx=X); slab(b, [(-.0085, .160), (.0085, .160), (.0085, .1760), (0, .1810), (-.0085, .1760)], .0140, .0160, 'steel2', .0007, dx=X); [hexa(b, .0150, s*.0050, .168, .0016, .0012) for s in (1, -1)]
    # emitter window: bezel, sunk plasma, louvres
    o = [(-.0100, .1185), (.0100, .1185), (.0145, .1245), (.0145, .1400), (.0095, .1540), (0, .1590), (-.0095, .1540), (-.0145, .1400), (-.0145, .1245)]; c = np.array((0, .137)); h = [tuple(c+(np.array(p)-c)*(.72, .80)) for p in o]; slab(b, o, .0120, .0160, 'steel2', .0010, [h]); slab(b, [tuple(c+(np.array(p)-c)*(1.05, 1.04)) for p in o], .0120, .0142, 'steel', .0006, [h])
    L.append(done(b, 'swords_langets', H, 28, True)); b = hd.Buf(); t = np.linspace(-1, 1, 21); d = np.linspace(.1205, .1555, 12); b.grid(np.stack([np.broadcast_to(.0139+.0006*np.exp(-(t/.4)**2), (12, 21)), .0092*t*np.ones((12, 1)), d[:, None]*np.ones(21)], -1), 'sword_core', np.stack([(t+1)/2*np.ones((12, 1)), d[:, None]*np.ones(21)], -1))
    for i in range(6): e = .0108-.0004*i-(.0030 if i == 5 else 0); M = T((.0148, 0, .1245+.0053*i))@Matrix.Rotation(radians(35), 4, 'Y'); hd._block(b, M, (.0030, 2*e, .0013), 'mech', .0003)
    L.append(done(b, 'swords_window', H, 35, True))
    # cross guard
    b = hd.Buf(); cg = lambda s: lambda t: (0, s*t, .0865+.0105*(max(t, 0)/.145)**1.8)
    chain(b, lambda t: (0, t, .0900), [(-.0205, .0135, .0118, .005), (-.0190, .0155, .0138, .005), (.0190, .0155, .0138, .005), (.0205, .0135, .0118, .005)], 'steel')
    for s in (1, -1):
        chain(b, cg(s), [(.018, .0122, .0112, .0045), (.0265, .0122, .0112, .0045), (.0275, .0108, .0098, .004)], 'steel2')
        chain(b, cg(s), [(t, float(I(t, [.027, .045, .075, .105, .116], [.0104, .0084, .0062, .0068, .0088])), float(I(t, [.027, .045, .075, .105, .116], [.0098, .0080, .0062, .0070, .0094])), float(I(t, [.027, .075, .116], [.0046, .0032, .0046]))) for t in np.linspace(.027, .116, 26)], 'steel', groove=.20)
        q = cg(s)(.1155); F = hd.frame(q, (0, s, .115), (1, 0, 0)); hd._lathe(b, [(0, -.001), (.0096, -.001), (.0110, .0002), (.0110, .0022), (.0098, .0032), (.0082, .0034), (.0082, .0052), (.0070, .0054)], F, 'bronze', 32)
        hd._lathe(b, [(.0060, .0050), (.0074, .0060), (.0114, .0105), (.0114, .0128), (.0088, .0185), (.0050, .0240), (.0042, .0244)], F, 'steel2', 8); hd._lathe(b, [(.0050, .0238), (.0050, .0252), (.0034, .0270), (.0014, .0290), (0, .0293)], F, 'bronze', 20)
    for s in (1, -1):
        for x in (1, -1):
            t = np.linspace(.034, .112, 30); hx = I(t, [.027, .045, .075, .105, .116], [.0104, .0084, .0062, .0068, .0088])*.80; c = np.array([cg(s)(q) for q in t]); c[:, 0] = x*(hx+.0002); hd._sweep(b, c, hd._circle(.0008, 8), 'bronze', np.tile((x, 0, 0), (30, 1)))
        chain(b, cg(s), [(.0675, .0070, .0070, .0034), (.0685, .0080, .0080, .0036), (.0705, .0080, .0080, .0036), (.0712, .0072, .0072, .0034), (.0738, .0072, .0072, .0034), (.0745, .0080, .0080, .0036), (.0765, .0080, .0080, .0036), (.0775, .0070, .0070, .0034)], 'steel2')
        chain(b, cg(s), [(.0310, .0112, .0106, .0046), (.0318, .0116, .0110, .0046), (.0330, .0116, .0110, .0046), (.0338, .0100, .0094, .0044)], 'bronze')
    L.append(done(b, 'swords_guard', H, 13)); b = hd.Buf()
    slab(b, [(0, .0735), (.0095, .0790), (.0170, .0850), (.0170, .0950), (.0095, .1010), (0, .1100), (-.0095, .1010), (-.0170, .0950), (-.0170, .0850), (-.0095, .0790)], .0140, .0172, 'steel2', .0010); slab(b, [(0, .0780), (.0080, .0828), (.0135, .0868), (.0135, .0932), (.0080, .0972), (0, .1042), (-.0080, .0972), (-.0135, .0932), (-.0135, .0868), (-.0080, .0828)], .0165, .0184, 'steel', .0008)
    F = Matrix(((0, 0, 1, .0182), (1, 0, 0, 0), (0, 1, 0, .0900), (0, 0, 0, 1))); hd._ring(b, F, .0066, .0046, .0018, 'bronze', 32, z0=-.0004); hd._lathe(b, [(.0047, -.0002), (.0047, .0006), (.0040, .0013), (.0018, .0016), (0, .0016)], F, 'mech', 24); [hexa(b, .0181, s*.0102, .0900, .0013, .0010) for s in (1, -1)]
    L.append(done(b, 'swords_boss', H, 28, True))
    # grip: spindle core, spiral leather, twisted wire in the groove
    b = hd.Buf(); z = np.arange(-.0605, .0560, .0005); a = np.linspace(0, 2*pi, 49)[:-1]; p = .0125; ph = (z[:, None]/p-a/(2*pi)) % 1; prof = .0141+.0021*np.clip(1-np.abs(2*ph-1)**4, 0, 1)**.5; prof = prof-.0006*np.exp(-((ph-.5)/.04)**2)
    P = np.stack([prof*np.cos(a), prof*np.sin(a), z[:, None]*np.ones(48)], -1); b.grid(P, 'leather', np.stack([a*.016*np.ones((len(z), 1)), z[:, None]*np.ones(48)], -1), loop_u=True); L.append(done(b, 'swords_grip', H, 70))
    b = hd.Buf(); z = np.linspace(-.0590, .0545, 420); an = 2*pi*z/p
    for k in (0, pi): tw = z/.0032*2*pi/4.2*4+k; r = .0149+.00055*np.cos(tw); hd._sweep(b, np.stack([r*np.cos(an), r*np.sin(an), z+.00075*np.sin(tw)], -1), hd._circle(.00062, 7), 'bronze')
    L.append(done(b, 'swords_wire', H, 60)); b = hd.Buf(); E = Matrix.Identity(4)
    hd._lathe(b, [(.0140, .0505), (.0160, .0505), (.0170, .0515), (.0170, .0555), (.0162, .0563), (.0150, .0565), (.0150, .0580), (.0168, .0584), (.0184, .0610), (.0184, .0690), (.0174, .0700), (.0164, .0702), (.0164, .0716), (.0190, .0722), (.0200, .0740), (.0200, .0800)], E, 'steel2', 48)
    hd._lathe(b, [(.0140, -.0935), (.0186, -.0935), (.0196, -.0925), (.0196, -.0885), (.0186, -.0875), (.0168, -.0873), (.0168, -.0858), (.0184, -.0852), (.0180, -.0700), (.0172, -.0690), (.0158, -.0688), (.0158, -.0672), (.0170, -.0668), (.0170, -.0618), (.0162, -.0608), (.0140, -.0605)], E, 'steel2', 48)
    for q, r in ((.0572, .0162), (.0709, .0176), (-.0680, .0168), (-.0865, .0180)): hd._ring(b, T((0, 0, q)), r, r-.003, .0013, 'bronze', 48, .0004, -.00065)
    for i in range(12):                                     # knurl flutes on the two ferrules
        R = Matrix.Rotation(2*pi*i/12, 4, 'Z'); hd._block(b, R@T((.0183, 0, .0650)), (.0012, .0022, .0062), 'dark', .0003); hd._block(b, R@T((.0180, 0, -.0776)), (.0012, .0022, .0108), 'dark', .0003)
    L.append(done(b, 'swords_ferrules', H, 30))
    # pommel
    b = hd.Buf(); hd._lathe(b, [(.0120, -.1320), (.0246, -.1320), (.0262, -.1305), (.0258, -.1250), (.0218, -.1130), (.0160, -.1040), (.0140, -.1000), (.0140, -.0930)][:], E, 'steel', 8); hd._lathe(b, [(0, -.1610), (.0135, -.1610), (.0160, -.1595), (.0225, -.1490), (.0256, -.1400), (.0258, -.1372), (.0244, -.1358), (.0120, -.1358)], E, 'steel', 8)
    hd._ring(b, T((0, 0, -.1339)), .0240, .012, .0046, 'dark', 40, .0004, -.0023); hd._ring(b, T((0, 0, -.1339)), .0252, .018, .0016, 'bronze', 48, .0005, -.0008); hd._ring(b, T((0, 0, -.0985)), .0172, .010, .0050, 'bronze', 40, .0010, -.0025)
    hd._ring(b, T((0, 0, -.1625)), .0118, .0070, .0030, 'bronze', 32, .0007, 0); hd._lathe(b, [(0, -.1690), (.0040, -.1690), (.0068, -.1672), (.0074, -.1650), (.0074, -.1600)], E, 'mech', 6); L.append(done(b, 'swords_pommel', H, 28)); return L
def build(): hd.part('swords'); return hd.mirror(blade()+hilt())
P = lambda e, d, x=0: (hd.HANDT[0]+x, hd.HANDT[1]-d, hd.HANDT[2]+e)
if __name__ == '__main__' and 'preview' in sys.argv:
    what = sys.argv[-1]; hd.reset(); hd.part('swords'); 
    if what == 'final': hd.preview(build, 'swords', views=['three', (P(0, .52), 3.1, 62, 14), (P(0, .10), .85, 68, 12)], w=640)
    else:
        o = build(); hd.stats(o); L = [q for q in o if not q.name.endswith('_m')]
        if what == 'fit': hd.clearance(L)
        hd.render('swords_long.png', L, [(P(0, .54), 1.02, 90, 0), (P(0, .54), 1.02, 60, 32)][:1], 1500, 420, 48); hd.render('swords_close.png', L, [(P(0, .07), .72, 74, 14), (P(0, .27), .36, 78, 20), (P(0, 1.13), .36, 78, 20)], 860, 860, 48)
