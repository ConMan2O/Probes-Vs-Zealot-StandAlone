"""Stand-in body of the Oni for the animator: capsules, plates and cloth sheets on the final skeleton, flat colours."""
import bpy, numpy as np
from math import *
from mathutils import Vector as V, Matrix
from oni_rig import *
COL = dict(gun=(.16, .165, .18), lame=(.085, .085, .095), red=(.33, .035, .04), wool=(.06, .06, .068), hot=(1, .05, .04), steel=(.42, .43, .46), rope=(.42, .05, .05), trouser=(.10, .10, .115))
class B:
    def __init__(s): s.v, s.f, s.m, s.w, s.names = [], [], [], [], list(COL)
    def put(s, vs, fs, col, w):
        o = len(s.v); s.v += [tuple(v) for v in vs]; s.f += [[o+i for i in f] for f in fs]; s.m += [s.names.index(col)]*len(fs); s.w += [w(V(v)) if callable(w) else {w: 1.} for v in vs]
    def grid(s, G, col, w, loop=False, caps=False):
        n, m = len(G), len(G[0]); vs = [p for r in G for p in r]; fs = [(i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j) for i in range(n-1) for j in range(m if loop else m-1)]
        if caps: fs += [list(range(m))[::-1], [(n-1)*m+j for j in range(m)]]
        s.put(vs, fs, col, w)
    def tube(s, pts, rad, col, w, n=12, flat=1.):
        P = [V(p) for p in pts]; R = rad if isinstance(rad, (list, tuple)) else [rad]*len(P); G = []; x = None
        for i, p in enumerate(P):
            d = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); x = d.orthogonal().normalized() if x is None else (x-d*x.dot(d)).normalized(); y = d.cross(x); G.append([p+(x*cos(2*pi*k/n)+y*sin(2*pi*k/n)*flat)*R[i] for k in range(n)])
        s.grid(G, col, w, True, True)
    def cap(s, a, b, r, col, w, r2=None):
        a, b = V(a), V(b); d = (b-a).normalized(); r2 = r2 or r; L = [(a-d*r*cos(t), r*sin(t)) for t in (.25, .7, 1.2)]+[(b+d*r2*sin(t), r2*cos(t)) for t in (0.1, .6, 1.2)]; s.tube([p for p, _ in L], [q for _, q in L], col, w)
    def ell(s, c, r, col, w, n=16): G = [[V(c)+V((r[0]*sin(a)*cos(2*pi*k/n), r[1]*sin(a)*sin(2*pi*k/n), r[2]*cos(a))) for k in range(n)] for a in np.linspace(.12, pi-.12, 9)]; s.grid(G, col, w, True, True)
    def box(s, c, h, col, w, R=None): R = R or Matrix.Identity(3); vs = [V(c)+R@V((x*h[0], y*h[1], z*h[2])) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]; s.put(vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], col, w)
