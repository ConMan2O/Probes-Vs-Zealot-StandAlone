"""The real parts (last good build of each, thinned out) as one skinned mesh, to look at the clips with them and to find where they cut each other. Used by oni.py, step r."""
import sys, os, glob, hashlib
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(chr(92), '/')+'/zealot-hd'
G = ['sode', 'armR', 'handR', 'blade', 'helm', 'chest', 'armL', 'cape', 'skirt', 'hakama', 'legs', 'saya', 'rest', 'sleeve']
def group(part, bone, name):
    if 'wool' in name and part == 'bushi': return 'sleeve'
    if 'Sode' in bone: return 'sode'
    if part == 'cape' or bone.startswith('Cape'): return 'cape'
    if part == 'kabuto': return 'helm'
    if bone in ('Blade_R',): return 'blade'
    if bone in ('Hilt_R', 'Hand_R', 'Fingers_R', 'Thumb_R'): return 'handR'
    if bone == 'Saya': return 'saya'
    if bone.startswith('Kus'): return 'skirt'
    if bone in ('UpperArm_R', 'Forearm_R'): return 'armR'
    if bone in ('UpperArm_L', 'Forearm_L', 'Hand_L', 'Fingers_L', 'Thumb_L'): return 'armL'
    if part == 'hakama': return 'hakama'
    if part == 'ashi': return 'legs'
    if part == 'bushi': return 'chest'
    return 'rest'
