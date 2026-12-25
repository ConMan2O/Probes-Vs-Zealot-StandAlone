"""Legs: hexagon knee plate, splinted greave over a wrapped calf, armoured split-toe boot (big toe apart), cords, treaded soles.
bl.sh parts/ashi.py preview"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from okit import *
from hd import KNEE, ANK, BALL
Sh, Ft, To = 'Shin_L', 'Foot_L', 'Toe_L'; g = lambda x, c, w: np.exp(-((x-c)/w)**2)
midx = lambda y: np.interp(-np.asarray(y, float), [-.055, .25], [.147, .166])
# arches from the ankle (level) to the ball (upright): crest y, z | foot of the arch y, z | half width | squareness
ROWS_ = np.array([(.0, .222, .052, .190, .0540, .88), (-.0145, .196, .048, .160, .0545, .86), (-.0255, .172, .046, .130, .0580, .86), (-.0405, .148, .041, .090, .0610, .87), (-.062, .126, .029, .050, .0625, .86), (-.094, .108, -.002, .020, .0625, .84), (-.127, .086, -.062, .014, .0650, .80), (-.158, .069, -.112, .014, .0670, .78), (-.182, .058, -.140, .014, .0680, .76)])
_l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ROWS_[:, :2], axis=0), axis=1))])
def foot_f(a, s):
    k = np.interp(s, _l, np.arange(len(_l))); q = hd._bl(ROWS_[:, None, :].repeat(2, 1), np.zeros_like(k), k); cy, cz, by, bz, w, p = np.moveaxis(q, -1, 0); an = np.radians(a); si = np.sign(an)*np.abs(np.sin(an))**p; c = np.abs(np.cos(an))**p; y = by+(cy-by)*c; return np.stack([midx(y)+w*si, y, bz+(cz-bz)*c], -1)
FOOT = hd.Surf(foot_f, .4, .0008, lambda a, s: np.stack([midx(0*a), 0*a-.05, 0*a+.03], -1), (20, .13))
# toes along -Y: big toe (inside) and the others
BIG = dict(x=.1275, rows=[(.108, .0290, .0400, .0040, .032, 2.6), (.150, .0290, .0370, .0020, .028, 2.7), (.190, .0282, .0330, .0, .024, 2.7), (.222, .0250, .0275, -.0005, .019, 2.6), (.243, .0180, .0205, -.001, .014, 2.4), (.2545, .0095, .0120, -.001, .012, 2.2), (.2585, .0020, .0030, -.001, .011, 2.)])
OTH = dict(x=.1905, rows=[(.108, .0335, .0360, .0025, .030, 2.6), (.145, .0350, .0330, .0010, .026, 2.7), (.180, .0325, .0290, -.0025, .022, 2.7), (.206, .0270, .0240, -.0060, .017, 2.5), (.223, .0190, .0180, -.0090, .013, 2.3), (.2325, .0095, .0105, -.0110, .011, 2.2), (.2360, .0020, .0030, -.0115, .010, 2.)])
def outline(x, rows_, y0, m=90):
    S = hd.loft(rows_, (x, 0, 0), (x, -1, 0), (0, 0, 1)); t = rows_[-1][0]-(rows_[-1][0]-y0)*np.linspace(0, 1, m)**1.8; A = S(np.full(m, 90.), t)[:, :2]; B = S(np.full(m, -90.), t)[:, :2]; return np.concatenate([A[::-1], B])
def sole(name, loop, bone, tread, h=1.):
    b = hd.Buf(); loop = V(loop); d = _nrm(np.roll(loop, -1, 0)-np.roll(loop, 1, 0)); nn = np.stack([d[:, 1], -d[:, 0]], -1); c = loop.mean(0); nn *= np.sign(((loop-c)*nn).sum(-1).mean()); pr = [(.0060, .0032), (.0020, .0040), (0, .0056), (0, .0092), (.0008, .0099), (.0030, .0101), (.0030, .0117), (.0008, .0119), (0, .0126), (0, .0165), (.0010, .0177), (.0024, .0182), (.0100, .0182)]
    G = np.array([np.column_stack([loop-nn*i, np.full(len(loop), z*h)]) for i, z in pr]); e, q = loop-c, np.roll(loop, -1, 0)-c; fl = np.sum(e[:, 0]*q[:, 1]-e[:, 1]*q[:, 0]) < 0; b.grid(G, 'urushi2', loop_u=True, flip=fl); m = len(loop)//2
    for k, f in ((0, True), (-1, False)): b.grid(np.stack([G[k][:m], G[k][:m-1:-1]]), 'rubber', flip=f != (not fl))
    for x, y, w, l in tread: hd._block(b, T((x, y, .0022)), (w, l, .0044), 'rubber', .0012)
    return b.make(name, bone, 35)
def greave():
    L = []; W = hd.wrap('shin', .0165, 12); C = hd.wrap('shin', .0090, 10); wrapf = lambda a, t: .0030*np.abs(np.sin(np.pi*(t/.030+a/360)))**.55-.001; L.append(hd.shell('ashi_wrap', C, Sh, 'gi', (0, 360), (.070, .470), wrapf, .0030))
    crest = lambda u, v, P: .0075*np.maximum(0, 1-np.abs(2*u-1)/.55)**1.4
    F = hd.patch(W.lift(.003), hd.box(-27, 27, .068, .400, top=lambda e: .004*abs(e), bot=lambda e: .016*(1-abs(e)**1.4), left=lambda e: 5*e, right=lambda e: -5*e), relief=[crest]); L.append(hd.plate('ashi_front', F, Sh, 'urushi', th=.0045, rim_r=.0030, rim_mat='silver', corner=.007, res=.0020)); L.append(hd.rivets('ashi_front_rivets', F, [(x, y) for x in (.13, .87) for y in (.05, .5, .95)], Sh, .0030, 'silver', None)); L.append(hd.seam('ashi_front_seam', F, [[(.24, .10), (.27, .5), (.32, .90)], [(.76, .10), (.73, .5), (.68, .90)]], Sh, .0010, 'urushi'))
    Q = hd.patch(W.lift(.0125), hd.box(-13, 13, .150, .300, top=lambda e: .014*abs(e)**1.3, bot=lambda e: -.020*abs(e)**1.3), keel=.0060, keel_w=.9); L.append(hd.plate('ashi_inlay', Q, Sh, 'blood', th=.0045, rim='step', rim_r=.0014, rim_mat='silver', corner=.004, res=.0016)); L.append(hd.bolts('ashi_inlay_bolts', Q, [(.5, .13), (.5, .87)], Sh, .0022))
    for s in (1, -1):
        for k, a in enumerate((46, 74, 102)):
            w = 11.5; F = hd.patch(W, hd.box(*sorted((s*(a-w), s*(a+w))), .078+.012*k, .392-.016*k, left=lambda e: 1.6*e, right=lambda e: -1.6*e, top=lambda e: -.006*(1-abs(e)**1.5), bot=lambda e: .007*(1-abs(e)**1.5)), keel=.0036, keel_w=.9); L.append(hd.plate(f'ashi_splint{s}{k}', F, Sh, 'urushi', th=.0040, rim_r=.0022, rim_mat='silver', edges='tb', corner=.005, res=.0024))
        for i, t in enumerate((.135, .235, .335)):
            X = hd.patch(W.lift(.0055), hd.box(*sorted((s*30, s*116)), t-.011, t+.011)); L.append(hd.plate(f'ashi_cross{s}{i}', X, Sh, 'urushi', th=.0030, rim_r=.0022, rim_mat='silver', edges='tb', corner=.003, res=.0024)); L.append(hd.rivets(f'ashi_cross{s}{i}_rivets', X, [(x, .5) for x in (.18, .50, .82)], Sh, .0028, 'silver', None))
    for i, t in enumerate((.135, .235, .335)): X = hd.patch(C.lift(.0040), hd.box(112, 248, t-.013, t+.013)); L.append(hd.strap(f'ashi_strap{i}', X, [(0, .5), (.5, .5), (1, .5)], Sh, .020, .0032, .5, 4, 'leather', metal='silver', stitch=False))
    # knee: hexagon scales under one proud plate
    K = hd.wrap('shin', .0215, 14); hexr = lambda u, v, P: .0032*np.maximum(np.cos(2*pi*u*7)*np.cos(2*pi*v*4), 0)**.5
    F = hd.patch(K, hd.box(-78, 78, -.078, .072, top=lambda e: .030*abs(e)**1.8, bot=lambda e: -.018*abs(e)**1.6), relief=[hexr]); L.append(hd.plate('ashi_knee', F, Sh, 'urushi2', th=.0040, rim_r=.0030, rim_mat='silver', corner=.014, res=.0020))
    F = hd.patch(K.lift(.0075), hd.sides([(-26, -.056), (0, -.070), (26, -.056)], [(26, -.056), (44, -.004), (24, .050)], [(-24, .050), (0, .062), (24, .050)], [(-26, -.056), (-44, -.004), (-24, .050)]), relief=[lambda u, v, P: .0105*np.maximum(0, 1-np.maximum(np.abs(2*u-1), np.abs(2*v-1)))**.8]); L.append(hd.plate('ashi_kneeplate', F, Sh, 'blood', th=.0045, rim_r=.0032, rim_mat='silver', corner=.006, res=.0018)); L.append(hd.rivets('ashi_kneeplate_rivets', F, [(.12, .14), (.88, .14), (.12, .86), (.88, .86)], Sh, .0030, 'silver', None)); return L
def boot():
    L = []; o, F = rows('kutsu', FOOT, 5, lambda i: (-88, 88), (.022, .184), lambda i: 'urushi', Ft, lambda i: 13, up=.0055, th=.0032, res=.0020, scale_h=.0028, knots=False, bot=lambda e: .012*(1-abs(e)**1.6)); L += o
    L.append(hd.shell('kutsu_tongue', FOOT.lift(-.0045), Ft, 'rubber', (-88, 88), (.020, .186), lambda a, t: .0014*np.sin(t*700), .0030))
    # shaft, heel cup, ankle discs
    S = hd.loft([(.020, .0520, .0690, 0, 0, 2.5), (.060, .0535, .0690, 0, 0, 2.6), (.100, .0500, .0620, 0, .002, 2.4), (.150, .0480, .0560, 0, .006, 2.2), (.210, .0480, .0540, 0, .012, 2.), (.240, .0490, .0550, 0, .014, 2.)], (.147, .055, 0), (.147, .055, 1)); L.append(hd.shell('kutsu_shaft', S.lift(-.003), Ft, 'gi', (0, 360), (.030, .232), lambda a, z: .0024*np.sin(z*300+.04*a+np.sin(np.radians(3*a)))*hd.step(.10, .14, z), .0030))
    H = hd.patch(S, hd.box(48, 312, .150, .014, top=lambda e: -.092*abs(e)**1.5), keel=.006, keel_w=.14, relief=[hd.flute([(.5+s*x, .30), (.5+s*x*1.15, .6), (.5+s*x*1.6, .88)], .015, .0034) for s in (1, -1) for x in (.09, .20)]); L.append(hd.plate('kutsu_heel', H, Ft, 'urushi', th=.0042, rim_r=.0036, rim_mat='silver', edges='t', corner=.004, res=.0021)); L.append(hd.rivets('kutsu_heel_rivets', H, [(.30, .88), (.70, .88), (.42, .90), (.58, .90)], Ft, .0028, 'silver', None))
    for s in (-1, 1):
        M = hd.frame(V(ANK)+V((s*.0570, 0, .004)), (s, 0, 0), (0, 0, 1)); b = hd.Buf(); hd._lathe(b, [(0, -.012), (.0240, -.012), (.0255, .0014), (.0255, .0050), (.0245, .0062), (.0210, .0068), (.0200, .0052), (.0150, .0052), (.0140, .0090), (.0100, .0112), (0, .0114)], M, 'silver', 40); [hd._cyl(b, M@T((.0175*cos(a), .0175*sin(a), .0050)), .0016, .0014, 'mech', 6) for a in np.linspace(0, 2*pi, 6, endpoint=False)]; L.append(b.make(f'kutsu_disc{s}', Ft, 35))
    # cords: round the ankle and crossed over the instep
    q = np.linspace(0, 2*pi, 26); L.append(rope('kutsu_cord0', [(.147+.0535*np.cos(a), .046-.0625*np.sin(a)+.0, .176+.008*np.sin(a)) for a in q], .0068, Ft, 3, mats=('ropered',)))
    for s in (1, -1): L.append(rope(f'kutsu_cord{s}', [tuple(FOOT.lift(l)(np.array(a), np.array(t))) for a, t, l in ((s*86, .070, .010), (s*52, .066, .013), (s*18, .088, .0145), (-s*18, .116, .0145), (-s*52, .120, .013), (-s*86, .118, .010))], .0062, Ft, 3, mats=('ropered',)))
    # the two toe halves
    for nm, q, tl in (('big', BIG, .2583), ('oth', OTH, .2358)):
        S = hd.loft(q['rows'], (q['x'], 0, 0), (q['x'], -1, 0), (0, 0, 1)); L.append(hd.shell('kutsu_in_'+nm, S.lift(-.0035), To, 'rubber', (0, 360), (.112, tl-.006), res=.004)); e = tl-.108
        for i, (a, b_, m) in enumerate(((.108, .108+e*.40, 'urushi'), (.108+e*.30, .108+e*.68, 'urushi'), (.108+e*.58, tl, 'blood'))):
            F = hd.patch(S, hd.box(-100, 100, a, b_, bot=(lambda e_: .010*(1-abs(e_)**1.5)) if i < 2 else None, top=lambda e_: .009*(1-abs(e_)**1.5) if i else 0), relief=[lambda u, v, P, i=i: (.0062*v-.0030 if i < 2 else .0008)+.0030*np.maximum(0, 1-np.abs(2*u-1)/.30)*(1 if i < 2 else 1-v)]); L.append(hd.plate(f'kutsu_{nm}{i}', F, To, m, th=.0030, rim='roll' if i < 2 else 'plain', rim_r=.0025, rim_mat='silver', edges='b', corner=.003 if i < 2 else .0005, res=.0017)); 
            if i < 2: L.append(hd.rivets(f'kutsu_{nm}{i}_rivets', F, [(.16, .55), (.84, .55)], To, .0025, 'silver', None))
        L.append(sole('kutsu_sole_'+nm, outline(q['x'], [(r[0], r[1]+.0030, *r[2:]) for r in q['rows']], .113), To, [(q['x']+r[3], -t, r[1]*1.35, .009) for t, r in ((y, q['rows'][int(np.argmin([abs(r[0]-y) for r in q['rows']]))]) for y in np.arange(.128, tl-.022, .0165))]))
    y = np.linspace(-.106, .055, 40); w = np.interp(y, [-.106, -.06, 0, .055], [.0655, .0640, .0600, .0565]); th = np.linspace(0, pi, 30)[1:-1]; loop = np.concatenate([np.stack([midx(y)+w, y], -1), np.stack([.147+.0565*np.cos(th), .055+.0700*np.sin(th)], -1), np.stack([midx(y)-w, y], -1)[::-1]])
    L.append(sole('kutsu_sole', loop, Ft, [(float(midx(yy))+s*.031, yy, .050, .010) for yy in np.arange(-.094, .110, .0175) for s in (-1, 1)])); b = hd.Buf(); [hd._block(b, T((float(midx(-.109)), -.110+k*.0045, .0100)), (.122, .0052, .0130), 'rubber', .0018) for k in (-1, 0, 1)]; L.append(b.make('kutsu_flex', Ft, 35)); return L
def build(): hd.part('ashi'); return hd.mirror(greave()+boot())
if __name__ == '__main__' and 'preview' in sys.argv:
    import time; t = time.time(); hd.reset(); O = build(); print('build', round(time.time()-t)); hd.stats(O); c = (.145, -.03, .30)
    if 'check' in sys.argv: hd.clearance([o for o in O if not o.name.endswith('_m')])
    hd.render('ashi.png', O, [(c, 2.1, 0, 4), (c, 2.1, 40, 8), (c, 2.1, 90, 4), (c, 2.1, 175, 6), ((.15, -.08, .10), 1.1, 30, 35)], 500, 720, 40)
