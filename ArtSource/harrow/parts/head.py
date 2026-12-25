"""Harrow's head: narrow bone-steel mask with two cold eyes, deep pointed hood in two layers of worn cloth."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hd, numpy as np
from math import *
from mathutils import Matrix, Vector
from hd import V, step, _nrm
import kit, rag
from rag import noise, fbm, tent, lap
CY = -.012; AX = dict(a=(0, CY, 0), b=(0, CY, 1)); T = Matrix.Translation
wrapd = lambda a: np.abs((np.asarray(a, float)+180) % 360-180)
# ------------------------------------------------------------------ mask
FACE = [(1.846, .0130, .0660, 0, .004, 2.), (1.858, .0250, .0800, 0, .004, 2.2), (1.880, .0370, .0900, 0, .002, 2.3), (1.915, .0480, .0980, 0, 0, 2.3), (1.950, .0590, .1040, 0, 0, 2.2), (1.985, .0670, .1080, 0, 0, 2.2), (2.020, .0705, .1080, 0, 0, 2.2), (2.060, .0690, .1000, 0, 0, 2.2), (2.105, .0580, .0800, 0, 0, 2.2)]
EYE = (.0275, 1.9880)
def relief(x, z):
    """the carved face as height over the smooth shell (metres)"""
    ax = np.abs(x); g = lambda d, w: np.exp(-(d/w)**2); h = 0*x
    h += .0165*np.maximum(0, 1-ax/(.0095+.10*np.clip(1.985-z, 0, .05)))**1.2*step(1.926, 1.945, z)*(1-step(1.995, 2.030, z))                          # nose blade
    brow = 1.9985+.30*ax-1.4*ax*ax; h += .0125*step(brow-.0035, brow+.0020, z)*(1-step(brow+.010, brow+.050, z))*(1-.55*step(.045, .066, ax))                              # brows, falling to the nose
    ex, ez = (ax-EYE[0])/.0205, (z-EYE[1]+.0015-.22*(ax-EYE[0]))/.0112; r = np.sqrt(ex*ex+ez*ez); h -= .0200*(1-step(.55, 1.12, r))                                      # sockets
    ck = z-(1.9665-.55*(ax-.030)); h += .0085*g(ck, .0085)*step(.016, .034, ax)*(1-step(.058, .072, ax))                                                                 # cheek bones
    h -= .0130*g((ax-.0385+.12*(1.93-z))/.0125, 1)*g((z-1.922)/.0230, 1)                                                                                                # hollow cheeks
    jaw = z-(1.876+.55*np.maximum(ax-.016, 0)); h += .0035*g(jaw, .010)*step(.008, .02, ax)
    m = step(1.868, 1.874, z)*(1-step(1.916, 1.923, z)); t = np.abs(np.mod(ax/.0072+.5, 1)-.5)*2; h -= .0058*m*(1-step(.026, .029, ax))*step(.42, .78, t)                    # the mouth: a row of slots
    h += .0022*g((z-1.9215), .0022)*(1-step(.028, .034, ax))+.0022*g((z-1.8700), .0022)*(1-step(.026, .032, ax))
    h -= .0022*g(ax, .0011)*step(2.030, 2.040, z); h -= .0018*g(z-(2.034+.35*ax), .0011)*step(.004, .007, ax); h -= .0016*g(ax-(.0300+.18*(z-2.04)), .0010)*step(2.050, 2.054, z)          # sutures
    h -= .0016*g(ax-.0445-.35*(1.945-z), .0010)*(1-step(1.930, 1.942, z)); return h
def face(z0=1.848, z1=2.092, w=88):
    S = hd.loft(FACE, **AX); O = hd.box(-w, w, z1, z0, left=lambda e: 0, right=lambda e: 0); rel = lambda u, v, P: relief(P[..., 0], P[..., 2]); F = hd.patch(S, O, relief=[rel])
    m = hd.plate('head_mask', F, 'Head', 'bone', th=.0045, rim='plain', corner=.012, res=.00085, inner='black2'); L = [m]
    b = hd.Buf(); b2 = hd.Buf()
    for s in (-1, 1):                                         # eyes: small lamps deep in the sockets
        a = degrees(asin(.023/.0665)); y = float(S(np.array([a]), np.array([EYE[1]]))[0][1]); p = V((s*(EYE[0]-.0045), y+.0150, EYE[1]-.0005)); M = hd.frame(p, (s*.25, -1, .10)); hd._lathe(b, [(.0092, -.004), (.0092, .0012), (.0080, .0026), (.0064, .0026), (.0060, .0010)], M, 'black2', 28); hd._lathe(b2, [(.0060, .0008), (.0056, .0022), (.0034, .0040), (0, .0048)], M@Matrix.Diagonal((1.15, .72, 1, 1)), 'eye', 24)
    L.append(b.make('head_sockets', 'Head', 40)); L.append(b2.make('head_eyes', 'Eyes', 40)); u = lambda x, z: float(np.interp(x, S(np.linspace(-w, w, 200), np.full(200, z))[:, 0], np.linspace(0, 1, 200))); vv = lambda z: (z1-z)/(z1-z0)
    L += kit.det(hd.rivets('head_rivets', F, [(u(s*x, z), vv(z)) for s in (-1, 1) for x, z in ((.0545, 2.045), (.0600, 2.005), (.0560, 1.955), (.0400, 1.898), (.0180, 2.070))], 'Head', .0021, 'bone2'))
    S2 = hd.loft([(z, rx+.004, ry-.020, 0, 0, p) for z, rx, ry, _, _, p in FACE], **AX)                                                                                       # jaw hinges and side straps behind the mask
    F2 = hd.patch(S2, hd.sides([(66, 2.030), (92, 2.034), (120, 2.030)], [(120, 2.030), (124, 1.97), (112, 1.90)], [(72, 1.886), (92, 1.890), (112, 1.90)], [(66, 2.030), (62, 1.96), (72, 1.886)]), relief=[hd.flute([(.5, .06), (.5, .94)], .020, .003)]); q = [hd.plate('head_cheek', F2, 'Head', 'black', th=.004, rim_r=.0024, corner=.008, res=.0022)]
    M = F2.frame(.42, .55, 0, .001); q.append(hd.joint('head_hinge', M, .0125, .008, 'Head', 'mech')); L += kit.mirror(q)
    S3 = hd.loft([(1.84, .046, .058), (1.90, .058, .080), (1.98, .074, .094), (2.06, .072, .092), (2.11, .054, .066), (2.128, .020, .024)], **AX); L.append(hd.shell('head_dark', S3, 'Head', 'dark', (0, 360), (1.84, 2.128), res=.005))
    return L
# throat: three collars under the jaw
def throat():
    L = []
    for k, (z, r) in enumerate(((1.906, .056), (1.878, .061), (1.850, .068))):
        S = hd.loft([(z-.030, r+.004, r+.004), (z, r, r), (z+.020, r-.005, r-.005)], a=(0, .004, 0), b=(0, .004, 1)); F = hd.patch(S, hd.box(-150, 150, z+.012, z-.018, bot=lambda e: -.014*(1-abs(e))**2), keel=.005, keel_w=.2); o = hd.plate(f'head_throat{k}', F, 'Neck', 'black', th=.0030, rim_r=.0020, rim_mat='bronze', edges='b', corner=.004, res=.0022); L.append(o)
        if k < 2: L += kit.det(hd.bolts(f'head_throatb{k}', F, [(.36, .45), (.64, .45), (.2, .45), (.8, .45)], 'Neck', .0020))
    kit.wz(L[0], [(1.88, 'Neck'), (1.93, 'Head')]); return L
# ------------------------------------------------------------------ hood
HOOD = [(1.800, .150, .125, 0, -.022), (1.840, .127, .117, 0, -.010), (1.890, .108, .121, 0, .004), (1.950, .108, .142, 0, .016), (2.020, .113, .158, 0, .020), (2.080, .109, .160, 0, .012), (2.130, .096, .146, 0, -.006), (2.170, .076, .122, 0, -.034), (2.210, .053, .092, 0, -.074), (2.245, .033, .062, 0, -.118), (2.275, .018, .036, 0, -.160), (2.298, .008, .016, 0, -.196), (2.306, .002, .004, 0, -.212)]
def hood_surf(off=0., prow=1.):
    L = hd.loft([(z, max(rx-off, .001), max(ry-off, .001), x, y) for z, rx, ry, x, y in HOOD], **AX)
    def f(a, z):
        P = L(a, z).copy(); d = wrapd(a); k = prow*np.interp(z, [1.80, 1.90, 2.00, 2.07, 2.13, 2.18, 2.25], [0, .004, .018, .034, .024, .008, 0]); P[..., 1] -= k*np.maximum(0, 1-d/58)**1.5; e = np.maximum(P[..., 1]-.075, 0)*step(2.05, 2.16, z); P[..., 2] -= 2.6*e*e; P[..., 1] += .25*e; return P
    return hd.Surf(f, .4, .0008, lambda a, t: np.stack([0*a, 0*a+CY+np.interp(t, [2.08, 2.31], [0, .215]), t-np.interp(t, [2.12, 2.31], [0, .05])], -1), (90, 2.0))
def gape(z, d=0.): return np.interp(z, [1.795, 1.84, 1.90, 1.96, 2.01, 2.045, 2.074, 2.096, 2.110, 2.32], [20, 28, 40, 45, 44, 38, 28, 15, .5, .5])+d*(np.asarray(z) < 2.10)
def folds(P, layer=0):
    """heavy cloth: long pulls from the tip to the collar, sagging swags at the nape, small creases"""
    x, y, z = P[..., 0], P[..., 1]-CY, P[..., 2]; a = np.degrees(np.arctan2(x, -y)); d = np.abs(a); q = np.sign(a); dn = np.clip((2.24-z)/.36, 0, 1); s = d/180
    w = d/27.+q*.23+.9*noise(d/33.+q*5, z*5, 11+layer)+1.3*(1-dn)**2; amp = .0030+.0160*dn**1.2; f = tent(w, .05)*amp*(.62+.45*noise(d/21.+q*3, z*7, 12+layer))*step(6, 40, d)
    r = z*13.5-1.35*(1-((180-d)/95)**2)-.6*noise(d/40., z*4, 5+layer); sw = tent(r, .06)*.0085*step(100, 150, d)*step(1.85, 1.92, z)*(1-step(2.08, 2.17, z)); f = f*(1-.55*step(110, 160, d))+sw
    r2 = z*12.5+(d-60)/36.+.7*noise(d/44.+q*4, z*4, 71+layer); f = f*.75+tent(r2, .05)*.0210*step(46, 78, d)*(1-step(128, 160, d))*step(1.83, 1.90, z)*(1-step(2.04, 2.13, z))*(.7+.4*noise(d/30.+q*4, z*8, 72+layer))
    side = -.0065*np.exp(-((d-82)/26)**2)*np.exp(-((z-2.03)/.07)**2); w2 = d/9.5+q*.4+1.2*noise(d/17.+q, z*9, 21+layer); f += side+tent(w2, .08)*.0016*(.5+.7*np.clip(noise(d/25.+q*2, z*8, 23+layer), 0, 1))
    return f+.0009*fbm(a/3.1, z*62-y*48, 31+layer, 3)
def hood():
    S = hood_surf(); L = []; z1, z0 = 2.306, 1.800
    def O(u, v, d=0., z1=z1, z0=z0): z = z1+(z0-z1)*v; g = gape(z, d)+.75*noise(z*55, 0*z+(u > .5)*3., 40)*(z < 2.08); return np.stack([g+(360-2*g)*u, z], -1)
    def band(u, v, P):                                        # turned hem with a stitch line, sewn seam over the crown
        a, z = O(u, v)[..., 0], O(u, v)[..., 1]; e = (np.minimum(a, 360-a)-gape(z))*.0021; k = z < 2.10; h = .0024*(1-step(.0165, .0185, e))*k-.0016*np.exp(-((e-.0195)/.0013)**2)*k; m = np.abs(a-180)*.0017; return h+.0016*np.exp(-((m-.005)/.003)**2)-.0020*np.exp(-(m/.0014)**2)
    F = hd.patch(S, O, relief=[lambda u, v, P: folds(P), band]); L.append(hd.plate('head_hood', F, 'Head', 'cape_cloth', th=.0056, rim='roll', rim_r=.0044, edges='lr', corner=0, res=.0021, inner='cape_lining'))
    S2 = hood_surf(.0135, .85); O2 = lambda u, v: O(u, v, 1.5, 2.270, 1.815); F2 = hd.patch(S2, O2, relief=[lambda u, v, P: folds(P)*.95]); L.append(hd.plate('head_hoodin', F2, 'Head', 'cape_lining', th=.0040, rim='roll', rim_r=.0032, edges='lr', corner=0, res=.0026, inner='cape_lining'))
    b = hd.Buf()
    for (dd, gp, ln, r) in ((.0105, .0105, .0068, .00095), (.0215, .0098, .0060, .00080)):                                                                         # stitches along the hem
        for s in (0, 1):
            zz = np.arange(1.83, 2.088, gp*.96); du = dd/.0021
            for z in zz:
                q = np.linspace(-.5, .5, 5)*ln; zq = z+q; g = gape(zq)+du; u = (g-gape(zq))/(360-2*gape(zq)); u = u if s == 0 else 1-u; v = (zq-z1)/(z0-z1); P = F(u, v)+F.n(u, v)*(np.array([-.0004, .0010, .0013, .0010, -.0004]))[:, None]; hd._sweep(b, P, hd._circle(r, 6), 'cape_fray')
    for s in (-1, 1):                                         # and along the crown seam
        for z in np.arange(1.86, 2.285, .0125):
            q = np.linspace(0, 1, 6); u = np.full(6, .5)+(q-.5)*.030*s*(1 if s > 0 else -1)*np.interp(z, (1.9, 2.28), (1, 4)); v = (z+s*.002+(q-.5)*.006*s-z1)/(z0-z1); P = F(u, v)+F.n(u, v)*(.0002+.0014*np.sin(pi*q))[:, None]; hd._sweep(b, P, hd._circle(.0009, 6), 'cape_fray')
    L += kit.det(b.make('head_stitch', 'Head', 60))
    for o in L:
        c = kit.verts(o); z = c[:, 2]; y = c[:, 1]; W = kit.field(z, [(1.815, 'Chest'), (1.865, 'Neck'), (1.945, 'Head')]); t = step(.075, .19, y)*step(2.04, 2.12, z); W = {k: w*(1-t) for k, w in W.items()}; W['HoodTip'] = t; kit.put(o, W)
    # brow clasp: small steel point that holds the hood's peak
    z = 2.108; g = hd.Buf(); M = S.frame(0, z, 0, .004); C = V(M.translation)+np.stack([0*np.linspace(0, 1, 30), -.004*np.sin(np.linspace(0, pi, 30)), np.linspace(.036, -.050, 30)], -1); C[:, 1] = [float(S(np.array([0.]), np.array([q]))[0][1])-.0075 for q in C[:, 2]]; Tn, Sd, N = kit.frames(C, (0, -1, .3)); kit.sheet(g, C, Sd, N, lambda t: .0100*np.sin(pi*np.clip(t*.80+.10, 0, 1))**1.6*(1-t**3)+.0006, lambda x, t, s: .0035*(1-np.abs(s)), lambda s, t: .0045*(1-.7*np.abs(s)), 'bone2', 15); hd._cyl(g, hd.frame(C[11]+N[11]*.0035, N[11]), .0042, .0030, 'bronze', 16); L.append(g.make('head_clasp', 'Head', 35))
    return L
def _eye(N, co): return dict(color=(.01, .06, .03), metal=0., rough=.3, emis=(.22, 1., .56), power=2.6, height=0., dist=.0001)
hd.RECIPE['eye'] = _eye
def build(): hd.part('head'); rag._sheen(); return face()+throat()+hood()
