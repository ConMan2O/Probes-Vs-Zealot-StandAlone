"""The great scythe: machined haft, layered socket, crescent blade whose inner edge burns, small counter spike.
Frame: s = metres along the haft from the right fist towards the head, d = metres along the blade, x = side."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hd, numpy as np
from math import *
from mathutils import Matrix, Vector
from hd import V, step, _nrm
import kit, sk
O = V((sk.HX, sk.HANDT[1], sk.HANDT[2])); Hh, Bb, Xx = V((0, -1., 0)), V((0, 0, 1.)), V((1., 0, 0)); T = Matrix.Translation
at = lambda s, d=0., x=0.: O+Hh*s+Bb*d+Xx*x
def fr(s): return hd.frame(at(s), Hh, Xx)
SPINE = [(1.010, -.030), (1.085, .100), (1.130, .280), (1.120, .480), (1.045, .700), (.900, .920), (.700, 1.110), (.500, 1.230)]
EDGE = [(.800, .000), (.880, .085), (.935, .230), (.945, .410), (.895, .610), (.790, .810), (.640, 1.030), (.500, 1.230)]
def _burn(N, co):
    m = hd._metal(N, co, '2b2d31', 'aab1b8', .34, .6, .6, ('0b120e', .3), .5); x, _ = hd._uv(N, 1., 1.); hot = N.ramp(x, .0085, .0015); halo = N.ramp(x, .046, .003); n = N.ramp(N.noise(co, 38, 4, .65), .28, .72, .55, 1.15)
    m['emis'] = N.mix(hot, (.03, .85, .34), (.42, 1., .66)); m['power'] = N.mul(n, N.add(N.mul(N.mul(halo, halo), .85), N.mul(hot, 2.6))); return m
hd.RECIPE['edge_burn'] = _burn
def haft():
    L = []; b = hd.Buf(); q = hd.Buf(); M = fr(0)
    hd._lathe(b, [(0, -1.26), (.0150, -1.26), (.0150, .82), (0, .82)], M, 'carbon', 40)
    def sleeve(a, e, mat='black', r=.0162, n=3):               # turned sleeve with rings and long flutes
        p = [(.0140, a), (r+.0012, a), (r+.0016, a+.0015), (r+.0016, a+.008), (r, a+.0095)]
        for i in range(1, n): z = a+(e-a)*i/n; p += [(r, z-.004), (r-.0012, z-.003), (r-.0012, z+.003), (r, z+.004)]
        p += [(r, e-.0095), (r+.0016, e-.008), (r+.0016, e-.0015), (r+.0012, e), (.0140, e)]; hd._lathe(b, p, M, mat, 48)
    for a, e, m, n in ((-1.255, -1.10, 'black', 3), (-.86, -.72, 'mech', 4), (-.30, -.20, 'black', 2), (.21, .30, 'mech', 3), (.52, .64, 'black', 3)): sleeve(a, e, m, n=n)
    for a, e in ((-1.09, -.87), (-.71, -.31), (-.19, .20), (.31, .51)):                                          # leather wrap, wound in a spiral
        n = int((e-a)/.0118); t = np.linspace(0, 1, n*22); z = a+(e-a)*t; ph = 2*pi*n*t; P = at(0)+Hh*z[:, None]+(Xx*np.cos(ph)[:, None]+Bb*np.sin(ph)[:, None])*.0150; N = Xx*np.cos(ph)[:, None]+Bb*np.sin(ph)[:, None]; hd._sweep(q, P, [(-.0064, .0004), (-.0058, .0013), (0, .0019), (.0058, .0013), (.0064, .0004), (0, -.0006)][::-1], 'leather', N)
    L += [b.make('scythe_haft', 'Scythe', 35), kit.det(q.make('scythe_wrap', 'Scythe', 50))[0]]; b = hd.Buf()
    M = hd.frame(at(-1.255), -Hh, Xx); hd._lathe(b, [(0, 0), (.0190, 0), (.0215, .004), (.0215, .014), (.0185, .019), (.0185, .030), (.0225, .036), (.0225, .046), (.0170, .058), (.0125, .072), (.0105, .100), (0, .150)], M, 'black2', 32); hd._ring(b, M, .0232, .018, .005, 'bronze', 32, z0=.0225)
    for a in range(0, 360, 90): R = M@Matrix.Rotation(radians(a), 4, 'Z'); X = V(R.col[0][:3]); Z = V(R.col[2][:3]); c = V(M.translation); C = kit.smooth([c+X*.016+Z*.030, c+X*.034+Z*.050, c+X*.030+Z*.085, c+X*.012+Z*.120], 26); Tn, S, N = kit.frames(C, V(R.col[1][:3])); kit.sheet(b, C, S, N, lambda t: .0095*(1-t*t)+.0005, lambda x, t, s: 0*x, lambda s, t: .0060*(1-s*s)**.6, 'bone2', 11)
    L.append(b.make('scythe_butt', 'Scythe', 35)); return L
def plan(s, w):
    """point of the blade's middle plane; s along, w 0 spine .. 1 edge"""
    A = kit.smooth(SPINE, 600); B = kit.smooth(EDGE, 600); g = np.linspace(0, 1, 600); f = lambda X, k: np.interp(s, g, X[:, k]); a = f(A, 0)*(1-w)+f(B, 0)*w; d = f(A, 1)*(1-w)+f(B, 1)*w; return a, d
