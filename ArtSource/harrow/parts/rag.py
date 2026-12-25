"""torn heavy cloth from a grid of points: noise, folds, tears, stitches, loose threads (tools of the knight's cape)"""
import hd, bpy, numpy as np
from math import pi, radians
from hd import V, step, _nrm

# ------------------------------------------------------------------ small numpy tools
def _hash(i, j, k): h = (i*374761393+j*668265263+k*1274126177) & 0xffffffff; h = ((h ^ (h >> 13))*1274126177) & 0xffffffff; return ((h ^ (h >> 16)) & 0xffff)/65535.
def noise(x, y, seed=0):
    """smooth value noise -1..1"""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); a, b = x-i, y-j; a = a*a*a*(a*(a*6-15)+10); b = b*b*b*(b*(b*6-15)+10); h = lambda p, q: _hash(i+p, j+q, seed)
    return ((h(0, 0)*(1-a)+h(1, 0)*a)*(1-b)+(h(0, 1)*(1-a)+h(1, 1)*a)*b)*2-1
def fbm(x, y, seed=0, o=3, g=.5): return sum(noise(x*2**k, y*2**k, seed+17*k)*g**k for k in range(o))/sum(g**k for k in range(o))
def catmull(P, t):
    """smooth curve through P at t 0..1, uniform in the control points"""
    P = V(P); P = np.concatenate([[2*P[0]-P[1]], P, [2*P[-1]-P[-2]]]); n = len(P)-3; q = np.clip(np.asarray(t, float), 0, 1)*n; i = np.minimum(q.astype(int), n-1); f = (q-i)[..., None]; a, b, c, d = P[i], P[i+1], P[i+2], P[i+3]
    return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3)
def resample(G, r, c):
    """bicubic lookup of a grid (rows, cols, k) at fractional rows r and columns c (1D arrays)"""
    def ax(G, q): n = len(G); i = np.clip(np.floor(q).astype(int), 0, n-2); f = (q-i).reshape(-1, *[1]*(G.ndim-1)); E = np.concatenate([2*G[:1]-G[1:2], G, 2*G[-1:]-G[-2:-1]]); a, b, c_, d = E[i], E[i+1], E[i+2], E[i+3]; return .5*(2*b+(c_-a)*f+(2*a-5*b+4*c_-d)*f**2+(3*b-a-3*c_+d)*f**3)
    return ax(ax(G, r).swapaxes(0, 1), c).swapaxes(0, 1)
def normals(P): return _nrm(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)))
def pipe(x): """fold profile -1..1 with period 1: round crest, narrow valley"""; c = .5+.5*np.cos(2*pi*x); return 2*c**.72-1.1

def tent(x, e=.018):
    """fold of heavy cloth: narrow ridge, hollow flanks, V valley; -0.9..1"""
    t = 2*np.mod(x+.5, 1)-1; return 2.1*np.maximum(1-np.sqrt(t*t+e), 0)**1.25-.9
def lap(x):
    """overlapping layers: long flat rise, then a sudden edge"""
    t = np.mod(x, 1); return np.where(t < .84, (t/.84)**1.2, ((1-t)/.16)**.7)

