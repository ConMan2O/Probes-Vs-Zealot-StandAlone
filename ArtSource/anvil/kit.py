"""Anvil: joints, materials and the helpers all parts share. Built on hd.py (plates with thickness, rims, relief)."""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); sys.dont_write_bytecode = True
[sys.path.insert(0, p) for p in (HERE+'/parts', HERE) if p not in sys.path]
import hd, numpy as np, bpy
from math import *
from mathutils import Vector, Matrix
from hd import V, step, _nrm, box, sides, flute, frame
T = Matrix.Translation
# ------------------------------------------------------------------ joints (left side), metres, Z up, facing -Y
HIP, KNEE, ANK, BALL = (.195, .010, .990), (.255, -.055, .575), (.270, .055, .175), (.285, -.150, .050)
SHO, ELB, WRI, HANDT = (.430, .020, 1.620), (.560, .070, 1.240), (.600, -.060, .870), (.605, -.095, .765)
CY = .030                                                   # the trunk's axis lies a little behind the middle
CORE = (0, -.262, 1.455)
GR = .029                                                   # radius of the hammer's haft
HA, HB = .80, .46                                           # hammer: right grip -> centre of the head, right grip -> pommel
HF = .215                                                   # centre of the head -> base of the heated face
NOZ = .225                                                  # centre of the head -> thruster mouth
def _hb(s): return (-HANDT[0], HANDT[1]-HA, HANDT[2]+s)      # hammer in bind pose: haft along Y in the right fist, striking face up
BONES = {'Root': ((0, 0, 0), (0, 0, .2), None), 'Hips': ((0, .02, .99), (0, .02, 1.10), 'Root'), 'Spine': ((0, .02, 1.12), (0, .02, 1.27), 'Hips'), 'Chest': ((0, .02, 1.28), (0, .02, 1.66), 'Spine'),
 'Neck': ((0, .0, 1.69), (0, -.02, 1.76), 'Chest'), 'Head': ((0, -.03, 1.77), (0, -.03, 1.97), 'Neck'), 'Core': (CORE, (0, CORE[1]-.09, CORE[2]), 'Chest'), 'Muzzle': ((0, -.70, 1.35), (0, -.90, 1.35), 'Chest', False),
 'Valve_L': ((.165, .435, 2.055), (.165, .335, 2.055), 'Chest'),
 'ApronF1': ((0, -.205, 1.015), (0, -.225, .87), 'Hips'), 'ApronF2': ((0, -.225, .87), (0, -.230, .70), 'ApronF1'), 'ApronB1': ((0, .235, 1.015), (0, .255, .87), 'Hips'), 'ApronB2': ((0, .255, .87), (0, .260, .72), 'ApronB1'),
 'Tasset_L': ((.235, .01, 1.05), (.370, .01, .80), 'Hips'),
 'Shoulder_L': ((.17, .02, 1.64), SHO, 'Chest'), 'Pauldron_L': ((.24, .02, 1.76), (.60, .02, 1.72), 'Shoulder_L'), 'PauldronLow_L': ((.46, .02, 1.66), (.70, .02, 1.50), 'Pauldron_L'),
 'UpperArm_L': (SHO, ELB, 'Shoulder_L'), 'Forearm_L': (ELB, WRI, 'UpperArm_L'), 'Hand_L': (WRI, HANDT, 'Forearm_L'), 'Fingers_L': ((HANDT[0]+.055, HANDT[1], HANDT[2]+.028), (HANDT[0]+.05, HANDT[1], HANDT[2]-.05), 'Hand_L'),
 'Thumb_L': ((HANDT[0]-.03, HANDT[1]-.05, HANDT[2]+.06), (HANDT[0]-.05, HANDT[1]-.09, HANDT[2]), 'Hand_L'),
 'Hammer': ((-HANDT[0], HANDT[1], HANDT[2]), (-HANDT[0], HANDT[1]-.4, HANDT[2]), 'Hand_R'), 'Blade_R': (_hb(HF), _hb(HF+.12), 'Hammer'), 'Blade_L': (_hb(-NOZ), _hb(-NOZ-.14), 'Hammer'),
 'Thigh_L': (HIP, KNEE, 'Hips'), 'Shin_L': (KNEE, ANK, 'Thigh_L'), 'Foot_L': (ANK, BALL, 'Shin_L'), 'Toe_L': (BALL, (BALL[0], BALL[1]-.14, .04), 'Foot_L')}
