"""Feather mantle of black steel: three overlapping rows of blades on each shoulder, a fan of them down the back."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hd, numpy as np
from math import *
from hd import V, SHO, step, _nrm
import kit
class _Thin:
    """thin blades: look for worn edges only close to them, or the whole feather turns bright"""
    def __init__(s, N, d): s.N, s.d = N, d
    def __getattr__(s, k): return getattr(s.N, k)
    def ao(s, dist, inside=False, samples=8): return s.N.ao(min(dist, s.d) if inside else dist, inside, samples)
hd.RECIPE['quill'] = lambda N, co: hd._metal(_Thin(N, .0011), co, '3d4046', 'aab1ba', .40, .55, 1., ('110e0c', .30), .5)
hd.RECIPE['quill2'] = lambda N, co: hd._metal(_Thin(N, .0011), co, '2b2e33', '949ba5', .44, .50, 1., ('0d0b0a', .30), .5)
C0 = V((.200, .015, 1.792))
def on(az, el, r=(.108, .112, .078)): a, e = radians(az), radians(el); return C0+V((r[0]*cos(e)*cos(a), r[1]*cos(e)*sin(a), r[2]*sin(e))), _nrm(V((cos(e)*cos(a)/r[0], cos(e)*sin(a)/r[1], sin(e)/r[2])))
def side():
    L = []; rng = np.random.default_rng(12)
    # rows from the lowest (longest) to the top; az 0 = outside, -90 front, 90 back
    for k, (el, n, a0, a1, ln, w, bone, down, th) in enumerate(((-6, 8, -78, 92, .300, .0225, 'PauldronLow_L', .97, .0032), (22, 7, -72, 88, .230, .0235, 'PauldronLow_L', .80, .0032), (42, 6, -76, 96, .175, .0225, 'Pauldron_L', .52, .0030))):
        for i in range(n):
            az = a0+(a1-a0)*(i+.5*(k % 2)*.0)/(n-1)+rng.uniform(-3, 3); b = hd.Buf(); p, nn = on(az, el, ((.108, .100, .086)[k], (.112, .106, .092)[k], .072)); tg = _nrm(V((0, 0, -1))-nn*(-nn[2])); d = _nrm(tg*(1-down)+V((nn[0]*.16, nn[1]*.20, -1))*down); f = 1-.16*abs(sin(radians(az)))*(k < 2)+rng.uniform(-.06, .06)
            kit.feather(b, p-tg*.012+nn*(.004+.003*k), d, nn+V((0, 0, .15)), ln*f, w*rng.uniform(.94, 1.06), .10 if k < 2 else .05, 0., rng, 'quill' if (i+k) % 3 else 'quill2', th=.0034, twist=rng.uniform(-6, 6)); L.append(b.make(f'shoulders_f{k}{i}', bone, 38))
    # cap under the roots and a studded band that holds the top row
    S = hd.Surf(lambda a, t: C0+np.stack([.104*np.cos(np.radians(t))*np.cos(np.radians(a)), .108*np.cos(np.radians(t))*np.sin(np.radians(a)), .074*np.sin(np.radians(t))], -1), .5, .5, lambda a, t: C0+0*a[..., None], (0, 30)); L.append(hd.plate('shoulders_cap', hd.patch(S, hd.box(-112, 112, 88, -14)), 'Pauldron_L', 'black2', th=.004, rim_r=.0028, edges='b', corner=0, res=.004))
    return L
def back():
    """fan across the shoulder blades, over the robe"""
    L = []; rng = np.random.default_rng(31)
    for k, (z, y, n, ln, w, sp) in enumerate(((1.745, .172, 9, .300, .0215, .150), (1.790, .160, 8, .215, .0215, .125), (1.822, .140, 7, .140, .0195, .100))):
        for i in range(n):
            e = 2*i/(n-1)-1; b = hd.Buf(); p = V((-e*sp, y-.040*e*e, z+.012*e*e)); d = V((-e*.38, .16-.05*k, -1)); kit.feather(b, p, d, V((-e*.35, 1, .1)), ln*(1.06-.22*abs(e)+rng.uniform(-.05, .05)), w, .07, 0, rng, 'quill' if (i+k) % 3 else 'quill2', th=.0034, twist=rng.uniform(-5, 5)); L.append(b.make(f'shoulders_b{k}{i}', 'Chest', 38))
    return L
def build(): hd.part('shoulders'); return kit.mirror(side())+back()
