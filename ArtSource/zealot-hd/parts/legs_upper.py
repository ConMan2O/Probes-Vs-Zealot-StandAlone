"""Cuisses, articulated lames and knee cops of both legs.   bl.sh parts/legs_upper.py preview [quick]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hd, numpy as np
from math import radians, degrees, sin, cos, pi
from mathutils import Matrix, Vector
from hd import V, KNEE, step
N = 'legs_upper_'; TB, SB = 'Thigh_L', 'Shin_L'
gauss = lambda x: np.exp(-x*x)
def saw(p, drop=.16):
    """blade profile over a phase: slow rise, short crisp fall. 0..1"""
    q = np.mod(p, 1); return np.where(q < 1-drop, (q/(1-drop))**1.35, .5+.5*np.cos(pi*np.clip((q-1+drop)/drop, 0, 1)))

# ---------------------------------------------------------------- cuisse: blades fan out of the knee point and sweep to the outside
A0, A1 = -50, 116
def fan_u(k, v): return .28+.24*(1-v)**1.7+(k-.30)*(.30+.78*(1-v)**.9)      # line k at height v
def fan_k(u, v): return .30+(u-.28-.24*(1-v)**1.7)/(.30+.78*(1-v)**.9)
def blades(u, v, P):
    k = fan_k(u, v); n = 5.; gap = (.30+.78*(1-v)**.9)*.30/n; win = step(-.12, .02, k)*(1-step(.62, .72, k))*step(.05, .20, v)*(1-step(.72, .84, v)); return np.minimum(.0068, gap*.17)*saw(k*n, np.clip(.0085/gap, .1, .45))*win
def cuisse():
    L = []; S = hd.wrap('thigh', .0205, 12)
    O = hd.box(A0, A1, .078, .392, top=lambda e: .066*((1-e)/2)**1.6+.020*max(0, e)**2, bot=lambda e: -.030*abs(e)**1.5-.020*max(0, e)**2, left=lambda e: -5*e, right=lambda e: -8*e)
    F = hd.patch(S, O, relief=[blades, lambda u, v, P: -.0035*step(.84, .95, v)*(1-step(.80, .92, u))*step(-.02, .05, u)]); L.append(hd.plate(N+'cuisse', F, TB, 'steel', th=.005, rim_r=.0044, rim_mat='bronze', edges='tlb', corner=.014, res=.0018))
    ribs = [[(fan_u((k-.16)/5, v), v) for v in np.linspace(.15, .80, 9)] for k in (1, 2, 3)]; ribs = [[p for p in c if .03 < p[0] < .97] for c in ribs]
    L.append(hd.rib(N+'cuisse_ribs', F, ribs, TB, .0016, 'bronze', lift=.0002, taper=.2))
    L.append(hd.rivets(N+'cuisse_rv', F, [(.045, .13), (.045, .88), (.20, .055), (.50, .05), (.80, .055)], TB, .0036))
    # second skin: machined shell on the outside, its front edge runs along a blade
    K = hd.wrap('thigh', .0300, 12); q = np.linspace(0, 1, 7); f2 = lambda v: float(A0+(A1-A0)*fan_u(.60, v))
    O2 = hd.sides([(f2(.24), .168), (84, .150), (108, .160)], [(108, .160), (112, .24), (106, .330)], [(f2(.86)+4, .338), (78, .342), (106, .330)], [(f2(.24), .168), (f2(.45), .228), (f2(.65), .290), (f2(.86)+4, .338)])
    def shape(u, v, P): return .0030*gauss((u-.28)/.10)*step(0, .15, v)*(1-step(.85, 1, v))-.0016*step(.50, .53, u)*(1-step(.93, .96, u))*step(.50, .53, v)*(1-step(.92, .95, v))
    G = hd.patch(K, O2, relief=[shape]); hole = (.60, .86, .60, .84)
    L.append(hd.plate(N+'skin', G, TB, 'steel2', th=.0040, rim='step', rim_r=.0020, corner=.012, cuts=dict(u=[.44], v=[.40]), holes=[hole], res=.0021)); L.append(hd.vent(N+'skin_vent', G, hole, TB, 6, depth=.007, th=.004))
    L.append(hd.bolts(N+'skin_bolts', G, [(.09, .08), (.92, .08), (.09, .93), (.92, .94), (.52, .34), (.92, .34)], TB, .0032)); L.append(hd.light(N+'skin_light', G, (.76, .20), TB, (.015, .0022), 0))
    L.append(hd.seam(N+'skin_seam', G, [[(.50, .10), (.57, .17), (.57, .34)]], TB, .0012))
    # inner side: carbon liner, thin plate behind a split, two straps over it
    C = hd.patch(hd.wrap('thigh', .0096, 10), hd.box(-82, -40, .165, .372, top=lambda e: -.012*e)); L.append(hd.plate(N+'liner', C, TB, 'carbon', th=.002, rim='plain', corner=.008, res=.004))
    I = hd.patch(hd.wrap('thigh', .0180, 10), hd.box(-106, -68, .172, .352, top=lambda e: -.022*e, bot=lambda e: .012*e, right=lambda e: -5*e), relief=[hd.flute([(.42, .10), (.55, .5), (.50, .92)], .030, .003)])
    L.append(hd.plate(N+'inner', I, TB, 'steel2', th=.0048, rim_r=.0032, rim='roll', corner=.012, res=.0026)); L.append(hd.rivets(N+'inner_rv', I, [(.16, .08), (.16, .93)], TB, .0028))
    W = hd.wrap('thigh', .0185, 10).mod(lambda a, t: .0042*step(-70, -57, a))
    for i, t in enumerate((.222, .302)):
        B = hd.patch(W, hd.box(-88, -36, t-.012, t+.012, left=None)); L.append(hd.strap(N+f'strap{i}', B, [(0, .5), (1, .5)], TB, .018, .0026, buckle=.47, holes=2)); L.append(hd.rivets(N+f'strap{i}_rv', B, [(.05, .5), (.95, .5)], TB, .0030, lift=.0028))
    return L

# ---------------------------------------------------------------- lames: each lower one lies on top, pointed crest upwards
def lames():
    L = []
    for i, (off, t0, t1, a) in enumerate(((.0265, .326, .412, 80), (.0325, .361, .440, 76))):
        S = hd.wrap('thigh', off, 14); O = hd.box(-a, a, t0, t1, top=lambda e: .054*abs(e)**.8, bot=lambda e: .003*abs(e))
        F = hd.patch(S, O, keel=.0085, keel_w=.7, relief=[lambda u, v, P: -.0014*step(.16, .20, v)+.0014*step(.30, .34, v)-.0045*step(.42, .72, v)]); L.append(hd.plate(N+f'lame{i}', F, TB, 'steel', th=.0050, rim_r=.0036, rim_mat='bronze', edges='t', corner=.010, res=.0023))
        L.append(hd.rivets(N+f'lame{i}_rv', F, [(.045, .30), (.955, .30)], TB, .0034))
    # hinge arm: machined bar that carries the lames down to the knee drum
    for s, (a0, a1, of) in enumerate(((84, 108, .0265), (-104, -83, .0235))):
        F = hd.patch(hd.wrap('thigh', of, 14), hd.box(a0, a1, .352, .462, left=lambda e: 3*e, right=lambda e: -3*e)); L.append(hd.plate(N+f'arm{s}', F, TB, 'mech', th=.0045, rim='step', rim_r=.0015, rim_mat='steel2', corner=.010, cuts=dict(v=[.42]), res=.0025)); L.append(hd.bolts(N+f'arm{s}_b', F, [(.5, .14), (.5, .30), (.5, .56)], TB, .0036))
    return L

# ---------------------------------------------------------------- knee cop and fan wing
def knee():
    L = []; S = hd.wrap('shin', .0390, 14); a = 70
    O = hd.box(-a, a, -.090, .070, top=lambda e: .036*abs(e)**.75, bot=lambda e: -.052*abs(e)**.62, left=lambda e: 5*e, right=lambda e: -5*e)
    def dome(u, v, P):
        x = np.abs(2*u-1); y = 2*v-1; r = (np.abs(x/.70)**2.4+np.abs(y/(.80-.25*x))**2.4)**(1/2.4)
        h = .0045*(1-step(.92, 1.03, r))+.012*np.maximum(0, 1-r)**.9                    # raised shield with a crisp shoulder
        h += .0125*np.maximum(0, 1-x/.85)**1.6*(1-.45*y*y)                                 # keel all the way through
        side = step(.62, .74, x); return h+side*.0028*saw((y*(1.-.35*(x-.6)))*2.5+.5, .25)*(1-step(.9, 1, np.abs(y)))
    fl = [[(.5+s*(.014+.007*i), .865-.012*i), (.5+s*(.040+.026*i), .66-.012*i), (.5+s*(.066+.062*i), .42-.005*i), (.5+s*(.078+.098*i), .175+.055*i)] for i in range(3) for s in (1, -1)]
    F = hd.patch(S, O, relief=[dome]+[hd.flute(c, .018, .0034, taper=.22) for c in fl]); L.append(hd.plate(N+'cop', F, SB, 'steel', th=.005, rim_r=.0046, rim_mat='bronze', corner=.012, res=.0019))
    L.append(hd.rib(N+'cop_keel', F, [(.5, .06), (.5, .5), (.5, .94)], SB, .0021, 'steel2', taper=.06)); L.append(hd.rib(N+'cop_ribs', F, fl, SB, .0013, 'bronze', lift=.0001, taper=.12)); L.append(hd.rivets(N+'cop_rv', F, [(.25, .13), (.75, .13), (.25, .87), (.75, .87), (.05, .5)], SB, .0036))
    # lower lame, slides on the greave
    G = hd.patch(hd.wrap('shin', .0300, 14), hd.box(-75, 73, .004, .0835, bot=lambda e: -.034*abs(e)**.65), keel=.009, keel_w=.8, relief=[lambda u, v, P: -.0014*(1-step(.70, .76, v))]); L.append(hd.plate(N+'under', G, SB, 'steel', th=.0050, rim_r=.0036, rim_mat='bronze', edges='b', corner=.012, res=.0023)); L.append(hd.rivets(N+'under_rv', G, [(.05, .55), (.95, .55)], SB, .0032))
    # wing: a fluted fan behind the hinge, blades end in points
    _, X, Fr, Z = hd.axis('shin'); C = V(KNEE)+X*.0948+Fr*.024+Z*(-.006); n = 6
    def wing(u, v):
        dg = -100+200*u; th = np.radians(dg); k = u*n; tooth = np.abs(np.mod(k, 1)-.5)*2; R = (.069+.021*gauss((np.abs(dg)-68)/20)-.004*np.sin(th))*(1-.115*(1-tooth**1.5)); r = .010+(R-.010)*v
        out = .021*(r/.080)**1.8+.0065*(tooth-.4)*step(.12, .7, v)-.006*np.abs(np.sin(th))**3*v
        return C+r[..., None]*(np.cos(th)[..., None]*-Fr+np.sin(th)[..., None]*Z)+out[..., None]*X
    W = hd.patch(hd.Surf(wing, 1e-3, 2e-3, lambda u, v: V(KNEE), (.5, .5))); L.append(hd.plate(N+'wing', W, SB, 'steel', th=.0048, rim_r=.0034, rim_mat='bronze', edges='blr', corner=.004, res=.0017))
    L.append(hd.rib(N+'wing_ribs', W, [[(k/n, .30), (k/n, .6), (k/n, .93)] for k in range(1, n)], SB, .0013, 'bronze', lift=-.0002))
    M = hd.frame(C+X*.0040, X, Z); L.append(hd.joint(N+'hinge', M, .0205, .0150, SB))
    # rear actuators: cylinder on the cuisse arm, rod on the shin
    P = lambda r, a, t, l: tuple(hd.wrap(r, l, 6)(a, t))
    for s, a in ((0, 122), (1, 230)): L += hd.piston(N+f'act{s}', P('thigh', a, .352, .019), P('shin', a, .038, .019), (TB, SB), .0078)
    return L
def build():
    hd.part('legs_upper'); return hd.mirror(cuisse()+lames()+knee())
if __name__ == '__main__' and 'preview' in sys.argv:
    vs = [((.12, 0, .78), 1.75, 12, 6), ((.13, 0, .78), 1.75, 62, 6), ((-.12, 0, .78), 1.75, 40, 6), ((0, 0, .78), 1.75, 180, 8)] if 'quick' in sys.argv else None
    hd.preview(build, 'legs_upper'+('_q' if vs else ''), views=vs, close=((.05, 0, .75), 1.9), w=480 if vs else 440, samples=40)
    import bpy; o = [q for q in bpy.data.objects if q.name.startswith(N) and not q.name.endswith('_m')]; hd.clearance(o)
    for q in o:
        c = np.array([v.co for v in q.data.vertices]); print(q.name, len(q.data.polygons), 'x', c[:, 0].min().round(3), c[:, 0].max().round(3))