# ------------------------------------------------------------------ materials: cast gunmetal, worn olive-grey armour paint, molten orange
def _paint(N, co, c, c2, bright='a9adb0', r0=.52, wear=1.):
    big = N.noise(co, 4.5, 6, .62); mid = N.noise(co, 24, 8, .68); fine = N.noise(co, 150, 4, .6); grain = N.noise(co, 620, 2, .5); sc = hd._scratches(N, co)
    conv = N.m('MAXIMUM', N.sub(1., N.ao(.0065, True)), N.mul(N.ramp(N.sub(1., N.ao(.0105, True, 12)), .12, .42), .42)); cav = N.sub(1., N.ao(.045)); tight = N.sub(1., N.ao(.010)); run = N.noise(N.vm('MULTIPLY', co, (26, 26, 2.2)), 1., 4, .6)
    base = N.mix(N.ramp(big, .34, .66), hd._lin(c), hd._lin(c2)); base = N.vm('SCALE', base, scale=N.add(.72, N.mul(N.ramp(mid, .3, .7), .5)))
    base = N.mix(N.mul(N.ramp(run, .50, .70), .62), base, hd._lin('17150f'))                                  # oil and rain have run down
    chip = N.ramp(N.add(conv, N.mul(N.sub(mid, .5), .95)), .22, .28); flake = N.mul(N.ramp(N.noise(co, 42, 6, .78), .615, .635), N.ramp(N.noise(co, 7, 4, .6), .46, .60)); chip = N.mul(N.m('MAXIMUM', chip, N.m('MAXIMUM', N.mul(flake, .8), N.mul(sc, .55))), wear, )
    bare = N.mix(N.ramp(fine, .35, .65), hd._lin('4a4541'), hd._lin(bright)); base = N.mix(chip, base, bare)
    rust = N.mul(N.ramp(N.add(tight, N.mul(N.sub(mid, .5), .9)), .30, .62), .55); base = N.mix(rust, base, hd._lin('2a190f'))
    so = N.ramp(N.add(cav, N.mul(N.sub(mid, .5), .45)), .28, .92); base = N.mix(N.mul(so, .85), base, (.006, .0055, .005))
    ro = N.add(r0, N.add(N.mul(N.sub(mid, .5), .40), N.mul(N.sub(big, .5), .22))); ro = N.f(chip, ro, .36); ro = N.f(so, ro, .78); ro = N.m('MINIMUM', N.m('MAXIMUM', ro, .22), .92)
    h = N.add(N.mul(N.sub(grain, .5), .16), N.add(N.mul(N.sub(mid, .5), .55), N.mul(chip, -.32)))
    return dict(color=base, metal=N.f(N.mul(so, .8), N.f(chip, .30, .95), .1), rough=ro, height=h, dist=.0014)
def _cast(N, co, c, bright, r0=.46):
    """sand-cast gunmetal: coarse skin, polished only where it rubs"""
    d = hd._metal(N, co, c, bright, r0, .95, 1., ('2b1c12', .30), .8); g = N.noise(co, 330, 3, .65); d['height'] = N.add(d['height'], N.mul(N.sub(g, .5), .34)); return d
def _molten(N, co):
    n = N.noise(co, 26, 5, .62, .4); k = N.ramp(n, .36, .64); c = N.mix(k, (1., .085, .004), (1., .36, .05)); return dict(color=(.05, .01, .003), metal=0., rough=.45, emis=c, power=N.mul(N.ramp(n, .25, .7, .45, 1.25), 2.4), height=0., dist=.0001)
