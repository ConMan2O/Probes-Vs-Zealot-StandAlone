"""hd.py: tool library of the HD knight (headless Blender 5.2, Cycles). All lengths in metres, Z up, the character faces -Y, +X is its LEFT.

HOW A PART IS MADE (four steps, everything lives in plate coordinates u,v = 0..1)
    import hd
    S = hd.wrap('torso', off=.018)                       # 1 surface that hugs the body: S(angle, t). angle 0 = front, 90 = outside (+X), 180 = back
    O = hd.box(-82, 82, 1.70, 1.33, top=lambda e:-.03*(1-abs(e)), bot=lambda e:-.04*(1-abs(e)))   # 2 outline on S. u: a0->a1, v: t0->t1, e = -1..1
    F = hd.patch(S, O, keel=.008, relief=[hd.flute([(.55,.95),(.60,.5),(.70,.12)], w=.030, h=.004)])   # 3 forged sheet F(u,v) with relief in it
    obj = hd.plate('breast_main', F, 'Chest', mat='steel', rim='roll', rim_mat='bronze', corner=.02)   # 4 real metal: thickness, rolled edge, bevels
    hd.rivets('breast_rivets', F, [(.06,.1),(.94,.1)], 'Chest');  hd.rib('breast_rib', F, [(.55,.95),(.60,.5),(.70,.12)], 'Chest', r=.0022, mat='bronze')
    return [obj, ...]                                     # or hd.mirror(objs) for the other side (X flipped, _L -> _R)

SURFACES  S(a,t) -> points (numpy, vectorised), S.n(a,t) normals, S.frame(a,t,turn) Matrix (X along a, Y against t, Z out), S.lift(d), S.mod(fn(a,t)->height)
    wrap(region, off, soft)   regions: torso (t = world z), head (t = world z), upperarm, forearm, thigh, shin (t = metres from the upper joint,
                              downwards, may be a little negative), foot (t = metres from the heel to the toe, angle 0 = up).
                              soft = how much it bridges muscle hollows (degrees and cm, 0 = skin tight). Limbs are the LEFT ones.
    loft(rows, a, b, front)   free elliptic sections: rows (t, rx, ry[, x, y[, power]]) along the axis a->b; smooth through the rows.
    onto(P, off), band(pts, w, off)   3D points pushed onto the body; band = ready strip for straps and belts over shoulders, waist, limbs
    net(P, c)                 smooth surface through a grid of 3D points P[row][col]; u,v 0..1; c = a point on the inner side.
OUTLINES  box(a0,a1,t0,t1,top,bot,left,right): shifts as functions of e=-1..1 (top/bot in t units, left/right in angle units)
    sides(top,right,bottom,left): four polylines of (a,t), top and bottom run a0->a1, left and right run t0->t1; a repeated point makes a corner.
SHEET     patch(S, O, keel=h, keel_w=.5, relief=[...]) -> F; relief items: flute(...) or any fn(u,v,P)->height
    flute(pts_uv, w, h, kind)   kind: 'ridge' (gothic crest with hollow flanks), 'round', 'groove' (h > 0 cuts in); w = full width. Keep w > 4*res.
METAL     plate(name, F, bone, mat, th, rim, rim_r, rim_mat, edges, corner, cuts, holes, res)
    rim 'roll' rolled bead, 'step' raised flat band (rim_r = its width/3), 'plain' bevel only. edges: which of t b l r get the rim.
    cuts=dict(u=[..],v=[..]) crisp cut panel lines along the sheet; holes=[(u0,u1,v0,v1)] real openings (fill with vent()).
ON TOP    seam (free form panel line), rib (raised wire), rivets, bolts, hinge, latch, strap (with buckle, holes, stitching), light, vent
FREE      tube, cable (loom with clamps), piston, lathe, block, bellows. Frames: hd.frame(p, z, x) or S.frame(..)
SCENE     reset(), part(name) -> collection used for all later objects, tag(obj, bone), weights(obj) automatic soft skin, mirror(objs)
BODY      body() -> object of the bare body (watertight, one surface), on_body(point, direction) -> (hit, normal, distance) or None, sdf(points)
MATERIALS mat(name): steel steel2 bronze mech carbon leather cloth lining blade glow, and suit, rubber, dark (hole insides)
RENDER    render(path, objs, views, w, samples), sheet(path, objs, close=(target, distance)), VIEWS. One picture, views side by side.
Run anything through:  bash <scratchpad>/tools/bl.sh <script.py> [args]
"""
import bpy, bmesh, os, sys, math, hashlib, inspect
import numpy as np
from math import pi, radians, degrees, sin, cos, sqrt
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); OUT = HERE+'/out'; CACHE = OUT+'/cache'; os.makedirs(CACHE, exist_ok=True)

# ------------------------------------------------------------------ joints and bones (same numbers as the animated knight)
HIP, KNEE, ANK, BALL = (.110, .0, 1.075), (.135, -.040, .595), (.145, .040, .120), (.160, -.115, .030)
SHO, ELB, WRI, HANDT = (.265, .010, 1.690), (.365, .060, 1.375), (.415, -.045, 1.095), (.425, -.075, 1.000)
HEAD = (0, -.010, 1.800)
GRIP_R = .0165                                             # sword grip: cylinder of this radius through HANDT along Y
BONES = {'Root': ((0, 0, 0), (0, 0, .2)), 'Hips': ((0, 0, 1.08), (0, 0, 1.18)), 'Spine': ((0, 0, 1.16), (0, 0, 1.34)), 'Chest': ((0, 0, 1.34), (0, 0, 1.70)),
 'Neck': ((0, 0, 1.73), (0, -.005, 1.80)), 'Head': (HEAD, (0, -.010, 2.0)), 'Core': ((0, -.215, 1.62), (0, -.30, 1.62)),
 'TassetF': ((0, -.150, 1.09), (0, -.170, .80)), 'Tasset_L': ((.150, -.03, 1.06), (.200, -.04, .80)),
 'Shoulder_L': ((.10, .01, 1.71), SHO), 'Pauldron_L': ((.18, .01, 1.77), (.40, .01, 1.74)), 'PauldronLow_R': ((-.29, .01, 1.70), (-.45, .02, 1.52)),
 'UpperArm_L': (SHO, ELB), 'Forearm_L': (ELB, WRI), 'Hand_L': (WRI, HANDT), 'Fingers_L': (HANDT, (.425, -.125, .97)), 'Thumb_L': ((.395, -.095, 1.05), (.395, -.125, .98)),
 'Blade_L': ((.425, -.225, 1.0), (.425, -1.275, 1.0)), 'Thigh_L': (HIP, KNEE), 'Shin_L': (KNEE, ANK), 'Foot_L': (ANK, BALL), 'Toe_L': (BALL, (BALL[0], BALL[1]-.12, .02))}
V = lambda p: np.asarray(p, float)
def lerp(a, b, t): return tuple(V(a)+(V(b)-V(a))*t)
def step(a, b, x): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
def _nrm(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)

# ------------------------------------------------------------------ scene
_col = [None]
def reset():
    """empty file, default units"""
    bpy.ops.wm.read_factory_settings(use_empty=True); _col[0] = None; _mats.clear(); _body.clear()
def part(name):
    """collection for everything made from now on"""
    c = bpy.data.collections.get(name)
    if not c: c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    _col[0] = c; return c
def tag(o, bone): o['bone'] = bone; return o
def _link(o): (_col[0] or part('part')).objects.link(o); return o
class Buf:
    """numpy mesh buffer: add grids and faces with materials, then make one object"""
    def __init__(s): s.v = []; s.f = []; s.m = []; s.uv = []; s.n = 0; s.names = []
    def slot(s, m):
        if m not in s.names: s.names.append(m)
        return s.names.index(m)
    def add(s, v, f, mat, uv=None, flip=False):
        """v (n,3); f (m,4) local indices (repeat the last one for a triangle); uv (n,2) in metres"""
        v = np.asarray(v, float).reshape(-1, 3); f = np.asarray(f, int).reshape(-1, 4)
        if flip: f = f[:, ::-1]
        k = s.slot(mat) if isinstance(mat, str) else np.array([s.slot(x) for x in mat[1]])[mat[0]]
        s.v.append(v); s.f.append(f+s.n); s.m.append(np.full(len(f), k) if np.isscalar(k) else k); s.uv.append(np.zeros((len(v), 2)) if uv is None else np.asarray(uv, float).reshape(-1, 2)); s.n += len(v)
    def grid(s, P, mat, uv=None, loop_u=False, flip=False):
        """P (rows, cols, 3); loop_u closes the columns"""
        m, n = P.shape[:2]; I = np.arange(m*n).reshape(m, n)
        if loop_u: I = np.concatenate([I, I[:, :1]], 1)
        f = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); s.add(P.reshape(-1, 3), f, mat, None if uv is None else uv.reshape(-1, 2), flip)
    def make(s, name, bone, sharp=35, weld=1e-6, smooth=True):
        v = np.concatenate(s.v); f = np.concatenate(s.f); m = np.concatenate(s.m); uv = np.concatenate(s.uv)
        if weld:
            q = np.round(v/max(weld, 1e-7)).astype(np.int64); _, first, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); fw = inv[f]; vw = v[first]
        else: fw, vw = f, v
        faces = []; lu = []; mm = []; L = []
        same = np.stack([fw == np.roll(fw, -1, 1)], 0)[0]; bad = same.sum(1); good = bad == 0
        # quads
        quads = fw[good]; opp = (quads[:, 0] == quads[:, 2]) | (quads[:, 1] == quads[:, 3]); quads = quads[~opp]; qi = np.nonzero(good)[0][~opp]
        tri = np.nonzero(bad == 1)[0]; keep = ~same[tri]; tf = fw[tri][keep].reshape(-1, 3); to = f[tri][keep].reshape(-1, 3)
        ok = (tf[:, 0] != tf[:, 1]) & (tf[:, 1] != tf[:, 2]) & (tf[:, 0] != tf[:, 2]); tf, to, tri = tf[ok], to[ok], tri[ok]
        me = bpy.data.meshes.new(name); nl = quads.size+tf.size; me.vertices.add(len(vw)); me.vertices.foreach_set('co', vw.astype(np.float32).ravel()); me.loops.add(nl); me.polygons.add(len(quads)+len(tf))
        me.loops.foreach_set('vertex_index', np.concatenate([quads.ravel(), tf.ravel()]).astype(np.int32))
        me.polygons.foreach_set('loop_start', np.concatenate([np.arange(len(quads))*4, len(quads)*4+np.arange(len(tf))*3]).astype(np.int32))
        me.polygons.foreach_set('material_index', np.concatenate([m[qi], m[tri]]).astype(np.int32))
        lay = me.uv_layers.new(name='UVMap'); lay.data.foreach_set('uv', uv[np.concatenate([f[qi].ravel(), to.ravel()])].astype(np.float32).ravel())
        for n in s.names: me.materials.append(mat(n))
        me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), smooth)); me.update(calc_edges=True); me.validate()
        if smooth: me.set_sharp_from_angle(angle=radians(sharp))
        return tag(_link(bpy.data.objects.new(name, me)), bone)
def mirror(objs):
    """copies of the objects on the other side; returns originals + copies"""
    new = []; sw = lambda n: n[:-2]+'_R' if n.endswith('_L') else n[:-2]+'_L' if n.endswith('_R') else n
    for o in objs:
        me = o.data.copy(); n = len(me.vertices); c = np.empty(n*3, np.float32); me.vertices.foreach_get('co', c); c[::3] *= -1; me.vertices.foreach_set('co', c); me.flip_normals(); me.update()
        q = bpy.data.objects.new(o.name+'_m', me); _link(q); tag(q, sw(o.get('bone', 'Root')))
        nm = [sw(g.name) for g in o.vertex_groups]; gs = list(q.vertex_groups)
        for i, g in enumerate(gs): g.name = f'tmp{i}'            # the mesh copy may bring the group names along: rename, never append
        for i, n_ in enumerate(nm):
            if i < len(gs): q.vertex_groups[i].name = n_
            else: q.vertex_groups.new(name=n_)
        if o.get('bones'): q['bones'] = o['bones']
        new.append(q)
    return list(objs)+new