def build(name):
    b = B(); hx, hy, hz = HANDT; mx = lambda p, s: V((p[0]*s, p[1], p[2])); BN = bones()
    b.ell((0, 0, 1.12), (.17, .14, .13), 'gun', 'Hips'); b.ell((0, 0, 1.29), (.16, .125, .13), 'gun', 'Spine'); b.ell((0, 0, 1.53), (.225, .17, .20), 'gun', 'Chest'); b.cap((0, 0, 1.70), (0, -.005, 1.82), .065, 'lame', 'Neck'); b.tube([(sin(a)*.2, .006-cos(a)*.165, 1.19) for a in np.linspace(0, 2*pi, 25)], .02, 'rope', 'Hips', 6)
    b.box((0, -.18, 1.22), (.045, .015, .035), 'steel', 'Hips'); b.tube([(0, -.15, 1.556), (0, -.185, 1.556)], [.062, .055], 'hot', 'Core', 16)
    b.ell((0, -.025, 1.86), (.092, .10, .125), 'red', 'Head'); b.box((0, -.122, 1.895), (.055, .008, .010), 'hot', 'Head'); G = [[V((cos(a)*r*1.02, -.01+sin(a)*r*1.08, z)) for a in np.linspace(0, 2*pi, 29)[:-1]] for r, z in ((.02, 2.085), (.07, 2.06), (.112, 2.0), (.13, 1.945), (.165, 1.925))]; b.grid(G, 'gun', 'Head', True, True)
    G = [[V((sin(a)*r*1.02, .0+cos(a)*r, z)) for a in np.linspace(-2.2, 2.2, 25)] for r, z in ((.135, 1.945), (.19, 1.895), (.235, 1.85))]; b.grid(G, 'lame', 'Head')
    for s, k in ((1, '_L'), (-1, '_R')):
        b.tube([mx(p, s) for p in ((.055, -.08, 1.98), (.115, -.12, 2.02), (.175, -.13, 2.12), (.175, -.12, 2.23), (.115, -.10, 2.31))], [.026, .024, .018, .011, .003], 'steel', 'Head', 8); b.box(mx((.165, -.10, 1.965), s), (.045, .012, .032), 'red', 'Head')
        b.ell(mx((.23, .01, 1.68), s), (.10, .10, .09), 'lame', 'Shoulder'+k); b.cap(mx(SHO, s), mx(ELB, s), .068, 'lame', 'UpperArm'+k, .058); b.cap(mx(ELB, s), mx(WRI, s), .066, 'gun', 'Forearm'+k, .046)
        b.box(mx((hx-.002, hy+.015, hz+.045), s), (.026, .042, .045), 'gun', 'Hand'+k); b.box(mx((hx+.004, hy, hz-.01), s), (.036, .042, .030), 'steel', 'Fingers'+k); b.cap(mx((hx-.035, hy-.03, hz+.04), s), mx((hx-.035, hy-.045, hz-.01), s), .013, 'steel', 'Thumb'+k)
        b.cap(mx(HIP, s), mx(KNEE, s), .085, 'lame', 'Thigh'+k, .065); b.cap(mx(KNEE, s), mx(ANK, s), .068, 'gun', 'Shin'+k, .048); b.box(mx((KNEE[0], KNEE[1]-.05, .50), s), (.045, .03, .10), 'steel', 'Shin'+k); b.box(mx((KNEE[0], -.105, .47), s), (.006, .008, .04), 'hot', 'Shin'+k)
        b.box(mx((.150, -.02, .055), s), (.052, .125, .055), 'gun', 'Foot'+k); b.box(mx((.162, -.165, .035), s), (.055, .055, .035), 'steel', 'Toe'+k)
        def tw(p, k=k, s=s):
            z = p.z; c = V((.14*s, -.02, 0)); d = V((p.x-c.x, p.y-c.y, 0)); a = atan2(d.x*s, -d.y); t = max(0, min(1, (.80-z)/.10)); q = {'HakF'+k: max(0, cos(a))**2, 'HakB'+k: max(0, -cos(a))**2, 'HakO'+k: max(0, sin(a))**2, 'HakI'+k: max(0, -sin(a))**2}; h = max(0, min(1, (.56-z)/.06))
            w = {n: v*t*(1-h) for n, v in q.items() if v*t > 1e-4}; w['Thigh'+k] = 1-t; w['Shin'+k] = t*h; return {n: v for n, v in w.items() if v > 1e-4}
        G = [[mx((x+(sin(a)*ro if sin(a) > 0 else sin(a)*ri), y-cos(a)*r, z), s) for a in np.linspace(0, 2*pi, 25)[:-1]] for z, x, y, ro, ri, r in ((1.12, .10, .0, .09, .08, .12), (1.0, .115, -.0, .115, .10, .14), (.85, .13, -.01, .145, .115, .155), (.70, .14, -.02, .165, .12, .165), (.60, .14, -.02, .165, .12, .165), (.54, .14, -.015, .13, .10, .14), (.50, .14, -.01, .085, .08, .095))]; b.grid(G, 'trouser', tw, True)
    b.tube([mx((.10+.16*t, .012, 1.80-.05*t), -1) for t in (0, 1)], .02, 'rope', 'Shoulder_R')
    for n, (z0, z1, x0, x1) in dict(Sode_R=(1.80, 1.655, .345, .425), SodeLow_R=(1.645, 1.50, .428, .488)).items():
        G = [[V((-(x0+(x1-x0)*t)+.03*(u*u), .012+u*.135, z0+(z1-z0)*t)) for u in np.linspace(-1, 1, 9)] for t in (0, .5, 1)]; H = [[p+V((.012, 0, 0)) for p in r] for r in G]; b.grid(G, 'red' if 'Low' in n else 'lame', n); b.grid(H, 'lame', n)
    for k, ph in KUS.items():
        for s, sf in (((1, '_L'), (-1, '_R')) if k not in 'FB' else ((1, ''),)):
            w = 20 if k in 'FB' else 22
            for j, (z0, z1, r0, r1) in enumerate(((1.150, .970, (.200, .165), (.250, .220)), (.975, .790, (.249, .219), (.292, .262)))):
                L = lambda p, q, t: tuple(x+(y-x)*t for x, y in zip(p, q)); G = [[mx(ring(ph+a, z0+(z1-z0)*t, L(r0, r1, t)), s) for a in np.linspace(-w, w, 7)] for t in (0, .5, 1)]; H = [[mx(ring(ph+a, z0+(z1-z0)*t, tuple(c-.014 for c in L(r0, r1, t))), s) for a in np.linspace(-w, w, 7)] for t in (0, .5, 1)]; b.grid(G, 'red' if j else 'lame', f'Kus{k}{j+1}{sf}'); b.grid(H, 'lame', f'Kus{k}{j+1}{sf}')
    a, c = V(SAYA[0]), V(SAYA[1]); m = a.lerp(c, .33); b.tube([a, a.lerp(c, .30)], .017, 'rope', 'Saya', 10); b.tube([a.lerp(c, .30), m], .04, 'steel', 'Saya', 12); b.tube([m, a.lerp(c, .97), c], [.024, .021, .021], 'red', 'Saya', 10)
    b.tube([(-hx, hy+.21, hz-.012), (-hx, hy+.05, hz), (-hx, hy-.075, hz)], .017, 'rope', 'Hilt_R', 10); b.tube([(-hx, hy-.075, hz), (-hx, hy-.092, hz)], .068, 'steel', 'Hilt_R', 18)
    arc = lambda d: .072*(d-.1)/1.2-.138*max(0, (d-.1)/1.2)**2.4; D = np.linspace(.09, 1.3, 16); wd = [.036*min(1, (1.3-d)/.16) for d in D]
    for lo, hi, col in ((-1., -.62, 'hot'), (-.62, 1., 'steel')): b.grid([[V((-hx+x, hy-d, hz+arc(d)+w*q)) for x, q in ((-.006, lo), (.006, lo), (.006, hi), (-.006, hi))] for d, w in zip(D, wd)], col, 'Blade_R', True, True)
    for q in (.022, -.022): b.tube([(q, -.235, 1.205), (q, -.250, 1.12), (q, -.258, 1.05), (q, -.262, .955)], [.012, .014, .018, .022], 'rope', lambda p: {'Tassel1': 1.} if p.z > 1.09 else {'Tassel2': 1.}, 8)
    b.tube([(.13, -.188, 1.69), (.13, -.205, 1.69)], .036, 'steel', 'Chest', 14); b.tube([(.13, -.205, 1.66), (.13, -.212, 1.56), (.13, -.215, 1.5)], [.012, .014, .018], 'rope', 'Brooch1', 8)
    ch = list(CAPE); G = []; W = []
    for i in range(33):
        s = min(3.999, i/8); r = []
        for j in range(25):
            u = min(2.999, j/8); c0 = int(u); p = V((0, 0, 0)); w = {}
            for c, q in ((c0, 1-(u-c0)), (c0+1, u-c0)):
                k = int(s); P = CAPE[ch[c]]; p += V(P[k]).lerp(V(P[k+1]), s-k)*q; t = s-.5; k0 = floor(t); e = t-k0
                for kk, x in ((k0, 1-e), (k0+1, e)): kk = max(0, min(3, kk)); n = f'Cape{ch[c]}{kk+1}'; w[n] = w.get(n, 0)+x*q
            r.append(p); W.append({n: x for n, x in w.items() if x > 1e-4})
        G.append(r)
    it = iter(W); b.grid(G, 'wool', lambda p: next(it))
    me = bpy.data.meshes.new(name); me.from_pydata(b.v, [], b.f); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    for n in b.names: m = bpy.data.materials.new('dummy_'+n); m.diffuse_color = (*COL[n], 1); m.use_nodes = True; q = m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (*COL[n], 1); me.materials.append(m)
    me.polygons.foreach_set('material_index', b.m); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.uv_layers.new(name='UVMap'); g = {}
    for i, w in enumerate(b.w):
        for n, x in w.items(): g[n] = g.get(n) or o.vertex_groups.new(name=n); g[n].add([i], x, 'REPLACE')
    me.update(); me.set_sharp_from_angle(angle=radians(45)); print('DUMMY', len(me.vertices)); return o