def _coal(N, co):
    """the bed of the furnace: a crust with burning cracks, hottest low down and in the middle"""
    v = N.n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); N.set(v.inputs['Vector'], N.vm('ADD', co, N.vm('SCALE', (1, .3, 1), scale=N.mul(N.noise(co, 40, 3), .03)))); v.inputs['Scale'].default_value = 30; cr = N.ramp(v.outputs['Distance'], .20, .02); s = N.n('ShaderNodeSeparateXYZ'); N.set(s.inputs[0], co)
    d = N.add(N.m('ABSOLUTE', s.outputs[0]), N.m('ABSOLUTE', N.sub(s.outputs[2], 1.435))); heat = N.mul(N.ramp(d, .135, .02), N.ramp(N.noise(co, 18, 4, .6), .28, .62, .55, 1.)); c = N.mix(N.mul(cr, heat), (1., .075, .004), (1., .36, .05))
    return dict(color=(.03, .012, .006), metal=0., rough=.8, emis=c, power=N.mul(heat, N.add(.55, N.mul(cr, 2.2))), height=N.mul(cr, -1.), dist=.002)
def _forge(N, co):
    """the striking face: scale-crusted steel, white-orange in the middle, dull red and black at the rim (UV = metres from the centre)"""
    x, y = hd._uv(N, 1., 1.); d = N.m('MAXIMUM', N.m('ABSOLUTE', x), N.m('ABSOLUTE', y)); n = N.noise(co, 30, 7, .72); cr = N.ramp(N.noise(co, 75, 6, .8, 1.2), .46, .52); heat = N.ramp(N.add(d, N.mul(N.sub(n, .5), .07)), .135, .035)
    c = N.mix(N.ramp(heat, .15, .9), (1., .045, .002), (1., .36, .05)); return dict(color=N.mix(heat, (.030, .024, .020), (.10, .03, .01)), metal=.3, rough=.62, emis=c, power=N.mul(N.mul(N.add(N.mul(heat, 2.3), .06), N.add(.40, N.mul(cr, .60))), 1.), height=N.mul(n, -.8), dist=.0016)
def _flame(N, co): x, y = hd._uv(N, 1., 1.); return dict(color=(.02, .004, .001), metal=0., rough=.8, emis=N.mix(N.ramp(y, .75, .1), (1., .05, .002), (1., .42, .08)), power=N.ramp(y, 1.02, .1, .15, 2.6), height=0., dist=.0001)
R_ = hd.RECIPE
R_.update(dull=lambda N, co: hd._metal(N, co, '4a4d52', '8a8e95', .52, .30, 1., ('2b1c12', .35), .8), olive=lambda N, co: _paint(N, co, '34362e', '43443b'), olive2=lambda N, co: _paint(N, co, '282a28', '33352f', r0=.56), gun=lambda N, co: _cast(N, co, '5b5e63', 'bcc0c5'), gun2=lambda N, co: _cast(N, co, '45484d', '9b9fa6', .50),
 steel=lambda N, co: hd._metal(N, co, '6b6e74', 'cdd1d6', .44), steel2=lambda N, co: _cast(N, co, '3c3f44', '8d9299', .48), bronze=lambda N, co: hd._metal(N, co, '5c4c3c', 'b09a7c', .44, .8, 1., ('1e1510', .5), .5), glow=_molten, coal=_coal, forge=_forge, flame=_flame,
 burnt=lambda N, co: hd._metal(N, co, '4e443e', '9a8f86', .42, .7, 1., ('2b1a12', .6), .4))
