"""Small kit for the career art: flat pictures of cut metal, seen straight from the front (x right, z up, camera on -y).
plate() makes a chamfered, faceted slab; ring() a slab with a hole; text() letters in the game's own typeface."""
import bpy, math, os, sys
from math import sin, cos, pi, radians, hypot
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
FONT = ROOT+'/Assets/Hunt/Resources/Fonts/NightfallHead.ttf'
def lin(h):
    f = lambda c: c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4
    return tuple(f(int(h[i:i+2],16)/255) for i in (0,2,4))+(1,)
def reset(w=512, h=512, span=2.3, samples=72, transparent=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.device = 'CPU'
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.film_transparent = transparent; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'; s.cycles.max_bounces = 5; s.cycles.sample_clamp_indirect = 4
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = span; o = bpy.data.objects.new('c', c); o.location = (0,-12,0); o.rotation_euler = (pi/2,0,0); s.collection.objects.link(o); s.camera = o
    # What the metal sees: light from above, dark floor, two bright bands.
    wd = bpy.data.worlds.new('w'); s.world = wd; wd.use_nodes = True; n = wd.node_tree.nodes; L = wd.node_tree.links
    bg = n['Background']; co = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); r = n.new('ShaderNodeValToRGB'); m = n.new('ShaderNodeMapRange')
    m.inputs[1].default_value = -1; m.inputs[2].default_value = 1; L.new(co.outputs['Generated'], sp.inputs[0]); L.new(sp.outputs['Z'], m.inputs[0]); L.new(m.outputs[0], r.inputs[0]); L.new(r.outputs[0], bg.inputs[0])
    e = r.color_ramp.elements; e[0].position = .30; e[0].color = (.012,.014,.018,1); e[1].position = 1; e[1].color = (.30,.34,.40,1)
    for p,v in ((.47,.05),(.56,.16),(.66,.55),(.74,.95),(.82,.30)): x = e.new(p); x.color = (v,v*1.02,v*1.06,1)
    def lamp(loc, size, power, col):
        l = bpy.data.lights.new('l','AREA'); l.size = size; l.energy = power; l.color = col; b = bpy.data.objects.new('l', l); b.location = loc
        import mathutils; b.rotation_euler = (-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(b)
    lamp((-4,-5,5), 2.2, 520, (1,.96,.90)); lamp((5,-3,1.5), 1.4, 170, (.75,.88,1)); lamp((0,-4,-5), 3, 60, (1,.8,.6))
def metal(name, col, wear=None, rough=.36, met=1., grime=.55, edge=1., glow=None, bump=.10, tint2=None, lit=0.):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; L = m.node_tree.links; b = n['Principled BSDF']
    if glow:
        b.inputs['Base Color'].default_value = (0,0,0,1); b.inputs['Emission Color'].default_value = lin(col); b.inputs['Emission Strength'].default_value = glow; return m
    N = lambda t: n.new('ShaderNode'+t)
    co = N('TexCoord'); no = N('TexNoise'); no.inputs['Scale'].default_value = 5; no.inputs['Detail'].default_value = 9; no.inputs['Roughness'].default_value = .68; L.new(co.outputs['Object'], no.inputs['Vector'])
    fine = N('TexNoise'); fine.inputs['Scale'].default_value = 46; fine.inputs['Detail'].default_value = 4; mp = N('Mapping'); mp.inputs['Scale'].default_value = (1,1,.12); L.new(co.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], fine.inputs['Vector'])
    ao = N('AmbientOcclusion'); ao.inputs['Distance'].default_value = .12; ao.samples = 6
    # Edge wear: where a rounded normal leaves the true one.
    be = N('Bevel'); be.samples = 6; be.inputs[0].default_value = .022; ge = N('NewGeometry'); dt = N('VectorMath'); dt.operation = 'DOT_PRODUCT'; L.new(be.outputs[0], dt.inputs[0]); L.new(ge.outputs['Normal'], dt.inputs[1])
    ed = N('MapRange'); ed.inputs[1].default_value = .995; ed.inputs[2].default_value = .90; ed.inputs[4].default_value = edge; L.new(dt.outputs['Value'], ed.inputs[0])
    mix1 = N('Mix'); mix1.data_type = 'RGBA'; mix1.inputs[6].default_value = lin(col); mix1.inputs[7].default_value = tuple(c*.45 for c in lin(tint2 or col)[:3])+(1,)
    rg = N('MapRange'); rg.inputs[1].default_value = .42; rg.inputs[2].default_value = .72; rg.inputs[4].default_value = grime; L.new(no.outputs[0], rg.inputs[0]); L.new(rg.outputs[0], mix1.inputs[0])
    mix2 = N('Mix'); mix2.data_type = 'RGBA'; L.new(mix1.outputs[2], mix2.inputs[6]); mix2.inputs[7].default_value = lin(wear or col); L.new(ed.outputs[0], mix2.inputs[0])
    mu = N('Mix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = .85; L.new(mix2.outputs[2], mu.inputs[6]); L.new(ao.outputs[0], mu.inputs[7]); L.new(mu.outputs[2], b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = met
    if lit: L.new(mu.outputs[2], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = lit
    ro = N('MapRange'); ro.inputs[1].default_value = .3; ro.inputs[2].default_value = .7; ro.inputs[3].default_value = rough-.07; ro.inputs[4].default_value = rough+.16; L.new(no.outputs[0], ro.inputs[0]); L.new(ro.outputs[0], b.inputs['Roughness'])
    bu = N('Bump'); bu.inputs['Strength'].default_value = bump; bu.inputs['Distance'].default_value = .02; L.new(fine.outputs[0], bu.inputs['Height']); L.new(bu.outputs[0], b.inputs['Normal'])
    return m
def _add(name, vs, fs, mat):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); o = bpy.data.objects.new(name, me); me.materials.append(mat); bpy.context.scene.collection.objects.link(o)
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return o
def inset(poly, d):
    """polygon moved inwards by d (counter clockwise input)"""
    n = len(poly); out = []
    for i in range(n):
        a, b, c = poly[i-1], poly[i], poly[(i+1)%n]
        def nrm(p,q):
            x, y = q[0]-p[0], q[1]-p[1]; l = hypot(x,y) or 1; return -y/l, x/l
        n1, n2 = nrm(a,b), nrm(b,c); mx, my = n1[0]+n2[0], n1[1]+n2[1]; k = d/max(.35, (mx*mx+my*my)/2); out.append((b[0]+mx*k, b[1]+my*k))
    return out
def ccw(p): return p if sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p))) > 0 else p[::-1]
def plate(poly, mat, y=0, h=.10, cut=.05, dome=.0, back=.12, centre=None):
    """slab from y backwards; front chamfer `cut` wide and `h` high, dome lifts the middle to a point"""
    p = ccw(poly); n = len(p); q = inset(p, cut); vs = [(x, y+back, z) for x,z in p]+[(x, y, z) for x,z in p]+[(x, y-h, z) for x,z in q]
    cx, cz = centre or (sum(x for x,_ in q)/n, sum(z for _,z in q)/n); vs.append((cx, y-h-dome, cz)); fs = []
    for i in range(n):
        j = (i+1)%n; fs += [(i,j,n+j,n+i), (n+i,n+j,2*n+j,2*n+i)]+([(2*n+i,2*n+j,3*n)] if dome else [])
    if not dome: fs.append(tuple(range(2*n,3*n)))
    fs.append(tuple(range(n))); return _add('plate', vs, fs, mat)
