"""Right pauldron: standing neck guard, fluted two-piece dome, five sliding lames, all fanned out from a front and a rear pivot boss.
bl.sh parts/pauldron_r.py preview [back] [close] [full]      bl.sh parts/pauldron_r.py check"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hd, bpy, numpy as np
from hd import V, step
from mathutils import Matrix, Vector
# Built on the left side (+X), mirrored at the end. Every plate is a fan segment: hoops that run from the front pivot over the shoulder to the rear pivot.
BF, BB = V((.212, -.130, 1.668)), V((.212, .160, 1.668)); HI, LO = 'Pauldron_L', 'PauldronLow_L'
def fan(E, top, bot, dy, sy=.012, p=2.25, rear=None, flare=0.):
    """surface S(u,v): u front -> rear pivot, v along the fan. E = section over the shoulder (x,z), top/bot = (x,z) offset of the plate ends from the pivots, dy = depth of the ends, flare = the upper edge (v=0) opens forwards and backwards"""
    e = hd.curve([(x, 0, z) for x, z in E]); nv, nu = 17, 61; th = np.linspace(0, np.pi, 721); rows = []; rear = dy if rear is None else rear
    for v in np.linspace(0, 1, nv):
        o = V(top)+(V(bot)-V(top))*v; a = BF+(o[0], dy, o[1]); b = BB+(o[0], -rear, o[1]); q = e(np.array([v]))[0]; q[1] = (a[1]+b[1])/2+(sy if np.isscalar(sy) else sy[0]+(sy[1]-sy[0])*step(0, .7, v)); m = (a+b)/2
        c, s = np.cos(th), np.sin(th); P = m+np.outer(np.sign(c)*np.abs(c)**(2/p), (a-b)/2)+np.outer(np.abs(s)**(2/p), q-m); P[:, 1] -= flare*(1-step(0, .55, v))*np.sin(2*th)
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); L /= L[-1]; w = np.linspace(0, 1, nu); rows.append(np.stack([np.interp(w, L, P[:, k]) for k in range(3)], -1))
    return hd.net(rows, (.25, .01, 1.62))
def edge(e, point=.10, cusp=.05):
    """lower outline of a lame: point at the crest, two soft cusps, never below 0"""
    a = abs(e); return -point*(1-(1-min(a/.55, 1))**1.7)-cusp*np.cos((a-.55)*np.pi/.45*.9)**2*(a > .30)*min((a-.30)/.25, 1)*(a < .9)
def folds(n, h, v0, v1, u0=.05, u1=.47, bend=.10):
    """gothic folds: sharp crests with hollow flanks that start at both pivots and die away before the crest of the shoulder"""
    def f(u, v, P):
        a = 1-np.abs(2*u-1); w = v+bend*(a-.5)**2; x = (w-v0)/(v1-v0)*n; s = np.abs(x-np.round(x))*2; g = (1-s)**2.2-.30
        return h*g*step(u0*2, .55, a)*step(u1*2, u1*2-.32, a)*step(-.5, .15, x)*step(n+.5, n-.15, x)
    return f
def crest(n, v0, v1, u=(.075, .40), bend=.10):
    """(u,v) curves on the crests of folds(), front and rear"""
    L = []
    for k in range(n+1):
        for s in (0, 1): q = np.linspace(*u, 9); L.append([((1-x) if s else x, v0+(v1-v0)*k/n-bend*(2*x-.5)**2) for x in q])
    return L
SPEC = [ # name, section, ends top, ends bottom, depth front, rear, bone, material, folds
 ('lame1', [(.4180, 1.7760), (.4500, 1.7460), (.4650, 1.7240), (.4710, 1.7090), (.4815, 1.6990)], (.006, -.014), (.036, -.038), .0180, .0160, HI, 'steel'),
 ('lame2', [(0.4545, 1.7320), (0.4630, 1.7021), (0.4625, 1.6756), (0.4640, 1.6590), (0.4735, 1.6480)], (.016, -.032), (.048, -.060), .0250, .0220, HI, 'steel'),
 ('lame3', [(0.4460, 1.6820), (0.4545, 1.6525), (0.4540, 1.6262), (0.4555, 1.6098), (0.4650, 1.5990)], (.030, -.054), (.062, -.084), .0320, .0280, HI, 'steel'),
 ('lame4', [(0.4370, 1.6320), (0.4455, 1.6032), (0.4450, 1.5776), (0.4465, 1.5616), (0.4560, 1.5510)], (.046, -.078), (.078, -.108), .0385, .0335, LO, 'steel'),
 ('lame5', [(0.4280, 1.5840), (0.4365, 1.5545), (0.4360, 1.5282), (0.4375, 1.5118), (0.4465, 1.5010)], (.064, -.102), (.094, -.135), .0450, .0390, LO, 'steel')]
def lambda_S(F, d=.0035):
    """a finished sheet as the surface of a second skin lying on it"""
    f = hd.Surf(lambda u, v: F.base(u, v)+F.bn(u, v)*d, 2e-3, 2e-3); u = np.array([.45]); f.sgn = 1. if (f.n(u, u)*F.bn(u, u)).sum() > 0 else -1.; return f
def build():
    hd.part('pauldron_r'); L = []; N = lambda s: 'pauldron_r_'+s; T = Matrix.Translation; add = lambda o: L.extend(o if isinstance(o, (list, tuple)) else [o])
    # ---- shell A: the dome from the neck to the outer third
    SA = fan([(.170, 1.808), (.215, 1.838), (.270, 1.855), (.325, 1.854), (.396, 1.850)], (-.026, -.008), (.024, -.016), 0, 0.); pt = lambda e: edge(e, .10, .05)
    A = hd.patch(SA, hd.box(0, 1, 0, 1, bot=pt), keel=.007, keel_w=.22, relief=[folds(3, .0075, .50, .86)])
    add(hd.plate(N('dome'), A, HI, 'steel', .005, rim_r=.0041, rim_mat='bronze', corner=.016, res=.0022)); add(hd.rib(N('dome_ribs'), A, crest(3, .50, .86), HI, .0016, 'bronze', lift=.0002))
    add(hd.rib(N('dome_line'), A, [(x, .925+pt(2*x-1)*.6) for x in np.linspace(.10, .90, 41)], HI, .0011, 'steel2', taper=.04))
    VH = [(.385, .425, .36, .66), (.575, .615, .36, .66)]
    # ---- shell B: outer cap, slides under A, wide flared edge
    SB = fan([(.330, 1.836), (.385, 1.816), (.428, 1.780), (.482, 1.760)], (.002, -.012), (.032, -.020), .0100, 0., rear=.0090); B = hd.patch(SB, hd.box(0, 1, 0, 1, bot=pt), keel=.007, keel_w=.22, relief=[folds(2, .0060, .50, .84, .05, .40)])
    add(hd.plate(N('cap'), B, HI, 'steel', .0045, rim_r=.0040, rim_mat='bronze', edges='lrb', corner=.012, res=.0022, holes=VH)); [add(hd.vent(N(f'cap_vent{k}'), B, h, HI, 5, 'rubber', depth=.009, th=.0045)) for k, h in enumerate(VH)]; add(hd.rib(N('cap_ribs'), B, crest(2, .50, .84, (.075, .345)), HI, .0015, 'bronze', lift=.0002))
    W = hd.patch(lambda_S(B), lambda u, v: np.stack([.5+(u-.5)*(.088*(1-v)**.75+.012*v+.012*np.sin(np.pi*v)), .20+.66*v+.05*(1-v)*np.abs(2*u-1)], -1), keel=.0022, keel_w=.9)
    add(hd.plate(N('spine'), W, HI, 'steel2', .003, rim='step', rim_r=.0018, corner=.004, res=.0016)); add(hd.bolts(N('spine_bolts'), W, [(.20, .15), (.80, .15), (.27, .50), (.73, .50)], HI, .0025))
    # ---- neck guard: foot riveted to the dome, sweeps up and curls outwards
    SH = fan([(.268, 1.974), (.247, 1.950), (.238, 1.918), (.244, 1.886), (.270, 1.8725), (.302, 1.8705)], (-.018, .000), (.016, -.008), -.0110, (.020, .001), 2.22, rear=-.0095, flare=.018); top = lambda e: .13*abs(e)**2.2+.040*(1-np.exp(-abs(e)/.10))
    GU = [.5+s*(.045+.078*k) for k in range(5) for s in (-1, 1)]; gl = lambda c: [(c+(c-.5)*.14*(1-t)**2, .17+.60*t) for t in np.linspace(0, 1, 9)]
    def scallop(u, v, P): t = np.clip((v-.17)/.6, 0, 1); w = np.abs((u-.5)/(1+.14*(1-t)**2)); x = (w-.045)/.078; s = np.abs(x-np.round(x))*2; return .0062*((1-s)**2.2-.28)*step(-.6, 0, x)*step(2.6, 2.05, x)*step(.12, .30, v)*step(.82, .60, v)
    H = hd.patch(SH, hd.box(0, 1, 0, 1, top=top), keel=.006, keel_w=.14, relief=[scallop])
    add(hd.plate(N('guard'), H, HI, 'steel', .005, rim_r=.0044, rim_mat='bronze', corner=.012, res=.0022, inner='leather'))
    add(hd.rib(N('guard_ribs'), H, [gl(c) for c in GU[:4]], HI, .0014, 'bronze', taper=.3))
    q = np.linspace(.24, .76, 25); add(hd.tube(N('guard_seal'), H(q, 0*q+.93)-H.n(q, 0*q+.93)*.0112, .0062, HI, 'rubber', 12))
    add(hd.rivets(N('guard_rivets'), H, [(x, .895) for x in (.17, .29, .41, .59, .71, .83)], HI, .0038))
    # ---- lames
    FL = []
    for i, (n, E, a, b, d, r, bone, m) in enumerate(SPEC):
        S = fan(E, a, b, d, 0., 2.3, r); f = lambda e: edge(e, .16, .09); F = hd.patch(S, hd.box(0, 1, 0, 1, bot=f), keel=.0055, keel_w=.18); FL.append(F)
        add(hd.plate(N(n), F, bone, m, .0036, rim_r=.0030, rim_mat='bronze', edges='lrb', corner=.010, res=.0022))
        add(hd.seam(N(n+'_line'), F, [(x, .715+f(2*x-1)*.85) for x in np.linspace(.075, .925, 41)], bone, .0010))
        fr = [[(.5+sg*(k-.075*np.sin(t*np.pi/2)**1.6), .14+.50*t+f(2*k*(1-t))*.45) for t in np.linspace(0, 1, 11)] for k in (.105, .145) for sg in (-1, 1)]; add(hd.seam(N(n+'_fringe'), F, fr, bone, .0008))
        add(hd.rivets(N(n+'_rivets'), F, [(x, y) for x, y in ((.035, .55), (.965, .55), (.215, .40 if i else .54), (.785, .40 if i else .54))], bone, .0034))
    # deep red seam: a lit channel on lame 2, hidden below the edge of lame 1
    F = FL[1]; q = np.linspace(.10, .90, 41); add(hd.rib(N('seam'), F, [(x, .276+.15*edge(2*x-1, .16, .09)) for x in q], HI, .0013, 'glow', taper=.05))
    # ---- mechanism: curved rail with carriages at both openings, actuator in front
    for s, sg, base in (('f', 1, BF), ('r', -1, BB)):
        P = [base+(-.004, sg*.014, -.020)]; C = []
        for i, sp in enumerate(SPEC): o = (V(sp[2])*.3+V(sp[3])*.7); d = sp[4] if sg > 0 else sp[5]; C.append(base+(o[0]-.020, sg*(d+.004), o[1])); P.append(C[-1])
        b = hd.Buf(); D = hd._dense(P, .003); up = np.repeat([[-.35, -sg*.94, 0]], len(D), 0); w, h = .0062, .0032
        hd._sweep(b, D, [(-w, -h), (-w, h), (-w*.55, h), (-w*.45, h*.2), (w*.45, h*.2), (w*.55, h), (w, h), (w, -h)][::-1], 'mech', up); add(b.make(N('rail_'+s), HI, 35))
        for i, c in enumerate(C):
            t = hd._nrm(V(P[min(i+2, len(P)-1)])-V(P[i])); M = hd.frame(c, up[0], t); b = hd.Buf(); hd._block(b, M@T((0, 0, .0036)), (.013, .0170, .0062), 'steel2', .0014); hd._cyl(b, M@T((0, 0, .0062)), .0036, .0022, 'bronze', 16); hd._cyl(b, M@T((0, 0, .0080)), .0019, .0010, 'dark', 6)
            sp = SPEC[i]; e = base+((sp[2][0]*.45+sp[3][0]*.55)+.004, sg*((sp[4] if sg > 0 else sp[5])+.0052), sp[2][1]*.45+sp[3][1]*.55); g = e-c; hd._block(b, hd.frame(c+g*.5+up[0]*.0004, up[0], g), (np.linalg.norm(g)+.004, .0095, .0026), 'mech', .0008)
            add(b.make(N(f'slide_{s}{i}'), SPEC[i][6], 35))
    add(hd.piston(N('ram'), BF+(-.006, .034, -.030), (.284, -.062, 1.505), (HI, LO), .0072, x=(1, 0, 0), stroke=.55))
    # ---- pivot bosses
    for s, p, sg, r in (('f', BF, -1, .021), ('r', BB, 1, .018)):
        M = hd.frame(p+(0, sg*.0125, 0), (.10, sg, .12)); add(hd.lathe(N('boss_'+s), [(0, -.022), (r*.55, -.022), (r*.55, -.004), (r*1.0, -.004), (r*1.06, -.002), (r*1.06, .0010), (r*.98, .0022), (r*.86, .0024), (r*.82, .0010), (r*.74, .0010), (r*.70, .0044), (r*.52, .0070), (r*.30, .0082), (r*.27, .0070), (0, .0070)], M, HI, 'steel2', 48))
        b = hd.Buf(); hd._ring(b, M, r*1.16, r*1.0, .0036, 'bronze', 48, z0=-.0040); [hd._cyl(b, M@T((r*.78*np.cos(a), r*.78*np.sin(a), .0006)), r*.055, .0016, 'bronze', 10) for a in np.linspace(0, 2*np.pi, 12, endpoint=False)]; hd._cyl(b, M@T((0, 0, .0064)), r*.17, .0022, 'mech', 6); add(b.make(N('boss_trim_'+s), HI, 35))
    # ---- strap: comes from under the dome, crosses the edge of the breastplate
    G = hd.band([(.186, -.030, 1.79), (.176, -.070, 1.765), (.158, -.105, 1.72), (.140, -.128, 1.675)], .024, .031, 30); add(hd.strap(N('strap'), G, [(0, .5), (1, .5)], 'Chest', .022, buckle=.62, holes=3))
    M = G.frame(.985, .5, 0, .003); b = hd.Buf(); hd._block(b, M, (.016, .027, .0052), 'steel2', .0014); hd._ring(b, M@T((0, 0, .0020)), .0062, .0040, .0018, 'bronze', 20); hd._cyl(b, M@T((0, 0, .0020)), .0040, .0022, 'mech', 6); add(b.make(N('strap_end'), 'Chest', 35))
    R = hd.mirror(L)[len(L):]
    for a, o in zip(L, R): n = a.name; bpy.data.objects.remove(a); o.name = n
    return R
def check(objs):
    """touching pairs of plates and the box of the part"""
    from mathutils.bvhtree import BVHTree
    hd.clearance(objs); C = [np.array([v.co for v in o.data.vertices]) for o in objs]; big = [o for o in objs if o.name.split('_r_')[1] in ('dome', 'cap', 'guard', 'lame1', 'lame2', 'lame3', 'lame4', 'lame5', 'strap', 'rail_f', 'rail_r', 'ram')]
    for o, c in zip(objs, C): print(o.name, o['bone'], np.round(c.min(0), 3), np.round(c.max(0), 3))
    t = [BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons]) for o in big]
    for i in range(len(big)):
        for j in range(i):
            h = t[i].overlap(t[j])
            if h: p = np.array([big[i].data.polygons[k].center for k, _ in h]); print('CROSS', big[i].name, big[j].name, len(h), np.round(p.min(0), 3), np.round(p.max(0), 3))
C = (-.29, 0, 1.72); VIEW = {'': [(C, 1.30, -8, 4), (C, 1.30, -48, 14), (C, 1.30, -95, 5)], '_back': [(C, 1.3, -150, 14), (C, 1.3, 28, 6), (C, 1.2, -60, 55)],
 '_close': [((-.24, -.12, 1.68), .55, -12, 2), ((-.40, 0, 1.72), .6, -58, 8), ((-.27, 0, 1.88), .6, -40, 25)], '_full': ['front', 'three', ((-.1, 0, 1.6), 2.4, -25, 8), 'back']}
if __name__ == '__main__' and ('preview' in sys.argv or 'check' in sys.argv):
    hd.reset(); sys.path.insert(0, hd.HERE+'/parts'); import undersuit; U = undersuit.cached() if 'preview' in sys.argv else []; o = build(); hd.stats(o); check(o); bpy.context.view_layer.update()
    for k, w in VIEW.items():
        if U and (k[1:] in sys.argv or not k): hd.render(f'pauldron_r{k}.png', U+o, w, 640, samples=40)
