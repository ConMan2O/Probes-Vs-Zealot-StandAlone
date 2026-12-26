"""Between waist and knee: machine belt with its buckle and clamp hose, two turns of red rope with a flat knot and two tassels, skirt armour in eight panels,
heavy wool trousers (sculpted folds), and the second sword in its scabbard.
bl.sh parts/hakama.py preview [front] [belt] [skirt] [zoom] [saya] [back] [cloth] [rts] [bend] [check]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from okit import *
from okit import _lacquer, _weave, _strand
import bmesh
HERE = os.path.dirname(os.path.abspath(__file__)); I = np.interp; sm = hd.step
# own recipes: iron with ox-blood lacquer left in patches; worn red-brown leather over metal
_M = lambda *a: (lambda N, co: hd._metal(N, co, *a))
def _dull(f, spec):
    def g(N, co): d = f(N, co); d['spec'] = spec; return d
    return g
def _grain(f, red, dark, amt):
    """rubbed streaks down the lames: ox-blood showing through the black, bare scratches, dirt between"""
    def g(N, co):
        d = f(N, co); s_ = N.noise(N.vm('MULTIPLY', co, (240, 240, 13)), 1., 5, .65); q = N.noise(N.vm('MULTIPLY', co, (70, 70, 9)), 1., 5, .7); fine = N.noise(N.vm('MULTIPLY', co, (700, 700, 40)), 1., 3, .6); lin = hd._lin
        c = N.mix(N.mul(N.ramp(q, .50, .66), amt), d['color'], lin(red)); c = N.vm('SCALE', c, scale=N.ramp(s_, .30, .70, .48, 1.35)); c = N.mix(N.mul(N.ramp(fine, .62, .74), .35), c, lin(dark))
        d['color'] = c; d['height'] = N.add(d['height'], N.add(N.mul(s_, .8), N.mul(fine, .3))); d['rough'] = .86; d['metal'] = 0.; return d
    return g
def _wool(N, co):
    """thick napped wool: the weave of okit under a crinkled nap of 3 to 5 mm, no shine"""
    d = _weave('121214', '1a1a1d', '2c2c30', '1a1816')(N, co); a = N.noise(co, 210., 4, .62, .6); b_ = N.noise(co, 620., 3, .6); k = N.ramp(N.add(N.mul(a, .75), N.mul(b_, .25)), .36, .62, .60, 1.28); d['color'] = N.vm('SCALE', d['color'], scale=k); d['height'] = N.add(N.mul(d['height'], .35), N.add(N.mul(a, 1.5), N.mul(b_, .4))); d['dist'] = .0020; d['spec'] = .05; d['rough'] = 1.; return d
hd.RECIPE.update(woolh=_wool, ropeh=_strand('571b1b', '3c1213', '170909'), lamei=_grain(_dull(_lacquer('242323', '151414', '5c544e', .72, .0), .10), '34181a', '504b48', .35), lamem=_grain(_dull(_lacquer('321516', '181313', '5f524b', .70, .0), .11), '461b19', '54463f', .60), lamer=_grain(_dull(_lacquer('461716', '2a0e0f', '80604f', .66, .0), .14), '521e1b', '6e4c42', .55), hide=_dull(_lacquer('151211', '0d0b0b', '3c322c', .74, .0), .18),
 sayar=_dull(_lacquer('430e12', '24080b', '7a5c52', .52, .0), .28), slatr=_grain(_dull(_lacquer('3c1715', '260d0c', '3c1715', .70, .0), .12), '4a1f1a', '3a1a16', .5), slatk=_dull(_lacquer('171413', '0f0d0d', '1b1716', .74, .0), .10),
 thighp=_M('1d1f22', '4d5258', .52, .8, 1.0, ('2a1712', .35), .4), clipd=_M('201e1d', '55504b', .58, .7, 1.2, ('40261a', .5), .3), clipr=_M('2a1e18', '5a4536', .58, .7, 1.2, ('2a160c', .6), .3), buck=_M('74777c', 'c4c8cc', .50, .9, .85, ('3a2217', .22), .5), brz=_M('3c3228', '917a5e', .46, .9, 1.2, ('1e130c', .5), .4))

# ------------------------------------------------------------------ helpers
SK = [(1.215, .184, .158), (1.150, .196, .174), (1.080, .208, .192), (.970, .224, .215), (.880, .235, .230), (.780, .245, .243), (.730, .250, .248)]
S0 = hd.loft(SK, (0, .006, 0), (0, .006, 1))
def P_(a, z, l=0.): a, z = np.broadcast_arrays(V(a), V(z)); return S0(a, z)+S0.n(a, z)*np.asarray(l+0*a)[..., None]
def swell(b, P, segs, up=None, n=20, fx=1., fy=1.):
    """lathe along a path: segs = [(material, [(metres along, radius), ...]), ...]; every piece is closed"""
    P = V(P); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); T_, S, N = hd._frames(P, None if up is None else np.tile(V(up), (len(P), 1))); at = lambda X, s: np.stack([np.interp(s, L, X[:, k]) for k in range(3)], -1); a = np.linspace(0, 2*pi, n, endpoint=False)
    for m, pr in segs:
        s, r = V(pr).T; D = [s[0]]; R_ = [r[0]]                    # long pieces get intermediate rings so that they follow the bend
        for i in range(1, len(s)): k = max(1, int((s[i]-s[i-1])/.006)); q = np.arange(1, k+1)/k; D += list(s[i-1]+(s[i]-s[i-1])*q); R_ += list(r[i-1]+(r[i]-r[i-1])*q)
        D, R_ = V(D), V(R_); C, X, Y = at(P, D), _nrm(at(S, D)), _nrm(at(N, D)); G = C[:, None]+(X[:, None]*(np.cos(a)*fx)[None, :, None]+Y[:, None]*(np.sin(a)*fy)[None, :, None])*R_[:, None, None]; G = np.concatenate([C[None, :1].repeat(n, 1), G, C[None, -1:].repeat(n, 1)]); uv = np.stack(np.broadcast_arrays((a*R_.max())[None], np.concatenate([[D[0]], D, [D[-1]]])[:, None]), -1); b.grid(G, m, uv, loop_u=True)
def ringp(s0, s1, r, c=.0015): return [(s0, r-c), (s0+c, r), (s1-c, r), (s1, r-c)]
def loops(b, M, L, mat, close=True):
    """stack of chamfered rectangles (w, h, chamfer, z)"""
    G = []
    for w, h, c, z in L: x, y = w/2, h/2; G.append([(x-c, -y, z), (x, -y+c, z), (x, y-c, z), (x-c, y, z), (-x+c, y, z), (-x, y-c, z), (-x, -y+c, z), (-x+c, -y, z)])
    G = V(G); G = np.concatenate([G[:1]*(0, 0, 1), G, G[-1:]*(0, 0, 1)]) if close else G; b.grid(hd._xf(M, G.reshape(-1, 3)).reshape(G.shape), mat, G[..., :2]+G[..., 2:], loop_u=True)
def slab(b, F, u0, u1, v0, v1, h, th, mat, bev=.0012, nu=3, nv=8, skew=0., notch=0.):
    """closed lame on a surface F(u, v, height): bevelled rim, slightly domed; h = fn(v 0..1)"""
    W = max(np.linalg.norm(F(V([u1]), V([.5*(v0+v1)]), V([0.]))-F(V([u0]), V([.5*(v0+v1)]), V([0.]))), 1e-4); H = max(np.linalg.norm(F(V([u0]), V([v1]), V([0.]))-F(V([u0]), V([v0]), V([0.]))), 1e-4); e, f = bev/W, bev/H
    x = np.concatenate([[0, 0, e], np.linspace(e, 1-e, nu+2)[1:-1], [1-e, 1, 1]]); y = np.concatenate([[0, 0, f], np.linspace(f, 1-f, nv+2)[1:-1], [1-f, 1, 1]]); X, Y = np.meshgrid(x, y); i, j = np.meshgrid(np.arange(len(x)), np.arange(len(y))); m, n = len(y), len(x)
    d = np.minimum(np.minimum(i, n-1-i), np.minimum(j, m-1-j)); z = np.where(d == 0, -th, np.where(d == 1, -bev, 0.))+.0006*(1-(2*X-1)**2)*(d > 1); c = notch/H*np.clip(1-np.minimum(X, 1-X)*W/.004, 0, 1); Y2 = Y-c*np.clip((Y-.5)*2, 0, 1); q = lambda X, Y, z: F(u0+(u1-u0)*X+skew*(Y-.5), v0+(v1-v0)*Y, z+h(Y))
    G = q(X, Y2, z); uv = np.stack([X*W, Y*H], -1); b.grid(G, mat, uv, flip=True); B = q(X, Y2, np.full(X.shape, -th)); b.grid(B, mat, uv, flip=False)

# ------------------------------------------------------------------ trousers
#        z, centre x y, half width x y of the left leg
SEC = V([(1.175, .092, .002, .084, .116), (1.08, .100, .002, .089, .121), (.95, .111, -.006, .093, .123), (.80, .122, -.012, .099, .126), (.70, .130, -.016, .103, .128), (.625, .134, -.019, .103, .126), (.40, .136, -.020, .100, .122)])
# valleys of the cloth: [(degrees round the leg, 0 = front, 90 = outside; height along the cloth, depth)], width. Below .50 the cloth turns under, .40 is the gather on the shin
VAL = [([(-9, 1.12, .010), (-6, .90, .022), (4, .70, .030), (14, .58, .020), (20, .47, .012)], .024), ([(20, 1.12, .010), (25, .92, .018), (39, .74, .032), (50, .62, .030), (47, .54, .022), (38, .47, .014)], .026),
 ([(42, 1.10, .010), (50, .88, .022), (66, .72, .026), (74, .60, .014)], .022), ([(46, .530, .010), (64, .555, .018), (84, .610, .015), (100, .680, .004)], .021), ([(-30, 1.12, .010), (-31, .90, .024), (-26, .72, .030), (-13, .58, .024), (2, .49, .014)], .026),
 ([(6, .800, .003), (14, .690, .012), (28, .600, .016), (34, .52, .010)], .014), ([(72, 1.12, .010), (80, .92, .018), (94, .76, .026), (100, .60, .026), (96, .49, .014)], .024), ([(100, 1.12, .010), (110, .90, .022), (122, .72, .030), (124, .57, .022), (118, .46, .012)], .026),
 ([(128, 1.12, .010), (138, .92, .018), (147, .74, .026), (144, .58, .026), (138, .47, .012)], .024), ([(152, 1.12, .010), (160, .90, .022), (168, .72, .030), (164, .56, .020)], .026), ([(176, 1.12, .010), (182, .92, .020), (190, .70, .028), (184, .54, .022), (176, .45, .012)], .024),
 ([(200, 1.12, .010), (205, .88, .022), (212, .70, .028), (206, .55, .018)], .026), ([(-128, 1.10, .008), (-124, .85, .012), (-116, .66, .018), (-112, .50, .016)], .024), ([(-96, .80, .004), (-92, .66, .012), (-90, .52, .014)], .022), ([(-66, 1.10, .008), (-62, .86, .016), (-60, .68, .026), (-46, .54, .022), (-30, .46, .012)], .024),
 ([(-48, .82, .004), (-44, .70, .014), (-34, .60, .012)], .013), ([(120, .620, .004), (134, .575, .018), (156, .560, .020), (176, .590, .006)], .016), ([(-84, .60, .004), (-64, .550, .016), (-40, .520, .018), (-18, .525, .006)], .015)]
def leg_cloth(na=330, ns=230):
    """outer skin of the left leg, rows waist -> gather; second value: height along the cloth"""
    f = lambda v, p=2.25: np.sign(v)*np.abs(v)**(2/p); sec = lambda z: [I(z, SEC[::-1, 0], SEC[::-1, k]) for k in range(1, 5)]
    q = np.linspace(0, 2*pi, 2001); L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(.166*f(np.sin(q))), np.diff(.22*f(np.cos(q)))))]); a = np.interp(np.linspace(0, L[-1], na+1)[:-1], L, q); Y = np.linspace(1.175, .40, ns)[:, None]; A = np.broadcast_to(a, (ns, na)); d = np.degrees(A); bump = lambda c, w: np.exp(-(((d-c+180) % 360-180)/w)**2)
    zw = .635-.015*bump(270, 60)+.006*bump(30, 40); D = .030+.012*bump(-75, 45)-.006*bump(28, 32)+.008*bump(105, 40)+.012*bump(180, 45)              # height of the widest place, depth of the bag under it
    t = np.clip((zw-Y)/(zw-.40), 0, 1); z = np.where(t > 0, zw, Y); cx, cy, rx, ry = sec(z); X = np.stack([cx+rx*f(np.sin(A)), cy-ry*f(np.cos(A)), z], -1); ring = np.stack([.137+.074*np.sin(A), -.022-.074*np.cos(A), .552+.018*np.cos(A)], -1); ph = pi*t; k = (1-np.cos(ph))/2; P = X*(1-k)[..., None]+ring*k[..., None]; P[..., 2] -= D*np.sin(ph)
    # base normal, then the folds are pressed in along it
    def nrm(P): n = np.cross(np.gradient(P, axis=0), np.roll(P, -1, 1)-np.roll(P, 1, 1)); n = _nrm(n); return n if (n[ns//3]*(P[ns//3]-P[ns//3].mean(0))).sum() > 0 else -n
    N = nrm(P); h = np.zeros((ns, na)); U = d*.0034
    rng = np.random.default_rng(12); extra = []
    for i in range(26):                                      # small creases between the big folds, mostly over the bag
        x, y = i*360/26+rng.uniform(-6, 6), rng.uniform(.58, .74); l = rng.uniform(.05, .10); g_ = rng.uniform(-90, 90); extra.append(([(x-g_*l, y+l, .001), (x, y, rng.uniform(.006, .011)), (x+g_*l*.7, y-l, .001)], rng.uniform(.008, .013)))
    for pts, w in [(p_, w_*.86) for p_, w_ in VAL]+extra:
        c = hd.curve([(x*.0034, y) for x, y, _ in pts])(np.linspace(0, 1, 60)); dep = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, len(pts)), [p[2] for p in pts]); best = np.full(h.shape, 9.); sd = np.zeros(h.shape); de = np.zeros(h.shape); en = np.zeros(h.shape)
        for i in range(59):
            e = c[i+1]-c[i]; l = e@e; dx = (U-c[i, 0]+.612) % 1.224-.612; dy = Y-c[i, 1]; s = np.clip((dx*e[0]+dy*e[1])/l, 0, 1); qx, qy = dx-s*e[0], dy-s*e[1]; r = np.hypot(qx, qy); m = r < best; best = np.where(m, r, best); sd = np.where(m, np.sign(qx*e[1]-qy*e[0]), sd); de = np.where(m, dep[i]+(dep[i+1]-dep[i])*s, de)
        g = best/(w*np.where(sd > 0, 1.35, .80)); h += de*(-1.18*np.exp(-np.sqrt(g*g+.03)**1.25*1.15)+.42*np.exp(-((g-1.75)/.85)**2))
    u = np.radians(d); gather = 1-sm(.42, .56, Y); h += gather*(.0060*np.sin(17*u+1.3*np.sin(3*u)+2*Y)+.0035*np.sin(29*u+1.+2*np.sin(2*u))); wv = np.sin(7*u+31*Y+2*np.sin(3*u))*np.sin(5*u-23*Y+1.7*np.sin(2*u+9*Y)); h += .0030*wv*(1-sm(.75, 1.05, Y))+.0012*np.sin(19*u+61*Y+3*np.sin(4*u-20*Y))*np.sin(11*u-47*Y)*(1-sm(.65, .95, Y))
    h *= .58*np.clip((1.175-Y)/.10, .15, 1)*np.clip((Y-.40)/.03, 0, 1); P = P+N*h[..., None]
    for _ in range(3): Q = (np.roll(P, 1, 1)+np.roll(P, -1, 1)+2*P)/4; Q[1:-1] = (Q[:-2]+Q[2:]+2*Q[1:-1])/4; P[1:-1] = Q[1:-1]
    lim = .004; P[..., 0] = np.where(P[..., 0] < lim+.012, lim+.012*np.exp((P[..., 0]-lim-.012)/.012), P[..., 0]); return P, np.broadcast_to(Y, (ns, na)), a, nrm(P)
def trousers():
    G, Y, a, N = leg_cloth(); m, n = G.shape[:2]; P = G
    lu = np.linalg.norm(np.diff(P[m//2], axis=0), axis=1).sum(); lv = np.linalg.norm(np.diff(P[:, 0], axis=0), axis=1).sum(); q = np.linspace(0, 1, m)[:, None]; UV = np.stack(np.broadcast_arrays(np.arange(n)[None]/n*lu, q*lv), -1); In = G-N*.0045
    A = np.concatenate([G, In[::-1], G[:1]]); U2 = np.concatenate([UV, UV[::-1], UV[:1]]); b = hd.Buf(); b.grid(A, 'woolh', U2, loop_u=True, flip=False); o = b.make('hakama_cloth', 'Thigh_L', 180, 1e-7)
    # weights: by the place on the cloth (row) and the side of the leg
    p = co(o); from mathutils.kdtree import KDTree; R_ = G.reshape(-1, 3); kd = KDTree(len(R_)+len(R_)); W0 = np.concatenate([R_, In.reshape(-1, 3)]); [kd.insert(x, i) for i, x in enumerate(W0)]; kd.balance(); ix = np.array([kd.find(x)[1] for x in p]) % len(R_)
    y = Y.reshape(-1)[ix]; ang = a[ix % n]; z = p[:, 2]; mid = np.exp(-(np.clip(p[:, 0], 0, 1)/.055)**2); hip = np.maximum(sm(.90, 1.12, z), mid*sm(.84, .93, z)); hem = (1-sm(.405, .475, y))*(1-.5*np.clip(np.cos(ang), 0, 1)**2); lo = 1-sm(.60, .80, y); W = {'Hips': hip, 'Shin_L': hem*(1-hip), 'Thigh_L': (1-hip)*(1-hem)*(1-np.minimum(lo, 1))}
    dr = np.stack([np.sin(ang), -np.cos(ang)], -1); k = {q: np.clip(dr@np.array(v), 0, 1)**2 for q, v in (('F', (0, -1)), ('O', (1, 0)), ('B', (0, 1)), ('I', (-1, 0)))}
    for q in k: W[f'Hak{q}_L'] = (1-hip)*(1-hem)*lo*k[q]
    t = sum(W.values()); W['Thigh_L'] = W['Thigh_L']+np.maximum(1-t, 0); return hd.mirror([group(o, W)])

# ------------------------------------------------------------------ skirt armour
PANEL = dict(  # left edge angle top, bottom; right edge top, bottom; row limits; wide lames; bone side; layer. The odd panels lie over their neighbours, wide laps keep the bell closed when the legs spread
    F=(-21.5, -19.5, 21.5, 19.5, (1.190, 1.130, 1.055, .980, .905, .826, .745), 5, '', .0135), A=(13., 8.5, 75., 77., (1.190, 1.134, 1.064, .993, .922, .848, .774), 9, '_L', 0.), S=(58., 57., 121., 122., (1.190, 1.136, 1.068, .999, .930, .858, .786), 9, '_L', .0135),
    C=(104., 102.5, 167., 171.5, (1.190, 1.134, 1.064, .993, .922, .848, .774), 9, '_L', 0.), B=(157., 159., 203., 201., (1.190, 1.130, 1.055, .980, .905, .828, .750), 5, '', .0135))
HEM = .82                                                            # the armour skirt ends well above the knee
PANEL = {k: (*v[:4], tuple(1.19-(1.19-z)*HEM for z in v[4]), *v[5:]) for k, v in PANEL.items()}
def panels():
    L = []
    for nm, (a0, a1, b0, b1, Z, n, sfx, lay) in PANEL.items():
        rng = np.random.default_rng(dict(F=3, A=5, S=7, C=11, B=13)[nm]); zt, zb = Z[0], Z[-1]
        def F(u, v, h):                                      # u across the panel, v = world height, h = height over the backing
            t = np.clip((zt-v)/(zt-zb), 0, 1.05); a = (a0+(a1-a0)*t)*(1-u)+(b0+(b1-b0)*t)*u; return P_(a, v, .0065+lay*np.clip((1.215-v)/.10, .35, 1)+h)
        T0 = Matrix.Identity(4); back = hd.Buf(); slab(back, F, .004, .996, zt+.004, zb+.010, lambda y: -.0035+0*y, .0035, 'lamei', .001, 24, 46); lam, bnd, clip = hd.Buf(), hd.Buf(), hd.Buf(); pit = 1/n
        out = lambda x: -.0010+.0095*np.clip(x, 0, 1)**1.3    # each row leans out over the next one
        nr = len(Z)-1
        for i in range(nr):
            top, bot = Z[i]+(.012 if i else 0), Z[i+1]; last = i >= nr-2; pred = (.06, .12, .10, .16)[i] if not last else 1
            for k in range(n):
                c = (k+.5)*pit; w = pit*(.66 if last else .71); m = 'lamer' if last else ('lamem' if rng.random() < pred else 'lamei'); d = rng.uniform(-.0014, .0014); r = rng.uniform(-.0005, .0005); sk = rng.uniform(-.004, .004)*pit*5
                slab(lam, F, c-w/2, c+w/2, top, bot+d, lambda y, r=r: out(y)+r, .0042, m, .0012, 3, 8, sk, .0012)
                if k < n-1: g_ = c+pit/2; w2 = pit*(.29 if last else .245); slab(lam, F, g_-w2/2, g_+w2/2, top, bot+.0035+rng.uniform(0, .002), lambda y: out(y)-.0042, .0024, 'slatr' if last else 'slatk', .0008, 1, 6)
        for i in range(nr-1):
            zb_ = Z[i+1]; low = i >= nr-3; red = True; hb = .0070 if not low else .0082; zc = zb_+(.0050 if not low else -.0050); lift = .0128
            slab(bnd, F, -.006, 1.006, zc+hb, zc-hb, lambda y: lift+0*y, .0036, 'lamer' if low else 'lamem', .0010, 30, 1)
            for k in range(n):
                if (k+i) % 2 and i < nr-2 and n > 5 or rng.random() < .12: continue
                c = (k+.5)*pit+(0 if low else rng.uniform(-.18, .18)*pit); long = 1. if low else rng.uniform(.70, .95); mt = 'clipd' if rng.random() < .8 else 'clipr'; v = zc+np.array([.021, .018, .0115, .0085, 0, -.0085, -.0115, -.018, -.0225])*long; h = np.array([.0095, .0100, .0112, .0148, .0154, .0148, .0078, .0036, .0024])
                q = np.linspace(0, 1, 9); C = F(np.full(9, c), v, h); N = S0.n(np.full(9, a0+(b0-a0)*c), v); hd._sweep(clip, C, [(-.0033, -.0008), (-.0033, .0009), (-.0024, .0016), (.0024, .0016), (.0033, .0009), (.0033, -.0008)][::-1], mt, N)
                M = hd.frame(tuple(F(V(c), V(zc+.0205*long), V(.0098))), tuple(N[0]), (1, 0, 0)); hd._ring(clip, M, .0046, .0021, .0026, mt, 16)
        for k in range(n):
            c = (k+.5)*pit; M = hd.frame(tuple(F(V(c), V(zb+.0150), V(.0078))), tuple(S0.n(V(a0+(b0-a0)*c), V(zb))), (1, 0, 0)); hd._ring(clip, M, .0072, .0040, .0018, 'clipd', 18); hd._lathe(clip, [(0, -.001), (.0046, -.001), (.0046, .0014), (.0040, .0030), (.0024, .0040), (0, .0043)], M, 'clipd', 16)
        O = [b.make(f'hakama_kus{nm}_{q}', f'Kus{nm}1{sfx}', 32) for b, q in ((back, 'back'), (lam, 'lames'), (bnd, 'bands'), (clip, 'clips'))]
        for o in O: z = co(o)[:, 2]; w = sm(.925, 1.015, z); group(o, {f'Kus{nm}1{sfx}': w, f'Kus{nm}2{sfx}': 1-w})
        L += hd.mirror(O) if sfx else O
    return L

# ------------------------------------------------------------------ belt, buckle, clamp hose
BR = (.190, .169); BZ = 1.274
def bp(a, l=0., z=BZ): a = np.radians(V(a)); return np.stack([(BR[0]+l)*np.sin(a), .006-(BR[1]+l)*np.cos(a), z+0*a], -1)
def belt():
    L = []; b = hd.Buf(); under = hd.Buf()                    # a dark band behind everything, from the hoses down to the skirt
    a = np.linspace(0, 2*pi, 96, endpoint=False); pr = [(1.250, -.028), (1.254, -.024), (1.252, -.020), (1.235, -.018), (1.205, -.008), (1.180, .004), (1.172, .002), (1.176, -.028)]; under.grid(np.stack([bp(np.degrees(a), l, z) for z, l in pr+pr[:1]]), 'hide', loop_u=True, flip=True); L.append(under.make('hakama_waist', 'Hips', 40))
    for s in (1, -1):
        A = bp(np.linspace(15, 182, 240)*s); g, c, br, h = 'gun', 'gun2', 'brz', 'rubber'
        seg = [(g, ringp(.000, .011, .0265, .002)), (c, ringp(.010, .018, .0200)), (br, ringp(.017, .024, .0235)), (c, [(.023, .0165), (.060, .0165)]), (br, ringp(.030, .034, .0185, .001)), (g, ringp(.040, .052, .0195, .002)), (br, ringp(.058, .065, .0230)), (g, ringp(.064, .078, .0265, .003)), (c, ringp(.077, .084, .0220))]
        x = .083; rng = np.random.default_rng(4)
        while x < .400:                                     # ribbed hose, every fourth joint a metal collar
            for k in range(4): l = rng.uniform(.0125, .0155); seg.append(('lamem' if (k == 2 and rng.random() < .7) else 'hide', [(x, .0215), (x+.0025, .0245), (x+l-.0025, .0245), (x+l, .0215)])); x += l-.0004
            seg += [(c, ringp(x-.001, x+.006, .0262)), (g, ringp(x+.005, x+.014, .0275, .002)), (c, ringp(x+.013, x+.020, .0262))]; x += .0195
        swell(b, A, [q for q in seg if q[1][-1][0] < .46], (0, 0, 1), 22)
    L.append(b.make('hakama_belt', 'Hips', 35)); b = hd.Buf()
    M = hd.frame((0, -.203, 1.276), (0, -1, .03), (1, 0, 0))    # buckle
    loops(b, M, [(.096, .084, .010, -.022), (.102, .090, .012, -.017), (.102, .090, .012, .000), (.098, .086, .0115, .0036), (.0670, .0560, .0080, .0225), (.0640, .0530, .0075, .0234), (.0615, .0505, .0070, .0214), (.0595, .0485, .0065, .0214), (.0575, .0465, .0060, .0238), (.0545, .0435, .0055, .0245)], 'buck')
    for y in (.0385, -.0385): hd._block(b, M@T((0, y*1.06, .0020)), (.054, .012, .020), 'buck', .0022, (.9, .7))
    for x in (-.0485, .0485): hd._block(b, M@T((x, 0, .0)), (.012, .040, .018), 'gun2', .002, (.8, .85))
    for x in (-.0062, .0062): loops(b, M@T((x, 0, .0241)), [(.0095, .0285, .002, -.001), (.0095, .0285, .002, .0010), (.0085, .0275, .0018, .0016), (.0066, .0256, .001, .0016), (.0062, .0252, .001, .0006)], 'gun2')
    L.append(b.make('hakama_buckle', 'Hips', 28)); b = hd.Buf()
    for x in (-.0062, .0062): loops(b, M@T((x, 0, .0241)), [(.0062, .0252, .0016, .0), (.0062, .0252, .0016, .0018), (.0048, .0238, .0014, .0028)], 'core_hot')
    L.append(b.make('hakama_buckle_light', 'Hips', 30)); b = hd.Buf()
    # his right side: a thick hose comes round from the back, bends over and ends in a clamp on the belt; a wrapped strut hangs from the clamp
    H = hd._dense([(-.130, .152, 1.290), (-.212, .088, 1.294), (-.246, .006, 1.305), (-.242, -.066, 1.327), (-.206, -.126, 1.345), (-.170, -.164, 1.341), (-.145, -.187, 1.314), (-.138, -.192, 1.284)], .003); n = len(H); tot = np.linalg.norm(np.diff(H, axis=0), axis=1).sum(); seg = []; x = 0.; rng = np.random.default_rng(8)
    while x < tot-.108: l = rng.uniform(.012, .019); seg.append(('lamem' if rng.random() < .28 else 'hide', [(x, .0195), (x+.003, .0225), (x+l-.003, .0225), (x+l, .0195)])); x += l-.0004
    e = tot-.110; seg += [('gun2', ringp(e, e+.008, .0245)), ('gun', ringp(e+.007, e+.018, .0262, .003))]; swell(b, H, seg, (0, 0, 1), 20); swell(b, H, [('gun', [(e+.017, .0205), (e+.022, .0240), (e+.047, .0240), (e+.049, .0225), (e+.052, .0225), (e+.054, .0245), (e+.084, .0245), (e+.088, .021), (tot, .021)])], (0, 0, 1), 8, 1., 1.)
    c = V((-.138, -.191, 1.272)); out = _nrm(V((-.62, -.78, 0))); M = hd.frame(tuple(c), tuple(out), (0, 0, 1)); hd._block(b, M, (.056, .042, .050), 'gun', .007, (.86, .8)); hd._block(b, M@T((0, 0, .024)), (.034, .024, .010), 'gun2', .002, (.85, .8)); hd._cyl(b, M@T((0, 0, .028)), .0068, .0050, 'brz', 6)
    for y in (-.0235, .0235): hd._cyl(b, M@T((.012, y, .004))@R(-pi/2 if y > 0 else pi/2, 4, 'X'), .0085, .006, 'mechd', 16)
    Q = hd._dense([c+out*.010+(0, 0, -.018), (-.160, -.205, 1.232), (-.184, -.190, 1.204), (-.212, -.155, 1.172), (-.236, -.110, 1.138), (-.249, -.070, 1.108)], .003); t2 = np.linalg.norm(np.diff(Q, axis=0), axis=1).sum(); swell(b, Q, [('gun', [(0, .013), (.004, .0165), (.030, .0165), (.034, .0150), (.037, .0150), (.040, .0172), (.066, .0172), (.069, .0150)])], (0, 0, 1), 8)
    seg = [('brz', ringp(.067, .073, .0175))]; x = .072
    while x < t2-.012: l = rng.uniform(.0085, .012); seg.append(('lamem' if rng.random() < .45 else 'hide', [(x, .0135), (x+.002, .0160), (x+l-.002, .0160), (x+l, .0135)])); x += l-.0004
    seg.append(('gun2', ringp(x, x+.010, .0172, .003))); swell(b, Q, seg, (0, 0, 1), 18); L.append(b.make('hakama_clamp', 'Hips', 35)); return L

# ------------------------------------------------------------------ rope, knot, cords, tassels
def cordp(pts, r, step_=.004):
    """round braid along a path: three fat strands that cross like a plait"""
    P = hd._dense(pts, step_); T_, S, N = hd._frames(P, np.tile((0, -1., .2), (len(P), 1))); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); out = []
    for k in range(3): a = 2*pi*(L/(r*5.0)+k/3); out.append(P+S*(np.sin(a)*r*.58)[:, None]+N*(np.sin(2*a)*r*.34)[:, None])
    return out
def ropes():
    L = []; a = np.linspace(0, 360, 121); W = np.radians(a); lift = .0215
    for k, ph in enumerate((0., pi)): q = 3*W+ph+.5*np.sin(W); z = 1.199+.0125*np.cos(q)+.003*np.sin(2*W+1); L.append(rope(f'hakama_rope{k}', P_(a, z, lift+.0105*np.sin(q)), .0138, 'Hips', 3, mats=('ropeh',), n=9))
    L.append(rope('hakama_rope_top', bp(np.linspace(0, 360, 61), .0145, 1.303+.004*np.cos(np.radians(np.linspace(0, 360, 61))*2)), .0080, 'Hips', 3, mats=('ropeh',), n=8))
    y = float(P_(0., 1.2, lift)[1]); b = []                       # flat knot: four turns laid over the two ropes, one turn across below them
    for i, x in enumerate((-.0215, .0, .0215)):
        t = np.linspace(0, 2*pi, 25); zz = 1.201+(.0315-.003*(abs(x) > .01))*np.sin(t); yy = y-.006-(.0215-.003*(abs(x) > .01))*np.cos(t); xx = x*(1-.12*np.abs(np.sin(t)))+.006*np.sin(t)*(1.2 if i == 1 else .4); b.append(rope(f'hakama_knot{i}', np.stack([xx, yy, zz], -1), .0127, 'Hips', 3, mats=('ropeh',), n=9))
    L += b
    for s, nm in ((1, 'a'), (-1, 'b')):
        pts = [(s*.012, y-.004, 1.182), (s*.030, y-.022, 1.181), (s*.0385, y-.036, 1.158), (s*.0375, -.2290, 1.125), (s*.0365, -.2400, 1.075), (s*.0360, -.2470, 1.030)]; bf = hd.Buf()
        for Q in cordp(pts, .0122): hd._sweep(bf, Q, hd._circle(.0061, 9, 1., 1.), 'ropeh')
        o = bf.make('hakama_cord_'+nm, 'Tassel1', 60); z = co(o)[:, 2]; h = sm(1.140, 1.185, z); lo = (1-sm(1.055, 1.125, z)); group(o, {'Hips': h, 'Tassel1': (1-h)*(1-lo), 'Tassel2': lo}); L.append(o)
        p = V(pts[-1]); d = _nrm(V((s*.012, -.10, -1))); M = hd.frame(tuple(p), tuple(d), (1, 0, 0)); bf = hd.Buf(); rng = np.random.default_rng(3+s)
        hd._lathe(bf, [(0, -.012), (.0100, -.011), (.0140, -.006), (.0150, .002), (.0130, .012), (.0125, .018), (.0150, .024), (.0185, .040), (.0200, .078), (0, .080)], M, 'silk', 24)
        for zz, r in ((-.004, .0148), (.0045, .0158), (.0130, .0145)): t = np.linspace(0, 2*pi, 32, endpoint=False); e = np.linspace(0, 2*pi, 9); G = np.stack([np.stack([(r+.0046*np.cos(x))*np.cos(t), (r+.0046*np.cos(x))*np.sin(t), zz+.0046*np.sin(x)+0*t], -1) for x in e]); bf.grid(hd._xf(M, G.reshape(-1, 3)).reshape(G.shape), 'ropeh', loop_u=True)
        for i in range(34):
            t = 2*pi*i/34+rng.uniform(-.05, .05); g = np.linspace(0, 1, 9); ln = rng.uniform(.080, .093); r = .0135+(.0105+rng.uniform(-.0012, .0022))*g**.65; Q = np.stack([r*np.cos(t+.10*g), r*np.sin(t+.10*g), .014+ln*g], -1); hd._sweep(bf, hd._xf(M, Q), hd._circle(.0025, 6), 'ropeh', None, 1-.15*g)
        L.append(bf.make('hakama_tassel_'+nm, 'Tassel2', 60))
    return L

# ------------------------------------------------------------------ machine: thigh guards with a light, drives on the hips
def tP(a, z, l):
    """on the trouser leg (left): a = degrees round it, 0 front, 90 outside"""
    a, z, l = np.broadcast_arrays(np.radians(V(a)), V(z), V(l)); sec = [I(z, SEC[::-1, 0], SEC[::-1, k]) for k in range(1, 5)]; f = lambda v: np.sign(v)*np.abs(v)**(2/2.25)
    return np.stack([sec[0]+(sec[2]+l)*f(np.sin(a)), sec[1]-(sec[3]+l)*f(np.cos(a)), z], -1)
def haidate():
    L = []; p, d, g, st = hd.Buf(), hd.Buf(), hd.Buf(), hd.Buf(); A0, A1 = -8., 96.
    F = lambda u, v, h: tP(A0+(A1-A0)*V(u), v, .0145+V(h)+.0050*np.sin(np.pi*np.clip(V(u), 0, 1)))
    rows = [(.915, .800, .06, .94), (.812, .706, .02, .98), (.718, .636, .10, .90)]
    for i, (z0, z1, u0, u1) in enumerate(rows):                 # three broad plates, each split by a step, the lower ones under the upper
        o = -.0045*i; slab(d, F, u0, u1, z0, z1, lambda y, o=o: o+0*y, .0060, 'mechd', .002, 14, 10); m = (u0+u1)/2
        for q0, q1, k in ((u0+.012, m-.10, 0), (m-.085, m+.085, 1), (m+.10, u1-.012, 2)): slab(p, F, q0, q1, z0-.006, z1+.005, lambda y, o=o, k=k: o+(.0052 if k == 1 else .0038)+0*y, .0040, 'thighp' if k != 1 else 'gun', .0016, 6, 8, 0., .003)
        slab(p, F, u0+.01, u1-.01, z1+.004, z1-.004, lambda y, o=o: o+.0062+0*y, .0050, 'lamer', .0012, 14, 1)
    m = .5
    for z0, z1 in ((.786, .738),): slab(d, F, m-.034, m+.034, z0+.007, z1-.007, lambda y: .0060+0*y, .004, 'mechd', .0014, 2, 4); slab(g, F, m-.012, m+.012, z0, z1, lambda y: .0072+0*y, .003, 'oni_glowline', .0006, 1, 4)
    for u, z in ((.16, .885), (.84, .885), (.12, .790), (.88, .790), (.20, .690), (.80, .690)): M = hd.frame(tuple(F(V(u), V(z), V(-.0045*(z < .8)-.0045*(z < .7)+.0038))), tuple(_nrm(F(V(u), V(z), V(.02))-F(V(u), V(z), V(0.)))), (0, 0, 1)); hd._cyl(d, M, .0062, .0042, 'brz', 12)
    a = np.linspace(0, 360, 90)
    for z in (.842, .668): C = tP(a, z+0*a, .0075+0*a); n = _nrm(tP(a, z+0*a, .02+0*a)-C); hd._sweep(st, C, [(-.0105, -.001), (-.0105, .002), (-.009, .0034), (.009, .0034), (.0105, .002), (.0105, -.001)][::-1], 'hide', n)
    for b, nm, ang in ((p, 'plates', 32), (d, 'base', 32), (g, 'light', 30), (st, 'straps', 40)): L += hd.mirror([b.make('hakama_haidate_'+nm, 'Thigh_L', ang)])
    # hip drives: a flat turbine housing on each side under the rope
    b, gl = hd.Buf(), hd.Buf()
    for s, an in ((-1, 96), (1, 118)):
        c = P_(an*s, 1.128, .030); n = _nrm(P_(an*s, 1.128, .08)-c); M = hd.frame(tuple(c), tuple(n), (0, 0, 1)); hd._block(b, M@T((0, 0, -.010)), (.108, .082, .022), 'gun', .008, (.88, .86)); hd._cyl(b, M@T((0, 0, .004)), .0330, .010, 'gun2', 32); hd._ring(b, M@T((0, 0, .013)), .0300, .0215, .0050, 'brz', 32); hd._cyl(b, M@T((0, 0, .011)), .0205, .004, 'mechd', 28)
        for k in range(8): t = 2*pi*k/8; hd._block(b, M@T((.0145*cos(t), .0145*sin(t), .0155))@R(t+.6, 4, 'Z'), (.0110, .0030, .0030), 'gun2', .0006)
        hd._cyl(gl, M@T((0, 0, .015)), .0062, .0035, 'oni_glowline', 16)
        for y in (-.034, .034): hd._cyl(b, M@T((.044, y*.8, .001)), .0050, .0040, 'brz', 6); hd._cyl(b, M@T((-.044, y*.8, .001)), .0050, .0040, 'brz', 6)
    L.append(b.make('hakama_drive', 'Hips', 32)); L.append(gl.make('hakama_drive_light', 'Hips', 30)); return L

# ------------------------------------------------------------------ the second sword
def saya():
    H, E = V((.135, -.300, 1.325)), V((.420, .130, .590)); d = _nrm(E-H); out = V((.83, -.55, 0)); out = _nrm(out-d*(out@d)); q = np.linspace(0, 1, 260); P = H+(E-H)*q[:, None]+out*(.046*np.sin(np.pi*np.clip((q-.12)/.88, 0, 1))**1.2)[:, None]; Lg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); tot = Lg[-1]
    at = lambda s: np.stack([np.interp(s, Lg, P[:, k]) for k in range(3)], -1); L = []; b = hd.Buf(); up = out
    # hilt
    swell(b, P, [('brz', [(.000, .0150), (.002, .0185), (.012, .0205), (.016, .0205), (.018, .0190), (.030, .0190), (.032, .0212), (.037, .0212), (.039, .0190)]), ('hide', [(.038, .0165), (.120, .0158), (.238, .0172)]), ('gun', ringp(.236, .250, .0215, .002)), ('gun2', ringp(.258, .268, .0225, .002))], up, 24, .86, 1.06)
    hd._cyl(b, hd.frame(tuple(at(0.)-d*.0012), tuple(-d), (1, 0, 0)), .0095, .0026, 'gun2', 20); T_, S, N = hd._frames(P, np.tile(up, (len(P), 1))); s = np.linspace(.041, .235, 150); C = at(s); X = _nrm(np.stack([np.interp(s, Lg, S[:, k]) for k in range(3)], -1)); Y = _nrm(np.stack([np.interp(s, Lg, N[:, k]) for k in range(3)], -1)); rr = np.interp(s, [.038, .12, .238], [.0165, .0158, .0172])
    for sg in (1, -1):
        for ph in (0, pi): k = ph+sg*2*pi*(s-.041)/.052; e = X*(np.cos(k)*rr*.86)[:, None]+Y*(np.sin(k)*rr*1.06)[:, None]; n = _nrm(X*(np.cos(k)/.86)[:, None]+Y*(np.sin(k)/1.06)[:, None]); hd._sweep(b, C+e+n*(.0002+.0012*(sg > 0)), [(-.00525, -.0006), (-.00525, .0012), (-.0042, .0022), (.0042, .0022), (.00525, .0012), (.00525, -.0006)], 'hide', n)
    a = np.linspace(0, 2*pi, 48, endpoint=False); M = hd.frame(tuple(at(.254)), tuple(d), tuple(out)); w = 1+.05*np.cos(4*a); G = np.stack([np.stack([.0385*k*w*np.cos(a), .0330*k*w*np.sin(a), 0*a+z], -1) for k, z in ((.4, -.0040), (.80, -.0040), (.84, -.0030), (.90, -.0030), (.94, -.0045), (.985, -.0040), (1, -.0024), (1, .0024), (.985, .0040), (.94, .0045), (.4, .0040), (.4, -.0040))]); b.grid(hd._xf(M, G.reshape(-1, 3)).reshape(G.shape), 'gun', loop_u=True); L.append(b.make('hakama_saya_hilt', 'Saya', 40)); b = hd.Buf()
    # scabbard: leather throat, metal collar, dark body with a worn red inlay, metal shoe
    r0 = .0205; swell(b, P, [('hide', [(.264, .0190), (.268, .0208), (.372, .0208)]), ('gun', [(.366, .0215), (.369, .0235), (.392, .0235), (.394, .0220), (.397, .0220), (.399, .0250), (.413, .0250), (.416, .0225)]), ('lamem', ringp(.415, .423, .0238)), ('brz', [(tot-.052, .0205), (tot-.050, .0225), (tot-.043, .0225), (tot-.041, .0208), (tot-.004, .0198), (tot, .0170)])], up, 24, .84, 1.10); swell(b, P, [('sayar', [(.418, r0), (tot-.046, .0186)])], up, 16, .84, 1.10)
    for z in (.279, .352): hd._block(b, hd.frame(tuple(at(z)+up*.0215), tuple(up), tuple(d)), (.010, .014, .006), 'mechd', .0015)
    hd._block(b, hd.frame(tuple(at(.383)+_nrm(np.cross(d, up))*.021), tuple(_nrm(np.cross(d, up))), tuple(d)), (.030, .016, .010), 'gun', .002, (.8, .8)); s = np.linspace(.436, tot-.060, 60); C = at(s); f = V(out)*.86-np.cross(d, out)*-.5; f = _nrm(f-d*(f@d)); X = V([np.dot(f, np.cross(d, up)), np.dot(f, up)]); rad = np.interp(s, [.418, tot], [r0, .0186]); k = 1/np.sqrt((X[0]/.84)**2+(X[1]/1.10)**2)
    n = np.tile(f, (60, 1)); hd._sweep(b, C+f*(rad*k-.0030)[:, None], [(-.0072, -.002), (-.0072, .0026), (-.0058, .0040), (.0058, .0040), (.0072, .0026), (.0072, -.002)][::-1], 'lamer', n); L.append(b.make('hakama_saya', 'Saya', 35))
    X, Y = _nrm(np.cross(d, up)), up                         # red cord bindings and the tie to the belt
    for i, (s0, s1, t) in enumerate(((.288, .306, 2.), (.316, .345, 3.))): w = np.linspace(0, 2*pi*t, int(28*t)); c = at(s0+(s1-s0)*w/w[-1]); L.append(rope(f'hakama_saya_cord{i}', c+X*(np.cos(w)*.0245)[:, None]+Y*(np.sin(w)*.0295)[:, None], .0068, 'Saya', 3, mats=('ropeh',), n=8))
    for i, (p0, pts) in enumerate(((.300, [(82, 1.150, .046), (78, 1.196, .032)]),)):
        c = at(p0); g = [c+Y*.030+X*.004, c+Y*.012-X*.032 if (X@V((-1, .4, 0))) < 0 else c+Y*.012+X*.032]+[P_(*x) for x in pts]; o = rope(f'hakama_saya_tie{i}', g, .0085, 'Hips', 3, mats=('ropeh',), n=8); e = np.linalg.norm(co(o)-c, axis=1); w = sm(.03, .10, e); group(o, {'Saya': 1-w, 'Hips': w}); L.append(o)
    return L
def outward(O):
    """all faces of every closed piece look outwards (swept tubes of the library come out inverted)"""
    for o in O: bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); o.data.update()
    return O
def build(): hd.part('hakama'); return outward(trousers()+haidate()+panels()+belt()+ropes()+saya())
if __name__ == '__main__' and 'preview' in sys.argv:
    import time; t = time.time(); hd.reset(); O = build(); print('build', round(time.time()-t)); hd.stats(O); D = '../out/hk/'
    if 'check' in sys.argv:
        for o in O:
            bm = bmesh.new(); bm.from_mesh(o.data); print(o.name, 'volume %.6f' % bm.calc_volume(signed=True), 'open edges', sum(e.is_boundary for e in bm.edges), sorted(g_.name for g_ in o.vertex_groups) or o['bone']); bm.free()
    if 'bend' in sys.argv:                                   # knee bent 90 degrees, thigh raised 45
        for o in [o for o in O if 'cloth' in o.name]:
            c = co(o); W = {g_.index: g_.name for g_ in o.vertex_groups}; A = np.zeros(len(c)); 
            for v in o.data.vertices: A[v.index] = sum(g_.weight for g_ in v.groups if W[g_.group].startswith('Shin'))/max(sum(g_.weight for g_ in v.groups), 1e-6)
            H_ = np.array([sum(g_.weight for g_ in v.groups if W[g_.group] == 'Hips')/max(sum(g_.weight for g_ in v.groups), 1e-6) for v in o.data.vertices]); rot = lambda p, q, d: (p-q)@np.array(R(radians(d), 3, 'X')).T+q
            kn, hp = V((0, -.040, .595)), V((0, 0, 1.075)); sh = rot(c, kn, 90); c1 = c*(1-A)[:, None]+sh*A[:, None]; c2 = rot(c1, hp, -45)*(1-H_)[:, None]+c*H_[:, None]; o.data.vertices.foreach_set('co', c2.astype(np.float32).ravel()); o.data.update()
        hd.render('hk/bend.png', [o for o in O if 'cloth' in o.name], [((0, -.15, .75), 3., a, e, 110) for a, e in ((0, 0), (60, 5), (90, 0), (150, -10))], 520, 560, 48, 1.4)
    C = dict(front=[((-.01, 0, .855), 6.2, 0, -3)], belt=[((-.03, -.1, 1.21), 2.2, 0, 0)], skirt=[((-.09, -.1, 1.00), 2.4, -14, 0)], zoom=[((0, -.25, .87), 1., 0, 0)], saya=[((.25, -.1, .96), 3.6, 0, 0)], back=[((0, 0, .87), 6.2, a, 4) for a in (90, 180, 270)], cloth=[((0, 0, .66), 2.6, a, -3) for a in (0, 40)], rts=[((0, 0, .85), 14, 0, 53)])
    F = dict(front=(1100, 1100, 85), belt=(1300, 640, 160), skirt=(1000, 760, 130), zoom=(900, 700, 130), saya=(600, 1200, 110), back=(640, 1000, 85), cloth=(800, 640, 130), rts=(500, 500, 110))
    for k in C:
        if k in sys.argv: w, h, l = F[k]; hd.render(f'hk/{k}.png', O, [(*v, l) for v in C[k]], w, h, 64, 1.6 if k == 'cloth' else .4)
