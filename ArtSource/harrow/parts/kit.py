"""Harrow's own shape tools on top of hd.py: free blades and feathers, ribs, soft weights by height, material swaps."""
import hd, numpy as np
from math import pi, radians, cos, sin
from hd import V, step, _nrm
from mathutils import Matrix
def smooth(P, n):
    """dense smooth polyline with n points through P"""
    return hd.curve(P)(np.linspace(0, 1, n))
def sheet(b, C, S, N, w, h, th, mat, nu=21, wl=None, edge=.0007, vs=1., power=.75):
    """closed blade along the centre line C with side vectors S and normals N (all n,3). w(t) half width (wl: other half), h(x, t, s) height of the
    skin over the centre plane (x = signed metres from the middle, s = -1..1), th(s, t) thickness. mat: a name, or fn(sm, tm) -> (index array, names)"""
    n = len(C); t = np.linspace(0, 1, n)[:, None]; q = np.linspace(-1, 1, nu); q = np.sign(q)*np.abs(q)**power; s = q[None]*np.ones((n, 1)); wr = w(t[:, 0])[:, None]; wL = (wl or w)(t[:, 0])[:, None]; x = np.where(s > 0, s*wr, s*wL)
    H = h(x, t, s); T = np.maximum(th(s, t), edge); top = C[:, None]+S[:, None]*x[..., None]+N[:, None]*(H+T/2)[..., None]; bot = C[:, None]+S[:, None]*x[..., None]+N[:, None]*(H-T/2)[..., None]
    P = np.concatenate([top, bot[:, ::-1]], 1); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])*vs; X = np.concatenate([x, x[:, ::-1]], 1); uv = np.stack([X, np.broadcast_to(L[:, None], X.shape)], -1)
    if not isinstance(mat, str): sm = np.concatenate([s, s[:, ::-1]], 1); I = mat[0](sm, t*np.ones_like(sm)); mat = (np.asarray(I)[:-1].reshape(-1), mat[1])
    flip = np.sign((np.cross(S, C[-1]-C[0])*N).sum()) < 0; b.grid(P, mat, uv, loop_u=True, flip=not flip)
    for k, fl in ((0, True), (-1, False)):
        m = P[k].mean(0); c = P.shape[1]; i = np.arange(c); b.add(np.concatenate([P[k], m[None]]), np.stack([i, (i+1) % c, np.full(c, c), np.full(c, c)], -1), mat if isinstance(mat, str) else mat[1][0], None, fl ^ (not flip))
def frames(C, up):
    """tangent, side, normal along C; the normal stays near up (3 or n,3)"""
    T = _nrm(np.gradient(C, axis=0)); N = _nrm(np.broadcast_to(V(up), C.shape)-T*(np.broadcast_to(V(up), C.shape)*T).sum(-1, keepdims=True)); return T, np.cross(T, N), N
def feather(b, root, d, out, L, W, curl=.12, drop=0., rng=None, mat='black', trim='black2', th=.0030, twist=0., nv=None):
    """forged feather blade: lancet leaf, raised quill, fine barbs cut into the steel, ground edges, a nick or two. d = direction, out = outside"""
    rng = rng or np.random.default_rng(0); n = nv or max(40, int(L/.0030)); t = np.linspace(0, 1, n); d = _nrm(V(d)); out = _nrm(V(out)-d*(V(out)@d)); C = V(root)+d*(L*t)[:, None]+out*(L*(curl*(np.sin(pi*t*.55)*.6-t**2.2*.9)))[:, None]+V((0, 0, -1))*(drop*L*t**2)[:, None]
    T, S, N = frames(C, out); a = radians(twist)*t; S, N = S*np.cos(a)[:, None]+N*np.sin(a)[:, None], N*np.cos(a)[:, None]-S*np.sin(a)[:, None]
    nick = [(rng.uniform(.35, .85), rng.uniform(.10, .26), rng.integers(0, 2)) for _ in range(rng.integers(1, 4))]
    def w(t, sd):
        q = np.clip((t-.42)/.58, 0, 1); o = W*(.40+.60*step(0, .38, t))*np.maximum(1-q**2.3, 0)**.85+.0003
        for a, k, s in nick:
            if s == sd: e = (t-a)/.09; o = o*(1-k*np.where((e > 0) & (e < 1), np.clip(1-e, 0, 1)**1.2, 0))
        return o
    p = rng.uniform(0, 1); bw = lambda t: .0024*(1-.72*t)+.0004
    def h(x, t, s): ax = np.abs(x); r = np.exp(-(x/bw(t))**2); barb = np.sin(2*pi*((t*L-ax*1.25)/.0062+p)); return -.17*W*s*s+.0030*(1-.6*t)*r+.00060*np.clip(barb*1.8, -1, 1)*(1-r)*step(1, .86, np.abs(s))-.0006*np.exp(-((ax-bw(t)*2.1)/.0011)**2)
    sheet(b, C, S, N, lambda t: w(t, 0), h, lambda s, t: th*(1-.55*t)*np.minimum(1, (1-np.abs(s))/.22+.10), mat, 27, lambda t: w(t, 1)); return C, S, N
