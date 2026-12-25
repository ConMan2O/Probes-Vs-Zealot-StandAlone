"""cape + skirt: heavy worn cloth, near-black outside, dark red lining. Simulated folds (cached), torn hem, stitches, threads.
bl.sh parts/cloth.py preview   draws it (put armour parts as parts/cache/nb_<part>.blend with hd.save_objs to see and check them too; prints CUT lines where cloth crosses armour)
bl.sh parts/cloth.py sim [cape|skirt]   runs the simulation again -> parts/cache/cloth_sim.npz (needed by build); nb = refresh cloth_nb.npz from the nb_ files"""
import os, sys, time; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hd, bpy, numpy as np
from math import pi, radians
from hd import V, step, _nrm
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); SIM = HERE+'/cache/cloth_sim.npz'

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
hd.RECIPE.update(cape_cloth=_woven('040405', '0b0a0d', '1b0508', '45423f', '2f2925', .34, .32), cape_lining=_woven('25040a', '4a0a12', '160406', '7a2f2c', '3f221d', .42, .35), cape_fray=_woven('161414', '262220', '241012', '524c46', '40382f', .3, .4))
def _sheen():
    for n in ('cape_cloth', 'cape_lining', 'cape_fray'):
        for q in hd.mat(n).node_tree.nodes:
            if q.type == 'BSDF_PRINCIPLED': q.inputs['Sheen Weight'].default_value = .07; q.inputs['Sheen Roughness'].default_value = .38

# ------------------------------------------------------------------ rest shapes, same numbers as cape(u,v) and skirt(u,v) of the animated knight
TOP = [(.075, -.215, 1.655), (.155, -.195, 1.735), (.255, -.110, 1.800), (.285, .040, 1.810), (.215, .165, 1.800), (.080, .205, 1.795), (-.070, .200, 1.785), (-.200, .150, 1.745)]
NECK = [(.084, -.232, 1.672), (.112, -.185, 1.735), (.148, -.105, 1.800), (.163, .010, 1.838), (.137, .110, 1.842), (.060, .165, 1.828), (-.045, .178, 1.808), (-.140, .196, 1.768)]
L_CAPE, L_SKIRT = 1.44, .66
CU, SU = (.60, .78, .95), (.14, .50, .86)
def cape_len(u): back = step(.40, .62, u); return (.10+.34*step(.0, .30, u))*(1-back)+L_CAPE*back
def cowl_len(u): return .035+.125*step(0, .16, u)-.05*step(.45, .72, u)
def cape_base(u, v):
    T = catmull(TOP, u); n = np.stack([T[..., 0]*1.15-.02, T[..., 1]+.03, 0*u], -1); n = _nrm(n); back = step(.40, .62, u); ln = cape_len(u)
    b = (.115*(1-back)+.105*back)*(1-np.exp(-7*v))+(.03*(1-back)+.26*back)*np.maximum(v, 0)**1.3; side = np.stack([-n[..., 1], n[..., 0], 0*u], -1); drop = ln*(v-.045*np.sin(pi*np.minimum(1, v*4))*(1-.3*back))
    return T+n*b[..., None]+side*(.05*back*v*(u-.78)*4)[..., None]-np.array((0, 0, 1.))*drop[..., None], n
NU, NC, NV = 150, 16, 84
def cape_start():
    u1 = np.linspace(0, 1, NU+1); r = np.arange(NC+NV+1); U, R = np.meshgrid(u1, r); v = np.maximum(R-NC, 0)/NV; c = np.minimum(R/NC, 1.); P, n = cape_base(U, v); N0 = catmull(NECK, U); T = catmull(TOP, U)
    m = R < NC; w = c[..., None]; Q = N0*(1-w)+T*w; Q[..., 2] += .030*np.sin(pi*c)*step(.02, .2, U); P = np.where(m[..., None], Q, P)
    for _ in range(6): P[NC-5:NC+7] = (P[NC-6:NC+6]+2*P[NC-5:NC+7]+P[NC-4:NC+8])/4     # soften the crest line
    d = np.where(m, (c-1)*cowl_len(U), v*cape_len(U)); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(catmull(TOP, u1), axis=0), axis=1))])[None]*np.ones_like(U)       # metres below the top line, metres along it
    nn = normals(P); nn *= np.sign((nn*(n+(0, 0, .6))).sum(-1, keepdims=True)); front = 1-step(.30, .50, U)
    # over the shoulder: folds that radiate from the clasp
    rad = np.hypot(s, d*1.25)+1e-6; psi = np.arctan2(d*1.25, s)+.10*fbm(s*7, d*7, 3); q = psi/pi*10+.5*noise(psi*4, 0*psi, 5); f1 = pipe(q)*np.minimum(.020, rad*.062)*(.75+.35*noise(psi*5, rad*3, 8)); f1 += pipe(q*2.1+.3)*np.minimum(.004, rad*.015)
    # down the back: long folds of varied width, born at the neck, some merging further down
    x = U+.030*v*noise(U*5, v*1.5, 11)+.012*fbm(U*9, v*3, 4); w1 = x*13.5+1.05*noise(x*6.3, 0*x, 21)+.35*np.sin(x*31); g = step(.0, .55, v); a1 = (.010+.034*g)*(.70+.55*noise(x*5.1, v*1.2, 31)); f2 = pipe(w1)*a1; f2 += pipe(x*31+1.2*noise(x*9, v*.8, 41))*(.0065*(1-.45*g))
    f = f1*front+f2*(1-front); f *= np.where(m, .45+.55*c, 1.); f *= step(0, .03, U)
    P = P+nn*f[..., None]; P[..., 2] += .3*np.abs(f)*0
    # everything at the clasp end runs together into the ring
    k = (1-step(.0, .085, U))[..., None]; ring = np.array((.088, -.226, 1.668))+np.stack([0*U, .010*np.sin(R*.9), (.5-R/(NC+NV))*.050], -1); P = P*(1-k)+(ring+(catmull(TOP, U)-catmull(TOP, 0*U))*.9)*k
    return P, U, np.where(m, (c-1), v), s, d