def main(o):
    n = {}
    for v in list(o.data.vertices)[::max(1, len(o.data.vertices)//400)]:
        for g in v.groups: n[g.group] = n.get(g.group, 0)+g.weight
    return o.vertex_groups[max(n, key=n.get)].name if n else ''
def build(name):
    use = {}
    for p in ('kabuto', 'bushi', 'arms', 'hakama', 'ashi', 'cape', 'katana'):
        L = sorted(glob.glob(f'{H}/out/asm/cache/{p}_??????????.blend'), key=os.path.getmtime)
        if L: use[p] = L[-1]
    key = hashlib.md5(repr(sorted(use.items())).encode()).hexdigest()[:10]; f = f'{H}/out/anim/fit_{key}.blend'; print('FIT', {p: os.path.basename(q) for p, q in use.items()})
    if os.path.exists(f): return load(f, name)
    [sys.path.insert(0, d) for d in (H, H+'/parts')]; import assemble; K = assemble.Knight(use); tot = sum(len(o.data.polygons) for o in K.objs); print('FIT faces', tot)
    COL = dict(red=(.30, .015, .02), hot=(1., .06, .05), dark=(.045, .045, .05), steel=(.20, .20, .215), cloth=(.07, .065, .065))
    def tone(n):
        n = n.lower(); return 'hot' if any(x in n for x in ('glow', 'gem', 'emis', 'visor', 'hot', 'edge_l')) else 'red' if any(x in n for x in ('red', 'silk', 'band', 'mask', 'rope', 'lacq')) else 'cloth' if any(x in n for x in ('wool', 'cloth', 'cape', 'lin', 'hak')) else 'steel' if any(x in n for x in ('lame', 'trim', 'steel', 'blade', 'gunq', 'mech')) else 'dark'
    mats = {n: bpy.data.materials.new('fit_'+n) for n in COL}
    for n, m in mats.items(): m.diffuse_color = (*COL[n], 1)
    CO, TR, MI, GR, W, n = [], [], [], [], {}, 0; k = list(mats); cell = .0045
    for o in K.objs:                                                # thinned out by melting together the points of every 4.5 mm cell
        soft = o.get('bones') == 'weights'; me = o.data; me.calc_loop_triangles(); c = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3); t = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3); mi = np.empty(len(t), np.int32); me.loop_triangles.foreach_get('material_index', mi)
        _, first, inv = np.unique(np.floor(c/cell).astype(np.int64), axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); m = len(first); cnt = np.bincount(inv, minlength=m); q = np.stack([np.bincount(inv, c[:, a], m)/cnt for a in range(3)], 1); t = inv[t]; ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2]); t, mi = t[ok], mi[ok]
        if not len(t): continue
        lut = np.array([k.index(tone((x.get('hd') or x.name) if x else '')) for x in me.materials] or [2]); CO.append(q); TR.append(t+n); MI.append(lut[np.clip(mi, 0, len(lut)-1)]); GR.append(np.full(len(t), G.index(group(o['part'], main(o) if soft else o['bone'], o.name)), np.int32))
        if soft:
            names = [g.name for g in o.vertex_groups]
            for i, a in enumerate(first):
                for g in me.vertices[int(a)].groups:
                    if g.weight > 1e-3: W.setdefault((names[g.group], round(g.weight, 2)), []).append(n+i)
        else: W.setdefault((o['bone'], 1.), []).extend(range(n, n+m))
        n += m
    CO, TR, MI, GR = [np.concatenate(x) for x in (CO, TR, MI, GR)]; me = bpy.data.meshes.new('Fit'); me.vertices.add(n); me.vertices.foreach_set('co', CO.ravel()); me.loops.add(len(TR)*3); me.loops.foreach_set('vertex_index', TR.ravel()); me.polygons.add(len(TR)); me.polygons.foreach_set('loop_start', np.arange(len(TR))*3); [me.materials.append(m) for m in mats.values()]; me.polygons.foreach_set('material_index', MI); me.attributes.new('grp', 'INT', 'FACE').data.foreach_set('value', GR); me.update(calc_edges=True); me.shade_smooth(); me.set_sharp_from_angle(angle=.7)
    o = bpy.data.objects.new('Fit', me)
    for (b, w), v in W.items(): (o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add(v, w, 'REPLACE')
    bpy.data.libraries.write(f, {o}); print('FIT joined', len(TR)); return load(f, name)
def load(f, name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(f) as (a, b): b.objects = ['Fit']
    o = b.objects[0]; bpy.context.collection.objects.link(o); o.name = name; return o
WATCH = [('sode', 'armR'), ('sode', 'helm'), ('sode', 'chest'), ('sode', 'handR'), ('blade', 'helm'), ('blade', 'chest'), ('blade', 'armL'), ('blade', 'cape'), ('blade', 'skirt'), ('blade', 'hakama'), ('blade', 'sode'), ('blade', 'legs'), ('blade', 'saya'), ('handR', 'helm'), ('handR', 'chest'), ('handR', 'skirt'), ('armL', 'helm'), ('armL', 'chest'), ('armL', 'cape'), ('cape', 'chest'), ('cape', 'hakama'), ('cape', 'legs'), ('cape', 'saya'), ('skirt', 'hakama'), ('skirt', 'saya'), ('skirt', 'armL'), ('skirt', 'legs'), ('handR', 'cape'), ('armR', 'chest'), ('sode', 'sleeve'), ('blade', 'sleeve'), ('blade', 'armR')]
def cuts(o, use, clips, step=1):
    """per clip and pair: how many triangles cut (rest pose first), how wide the worst place is, at which frames"""
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); T = np.empty(n*3, np.int32); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3); pi_ = np.empty(n, np.int32); me.loop_triangles.foreach_get('polygon_index', pi_); g = np.empty(len(me.polygons), np.int32); me.attributes['grp'].data.foreach_get('value', g); g = g[pi_]; P = {}
    for i, k in enumerate(G): t = T[g == i]; v, inv = np.unique(t, return_inverse=True); P[k] = (v, inv.reshape(-1, 3).tolist())
    def now():
        dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); m = ev.to_mesh(); c = np.empty(len(m.vertices)*3, np.float32); m.vertices.foreach_get('co', c); ev.to_mesh_clear(); c = c.reshape(-1, 3); tr = {k: BVHTree.FromPolygons(c[v].tolist(), t, all_triangles=True) for k, (v, t) in P.items() if len(t)}; r = {}
        for a, b in WATCH:
            if a not in tr or b not in tr: continue
            h = tr[a].overlap(tr[b])
            if h: q = np.unique([x for x, _ in h]); at = c[P[a][0]][np.array(P[a][1])[q]].mean(1); r[a, b] = (len(q), at.mean(0), float(np.linalg.norm(at.std(0))))
        return r
    cuts.now = now; use(None, 0); R0 = now(); print('CUT rest: '+'; '.join(f'{a}x{b} {x[0]}' for (a, b), x in R0.items()))
    for n, N in clips:
        R = {}
        for f in range(0, N+1, step): use(n, f); [R.setdefault(k, []).append((x[0], f, x[1], x[2])) for k, x in now().items()]
        out = []
        for (a, b), L in R.items():
            c0 = R0.get((a, b), (0,))[0]; w = max(L, key=lambda q: q[0]); m = sum(x[0] > c0*1.25+12 for x in L)
            if m: out.append((w[0]-c0, f'{a}x{b} {w[0]} (rest {c0}) @{w[1]} spread {w[3]:.2f} at {w[2].round(2)}, {m} frames'))
        print(f'CUT {n}: '+'; '.join(t for _, t in sorted(out, reverse=True)))