def ring(poly, width, mat, y=0, h=.06, cut=.025, back=.1):
    p = ccw(poly); n = len(p); rows = [(p,y+back),(p,y),(inset(p,cut),y-h),(inset(p,width-cut),y-h),(inset(p,width),y),(inset(p,width),y+back)]
    vs = [(x,d,z) for r,d in rows for x,z in r]; fs = []
    for r in range(len(rows)):
        s = (r+1)%len(rows)
        for i in range(n): j = (i+1)%n; fs.append((r*n+i, r*n+j, s*n+j, s*n+i))
    return _add('ring', vs, fs, mat)
def blade(a, b, w, mat, y=0, h=.09, back=.05, bow=0, base=.55, skew=0.):
    """leaf from a to b with a raised spine, widest part `base` of the way from the tip"""
    ax, az = a; bx, bz = b; dx, dz = bx-ax, bz-az; l = hypot(dx,dz); ux, uz = dx/l, dz/l; px, pz = -uz, ux; m = 1-base
    def at(t, s): c = bow*sin(pi*t); return ax+dx*t+px*(s+c), az+dz*t+pz*(s+c)
    ts = [0,.12,m*.6,m,m+(1-m)*.35,m+(1-m)*.7]; ws = [.35,.62,.92,1,.80,.42]; L = [at(t, w*k/2) for t,k in zip(ts,ws)]; R = [at(t, -w*k/2*(1-skew)) for t,k in zip(ts,ws)]; S = [at(t,0) for t in ts]; T = at(1,0); n = len(ts)
    vs = [(x,y,z) for x,z in L]+[(x,y,z) for x,z in R]+[(x,y-h*(1-.75*t),z) for (x,z),t in zip(S,ts)]+[(T[0],y,T[1])]+[(x,y+back,z) for x,z in S]
    fs = []; tip = 3*n
    for i in range(n-1): fs += [(i,i+1,2*n+i+1,2*n+i),(n+i,2*n+i,2*n+i+1,n+i+1)]
    fs += [(n-1,tip,3*n-1),(2*n-1,3*n-1,tip),(0,2*n,n)]
    return _add('blade', vs, fs, mat)