def skirt_strips():
    """(a0, a1, length, radius offset, turn): overlapping strips; angles as in skirt(u,v)"""
    return [(117, 139, 1.10, .008, 0), (133, 155, .98, .001, 1), (148, 177, 1.02, .009, 2), (170, 199, .94, .002, 3), (192, 220, 1.06, .010, 4), (213, 230, .96, .001, 5), (222, 243, 1.12, .008, 6)]
SN, SV = 26, 52
def skirt_start():
    out = []
    for a0, a1, L, off, k in skirt_strips():
        e, v = np.meshgrid(np.linspace(0, 1, SN+1), np.linspace(0, 1, SV+1)); u = (a0+(a1-a0)*e-78)/212; ln = L_SKIRT*(.72+.28*np.sin(pi*np.clip(u, 0, 1)))*L; aa = np.abs(78+212*u-180); rt = np.interp(aa, [0, 10, 20, 30, 40, 50, 60, 70], [.106, .106, .108, .113, .123, .136, .150, .168])+.004+(off > .005)*.0065; r = rt+(.176+.030*v**.5+.085*v-rt)*step(.0, .42, v)+off*step(.05, .4, v)*(1+v)
        w = e*(1.9+.35*(k % 3))+.8*noise(e*3, v*1.1, 60+k)+k*.37; f = tent(w, .04)*(.024*step(.06, .60, v))*(.8+.4*noise(e*4, v*2, 80+k))+tent(e*8+noise(e*5, v, 90+k), .04)*.0022*step(.05, .3, v)
        a = np.radians(78+212*u)+.10*v*noise(k*3.3, v*1.3, 70)*(0 < k < 6)+np.radians(34*step(.56, .97, v))*({0: -(1-.6*e), 6: .4+.6*e}.get(k, 0)); rr = r+f; out.append((np.stack([rr*np.sin(a)*1.02, .012-rr*np.cos(a), 1.120-ln*v], -1), u, v, e, ln))
    return out

