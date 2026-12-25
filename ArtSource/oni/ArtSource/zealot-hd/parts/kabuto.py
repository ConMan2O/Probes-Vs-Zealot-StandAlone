"""Head: ribbed bowl, short raised brim, flared neck guard of four rows, turned back ears, two unequal horns, the demon half mask with teeth, two slanted eyes, throat guard.
bl.sh parts/kabuto.py preview [close|back]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from okit import *
B = 'Head'; CY = -.010; AX = dict(a=(0, CY, 0), b=(0, CY, 1)); wrapd = lambda a: np.abs((np.asarray(a, float)+180) % 360-180)
g = lambda x, c, w: np.exp(-((x-c)/w)**2)
BOWL = [(1.930, .1200, .1400), (1.955, .1215, .1415), (1.985, .1180, .1375), (2.015, .1070, .1250), (2.040, .0900, .1050), (2.060, .0690, .0800), (2.074, .0450, .0520), (2.081, .0240, .0275), (2.084, .0120, .0130)]
CONE = [(1.965, .1215, .1400), (1.948, .1300, .1480), (1.925, .1640, .1780), (1.900, .1990, .2100), (1.875, .2300, .2370), (1.845, .2580, .2600), (1.82, .272, .272)]
FACE = [(1.775, .0520, .0760), (1.795, .0650, .0930), (1.825, .0790, .1060), (1.860, .0900, .1130), (1.900, .0970, .1170), (1.950, .1010, .1220)]
eye = lambda a: 1.9040+.0165*np.clip((wrapd(a)-8)/26, 0, 1.6)

def bowl():
    S = hd.loft(BOWL, **AX); L = []; z0, z1 = 2.084, 1.932; n = 18
    def ribs(u, v, P):
        d = np.abs(2*np.mod(u*n+.5, 1)-1); r = np.hypot(P[..., 0], P[..., 1]-CY); w = np.clip(.0035/np.maximum(2*pi*r/n, 1e-3)*2, .05, .9); k = hd.step(.030, .055, r)*(1-hd.step(1.944, 1.936, P[..., 2])); return k*(.0042*np.clip(1-d/w, 0, 1)**.6-.0022*(1-(2*np.abs(d-.5))**2))
    F = hd.patch(S, hd.box(-180, 180, z0, z1), relief=[ribs]); ua = lambda a: .5+a/360; vz = lambda z: (z0-z)/(z0-z1)
    L.append(hd.plate('kabuto_bowl', F, B, 'urushi', th=.0045, rim='step', rim_r=.0016, rim_mat='silver', edges='b', corner=0, res=.0015, inner='urushi2'))
    L.append(hd.rivets('kabuto_bowl_rivets', F, [(ua(a), vz(z)) for a in np.arange(-170, 171, 20) for z in (1.962, 1.990, 2.018)], B, .0024, 'urushi2', None)); L.append(hd.rivets('kabuto_bowl_rivetsb', F, [(ua(a), vz(1.9405)) for a in np.arange(-174, 175, 12)], B, .0022, 'silver', None))
    # crown: turned vent, silver petals
    b = hd.Buf(); M = T((0, CY, 2.0805)); hd._lathe(b, [(.0300, -.006), (.0300, -.0010), (.0285, .0010), (.0235, .0016), (.0225, .0036), (.0170, .0044), (.0160, .0030), (.0130, .0030), (.0120, .0085), (.0095, .0100), (.0072, .0100), (.0066, .0050), (0, .0050)], M, 'silver', 48)
    for k in range(12):
        a = 2*pi*k/12; q = np.linspace(0, 1, 9); Q = np.stack([(.024+.018*q)*np.cos(a), CY+(.024+.018*q)*np.sin(a)*1.12, 2.0812-.0095*q**1.7+.0006], -1); hd._sweep(b, Q, [(.0040, 0), (.0024, .0018), (0, .0023), (-.0024, .0018), (-.0040, 0)][::1], 'silver', np.tile((0, 0, 1.), (9, 1)), np.maximum(1-q**2.2, .05))
    L.append(b.make('kabuto_crown', B, 40))
    # front field: three silver spines run down from the crown, a machined sensor block sits between the horns
    L.append(hd.rib('kabuto_spines_ribs', F, [[(ua(a), vz(2.066)), (ua(a), vz(2.02)), (ua(a), vz(1.948))] for a in (0, 180)], B, .0024, 'silver', 1., .04, .0026))
    Q = hd.patch(S.lift(.0045), hd.sides([(-17, 1.988), (0, 1.998), (17, 1.988)], [(17, 1.988), (19, 1.965), (12, 1.946)], [(-12, 1.946), (0, 1.942), (12, 1.946)], [(-17, 1.988), (-19, 1.965), (-12, 1.946)]), keel=.006, keel_w=.7)
    L.append(hd.plate('kabuto_mount', Q, B, 'silver', th=.006, rim='step', rim_r=.0014, corner=.005, res=.0014, cuts=dict(u=[.28, .72]))); L.append(hd.bolts('kabuto_mount_bolts', Q, [(.12, .25), (.88, .25), (.14, .75), (.86, .75)], B, .0021)); b = hd.Buf(); M = Q.frame(.5, .5, 0, .0002); hd._lathe(b, [(.0085, -.002), (.0085, .0025), (.0075, .0036), (.0060, .0036), (.0056, .0016), (0, .0016)], M, 'mech', 28); hd._cyl(b, M, .0045, .0024, 'oni_glow', 20); L.append(b.make('kabuto_eye3_light', B, 35))
    return L
def brim():
    def f(a, s): r = np.radians(a); d = wrapd(a); q = np.clip(s, -.2, 1.2); k = np.cos(np.radians(np.clip(d, 0, 90)))**.5; o = .034*k+.006; z = 1.9455-(.0035+.0165*np.sin(np.radians(np.clip(d, 0, 90)))**2)*q-.004*q*q+.0065*q*np.exp(-(d/16)**2); return np.stack([(.1205+o*q)*np.sin(r), CY-(.1410+o*1.1*q)*np.cos(r), z], -1)
    S = hd.Surf(f, .4, .004, lambda a, s: V((0, CY, 1.80))+0*a[..., None], (20, .5)); F = hd.patch(S, hd.box(-72, 72, .0, 1., bot=lambda e: -.28*abs(e)**6), relief=[lambda u, v, P: .0022*g(np.abs(2*u-1), 0, .05)*hd.step(.1, .4, v)])
    return [hd.plate('kabuto_brim', F, B, 'urushi', th=.0036, rim_r=.0030, rim_mat='silver', edges='blr', corner=.004, res=.0016, inner='blood'), hd.rib('kabuto_brim_ribs', F, [[(u, .52) for u in np.linspace(.03, .97, 24)]], B, .0011, 'silver'), hd.rivets('kabuto_brim_rivets', F, [(u, .24) for u in np.linspace(.08, .92, 9)], B, .0022, 'silver', None)]
def neckguard():
    S = hd.loft(CONE, **AX); us = np.linspace(.045, .955, 17); o, Fs = rows('kabuto_shikoro', S, 4, lambda i: (66-2*i, 294+2*i), (1.952, 1.846), lambda i: 'blood' if i == 3 else 'urushi', B, lambda i: (34, 40, 46, 50)[i], up=.006, lacing=lambda i: us, bot=lambda e: -.010*(1-abs(e))**1.4*0-.006*abs(e)**3, res=.0021, scale_h=.0034, th=.0034)
    L = o; q = []
    # ears: the front ends of the two upper rows turned outward
    C = lambda z, a=66.: V(S(np.array([a]), np.array([z]))[0]); nn = lambda z, a=66.: V(S.n(np.array([a]), np.array([z]))[0]); fw = V((cos(radians(66)), -sin(radians(66))*0-.35, 0)); fw = V((-.55, -.83, 0)); P = []
    for z in np.linspace(1.957, 1.884, 6):
        c, n = C(z)+nn(z)*.002, _nrm(nn(z)+V((0, 0, .35))); k = 1-.18*((z-1.92)/.036)**2; P.append([c-fw*.010*1, c+n*.016*k+fw*.010, c+n*.036*k+fw*.010, c+n*.056*k-fw*.004, c+n*.070*k-fw*.030])
    F = hd.patch(hd.net(P, tuple(C(1.92, 90)*V((.6, .6, 1)))), relief=[lambda u, v, P: .0022*g(np.hypot((u-.56)*1.3, v-.5), .27, .045)]); q.append(hd.plate('kabuto_ear', F, B, 'crimson', th=.0040, rim_r=.0032, rim_mat='silver', corner=.016, res=.0015, inner='urushi2')); q.append(hd.rivets('kabuto_ear_rivets', F, [(.20, .14), (.20, .86), (.90, .5)], B, .0024, 'silver', None))
    b = hd.Buf(); hd._lathe(b, [(.0095, -.002), (.0095, .0018), (.0085, .0028), (.0062, .0028), (.0056, .0044), (.0030, .0056), (0, .0058)], F.frame(.56, .5), 'silver', 32); q.append(b.make('kabuto_ear_bolts', B, 35))
    return L+hd.mirror(q)
def horns():
    """swept steel horns, triangular section with a keen front edge; the right one was cut off and capped"""
    L = []
    for s, pts, r0, name in ((1, [(.050, -.118, 1.968), (.082, -.140, 2.000), (.130, -.148, 2.052), (.172, -.118, 2.118), (.192, -.060, 2.182), (.194, .010, 2.236), (.182, .080, 2.272)], .0215, 'l'), (-1, [(.050, -.118, 1.968), (.082, -.140, 2.000), (.128, -.146, 2.048), (.158, -.122, 2.096), (.172, -.088, 2.134)], .0215, 'r')):
        P = hd._dense([(x*s, y, z) for x, y, z in pts], .0022); q = np.linspace(0, 1, len(P)); Ls = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); full = .420; r = r0*np.clip(1-(Ls/full)**1.75, .05, 1)*np.clip((Ls[-1]-Ls)/.03+(s < 0)*1., .04, 1)**.6; T_ = _nrm(np.gradient(P, axis=0)); up = _nrm(P-V((0, .02, 1.98))); 
        r = r*(1+.13*(np.abs(np.sin(pi*Ls/.0140))**.6-.6)*(1-hd.step(.12, .24, Ls)))                      # growth rings near the root
        a = np.linspace(0, 2*pi, 28, endpoint=False); sec = np.stack([.80*np.cos(a)*(1-.30*np.sin(a)), np.sin(a)*(1.0+.30*(np.sin(a) > 0)*np.abs(np.sin(a))**4)], -1); b = hd.Buf(); hd._sweep(b, P, [tuple(x) for x in sec], 'horn', up, r)
        L.append(b.make('kabuto_horn_'+name, B, 50)); b = hd.Buf(); M = hd.frame(P[0]+T_[0]*.010, T_[0]); hd._lathe(b, [(.0225, -.016), (.0272, -.013), (.0282, -.004), (.0282, .002), (.0266, .004), (.0250, .004), (.0244, .010), (.0232, .012), (.0200, .012)], M, 'silver', 40); [hd._cyl(b, M@T((.0272*cos(x), .0272*sin(x), -.001))@R(pi/2, 4, 'Y')@R(0, 4, 'Z'), .0016, .003, 'mech', 8) for x in np.linspace(0, 2*pi, 8, endpoint=False)]; L.append(b.make('kabuto_hornroot_'+name, B, 40))
        if s < 0: e = P[-1]; M = hd.frame(e-T_[-1]*.016, T_[-1]); k = float(r[-1]); b = hd.Buf(); hd._lathe(b, [(k*.9, -.004), (k*1.34, -.003), (k*1.40, .001), (k*1.40, .012), (k*1.25, .015), (k*1.18, .015), (k*1.12, .024), (k*.80, .028), (k*.50, .028), (k*.45, .022), (0, .022)], M, 'silver', 32); L.append(b.make('kabuto_horncap', B, 35))
    return L
def mask():
    S = hd.loft(FACE, **AX); L = []; W = 84
    zt = lambda a: np.minimum(eye(a)-.0050, 1.921)+.022*np.exp(-(wrapd(a)/6.)**4); zb = lambda a: 1.7860+.050*(wrapd(a)/W)**2.2
    O = lambda u, v: (lambda a: np.stack([a, zt(a)*(1-v)+zb(a)*v], -1))((2*u-1)*W)
    zu = lambda d: 1.8540+.0085*g(d, 15, 7)-.0115*hd.step(19, 33, d); zl = lambda d: 1.8290+.0105*hd.step(15, 32, d)-.002*g(d, 12, 6)
    def sculpt(u, v, P):
        a = np.degrees(np.arctan2(P[..., 0], -(P[..., 1]-CY))); d = np.abs(a); z = P[..., 2]; h = 0*z
        nz = np.interp(z, [1.862, 1.869, 1.878, 1.900, 1.926], [0, .020, .0265, .0145, .0055]); nw = np.interp(z, [1.865, 1.878, 1.905, 1.93], [9.5, 8.5, 5.0, 5.5]); h += nz*np.exp(-(d/nw)**2.4); h += .0085*g(d, 9.5, 4.2)*g(z, 1.8705, .0068); h -= .0050*g(d, 6.2, 2.4)*g(z, 1.8635, .0030)        # nose, wings, nostrils
        bz = np.sin(np.clip((z-1.876)/.036, 0, 1)*pi*3.)**2; h += .0024*bz*np.exp(-(d/9)**2)                                                                                 # snarl folds on the bridge
        ck = lambda c, zc, wa, wz, r: np.exp(-((d-c)/wa+r*(z-zc)/wz)**2-((z-zc)/wz)**2); h += .0150*ck(38, 1.8880, 15, .0120, .35)                                          # cheek bones
        cr = 1.8720-.00125*np.clip(d-10, 0, 60)-.0010*np.clip(d-30, 0, 60); m = hd.step(9, 16, d)*(1-hd.step(50, 62, d)); h -= .0080*m*g(z, cr, .0040); h += .0080*m*g(z, cr-.0085, .0046)   # the fold from the nose to the jaw
        rr = np.hypot((d-24)*.00175, (z-1.843)*1.0); an = hd.step(27, 35, d)*(1-hd.step(62, 76, d)); h += .0062*an*np.sin(rr*2*pi/.0128+.6)*np.exp(-((rr-.030)/.020)**2)      # rings of folds round the corners of the mouth
        h += .0030*g(d, 24, 12)*np.sin((z-.0004*d)*2*pi/.0075)*hd.step(1.884, 1.890, z)*(1-hd.step(1.900, 1.906, z))                                                     # creases under the eyes
        U, D = zu(d), zl(d); lip = lambda c, w: g(z, c, w)*(1-hd.step(31, 38, d)); h += .0075*lip(U+.0040, .0046)+.0070*lip(D-.0040, .0046); ins = hd.step(-.0002, .0022, np.minimum(U-z, z-D))*(1-hd.step(30.5, 32.5, d)); h = h*(1-ins)-.0135*ins            # lips and open mouth
        h += .0085*np.exp(-(d/17)**2)*g(z, 1.8040, .0115)-.0030*np.exp(-(d/3.5)**2)*g(z, 1.8010, .010)+.0030*hd.step(55, 80, d); return h
    F = hd.patch(S, O, relief=[sculpt]); ua = lambda a: .5+a/(2*W); vz = lambda a, z: (zt(a)-z)/(zt(a)-zb(a))
    L.append(hd.plate('kabuto_mask', F, B, 'crimson', th=.0036, rim_r=.0024, rim_mat='silver', edges='tlr', corner=.006, res=.00115, inner='urushi2'))
    # teeth: one arc behind the lips, four fangs
    b = hd.Buf(); G = hd.patch(S, O)
    def tooth(a, z, w, l, up=-1, c=.0, out=-.0035, lean=0.):
        a_ = np.array([a]); p0 = V(S(a_, np.array([z]))[0]); n = V(S.n(a_, np.array([z]))[0]); x = _nrm(np.cross(n, (0, 0, 1.))); q = np.linspace(0, 1, 10); ln = np.stack([p0+n*(out+c*np.sin(q_*pi*.6))+V((0, 0, up*l*q_))+x*(lean*q_*l) for q_ in q]); r = w*np.sqrt(np.clip(1-q**2.2, 0, 1))*(1 if c else np.where(q < .75, 1., 1.)); r = np.maximum(r, w*.10); hd._sweep(b, ln, hd._circle(1., 12, 1., .8), 'bone', np.tile(n, (10, 1)), r)
    for a in np.arange(-10.5, 11, 4.2): tooth(a, 1.8595, .0036, .0125 if abs(a) > 5 else .0110)
    for a in (-22, -26.5, 22, 26.5): tooth(a, 1.8560, .0032, .0100)
    for a in np.arange(-24, 25, 4.0):
        if abs(abs(a)-11.8) > 2.4: tooth(a, 1.8235+.0045*(abs(a)/24)**2, .0034, .0100, 1)
    for s in (1, -1): tooth(s*16., 1.8650, .0050, .0285, -1, .0100, .0005, s*-.10); tooth(s*11.8, 1.8230, .0044, .0205, 1, .0080, .0005, s*.10)
    L.append(b.make('kabuto_teeth', B, 60))
    L.append(hd.shell('kabuto_mouth', S.lift(-.0122), B, 'rubber', (-31, 31), (1.822, 1.868), res=.003))
    # brow over the eyes, leaning in to the nose
    zt2 = lambda a: 1.9500+0*a; zb2 = lambda a: eye(a)+.0052-.0010*g(wrapd(a), 0, 6); O2 = lambda u, v: (lambda a: np.stack([a, zt2(a)*(1-v)+zb2(a)*v], -1))((2*u-1)*66)
    def brow(u, v, P): a = np.degrees(np.arctan2(P[..., 0], -(P[..., 1]-CY))); d = np.abs(a); return .0125*g(v, .74, .30)*(1-.55*hd.step(30, 60, d))*(1-.45*g(d, 0, 4.5))+.0022*np.sin(np.clip(v, 0, 1)*pi*4)*g(d, 0, 12)
    F2 = hd.patch(S.lift(.0005), O2, relief=[brow]); L.append(hd.plate('kabuto_brow', F2, B, 'crimson', th=.0036, rim_r=.0022, rim_mat='urushi2', edges='b', corner=.003, res=.0014, inner='urushi2'))
    # behind them: black shell, lens troughs and the two burning slits
    H = S.lift(-.0060); L.append(hd.shell('kabuto_dark', H, B, 'rubber', (-64, 64), (1.890, 1.945), res=.003)); b = hd.Buf()
    for s in (1, -1):
        q = np.linspace(0, 1, 40); a = s*(10.0+23.5*q); hh = .0029*np.sin(pi*np.clip(q, .0, 1)**.72)**.75+.00015; z = eye(a)+.0004; k = np.linspace(-1, 1, 7); G2 = np.stack([H(a, z+hh*x)+H.n(a, z+hh*x)*(.0042-.0012*x*x) for x in k]); b.grid(G2, 'oni_glow', flip=s > 0)
        for x in (-1, 1): Q = H(a, z+hh*x*1.0)+H.n(a, z+hh*x)*.0030; hd._sweep(b, Q, hd._circle(.0010, 8), 'mech')
    L.append(b.make('kabuto_eyes', B, 60))
    # jaw hardware: side vents, clasps, chin cord
    J = hd.patch(S.lift(.0030), hd.sides([(70, 1.905), (84, 1.912), (100, 1.915)], [(100, 1.915), (103, 1.88), (98, 1.845)], [(74, 1.838), (86, 1.838), (98, 1.845)], [(70, 1.905), (74, 1.87), (74, 1.838)])); h = (.26, .76, .30, .78); q = [hd.plate('kabuto_cheekplate', J, B, 'urushi', th=.0045, rim_r=.0022, rim_mat='silver', corner=.007, res=.0016, holes=[h]), hd.vent('kabuto_cheekvent', J, h, B, 5, 'silver', .006, .0045), hd.bolts('kabuto_cheek_bolts', J, [(.14, .14), (.86, .14), (.14, .88), (.86, .88)], B, .0018)]
    P = lambda a, z, l: tuple(S.lift(l)(np.array(float(a)), np.array(float(z)))); q.append(braid('kabuto_chincord', [P(95, 1.905, .009), P(80, 1.862, .010), P(58, 1.822, .010), P(32, 1.798, .011), P(12, 1.788, .012), P(0, 1.7845, .0125)], .0095, B, ('cord', 'cord', 'cord'))); L += hd.mirror(q)
    L.append(rope('kabuto_chinknot', [(-.010, -.112, 1.789), (-.004, -.119, 1.7915), (.006, -.118, 1.786), (.010, -.112, 1.781)], .0055, B, 3, mats=('cord',))); L += [tassel(f'kabuto_tassel{s}', (s*.010, -.117, 1.775), (s*.25, -.18, -1), B, .040, .0085, 'ropered', 22, s+3) for s in (1, -1)]
    return L
def throat():
    S = hd.loft([(1.810, .0800, .0860), (1.785, .0890, .0980, 0, .004), (1.755, .1050, .1120, 0, .012), (1.725, .1230, .1260, 0, .022), (1.695, .1370, .1340, 0, .032)], (0, .0, 0), (0, .0, 1)); o, F = rows('kabuto_throat', S, 3, lambda i: (-80+2*i, 80-2*i), (1.806, 1.712), lambda i: 'blood' if i == 2 else 'urushi', 'Neck', lambda i: (18, 20, 22)[i], up=.004, lacing=lambda i: np.linspace(.09, .91, 9), bot=lambda e: -.012*(1-abs(e)**1.6), res=.0021, scale_h=.0024, th=.0028)
    H = hd.loft([(1.700, .110, .105, 0, -.010), (1.750, .084, .088), (1.800, .080, .092), (1.850, .092, .106), (1.900, .104, .120), (1.950, .110, .128), (1.975, .108, .126)], **AX); fold = lambda a, z: .0022*np.sin(z*330+.03*a+2*np.sin(np.radians(a*2)))*hd.step(1.89, 1.84, z)-.030*np.exp(-(wrapd(a)/52)**4)*hd.step(1.775, 1.805, z)
    a = hd.shell('kabuto_hood', H, B, 'gi', (58, 302), (1.835, 1.950), fold, .0035); c = hd.shell('kabuto_hoodlow', H, 'Neck', 'gi', (0, 360), (1.702, 1.850), fold, .0035); return o+[a, c]
def build(): hd.part('kabuto'); return bowl()+brim()+neckguard()+horns()+mask()+throat()
if __name__ == '__main__' and 'preview' in sys.argv:
    import time; t = time.time(); hd.reset(); O = build(); print('build', round(time.time()-t)); hd.stats(O); c = (0, -.02, 1.965)
    if 'close' in sys.argv: hd.render('kabuto_close.png', O, [((0, -.12, 1.88), .95, 0, 2), ((.0, -.10, 1.88), .95, -38, 4)], 900, 900, 48)
    else: hd.render('kabuto.png', O, [(c, 1.9, 0, 3), (c, 1.9, -35, 8), (c, 1.9, 90, 4), (c, 1.9, 180, 12), (c, 1.9, 15, 55)], 500, 620, 40)
