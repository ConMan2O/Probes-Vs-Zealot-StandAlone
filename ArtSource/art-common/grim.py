"""Dark, serious, high-detail look on top of ac.py. Use for every model:
    import grim; k = grim.Kit("Name", seed=1)      # same calls as ac.Kit, rounder and finer, plus the parts below
    o = k.build(); grim.bake(o, "Name", 2048)
New calls
    k.surface(role, bone, fn, cells, th=.02, gap=.006, mirror=False)   curved armour split into plates that share one surface.
        fn(u,v)->(x,y,z) with u,v in 0..1; cells [(u0,u1,v0,v1[,role[,lift[,cut]]])]: lift raises a plate, cut chamfers its corners
    k.bolts(role, bone, points, r, axis or normal)      k.piston(boneA, boneB, a, b, r)     k.cables(bone, points, n, r, spread)
    k.louvre(bone, size, loc, rot, n)  recessed dark box with angled blades     k.grille / k.hose
    k.lens(bone, r, loc, rot, glow)  deep-set eye: barrel, glass, iris; looks along local -Y
Rules: dark value range, matte worn paint over steel, glow only as small deliberate accents, big calm shapes first and
fine parts gathered in a few places (joints, seams, vents)."""
import ac, bpy, bmesh, math, random
from math import sin, cos, pi, radians
from mathutils import Vector, Matrix
import numpy as np

# paint: colour, roughness, primer under it, steel under that, wear, soot, streaks. metal: colour, roughness, bright edge, soot
PAINT = {
 'bone':   ('62625d', .56, '3a3833', 1.0, .85, .8), 'bone_dark':('3e3f3d', .58, '2c2b28', 1.0, .85, .8),
 'slate':  ('3b444c', .55, '1d2124', 1.0, .80, .7), 'slate_dark':('22282e', .58, '14171a', .9, .75, .6),
 'deep_teal':('123a42', .50, '14211f', 1.0, .80, .7), 'mark_teal':('175463', .52, '14211f', .38, .70, .5), 'mark_red':('6e1a12', .52, '241412', .40, .70, .5), 'olive':('454a3a', .60, '22231c', 1.0, .85, .8),
 'blood':  ('4a100d', .46, '241412', 1.0, .85, .7), 'blood_dark':('35100e', .50, '190c0b', 1.0, .85, .7),
 'ochre':  ('8a5a1c', .55, '2c2417', 1.0, .85, .8), 'char':('17191c', .62, '0e0f10', .8, .6, .5),
}
METAL = {
 'gunmetal':('30343a', .42, '8d959c', .7), 'steel_worn':('6a7076', .36, 'c4cace', .8), 'black_steel':('15171b', .46, '666d74', .6),
 'brass':('6b4c22', .38, 'c79a56', .8), 'burnt':('4a3a34', .40, 'a08070', .9), 'blade':('7b8187', .24, 'e2e8ec', .35),
}
ac.GLOWS.update({'glow_dim':('0a4a5c','2a8aa0'),'lens_cyan':('10b4d8','c8f8ff'),'ember_line':('ff3c06','ffb060'),'lamp_amber':('ff8c1a','ffdca0')})
_old = ac.material

def _rgb(h): return ac._lin(h)