# ------------------------------------------------------------------ the body: a smooth signed distance field of bones and muscles
def _ell(c, r, rot=(0, 0, 0), k=.035): return ('e', V(c), V(r), np.array(Matrix.Rotation(radians(rot[2]), 3, 'Z')@Matrix.Rotation(radians(rot[1]), 3, 'Y')@Matrix.Rotation(radians(rot[0]), 3, 'X')), k)
def _cone(a, b, ra, rb, k=.035): return ('c', V(a), V(b), (ra, rb), k)
def _anat():
    a = lambda t, d=(0, 0, 0): V(lerp(SHO, ELB, t))+V(d); f = lambda t, d=(0, 0, 0): V(lerp(ELB, WRI, t))+V(d)
    h = lambda t, d=(0, 0, 0): V(lerp(HIP, KNEE, t))+V(d); s = lambda t, d=(0, 0, 0): V(lerp(KNEE, ANK, t))+V(d); G = V(HANDT)
    hand = [_cone(G+(.030, .032, .058), G+(.040, -.030, .045), .021, .021, .02), _cone(G+(.041, .030, .012), G+(.041, -.036, .012), .017, .016, .02), _cone(WRI, G+(.032, .0, .055), .027, .026, .03)]
    for i in range(4):
        y = .036-.0235*i; R = .031; q = [G+(R*cos(radians(z)), y, R*sin(radians(z))) for z in (25, -25, -75, -125, -175, -215)]; hand += [_cone(u, v, .0118, .0112, .004) for u, v in zip(q, q[1:])]
    hand += [_cone(G+(.012, -.030, .055), G+(-.022, -.050, .034), .0155, .0135, .012), _cone(G+(-.022, -.050, .034), G+(-.033, -.044, .004), .0135, .0115, .006)]
    return dict(
     torso=[_ell((0, .005, 1.075), (.152, .104, .105)), _ell((0, .0, 1.225), (.132, .094, .18), k=.05), _ell((0, .014, 1.475), (.170, .120, .215), k=.05), _cone((0, .016, 1.665), (.185, .014, 1.672), .086, .068, .05),
      _ell((.076, -.070, 1.590), (.112, .046, .082), (6, 0, 12), .05), _ell((.128, .045, 1.495), (.060, .072, .165), (0, 10, 0), .04), _cone((.015, .030, 1.800), (.170, .022, 1.722), .043, .046, .04),
      _ell((.080, .062, 1.045), (.082, .072, .088), k=.03), _ell((.055, .070, 1.50), (.055, .062, .16), k=.03), _ell((.045, -.055, 1.27), (.046, .042, .15), k=.03), _ell((.100, -.010, 1.18), (.050, .070, .085), k=.04),
      _cone((0, .014, 1.690), (0, -.004, 1.845), .066, .057, .045)],
     head=[_ell((0, -.008, 1.915), (.074, .094, .103)), _ell((0, -.042, 1.850), (.050, .052, .058), k=.04)],
     arm=[_ell(V(SHO)+(.012, .002, -.012), (.074, .078, .098), (0, -16, 0)), _cone(SHO, ELB, .056, .043), _ell(a(.52, (.0, -.022, 0)), (.037, .037, .098), (-9, -17, 0), .025), _ell(a(.46, (.004, .024, 0)), (.042, .038, .115), (-9, -17, 0), .025),
      _ell(ELB, (.043, .046, .052)), _cone(ELB, WRI, .045, .029), _ell(f(.27, (.010, -.006, 0)), (.046, .050, .100), (20, -10, 0), .03), _ell(f(.30, (-.012, .012, 0)), (.034, .040, .100), (20, -10, 0), .03)],
     hand=hand,
     leg=[_cone(HIP, KNEE, .090, .056, .04), _ell(h(.38, (.012, -.026, 0)), (.070, .062, .185), (5, -3, 0)), _ell(h(.40, (-.012, .034, 0)), (.062, .056, .180), (5, -3, 0)), _ell(h(.80, (-.024, -.012, 0)), (.034, .042, .070), k=.03),
      _ell(h(.74, (.026, -.010, 0)), (.034, .042, .085), k=.03), _ell(V(KNEE)+(0, -.010, .0), (.050, .054, .064), k=.03), _cone(KNEE, ANK, .050, .034, .04), _ell(s(.27, (-.010, .030, 0)), (.050, .052, .120), (-10, 0, 0), .03),
      _ell(s(.30, (.014, .014, 0)), (.044, .050, .130), (-10, 0, 0), .03), _ell(ANK, (.037, .042, .046), k=.03)],
     foot=[_ell((.146, .062, .046), (.034, .046, .046), k=.03), _cone((.147, .022, .078), (.158, -.105, .040), .040, .034, .04), _ell((.162, -.150, .029), (.045, .070, .029), (0, 0, 5), .03), _cone((.147, .05, .032), (.160, -.11, .028), .032, .028, .03)])
_ANAT = _anat()
def _prim(p, q):
    if q[0] == 'e':
        l = (p-q[1])@q[3]; k0 = np.linalg.norm(l/q[2], axis=-1); k1 = np.linalg.norm(l/q[2]**2, axis=-1); return k0*(k0-1)/np.maximum(k1, 1e-9)
    ab = q[2]-q[1]; h = np.clip(((p-q[1])@ab)/(ab@ab), 0, 1); return np.linalg.norm(p-q[1]-h[..., None]*ab, axis=-1)-(q[3][0]+(q[3][1]-q[3][0])*h)
def _smin(a, b, k): h = np.maximum(k-np.abs(a-b), 0)/k; return np.minimum(a, b)-h*h*k*.25
def sdf(P, groups=('torso', 'head', 'arm', 'hand', 'leg', 'foot'), both=True):
    """distance to the body (negative inside); groups limits it to some limbs, both=False leaves out the right side"""
    p = np.array(P, float); d = None
    if both: p[..., 0] = np.abs(p[..., 0])
    for g in groups:
        e = None
        for q in _ANAT[g]: v = _prim(p, q); e = v if e is None else _smin(e, v, q[-1])
        d = e if d is None else _smin(d, e, .006 if g == 'hand' else .035)
    return d
_body = {}
def _body_mesh(vox=.004):
    key = hashlib.md5((inspect.getsource(_anat)+inspect.getsource(sdf)+str(vox)).encode()).hexdigest()[:10]; path = f'{CACHE}/body_{key}.npz'
    if os.path.exists(path):
        try: z = np.load(path); return z['v'], z['f']
        except Exception: pass
    import openvdb
    lo, hi = V((-.52, -.26, -.02)), V((.52, .20, 2.06)); n = np.ceil((hi-lo)/vox).astype(int); D = np.empty(n, np.float32); x, y = [lo[i]+vox*np.arange(n[i]) for i in (0, 1)]
    XY = np.stack(np.meshgrid(x, y, indexing='ij'), -1)
    for k in range(0, n[2], 16):
        z = lo[2]+vox*np.arange(k, min(k+16, n[2])); P = np.empty((n[0], n[1], len(z), 3)); P[..., :2] = XY[:, :, None]; P[..., 2] = z; D[:, :, k:k+16] = sdf(P)
    g = openvdb.FloatGrid(1.); g.copyFromArray(np.clip(D, -.02, .02)); v, f = g.convertToQuads(0.) if hasattr(g, 'convertToQuads') else g.convertToPolygons(0.)[::2]
    v = np.asarray(v, float)*vox+lo
    for _ in range(2):                                       # put the points exactly on the field
        e = 5e-4; G = np.stack([sdf(v+V(d)*e)-sdf(v-V(d)*e) for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], -1); v -= _nrm(G)*np.clip(sdf(v), -.003, .003)[:, None]
    f = np.asarray(f, int); a = v[f]; nn = np.cross(a[:, 2]-a[:, 0], a[:, 3]-a[:, 1]); c = a.mean(1); e = 1e-3
    if np.mean(sdf(c+_nrm(nn)*e)-sdf(c-_nrm(nn)*e)) < 0: f = f[:, ::-1]
    tmp = path+f'.{os.getpid()}.npz'; np.savez(tmp, v=v, f=f)
    try: os.replace(tmp, path)
    except OSError: pass
    return v, f
def body(name='body', mat_='suit'):
    """the bare body as one watertight smooth object"""
    v, f = _body_mesh(); b = Buf(); b.add(v, f, mat_, v[:, [0, 2]]); return b.make(name, 'Root', sharp=180, weld=0)
def on_body(p, d):
    """ray from p along d: (hit point, normal, distance) or None. Start outside and shoot in, or start inside to find the skin from within"""
    if 'bvh' not in _body: v, f = _body_mesh(); _body['bvh'] = BVHTree.FromPolygons(v.tolist(), f.tolist())
    h = _body['bvh'].ray_cast(Vector(p), Vector(d).normalized()); return (h[0], h[1], h[3]) if h[0] else None

# ------------------------------------------------------------------ surfaces
def _bl(M, x, y):
    """cubic (Catmull-Rom) lookup in M[row y, col x,...], clamped"""
    m, n = M.shape[:2]; x = np.clip(x, 0, n-1-1e-6); y = np.clip(y, 0, m-1-1e-6); i, j = x.astype(int), y.astype(int); a, b = x-i, y-j
    w = lambda t: (-.5*t+t*t-.5*t**3, 1-2.5*t*t+1.5*t**3, .5*t+2*t*t-1.5*t**3, -.5*t*t+.5*t**3); A, B = w(a), w(b); r = 0
    ex = M.ndim-2; sh = lambda q: q.reshape(q.shape+(1,)*ex)
    def tap(jj, ii):                                         # linear extrapolation at the border keeps the ends straight
        ci, cj = np.clip(ii, 0, n-1), np.clip(jj, 0, m-1); v = M[cj, ci]
        ri = np.where(ii < 0, 1, np.where(ii > n-1, n-2, ci)); rj = np.where(jj < 0, min(1, m-1), np.where(jj > m-1, max(m-2, 0), cj)); return v*2-M[rj, ri] if ((ri != ci).any() or (rj != cj).any()) else v
    for q in range(4):
        for p in range(4): r = r+tap(j+q-1, i+p-1)*sh(A[p]*B[q])
    return r
class Surf:
    """callable surface. f(a,t)->(...,3); da, dt: steps for the normals; sgn makes them point out"""
    def __init__(s, f, da, dt, c=None, sample=None):
        s.f, s.da, s.dt, s.sgn = f, da, dt, 1.
        if c is not None: a, t = [np.array([float(x)]) for x in sample]; s.sgn = 1. if ((s.f(a, t)-c(a, t))*s.n(a, t)).sum() > 0 else -1.
    def __call__(s, a, t): a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float)); return s.f(a, t)
    def n(s, a, t):
        a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float)); return s.sgn*_nrm(np.cross(s.f(a+s.da, t)-s.f(a-s.da, t), s.f(a, t+s.dt)-s.f(a, t-s.dt)))
    def lift(s, d): return s.mod(lambda a, t: np.full(np.shape(a), float(d)))
    def mod(s, fn):
        q = Surf(lambda a, t: s.f(a, t)+s.n(a, t)*np.asarray(fn(a, t))[..., None], s.da, s.dt); q.sgn = s.sgn; return q
    def frame(s, a, t, turn=0, lift=0):
        """Matrix at a point: X runs along the first coordinate, Y against the second (up on most plates), Z out"""
        a, t = float(a), float(t); p = s(a, t); z = Vector(s.n(a, t)); x = Vector(s(a+s.da, t)-s(a-s.da, t)); return frame(Vector(p)+z*lift, z, x)@Matrix.Rotation(radians(turn), 4, 'Z')
def frame(p, z, x=(1, 0, 0)):
    """Matrix with origin p, Z along z and X as near to x as possible"""
    z = Vector(z).normalized(); x = Vector(x); x = x-z*x.dot(z); x = x if x.length > 1e-6 else z.orthogonal(); x.normalize(); y = z.cross(x); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = Vector(p); return M
# region: axis start, axis end, direction of angle 0, field groups, range of t
REGION = dict(torso=((0, .008, 0), (0, .008, 1), (0, -1, 0), ('torso',), (1.00, 1.80)), head=((0, -.012, 0), (0, -.012, 1), (0, -1, 0), ('head', 'torso'), (1.76, 2.0)),
 upperarm=(SHO, ELB, (0, -1, 0), ('arm',), (-.09, .345)), forearm=(ELB, WRI, (0, -1, 0), ('arm',), (-.07, .345)), thigh=(HIP, KNEE, (0, -1, 0), ('leg',), (-.08, .52)), shin=(KNEE, ANK, (0, -1, 0), ('leg',), (-.10, .50)),
 foot=((.146, .115, .036), (.163, -.235, .030), (0, 0, 1), ('foot',), (.0, .35)))
