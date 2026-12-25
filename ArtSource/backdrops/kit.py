"""Shared kit for the portrait backdrops: shapes, worn materials, lights, haze, camera, render and grade.
Axes: x right, y into the picture, z up, metres. The live model stands at about (0, 0, 0)."""
import bpy, bmesh, math, os, random, sys
import numpy as np
from mathutils import Vector, Matrix, Euler, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import png

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(os.path.dirname(HERE), "out")
R = random.Random(1)
_mesh = {}; _mat = {}

def reset(seed=1):
    bpy.ops.wm.read_factory_settings(use_empty=True); _mesh.clear(); _mat.clear(); R.seed(seed)
    w = bpy.data.worlds.new("W"); bpy.context.scene.world = w; world((0, 0, 0), 0)

def world(color, strength):
    w = bpy.context.scene.world; w.use_nodes = True
    b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (*color, 1); b.inputs[1].default_value = strength

# ---------------------------------------------------------------- materials
class Nodes:
    def __init__(s, m): m.use_nodes = True; s.t = m.node_tree; s.t.nodes.clear()
    def __call__(s, kind, _out=0, _set=None, **inp):
        n = s.t.nodes.new(kind)
        for k, v in (_set or {}).items(): setattr(n, k, v)
        for k, v in inp.items():
            i = n.inputs[int(k[1:])] if k[0] == "i" and k[1:].isdigit() else n.inputs[k.replace("_", " ")]
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, i)
            elif v is not None: i.default_value = v
        return n.outputs[_out]
    def math(s, op, a, b=0., c=0.): return s("ShaderNodeMath", _set={"operation": op}, i0=a, i1=b, i2=c)
    def ramp(s, x, a, b, lo=0., hi=1.): return s("ShaderNodeMapRange", _set={"interpolation_type": "SMOOTHSTEP"}, i0=x, i1=a, i2=b, i3=lo, i4=hi)
    def mix(s, f, a, b):
        n = s.t.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"
        for k, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, n.inputs[k])
            else: n.inputs[k].default_value = v if k == 0 else (*v[:3], 1)
        return n.outputs[2]
    def noise(s, p, scale, detail=5, stretch=(1, 1, 1), rough=.6):
        q = s("ShaderNodeVectorMath", _set={"operation": "MULTIPLY"}, i0=p, i1=stretch)
        return s("ShaderNodeTexNoise", Vector=q, Scale=scale, Detail=detail, Roughness=rough)
    def out(s, surf, vol=None):
        o = s.t.nodes.new("ShaderNodeOutputMaterial")
        if surf: s.t.links.new(surf, o.inputs[0])
        if vol: s.t.links.new(vol, o.inputs[1])

def paint(name, color, rough=.5, metal=.6, wear=.5, grime=.6, bare=(.32, .33, .34), dust=.25, scale=1., rust=0., bump=.25):
    """painted or bare metal, stone, concrete: worn edges, run-down streaks, dirt in patches, dust on top faces"""
    if name in _mat: return _mat[name]
    m = _mat[name] = bpy.data.materials.new(name); N = Nodes(m)
    g = N.t.nodes.new("ShaderNodeNewGeometry"); P, nor = g.outputs[0], g.outputs[1]
    rnd = N("ShaderNodeObjectInfo", 5)
    big = N.noise(P, .9 * scale, 6); fine = N.noise(P, 14 * scale, 6); run = N.noise(P, 5 * scale, 4, (1, 1, .09))
    c = N.mix(N.ramp(big, .3, .7), [x * .62 for x in color], [min(1, x * 1.35) for x in color])
    c = N.mix(N.math("MULTIPLY", rnd, .35), c, [x * .55 for x in color])
    if rust: c = N.mix(N.math("MULTIPLY", N.ramp(N.math("ADD", big, N.math("MULTIPLY", run, .6)), .72, .95), rust), c, (.11, .045, .02))
    up = N.ramp(N("ShaderNodeSeparateXYZ", 2, i0=nor), .6, .98)
    c = N.mix(N.math("MULTIPLY", N.math("MULTIPLY", N.ramp(run, .5, .75), N.math("SUBTRACT", 1., N.math("MULTIPLY", up, .75))), grime * .7), c, [x * .22 for x in color])
    bev = N("ShaderNodeBevel", _set={"samples": 4}, Radius=.022)
    dot = N("ShaderNodeVectorMath", 1, _set={"operation": "DOT_PRODUCT"}, i0=bev, i1=nor)
    edge = N.math("MULTIPLY", N.ramp(N.math("ADD", N.math("SUBTRACT", 1., dot), N.math("MULTIPLY", N.math("SUBTRACT", fine, .5), .12)), .03, .13), wear)
    c = N.mix(edge, c, bare)
    c = N.mix(N.math("MULTIPLY", N.math("MULTIPLY", up, N.ramp(big, .35, .65)), dust), c, (.16, .155, .15))
    ro = N.math("ADD", rough, N.math("MULTIPLY", N.math("SUBTRACT", N.math("ADD", big, fine), 1.), .55))
    ro = N("ShaderNodeClamp", i0=N.math("SUBTRACT", ro, N.math("MULTIPLY", edge, .15)), i1=.12, i2=1.)
    me = N.math("MAXIMUM", metal, N.math("MULTIPLY", edge, .9))
    b = N("ShaderNodeBump", Strength=bump, Distance=.02, Height=N.math("ADD", fine, N.math("MULTIPLY", big, 1.5)))
    N.out(N("ShaderNodeBsdfPrincipled", Base_Color=c, Roughness=ro, Metallic=me, Normal=b))
    return m