# ------------------------------------------------------------------ simulation
def _obj(name, v, f):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v).tolist(), [], np.asarray(f).tolist()); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def _quads(m, n, o=0): I = np.arange(m*n).reshape(m, n)+o; return np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
def _ellip(c, r, n=40):
    a, b = np.meshgrid(np.linspace(0, 2*pi, n, endpoint=False), np.linspace(.02, pi-.02, n//2)); P = np.stack([np.sin(b)*np.sin(a), -np.sin(b)*np.cos(a), np.cos(b)], -1); P = P*V(r)+V(c); I = np.arange(a.size).reshape(a.shape); I = np.concatenate([I, I[:, :1]], 1); f = np.stack([I[1:, :-1], I[1:, 1:], I[:-1, 1:], I[:-1, :-1]], -1).reshape(-1, 4); return P.reshape(-1, 3), f
def _rbox(c, h, p=6, n=48):
    P, f = _ellip((0, 0, 0), (1, 1, 1), n); k = (np.abs(P)**p).sum(-1)**(-1/p); return P*k[:, None]*V(h)+V(c), f
def colliders():
    """what the armour of the neighbours will fill, as smooth bodies"""
    v, f = hd._body_mesh()[:2]; o = _obj('col_body', v, f); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = .05; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    c = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', c); n = np.empty_like(c); me.vertices.foreach_get('normal', n); c, n = c.reshape(-1, 3), n.reshape(-1, 3); x, y, z = c.T; a = np.degrees(np.arctan2(np.abs(x), -y))
    off = np.full(len(c), .030); off += .026*step(1.12, 1.0, z)*step(.70, .82, z)*step(125, 95, a); off += .024*((x > .25) & (z > 1.05)); off *= np.where((x > .3) & (z < 1.14), .8, 1); off = np.where((np.abs(x) < .24) & (z > .9), off+(.006-off)*step(105, 118, a)*step(.92, 1.0, z)*step(1.20, 1.16, z), off); me.vertices.foreach_set('co', (c+n*off[:, None]).ravel()); me.update()
    L = [o]+[_obj(k, *g) for k, g in (('col_shoL', _ellip((.292, .006, 1.665), (.150, .150, .158))), ('col_power', _rbox((0, .16, 1.525), (.135, .135, .170))), ('col_shoR', _ellip((-.32, .0, 1.68), (.185, .205, .215))), ('col_elbow', _ellip((.372, .060, 1.375), (.122, .125, .150))), ('col_gorget', _ellip((0, 0, 1.70), (.158, .160, .125))))]
    for o in L: o.modifiers.new('Collision', 'COLLISION'); o.collision.thickness_outer = .006; o.collision.thickness_inner = .05; o.collision.cloth_friction = 6
    return L
def run(name, P, faces, pin, goal, frames, tilt, bend=.6, mass=.35, grow=0., q=6, dist=.005):
    """pin 1 = fixed; goal = soft pull towards the start shape"""
    o = _obj(name, P, faces); g = o.vertex_groups.new(name='pin'); w = np.clip(np.maximum(pin, goal**.25), 0, 1); lv = np.round(w*200).astype(int)
    for k in np.unique(lv):
        if k: g.add(np.nonzero(lv == k)[0].tolist(), k/200, 'REPLACE')
    m = o.modifiers.new('Cloth', 'CLOTH'); s = m.settings; s.quality = q; s.mass = mass; s.air_damping = 2.5; s.tension_stiffness = s.compression_stiffness = 25; s.shear_stiffness = 8; s.bending_stiffness = bend; s.tension_damping = s.compression_damping = 10; s.bending_damping = 1.; s.vertex_group_mass = 'pin'; s.pin_stiffness = 1.; s.shrink_min = -grow
    c = m.collision_settings; c.use_collision = True; c.collision_quality = 2; c.distance_min = dist; c.use_self_collision = True; c.self_distance_min = .005; c.self_friction = 5
    sc = bpy.context.scene; sc.use_gravity = True; sc.gravity = tilt; sc.frame_start = 1; sc.frame_end = frames; m.point_cache.frame_start = 1; m.point_cache.frame_end = frames; t = time.time()
    for i in range(1, frames+1): sc.frame_set(i); i % 10 or open(HERE+'/cache/progress.txt', 'a').write(f'{name} {i} {time.time()-t:.0f}s\n')
    dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).data; r = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', r); r = r.reshape(-1, 3); print(name, len(r), 'verts', round(time.time()-t), 's; moved mean', np.linalg.norm(r-np.asarray(P), axis=1).mean().round(4), 'max', np.linalg.norm(r-np.asarray(P), axis=1).max().round(3)); o.hide_viewport = True; m.show_viewport = False; return r
def simulate(what='both', frames=40):
    hd.reset(); col = colliders(); D = dict(np.load(SIM)) if os.path.exists(SIM) else {}
    if what in ('both', 'cape'):
        P, U, v, s, d = cape_start(); m, n = P.shape[:2]; R = np.arange(m)[:, None]*np.ones((1, n)); pin = np.where(R < 1, 1., 0); pin = np.maximum(pin, 1-step(.004, .035, U)); goal = .006+.06*(R < 5)+.012*step(.45, .62, U)*step(.1, .9, v)+.012*(1-step(.3, .5, U))*(1-step(.2, .8, v)); D['cape'] = run('cape', P.reshape(-1, 3), _quads(m, n), pin.ravel(), goal.ravel(), frames, (0, 1.6, -9.6), bend=6., grow=0.).reshape(P.shape); D['cape0'] = P
    if what in ('both', 'skirt'):
        S = skirt_start(); m, n = S[0][0].shape[:2]; P = np.concatenate([x[0].reshape(-1, 3) for x in S]); f = np.concatenate([_quads(m, n, i*m*n) for i in range(len(S))]); R = np.tile((np.arange(m)[:, None]*np.ones((1, n))).ravel(), len(S)); D['skirt'] = run('skirt', P, f, np.where(R < 2, 1., 0), 0*R+.010, frames, (0, .5, -9.7), bend=5., grow=0.).reshape(len(S), m, n, 3)
    np.savez_compressed(SIM, **D)
def raw():
    """the bare simulated sheets, for judging folds"""
    D = np.load(SIM); L = []
    for k, P in [('cape', D['cape'])]+[(f'skirt{i}', p) for i, p in enumerate(D['skirt'])]:
        n = normals(P); n *= np.sign((n*(P-(0, 0, 0))*(1, 1, 0)).sum()); b = hd.Buf(); f = P.reshape(-1, 3)
        b.grid(P, 'cloth'); b.grid(P-n*.003, 'lining'); L.append(b.make('cloth_'+k, 'Chest', 180, weld=0))
    return L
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
def _weight(o, uv, U, R, name, par):
    """the same rule as skin() of the animated knight: cloth follows its chains, the shoulder drape follows the arm"""
    u, w = uv[:, 0], np.clip(uv[:, 1], 0, 1); n = len(u); names = [par]+[f'{name}{c}{r+1}' for c in 'ABC' for r in range(R)]+(['UpperArm_L'] if name == 'Cape' else []); W = np.zeros((n, len(names))); I = np.arange(n); s = np.ones(n) if name == 'Skirt' else step(.42, .60, u); q = np.clip(w*R-.5, 0, R-1.0001); r = q.astype(int); c = (u > U[1]).astype(int); Ua = V(U); x = step(0, 1, (u-Ua[c])/(Ua[c+1]-Ua[c])); y = q-r; root = 1-step(.0, .14, w); W[:, 0] += s*root
    for cc, xx in ((c, 1-x), (c+1, x)):
        for rr, yy in ((r, 1-y), (r+1, y)): np.add.at(W, (I, 1+cc*R+rr), s*(1-root)*xx*yy)
    if name == 'Cape': a = step(.10, .30, u)*step(.0, .7, w)*.75; W[:, -1] += (1-s)*a; W[:, 0] += (1-s)*(1-a)
    W[W < np.sort(W, 1)[:, -4][:, None]] = 0; W /= W.sum(1, keepdims=True); L = np.round(W*64).astype(int); L[np.arange(n), L.argmax(1)] += 64-L.sum(1)
    for k, nm in enumerate(names):
        g = o.vertex_groups.new(name=nm)
        for lv in np.unique(L[:, k]):
            if lv: g.add(np.nonzero(L[:, k] == lv)[0].tolist(), lv/64, 'REPLACE')
    o['bones'] = 'weights'; o['bone'] = par; return o
NB = HERE+'/cache/cloth_nb.npz'
def neighbours():
    """thinned points of the finished armour parts (parts/cache/nb_*.blend), so the cloth can lie on them"""
    import glob; C = []
    for f in [g for g in glob.glob(HERE+'/cache/nb_*.blend') if any(k in g for k in ('shoulder', 'backplate', 'waist'))]:
        with bpy.data.libraries.load(f) as (a, b): b.objects = list(a.objects)
        for o in b.objects:
            if o.type == 'MESH': c = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3); C.append(c[np.unique(np.round(c/.004).astype(int), axis=0, return_index=True)[1]])
    c = np.concatenate(C); c = c[np.unique(np.round(c/.004).astype(int), axis=0, return_index=True)[1]]; np.savez_compressed(NB, p=c.astype(np.float32)); print('neighbour points', len(c))