# ------------------------------------------------------------------ surfaces
def R(t, rx, ry, p=2.6, x=0., y=0.): return (t, rx, ry, x, y, p)
def loft(rows, a=(0, CY, 0), b=(0, CY, 1), front=(0, -1, 0)):
    """superelliptic sections in true polar angle: even spacing round boxy forms. S(angle, t): 0 = front, 90 = outside"""
    Q = np.array(sorted(rows), float); t_ = Q[:, 0]; o, e, fr = V(a), V(b), V(front); z = _nrm(e-o); fr = _nrm(fr-z*(fr@z)); x = np.cross(z, fr)
    if abs(x[0]) > .2 and x[0] < 0: x = -x
    D = np.zeros_like(Q); h = np.diff(t_)[:, None]; s = np.diff(Q, axis=0)/h; D[0], D[-1] = s[0], s[-1]
    if len(Q) > 2: w1, w2 = 2*h[1:]+h[:-1], h[1:]+2*h[:-1]; ok = s[:-1]*s[1:] > 0; D[1:-1] = np.where(ok, (w1+w2)/(w1/np.where(ok, s[:-1], 1)+w2/np.where(ok, s[1:], 1)), 0)
    def f(an, t):
        i = np.clip(np.searchsorted(t_, t)-1, 0, len(t_)-2); H = (t_[i+1]-t_[i])[..., None]; q0 = ((t-t_[i])/(t_[i+1]-t_[i]))[..., None]; q = np.clip(q0, 0, 1)
        S = Q[i]*(1+2*q)*(1-q)**2+D[i]*H*q*(1-q)**2+Q[i+1]*q*q*(3-2*q)+D[i+1]*H*q*q*(q-1); an = np.radians(an); c, n = np.cos(an), np.sin(an); p = S[..., 5]
        r = (np.abs(n/np.maximum(S[..., 1], 1e-4))**p+np.abs(c/np.maximum(S[..., 2], 1e-4))**p)**(-1/p); return o+t[..., None]*z+(S[..., 3]+r*n)[..., None]*x+(S[..., 4]+r*c)[..., None]*fr
    return hd.Surf(f, .4, .0008, lambda a, t: o+t[..., None]*z+(np.interp(t, t_, Q[:, 3]))[..., None]*x+(np.interp(t, t_, Q[:, 4]))[..., None]*fr, (20, (t_[0]+t_[-1])/2))
def hull(rows, angs=(0, 40, 90, 140, 180), a=(0, CY, 0), b=(0, CY, 1), front=(0, -1, 0), p=26, soft=.010):
    """faceted, rounded-off sections like ship plating: flat facets facing the angles `angs` (0..180, mirrored; or any list with negative / > 180 angles, taken as is).
    rows (t, d0, d1, ..) = distance of every facet from the axis; straight between the rows with a bend of radius `soft`. S(angle, t)"""
    Q = np.array(sorted(rows), float); an = list(angs); D = Q[:, 1:]
    if max(an) <= 180 and min(an) >= 0: m = [i for i, x in enumerate(an) if 0 < x < 180]; D = np.concatenate([D, D[:, m]], 1); an = an+[-an[i] for i in m]
    an = np.radians(an); o, e, fr = V(a), V(b), V(front); z = _nrm(e-o); fr = _nrm(fr-z*(fr@z)); x = np.cross(z, fr); x = -x if abs(x[0]) > .2 and x[0] < 0 else x
    q = np.linspace(Q[0, 0], Q[-1, 0], 700); Z = np.stack([np.interp(q, Q[:, 0], D[:, i]) for i in range(D.shape[1])], 1); n = max(1, int(3*soft/(q[1]-q[0]))); g = np.exp(-.5*(np.arange(-n, n+1)*(q[1]-q[0])/soft)**2); g /= g.sum(); Z = np.stack([np.convolve(np.pad(Z[:, i], n, 'reflect', reflect_type='odd'), g, 'valid') for i in range(Z.shape[1])], 1)
    def f(A, t):
        A = np.radians(A); d = np.stack([np.interp(t, q, Z[:, i]) for i in range(Z.shape[1])], -1); r = (np.maximum(0, np.cos(A[..., None]-an))/np.maximum(d, 1e-4))**p; r = r.sum(-1)**(-1/p); return o+t[..., None]*z+(r*np.sin(A))[..., None]*x+(r*np.cos(A))[..., None]*fr
    return hd.Surf(f, .4, .0008, lambda A, t: o+t[..., None]*z, (20, float(np.mean(Q[:, 0]))))