def steel(): return paint("steel", (.075, .08, .088), .42, .85)
def dark(): return paint("dark", (.028, .031, .035), .5, .7)
def plate(): return paint("plate", (.12, .128, .137), .5, .55, wear=.7)
def rubber(): return paint("rubber", (.012, .012, .013), .65, 0, wear=.1, dust=.15)
def concrete(): return paint("concrete", (.11, .112, .115), .8, 0, wear=.35, bare=(.2, .2, .2), bump=.5)
def stone(): return paint("stone", (.062, .062, .066), .72, 0, wear=.4, bare=(.14, .14, .14), bump=.6)

def rock(name="rock", color=(.07, .072, .078), wet=.35, bump=.75):
    if name in _mat: return _mat[name]
    m = _mat[name] = bpy.data.materials.new(name); N = Nodes(m)
    g = N.t.nodes.new("ShaderNodeNewGeometry"); P = g.outputs[0]
    a = N.noise(P, .8, 7); b = N.noise(P, 5, 8, (1, 1, 1.6), .65); v = N("ShaderNodeTexVoronoi", _set={"feature": "DISTANCE_TO_EDGE"}, Vector=N("ShaderNodeVectorMath", _set={"operation": "ADD"}, i0=P, i1=N("ShaderNodeTexNoise", 1, Vector=P, Scale=1.3, Detail=6)), Scale=.9)
    c = N.mix(N.ramp(a, .3, .7), [x * .45 for x in color], [x * 1.5 for x in color]); c = N.mix(N.ramp(v, .0, .035, .55, 0), c, [x * .2 for x in color])
    pt = N.ramp(g.outputs[7], .47, .56); c = N.mix(N.math("MULTIPLY", pt, .5), c, [min(1, x * 2.6) for x in color])
    h = N.math("ADD", N.math("MULTIPLY", a, 2.), N.math("ADD", b, N.ramp(v, 0, .06, 0, .3)))
    N.out(N("ShaderNodeBsdfPrincipled", Base_Color=c, Roughness=N.ramp(b, .3, .7, wet, .9), Normal=N("ShaderNodeBump", Strength=bump, Distance=.08, Height=h)))
    return m

def glow(color, strength, name=None):
    k = name or f"glow{color}{strength}"
    if k in _mat: return _mat[k]
    m = _mat[k] = bpy.data.materials.new("glow"); N = Nodes(m); N.out(N("ShaderNodeEmission", Color=(*color, 1), Strength=strength)); return m

def cloth(color, name="cloth"):
    if name in _mat: return _mat[name]
    m = _mat[name] = bpy.data.materials.new(name); N = Nodes(m); P = N("ShaderNodeNewGeometry", 0)
    a = N.noise(P, 1.6, 7); w = N.noise(P, 90, 2, (1, 1, .3))
    c = N.mix(N.ramp(a, .3, .7), [x * .35 for x in color], color)
    d = N("ShaderNodeBsdfPrincipled", Base_Color=c, Roughness=.95, Normal=N("ShaderNodeBump", Strength=.3, Distance=.004, Height=w))
    N.out(N("ShaderNodeMixShader", i0=.25, i1=d, i2=N("ShaderNodeBsdfTranslucent", Color=c))); return m