def _clear(P, need):
    """keeps the sheet at least need (metres, per point) away from the bare body"""
    for _ in range(3):
        e = 2e-3; q = need-hd.sdf(P); m = q > -.004
        if not m.any(): break
        p = P[m]; g = _nrm(np.stack([hd.sdf(p+V(a)*e)-hd.sdf(p-V(a)*e) for a in np.eye(3)], -1)); P = P.copy(); P[m] += g*(np.logaddexp(0, q[m]/.004)*.004)[:, None]
    return P
def _push(P, **k):
    """_lift with its result kept in parts/cache (it takes a while)"""
    import hashlib; key = hashlib.md5(P.astype(np.float32).tobytes()+repr((k, os.path.getsize(NB) if os.path.exists(NB) else 0)).encode()).hexdigest()[:10]; f = HERE+f'/cache/fit_{key}.npy'
    if os.path.exists(f): return np.load(f).astype(float)
    P = _lift(P, **k); np.save(f, P.astype(np.float32)); return P
def _lift(P, gap=.006, rounds=3, cap=.022):
    """lifts the sheet off the armour below it"""
    if not os.path.exists(NB): return P
    from mathutils.kdtree import KDTree
    Q = np.load(NB)['p'].astype(float); lo, hi = P.min((0, 1))-.03, P.max((0, 1))+.03; Q = Q[((Q > lo) & (Q < hi)).all(1) & (np.linalg.norm(Q-(.087, -.235, 1.665), axis=1) > .075)]; m, n = P.shape[:2]; tot = mx = 0; g2 = P[::2, ::2].shape[:2]; rim = np.ones(g2, bool); rim[2:-2, 2:-2] = False; rim = rim.ravel()
    if not len(Q): return P
    for k in range(rounds):
        N = normals(_low(P, 6, np.ones((m, n)))); N *= np.sign((N*(P*(1, 1, 0)+(0, .02, 0))).sum()); g = P[::2, ::2].reshape(-1, 3); kd = KDTree(len(g)); [kd.insert(q, i) for i, q in enumerate(g.tolist())]; kd.balance(); I = np.array([kd.find(q)[1:] for q in Q.tolist()]); i = I[:, 0].astype(int); near = (I[:, 1] < .050) & ~rim[i]; pen = ((Q-g[i])*N[::2, ::2].reshape(-1, 3)[i]).sum(1)+gap; ok = near & (pen > 0) & (pen < cap+gap); H = np.zeros(len(g)); np.maximum.at(H, i[ok], np.minimum(pen[ok], cap)*.8); H = H.reshape(P[::2, ::2].shape[:2]); mx = H.max()
        if mx <= 0: break
        F = np.zeros((m, n)); F[::2, ::2] = H
        for _ in range(6): E = np.pad(F, 1, mode='edge'); F = np.maximum.reduce([E[1:-1, 1:-1], E[:-2, 1:-1], E[2:, 1:-1], E[1:-1, :-2], E[1:-1, 2:]])
        for _ in range(24): E = np.pad(F, 1, mode='edge'); F = (E[1:-1, 1:-1]*2+E[:-2, 1:-1]+E[2:, 1:-1]+E[1:-1, :-2]+E[1:-1, 2:])/6
        P = P+N*F[..., None]; tot = max(tot, mx)
    print('lifted off the armour: first need', round(tot, 3), 'last', round(float(mx), 3)); return P
