"""Shared by the new Probe bodies (strider, orb, beetle): driver, tool arms, portrait, review sheet, and the clips of a hovering body.
    blender -b -P strider.py -- look [size]     quick procedural render -> <root>/out
    blender -b -P strider.py -- make            portrait, 4096 bake, zone map for the chromas, FBX, verify, sheet"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from unit import *; import nightout, grim, ac, bpy
import numpy as np; from mathutils import Vector, Matrix
OUT = ac.ROOT+'/out/'; os.makedirs(OUT, exist_ok=True)
M = dict(mirror=True); N = dict(detail=False); MN = dict(mirror=True, detail=False)
class Kit(grim.Kit):
    coarse = dict(gunmetal=.55, black_steel=.50, rubber=.35, char=.30, steel_worn=.55, burnt=.6, blade=.5, soulglow=.7, lens_cyan=.8, glow_dim=.5)
    def bolts(s, role, bone, pts, r=.008, n=(0, 0, 1), mirror=False, head=.5):
        q = Vector(n).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        for p in pts:
            s.stack.append(s.stack[-1]@Matrix.Translation(p)@q); ac.Kit.cyl(s, role, bone, r, r*head*2, verts=6, bevel=0, mirror=mirror, detail=False); ac.Kit.cyl(s, 'black_steel', bone, r*1.45, r*.35, verts=10, bevel=0, mirror=mirror, detail=False); s.stack.pop()
    def _put(s, bm, role, bone, loc, rot, bevel, segs, mirror, detail, angle=25): return ac.Kit._put(s, bm, role, bone, loc, rot, bevel, 3 if bevel > .011 else 2 if bevel > .0045 else 1, mirror, detail, angle)
    def surface(s, *a, res=.036, **k): return super().surface(*a, res=res*.72, **k)
    def shell(s, role, bone, rows, th=.02, n=6, hard=False, **k):
        if not hard and len(rows) > 2: m = max(len(r) for r in rows); rows = grim._smooth([tuple(r)+(0,)*(m-len(r)) for r in rows], 2)
        return ac.Kit.shell(s, role, bone, rows, th=th, n=max(round(n*1.9), 7), **k)
    def cyl(s, *a, verts=20, **k): return ac.Kit.cyl(s, *a, verts=round(verts*1.35) if verts >= 10 else verts, **k)
    def ring(s, *a, verts=28, **k): return ac.Kit.ring(s, *a, verts=round(verts*(1.6 if verts > 50 else 1.15)), **k)
    def sphere(s, *a, seg=16, **k): return ac.Kit.sphere(s, *a, seg=round(seg*1.35), **k)
    def ribs(s, role, bone, pts, r, wide=.006, every=.012, mirror=False):
        """hose with rings along it"""
        ac.Kit.tube(s, 'rubber', bone, pts, r*.82, 6, True, mirror=mirror, steps=3); c = ac.spline; P = [Vector(p) for p in pts]; D = [0]
        for a, b in zip(P, P[1:]): D.append(D[-1]+(b-a).length)
        n = max(3, int(D[-1]/every/1.35)); K = [(d, tuple(p)) for d, p in zip(D, P)]
        for i in range(n+1):
            d = D[-1]*i/n; p, q = Vector(c(max(0, d-.004), K)), Vector(c(min(D[-1], d+.004), K))
            with s.along(p, q, (.3, .5, .8)): ac.Kit.cyl(s, role if i in (0, n) else 'black_steel', bone, r*(1.3 if i in (0, n) else 1), wide*(1.8 if i in (0, n) else 1), bevel=0, verts=8, mirror=mirror, detail=False)
    def slots(s, bone, at, n, size, step, rot=(0, 0, 0), mirror=False, role='char'):
        """row of short dark cuts; step = vector from one to the next"""
        for i in range(n): s.box(role, bone, size, Vector(at)+Vector(step)*(i-(n-1)/2), rot, min(size)*.3, mirror=mirror, detail=False)
_look = ac.stage
def stage(*a, **k): _look(*a, **k); v = bpy.context.scene.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'       # the same light on every sheet
ac.stage = stage
def mixk(v, K):
    for a, b in zip(K, K[1:]):
        if v <= b[0]: t = (v-a[0])/(b[0]-a[0]); t = t*t*(3-2*t); return a[1]+(b[1]-a[1])*t
    return K[-1][1]
def dome(y0, y1, W, T, L, p=2.7, half=98):
    """armoured back: u across (left to right over the top), v front to back; W, T, L = curves of half width, top, lower rim"""
    def fn(u, v):
        a = (u-.5)*2*radians(half); s, c = sin(a), cos(a); q = (abs(s)**p+abs(c)**p)**(-1/p); lo, hi = mixk(v, L), mixk(v, T); return (mixk(v, W)*s*q, y0+(y1-y0)*v, lo+(hi-lo)*c*q)
    return fn
def dye(paint, lens, metal=None):
    for r, c in paint.items(): grim.PAINT[r] = (c, *grim.PAINT[r][1:]) if isinstance(c, str) else c
    grim.METAL.update(metal or {}); ac.GLOWS['lens_cyan'] = lens; ac.GLOWS['glow_dim'] = (lens[0], lens[0])
    a, b = lens; ac.CUSTOM['soulglow'] = lambda n, c: dict(color=n.vm('SCALE', ac.hexlin(a), scale=.5), metal=0., rough=.2, emis=n.vm('SCALE', n.mix(n.ramp(n.noise(c['co'], 9, 3), .35, .7), ac.hexlin(a), ac.hexlin(b)), scale=.7), height=0.)
# ---------------------------------------------------------------- zone map: which paint is main armour (R), second (G), dark (B), trim (A)
def zones(o, name, groups):
    """groups = four lists of roles. Bakes <name>_Zones.png beside the other maps and prints the middle brightness of each zone for Skins.cs"""
    N0 = 1024; h = o.copy(); h.data = o.data.copy(); bpy.context.collection.objects.link(h); s = bpy.context.scene; ac.cycles(1); s.render.bake.margin = 8; s.render.bake.use_clear = True; out = np.zeros((N0, N0, 4), np.float32)
    for z, G in enumerate(groups):
        im = bpy.data.images.new('zone', N0, N0, alpha=True, float_buffer=True, is_data=True)
        for i, m in enumerate(o.data.materials):
            q = bpy.data.materials.new('zone'); q.use_nodes = True; nt = q.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); v = 1. if m.name.replace('AC_', '').split('.')[0] in G else 0.; e.inputs[0].default_value = (v, v, v, 1); u = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], u.inputs[0]); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.nodes.active = t; h.data.materials[i] = q
        ac._select(h); o.hide_render = True; bpy.ops.object.bake(type='EMIT', margin=8); a = np.empty(N0*N0*4, np.float32); im.pixels.foreach_get(a); out[..., z] = a.reshape(N0, N0, 4)[..., 0]; bpy.data.images.remove(im)
    o.hide_render = False; bpy.data.objects.remove(h); s.render.bake.margin = 0; ac.write_png(f'{ac.TEX}/{name}_Zones.png', ac._u8(out)); return out
def middles(name, out):
    b = bpy.data.images.load(f'{ac.TEX}/{name}_BaseColor.png'); b.colorspace_settings.name = 'Non-Color'; n = b.size[0]; a = np.empty(n*n*4, np.float32); b.pixels.foreach_get(a); k = n//out.shape[0]; a = a.reshape(n, n, 4)[::k, ::k, :3]; lin = np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4); L = lin@np.array([.2126, .7152, .0722]); bpy.data.images.remove(b)
    print('MIDS', name, [round(float(np.median(L[(out[..., z] > .9)&(L > 1e-5)])), 4) if (out[..., z] > .9).any() else 0 for z in range(4)], 'share', [round(float((out[..., z] > .5).mean()), 3) for z in range(4)])
def half(name, kind):
    """the quiet maps need half the size"""
    p = f'{ac.TEX}/{name}_{kind}.png'; b = bpy.data.images.load(p); b.colorspace_settings.name = 'Non-Color'; b.alpha_mode = 'CHANNEL_PACKED'; n = b.size[0]; c = b.channels; a = np.empty(n*n*c, np.float32); b.pixels.foreach_get(a); bpy.data.images.remove(b); a = a.reshape(n//2, 2, n//2, 2, c).mean((1, 3)); ac.write_png(p, ac._u8(a if kind == 'Mask' else a[..., :3]))
# ---------------------------------------------------------------- portraits of the chromas: the sums of HuntDye.shader and HuntGlow.shader, colours read from Skins.cs
def dyes(name):
    import re; s = open(os.environ.get('NF_SKINS') or ac.ROOT+'/Assets/Hunt/Skins.cs', encoding='utf-8').read(); return [(n, c.replace('"', '').split(',')) for n, c in re.findall(r'\{"('+name+r'_\w+)",new\(([^)]*)\)\}', s)]
def faces(o, r, name):
    ac.finish(o, name); nt = o.data.materials[0].node_tree; img = {k: next(n.image for n in nt.nodes if n.type == 'TEX_IMAGE' and name+'_'+k in n.image.filepath) for k in ('BaseColor', 'Emission')}; lin = lambda a: np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)
    def px(im, step=1): im.colorspace_settings.name = 'Non-Color'; n = im.size[0]; a = np.empty(n*n*4, np.float32); im.pixels.foreach_get(a); return a.reshape(n, n, 4)[::step, ::step, :3]
    base = lin(px(img['BaseColor'], 2)); em = lin(px(img['Emission'])); z = px4(bpy.data.images.load(f'{ac.TEX}/{name}_Zones.png')); z = z.repeat(2, 0).repeat(2, 1); L = base@np.array([.2126, .7152, .0722]); mid = [float(np.median(L[(z[..., i] > .9)&(L > 1e-5)])) for i in range(4)]
    def put(node, a): im = bpy.data.images.new('dyed', a.shape[1], a.shape[0], alpha=True); q = np.ones((*a.shape[:2], 4), np.float32); q[..., :3] = ac._srgb(a); im.pixels.foreach_set(q.ravel()); im.update(); node.image = im
    nodes = {k: next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image == img[k]) for k in img}; z = z/np.maximum(1, z.sum(2, keepdims=True))
    for n, c in dyes(name):
        out = base*(1-z.sum(2, keepdims=True).clip(0, 1))
        for i in range(4):
            d = np.array(ac._lin(c[i])[:3]); d = d*(1+(.42-1)*min(1, d.max()*3.2)); q = L/max(mid[i], 1e-4); bare = (((q-2.4)/4).clip(0, 1)*.6)[..., None]; out = out+((d*(q.clip(.12, 2.2)**.75)[..., None])*(1-bare)+(d*1.6+.12)*bare)*z[..., i:i+1]
        put(nodes['BaseColor'], out.clip(0, 1)); t = np.array(ac._lin(c[4])[:3]); put(nodes['Emission'], burn(em, t)); portrait(o, r, n)
def px4(im): im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; n = im.size[0]; a = np.empty(n*n*4, np.float32); im.pixels.foreach_get(a); return a.reshape(n, n, 4)
def burn(e, tone):
    p = e.max(2, keepdims=True); h = ((e.min(2, keepdims=True)-.12)/.68).clip(0, 1); h = h*h*(3-2*h)*.38; return (tone*(1-h)+h)*p
ZONES = (('bone', 'deep_teal'), ('bone_dark', 'slate', 'slate_dark'), ('gunmetal', 'black_steel', 'rubber', 'char'), ('mark_teal', 'brass', 'burnt'))
# ---------------------------------------------------------------- tool arms: two bones, a hand and a pincer
def arm_bones(A, B, C, s=1.):
    a, b, c = map(Vector, (A, B, C)); q = lambda x, y, z: tuple(c+Vector((x, y, z))*s)
    return {'ArmA_L': (A, B, 'Body'), 'ArmB_L': (B, C, 'ArmA_L'), 'Hand_L': (C, q(0, -.05, 0), 'ArmB_L'), 'Claw1_L': (q(.022, -.03, 0), q(.03, -.12, 0), 'Hand_L'), 'Claw2_L': (q(-.022, -.03, 0), q(-.03, -.12, 0), 'Hand_L')}
def arm(k, A, B, C, s=1., plate='bone', trim='slate'):
    k.sphere('gunmetal', 'ArmA_L', .040*s, A, seg=14, **M); k.cyl('black_steel', 'ArmB_L', .034*s, .060*s, B, bevel=.006*s, verts=14, **M); k.cyl('steel_worn', 'ArmB_L', .020*s, .072*s, B, bevel=.004*s, verts=12, **MN)
    for bone, a, b, r in (('ArmA_L', A, B, .034), ('ArmB_L', B, C, .036)):
        L = (Vector(b)-Vector(a)).length
        with k.along(a, b):
            k.box('gunmetal', bone, (.030*s, .030*s, L), (0, 0, L/2), bevel=.005*s, taper=(.8, .8), **M)
            k.shell(plate, bone, [(L*.22, r*.9*s, r*s, -30, 210), (L*.5, r*1.25*s, r*1.3*s, -40, 220), (L*.80, r*.95*s, r*s, -20, 200)], .010*s, 6, power=2.8, bevel=.003*s, **M)
            k.piston(bone, bone, (-.024*s, -.016*s, .02*s), (-.022*s, -.014*s, L*.9), .007*s, **M)
            k.shell(trim, bone, [(L*.40, r*1.36*s, r*1.42*s, 70, 110), (L*.52, r*1.38*s, r*1.44*s, 66, 114), (L*.64, r*1.28*s, r*1.34*s, 72, 108)], .006*s, 4, power=2.8, bevel=.0015*s, **MN); k.ring('steel_worn', bone, r*.98*s, r*.70*s, .008*s, (0, 0, L*.86), bevel=.001, verts=16, **MN)
            k.tube('rubber', bone, [(r*.3*s, r*1.0*s, .010*s), (r*.5*s, r*1.45*s, L*.35), (r*.4*s, r*1.35*s, L*.7), (0, r*.7*s, L*.95)], .0042*s, verts=8, **M)
    with k.group(loc=C, scale=s):
        k.cyl('gunmetal', 'Hand_L', .030, .050, (0, -.010, 0), axis='Y', bevel=.005, verts=14, **M); k.ring('black_steel', 'Hand_L', .036, .024, .014, (0, -.018, 0), axis='Y', bevel=.002, verts=16, **MN); k.cyl('burnt', 'Hand_L', .010, .050, (0, -.050, 0), axis='Y', bevel=.002, verts=10, **MN); k.cyl('lens_cyan', 'Hand_L', .0055, .010, (0, -.078, 0), axis='Y', bevel=0, verts=8, **MN)
        for a in range(5):
            with k.group(rot=(0, 72*a, 0)): k.cyl('steel_worn', 'Hand_L', .004, .010, (.030, -.026, 0), axis='Y', bevel=.0008, verts=6, **MN)
        for q in (-.006, .006): k.tube('rubber', 'Hand_L', [(q, .020, .030), (q*1.6, -.012, .040), (q, -.040, .026)], .0032, verts=8, **M)
        for n, g in ((1, 1), (2, -1)):
            c = f'Claw{n}_L'; k.cyl('black_steel', c, .013, .036, (g*.024, -.030, 0), bevel=.003, verts=12, **MN)
            k.prism('steel_worn', c, [(g*x, y) for x, y in ((.014, -.022), (.044, -.040), (.062, -.085), (.050, -.130), (.010, -.165), (.030, -.120), (.036, -.085), (.022, -.052))], .024, axis='Z', bevel=.004, **M)
            k.cyl('steel_worn', c, .007, .042, (g*.024, -.030, 0), bevel=.001, verts=8, **MN); k.cyl('steel_worn', c, .0045, .036, (g*.056, -.088, 0), bevel=.001, verts=8, **MN)
            k.prism(trim, c, [(g*x, y) for x, y in ((.034, -.036), (.054, -.046), (.070, -.086), (.058, -.122), (.052, -.086), (.040, -.056))], .032, axis='Z', bevel=.003, **MN)
def claws(P, o, s='LR'):
    for q in s:
        g = 1 if q == 'L' else -1; P.rot('Claw1_'+q, 0, 0, g*o); P.rot('Claw2_'+q, 0, 0, -g*o)
class Arms:
    def __init__(s, A, B, C):
        s.A, s.B, s.C = map(Vector, (A, B, C)); u = (s.C-s.A).normalized(); k = s.B-s.A; s.pole = (k-u*k.dot(u)).normalized()
    def __call__(s, P, q, d=(0, 0, 0), yaw=0, pitch=0, pole=None, at=None):
        """hand at its rest place plus d (x outward); at = absolute place instead"""
        g = 1 if q == 'L' else -1; t = Vector(at) if at else s.C+Vector(d); p = Vector(pole) if pole else s.pole; f = lambda v: (v[0]*g, v[1], v[2])
        P.ik('ArmA_'+q, 'ArmB_'+q, 'Hand_'+q, f(t), f(p), (pitch, 0, yaw*g), rest_pole=f(s.pole))
# ---------------------------------------------------------------- clips of a hovering body; own(P, name, t, f, open, k) moves the parts only it has
def hover(hand, own, lean=17, low=(-.27, 0, 0), ride=(0, .04, -.30), ridelean=-24, bob=1., rideyaw=1., armfall=(-24, -34)):
    curve = ac.curve
    def idle(P, t, f):
        a = 2*pi*t; K = lambda *k: curve(t, [(0, 0), *k, (1, 0)])
        look = K((.08, 0), (.14, 20, 'out'), (.20, 17), (.33, 20), (.39, -24, 'out'), (.46, -20), (.60, -24), (.66, 6, 'out'), (.80, 3), (.86, 0)); nod = K((.10, 0), (.16, 7, 'out'), (.30, 4), (.38, -3), (.44, 9, 'out'), (.58, 6), (.68, 0))
        tl = K((.16, 0), (.22, 1, 'out'), (.36, 1), (.42, 0)); tr = K((.46, 0), (.52, 1, 'out'), (.66, 1), (.72, 0)); dip = K((.70, 0), (.76, 1), (.84, 0))
        P.loc('Body', .006*sin(a), 0, bob*.018*sin(2*a)-.014*dip); P.rot('Body', 1.4*sin(2*a+1)+2.5*dip, 1.8*sin(a)-1.5*(tl-tr), .18*look); P.rot('Eye', nod+1.2*sin(4*a), 0, look)
        for s, o, w in (('L', 0, tl), ('R', 1.3, tr)):
            hand(P, s, (.008*sin(a+o)-.03*w, .010*sin(a+o)-.02*w, .010*sin(2*a+o)+.05*w), 4*sin(a+o)-14*w, 5*sin(a+o)-18*w); claws(P, 6+4*sin(2*a+o)+w*(14+12*sin(2*pi*t*22)), s)
        P.scale('Core', 1+.09*sin(4*a)); own(P, 'Idle', t, f, .30+.22*sin(2*a)+.4*dip, dip)
    def move(P, t, f):
        a = 2*pi*t; P.loc('Body', .005*sin(a), 0, .010*sin(2*a)); P.rot('Body', lean+1.3*sin(2*a), 1.8*sin(a), 0); P.rot('Eye', -lean*.75-sin(2*a), -1.4*sin(a), 3*sin(a+.6))
        for s, o in (('L', 0), ('R', pi)): hand(P, s, (.01*sin(a+o), .10+.012*sin(a+o), -.05+.01*sin(a+o+.9)), -4, 40+5*sin(a+o-.5))
        claws(P, -4+2*sin(2*a)); P.scale('Core', 1.06+.03*sin(2*a)); own(P, 'Move', t, f, .12+.05*sin(2*a), 0)
    def work(P, t, f):
        a = 2*pi*t; sw = .5+.5*tanh(3.2*sin(a))/tanh(3.2); P.loc('Body', .018*(2*sw-1), -.02+.008*sin(2*a), .01+.007*sin(4*a)); P.rot('Body', 9+1.5*sin(2*a), 3*(2*sw-1), 5*(1-2*sw)); P.rot('Eye', 9+2*sin(6*a), 0, 11*(2*sw-1))
        for s, w in (('L', sw), ('R', 1-sw)):
            u = sin(6*a)*w; v = cos(6*a)*w; hand(P, s, (-.035*w+.022*u, -.030*w+.014*v, .03-.05*w+.018*v), -6-10*w+7*u, 6+24*w+6*v); claws(P, 22-14*w+8*w*sin(12*a), s)
        P.scale('Core', 1.08+.09*sin(6*a)); own(P, 'Build', t, f, .55+.12*sin(2*a), 0)
    def hit(P, t, f):
        k = curve(f, [(0, 0), (2, 1, 'out'), (9, 0)]); j = k*sin(f*2.3); P.loc('Body', 0, .10*k, -.03*k); P.rot('Body', -20*k, 14*j, 10*k); P.rot('Eye', -8*k, 0, -10*k); [hand(P, s, (.05*k, .04*k, .06*k), 20*k, -25*k) for s in 'LR']; claws(P, 6+28*k); own(P, 'Hit', t, f, .30+.7*k, k)
    def cast(P, t, f):
        g = curve(f, [(0, 0), (6, 1), (9, 0, 'in')]); o = curve(f, [(6, 0), (9, 1, 'out'), (14, 1), (22, 0)]); P.loc('Body', 0, 0, -.05*g+.09*o); P.rot('Body', 10*g-12*o, 0, 0); P.rot('Eye', -8*o)
        for s in 'LR': hand(P, s, ac.spline(f, [(0, (0, 0, 0)), (6, (-.05, .05, .02)), (9.5, (.10, .03, .08)), (14, (.10, .03, .08)), (22, (0, 0, 0))]), 34*o, -26*o)
        claws(P, 6-10*g+36*o); P.scale('Core', 1-.25*g+.32*o); own(P, 'Cast', t, f, .30-.3*g+1.0*o, o)
    def death(P, t, f):
        C = lambda *k: curve(f, list(k)); lz, ly, lr = low; z = C((0, 0), (5, .10, 'out'), (17, lz*.7, 'in'), (20, lz*.5, 'out'), (23, lz, 'in'), (36, lz)); sp = C((0, 0), (5, 30), (17, 250), (23, 285, 'out'), (36, 290))
        P.loc('Body', C((0, 0), (17, .10), (36, .13)), C((0, 0), (6, .12), (36, .16)), z); P.rot('Body', C((0, 0), (5, -24, 'out'), (17, 12), (20, -6), (23, ly+2), (36, ly)), C((0, 0), (5, 12), (17, -14), (20, -4), (23, lr), (36, lr)), sp)
        for s in 'LR': P.rot('ArmA_'+s, C((0, 0), (5, -30), (17, -34), (23, armfall[0]), (36, armfall[0]))); P.rot('ArmB_'+s, C((0, 0), (5, -40), (17, -46), (23, armfall[1]), (36, armfall[1])))
        claws(P, C((0, 6), (5, 40), (20, 20), (36, 4))); k = C((3, 0), (17, 1), (36, 1)); P.rot('Eye', C((0, 0), (17, -10), (23, 20), (36, 22))); P.scale('Core', C((0, 1), (5, 1.25), (12, .5), (15, 1.1), (20, .3), (27, .6), (33, .12), (36, .1))); own(P, 'Death', t, f, .3+1.1*k, k)
    def spawn(P, t, f):
        C = lambda *k: curve(f, list(k)); P.scale('Root', C((0, .04), (9, 1.12, 'out'), (13, .97), (17, 1), (26, 1))); P.loc('Body', 0, 0, C((0, .35), (12, -.05), (18, .03), (26, 0))); P.rot('Body', C((0, 0), (12, 10), (26, 0)), 0, C((0, -300), (14, 0, 'out'), (26, 0)))
        u = C((5, 1), (16, 0), (26, 0)); [hand(P, q, (-.05*u, .10*u, -.02*u), 0, -50*u) for q in 'LR']; claws(P, 6+C((12, 0), (17, 30), (26, 0))); P.scale('Core', C((0, 1.3), (10, 1.25), (20, 1), (26, 1))); own(P, 'Spawn', t, f, C((0, 0), (10, 0), (16, 1.1), (22, .25), (26, .3)), u)
    def ridef(P, t, f):
        a = 2*pi*t; P.scale('Root', .70); P.loc('Body', ride[0], ride[1], ride[2]+.004*max(0, sin(4*a))); P.rot('Body', ridelean+1.2*sin(2*a), 1.5*sin(a), 0); P.rot('Eye', -ridelean*.7+2*sin(2*a), 0, 16*ac.spline(t, [(0, 0), (.15, 1), (.35, 1), (.55, -1), (.75, -1), (1, 0)]))
        for s, o in (('L', 0), ('R', pi)): hand(P, s, (-.03, .10+.006*sin(a+o), .02+.012*sin(a+o)), 14, 10)
        claws(P, -4); P.scale('Core', 1+.06*sin(2*a)); own(P, 'Ride', t, f, .05+.03*sin(2*a), 0)
    return clips(idle, move, work, hit, cast, death, spawn, ridef)
def clips(*fn): return list(zip(('Idle', 'Move', 'Build', 'Hit', 'Cast', 'Death', 'Spawn', 'Ride'), (120, 30, 40, 9, 22, 36, 26, 60), fn))
# ---------------------------------------------------------------- portrait: same light, lens and size as runner.py
def portrait(ob, arm, name):
    ac.use(arm, 'Idle', 0); s = bpy.context.scene; ac.cycles(160); s.cycles.use_denoising = True; s.render.film_transparent = True; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .55; keep = []
    w = bpy.data.worlds.new('P'); old = s.world; s.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.42, .55, .68, 1); b.inputs[1].default_value = .55; az, el = -34, 24
    def sun(a, e, p, c, ang=5):
        l = bpy.data.lights.new('P', 'SUN'); l.energy = p; l.color = c; l.angle = radians(ang); o = bpy.data.objects.new('P', l); bpy.context.collection.objects.link(o); keep.append(o); o.rotation_euler = Vector((sin(radians(a))*cos(radians(e)), -cos(radians(a))*cos(radians(e)), sin(radians(e)))).to_track_quat('Z', 'Y').to_euler()
    sun(az+48, 46, 4.2, (1, .95, .88)); sun(az+200, 28, 2.6, (.55, .82, 1), 3); sun(az+140, 12, 1.5, (.3, .85, 1), 3); sun(az-60, 14, .9, (.6, .78, 1))
    d = Vector((sin(radians(az))*cos(radians(el)), -cos(radians(az))*cos(radians(el)), sin(radians(el)))); q = d.to_track_quat('Z', 'Y'); X, Y = q@Vector((1, 0, 0)), q@Vector((0, 1, 0)); ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); V = [ob.matrix_world@v.co for v in ev.to_mesh().vertices]
    u = [p.dot(X) for p in V]; v = [p.dot(Y) for p in V]; c = bpy.data.cameras.new('P'); o = bpy.data.objects.new('P', c); bpy.context.collection.objects.link(o); keep.append(o); s.camera = o; o.rotation_euler = q.to_euler(); c.type = 'ORTHO'; c.ortho_scale = max(max(u)-min(u), max(v)-min(v))/.94; o.location = X*(max(u)+min(u))/2+Y*(max(v)+min(v))/2+d*20
    out = ac.ROOT+'/Assets/Hunt/Resources/Portraits/'+name+'.png'; t = OUT+name+'_p.png'; s.render.resolution_x = s.render.resolution_y = 1024; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.filepath = t; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(t); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; a = np.empty(1024*1024*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(1024, 1024, 4); al = a[..., 3:]; k = np.concatenate([a[..., :3]*al, al], 2).reshape(512, 2, 512, 2, 4).mean((1, 3)); k[..., :3] /= np.maximum(k[..., 3:], 1e-4); os.remove(t)
    ac.write_png(out, ac._u8(k)); print('PORTRAIT', out); [bpy.data.objects.remove(x) for x in keep]; s.world = old; s.render.film_transparent = False; s.view_settings.exposure = 0; s.render.image_settings.color_mode = 'RGB'
def main(name, geo, bones, cl, frames, c=(0, 0, .5), d=2.7, mv=(65, 14), zone=ZONES):
    """frames = the six frames of Move on the sheet, mv = their camera"""
    mode = next((m for m in ('look', 'pose', 'make', 'zones', 'faces') if m in sys.argv), 'look'); low = name.lower(); o = geo(); r = ac.rig(o, bones, name)
    for n, fr, fn in cl: ac.action(r, n, fr, fn, False)              # not the loop flag: turning rings end on a symmetric step, not on zero
    views = [(c, d, a, e) for a, e in ((35, 24), (90, 8), (180, 14), (-20, 53))]
    if mode == 'look': ac.use(r, 'Idle', 0); ac.tiles(OUT+low+'_look.png', views+[((0, -.2, .55), 1.5, -30, 20), ((0, .1, .55), 1.6, 145, 32)], 600, 520, 3)
    if mode == 'make': portrait(o, r, name)
    if mode == 'zones': middles(name, zones(o, name, zone))          # only the zone map; the textures stay
    if mode == 'faces': faces(o, r, name)
    if mode in ('look', 'pose', 'make'): ac.ground_check(r, o, -.02, 2)
    if mode in ('look', 'pose'):
        L = [('Move', f) for f in frames]+[('Idle', 30), ('Idle', 58)]+[('Build', 10), ('Build', 30), ('Hit', 2), ('Cast', 6), ('Cast', 10), ('Death', 8), ('Death', 17), ('Death', 36), ('Spawn', 6), ('Spawn', 13), ('Ride', 0), ('Ride', 20)]
        ac.tiles(OUT+low+'_pose.png', [(c, d*1.1, *(mv if n == 'Move' else (35, 22)))for n, f in L], 380, 330, 5, setup=lambda i: ac.use(r, *L[i]))
    if mode == 'make':
        r.animation_data.action = None
        for pb in r.pose.bones: pb.matrix_basis.identity()
        bpy.context.view_layer.update(); z = zones(o, name, zone); ac.bake(o, name, 4096, 16, 1); middles(name, z); half(name, 'Emission'); half(name, 'Mask'); ac.export_fbx(name, r, o)
        ac.use(r, 'Idle', 0); ac.tiles(OUT+low+'_a.png', views, 480, 420, 4); L = frames; ac.tiles(OUT+low+'_b.png', [(c, d*1.05, *mv)]*6, 320, 280, 6, setup=lambda i: ac.use(r, 'Move', L[i])); ac.verify(name)