def axis(region):
    """origin, matrix columns (out +90, front 0, along t) of a region"""
    a, b, fr = [V(q) for q in REGION[region][:3]]; z = _nrm(b-a); fr = _nrm(fr-z*(fr@z)); x = np.cross(z, fr); x = x if x[0] > 0 else -x; return a, x, fr, z
_wr = {}
def _blur(R, sa, st):
    def g(s): n = int(3*s+1); k = np.exp(-.5*(np.arange(-n, n+1)/max(s, 1e-3))**2); return k/k.sum(), n
    if sa: k, n = g(sa); Q = np.concatenate([R[:, -n:], R, R[:, :n]], 1); R = np.stack([np.convolve(r, k, 'valid') for r in Q])
    if st: k, n = g(st); Q = np.concatenate([2*R[:1]-R[n:0:-1], R, 2*R[-1:]-R[-2:-n-2:-1]]); R = np.stack([np.convolve(r, k, 'valid') for r in Q.T]).T
    return R
def wrap(region, off=.016, soft=6):
    """surface that follows the body at a distance `off`; soft: smoothing (degrees round, mm*2 along). Never dips under off."""
    o, x, fr, z = axis(region); t0, t1 = REGION[region][4]; nt = int((t1-t0)/.004)+1; T = np.linspace(t0, t1, nt); A = np.radians(np.arange(0, 360, 2.)); key = region
    if key not in _wr:
        path = f'{CACHE}/wrap_{region}_{hashlib.md5((inspect.getsource(_anat)+inspect.getsource(sdf)+str(REGION[region])+str(HIP)).encode()).hexdigest()[:10]}.npy'
        try: r = np.load(path)
        except Exception:
            d = np.sin(A)[:, None]*x+np.cos(A)[:, None]*fr; base = o+T[:, None]*z; r = np.full((nt, len(A)), .34)
            for _ in range(60): r = np.maximum(r-.9*sdf(base[:, None]+d[None]*r[..., None], REGION[region][3], region in ('torso', 'head')), .004)
            tmp = f'{path}.{os.getpid()}.npy'; np.save(tmp, r)
            try: os.replace(tmp, path)
            except OSError: pass
        _wr[key] = r
    R = _wr[key]; w = _blur(R, soft/2, soft/2) if soft else R
    for _ in range(3): w = w+_blur(np.maximum(R-w, 0), soft/2, soft/2) if soft else w
    ga = np.gradient(np.concatenate([w[:, -2:], w, w[:, :2]], 1), radians(2), axis=1)[:, 2:-2]/w; gt = np.gradient(w, T, axis=0); w = w+off*np.minimum(np.sqrt(1+ga**2+gt**2), 1.8)
    if soft: w = w+np.maximum(0, _blur(np.maximum(R+off-w, 0), 1, 1))
    M = np.concatenate([w[:, -3:], w, w[:, :4]], 1)          # wrap round
    def f(a, t):
        q = np.mod(a, 360)/2+3; rr = _bl(M, q, (t-t0)/(T[1]-T[0])); a = np.radians(a); return o+t[..., None]*z+(np.sin(a)[..., None]*x+np.cos(a)[..., None]*fr)*rr[..., None]
    return Surf(f, .5, .001, lambda a, t: o+t[..., None]*z, (20, (t0+t1)/2))
def loft(rows, a=(0, 0, 0), b=(0, 0, 1), front=(0, -1, 0)):
    """elliptic sections (t, rx, ry[, x, y[, power]]) along a->b, smooth through the rows; x shifts to 90 deg, y to 0 deg. S(angle, t)"""
    R = np.array([(*r, 0, 0, 2.)[:3+2+1] if len(r) >= 6 else (*r, *(0, 0)[:5-len(r)], 2.) for r in rows], float); R = R[np.argsort(R[:, 0])]; T = R[:, 0]; o, e, fr = V(a), V(b), V(front); z = _nrm(e-o); fr = _nrm(fr-z*(fr@z)); x = np.cross(z, fr)
    if abs(x[0]) > .2 and x[0] < 0: x = -x
    D = np.zeros_like(R); h = np.diff(T)[:, None]; s = np.diff(R, axis=0)/h; D[0], D[-1] = s[0], s[-1]
    if len(R) > 2: w1, w2 = 2*h[1:]+h[:-1], h[1:]+2*h[:-1]; ok = s[:-1]*s[1:] > 0; D[1:-1] = np.where(ok, (w1+w2)/(w1/np.where(ok, s[:-1], 1)+w2/np.where(ok, s[1:], 1)), 0)     # monotone cubic
    def f(an, t):
        i = np.clip(np.searchsorted(T, t)-1, 0, len(T)-2); H = (T[i+1]-T[i])[..., None]; q = ((t-T[i])/(T[i+1]-T[i]))[..., None]; q = np.clip(q, 0, 1); A, B = R[i], R[i+1]
        S = A*(1+2*q)*(1-q)**2+D[i]*H*q*(1-q)**2+B*q*q*(3-2*q)+D[i+1]*H*q*q*(q-1); an = np.radians(an); c, n = np.cos(an), np.sin(an); p = 2/S[..., 5]; se = lambda v: np.sign(v)*np.abs(v)**p
        return o+t[..., None]*z+(S[..., 3]+S[..., 1]*se(n))[..., None]*x+(S[..., 4]+S[..., 2]*se(c))[..., None]*fr
    return Surf(f, .4, .0008, lambda a, t: o+t[..., None]*z, (20, (T[0]+T[-1])/2))
def net(P, c=(0, 0, 1.2)):
    """smooth surface through the 3D points P[row][col]; S(u, v) with u along the columns; c = a point on the inner side"""
    M = np.array(P, float); m, n = M.shape[:2]; return Surf(lambda u, v: _bl(M, u*(n-1), v*(m-1)), 2e-3, 2e-3, lambda u, v: V(c), (.5, .5))

def onto(P, off=.02, steps=12):
    """moves 3D points (any array shape) to the distance `off` from the body; use the result in net()"""
    P = np.array(P, float); e = 5e-4
    for _ in range(steps): g = np.stack([sdf(P+V(d)*e)-sdf(P-V(d)*e) for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], -1); P = P-_nrm(g)*(sdf(P)-off)[..., None]*.8
    return P
def band(pts, w=.03, off=.02, n=24):
    """strip surface over the body along rough 3D points: u along the path, v across the width w. For straps and belts: strap(name, band([...]), [(0,.5),(1,.5)], bone)"""
    C = onto(curve(pts)(np.linspace(0, 1, n)), off); C = np.stack([np.convolve(np.pad(C[:, k], 2, 'reflect', reflect_type='odd'), (.1, .2, .4, .2, .1), 'valid') for k in range(3)], -1); C = onto(C, off, 6); T = _nrm(np.gradient(C, axis=0)); e = 5e-4
    N = _nrm(np.stack([sdf(C+V(d)*e)-sdf(C-V(d)*e) for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], -1)); S = _nrm(np.cross(T, N)); P = np.stack([onto(C+S*w*k, off, 6) for k in (-.5, -.25, 0, .25, .5)]); F = net(P); F.sgn = 1.; u = np.array([.5]); F.sgn = 1. if (F.n(u, u)[0]@N[n//2]) > 0 else -1.; return F

# ------------------------------------------------------------------ outlines: (u,v) -> (a,t)
def curve(P, sharp=True):
    """arc-length spline through 2D or 3D points as fn(s in 0..1); a repeated point is a corner"""
    P = [V(p) for p in P]; runs = [[P[0]]]
    for p in P[1:]:
        if np.allclose(p, runs[-1][-1]): runs.append([p])
        else: runs[-1].append(p)
    D = []
    for r in runs:
        if len(r) < 2: continue
        Q = np.array([2*r[0]-r[1], *r, 2*r[-1]-r[-2]])
        for i in range(1, len(Q)-2):
            q = np.linspace(0, 1, 25)[:, None]; a, b, c, d = Q[i-1:i+3]; D.append(.5*(2*b+(c-a)*q+(2*a-5*b+4*c-d)*q*q+(3*b-a-3*c+d)*q**3))
    D = np.concatenate(D); sc = np.ptp(D, axis=0); sc = sc.max() if D.shape[1] == 3 else np.where(sc > 1e-9, sc, 1.); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(D/sc, axis=0), axis=1))]); L /= max(L[-1], 1e-9)
    return lambda s: np.stack([np.interp(s, L, D[:, k]) for k in range(D.shape[1])], -1)
def sides(top, right, bottom, left):
    """Coons patch between four polylines of (a,t). top, bottom run a0->a1; left, right run t0->t1; corners must agree"""
    T, R, B, L = map(curve, (top, right, bottom, left)); c = [V(top[0]), V(top[-1]), V(bottom[0]), V(bottom[-1])]; q = np.linspace(0, 1, 101)
    def soft(C):                                             # corners of a side fade out quickly towards the middle of the sheet
        P = C(q); k = np.exp(-.5*(np.arange(-40, 41)/13.)**2); k /= k.sum(); Z = np.stack([np.convolve(np.pad(P[:, i], 40, 'reflect', reflect_type='odd'), k, 'valid') for i in range(2)], -1); return lambda s, w: (lambda z: z+(C(s)-z)*w[..., None]**5)(np.stack([np.interp(s, q, Z[:, i]) for i in range(2)], -1))
    T, R, B, L = map(soft, (T, R, B, L))
    def f(u, v): U, W = u[..., None], v[..., None]; return (1-W)*T(u, 1-v)+W*B(u, v)+(1-U)*L(v, 1-u)+U*R(v, u)-((1-U)*(1-W)*c[0]+U*(1-W)*c[1]+(1-U)*W*c[2]+U*W*c[3])
    return f
def box(a0, a1, t0, t1, top=None, bot=None, left=None, right=None):
    """rectangle in (angle, t) whose sides are shifted by functions of e = -1..1"""
    z = lambda e: 0*e; fn = lambda g: (np.vectorize(g, otypes=[float]) if g else z); top, bot, left, right = map(fn, (top, bot, left, right))
    return lambda u, v: np.stack([a0+(a1-a0)*u+left(2*v-1)*(1-u)+right(2*v-1)*u, t0+(t1-t0)*v+top(2*u-1)*(1-v)+bot(2*u-1)*v], -1)
def flute(pts, w=.024, h=.004, kind='ridge', taper=.12):
    """relief along a (u,v) curve, w = full width, fades out over `taper` of its length at both ends"""
    return dict(pts=pts, w=w, h=h, kind=kind, taper=taper)
def patch(S, O=None, keel=0., keel_w=.5, relief=()):
    """sheet F(u,v) = surface S inside outline O with relief hammered into it"""
    O = O or (lambda u, v: np.stack([u, v], -1)); relief = [relief] if isinstance(relief, dict) or callable(relief) else list(relief)
    base = lambda u, v: (lambda q: S(q[..., 0], q[..., 1]))(O(u, v)); bn = lambda u, v: (lambda q: S.n(q[..., 0], q[..., 1]))(O(u, v)); items = []
    for r in relief:
        if callable(r): items.append(r); continue
        c = curve(r['pts'])(np.linspace(0, 1, 40)); C = base(c[:, 0], c[:, 1]); items.append((r, C))
    def height(u, v, P):
        h = np.zeros(u.shape)
        if keel: h += keel*np.maximum(0, 1-np.abs(2*u-1)/keel_w)**2
        for it in items:
            if callable(it): h = h+it(u, v, P); continue
            r, C = it; a, b = C[:-1], C[1:]; ab = b-a; L2 = np.maximum((ab*ab).sum(-1), 1e-12); X = P.reshape(-1, 3); best = np.full(len(X), 9.); at = np.zeros(len(X)); near = (np.abs(X-C.mean(0)).max(-1) < np.ptp(C, axis=0).max()/2+r['w'])
            Y = X[near]; bb = best[near]; aa = at[near]
            for k in range(len(a)): q = np.clip(((Y-a[k])@ab[k])/L2[k], 0, 1); d = np.linalg.norm(Y-a[k]-q[:, None]*ab[k], axis=-1); m = d < bb; bb = np.where(m, d, bb); aa = np.where(m, (k+q)/len(a), aa)
            best[near] = bb; at[near] = aa; x = np.clip(best/(r['w']/2), 0, 1); tp = r['taper']; e = step(0, tp, at)*step(0, tp, 1-at) if tp else 1.
            g = {'ridge': (1-x)**2*(1+.0*x), 'round': (1-x*x)**2, 'groove': -(1-x*x)**2}[r['kind']]; h = h+(r['h']*g*e).reshape(u.shape)
        return h
    f = lambda u, v: (lambda P: P+bn(u, v)*height(u, v, P)[..., None])(base(u, v)); F = Surf(f, 2e-3, 2e-3); F.sgn = 1.; u = np.array([.45]); v = np.array([.45])
    if (F.n(u, v)*bn(u, v)).sum() < 0: F.sgn = -1.
    F.base, F.bn, F.height = base, bn, height; return F