# ------------------------------------------------------------------ own cloth materials (hd.mat finds them by name once this module is imported)
def _woven(a, b, stain, worn, dust, k_worn, k_dust):
    def fn(N, co):
        h, w, _, _ = hd._twill(N, .00115); q = N.n('ShaderNodeSeparateXYZ'); N.set(q.inputs[0], co); z = q.outputs[2]; big = N.noise(co, 5, 6, .68); mid = N.noise(co, 24, 6, .7); slub = N.noise(N.vm('MULTIPLY', co, (260, 260, 16)), 1., 3, .6); fuzz = N.noise(co, 520, 3, .7); cav = N.sub(1., N.ao(.055)); lin = hd._lin
        ridge = N.add(N.mul(N.sub(1., N.ao(.020, True)), .75), N.mul(N.sub(1., N.ao(.006, True)), .55)); ridge = N.ramp(N.add(ridge, N.mul(N.sub(mid, .5), .30)), .34, .92); low = N.mul(N.ramp(z, .95, .38), N.ramp(N.add(N.mul(big, .6), N.mul(mid, .4)), .36, .62, .25, 1.))
        c = N.mix(N.ramp(big, .32, .68), lin(a), lin(b)); c = N.mix(N.mul(N.ramp(N.noise(N.vm('ADD', co, (3.1, 0, 7)), 7, 5, .7), .48, .66), .55), c, lin(stain)); c = N.mix(N.mul(low, k_dust), c, lin(dust)); c = N.mix(N.mul(N.mul(ridge, N.ramp(fuzz, .25, .6, .5, 1.)), k_worn), c, lin(worn))
        c = N.vm('SCALE', c, scale=N.mul(N.mul(N.ramp(h, .1, 1., .40, 1.20), N.f(w, .84, 1.12)), N.ramp(slub, .3, .7, .72, 1.25))); c = N.mix(N.ramp(cav, .18, .85, 0., .85), c, (.0022, .0018, .0019))
        return dict(color=c, metal=0., rough=N.add(.80, N.mul(N.sub(mid, .5), .22)), height=N.add(N.mul(h, .55), N.add(N.mul(slub, .35), N.mul(fuzz, .25))), dist=.0012, spec=.30)
    return fn
hd.RECIPE.update(cape_cloth=_woven('0a0c0c', '15181a', '0b1512', '4b504e', '2c2e2a', .34, .30), cape_lining=_woven('0d1715', '182925', '080f0d', '4a5f58', '2c3530', .36, .30), cape_fray=_woven('1a1c1b', '2b2d2a', '141d19', '5c5d56', '41403a', .3, .4))
def _sheen():
    for n in ('cape_cloth', 'cape_lining', 'cape_fray'):
        for q in hd.mat(n).node_tree.nodes:
            if q.type == 'BSDF_PRINCIPLED': q.inputs['Sheen Weight'].default_value = .07; q.inputs['Sheen Roughness'].default_value = .38

def _quads(m, n, o=0): I = np.arange(m*n).reshape(m, n)+o; return np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
# ------------------------------------------------------------------ from sheet to torn cloth
def _smooth_edge(f, seed, X, h, a=.007, b=.0026): return f+a*fbm(X*26, h*22, seed, 3)+.6*a*np.abs(noise(X*75, h*40, seed+7))+b*noise(X*210, h*150, seed+3)-.3*a
def _notches(X, h, N, seed):
    """slits and wedge tears from the hem. N rows (x, depth, half width at the mouth); X, h in metres (h = height above the uncut hem)"""
    f = np.full(X.shape, 9.)
    for i, (x, d, w) in enumerate(N): t = np.clip(h/d, 0, 1); c = x+.035*noise(h*7, 0*h+i*3.7, seed)*np.minimum(h/.05, 1); f = np.minimum(f, np.where(h < d, np.abs(X-c)-w*(1-t)**.75-.0006, np.hypot(X-c, h-d)))
    return f
def _holes(X, h, H, seed):
    f = np.full(X.shape, 9.)
    for i, (x, y, r, e) in enumerate(H): dx, dy = X-x, (h-y)/e; a = np.arctan2(dy, dx); f = np.minimum(f, np.hypot(dx, dy)-r*(1+.45*noise(a*1.6+9, 0*a+i, seed)+.18*noise(a*5+20, 0*a+i, seed+1)))
    return f
def _reach(f):
    """removes scraps that are not connected with the top"""
    ok = f > 0; m = np.zeros_like(ok); m[0] = ok[0]
    while True:
        k = m.copy()
        for _ in range(12): k[1:] |= k[:-1]; k[:-1] |= k[1:]; k[:, 1:] |= k[:, :-1]; k[:, :-1] |= k[:, 1:]; k &= ok
        if (k == m).all(): break
        m = k
    return np.where(ok & ~m, -np.abs(f)-1e-4, f)
