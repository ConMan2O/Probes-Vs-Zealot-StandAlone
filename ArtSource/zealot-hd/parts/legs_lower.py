"""Greaves and sabatons, both sides. Shin: greave, calf plate, ankle lames. Foot: heel cup with spur, four lames, sole. Toe: two lames, toe cap, front sole.
bl.sh parts/legs_lower.py preview [views: a b c d]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hd, numpy as np
from hd import V, ANK, step
from math import pi, cos, sin, radians
from mathutils import Matrix
Sh, Ft, To = 'Shin_L', 'Foot_L', 'Toe_L'; T = Matrix.Translation
midx = lambda y: np.interp(-np.asarray(y, float), [-.055, .25], [.147, .164])

# ------------------------------------------------------------------ the foot sheet: arches that turn from the ankle (level) to the toe (upright)
# crest y, z | foot of the arch y, z | half width | squareness
ROWS = np.array([(-.0145, .196, .048, .160, .0515, .86), (-.0255, .172, .046, .135, .0570, .86), (-.0405, .148, .041, .100, .0605, .87), (-.062, .126, .029, .058, .0605, .88), (-.094, .108, -.002, .024, .059, .88), (-.127, .093, -.062, .017, .060, .84),
                 (-.162, .078, -.120, .016, .0615, .79), (-.196, .063, -.168, .016, .0575, .79), (-.227, .047, -.210, .016, .042, .86), (-.247, .033, -.239, .016, .0215, .92), (-.259, .021, -.257, .015, .005, 1.)])
_d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ROWS[:, :2], axis=0), axis=1))]); LEN = _d[-1]
def foot_f(a, s):
    """a -90..90 across, s = metres along the crest from the ankle"""
    k = np.interp(s, _d, np.arange(len(_d))); R = hd._bl(ROWS[:, None, :].repeat(2, 1), np.zeros_like(k), k); cy, cz, by, bz, w, p = np.moveaxis(R, -1, 0); an = np.radians(a); si = np.sign(an)*np.abs(np.sin(an))**p; co = np.abs(np.cos(an))**p
    y = by+(cy-by)*co; return np.stack([midx(y)+w*si, y, bz+(cz-bz)*co], -1)
FOOT = hd.Surf(foot_f, .4, .0008, lambda a, s: np.stack([midx(0*a), 0*a-.05, 0*a+.03], -1), (20, .13))
def sheet(S, O, keel=.004, kw=.3, relief=(), up=0., p=1.):
    """patch whose lower edge stands up by `up`: the next lame slides under it"""
    return hd.patch(S, O, keel=keel, keel_w=kw, relief=list(relief)+([lambda u, v, P: up*np.clip(v, 0, 1)**p] if up else []))

def greave(L):
    # calf swells, ankle is slim: the wrap alone would be a pipe
    shape = lambda a, t: .0075*np.exp(-((t-.165)/.072)**2)*np.sin(np.radians(a))**2+.0050*np.exp(-((t-.150)/.075)**2)*np.clip(-np.cos(np.radians(a)), 0, 1)**2-.0002*step(.24, .36, t)
    _, X, Fr, _ = hd.axis('shin')
    def leg(off, soft=9):                                      # straight outwards instead of Surf.mod: no extra normals, five times faster
        w = hd.wrap('shin', off, soft); q = hd.Surf(lambda a, t: w.f(a, t)+(np.sin(np.radians(a))[..., None]*X+np.cos(np.radians(a))[..., None]*Fr)*shape(a, t)[..., None], w.da, w.dt); q.sgn = w.sgn; return q
    S = leg(.022); peak = lambda k, w=.45: (lambda e: k*max(0, 1-abs(e)/w)**1.35)
    # under the knee cop the sheet dips; the foot end flares
    dip = lambda t0, t1: (lambda u, v, P: -.0065*(1-step(.02, .15, v))+.0055*step(.84, 1., v)**1.5)
    fl = [[(.5+s*a, .30+.02*i), (.5+s*b, .62), (.5+s*c, .93)] for s in (-1, 1) for i, (a, b, c) in enumerate(((.335, .300, .245), (.395, .372, .325), (.448, .436, .405)))]
    F = hd.patch(S, hd.box(-101, 101, .062, .398, top=lambda e: .014*abs(e)**1.5, bot=lambda e: -.024*max(0, 1-abs(e)/.5)**1.35+.006*abs(e)**2), keel=.010, keel_w=.24, relief=[dip(0, 0)]+[hd.flute(c, .015, .0045) for c in fl])
    L.append(hd.plate('greave_front', F, Sh, 'steel', rim_r=.0040, rim_mat='bronze', corner=.008, res=.0021)); L.append(hd.rib('greave_crest', F, fl, Sh, .0011, 'steel2', lift=.0002)); L.append(hd.rib('greave_shin', F, [(.5, .80), (.5, .90), (.5, .985)], Sh, .0020, 'steel2'))
    # gothic shield: second skin with a pointed head and two scoops, running out in a slim tail
    O = hd.sides([(-74, .108), (-46, .128), (-17, .120), (0, .086), (0, .086), (17, .120), (46, .128), (74, .108)], [(74, .108), (75, .160), (60, .240), (36, .305), (5, .361)], [(-5, .361), (0, .367), (0, .367), (5, .361)], [(-74, .108), (-75, .160), (-60, .240), (-36, .305), (-5, .361)])
    r2 = [[(.5+s*a, .12+.045*i), (.5+s*b, .45), (.5+s*c, (.84-.08*i))] for s in (-1, 1) for i, (a, b, c) in enumerate(((.120, .130, .160), (.225, .240, .275), (.330, .345, .375)))]
    G = hd.patch(leg(.0284), O, keel=.0125, keel_w=.22, relief=[hd.flute(c, .021, .0062) for c in r2])
    L.append(hd.plate('greave_shield', G, Sh, 'steel', th=.0045, rim_r=.0034, rim_mat='bronze', corner=.004, res=.0019)); L.append(hd.rib('greave_shieldribs', G, r2, Sh, .0013, 'bronze', lift=.0002)); L.append(hd.seam('greave_shieldline', G, [[(.5+s*x, .055) for x in np.linspace(.045, .44, 9)] for s in (-1, 1)], Sh, .0009, 'steel')); L.append(hd.rib('greave_edge', G, [(.5, .05), (.5, .5), (.5, .96)], Sh, .0019, 'steel2'))
    L.append(hd.rivets('greave_rivets', G, [(.055, .09), (.945, .09), (.06, .45), (.94, .45), (.17, .76), (.83, .76)], Sh, .0030))
    # calf half: joggled so that it lies flush with the front half and slides under its rim
    jog = lambda u, v, P: -.0068*(1-step(.055, .085, np.minimum(u, 1-u)))+.004*np.exp(-((u-.5)/.22)**2-((v-.35)/.30)**2)+.004*step(.88, 1., v)
    cf = [[(.5+s*a, .10), (.5+s*b, .45), (.5+s*c, .92)] for s in (-1, 1) for a, b, c in ((.085, .070, .050), (.370, .372, .360))]
    hs = [(.5+s*.225-.085, .5+s*.225+.085, .27, .50) for s in (-1, 1)]
    B = hd.patch(leg(.0220), hd.box(93, 267, .078, .392, top=lambda e: .022*(1-abs(e)**2), bot=peak(-.040, .6)), keel=.006, keel_w=.12, relief=[jog]+[hd.flute(c, .014, .0032) for c in cf])
    L.append(hd.plate('greave_calf', B, Sh, 'steel', th=.0035, rim_r=.0036, rim_mat='bronze', edges='tb', corner=.006, holes=hs, cuts=dict(v=[.66]), res=.0022)); L += [hd.vent(f'greave_vent{i}', B, h, Sh, 8, th=.0035, depth=.0105) for i, h in enumerate(hs)]
    L.append(hd.rib('greave_calfribs', B, cf, Sh, .0012, 'bronze', lift=.0002))
    for i, h in enumerate(hs):
        a, b, c, d = h[0]-.022, h[1]+.022, h[2]-.022, h[3]+.022; q = [(a+.03, c), (b-.03, c), (b, c+.03), (b, d-.03), (b-.03, d), (a+.03, d), (a, d-.03), (a, c+.03), (a+.03, c)]; L.append(hd.seam(f'greave_ventseam{i}', B, [q[j//2] if j % 2 else q[(j+1)//2] for j in range(1, 17)], Sh, .0010, 'steel2'))
        L.append(hd.bolts(f'greave_bolts{i}', B, [((h[0]+h[1])/2, .585), ((h[0]+h[1])/2, .745)], Sh, .0030))
    # latches outside, hinges inside, across the seam at angle 101
    H = hd.patch(leg(.0230), hd.box(80, 124, .06, .40)); K = hd.patch(leg(.0230), hd.box(-124, -80, .06, .40))
    for i, v in enumerate((.29, .70)): L.append(hd.latch(f'greave_latch{i}', H, (.50, v), Sh, .029, 90)); L.append(hd.hinge(f'greave_hinge{i}', K, (.52, v), Sh, .034, .0030, 90))
    L.append(hd.light('greave_light', H, (.50, .50), Sh, (.020, .0024), 90))
    # two ankle lames, arched, sliding under the greave
    for i, (t0, t1, o) in enumerate(((.366, .413, .0172), (.392, .438, .0154))):
        A = sheet(leg(o, 12), hd.box(-128+6*i, 128-6*i, t0, t1, top=peak(-.024, .4), bot=peak(-.024, .4)), .008, .16, up=.0066); L.append(hd.plate(f'greave_lame{i}', A, Sh, 'steel2' if i else 'steel', th=.0028, rim_r=.0028, rim_mat='bronze', edges='b', corner=.010, res=.0022)); L.append(hd.rivets(f'greave_lamerivets{i}', A, [(.07, .62), (.93, .62), (.25, .66), (.75, .66)], Sh, .0026))

W = np.array([(-.259, .006), (-.250, .023), (-.236, .036), (-.215, .049), (-.185, .060), (-.150, .0655), (-.115, .0660), (-.070, .0645), (-.020, .062), (.02, .060), (.055, .057)])
_y = np.linspace(-.259, .055, 315); _k = np.exp(-.5*(np.arange(-24, 25)/9.)**2); _w = np.convolve(np.pad(np.interp(_y, W[:, 0], W[:, 1]), 24, 'reflect', reflect_type='odd'), _k/_k.sum(), 'valid')
def half(y): return np.where(y > .055, .057*np.sqrt(np.clip(1-((y-.055)/.070)**2, 0, 1)), np.interp(y, _y, _w))
def sole(name, y0, y1, bone, heel):
    """solid sole between y0 and y1 (y1 towards the heel): machined side with a groove, tread below, real contact at z = 0"""
    b = hd.Buf(); n = 120; y = y0+(y1-y0)*(np.sin(np.linspace(0, pi/2, n)) if heel else 1-np.cos(np.linspace(0, pi/2, n))); w = half(y); w = np.convolve(np.pad(w, 2, 'edge'), (.1, .2, .4, .2, .1), 'valid'); w[-1 if heel else 0] = .0005 if heel else w[0]
    loop = np.concatenate([np.stack([midx(y)-w, y], -1), np.stack([midx(y)+w, y], -1)[::-1]]); d = hd._nrm(np.roll(loop, -1, 0)-np.roll(loop, 1, 0)); nn = np.stack([d[:, 1], -d[:, 0]], -1); c = loop.mean(0); nn *= np.sign(((loop-c)*nn).sum(-1).mean())
    pr = [(.0045, .0032), (.0014, .0040), (0, .0056), (0, .0092), (.0008, .0099), (.0030, .0101), (.0030, .0117), (.0008, .0119), (0, .0126), (0, .0165), (.0010, .0177), (.0024, .0182), (.0075, .0182)]
    G = np.array([np.column_stack([loop-nn*i, np.full(len(loop), z)]) for i, z in pr]); e, g = loop-c, np.roll(loop, -1, 0)-c; fl = np.sum(e[:, 0]*g[:, 1]-e[:, 1]*g[:, 0]) < 0; b.grid(G, 'steel2', loop_u=True, flip=fl)
    for k, f in ((0, True), (-1, False)): m = len(loop)//2; b.grid(np.stack([G[k][:m], G[k][:m-1:-1]]), 'steel2', flip=f != (not fl))
    p = .0165; ys = np.arange(y0+.012, y1-.008, p)
    for yy in ys:
        ww = float(half(np.array([yy-.007, yy+.009])).min())-.004; x = float(midx(yy))
        if ww < .016: hd._block(b, T((x, yy, .0022)), (ww*1.7, p*.55, .0044), 'rubber', .0012); continue
        for s in (-1, 1): hd._block(b, T((x+s*ww*.60, yy, .0022))@Matrix.Rotation(s*radians(14), 4, 'Z'), (ww*.80, p*.58, .0044), 'rubber', .0012); 
        hd._block(b, T((x, yy-.004, .0024)), (ww*.24, p*.58, .0042), 'rubber', .0012)
    return b.make(name, bone, 35)

def sabaton(L):
    tuck = lambda u, v, P: -np.maximum(0, hd.sdf(P)-.0118)*(1-step(.50, .95, v))        # the first lame lies close to the ankle, below the shin lames
    # lames: (start, end along the crest, bone). The ball joint lies under the edge of the last foot lame
    q = [(.004, .046, Ft), (.034, .078, Ft), (.066, .110, Ft), (.098, .142, Ft), (.130, .176, To), (.164, .210, To)]
    for i, (s0, s1, bone) in enumerate(q):
        s0 -= .010*(i > 0)
        A = 88-2*(i == 0); d = .012+.002*i; g = lambda e, d=d: d*(1-abs(e)**1.3)
        F = sheet(FOOT, hd.box(-A, A, s0, s1-.012, top=lambda e: g(e)*.8, bot=g), .0075 if i else .0035, .26, [tuck] if i == 0 else (), .0080)
        L.append(hd.plate(f'sabaton_lame{i}', F, bone, 'steel' if i % 2 == 0 else 'steel2', th=.0030, rim_r=.0030, rim_mat='bronze', edges='b', corner=.006, res=.0021)); L.append(hd.rivets(f'sabaton_rivets{i}', F, [(.15, .62), (.85, .62)] if i == 1 else [(.10, .60), (.90, .60)], bone, .0028))
    r = [[(.5+s*a, .20), (.5+s*b, .55), (.5+s*c, .86)] for s in (-1, 1) for a, b, c in ((.13, .115, .08), (.27, .25, .20))]
    C = sheet(FOOT, hd.box(-89, 89, .196, LEN-.0005, top=lambda e: .012*(1-abs(e)**1.3)), .0065, .24, [hd.flute(c, .013, .0030) for c in r])
    L.append(hd.plate('sabaton_toecap', C, To, 'steel', th=.0040, rim='step', rim_r=.0016, edges='lr', corner=.001, res=.0017)); L.append(hd.rib('sabaton_toeribs', C, r, To, .0011, 'bronze', lift=.0002)); L.append(hd.rib('sabaton_toecrest', C, [(.5, .20), (.5, .6), (.5, .97)], To, .0018, 'steel2')); L.append(hd.rivets('sabaton_toerivets', C, [(.10, .42), (.90, .42)], To, .0028))
    # heel cup
    S = hd.loft([(.012, .0545, .0665, 0, 0, 2.5), (.045, .0560, .0675, 0, 0, 2.7), (.080, .0525, .0620, 0, 0, 2.5), (.110, .0510, .0550, 0, 0, 2.3), (.150, .0530, .0580, 0, 0, 2.)], (.147, .055, 0), (.147, .055, 1)); hr = [[(.5+s*.10, .15), (.5+s*.12, .5), (.5+s*.20, .85)] for s in (-1, 1)]+[[(.5+s*.22, .32), (.5+s*.25, .6), (.5+s*.33, .85)] for s in (-1, 1)]
    F = hd.patch(S, hd.box(50, 310, .137, .015, top=lambda e: -.088*abs(e)**1.5), keel=.005, keel_w=.12, relief=[hd.flute(c, .013, .0030) for c in hr]); L.append(hd.plate('sabaton_heel', F, Ft, 'steel', th=.0040, rim_r=.0036, rim_mat='bronze', edges='t', corner=.004, res=.0021)); L.append(hd.rib('sabaton_heelribs', F, hr, Ft, .0011, 'bronze', lift=.0002)); L.append(hd.rivets('sabaton_heelrivets', F, [(.30, .88), (.70, .88), (.41, .90), (.59, .90)], Ft, .0026))
    # spur: a swept blade on a bolted shoe
    b = hd.Buf(); P = hd.curve([(.147, .118, .046), (.147, .130, .052), (.147, .142, .066), (.147, .149, .088)])(np.linspace(0, 1, 26)); q = np.linspace(0, 1, 26); k = np.maximum((1-q)**.75, .02)
    hd._sweep(b, P, [(.0150, 0), (.006, .0022), (.0, .0030), (-.006, .0022), (-.0120, 0), (-.006, -.0022), (0, -.0030), (.006, -.0022)], 'blade', np.tile((1., 0, 0), (26, 1)), k)
    for s in (-1, 1): hd._block(b, T((.147+s*.0050, .124, .055))@Matrix.Rotation(radians(6), 4, 'X'), (.0050, .012, .046), 'steel2', .0014); [hd._cyl(b, T((.147+s*.0070, .125, z))@Matrix.Rotation(s*pi/2, 4, 'Y'), .0022, .0018, 'bronze', 6) for z in (.042, .055, .068)]
    L.append(b.make('sabaton_spur', Ft, 35))
    # ankle bosses: they cover the joint drums and carry the first lames
    for s in (-1, 1):
        M = hd.frame(V(ANK)+V((s*.0605, 0, .004)), (s, 0, 0), (0, 0, 1)); b = hd.Buf(); hd._cyl(b, M, .0165, .020, 'mech', 32, z0=-.019); hd._lathe(b, [(.0, 0), (.0235, 0), (.0250, .0014), (.0250, .0050), (.0240, .0062), (.0205, .0068), (.0200, .0058), (.0185, .0058), (.0170, .0085), (.0120, .0112), (.0085, .0118), (.0080, .0104), (.0, .0104)], M, 'steel', 48)
        hd._ring(b, M, .0204, .0186, .0014, 'bronze', 48, z0=.0056); hd._cyl(b, M, .0062, .0030, 'mech', 6, z0=.0100); [hd._cyl(b, M@T((.0225*cos(a), .0225*sin(a), .0058)), .0011, .0012, 'bronze', 10) for a in np.linspace(0, 2*pi, 8, endpoint=False)]; L.append(b.make(f'sabaton_boss{s}', Ft, 35))
    L.append(sole('sabaton_sole', -.106, .125, Ft, True)); L.append(sole('sabaton_solefront', -.2585, -.112, To, False))
    b = hd.Buf(); x = float(midx(-.109)); [hd._block(b, T((x, -.109+k*.0045, .0095)), (.118, .0052, .0125), 'rubber', .0018) for k in (-1, 0, 1)]; L.append(b.make('sabaton_flex', Ft, 35))

def build():
    hd.part('legs_lower'); L = []; greave(L); sabaton(L); return hd.mirror(L)
if __name__ == '__main__' and ('preview' in sys.argv or 'check' in sys.argv):
    c = (.145, -.03, .30); VW = dict(a=[(c, 1.95, 0, 4), (c, 1.95, 40, 8), (c, 1.95, 90, 4), (c, 1.95, 180, 6), (c, 1.95, -50, 8)], b=[((.15, -.09, .09), 1.05, 32, 24), ((.15, -.06, .09), 1.05, 95, 8), ((.147, .05, .12), 1.05, 150, 14)], e=[((.147, .11, .06), .5, 125, 10), ((.147, -.07, .0), .95, 60, -25), ((.145, -.02, .19), .6, 25, 10)], c=[((.14, -.03, .38), 1.1, 22, 6), ((.14, 0, .38), 1.1, 100, 5), ((.14, 0, .38), 1.1, 165, 8)], d=[((0, 0, .33), 2.4, -25, 6), ((0, 0, .33), 2.4, 0, 14)])
    if 'check' in sys.argv: hd.reset(); o = build(); hd.stats(o); hd.clearance(o[:len(o)//2])
    if 'under' in sys.argv:                                    # look at the tread: the feet are turned upside down for this picture
        def flip():
            o = [x for x in build() if 'sabaton' in x.name]
            for x in o: x.data.transform(T((0, 0, .25))@Matrix.Rotation(pi, 4, 'Y'))
            return o
        hd.preview(flip, 'legs_lower_under', under=False, views=[((.15, -.06, .2), 1.3, 40, 45)], w=640, samples=32)
    if 'knee' in sys.argv:                                     # together with the neighbour part
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import legs_upper; hd.preview(lambda: legs_upper.build()+build(), 'legs_lower_knee', views=[((0, 0, .50), 3.2, -28, 6), ((.14, -.03, .47), 1.2, 25, 6), ((.14, 0, .45), 1.3, 100, 6), ((0, 0, .50), 3.2, 180, 6)], w=560, samples=40)
    for k in VW:
        if k in sys.argv: hd.preview(build, 'legs_lower_'+k, views=VW[k], w=460 if k == 'a' else 640, samples=40)
    if not set(sys.argv) & {'check', 'under', 'knee', *VW}:
        import time; t = time.time(); hd.reset(); o = build(); print('build seconds', round(time.time()-t, 1)); hd.clearance(o[:50]); hd.preview(build, 'legs_lower', close=((.14, -.03, .28), 2.2, 32, 10, 85))