# ------------------------------------------------------------------ plates
def _prof(kind, r, th):
    """outer profile [(d, h)] from the edge inwards and underside profile from the edge inwards"""
    c = -th/2
    if kind == 'roll':
        e = math.asin(min(.95, (th/2)/r)); up = [(r-r*cos(a), c+r*sin(a)) for a in np.linspace(0, pi-e, 11)]; d = up[-1][0]; up += [(d+.0005, -.0007), (d+.0016, -.0006), (d+.0030, 0)]
        dn = [(r-r*cos(a), c-r*sin(a)) for a in np.linspace(0, pi-e, 7)[1:]]; return up, dn, d+.0004
    if kind == 'step':
        w, h, b = r*3, r*.45, min(.0011, r*.3); up = [(0, c), (0, h-b), (b*.35, h-b*.35), (b, h), (w/2, h), (w-b, h), (w-b*.35, h-b*.4), (w, h*.2), (w+.0002, -.0008), (w+.0014, -.0008), (w+.0024, 0)]
        return up, [(0, -th+b), (b*.35, -th+b*.35), (b, -th)], w+.0002
    b = min(.0016, th*.35); return [(0, c), (0, -b), (b*.3, -b*.3), (b, 0), (b*2.2, 0)], [(0, -th+b*.6), (b*.6, -th)], 0
CUT = [(-.0030, 0), (-.0017, 0), (-.0011, -.0004), (-.0008, -.0026), (0, -.0028), (.0008, -.0026), (.0011, -.0004), (.0017, 0), (.0030, 0)]
def plate(name, F, bone, mat='steel', th=.005, rim='roll', rim_r=.0042, rim_mat=None, edges='tblr', corner=.010, cuts=None, holes=(), res=.0026, inner='steel2'):
    """a forged sheet with real thickness. See the module docstring. Returns one object; coordinates stay available through F(u,v)."""
    if not hasattr(F, 'base'): F = patch(F)
    cuts = cuts or {}; q = np.linspace(0, 1, 41); U, W = np.meshgrid(q, q); G = F.base(U, W); Lu = np.linalg.norm(np.diff(G, axis=1), axis=-1).sum(1); Lv = np.linalg.norm(np.diff(G, axis=0), axis=-1).sum(0)
    P = {s: _prof(rim if s in edges else 'plain', rim_r, th) for s in 'tblr'}
    def lines(a, b, cc, hh, L):
        """(fraction, metres, cut height, hole flag) of the sample lines"""
        A = [([(0., d, 0.) for d, _ in P[a][0]])]+[[(c, d, h) for d, h in CUT] for c in cc]+[[(c, d, 0.) for d in (-.0024, -.0010, 0, .0010, .0024)] for c in hh]+[[(1., -d, 0.) for d, _ in reversed(P[b][0])]]
        A[1:-1] = sorted(A[1:-1], key=lambda g: g[0][0]); out = list(A[0])
        for g in A[1:]:
            f0, o0, _ = out[-1]; f1, o1, _ = g[0]; n = max(2, 2*int(math.ceil(((f1-f0)*L+o1-o0)/res/2))); out += [(f0+(f1-f0)*k/n, o0+(o1-o0)*k/n, 0.) for k in range(1, n)]+g
        return np.array(out)
    hu = sorted({x for h in holes for x in h[:2]}); hv = sorted({x for h in holes for x in h[2:]}); I = lines('l', 'r', cuts.get('u', ()), hu, Lu.mean()); J = lines('t', 'b', cuts.get('v', ()), hv, Lv.mean()); ni, nj = len(I), len(J)
    mx = max(I[len(P['l'][0])-1, 1], -I[-len(P['r'][0]), 1]); my = max(J[len(P['t'][0])-1, 1], -J[-len(P['b'][0]), 1])
    u0 = I[:, 0]+I[:, 1]/Lu.mean(); v0 = J[:, 0]+J[:, 1]/Lv.mean(); LU = np.interp(v0, q, Lu)[:, None]*np.ones(ni); LV = np.interp(u0, q, Lv)[None]*np.ones((nj, 1))
    ku = np.minimum(1, LU/(3*mx+1e-9)); kv = np.minimum(1, LV/(3*my+1e-9)); u = I[None, :, 0]+I[None, :, 1]*ku/LU.clip(1e-5); v = J[:, None, 0]+J[:, None, 1]*kv/LV.clip(1e-5)
    pu = lambda d: np.minimum(1, LU/(3*mx+1e-9))*d/LU.clip(1e-5); pv = lambda d: np.minimum(1, LV/(3*my+1e-9))*d/LV.clip(1e-5)
    def pos(u, v, h, LU=LU, LV=LV):
        if corner:                                           # square corner cells -> quarter discs
            du, dv = np.minimum(u, 1-u)*LU, np.minimum(v, 1-v)*LV; rc = np.minimum(corner, np.minimum(LU, LV)*.45)+1e-9; x, y = 1-du/rc, 1-dv/rc; m = (x > 0) & (y > 0); s = np.where(m, np.maximum(x, y)/np.maximum(np.hypot(x, y), 1e-9), 1)
            nu, nv = np.where(m, (1-x*s)*rc/LU.clip(1e-5), np.minimum(u, 1-u)), np.where(m, (1-y*s)*rc/LV.clip(1e-5), np.minimum(v, 1-v)); u = np.where(u > .5, 1-nu, nu); v = np.where(v > .5, 1-nv, nv)
        B = F.base(u, v); return B+F.bn(u, v)*(h+F.height(u, v, B))[..., None], u, v
    dl, dr, dt, db = u*LU, (1-u)*LU, v*LV, (1-v)*LV; D = np.stack([dl, dr, dt, db]); near = D.argmin(0); H = np.zeros((nj, ni)); band = np.zeros((nj, ni), bool)
    for k, s in enumerate('lrtb'): pr = np.array(P[s][0]); d = D[k]/(ku if k < 2 else kv); o = np.argsort(pr[:, 0], kind='stable'); H = np.where(near == k, np.interp(d, pr[o, 0], pr[o, 1]), H); band |= (near == k) & (d < P[s][2])
    # profiles with a vertical first step: the very edge line keeps the profile's first height
    for k, (sl, s) in enumerate((((slice(None), 0), 'l'), ((slice(None), -1), 'r'), ((0, slice(None)), 't'), ((-1, slice(None)), 'b'))): H[sl] = -th/2
    for k, (ax, s) in enumerate(((1, 'l'), (1, 'r'), (0, 't'), (0, 'b'))):
        pr = P[s][0]
        if pr[1][0] == 0: sl = (slice(1, -1), 1 if s == 'l' else -2) if ax else (1 if s == 't' else -2, slice(1, -1)); H[sl] = pr[1][1]
    cu, cv = I[:, 2][None]*np.ones((nj, 1)), J[:, 2][:, None]*np.ones(ni); cut = np.minimum(cu, cv); H = np.where(cut < 0, np.where(band, H+cut*.4, cut), H); inh = np.zeros((nj-1, ni-1), bool); b = Buf()
    top, uu, vv = pos(u, v, H); UV = np.stack([u*Lu.mean(), -v*Lv.mean()], -1); idx = np.arange(nj*ni).reshape(nj, ni); fq = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1)
    at = lambda X, c: int(np.argmin(np.abs(X[:, 0]-c)+np.abs(X[:, 1])*100)); loops = []
    for h in holes: i0, i1, j0, j1 = at(I, h[0]), at(I, h[1]), at(J, h[2]), at(J, h[3]); inh[j0:j1, i0:i1] = True; loops.append((i0, i1, j0, j1))
    flip = F.sgn > 0; cb = band[:-1, :-1] & band[1:, 1:] & band[1:, :-1] & band[:-1, 1:]; mi = np.where(cb & bool(rim_mat), 1, 0); mi = np.where((np.maximum(cut[:-1, :-1], cut[1:, 1:]) < -.0010), 2, mi); mats = [mat, rim_mat or mat, 'dark']
    b.add(top.reshape(-1, 3), fq[~inh], (mi[~inh], mats), UV, flip)
    # the underside: strips that turn round the edge, then the inner sheet
    nd = max(len(P[s][1]) for s in 'tblr'); dn = {s: P[s][1]+[P[s][1][-1]]*(nd-len(P[s][1])) for s in 'tblr'}; loop = np.concatenate([idx[0, :-1], idx[:-1, -1], idx[-1, :0:-1], idx[:0:-1, 0]]); side = np.concatenate([['t']*(ni-1), ['r']*(nj-1), ['b']*(ni-1), ['l']*(nj-1)])
    fl_ = lambda X: X.reshape(-1)[loop]; ul, vl, LUl, LVl = map(fl_, (u, v, LU, LV)); prev = top.reshape(-1, 3)[loop]; uvl = UV.reshape(-1, 2)[loop]; ring = [prev]
    for k in range(nd):
        d = {s: dn[s][k] for s in 'tblr'}; cl, cr, ct, cb_ = pu(d['l'][0]), 1-pu(d['r'][0]), pv(d['t'][0]), 1-pv(d['b'][0]); hl = np.select([side == x for x in 'tblr'], [d[x][1] for x in 'tblr']); ring.append(pos(np.clip(ul, fl_(cl), fl_(cr)), np.clip(vl, fl_(ct), fl_(cb_)), hl, LUl, LVl)[0])
    R = np.stack(ring); b.grid(R, rim_mat or mat, np.repeat(uvl[None], len(R), 0)+np.linspace(0, .008, len(R))[:, None, None], loop_u=True, flip=not flip)
    b.add(pos(np.clip(u, cl, cr), np.clip(v, ct, cb_), np.full((nj, ni), -th))[0].reshape(-1, 3), fq[~inh], inner, UV, not flip)
    for i0, i1, j0, j1 in loops:
        lp = np.concatenate([idx[j0, i0:i1], idx[j0:j1, i1], idx[j1, i1:i0:-1], idx[j1:j0:-1, i0]]); a = top.reshape(-1, 3)[lp]; low = pos(u, v, np.full((nj, ni), -th))[0].reshape(-1, 3)[lp]; b.grid(np.stack([a, low]), mat, loop_u=True, flip=flip)
    return b.make(name, bone, sharp=38, weld=2e-5)
def shell(name, S, bone, mat, a=(0, 360), t=(0, 1), h=None, res=.003, uv=1., sharp=60):
    """thin open skin: a tube or strip of surface S with height function h(a,t); for soft layers under plates"""
    q = np.linspace(0, 1, 60); full = abs(a[1]-a[0]) >= 360; Lt = np.linalg.norm(np.diff(S(np.full(60, sum(a)/2), t[0]+(t[1]-t[0])*q), axis=0), axis=1).sum(); La = np.linalg.norm(np.diff(S(a[0]+(a[1]-a[0])*q, np.full(60, sum(t)/2)), axis=0), axis=1).sum()
    A, T = np.meshgrid(np.linspace(*a, int(La/res)+2), np.linspace(*t, int(Lt/res)+2)); P = S(A, T); P = P+S.n(A, T)*np.asarray(h(A, T))[..., None] if h else P; b = Buf()
    UV = np.stack([(A-a[0])/(a[1]-a[0])*La, (T-t[0])/(t[1]-t[0])*Lt], -1); b.grid(P, mat, UV, flip=S.sgn > 0); return b.make(name, bone, sharp=sharp, weld=2e-6)