def crystal(color, strength, name="crystal", deep=.12):
    """raw mineral: glossy facets, light from within that is stronger near the root, cloudy veins, pale edges"""
    if name in _mat: return _mat[name]
    m = _mat[name] = bpy.data.materials.new(name); N = Nodes(m)
    tc = N.t.nodes.new("ShaderNodeTexCoord"); O = tc.outputs[3]; g = N.t.nodes.new("ShaderNodeNewGeometry")
    v = N.noise(O, 2.2, 6, (1, 1, .35)); f = N.noise(O, 7, 5, (1, 1, .2))
    z = N("ShaderNodeSeparateXYZ", 2, i0=tc.outputs[0])
    root = N.ramp(z, 0., .95, 1., .22); lw = N("ShaderNodeLayerWeight", 1, Blend=.45); core = N.math("SUBTRACT", 1.15, lw)
    e = N.math("MULTIPLY", N.math("MULTIPLY", root, core), N.math("ADD", .25, N.math("MULTIPLY", N.ramp(v, .35, .7), 1.1)))
    e = N.math("MULTIPLY", e, N.ramp(f, .25, .6, .5, 1.15))
    fac = N("ShaderNodeVectorMath", 1, _set={"operation": "DOT_PRODUCT"}, i0=g.outputs[3], i1=(5.3, 3.7, 2.9))      # every flat facet gets its own brightness
    e = N.math("MULTIPLY", e, N.ramp(N.math("SINE", N.math("MULTIPLY", fac, 2.)), -.8, .9, .16, 1.5))
    bev = N("ShaderNodeBevel", _set={"samples": 4}, Radius=.03)
    ed = N.ramp(N.math("SUBTRACT", 1., N("ShaderNodeVectorMath", 1, _set={"operation": "DOT_PRODUCT"}, i0=bev, i1=g.outputs[1])), .01, .1)
    e = N.math("ADD", e, N.math("MULTIPLY", ed, .4))
    pale = [min(1, x * .6 + .35) for x in color]
    N.out(N("ShaderNodeBsdfPrincipled", Base_Color=(*[x * deep for x in color], 1), Roughness=N.ramp(f, .3, .7, .12, .4), Coat_Weight=.5, Coat_Roughness=.1,
            Emission_Color=N.mix(N.ramp(e, .4, 1.5), color, pale), Emission_Strength=N.math("MULTIPLY", e, strength),
            Normal=N("ShaderNodeBump", Strength=.25, Distance=.03, Height=v)))
    return m

# ---------------------------------------------------------------- shapes
def _finish(me, smooth=True, angle=35):
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(angle))
    me.update(); return me

def place(me, mat, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), parent=None):
    o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    if mat:
        if not me.materials: me.materials.append(None)
        o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = mat
    o.parent = parent or _group[-1]; return o

_group = [None]
class group:
    """with group(loc, rot): everything made inside moves together"""
    def __init__(s, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.): s.a = loc, rot, scale
    def __enter__(s):
        e = bpy.data.objects.new("g", None); bpy.context.scene.collection.objects.link(e)
        e.location = s.a[0]; e.rotation_euler = [math.radians(x) for x in s.a[1]]; e.scale = (s.a[2],) * 3 if isinstance(s.a[2], (int, float)) else s.a[2]
        e.parent = _group[-1]; _group.append(e); return e
    def __exit__(s, *_): _group.pop()

def _cached(key, make):
    if key not in _mesh: _mesh[key] = make()
    return _mesh[key]

def _bm(bm, name, bevel=0., angle=35):
    if bevel:
        es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .5]
        bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=2, affect="EDGES", profile=.6, clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return _finish(me, angle=angle)

def box(size, loc, mat, rot=(0, 0, 0), bevel=.012, taper=1.):
    def mk():
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            k = taper if v.co.z > 0 else 1; v.co = Vector((v.co.x * size[0] * k, v.co.y * size[1] * k, v.co.z * size[2]))
        return _bm(bm, "box", min(bevel, min(size) * .3))
    return place(_cached(("box", tuple(size), bevel, taper), mk), mat, loc, rot)

