"""Arms, both sides: split rerebrace, fluted pointed elbow cop with fan wings, lames, hinged vambrace with pointed cuff and inset panel.
bl.sh parts/arms.py preview [close]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hd, numpy as np
from mathutils import Matrix
from hd import V, SHO, ELB, WRI
UA, FA = 'UpperArm_L', 'Forearm_L'
_d = hd._nrm(hd._nrm(V(ELB)-V(SHO))+hd._nrm(V(WRI)-V(ELB)))
hd.REGION['elbow'] = (ELB, tuple(V(ELB)+_d), (0, -1, 0), ('arm',), (-.10, .11))     # frame half way between both arm bones, t = 0 on the hinge
T = Matrix.Translation

def scallop(n, h, u0=0., u1=1., v=(.0, .12, .88, 1.), p=2., grow=None):
    """gothic fluting: hollow channels that meet in sharp crests; v = fade in from, full from, full to, faded out"""
    def f(u, w, P):
        x = (u-u0)/(u1-u0); m = (x > 0) & (x < 1); c = np.abs(2*np.mod(x*n, 1)-1)**p; e = hd.step(0, .5/n, x)*hd.step(0, .5/n, 1-x)
        return np.where(m, h*(c-.35)*e, 0)*hd.step(v[0], v[1], w)*(1-hd.step(v[2], v[3], w))*(grow(w) if grow else 1)
    return f
def crests(n, u0, u1, v0, v1, skip=()):
    """(u,v) curves on the crests of scallop(n, .., u0, u1)"""
    return [[(u0+(u1-u0)*k/n, v0), (u0+(u1-u0)*k/n, (v0+v1)/2), (u0+(u1-u0)*k/n, v1)] for k in range(1, n) if k not in skip]
def crease(u0, h, w, v0=0., v1=1.):
    """one sharp longitudinal crest at u0"""
    return lambda u, v, P: h*np.maximum(0, 1-np.abs(u-u0)/w)**1.8*hd.step(v0-.02, v0+.15, v)*(1-hd.step(v1-.15, v1+.02, v))
def boss(name, M, r, bone):
    """turned pivot cap: stepped steel disc, bronze ring, sunk hexagon"""
    b = hd.Buf(); hd._lathe(b, [(0, -.004), (r, -.004), (r, .0010), (r*.95, .0018), (r*.80, .0020), (r*.77, .0012), (r*.70, .0012), (r*.67, .0032), (r*.60, .0040), (r*.36, .0046), (r*.33, .0046), (r*.30, .0026), (0, .0026)], M, 'steel2', 48)
    hd._ring(b, M, r*1.09, r*.93, .0026, 'bronze', 48, z0=-.0012); hd._cyl(b, M, r*.20, .0016, 'bronze', 6, z0=.0024)
    for a in np.linspace(0, 2*np.pi, 6, endpoint=False): hd._cyl(b, M@T((r*.50*np.cos(a), r*.50*np.sin(a), .0036)), r*.055, .0010, 'dark', 10)
    return b.make(name, bone, 35)

# ------------------------------------------------------------------ upper arm
def upper():
    L = []; S = hd.wrap('upperarm', .0205, 12)
    sw = lambda a, t: .004*np.clip((t-.19)/.05, 0, 1)**2                                       # the lower edge kicks out over the lame
    S = S.mod(sw)
    A = hd.patch(S, hd.box(10, 79, .088, .226, left=lambda e: 9*np.abs(e)**2.5+27*np.clip(e, 0, 1)**1.6, right=lambda e: -4*np.clip(e, 0, 1), bot=lambda e: -.012+.030*(e+1)/2+.004*(1-abs(e))), relief=[crease(.42, .0055, .42), hd.flute([(.74, .14), (.72, .5), (.68, .86)], .020, .0022, 'groove')])
    B = hd.patch(S, hd.box(95, 206, .088, .246, right=lambda e: -9*np.abs(e)**2.5, left=lambda e: 4*np.clip(e, 0, 1), bot=lambda e: -.016*np.clip(e, 0, 1)+.008*(1-abs(e)), top=lambda e: .006*e), relief=[scallop(5, .0048, .22, .90, (.10, .32, .80, .95))])
    for n, F in (('front', A), ('rear', B)): L.append(hd.plate('arms_upper_'+n, F, UA, th=.0045, rim_r=.0034, rim_mat='bronze', corner=.010, res=.0022))
    L.append(hd.rib('arms_upper_ribs', B, crests(5, .22, .90, .15, .80), UA, .0013, 'steel2')); L.append(hd.rib('arms_upper_keel', A, [(.42, .10), (.42, .5), (.42, .82)], UA, .0014, 'steel2'))
    L.append(hd.seam('arms_upper_band', B, [(.05, .86), (.30, .865), (.62, .87), (.86, .86)], UA, .0014)); L.append(hd.seam('arms_upper_bandA', A, [(.24, .87), (.6, .86), (.94, .85)], UA, .0014))
    L.append(hd.rivets('arms_upper_rivA', A, [(.12, .13), (.17, .92)], UA, .0032)); L.append(hd.rivets('arms_upper_rivB', B, [(.93, .13), (.92, .93)], UA, .0032))
    # split seam: machined rails along the gap, two toggles across it
    G = hd.patch(S.lift(-.0030), hd.box(80.5, 93.5, .096, .218)); L.append(hd.plate('arms_split', G, UA, 'mech', th=.0025, rim='step', rim_r=.0012, corner=.004, res=.002, holes=[(.26, .74, .27, .48), (.26, .74, .66, .88)]))
    for i, t in enumerate((.112, .178)): L.append(hd.latch(f'arms_toggle{i}', hd.patch(S.lift(.0022), hd.box(70, 104, t-.02, t+.02)), (.5, .5), UA, .029, 90))
    # strap that closes the open inner side, lying over the piston
    Q = hd.wrap('upperarm', .0085, 14).mod(lambda a, t: .0155*np.exp(-((a-266)/52)**4)); L.append(hd.strap('arms_upper_strap', hd.patch(Q, hd.box(198, 390, .138, .188, bot=lambda e: -.006*e, top=lambda e: -.006*e)), [(0, .5), (1, .5)], UA, .017, .0028, buckle=.66, holes=3))
    # biceps actuator in the open inner side, under the strap
    J = lambda a, t, o: tuple(hd.wrap('upperarm', o, 8)(a, t)); L.append(hd.piston('arms_actuator', J(243, .110, .0185), J(244, .262, .0160), UA, .0072, x=(0, 1, 0), stroke=.62))
    # lames between shell and elbow, each sliding under the one above
    W = lambda o: hd.wrap('upperarm', o, 12)
    for i, (t0, t1, o) in enumerate(((.226, .270, .0157), (.256, .297, .0106))):
        F = hd.patch(W(o), hd.box(61+3*i, 214-3*i, t0, t1, bot=lambda e: .010*(1-abs(e))-.004), keel=.003, keel_w=.5); L.append(hd.plate(f'arms_ulame{i}', F, UA, 'steel2', th=.0028, rim_r=.0024, rim_mat='bronze', edges='b', corner=.007, res=.0022)); L.append(hd.rivets(f'arms_ulame{i}_r', F, [(.05, .62), (.95, .62)], UA, .0024))
    return L

# ------------------------------------------------------------------ elbow
MPD = .080*np.pi/180                                                                          # metres per degree on the cop
def fan(S, ac, sgn, size, flare, n, up=1.08, dn=.86):
    """shell-shaped wing round the pivot at angle ac: u runs round, v outwards"""
    def rho(p):
        q = np.abs(p); r = .046+.050*np.exp(-(np.sqrt((q-64)**2+9)-3)/21.)-.008*hd.step(88, 125, q); return r*np.where(p < 0, up, dn)*size
    def O(u, v):
        p = -128+256*u; x = np.abs(2*np.mod(u*n, 1)-1)**2; R = rho(p)+.0020*size*(x-.3); r = .012+(R-.012)*v; c = np.radians(p); return np.stack([ac-sgn*r*np.cos(c)/MPD, r*np.sin(c)], -1)
    W = S.mod(lambda a, t: flare*(np.hypot((a-ac)*MPD, t)/(.09*size))**2.1)
    return hd.patch(W, O, relief=[scallop(n, .0066*size, 0, 1, (.02, .45, .93, 1.05), 1.7)])
def elbow():
    L = []; E = lambda o: hd.wrap('elbow', o, 16)
    C = E(.0235).mod(lambda a, t: .0150*hd.step(-.015, .050, t))
    def spike(u, v, P): x = np.abs(u-.5)/.42; y = np.abs(v-.46)/.54; return .031*np.maximum(0, 1-x)**2.0*np.maximum(0, 1-y)**1.45+.005*np.maximum(0, 1-x/.30)**1.5*np.maximum(0, 1-y)**.4
    RAY = [[(.5+s*x*k, .46+(y-.46)*k**1.25) for k in (.10, .4, .7, 1)] for s in (1, -1) for x, y in ((.27, .20), (.26, .77))]
    F = hd.patch(C, hd.box(66, 288, -.058, .052, top=lambda e: -.020*(1-abs(e))**1.3, bot=lambda e: .016*(1-abs(e))**1.3, left=lambda e: 12*e*e, right=lambda e: -12*e*e), relief=[spike]+[hd.flute(c, .020, .0030) for c in RAY])
    L.append(hd.plate('arms_cop', F, FA, th=.005, rim_r=.0042, rim_mat='bronze', corner=.014, res=.0021))
    L.append(hd.rib('arms_cop_ribs', F, RAY, FA, .0014, 'steel2')); L.append(hd.rib('arms_cop_keel', F, [(.5, .17), (.5, .46), (.5, .46), (.5, .83)], FA, .0018, 'steel2'))
    L.append(hd.seam('arms_cop_line', F, [[(.13, .20), (.30, .13), (.5, .13), (.5, .13), (.70, .13), (.87, .20)], [(.13, .82), (.30, .87), (.5, .87), (.5, .87), (.70, .87), (.87, .82)]], FA, .0014))
    for s, ac, sg, size, fl, n in (('o', 92, 1, .93, .0085, 8), ('i', 269, -1, .62, .003, 8)):
        w = fan(E(.0315).mod(lambda a, t: .0145*hd.step(-.015, .045, t)), ac, sg, size, fl, n); L.append(hd.plate('arms_wing_'+s, w, FA, th=.0040, rim_r=.0034 if s == 'o' else .0028, rim_mat='bronze', edges='blr', corner=.004, res=.0018)); L.append(boss('arms_pivot_'+s, E(.0315).frame(ac, 0, 0, .0050), .0165*(1 if s == 'o' else .8), FA))
        L.append(hd.rib('arms_wing_ribs_'+s, w, [[(k/n, .22), (k/n, .6), (k/n, .93)] for k in range(1, n)], FA, .0013 if s == 'o' else .0010, 'steel2')) if s == 'o' else None
        p = np.array([hd.V(o.co) for o in [q for q in L if q.name == 'arms_wing_'+s][0].data.vertices]); o_, x, f, z = hd.axis('forearm'); q = p-o_; q = q-np.outer(q@z, z); print('wing', s, 'max radius', np.linalg.norm(q, axis=1).max().round(3), 'min x', p[:, 0].min().round(3))
    # lames that lead over to the forearm
    W = lambda o: hd.wrap('forearm', o, 14)
    for i, (t0, t1, o, a0, a1) in enumerate(((.040, .080, .0304, 58, 300), (.064, .103, .0238, 50, 308))):
        G = hd.patch(W(o), hd.box(a0, a1, t0, t1, bot=lambda e: .016*np.exp(-((e+.62)/.26)**2)+.010*np.exp(-((e-.05)/.3)**2)-.006, top=lambda e: 0*e), relief=[crease(.19, .0035, .16), crease(.5, .003, .2)]); L.append(hd.plate(f'arms_flame{i}', G, FA, 'steel2', th=.0032, rim_r=.0028, rim_mat='bronze', edges='blr', corner=.008, res=.0022)); L.append(hd.rivets(f'arms_flame{i}_r', G, [(.035, .6), (.965, .6)], FA, .0027))
    return L

# ------------------------------------------------------------------ forearm
def fore():
    L = []; fl = lambda a, t: .0245*np.clip((t-.200)/.068, 0, 1.2)**2; S = hd.wrap('forearm', .0185, 9).mod(fl)
    O1 = hd.box(-8, 171, .062, .262, top=lambda e: .054*((1-e)/2)**1.5); O2 = hd.box(175, 349, .062, .262, top=lambda e: .054*((1+e)/2)**1.5)
    hole = (.225, .345, .14, .60)
    A = hd.patch(S, O1, relief=[crease(.115, .0050, .10, 0, .86), scallop(5, .0050, .40, .97, (.10, .34, .80, .97))]); B = hd.patch(S, O2, relief=[scallop(8, .0048, .05, .93, (.10, .30, .80, .97))])
    L.append(hd.plate('arms_vam_out', A, FA, th=.0045, rim_r=.0034, rim_mat='bronze', corner=.008, res=.0020, holes=[hole])); L.append(hd.plate('arms_vam_in', B, FA, th=.0045, rim_r=.0034, rim_mat='bronze', corner=.008, res=.0020))
    # inset machined panel behind the opening
    u0, u1, v0, v1 = hole; e = .012; P = hd.patch(S.lift(-.0052), lambda u, v: O1(u0-e+(u1-u0+2*e)*u, v0-e+(v1-v0+2*e)*v)); vh = (.26, .74, .14, .52)
    L.append(hd.plate('arms_panel', P, FA, 'mech', th=.0025, rim='step', rim_r=.0010, corner=.003, res=.0016, holes=[vh], cuts=dict(v=[.62]))); L.append(hd.vent('arms_panel_vent', P, vh, FA, 9, depth=.0050, th=.0025)); L.append(hd.light('arms_panel_light', P, (.5, .76), FA, (.0110, .0024), 90)); L.append(hd.bolts('arms_panel_b', P, [(.30, .91), (.70, .91)], FA, .0017))
    k = .010; q = [(u0-k, v0-k*.8), (u1+k, v0-k*.8), (u1+k, v1+k*.8), (u0-k, v1+k*.8), (u0-k, v0-k*.8)]; c = [q[0]]+[p for x in q[1:-1] for p in (x, x)]+[q[-1]]; L.append(hd.rib('arms_panel_rim', A, c, FA, .0017, 'steel2', taper=0))
    L.append(hd.seam('arms_vam_band', A, [(.06, .835), (.5, .85), (.94, .835)], FA, .0014)); L.append(hd.seam('arms_vam_band2', B, [(.06, .835), (.5, .85), (.94, .835)], FA, .0014))
    L.append(hd.rivets('arms_vam_r', A, [(.07, .915), (.24, .915)], FA, .0026)); L.append(hd.rivets('arms_vam_r2', B, [(.07, .915), (.93, .915)], FA, .0026))
    # hinges at the back, toggles in front, bridging the two halves
    Z = S.lift(.0024)
    for i, t in enumerate((.130, .205)): L.append(hd.hinge(f'arms_vam_hinge{i}', hd.patch(Z, hd.box(163, 183, t-.02, t+.02)), (.5, .5), FA, .026, .0032, 90))
    for i, t in enumerate((.142, .212)): L.append(hd.latch(f'arms_vam_latch{i}', hd.patch(Z, hd.box(-19, 1, t-.02, t+.02)), (.5, .5), FA, .027, 90))
    # pointed cuff: a lancet shaped second skin that grows out of the forearm and flares over the wrist
    Y = hd.wrap('forearm', .0276, 9).mod(lambda a, t: fl(a, t)*1.08+.011*np.clip((.165-t)/.055, 0, 1)**2)
    K = hd.patch(Y, hd.box(44, 152, .124, .270, left=lambda e: 48*((1-e)/2)**1.5, right=lambda e: -48*((1-e)/2)**1.5, top=lambda e: -.016*(1-abs(e)), bot=lambda e: .013*(1-abs(e))**1.2), keel=.0070, keel_w=.55, relief=[scallop(3, .0045, .06, .44, (.22, .55, .80, .96)), scallop(3, .0045, .56, .94, (.22, .55, .80, .96))])
    L.append(hd.rib('arms_vam_ribs', A, [[(.115, .05), (.115, .4), (.115, .80)]]+crests(5, .40, .97, .16, .82), FA, .0012, 'steel2')); L.append(hd.rib('arms_vam_ribs2', B, crests(8, .05, .93, .16, .82), FA, .0012, 'steel2'))
    L.append(hd.rib('arms_cuff_ribs', K, crests(3, .06, .44, .34, .82)+crests(3, .56, .94, .34, .82)+[[(.5, .07), (.5, .5), (.5, .82)]], FA, .0013, 'steel2')); L.append(hd.seam('arms_cuff_band', K, [(.06, .845), (.3, .85), (.5, .87), (.5, .87), (.7, .85), (.94, .845)], FA, .0014))
    L.append(hd.plate('arms_cuff', K, FA, th=.0045, rim_r=.0038, rim_mat='bronze', corner=.003, res=.0019)); L.append(hd.rivets('arms_cuff_r', K, [(.09, .92), (.91, .92)], FA, .0030))
    return L

def build():
    hd.part('arms'); return hd.mirror(upper()+elbow()+fore())
if __name__ == '__main__' and 'preview' in sys.argv:
    e = (.37, .04, 1.40); f = (.395, 0, 1.24); n = [int(x) for x in sys.argv[sys.argv.index('preview')+1:] if x.isdigit()]
    V_ = [((.37, .02, 1.38), 1.45, 0, 4), ((.37, .02, 1.38), 1.45, 45, 6), ((.37, .02, 1.38), 1.45, 90, 4), ((.37, .02, 1.38), 1.45, 160, 6), ((.37, .02, 1.38), 1.45, -50, 4), ((0, 0, 1.36), 2.6, -28, 6), (e, .62, 70, 8), (f, .62, 20, 4), ((.32, .03, 1.44), .75, -42, 4), (e, .62, 170, 4)]
    if 'check' in sys.argv:                                  # clearance, meeting parts in bind pose and while the elbow bends
        from mathutils import Vector; from mathutils.bvhtree import BVHTree; sys.path.insert(0, hd.HERE+'/parts'); import undersuit
        hd.reset(); o = [q for q in build() if not q.name.endswith('_m')]; hd.clearance(o); ax = Vector(hd.axis('forearm')[1]); piv = T(Vector(ELB))
        tree = lambda q, M=Matrix(): BVHTree.FromPolygons([M@v.co for v in q.data.vertices], [p.vertices[:] for p in q.data.polygons]); big = [q for q in o if not any(k in q.name for k in ('riv', '_r', '_b', 'rib', 'line', 'band', 'keel', 'light', 'vent'))]; B0 = {q.name: tree(q) for q in big}
        for i, q in enumerate(big):
            for k in big[i+1:]:
                h = B0[q.name].overlap(B0[k.name])
                if h: c = q.data.polygons[h[0][0]].center; print('MEET', q.name, k.name, len(h), [round(x, 3) for x in c])
        for u in undersuit.cached():
            if u.name.startswith(('undersuit_arm', 'undersuit_elbow', 'undersuit_fore', 'undersuit_bi', 'undersuit_tri', 'undersuit_wrist', 'undersuit_skin')) and not u.name.endswith('_m'):
                t = tree(u)
                for q in big:
                    h = t.overlap(B0[q.name])
                    if h: print('SUIT', q.name, u.name, len(h), [round(x, 3) for x in u.data.polygons[h[0][0]].center])
        for g in (40, 80, 90, 100, 110):
            M = piv@Matrix.Rotation(np.radians(g), 4, ax)@piv.inverted(); w = M@Vector(WRI)
            if w.y > WRI[1]: M = piv@Matrix.Rotation(-np.radians(g), 4, ax)@piv.inverted()
            F = {q.name: tree(q, M) for q in big if q['bone'] == FA}
            for q in big:
                if q['bone'] == UA:
                    for k, t in F.items(): h = B0[q.name].overlap(t); print('BEND', g, q.name, k, len(h)) if h else None
    else: hd.preview(build, 'arms', views=[V_[i] for i in n or range(5)], w=520 if len(n or V_) > 3 else 700, samples=40)