def material(role, height=1.0, scale=1.0):
    if role not in PAINT and role not in METAL: return _old(role, height, scale)
    name = 'AC_' + role
    if name in bpy.data.materials: return bpy.data.materials[name]
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear(); N = ac._NT(nt)
    local = N.attr('ac_local', True); rand = N.attr('ac_rand'); inner = N.attr('ac_in'); h = N.attr('ac_h'); frand = N.attr('ac_frand')
    co = N.vm('ADD', local, N.vm('SCALE', (17.3, 5.1, 9.7), scale=rand)); s = 1/scale
    geo = N.n('ShaderNodeNewGeometry'); P = geo.outputs['Position']; sp = N.n('ShaderNodeSeparateXYZ'); N.set(sp.inputs[0], P); z = N.m('DIVIDE', sp.outputs[2], height)
    up = N.n('ShaderNodeSeparateXYZ'); N.set(up.inputs[0], geo.outputs['Normal']); side = N.m('SUBTRACT', 1., N.m('ABSOLUTE', up.outputs[2]))
    big = N.noise(co, 3.2*s, 3); mid = N.noise(co, 13*s, 6, .68); fine = N.noise(co, 60*s, 5, .72); grain = N.noise(co, 230*s, 3, .6)
    streak = N.noise(N.vm('MULTIPLY', P, (34*s, 34*s, 2.6*s)), 1., 5, .7)
    scratch = N.ramp(N.noise(N.vm('MULTIPLY', co, (7*s, 95*s, 11*s)), 1.4, 3, .6), .69, .715)
    scratch2 = N.ramp(N.noise(N.vm('MULTIPLY', co, (88*s, 9*s, 13*s)), 1.3, 3, .6), .70, .72)
    convex = N.m('SUBTRACT', 1., N.ao(.022*scale, True)); cav = N.m('SUBTRACT', 1., N.ao(.09*scale))
    near = N.ramp(N.m('SUBTRACT', 1., N.ao(.30*scale, False, 16)), .15, .75)
    def tone(c, k): return N.vm('SCALE', c, scale=k)
    if role in PAINT:
        c, r0, pr, wear, soot, run = PAINT[role]; c = _rgb(c); pr = _rgb(pr); steel = (.30, .31, .32)
        v = N.m('ADD', N.m('ADD', .70, N.m('MULTIPLY', big, .38)), N.m('ADD', N.m('MULTIPLY', rand, .16), N.m('MULTIPLY', N.m('SUBTRACT', mid, .5), .42)))
        base = tone(c, v); base = N.mix(N.m('MULTIPLY', inner, .8), base, tone(base, N.fmix(N.m('GREATER_THAN', frand, .55), .80, 1.13)))
        # faded, warmer patches
        base = N.mix(N.m('MULTIPLY', N.ramp(N.noise(co, 6*s, 4), .52, .74), .35), base, N.mix(.5, base, (.20, .17, .13)))
        edge = N.m('ADD', N.m('MULTIPLY', convex, .9), N.m('MULTIPLY', N.m('SUBTRACT', fine, .5), 1.0)); edge = N.m('ADD', edge, N.m('MULTIPLY', N.m('SUBTRACT', big, .5), .55))
        chip = N.m('MULTIPLY', N.ramp(fine, .60, .635), N.ramp(mid, .56, .63)); chip = N.m('MULTIPLY', chip, N.ramp(big, .36, .54))
        prim = N.m('MULTIPLY', N.m('MAXIMUM', N.ramp(edge, .20, .27), N.m('MAXIMUM', N.ramp(N.m('ADD', chip, 0), .02, .10), N.m('MULTIPLY', N.m('MAXIMUM', scratch, scratch2), .55))), wear, clamp=True)
        bare = N.m('MULTIPLY', N.m('MAXIMUM', N.ramp(edge, .33, .40), N.m('MULTIPLY', N.ramp(chip, .45, .8), .8)), wear, clamp=True)
        base = N.mix(prim, base, pr); base = N.mix(bare, base, tone(steel, N.m('ADD', .55, N.m('MULTIPLY', mid, .9))))
        metal = N.m('MULTIPLY', bare, .92); rough = N.fmix(bare, N.fmix(prim, N.m('ADD', r0, N.m('MULTIPLY', N.m('SUBTRACT', mid, .5), .34)), .70), .36)
        hgt = N.m('ADD', N.m('MULTIPLY', prim, -.28), N.m('ADD', N.m('MULTIPLY', grain, .10), N.m('MULTIPLY', fine, .10)))
    else:
        c, r0, br, soot = METAL[role]; c = _rgb(c); br = _rgb(br); run = .5
        v = N.m('ADD', .55, N.m('ADD', N.m('MULTIPLY', big, .45), N.m('ADD', N.m('MULTIPLY', rand, .22), N.m('MULTIPLY', N.m('SUBTRACT', mid, .5), .7))))
        base = tone(c, v); base = N.mix(N.m('MULTIPLY', inner, .7), base, tone(base, N.fmix(N.m('GREATER_THAN', frand, .55), .75, 1.18)))
        heat = N.ramp(N.noise(co, 4.5*s, 3), .56, .76); base = N.mix(N.m('MULTIPLY', heat, .30), base, N.mix(.5, base, (.12, .055, .03)))
        edge = N.m('ADD', N.m('MULTIPLY', convex, .9), N.m('MULTIPLY', N.m('SUBTRACT', fine, .5), .75)); bare = N.m('MAXIMUM', N.ramp(edge, .30, .50), N.m('MULTIPLY', N.m('MAXIMUM', scratch, scratch2), .5))
        base = N.mix(N.m('MULTIPLY', bare, .8), base, br); metal = 1.; rough = N.fmix(bare, N.m('ADD', r0, N.m('MULTIPLY', N.m('SUBTRACT', fine, .5), .45)), .24)
        hgt = N.m('ADD', N.m('MULTIPLY', grain, .12), N.m('MULTIPLY', bare, -.10))
    # soot in cavities and between parts, oil runs down the sides, dust on top
    g = N.m('MAXIMUM', N.ramp(N.m('ADD', cav, N.m('MULTIPLY', N.m('SUBTRACT', mid, .5), .65)), .16, .70), N.m('MULTIPLY', near, .38))
    runs = N.m('MULTIPLY', N.m('MULTIPLY', N.ramp(streak, .53, .72), side), N.m('MULTIPLY', N.ramp(big, .35, .62), run))
    g = N.m('MULTIPLY', N.m('MAXIMUM', g, N.m('MULTIPLY', runs, .75)), soot, clamp=True)
    base = N.mix(g, base, N.mix(.22, (.012, .011, .010), base)); rough = N.fmix(g, rough, .80); metal = N.fmix(N.m('MULTIPLY', g, .8), metal, .0)
    dust = N.m('MULTIPLY', N.m('MULTIPLY', N.ramp(up.outputs[2], .55, 1.), N.ramp(mid, .48, .74)), .20); base = N.mix(dust, base, (.13, .115, .095)); rough = N.fmix(dust, rough, .9)
    gr = N.ramp(N.m('MULTIPLY', h, -1.), .15, .75); base = N.mix(N.m('MULTIPLY', gr, .92), base, (.004, .004, .005)); rough = N.fmix(gr, rough, .85)
    lit = N.m('MULTIPLY', N.ramp(z, .0, 1., .70, 1.10), N.ramp(up.outputs[2], -1., 1., .78, 1.10)); base = N.mix(1., base, tone((1, 1, 1), lit), 'MULTIPLY')
    hgt = N.m('ADD', h, hgt)
    bv = N.n('ShaderNodeBevel', samples=8); bv.inputs[0].default_value = .004*scale
    bp = N.n('ShaderNodeBump'); bp.name = 'BUMP'; bp.inputs['Distance'].default_value = .006*scale; N.set(bp.inputs['Height'], hgt); N.set(bp.inputs['Normal'], bv.outputs[0])
    p = N.n('ShaderNodeBsdfPrincipled'); p.name = 'BSDF'
    for k_, v_ in (('Base Color', base), ('Metallic', metal), ('Roughness', rough), ('Normal', bp.outputs[0])): N.set(p.inputs[k_], v_)
    out = N.n('ShaderNodeOutputMaterial'); out.name = 'OUT'; nt.links.new(p.outputs[0], out.inputs[0]); e = N.n('ShaderNodeEmission'); e.name = 'EMIT'
    for key, val in (('color', base), ('metal', metal), ('rough', rough), ('emis', (0., 0., 0.)), ('height', hgt)):
        if ac._issock(val): r = N.n('ShaderNodeVectorMath', operation='ADD'); nt.links.new(val, r.inputs[0])
        elif isinstance(val, (int, float)): r = N.n('ShaderNodeValue'); r.outputs[0].default_value = val
        else: r = N.n('ShaderNodeRGB'); r.outputs[0].default_value = (*val[:3], 1)
        r.name = 'CH_' + key
    return mat