def _clip(f):
    """marching over a grid field: (vertex rows as (i, j, t) pairs, faces). Returns A, B, T (vertex = A*(1-T)+B*T, flat indices) and quads"""
    m, n = f.shape; g = f.ravel(); g = np.where(np.abs(g) < 1e-5, 1e-5, g); Q = _quads(m, n); s = (g[Q] > 0).sum(1); full = Q[s == 4]; C = Q[(s > 0) & (s < 4)]; T = np.concatenate([C[:, [0, 1, 2]], C[:, [0, 2, 3]]]); k = (g[T] > 0).sum(1); T = T[k > 0]; k = k[k > 0]; F = [full]; E = []
    t3 = T[k == 3]; F.append(t3[:, [0, 1, 2, 2]]); base = m*n; keys = []
    def roll(T, pos): r = np.argmax((g[T] > 0) == pos, 1); return np.take_along_axis(T, (r[:, None]+np.arange(3)) % 3, 1)
    a = roll(T[k == 1], True); b = roll(T[k == 2], False)      # a: first vertex inside; b: first vertex outside
    ed = np.concatenate([a[:, [0, 1]], a[:, [0, 2]], b[:, [0, 1]], b[:, [0, 2]]]); ed = np.sort(ed, 1); u, inv = np.unique(ed, axis=0, return_inverse=True); inv = inv.reshape(-1)+base; na, nb = len(a), len(b)
    F.append(np.stack([a[:, 0], inv[:na], inv[na:2*na], inv[na:2*na]], 1)); o = 2*na; F.append(np.stack([inv[o:o+nb], b[:, 1], b[:, 2], inv[o+nb:]], 1)); F = np.concatenate(F)
    A = np.concatenate([np.arange(base), u[:, 0]]); B = np.concatenate([np.arange(base), u[:, 1]]); t = np.concatenate([np.zeros(base), g[u[:, 0]]/(g[u[:, 0]]-g[u[:, 1]])]); used = np.unique(F); re = np.full(len(A), -1); re[used] = np.arange(len(used)); return A[used], B[used], t[used], re[F]
