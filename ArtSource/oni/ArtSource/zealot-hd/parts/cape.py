"""Torn wool cloak over the left shoulder: a long under cloak and a short upper layer, both gathered under a bronze disc at the left chest; roll of cloth round the neck; red cord pair with a tassel.
All cloth lines run from the disc over the shoulder and down: u = 0 the front edge outside the arm .. 1 the edge beyond the spine, y = metres along the cloth from the disc.
The folds are sculpted along those lines (start); rags, holes and stripes are cut into the fine net afterwards, then it gets its thickness.
bl.sh parts/cape.py preview [close]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from okit import *
from okit import _weave
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'art-units')); import oni_rig as rig
I = np.interp; TH = .0042; DISC = V((.135, -.236, 1.698))

# ------------------------------------------------------------------ materials: the wool of okit with coarse thread that still shows from afar
def _coarse(a, b, worn, dust, p):
    base = _weave(a, b, worn, dust)
    def fn(N, co):
        r = base(N, co); h, w, _, _ = hd._twill(N, p); mid = N.noise(co, 30., 5, .7); r['color'] = N.vm('SCALE', r['color'], scale=N.mul(N.ramp(h, .15, 1., .55, 1.25), N.f(w, .86, 1.14))); r['height'] = N.add(N.mul(h, 1.), N.add(N.mul(r['height'], .30), N.mul(mid, .8))); r['dist'] = .0015; r['rough'] = .92; r['spec'] = .15; return r
    return fn
def _dull(N, r): r['metal'] = N.mul(r['metal'], .5); return r
hd.RECIPE.update(capewool=_coarse('070708', '0d0d0f', '2b2b2f', '0e0c0b', .0032), capered=_coarse('310a0e', '1e0709', '4e1f20', '170a0b', .0032),
 capefray=_coarse('201f20', '2f2e2e', '625e58', '211d1c', .0032),
 oldbronze=lambda N, co: _dull(N, hd._metal(N, co, '5c503c', 'b3a284', .42, 1.0, .8, ('1e1510', .4), .4)))

# ------------------------------------------------------------------ noise, splines
def _hash(i, j, k): h = (i*374761393+j*668265263+k*1274126177) & 0xffffffff; h = ((h ^ (h >> 13))*1274126177) & 0xffffffff; return ((h ^ (h >> 16)) & 0xffff)/65535.
def noise(x, y, seed=0):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); a, b = x-i, y-j; a = a*a*(3-2*a); b = b*b*(3-2*b); h = lambda p, q: _hash(i+p, j+q, seed); return ((h(0, 0)*(1-a)+h(1, 0)*a)*(1-b)+(h(0, 1)*(1-a)+h(1, 1)*a)*b)*2-1
def fbm(x, y, seed=0, o=3): return sum(noise(x*2**k, y*2**k, seed+17*k)*.5**k for k in range(o))/1.75
def cubic(G, q):
    """Catmull-Rom along axis 0 at fractional rows q"""
    n = len(G); q = np.clip(q, 0, n-1); i = np.clip(np.floor(q).astype(int), 0, n-2); f = (q-i).reshape(-1, *[1]*(G.ndim-1)); E = np.concatenate([2*G[:1]-G[1:2], G, 2*G[-1:]-G[-2:-1]]); a, b, c, d = E[i], E[i+1], E[i+2], E[i+3]; return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3)
def normals(P): return _nrm(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)))

# ------------------------------------------------------------------ start shape
GU = [0, .2, .4, .6, .8, 1.]
GUIDE = [[(.160, -.226, 1.670), (.205, -.234, 1.585), (.300, -.208, 1.460), (.420, -.160, 1.350), (.520, -.070, 1.220), (.550, .010, 1.080), (.590, .040, .840), (.660, .050, .360)],
 [(.168, -.216, 1.692), (.258, -.190, 1.690), (.375, -.140, 1.600), (.475, -.105, 1.450), (.575, -.055, 1.260), (.630, -.005, 1.080), (.690, .040, .820), (.760, .060, .300)],
 [(.160, -.206, 1.712), (.240, -.135, 1.758), (.362, -.020, 1.742), (.475, .040, 1.560), (.580, .095, 1.290), (.635, .140, 1.080), (.690, .195, .800), (.750, .250, .220)],
 [(.148, -.200, 1.724), (.185, -.115, 1.782), (.278, .060, 1.784), (.380, .175, 1.620), (.465, .240, 1.320), (.510, .290, 1.080), (.550, .345, .800), (.590, .395, .190)],
 [(.136, -.200, 1.732), (.145, -.110, 1.786), (.175, .080, 1.794), (.200, .205, 1.660), (.215, .265, 1.340), (.225, .315, 1.080), (.240, .378, .800), (.270, .435, .190)],
 [(.124, -.204, 1.736), (.118, -.110, 1.780), (.095, .095, 1.786), (-.010, .195, 1.690), (-.040, .250, 1.360), (-.050, .305, 1.100), (-.055, .372, .820), (-.065, .425, .300)]]
def start(nu, ns, u0=0., u1=1., s1=1., lift=0., amp=1., n=7.5, seed=0):
    G = cubic(V(GUIDE), np.linspace(u0, u1, nu)*5); P = []
    for g in G:
        d = hd._dense(g, .004); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]); q = np.linspace(0, L[-1]*s1, ns); P.append(np.stack([I(q, L, d[:, k]) for k in range(3)], -1))
    P = np.stack(P, 1); N = normals(P); S = np.linspace(0, s1, ns)[:, None]; U = np.linspace(u0, u1, nu)[None]          # P[along][across]
    def fold(n, sd, k=.72):                                      # overlapping folds: long round rise, steep drop; they wander, split and die out along the cloth
        x = U*n+.55*noise(U*3.1+sd, S*3.6, 5+sd)+.16*np.sin(S*5+sd); t = np.mod(x, 1); c = np.floor(x)*1.73; w = np.where(t < k, np.sin(pi/2*np.clip(t/k, 0, 1))**1.4, np.cos(pi/2*np.clip((t-k)/(1-k), 0, 1))**1.15); return (w-.45)*(.72+.6*noise(c, S*2.2+c, 9+sd))
    w = fold(n, seed)+.40*step(.02, .30, S)*fold(n*2.1, seed+3, .6)+.30*fbm(U*5, S*7, seed+8)
    A = amp*I(S, [0, .06, .20, .40, 1.], [.007, .019, .038, .046, .064]); e = step(0, .05, U-u0)*step(0, .05, u1-U); return P+N*(w*A*(.35+.65*e)+lift*(.42+.58*step(.12, .42, S)))[..., None]

def dummy(bpy):
    """armoured body, scabbard, skirt and trousers as one closed collision shape"""
    b = hd.Buf(); a = np.linspace(0, 2*pi, 40, endpoint=False)
    def loft_(R): b.grid(np.stack([np.stack([x+rx*np.sin(a), y-ry*np.cos(a), 0*a+z], -1) for x, y, z, rx, ry in [(*R[0][:3], .001, .001)]+list(R)+[(*R[-1][:3], .001, .001)]]), 'dark', loop_u=True)
    def cap(p, q, r, r2=None):
        p, q = V(p), V(q); r2 = r2 or r; t = np.linspace(-1, 1, 15); pr = [(r*cos(pi/2*x), r*sin(pi/2*x)) if x < 0 else (r2*cos(pi/2*x), np.linalg.norm(q-p)+r2*sin(pi/2*x)) for x in t]; hd._lathe(b, pr, hd.frame(tuple(p), tuple(q-p)), 'dark', 28)
    loft_([(0, 0, 1.08, .21, .185), (0, 0, 1.30, .19, .175), (0, -.005, 1.48, .225, .195), (0, -.005, 1.62, .225, .195), (0, .0, 1.72, .175, .160), (0, .0, 1.78, .105, .115), (0, 0, 1.86, .090, .10)]); loft_([(0, .01, .45, .33, .20), (0, .01, .72, .35, .235), (0, 0, .80, .335, .285), (0, 0, .97, .285, .240), (0, 0, 1.16, .215, .185)])
    s, e, w, h = rig.SHO, rig.ELB, rig.WRI, rig.HANDT; cap((.12, .01, 1.715), s, .080, .088); cap(s, e, .092, .082); cap(e, w, .080, .072); cap(w, (h[0], h[1], h[2]-.07), .070, .060); cap(*[tuple(np.array(rig.SAYA[0])*(1-t)+np.array(rig.SAYA[1])*t) for t in (.35, 1.)], .040)
    o = b.make('cape_dummy', 'Root', 60); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .020; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; return o

# ------------------------------------------------------------------ torn edges as a height field over (x, y) metres: > 0 = cloth
def teeth(x, pitch, seed, lo=.3, hi=1., sharp=1.15, lean=.5, few=1.):
    """row of rags of uneven width and length, 0..1"""
    rng = np.random.default_rng(seed); e = np.cumsum(pitch*rng.uniform(.55, 1.6, int(4/pitch)))-1.; l = lo+(hi-lo)*rng.uniform(0, 1, len(e))**few; c = np.clip(lean+rng.uniform(-.28, .28, len(e)), .12, .88); i = np.clip(np.searchsorted(e, x), 1, len(e)-1); t = (x-e[i-1])/(e[i]-e[i-1]); m = c[i]; r = np.where(t < m, (m-t)/m, (t-m)/(1-m)); return l[i]*np.maximum(1-r**sharp, 0)
def torn(X, Y, W, base, big, seed, front=1., nh=26, slits=6, rip=.55):
    wx = X+.012*fbm(X*9, Y*11, seed)+.0050*noise(X*22, Y*48, seed+1)+.0022*noise(X*70, Y*130, seed+2); calm = .45+.75*np.clip(fbm(X*6, 0*X, seed+12)+.5, 0, 1)
    f = base+big*teeth(wx, .125, seed, .15, 1., 1.35)+.085*calm*teeth(wx, .043, seed+1, .05, 1., 1.5, few=1.6)+.080*calm*teeth(wx, .0135, seed+2, .05, 1., 1.8, few=2.4)-Y
    rs = np.random.default_rng(seed+50); hem = base+.5*big
    for x0 in np.linspace(.10, W-.10, slits)+rs.uniform(-.05, .05, slits):                       # long rips from the hem upwards
        l = rs.uniform(.45, 1.)*rip; up = np.clip((Y-hem+l)/l, 0, 1.6); f = np.minimum(f, np.where(up > 0, np.abs(X-x0-.05*rs.uniform(-1, 1)*up-.010*fbm(Y*14, 0*Y+x0*9, seed+51)-.003*noise(Y*60, X*0+x0, seed+52))-(.0015+.013*up**.8), 1.))
    side = lambda d, k: (.050*(1-teeth(Y+1.3*d+.012*fbm(Y*13, d*13, k), .085, k, .1, 1., 1.3))*(.35+.65*step(.2, .5, Y))+.026*(1-teeth(Y+1.6*d+.004*noise(Y*50, d*50, k+1), .0165, k+1, .0, 1., 1.7, few=1.8)))        # torn sides: the shreds hang down along the cloth
    e0 = front*side(X, seed+6)*step(.05, .16, Y); e1 = side(W-X, seed+8)*step(.18, .32, Y); f = np.minimum(f, np.minimum(X-e0-.0001, W-e1-X-.0001))
    rng = np.random.default_rng(seed+20)
    for i in range(nh):                                         # worn holes, most of them low down and near the front edge
        x = rng.uniform(.03, W-.03) if i % 3 else rng.uniform(.03, .12); top = I(x, np.linspace(0, W, base.shape[-1]), base[0] if base.ndim > 1 else base); y = top+rng.uniform(-.16, .10) if i % 4 else top-rng.uniform(.1, .32); r = rng.uniform(.0045, .0125); a = rng.uniform(1.4, 3.2); d = np.hypot((X-x)+.10*(Y-y), (Y-y)/a)-r-.0045*noise(X*130, Y*90, seed+40+i); f = np.minimum(f, d)
    return f
def clip(A, tri, k):
    """cuts triangles along A[:, k] = 0. -> A with new points, triangles on the + side, on the - side"""
    s = A[:, k] > 0; q = s[tri]; n = q.sum(1); pos, neg = [tri[n == 3]], [tri[n == 0]]; ed = {}; new = []; m = [len(A)]
    def cut(i, j):
        key = (i, j) if i < j else (j, i)
        if key not in ed: i, j = key; t = A[i, k]/(A[i, k]-A[j, k]); t = min(max(t, .06), .94); r = A[i]*(1-t)+A[j]*t; r[k] = 0; new.append(r); ed[key] = m[0]; m[0] += 1
        return ed[key]
    p2, n2 = [], []
    for t, f in zip(tri[(n == 1) | (n == 2)].tolist(), q[(n == 1) | (n == 2)].tolist()):
        o = sum(f) == 1; r = f.index(o); a, b, c = t[r], t[(r+1) % 3], t[(r+2) % 3]; x, y = cut(a, b), cut(a, c); (p2 if o else n2).append((a, x, y)); (n2 if o else p2).extend([(x, b, c), (x, c, y)])
    g = lambda L, e: np.concatenate(L+([np.array(e, int)] if e else [])); return (np.concatenate([A, np.array(new)]) if new else A), g(pos, p2), g(neg, n2)
def cloth(name, C, res, L_, big, seed, stripe, lift=0., front=1., thick=TH, nh=26, ur=(0., 1.), rip=.55, slits=6):
    """fine sheet from the simulated net, torn, with stripes, closed solid; -> object (weights included)"""
    ns, nu = C.shape[:2]; len_u = np.linalg.norm(np.diff(C, axis=1), axis=2).sum(1); W = float(np.median(len_u[int(ns*.55):])); len_s = np.linalg.norm(np.diff(C, axis=0), axis=2).sum(0).max(); nr, nc = int(len_s/res), int(W/res); P = cubic(C, np.linspace(0, ns-1, nr)); P = cubic(P.swapaxes(0, 1), np.linspace(0, nu-1, nc)).swapaxes(0, 1); N = normals(P)
    Y = np.concatenate([np.zeros((1, nc)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)]); U = np.linspace(0, 1, nc)[None]+0*Y; X = U*W; xa = np.concatenate([np.zeros((nr, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); xa = xa-xa[:, nc//2:nc//2+1]
    crease = 1-np.abs(fbm(X*7+Y*2.5, Y*5-X*3, seed+31))*2.6; crease = np.clip(crease, 0, 1)**2; crump = (.0050*fbm(X*13, Y*8, seed+33)+.0062*crease*np.clip(.5+fbm(X*4, Y*4, seed+35), 0, 1))*step(.04, .16, Y)       # wrinkles between the big folds
    P = P+N*(lift+crump+.0012*fbm(X*34, Y*22, seed+3)+.0007*fbm(X*90, Y*90, seed+4))[..., None]; end = Y[-1:]; base = np.minimum(L_(U[:1]), end-big*.70-.03); f = np.minimum(torn(X, Y, W, base, big, seed, front, nh, slits, rip), end-.006-Y)
    m = f > 0; k = np.zeros_like(m); k[:3] = m[:3]                                              # only what hangs on the top row stays
    while 1:
        q = k.copy(); q[1:] |= k[:-1]; q[:-1] |= k[1:]; q[:, 1:] |= k[:, :-1]; q[:, :-1] |= k[:, 1:]; q &= m
        if (q == k).all(): break
        k = q
    f = np.where(m & ~k, -np.abs(f), f); g = stripe(X, Y, U, base); A = np.concatenate([P, N, np.stack([xa, Y, U, f, g], -1)], -1).reshape(-1, 11); J = np.arange(nr*nc).reshape(nr, nc); Q = np.stack([J[:-1, :-1], J[1:, :-1], J[1:, 1:], J[:-1, 1:]], -1).reshape(-1, 4)
    sf, sg = (A[:, 9] > 0)[Q].sum(1), (A[:, 10] > 0)[Q].sum(1); whole = (sf == 4) & ((sg == 0) | (sg == 4)); mixed = (sf > 0) & ~whole; near = f <= 0; near[:4] = False
    for _ in range(1): q = near.copy(); q[1:] |= near[:-1]; q[:-1] |= near[1:]; q[:, 1:] |= near[:, :-1]; q[:, :-1] |= near[:, 1:]; near = q
    fr = near & (noise(X*260, Y*200, seed+60) > -.15); q4, red4 = Q[whole], np.where(sg[whole] == 4, 1, 2*(fr.ravel()[Q[whole]].sum(1) >= 2)); t = Q[mixed]; t = np.concatenate([t[:, [0, 1, 2]], t[:, [0, 2, 3]]]); A, t, _ = clip(A, t, 9); A, tr, tb = clip(A, t, 10)
    F = np.concatenate([q4, tb[:, [0, 1, 2, 2]], tr[:, [0, 1, 2, 2]]]); mi = np.concatenate([red4, 2*(np.abs(A[tb, 9]) < 1e-9).any(1).astype(int), np.ones(len(tr), int)]).astype(int); used = np.unique(F); re = np.full(len(A), -1); re[used] = np.arange(len(used)); F = re[F]; A = A[used]; n = len(A); nn = _nrm(A[:, 3:6]); E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); M4 = np.tile(mi, 4); ok = E[:, 0] != E[:, 1]; E, M4 = E[ok], M4[ok]
    key = E.min(1)*n+E.max(1); _, inv, cnt = np.unique(key, return_inverse=True, return_counts=True); bd = cnt[inv.reshape(-1)] == 1; B, bm = E[bd], M4[bd]                                                       # open edges get a wall
    rim = np.zeros(n); rim[B.ravel()] = 1; hh = thick/2*(1-.25*rim); top, bot = A[:, :3]+nn*hh[:, None], A[:, :3]-nn*hh[:, None]; V3 = np.concatenate([top, bot]); uv = np.tile(A[:, 6:8], (2, 1)); fb = F[:, ::-1]+n; fb = np.where((F[:, 2] == F[:, 3])[:, None], np.stack([F[:, 2], F[:, 1], F[:, 0], F[:, 0]], -1)+n, fb); wall = np.stack([B[:, 1], B[:, 0], B[:, 0]+n, B[:, 1]+n], -1)
    b = hd.Buf(); b.add(V3, np.concatenate([F, fb, wall]), (np.concatenate([mi, mi, np.where(bm == 1, 1, 2)]), ['capewool', 'capered', 'capefray']), uv); o = b.make(name, 'CapeB1', 50, weld=0); return weigh(o, np.tile(ur[0]+(ur[1]-ur[0])*A[:, 8], 2), np.tile(A[:, 7], 2))

# ------------------------------------------------------------------ weights
CU = dict(A=.05, B=.38, C=.68, D=.96)
def weigh(o, U, Y):
    p = co(o); W = {}; kk = list('ABCD'); c = [CU[k] for k in kk]; tot = {}
    for i, k in enumerate(kk):                                   # share of each chain: soft hat over u
        w = np.ones(len(U))
        if i: w = w*step(c[i-1], c[i], U)
        if i < 3: w = w*(1-step(c[i], c[i+1], U))
        tot[k] = w
    z4 = sum(tot[k]*I(-p[:, 2], [-q[2] for q in rig.CAPE[k]], range(5)) for k in kk); body = 1-step(.02, .85, z4+np.clip((Y-.40)*4, -.4, 0)); body = np.where(Y < .27, 1., body)
    sh = step(.13, .27, p[:, 0])*(1-step(.55, .85, U)*.75); W['Shoulder_L'] = body*sh; W['Chest'] = body*(1-sh)
    for k in kk:
        t = np.clip(I(-p[:, 2], [-q[2] for q in rig.CAPE[k]], range(5)), 0, 4)-.5
        for j in range(4): W[f'Cape{k}{j+1}'] = tot[k]*(1-body)*np.clip(1-np.abs(np.clip(t, 0, 3)-j), 0, 1)
    return group(o, W)

# ------------------------------------------------------------------ neck roll, disc, cords
def roll():
    b = hd.Buf(); out = []
    for i, (pts, r, tw, sd) in enumerate((([(.152, -.246, 1.722), (.172, -.216, 1.760), (.186, -.124, 1.794), (.176, .010, 1.806), (.150, .120, 1.802), (.080, .195, 1.765), (.010, .222, 1.690), (-.010, .205, 1.620)], [.012, .024, .034, .038, .038, .036, .028, .012], 1.1, 1), ([(.128, -.222, 1.728), (.130, -.184, 1.766), (.134, -.095, 1.793), (.134, .045, 1.800), (.092, .142, 1.796), (.010, .182, 1.752), (-.016, .178, 1.690)], [.010, .017, .022, .023, .023, .022, .012], -.9, 7),)):
        P = hd._dense(pts, .0035); n = len(P); s = np.linspace(0, 1, n)[:, None]; T_, S, N = hd._frames(P); a = np.linspace(0, 2*pi, 120, endpoint=False)[None]; rr = I(s, np.linspace(0, 1, len(r)), r); x = a+tw*2*pi*s*.6+.7*noise(s*5, s*0, sd); q = np.mod(x*4/(2*pi)+.5*noise(s*6, np.cos(a)*1.5, sd), 1); lp = np.where(q < .74, (q/.74)**.9, np.cos(pi/2*(q-.74)/.26)); h = rr*(.80+.36*lp+.10*noise(np.cos(a)*2+s*9, np.sin(a)*2, sd+3)); G = P[:, None]+S[:, None]*(np.cos(a)*h)[..., None]+N[:, None]*(np.sin(a)*h)[..., None]
        L = s*n*.0035; uv = np.stack(np.broadcast_arrays(a*rr.max(), L), -1); G = np.concatenate([P[:1, None]+0*G[:1], G, P[-1:, None]+0*G[-1:]]); uv = np.concatenate([uv[:1], uv, uv[-1:]]); b.grid(G, 'capewool', uv, loop_u=True)
    return [b.make('cape_roll', 'Chest', 60)]
def outward(L):
    import bmesh
    for o in L: bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    return L
def disc():
    out = []; b = hd.Buf(); z = _nrm(V((.22, -1., .30))); M = hd.frame(tuple(DISC+z*.030), tuple(z), (1, 0, 0))@Matrix.Scale(1.14, 4); hd._lathe(b, [(0, -.012), (.034, -.012), (.0395, -.008), (.0410, -.003), (.0410, .0035), (.0390, .0060), (.0355, .0062), (.0340, .0048), (.0335, .0030), (.0250, .0030), (.0240, .0044), (.0215, .0044), (.0205, .0030), (.0135, .0030), (.0125, .0060), (.0100, .0078), (.0062, .0080), (.0055, .0100), (.0035, .0112), (0, .0114)], M, 'oldbronze', 96)
    for i in range(24): t = 2*pi*i/24; hd._block(b, M@R(t, 4, 'Z')@T((.0292, 0, .0032)), (.0060, .0022, .0018), 'oldbronze', .0005)
    for i in range(3): t = 2*pi*i/3+.5; hd._block(b, M@R(t, 4, 'Z')@T((.0172, 0, .0036)), (.0070, .0034, .0024), 'oldbronze', .0007)
    out.append(b.make('cape_disc', 'Chest', 32)); o = V(M.translation)
    for i, (dx, l) in enumerate(((-.014, .135), (.016, .125))):                                 # two plaited cords, each with its tassel
        a = o+V((dx*.7, -.004, -.040)); p = [tuple(a+V((0, .010, .012))), tuple(a), tuple(a+V((dx*.25, -.006, -l*.5))), tuple(a+V((dx*.35, -.006, -l)))]; out.append(rope(f'cape_cord{i}', p, .0080, 'Brooch1', 3, .034, ('silkrope',), 10)); out.append(tassel(f'cape_tassel{i}', tuple(V(p[-1])+V((0, 0, -.006))), (dx*.4, -.02, -1), 'Brooch1', .082, .0150, 'silkrope', 34, i))
        out[-1].data.materials.clear(); [out[-1].data.materials.append(hd.mat('silkrope')) for _ in (0,)]
    return out

# ------------------------------------------------------------------ all
def build():
    hd.part('cape'); A = start(150, 220); M = start(110, 160, .17, .74, .72, .021, 1.0, 9.5, 5); B = start(130, 130, .07, 1., .52, .044, 1.42, 5.6, 3); wear = lambda X, Y, s: .010*fbm(X*7, Y*26, s)+.016*noise(X*45, Y*170, s+1)+.013*noise(X*190, Y*70, s+2)+.014*fbm(X*22, Y*22, s+3)
    def low(X, Y, U, base): c = base-.17-.02*np.sin(X*5); return np.maximum(.033-np.abs(Y-c), .006-np.abs(Y-c-.050))+wear(X, Y, 61)-.004
    def high(X, Y, U, base): c = base-.030; return np.maximum(.026-np.abs(Y-c), .005-np.abs(Y-c+.042))+wear(X, Y, 81)-.003-.10*step(.70, .90, U)-.05*(1-step(.10, .22, Y))
    under = cloth('cape_long', A, .0036, lambda u: I(u, [0, .12, .30, .42, .62, .85, 1.], [1.10, 1.12, 1.22, 1.45, 1.52, 1.44, 1.20]), .36, 11, low); mid = cloth('cape_mid', M, .0036, lambda u: I(u, [0, .3, .7, 1.], [.66, .76, .80, .62]), .17, 23, lambda X, Y, U, b_: 0*X-1, nh=14, rip=.30, slits=4, ur=(.17, .74))
    over = cloth('cape_short', B, .0034, lambda u: I(u, [0, .2, .45, .7, 1.], [.36, .47, .54, .55, .46]), .13, 37, high, front=1.5, nh=12, rip=.13, slits=5, ur=(.07, 1.))
    return [under, mid, over]+outward(roll()+disc())
if __name__ == '__main__' and 'preview' in sys.argv:
    import bpy; hd.reset(); O = build(); hd.stats(O); D = dummy(bpy); X = O+[D]; c = (.28, .05, 1.10)
    if 'close' in sys.argv: hd.render('cape_close.png', X, [((.27, -.12, 1.62), 1.35, 5, 6), ((.45, .1, .62), 1.5, 20, 3), ((.25, .1, 1.6), 1.4, 150, 25)], 900, 900, 64, .6)
    else: hd.render('cape.png', X, [(c, 3.9, a, 4) for a in (0, 40, 90, 180)], 640, 1100, 40, .9)