# ------------------------------------------------------------------ small hardware. Everything is a lathe, a rounded block or a swept profile
def _xf(M, v): m = np.array(M); return v@m[:3, :3].T+m[:3, 3]
def _lathe(b, prof, M, mat, n=24, uvs=1.):
    """prof [(r, z)] from bottom to top, turned round Z of M"""
    p = np.array(prof, float); a = np.linspace(0, 2*pi, n, endpoint=False); G = np.stack([p[:, :1]*np.cos(a), p[:, :1]*np.sin(a), np.repeat(p[:, 1:], n, 1)], -1); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    uv = np.stack(np.broadcast_arrays(a*p[:, 0].max(), L[:, None]), -1); b.grid(_xf(M, G.reshape(-1, 3)).reshape(G.shape), mat, uv, loop_u=True)
def _cyl(b, M, r, h, mat, n=24, c=None, z0=0., r2=None):
    c = min(r, h)*.18 if c is None else c; r2 = r if r2 is None else r2; k = c*.293; _lathe(b, [(0, z0), (r-c, z0), (r-k, z0+k), (r, z0+c), (r2, z0+h-c), (r2-k, z0+h-k), (r2-c, z0+h), (0, z0+h)], M, mat, n)
def _ring(b, M, r1, r0, h, mat, n=32, c=None, z0=0.):
    c = min(r1-r0, h)*.2 if c is None else c; _lathe(b, [(r0, z0+h-c), (r0, z0+c), (r0+c, z0), (r1-c, z0), (r1, z0+c), (r1, z0+h-c), (r1-c, z0+h), (r0+c, z0+h), (r0, z0+h-c)], M, mat, n)
_blk = {}
def _block(b, M, size, mat, bev=None, taper=(1, 1), segs=2):
    """rounded box centred on M; taper scales the top (+Z)"""
    x, y, z = size; bev = min(size)*.18 if bev is None else min(bev, min(size)*.49); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: k = v.co.z > 0; v.co = (v.co.x*x*(taper[0] if k else 1), v.co.y*y*(taper[1] if k else 1), v.co.z*z)
    if bev > 0: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=segs, profile=.6, affect='EDGES', clamp_overlap=True)
    bm.verts.index_update(); v = np.array([q.co for q in bm.verts]); f = [[l.index for l in g.verts] for g in bm.faces]; bm.free(); F = []
    for g in f: F += [g] if len(g) == 4 else [g+[g[-1]]] if len(g) == 3 else [[g[0], g[i], g[i+1], g[i+1]] for i in range(1, len(g)-1)]
    b.add(_xf(M, v), F, mat, v[:, :2]+v[:, 2:])
def _frames(P, up=None):
    """tangent, side, normal along a polyline without twist; up = vectors that the normals follow"""
    T = _nrm(np.gradient(P, axis=0)); 
    if up is not None: N = _nrm(up-T*(up*T).sum(-1, keepdims=True))
    else:
        N = np.empty_like(P); n = V(Vector(T[0]).orthogonal().normalized())
        for i in range(len(P)): n = n-T[i]*(n@T[i]); n = n/np.linalg.norm(n); N[i] = n
    return T, np.cross(T, N), N
def _sweep(b, P, prof, mat, up=None, scale=None, closed=True, caps=True):
    """profile [(side, normal)] along the points; scale per point or None"""
    P = V(P); T, S, N = _frames(P, up); pr = np.array(prof, float); sc = np.ones(len(P)) if scale is None else np.asarray(scale); G = P[:, None]+(S[:, None]*pr[None, :, :1]+N[:, None]*pr[None, :, 1:])*sc[:, None, None]
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]); uv = np.stack(np.broadcast_arrays(c[None], L[:, None]), -1); b.grid(G, mat, uv, loop_u=closed)
    if caps and closed:
        for k, fl in ((0, False), (-1, True)): m = G[k].mean(0); n = len(pr); i = np.arange(n); b.add(np.concatenate([G[k], m[None]]), np.stack([(i+1) % n, i, np.full(n, n), np.full(n, n)], -1), mat, None, fl)
def _dense(pts, step_=.004): c = curve(pts); q = c(np.linspace(0, 1, 200)); L = np.linalg.norm(np.diff(q, axis=0), axis=1).sum(); return c(np.linspace(0, 1, max(6, int(L/step_))))
def _circle(r, n=12, fx=1., fy=1.): a = np.linspace(0, 2*pi, n, endpoint=False); return np.stack([r*fx*np.cos(a), r*fy*np.sin(a)], -1)
def _onS(F, pts, step_=.003):
    """dense (points, normals) of a (u,v) curve on a sheet"""
    c = curve(pts); q = c(np.linspace(0, 1, 80)); L = np.linalg.norm(np.diff(F(q[:, 0], q[:, 1]), axis=0), axis=1).sum(); q = c(np.linspace(0, 1, max(8, int(L/step_)))); return F(q[:, 0], q[:, 1]), F.n(q[:, 0], q[:, 1])
def rib(name, F, pts, bone, r=.0025, mat='steel', flat=.8, taper=.10, lift=0.):
    """raised half-round wire forged along a (u,v) curve; pts may be a list of curves"""
    b = Buf(); many = pts if hasattr(pts[0][0], '__len__') else [pts]
    for c in many:
        P, N = _onS(F, c); q = np.linspace(0, 1, len(P)); s = np.maximum(step(0, taper, q)*step(0, taper, 1-q), .05) if taper else None; _sweep(b, P+N*(lift-r*.15), _circle(r, 12, 1, flat), mat, N, s)
    return b.make(name, bone, 50)
def seam(name, F, pts, bone, w=.0018, mat='steel', lift=0.):
    """panel line of any shape: a dark slot between two fine lips"""
    b = Buf(); many = pts if hasattr(pts[0][0], '__len__') else [pts]; w2 = w/2
    for c in many:
        P, N = _onS(F, c, .002); P = P+N*lift
        for s in (-1, 1): _sweep(b, P, [(s*x, y) for x, y in ((w2, -.0005), (w2, .0003), (w2+.0004, .00055), (w2+.0012, .00045), (w2+.0022, -.0005))][::s], mat, N)
        _sweep(b, P, [(-w2, -.0006), (-w2, .00012), (w2, .00012), (w2, -.0006)][::-1], 'dark', N)
    return b.make(name, bone, 40)
def rivets(name, F, pts, bone, r=.0042, mat='steel2', washer='bronze', lift=0.):
    """domed rivets on (u,v) points, each on a thin washer (washer=None to leave it out)"""
    b = Buf()
    for u, v in pts:
        M = F.frame(u, v, 0, lift)
        if washer: _ring(b, M, r*1.55, r*.8, r*.38, washer, 20, z0=-.0006)
        a = np.linspace(0, pi/2, 6); _lathe(b, [(r, -.0008), (r, r*.15)]+[(r*cos(x), r*.15+r*.62*sin(x)) for x in a[1:-1]]+[(0, r*.77)], M, mat, 18)
    return b.make(name, bone, 45)
def bolts(name, F, pts, bone, r=.0055, mat='mech', lift=0., turn=None):
    """hex socket machine bolts in a countersunk collar"""
    b = Buf()
    for k, (u, v) in enumerate(pts):
        M = F.frame(u, v, (k*37) % 60 if turn is None else turn, lift); _ring(b, M, r*1.5, r*1.02, r*.45, 'steel2', 24, z0=-.0008); _lathe(b, [(r, -.001), (r, r*.42), (r*.86, r*.62), (r*.52, r*.62)], M, mat, 24)
        _lathe(b, [(r*.52, r*.62), (r*.50, r*.12), (0, r*.12)], M, 'dark', 6)
    return b.make(name, bone, 30)
def light(name, F, uv, bone, size=(.030, .0035), turn=0, lift=0.):
    """tiny red strip sunk in a machined bezel"""
    b = Buf(); w, h = size; M = F.frame(uv[0], uv[1], turn, lift); T = Matrix.Translation
    for s in (-1, 1): _block(b, M@T((0, s*(h/2+.0016), .0006)), (w+.0064, .0032, .0030), 'steel2', .0007); _block(b, M@T((s*(w/2+.0016), 0, .0006)), (.0032, h+.001, .0030), 'steel2', .0007)
    _block(b, M@T((0, 0, .0004)), (w+.001, h+.001, .0012), 'glow', .0002); return b.make(name, bone, 30)
def vent(name, F, hole, bone, n=5, mat='steel2', depth=.012, th=.005, glow=False, across='v'):
    """angled slats inside an opening of the plate; hole = the same (u0,u1,v0,v1) that was given to plate(holes=)"""
    b = Buf(); u0, u1, v0, v1 = hole; q = np.linspace(-.02, 1.02, 12); A = u0+(u1-u0)*q; z = lambda u, v, d: F(u, v)+F.n(u, v)*d
    g = np.linspace(0, 1, 9); U, W = np.meshgrid(u0+(u1-u0)*g, v0+(v1-v0)*g); b.grid(z(U, W, -depth), 'glow' if glow else 'dark', flip=F.sgn > 0)
    e = np.concatenate([np.stack([U[0], W[0]], -1)[:-1], np.stack([U[:, -1], W[:, -1]], -1)[:-1], np.stack([U[-1], W[-1]], -1)[:0:-1], np.stack([U[:, 0], W[:, 0]], -1)[:0:-1]]); b.grid(np.stack([z(e[:, 0], e[:, 1], -th*.8), z(e[:, 0], e[:, 1], -depth)]), 'dark', loop_u=True, flip=F.sgn > 0)
    for k in range(n):
        c = (k+.5)/n
        if across == 'v': P = z(A, np.full(12, v0+(v1-v0)*c), -.0040); N = F.n(A, np.full(12, v0+(v1-v0)*c)); L = np.linalg.norm(F(.5*(u0+u1), v1)-F(.5*(u0+u1), v0))
        else: B = v0+(v1-v0)*q; P = z(np.full(12, u0+(u1-u0)*c), B, -.0040); N = F.n(np.full(12, u0+(u1-u0)*c), B); L = np.linalg.norm(F(u1, .5*(v0+v1))-F(u0, .5*(v0+v1)))
        p = L/n; R = _nrm(np.cross(np.gradient(P, axis=0), N)); up = _nrm(N+R*.75); w = p*.46; t = .0011; _sweep(b, P, [(-w, -t*.6), (-w, t*.6), (-w+t, t), (w-t, t), (w, t*.6), (w, -t*.6), (w-t, -t), (-w+t, -t)], mat, up)
    return b.make(name, bone, 35)
def tube(name, pts, r, bone, mat='rubber', n=14, scale=None, step_=.005):
    """smooth round tube through 3D points; r one number or one per point"""
    b = Buf(); P = _dense(pts, step_); R = np.full(len(P), r) if np.isscalar(r) else np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(r)), r); _sweep(b, P, _circle(1, n), mat, None, R); return b.make(name, bone, 50)
def bellows(name, pts, r, bone, mat='rubber', pitch=.007, depth=.18, n=18):
    """ribbed hose"""
    b = Buf(); P = _dense(pts, pitch/6); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); _sweep(b, P, _circle(1, n), mat, None, r*(1-depth*(.5+.5*np.cos(2*pi*L/pitch))**1.6)); return b.make(name, bone, 50)
def _collar(b, M, r, h, mat='mech'): _ring(b, M, r, r*.60, h, mat, 24, z0=-h/2); _ring(b, M, r*1.10, r*.8, h*.28, 'bronze', 24, z0=-h*.14)
def cable(name, pts, bone, n=5, r=.0036, spread=.007, clamps=(.12, .5, .88), mat='rubber', twist=.5, seed=0, ends=True):
    """loom of n cables, slightly twisted, held by machined clamps; clamps = places 0..1; one cable in four is bronze braid"""
    rng = np.random.default_rng(seed); b = Buf(); P = _dense(pts, .004); T, S, N = _frames(P); q = np.linspace(0, 1, len(P)); cl = np.array(list(clamps) or [9.]); slack = 1+.35*np.min([np.abs(q-c) for c in cl], 0)/.2*(1 if len(clamps) else 0)
    for i in range(n):
        a = 2*pi*i/max(n-1, 1)+twist*2*pi*q+rng.uniform(-.2, .2); rr = spread*(0 if (i == n-1 and n > 3) else rng.uniform(.92, 1.08)); k = r*rng.uniform(.82, 1.12); Q = P+(S*np.cos(a)[:, None]+N*np.sin(a)[:, None])*(rr*np.minimum(slack, 1.35))[:, None]; m = 'bronze' if i % 4 == 2 else mat
        _sweep(b, Q, _circle(1, 10), m, None, np.full(len(Q), k))
    R = spread+r*1.25
    for c in clamps: i = int(c*(len(P)-1)); _collar(b, frame(P[i], T[i]), R*1.22, R*.75)
    if ends:
        for i, s in ((0, 1), (-1, -1)): _cyl(b, frame(P[i], T[i]*s), R*1.18, R*.9, 'mech', 20, z0=-R*.35); _cyl(b, frame(P[i], T[i]*s), R*1.32, R*.35, 'steel2', 6, z0=-R*.1)
    return b.make(name, bone, 35)