def wz(o, rows, axis=2):
    """soft weights along one axis: rows [(coordinate, bone)] in rising order, linear in between (smoothed)"""
    n = len(o.data.vertices); c = np.empty(n*3); o.data.vertices.foreach_get('co', c); z = c.reshape(-1, 3)[:, axis]; put(o, field(z, rows)); return o
def field(z, rows):
    W = {}; r = rows
    for i, (a, b) in enumerate(r):
        w = np.ones(len(z)); 
        if i > 0: w = w*step(r[i-1][0], a, z)
        if i < len(r)-1: w = w*(1-step(a, r[i+1][0], z))
        W[b] = W.get(b, 0)+w
    return W
def put(o, W, lv=48):
    """vertex groups from {bone: weights}, at most four, normalised"""
    k = list(W); M = np.stack([np.broadcast_to(W[x], len(o.data.vertices)) for x in k], 1).astype(float); M[M < 0] = 0
    if len(k) > 4: M[M < np.sort(M, 1)[:, -4][:, None]] = 0
    M /= np.maximum(M.sum(1, keepdims=True), 1e-9); L = np.round(M*lv).astype(int); L[np.arange(len(L)), L.argmax(1)] += lv-L.sum(1); o.vertex_groups.clear()
    for i, x in enumerate(k):
        if not L[:, i].any(): continue
        g = o.vertex_groups.new(name=x)
        for q in np.unique(L[:, i]):
            if q: g.add(np.nonzero(L[:, i] == q)[0].tolist(), q/lv, 'REPLACE')
    o['bones'] = 'weights'; o['bone'] = max(k, key=lambda x: M[:, k.index(x)].sum()); return o
def verts(o): c = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', c); return c.reshape(-1, 3)
def swap(objs, **m):
    """exchange materials: swap(objs, steel='black')"""
    for o in objs:
        for i, q in enumerate(o.data.materials):
            if q['hd'] in m: o.data.materials[i] = hd.mat(m[q['hd']])
    return objs
def mirror(objs):
    """hd.mirror, but the weights of soft pieces change sides as well"""
    n = len(objs); A = hd.mirror(objs); sw = lambda k: k[:-2]+{'_L': '_R', '_R': '_L'}.get(k[-2:], k[-2:])
    for o, q in zip(objs, A[n:]):
        if o.get('bones') != 'weights': continue
        q['bones'] = 'weights'; m = len(o.vertex_groups)
        while len(q.vertex_groups) > m: q.vertex_groups.remove(q.vertex_groups[-1])
        if len(q.vertex_groups) == m:
            nm = [g.name for g in o.vertex_groups]
            for i in range(m): q.vertex_groups[i].name = f'tmp{i}'
            for i, k in enumerate(nm): q.vertex_groups[i].name = sw(k)
    return A
def det(*objs):
    """small things that only live in the relief of the game mesh"""
    L = []
    for o in objs: L += det(*o) if isinstance(o, (list, tuple)) else [o]
    for o in L: o['det'] = 1
    return L