# ------------------------------------------------------------------ relief
def pan(u0, u1, v0, v1, h=.006, s=.03, c=.0, asp=1.):
    """raised (h>0) or sunken panel with sloping sides; s slope and c cut corner in u, asp = metres of v / metres of u"""
    def fn(u, v, P):
        a = np.minimum(u-u0, u1-u); b = np.minimum(v-v0, v1-v)*asp; d = np.minimum(np.minimum(a, b), (a+b-c)*.7071 if c else 9); return h*np.clip(d/s, 0, 1)
    return fn
def tier(v0, h, s=.03): return lambda u, v, P: h*np.clip((v-v0)/s, 0, 1)
def edge(pw, h, s): return lambda u, v, P: h*np.clip(1-np.minimum(np.minimum(u, 1-u), np.minimum(v, 1-v)*pw)/s, 0, 1)
class Set:
    def __init__(s, part): s.p = part; s.L = []; hd.part(part)
    def add(s, *o):
        for x in o: s.L += list(x) if isinstance(x, (list, tuple)) else [x]
        return s
    def pl(s, n, S, O, bone, mat='olive', relief=(), th=.012, rim='step', rim_r=.006, rim_mat='gun', edges='tblr', corner=.018, res=.0045, bolts=(), rivets=(), br=.008, inner='gun2', keel=0, keel_w=.5, vents=(), vn=6, across='v', vglow=False, **k):
        """plate + its bolts, rivets, vents. vents = holes that get slats"""
        F = hd.patch(S, O, keel, keel_w, relief); n = f'{s.p}_{n}'; s.L.append(hd.plate(n, F, bone, mat, th=th, rim=rim, rim_r=rim_r, rim_mat=rim_mat, edges=edges, corner=corner, res=res, inner=inner, holes=list(vents)+list(k.pop('holes', ())), **k))
        if bolts: s.L.append(hd.bolts(n+'_bolts', F, list(bolts), bone, br))
        if rivets: s.L.append(hd.rivets(n+'_rivets', F, list(rivets), bone, br*.62, 'gun', None))
        for i, h in enumerate(vents): s.L.append(hd.vent(f'{n}_vent{i}', F, h, bone, vn, 'gun2', .020, th, vglow, across))
        return F
    def weld(s, n, F, pts, bone, r=.0042, mat='gun2'):
        """a run of weld beads"""
        b = hd.Buf()
        for c in (pts if hasattr(pts[0][0], '__len__') else [pts]):
            P, N = hd._onS(F, c, .0016); q = np.arange(len(P))*.0016; k = .92+.13*np.abs(np.sin(pi*q/.0052))+.10*np.sin(q*190); k[[0, -1]] = .15; hd._sweep(b, P-N*r*.3, hd._circle(r, 10, 1.25, .8), mat, N, k)
        s.L.append(b.make(f'{s.p}_{n}_weld', bone, 60)); return s
    def seam(s, n, F, pts, bone, w=.0035): s.L.append(hd.seam(f'{s.p}_{n}_seam', F, pts, bone, w, 'gun')); return s
    def loop(s, n, F, pts, bone, prof, mat='gun', lift=0., k=.004, smooth=0):
        """closed frame along a (u,v) polygon on a sheet; prof = [(side, normal)], side > 0 = outwards"""
        P = []; pts = [V(p) for p in pts]
        for a, b in zip(pts, pts[1:]+pts[:1]): m = max(2, int(np.linalg.norm(F(*b)-F(*a))/k)); P += [a+(b-a)*i/m for i in range(m)]
        P = np.array(P); X = F(P[:, 0], P[:, 1]); N = F.n(P[:, 0], P[:, 1]); s.L.append(ring(f'{s.p}_{n}', X+N*lift, N, bone, prof, mat, smooth)); return s
