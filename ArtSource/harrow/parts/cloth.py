"""Harrow's robe: a mantle in two torn layers round the shoulders, a long cape that splits into five strips, five skirt strips from the belt.
Everything hangs behind the legs. Built from folded sheets (no simulation), torn, stitched and frayed with rag.py."""
import os, sys, time; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hd, numpy as np
from math import *
from hd import V, step, _nrm
import kit, rag, sk
from rag import noise, fbm, tent, lap, pipe, Sheet, normals
def out_n(P, c=(0, .0, 0)): n = normals(P); return n*np.sign((n*((P-V(c))*(1, 1, 0)+(0, .02, .001))).sum())
def arc(P):
    X = np.concatenate([np.zeros((len(P), 1)), np.cumsum(np.maximum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1e-5), axis=1)], 1); D = np.concatenate([np.zeros((1, P.shape[1])), np.cumsum(np.maximum(np.linalg.norm(np.diff(P, axis=0), axis=2), 1e-5), axis=0)]); return X, D
def torn(name, P, U, v, f, relief, seed, W, fringe=(1200, 60), hem=.013, curl=.5, sides_=True, holes=()):
    """sheet object with hem, stitches and threads; W(u, v) -> {bone: weight}"""
    X, D = arc(P); h = D[-1:]-D; Xr = X[len(P)*2//3][None]*np.ones((len(P), 1)); S = Sheet(P, U, v, Xr, h, D, f, relief, seed, curl); S.X = Xr; o = S.mesh(name); kit.put(o, W(S.uv[:, 0], S.uv[:, 1])); b = hd.Buf(); R = []; m, n = f.shape
    if sides_:
        rr = np.arange(3, m-1.)
        for rev in (0, 1): S.stitch(b, R, np.stack([rr, [np.interp(X[int(k), -1]-hem if rev else hem, X[int(k)], np.arange(n)) for k in rr]], 1), .0100, .0064, .0008)
    S.threads(b, R, *fringe, holes); t = b.make(name+'_threads', o['bone'], 180, weld=0); uv = np.concatenate(R); kit.put(t, W(uv[:, 0], uv[:, 1])); t['det'] = 1; return [o, t]
# ------------------------------------------------------------------ mantle
def mantle(k):
    """layer k (0 lower and longer, 1 upper). u runs from the left front edge round the back to the right front edge"""
    NR, NK = 150, 620; u, v = np.meshgrid(np.linspace(0, 1, NK), np.linspace(0, 1, NR)); a0 = (30, 22)[k]; a = a0+(360-2*a0)*u; r = np.radians(a); sx = np.abs(np.sin(r)); fr = np.maximum(np.cos(r), 0)
    dz = (.012, .030)[k]; T_ = lambda q, *y: np.interp(q, np.linspace(0, 1, len(y)), y); g = (.90, .60)[k]
    rx = T_(v*g, .118, .160, .212, .268, .314, .338, .348); ry = T_(v*g, .112, .136, .158, .182, .200, .212, .220); z = T_(v*g, 1.862, 1.886, 1.892, 1.880, 1.846, 1.795, 1.735)+dz*(1-.4*v)-.050*(1-sx)*step(.1, .7, v*g)-.022*fr*v
    P = np.stack([rx*np.sin(r), .018-ry*np.cos(r)+0*r, z], -1); P = rag._low(P, 8, np.ones(P.shape[:2])); n = out_n(P)*1.; n = np.where((n[..., 2:] < 0) & (v[..., None] < .5), -n, n)
    d = np.abs(a-180); w = a/19.+.9*noise(a/26., v*1.7, 5+k)+.25*noise(a/9., v*2, 6+k); amp = (.004+.020*step(.10, .9, v))*(.65+.45*noise(a/21., v*2.2, 7+k)); f = tent(w, .045)*amp+tent(a/7.1+noise(a/15., v*3, 8+k), .06)*.0030*step(.05, .4, v); swag = tent(v*3.1+.35*np.cos(2*r)+.6*noise(a/40., v*2, 9+k), .06)*.0065*step(.0, .2, v)*(1-step(.55, .95, v)); P = P+n*(f+swag)[..., None]
    X, D = arc(P); h = D[-1:]-D; Xr = X[NR*2//3][None]*np.ones((NR, 1)); Wd = Xr[0, -1]; rng = np.random.default_rng(50+k); N = []; x = .02
    while x < Wd-.02: N.append((x, rng.choice([.03, .055, .09, .13], p=[.35, .3, .22, .13])*rng.uniform(.8, 1.2), rng.uniform(.006, .026))); x += rng.uniform(.035, .10)
    base = .012+.075*np.abs(fbm(Xr*4+3, 0*h, 52+k, 2))+.030*np.abs(noise(Xr*13, 0*h, 53+k)); H = [(Wd*rng.uniform(.08, .92), rng.uniform(.07, .12), rng.uniform(.005, .012), rng.uniform(1.2, 1.7)) for _ in range(6)]
    t = np.minimum(np.minimum(h-base, rag._notches(Xr, h, N, 54+k)), rag._holes(Xr, h, H, 55+k)); t = rag._smooth_edge(t, 56+k, Xr, h, .010, .003); side = np.minimum(X, X[:, -1:]-X); t = np.minimum(t, side+.004+.004*noise(h*25, 0*h, 57+k)); t[:4] = 1.
    z_ = rag._wrinkles(Xr, D, 58+k, 1.2); hm = side; z_ += .0016*(1-step(.017, .020, hm))
    def W(u, v): a = np.radians(a0+(360-2*a0)*u); s = np.sin(a); q = step(.45, .9, np.abs(s))*step(.15, .7, v*g); nk = 1-step(.0, .18, v); return {'Chest': (1-q)*(1-nk*.6), 'Neck': nk*.6*(1-q), 'Pauldron_L': q*(s > 0), 'Pauldron_R': q*(s <= 0)}
    return torn(f'cloth_mantle{k}', P, u, v, t, z_, 60+k, W, (1500, 90), .016, .6, True, H)
# ------------------------------------------------------------------ cape
def cape_f(e, v):
    """centre surface; e = -1.25 .. 1.25 across (+ = its right), v = 0 at the shoulders .. 1"""
    x = -e*(.150+.36*v); y = .125+.045*(1-e*e)*(1-v)+.20*v-.05*np.abs(e)*v-.075*np.maximum(np.abs(e)-.8, 0)*(1-v); return np.stack([x, y, 1.80-1.50*v+0*e], -1)
CUTS = (-.76, -.27, .24, .74)
def cape():
    NR, NK = 460, 640; E0 = 1.28; u, v = np.meshgrid(np.linspace(-E0, E0, NK), np.linspace(0, 1.10, NR)); wob = lambda q: .11*noise(q*3.1, u*0+2, 80); e = u; P = cape_f(e, v)
    n = out_n(P, (0, -.2, 0)); g = step(0, .55, v); x = e+.05*v*noise(e*2.2, v*1.8, 11); w = x*3.7+1.0*noise(x*2.3, v*.7, 21)+.35*noise(x*5, v*1.6, 22); amp = (.012+.048*g)*(.66+.55*noise(x*2.6, v*1.9, 31)); f = (.55*pipe(w)+.45*tent(w, .05))*amp+pipe(x*13.7+1.2*noise(x*3.9, v*1.1, 41))*(.0085-.0035*g)*(.6+.5*noise(x*5, v*2.4, 43)); du = _nrm(np.gradient(P, axis=1))
    sw = tent(v*9-1.2*(1-(e/1.2)**2)+.6*noise(e*2.4, v*3, 44), .06)*.010*step(.02, .08, v)*(1-step(.22, .40, v))          # sagging swags below the nape
    P = P+n*(f+sw)[..., None]+du*(np.cos(2*pi*(w-.2))*amp*.40)[..., None]; P[..., 1] += .030*step(.45, 1.1, v)*noise(e*2+5, v*2.5, 45); P[..., 2] += .02*noise(e*3, v*0, 46)*v
    n0 = V((0, .02, 0)); P[..., 1] = np.maximum(P[..., 1], .118+.020*step(.1, .4, v)); X, D = arc(P); h = D[-1:]-D; Xr = X[NR*2//3][None]*np.ones((NR, 1)); rng = np.random.default_rng(7); base = np.zeros((NR, NK)); t = np.full((NR, NK), 9.); ids = np.digitize(u, CUTS); LN = (.24, .02, .13, .0, .30); K = 0
    for c in range(5): m = ids[0] == c; q = (Xr[0]-Xr[0][m].mean())/max(np.ptp(Xr[0][m])/2, 1e-3); base = np.where(ids == c, LN[c]+.20*np.abs(q-.35*sin(c*2.3))**1.7+.10*np.abs(fbm(Xr*5+c, 0*h, 82+c, 2))+.05*np.abs(noise(Xr*15, 0*h, 85)), base)
    for i, c in enumerate(CUTS): s0 = (.30, .24, .27, .33)[i]; cen = c+.07*noise(v*3.3, 0*v+i*4.1, 86)*(v > 0); gap = .006+.100*np.clip((v-s0)/.8, 0, 1)**1.3; dd = np.abs(u-cen)*.42*(.45+v)-gap*(1+.35*noise(v*11, 0*v+i, 87)); t = np.minimum(t, np.where(v > s0, dd, np.hypot(dd+gap, (s0-v)*1.5)))
    N = []; q = .03
    while q < Xr[0, -1]-.03: N.append((q, rng.choice([.05, .09, .16, .26], p=[.25, .35, .25, .15])*rng.uniform(.8, 1.2)+float(np.interp(q, Xr[0], base[0]))*.9, rng.uniform(.006, .020))); q += rng.uniform(.05, .12)
    Wd = Xr[0, -1]; H = [(Wd*a, y, r_, e_) for a, y, r_, e_ in ((.13, .55, .018, 1.6), (.30, .42, .026, 1.8), (.34, .60, .009, 1.4), (.47, .36, .020, 1.7), (.55, .72, .012, 1.5), (.70, .46, .026, 1.6), (.73, .64, .008, 1.4), (.88, .58, .015, 1.7), (.42, .86, .008, 1.4), (.62, .30, .010, 1.4))]
    t = np.minimum(np.minimum(np.minimum(t, h-base), rag._notches(Xr, h, N, 88)), rag._holes(Xr, h, H, 89)); t = rag._smooth_edge(t, 90, Xr, h, .015, .004); side = np.minimum(X, X[:, -1:]-X); t = np.minimum(t, side+.004+.010*noise(h*9, 0*h, 91)-.006*v); t[:6] = 1.
    z = rag._wrinkles(Xr, D, 92, 1.6); hm = np.minimum(side, 9); z += .0016*(1-step(.020, .0235, hm))
    for us in (-.52, .0, .50): q = np.abs(u-us)*.30; z += .0014*np.exp(-((np.abs(q-.004))/.003)**2)-.0014*np.exp(-(q/.0016)**2)
    def W(e, v):
        v = np.clip(v, 0, 1); q = np.clip(v*5-.5, 0, 3.9999); r = q.astype(int); y = q-r; root = 1-step(0, .12, v); c = np.clip(e*2/1.0*.98+2, 0, 4); i = np.minimum(c.astype(int), 3); f = c-i; own = np.digitize(e, CUTS); k = step(.26, .42, v); W_ = {'Chest': root}
        for j in range(5):
            cw = np.where(i == j, 1-step(0, 1, f), 0)+np.where(i+1 == j, step(0, 1, f), 0); cw = cw*(1-k)+(own == j)*k
            for m in range(5): W_[f'Cape{sk.CAPE[j]}{m+1}'] = (1-root)*cw*(np.where(r == m, 1-y, 0)+np.where(r+1 == m, y, 0))
        return W_
    return torn('cloth_cape', P, u, v, t, z, 100, W, (4000, 200), .018, .8, True, H)
# ------------------------------------------------------------------ skirt
def skirt():
    L = []; w0 = (34, 34, 36, 34, 34)
    for i, a0 in enumerate((100, 140, 180, 220, 260)):
        NR, NK = 230, 84; e, v = np.meshgrid(np.linspace(-1, 1, NK), np.linspace(0, 1.06, NR)); lay = (0, .013, .003, .013, 0)[i]; a = np.radians(a0+e*w0[i]*(1-.22*v)+4*v*noise(v*2.1, 0*v+i*3, 70)); r = .150+lay*step(0, .2, v)+.105*v+.012*np.sin(pi*np.clip(v, 0, 1)); w = e*1.35+.7*noise(e*1.4, v*1.1, 60+i)+i*.37; f = tent(w, .04)*(.004+.024*step(.03, .55, v))*(.8+.4*noise(e*2, v*2, 80+i))+tent(e*4+noise(e*2.5, v, 90+i), .04)*.0030*step(.02, .2, v)
        P = np.stack([(r+f)*np.sin(a), .010-(r*.92+f)*np.cos(a), 1.170-.78*v+.0*e], -1); X, D = arc(P); h = D[-1:]-D; Xr = X[NR*2//3][None]*np.ones((NR, 1)); wd = Xr[0, -1]; rng = np.random.default_rng(140+i)
        N = [(wd*(k+rng.uniform(.2, .8))/4, rng.uniform(.10, .32), rng.uniform(.006, .022)) for k in range(4)]; H = [(wd*rng.uniform(.25, .75), rng.uniform(.18, .50), rng.uniform(.007, .015), 1.6) for _ in range(3)]; base = .02+(.16, .05, .0, .08, .13)[i]+.17*np.abs(e-.4*sin(i*2.1))**1.8+.08*np.abs(fbm(Xr*8, 0*h, 170+i, 2)); side = np.minimum(X, X[:, -1:]-X); eat = np.maximum(.030*fbm(D*8, 0*D+(e > 0)*7.3, 190+i, 2)*step(.10, .5, v), 0); t = np.minimum(np.minimum(np.minimum(h-base, rag._notches(Xr, h, N, 191+i)), rag._holes(Xr, h, H, 192+i)), side-eat+.004); t = rag._smooth_edge(t, 193+i, Xr, h, .008); t[:4] = 1.
        z = rag._wrinkles(Xr+i, D, 230+i, 1.1)+.0014*(1-step(.013, .016, side))
        def W(e, v, i=i):
            v = np.clip(v, 0, 1); q = np.clip(v*3-.5, 0, 1.9999); r = q.astype(int); y = q-r; root = 1-step(0, .14, v); W_ = {'Hips': root}
            for m in range(3): W_[f'Skirt{sk.SKIRT[i]}{m+1}'] = (1-root)*(np.where(r == m, 1-y, 0)+np.where(r+1 == m, y, 0))
            return W_
        L += torn(f'cloth_skirt{i}', P, e, v, t, z, 240+i, W, (500, 34), .0115, .6, True, H)
    return L
def build(): hd.part('cloth'); rag._sheen(); return mantle(0)+mantle(1)+cape()+skirt()
