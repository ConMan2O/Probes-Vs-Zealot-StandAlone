"""Backplate and power unit: fluted main plates with a spine channel, two stepped shoulder-blade skins, side hinges and latches, and a slim
reactor housing that swells out of the plates between the shoulder blades.   bl.sh parts/backplate.py preview [close|top|side]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hd, numpy as np
from mathutils import Matrix
B = 'Chest'; T = Matrix.Translation; OFF = .021

# ---------------------------------------------------------------- helpers
def inv(O, pts):
    """(a, t) points -> (u, v) of an outline: lets relief and hardware be placed in body coordinates"""
    q = np.linspace(0, 1, 161); U, W = np.meshgrid(q, q); G = O(U, W); sc = np.ptp(G.reshape(-1, 2), axis=0); out = []
    for p in np.asarray(pts, float).reshape(-1, 2):
        i = np.argmin((((G-p)/sc)**2).sum(-1)); x = np.array([U.flat[i], W.flat[i]])
        for _ in range(6):
            f = lambda x: O(np.array([x[0]]), np.array([x[1]]))[0]/sc; e = 2e-3; c = np.clip(x, e, 1-e)
            J = np.stack([(f(c+(e, 0))-f(c-(e, 0)))/(2*e), (f(c+(0, e))-f(c-(0, e)))/(2*e)], -1); x = np.clip(x+np.clip(np.linalg.lstsq(J, p/sc-f(x), rcond=None)[0], -.05, .05), 0, 1)
        out.append(tuple(x))
    return out
def ang(S, x, z):
    """torso angle of the back point with the given x and z"""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); y = np.full(x.shape, .15)
    for _ in range(12): P = S(180-np.degrees(np.arctan2(x, y)), z); r2 = P[..., 0]**2+(P[..., 1]-.008)**2; y = np.sqrt(np.maximum(r2-x*x, 1e-4))
    return 180-np.degrees(np.arctan2(x, y)), y+.008
def crest(S, pts, h, w):
    """forged crease with long hollow flanks along (angle, z) points; no hard border, so big sheets stay clean"""
    c = hd.curve(pts)(np.linspace(0, 1, 240)); C = S(c[:, 0], c[:, 1]); at = np.linspace(0, 1, 240); e = hd.step(0, .35, at)*hd.step(0, .16, 1-at)
    def f(u, v, P):
        X = P.reshape(-1, 3); out = np.zeros(len(X)); lo, hi = C.min(0)-.05, C.max(0)+.05; near = np.nonzero(((X > lo) & (X < hi)).all(1))[0]
        for k in range(0, len(near), 8000):
            i = near[k:k+8000]
            d2 = np.maximum((X[i]**2).sum(1)[:, None]+(C**2).sum(1)[None]-2*X[i]@C.T, 0); g = np.exp(-(np.sqrt(d2+5e-6)-.0022)/w)*e[None]; out[i] = g.max(1)
        return h*out.reshape(u.shape)
    return f
_tab = {}
def planar(S, h):
    """the back as a sheet over (x, z), raised by h(x, z): the frame in which the power unit is drawn"""
    if id(S) not in _tab: X, Z = np.meshgrid(np.arange(-.15, .1501, .002), np.arange(1.28, 1.7401, .002)); _tab[id(S)] = (S, ang(S, X, Z)[1])      # solved once, then looked up
    Y = _tab[id(S)][1]
    def f(x, z): y = hd._bl(Y, (x+.15)/.002, (z-1.28)/.002); return np.stack([x, y+h(x, z), z], -1)
    return hd.Surf(f, .0012, .0012, lambda x, z: np.stack([x*0, x*0, z], -1), (.01, 1.5))
ip = lambda z, *k: np.interp(z, [q[0] for q in k], [q[1] for q in k])
def smooth(*k):
    """smooth curve value(z) through (z, value) knots"""
    c = hd.curve(sorted(k))(np.linspace(0, 1, 300)); return lambda z: np.interp(z, c[:, 0], c[:, 1])

# ---------------------------------------------------------------- shape of the power unit
XO = smooth((1.380, .029), (1.420, .040), (1.470, .056), (1.530, .074), (1.590, .084), (1.635, .080), (1.676, .062))      # outer edge
XI = smooth((1.380, .0135), (1.440, .0165), (1.520, .0215), (1.600, .0225), (1.676, .0200))                                # inner edge
HC = smooth((1.380, .013), (1.420, .024), (1.480, .041), (1.550, .057), (1.610, .054), (1.650, .040), (1.676, .025))       # height at the column
HE = smooth((1.380, .007), (1.420, .010), (1.455, .0185), (1.60, .0185), (1.676, .0165))                                  # height at the outer edge
def hump(x, z):
    s = np.clip((np.abs(x)-XI(z))/(XO(z)-XI(z)), -.6, 1.3); k = .57; a = .12*np.maximum(s, 0)/k; b = .12+.88*(s-k)/(1-k); w = .03     # calm top, crease, steep flank
    d = np.maximum(w-np.abs(a-b), 0)/w; p = np.maximum(a, b)+d*d*w*.25; return HC(z)+(HE(z)-HC(z))*p

def build():
    hd.part('backplate'); S = hd.wrap('torso', OFF, 14); L = []; C = []                 # L is mirrored, C sits on the centre line
    A = lambda x, z: (float(ang(S, x, z)[0]), z)
    # ---- main plate: arm hole mirrors the breastplate, inner edge leaves the channel for the vertebrae
    O = hd.sides([(93, 1.510), (93, 1.510), (112, 1.543), (122.5, 1.598), (124.5, 1.660), (133, 1.711), (133, 1.711), (148, 1.716), (161, 1.715), (170.5, 1.706)],
                 [(170.5, 1.706), (171, 1.50), (170.5, 1.40), (168, 1.312)], [(92.5, 1.325), (120, 1.316), (150, 1.303), (168, 1.312)], [(93, 1.510), (92.5, 1.42), (92.5, 1.325)])
    iv = lambda *p: inv(O, p)
    fan = []
    for i in range(6): x0 = .046+.0072*i; x1 = .052+.0215*i; z1 = 1.452+.0065*i; fan.append(iv(*[A(x0+(x1-x0)*q**1.5, 1.318+.002*i+(z1-1.318-.002*i)*q) for q in np.linspace(0, 1, 7)]))
    def swell(u, v, P): return .0035*np.exp(-((P[..., 0]-.10)/.05)**2-((P[..., 2]-1.42)/.055)**2)
    F = hd.patch(S, O, relief=[swell]+[hd.flute(c, .017, .0042, taper=.18) for c in fan])
    L.append(hd.plate('backplate_main', F, B, 'steel', rim_r=.0046, rim_mat='bronze', corner=.012, res=.0024))
    L.append(hd.rib('backplate_ribs', F, fan, B, .0013, 'bronze', lift=.0002, taper=.18))
    flank = iv((113, 1.520), (116, 1.47), (119, 1.42), (117, 1.37), (112, 1.335)); L.append(hd.seam('backplate_seam', F, flank, B, .0014))
    L.append(hd.rivets('backplate_rivets', F, iv((98, 1.340), (106, 1.337), (135, 1.325), (157, 1.320), (120, 1.533)), B, .0034))
    b = hd.Buf(); q = np.linspace(120, 160, 401); k = q[np.argmin(np.abs(S(q, np.full(401, 1.703))[:, 0]-.1085))]; M = hd.frame(S(k, 1.703), S.n(k, 1.703), (1, 0, -.15))                              # keeper that swallows the end of the breastplate's shoulder strap
    hd._block(b, M@T((0, .0010, .0042)), (.0370, .0270, .0165), 'steel2', .0030, (.90, .80)); hd._block(b, M@T((0, 0, .0012)), (.0480, .0190, .0036), 'mech', .0010)
    [hd._cyl(b, M@T((s*.0115, 0, .0118)), .0024, .0020, 'bronze', 6) for s in (-1, 1)]; L.append(b.make('backplate_keeper', B, 35))
    Z = hd.patch(hd.wrap('torso', .0134, 14), hd.box(85, 99, 1.500, 1.350)); L.append(hd.plate('backplate_splint', Z, B, 'carbon', th=.0020, rim='plain', corner=.004, res=.0030))      # closes the side seam from below
    # ---- shoulder blade: an under-lame and the sculpted skin on top of it
    def blade(d, g):                                        # g = how far the edge steps outwards
        return hd.sides([(173.5, 1.672+g*.0004), (162, 1.664+g*.0004), (150, 1.646+g*.0005), (137, 1.626+g*.0005)], [(137, 1.626+g*.0005), (129-g*.4, 1.592), (117-g*.4, 1.546-g*.0002), (105-g*.5, 1.514-g*.0009)],
                        [(173.5, 1.480-g*.001), (163, 1.452-g*.001), (152, 1.436-g*.0011), (152, 1.436-g*.0011), (136, 1.466-g*.0011), (120, 1.494-g*.001), (105-g*.5, 1.514-g*.0009)], [(173.5, 1.672+g*.0004), (173.5, 1.58), (173.5, 1.480-g*.001)])
    O1 = blade(0, 9); O2 = blade(0, 0)
    F1 = hd.patch(S.lift(.0070), O1); L.append(hd.plate('backplate_lame', F1, B, 'steel2', th=.003, rim_r=.0030, corner=.004, res=.0026))
    def sculpt(u, v, P):                                    # the plate rises to the housing, dips, then swells over the blade
        x, z = P[..., 0], P[..., 2]; rise = .010*(1-hd.step(0, .032, x-XO(z)))*hd.step(1.44, 1.49, z); return rise+.0075*np.exp(-((x-.128)/.030)**2-((z-1.560)/.045)**2)
    tip = (158, 1.452); ends = [((146, 1.482), (128, 1.518), (111, 1.523)), ((150, 1.500), (138, 1.546), (126, 1.571)), ((154, 1.520), (148, 1.574), (140, 1.613))]
    F2 = hd.patch(S.lift(.0130), O2, relief=[sculpt]+[crest(S.lift(.0130), (tip,)+e, .0070-.0008*i, .0075) for i, e in enumerate(ends)])
    L.append(hd.plate('backplate_blade', F2, B, 'steel', th=.0035, rim_r=.0036, rim_mat='bronze', corner=.004, res=.0017))
    L.append(hd.rivets('backplate_blade_rivets', F2, inv(O2, [(109, 1.518), (125, 1.560), (152, 1.446), (138, 1.606), (168, 1.474)]), B, .0032))
    # ---- power unit, drawn in (x, z)
    H = planar(S, hump)
    zs = lambda a, b, n=9: np.linspace(a, b, n)
    def wing(z0, z1, ch0, ch1, lift, p=1.):                 # one armoured shroud between two swept edges
        t = lambda z, ch: [(XI(z)+(XO(z+ch*q**p)-XI(z))*q, z+ch*q**p) for q in np.linspace(0, 1, 7)]; top, bot = t(z0, ch0), t(z1, ch1)
        return hd.sides(top, [(XO(z), z) for z in zs(top[-1][1], bot[-1][1])], bot, [(XI(z), z) for z in zs(z0, z1)]), H.lift(lift)
    Ot, St = wing(1.548, 1.386, -.030, .002, 0); Ft = hd.patch(St, Ot, relief=[hd.flute([(.42, .22), (.46, .55), (.55, .90)], .012, .0022, 'groove')])
    L.append(hd.plate('backplate_unit_tail', Ft, B, 'steel', th=.0045, rim_r=.0032, rim_mat='bronze', edges='lrb', corner=.005, res=.0020))
    Ou, Su = wing(1.675, 1.532, -.024, -.050, .0050, 1.6); hole = (.17, .54, .27, .72); Fu = hd.patch(Su, Ou)
    L.append(hd.plate('backplate_unit_shroud', Fu, B, 'steel', th=.0045, rim_r=.0036, rim_mat='bronze', corner=.006, res=.0020, holes=[hole]))
    L.append(hd.vent('backplate_unit_exhaust', Fu, hole, B, 7, 'mech', depth=.012))
    L.append(hd.bolts('backplate_unit_bolts', Fu, [(.17, .13), (.52, .13), (.17, .87), (.74, .90)], B, .0030))
    L.append(hd.light('backplate_unit_light', Ft, (.30, .42), B, (.026, .0026), 90))
    # column between the shrouds
    K = planar(S, lambda x, z: HC(z)); D = K.lift(-.016); C.append(hd.shell('backplate_unit_tray', D, B, 'dark', (-.034, .034), (1.390, 1.672)))
    b = hd.Buf()
    for z in np.arange(1.548, 1.634, .0066):
        w = float(XI(z))-.0012; x = np.linspace(-w, w, 15); P = K(x, np.full(15, z)); P[:, 1] -= .0045+.0035*(x/w)**2; t = .0011; hd._sweep(b, P, [(-t, -.0100), (-t, -t), (-t*.4, 0), (t*.4, 0), (t, -t), (t, -.0100)], 'mech', np.repeat([[0, 1., 0]], 15, 0))
    C.append(b.make('backplate_unit_fins', B, 35))
    cap = hd.sides([(-.0205, 1.674), (0, 1.678), (.0205, 1.674)], [(.0205, 1.674), (.0212, 1.640)], [(-.0212, 1.640), (0, 1.630), (.0212, 1.640)], [(-.0205, 1.674), (-.0212, 1.640)]); Fc = hd.patch(K.lift(.001), cap, keel=.003)
    C.append(hd.plate('backplate_unit_cap', Fc, B, 'steel2', th=.004, rim='step', rim_r=.0011, corner=.004, res=.0018)); C.append(hd.bolts('backplate_unit_capbolts', Fc, [(.24, .45), (.76, .45)], B, .0026))
    yo = hd.sides([(-.0205, 1.553), (0, 1.553), (.0205, 1.553)], [(.0205, 1.553), (.0195, 1.490)], [(-.0195, 1.490), (0, 1.490), (.0195, 1.490)], [(-.0205, 1.553), (-.0195, 1.490)]); C.append(hd.plate('backplate_unit_yoke', hd.patch(K.lift(-.0085), yo), B, 'steel2', th=.004, rim='step', rim_r=.0009, corner=.004, res=.0020))
    C.append(hd.joint('backplate_unit_coupler', K.frame(0, 1.520, 0, -.0060), .0180, .016, B))
    for i in range(4):
        z = 1.499-.0275*i; w = float(XI(z-.015))-.0010; q = hd.sides([(-w, z), (0, z), (w, z)], [(w, z), (w*.96, z-.026)], [(-w*.96, z-.026), (0, z-.035), (w*.96, z-.026)], [(-w, z), (-w*.96, z-.026)])
        C.append(hd.plate(f'backplate_unit_scale{i}', hd.patch(K.lift(-.0020-.0012*i), q, keel=.0035, keel_w=.7), B, 'steel2', th=.003, rim_r=.0018, rim_mat='bronze', edges='b', corner=.003, res=.0016))
    # ---- looms: to the shoulders above the blade skin, to the spine beside the channel
    G = planar(S, lambda x, z: 0*x); g = lambda x, z, h: tuple(G.lift(h)(np.array([x]), np.array([z]))[0])
    L.append(hd.cable('backplate_loom_shoulder', [g(.062, 1.648, .017), g(.082, 1.660, .0125), *[tuple(S.lift(h)(a, z)) for a, z, h in ((139, 1.662, .0100), (130, 1.654, .0100), (123, 1.638, .0085), (117, 1.612, -.0060))]], B, 6, .0026, .0046, (.22, .62), seed=3))
    L.append(hd.cable('backplate_loom_spine', [g(.030, 1.402, .010), g(.0335, 1.375, .0085), g(.0335, 1.340, .0085), g(.030, 1.313, .008)], B, 5, .0020, .0034, (.45,), seed=5))
    L = hd.mirror(L)
    # ---- side seam: hinges on the right, latches on the left
    q = hd.wrap('torso', .0265, 14)
    N = [hd.latch(f'backplate_latch{i}', q, (90, z), B, .036, -90) for i, z in enumerate((1.470, 1.365))]
    h = [hd.hinge(f'backplate_hinge{i}', q, (90, z), B, .040, .0044, 90) for i, z in enumerate((1.470, 1.365))]; k = hd.mirror(h)[len(h):]; [hd.bpy.data.objects.remove(o) for o in h]
    out = L+C+N+k
    if 'preview' in sys.argv: hd.clearance(out)
    return out

if __name__ == '__main__' and 'preview' in sys.argv:
    V = dict(all=['back', ((0, .1, 1.51), 1.30, 180, 6), ((0, .1, 1.51), 1.30, 138, 14)], close=[((0, .18, 1.54), .72, 165, 10), ((.10, .12, 1.52), .72, 130, 5), ((.05, .15, 1.38), .60, 172, -4)],
             side=[((.15, .02, 1.45), .9, 90, 4), ((-.15, .02, 1.45), .9, -96, 4), ((0, .15, 1.6), 1.0, 180, 52)])
    m = next((k for k in V if k in sys.argv), 'all'); hd.preview(build, 'backplate' if m == 'all' else 'backplate_'+m, views=V[m], w=640, samples=40)