AX = {"Z": (0, 0, 0), "X": (0, 90, 0), "Y": (90, 0, 0)}
def _axis(axis, rot): return rot if axis == "Z" else [math.degrees(a) for a in (Euler([math.radians(a) for a in rot]).to_matrix() @ Euler([math.radians(a) for a in AX[axis]]).to_matrix()).to_euler()]

def cyl(r, depth, loc, mat, axis="Z", rot=(0, 0, 0), r2=None, verts=32, bevel=.01):
    def mk():
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r if r2 is None else r2, depth=depth)
        return _bm(bm, "cyl", min(bevel, r * .2, depth * .2))
    return place(_cached(("cyl", r, depth, r2, verts, bevel), mk), mat, loc, _axis(axis, rot))

def prism(pts, depth, loc, mat, axis="Y", rot=(0, 0, 0), bevel=.015):
    """outline extruded along axis; pts are (x,z) for Y, (y,z) for X, (x,y) for Z"""
    def mk():
        bm = bmesh.new(); co = {"Y": lambda a, b, d: (a, d, b), "X": lambda a, b, d: (d, a, b), "Z": lambda a, b, d: (a, b, d)}[axis]
        f = [[bm.verts.new(co(a, b, d)) for a, b in pts] for d in (-depth / 2, depth / 2)]
        bm.faces.new(f[0]); bm.faces.new(f[1][::-1]); n = len(pts)
        for i in range(n): bm.faces.new((f[0][i], f[1][i], f[1][(i + 1) % n], f[0][(i + 1) % n]))
        return _bm(bm, "prism", bevel)
    return place(_cached(("prism", tuple(map(tuple, pts)), depth, axis, bevel), mk), mat, loc, rot)

def band(inner, outer, depth, loc, mat, closed=True, rot=(0, 0, 0), bevel=.015):
    """frame between two outlines of equal length in the xz plane, extruded along y (ribs, arches, rings)"""
    def mk():
        bm = bmesh.new(); n = len(inner)
        v = [[bm.verts.new((x, d, z)) for x, z in o] for d in (-depth / 2, depth / 2) for o in (inner, outer)]
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            for a, b in ((0, 1), (1, 3), (3, 2), (2, 0)): bm.faces.new((v[a][i], v[a][j], v[b][j], v[b][i]))
        if not closed:
            for i in (0, n - 1): bm.faces.new((v[0][i], v[1][i], v[3][i], v[2][i]))
        return _bm(bm, "band", bevel)
    return place(_cached(("band", tuple(map(tuple, inner)), tuple(map(tuple, outer)), depth, closed, bevel), mk), mat, loc, rot)

def circle(r, n=64, a0=0, a1=360): k = n if a1 - a0 >= 360 else n - 1; return [(r * math.cos(math.radians(a0 + (a1 - a0) * i / k)), r * math.sin(math.radians(a0 + (a1 - a0) * i / k))) for i in range(n)]
def ring(r1, r2, depth, loc, mat, rot=(0, 0, 0), n=64, bevel=.015, arc=None): return band(circle(r1, n, *(arc or (0, 360))), circle(r2, n, *(arc or (0, 360))), depth, loc, mat, arc is None, rot, bevel)