def ring(name, X, N, bone, prof, mat='gun', smooth=0):
    """closed sweep: X points of the loop, N normals"""
    for _ in range(smooth): X = (np.roll(X, 1, 0)+2*X+np.roll(X, -1, 0))/4; N = _nrm((np.roll(N, 1, 0)+2*N+np.roll(N, -1, 0))/4)
    t = _nrm(np.roll(X, -1, 0)-np.roll(X, 1, 0)); S = _nrm(np.cross(t, N)); c = X.mean(0); S = S if ((X-c)*S).sum() > 0 else -S; pr = np.array(prof, float); G = X[:, None]+S[:, None]*pr[None, :, :1]+N[:, None]*pr[None, :, 1:]; b = hd.Buf()
    G = np.concatenate([G, G[:1]]); b.grid(G, mat, np.stack(np.meshgrid(np.arange(len(pr))*.01, np.arange(len(G))*.004), -1), loop_u=True); return b.make(name, bone, 35)
def lip(w, h, b=.003, dn=.012): return [(-w/2, -dn), (-w/2, h-b), (-w/2+b, h), (w/2-b, h), (w/2, h-b), (w/2, -dn)]
def slab(name, pts, z0, z1, bone, mat, bev=.008, M=None, res=.006, inset=0.):
    """flat plate with any outline (x,y), bevelled edges, optional frame M"""
    c = hd.curve(list(pts)+[pts[0]]); q = c(np.linspace(0, 1, 400)); L = np.linalg.norm(np.diff(q, axis=0), axis=1).sum(); q = c(np.linspace(0, 1, int(L/res), endpoint=False)); t = _nrm(np.roll(q, -1, 0)-np.roll(q, 1, 0)); n = np.stack([t[:, 1], -t[:, 0]], -1); m = q.mean(0); n = n if ((q-m)*n).sum() > 0 else -n
    P = lambda d, z: np.c_[q-n*d, np.full(len(q), z)]; rows = [P(bev, z0), P(bev*.3, z0+bev*.3), P(0, z0+bev), P(0, z1-bev), P(bev*.3, z1-bev*.3), P(bev, z1)]; k = np.linspace(0, 1, 7)[1:]
    top = [np.c_[(m+(q-n*bev-m)*(1-x)), np.full(len(q), z1)] for x in k]; bot = [np.c_[(m+(q-n*bev-m)*x), np.full(len(q), z0)] for x in np.linspace(0, 1, 7)[:-1]]; G = np.stack(bot+rows+top); b = hd.Buf(); G = hd._xf(M, G.reshape(-1, 3)).reshape(G.shape) if M is not None else G; b.grid(G, mat, loop_u=True); return b.make(name, bone, 35)
def tag2(o, a, b, p, d, w):
    """soft skin between two bones: across the plane through p with direction d, blend width w"""
    c = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', c); k = np.round(step(-w, w, (c.reshape(-1, 3)-V(p))@_nrm(V(d)))*16).astype(int); g = [o.vertex_groups.new(name=n) for n in (a, b)]
    for i in range(17):
        ix = np.nonzero(k == i)[0].tolist()
        if ix and i < 16: g[0].add(ix, 1-i/16, 'REPLACE')
        if ix and i > 0: g[1].add(ix, i/16, 'REPLACE')
    o['bones'] = 'weights'; return o
def sleeve(name, pts, rad, a, b, p, d, w, pitch=.026, depth=.20, mat='rubber'):
    """ribbed bellows through points, soft between two bones"""
    B = hd.Buf(); P = hd._dense(pts, pitch/7); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); r = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(rad)), rad); hd._sweep(B, P, hd._circle(1, 48), mat, None, r*(1-depth*np.abs(np.cos(pi*L/pitch))**2.2)); return tag2(B.make(name, a, 60), a, b, p, d, w)
def mats(objs, **m):
    for o in objs:
        for i, x in enumerate(o.data.materials):
            if x['hd'] in m: o.data.materials[i] = hd.mat(m[x['hd']])
    return objs
__all__ = [n for n in dir() if not n.startswith('__')]
