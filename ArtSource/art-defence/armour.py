"""Parts shared by the defence set, on top of grim.py: plated hulls, guns, clamps, chains and the spawn/death clips.
Everything is authored in real metres (x right, -y front, z up); defence.py divides by the game scale after the bake."""
import ac, grim
from math import sin, cos, pi, radians
from mathutils import Vector, Matrix
ac.CUSTOM['lamp'] = lambda N, c: dict(color=ac.hexlin('2f7f88'), metal=0., rough=.4, emis=N.vm('SCALE', ac.hexlin('58cfd8'), scale=.50), height=0.)
ac.CUSTOM['amber'] = lambda N, c: dict(color=ac.hexlin('8a5a20'), metal=0., rough=.4, emis=N.vm('SCALE', ac.hexlin('ffa040'), scale=.40), height=0.)
ac.CUSTOM['seam'] = lambda N, c: dict(color=ac.hexlin('143238'), metal=0., rough=.45, emis=N.vm('SCALE', ac.hexlin('58cfd8'), scale=.045), height=0.)      # wall line, barely lit

class Kit(grim.Kit):
    """grim's looks with roundness spent by size: big edges get two bevel steps, small parts one, thin pipes few sides"""
    wide = .017; cheap = False
    def _put(s, bm, role, bone, loc, rot, bevel, segs, mirror, detail, angle=25): return ac.Kit._put(s, bm, role, bone, loc, rot, bevel, max(segs, 2 if bevel >= s.wide else 1), mirror, detail, angle)
    def cyl(s, role, bone, r, *a, verts=20, bevel=.008, **k): return ac.Kit.cyl(s, role, bone, r, *a, verts=verts if verts < 9 else min(verts, 10) if r < .045 else max(verts, 12) if r < .1 else max(verts, 20), bevel=bevel if r > .03 else 0, **k)
    def ring(s, role, bone, r, *a, verts=28, bevel=.008, **k): return ac.Kit.ring(s, role, bone, r, *a, verts=max(verts, 20) if r > .1 else 14, bevel=bevel, **k)
    def lathe(s, *a, verts=20, **k): return ac.Kit.lathe(s, *a, verts=max(verts, 18), **k)
    def tube(s, role, bone, pts, r, verts=8, smooth=True, steps=4, **k): return ac.Kit.tube(s, role, bone, pts, r, 6 if r < .025 else 8, smooth, steps=min(steps, 4), **k)

def cut(a, b, c):
    return [(a, -b+c), (a, b-c), (a-c, b), (-a+c, b), (-a, b-c), (-a, -b+c), (-a+c, -b), (a-c, -b)]
def mass(k, role, bone, rows, at=(0, 0), bevel=.03, detail=True):
    """block from stacked cut-corner sections. rows [(z, half x, half y, corner cut[, y shift])]"""
    V = []; F = []
    for r in rows:
        z, a, b, c = r[:4]; dy = r[4] if len(r) > 4 else 0
        V += [(x+at[0], y+at[1]+dy, z) for x, y in cut(a, b, c)]
    for i in range(len(rows)-1):
        for j in range(8): m = (j+1) % 8; F.append((i*8+j, i*8+m, i*8+8+m, i*8+8+j))
    F += [tuple(range(8))[::-1], tuple(len(V)-8+j for j in range(8))]
    k.mesh(role, bone, V, F, bevel=bevel, detail=detail)
FACE = dict(R=0, BR=1, B=2, BL=3, L=4, FL=5, F=6, FR=7)
class Hull:
    """faces of a stacked cut-corner body, to hang separate plates on. f('F', 1) = front face of the second storey"""
    def __init__(s, rows, at=(0, 0)): s.rows = rows; s.at = at
    def p(s, i, j):
        z, a, b, c = s.rows[i][:4]; dy = s.rows[i][4] if len(s.rows[i]) > 4 else 0; x, y = cut(a, b, c)[j % 8]; return Vector((x+s.at[0], y+s.at[1]+dy, z))
    def f(s, side, i=0): j = FACE[side]; return [s.p(i, j), s.p(i, j+1), s.p(i+1, j+1), s.p(i+1, j)]
    def top(s): return [s.p(len(s.rows)-1, j) for j in range(8)]
    def core(s, k, role, bone, d=.035, bevel=.02):
        """the dark body behind the plates"""
        R = [(r[0], r[1]-d, r[2]-d, r[3], *r[4:]) for r in s.rows]; z = list(R[-1]); z[0] -= d; R[-1] = tuple(z); mass(k, role, bone, R, s.at, bevel, False)