def tube(pts, r, mat, res=6):
    cu = bpy.data.curves.new("tube", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.resolution_u = res; cu.use_fill_caps = True
    s = cu.splines.new("NURBS"); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    s.use_endpoint_u = True; s.order_u = min(4, len(pts)); o = bpy.data.objects.new("tube", cu); bpy.context.scene.collection.objects.link(o)
    cu.materials.append(mat); o.parent = _group[-1]; return o

def sag(a, b, drop, r, mat, n=9):
    """cable that hangs between two points"""
    a, b = Vector(a), Vector(b); return tube([a.lerp(b, i / (n - 1)) - Vector((0, 0, drop * 4 * (i / (n - 1)) * (1 - i / (n - 1)))) for i in range(n)], r, mat)

def chain(pts, size, mat):
    """real links along a polyline"""
    def mk():
        bm = bmesh.new(); S, T = 20, 8; w, l, t = .5, .85, .17; vs = []
        for i in range(S):
            a = 2 * math.pi * i / S; c = Vector((w * .62 * math.cos(a), 0, w * .62 * math.sin(a) + math.copysign(l - w * .62, math.sin(a)) * (1 if abs(math.sin(a)) > .01 else 0)))
            n = Vector((math.cos(a), 0, math.sin(a))); vs.append([bm.verts.new(c + n * t * math.cos(2 * math.pi * j / T) + Vector((0, t * math.sin(2 * math.pi * j / T), 0))) for j in range(T)])
        for i in range(S):
            for j in range(T): bm.faces.new((vs[i][j], vs[(i + 1) % S][j], vs[(i + 1) % S][(j + 1) % T], vs[i][(j + 1) % T]))
        return _bm(bm, "link", angle=180)
    me = _cached(("link",), mk); step = size * 1.25; P = [Vector(p) for p in pts]; k = 0; left = 0.
    for a, b in zip(P, P[1:]):
        d = b - a; L = d.length; t = left
        while t < L:
            q = d.to_track_quat("Z", "Y") @ Euler((0, 0, math.pi / 2 * (k % 2) + .15)).to_quaternion(); o = place(me, mat, a + d * (t / L), (0, 0, 0), size); o.rotation_euler = q.to_euler(); k += 1; t += step
        left = t - L

def hang(a, b, drop, n=14): a, b = Vector(a), Vector(b); return [a.lerp(b, i / n) - Vector((0, 0, drop * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]

def fbm(p, o=5): return noise.fractal(p, 1., 2.1, o)

def sheet(f, nu, nv, mat, smooth=True, name="sheet"):
    """surface from f(u, v) with u, v in 0..1"""
    v = [f(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]; w = nu + 1
    q = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(nv) for i in range(nu)]
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v], [], q); return place(_finish(me, smooth, 180), mat)

def boulder(r, loc, mat, seed=0, squash=(1, 1, .8), sub=4, rough=.16):
    def mk():
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); o = Vector((seed * 7.3, seed * 3.1, 0))
        for v in bm.verts:
            d = v.co.normalized(); cut = 1.
            for k in range(18):
                h = 1 - (2 * k + 1) / 18; w = k * 2.4 + seed * 1.9 + .5 * math.sin(k * 7 + seed); n = Vector((math.cos(w) * (1 - h * h) ** .5, math.sin(w) * (1 - h * h) ** .5, h)); q = d.dot(n)
                if q > .3: cut = min(cut, (.70 + .14 * math.sin(k * 5.1 + seed)) / q)
            v.co = d * (cut * (1 + rough * fbm(d * 1.6 + o, 6) * .5))
        return _bm(bm, "rock", angle=24)
    return place(_cached(("rock", seed, sub, rough), mk), mat, loc, (R.uniform(0, 20), 0, R.uniform(0, 360)), [r * s for s in squash])

def shard(r, h, loc, rot, mat, seed=0, sides=6):
    """one raw crystal with uneven sides and a slanted point; its generated z runs root to tip"""
    def mk():
        q = random.Random(seed); bm = bmesh.new(); A = [i * 2 * math.pi / sides + q.uniform(-.22, .22) for i in range(sides)]; k = [q.uniform(.8, 1.15) for _ in A]
        lv = [(0, .82), (h * .35, 1.), (h * q.uniform(.68, .78), .86)]; top = Vector((q.uniform(-.25, .25) * r, q.uniform(-.25, .25) * r, h)); cut = [q.uniform(-.1, .12) * h for _ in A]
        rows = [[bm.verts.new((r * s * k[i] * math.cos(a), r * s * k[i] * math.sin(a), z + (cut[i] if z > h * .5 else 0))) for i, a in enumerate(A)] for z, s in lv]
        for a, b in zip(rows, rows[1:]):
            for i in range(sides): bm.faces.new((a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i]))
        t = bm.verts.new(top)
        for i in range(sides): bm.faces.new((rows[-1][i], rows[-1][(i + 1) % sides], t))
        bm.faces.new(rows[0][::-1]); return _bm(bm, "shard", r * .035, angle=12)
    return place(_cached(("shard", seed, r, h, sides), mk), mat, loc, rot)

def cluster(loc, size, mat, seed=0, n=7, lean=(0, 0), spread=34):
    q = random.Random(seed)
    with group(loc, (lean[0], lean[1], q.uniform(0, 360) if lean == (0, 0) else 0)):
        for i in range(n):
            k = 1 if i == 0 else q.uniform(.3, .75); a = q.uniform(0, 6.283) + i * 2.4; d = 0 if i == 0 else size * q.uniform(.16, .34); t = 0 if i == 0 else spread * q.uniform(.5, 1.1)
            shard(size * .17 * (k * .6 + .4), size * k, (d * math.cos(a), d * math.sin(a), -size * .08), (-t * math.sin(a), t * math.cos(a), q.uniform(0, 90)), mat, seed * 50 + i)