def _low(P, k, w):
    """smooths the sheet k times where w is 1 (fixed at the edges)"""
    for _ in range(k): Q = P.copy(); Q[1:-1, 1:-1] = (P[1:-1, 1:-1]*4+2*(P[:-2, 1:-1]+P[2:, 1:-1]+P[1:-1, :-2]+P[1:-1, 2:])+P[:-2, :-2]+P[2:, 2:]+P[:-2, 2:]+P[2:, :-2])/16; Q[1:-1, 0] = (P[:-2, 0]+2*P[1:-1, 0]+P[2:, 0])/4; Q[1:-1, -1] = (P[:-2, -1]+2*P[1:-1, -1]+P[2:, -1])/4; P = P+(Q-P)*w[..., None]
    return P
def _drape(P, U, v, d):
    """the large folds, sculpted on top of the simulated fall: bunched at the clasp, rolled round the neck, long pipes down the back"""
    t = np.linspace(0, 1, 400); T = catmull(TOP, t); s = np.interp(U, t, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(T, axis=0), axis=1))])); front = 1-step(.38, .54, U); n = normals(P); n *= np.sign((n*(P*(1, 1, 0)+(0, .02, 0))).sum()); du = _nrm(np.gradient(P, axis=1)); dv = _nrm(np.gradient(P, axis=0)); c = np.clip(1+d/cowl_len(U), 0, 1)
    d0 = d; d = np.where(d > 0, np.maximum(v, 0)*np.minimum(cape_len(U), .48), d); rad = np.hypot(s, d*1.2)+1e-6; psi = np.arctan2(d*1.2, s)+.16*noise(s*6+3, d*6, 3)*step(.05, .3, rad); q = psi/pi*15+.75*noise(psi*3.1+2, rad*1.2, 5); pw = .62+.38*noise(q*.9+4, rad*2.2, 8); a = np.minimum(.027, rad*.095)*(1-.40*step(.28, .55, rad)); f = (tent(q)+.30)*a*pw; f += tent(q*4.3+.8*noise(q*1.1, rad*4, 16), .03)*np.minimum(.0034, rad*.016)*(1-step(.12, .42, rad)); f += tent(q*2.13+.6*noise(q*1.3, rad*5, 6))*np.minimum(.008, rad*.035)*(.5+.5*noise(psi*7, rad*6, 9)); cr = np.cos(2*pi*(q-.22))
    P1 = P+n*f[..., None]*front[..., None]*step(-.0, .03, U)[..., None]+(dv*np.cos(psi)[..., None]-du*np.sin(psi)[..., None])*(cr*a*pw*.34*front*step(0, .05, U))[..., None]       # folds lean over like heavy cloth
    x = U+.022*np.maximum(v, 0)*noise(U*5, v*1.5, 11)+.010*fbm(U*9, v*3, 4); w1 = x*12.5+1.15*noise(x*5.7, 0*x, 21)+.30*noise(x*14, v*1.1, 22); g = step(-.02, .5, v); a2 = (.012+.040*g+.010*np.exp(-((U-.50)/.07)**2)*step(-.2, .1, v))*(.66+.40*noise(x*6.1, v*1.4, 31)); f2 = (.6*pipe(w1)+.4*tent(w1, .05))*a2+pipe(x*29+1.3*noise(x*8, v*.9, 41))*(.0090-.0045*g)*(.6+.5*noise(x*11, v*2, 43))
    P1 = P1+(n*f2[..., None]+du*(np.cos(2*pi*(w1-.2))*a2*.42)[..., None])*step(.36, .47, U)[..., None]*step(-.8, .05, v)[..., None]
    lay = lap(c*3.4+.6*noise(s*5, c*1.2, 51)+s*2.2); w = np.sin(pi*np.clip(c, 0, 1))**.6*(d < 0)*step(.03, .16, U)*(1-.85*step(.36, .55, U)); P1 = P1+n*(lay*.0095*w)[..., None]+dv*((lay-.5)*.007*w)[..., None]
    m0 = ((d0 > -.06) & (d0 < .09)).astype(float); c0 = (P1*m0[..., None]).sum(0)/m0.sum(0)[:, None]; k = 1-step(.0, .17, U[0]); P1 = c0[None]+(P1-c0[None])*(1-.74*k)[None, :, None]; P1 = P1+((np.array((.139, -.213, 1.667))-c0[0])*k[:, None])[None]      # pinched into a tight bundle beside the ring
    e = P1[..., [0, 2]]-(.087, 1.665); rr = np.linalg.norm(e, axis=-1); q1 = np.where(P1[..., 1] < -.12, np.maximum(.054-rr, 0), 0); P1[..., [0, 2]] += e/np.maximum(rr, .01)[..., None]*q1[..., None]; return P1
