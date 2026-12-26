"""Hard-surface kit of the Oni's machine limbs (arms.py, ashi.py): faceted solids with real cuts and chamfers, beams, turned discs, recessed lights.
Everything is made in the frame M of a limb: x outside, y back, z up along the bone. Recipes: *_t = the same metal with a shorter look for worn edges, for pieces thinner than 6 mm; rustd = copper brown rust; soot = black rubber; gunm = matt pitted gun for the big smooth shells; *_edge, gun_cap = rubbed chamfers; ember = the dim light in the discs."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from okit import *
import bpy, bmesh, bushi                                       # bushi registers gunp and gunq, the plate metals of the chest
class _Thin:
    def __init__(s, N, d): s.N, s.d = N, d
    def __getattr__(s, k): return getattr(s.N, k)
    def ao(s, dist, inside=False, samples=8): return s.N.ao(min(dist, s.d) if inside else dist, inside, samples)
for _k in ('gun', 'gun2', 'mechd', 'bronzed'): hd.RECIPE[_k+'_t'] = lambda N, co, k=_k: hd.RECIPE[k](_Thin(N, .0012), co)
hd.RECIPE['rustd'] = lambda N, co: hd._metal(_Thin(N, .0014), co, '3e281e', '9a7658', .52, .8, 1.1, ('1d0f0a', .6), .8)
hd.RECIPE['gunm'] = lambda N, co: (lambda d: dict(d, rough=N.m('MAXIMUM', N.add(d['rough'], .10), .42)))(hd._metal(_Thin(N, .0014), co, '26282b', '85898f', .58, 1., 1.1, ('3a2217', .45), .9))
hd.RECIPE['ember'] = lambda N, co: dict(color=(.05, .002, .004), metal=0., rough=.4, emis=(1., .030, .030), power=.55, height=0., dist=.0001)
def _worn(base, r0, amt):
    """chamfers: the base metal rubbed bare in patches, brown where the bare metal has rusted"""
    def fn(N, co):
        d = dict(hd.RECIPE[base](_Thin(N, .0012), co)); lin = hd._lin; a = N.noise(co, 26., 7, .72); b = N.noise(co, 140., 5, .7); w = N.mul(N.ramp(N.add(N.mul(a, .62), N.mul(b, .38)), .40, .58), amt); br = N.ramp(N.noise(co, 17., 5, .7), .52, .66); cav = N.ramp(N.sub(1., N.ao(.012)), .35, .8)
        c = N.mix(br, lin('7e7f82'), lin('6b4c38')); d['color'] = N.mix(N.mul(w, N.sub(1., N.mul(cav, .8))), d['color'], c); d['rough'] = N.f(w, d['rough'], r0); return d
    return fn
hd.RECIPE.update(gun_edge=_worn('gun', .36, .85), gun2_edge=_worn('gun2', .44, .50), mechd_edge=_worn('mechd', .38, .5), gun_cap=_worn('gun', .42, .38), gunm_edge=_worn('gunm', .42, .75), rustd_edge=_worn('rustd', .45, .4))
def _soot(N, co): mid = N.noise(co, 40, 5, .65); cav = N.sub(1., N.ao(.012)); c = N.mix(N.ramp(cav, .2, .85), N.vm('SCALE', (.0095, .0095, .0105), scale=N.ramp(mid, .3, .7, .6, 1.4)), (.002, .002, .002)); return dict(color=c, metal=0., rough=N.add(.68, N.mul(N.sub(mid, .5), .3)), height=N.mul(mid, .3), dist=.0006, spec=.22)
hd.RECIPE['soot'] = _soot
for _k in ('gun', 'gun2'): hd.RECIPE[_k+'_t_edge'] = hd.RECIPE[_k+'_edge']
for _k, _d in (('gunp', .0013), ('gunq', .0013)): hd.RECIPE[_k+'_t'] = lambda N, co, k=_k, d=_d: hd.RECIPE[k](_Thin(N, d), co)
for _k, _a in (('gunp', .72), ('gunq', .45)): hd.RECIPE[_k+'_edge'] = hd.RECIPE[_k+'_t_edge'] = _worn(_k, .42, _a)
hd.RECIPE['gunq_cap'] = _worn('gunq_t', .46, .36)
def fatten(objs, M, K, zones=(), post=None):
    """thickens finished pieces round the bone z of M: K = [(height, factor)]; zones = [(height of a joint, d, factor, release)]: inside d of the joint everything grows evenly, so discs stay round and turn on their axis; beyond release heights are untouched"""
    I_ = np.array(M.inverted()); hs, ks = zip(*K); za = [-9., 9.]; zb = [-9., 9.]
    for h, d, k, r in zones: za += [h-r, h-d, h+d, h+r]; zb += [h-r, h-d*k, h+d*k, h+r]
    q = np.argsort(za); za = V(za)[q]; zb = V(zb)[q]
    for o in objs:
        c = co(o); c = c@I_[:3, :3].T+I_[:3, 3]; k = np.interp(c[:, 2], hs, ks); c[:, 0] *= k; c[:, 1] *= k; c[:, 2] = np.interp(c[:, 2], za, zb); c = post(c) if post else c; o.data.vertices.foreach_set('co', hd._xf(M, c).astype(np.float32).ravel()); o.data.update()
    return objs
def limb(a, b, x=(1, 0, 0)):
    """frame with its origin in a, z from b to a or from a up: z = a->b"""
    return hd.frame(a, V(b)-V(a), x)
def _bm(v, faces):
    bm = bmesh.new(); q = [bm.verts.new(p) for p in v]; [bm.faces.new([q[i] for i in f]) for f in faces]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return bm
def solid(rings):
    """closed body through polygon rings (k, m, 3)"""
    G = np.asarray(rings, float); k, m = G.shape[:2]; F = [[i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j] for i in range(k-1) for j in range(m)]; return _bm(G.reshape(-1, 3), F+[list(range(m))[::-1], [(k-1)*m+j for j in range(m)]])
def prism(poly, z0, z1, M=None, inset=0., top=1.):
    """polygon (x, y) of frame M raised from z0 to z1; inset (m) of the upper side"""
    p = V(poly); d = _nrm(np.roll(p, -1, 0)-np.roll(p, 1, 0)); n = np.stack([d[:, 1], -d[:, 0]], -1); c = p.mean(0); n *= np.sign(((p-c)*n).sum()); q = (p-n*inset); G = np.stack([np.column_stack([p, np.full(len(p), z0)]), np.column_stack([q, np.full(len(p), z1)])]); G = G if M is None else hd._xf(M, G.reshape(-1, 3)).reshape(G.shape); return solid(G)
def box(c, size, M=None): x, y, z = V(size)/2; G = V([[(-x, -y, s*z), (x, -y, s*z), (x, y, s*z), (-x, y, s*z)] for s in (-1, 1)]); G = (G if M is None else hd._xf(M, G.reshape(-1, 3)).reshape(G.shape))+V(c); return solid(G)
def cyl(c, ax, r, h, n=32, r2=None, x=(0, 0, 1)):
    """centred cylinder"""
    a = np.linspace(0, 2*pi, n, endpoint=False); r2 = r if r2 is None else r2; G = np.stack([np.stack([q*np.cos(a), q*np.sin(a), np.full(n, z)], -1) for q, z in ((r, -h/2), (r2, h/2))]); return solid(hd._xf(hd.frame(c, ax, x), G.reshape(-1, 3)).reshape(G.shape))
def beam(pts, w, t, nrm, ch=.3, m=None):
    """bar with chamfered section along a polyline: w wide, t thick (one number or one per point), nrm = outward direction(s)"""
    P = V(pts); k = len(P); w = np.broadcast_to(w, k); t = np.broadcast_to(t, k); N = np.broadcast_to(V(nrm), (k, 3)); T_ = np.gradient(P, axis=0) if k > 2 else np.repeat((P[1:]-P[:1]), 2, 0); T_ = _nrm(T_)
    if k > 2: s = _nrm(np.diff(P, axis=0)); T_[1:-1] = _nrm(s[:-1]+s[1:]); T_[0], T_[-1] = s[0], s[-1]
    N = _nrm(N-T_*(N*T_).sum(-1, keepdims=True)); S = np.cross(T_, N); c = np.minimum(w, t)*ch; G = []
    for i in range(k): a, b, d = w[i]/2, t[i]/2, c[i]; G.append([P[i]+S[i]*x+N[i]*y for x, y in ((-a, -b), (a, -b), (a, b-d), (a-d*1.3, b), (-a+d*1.3, b), (-a, b-d))])
    return solid(G)
def hard(name, bone, mat, adds, cuts=(), M=None, bev=.0014, seg=2, angle=25, edge=None, sub=0):
    """solids minus cutters, all edges chamfered: one object. Coordinates of the solids are those of frame M"""
    def ob(bms):
        me = bpy.data.meshes.new('tmp'); all_ = bmesh.new()
        for b in bms: t = bpy.data.meshes.new('t'); b.to_mesh(t); all_.from_mesh(t); bpy.data.meshes.remove(t); b.free()
        all_.to_mesh(me); all_.free(); return hd._link(bpy.data.objects.new('tmp', me))
    edge = edge or (mat+'_edge' if mat+'_edge' in hd.RECIPE else mat); o = ob(adds if isinstance(adds, (list, tuple)) else [adds]); o.data.materials.append(hd.mat(mat)); edge == mat or o.data.materials.append(hd.mat(edge)); c = None; cuts = list(cuts) if isinstance(cuts, (list, tuple)) else [cuts]
    if cuts:
        c = ob(cuts); m = o.modifiers.new('b', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.use_self = True; m.object = c
    m = o.modifiers.new('w', 'WELD'); m.merge_threshold = 2e-5
    if sub: m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = sub
    if bev and not sub: m = o.modifiers.new('v', 'BEVEL'); m.width = bev; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = radians(angle); m.use_clamp_overlap = True; m.miter_outer = 'MITER_ARC'; m.material = 0 if edge == mat else 1
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); old = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(old)
    if c: d = c.data; bpy.data.objects.remove(c); bpy.data.meshes.remove(d)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(me); bm.free()
    if M is not None: me.transform(M)
    me.uv_layers.new(name='UVMap') if not me.uv_layers else 0
    me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.update(); me.set_sharp_from_angle(angle=radians(30)); me.name = name; return hd.tag(hd._link(bpy.data.objects.new(name, me)), bone)
def turned(name, bone, M, items):
    """several lathes / hd._* calls in one object: items = fn(b)"""
    b = hd.Buf(); items(b); return b.make(name, bone, 35)
def disc(b, M, r, h, hub='rustd', rim='gun', face='gun2', bolts=0, glow=False):
    """pivot disc, z of M looks out, sits on z = 0: stepped rim, groove, inner ring, hub"""
    L = hd._lathe; c = r*.055
    L(b, [(0, -h*.2), (r-c, -h*.2), (r, -h*.2+c), (r, h*.62), (r-c*1.6, h*.62+c*1.2), (r*.80, h*.62+c*1.2), (r*.77, h*.62), (r*.77, h*.30), (0, h*.30)], M, rim, 48)
    L(b, [(r*.70, h*.28), (r*.70, h*.70), (r*.66, h*.78), (r*.50, h*.78), (r*.46, h*.70), (r*.46, h*.28)], M, face, 48); L(b, [(r*.30, h*.28), (r*.30, h*.78), (r*.26, h*.88), (r*.15, h*.88), (r*.12, h*.74), (0, h*.74)], M, hub, 32)
    if glow: hd._block(b, M@T((0, 0, h*.80)), (r*.085, r*.36, h*.18), 'ember', None)
    for a in np.linspace(0, 2*pi, bolts, endpoint=False): hd._cyl(b, M@T((r*.38*cos(a), r*.38*sin(a), h*.28)), r*.055, h*.22, 'mechd', 10)
def stud(b, M, r, h, mat='mechd', hub='rustd'):
    """round machine bolt with a slotted head"""
    c = r*.14; hd._lathe(b, [(0, -h*.3), (r-c, -h*.3), (r, -h*.3+c), (r, h-c), (r-c, h), (r*.62, h), (r*.55, h*.62), (0, h*.62)], M, mat, 32); hd._lathe(b, [(r*.40, h*.5), (r*.40, h*.95), (r*.32, h*1.08), (0, h*1.08)], M, hub, 6)
def specks(name, bone, F, pts, r=.0022, mat='rustd'): return hd.rivets(name, F, pts, bone, r, mat, None)
def posed(objs, turns):
    """previews: turns = [(bones that move, joint, axis, degrees)] from the hand or foot up to the body"""
    for o in objs:
        c = co(o); b = o['bone']; g = {x.index: x.name for x in o.vertex_groups}; soft = o.get('bones') == 'weights'
        for bs, p, ax, deg in turns:
            w = np.array([sum(k.weight for k in v.groups if g[k.group] in bs) for v in o.data.vertices])[:, None] if soft else float(b in bs)
            m = np.array(Matrix.Rotation(radians(deg), 3, Vector(ax))); c = c+w*((c-V(p))@m.T+V(p)-c)
        o.data.vertices.foreach_set('co', c.astype(np.float32).ravel()); o.data.update()
    return objs
__all__ = [n for n in globals() if not n.startswith('__')]