# ---------------------------------------------------------------- light, haze, camera
def _light(kind, loc, color, power, target=None, **kw):
    l = bpy.data.lights.new(kind, kind); l.color = color; l.energy = power
    for k, v in kw.items(): setattr(l, k, v)
    o = bpy.data.objects.new(kind, l); bpy.context.scene.collection.objects.link(o); o.location = loc; o.parent = _group[-1]
    if target: o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False; return o
def area(loc, target, size, color, power, size_y=None): return _light("AREA", loc, color, power, target, size=size, size_y=size_y or size, shape="RECTANGLE")
def spot(loc, target, angle, color, power, blend=.3, radius=.05): return _light("SPOT", loc, color, power, target, spot_size=math.radians(angle), spot_blend=blend, shadow_soft_size=radius)
def point(loc, color, power, radius=.1): return _light("POINT", loc, color, power, shadow_soft_size=radius)
def sun(direction, color, power, angle=2.): return _light("SUN", (0, 0, 0), color, power, direction, angle=math.radians(angle))

def haze(density, lo, hi, color=(1, 1, 1), aniso=.35, falloff=None):
    """even haze in a box; falloff=(z0, z1) thins it out with height"""
    m = bpy.data.materials.new("haze"); N = Nodes(m); d = density
    if falloff: d = N.math("MULTIPLY", N.ramp(N("ShaderNodeSeparateXYZ", 2, i0=N("ShaderNodeNewGeometry", 0)), falloff[0], falloff[1], 1, .08), density)
    N.out(None, N("ShaderNodeVolumeScatter", Color=(*color, 1), Density=d, Anisotropy=aniso))
    lo, hi = Vector(lo), Vector(hi); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); me = bpy.data.meshes.new("haze"); bm.to_mesh(me); bm.free()
    o = place(me, m, (lo + hi) / 2, scale=tuple(hi - lo)); return o

def camera(loc, target, lens=34, focus=3., blur=.016):
    """blur = diameter of the blur disc of a far point as a part of the picture width"""
    c = bpy.data.cameras.new("cam"); o = bpy.data.objects.new("cam", c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o
    o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); c.lens = lens; c.sensor_width = 36; c.clip_start = .05; c.clip_end = 2000
    f = lens / 1000; c.dof.use_dof = True; c.dof.focus_distance = focus; c.dof.aperture_fstop = f * f / (blur * .036 * (focus - f)); c.dof.aperture_blades = 7; return o

def stand(blur=.019, focus=11.2):
    """the camera of the live portrait: something that stands at (0, 0, 0) is seen with exactly this view (24 degrees, 12.5 m away, 2.9 m high, 7 degrees down)"""
    o = camera((0, -12.5, 2.9), (0, 0, 0), 18 / math.tan(math.radians(12)), focus, blur); o.rotation_euler = (math.radians(83), 0, 0); return o

def pool(color=(1, .97, .92), power=2600, at=(0, 0, 0), wide=40, frm=(-3.2, -4.2, 9.)):
    """soft light on the floor around the model, from above and the front left"""
    return spot(tuple(a + b for a, b in zip(at, frm)), at, wide, color, power, 1., .9)