def blade():
    n, m = 620, 96; s = np.linspace(0, 1, n)[:, None]*np.ones((1, m)); w0 = np.linspace(0, 1, m); w = np.ones((n, 1))*(w0+.05*np.sin(2*pi*w0)*0)[None]; a, d = plan(s, w); A0, D0 = plan(s, 0*w); A1, D1 = plan(s, 0*w+1); wid = np.hypot(A1-A0, D1-D0); e = (1-w)*wid; g = w*wid
    k = 1-.75*s**1.5; th = (.0118*k)*np.minimum(1, np.sqrt(np.clip(g/.010, 0, 1)*(2-np.clip(g/.010, 0, 1)))+.45); bev = np.clip(e/(.058*(1-.35*s)), 0, 1); th = np.minimum(th, .0007+.0112*k*bev**.9); r = lambda x, c, q: np.exp(-((x-c)/q)**2)
    L_ = np.concatenate([[0], np.cumsum(np.hypot(np.diff(a[:, 0]), np.diff(d[:, 0])))])[:, None]*np.ones((1, m))
    on = step(.03, .06, s)*step(.90, .70, s); th -= .0032*k*step(.013, .016, g)*(1-step(.034, .037, g))*on; th += .0014*r(g, .0405, .0022)*on                                  # fuller and its lip
    th -= .0016*r(np.mod(L_, .148)-.074+.55*(g-.05), 0, .0011)*step(.040, .044, g)*step(.045, .062, e)*step(.05, .07, s)*(s < .86)                                              # panel seams, slanted
    nick = [(x, z, q) for x, z, q in ((.31, .010, .012), (.47, .006, .008), (.66, .009, .010), (.78, .005, .007))]; cut = 0*s[:, :1]
    for x, z, q in nick: cut = cut+z*.55*np.maximum(0, 1-np.abs(L_[:, :1]/L_[-1, 0]-x)*L_[-1, 0]/q)
    na, nd = (A0-A1)/np.maximum(wid, 1e-4), (D0-D1)/np.maximum(wid, 1e-4); q = step(.55, 1, w); a = a+na*cut*q; d = d+nd*cut*q; b = hd.Buf(); X = np.zeros((n, m, 3)); base = O+Hh*a[..., None]+Bb*d[..., None]
    slot = np.zeros((n, m))
    for c in (.105, .185, .262): slot = np.maximum(slot, step(1.0, .80, np.sqrt(((s-c)*1.45/.040)**2+((g-.074+(s-c)*.35)/.0125)**2)))
    th = th*(1-slot)+.0024*slot; uv = np.stack([e, L_], -1); burn = e < .050; I = np.where(slot > .96, 2, np.where(burn, 1, 0))[:-1, :-1]
    # steel body: it ends 1.5 mm before the edge; the burning skin over it is its own piece, so that the light can go out (bone Burn_R squeezes it into the steel)
    T_ = th-.0009*step(.052, .046, e); T_ = np.maximum(T_, .0002); ax, dx = a+na*0, d+nd*0; back = np.maximum(.0016-e, 0); body = O+Hh*(a+na*back)[..., None]+Bb*(d+nd*back)[..., None]
    for sg, fl in ((1, False), (-1, True)): b.grid(body+Xx*(sg*T_)[..., None], (np.where(I == 1, 0, I).reshape(-1), ['black', 'black', 'dark']), uv, flip=not fl)
    for j, fl in ((0, True), (m-1, False)): b.grid(np.stack([body[:, j]+Xx*T_[:, j, None], body[:, j]-Xx*T_[:, j, None]]), 'black', np.stack([np.full((2, n), .09), np.stack([L_[:, j]]*2)], -1).transpose(0, 1, 2), flip=not fl)
    b.grid(np.stack([body[0]+Xx*T_[0, :, None], body[0]-Xx*T_[0, :, None]]), 'black'); L = [b.make('scythe_blade', 'Blade_R', 40, weld=1e-5)]
    jj = np.linspace(0, 1, 40); wq = 1-np.minimum(.0500/np.maximum(wid[:, :1], 1e-4), .97)*(1-jj)[None]; sq = s[:, :1]*np.ones((1, 40)); aq, dq = plan(sq, wq); eq = (1-wq)*wid[:, :1]; gq = wq*wid[:, :1]; kq = 1-.75*sq**1.5; tq = np.minimum(.0118*kq*np.minimum(1, np.sqrt(np.clip(gq/.010, 0, 1)*(2-np.clip(gq/.010, 0, 1)))+.45), .0007+.0112*kq*np.clip(eq/(.058*(1-.35*sq)), 0, 1)**.9); fq = step(.55, 1, wq)*cut; aq = aq+na[:, :1]*fq; dq = dq+nd[:, :1]*fq
    tq = tq+.0002-.0022*step(.044, .050, eq); Q = O+Hh*aq[..., None]+Bb*dq[..., None]; uq = np.stack([eq, L_[:, :1]*np.ones((1, 40))], -1); b = hd.Buf()
    b.grid(np.concatenate([Q+Xx*tq[..., None], (Q-Xx*tq[..., None])[:, ::-1]], 1), 'edge_burn', np.concatenate([uq, uq[:, ::-1]], 1), flip=True); L.append(b.make('scythe_burn', 'Burn_R', 60, weld=1e-6))
    def P(s, g, x): A, D = plan(np.array([s]), np.array([0.])); A1, D1 = plan(np.array([s]), np.array([1.])); q = g/np.hypot(A1-A, D1-D); return at(float((A+(A1-A)*q)[0]), float((D+(D1-D)*q)[0]), x)
    b = hd.Buf()                                              # vertebra-like scutes that carry the back of the blade
    for i in range(11):
        s0 = .015+.062*i; k = 1-.055*i; c = [P(s0, .016, 0), P(s0+.035*k, -.004, 0), P(s0+.068*k, -.010*k, 0), P(s0+.104*k, -.024*k-.004, 0)]; C = kit.smooth(c, 34); Tn, S, N = kit.frames(C, _nrm(P(s0, -.05, 0)-P(s0, .05, 0))); kit.sheet(b, C, S, N, lambda t, k=k: .0185*k*(1-.35*t)*np.maximum(1-t**3, 0)**.8+.0005, lambda x, t, s: .0060*(1-np.abs(s))-.0130*s*s*(1-t), lambda s, t: .0050*(1-.7*np.abs(s))*(1-.5*t), 'bone2', 17)
    L.append(b.make('scythe_scutes', 'Blade_R', 38)); b = hd.Buf()
    for sg in (-1, 1):
        for x in (.045, .145, .225, .305): p = P(x, .055, 0); hd._ring(b, hd.frame(p+Xx*sg*.0105, Xx*sg), .0056, .0036, .0024, 'bronze', 20); hd._cyl(b, hd.frame(p+Xx*sg*.0100, Xx*sg), .0036, .0030, 'mech', 6)
    L.append(kit.det(b.make('scythe_bolts', 'Blade_R', 35))[0])
    # root bracket: two forged cheeks clamp the blade and reach out along it
    for sg in (-1, 1):
        Gs = np.linspace(0, 1, 9); R = []
        for t in Gs: sp = .002+.205*t; lo, hi = np.interp(t, (0, .3, .7, 1), (-.006, .004, .018, .0435)), np.interp(t, (0, .3, .7, 1), (.178, .110, .080, .0465)); R.append([P(sp, lo+(hi-lo)*u, sg*(.0145-.003*t)) for u in np.linspace(0, 1, 7)])
        F = hd.patch(hd.net(R, tuple(at(.95, .1, 0))), None, relief=[hd.flute([(.5, .06), (.5, .96)], .024, .0050), hd.flute([(.15, .06), (.40, .80)], .010, .0022, 'groove'), hd.flute([(.85, .06), (.60, .80)], .010, .0022, 'groove')]); L.append(hd.plate(f'scythe_cheek{sg}', F, 'Blade_R', 'black2', th=.0046, rim_r=.0028, rim_mat='bronze', corner=.004, res=.0022)); L += kit.det(hd.bolts(f'scythe_cheekb{sg}', F, [(.25, .10), (.75, .10), (.5, .5)], 'Blade_R', .0040))
    return L