def cape():
    G = np.load(SIM)['cape']; m, n = G.shape[:2]; NR, NK = 300, 480; r = np.concatenate([np.linspace(0, NC, 64, endpoint=False), np.linspace(NC, m-1, NR-64)]); c = np.linspace(0, n-1, NK); U, R = np.meshgrid(c/(n-1), r); v = np.where(R < NC, R/NC-1, (R-NC)/NV); ln = cape_len(U); d = np.where(v < 0, v*cowl_len(U), v*ln); h = ln*(1-v)
    G = _low(G, 26, (1-step(.34, .56, np.linspace(0, 1, n)))[None]*np.ones((m, 1))); need = lambda P: .012+.034*step(.17, .23, P[..., 0])*step(1.60, 1.70, P[..., 2]); P = _low(resample(G, r, c), 5, np.ones(U.shape)); P = _low(_push(_clear(P, need(P)+.008), gap=.018, cap=.03), 20, np.ones(U.shape)); P = _drape(P, U, v, d); P = _clear(P, need(P))
    X = np.concatenate([np.zeros((NR, 1)), np.cumsum(np.maximum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1e-4), axis=1)], 1); X = X[:, :]; Xr = X[NR*3//4:NR*3//4+1]*np.ones((NR, 1)); W_ = Xr[0, -1]; Xn = U*1.7+.02*noise(U*6, d*3, 77); rng = np.random.default_rng(7); back = step(.42, .58, U); xb = np.interp(.5, U[0], Xr[0]); print('cape width', W_, 'back from', xb)
    N = []
    x = xb+.02
    while x < W_-.03: N.append((x, rng.choice([.06, .10, .16, .26, .38, .52], p=[.12, .20, .24, .20, .15, .09])*rng.uniform(.8, 1.2), rng.uniform(.016, .062))); x += rng.uniform(.04, .115)
    x = .05
    while x < xb-.10: N.append((x, rng.uniform(.03, .11), rng.uniform(.006, .022))); x += rng.uniform(.03, .08)
    base = back*(.030+.26*np.abs(fbm(Xr*2.6+4, 0*h, 5, 2))+.09*np.abs(noise(Xr*9, 0*h, 6)))+(1-back)*(.012+.05*np.abs(fbm(Xr*6, 0*h, 8, 2))); H = [(xb+(W_-xb)*a, y, q, e) for a, y, q, e in ((.20, .42, .026, 1.6), (.23, .36, .009, 1.4), (.44, .33, .034, 1.8), (.50, .52, .010, 1.3), (.63, .24, .016, 1.5), (.78, .47, .024, 1.7), (.81, .39, .008, 1.2), (.90, .30, .013, 1.8), (.34, .20, .012, 1.4), (.72, .66, .007, 1.3))]+[(xb*.40, .12, .007, 1.3), (xb*.62, .10, .009, 1.3)]
    f = np.minimum(np.minimum(h-base, _notches(Xr, h, N, 9)), _holes(Xr, h, H, 12)); f = _smooth_edge(f, 14, Xn, (1-v)*1.44, .017, .004); side = np.minimum(X, X[:, -1:]-X); f = np.where(R < NC*1.1, 1., np.minimum(f, side+.004+.004*noise(h*25, 0*h, 19))); f[:2] = 1.
    # relief: wrinkles, hem band, panel seams, patches
    z = _wrinkles(Xn, np.where(v > 0, v*1.2, d), 30, 1.7); hem = np.minimum(side, np.minimum(h, (d+cowl_len(U))*np.where(U < .06, 9, 1))); z += .0016*(1-step(.020, .0235, hem))-.0012*np.exp(-((hem-.0245)/.0022)**2)+.0010*np.exp(-((hem-.012)/.006)**2)*noise(Xn*60, d*60, 33)
    for us in (.60, .78, .93): q = np.abs(U-us)*W_*1.02; z += .0014*np.exp(-((np.abs(q-.004))/.003)**2)-.0014*np.exp(-(q/.0016)**2)
    PT = [(xb+(W_-xb)*.30, .74, .050, .068, .12), (xb+(W_-xb)*.70, .86, .040, .046, -.2)]; pat = []
    for px, py, a, b_, tr in PT: dx, dy = Xr-px, h-py; ca, sa = np.cos(tr), np.sin(tr); p1, p2 = dx*ca+dy*sa, dy*ca-dx*sa; q = np.maximum(np.abs(p1)-a, np.abs(p2)-b_)+.003*noise(p1*50, p2*50, 40); z += .0022*(1-step(-.002, .001, q))+.0010*(1-step(-.03, 0, q))*0; pat.append((px, py, a-.006, b_-.006, ca, sa))
    S = Sheet(P, U, v, Xn, h, d, f, z, 100); S.X = Xr; o = S.mesh('cloth_cape'); _weight(o, S.uv, CU, 4, 'Cape', 'Chest'); b = hd.Buf(); W = []
    rr = np.arange(3, NR-1.); col = lambda dist, rev=False: np.array([np.interp(dist, X[int(i)], np.arange(NK)) if not rev else np.interp(X[int(i), -1]-dist, X[int(i)], np.arange(NK)) for i in rr])
    for q in (.0165, .008): S.stitch(b, W, np.stack([rr, col(q)], 1)); S.stitch(b, W, np.stack([rr, col(q, True)], 1))
    for us in (.60, .78, .93):
        for q in (-.008, .008): S.stitch(b, W, np.stack([rr, np.full(len(rr), (us+q/W_)*(NK-1))], 1))
    cc = np.arange(20, NK-2.); jj = cc.astype(int); cg = cc[cc > .60*NK]; S.stitch(b, W, np.stack([np.array([np.interp(.016, h[::-1, j], np.arange(NR)[::-1]) for j in cg.astype(int)]), cg], 1)); S.stitch(b, W, np.stack([np.full(len(cc), 6.), cc], 1))
    for px, py, a, b_, ca, sa in pat:
        t = np.linspace(0, 1, 40); sq = np.concatenate([np.stack([-a+2*a*t, 0*t-b_], 1), np.stack([0*t+a, -b_+2*b_*t], 1), np.stack([a-2*a*t, 0*t+b_], 1), np.stack([0*t-a, b_-2*b_*t], 1)]); x, y = px+sq[:, 0]*ca-sq[:, 1]*sa, py+sq[:, 0]*sa+sq[:, 1]*ca; cj = np.interp(x, Xr[0], np.arange(NK)); S.stitch(b, W, np.stack([[np.interp(yy, h[::-1, int(j)], np.arange(NR)[::-1]) for yy, j in zip(y, cj)], cj], 1), gap=.0105, ln=.0065, r=.0008)
    S.threads(b, W, 3000, 130, H); t = b.make('cloth_cape_threads', 'Chest', 180, weld=0); _weight(t, np.concatenate(W), CU, 4, 'Cape', 'Chest'); return [o, t]
def _taut(y):
    """string stretched over a profile: upper concave envelope"""
    H = []
    for i, v in enumerate(y):
        while len(H) > 1 and (H[-1][1]-H[-2][1])*(i-H[-2][0]) <= (v-H[-2][1])*(H[-1][0]-H[-2][0]): H.pop()
        H.append((i, v))
    return np.interp(np.arange(len(y)), *np.array(H).T)
def skirt():
    D = np.load(SIM)['skirt']; out = []; B = hd.Buf(); BW = []
    for i, ((_, U0, v0, e0, ln0), G) in enumerate(zip(skirt_start(), D)):
        m, n = G.shape[:2]; NR, NK = 140, 56; r = np.linspace(0, m-1, NR); c = np.linspace(0, n-1, NK); lk3 = lambda A: resample(A, r, c); vv = resample(v0[..., None], r, c); layer = .0065*(skirt_strips()[i][3] > .005); P = _low(lk3(_)*(1-step(.10, .50, vv))+lk3(G)*step(.10, .50, vv), 3, np.ones((NR, NK))); P = _clear(P, .0165+layer+.004*step(1.10, 1.04, P[..., 2]))
        lo = _low(P, 40, np.ones((NR, NK)))-(0, .012, 0); rl = np.hypot(lo[..., 0], lo[..., 1]); mono = np.maximum(rl, .1*rl+.9*np.stack([_taut(rl[:, j]) for j in range(NK)], 1)); dl = _low((mono-rl)[..., None]*np.ones(3), 30, np.ones((NR, NK)))[..., :1]; P = P+_nrm(lo*(1, 1, 0))*dl      # hangs taut from the hoop over the widest point to the hem
        lk = lambda A: resample(A[..., None], r, c)[..., 0]; U, v, ln = lk(U0), lk(v0), lk(ln0); d = v*ln; h = ln-d; X = np.concatenate([np.zeros((NR, 1)), np.cumsum(np.maximum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1e-4), axis=1)], 1); Xr = X[NR*2//3:NR*2//3+1]*np.ones((NR, 1)); w = Xr[0, -1]; rng = np.random.default_rng(40+i)
        N = [(w*(k+rng.uniform(.2, .8))/4, rng.uniform(.05, .24)*(1.5 if rng.random() < .2 else 1), rng.uniform(.006, .026)) for k in range(4)]; e = X/X[:, -1:]; pt = np.abs(e-.5-.16*np.sin(i*2.1))*2; base = .015+.13*pt**1.8+.07*np.abs(fbm(Xr*8, 0*h, 70+i, 2)); H = [(w*rng.uniform(.2, .8), rng.uniform(.12, .36), rng.uniform(.006, .014), rng.uniform(1.2, 1.8)) for _ in range(2)]
        side = np.minimum(X, X[:, -1:]-X); eat = np.maximum(.024*fbm(d*9, 0*d+(e > .5)*7.3, 90+i, 2)*step(.10, .5, v), 0); f = np.minimum(np.minimum(np.minimum(h-base, _notches(Xr, h, N, 91+i)), _holes(Xr, h, H, 92+i)), side-eat+.004); f = _smooth_edge(f, 93+i, Xr, h, .006); f[:4] = 1.; f[-1] = np.minimum(f[-1], -.001)
        Xn = e*.24; z = _wrinkles(Xn+i, d, 130+i, .9)*step(.0, .25, v); hem = np.minimum(side, h); z += .0014*(1-step(.013, .016, hem))-.0010*np.exp(-((hem-.017)/.0018)**2); S = Sheet(P, U, v, Xn, h, d, f, z, 200+i, .40*step(.3, .9, v)); S.X = Xr; o = S.mesh(f'cloth_skirt{i}'); _weight(o, S.uv, SU, 3, 'Skirt', 'Hips'); out.append(o); rr = np.arange(2, NR-1.)
        for rev in (0, 1): S.stitch(B, BW, np.stack([rr, [np.interp(X[int(k), -1]-.0105 if rev else .0105, X[int(k)], np.arange(NK)) for k in rr]], 1), .0078, .005, .00055)
        S.threads(B, BW, 420, 26, H)
    t = B.make('cloth_skirt_threads', 'Hips', 180, weld=0); _weight(t, np.concatenate(BW), SU, 3, 'Skirt', 'Hips'); return out+[t]
def build():
    if not os.path.exists(SIM): raise RuntimeError('run first: bl.sh parts/cloth.py sim')
    hd.part('cloth'); t = time.time(); _sheen(); L = cape()+skirt(); print('cloth built in', round(time.time()-t), 's'); return L
def crossings(mine, others):
    """prints which armour objects the cloth really cuts"""
    from mathutils.bvhtree import BVHTree; T = lambda o: BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()); bpy.context.view_layer.update(); A = [(o, T(o)) for o in mine if 'threads' not in o.name]; I = {o.name: (np.array([v.co for v in o.data.vertices]).min(0), np.array([v.co for v in o.data.vertices]).max(0)) for o in mine if 'threads' not in o.name}
    for o in others:
        if o.type != 'MESH': continue
        b = None
        for m, t in A:
            c = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3); lo, hi = I[m.name]
            if (c.min(0) > hi).any() or (c.max(0) < lo).any(): continue
            b = b or T(o); h = t.overlap(b)
            if h: p = np.array([m.data.polygons[i].center for i in {x[0] for x in h}]); print('CUT', m.name, o.name, len(p), p.min(0).round(3), p.max(0).round(3))