def deck(name, color, rough=.72, crack=.5, stain=.6, scale=1., speck=.5, tone=.4, metal=0.):
    """worn ground slab: stains, fine grain, scuffs, hair cracks, every slab a little different; never mirrors"""
    if name in _mat: return _mat[name]
    m = _mat[name] = bpy.data.materials.new(name); N = Nodes(m); g = N.t.nodes.new("ShaderNodeNewGeometry"); P, nor = g.outputs[0], g.outputs[1]
    big = N.noise(P, .55 * scale, 7); mid = N.noise(P, 2.6 * scale, 8, rough=.68); fine = N.noise(P, 34 * scale, 4); scr = N.noise(P, 6 * scale, 5, (1, .06, 1))
    c = N.mix(N.ramp(mid, .3, .7), [x * .62 for x in color], [x * 1.4 for x in color]); c = N.mix(N.math("MULTIPLY", N("ShaderNodeObjectInfo", 5), tone), c, [x * .5 for x in color])
    c = N.mix(N.math("MULTIPLY", N.ramp(big, .48, .68), stain), c, [x * .3 for x in color]); c = N.mix(N.math("MULTIPLY", N.ramp(fine, .56, .72), speck * .5), c, [min(1, x * 2.1) for x in color])
    c = N.mix(N.math("MULTIPLY", N.ramp(scr, .6, .74), .12), c, [min(1, x * 1.9) for x in color])
    w = N("ShaderNodeVectorMath", _set={"operation": "ADD"}, i0=P, i1=N("ShaderNodeVectorMath", _set={"operation": "SCALE"}, i0=N("ShaderNodeTexNoise", 1, Vector=P, Scale=1.6, Detail=7), Scale=.8))
    v = N("ShaderNodeTexVoronoi", _set={"feature": "DISTANCE_TO_EDGE"}, Vector=w, Scale=.42); k = N.math("MULTIPLY", N.math("MULTIPLY", N.ramp(v, .002, .009, 1, 0), N.ramp(big, .42, .52)), crack)
    c = N.mix(k, c, [x * .12 for x in color])
    bev = N("ShaderNodeBevel", _set={"samples": 4}, Radius=.03); e = N.ramp(N.math("SUBTRACT", 1., N("ShaderNodeVectorMath", 1, _set={"operation": "DOT_PRODUCT"}, i0=bev, i1=nor)), .02, .16); c = N.mix(N.math("MULTIPLY", e, .5), c, [min(1, x * 2.) for x in color])
    h = N.math("SUBTRACT", N.math("ADD", N.math("MULTIPLY", fine, .35), mid), N.math("MULTIPLY", k, 1.2))
    N.out(N("ShaderNodeBsdfPrincipled", Base_Color=c, Metallic=metal, Roughness=N.ramp(N.math("ADD", big, N.math("MULTIPLY", mid, .5)), .55, 1., rough + .12, rough - .14), Normal=N("ShaderNodeBump", Strength=.45, Distance=.016, Height=h))); return m

def decal(name, color, cover=.85, rough=.8, wear=.5, scale=7., fx=0., fy=0., tread=0., blob=False):
    """thin layer on the ground with worn holes: paint, tyre marks, oil. fx, fy = soft edge as a part of the width / length"""
    if name in _mat: return _mat[name]
    m = _mat[name] = bpy.data.materials.new(name); N = Nodes(m); P = N("ShaderNodeNewGeometry", 0); G = N("ShaderNodeTexCoord", 0); X, Y = (N("ShaderNodeSeparateXYZ", i, i0=G) for i in (0, 1))
    a = N.math("ADD", N.math("MULTIPLY", N.noise(P, scale, 9, rough=.72), .7), N.math("MULTIPLY", N.noise(P, scale * .16, 4), .3)); al = N.ramp(a, wear * .6 + .14, wear * .6 + .24)
    dx, dy = (N.math("SUBTRACT", .5, N.math("ABSOLUTE", N.math("SUBTRACT", q, .5))) for q in (X, Y))
    if fx: al = N.math("MULTIPLY", al, N.ramp(dx, 0, fx))
    if fy: al = N.math("MULTIPLY", al, N.ramp(dy, 0, fy))
    if tread: al = N.math("MULTIPLY", al, N.ramp(N.math("SINE", N.math("MULTIPLY", N.math("ADD", N.math("MULTIPLY", Y, tread), N.math("MULTIPLY", dx, 1.6)), 6.283)), -.9, .9, .55, 1.))
    if blob: r = N("ShaderNodeVectorMath", 1, _set={"operation": "DISTANCE"}, i0=G, i1=(.5, .5, 0)); r = N.math("ADD", r, N.math("MULTIPLY", N.math("SUBTRACT", N.noise(P, 2.2, 6), .5), .5)); al = N.math("MULTIPLY", N.ramp(r, .2, .42, 1, 0), N.ramp(a, .2, .5, .6, 1))
    c = N.mix(N.ramp(N.noise(P, 3, 6), .3, .7), [x * .55 for x in color], color)
    N.out(N("ShaderNodeMixShader", i0=N.math("MULTIPLY", al, cover), i1=N("ShaderNodeBsdfTransparent"), i2=N("ShaderNodeBsdfPrincipled", Base_Color=c, Roughness=rough))); return m