def sub(q, u0, u1, v0=0., v1=1.):
    """part of a quad; u left to right, v bottom to top as seen from outside"""
    at = lambda u, v: (q[0]*(1-u)+q[1]*u)*(1-v)+(q[3]*(1-u)+q[2]*u)*v
    return [at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)]
def normal(q):
    n = Vector()
    for a, b in zip(q, q[1:]+q[:1]): n += a.cross(b)
    return n.normalized()
def plate(k, role, bone, q, th=.05, gap=.024, lift=0., cut=.16, bevel=.012, detail=True, skew=None):
    """one loose armour plate over polygon q: shrunk by half the gap, corners cut, rounded edge. cut may be one number per corner"""
    n = normal(q); m = len(q); E = [(q[(i+1) % m]-q[i]) for i in range(m)]; short = min(e.length for e in E); D = [e.normalized() for e in E]; pts = []
    for i in range(m):
        a, b = D[i-1], D[i]; ia, ib = n.cross(a), n.cross(b); p = q[i]+(ia+ib)*(gap/2/max(.2, 1+ia.dot(ib))); c = (cut[i] if isinstance(cut, (tuple, list)) else cut)*short
        pts += [p-a*c, p+b*c] if c > 1e-4 else [p]
    V = [p+n*lift for p in pts]+[p+n*(lift-th) for p in pts]; N = len(pts)
    k.mesh(role, bone, [tuple(v) for v in V], [tuple(range(N)), tuple(range(2*N-1, N-1, -1))]+[(i, i+N, (i+1) % N+N, (i+1) % N) for i in range(N)], bevel=bevel, detail=detail)
def on(q, u, v, lift=0.): return sub(q, u, u, v, v)[0]+normal(q)*lift
def stud(k, bone, pts, n=(0, 0, 1), r=.022, role='steel_worn', mirror=False):
    """cheap bolt head on a washer"""
    if k.cheap: r *= 1.2
    for p in pts:
        k.stack.append(k.stack[-1]@Matrix.Translation(Vector(p))@Vector(n).to_track_quat('Z', 'Y').to_matrix().to_4x4())
        ac.Kit.cyl(k, role, bone, r, r*1.5, (0, 0, r*.3), verts=6, bevel=0 if k.cheap else r*.2, mirror=mirror, detail=False); k.cheap or ac.Kit.cyl(k, 'black_steel', bone, r*1.5, r*.5, verts=9, bevel=0, mirror=mirror, detail=False); k.stack.pop()
def studs(k, bone, q, uv, lift=0., r=.022, **a): stud(k, bone, [on(q, u, v, lift) for u, v in uv], normal(q), r, **a)
def chain(k, role, bone, pts, n, size):
    """belt of links along a smooth line"""
    P = [Vector(p) for p in grim._smooth(pts, 12)]; L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1]+(b-a).length)
    def at(d):
        for i in range(len(P)-1):
            if d <= L[i+1]: return P[i].lerp(P[i+1], (d-L[i])/max(1e-6, L[i+1]-L[i]))
        return P[-1]
    for i in range(n):
        a, b = at(L[-1]*(i+.08)/n), at(L[-1]*(i+.92)/n)
        with k.along(a, b): ac.Kit.box(k, role, bone, (size[0], size[1], (b-a).length), (0, 0, (b-a).length/2), bevel=.008, segs=1, detail=False)
def clamp_ring(k, bone, r, w, loc, axis='Y', role='black_steel', **a): ac.Kit.ring(k, role, bone, r*1.16, r*.94, w, loc, axis=axis, bevel=0 if w < .034 else w*.18, verts=20, detail=False, **a)
def eye(k, bone, r, loc, rot=(0, 0, 0), glow='lens_cyan'):
    """small optic: hood, dark glass, faint iris"""
    with k.group(loc=loc, rot=rot):
        ac.Kit.ring(k, 'black_steel', bone, r*1.3, r*.9, r*.9, axis='Y', bevel=r*.08, verts=16, detail=False); ac.Kit.cyl(k, 'char', bone, r*.95, r*.2, (0, r*.3, 0), axis='Y', bevel=0, verts=12, detail=False); ac.Kit.sphere(k, glow, bone, r*.40, (0, r*.14, 0), scale=(1, .6, 1), seg=8)