def piston(name, a, b_, bones, r=.008, mat='mech', x=(1, 0, 0), stroke=.55):
    """hydraulic actuator from a to b_; bones = one bone, or (cylinder bone, rod bone): then two objects come back in a list"""
    a, e = V(a), V(b_); L = np.linalg.norm(e-a); M = frame(a, e-a, x); two = isinstance(bones, (tuple, list)); A = Buf(); B = Buf() if two else A; Rx = Matrix.Rotation(pi/2, 4, 'X'); T = Matrix.Translation; h = L*stroke
    for q, z, s in ((A, 0, 1), (B, L, -1)): N = M@T((0, 0, z))@Rx; _cyl(q, N, r*1.0, r*1.7, 'steel2', 20, z0=-r*.85); _cyl(q, N, r*.55, r*2.2, 'bronze', 6, z0=-r*1.1); _cyl(q, M@T((0, 0, z+(s*r*.2 if s > 0 else -r*1.4))), r*.62, r*1.2, 'steel2', 16)
    c = r*.16; _lathe(A, [(0, r*1.1), (r*.8, r*1.1), (r, r*1.3), (r, h*.30), (r*.93, h*.31), (r*.93, h*.36), (r, h*.37), (r, h-r*1.5), (r*1.16, h-r*1.42), (r*1.16, h-c), (r*1.05, h), (r*.55, h), (r*.55, h-c), (0, h-c)], M, mat, 24)
    _ring(A, M, r*1.13, r*.9, r*.5, 'bronze', 24, z0=r*1.7); _lathe(B, [(0, h*.55), (r*.50, h*.55), (r*.50, L-r*1.2), (0, L-r*1.2)], M, 'blade', 18); o = [A.make(name, bones[0] if two else bones, 35)]
    if two: o.append(B.make(name+'_rod', bones[1], 35)); return o
    return o[0]
def hinge(name, F, uv, bone, w=.030, r=.0042, turn=0, lift=0.):
    """piano hinge: knuckles and two leaves; w along the pin (X of the frame)"""
    b = Buf(); M = F.frame(uv[0], uv[1], turn, lift); T = Matrix.Translation; Ry = Matrix.Rotation(pi/2, 4, 'Y'); n = 5; g = w/n
    for s in (-1, 1): _block(b, M@T((0, s*r*2.3, .0008)), (w*.94, r*3.0, .0026), 'steel2', .0008); [_cyl(b, M@T((x*w*.30, s*r*2.7, .0018)), r*.42, .0018, 'bronze', 14) for x in (-1, 1)]
    for i in range(n): _cyl(b, M@T((-w/2+g*i+g*.04, 0, r*.55))@Ry, r, g*.92, 'mech' if i % 2 else 'steel2', 20, r*.14)
    _cyl(b, M@T((-w/2-r*.5, 0, r*.55))@Ry, r*.5, w+r, 'bronze', 14); return b.make(name, bone, 35)
def latch(name, F, uv, bone, size=.030, turn=0, lift=0.):
    """over-centre toggle latch"""
    b = Buf(); s = size/.03; M = F.frame(uv[0], uv[1], turn, lift)@Matrix.Scale(s, 4); T = Matrix.Translation; Ry = Matrix.Rotation(pi/2, 4, 'Y')
    _block(b, M@T((0, 0, .001)), (.016, .034, .0026), 'steel2', .0009); _block(b, M@T((0, .0035, .0048)), (.0105, .021, .0042), 'mech', .0014, (.86, .9)); _block(b, M@T((0, -.0085, .0040)), (.0125, .006, .0056), 'steel2', .0012)
    _cyl(b, M@T((-.0078, .0122, .0044))@Ry, .0022, .0156, 'bronze', 14)
    for x in (-1, 1): _cyl(b, M@T((x*.0062, -.0125, .0046))@Matrix.Rotation(-pi/2, 4, 'X'), .0009, .024, 'blade', 10); _cyl(b, M@T((x*.0048, .0145, .0020)), .0016, .0014, 'bronze', 12)
    return b.make(name, bone, 35)
def strap(name, F, pts, bone, w=.024, th=.0032, buckle=.5, holes=5, mat='leather', lift=.0005, tip=False, stitch=True, metal='bronze'):
    """leather strap along a (u,v) curve of a sheet, with raised borders, stitching, punched holes and a buckle at place 0..1 (None = none)"""
    b = Buf(); P, N = _onS(F, pts, .003); P = P+N*lift; h = w/2; c = .0011; pr = [(-h, 0), (-h, th-c), (-h+c*.4, th-c*.3), (-h+c, th), (-h+.0030, th), (-h+.0036, th-.0007), (h-.0036, th-.0007), (h-.0030, th), (h-c, th), (h-c*.4, th-c*.3), (h, th-c), (h, 0)][::-1]
    q = np.linspace(0, 1, len(P)); _sweep(b, P, pr, mat, N); T, S, Nn = _frames(P, N); Lc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); L = Lc[-1]
    at = lambda s: (lambda d: frame(*[Vector([np.interp(d, Lc, A[:, k]) for k in range(3)]) for A in (P, Nn, S)]))(min(max(s, 0), L))      # X across, Z out, Y along
    Tm = Matrix.Translation
    if stitch:
        for k in range(int(L/.0065)):
            M = at((k+.5)*.0065)
            if buckle is not None and abs((k+.5)*.0065-buckle*L) < w*.8: continue
            for s in (-1, 1): _block(b, M@Tm((s*(h-.0052), 0, th-.0006)), (.0009, .0040, .0009), 'cloth', .0003, segs=1)
    if buckle is not None:
        M = at(buckle*L); W, H = w*1.42, w*1.25; z = th+.0022; k = .0021
        rr = .0045; pts4 = []
        for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)): pts4 += [(cx*(W/2-rr)+rr*cos(radians(a0+t)), cy*(H/2-rr)+rr*sin(radians(a0+t)), z) for t in np.linspace(0, 90, 7)]
        R = np.array(pts4); G = []; m = len(R); tt = _nrm(np.roll(R, -1, 0)-np.roll(R, 1, 0)); nn = np.array((0, 0, 1.)); ss = np.cross(tt, nn); a = np.linspace(0, 2*pi, 10, endpoint=False); G = R[None]+k*(np.cos(a)[:, None, None]*ss[None]*1.25+np.sin(a)[:, None, None]*nn); b.grid(_xf(M, G.reshape(-1, 3)).reshape(G.shape), metal, loop_u=True, flip=True); b.grid(_xf(M, G[[-1, 0]].reshape(-1, 3)).reshape(2, m, 3), metal, loop_u=True, flip=True)
        _cyl(b, M@Tm((-W/2, -H*.08, z-.0004))@Matrix.Rotation(pi/2, 4, 'Y'), .0019, W, metal, 12); _cyl(b, M@Tm((0, -H*.10, z+.0012))@Matrix.Rotation(-pi/2-.05, 4, 'X'), .0015, H*.62, 'blade', 10)
        lo = at(buckle*L+w*1.35); _block(b, lo@Tm((0, 0, th+.0012)), (w*1.12, w*.30, .0030), mat, .0010); [_block(b, lo@Tm((s*(h+.0010), 0, th*.5)), (.0026, w*.30, th+.003), mat, .0009) for s in (-1, 1)]
        for i in range(holes): M2 = at(buckle*L+w*(1.9+.55*i)); _ring(b, M2@Tm((0, 0, th-.0008)), .0026, .0014, .0010, metal, 14); _cyl(b, M2@Tm((0, 0, th-.0008)), .0015, .00025, 'dark', 12)
    return b.make(name, bone, 40)
def lathe(name, prof, M, bone, mat='mech', n=32):
    """turned part: prof [(radius, z)] bottom to top in frame M"""
    b = Buf(); _lathe(b, prof, M, mat, n); return b.make(name, bone, 35)
def block(name, size, M, bone, mat='steel2', bev=None, taper=(1, 1)):
    """rounded box in frame M"""
    b = Buf(); _block(b, M, size, mat, bev, taper); return b.make(name, bone, 35)
def joint(name, M, r, w, bone, mat='mech'):
    """exposed rotary actuator, axis = Z of M, centred: drum, bronze ring, bolt circle, hub"""
    b = Buf(); T = Matrix.Translation; _lathe(b, [(0, -w/2), (r*.9, -w/2), (r, -w/2+r*.1), (r, -w*.14), (r*.93, -w*.12), (r*.93, w*.12), (r, w*.14), (r, w/2-r*.1), (r*.9, w/2), (r*.80, w/2), (r*.78, w/2-r*.12), (r*.42, w/2-r*.12), (r*.40, w/2+r*.04), (r*.34, w/2+r*.09), (0, w/2+r*.09)], M, mat, 40)
    _ring(b, M, r*1.02, r*.86, r*.12, 'bronze', 40, z0=w/2-r*.10); [_cyl(b, M@T((r*.60*cos(a), r*.60*sin(a), w/2-r*.14)), r*.085, r*.12, 'steel2', 6) for a in np.linspace(0, 2*pi, 8, endpoint=False)]; return b.make(name, bone, 35)

# ------------------------------------------------------------------ automatic soft skin (undersuit, cloth near the body)
def weights(o, sharp=.016):
    """soft vertex groups from the distance to the bones; sets o['bones']"""
    n = len(o.data.vertices); c = np.empty(n*3); o.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3); B = [('Hips', .10), ('Spine', .09), ('Chest', .13), ('Neck', .05), ('Head', .08)]+[(k, r) for k, r in (('Shoulder_L', .06), ('UpperArm_L', .05), ('Forearm_L', .04), ('Hand_L', .035), ('Thigh_L', .075), ('Shin_L', .05), ('Foot_L', .035), ('Toe_L', .03))]
    B += [(k[:-2]+'_R', r) for k, r in B if k.endswith('_L')]; D = []
    for k, r in B:
        a, b = [V(p)*(1, 1, 1) for p in BONES[k.replace('_R', '_L')]]; s = -1 if k.endswith('_R') else 1; a[0] *= s; b[0] *= s
        if k in ('Hips', 'Spine', 'Chest'): d = np.abs(c[:, 2]-np.clip(c[:, 2], a[2]-(.08 if k == 'Hips' else 0), b[2]))+np.maximum(0, np.abs(c[:, 0])-(.16 if k != 'Hips' else .09))-.0
        else: h = np.clip(((c-a)@(b-a))/((b-a)@(b-a)), 0, 1); d = np.maximum(np.linalg.norm(c-a-h[:, None]*(b-a), axis=1)-r, 0)+(9 if False else 0)+np.where(c[:, 0]*s < -.004, .2 if k.endswith(('_L', '_R')) else 0, 0)
        D.append(d)
    D = np.stack(D, 1); W = np.exp(-(D-D.min(1, keepdims=True))/sharp); idx = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, idx, 1); w /= w.sum(1, keepdims=True); w[w < .02] = 0; w /= w.sum(1, keepdims=True); gr = [o.vertex_groups.new(name=k) for k, _ in B]; q = np.round(w*32).astype(int)
    for g in range(len(B)):
        for lv in range(1, 33):
            v = np.nonzero(((idx == g) & (q == lv)).any(1))[0]
            if len(v): gr[g].add(v.tolist(), lv/32, 'REPLACE')
    o['bones'] = 'weights'; return o

