"""Tech of the knight: power lines let into the finished plates, status bars on the keel, hoses to the hips, burning rings on the knees.
Every line is cast onto the outermost plate below it, so it follows whatever the other parts look like. bl.sh parts/tech.py preview"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
import hd, bpy, numpy as np
from math import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from hd import V, step, KNEE
import breastplate, arms, legs_upper, legs_lower, waist
P = 'tech_'; TREE = {}
def tree(region):
    """the plates of one region as one ray target; built once, thrown away at the end"""
    if region not in TREE:
        keep = hd._col[0]; hd.part('tech_tmp'); make = dict(torso=breastplate.plates, forearm=arms.fore, thigh=legs_upper.cuisse, shin=lambda: (lambda L: (legs_lower.greave(L), L)[1])([]))[region]; make()
        vs, fs, n = [], [], 0
        for o in list(bpy.data.collections['tech_tmp'].objects): m = o.data; vs += [tuple(v.co) for v in m.vertices]; fs += [[i+n for i in p.vertices] for p in m.polygons]; n += len(m.vertices); bpy.data.objects.remove(o)
        TREE[region] = BVHTree.FromPolygons(vs, fs); hd._col[0] = keep
    return TREE[region]
def drape(region, pts, res=.002):
    """(points, normals) of a path (angle, t) on top of the plates of a region"""
    S = hd.wrap(region, .075, 14); I = hd.wrap(region, .012, 14); c = hd.curve([(a/300., t) for a, t in pts]); q = c(np.linspace(0, 1, 60)); L = np.linalg.norm(np.diff(I(q[:, 0]*300, q[:, 1]), axis=0), axis=1).sum(); q = c(np.linspace(0, 1, max(12, int(L/res)))); A, B = S(q[:, 0]*300, q[:, 1]), I(q[:, 0]*300, q[:, 1]); D = hd._nrm(B-A); full = np.linalg.norm(B-A, axis=1); d = []
    for a, r, f in zip(A, D, full): h = tree(region).ray_cast(Vector(a), Vector(r), f+.01); d.append(h[3] if h[0] is not None else np.nan)
    d = np.array(d); ok = np.isfinite(d); d = np.interp(np.arange(len(d)), np.nonzero(ok)[0], d[ok]); k = 3; m = np.min([np.roll(np.pad(d, k, 'edge'), i)[k:-k] for i in range(-k, k+1)], 0); g = np.exp(-(np.arange(-6, 7)/3.)**2); m = np.convolve(np.pad(m, 6, 'edge'), g/g.sum(), 'valid')
    X = A+D*m[:, None]; T = hd._nrm(np.gradient(X, axis=0)); N = -D; return X, hd._nrm(N-T*(N*T).sum(1)[:, None])
def line(name, region, pts, bone, w=.0042, dash=0):
    """burning line in a dark bed with two steel lips; dash = number of separate bars"""
    X, N = drape(region, pts); b = hd.Buf(); h = w/2; n = len(X)
    hd._sweep(b, X, [(-h-.0040, -.0030), (-h-.0032, .0008), (-h-.0010, .0016), (h+.0010, .0016), (h+.0032, .0008), (h+.0040, -.0030)][::-1], 'carbon', N)
    for s in (-1, 1): hd._sweep(b, X, [(s*x, y) for x, y in ((h+.0001, .0010), (h+.0003, .0028), (h+.0014, .0026), (h+.0020, .0010))][::s], 'steel2', N)
    cut = [(0, n)] if not dash else [(int(n*(i+.12)/dash), int(n*(i+.88)/dash)) for i in range(dash)]
    for i, j in cut:
        i, j = max(i, 2 if not dash else 0), min(j, n-2 if not dash else n)
        if j-i > 2: hd._sweep(b, X[i:j], [(-h, .0010), (-h, .0019), (h, .0019), (h, .0010)][::-1], 'glow', N[i:j])
    if len(cut) > 1:
        for i in range(1, dash): k = min(int(n*i/dash), n-1); hd._block(b, hd.frame(X[k]+N[k]*.0018, N[k], X[min(k+1, n-1)]-X[max(k-1, 0)]), (.0022, w+.002, .0022), 'steel2', .0004)
    return b.make(name, bone, 40)
def knee():
    """burning ring round the hinge of the knee"""
    _, X, Fr, Z = hd.axis('shin'); C = V(KNEE)+X*.0948+Fr*.024+Z*(-.006); M = hd.frame(C+X*.0110, X, Z); b = hd.Buf()
    hd._ring(b, M, .0290, .0205, .0060, 'carbon', 48); hd._ring(b, M, .0270, .0232, .0068, 'glow', 48); hd._ring(b, M, .0302, .0284, .0074, 'steel2', 48)
    for k in range(6): a = radians(60*k+30); c = np.array(M)[:3, :3]; p = V(M.translation)+(c[:, 0]*cos(a)+c[:, 1]*sin(a))*.0251; hd._block(b, hd.frame(p+c[:, 2]*.0040, c[:, 2], c[:, 0]*cos(a)+c[:, 1]*sin(a)), (.0100, .0036, .0088), 'steel2', .0006)
    return b.make(P+'knee_ring', 'Shin_L', 40)
def hose():
    """ribbed hose from the flank vent down into the fauld"""
    W = lambda a, z, o: tuple(hd.wrap('torso', o, 14)(a, z)); p = [W(66, 1.392, .024), W(72, 1.372, .040), W(80, 1.330, .046), W(84, 1.270, .044), W(82, 1.215, .040), W(78, 1.180, .030)]; L = [hd.bellows(P+'hose', p, .0088, 'Spine', 'rubber', .0068)]
    b = hd.Buf()
    for i, j, k in ((0, 1, .30), (-1, -2, .30)): a, e = V(p[i]), V(p[j]); hd._collar(b, hd.frame(a+(e-a)*k, e-a), .0118, .016)
    L.append(b.make(P+'hose_ends', 'Spine', 35)); return L
def cell():
    """status bar on the power cell at the left hip"""
    S = waist.K(.0118+.019+.0072); return [hd.light(P+'cell_light', hd.patch(S, hd.box(59, 73, 1.079, 1.017)), (.5, .84), 'Hips', (.030, .0036))]
def build():
    hd.part('tech'); C = 'Chest'
    M = [line(P+'chest_line', 'torso', [(14, 1.604), (24, 1.592), (38, 1.572), (50, 1.538), (57, 1.490), (60, 1.440)], C, .0040), line(P+'fore_line', 'forearm', [(104, .070), (103, .15), (98, .225)], 'Forearm_L', .0040), line(P+'thigh_line', 'thigh', [(52, .150), (60, .24), (56, .325)], 'Thigh_L', .0044), line(P+'shin_line', 'shin', [(84, .120), (80, .22), (70, .325)], 'Shin_L', .0042), knee()]
    L = hd.mirror(M+hose())+[line(P+'keel_line', 'torso', [(0, 1.548), (0, 1.45), (0, 1.345)], C, .0050, 7)]+cell()
    c = bpy.data.collections.get('tech_tmp')
    if c: bpy.data.collections.remove(c)
    return L
if __name__ == '__main__' and 'preview' in sys.argv: hd.preview(build, 'tech')