VIEWS = ['front', 'three', 'side', 'back', ((.16, -.05, 1.62), 1.75, 18, 12), ((.1, 0, 1.55), 2.1, 130, 14), ((.05, .4, .75), 2.6, 165, 5), ((0, 0, .8), 2.6, 20, 0), ((.05, .5, .60), 1.0, 170, 5), ((.18, -.1, 1.70), .85, 25, 14), ((0, .1, .92), 1.7, 180, 4), ((0, .05, .90), 1.7, 110, 4)]
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--')+1:]
    if 'sim' in A: simulate(next((a for a in A if a in ('cape', 'skirt')), 'both'))
    if 'nb' in A: hd.reset(); neighbours()
    if 'preview' in A:
        import glob
        class Any(dict): __missing__ = lambda s, k: s['bronze' if 'bronze' in k else 'steel']
        hd.RECIPE = Any(hd.RECIPE); sys.path.insert(0, HERE); import undersuit; hd.reset(); L = undersuit.cached()
        if 'solo' not in A:
            for f in glob.glob(HERE+'/cache/nb_*.blend'): L += hd.load_objs(f, 'nb')
        mine = raw() if 'raw' in A else build(); hd.stats(mine); hd.clearance(mine); print('groups', max(len(q.groups) for o in mine for q in list(o.data.vertices)[::50]), 'weight sums', min(sum(g.weight for g in q.groups) for o in mine for q in list(o.data.vertices)[::50])); bad = crossings(mine, L); L += mine; bpy.context.view_layer.update()
        for nm, k, w in (('', (0, 1, 2, 3), 560), ('_close', (4, 5, 6), 760), ('_skirt', (10, 11), 760)):
            if nm == '_skirt': [setattr(o, 'hide_render', True) for o in L if 'cloth_cape' in o.name]; L = [o for o in L if 'cloth_cape' not in o.name]
            if '_' not in A or nm in A: hd.render(f'cloth{nm}.png', L, [VIEWS[i] for i in k], w, samples=40)