ac.material = material
bake = ac.bake

def _smooth(rows, k):
    """Catmull-Rom through equal-length rows"""
    R = [np.array(r, float) for r in rows]; out = []
    for i in range(len(R)-1):
        a, b, c, d = R[max(i-1, 0)], R[i], R[i+1], R[min(i+2, len(R)-1)]
        for j in range(k):
            t = j/k; out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return [tuple(r) for r in out+[R[-1]]]

class Kit(ac.Kit):
    fine = 2          # 1 for tiny or repeated things
    def _put(self, bm, role, bone, loc, rot, bevel, segs, mirror, detail, angle=25):
        return super()._put(bm, role, bone, loc, rot, bevel, max(segs, 3 if self.fine > 1 and bevel > .0035 else 2 if bevel > .002 else 1), mirror, detail, angle)
    def cyl(self, *a, verts=20, **k): return super().cyl(*a, verts=int(verts*1.7) if verts >= 10 else verts, **k)
    def ring(self, *a, verts=28, **k): return super().ring(*a, verts=int(verts*1.6), **k)
    def lathe(self, *a, verts=20, **k): return super().lathe(*a, verts=int(verts*1.7) if verts >= 10 else verts, **k)
    def sphere(self, *a, seg=16, **k): return super().sphere(*a, seg=int(seg*1.6), **k)
    def tube(self, role, bone, pts, r, verts=8, smooth=True, steps=4, **k): return super().tube(role, bone, pts, r, max(verts, 10), smooth, steps=steps*2, **k)
    def shell(self, role, bone, rows, th=.02, n=6, hard=False, **k):
        if not hard and len(rows) > 2:
            m = max(len(r) for r in rows); rows = _smooth([tuple(r)+(0,)*(m-len(r)) for r in rows], 3)
        return super().shell(role, bone, rows, th=th, n=max(n*2, 12), **k)
    def surface(self, role, bone, fn, cells, th=.02, gap=.006, mirror=False, detail=True, bevel=None, res=.028):
        f = lambda u, v: Vector(fn(min(max(u, 0), 1), min(max(v, 0), 1))); e = 1e-3
        for c in cells:
            u0, u1, v0, v1 = c[:4]; r = c[4] if len(c) > 4 and c[4] else role; lift = c[5] if len(c) > 5 else 0; cut = c[6] if len(c) > 6 else .12; b = c[7] if len(c) > 7 else bone
            mid = f((u0+u1)/2, (v0+v1)/2); lu = (f(u1, (v0+v1)/2)-mid).length+(f(u0, (v0+v1)/2)-mid).length; lv = (f((u0+u1)/2, v1)-mid).length+(f((u0+u1)/2, v0)-mid).length
            gu, gv = gap/2/max(lu, 1e-4), gap/2/max(lv, 1e-4); nu, nv = max(3, min(24, int(lu/res))), max(3, min(24, int(lv/res)))
            cs = cut*min(lu, lv); cu, cv = cs/lu, cs/lv
            # sample lines include the chamfer ends so corners are clean
            S = sorted({0, 1, cu, 1-cu, *[i/nu for i in range(1, nu) if cu*1.2 < i/nu < 1-cu*1.2]}) if cut else [i/nu for i in range(nu+1)]
            T = sorted({0, 1, cv, 1-cv, *[i/nv for i in range(1, nv) if cv*1.2 < i/nv < 1-cv*1.2]}) if cut else [i/nv for i in range(nv+1)]
            bm = bmesh.new(); L = [{}, {}]
            for i, s in enumerate(S):
                for j, t in enumerate(T):
                    k = cu*(1-min(t, 1-t)/cv) if cut and min(t, 1-t) < cv else 0; ss = min(max(s, k), 1-k)
                    if cut and 0 < i < len(S)-1 and k: ss = min(max(s, k+1e-4*i), 1-k-1e-4*(len(S)-i))
                    u = u0+(u1-u0)*(gu+(1-2*gu)*ss); v = v0+(v1-v0)*(gv+(1-2*gv)*t); p = f(u, v)
                    a = f(u+e, v)-f(u-e, v); d = f(u, v+e)-f(u, v-e); n = a.cross(d); n = n.normalized() if n.length > 1e-12 else Vector((0, 0, 1))
                    if n.dot(p-self.centre) < 0: n = -n
                    L[0][i, j] = bm.verts.new(p+n*lift); L[1][i, j] = bm.verts.new(p+n*(lift-th))
            I, J = len(S)-1, len(T)-1
            for i in range(I):
                for j in range(J):
                    for q in L: bm.faces.new((q[i, j], q[i+1, j], q[i+1, j+1], q[i, j+1]))
            rim = [(i, 0) for i in range(I)]+[(I, j) for j in range(J)]+[(i, J) for i in range(I, 0, -1)]+[(0, j) for j in range(J, 0, -1)]
            for a, d in zip(rim, rim[1:]+rim[:1]): bm.faces.new((L[0][a], L[0][d], L[1][d], L[1][a]))
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
            self._put(bm, r, b, (0, 0, 0), (0, 0, 0), bevel or min(th*.32, .006), 3, mirror, detail, angle=48)
    centre = Vector((0, 0, 0))       # surfaces face away from this point
    def bolts(self, role, bone, pts, r=.008, n=(0, 0, 1), mirror=False, head=.5):
        q = Vector(n).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        for p in pts:
            self.stack.append(self.stack[-1]@Matrix.Translation(p)@q); super().cyl(role, bone, r, r*head*2, verts=6, bevel=r*.18, mirror=mirror, detail=False); super().cyl('black_steel', bone, r*1.45, r*.35, verts=14, bevel=r*.1, mirror=mirror, detail=False); self.stack.pop()
    def piston(self, ba, bb, a, b, r=.012, mirror=False, body='gunmetal', rod='blade'):
        a, b = Vector(a), Vector(b); L = (b-a).length
        with self.along(a, b, (1, 0, .01)):
            self.cyl(body, ba, r, L*.58, (0, 0, L*.29), bevel=r*.25, verts=14, mirror=mirror, detail=False)
            for t in (.04, .56): self.cyl('black_steel', ba, r*1.28, L*.05, (0, 0, L*t), bevel=r*.2, verts=14, mirror=mirror, detail=False)
            self.cyl(rod, bb, r*.55, L*.62, (0, 0, L*.69), bevel=r*.1, verts=12, mirror=mirror, detail=False); self.cyl('black_steel', bb, r*.95, r*1.5, (0, 0, L), axis='X', bevel=r*.2, verts=12, mirror=mirror, detail=False)
    def cables(self, bone, pts, n=3, r=.006, spread=.012, mirror=False, role='rubber', seed=0):
        rng = random.Random(seed)
        for i in range(n):
            o = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))*spread
            self.tube(role, bone, [Vector(p)+o*(.35 if j in (0, len(pts)-1) else 1)*(1+.5*rng.random()) for j, p in enumerate(pts)], r*rng.uniform(.75, 1.15), mirror=mirror)
    def hose(self, bone, pts, r=.012, mirror=False, role='rubber', clamp='steel_worn'):
        self.tube(role, bone, pts, r, verts=12, mirror=mirror)
        for a, b in ((pts[0], pts[1]), (pts[-1], pts[-2])):
            with self.along(a, b): self.cyl(clamp, bone, r*1.35, r*1.6, (0, 0, r*.6), bevel=r*.2, verts=14, mirror=mirror, detail=False)
    def louvre(self, bone, size, loc=(0, 0, 0), rot=(0, 0, 0), n=5, frame='gunmetal', blade='black_steel', mirror=False, glow=None):
        """size (w, h, depth) in local x/z, opening towards local -Y"""
        w, h, d = size; t = min(w, h)*.09
        with self.group(loc=loc, rot=rot):
            self.box('char', bone, (w, d*.3, h), (0, d*.35, 0), bevel=0, mirror=mirror, detail=False)
            if glow: self.box(glow, bone, (w*.8, d*.06, h*.8), (0, d*.18, 0), bevel=0, mirror=mirror, detail=False)
            for x in (-1, 1): self.box(frame, bone, (t, d, h+t), (x*w/2, 0, 0), bevel=t*.25, mirror=mirror, detail=False)
            for z in (-1, 1): self.box(frame, bone, (w+t, d, t), (0, 0, z*h/2), bevel=t*.25, mirror=mirror, detail=False)
            for i in range(n): self.box(blade, bone, (w-t*.6, d*.75, h/n*.30), (0, -d*.02, h*((i+.5)/n-.5)), (-38, 0, 0), bevel=h/n*.05, mirror=mirror, detail=False)
    def lens(self, bone, r, loc=(0, 0, 0), rot=(0, 0, 0), glow='lens_cyan', depth=1., mirror=False):
        with self.group(loc=loc, rot=rot):
            a = dict(axis='Y', mirror=mirror, detail=False)
            self.ring('black_steel', bone, r*1.30, r*.92, r*.9*depth, (0, 0, 0), bevel=r*.08, verts=30, **a); self.ring('steel_worn', bone, r*1.12, r*.86, r*.16, (0, -r*.46*depth, 0), bevel=r*.05, verts=30, **a)
            self.cyl('char', bone, r*.95, r*.2, (0, r*.36, 0), bevel=0, verts=24, **a)
            for i in range(9):
                with self.group(rot=(0, 40*i, 0)): self.box('gunmetal', bone, (r*.10, r*.14, r*.34), (0, r*.10, r*.70), (24, 0, 0), r*.02, mirror=mirror, detail=False)
            self.ring('glow_dim', bone, r*.66, r*.60, r*.10, (0, r*.08, 0), bevel=r*.02, verts=26, **a); self.sphere(glow, bone, r*.40, (0, r*.16, 0), scale=(1, .6, 1), seg=16, mirror=mirror); self.ring('black_steel', bone, r*.50, r*.36, r*.10, (0, r*.02, 0), bevel=r*.02, verts=26, **a)
            self.sphere('glass_dark', bone, r*.50, (0, r*.22, 0), scale=(1, .5, 1), seg=14, mirror=mirror) if False else None

def stage(ground='14181b', key=3.2):
    """moody review light: low cool key, strong back rim, hardly any fill"""
    new = 'AC_stage' not in bpy.data.objects; _stage(ground, key)
    if not new: return
    s = bpy.context.scene; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.eevee.taa_render_samples = 48
    s.world.node_tree.nodes['Background'].inputs[1].default_value = .42
    for n, e, c in (('AC_key', key, (1, .94, .86)), ('AC_rim', 4.2, (.62, .80, 1)), ('AC_fill', .35, (.6, .75, 1))): l = bpy.data.objects[n].data; l.energy = e; l.color = c
    try: s.eevee.use_raytracing = True
    except Exception: pass
_stage = ac.stage; ac.stage = stage