def socket():
    """head of the haft: flared collars, an armoured knuckle, two actuators that drive the blade, cooling ribs"""
    L = []; b = hd.Buf(); M = fr(0); hd._lathe(b, [(.0140, .640), (.0190, .642), (.0205, .648), (.0205, .668), (.0180, .674), (.0180, .690), (.0225, .698), (.0225, .716), (.0190, .724), (.0190, .760), (.0260, .772), (.0290, .786), (.0290, .806), (.0240, .816), (.0240, .990), (.0290, 1.000), (.0290, 1.016), (.0200, 1.034), (.0100, 1.050), (0, 1.054)], M, 'black2', 48)
    for z in (.660, .708, .797, 1.008): hd._ring(b, M@T((0, 0, z-.0025)), .0302 if z > .75 else .0236, .018, .005, 'bronze', 48)
    for z in np.arange(.729, .757, .0062): hd._ring(b, M@T((0, 0, z)), .0225, .017, .0032, 'mech', 40)
    for sg in (-1, 1):                                        # side leaves of the socket
        R = []
        for t in np.linspace(0, 1, 9): z = .770+.255*t; h = np.interp(t, (0, .25, .7, 1), (.008, .034, .040, .012)); R.append([at(z, u*h, sg*(.0325-.010*u*u)) for u in np.linspace(-1, 1, 7)])
        F = hd.patch(hd.net(R, tuple(at(.9))), None, relief=[hd.flute([(.5, .04), (.5, .96)], .022, .0055)]); L.append(hd.plate(f'scythe_leaf{sg}', F, 'Scythe', 'black', th=.0045, rim_r=.0028, rim_mat='bronze', corner=.004, res=.0020)); L += kit.det(hd.bolts(f'scythe_leafb{sg}', F, [(.5, .16), (.5, .84)], 'Scythe', .0042)); L.append(hd.piston(f'scythe_ram{sg}', at(.690, .024, sg*.020), at(.905, .062, sg*.026), 'Scythe', .0072, 'mech', stroke=.6))
    b2 = hd.Buf(); hd._cyl(b2, hd.frame(at(.925, .010, -.041), Xx), .0170, .082, 'mech', 36); [hd._cyl(b2, hd.frame(at(.925, .010, sg*.040), Xx*sg), .0105, .0045, 'bronze', 6) for sg in (-1, 1)]; L += [b.make('scythe_socket', 'Scythe', 35), b2.make('scythe_pin', 'Scythe', 35)]
    L.append(hd.cable('scythe_loom', [at(.655, -.019, .006), at(.72, -.031, .010), at(.80, -.040, .006), at(.88, -.036, 0), at(.93, -.026, 0)], 'Scythe', 4, .0028, .0046, (.15, .55, .88), seed=4)); return L
def spike():
    b = hd.Buf(); C = kit.smooth([at(.925, -.014), at(.960, -.075), at(.965, -.150), at(.925, -.250)], 60); Tn, S, N = kit.frames(C, Xx); kit.sheet(b, C, S, N, lambda t: .0270*(1-.35*t)*np.maximum(1-t**2.2, 0)**.8+.0006, lambda x, t, s: 0*x, lambda s, t: .0190*(1-np.abs(s)**1.3)*(1-.55*t)+.0008-.0040*np.exp(-((np.abs(s)-.30)/.10)**2)*step(.08, .16, t)*step(.80, .6, t), 'black', 31); hd._ring(b, hd.frame(C[4], Tn[4]), .0300, .020, .012, 'bronze', 32)
    return [b.make('scythe_spike', 'Blade_L', 35)]
def build(): hd.part('scythe'); return haft()+socket()+blade()+spike()