def patch(w, l, loc, mat, rot=0):
    """flat rectangle on the ground, w across, l along"""
    return place(_cached(("patch", w, l), lambda: _flat(w, l)), mat, loc, (0, 0, rot))
def _flat(w, l): me = bpy.data.meshes.new("patch"); me.from_pydata([(-w / 2, -l / 2, 0), (w / 2, -l / 2, 0), (w / 2, l / 2, 0), (-w / 2, l / 2, 0)], [], [(0, 1, 2, 3)]); me.update(); return me

# ---------------------------------------------------------------- render, grade
def render(path, size=512, samples=160, mean=.165, bloom=.10, vignette=.25, contrast=1.22, sat=.85, tint=(1, 1, 1), bounces=6, expo=None):
    s = bpy.context.scene; s.render.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
    for d in p.devices: d.use = d.type == "OPTIX"
    c = s.cycles; c.device = "GPU"; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .012; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.max_bounces = bounces; c.volume_bounces = 1; c.sample_clamp_indirect = 4; c.sample_clamp_direct = 30; c.caustics_reflective = c.caustics_refractive = False
    c.blur_glossy = 1.
    r = s.render; r.resolution_x = r.resolution_y = size; r.resolution_percentage = 100; r.use_persistent_data = False
    r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_depth = "16"; r.image_settings.color_mode = "RGB"; r.filepath = path + ".exr"; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path + ".exr"); a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); os.remove(path + ".exr")
    a = np.maximum(a.reshape(size, size, 4)[::-1, :, :3], 0); print("raw mean", a.mean(), "max", a.max())
    b, e = grade(a, mean, bloom, vignette, contrast, sat, tint, expo); png.write(path, b); print("wrote", os.path.basename(path), stats(png.read(path))); return e

def _blur(a, s):
    n = int(3 * s) + 1; k = np.exp(-np.arange(-n, n + 1) ** 2 / (2 * s * s)); k /= k.sum(); m = a.shape[0] + 2 * n; f = np.fft.rfft(k, m + len(k))
    for ax in (0, 1):
        b = np.moveaxis(a, ax, -1); b = np.pad(b, [(0, 0), (0, 0), (n, n)], "edge"); b = np.fft.irfft(np.fft.rfft(b, m + len(k), axis=-1) * f, m + len(k), axis=-1)[..., 2 * n:2 * n + a.shape[ax]]; a = np.moveaxis(b, -1, ax)
    return a

def grade(a, mean, bloom, vignette, contrast, sat, tint, expo=None):
    """exposure to a wanted mean code value, soft shoulder below clipping, glow, vignette, desaturation, dither"""
    n = a.shape[0]; g = sum(w * _blur(np.minimum(a, 8 * a.mean() + 2), n * s) for w, s in ((.5, .008), (.3, .03), (.2, .09))); a = a * (1 - bloom) + g * bloom
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]; a = a * (1 - vignette * np.clip((x * x + y * y) / 1.6, 0, 1))[..., None] * np.array(tint)
    black = expo[1] if expo else .55 * np.percentile(a, 2, (0, 1)); a = np.maximum(a - black, 0); l = png.luma(a)[..., None]; a = np.maximum(l + (a - l) * sat, 0); lo, hi = 1e-3, 1e4
    def curve(e):
        v = a * e; m = v.max(-1, keepdims=True); t = .8 * (1 - np.exp(-(m / .8) ** contrast)); return png.srgb(v * (t / np.maximum(m, 1e-6)))
    for _ in range(36):
        e = (lo * hi) ** .5; lo, hi = (e, hi) if png.luma(curve(e)).mean() < mean else (lo, e)
    if expo: e = expo[0]
    print("exposure %.2f" % e); return curve(e) + (np.random.default_rng(1).random((n, n, 1)) - .5) / 255 * 1.2, (e, black)

def stats(a):
    n = a.shape[0]; l = png.luma(a); q = lambda x0, x1, y0, y1: round(float(l[int(y0 * n):int(y1 * n), int(x0 * n):int(x1 * n)].mean()), 3)
    return {"mean": round(float(l.mean()), 3), "max": round(float(a.max()), 3), "head": q(.35, .65, .2, .5), "low": q(.3, .7, .6, .95), "sides": q(0, .2, 0, 1), "right": q(.8, 1, 0, 1)}
