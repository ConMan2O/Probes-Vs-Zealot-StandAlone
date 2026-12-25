"""Left shoulder (close layered spaulder on a servo pivot) and the cape clasp (engraved ring brooch on a baldric strap).
bl.sh parts/shoulder_l.py preview [close]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hd, numpy as np
from math import *
from mathutils import Matrix, Vector
from hd import V, SHO, step
P, C = 'Pauldron_L', 'Chest'; T = Matrix.Translation
CLASP = V((.087, -.235, 1.665)); FACE = hd._nrm(V((.20, -1, .10)))      # ring centre and the way it looks

# ---- spaulder: every plate turns round one axis (front-back through the joint). S(lam, phi): lam -90 front pole .. 90 back pole, phi 0 = up, 90 = outwards
def sph(off):
    """surface round the joint; off(lam, phi) = height over a smooth shoulder"""
    c = V(SHO)
    def f(l, p):
        a, b = np.radians(l), np.radians(p); r = .0835+.014*step(75, 125, p)*np.cos(a)**2+off(l, p); return c+np.stack([np.cos(a)*np.sin(b), np.sin(a), np.cos(a)*np.cos(b)], -1)*r[..., None]
    return hd.Surf(f, .4, .4, lambda l, p: c+0*f(l, p), (5, 20))
def point(k, q=1.5): return lambda e: k*(1-abs(e))**q
def main_off(l, p): w = np.cos(np.radians(l)); return .0215+.004*step(-10, -34, p)+w*(.017*step(12, 60, p)+.0050*step(44, 62, p))
FL = [[(.5+s*.42, .47), (.5+s*.31, .42-.06*i), (.5+s*.19, .36-.13*i), (.5+s*.085, .26-.20*i)] for s in (-1, 1) for i in (0, 1)]
def shell():
    F = hd.patch(sph(main_off), hd.box(-73, 73, -31, 49, bot=point(12), top=lambda e: -5*(1-abs(e))**2+13*abs(e)**3), keel=.0045, keel_w=.16,
                 relief=[hd.flute(c, .034, .0050, 'ridge', .16) for c in FL])
    vh = [(.215, .335, .56, .68), (.665, .785, .56, .68)]; L = [hd.plate('shoulder_l_main', F, P, 'steel', th=.0045, rim_r=.0044, rim_mat='bronze', corner=.014, holes=vh, res=.0020)]
    L += [hd.vent(f'shoulder_l_vent{i}', F, h, P, 4, 'steel2', .009, .0045) for i, h in enumerate(vh)]; L.append(hd.rib('shoulder_l_ribs', F, FL, P, .0015, 'steel2', lift=.0002))
    # crest: a machined strip along the keel, bolted down, with the only status light
    K = hd.patch(sph(lambda l, p: main_off(l, p)+.0020), hd.box(-8.5, 8.5, -24, 47, left=lambda e: 3.2*sin(pi*(e+1)/2), right=lambda e: -3.2*sin(pi*(e+1)/2), bot=point(7), top=point(-5)), keel=.0040, keel_w=1.0)
    L.append(hd.plate('shoulder_l_crest', K, P, 'steel2', th=.0045, rim='step', rim_r=.0012, corner=.005, cuts=dict(v=[.30, .72]), res=.0020)); L.append(hd.bolts('shoulder_l_crestb', K, [(x, y) for x in (.20, .80) for y in (.10, .90)], P, .0021)); L.append(hd.light('shoulder_l_light', K, (.27, .80), P, (.013, .0018), 90, .0002))
    L.append(hd.seam('shoulder_l_seam', F, [(.09, .80), (.22, .80), (.38, .835), (.5, .865), (.62, .835), (.78, .80), (.91, .80)], P, .0014))
    L.append(hd.rivets('shoulder_l_rv', F, [(x, y) for x, y in ((.10, .905), (.20, .90), (.80, .90), (.90, .905))], P, .0034)); return L, F
def lame(i, p0, p1, o0, o1, lam, pt):
    off = lambda l, p: (.45+.55*np.cos(np.radians(l)))*(o0+(o1-o0)*np.clip((p-p0)/(p1+pt-p0), 0, 1.2)**1.7)+(.010-.0022*i)*(1-np.cos(np.radians(l)))
    fl = [[(.5+s*.32, .60), (.5+s*.20, .585), (.5+s*.09, .56)] for s in (-1, 1)]
    F = hd.patch(sph(off), hd.box(-lam, lam, p0, p1, bot=point(pt), top=point(5)), keel=.0046, keel_w=.14, relief=[hd.flute(c, .017, .0032, 'round', .25) for c in fl])
    L = [hd.plate(f'shoulder_l_lame{i}', F, P, 'steel2' if i % 2 else 'steel', th=.0034, rim_r=.0034, rim_mat='bronze', edges='blr', corner=.007, res=.0022)]
    L.append(hd.seam(f'shoulder_l_lseam{i}', F, [(x, .835) for x in np.linspace(.13, .87, 13)], P, .0010))      # engraved line along the edge
    L.append(hd.seam(f'shoulder_l_slots{i}', F, [[(x-.022, .60), (x+.022, .60)] for x in (.115, .885)], P, .0034))     # the rivets slide in slots
    L.append(hd.rivets(f'shoulder_l_lrv{i}', F, [(x, .60) for x in (.115, .885)], P, .0030, lift=.0003)); return L, F
def servo(s):
    """pivot drum at the pole, s = -1 front, 1 back: stacked machined rings, gear teeth, hub, clevis"""
    M = hd.frame(V(SHO)+V((0, s*(.0935 if s < 0 else .0965), 0)), (0, s, 0), (0, 0, 1)); b = hd.Buf(); n = 30
    hd._lathe(b, [(0, -.004), (.029, -.004), (.031, -.002), (.031, .004), (.0285, .0055), (.0285, .010), (.0300, .0112), (.0300, .0165), (.0288, .0178), (.0225, .0178), (.0215, .0160), (.0140, .0160), (.0132, .0188), (.0118, .0200), (.0070, .0200), (.0064, .0180), (0, .0180)], M, 'mech', 56)
    for k in range(n): a = 2*pi*k/n; hd._block(b, M@T((.0302*cos(a), .0302*sin(a), .0076))@Matrix.Rotation(a, 4, 'Z'), (.0036, .0034, .0040), 'steel2', .0007)
    hd._ring(b, M, .0232, .0205, .0022, 'bronze', 56, z0=.0165)
    for k in range(6): a = 2*pi*(k+.5)/6; Q = M@T((.0178*cos(a), .0178*sin(a), .0154)); hd._cyl(b, Q, .0021, .0022, 'steel2', 6); 
    hd._lathe(b, [(.0050, .0202), (.0050, .0186), (0, .0186)], M, 'dark', 6)
    for k in range(48): a = 2*pi*k/48; hd._block(b, M@T((.0263*cos(a), .0263*sin(a), .0178))@Matrix.Rotation(a, 4, 'Z'), (.0032 if k % 4 else .0046, .0005, .0004), 'dark', .0001, segs=1)     # index marks
    return b.make(f'shoulder_l_servo{"f" if s < 0 else "b"}', P, 32)
def collar():
    """bearing ring round the upper arm, the last thing seen under the lames"""
    S = hd.wrap('upperarm', .0175, 10); F = hd.patch(S, hd.box(-30, 212, .060, .0815)); L = [hd.plate('shoulder_l_collar', F, 'UpperArm_L', 'mech', th=.0045, rim='step', rim_r=.0014, rim_mat='steel2', edges='tb', corner=.004, cuts=dict(u=list(np.linspace(.08, .92, 13))), res=.0024)]
    L.append(hd.bolts('shoulder_l_collarb', F, [(x, .5) for x in np.linspace(.115, .885, 12)], 'UpperArm_L', .0021)); return L, F

# ---- baldric and brooch
def baldric():
    S = hd.wrap('torso', .0300, 14); fr = [(46.5, 1.695, .031), (40, 1.662, .0345), (38, 1.625, .0355), (41, 1.578, .0425), (48.5, 1.532, .0385), (60, 1.492, .0305), (73, 1.468, .0320), (81, 1.462, .0335)]     # angle, z, height: over the pec skin of the breastplate, outside its shoulder strap
    top = hd.onto([(.140, .125, 1.715), (.150, .095, 1.760), (.156, .045, 1.795), (.160, -.010, 1.795), (.158, -.060, 1.762)], .021); A = [tuple(p) for p in top]+[tuple(S.lift(h-.0300)(a, z)) for a, z, h in fr]
    c = hd.curve(A)(np.linspace(0, 1, 60)); k = np.exp(-.5*(np.arange(-6, 7)/2.6)**2); k /= k.sum(); sm = lambda X: np.stack([np.convolve(np.pad(X[:, i], 6, 'reflect', reflect_type='odd'), k, 'valid') for i in range(3)], -1); c = sm(c)
    e = 2e-3; N = hd._nrm(sm(hd._nrm(np.stack([hd.sdf(c+V(d)*e)-hd.sdf(c-V(d)*e) for d in np.eye(3)], -1)))); t = hd._nrm(np.gradient(c, axis=0)); N = hd._nrm(N-t*(N*t).sum(-1, keepdims=True)); s = np.cross(t, N); w = .026
    F = hd.net(np.stack([c+s*w*q-N*(.0012*(2*q)**2) for q in (-.5, -.25, 0, .25, .5)]), tuple(c[30]-N[30]*.1)); return F, c
def on(F, u, turn=0, lift=0): return F.frame(u, .5, turn, lift)
def engraved_ring(M, r0, r1, h, turns=11):
    """ring whose face carries a cut ornament: two strands that wind round each other over a bronze ground, between two beads"""
    n = 1320; a = np.linspace(0, 2*pi, n, endpoint=False); q = np.linspace(-1, 1, 49); mid, hw = (r0+r1)/2, (r1-r0)/2*.84; c = h*.30; A, Q = np.meshgrid(a, q); k = turns; e = np.zeros_like(A)
    slope = k*.50*np.cos(k*A)*hw/mid; w = .17*np.sqrt(1+slope**2); d1, d2 = np.abs(Q-.50*np.sin(k*A))/w, np.abs(Q+.50*np.sin(k*A))/w; top1 = np.cos(k*A) > 0
    r = lambda d: np.sqrt(np.clip(1-d*d, 0, 1)); g = np.exp(-(np.where(top1, d1, d2)-1.15)**2/.05); s1, s2 = r(d1), r(d2); over, under = np.where(top1, s1, s2), np.where(top1, s2, s1); st = np.maximum(over, under*(1-g)*(np.where(top1, d1, d2) > 1))
    dots = sum(np.clip(1-np.hypot((np.angle(np.exp(1j*(A*k-pi*m-pi/2))))/k*mid/hw, Q)/.15, 0, 1)**.5 for m in (0, 1)); bead = np.clip(1-((np.abs(Q)-.90)/.085)**2, 0, 1)**.5; hgt = np.maximum(np.maximum(st*.9, bead), dots*.6)
    b = hd.Buf(); R = mid+Q*hw; G = np.stack([R*np.cos(A), R*np.sin(A), h-.0011+.0012*hgt], -1); idx = np.arange(A.size).reshape(A.shape); nx = np.roll(idx, -1, 1); f = np.stack([idx[:-1], nx[:-1], nx[1:], idx[1:]], -1); mi = (np.maximum(hgt[:-1], hgt[1:]) < .12).astype(int)
    b.add(hd._xf(M, G.reshape(-1, 3)), f.reshape(-1, 4), (mi.reshape(-1), ['mech', 'bronze']), np.stack([A*mid, R], -1).reshape(-1, 2), True)
    pr = [(mid+hw, h-.0011), (r1-c*.3, h-c*.25), (r1, h-c), (r1, h*.10), (r1-h*.2, -h*.25), (mid, -h*.42), (r0+h*.2, -h*.25), (r0, h*.10), (r0, h-c), (r0+c*.3, h-c*.25), (mid-hw, h-.0011)][::-1]; hd._lathe(b, pr, M, 'mech', 160); return b
def clasp(F):
    M = hd.frame(CLASP, FACE, (1, 0, 0)); L = []; Rz = lambda a: Matrix.Rotation(a, 4, 'Z'); r0, r1 = .0325, .0450
    b = engraved_ring(M, r0, r1, .0066)
    for a in (0, pi/2, pi, 3*pi/2):                         # ferrules clamped over the ring
        if a == pi: continue
        Q = M@Rz(a+radians(28))@T(((r0+r1)/2, 0, .0010)); hd._block(b, Q, (.0154, .0080, .0136), 'steel2', .0032, (.94, .9), 4); [hd._block(b, Q@T((0, y, 0)), (.0162, .0016, .0144), 'bronze', .0007, (.95, 1), 3) for y in (-.0036, 0, .0036)]
    L.append(b.make('shoulder_l_ring', C, 40))
    # pin: hinge knuckle on the ring, flattened leaf blade across the ring, tip past the far side
    b = hd.Buf(); W = M@Rz(radians(28)); X = np.linspace(.047, -.057, 70); s = np.clip((.047-X)/.104, 0, 1); z = .0082+.0050*np.sin(np.pi*np.clip(s, 0, 1))-.0025*s**3; wd = np.interp(s, [0, .12, .2, .38, .62, .9, 1], [.0034, .0034, .0023, .0033, .0026, .0017, .0003]); pts = np.stack([X, 0*X, z], -1)
    up = np.repeat(V((0, 0, 1.))[None], len(X), 0); pr = [(1, 0), (.72, .30), (.13, .66), (0, .70), (-.13, .66), (-.72, .30), (-1, 0), (-.7, -.45), (.7, -.45)]; g = hd.Buf(); hd._sweep(g, pts, pr, 'mech', up, wd); m3 = np.array(W)
    o = g.make('shoulder_l_pin', C, 28); c = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', c); o.data.vertices.foreach_set('co', hd._xf(W, c.reshape(-1, 3)).ravel()); o.data.update(); L.append(o)
    Ry = Matrix.Rotation(-pi/2, 4, 'X'); [hd._cyl(b, W@T((.0400, y, .0094))@Ry, .0046, .0036, m, 24, .0009) for y, m in ((-.0082, 'steel2'), (-.0018, 'mech'), (.0046, 'steel2'))]; hd._cyl(b, W@T((.0400, -.0092, .0094))@Ry, .0021, .0184, 'bronze', 14)
    for x in (.026, .021): hd._block(b, W@T((x, 0, .0082+.0050*sin(pi*(.047-x)/.104))), (.0018, .0074, .0052), 'bronze', .0008)
    # carrier behind the ring: hub, three curved spokes, turned stem, foot on the strap
    hd._lathe(b, [(0, -.018), (.0170, -.018), (.0190, -.0160), (.0190, -.0100), (.0176, -.0086), (.0150, -.0086), (.0146, -.0096), (.0118, -.0096), (.0112, -.0066), (.0096, -.0050), (0, -.0040)], M, 'mech', 48); hd._ring(b, M, .0178, .0150, .0014, 'bronze', 48, z0=-.0090); [hd._block(b, M@Rz(2*pi*i/16)@T((.0132, 0, -.0092)), (.0022, .0012, .0016), 'steel2', .0003) for i in range(16)]
    for k in range(3):
        a = radians(28+60+120*k); q = np.linspace(0, 1, 14)[:, None]; A, D, E = V((.016, 0, -.0135)), V((.028, 0, -.0165)), V((.0388, 0, -.0030)); p = A*(1-q)**2+2*D*q*(1-q)+E*q*q; hd._sweep(b, hd._xf(M@Rz(a), p), hd._circle(.0030, 12, 1.25, .8), 'steel2', np.repeat(V(M.to_3x3()@Vector((0, 0, 1)))[None], 14, 0))
    u = U_CLASP; B = on(F, u, 0, .0030); p0 = V(B.translation); n0 = V(B.to_3x3()@Vector((0, 0, 1))); p1 = CLASP-FACE*.016; ln = np.linalg.norm(p1-p0); q = np.linspace(0, 1, 60)[:, None]; Z = ((1-q)**3)*(p0-n0*.002)+3*q*(1-q)**2*(p0+n0*ln*.40)+3*q*q*(1-q)*(p1-FACE*ln*.40)+q**3*p1
    q = q[:, 0]; r = np.interp(q, [0, .05, .14, .35, .75, .92, 1], [.0165, .0160, .0120, .0088, .0082, .0100, .0130]); r = hd._blur(np.repeat(r[:, None], 3, 1), 0, 2)[:, 1]; cr = V(B.to_3x3()@Vector((0, 1, 0))); up = np.repeat(hd._nrm(np.cross(cr, FACE))[None], len(Z), 0)
    pr = np.array([(1, 0), (.86, .24), (.42, .34), (.30, .34), (.24, .24), (-.24, .24), (-.30, .34), (-.42, .34), (-.86, .24)]); pr = np.concatenate([pr, -pr]); hd._sweep(b, Z, pr*(1, 1.25), 'steel2', up, r); L.append(b.make('shoulder_l_arm', C, 30))
    L.append(hd.tube('shoulder_l_armline', Z[4:-3]+up[4:-3]*(r[4:-3, None]*.34), .0019, C, 'rubber', 10)); b = hd.Buf()
    for i in (17, 44): tz = Z[i+1]-Z[i-1]; hd._sweep(b, Z[i-2:i+3], pr*(1.10, 1.45), 'bronze', up[i-2:i+3], r[i-2:i+3])
    L.append(b.make('shoulder_l_armbands', C, 35))
    # saddle plate on the strap, riveted
    G = on(F, u, 0, .0030); Ls = float(np.linalg.norm(np.diff(F(np.linspace(0, 1, 200), .5), axis=0), axis=1).sum()); d = .027/Ls
    A = hd.patch(F.lift(.0064), hd.box(u-d, u+d, -.20, 1.20, left=lambda e: d*.22*e*e, right=lambda e: -d*.22*e*e)); L.append(hd.plate('shoulder_l_saddle', A, C, 'steel2', th=.0032, rim='step', rim_r=.0013, corner=.005, res=.0014)); L.append(hd.seam('shoulder_l_saddleline', A, [[(.30, .16), (.30, .84)], [(.70, .16), (.70, .84)]], C, .0010))
    b = hd.Buf()
    for x in (-.021, .021):
        for y in (-.0112, .0112): Q = G@T((x*.88, y, .0030)); hd._ring(b, Q, .0036, .0020, .0010, 'bronze', 18); hd._lathe(b, [(.0025, 0), (.0025, .0010), (.0020, .0021), (.0010, .0027), (0, .0028)], Q, 'steel2', 16)
    L.append(b.make('shoulder_l_saddlerv', C, 40)); return L
U_CLASP = .5
def build():
    global U_CLASP
    hd.part('shoulder_l'); L, F = shell()
    for a in ((1, 40, 70, .0265, .0410, 74, 11), (2, 63, 91, .0255, .0395, 74.5, 11), (3, 84, 107, .0250, .0410, 75, 11)): L += lame(*a)[0]
    L += [servo(-1), servo(1)]; K, FC = collar(); L += K; c = V(SHO)
    A = lambda a, t, l: tuple(hd.wrap('upperarm', l, 4)(a, t))
    L.append(hd.cable('shoulder_l_loom', [tuple(c+(-.030, -.099, .022)), tuple(c+(-.041, -.102, -.006)), tuple(c+(-.034, -.098, -.034)), tuple((V(A(-50, .060, .020))+c+(-.024, -.090, -.055))/2), A(-46, .092, .0125), A(-42, .125, .009)], P, 5, .0021, .0038, (.12, .56), seed=31, ends=False))
    B, cc = baldric(); L.append(hd.strap('shoulder_l_strap', B, [(0, .5), (1, .5)], C, .026, .0034, buckle=.70, holes=4)); U_CLASP = float(np.argmin(np.linalg.norm(cc-V((.097, -.135, 1.640)), axis=1)))/(len(cc)-1)
    L += clasp(B); ends = hd.Buf()
    for u in (.018, .982): G = on(B, u, 0, .0030); hd._block(ends, G, (.022, .031, .0034), 'steel2', .0011, (.92, .95)); [(hd._ring(ends, G@T((0, y, .0014)), .0040, .0022, .0010, 'bronze', 18), hd._lathe(ends, [(.0028, 0), (.0028, .0012), (.0020, .0026), (0, .0032)], G@T((0, y, .0014)), 'steel2', 16)) for y in (-.0085, .0085)]
    L.append(ends.make('shoulder_l_ends', C, 35)); return L
if __name__ == '__main__' and 'preview' in sys.argv:
    a = sys.argv; full = 'full' in a
    v = ['three', ((.20, 0, 1.62), 1.9, 0, 6), ((.24, 0, 1.66), 1.3, 40, 12), ((.27, 0, 1.66), 1.3, 90, 10)] if not full else [((.27, 0, 1.68), .9, 10, 6), ((.10, -.2, 1.65), .62, -8, 4), ((.13, -.16, 1.62), .9, 55, 6), ((.24, .05, 1.68), 1.2, 150, 18)]
    hd.preview(lambda: (lambda o: (hd.clearance(o), o)[1])(build()), 'shoulder_l' if not full else 'shoulder_l_close', views=v, w=520, samples=40)
