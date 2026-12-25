"""Breastplate and gorget: globose waisted plate, gothic fan of flutes, layered pec skins, sternum core behind an iris, shoulder straps, three collar lames.
bl.sh parts/breastplate.py preview [front|core|gorget|side]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hd, numpy as np
from math import *
from mathutils import Matrix, Vector
from hd import step
B = 'Chest'; T = Matrix.Translation
ZC = 1.612                                                   # height of the core
# ------------------------------------------------------------------ the fan. Rib i runs from the waist point to its own top (angle, z)
TOP = [(0, 1.565), (11.5, 1.592), (19, 1.592), (27, 1.590), (35.5, 1.583), (45, 1.570), (56, 1.536), (67, 1.488)]; N = len(TOP)-1; Z0 = 1.282
def rib_a(i, z):
    a1, z1 = TOP[i]; a0 = 2.1*i; s = np.clip((np.asarray(z, float)-Z0)/(z1-Z0), 0, 1.25); return a0+(a1-a0)*s**(1.55+.10*i)
def fan(a, z):
    """(rib number as a smooth coordinate, width of the local flute in degrees, height where the local flute ends)"""
    a = np.abs(a); K = np.stack([rib_a(i, z) for i in range(N+1)], -1); K = np.maximum.accumulate(K, -1); i = np.clip((a[..., None] >= K).sum(-1)-1, 0, N-1)
    lo = np.take_along_axis(K, i[..., None], -1)[..., 0]; hi = np.take_along_axis(K, i[..., None]+1, -1)[..., 0]; w = np.maximum(hi-lo, 1e-3); f = (a-lo)/w; k = i+f; return k, w, np.interp(k, range(N+1), [t[1] for t in TOP])
def az(P): return np.degrees(np.arctan2(P[..., 0], -(P[..., 1]-.008))), P[..., 2]
def almond(z):
    """half width in degrees of the pointed frame round the core"""
    q = np.clip((np.asarray(z, float)-1.5645)/(1.6655-1.5645), 0, 1); return 11.0*np.sin(pi*q)**.80
def flutes(u, v, P):
    a, z = az(P); k, w, zt = fan(a, z); f = k-np.floor(k); R = np.hypot(P[..., 0], P[..., 1]-.008); d = np.minimum(.0062, .17*np.radians(w)*R); h = -d*(1-np.minimum(1, 1.10*np.abs(2*f-1))**2)*(k < N)
    ztf = zt+np.where(k < 5, .040, .026)*(1-np.abs(2*f-1)); h = h*(1-step(ztf-np.where(k < 5, .030, .050), ztf, z))*step(1.272, 1.300, z)
    out = np.where(k >= N, 0, 1.); x = np.clip((np.abs(a)-rib_a(N, z))/9, 0, 1); h = h*out-np.where(k >= N, .0026*np.minimum(1, .17*np.radians(w)*R/.004)*4*x*(1-x)*(1-step(1.45, 1.488, z))*step(1.30, 1.34, z), 0)
    d = np.hypot(P[..., 0], z-ZC); return h-.0120*(1-step(.0195, .0217, d))*(P[..., 1] < 0)
def shape(a, z):
    """globose belly, sharp keel, flared waist"""
    b = np.abs(np.mod(a+180, 360)-180); side = np.cos(np.radians(np.clip(b, 0, 90)))**.7; h = .0150*np.exp(-((z-1.545)/np.where(z > 1.545, .062, .105))**2)*side
    inn = np.clip(1-b/np.maximum(almond(z), .01), 0, 1); kz = step(1.255, 1.36, z)*(1-step(1.640, 1.690, z)); kl = .0115*(.45+.55*kz)*np.maximum(0, 1-b/30)**1.8
    flat = .0115*(.45+.55*kz)*np.maximum(0, 1-almond(z)/30)**1.8; kl = np.where(inn > 0, np.minimum(kl, flat), kl); return h+kl+.0058*(1-step(1.300, 1.352, z+.0005*b))
def surface(d=0.): return hd.wrap('torso', .0205, 14).mod(lambda a, z: shape(a, z)+d)
FULL = (-90, 90, 1.72, 1.25)
def uv(p): return ((p[0]+90)/180, (1.72-p[1])/.47)          # (angle, z) -> coordinates of the full sheet
ARM = [(34, 1.712), (47, 1.665), (53, 1.605), (64, 1.545), (86, 1.510)]
flip = lambda L: [(-a, z) for a, z in L]
def outline():
    r = ARM+[ARM[-1], (84.5, 1.42), (81, 1.325)]; top = [(-34, 1.712), (-20, 1.700), (0, 1.690), (20, 1.700), (34, 1.712)]; bot = [(-81, 1.325), (-40, 1.300), (0, 1.262)]
    return hd.sides(top, r, bot+[(0, 1.262), (40, 1.300), (81, 1.325)], flip(r))
def invert(O, p):
    """(angle, z) -> (u,v) of an outline"""
    g = np.linspace(0, 1, 60); U, W = np.meshgrid(g, g); s = np.array([1, 400.]); D = (((O(U, W)-p)*s)**2).sum(-1); i = np.unravel_index(D.argmin(), D.shape); x = np.array([U[i], W[i]]); f = lambda x: O(x[:1], x[1:])[0]
    for _ in range(12): e = 1e-3; J = np.stack([(f(x+(e, 0))-f(x-(e, 0)))/(2*e), (f(x+(0, e))-f(x-(0, e)))/(2*e)], -1); x = np.clip(x-np.linalg.solve(J, f(x)-p)*.7, .01, .99)
    return x

# ------------------------------------------------------------------ over-plates on the breast
def skin_bot(a):
    k, w, _ = fan(a, np.full(np.shape(a), 1.585)); f = k-np.floor(k); t = 1-np.abs(2*f-1); return np.interp(a, [11, 28, 46], [1.586, 1.581, 1.562])+.0190*t*(1.72-.72*t)
SK = np.polyfit(np.array([1.586, 1.600, 1.612, 1.630, 1.645, 1.662, 1.681])-1.63, [11.7, 12.7, 12.9, 11.8, 10.0, 7.4, 4.6], 4)
def skin_O(u, v):
    zl = 1.681-.095*v; a0 = np.polyval(SK, zl-1.63); a1 = 33.5+20.5*v-7.8*v*v; a = a0+(a1-a0)*u
    zt = 1.679+.0195*u; return np.stack([a, zt+(skin_bot(a)-zt)*v], -1)
def yoke_O(u, v):
    a, z = np.moveaxis(skin_O(u, .47*v), -1, 0); lo = 1.6415+.0075*u-.0045*np.sin(pi*u); zt = 1.679+.0195*u; return np.stack([a, zt+(lo-zt)*v], -1)
def band_O(u, v):
    a = -81+162*u; b = np.abs(a); zb = np.interp(b, *zip(*BOT)); zt = zb+.0170+.040*np.maximum(0, 1-b/15)**1.5; return np.stack([a, zt+(zb-zt)*v], -1)
BOT = []
def ease(s): return s*s*(3-2*s)
def plates():
    S = surface(); O = outline(); L = []; q = np.linspace(.5, 1, 80); e = O(q, np.ones(80)); BOT[:] = [(a, z-.0012) for a, z in e]; BOT[0] = (0, e[0][1]-.0012)
    G = hd.patch(S, hd.box(*FULL), relief=[flutes]); FO = [(62, 1.448), (76, 1.462), (74.5, 1.352), (52, 1.340)]                # flank plate corners: tl tr br bl
    c = [np.array(invert(O, p)) for p in ((61.5, 1.426), (71.5, 1.426), (60.5, 1.372), (70, 1.372))]; hu = (np.mean([c[0][0], c[2][0]]), np.mean([c[1][0], c[3][0]])); hv = (np.mean([c[0][1], c[1][1]]), np.mean([c[2][1], c[3][1]]))
    F = hd.patch(S, O, relief=[flutes]); L.append(hd.plate('breastplate_main', F, B, 'steel', th=.005, rim_r=.0046, rim_mat='bronze', edges='tlr', corner=.009, res=.0019, holes=[(*hu, *hv), (1-hu[1], 1-hu[0], *hv)]))
    # bronze wires on the crests, the split keel round the core
    ribs = []
    for i in range(1, N+1):
        z = np.linspace(1.298+.002*i, TOP[i][1]+(.004 if i < 6 else 0), 26); ribs += [[uv((s*x, y)) for x, y in zip(rib_a(i, z), z)] for s in (1, -1)]
    L.append(hd.rib('breastplate_ribs', G, ribs, B, .00165, 'bronze', lift=.0002, taper=.07)); z = np.linspace(1.5640, 1.6660, 30); al = [[uv((s*float(almond(y)), y)) for y in z] for s in (1, -1)]
    L.append(hd.rib('breastplate_almond', G, al, B, .0023, 'steel2', lift=.0004, taper=.04)); L.append(hd.rib('breastplate_keel', G, [uv((0, y)) for y in np.linspace(1.292, 1.5665, 24)], B, .0025, 'steel2', taper=.03, lift=.0002))
    # waist band: the socket from which the fan springs
    W = hd.patch(surface(.0052), band_O); L.append(hd.plate('breastplate_band', W, B, 'steel2', th=.0042, rim_r=.0042, rim_mat='bronze', edges='b', corner=.003, res=.0018)); r = [(k, .5) for k in (.045, .15, .255, .36)]
    L.append(hd.rivets('breastplate_band_rivets', W, r+[(1-u, v) for u, v in r], B, .0030)); L.append(hd.rib('breastplate_band_line', W, [(u, .10) for u in np.concatenate([np.linspace(.01, .5, 40), np.linspace(.5, .99, 40)[1:]])], B, .0011, 'bronze', taper=0))
    # one side, mirrored below
    M = []; K = hd.patch(surface(.0062), skin_O); KF = hd.patch(surface(.0062), hd.box(*FULL)); M.append(hd.plate('breastplate_skin', K, B, 'steel2', th=.0046, rim='step', rim_r=.0016, edges='lr', corner=.004, res=.0014))
    Y = hd.patch(surface(.0096), yoke_O); M.append(hd.plate('breastplate_yoke', Y, B, 'steel2', th=.0032, rim='step', rim_r=.0013, edges='b', corner=.004, res=.0016)); M.append(hd.bolts('breastplate_yoke_bolts', Y, [(.13, .80), (.89, .78)], B, .0025))
    e = []; a_ = lambda u: skin_O(np.array([u]), np.array([1.]))[0][0]; us = np.linspace(0, 1, 600); aa = np.array([a_(x) for x in us]); kk = fan(aa, np.full(600, 1.585))[0]; br = [0]+[int(np.argmax(kk >= m)) for m in range(int(kk[0])+1, int(kk[-1])+1)]+[599]
    for i, j in zip(br, br[1:]):
        if j-i > 12: m = (i+j)//2; e.append([(us[x], .994) for x in np.linspace(i, m, 16).astype(int)]); e.append([(us[x], .994) for x in np.linspace(m, j, 16).astype(int)])
    M.append(hd.rib('breastplate_skin_edge', K, e, B, .0018, 'bronze', flat=1, taper=None, lift=-.0012)); sm = []
    for i in (2, 3, 4): sm.append([uv((TOP[i][0]+.3+(z-TOP[i][1])*(20+30*(i-2)), z)) for z in np.linspace(TOP[i][1]+.008, 1.6325+.003*(i-2), 9)])
    M.append(hd.seam('breastplate_skin_seam', KF, sm, B, .0012, 'steel2')); M.append(hd.bolts('breastplate_skin_bolts', K, [(.93, .84)], B, .0025)); M.append(hd.rivets('breastplate_skin_rivets', K, [(us[i], .955) for i in br[1:-1]], B, .0021, 'bronze', None))
    # flank: machined vent panel
    c4 = [np.array(p, float) for p in FO]; FL = lambda u, v: ((1-v)*(1-u))[..., None]*c4[0]+((1-v)*u)[..., None]*c4[1]+(v*u)[..., None]*c4[2]+(v*(1-u))[..., None]*c4[3]+np.stack([-5*np.sin(pi*v), .006*np.sin(pi*u)*(1-2*v)], -1)
    P = hd.patch(surface(.0052), FL); h = (.30, .80, .24, .72); M.append(hd.plate('breastplate_flank', P, B, 'steel2', th=.0042, rim='step', rim_r=.0016, corner=.010, res=.0018, holes=[h])); M.append(hd.vent('breastplate_vent', P, h, B, 6, depth=.0105, th=.0042))
    M.append(hd.bolts('breastplate_flank_bolts', P, [(.12, .13), (.88, .13), (.90, .87), (.12, .87)], B, .0027)); M.append(hd.light('breastplate_light', P, (.55, .865), B, (.013, .0018)))
    M.append(hd.seam('breastplate_flank_seam', P, [(.15, .28), (.15, .72)], B, .0011, 'steel2'))
    M.append(hd.rivets('breastplate_rivets', G, [uv(p) for p in ((46.5, 1.640), (51, 1.590), (58.5, 1.548), (70, 1.518))], B, .0034))
    M += straps(G); return L+hd.mirror(M)

# ------------------------------------------------------------------ straps
def straps(G):
    pts = [(.088, -.125, 1.672), (.098, -.095, 1.712), (.1175, -.05, 1.765), (.1225, .0, 1.80), (.1225, .05, 1.785), (.114, .10, 1.735), (.1035, .13, 1.690)]
    ramp = lambda u, v: .0160*(1-step(.14, .32, u))+.0165*step(.60, .77, u); L = []
    def over(w): F0 = hd.band(pts, w, .0130, 40); F = F0.mod(ramp); F.sgn = F0.sgn; return F
    F, X, X2 = over(.019), over(.0235), over(.0275); L.append(hd.strap('breastplate_strap', F, [(.03, .5), (.5, .5), (.99, .5)], B, .019, buckle=.30, holes=0))
    A = hd.patch(X2.lift(.0060), hd.box(.012, .125, .06, .94)); L.append(hd.plate('breastplate_anchor', A, B, 'steel2', th=.0030, rim='step', rim_r=.0012, corner=.005, res=.0015)); L.append(hd.latch('breastplate_latch', A, (.55, .5), B, .0215, 90))
    for i in range(5):
        u0 = .455+.082*i; P = hd.patch(X.lift(.0062), hd.box(u0, u0+.092, .05, .95, right=lambda e: .009*(1-e*e)), relief=[lambda u, v, P: .0030*u]); L.append(hd.plate(f'breastplate_scale{i}', P, B, 'steel', th=.0022, rim_r=.0016, rim_mat='bronze', edges='r', corner=.003, res=.0016)); L.append(hd.rivets(f'breastplate_scale{i}_r', P, [(.35, .15), (.35, .85)], B, .0019))
    return L

# ------------------------------------------------------------------ core
def core():
    S = surface(); y = S(np.zeros(2), np.array([ZC-.027, ZC+.027]))[:, 1]; M = hd.frame((0, y.mean()-.0022, ZC), (0, -1, (y[1]-y[0])/.054)); L = []; Rz = lambda d: Matrix.Rotation(radians(d), 4, 'Z')
    b = hd.Buf(); hd._lathe(b, [(.0185, -.0125), (.0185, -.0020), (.0190, -.0012), (.0205, -.0012), (.0208, .0004), (.0212, .0010), (.0238, .0014), (.0246, .0006), (.0252, -.0010), (.0266, -.0018), (.0270, -.0100)], M, 'steel2', 72)
    hd._ring(b, M, .0207, .0192, .0016, 'bronze', 64, z0=-.0014); [hd._block(b, M@Rz(a)@T((.0228, 0, .0013)), (.0010, .0022, .0010), 'dark', .0002) for a in range(0, 360, 10) if min(abs((a-t+180) % 360-180) for t in (90, 210, 330)) > 14]; L.append(b.make('breastplate_core_bezel', B, 32))
    b = hd.Buf(); hd._cyl(b, M, .0190, .0010, 'dark', 48, z0=-.0125); n = 9                                   # iris: nine leaves, each turned a little under the next
    for i in range(n):
        q = np.linspace(0, 1, 12); a0 = 2*pi*i/n; r = .0098+.0092*q; t = a0+1.05*q**.8; inn = np.stack([r*np.cos(t), r*np.sin(t)], -1); t2 = t+2*pi/n*1.35; out = np.stack([r*np.cos(t2), r*np.sin(t2)], -1); G = []
        for k, (h0, h1) in enumerate(((-.0052, -.0040), (-.0060, -.0048))): G.append(np.concatenate([inn+(out-inn)*s for s in np.linspace(0, 1, 6)[:, None, None]]).reshape(6, 12, 2)); G[-1] = np.concatenate([G[-1], np.broadcast_to((h0+(h1-h0)*(1-np.linspace(0, 1, 6)))[:, None, None], (6, 12, 1))], -1)
        w = lambda A: hd._xf(M, A.reshape(-1, 3)).reshape(A.shape); up, dn = G; b.grid(w(up), 'mech', flip=True); e = lambda A: np.concatenate([A[0, :-1], A[:-1, -1], A[-1, :0:-1], A[:0:-1, 0]]); b.grid(w(np.stack([e(up), e(dn)])), 'steel2', loop_u=True)
    hd._ring(b, M, .0102, .0091, .0022, 'bronze', 48, z0=-.0066); L.append(b.make('breastplate_core_iris', B, 30))
    b = hd.Buf()                                             # three clamps
    for a in (90, 210, 330):
        N = M@Rz(a-90); hd._block(b, N@T((0, .0232, .0022)), (.0088, .0074, .0046), 'steel2', .0010, (.84, .86)); hd._block(b, N@T((0, .0163, .0008)), (.0050, .0102, .0030), 'mech', .0008, (.8, .92)); hd._block(b, N@T((0, .0112, -.0014)), (.0034, .0034, .0052), 'steel2', .0008, (.8, .8)); hd._cyl(b, N@T((0, .0234, .0040)), .0017, .0014, 'bronze', 14); [hd._cyl(b, N@T((s*.0036, .0180, .0006))@Matrix.Rotation(-pi/2, 4, 'X'), .0007, .0050, 'blade', 8) for s in (-1, 1)]
    L.append(b.make('breastplate_core_clamps', B, 35)); b = hd.Buf(); hd._lathe(b, [(.0092, -.0115), (.0092, -.0078), (.0066, -.0046), (.0032, -.0034), (0, -.0034)], M@Rz(30), 'glow', 6); o = b.make('breastplate_core_gem', 'Core', 12); b = hd.Buf(); w = lambda r, z, k: tuple(M@Rz(30)@Vector((r*cos(k*pi/3), r*sin(k*pi/3), z)))        # fine cage on the edges of the stone
    for k in range(6):
        for q in ((w(.0066, -.0046, k), w(.0066, -.0046, k+1)), (w(.0092, -.0078, k), w(.0066, -.0046, k)), (w(.0032, -.0034, k), w(.0032, -.0034, k+1)), (w(.0066, -.0046, k), w(.0032, -.0034, k))): hd._sweep(b, np.linspace(*q, 3), hd._circle(.00042, 6), 'mech')
    return L+[o, b.make('breastplate_core_cage', 'Core', 40)]

# ------------------------------------------------------------------ gorget
def collar():
    """surface (angle, z) round the neck; stays off the body, rests on the breastplate in front"""
    q = np.arange(-180, 181, 3.); z = np.arange(1.650, 1.824, .004); r = np.linspace(.05, .29, 161); D = np.stack([np.sin(np.radians(q)), -np.cos(np.radians(q))], -1)
    P = np.empty((len(z), len(q), len(r), 3)); P[..., :2] = D[None, :, None]*r[None, None, :, None]; P[..., 1] += .008; P[..., 2] = z[:, None, None]; s = hd.sdf(P.reshape(-1, 3), ('torso', 'head')).reshape(P.shape[:3])
    off = np.interp(np.abs(q), [0, 45, 65, 90, 130, 180], [.0320, .0310, .020, .013, .013, .022])[None, :, None]; ins = s < off; i = np.minimum(len(r)-1-np.argmax(ins[..., ::-1], -1), len(r)-2); g = lambda k: np.take_along_axis(s, k[..., None], -1)[..., 0]; R = r[i]+(r[1]-r[0])*np.clip((off[..., 0]-g(i))/np.maximum(g(i+1)-g(i), 1e-6), 0, 1)
    cb = np.interp(np.abs(q), [0, 60, 90, 180], [.0985, .0975, .0990, .0960])[None]+np.maximum(0, 1.80-z)[:, None]*.06; k = .010; h = np.maximum(k-np.abs(R-cb), 0)/k; R = np.maximum(R, cb)+h*h*k*.25; R = np.minimum(R, np.interp(np.abs(q), [0, 58, 74, 108, 128, 180], [.165, .150, .1140, .1140, .150, .165])[None]); R = hd._blur(R[:, :-1], 1.2, 1.2); R = np.concatenate([R[:, -4:], R, R[:, :5]], 1)
    def f(a, y):
        b = np.abs(np.mod(a+180, 360)-180); s = np.clip((1.81-y)/.13, 0, 1); rr = hd._bl(R, (np.mod(a+180, 360))/3+4, (y-z[0])/.004)+(.0040+.0045*s)*np.maximum(0, 1-b/34)**1.7; x = np.radians(a); return np.stack([rr*np.sin(x), .008-rr*np.cos(x), y], -1)
    return hd.Surf(f, .5, .001, lambda a, s: np.stack([0*a, 0*a+.008, 0*a+1.75], -1), (20, 1.76))
def lame(a0, a1, tops, bots, tip=0.):
    """outline between two edges given as [(|angle|, z)]; smooth, with a pointed front of depth tip"""
    g = np.arange(-180, 181, 1.); sm = lambda L: hd._blur(np.interp(np.abs(g), *zip(*L))[None, :-1], 4, 0)[0]; A, C = sm(tops), sm(bots); at = lambda X, a: np.interp(np.mod(a+180, 360), g+180, np.append(X, X[0]))
    def O(u, v): a = a0+(a1-a0)*u; p = tip*np.maximum(0, 1-np.abs(np.mod(a+180, 360)-180)/24)**1.5; return np.stack([a, at(A, a)+(at(C, a)-p-at(A, a))*v], -1)
    return O
def gorget():
    S = collar(); L = []; add = lambda n, d, O, bone, mat, rim, ed='b', c=0, res=.0018, rel=(): (lambda F: (L.append(hd.plate('breastplate_'+n, F, bone, mat, th=.0028, rim_r=rim, rim_mat='bronze', edges=ed, corner=c, res=res)), F)[1])(hd.patch(S.lift(d), O, relief=rel))
    F0 = add('gorget0', 0, lame(-180, 180, [(0, 1.8050), (60, 1.811), (180, 1.812)], [(0, 1.771), (30, 1.774), (55, 1.784), (74, 1.8040), (112, 1.8050), (130, 1.788), (180, 1.772)], .004), 'Neck', 'steel2', .0021, 'tb')
    F1 = add('gorget1', .0043, lame(-84, 84, [(0, 1.7800), (30, 1.784), (55, 1.794), (84, 1.8075)], [(0, 1.735), (30, 1.7430), (55, 1.761), (72, 1.789), (84, 1.8000)], .007), B, 'steel2', .0021, 't', c=.004)
    F2 = add('gorget2', .0086, lame(-71, 71, [(0, 1.7440), (30, 1.752), (55, 1.7700), (71, 1.7930)], [(0, 1.6830), (20, 1.6900), (35, 1.702), (50, 1.7210), (62, 1.7480), (71, 1.7760)], .0130), B, 'steel2', .0031, 'tb', c=.006, rel=[hd.flute([(.5+q*x, .10), (.5+q*x*.93, .42), (.5+q*x*.80, .76)], .024, .0032, taper=.12) for x in (.15, .30) for q in (1, -1)])
    F3 = add('gorget3', .0043, lame(122, 238, [(122, 1.8010), (135, 1.796), (180, 1.780)], [(122, 1.7930), (134, 1.776), (155, 1.750), (180, 1.741)]), B, 'steel2', .0024, 'tb', c=.004)
    both = lambda q, y: [(x, y) for u in q for x in (u, 1-u)]
    L.append(hd.rivets('breastplate_gorget1_r', F1, both((.18, .33), .34), B, .0021)); L.append(hd.rivets('breastplate_gorget2_r', F2, both((.12, .27, .41), .22), B, .0023)); L.append(hd.bolts('breastplate_gorget_pivot', F2, both((.036,), .46), B, .0034)); L.append(hd.bolts('breastplate_gorget_pivot1', F1, both((.030,), .5), B, .0026)); L.append(hd.rivets('breastplate_gorget3_r', F3, both((.12, .36), .30), B, .0021))
    L.append(hd.rib('breastplate_gorget_crests', F2, [[(.5+q*x, .11), (.5+q*x*.93, .42), (.5+q*x*.80, .75)] for x in (.15, .30) for q in (1, -1)], B, .0011, 'bronze', taper=.2))
    L.append(hd.rib('breastplate_gorget_keel', F2, [(.5, .05), (.5, .5), (.5, .94)], B, .0019, 'steel2'))
    L.append(hd.rib('breastplate_gorget_wire', F2, [(u, .80) for u in np.concatenate([np.linspace(.10, .5, 40), np.linspace(.5, .90, 40)[1:]])], B, .0009, 'bronze', taper=.05)); return L
def build():
    hd.part('breastplate'); return plates()+core()+gorget()
if __name__ == '__main__' and 'preview' in sys.argv:
    V = dict(front=[((0, 0, 1.55), 1.75, 0, 2), ((0, 0, 1.53), 1.75, -35, 6), ((0, 0, 1.53), 1.75, 65, 6)], core=[((0, -.15, 1.61), .55, 0, 2), ((.08, -.13, 1.62), .8, 30, 10)], gorget=[((0, 0, 1.76), 1.0, 0, 5), ((0, 0, 1.76), 1.0, -50, 18), ((0, 0, 1.76), 1.0, 160, 18)], side=[((0, 0, 1.53), 1.75, 90, 2), ((.10, -.05, 1.42), 1.0, 50, 4), ((.11, .04, 1.77), .75, 125, 35)])
    k = [a for a in sys.argv if a in V]
    keep = []; once = lambda: keep or keep.extend(build()) or keep
    for a in k or ['front']: keep.clear(); hd.preview(once, 'breastplate' if a == 'front' else 'breastplate_'+a, views=V[a], w=640 if len(V[a]) == 3 else 900)
    if 'check' in sys.argv: hd.clearance([o for o in hd.bpy.data.collections['breastplate'].objects])