# ------------------------------------------------------------------ materials
def _lin(h): return tuple((lambda c: c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4)(int(h[i:i+2], 16)/255) for i in (0, 2, 4))
class NT:
    """short names for shader nodes"""
    def __init__(s, nt): s.nt = nt; s.k = 0
    def n(s, t, **kw):
        o = s.nt.nodes.new(t); o.location = (180*(s.k % 14), -220*(s.k//14)); s.k += 1
        for a, b in kw.items(): setattr(o, a, b)
        return o
    def set(s, i, v):
        if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, i)
        else: i.default_value = (*v, 1.)[:len(i.default_value)] if hasattr(v, '__len__') else v if not hasattr(i.default_value, '__len__') else (v,)*len(i.default_value)
    def m(s, op, a, b=0., c=0., clamp=False): o = s.n('ShaderNodeMath', operation=op, use_clamp=clamp); [s.set(o.inputs[i], v) for i, v in enumerate((a, b, c))]; return o.outputs[0]
    def add(s, a, b): return s.m('ADD', a, b)
    def mul(s, a, b): return s.m('MULTIPLY', a, b)
    def sub(s, a, b): return s.m('SUBTRACT', a, b)
    def vm(s, op, a, b=(0, 0, 0), scale=None):
        o = s.n('ShaderNodeVectorMath', operation=op); s.set(o.inputs[0], a)
        if scale is not None: s.set(o.inputs['Scale'], scale)
        else: s.set(o.inputs[1], b)
        return o.outputs[1] if op in ('DOT_PRODUCT', 'LENGTH') else o.outputs[0]
    def mix(s, f, a, b): o = s.n('ShaderNodeMix', data_type='RGBA'); s.set(o.inputs[0], f); s.set(o.inputs[6], a); s.set(o.inputs[7], b); return o.outputs[2]
    def f(s, f, a, b): o = s.n('ShaderNodeMix', data_type='FLOAT'); s.set(o.inputs[0], f); s.set(o.inputs[2], a); s.set(o.inputs[3], b); return o.outputs[0]
    def ramp(s, v, lo, hi, a=0., b=1.): o = s.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); [s.set(o.inputs[i], x) for i, x in enumerate((v, lo, hi, a, b))]; return o.outputs[0]
    def noise(s, co, scale, detail=4, rough=.55, dist=0.): o = s.n('ShaderNodeTexNoise'); s.set(o.inputs['Vector'], co); o.inputs['Scale'].default_value = scale; o.inputs['Detail'].default_value = detail; o.inputs['Roughness'].default_value = rough; o.inputs['Distortion'].default_value = dist; return o.outputs[0]
    def ao(s, dist, inside=False, samples=8): o = s.n('ShaderNodeAmbientOcclusion', samples=samples, inside=inside); o.inputs['Distance'].default_value = dist; return o.outputs['AO']
    def rot(s, co, e): o = s.n('ShaderNodeVectorRotate', rotation_type='EULER_XYZ'); s.set(o.inputs['Vector'], co); o.inputs['Rotation'].default_value = e; return o.outputs[0]
def _scratches(N, co):
    """several families of hairline scratches: noise that is thin along one axis only, so it always cuts the surface as a line"""
    r = 0.
    for k, (e, d, lo) in enumerate((((.3, .2, .5), 900, .705), ((1.1, -.5, 1.9), 1200, .715), ((-.6, .9, 2.8), 760, .710))):
        q = N.vm('MULTIPLY', N.rot(co, e), (d, 9., 9.)); s = N.ramp(N.noise(q, 1., 1, .4), lo, lo+.05); s = N.mul(s, N.ramp(N.noise(N.vm('ADD', co, (k*3.1, 0, 0)), 34., 2), .50, .64)); r = s if k == 0 else N.m('MAXIMUM', r, s)
    return r
def _metal(N, co, c, bright, r0, wear=1., soot=1., tint=('2a1d14', .22), hammer=1., brush=0.):
    big = N.noise(co, 7., 6, .66); mid = N.noise(co, 30, 8, .70); fine = N.noise(co, 170, 4, .6); grain = N.noise(co, 900, 2, .5); sc = _scratches(N, co)
    conv = N.sub(1., N.ao(.0045, True)); cav = N.sub(1., N.ao(.030)); tight = N.sub(1., N.ao(.007))
    pat = N.noise(co, 95, 8, .74); k = N.add(.30, N.add(N.mul(N.ramp(big, .35, .65), .26), N.add(N.mul(N.ramp(mid, .45, .55), .24), N.mul(N.ramp(pat, .42, .60), .30)))); base = N.vm('SCALE', _lin(c), scale=k)
    base = N.mix(N.mul(N.ramp(N.noise(co, 9., 7, .7), .50, .68), tint[1]), base, _lin(tint[0]))                                 # brown forge and oil stains
    rub = N.mul(N.ramp(N.add(N.mul(big, .5), N.mul(mid, .5)), .52, .68), .34*wear); base = N.mix(rub, base, N.vm('SCALE', _lin(bright), scale=.55))        # rubbed patches
    edge = N.ramp(N.add(conv, N.mul(N.sub(mid, .5), .34)), .20, .46); edge = N.mul(edge, N.ramp(fine, .30, .62, .45, 1.)); base = N.mix(N.mul(edge, .88*wear), base, _lin(bright)); base = N.mix(N.mul(sc, .30*wear), base, _lin(bright))
    so = N.mul(N.m('MAXIMUM', N.ramp(N.add(cav, N.mul(N.sub(mid, .5), .5)), .22, .85), N.ramp(tight, .25, .8)), soot); base = N.mix(N.mul(so, .86), base, (.006, .0055, .005))
    ro = N.add(r0, N.add(N.mul(N.sub(big, .5), .34), N.mul(N.sub(mid, .5), .46))); ro = N.add(ro, N.mul(N.sub(pat, .5), .40)); ro = N.f(edge, ro, r0*.82); ro = N.f(so, ro, .72); ro = N.m('MINIMUM', N.m('MAXIMUM', N.add(ro, N.mul(N.sub(fine, .5), .16)), .14), .9)
    h = N.add(N.mul(N.sub(mid, .5), .62*hammer), N.add(N.mul(N.sub(fine, .5), .12), N.add(N.mul(sc, -.05), N.mul(N.sub(grain, .5), .03)))); h = N.add(h, N.mul(N.ramp(N.noise(co, 75, 2), .66, .74), -.08*hammer))         # hammer marks and pits
    return dict(color=base, metal=N.f(N.mul(so, .8), 1., .15), rough=ro, height=h, dist=.0011)
def _uv(N, sx, sy): u = N.n('ShaderNodeUVMap'); u.uv_map = 'UVMap'; s = N.n('ShaderNodeSeparateXYZ'); N.set(s.inputs[0], u.outputs[0]); return N.mul(s.outputs[0], 1/sx), N.mul(s.outputs[1], 1/sy)
def _twill(N, p):
    """2x2 twill: (height 0..1, which thread) with thread pitch p metres"""
    x, y = _uv(N, p, p); fx, fy = N.m('FLOOR', x), N.m('FLOOR', y); w = N.m('LESS_THAN', N.m('FLOORED_MODULO', N.add(fx, fy), 4.), 1.5); a = N.sub(N.mul(N.m('FRACT', x), 2.), 1.); b = N.sub(N.mul(N.m('FRACT', y), 2.), 1.)
    hump = lambda q: N.m('SQRT', N.m('MAXIMUM', N.sub(1., N.mul(N.mul(q, q), .92)), 0.)); return N.f(w, hump(a), hump(b)), w, a, b
def _carbon(N, co):
    h, w, a, b = _twill(N, .0015); cav = N.sub(1., N.ao(.02)); mid = N.noise(co, 30, 5, .6); e = N.ramp(N.sub(1., N.ao(.004, True)), .2, .5); c = N.mix(w, (.009, .0095, .011), (.021, .022, .025)); c = N.vm('SCALE', c, scale=N.mul(N.ramp(h, .2, 1., .35, 1.15), N.ramp(mid, .3, .7, .7, 1.15))); c = N.mix(N.mul(e, .35), c, (.12, .12, .125)); c = N.mix(N.ramp(cav, .25, .85), c, (.004, .004, .004))
    return dict(color=c, metal=.0, rough=N.add(N.f(w, .30, .40), N.mul(N.sub(mid, .5), .3)), height=N.add(N.mul(h, .30), N.mul(_scratches(N, co), -.25)), dist=.0010, spec=.62)
def _suit(N, co):
    h, w, a, b = _twill(N, .0014); cav = N.sub(1., N.ao(.016)); mid = N.noise(co, 22, 5, .6); e = N.ramp(N.sub(1., N.ao(.006, True)), .12, .5); c = N.vm('SCALE', (.0125, .013, .015), scale=N.mul(N.ramp(h, .1, 1., .30, .80), N.ramp(mid, .3, .7, .6, 1.2))); c = N.mix(N.mul(e, .5), c, (.040, .041, .044)); c = N.mix(N.ramp(cav, .2, .8), c, (.003, .003, .003))
    return dict(color=c, metal=0., rough=N.add(.58, N.mul(N.sub(mid, .5), .3)), height=N.mul(h, .4), dist=.0005, spec=.35)
def _leather(N, co):
    v = N.n('ShaderNodeTexVoronoi', feature='SMOOTH_F1'); N.set(v.inputs['Vector'], N.vm('ADD', co, N.vm('SCALE', (1, 1, 1), scale=N.mul(N.noise(co, 60, 2), .01)))); v.inputs['Scale'].default_value = 560; cell = v.outputs['Distance']; big = N.noise(co, 9, 5, .65); mid = N.noise(co, 45, 5, .7); e = N.ramp(N.add(N.sub(1., N.ao(.004, True)), N.mul(N.sub(mid, .5), .4)), .18, .48); cav = N.sub(1., N.ao(.012))
    c = N.mix(N.ramp(big, .3, .7), _lin('120c09'), _lin('261910')); c = N.mix(N.mul(N.ramp(mid, .55, .75), .4), c, _lin('3b2a1f')); c = N.mix(N.mul(e, .55), c, _lin('5e4735')); c = N.mix(N.ramp(cav, .2, .8), c, (.004, .003, .002)); cr = N.ramp(N.noise(N.vm('MULTIPLY', co, (1, 1, 1)), 70, 6, .8, 1.5), .47, .50); cr2 = N.sub(1., N.mul(cr, N.sub(1., cr)))
    return dict(color=c, metal=0., rough=N.add(.46, N.add(N.mul(N.sub(big, .5), .5), N.mul(cell, .1))), height=N.add(N.mul(cell, -.35), N.add(N.mul(mid, .5), N.mul(cr2, .25))), dist=.0009, spec=.45)
def _cloth(a, b, dust):
    def fn(N, co):
        x, y = _uv(N, .0011, .0011); wx = N.m('SINE', N.mul(x, pi*2)); wy = N.m('SINE', N.mul(y, pi*2)); w = N.add(.5, N.mul(N.mul(wx, wy), .5)); slub = N.noise(N.vm('MULTIPLY', co, (240, 240, 14)), 1., 3, .6); big = N.noise(co, 6, 6, .66); fuzz = N.noise(co, 420, 3, .7); cav = N.sub(1., N.ao(.05)); e = N.ramp(N.add(N.sub(1., N.ao(.008, True)), N.mul(N.sub(big, .5), .4)), .2, .6)
        c = N.mix(N.ramp(big, .30, .70), _lin(a), _lin(b)); c = N.vm('SCALE', c, scale=N.mul(N.ramp(w, 0., 1., .68, 1.12), N.ramp(slub, .3, .7, .78, 1.2))); c = N.mix(N.mul(N.ramp(N.noise(co, 13, 5, .7), .52, .78), .35), c, _lin(dust)); c = N.mix(N.mul(e, .35), c, _lin(dust)); c = N.mix(N.ramp(cav, .25, .95, 0., .75), c, (.003, .0025, .0025))
        return dict(color=c, metal=0., rough=.90, height=N.add(N.mul(w, .30), N.add(N.mul(slub, .35), N.mul(fuzz, .35))), dist=.0010, spec=.25)
    return fn
