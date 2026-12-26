"""Trunk and right shoulder: faceted gunmetal cuirass with the core in its recess, chevron belly plates, mechanical flanks and spine, standing collar, shoulder cloth with
the red rope, the big sode on the RIGHT shoulder and the short wool sleeves.
bl.sh parts/bushi.py preview [close|sode|back|core|all]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from okit import *
from hd import SHO, ELB
g = lambda x, c, w: np.exp(-((x-c)/w)**2)
CORE = (0, 1.556)
hd.RECIPE['redcut'] = lambda N, co: dict(color=N.mix(N.ramp(N.noise(co, 240., 4, .7), .35, .6), (.10, .006, .006), (.42, .016, .014)), metal=0., rough=.5, emis=(1., .03, .03), power=.22, height=0., dist=.0001)
def _iron(c, bright, r0=.50, metal=.55, rust=.5, wear=1., grain=1.):
    """satin gunmetal that keeps its own grey in dark light too: cloudy forge skin, bare worn ridges, scratches, brown specks, soot in the corners"""
    def fn(N, co):
        lin = hd._lin; big = N.noise(co, 6., 6, .62); mid = N.noise(co, 32., 8, .70); fine = N.noise(co, 210., 5, .65); pat = N.noise(co, 88., 8, .74); sc = hd._scratches(N, co); long_ = N.noise(N.vm('MULTIPLY', N.rot(co, (.2, .5, .1)), (260., 14., 14.)), 1., 3, .6)
        conv = N.sub(1., N.ao(.0048, True)); cav = N.sub(1., N.ao(.026)); tight = N.sub(1., N.ao(.006)); k = N.add(.36, N.add(N.mul(N.ramp(big, .32, .68), .40), N.add(N.mul(N.ramp(pat, .40, .62), .34*grain), N.mul(N.ramp(long_, .35, .70), .16*grain)))); b = N.vm('SCALE', lin(c), scale=k)
        ru = N.mul(N.ramp(N.add(N.mul(mid, .7), N.mul(fine, .3)), .56, .66), N.ramp(N.noise(N.vm('ADD', co, (3., 1., 0)), 11., 4, .6), .46, .62)); b = N.mix(N.mul(ru, rust), b, lin('3a2115')); b = N.mix(N.mul(N.ramp(N.noise(N.vm('ADD', co, (0, 5., 2.)), 150., 3, .6), .70, .76), .7*rust), b, lin('1c0f0a'))
        e = N.mul(N.ramp(N.add(conv, N.mul(N.sub(mid, .5), .46)), .13, .34), N.ramp(fine, .30, .60, .45, 1.)); b = N.mix(N.mul(e, .92*wear), b, lin(bright)); b = N.mix(N.mul(sc, .34*wear), b, lin(bright)); so = N.m('MAXIMUM', N.ramp(N.add(cav, N.mul(N.sub(mid, .5), .4)), .30, .92), N.ramp(tight, .30, .85)); b = N.mix(N.mul(so, .80), b, (.005, .0046, .0044))
        ro = N.add(r0, N.add(N.mul(N.sub(big, .5), .26), N.mul(N.sub(pat, .5), .42))); ro = N.f(e, ro, r0*.72); ro = N.f(N.m('MAXIMUM', so, N.mul(ru, rust)), ro, .78); ro = N.m('MINIMUM', N.m('MAXIMUM', ro, .20), .92)
        return dict(color=b, metal=N.f(N.mul(so, .8), N.f(e, metal, .95), .1), rough=ro, height=N.add(N.mul(N.sub(mid, .5), .40), N.add(N.mul(N.sub(fine, .5), .16), N.add(N.mul(sc, -.06), N.mul(ru, -.10)))), dist=.0010, spec=.5)
    return fn
hd.RECIPE.update(gunp=_iron('44464a', 'c4c8cc', .52, .55, .55), gunq=_iron('26282b', '7b7f85', .54, .5, .7), mechp=_iron('2f2d2b', '8f877b', .42, .7, .8, 1., .6), trim=_iron('261b16', '66544a', .58, .35, .8),       # breast plates, darker plates behind them, fittings, brown worn binding
 lamew=_lacquer('351417', '18090b', '5f4e45', .62, .20), lamed=_lacquer('22130f', '100a09', '5a524c', .64, .20), band=_lacquer('5a1118', '2e090d', '6e4b40', .60, .12))
def _scuffed(base, dirt='5a4c45', red='4a1015'):
    """lames: the lacquer above, rubbed off in streaks down the plate, red left in patches"""
    fn = _lacquer(*base)
    def g_(N, co):
        d = fn(N, co); q = N.vm('MULTIPLY', N.rot(co, (0, .42, 0)), (230., 230., 11.)); st = N.noise(q, 1., 4, .62); pa = N.noise(co, 21., 5, .65); wear = N.mul(N.ramp(st, .52, .68), N.ramp(pa, .38, .62)); d['color'] = N.mix(N.mul(N.ramp(N.noise(N.vm('ADD', co, (4., 2., 0)), 26., 5, .65), .50, .66), .60), d['color'], hd._lin(red)); d['color'] = N.mix(N.mul(wear, .62), d['color'], hd._lin(dirt)); d['color'] = N.vm('SCALE', d['color'], scale=N.ramp(st, .30, .55, .50, 1.))
        d['height'] = N.add(d['height'], N.mul(st, .35)); d['dist'] = .0011; d['spec'] = .28; return d
    return g_
def _black(N, co, fn=_weave('0a0a0b', '111113', '2a2a2d', '131110')): d = fn(N, co); d['spec'] = .12; d['rough'] = .92; return d
hd.RECIPE.update(lamew=_scuffed(('2b0f0c', '140706', '7d6456', .74, .0), '55392f', '3c0d0e'), lamed=_scuffed(('1e0d0b', '0f0605', '6b574c', .76, .0), '45312a', '2c0b0c'), lamer=_scuffed(('430b0e', '220607', '8a6656', .72, .0), '4a261f', '560f12'), band=_scuffed(('540f14', '27070a', '80594c', .70, .0), '35201d', '64131a'), woolk=_black, hem=_iron('4a3424', 'a07c56', .50, .5, .7))
def _iris(N, co):
    """red fire that is hottest near the heart and breaks up into rays towards the rim"""
    q = N.n('ShaderNodeSeparateXYZ'); N.set(q.inputs[0], N.vm('SUBTRACT', co, (CORE[0], 0, CORE[1]))); x, z = q.outputs[0], q.outputs[2]; d = N.m('SQRT', N.add(N.mul(x, x), N.mul(z, z))); a = N.m('ARCTAN2', x, z); v = N.n('ShaderNodeCombineXYZ'); N.set(v.inputs[0], N.mul(N.m('SINE', a), 2.6)); N.set(v.inputs[1], N.mul(N.m('COSINE', a), 2.6)); N.set(v.inputs[2], N.mul(d, 14.))
    ray = N.ramp(N.noise(v.outputs[0], 1.9, 4, .65), .42, .64, .05, 1.); hot = N.ramp(d, .040, .014); p = N.add(N.mul(ray, N.add(.10, N.mul(hot, 1.35))), N.mul(N.ramp(d, .021, .014), .8))
    return dict(color=(.05, .001, .003), metal=0., rough=.4, emis=N.mix(N.ramp(d, .036, .016), (1., .010, .022), (1., .035, .030)), power=N.mul(p, 1.05), height=0., dist=.0001)
hd.RECIPE['iris'] = _iris

# ------------------------------------------------------------------ the trunk surface: rows (z, half width, depth in front, depth at the back)
TR = np.array([(1.200, .160, .146, .140), (1.270, .160, .150, .142), (1.340, .176, .160, .148), (1.420, .200, .172, .160), (1.500, .218, .181, .168), (1.560, .226, .184, .168), (1.620, .222, .176, .160), (1.680, .204, .152, .142), (1.730, .176, .122, .118), (1.780, .140, .096, .096)])
TR[:, 1] *= 1+.10*hd.step(1.36, 1.56, TR[:, 0]); PW = 2.25
def _row(z): z = np.asarray(z, float); c = _RC(z); return c[..., 0], c[..., 1], c[..., 2]
def _mk():
    q = np.linspace(TR[0, 0], TR[-1, 0], 400); M = np.stack([np.interp(q, TR[:, 0], TR[:, k]) for k in (1, 2, 3)], -1); k = np.exp(-.5*(np.arange(-40, 41)/14.)**2); k /= k.sum(); M = np.stack([np.convolve(np.pad(M[:, i], 40, 'reflect', reflect_type='odd'), k, 'valid') for i in range(3)], -1)
    return lambda z: np.stack([np.interp(z, q, M[:, i]) for i in range(3)], -1)
_RC = _mk()
def _tr(a, t): rx, rf, rb = _row(t); r = np.radians(a); s, c = np.sin(r), np.cos(r); p = 2/PW; e = lambda v: np.sign(v)*np.abs(v)**p; return np.stack([rx*e(s), -np.where(c > 0, rf, rb)*e(c), t+0*rx], -1)
TRUNK = hd.Surf(_tr, .5, .001, lambda a, t: np.stack([0*t, 0*t, t], -1), (20, 1.5))
def on(x, z, h=0., back=False):
    """point over the trunk at x, z, lifted h along the normal"""
    x, z = np.asarray(x, float), np.asarray(z, float)
    def f(x, z): rx, rf, rb = _row(z); y = np.maximum(1-(np.abs(x)/rx)**PW, .0)**(1/PW); return y*rb if back else -y*rf
    e = 2e-3; y = f(x, z); n = np.stack([-(f(x+e, z)-f(x-e, z))/(2*e), 1+0*y, -(f(x, z+e)-f(x, z-e))/(2*e)], -1)*(1 if back else -1); n[..., 0] = np.clip(n[..., 0], -3, 3); return np.stack([x, y, z], -1)+_nrm(n)*np.asarray(h)[..., None]
wide = lambda z: 1+.10*hd.step(1.36, 1.56, z)               # broad shoulders, narrow waist
px = lambda X, Y: ((X-628)/2352*wide(1.7602-Y/2352), 1.7602-Y/2352)                 # pixels of a 4x crop of the picture (x 450, y 370) -> metres

# ------------------------------------------------------------------ faceted plates: polygons made flat, thickened, every edge bevelled and a little worn
def facets(name, pts, faces, bone, mat='gunp', th=.0065, bev=.0019, back=False, seg=.012, nick=.00035, pixel=True, raw=None, seed=0, plan=160, smooth=False):
    """pts {key: (X, Y, h)}; faces = lists of keys. The outer sheet gets flat facets with crisp worn ridges"""
    K = list(pts); I = {k: i for i, k in enumerate(K)}; Q = np.array([pts[k] for k in K], float)
    if raw is None: x, z = px(Q[:, 0], Q[:, 1]) if pixel else (Q[:, 0]*wide(Q[:, 1]), Q[:, 1]); P = on(x, z, Q[:, 2], back)
    else: P = Q.copy()
    A = P.copy(); F = [[I[k] for k in f] for f in faces]
    for _ in range(plan):                                        # flat faces
        D = np.zeros_like(P); C = np.zeros(len(P))
        for f in F:
            if len(f) < 4: continue
            q = P[f]; m = q.mean(0); n = np.linalg.svd(q-m, full_matrices=False)[2][2]; D[f] -= ((q-m)@n)[:, None]*n; C[f] += 1
        P = P+D/np.maximum(C, 1)[:, None]*.9+(A-P)*.004
    bm = bmesh.new(); V_ = [bm.verts.new(p) for p in P]; out = V((0, 1 if back else -1, 0)) if raw is None else V(raw)
    for f in F:
        q = P[f]; n = sum(np.cross(q[i]-q[0], q[(i+1) % len(q)]-q[0]) for i in range(1, len(q))); f = f if n@out > 0 else f[::-1]; bm.faces.new([V_[i] for i in f])
    bm.normal_update(); bm.verts.ensure_lookup_table(); top = list(bm.faces); N_ = {v: v.normal.copy() for v in bm.verts}; low = {v: bm.verts.new(v.co-N_[v]*th) for v in list(bm.verts)}; B = [e for e in bm.edges if len(e.link_faces) == 1]
    side = [(e.link_loops[0].vert, e.link_loops[0].link_loop_next.vert) for e in B]
    for f in top: bm.faces.new([low[v] for v in reversed(f.verts)])
    for a, b in side: bm.faces.new([b, a, low[a], low[b]])
    bm.normal_update(); E = [e for e in bm.edges if e.calc_face_angle(0) > .035]; upper = set(top)
    keep = [e for e in E if any(f in upper for f in e.link_faces)]; rng = np.random.default_rng(seed+len(name)*7+sum(map(ord, name)))
    cut = {}
    for e in keep:
        n = int(e.calc_length()/seg)
        if n > 1: cut.setdefault(n-1, []).append(e)
    for n, es in cut.items(): bmesh.ops.subdivide_edges(bm, edges=es, cuts=n, use_grid_fill=False)
    bm.normal_update(); E = [e for e in bm.edges if e.calc_face_angle(0) > .035]; core = {v for e in E for v in e.verts if len(v.link_edges) == 2}
    for v in core: d = rng.normal(0, 1, 3); v.co = v.co+Vector(d*nick)-v.normal*float(abs(rng.normal(0, nick*(4.5 if rng.random() < .14 else .6))))
    bmesh.ops.bevel(bm, geom=E+list({v for e in E for v in e.verts}), offset=bev, segments=2, profile=.55, affect='EDGES', clamp_overlap=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-5)
    for f in bm.faces:                                           # the big facets stay dead flat, only their rims are worn
        if len(f.verts) < 5: continue
        q = np.array([v.co for v in f.verts]); m = q.mean(0); n = np.linalg.svd(q-m, full_matrices=False)[2][2]
        for v, c in zip(f.verts, q-((q-m)@n)[:, None]*n): v.co = c
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.validate(); me.materials.append(hd.mat(mat))
    c = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3); li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li); me.uv_layers.new(name='UVMap').data.foreach_set('uv', c[li][:, [0, 2]].astype(np.float32).ravel())
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=radians(28))
    return hd.tag(hd._link(bpy.data.objects.new(name, me)), bone)
def cuts(name, L, bone, o, back=False, mat='redcut'):
    """thin scratches: (x0, z0, x1, z1, h, width)"""
    b = hd.Buf()
    for x0, z0, x1, z1, h, w in L:
        q = np.linspace(0, 1, 9); F = [nearest(o, x0+(x1-x0)*k, z0+(z1-z0)*k, back) for k in q]; P = np.array([f.translation for f in F]); N = np.array([f.col[2][:3] for f in F]); hd._sweep(b, P, [(-w, -.0015), (-w*.7, .0005), (w*.7, .0005), (w, -.0015)][::-1], mat, N, np.maximum(np.sin(np.pi*q)**.5, .15))
    return b.make(name, bone, 40)
def nearest(o, X, Z, back=False):
    """frame on the outer face of a plate, seen from the front (or the back)"""
    from mathutils.bvhtree import BVHTree
    s = 1 if back else -1; T_ = BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]); h = T_.ray_cast(Vector((X, s, Z)), Vector((0, -s, 0))); h = h if h[0] else T_.find_nearest(Vector((X, s*.2, Z))); return hd.frame(h[0], h[1])
def screws(name, o, L, bone, r=.0034, mat='mechp', back=False):
    b = hd.Buf()
    for i, (X, Z) in enumerate(L):
        M = nearest(o, X, Z, back); hd._lathe(b, [(r*1.5, -.001), (r*1.5, r*.25), (r*1.3, r*.42), (r*1.02, r*.42), (r, r*.1), (r*.98, r*.55), (r*.8, r*.75), (0, r*.75)], M, mat, 18); hd._block(b, M@R(i*1.3, 4, 'Z')@T((0, 0, r*.72)), (r*1.3, r*.28, r*.12), 'dark', 0)
    return b.make(name, bone, 35)

# ------------------------------------------------------------------ cuirass
def cuirass():
    L = []
    pec = dict(a=(613, 178, .010), b=(362, 118, .004), c=(362, 166, .018), d=(268, 160, .002), e=(280, 208, .028), f=(226, 360, .039), f2=(196, 340, .012), g=(146, 442, .006), h=(278, 524, .010), h2=(284, 498, .015), i=(388, 492, .012), j=(404, 460, .030), k=(428, 351, .047), l=(506, 274, .045), m=(618, 250, .037),
               ii=(420, 482, -.012), jj=(452, 436, -.012), kk=(476, 376, -.012), ll=(538, 316, -.012), mm=(618, 296, -.012))
    o = facets('do_pec', pec, ['amlcb', 'lkfec', 'bced', ['e', 'f', 'f2', 'd'], ['f', 'k', 'j', 'h2'], ['f', 'h2', 'g', 'f2'], ['h2', 'j', 'i', 'h'], ['g', 'h2', 'h'], ['m', 'mm', 'll', 'l'], ['l', 'll', 'kk', 'k'], ['k', 'kk', 'jj', 'j'], ['j', 'jj', 'ii', 'i']], 'Chest', th=.0075); L.append(o)
    # a second, thinner plate on the upper breast with the notched edge of the picture
    pl = dict(a=(604, 196, .0135), b=(400, 146, .012), c=(392, 172, .022), d=(440, 214, .036), e=(470, 222, .040), f=(512, 256, .0480), g=(606, 238, .0415)); L.append(facets('do_pecover', pl, ['abcdefg'], 'Chest', th=.0050, bev=.0012))
    L.append(screws('do_pec_bolts', o, [px(296, 236), px(250, 400), px(290, 470)], 'Chest', .0026))
    # side guards of the recess
    L.append(facets('do_guard', dict(a=(384, 488, .004), b=(428, 512, .008), c=(490, 612, .011), d=(388, 662, .014), e=(296, 536, .002), f=(330, 480, .000), cc=(505, 590, -.010), bb=(452, 498, -.010)), ['abcdef', ['b', 'bb', 'cc', 'c']], 'Chest', th=.0060))
    L.append(facets('do_side1', dict(a=(172, 530, .000), b=(268, 560, .006), c=(300, 600, .008), d=(326, 698, .005), e=(382, 676, .001), f=(300, 536, -.004), g=(190, 500, -.004)), ['abcfg', 'cdef'], 'Chest', th=.0050))
    # belly: three nested chevrons, each tucked under the one above
    L.append(facets('do_chev0', dict(a=(488, 614, .012), b=(560, 662, .015), c=(618, 692, .018), d=(620, 832, .033), e=(426, 712, .022), f=(392, 664, .007), aa=(498, 592, -.008), bb=(566, 640, -.008), cc=(618, 664, -.008)), ['abcdef', ['a', 'aa', 'bb', 'b'], ['b', 'bb', 'cc', 'c']], 'Chest', th=.0070))
    L.append(facets('do_chev1', dict(b=(620, 882, .017), c=(618, 988, .026), d=(470, 888, .028), e=(424, 754, .014), f=(382, 690, .008), h=(280, 712, .003), i=(328, 838, .005), bb=(620, 868, -.004), ee=(436, 740, -.004)), ['bcde', ['e', 'd', 'i', 'h', 'f'], ['bb', 'b', 'e', 'ee']], 'Spine', th=.0065))
    L.append(facets('do_chev2', dict(a=(618, 1016, .005), b=(616, 1210, .008), c=(470, 1210, .006), d=(480, 922, .008), e=(352, 858, .000), f=(424, 1210, -.003), aa=(618, 1002, -.006), dd=(488, 908, -.006)), ['abcd', 'dcfe', ['aa', 'a', 'd', 'dd']], 'Spine', th=.0060))
    # dark tongues that reach up under the plate above: bending opens no hole
    L.append(facets('do_tuck1', dict(a=(622, 770, -.003), b=(622, 900, -.002), c=(460, 800, -.002), d=(400, 730, -.004), e=(420, 660, -.005)), ['abcde'], 'Spine', 'gun2', th=.0050, bev=.0010)); L.append(facets('do_tuck2', dict(a=(622, 910, -.006), b=(622, 1040, -.005), c=(480, 950, -.005), d=(360, 880, -.008), e=(420, 800, -.008)), ['abcde'], 'Spine', 'gun2', th=.0045, bev=.0010))
    M = hd.mirror(L)
    M.append(cuts('do_cuts', [(*px(266, 318), *px(344, 319), .0315, .0009), (*px(262, 412), *px(304, 424), .0287, .0014), (*px(276, 428), *px(300, 438), .0272, .0011), (*px(290, 404), *px(298, 436), .0282, .0009)], 'Chest', o))
    # what lies behind the gaps: one dark ribbed skin and a keel
    rib = lambda a, t: -.0175+.0022*np.cos(t*2*pi/.017)*hd.step(48, 60, np.abs(np.mod(a+180, 360)-180))-.022*hd.step(.115, .095, np.hypot(_tr(a, t)[..., 0], t-CORE[1]))*(np.cos(np.radians(a)) > 0)
    s = hd.shell('do_under', TRUNK, 'Chest', 'gun2', (0, 360), (1.215, 1.735), rib, .0042); z = co(s)[:, 2]; w = hd.step(1.31, 1.40, z); group(s, {'Spine': 1-w, 'Chest': w}); M.append(s)
    b = hd.Buf()
    for z0, z1, h in ((1.665, 1.700, -.004), (1.435, 1.462, -.001)): p = on(np.zeros(2), np.array([z0, z1]), np.full(2, h)); hd._block(b, hd.frame(p.mean(0), (0, -1, 0)), (.022, z1-z0, .010), 'mechp', .0015)
    M.append(b.make('do_keel', 'Chest', 35)); return M

def core():
    y = -.1500; M = hd.frame((0, y, CORE[1]), (0, -1, 0), (1, 0, 0))@Matrix.Scale(1.09, 4); L = []; rz = lambda a: M@R(a, 4, 'Z')                # Z of the frame looks forward
    b = hd.Buf(); hd._lathe(b, [(.0985, .000), (.0985, .010), (.0945, .013), (.0905, .010), (.0890, .002), (.0800, .001), (.0800, -.004), (0, -.004)], M, 'gunq', 72)
    hd._ring(b, M, .0800, .0655, .0150, 'gunq', 72, .0022, z0=-.002); hd._ring(b, M, .0755, .0715, .0165, 'mechp', 72, .0008, z0=0.); hd._ring(b, M, .0610, .0530, .0125, 'gunq', 72, .0018, z0=-.002); hd._ring(b, M, .0515, .0455, .0165, 'mechp', 72, .0018, z0=-.002); hd._ring(b, M, .0440, .0405, .0130, 'gunq', 72, .0010, z0=-.002)
    for k in range(48):
        if k % 6 not in (0,): hd._block(b, rz(2*pi*k/48)@T((.0632, 0, .0045)), (.0050, .0040, .0100), 'gunq', .0008)
    for k in range(8):
        q = rz(pi/2+k*pi/4); big = k % 2 == 0; w = 1. if big else .78
        hd._block(b, q@T((.0745, 0, .0135)), (.0190, .0165*w, .0110), 'gunq', .0016, (.86, .8)); hd._block(b, q@T((.0580, 0, .0140)), (.0200, .0105*w, .0085), 'mechp', .0014, (.9, .8)); hd._cyl(b, q@T((.0745, 0, .0185)), .0034*w, .0028, 'trim', 14)
        for s in (-1, 1): hd._block(b, q@T((.0660, s*.0068*w, .0140)), (.0240, .0022, .0110), 'gunq', .0007)
        if big: hd._block(b, q@T((.0875, 0, .0125)), (.0130, .0110, .0085), 'mechp', .0012, (.8, .8)); hd._block(b, q@T((.0465, 0, .0148)), (.0120, .0060, .0046), 'gunp', .0010, (.7, .7)); hd._block(b, q@T((.0875, 0, .0172)), (.0070, .0030, .0014), 'dark', .0003)
    L.append(b.make('do_core_ring', 'Chest', 35))
    # the iris: a glowing bowl behind thin dark blades, a hot heart in a small cage
    b = hd.Buf(); hd._lathe(b, [(.0408, .0000), (.0300, .0010), (.0200, .0030), (.0150, .0040), (0, .0040)], M, 'iris', 64); L.append(b.make('do_core_bowl', 'Core', 50)); up = hd._xf(M, V((0, 0, 1.)))-hd._xf(M, V((0, 0, 0.))); b = hd.Buf()
    for k in range(14):
        a = 2*pi*k/14+.1; q = np.linspace(0, 1, 7); r = .0425-(.0205 if k % 2 else .0135)*q; t = a+.16*q; P = hd._xf(M, np.stack([r*np.cos(t), r*np.sin(t), .0056+.0030*q], -1)); hd._sweep(b, P, [(-.0026, -.0012), (-.0022, .0008), (.0022, .0008), (.0026, -.0012)][::-1], 'gunq', np.repeat([up], 7, 0), (1.25 if k % 2 == 0 else .9)-.65*q)
    hd._ring(b, M, .0415, .0375, .0060, 'lamew', 56, .0010, z0=.0016); L.append(b.make('do_core_iris', 'Core', 35))
    b = hd.Buf(); hd._ring(b, M, .0150, .0096, .0064, 'band', 48, .0012, z0=.0048); [hd._block(b, rz(2*pi*k/5+.3)@T((.0148, 0, .0118)), (.0052, .0030, .0020), 'gunq', .0006) for k in range(5)]; L.append(b.make('do_core_cage', 'Core', 35))
    b = hd.Buf(); a = np.linspace(0, pi/2, 9); hd._lathe(b, [(.0080, .0040)]+[(.0080*cos(x), .0075+.0070*sin(x)) for x in a[:-1]]+[(0, .0148)], M, 'core_hot', 40)
    for k in range(14): q = rz(2*pi*(k+.5)/14+.2); l = .0120 if k % 2 else .0080; hd._block(b, q@T((.0172+l/2, 0, .0054)), (l, .0016, .0018), 'oni_glow', .0005, segs=1)
    L.append(b.make('do_core_gem', 'Core', 60)); return L

# ------------------------------------------------------------------ flanks and back
def flanks():
    """machinery between breast and back plate, his left side; mirrored"""
    P = lambda a, z, h: tuple(TRUNK.lift(h)(np.array(float(a)), np.array(float(z)))); L = []
    hoses = [(38, 66, 1.225, .0130, .000, 'gunq'), (60, 60, 1.225, .0085, -.006, 'mechp'), (70, 90, 1.225, .0125, -.003, 'rubber'), (88, 74, 1.225, .0080, .004, 'gunq'), (104, 116, 1.225, .0120, -.003, 'rubber'), (128, 122, 1.225, .0090, -.002, 'mechp')]
    for i, (a0, a1, z0, r, h, m) in enumerate(hoses):
        zt = 1.455-.012*(i % 3); pts = [P(a0, z0, h), P(a0+(a1-a0)*.35, 1.295, h+.007), P(a0+(a1-a0)*.7, 1.37, h+.005), P(a1, zt, h-.004)]; o = hd.bellows(f'flank_hose{i}', pts, r, 'Spine', 'gun2', .0085, .16, 14) if i % 2 == 0 else hd.tube(f'flank_hose{i}', pts, r, 'Spine', 'rubber', 14); z = co(o)[:, 2]; w = hd.step(1.32, 1.42, z); L.append(group(o, {'Spine': 1-w, 'Chest': w})); D = hd._dense(pts); b = hd.Buf(); c = hd.Buf(); n = len(D)
        for q, bf in ((.10, b), (.40, b), (.90, c)): j = int(q*n); F = hd.frame(D[j], D[j+1]-D[j-1]); hd._ring(bf, F, r*1.28, r*.9, r*1.5, 'gunq', 18, r*.2, z0=-r*.75); hd._ring(bf, F, r*1.42, r*1.1, r*.45, 'trim' if i % 2 else 'mechp', 18, r*.1, z0=-r*.22)
        L += [b.make(f'flank_clampa{i}', 'Spine', 35), c.make(f'flank_clampb{i}', 'Chest', 35)]
    for i, (a0, z0, a1, z1) in enumerate(((66, 1.255, 78, 1.430), (118, 1.250, 116, 1.430))): L += hd.piston(f'flank_piston{i}', P(a0, z0, .010), P(a1, z1, .006), ('Spine', 'Chest'), .0082, 'mechp')
    for i, (a0, a1, n_, sp) in enumerate(((46, 50, 5, .0052), (76, 68, 6, .0058), (98, 104, 5, .0050), (136, 130, 5, .0050))):
        o = hd.cable(f'flank_loom{i}', [P(a0, 1.225, -.006), P((a0*2+a1)/3+4, 1.30, -.001), P((a0+a1*2)/3-3, 1.38, -.002), P(a1, 1.470, -.006)], 'Spine', n_, .0030, sp, (.22, .55, .82), 'rubber', seed=i, ends=False); w = hd.step(1.32, 1.42, co(o)[:, 2]); L.append(group(o, {'Spine': 1-w, 'Chest': w}))
    # short machined ribs that hold the hoses
    for i, (z, a0, a1) in enumerate(((1.452, 60, 138), (1.408, 66, 136))):
        F = hd.patch(TRUNK.lift(.010-.004*i), hd.box(a0, a1, z+.013, z-.013, top=lambda e: .008*e, bot=lambda e: .008*e)); L.append(hd.plate(f'flank_rib{i}', F, 'Chest', 'gunq', th=.0055, rim='plain', corner=.006, res=.004, inner='gunq', cuts=dict(u=[.2, .5, .8]))); L.append(hd.bolts(f'flank_rib{i}_bolts', F, [(x, .5) for x in (.1, .35, .65, .9)], 'Chest', .0030, 'mechp'))
    # curved guards: the brown rounded plate of the picture and a wide strap that comes from under the breast
    o = facets('flank_guard', dict(a=(150, 574, .008), b=(176, 566, .012), c=(236, 600, .019), d=(262, 662, .020), e=(294, 724, .015), f=(248, 738, .013), g=(186, 668, .012), h=(150, 610, .007), i=(200, 612, .021)), ['abi', 'bci', 'cdi', ['d', 'e', 'f', 'g', 'i'], 'ghai'], 'Chest', 'gunq', th=.0060); o = hd.mirror([o]); bpy.data.objects.remove(o[0]); o = o[1]; o.name = 'flank_guard'; L.append(o); L.append(screws('flank_guard_rivets', o, [(-px(X, Y)[0], px(X, Y)[1]) for X, Y in ((226, 640), (262, 706))], 'Chest', .0024))
    for i, (z0, z1, w) in enumerate(((1.570, 1.515, .030), (1.520, 1.470, .022))):
        F = hd.patch(TRUNK.lift(.0085-.0045*i), lambda u, v, z0=z0, z1=z1, w=w: np.stack([64+(140-64)*u, z0+(z1-z0)*np.sin(u*pi/2*1.2)+w*(.5-v)*1.0], -1)); L.append(hd.plate(f'flank_strap{i}', F, 'Chest', 'gunp' if i == 0 else 'gunq', th=.0050, rim='plain', corner=.005, res=.004, inner='gunq', cuts=dict(u=[.30, .62]))); L.append(hd.bolts(f'flank_strap{i}_bolts', F, [(.24, .5), (.36, .5), (.68, .5)], 'Chest', .0032, 'mechp'))
    F = hd.patch(TRUNK.lift(.0150), hd.box(74, 110, 1.462, 1.352, left=lambda e: 5*abs(e), right=lambda e: -5*abs(e))); h = (.28, .72, .34, .72); L.append(hd.plate('flank_box', F, 'Spine', 'gunq', th=.0075, rim='step', rim_r=.0016, corner=.008, res=.0030, inner='gunq', holes=[h])); L.append(hd.vent('flank_boxvent', F, h, 'Spine', 4, 'mechp', .008, .007)); L.append(hd.bolts('flank_box_bolts', F, [(.14, .14), (.86, .14), (.14, .88), (.86, .88)], 'Spine', .0028, 'mechp'))
    return hd.mirror(L)
def back():
    L = []; kw = dict(back=True, pixel=False)
    o = facets('se_blade', dict(a=(.026, 1.700, .006), b=(.110, 1.712, .004), c=(.168, 1.672, .004), d=(.192, 1.590, .006), e=(.176, 1.510, .008), f=(.100, 1.470, .012), g=(.030, 1.492, .013), h=(.040, 1.640, .020), i=(.120, 1.640, .024), j=(.128, 1.560, .026), k=(.044, 1.545, .022)), ['abih', 'bci', 'cdji', 'dej', 'efgkj', 'hijk', ['a', 'h', 'k', 'g']], 'Chest', th=.0070, **kw); L.append(o); L.append(screws('se_blade_bolts', o, [(.060, 1.655), (.128, 1.680), (.160, 1.545), (.070, 1.500)], 'Chest', .0034, back=True))
    L.append(facets('se_low0', dict(a=(.028, 1.500, .003), b=(.110, 1.485, .003), c=(.182, 1.500, .001), d=(.176, 1.440, .008), e=(.105, 1.392, .012), f=(.028, 1.412, .012)), [['a', 'b', 'e', 'f'], 'bcde'], 'Chest', th=.0055, **kw))
    L.append(facets('se_low1', dict(a=(.028, 1.425, .000), b=(.104, 1.410, .000), c=(.160, 1.440, -.002), d=(.158, 1.370, .005), e=(.096, 1.318, .009), f=(.028, 1.336, .009)), [['a', 'b', 'e', 'f'], 'bcde'], 'Spine', th=.0055, **kw))
    L.append(facets('se_low2', dict(a=(.028, 1.350, -.002), b=(.096, 1.335, -.002), c=(.142, 1.360, -.004), d=(.140, 1.240, .000), e=(.088, 1.225, .005), f=(.028, 1.225, .005)), [['a', 'b', 'e', 'f'], 'bcde'], 'Spine', th=.0055, **kw)); L = hd.mirror(L)
    for i in range(15):                                          # spine of machinery
        z = 1.245+.0318*i; s = 1+.18*sin(pi*i/14); p = on(np.array(0.), np.array(z), np.array(.004), True); n = _nrm(on(np.array(0.), np.array(z), np.array(.02), True)-p); M = hd.frame(p, n, (1, 0, 0)); M = M if (M.to_3x3()@Vector((0, 1, 0))).z > 0 else M@R(pi, 4, 'Z'); b = hd.Buf()
        hd._block(b, M, (.046*s, .0240, .020), 'gunp', .0035, (.70, .82)); hd._block(b, M@T((0, -.003, .0120)), (.0165*s, .0290, .0150), 'mechp', .0034, (.55, .60)); [hd._block(b, M@T((x*.0175*s, .002, .0070)), (.0080, .0150, .0100), 'gunq', .0018, (.7, .7)) for x in (-1, 1)]; [hd._cyl(b, M@T((x*.0175*s, .002, .0110)), .0028, .0032, 'trim', 12) for x in (-1, 1)]; L.append(b.make(f'se_spine{i}', 'Spine' if z < 1.36 else 'Chest', 35))
    for x in (-1, 1):
        q = np.linspace(1.225, 1.700, 9); o = hd.tube(f'se_spinehose{x}', [tuple(p) for p in on(np.full(9, x*.0270), q, np.full(9, .0045), True)], .0058, 'Chest', 'rubber', 12); w = hd.step(1.31, 1.40, co(o)[:, 2]); L.append(group(o, {'Spine': 1-w, 'Chest': w}))
    return L

# ------------------------------------------------------------------ collar, shoulder cloth, rope
def collar():
    L = []; C = hd.loft([(1.672, .150, .134, 0, .004), (1.705, .128, .124, 0, .004), (1.740, .114, .112, 0, .002), (1.780, .108, .102, 0, -.002), (1.815, .112, .100, 0, -.004)], (0, .004, 0), (0, .004, 1))
    # his left half, then mirrored: low front plate, high side plate, back plate
    F = hd.patch(C, hd.sides([(3, 1.744), (22, 1.752), (46, 1.760)], [(46, 1.760), (47, 1.715), (48, 1.684)], [(3, 1.690), (24, 1.688), (48, 1.684)], [(3, 1.744), (3, 1.716), (3, 1.690)])); L.append(hd.plate('eri_front', F, 'Chest', 'gunq', th=.0060, rim='step', rim_r=.0016, corner=.006, res=.0030, inner='gunq', cuts=dict(u=[.34, .70]))); L.append(hd.bolts('eri_front_bolts', F, [(.17, .5), (.52, .34), (.86, .5)], 'Chest', .0028, 'mechp'))
    F = hd.patch(C.lift(.0065), hd.sides([(40, 1.752), (62, 1.792), (104, 1.800)], [(104, 1.800), (106, 1.750), (108, 1.695)], [(44, 1.690), (76, 1.690), (108, 1.695)], [(40, 1.752), (41, 1.722), (44, 1.690)]), relief=[lambda u, v, P: .010*g(v, .0, .30)]); L.append(hd.plate('eri_side', F, 'Chest', 'gunq', th=.0060, rim='roll', rim_r=.0034, rim_mat='gunp', corner=.010, res=.0030, inner='gunq', cuts=dict(u=[.5]))); L.append(hd.rivets('eri_side_rivets', F, [(.12, .55), (.44, .16), (.56, .16), (.92, .16)], 'Chest', .0034, 'mechp', None))
    F = hd.patch(C.lift(.0020), hd.box(98, 180, 1.792, 1.690, top=lambda e: -.010*(e+1)/2)); L.append(hd.plate('eri_back', F, 'Chest', 'gunq', th=.0055, rim='roll', rim_r=.0030, rim_mat='gunp', edges='tb', corner=0, res=.0034, inner='gunq', cuts=dict(u=[.4])))
    # wool lining that stands a little over the plates
    s = hd.shell('eri_wool', C.lift(-.0085), 'Chest', 'woolk', (12, 180), (1.665, 1.808), lambda a, t: .0014*np.sin(a*.42+20*t)-.016*hd.step(1.74, 1.80, t)*hd.step(60, 20, a), .0036); s.modifiers.new('s', 'SOLIDIFY').thickness = .004; L.append(_bake(s))
    L = hd.mirror(L); b = hd.Buf(); p = C(np.array(0.), np.array(1.712)); M = hd.frame(p, (0, -1, .1)); hd._block(b, M, (.0150, .040, .0110), 'gunq', .002); hd._block(b, M@T((0, .004, .006)), (.0090, .014, .0070), 'mechp', .0015, (.8, .8)); hd._cyl(b, M@T((0, -.012, .004)), .0032, .0040, 'trim', 14); L.append(b.make('eri_lock', 'Chest', 35)); return L
def _bake(o):
    """applies the modifiers, keeps the weights"""
    d = bpy.context.evaluated_depsgraph_get(); d.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(d), preserve_all_data_layers=True, depsgraph=d); o.modifiers.clear(); o.data = me; return o
def folds(seed, n, a, t, w, h, slope):
    """soft creases on (angle, t): each one a curved line, steep on one side"""
    r = np.random.default_rng(seed); K = [(r.uniform(*a), r.uniform(*t), r.uniform(*slope)*r.choice((-1, 1)), r.uniform(.6, 1.4)*w, r.uniform(.5, 1.1)*h, r.uniform(.35, 1.), r.uniform(-1, 1)) for _ in range(n)]
    def f(A, Z):
        s = 0*A; T0 = (t[1]-t[0])
        for a0, t0, sl, ww, hh, ln, cv in K: q = (Z-t0)/T0; d = (np.mod(A-a0-sl*q-cv*18*q*q+180, 360)-180)/ww; s = s+hh*np.where(d > 0, np.exp(-np.abs(d)**1.5*2.4), np.exp(-np.abs(d)**1.6*.8))*np.exp(-(q/ln)**2*2.2)
        return s
    return f
def cloth():
    """wool on the shoulders and the short sleeves (his left side, mirrored). Weights: chest -> shoulder -> upper arm"""
    L = []; S = hd.loft([(.070, .112, .078, 0, .000), (.120, .116, .092, 0, .000), (.180, .115, .102, 0, .002), (.240, .116, .106, 0, .000), (.300, .112, .100, 0, -.006), (.345, .088, .078, 0, -.016), (.366, .050, .044, 0, -.024), (.376, .006, .006, 0, -.028)], (0, .010, 1.684), (1, .010, 1.684), (0, 0, 1))
    f = folds(8, 15, (-125, 125), (.12, .30), 10, .0100, (15, 80)); o = hd.shell('yoke_wool', S, 'Shoulder_L', 'woolk', (-150, 150), (.074, .375), lambda a, t: f(a, t)*(1-hd.step(.29, .35, t))-.003*(1-hd.step(.34, .37, t))+.0010*np.sin(t*60+a*.09), .0038); x = co(o)[:, 0]; w = hd.step(.12, .21, x); u = hd.step(.28, .36, x)*.6; group(o, {'Chest': 1-w, 'Shoulder_L': w*(1-u), 'UpperArm_L': w*u}); o.modifiers.new('s', 'SOLIDIFY').thickness = .0045; L.append(_bake(o))
    # sleeve: a wide tube round the upper arm, open at the bottom, with a turned hem
    A = V(SHO); d = V(ELB)-A; ln = np.linalg.norm(d); E = lambda k: (A+d*k/ln); rows_ = [(-.050, .066, .084), (.000, .084, .106), (.060, .090, .108), (.130, .088, .101), (.200, .089, .098), (.315, .094, .100)]; S2 = hd.loft([(t, rx, ry, -.004, 0) for t, rx, ry in rows_], tuple(A), tuple(V(ELB)))
    f2 = folds(11, 20, (0, 360), (.03, .25), 12, .0175, (20, 90)); f3 = folds(23, 16, (0, 360), (.15, .27), 9, .0110, (10, 60)); rg = np.random.default_rng(9); ha = np.linspace(0, 360, 58)+np.concatenate([[0], rg.uniform(-2, 2, 56), [0]]); hh_ = rg.uniform(-.004, .010, 58)+np.where(np.arange(58) % 2, .012, -.010)*rg.uniform(.4, 1.5, 58)+np.where(rg.random(58) < .14, -.026, 0.); hh_[-1] = hh_[0]; hem = lambda a: .008*np.sin(np.radians(a*2+40))+np.interp(np.mod(a, 360), ha, hh_)          # torn wool: teeth, notches and a few long rags
    def tube(a, t): k = np.clip((t+.05)/.354, 0, 1); return S2.f(a, t+hem(a)*k**7)
    T2 = hd.Surf(tube, .5, .001, lambda a, t: A+(t*0)[..., None]+t[..., None]*(d/ln), (20, .1)); h = lambda a, t: f2(a, t)*hd.step(-.03, .04, t)+f3(a, t)*hd.step(.15, .22, t)-.010+.0020*np.sin(a*.9)*hd.step(.255, .30, t)+.0010*np.sin(a*.35+t*70)
    o = hd.shell('sleeve_wool', T2, 'UpperArm_L', 'woolk', (0, 360), (-.048, .304), h, .0030); c = co(o); k = ((c-A)@(d/ln)); w = hd.step(-.035, .075, k); group(o, {'Shoulder_L': 1-w, 'UpperArm_L': w}); o.modifiers.new('s', 'SOLIDIFY').thickness = .0050; L.append(_bake(o)); b = hd.Buf(); sf = T2.mod(h)
    for a in rg.uniform(0, 360, 46): a = np.array(a); p0, p1 = sf(a, np.array(.288)), sf(a, np.array(.303)); n = T2.n(a, np.array(.27)); l = rg.uniform(.012, .036); d1 = _nrm(p1-p0); w_ = rg.normal(0, .005, 3); hd._sweep(b, hd._dense([tuple(p0-n*.002), tuple(p1-n*.002), tuple(p1+d1*l*.5+w_*.5), tuple(p1+d1*l+w_)], .004), hd._circle(.0019, 6), 'woolk', None, np.linspace(1, .55, len(hd._dense([tuple(p0-n*.002), tuple(p1-n*.002), tuple(p1+d1*l*.5+w_*.5), tuple(p1+d1*l+w_)], .004))))
    L.append(b.make('sleeve_fray', 'UpperArm_L', 60)); return hd.mirror(L)

# ------------------------------------------------------------------ the sode, right shoulder only. t = metres down the ridge, a = -1 (front edge) .. 1 (back edge)
SB, SD, SN = V((-.314, .012, 1.830)), _nrm(V((-.140, 0, -.312))), None; SN = _nrm(V((SD[2], 0, -SD[0]))); AR, SL = radians(85), .318
def _sode(a, t):
    k = np.clip(t/SL, -.3, 1.2); D = .150+.034*k; W = .158+.014*k; f = a*AR*(.86+.14*np.clip(t/.16, 0, 1))-radians(11); c = np.cos(f); r = np.where(t < 0, -t, 0.)
    return SB+SD*(t+.012*k*(np.abs(a)**3))[..., None]+SN*(D*(np.sign(c)*np.abs(c)**.90-1)+.050*np.sin(np.clip(k, 0, 1.2)*pi/2*1.10)+.010*k*k-r*r*9)[..., None]+V((0, 1, 0))*(W*np.sin(f))[..., None]
SODE = hd.Surf(_sode, .004, .001, lambda a, t: SB+SD*t[..., None]-SN*.12, (.0, .1))
def sode():
    L = []; rng = np.random.default_rng(4); nr, n = 5, 18; H = (SL-.006)/nr; bn = lambda i: 'Sode_R' if i < 2 else 'SodeLow_R'
    # backing boards of black leather, one per bone, overlapping
    for i, (t0, t1, h) in enumerate(((-.004, .150, -.0070), (.130, SL-.010, -.0200))): F = hd.patch(SODE.lift(h), lambda u, v, t0=t0, t1=t1: np.stack([-.965+1.93*u, t0+(t1-t0)*v], -1)); L.append(hd.plate(f'sode_board{i}', F, 'SodeLow_R' if i else 'Sode_R', 'lamek', th=.0040, rim='plain', corner=.004, res=.005, inner='leather'))
    even = np.linspace(-1, 1, n+1)
    for i in range(nr):
        t0 = .006+H*i; b = hd.Buf(); edge = even.copy(); edge[1:-1] += (.030 if i % 2 else -.022)+rng.normal(0, .008, n-1); last = i == nr-1; top_ = t0-.008; end = t0+H+(.006 if last else .010)
        for k in range(n):
            a0, a1 = edge[k]+.0032, edge[k+1]-.0032; j = rng.normal(0, 1, 4); e = end+j[0]*.0020; q = np.linspace(0, 1, 7); am = (a0+a1)/2; ts = top_+(e-top_)*q; tilt = j[1]*.0008; flare = (.0150 if last else .0115)*q**1.6-.0045; Ln = abs(a1-a0)
            ac = am+j[2]*.0010*(q-.5); P = SODE(ac, ts); N = SODE.n(ac, ts); P = P+N*(flare+tilt+(k % 2)*.0013)[:, None]; w = np.linalg.norm(SODE(np.array(a1), np.array(t0+H/2))-SODE(np.array(a0), np.array(t0+H/2)))/2; th = .0040; c = .0011
            hd._sweep(b, P, [(-w, -th/2), (-w, th/2-c), (-w+c, th/2), (-w*.5, th/2+.0009), (w*.5, th/2+.0009), (w-c, th/2), (w, th/2-c), (w, -th/2)][::-1], 'lamer' if last else 'lamew' if rng.random() < .80 else 'lamed', N)
        o = b.make(f'sode_row{i}', bn(i), 30); L.append(o)
        # the red cord in front of the lames, held by little staples
        tc = t0+H*(.18 if i else .30); q = np.linspace(-.985, .985, 120); lift = np.interp(tc, [top_, end], [0, 1])**1.6*.0115-.0045+.0050; P = SODE(q, tc+.0006*np.sin(q*21+i)); N = SODE.n(q, tc+0*q); b = hd.Buf(); seg = np.sin(np.pi*np.mod((q+1)/2*n, 1))**2; ribbon(b, P+N*(lift+.0005*seg)[:, None], N, .0175 if i else .0110, .0032, 'band'); L.append(b.make(f'sode_cord{i}', bn(i), 40)); b = hd.Buf()
        for k in range(1, n) if i else ():
            if (k+i) % 2 and k not in (1, n-1): continue
            M = SODE.frame(edge[k], tc+.001, rng.normal(0, 5), lift+.0030); hd._block(b, M, (.0066, .0250, .0040), 'gunq', .0010); [hd._cyl(b, M@T((0, s*.0104, .0008)), .0019, .0020, 'trim', 10) for s in (-1, 1)]
            for s in (-1, 1): M2 = SODE.frame(edge[k], tc+s*.0155, 0, lift+.0012); hd._ring(b, M2, .0042, .0023, .0022, 'mechp', 14)
        if i: L.append(b.make(f'sode_clip{i}', bn(i), 35))
        else:
            for k in range(1, n, 2): M = SODE.frame(edge[k], tc, 0, lift+.0025); hd._block(b, M, (.0050, .0170, .0034), 'gunq', .0009)
            L.append(b.make('sode_clip0', bn(0), 35))
        # metal binding of the front and the back edge
        b = hd.Buf(); q = np.linspace(0, 1, 12)
        for s in (-1, 1): ts = top_+(end-top_)*q; P = SODE(s*.996+0*q, ts); N = SODE.n(s*.996+0*q, ts); hd._sweep(b, P+N*((.0150 if last else .0115)*q**1.6-.0036)[:, None], [(-.0036, -.0036), (-.0036, .0026), (-.0026, .0036), (.0026, .0036), (.0036, .0026), (.0036, -.0036)][::-1], 'trim', N)
        L.append(b.make(f'sode_edge{i}', bn(i), 35))
    # lower binding and the rivets above it
    q = np.linspace(-1, 1, 90); te = .006+H*nr; P = SODE(q, te+0*q); N = SODE.n(q, te+0*q); b = hd.Buf(); hd._sweep(b, P+N*.0105, [(-.0040, -.0030), (-.0052, .0000), (-.0040, .0034), (.0030, .0036), (.0044, .0000), (.0030, -.0030)][::-1], 'hem', N); L.append(b.make('sode_bind', 'SodeLow_R', 35)); b = hd.Buf()
    for k in range(n): M = SODE.frame((edge[k]+edge[k+1])/2, te-.0135, 0, .0108); hd._lathe(b, [(.0044, -.002), (.0044, .0006), (.0036, .0012), (.0030, .0010), (.0026, .0026), (.0014, .0034), (0, .0035)], M, 'mechp', 14)
    L.append(b.make('sode_rivets', 'SodeLow_R', 40))
    # the thick rolled rim: leather roll in a metal lip, caps at its ends, a flap to the shoulder
    q = np.linspace(-1.03, 1.03, 100); P = SODE(q, -.010+0*q); N = SODE.n(q, 0*q); w = 1+.07*np.sin(q*31)*np.sin(q*13); b = hd.Buf(); hd._sweep(b, P+N*.0040, hd._circle(.0155, 18, 1, .92), 'lamew', N, w); hd._sweep(b, SODE(q, .0085+0*q)+N*.0070, [(-.0045, -.0040), (-.0045, .0030), (-.0030, .0045), (.0030, .0045), (.0045, .0030), (.0045, -.0040)][::-1], 'trim', N)
    for s in (0, -1): D = P[s]-P[s+1 if s == 0 else s-1]; hd._cyl(b, hd.frame(P[s]+N[s]*.0040, D), .0182, .0100, 'trim', 24, .0025, z0=-.0060)
    for k in (-.72, -.36, 0, .36, .72): c = SODE(np.array(k), np.array(-.010))+SODE.n(np.array(k), np.array(0.))*.004; d = SODE(np.array(k+.02), np.array(-.01))-SODE(np.array(k-.02), np.array(-.01)); hd._ring(b, hd.frame(c, d), .0175, .0145, .0085, 'mechp', 24, .0010, z0=-.0042)
    L.append(b.make('sode_rim', 'Sode_R', 40))
    # top plate from the rim over the shoulder cap; its inner end lies in the cloth and comes up when the arm rises
    q = np.linspace(-.80, .80, 9); P0 = SODE(q, -.010+0*q)+SODE.n(q, 0*q)*-.002; tgt = np.stack([np.full(9, -.232), .012+(P0[:, 1]-.012)*.60, 1.760-.020*np.abs(q)**2-.030*np.abs(q)**4], -1); G = [P0*(1-k)+tgt*k+V((0, 0, .020*sin(pi*k))) for k in (0, .33, .66, 1.)]
    F = hd.patch(hd.net(G, (-.27, 0, 1.6))); L.append(hd.plate('sode_flap', F, 'Sode_R', 'lamed', th=.0050, rim='roll', rim_r=.0032, corner=.012, res=.0040, inner='leather')); return L
def ropes():
    """dark red rope over his right shoulder, tied at the collar; the metal link that hangs down beside the breast"""
    L = []; k = V((-.142, -.128, 1.716))
    for i, (o, r) in enumerate(((0., .0088), (.0195, .0082))): L.append(rope(f'rope_sho{i}', [tuple(k+V((-.004, .004, .002))), (-.160-o*.5, -.112, 1.752), (-.186-o, -.070, 1.795), (-.202-o, -.012, 1.818), (-.202-o, .060, 1.808), (-.182-o, .114, 1.768), (-.150-o, .150, 1.712), (-.118-o*.6, .163, 1.665), (-.104-o*.6, .134, 1.632)], r, 'Shoulder_R', 3, mats=('silkrope',))); L.append(rope(f'rope_col{i}', [tuple(k), (-.116, -.128, 1.728-i*.009), (-.080, -.137, 1.717-i*.009), (-.040, -.138, 1.702-i*.006)], .0052, 'Chest', 3, mats=('silkrope',)))
    W = lambda x, y, z: tuple(k+V((x, y, z))); L.append(rope('rope_knot', [W(-.016, .004, .012), W(-.004, -.014, .016), W(.014, -.012, .004), W(.012, -.002, -.014), W(-.006, -.014, -.016), W(-.020, -.008, -.004), W(-.010, -.020, .008), W(.008, -.022, .000), W(.004, -.014, -.018)], .0074, 'Chest', 3, mats=('silkrope',)))
    for i, s in enumerate((-1, 1)): L.append(rope(f'rope_end{i}', [W(s*.004, -.010, -.010), W(s*.010, -.020, -.030), W(s*.013-.002, -.022, -.046)], .0056, 'Chest', 3, mats=('silkrope',)))
    b = hd.Buf(); P = [(-.182, -.108, 1.735), (-.194, -.118, 1.700), (-.202, -.116, 1.655), (-.210, -.104, 1.600)]; D = hd._dense(P, .006); N = np.repeat([_nrm(V((-.45, -1, .1)))], len(D), 0); hd._sweep(b, D, [(-.0085, -.003), (-.0085, .002), (-.007, .004), (.007, .004), (.0085, .002), (.0085, -.003)][::-1], 'gunq', N)
    for s in (-1, 1): hd._sweep(b, D[2:-1]+np.cross(N[0], _nrm(D[-1]-D[0]))*s*.0095+N[0]*.003, hd._circle(.0036, 10), 'gunq')
    for q, m, sz in ((.06, 'gunq', .030), (.34, 'trim', .017), (.50, 'trim', .015), (.66, 'trim', .017), (.95, 'gunq', .022)): j = int(q*(len(D)-1)); hd._block(b, hd.frame(D[j], N[j], (1, 0, 0)), (sz, sz*.55 if m == 'gunq' else .0095, .0125), m, .0022, (.84, .84))
    L.append(b.make('link_right', 'Chest', 35)); return L
def build():
    hd.part('bushi'); bpy.context.view_layer.update(); return cuirass()+core()+flanks()+back()+collar()+cloth()+sode()+ropes()
if __name__ == '__main__' and 'preview' in sys.argv:
    import time, undersuit; t = time.time(); hd.reset(); hd.part('undersuit'); U = [undersuit.skin()]; hd.part('bushi'); O = build(); print('build', round(time.time()-t)); hd.stats(O); VW = dict(front=((-.06, 0, 1.52), 2.1, 0, 2), quarter=((-.06, 0, 1.52), 2.1, -38, 8), sode=((-.36, 0, 1.64), 1.45, -40, 8), side=((-.1, 0, 1.52), 2.1, -90, 5), back=((0, 0, 1.52), 2.1, 180, 8), left=((0, 0, 1.52), 2.1, 60, 5), core=((0, -.1, 1.54), .95, -8, 3), top=((-.1, 0, 1.55), 2.4, -15, 50))
    k = [a for a in sys.argv if a in VW] or ['front', 'quarter', 'side', 'back']; hd.render('bushi_'+('_'.join(k) if len(k) < 4 else 'all')+'.png', U+O, [VW[a] for a in k], 800, 800, 48)
