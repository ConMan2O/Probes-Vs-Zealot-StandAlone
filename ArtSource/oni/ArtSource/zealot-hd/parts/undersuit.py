"""Undersuit: ribbed woven suit, carbon muscle panels, actuators and cable looms. Everything stays within 12 mm of the body (joints 22 mm).
bl.sh parts/undersuit.py preview   |   build() -> list of objects"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hd, numpy as np, bpy, bmesh
from math import *
from mathutils import Vector, Matrix
from hd import V, HIP, KNEE, ANK, BALL, SHO, ELB, WRI, HANDT, step

def skin():
    """the body itself: bellows at the joints, weave UVs along every limb"""
    path = f'{hd.CACHE}/fine_{hd._body_mesh()[0].shape[0]}.npz'; v, f = hd._body_mesh(); me = bpy.data.meshes.new('s'); me.from_pydata(v.tolist(), [], f.tolist()); bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True); bm.verts.index_update(); v = np.array([q.co for q in bm.verts]); f = np.array([[l.index for l in g.verts] for g in bm.faces if len(g.verts) == 4]); bm.free(); bpy.data.meshes.remove(me)
    e = 4e-4; n = np.empty_like(v); d0 = np.empty(len(v))
    for i in range(0, len(v), 200000): w = v[i:i+200000]; n[i:i+200000] = hd._nrm(np.stack([hd.sdf(w+V(d)*e)-hd.sdf(w-V(d)*e) for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], -1)); d0[i:i+200000] = hd.sdf(w)
    v = v-n*np.clip(d0, -.002, .002)[:, None]; p = v.copy(); sx = np.where(p[:, 0] < 0, -1., 1.); p[:, 0] = np.abs(p[:, 0]); h = np.zeros(len(p)); x, y, z = p.T
    def ribs(t, w, pitch, amp=.0030): q = np.abs(2*np.mod(t/pitch, 1)-1); return amp*w*((1-q**2.6)-.75)
    def win(t, a, b, s=.02): return step(a-s, a+s, t)*(1-step(b-s, b+s, t))
    seg = {k: hd.axis(k) for k in ('upperarm', 'forearm', 'thigh', 'shin')}; dist = lambda a, b: np.linalg.norm(p-V(a)-np.clip(((p-V(a))@(V(b)-V(a)))/((V(b)-V(a))@(V(b)-V(a))), 0, 1)[:, None]*(V(b)-V(a)), axis=1)
    da, df, dt, ds = dist(SHO, ELB), dist(ELB, WRI), dist(HIP, KNEE), dist(KNEE, ANK)
    h += ribs(z-.10*y, win(z, 1.735, 1.835, .01)*(np.hypot(x, y) < .11), .0125, .0036); h += ribs(z+.05*np.abs(x), win(z, 1.125, 1.305, .012)*(np.minimum(da, df) > .07), .0150, .0036)
    for J, a, b, r, w, pit in ((SHO, (.06, .01, 1.70), ELB, .15, .062, .0140), (ELB, SHO, WRI, .10, .066, .0125), (WRI, ELB, HANDT, .06, .030, .0095), (HIP, (HIP[0]*.7, 0, 1.25), KNEE, .16, .070, .0150), (KNEE, HIP, ANK, .11, .085, .0135), (ANK, KNEE, BALL, .09, .045, .0110)):
        d = hd._nrm(hd._nrm(V(J)-V(a))+hd._nrm(V(b)-V(J))); t = (p-V(J))@d; h += ribs(t, win(t, -w, w, .012)*(1-step(r*.85, r, np.linalg.norm(p-V(J), axis=1)))*((z < 1.12) if J == HIP else 1), pit)
    # weave coordinates: metres round and along the nearest limb
    al = np.degrees(np.arctan2(p[:, 0]*sx, -(p[:, 1]-.008))); ln = p[:, 2].copy(); rad = np.full(len(p), .14)
    for k, d, lim in (('upperarm', da, .09), ('forearm', df, .075), ('thigh', dt, .12), ('shin', ds, .09)):
        o, X, F, Z = seg[k]; m = (d < lim) & (d <= np.minimum.reduce([da, df, dt, ds])+1e-9) & ((z < 1.03) if k in ('thigh', 'shin') else (x > .22)); q = p-o; al[m] = np.degrees(np.arctan2(q@X, q@F))[m]; ln[m] = -(q@Z)[m]; rad[m] = .055 if 'arm' in k else .07
    a = al[f]; a = np.where(a-a[:, :1] > 180, a-360, np.where(a-a[:, :1] < -180, a+360, a)); uv = np.stack([np.radians(a)*rad[f[:, :1]], np.where(np.abs(ln[f]-ln[f[:, :1]]) > .05, ln[f[:, :1]], ln[f])], -1)
    b = hd.Buf(); b.add(v+n*(h+.0010)[:, None], f, 'suit'); o = b.make('undersuit_skin', 'Root', sharp=180, weld=0); L = o.data.uv_layers[0].data
    if len(L)*2 == uv.size: L.foreach_set('uv', uv.astype(np.float32).ravel())
    return hd.weights(o)

def panel(name, S, O, bone, relief=(), keel=0., cuts=None, rim_mat='steel2', c=.012, bol=True, mat='carbon'):
    """carbon shell with a thin steel frame"""
    F = hd.patch(S, O, keel, .5, relief); o = [hd.plate('undersuit_'+name, F, bone, mat, th=.0030, rim='step', rim_r=.0016, rim_mat=rim_mat, corner=c, cuts=cuts, res=.0032, inner='dark')]
    if bol: o.append(hd.bolts('undersuit_'+name+'_b', F, bol if isinstance(bol, list) else [(.12, .10), (.88, .10), (.12, .90), (.88, .90)], bone, .0026, 'mech'))
    return o

def torso():
    S = hd.wrap('torso', .0055, 3); L = []; add = lambda *a, **k: L.extend(panel(*a, **k))
    add('pec', S, hd.box(4, 66, 1.655, 1.535, bot=lambda q: -.020*(1-q*q)+.012*q, top=lambda q: .014*q), 'Chest', cuts=dict(u=[.62]))
    for i, z in enumerate((1.505, 1.455, 1.405, 1.355)): add(f'abs{i}', S, hd.box(3, 31-2*i, z, z-.045, bot=lambda q: -.006*(1-q), top=lambda q: -.006*(1-q)), 'Chest' if z > 1.38 else 'Spine', bol=[(.88, .5)], c=.008)
    for i, z in enumerate((1.495, 1.445, 1.395)): add(f'rib{i}', S, hd.box(37-2*i, 92, z, z-.043, bot=lambda q: .022*q, top=lambda q: .022*q), 'Chest', bol=[(.08, .5), (.93, .5)], c=.008)
    add('lat', S, hd.box(98, 146, 1.600, 1.350, left=lambda q: 5*q, right=lambda q: -9*q, bot=lambda q: -.02*q), 'Chest', cuts=dict(v=[.33, .66]), relief=[hd.flute([(.5, .08), (.5, .92)], .05, .003, 'round')])
    add('clav', S, hd.box(9, 58, 1.722, 1.672, top=lambda q: -.004+.010*q, bot=lambda q: .012*q), 'Chest', bol=[(.10, .5), (.9, .5)], c=.010)
    add('trap', S, hd.box(150, 173, 1.700, 1.400, left=lambda q: 6*q), 'Chest', cuts=dict(v=[.25, .5, .75])); add('hip', S, hd.box(18, 70, 1.105, 1.040, top=lambda q: .010*q, bot=lambda q: .030*q), 'Hips'); add('glute', S, hd.box(112, 170, 1.120, 1.015, bot=lambda q: -.012*q), 'Hips')
    C = []        # spine: machined vertebrae with bronze pins
    for i in range(17):
        z = 1.115+.037*i; M = S.frame(180, z, 0, .003); s = 1+.25*sin(pi*i/16); bone = 'Hips' if z < 1.17 else 'Spine' if z < 1.35 else 'Chest'; T = Matrix.Translation
        b = hd.Buf(); hd._block(b, M, (.034*s, .023, .014), 'mech', .0035, (.72, .8)); hd._block(b, M@T((0, 0, .0045)), (.013*s, .030, .0125), 'steel2', .0025, (.7, .9)); [hd._block(b, M@T((x*.023*s, 0, -.001)), (.017, .011, .009), 'steel2', .0022, (.7, .8)) for x in (-1, 1)]; [hd._cyl(b, M@T((x*.011*s, 0, .0055)), .0026, .0030, 'bronze', 12) for x in (-1, 1)]; C.append(b.make(f'undersuit_spine{i}', bone, 35))
    P = lambda a, z, l: tuple(hd.wrap('torso', l, 3)(a, z)); W = []; Q = lambda a, z, l: tuple(hd.wrap('head', l, 3)(a, z))
    for k, a in enumerate((24, 52)): W.append(hd.cable(f'undersuit_waist{k}', [P(a+7, 1.340, .003), P(a+3, 1.27, .004), P(a+3, 1.18, .004), P(a+9, 1.110, .005)], 'Spine', 5, .0022, .0040, (.10, .5, .90), seed=k))
    W.append(hd.cable('undersuit_waistb', [P(148, 1.36, .003), P(151, 1.28, .004), P(150, 1.19, .004), P(145, 1.112, .005)], 'Spine', 6, .0022, .0042, (.12, .5, .88), seed=7)); W += hd.piston('undersuit_oblique', P(84, 1.140, .0065), P(90, 1.295, .0065), ('Hips', 'Chest'), .0070, x=(0, 1, 0)); W += hd.piston('undersuit_oblique2', P(116, 1.140, .0065), P(111, 1.295, .0065), ('Hips', 'Chest'), .0058, x=(0, 1, 0))
    for k, a in enumerate((34, 78, 122)): W.append(hd.cable(f'undersuit_neck{k}', [Q(a-8, 1.842, .003), Q(a, 1.81, .005), Q(a+6, 1.775, .005), Q(a+12, 1.745, .001)], 'Neck', 4, .0023, .0040, (.18, .82), seed=20+k, ends=False))
    W += hd.piston('undersuit_neckp', Q(56, 1.752, .007), Q(52, 1.838, .008), ('Chest', 'Head'), .0052); return hd.mirror(L+W)+C
def arm():
    U, F = hd.wrap('upperarm', .0045, 4), hd.wrap('forearm', .0045, 4); L = []; add = lambda *a, **k: L.extend(panel(*a, **k)); f = lambda a, w=.03, h=.003: [hd.flute(a, w, h, 'round')]
    add('delt', U, hd.box(8, 172, -.050, .050, bot=lambda q: .030*(1-q*q), top=lambda q: .02*q*q), 'UpperArm_L', cuts=dict(u=[.33, .67])); add('bicep', U, hd.box(-42, 42, .110, .238, top=lambda q: .012*(1-abs(q)), bot=lambda q: .014*(1-abs(q))), 'UpperArm_L', cuts=dict(u=[.5]), relief=f([(.5, .1), (.5, .9)], .05, .004))
    add('tricep', U, hd.box(118, 236, .095, .245, bot=lambda q: .016*(1-abs(q))), 'UpperArm_L', cuts=dict(u=[.5], v=[.5])); add('fore_out', F, hd.box(28, 142, .070, .225, bot=lambda q: .025*(1-abs(q)), top=lambda q: .010*q*q), 'Forearm_L', cuts=dict(u=[.5])); add('fore_in', F, hd.box(205, 338, .065, .215, bot=lambda q: .025*(1-abs(q))), 'Forearm_L', cuts=dict(u=[.5]))
    P = lambda r, a, t, l: tuple(hd.wrap(r, l, 4)(a, t)); o, X, Fr, Z = hd.axis('forearm'); ax = hd._nrm(X); u = hd.axis('upperarm')[3]
    for s in (1, -1):
        c = V(ELB)+ax*s*.049; L.append(hd.joint(f'undersuit_elbow{s}', hd.frame(c, ax*s, Z), .024, .018, 'Forearm_L')); L.append(hd.block(f'undersuit_elbowarm{s}', (.017, .072, .006), hd.frame(c-ax*s*.006+Z*.036, ax*s, np.cross(Z, ax*s)), 'Forearm_L', 'steel2', .002, (.8, 1))); L.append(hd.block(f'undersuit_elbowup{s}', (.017, .080, .006), hd.frame(c-ax*s*.004-u*.040, ax*s, np.cross(u, ax*s)), 'UpperArm_L', 'mech', .002, (.8, 1)))
    L += hd.piston('undersuit_armp', P('upperarm', 86, .105, .003), P('forearm', 80, .070, .004), ('UpperArm_L', 'Forearm_L'), .0066, x=(0, 1, 0)); L += hd.piston('undersuit_armq', P('upperarm', 268, .120, .003), P('forearm', 276, .062, .004), ('UpperArm_L', 'Forearm_L'), .0060, x=(0, 1, 0))
    L.append(hd.cable('undersuit_arm1', [P('upperarm', 58, .10, .004), P('upperarm', 56, .20, .004), P('upperarm', 48, .30, .008), P('forearm', 42, .03, .009), P('forearm', 24, .10, .004), P('forearm', 12, .20, .003)], 'UpperArm_L', 5, .0024, .0042, (.05, .34, .66, .95), seed=3)); L.append(hd.cable('undersuit_arm2', [P('upperarm', 300, .08, .004), P('upperarm', 306, .20, .004), P('upperarm', 318, .31, .008), P('forearm', 350, .05, .007), P('forearm', 354, .16, .003)], 'UpperArm_L', 4, .0025, .0040, (.06, .4, .94), seed=4))
    q = lambda a, z, l: tuple(hd.wrap('torso', l, 3)(a, z)); G = V(SHO)
    for k, (a, y, e) in enumerate(((52, -1, 12), (128, 1, 168))): L.append(hd.cable(f'undersuit_sho{k}', [q(a+(10 if y < 0 else -10), 1.690, .002), tuple(G+(-.03, y*.093, .010)), tuple(G+(.012, y*.097, -.030)), P('upperarm', e, .085, .003)], 'Shoulder_L', 6, .0027, .0050, (.08, .5, .92), seed=5+k))
    M = hd.frame(V(ELB)+Z*.296, Z); b = hd.Buf(); hd._ring(b, M, .0385, .030, .009, 'steel2', 40); hd._ring(b, M@Matrix.Translation((0, 0, .003)), .0395, .034, .003, 'bronze', 40); L.append(b.make('undersuit_wristring', 'Forearm_L')); return hd.mirror(L)
def leg():
    T, S = hd.wrap('thigh', .0045, 4), hd.wrap('shin', .0045, 4); L = []; add = lambda *a, **k: L.extend(panel(*a, **k)); f = lambda w=.05, h=.005: [hd.flute([(.5, .1), (.5, .9)], w, h, 'round')]
    add('quad', T, hd.box(-34, 26, .105, .380, bot=lambda q: .02*(1-abs(q)), top=lambda q: .012*q), 'Thigh_L', cuts=dict(u=[.5], v=[.55]), relief=f(.07)); add('quad2', T, hd.box(32, 88, .095, .365, bot=lambda q: -.02*q), 'Thigh_L', cuts=dict(v=[.35, .7]), relief=f(.06)); add('ham', T, hd.box(120, 216, .115, .375, bot=lambda q: .02*(1-abs(q))), 'Thigh_L', cuts=dict(u=[.5], v=[.5])); add('inner', T, hd.box(-88, -42, .130, .370), 'Thigh_L', cuts=dict(v=[.3, .6]), bol=False)
    add('shin', S, hd.box(-30, 30, .095, .400, top=lambda q: .02*(1-abs(q))), 'Shin_L', keel=.004, cuts=dict(v=[.33, .66]))
    for s, (a, b_) in enumerate(((112, 176), (184, 248))): add(f'calf{s}', S, hd.box(a, b_, .085, .285, bot=lambda q, s=s: .03*(q if s else -q)), 'Shin_L', relief=f(), cuts=dict(v=[.5]))
    P = lambda r, a, t, l: tuple(hd.wrap(r, l, 4)(a, t)); o, X, Fr, Z = hd.axis('shin'); u = hd.axis('thigh')[3]
    for s in (1, -1):
        c = V(KNEE)+X*s*.063; L.append(hd.joint(f'undersuit_knee{s}', hd.frame(c, X*s, Z), .031, .020, 'Shin_L')); L.append(hd.block(f'undersuit_kneedn{s}', (.022, .100, .007), hd.frame(c+X*s*.000+Z*.046, X*s, np.cross(Z, X*s)), 'Shin_L', 'steel2', .0024, (.8, 1))); L.append(hd.block(f'undersuit_kneeup{s}', (.022, .105, .007), hd.frame(c+X*s*.003-u*.050, X*s, np.cross(u, X*s)), 'Thigh_L', 'mech', .0024, (.8, 1)))
        c = V(ANK)+V((1, 0, 0))*s*.043; L.append(hd.joint(f'undersuit_ankle{s}', hd.frame(c, (s, 0, 0), (0, 0, 1)), .020, .014, 'Foot_L')); L.append(hd.block(f'undersuit_anklearm{s}', (.014, .070, .006), hd.frame(c-V((s*.002, 0, 0))-Z*.036, (s, 0, 0), (0, 1, 0)), 'Shin_L', 'mech', .002, (.8, 1)))
    for k, a in (('p', 150), ('q', 210)): L += hd.piston('undersuit_knee'+k, P('thigh', a, .340, .005), P('shin', a, .100, .005), ('Thigh_L', 'Shin_L'), .0075)
    L += hd.piston('undersuit_achil', P('shin', 180, .300, .003), P('shin', 180, .455, .004), ('Shin_L', 'Foot_L'), .0070); L += hd.piston('undersuit_hipp', P('torso', 62, 1.095, .004), P('thigh', 60, .120, .004), ('Hips', 'Thigh_L'), .0072, x=(0, 1, 0)); L += hd.piston('undersuit_hipq', P('torso', 118, 1.090, .004), P('thigh', 112, .130, .004), ('Hips', 'Thigh_L'), .0072, x=(0, 1, 0))
    c = hd.on_body((.33, .005, 1.06), (-1, 0, 0)); L.append(hd.joint('undersuit_hipj', hd.frame(tuple(Vector(c[0])+Vector((.002, 0, 0))), (1, 0, 0), (0, 1, 0)), .036, .022, 'Thigh_L'))
    L.append(hd.cable('undersuit_leg1', [P('thigh', 96, .10, .004), P('thigh', 104, .22, .004), P('thigh', 112, .38, .006), P('shin', 114, -.01, .009), P('shin', 106, .10, .004), P('shin', 96, .24, .003)], 'Thigh_L', 6, .0026, .0048, (.05, .35, .70, .95), seed=9)); L.append(hd.cable('undersuit_leg2', [P('thigh', 254, .16, .004), P('thigh', 246, .38, .006), P('shin', 246, .02, .008), P('shin', 254, .20, .003)], 'Thigh_L', 5, .0026, .0044, (.06, .4, .94), seed=10))
    return hd.mirror(L)
def build(detail=True):
    """all of it; detail=False gives only the woven skin (fast)"""
    hd.part('undersuit'); return [skin()]+(torso()+arm()+leg() if detail else [])
def cached():
    """build() kept in out/cache as a .blend (new after every edit of this file or hd.py's geometry); this is what hd.preview uses"""
    import hashlib; src = open(os.path.abspath(__file__).replace('.pyc', '.py'), 'rb').read()+open(hd.HERE+'/hd.py', 'rb').read().split(b'# ------------------------------------------------------------------ materials')[0]; p = f'{hd.CACHE}/undersuit_{hashlib.md5(src).hexdigest()[:10]}.blend'
    if os.path.exists(p): return hd.load_objs(p, 'undersuit')
    o = build(); tmp = p+f'.{os.getpid()}.blend'; hd.save_objs(tmp, o)
    try: os.replace(tmp, p)
    except OSError: pass
    return o
if __name__ == '__main__' and 'preview' in sys.argv:
    import time; t = time.time(); hd.reset(); o = cached(); print('build s', round(time.time()-t, 1)); hd.stats(o); a = sys.argv[sys.argv.index('preview')+1:]
    hd.sheet('undersuit.png', o)
    hd.render('undersuit_close.png', o, [((0, 0, 1.50), 2.1, -25, 6), ((.33, .02, 1.42), 1.6, 40, 4), ((.13, 0, .62), 1.7, 40, 4), ((0, 0, 1.45), 2.1, 160, 8)], 560, 900)