def disc(r, mat, y=0, n=72, h=.05, cut=.04, dome=0., x=0, z=0): return plate([(x+r*cos(2*pi*i/n), z+r*sin(2*pi*i/n)) for i in range(n)], mat, y, h, cut, dome, centre=(x,z))
def circle(r, n=96, x=0, z=0): return [(x+r*cos(2*pi*i/n), z+r*sin(2*pi*i/n)) for i in range(n)]
def bolt(x, z, r, mat, y=0): plate([(x+r*cos(pi/3*i+.3), z+r*sin(pi/3*i+.3)) for i in range(6)], mat, y, r*.5, r*.35, back=.04)
def mirror(f):
    for s in (-1,1): f(s)
def text(t, size, mat, x=0, z=0, y=0, deep=.05, bevel=.018):
    c = bpy.data.curves.new('t','FONT'); c.body = t; c.font = bpy.data.fonts.load(FONT, check_existing=True); c.size = size; c.extrude = deep; c.bevel_depth = bevel; c.bevel_resolution = 1; c.align_x = 'CENTER'
    o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    lo = min(v[1] for v in o.bound_box); hi = max(v[1] for v in o.bound_box); xm = (min(v[0] for v in o.bound_box)+max(v[0] for v in o.bound_box))/2
    # The strokes of a letter overlap: melt them into one body with soft edges.
    c.bevel_depth = 0; c.extrude = deep+bevel; m = o.modifiers.new('r','REMESH'); m.mode = 'VOXEL'; m.voxel_size = size*.0065; k = o.modifiers.new('s','SMOOTH'); k.factor = .5; k.iterations = 7
    o.rotation_euler = (pi/2,0,0); o.location = (x-xm, y, z-(lo+hi)/2); c.materials.append(mat); return o
def halo(col, power, r, y=.5, inner=0., hole=False, x=0, z=0, fall=2.2):
    """soft light that also fills the alpha channel: a card behind everything"""
    n = 'halo'+col+str(power)+str(r)+str(inner); m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = lambda k: t.nodes.new('ShaderNode'+k); L = t.links
    co = N('TexCoord'); ln = N('VectorMath'); ln.operation = 'LENGTH'; L.new(co.outputs['Object'], ln.inputs[0]); mr = N('MapRange'); mr.inputs[1].default_value = inner; mr.inputs[2].default_value = r; mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0
    if hole:
        # Square light around a frame, nothing inside of it.
        ab = N('VectorMath'); ab.operation = 'ABSOLUTE'; L.new(co.outputs['Object'], ab.inputs[0]); sx = N('SeparateXYZ'); L.new(ab.outputs[0], sx.inputs[0]); mxx = N('Math'); mxx.operation = 'MAXIMUM'; L.new(sx.outputs[0], mxx.inputs[0]); L.new(sx.outputs[2], mxx.inputs[1]); L.new(mxx.outputs[0], mr.inputs[0])
    pw = N('Math'); pw.operation = 'POWER'; pw.inputs[1].default_value = fall; em = N('Emission'); em.inputs[0].default_value = lin(col); em.inputs[1].default_value = power; tr = N('BsdfTransparent'); mx = N('MixShader'); o = N('OutputMaterial')
    if not hole: L.new(ln.outputs['Value'], mr.inputs[0]); L.new(pw.outputs[0], mx.inputs[0])
    else:
        gt = N('Math'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = inner; L.new(mxx.outputs[0], gt.inputs[0]); mm = N('Math'); mm.operation = 'MULTIPLY'; L.new(pw.outputs[0], mm.inputs[0]); L.new(gt.outputs[0], mm.inputs[1]); L.new(mm.outputs[0], mx.inputs[0])
    L.new(mr.outputs[0], pw.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
    ob = _add('halo', [(-r,0,-r),(r,0,-r),(r,0,r),(-r,0,r)], [(0,1,2,3)], m); ob.location = (x,y,z); ob.visible_glossy = ob.visible_diffuse = False; return ob
def render(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