def _border(F):
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); e = e[e[:, 0] != e[:, 1]]; k = np.sort(e, 1); _, i, c = np.unique(k[:, 0]*(F.max()+1)+k[:, 1], return_index=True, return_counts=True); return e[i[c == 1]]
def tubes(b, P, r, mat, sides=5):
    """many thin threads at once: P (threads, points, 3), r (threads, points)"""
    if not len(P): return
    K, n = P.shape[:2]; t = _nrm(np.gradient(P, axis=1)); up = np.zeros((K, 1, 3)); up[np.arange(K), 0, np.abs(t[:, n//2]).argmin(1)] = 1; x = _nrm(np.cross(t, up)); y = np.cross(t, x); a = np.linspace(0, 2*pi, sides, endpoint=False)
    R = P[:, :, None]+r[:, :, None, None]*(np.cos(a)[None, None, :, None]*x[:, :, None]+np.sin(a)[None, None, :, None]*y[:, :, None]); I = np.arange(K*n*sides).reshape(K, n, sides); J = np.roll(I, -1, 2)
    f = np.stack([I[:, :-1], J[:, :-1], J[:, 1:], I[:, 1:]], -1).reshape(-1, 4); b.add(R.reshape(-1, 3), f, mat, np.stack([np.tile(a*.001, K*n), np.repeat(np.arange(K*n)*.001, sides)], -1))
class Sheet:
    """fine sheet: positions G, coordinates of the rest cloth, tear field"""
    def __init__(s, G, U, v, X, h, d, f, relief, seed, curl=1.):
        s.U, s.v, s.X, s.Xn, s.h, s.d, s.seed = U, v, X, X, h, d, seed; n = normals(G); n = n*np.sign((n*(G*(1, 1, 0)+(0, .02, .0))).sum()); f = _reach(f); s.f = f; e = np.clip(f, 0, .08)
        cur = step(.075, 0, e)**2*curl; G = G+n*(cur*(.016*noise(X*9, h*5, seed+50)+.010*noise(X*27, h*11, seed+51)))[..., None]; s.G = G; s.n = n; s.top = G+n*(relief+.0018*(.35+.65*step(0, .016, e)))[..., None]; s.bot = G+n*(relief*.7-.0018*(.35+.65*step(0, .016, e)))[..., None]
    def at(s, A, r, c): return resample(A if A.ndim == 3 else A[..., None], r, c)
    def look(s, A, r, c):
        """bilinear, for scattered points"""
        m, n = A.shape[:2]; r, c = np.clip(r, 0, m-1.001), np.clip(c, 0, n-1.001); i, j = r.astype(int), c.astype(int); a, b = r-i, c-j
        if A.ndim == 3: a, b = a[..., None], b[..., None]
        return (A[i, j]*(1-a)+A[i+1, j]*a)*(1-b)+(A[i, j+1]*(1-a)+A[i+1, j+1]*a)*b
    def mesh(s, name):
        A, B, t, F = _clip(s.f); mixv = lambda M: M.reshape(len(s.f.ravel()), -1)[A]*(1-t[:, None])+M.reshape(len(s.f.ravel()), -1)[B]*t[:, None]; p, q = mixv(s.top), mixv(s.bot); uv = mixv(np.stack([s.Xn, s.d], -1)); k = len(p); e = _border(F); s.edge = mixv(np.stack(np.meshgrid(np.arange(s.f.shape[0]), np.arange(s.f.shape[1]), indexing='ij'), -1).astype(float))[e[:, 0]]
        nn = np.cross(p[F[:, 1]]-p[F[:, 0]], p[F[:, 2]]-p[F[:, 0]]); flip = (nn*(p-q)[F[:, 0]]).sum() < 0; F1 = F[:, ::-1] if flip else F; e1 = e[:, ::-1] if flip else e
        Fa = np.concatenate([F1, F1[:, ::-1]+k, np.stack([e1[:, 1], e1[:, 0], e1[:, 0]+k, e1[:, 1]+k], 1)]); m = np.concatenate([np.zeros(len(F), int), np.ones(len(F), int), np.zeros(len(e), int)]); b = hd.Buf(); b.add(np.concatenate([p, q]), Fa, (m, ['cape_cloth', 'cape_lining']), np.concatenate([uv, uv])); o = b.make(name, 'Chest', 180, weld=0); s.uv = mixv(np.stack([s.U, s.v], -1)); s.uv = np.concatenate([s.uv, s.uv]); return o
    def stitch(s, b, W, line, gap=.0085, ln=.0056, r=.00062, mat='cape_fray', W_=None):
        """running stitch along a line of (row, col) points"""
        q = V(line); P = s.look(s.top, q[:, 0], q[:, 1]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); a = np.arange(gap, L[-1]-gap, gap)
        if not len(a): return
        T = a[:, None]+np.linspace(-.5, .5, 4)*ln; r_, c_ = np.interp(T, L, q[:, 0]), np.interp(T, L, q[:, 1]); ok = s.look(s.f, r_, c_).min(1) > .004; r_, c_ = r_[ok], c_[ok]
        if len(r_): lift = np.array([-.0004, .0009, .0009, -.0004]); tubes(b, s.look(s.top, r_, c_)+s.look(s.n, r_, c_)*lift[None, :, None], np.full(r_.shape, r)*np.array([.7, 1, 1, .7]), mat, 4); W.append(np.repeat(np.stack([s.look(s.U, r_, c_), s.look(s.v, r_, c_)], -1).reshape(-1, 2), 4, 0))
    def threads(s, b, W, n_fringe, n_long, hole_threads=()):
        rng = np.random.default_rng(s.seed); m, n = s.f.shape; E = s.edge; E = E[(E[:, 0] > 2) & (E[:, 1] > 1.5) & (E[:, 1] < n-2.5) & (E[:, 0] < m-1.5)]
        for K, lo, hi, r0, k in ((n_fringe, .004, .016, .00045, 5), (n_long, .02, .085, .0008, 12)):
            if not len(E): break
            q = E[rng.integers(0, len(E), K)]; r_, c_ = q[:, 0], q[:, 1]; p = s.look(s.G, r_, c_); dn = _nrm(s.look(s.G, r_+2, c_)-s.look(s.G, r_-2, c_)); sd = _nrm(s.look(s.G, r_, c_+2)-s.look(s.G, r_, c_-2)); g0 = np.stack([s.look(s.f, r_+.5, c_)-s.look(s.f, r_-.5, c_), s.look(s.f, r_, c_+.5)-s.look(s.f, r_, c_-.5)], -1); g0 = g0/(np.linalg.norm(g0, axis=1, keepdims=True)+1e-9)
            out = _nrm(-dn*g0[:, :1]-sd*g0[:, 1:]+rng.normal(0, .35, (K, 3))); L = lo+(hi-lo)*rng.random(K)**2.2; t = np.linspace(0, 1, k); g = np.array((0, .15, -1.)); ph = rng.random((K, 2))*6.3; w = .0035 if k > 6 else .0012; P = p[:, None]+(out[:, None]*(t-.55*t**2)[None, :, None]+g*(.75*t**1.6)[None, :, None])*L[:, None, None]
            P -= out[:, None]*.002; P += sd[:, None]*(w*t*np.sin(ph[:, :1]+t*7))[..., None]+s.look(s.n, r_, c_)[:, None]*(w*t*np.cos(ph[:, 1:]+t*6))[..., None]; tubes(b, P, np.maximum(r0*(1-.6*t)[None]*(.7+.6*rng.random((K, 1))), .0002), 'cape_fray', 4); uv = np.stack([s.look(s.U, r_, c_), s.look(s.v, r_, c_)], -1); W.append(np.repeat(uv, k*4, 0))
        for x, y, r, e in hole_threads:                     # loose warp and weft left across the holes
            i, j = np.unravel_index(np.argmin((s.X-x)**2+(s.h-y)**2), s.X.shape); px = abs(s.X[i, min(j+4, n-1)]-s.X[i, max(j-4, 0)])/8+1e-6; py = abs(s.h[min(i+4, m-1), j]-s.h[max(i-4, 0), j])/8+1e-6; K = int(3+r*160); t = np.linspace(-1, 1, 9); R, C = [], []
            for a in range(K): o = rng.uniform(-.8, .8)*r; w = rng.random() < .45; sl = rng.normal(0, .25)*r; R.append(i+((o+sl*t)/py*e if w else t*r*e*1.25/py)); C.append(j+(t*r*1.35/px if w else (o+sl*t)/px))
            R, C = np.clip(R, 0, m-1.01), np.clip(C, 0, n-1.01); P = s.look(s.G, R, C)+np.array((0, 0, -1.))*((1-t**2)*rng.random((K, 1))*r*.35)[..., None]; tubes(b, P, np.full(R.shape, .0005), 'cape_fray', 4); W.append(np.repeat(np.stack([s.look(s.U, R, C), s.look(s.v, R, C)], -1).reshape(-1, 2), 4, 0))
def _wrinkles(s, d, seed, k=1.):
    a = .55+.9*step(-.2, .5, fbm(s*4, d*3, seed+9)); w = .0026*fbm(s*17+1.4*noise(s*5, d*6, seed), d*6, seed+1, 3); r = 1-2*np.abs(noise(s*26+1.6*noise(s*9, d*14, seed+2), d*17+noise(s*13, d*8, seed+3), seed+4)); return k*(a*(w+.0016*np.maximum(r, 0)**2)+.0007*fbm(s*70, d*60, seed+5, 2))
def _low(P, k, w):
    """smooths the sheet k times where w is 1 (fixed at the edges)"""
    for _ in range(k): Q = P.copy(); Q[1:-1, 1:-1] = (P[1:-1, 1:-1]*4+2*(P[:-2, 1:-1]+P[2:, 1:-1]+P[1:-1, :-2]+P[1:-1, 2:])+P[:-2, :-2]+P[2:, 2:]+P[:-2, 2:]+P[2:, :-2])/16; Q[1:-1, 0] = (P[:-2, 0]+2*P[1:-1, 0]+P[2:, 0])/4; Q[1:-1, -1] = (P[:-2, -1]+2*P[1:-1, -1]+P[2:, -1])/4; P = P+(Q-P)*w[..., None]
    return P