def _rubber(N, co): mid = N.noise(co, 40, 5, .65); cav = N.sub(1., N.ao(.012)); c = N.mix(N.ramp(cav, .2, .85), N.vm('SCALE', (.022, .022, .024), scale=N.ramp(mid, .3, .7, .6, 1.4)), (.003, .003, .003)); return dict(color=c, metal=0., rough=N.add(.42, N.mul(N.sub(mid, .5), .4)), height=N.mul(mid, .3), dist=.0006, spec=.5)
def _glow(N, co): n = N.noise(co, 60, 3, .6); return dict(color=(.10, .004, .002), metal=0., rough=.35, emis=N.mix(N.ramp(n, .3, .7), (1., .008, .003), (1., .040, .010)), power=GLOW, height=0., dist=.0001)
GLOW = 2.6
RECIPE = dict(
 steel=lambda N, co: _metal(N, co, '6b6e74', 'cdd1d6', .46), steel2=lambda N, co: _metal(N, co, '565a62', 'a3a9b2', .50, .8, 1., ('1a1512', .3)), bronze=lambda N, co: _metal(N, co, '6a5746', 'bfa88c', .44, .8, 1., ('1e1510', .5), .5),
 mech=lambda N, co: _metal(N, co, '6d7278', 'c6ccd2', .34, .8, 1.1, ('2b1c10', .30), .15), blade=lambda N, co: _metal(N, co, 'a0a6ae', 'eef2f6', .20, .8, .8, ('4a4038', .15), .15), carbon=_carbon, suit=_suit, leather=_leather,
 cloth=_cloth('0f1013', '1d1e23', '3a3733'), lining=_cloth('2c0509', '560c14', '4a2622'), rubber=_rubber, glow=_glow, dark=lambda N, co: dict(color=(.004, .004, .0045), metal=0., rough=.85, height=0., dist=.0001, spec=.1))
_mats = {}
def mat(name):
    """material by name; only Principled BSDF, colour/metallic/roughness/normal/emission can be baked. Uses object coordinates (keep transforms at identity) and UVMap in metres for weaves"""
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m['hd'] = name; m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = NT(nt); co = N.n('ShaderNodeTexCoord').outputs['Object']; c = RECIPE[name](N, co)
    bv = N.n('ShaderNodeBevel', samples=4); bv.inputs[0].default_value = .0007; bp = N.n('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.; bp.inputs['Distance'].default_value = c['dist']; N.set(bp.inputs['Height'], c['height']); N.set(bp.inputs['Normal'], bv.outputs[0])
    p = N.n('ShaderNodeBsdfPrincipled'); [N.set(p.inputs[a], b) for a, b in (('Base Color', c['color']), ('Metallic', c['metal']), ('Roughness', c['rough']), ('Normal', bp.outputs[0]), ('Specular IOR Level', c.get('spec', .5)))]
    if 'emis' in c: N.set(p.inputs['Emission Color'], c['emis']); N.set(p.inputs['Emission Strength'], c['power'])
    o = N.n('ShaderNodeOutputMaterial'); nt.links.new(p.outputs[0], o.inputs[0]); _mats[name] = m; return m

# ------------------------------------------------------------------ studio. A view = (target, distance, azimuth [0 front, 90 = its left side], elevation, lens mm)
VIEWS = dict(front=((0, 0, 1.06), 5.8, 0, 3, 85), three=((0, 0, 1.06), 5.8, -32, 6, 85), side=((0, 0, 1.06), 5.8, 90, 3, 85), back=((0, 0, 1.06), 5.8, 180, 5, 85), backq=((0, 0, 1.06), 5.8, 150, 8, 85), close=((0, 0, 1.52), 2.6, -28, 8, 85))
def studio(samples=48, exposure=0., smoke=True):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.max_bounces = 6; c.glossy_bounces = 4; c.diffuse_bounces = 2; c.sample_clamp_indirect = 4.; c.caustics_reflective = False
    pr = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA'):
        try: pr.compute_device_type = t; pr.get_devices(); [setattr(d, 'use', d.type == t) for d in pr.devices]; c.device = 'GPU'; c.denoiser = 'OPTIX' if t == 'OPTIX' else 'OPENIMAGEDENOISE'; break
        except Exception: c.device = 'CPU'
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = exposure; s.render.film_transparent = False
    if 'HD_world' in bpy.data.worlds: return
    w = bpy.data.worlds.new('HD_world'); s.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N = NT(nt); g = N.n('ShaderNodeTexCoord').outputs['Generated']; q = N.n('ShaderNodeSeparateXYZ'); N.set(q.inputs[0], g); win = N.n('ShaderNodeTexCoord').outputs['Window']; z = q.outputs[2]
    # what the metal sees: dark room, soft ceiling, a few tall strips
    a = N.m('ARCTAN2', q.outputs[0], N.mul(q.outputs[1], -1.)); strip = lambda c, wd, p: N.mul(N.mul(N.ramp(N.m('ABSOLUTE', N.sub(a, radians(c))), radians(wd), radians(wd*.55)), N.ramp(N.m('ABSOLUTE', N.sub(z, .25)), .62, .50)), p)
    env = N.add(N.add(N.add(strip(-62, 20, 2.2), strip(38, 12, 1.3)), N.add(strip(128, 14, 2.6), strip(-140, 12, 2.4))), N.add(N.mul(N.ramp(z, .55, .95), .25), N.ramp(z, -.6, .6, .05, .30)))
    smk = N.vm('MULTIPLY', win, (1., 1.3, 1.)); n1 = N.noise(smk, 2.6, 7, .55, .5); sw = N.n('ShaderNodeSeparateXYZ'); N.set(sw.inputs[0], win); d = N.vm('LENGTH', N.vm('MULTIPLY', N.vm('SUBTRACT', win, (.5, .55, 0)), (1.2, 1., 0))); bg = N.mul(N.ramp(n1, .30, .75, .35, 1.6), N.ramp(d, .75, .05, .008, .050))
    lp = N.n('ShaderNodeLightPath').outputs['Is Camera Ray']; b1, b2 = N.n('ShaderNodeBackground'), N.n('ShaderNodeBackground'); N.set(b1.inputs[0], N.mix(1., (0, 0, 0), (.86, .93, 1.))); N.set(b1.inputs[1], N.mul(env, .55)); N.set(b2.inputs[0], (.80, .90, 1.)); N.set(b2.inputs[1], bg)
    mx = N.n('ShaderNodeMixShader'); N.set(mx.inputs[0], lp); nt.links.new(b1.outputs[0], mx.inputs[1]); nt.links.new(b2.outputs[0], mx.inputs[2]); o = N.n('ShaderNodeOutputWorld'); nt.links.new(mx.outputs[0], o.inputs[0])
    rig = bpy.data.objects.new('HD_rig', None); s.collection.objects.link(rig)
    def area(n, loc, size, e, col, at=(0, 0, 1.2)):
        l = bpy.data.lights.new(n, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = e; l.color = col; ob = bpy.data.objects.new(n, l); s.collection.objects.link(ob); ob.parent = rig; ob.location = loc; ob.rotation_euler = (Vector(at)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); ob.visible_camera = False
    area('HD_key', (-2.2, -3.2, 3.5), (1.6, 1.6), 150, (1., .955, .90)); area('HD_fill', (3.2, -3.2, 1.6), (2.4, 2.6), 28, (.70, .82, 1.)); area('HD_rimL', (2.7, 2.5, 2.9), (.7, 2.4), 330, (.74, .86, 1.)); area('HD_rimR', (-2.7, 2.4, 2.5), (.6, 2.4), 270, (.80, .89, 1.)); area('HD_kick', (1.7, 2.3, .45), (.8, .8), 7, (1., .10, .05), (0, 0, .9))
    fl = bpy.data.meshes.new('HD_floor'); k = 14; fl.from_pydata([(-k, -k, -.002), (k, -k, -.002), (k, k, -.002), (-k, k, -.002)], [], [(0, 1, 2, 3)]); f = bpy.data.objects.new('HD_floor', fl); s.collection.objects.link(f); m = bpy.data.materials.new('HD_floor'); m.use_nodes = True; M = NT(m.node_tree); p = m.node_tree.nodes['Principled BSDF']; co = M.n('ShaderNodeTexCoord').outputs['Object']
    n = M.noise(co, 2.2, 6, .6, .6); rr = M.vm('LENGTH', co); fade = M.ramp(rr, .8, 3.2); M.set(p.inputs['Base Color'], (.005, .0055, .006)); M.set(p.inputs['Roughness'], M.ramp(n, .3, .7, .45, .7)); tr = M.n('ShaderNodeBsdfTransparent'); mm = M.n('ShaderNodeMixShader'); M.set(mm.inputs[0], fade); m.node_tree.links.new(p.outputs[0], mm.inputs[1]); m.node_tree.links.new(tr.outputs[0], mm.inputs[2]); m.node_tree.links.new(mm.outputs[0], m.node_tree.nodes['Material Output'].inputs[0]); fl.materials.append(m)
def render(path, objs=None, views=('three',), w=600, h=None, samples=48, exposure=0.):
    """renders the views side by side into one PNG. objs: only these are visible (None = all). The lights turn with the camera, so every view is lit well"""
    studio(samples, exposure); s = bpy.context.scene; h = h or int(w*1.5)
    if objs is not None:
        keep = {o.name for o in objs}
        for o in s.objects:
            if o.type == 'MESH' and o.name != 'HD_floor': o.hide_render = o.name not in keep
    cd = bpy.data.cameras.get('HD_cam') or bpy.data.cameras.new('HD_cam'); cam = bpy.data.objects.get('HD_cam')
    if not cam: cam = bpy.data.objects.new('HD_cam', cd); s.collection.objects.link(cam)
    s.camera = cam; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100; s.render.image_settings.file_format = 'PNG'; T = []
    path = path if os.path.isabs(path) else f'{OUT}/{path}'
    for i, v in enumerate(views):
        tg, d, az, el, lens = VIEWS[v] if isinstance(v, str) else (*v, 85)[:5]; a, e = radians(az), radians(el); p = Vector(tg)+Vector((sin(a)*cos(e), -cos(a)*cos(e), sin(e)))*d; cam.location = p; cam.rotation_euler = (Vector(tg)-p).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = .02
        bpy.data.objects['HD_rig'].rotation_euler = (0, 0, a); f = f'{path[:-4]}~{i}.png'; s.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f, check_existing=False); px = np.empty(w*h*4, np.float32); im.pixels.foreach_get(px); T.append(px.reshape(h, w, 4)); bpy.data.images.remove(im); os.remove(f)
    G = np.concatenate(T, 1); im = bpy.data.images.new('grid', G.shape[1], G.shape[0]); im.pixels.foreach_set(G.astype(np.float32).ravel()); im.filepath_raw = path; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im); print('PNG', path); return path
def sheet(path, objs=None, close=((0, 0, 1.52), 2.6), w=440, samples=48):
    """front, three quarter, side, back, close-up. close = (target, distance) or a full view tuple"""
    c = (*close, -28, 8, 85) if len(close) == 2 else close; return render(path, objs, ['front', 'three', 'side', 'back', c], w, int(w*2.0), samples)
def stats(objs): n = sum(len(o.data.polygons) for o in objs); print('objects', len(objs), 'faces', n); return n
def clearance(objs, limit=.007):
    """depth check: prints the nearest point of every object to the bare body (whole body, so neighbours count too); limit = warning distance"""
    for o in objs:
        c = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3); d = sdf(c); i = d.argmin(); print(f'{o.name}: nearest {d[i]:.4f} m at ({c[i][0]:.3f}, {c[i][1]:.3f}, {c[i][2]:.3f})'+('  <-- TOO CLOSE' if d[i] < limit else ''))
def save_objs(path, objs): bpy.data.libraries.write(path, set(objs), fake_user=False, compress=False)
def load_objs(path, col):
    """objects of a cached .blend; their materials are made fresh from the recipes"""
    part(col)
    with bpy.data.libraries.load(path) as (a, b): b.objects = list(a.objects)
    old = set()
    for o in b.objects:
        _link(o)
        for i, m in enumerate(o.data.materials): old.add(m); o.data.materials[i] = mat(m.get('hd', m.name.split('.')[0]))
    [bpy.data.materials.remove(m) for m in old if m and m not in _mats.values()]; return list(b.objects)
def preview(build, name, under=True, views=None, close=((0, 0, 1.52), 2.6), w=440, samples=48):
    """standard entry of a part module: draws the part over the undersuit. views=None gives sheet()"""
    reset(); objs = []
    if under:
        sys.path.insert(0, HERE+'/parts') if HERE+'/parts' not in sys.path else None; import undersuit; objs += undersuit.cached()
    part(name); mine = build(); stats(mine); bpy.context.view_layer.update(); p = f'{name}.png'
    return render(p, objs+mine, views, w, samples=samples) if views else sheet(p, objs+mine, close, w, samples)
