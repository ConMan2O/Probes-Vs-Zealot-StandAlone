"""Title screen environment: broken ring gate, foundry deck, cliffs with crystal veins, towers, wrecks and a ship.
Blender x right, y into the picture, z up, metres. Surfaces are textured in the game shader (Hunt/MenuStage) from the shared
ground layers, so vertices carry only colour data: r id/16, g ambient occlusion, b edge wear, a random value.
blender -b --factory-startup -P kit.py -- <out folder> [preview]"""
import bpy, bmesh, sys, os, math, random, numpy as np
from math import sin, cos, radians, pi
from mathutils import Vector, Matrix, noise
sys.path.insert(0, (__import__('os').path.abspath(__file__).replace(chr(92),'/').split('/ArtSource/')[0]+"/ArtSource/art-common")); import ac
A = sys.argv[sys.argv.index('--')+1:]; OUT = A[0]
ID = dict(hull=0, panel=1, trim=2, black=3, rock=4, crystal=5, teal=6, ember=7, window=8, gate=9, paint=10, rust=11, plate=12, warn=13)
bpy.ops.wm.read_factory_settings(use_empty=True)
made = []
class Part(ac.Kit):
    def __init__(s, name, seed=1): super().__init__(name, seed=seed, clear=False)
    def done(s, cell=6., pivot=(0, 0, 0)):
        """join, cut long faces so occlusion has vertices to live on, tag corners, smooth"""
        V = []; F = []; idx = []; rnd = []
        for p in s.parts:
            for m in ((0, 1) if p['mirror'] else (0,)):
                o = len(V); V += [(-w[0], w[1], w[2]) if m else w for _, w in p['v']]
                for f in p['f']: F.append([o+i for i in (reversed(f) if m else f)]); idx.append(ID[p['role']]); rnd.append(p['rand'])
        me = bpy.data.meshes.new(s.name); me.from_pydata([tuple(Vector(v)-Vector(pivot)) for v in V], [], F); ob = bpy.data.objects.new(s.name, me); bpy.context.collection.objects.link(ob); ob.location = pivot
        bm = bmesh.new(); bm.from_mesh(me); I = bm.faces.layers.int.new('id'); R = bm.faces.layers.float.new('rnd'); W = bm.faces.layers.float.new('wear')
        bm.faces.ensure_lookup_table()
        for f, i, r in zip(bm.faces, idx, rnd):
            f[I] = i; f[R] = r
            es = sorted(e.calc_length() for e in f.edges); f[W] = 1. if i != 4 and len(f.verts) <= 4 and es[0] < .22*es[-1] and es[0] < .8 else 0.
        for _ in range(4):
            ed = [e for e in bm.edges if e.calc_length() > cell*2]
            if not ed: break
            bmesh.ops.subdivide_edges(bm, edges=ed, cuts=1, use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        for f in bm.faces: f.smooth = True
        for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < radians(80 if e.link_faces[0][I] == 4 else 42)
        bm.to_mesh(me); bm.free(); made.append(ob); return ob
R = random.Random(7)
def rr(a, b): return a+(b-a)*R.random()

# ---------------------------------------------------------------- gate: ring of radius 40 at (0,150,22)
GC = Vector((0, 150, 22)); RO, RI = 40., 33.
gone = (18, 74)              # degrees of the missing arc: 0 = right, 90 = top
def ringframe(k, a, r=0.): return k.group(rot=(0, -a, 0), loc=(r*cos(radians(a)), 0, r*sin(radians(a))))   # local x outward, y through, z along the arc
def segment(k, a0, a1, rich=True):
    n = max(2, int((a1-a0)/3)); am = (a0+a1)/2
    k.ring('hull', 'g', 38.6, 34.2, 7.0, rot=(0, 0, 0), arc=(-a1, -a0), bevel=.25, verts=120, axis='Y')
    k.ring('panel', 'g', 40, 38.0, 5.0, arc=(-a1+.5, -a0-.5), bevel=.35, verts=120, axis='Y')
    for y in (-3.3, 3.3):
        k.ring('panel', 'g', 39.0, 36.4, 1.3, loc=(0, y, 0), arc=(-a1+.8, -a0-.8), bevel=.22, verts=120, axis='Y')
        k.ring('trim', 'g', 35.6, 34.9, 1.0, loc=(0, y, 0), arc=(-a1+.3, -a0-.3), bevel=.12, verts=120, axis='Y')
        k.ring('gate', 'g', 36.25, 35.75, .5, loc=(0, y*1.08, 0), arc=(-a1+1.2, -a0-1.2), bevel=.05, verts=120, axis='Y')
    k.ring('gate', 'g', 34.25, 33.9, 1.6, arc=(-a1+1.2, -a0-1.2), bevel=.05, verts=120, axis='Y')
    if rich:
        for i in range(n*2):
            a = a0+1.5+(a1-a0-3)*(i+.5)/(n*2)
            with ringframe(k, a, 39.6): k.box(R.choice(('hull', 'panel', 'trim')), 'g', (rr(.6, 1.7), rr(1, 3.6), rr(.7, 1.7)), (rr(.2, .6), rr(-1.4, 1.4), 0), bevel=.12)
            if R.random() < .7:
                with ringframe(k, a, 37.6): k.box(R.choice(('hull', 'black', 'paint', 'trim')), 'g', (rr(.8, 1.7), .5, rr(.5, 1.5)), (0, R.choice((-4.1, 4.1)), 0), bevel=.1)
def clamp(k, a, big=1.):
    with ringframe(k, a, 37):
        k.box('hull', 'g', (9.2*big, 9.8, 3.4), bevel=.5, taper=(.96, .92)); k.box('panel', 'g', (6.6*big, 11.0, 2.0), (.9, 0, 0), bevel=.4)
        k.box('trim', 'g', (2.4, 6.0, 4.6), (4.3*big, 0, 0), bevel=.35, taper=(1, .8)); k.box('paint', 'g', (1.3, 11.3, .7), (2.0, 0, 0), bevel=.08)
        for y in (-5.6, 5.6): k.cyl('gate', 'g', .75, .3, (-1.4, y, 0), axis='Y', bevel=.04, verts=16); k.cyl('trim', 'g', 1.15, .22, (-1.4, y*.99, 0), axis='Y', bevel=.05, verts=16)
        k.prism('hull', 'g', [(-3.2, -1.6), (-7.4, -.35), (-7.4, .35), (-3.2, 1.6)], 3.4, bevel=.2); k.box('gate', 'g', (2.6, 1.0, .5), (-6.3, 0, 0), bevel=.06)
def torn(k, a, side):
    """ragged end: bent girders, plates and hanging cables"""
    for i in range(16):
        with ringframe(k, a, rr(33.6, 39.8)):
            L = rr(2, 6.5); k.box(R.choice(('hull', 'trim', 'rust', 'panel')), 'g', (rr(.25, 1.0), rr(.25, 1.4), L), (0, rr(-3.2, 3.2), side*L*.35), rot=(rr(-14, 14), rr(-16, 16), rr(0, 40)), bevel=.08)
    for i in range(7):
        b = radians(a); r = rr(34.5, 39); p = Vector((r*cos(b), rr(-3, 3), r*sin(b))); L = rr(5, 17); s = rr(-1, 1)*2
        k.tube('black', 'g', [p, p+Vector((side*-.6+s*.2, .3, -L*.35)), p+Vector((s*.6, 0, -L*.75)), p+Vector((s, 0, -L))], rr(.10, .24), verts=6)
k = Part('Gate', 3)
with k.group(loc=GC):
    for a0, a1 in ((74, 100), (100, 130), (130, 160), (160, 190), (190, 215), (325, 350), (350, 378)): segment(k, a0+1.4, a1-1.4)
    segment(k, 215, 325, False)
    for a in (100, 130, 160, 190, 215, 325, 350): clamp(k, a)
    torn(k, 74, -1); torn(k, 18, 1)
    # a cracked, slipped plate on the left shoulder
    with k.group(rot=(0, 5, 0), loc=(-1.2, -1.2, 1.5)): k.ring('panel', 'g', 41.2, 39.6, 4.4, arc=(-146, -133), bevel=.3, verts=120, axis='Y')
# buttresses that carry the ring on both sides of the bridge
for sx in (-1, 1):
    with k.group(loc=(sx*33, 150, 0), scale=(sx, 1, 1)):
        k.prism('hull', 'g', [(-9, -60), (13, -60), (11, 2), (5, 24), (1, 24), (-5, 6)], 13, bevel=.6)
        k.prism('panel', 'g', [(-3, -8), (10, -30), (9, 1), (4.5, 20), (1.5, 20), (-3, 6)], 15.4, bevel=.5)
        k.prism('trim', 'g', [(8, -20), (17, -34), (16, -2), (8.4, 15)], 6, bevel=.5)
        for z in (-14, -5, 4): k.box('black', 'g', (6.5, 16.2, 2.0), (3.6, 0, z), bevel=.2); k.box('ember' if sx > 0 else 'teal', 'g', (4.6, 16.5, .35), (3.6, 0, z), bevel=.05)
        k.box('paint', 'g', (9, 15.9, 1.2), (3.4, 0, 10), bevel=.1)
        for i in range(26): k.box(R.choice(('hull', 'panel', 'trim', 'black')), 'g', (rr(.8, 3), rr(.6, 1.6), rr(.8, 4)), (rr(-4, 9), -7.5, rr(-40, 4)), bevel=.12)
        k.cyl('hull', 'g', 1.0, 34, (13.5, -2, 8), verts=12, bevel=.1); k.cyl('trim', 'g', .3, 14, (13.5, -2, 30), verts=8, bevel=.05); k.box('ember', 'g', (.7, .7, .7), (13.5, -2, 37.4), bevel=.05)
k.done(6)
# drifting pieces of the missing arc, each with its own pivot
for i, (a, r, tilt, span) in enumerate(((30, 41.5, 11, 9), (45, 46, -16, 12), (60, 42.5, 22, 7), (69, 37.5, -30, 3.4), (37, 36.5, 40, 3))):
    k = Part('Chunk%d' % i, 20+i); b = radians(a); c = GC+Vector((r*cos(b), rr(-5, 5), r*sin(b)))
    with k.group(loc=c, rot=(tilt, tilt*.6, tilt*.4)):
        with k.group(loc=(-37*cos(b), 0, -37*sin(b))):
            segment(k, a-span/2, a+span/2); torn(k, a-span/2, -1); torn(k, a+span/2, 1)
    k.done(5, c)

# ---------------------------------------------------------------- foreground plaza and the bridge
k = Part('Deck', 5)
def slab(x0, x1, y0, y1, z=0, th=1.2, role='plate'): k.box(role, 'g', (x1-x0, y1-y0, th), ((x0+x1)/2, (y0+y1)/2, z-th/2), bevel=.03)
slab(-11, 11, -16, 24); slab(-4.6, 4.6, 24, 118)
# edge beams under the plaza
for sx in (-1, 1):
    k.box('hull', 'g', (1.4, 39, 2.4), (sx*10.6, 4, -2.3), bevel=.15); k.box('hull', 'g', (.9, 93, 2.0), (sx*4.4, 71, -2.0), bevel=.15)
k.done(3)
k = Part('Rails', 6)        # everything the wet floor mirrors
# raised kerbs with recessed light channels lead the eye to the gate
for sx in (-1, 1):
    for y0, y1, x in ((-16, 24, 11), (24, 118, 4.6)):
        n = int((y1-y0)/4)
        for i in range(n):
            y = y0+(i+.5)*(y1-y0)/n
            if sx > 0 and x > 9 and i in (6, 7): continue
            k.box('hull', 'g', (.9, 3.9, .42), (sx*(x+.15), y, .20), bevel=.06, taper=(.72, .985)); k.box('trim', 'g', (.35, 3.0, .10), (sx*(x+.15), y, .43), bevel=.02)
            k.box('teal' if sx < 0 else 'ember', 'g', (.05, 2.6, .05), (sx*(x-.31), y, .16), bevel=.01)
    # posts and cables
    for i in range(9):
        y = -10+i*4; x = sx*11.3
        if y > 23: x = sx*4.9
        k.box('hull', 'g', (.24, .30, 1.15), (x, y, .75), bevel=.04, taper=(.8, .8)); k.box('trim', 'g', (.34, .42, .12), (x, y, 1.32), bevel=.03); k.box('teal' if sx < 0 else 'ember', 'g', (.06, .32, .05), (x-sx*.17, y, 1.2), bevel=.01)
    for i in range(8):
        y = -10+i*4; x = sx*11.3
        if y >= 20: continue
        for z, d in ((1.18, .16), (.80, .22)):
            if R.random() < .85: k.tube('black', 'g', [(x, y, z), (x+sx*.03, y+1.3, z-d*.8), (x, y+2.7, z-d*.8), (x, y+4, z)], .022, verts=5)
    k.box('trim', 'g', (.5, 39, .5), (sx*11.5, 4, -1.2), bevel=.08)
    for i in range(24): k.box(R.choice(('hull', 'panel', 'trim')), 'g', (rr(.4, .9), rr(.6, 2.2), rr(.4, 1.4)), (sx*11.4, rr(-14, 23), rr(-3, -1.4)), bevel=.06)
for y in (32, 52, 72, 92, 112):          # piers
    k.box('hull', 'g', (12.5, 2.6, 2.2), (0, y, -2.4), bevel=.2, taper=(1, .8)); k.box('hull', 'g', (4.4, 3.4, 70), (0, y, -38), bevel=.3, taper=(.72, 1)); k.box('panel', 'g', (5.0, 1.8, 60), (0, y, -40), bevel=.2)
    for sx in (-1, 1): k.box('hull', 'g', (.7, 1.0, 5.6), (sx*5.2, y, 1.9), bevel=.1, taper=(.55, .7), shear=(-sx*.25, 0)); k.box('teal' if sx < 0 else 'ember', 'g', (.12, .5, 1.5), (sx*4.86, y, 3.2), bevel=.02)
for i in range(20):                       # broken lip at the end of the bridge
    L = rr(1, 5); k.box(R.choice(('hull', 'rust', 'trim')), 'g', (rr(.2, .8), L, rr(.12, .4)), (rr(-4.4, 4.4), 118+L*.3, rr(-1.6, -.1)), rot=(rr(-20, 6), rr(-10, 10), rr(-14, 14)), bevel=.03)
# machinery on the right side of the plaza: a dead coupling, pipes, a fallen girder
with k.group(loc=(8.6, 7.5, 0), rot=(0, 0, -14)):
    k.box('hull', 'g', (3.4, 5.2, .7), (0, 0, .35), bevel=.1); k.box('panel', 'g', (2.6, 3.6, 1.5), (0, .2, 1.4), bevel=.16, taper=(.8, .86)); k.cyl('trim', 'g', .95, 3.0, (0, -.1, 2.3), axis='Y', bevel=.1, verts=24); k.cyl('ember', 'g', .55, 3.08, (0, -.1, 2.3), axis='Y', bevel=.03, verts=20)
    for y in (-1.2, 0, 1.1): k.ring('hull', 'g', 1.12, .9, .28, (0, y, 2.3), axis='Y', bevel=.04, verts=24)
    for i in range(12): k.box(R.choice(('hull', 'black', 'trim', 'paint')), 'g', (rr(.2, .7), rr(.3, .9), rr(.2, .8)), (R.choice((-1.5, 1.5)), rr(-2, 2), rr(.8, 1.7)), bevel=.03)
    k.tube('black', 'g', [(-1.3, -2, .8), (-2.4, -2.6, .3), (-3.1, -1.6, .08), (-3.4, .6, .08), (-4.6, 2, .08)], .09, verts=8); k.tube('black', 'g', [(-1.3, -1.5, .8), (-2.1, -1.9, .3), (-2.7, -.9, .07), (-3.6, .2, .07), (-5.2, .6, .07)], .06, verts=8)
def girder(a, b, w=.7, role='rust'):
    L = (Vector(b)-Vector(a)).length
    with k.along(a, b):
        for x in (-w/2, w/2):
            for y in (-w/2, w/2): k.box(role, 'g', (.11, .11, L), (x, y, L/2), bevel=.015)
        n = int(L/w)
        for i in range(n):
            z = (i+.5)*L/n
            for y in (-w/2, w/2): k.box(role, 'g', (w*1.32, .05, .07), (0, y, z), rot=(0, 45 if i % 2 else -45, 0), bevel=.01)
            for x in (-w/2, w/2): k.box(role, 'g', (.05, w*1.32, .07), (x, 0, z), rot=(45 if i % 2 else -45, 0, 0), bevel=.01)
girder((12.4, 14, -.6), (5.6, 20.6, 3.6)); girder((-13.5, 16, -2), (-9.4, 21, 5.5), .9)
for i in range(70):                      # small rubble, never in the middle of the walkway
    sx = R.choice((-1, 1)); y = rr(-8, 23); x = sx*rr(6.0, 10.6); q = rr(.06, .30)
    k.box(R.choice(('hull', 'rust', 'trim', 'black')), 'g', (q, q*rr(.6, 1.8), q*.5), (x, y, q*.2), rot=(rr(-20, 20), rr(-20, 20), rr(0, 90)), bevel=.012)
k.done(3)

# ---------------------------------------------------------------- foundry skyline: three depth layers
LAMPS = []
def lampat(k, p, warm, size): q = k.stack[-1]@Vector(p); LAMPS.append(f'{q.x:.1f} {q.y:.1f} {q.z:.1f} {int(warm)} {size:.2f}')
def tower(k, x, y, base, h, w, warm, seed):
    q = random.Random(seed); f = lambda a, b: a+(b-a)*q.random(); lamp = 'ember' if warm else 'teal'; kind = q.randrange(4)
    with k.group(loc=(x, y, 0), rot=(0, 0, f(-20, 20))):
        if kind == 0:      # stepped block tower
            z = base
            for i in range(4):
                hh = (h-base)*(.42, .27, .19, .12)[i]; ww = w*(1, .78, .56, .3)[i]; k.box('hull', 'g', (ww, ww*.8, hh), (0, 0, z+hh/2), bevel=ww*.05, taper=(.94, .94)); k.box('panel', 'g', (ww*1.06, ww*.5, hh*.5), (0, 0, z+hh*.45), bevel=ww*.03); k.box('trim', 'g', (ww*1.08, ww*.88, hh*.05), (0, 0, z+hh*.94), bevel=.1); z += hh
            k.cyl('trim', 'g', w*.03, h*.3, (0, 0, h+h*.1), verts=6)
        elif kind == 1:    # chimney with collars
            k.cyl('hull', 'g', w*.5, h-base, (0, 0, (h+base)/2), r2=w*.30, verts=18, bevel=.3)
            for t in (.55, .72, .88, .985): k.ring('trim', 'g', w*(.56-.2*t)+.8, w*.2, w*.09, (0, 0, base+(h-base)*t), verts=18, bevel=.15)
            k.cyl(lamp, 'g', w*.24, .6, (0, 0, h+.1), verts=18, bevel=.05)
            k.box('panel', 'g', (w*1.5, w*.9, h*.35), (w*.3, 0, base+(h-base)*.18), bevel=.5)
        elif kind == 2:    # twin silo with bridge
            for s in (-1, 1): k.cyl('panel', 'g', w*.30, (h-base)*(.9+.1*s), (s*w*.42, 0, base+(h-base)*(.45+.05*s)), verts=16, bevel=.4); k.sphere('hull', 'g', w*.30, (s*w*.42, 0, base+(h-base)*(.9+.1*s)), scale=(1, 1, .6), seg=14)
            k.box('hull', 'g', (w*.9, w*.2, w*.16), (0, 0, base+(h-base)*.62), bevel=.2); k.box(lamp, 'g', (w*.7, w*.21, w*.02), (0, 0, base+(h-base)*.62), bevel=.02)
        else:              # blade tower
            k.prism('hull', 'g', [(-w*.5, base), (w*.5, base), (w*.36, h*.72), (w*.10, h), (-w*.06, h*.97), (-w*.34, h*.55)], w*.45, bevel=.5); k.prism('panel', 'g', [(-w*.34, base), (w*.36, base), (w*.24, h*.6), (-w*.2, h*.5)], w*.62, bevel=.4)
            k.box(lamp, 'g', (w*.03, w*.64, h*.3), (w*.02, 0, h*.35), bevel=.05)
        lampat(k, (0, -w*.1, h*1.0+(h*.25 if kind == 0 else 1)), warm, w*.045)
        if q.random() < .5: lampat(k, (f(-.5, .5)*w, -w*.7, base+f(.6, .85)*(h-base)), q.random() < (.85 if warm else .25), w*.03)
        for i in range(10): k.box(q.choice(('hull', 'panel', 'trim')), 'g', (f(.1, .5)*w, f(.1, .4)*w, f(.03, .12)*h), (f(-.45, .45)*w, -w*.42, base+f(.05, .8)*(h-base)*.8), bevel=.2)
        for i in range(12 if warm else 7):
            if q.random() < .8: k.box('window' if q.random() < .55 else lamp, 'g', (f(.02, .12)*w, .5, f(.10, .5)), (f(-.4, .4)*w, -w*.66, base+f(.15, .8)*(h-base)), bevel=.02)
k = Part('Near', 11)
for x, y, h, w, c, s in ((62, 118, 34, 15, 1, 5), (84, 135, 52, 18, 1, 2), (74, 104, 14, 16, 1, 9), (104, 150, 40, 20, 1, 7), (-108, 190, 40, 18, 0, 3)): tower(k, x, y, -70, h, w, c, s)
with k.group(loc=(58, 100, 0)):          # crane arm over the abyss
    k.box('hull', 'g', (4, 4, 90), (0, 0, -22), bevel=.4); k.box('panel', 'g', (6, 6, 5), (0, 0, 24), bevel=.5); girder((9, 0, 27), (-31, -6, 31), 2.2, 'hull'); k.box('ember', 'g', (.6, .6, .6), (-31, -6, 32.6), bevel=.05)
    for x in (-24, -12): k.tube('black', 'g', [(x, -4, 28), (x, -4, 10)], .12, verts=5)
    k.box('rust', 'g', (3, 3, 2.4), (-24, -4, 9), bevel=.3); k.tube('black', 'g', [(0, 0, 38), (-15, -3, 33), (-30, -6, 31.5)], .15, verts=5); k.box('hull', 'g', (1.4, 1.4, 14), (0, 0, 32), bevel=.2)
k.done(12)
k = Part('Mid', 12); q = random.Random(41)
for i in range(17):
    x = -270+i*33+q.uniform(-9, 9); y = q.uniform(255, 330); near = abs(x) < 48
    tower(k, x, y, -80, (q.uniform(8, 20) if near else q.uniform(26, 66)+max(0, x)*.10), q.uniform(16, 27), x > 20, 100+i)
k.done(30)
k = Part('Far', 13)
for i in range(26):
    x = -560+i*44+q.uniform(-14, 14); tower(k, x, q.uniform(470, 600), -90, q.uniform(24, 60)+(55 if 9 < i % 13 < 12 else 0)+max(0, x)*.06 if abs(x+20) > 95 else q.uniform(4, 16), q.uniform(24, 44), x > 40, 300+i)
k.done(60)

# ---------------------------------------------------------------- cliffs
def cliff(name, seed, loc, size, lean, veins, res=(230, 110), island=False):
    """a rock wall: grid wrapped round a rough column, pushed by layered noise, with strata and crystal seams"""
    k = Part(name, seed); nx, nz = res; V = []; F = []; o = Vector((seed*13.7, seed*5.1, seed*2.3)); sx, sy, sz = size
    for j in range(nz+1):
        v = j/nz; z = -1+2*v
        for i in range(nx):
            a = 2*pi*i/nx; d = Vector((cos(a), sin(a), 0)); prof = (1.12-.42*v**1.7) if v < .97 else .30
            if island: prof = (.06+1.02*min(1, v/.80)**.62) if v < .90 else 1.0-(v-.90)*2.6      # hanging root, flat crown
            p = Vector((d.x*1.6, d.y*1.6, z*2.3))+o
            n1 = noise.fractal(p*.9, 1.0, 2.0, 3)*.36; rid = 1-abs(noise.noise(p*1.9)); n2 = (rid**3-.35)*.30; n3 = noise.fractal(p*5, .9, 2.1, 4)*.045
            st = (abs(((z*5.5+noise.noise(p*.7)*1.2) % 1)-.5)*2); strata = (.06 if st > .72 else 0)*(.5+rid)*(.3 if island else 1)
            r = prof+(n1+n2)*(min(1, v*2.2)*.62 if island else 1)+n3-strata; top = (noise.fractal(p*1.4, 1, 2, 3)*.22 if v > .8 else 0)
            V.append((d.x*r*sx+lean[0]*v*sx, d.y*r*sy+lean[1]*v*sy, (z+top)*sz))
    for j in range(nz):
        for i in range(nx): F.append((j*nx+i, j*nx+(i+1) % nx, (j+1)*nx+(i+1) % nx, (j+1)*nx+i))
    F.append([nz*nx+i for i in range(nx)]); F.append([i for i in reversed(range(nx))])
    with k.group(loc=loc):
        k.mesh('rock', 'g', V, F)
        q = random.Random(seed*7)
        def shard(p, dr, L, w):
            a = p-dr*L*.22
            with k.along(a, a+dr*L, (1, 0, 0) if abs(dr.x) < .9 else (0, 1, 0)): k.lathe('crystal', 'g', [(w*.7, 0), (w, L*.25), (w*.86, L*.80), (w*.25, L*.97), (0, L)], verts=6, rot=(0, 0, q.uniform(0, 60)))
        big = sx > 10
        for c in range(veins):            # a tall burst with a seam of small shards trailing away from it
            i = int(nx*(.60+.32*q.random())); j = int(nz*(q.uniform(.70, .93) if big else q.uniform(.45, .7))); p = Vector(V[j*nx+i]); out = Vector((p.x/sx, p.y/sy, .25)).normalized(); K = q.uniform(.7, 1.25)*(1 if big else .4)
            for m in range(11):
                dr = (out+Vector((q.uniform(-.75, .75), q.uniform(-.4, .4), q.uniform(-.25, .95)))).normalized(); L = K*(9.5-m*.62)*q.uniform(.7, 1.1); shard(p+Vector((q.uniform(-1.6, 1.6), 0, q.uniform(-1.4, 1.4)))*K, dr, L, L*q.uniform(.065, .10))
            if big: g = Vector(loc)+p+out*3; LAMPS.append(f'{g.x:.1f} {g.y:.1f} {g.z+1:.1f} 2 {K*2.6:.2f}')
            for s in range(q.randrange(18, 34)):
                i = (i+q.choice((0, 1, 1))) % nx; j = max(2, min(nz-2, j+q.choice((-1, -1, 0, 1)))); p = Vector(V[j*nx+i]); out = Vector((p.x/sx, p.y/sy, .4)).normalized()
                for m in range(2): L = q.uniform(.5, 2.2)*(1 if big else .4); shard(p+Vector((q.uniform(-.8, .8), 0, q.uniform(-.8, .8))), (out+Vector((q.uniform(-.7, .7), q.uniform(-.4, .4), q.uniform(-.2, .8)))).normalized(), L, L*.12)
    return k.done(40)
cliff('CliffA', 2, (-66, 96, -26), (24, 22, 50), (-.10, .1), 7)
cliff('CliffB', 3, (-112, 128, -20), (34, 28, 62), (-.05, .1), 6)
cliff('CliffC', 5, (-36, 178, -42), (17, 16, 44), (.10, 0), 4, (150, 80))
cliff('CliffD', 7, (128, 205, -34), (40, 30, 66), (.12, .1), 0, (150, 70))
cliff('Rock', 9, (0, 0, 0), (7, 6, 9), (.12, 0), 2, (120, 70), True)      # free hanging island, placed by the game

# ---------------------------------------------------------------- the ship that passes now and then
k = Part('Ship', 15)
k.prism('hull', 'g', [(-15, 0), (-9, 3), (6, 3.6), (17, .6), (17, -.4), (8, -3), (-11, -3)], 6, axis='Y', bevel=.4); k.prism('panel', 'g', [(-12, 1), (-7, 5.4), (0, 5.8), (5, 3)], 3.4, bevel=.4)
for s in (-1, 1): k.prism('trim', 'g', [(-15, -.6), (-3, 1.4), (4, .6), (-7, -1.8)], 2.2, loc=(0, s*4.6, 0), bevel=.3); k.cyl('ember', 'g', 1.1, .3, (-15.4, s*4.4, -.4), axis='X', verts=14, bevel=.05)
k.cyl('ember', 'g', 1.7, .3, (-15.3, 0, .2), axis='X', verts=16, bevel=.05)
for i in range(9): k.box('window', 'g', (.9, .2, .22), (-6+i*1.9, -3.05, .7), bevel=.02)
k.done(5)

# ---------------------------------------------------------------- occlusion, vertex data, export
ac.cycles(48); s = bpy.context.scene; s.world = bpy.data.worlds.new('W'); m = bpy.data.materials.new('MenuStage'); m.use_nodes = True
tris = 0
for ob in made:
    me = ob.data; me.materials.clear(); me.materials.append(m)
    a = me.color_attributes.new('AO', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = a
big = {'Gate': 9, 'Mid': 22, 'Far': 30, 'Near': 12, 'CliffA': 14, 'CliffB': 16, 'CliffC': 12, 'CliffD': 16, 'Deck': 1.4, 'Rails': 1.2, 'Ship': 4, 'Rock': 5}
for ob in made:
    for o in made: o.hide_render = o is not ob
    s.world.light_settings.distance = big.get(ob.name, 6); ac._select(ob); bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    me = ob.data; n = len(me.loops); c = np.empty(n*4, np.float32); me.color_attributes['AO'].data.foreach_get('color', c); ao = c.reshape(-1, 4)[:, 0]
    tot = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', tot); g = lambda nm: np.array([x.value for x in me.attributes[nm].data])
    out = np.stack([np.repeat(g('id')/16., tot), ao, np.repeat(g('wear'), tot), np.repeat(g('rnd'), tot)], 1).astype(np.float32)
    for nm in ('AO', 'id', 'wear', 'rnd'): me.attributes.remove(me.attributes[nm])
    b = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); b.data.foreach_set('color_srgb', out.ravel()); me.color_attributes.active_color = b
    w = ob.modifiers.new('WN', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 60; bpy.ops.object.modifier_apply(modifier='WN')
    t = sum(len(p.vertices)-2 for p in me.polygons); tris += t; print('KIT', ob.name, t, 'ao', round(float(ao.mean()), 2), tuple(round(x) for x in ob.dimensions))
print('KIT total', tris, 'lamps', len(LAMPS)); open(OUT+'/MenuLamps.txt', 'w').write('\n'.join(LAMPS))
for o in made: o.hide_render = False
ac._select(*made)
bpy.ops.export_scene.fbx(filepath=OUT+'/MenuKit.fbx', use_selection=True, object_types={'MESH'}, axis_forward='-Z', axis_up='Y', apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', mesh_smooth_type='OFF', use_tspace=False, use_triangles=True, colors_type='SRGB', path_mode='STRIP', bake_anim=False)
print('KIT fbx', os.path.getsize(OUT+'/MenuKit.fbx')//1024, 'KB')
bpy.ops.wm.save_as_mainfile(filepath=os.path.dirname(os.path.abspath(__file__))+'/MenuKit.blend')
if len(A) > 1:
    w = s.world; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.2, .3, .42, 1)
    nt = m.node_tree; ca = nt.nodes.new('ShaderNodeVertexColor'); ca.layer_name = 'Col'; sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(ca.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[1], nt.nodes['Principled BSDF'].inputs['Base Color'])
    s.render.engine = 'BLENDER_EEVEE'; l = bpy.data.lights.new('S', 'SUN'); l.energy = 3; lo = bpy.data.objects.new('S', l); lo.rotation_euler = (radians(50), 0, radians(35)); bpy.context.collection.objects.link(lo)
    bpy.data.objects['Rock'].location = (-30, 60, 10); bpy.data.objects['Ship'].location = (30, 90, 45)
    c = bpy.data.cameras.new('C'); co = bpy.data.objects.new('C', c); bpy.context.collection.objects.link(co); s.camera = co; c.sensor_fit = 'VERTICAL'; c.clip_end = 2000
    s.render.resolution_x = 1280; s.render.resolution_y = 720
    for i, (loc, to, fov) in enumerate((((-3, -9, 1.5), (-20, 60, 7.), 30), ((-60, 60, 30), (0, 150, 20), 50), ((-6, -14, 6), (2, 10, 0), 50))):
        co.location = loc; co.rotation_euler = (Vector(to)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); c.angle_y = radians(fov); s.render.filepath = f'{A[1]}/kit{i}.png'; bpy.ops.render.render(write_still=True)