def cannon(k, bone, x, z, y0, y1, r, brake=.24, sleeve=.46, mirror=False, paint='slate', rings=3):
    """tube, painted heat sleeve with clamps, open muzzle brake with a real bore"""
    a = dict(axis='Y', mirror=mirror, detail=False); L = y0-y1; e = y1+brake
    k.lathe('gunmetal', bone, [(r*1.12, 0), (r*1.10, L*.3), (r*.92, L*.62), (r*.90, L-brake), (0, L-brake)], (x, y0, z), (180, 0, 0), verts=14, bevel=0, **a)
    k.cyl(paint, bone, r*1.42, L*sleeve, (x, y0-L*sleeve/2, z), bevel=r*.16, verts=14, **a)
    for i in range(rings): clamp_ring(k, bone, r*1.42, r*(.34 if i < rings-1 else .60), (x, y0-(L*sleeve*(.10+.80*i/max(1, rings-1)) if i < rings-1 else L*sleeve-r*.52), z), mirror=mirror, role='black_steel' if i < rings-1 else 'bone_dark')          # pale band: the barrel's direction reads from far off
    n = 3
    for i in range(n+1):
        k.ring('steel_worn' if i else 'black_steel', bone, r*(1.62 if i else 1.36), r*.62, brake*.13, (x, e-brake*(.02+.94*i/n), z), bevel=r*.06, verts=14, **a)
    k.cyl('char', bone, r*.60, brake*.55, (x, e-brake*.30, z), bevel=0, verts=10, **a)
    for i in range(4):
        with k.group(loc=(x, 0, z), rot=(0, 45+90*i, 0)): k.box('steel_worn', bone, (r*.42, brake*.98, r*.34), (0, e-brake/2, r*1.26), bevel=r*.08, mirror=False, detail=False)
    if mirror:
        for i in range(4):
            with k.group(loc=(-x, 0, z), rot=(0, 45+90*i, 0)): k.box('steel_worn', bone[:-1]+'R', (r*.42, brake*.98, r*.34), (0, e-brake/2, r*1.26), bevel=r*.08, detail=False)
def box_lid(k, role, bone, size, loc, rot=(0, 0, 0)):
    """stowage box: body, overlapping lid, two latches"""
    x, y, z = size
    with k.group(loc=loc, rot=rot):
        k.box(role, bone, (x, y, z*.72), (0, 0, -z*.14), bevel=.014, detail=False); k.box(role, bone, (x*1.05, y*1.07, z*.26), (0, 0, z*.37), bevel=.014, detail=False)
        for s in (-1, 1): k.box('steel_worn', bone, (x*.10, .016, z*.30), (s*x*.28, -y*.53, z*.18), bevel=.004, detail=False)
def spin(k, n, off=0.):
    for i in range(n):
        with k.group(rot=(0, 0, off+i*360/n)): yield i

# ------------------------------------------------------------------ clips
def clamp(x): return max(0., min(1., x))
def ease(t, a, b): return ac.curve(clamp((t-a)/(b-a)), [(0, 0), (1, 1, 'out')])
def settle(t, a, b): return ac.curve(clamp((t-a)/(b-a)), [(0, 0), (.72, 1.0, 'smooth'), (.86, .985), (1, 1)])
def spawn(arm, parts, G):
    """parts [(bone, start 0-.6, (dx,dy,dz) metres it slides in from)]: plates lock on one after another, nothing spins. 1.0 s"""
    def fn(P, t, f):
        for b, a, d in parts:
            q = 1-settle(t, a, a+.40); s = ease(t, a-.02, a+.12)
            P.loc(b, *[c*q/g for c, g in zip(d, G)]); P.scale(b, max(.001, s) if b != 'Root' else 1)
    ac.action(arm, 'Spawn', 30, fn)
def death(arm, parts, G):
    """parts [(bone, (outward x, y), floor metres it drops, tilt degrees)]; Root settles into the deck. 1.2 s"""
    def fn(P, t, f):
        P.loc('Root', .006*sin(70*t)*(1-t), 0, -.12*ease(t, .35, 1)/G[2]); P.rot('Root', 2*ease(t, .1, .6), -3*ease(t, .1, .6), 0)
        for i, (b, o, h, a) in enumerate(parts):
            d = .03*i; s = max(0., (t-d)*1.2); g = ease(t, d, d+.6)
            z = .5*s-4.9*s*s; z = max(z, -h) if z > -h else -h+max(0., .045*sin(min(3.14, (s-((h/4.9)**.5+.05))*14)))
            n = max(1e-6, (o[0]**2+o[1]**2)**.5)
            P.loc(b, o[0]*g/G[0], o[1]*g/G[1], z/G[2]); P.rot(b, -o[1]/n*a*g, o[0]/n*a*g, (6 if i % 2 else -6)*g)
    ac.action(arm, 'Death', 36, fn)
