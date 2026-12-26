"""Head of the second Oni: ribbed iron bowl with a riveted front strap, drooping brim, wide dark neck guard, two ox-blood ears with bosses, two great ribbed horns, the demon half mask
under one straight red slit, layered black cheek guards, segmented neck with hoses. Rigid: Head, the neck pieces Neck. Extra recipes: hornd, maskred, ivory, shik, ironk, agedb, slit, slithot.
bl.sh parts/kabuto.py preview [ref|close|back|all]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from okit import *
import okit; from math import degrees
B = 'Head'; CY = -.010; AX = dict(a=(0, CY, 0), b=(0, CY, 1)); wrapd = lambda a: np.abs((np.asarray(a, float)+180) % 360-180); g = lambda x, c, w: np.exp(-((x-c)/w)**2)
hd.RECIPE.update(hornd=lambda N, co: hd._metal(N, co, '4a4139', 'a89c8d', .48, 1.05, 1.2, ('2a1a10', .55), .5), maskred=okit._lacquer('5c0b11', '2a0508', '9c7468', .33, .30), ivory=okit._lacquer('8d8472', '51483a', 'bdb5a2', .30, .0),
 shik=lambda N, co: hd._metal(N, co, '19191b', '4c4a47', .53, .7, 1.2, ('24140d', .40), .5), ironk=lambda N, co: hd._metal(N, co, '3a3b3e', '7d7973', .54, .85, 1.2, ('3a2616', .34), .8), slit=lambda N, co: dict(color=(.05, .002, .001), metal=0., rough=.35, emis=(1., .008, .004), power=1.5, height=0., dist=.0001),
 slithot=lambda N, co: dict(color=(.05, .002, .001), metal=0., rough=.35, emis=(1., .075, .030), power=4., height=0., dist=.0001), agedb=lambda N, co: hd._metal(N, co, '71685b', 'b3a89a', .50, .9, 1.2, ('22160e', .5), .4))

# ------------------------------------------------------------------ bowl
Z0, HB, RX, RY = 1.9500, .1280, .1090, .1250
def _dome(a, t):
    """a = angle, t = degrees from the pole; under 90 the wall runs straight down (1 degree = 1 mm)"""
    r = np.radians(a); q = np.radians(np.minimum(t, 90)); k = np.sin(q)**.94; low = np.maximum(t-90, 0)*.001
    return np.stack([RX*k*np.sin(r), CY-RY*k*np.cos(r), Z0+HB*np.cos(q)-low], -1)
DOME = hd.Surf(_dome, .4, .4, lambda a, t: V((0, CY, 1.95))+0*np.asarray(a)[..., None], (20, 60))
rad = lambda t: np.sin(np.radians(np.clip(t, 1, 90)))**.94*(RX+RY)/2
def bowl():
    L = []; n = 22
    def ribs(u, v, P):
        t = 7+91*v; d = np.abs(np.mod(u*n+.5, 1)-.5)*2*pi*rad(t)/n; k = hd.step(12, 30, t)*(1-hd.step(80, 85, t)); w = .0021
        return k*(.0030*np.clip(1-(d/w)**4, 0, 1)**.7-.0011*g(d, w+.0016, .0016))
    F = hd.patch(DOME, hd.box(-180, 180, 7, 98), relief=[ribs]); L.append(hd.plate('kabuto_bowl', F, B, 'ironk', th=.0045, rim='plain', corner=0, res=.0015, inner='gun2'))
    ua = lambda a: .5+a/360; vt = lambda t: (t-7)/91.
    # straps front and back, over the crown
    def strap(nm, c, w, t0, t1, res=.0014):
        O = lambda u, v: np.stack([c+(2*u-1)*np.degrees(w/rad(t0+(t1-t0)*v)), t0+(t1-t0)*v], -1); Q = hd.patch(DOME.lift(.0052), O, relief=[lambda u, v, P: .0012*(1-(2*u-1)**2)]); return Q, hd.plate(nm, Q, B, 'ironk', th=.0065, rim='step', rim_r=.0011, corner=.003, res=res, inner='gun2')
    Q, o = strap('kabuto_strap', 0, .0165, 9, 88); L.append(o); L.append(hd.rivets('kabuto_strap_rivets', Q, [(.5, v) for v in (.30, .47)]+[(x, .93) for x in (.2, .8)], B, .0021, 'mechd', None)); Q2, o = strap('kabuto_strapb', 180, .0125, 9, 80, .0018); L.append(o); L.append(hd.rivets('kabuto_strapb_rivets', Q2, [(.5, v) for v in (.3, .55, .8)], B, .0020, 'mechd', None))
    # crest plate on the strap: a long standing leaf in a raised frame, and the ring at the brow
    def lens(k, lift): return hd.patch(Q.lift(lift), lambda u, v: np.stack([.5+(u-.5)*.40*k*np.sin(pi*np.clip(.06+.88*v, 0, 1))**.45, .725+(v-.5)*.235*(1+.3*(k-1))], -1), relief=[lambda u, v, P: .0022*(1-np.abs(2*u-1))*np.sin(pi*np.clip(v, 0, 1))**.5])
    L.append(hd.plate('kabuto_crest', lens(1.35, .0022), B, 'agedb', th=.0034, rim='plain', corner=.002, res=.0010)); L.append(hd.plate('kabuto_crest_leaf', lens(.72, .0050), B, 'mechd', th=.0032, rim='plain', corner=.001, res=.0009))
    b = hd.Buf(); p = V(DOME(np.array(0.), np.array(91.))); M = T((0, p[1]-.0075, 1.9500))@R(pi/2, 4, 'X')@Matrix.Diagonal((1.75, .85, 1, 1)); hd._lathe(b, [(.0052, -.004), (.0076, -.004), (.0080, .0012), (.0070, .0032), (.0058, .0032), (.0050, .0012), (.0046, .0006), (0, .0014)], M, 'agedb', 32); L.append(b.make('kabuto_browring', B, 40))
    # finial: low oval plate, collar, flat knob
    b = hd.Buf(); M = T((0, CY, Z0+HB-.0010)); D = Matrix.Diagonal((1., 1.18, 1, 1)); hd._lathe(b, [(0, -.004), (.0245, -.004), (.0252, .0014), (.0240, .0034), (.0205, .0040), (.0196, .0054), (.0188, .0086), (.0172, .0102), (.0128, .0106), (.0118, .0092), (.0070, .0092), (.0058, .0112), (0, .0118)], M@D, 'ironk', 44)
    for s in (0, 1): hd._block(b, M@R(pi*s, 4, 'Z')@T((0, -.0215, .0050))@R(radians(14), 4, 'X'), (.0150, .0130, .0075), 'mechd', .0014)
    L.append(b.make('kabuto_finial', B, 38))
    # brow band: strong belt round the foot of the bowl, rivets
    W = hd.patch(DOME.lift(.0046), hd.box(-112, 112, 81.5, 96.5)); L.append(hd.plate('kabuto_band', W, B, 'ironk', th=.0060, rim='step', rim_r=.0011, corner=.003, res=.0016, inner='gun2')); L.append(hd.rivets('kabuto_band_rivets', W, [(.5+s*x, .5) for x in (.115, .20, .285, .37, .455) for s in (-1, 1)], B, .0023, 'mechd', None))
    return L
def brim():
    """short visor: slopes down and out, sags a little at its middle, thick rolled edge rubbed bare"""
    def f(a, s):
        r = np.radians(a); d = np.clip(wrapd(a), 0, 100); q = np.clip(s, -.3, 1.2); k = np.clip(np.cos(np.radians(d*.86)), 0, 1)**.55; o = .012+.030*k
        z = 1.9450-(.0225*q+.0060*q*q)*(.55+.45*k)-.0030*q*g(d, 0, 26); return np.stack([(.1135+o*.62*q)*np.sin(r), CY-(.1295+o*q)*np.cos(r), z], -1)
    S = hd.Surf(f, .4, .004, lambda a, s: V((0, CY, 1.80))+0*np.asarray(a)[..., None], (20, .5))
    def leaf(u, v, P):                                       # shallow chased leaves on both sides of a middle ridge
        x = np.abs(2*u-1); h = .0016*g(x, 0, .030)*hd.step(.05, .3, v); c = np.mod(x*4.2-.55*(v-.2)**1*1.2, 1); return h-.0013*(g(c, .5, .045))*hd.step(.10, .25, v)*(1-hd.step(.78, .90, v))*hd.step(.05, .10, x)*(1-hd.step(.88, .95, x))
    F = hd.patch(S, hd.box(-84, 84, -.12, 1.), relief=[leaf]); return [hd.plate('kabuto_brim', F, B, 'ironk', th=.0042, rim_r=.0033, rim_mat='ironk', edges='blr', corner=.010, res=.0014, inner='gun2')]

# ------------------------------------------------------------------ neck guard and ears
CONE = [(1.970, .1130, .1290), (1.952, .1200, .1370), (1.930, .1470, .1640), (1.905, .1810, .1980), (1.880, .2150, .2330), (1.860, .2390, .2520), (1.835, .2600, .2680), (1.80, .272, .280)]
def neckguard():
    S = hd.loft(CONE, **AX); L, Fs = rows('kabuto_shikoro', S, 4, lambda i: (70+1.5*i, 290-1.5*i), (1.957, 1.861), 'shik', B, lambda i: (30, 35, 40, 45)[i], up=.0075, knots=False, rim_mat='shik', bot=lambda e: -.027*(1-abs(e)**2.2), res=.0021, scale_h=.0034, th=.0042); q = []
    F = Fs[-1]; L.append(hd.rivets('kabuto_shikoro_rivets', F, [((k+.5)/45, .84) for k in range(45)], B, .0019, 'mechd', None))
    # end strip along the front edge of all rows: hinge plate the ears stand on
    E = S.lift(.0085); O = lambda u, v: np.stack([67.0+4.5*v+(8.-3.0*v)*u, 1.9560-.0960*v-.003*u*v], -1); H = hd.patch(E, O); q.append(hd.plate('kabuto_endstrip', H, B, 'ironk', th=.0075, rim='step', rim_r=.0010, corner=.004, res=.0018, inner='gun2')); q.append(hd.rivets('kabuto_endstrip_rivets', H, [(.5, v) for v in (.62, .74, .86, .95)], B, .0023, 'mechd', None))
    # ear: thick curved slab; u from the hinge outwards, v down the slope
    P = []; A0, A1, C0, C1 = V((.0950, -.074, 1.9640)), V((.1560, -.086, 1.9090)), V((.1450, -.074, 2.0080)), V((.2020, -.082, 1.9520))
    for v in np.linspace(0, 1, 5): a, c = A0+(A1-A0)*v, C0+(C1-C0)*v; P.append([a+(c-a)*u+V((0, -.024*sin(pi*min(1, u*.92+.04))+.016*max(0, u-.6)/.4*u, 0)) for u in np.linspace(0, 1, 7)])
    G = hd.patch(hd.net(P, (.12, .05, 1.93))); q.append(hd.plate('kabuto_ear', G, B, 'maskred', th=.0095, rim_r=.0052, rim='roll', rim_mat='maskred', corner=.0045, res=.0014, inner='maskred'))
    b = hd.Buf(); M = G.frame(.52, .50); hd._lathe(b, [(.0160, -.004), (.0160, .0016), (.0150, .0034), (.0128, .0038), (.0116, .0026), (.0110, .0008), (.0100, .0008), (.0094, .0030), (.0070, .0046), (.0036, .0054), (0, .0056)], M, 'agedb', 40); q.append(b.make('kabuto_ear_boss', B, 32))
    b = hd.Buf()                                             # two hinge lugs between strip and ear
    for v in (.24, .78): p = V(G(np.array(.03), np.array(v))); n = V(G.n(np.array(.03), np.array(v))); hd._block(b, hd.frame(p-n*.009+V((-.004, .004, -.003)), n, (.74, 0, -.67)), (.020, .016, .018), 'ironk', .003)
    q.append(b.make('kabuto_ear_lugs', B, 35)); return L+hd.mirror(q)

# ------------------------------------------------------------------ horns
HORN = [(.040, -.106, 1.974), (.051, -.116, 1.985), (.092, -.146, 2.026), (.119, -.156, 2.060), (.151, -.158, 2.117), (.1655, -.150, 2.178), (.158, -.139, 2.226), (.140, -.128, 2.260), (.116, -.119, 2.284), (.091, -.113, 2.299)]
def horns():
    P = hd._dense(HORN, .0011); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); E = L[-1]; q = L/E
    r = .0240*np.interp(q, [0, .12, .3, .5, .66, .78, .88, .95, 1], [1, 1, .93, .78, .61, .44, .28, .14, .035]); T_ = _nrm(np.gradient(P, axis=0))
    # overlapping rings: each swells to its upper lip, then a cut
    ed = [.040]
    while ed[-1] < E*.74: ed.append(ed[-1]+.0270*(1-.45*ed[-1]/E))
    k = np.clip(np.searchsorted(ed, L)-1, 0, len(ed)-2); e = V(ed); x = np.clip((L-e[k])/(e[k+1]-e[k]), 0, 1); on = hd.step(E*.80, E*.60, L)*(L > .03); d = np.min(np.abs(L[:, None]-e[None]), 1); r = r*(1+on*(.030*(x-.5)))-on*.0021*np.exp(-(d/.0010)**2)*np.clip(r/.018, .3, 1)
    a = np.linspace(0, 2*pi, 40, endpoint=False); sec = np.stack([np.cos(a), np.sin(a)*(1+.05*np.cos(2*a))], -1); b = hd.Buf(); hd._sweep(b, P, [tuple(c) for c in sec], 'hornd', np.tile((0, -1., .2), (len(P), 1)), np.maximum(r, .0007)); o = [b.make('kabuto_horn', B, 45)]
    b = hd.Buf(); i = int(np.argmin(np.abs(L-.0155))); M = hd.frame(P[i], T_[i]); hd._lathe(b, [(.0250, -.022), (.0335, -.022), (.0345, -.0100), (.0338, -.0072), (.0312, -.0060), (.0302, -.0040), (.0300, .0050), (.0312, .0062), (.0322, .0080), (.0322, .0112), (.0308, .0130), (.0268, .0132), (.0250, .0118), (.0240, .0060), (.0205, .0060)], M, 'ironk', 52)
    for x in np.linspace(0, 2*pi, 10, endpoint=False): hd._cyl(b, M@R(x, 4, 'Z')@T((.0290, 0, .0008))@R(pi/2, 4, 'Y'), .0023, .0028, 'mechd', 14)
    o.append(b.make('kabuto_socket', B, 38)); return hd.mirror(o)

# ------------------------------------------------------------------ mask
FACE = [(1.765, .0440, .0680), (1.785, .0530, .0900), (1.815, .0690, .1030), (1.855, .0810, .1090), (1.900, .0860, .1120), (1.950, .0880, .1140)]
RF = .086; sx = lambda x: RF*np.arcsin(np.clip(np.asarray(x, float)/RF, -1, 1))     # x of the front view -> way along the skin
UP = lambda x: np.interp(x, [0, .012, .026, .036, .047, .056, .060], [1.8420, 1.8425, 1.8445, 1.8490, 1.8495, 1.8400, 1.8310]); LO = lambda x: np.interp(x, [0, .012, .026, .036, .047, .056, .060], [1.8275, 1.8265, 1.8225, 1.8165, 1.8140, 1.8210, 1.8305])
def _line(s, z, pts, w, h, kind='round', taper=.15):
    """fold along a front view polyline (x,z), measured on the skin"""
    C = hd.curve([(float(sx(a)), b) for a, b in pts])(np.linspace(0, 1, 90)); best = np.full(s.shape, 9.); at = np.zeros(s.shape)
    for k in range(89): a, c = C[k], C[k+1]; e = c-a; q = np.clip(((s-a[0])*e[0]+(z-a[1])*e[1])/max(e@e, 1e-12), 0, 1); d = np.hypot(s-a[0]-q*e[0], z-a[1]-q*e[1]); m = d < best; best = np.where(m, d, best); at = np.where(m, (k+q)/89, at)
    x = np.clip(best/(w/2), 0, 1); return h*((1-x*x)**2 if kind == 'round' else (1-np.sqrt(x*x*.985+.015))**2*(1+.6*x)*1.3)*(hd.step(0, taper, at)*hd.step(0, taper, 1-at) if taper else 1)
def sculpt(P):
    s = RF*np.abs(np.arctan2(P[..., 0]/.084, -(P[..., 1]-CY)/.110)); z = P[..., 2]; h = 0*z; l = lambda *a, **k: _line(s, z, *a, **k)
    h += .0060*np.exp(-((s-.060)/.022)**2-((z-1.880)/.014)**2)                                                       # cheek mass
    h += l([(.018, 1.8800), (.034, 1.8785), (.052, 1.8830), (.068, 1.8960), (.080, 1.9130)], .024, .0095, 'ridge', .10)      # cheek bone under the socket
    h += l([(.020, 1.8740), (.036, 1.8725), (.056, 1.8650), (.0690, 1.8500), (.0690, 1.8320), (.0580, 1.8120), (.046, 1.8000)], .019, .0110, 'ridge', .22)     # the great fold round the mouth
    h -= l([(.027, 1.8790), (.044, 1.8745), (.062, 1.8705), (.0760, 1.8560), (.0790, 1.8400)], .0095, .0068, 'round', .15)
    h -= l([(.020, 1.8665), (.036, 1.8650), (.050, 1.8585), (.0590, 1.8480), (.0610, 1.8340), (.0520, 1.8150)], .0095, .0060, 'round', .12)
    h += l([(.0800, 1.8760), (.0795, 1.8560), (.0765, 1.8350)], .012, .0040, 'ridge', .2)
    nz = np.interp(z, [1.8585, 1.8630, 1.8685, 1.8730, 1.8820, 1.8930, 1.9010], [0, .0140, .0290, .0310, .0225, .0145, .0100]); nw = np.interp(z, [1.862, 1.870, 1.876, 1.888, 1.90], [.0080, .0092, .0078, .0060, .0060]); h += nz*np.exp(-(s/nw)**2.6)      # nose
    h += .0140*np.exp(-((s-.0150)/.0068)**2-((z-1.8675-.12*(s-.015))/.0068)**2); h -= .0100*np.exp(-((s-.0095)/.0040)**2-((z-1.8605)/.0030)**2)
    h += l([(.0150, 1.8745), (.0215, 1.8700), (.0235, 1.8620)], .0060, .0030, 'round', .2); h += .0026*np.sin(np.clip((z-1.8800)/.018, 0, 1)*pi*3)**2*np.exp(-(s/.012)**2)               # wings, folds on the bridge
    h += .0030*np.exp(-(s/.020)**2-((z-1.8535)/.006)**2)-.0020*np.exp(-(s/.0028)**2-((z-1.854)/.006)**2)
    U, D = UP(s), LO(s); lim = 1-hd.step(.044, .058, s); h += .0068*g(z, U+.0042, .0040)*lim+.0095*g(z, D-.0046, .0044)*(1-hd.step(.040, .056, s)); h -= .0035*g(z, D-.0118, .0030)*(1-hd.step(.026, .044, s))   # lips
    h += .0115*np.exp(-(s/.025)**4)*g(z, 1.7970, .0120)                                                              # chin with cut grooves
    for c in (.0, .0072, .0144): h -= .0026*g(s, c, .0016)*hd.step(1.8030, 1.8055, z)*(1-hd.step(1.8125, 1.8155, z))
    h += l([(.0290, 1.7860), (.0480, 1.7960), (.0640, 1.8100)], .013, .0040, 'ridge', .2)
    m = hd.step(1.8060, 1.8036, z+.10*np.maximum(s-.010, 0))*hd.step(.0275, .0245, s); h = h*(1-m)+.0066*m                # seat of the chin iron
    ins = hd.step(-.0003, .0021, np.minimum(U-z, z-D))*(1-hd.step(.0570, .0590, s)); return h*(1-ins)-.0165*ins
def relax(o, n=4, k=.5):
    """takes the saw teeth out of steep folds"""
    me = o.data; c = co(o); e = np.empty(len(me.edges)*2, int); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); m = len(c); w = np.maximum(np.bincount(e.ravel(), minlength=m), 1)[:, None]
    for i in range(n*2): s = np.stack([np.bincount(e[:, 0], c[e[:, 1], j], m)+np.bincount(e[:, 1], c[e[:, 0], j], m) for j in range(3)], -1)/w; c = c+(s-c)*(k if i % 2 == 0 else -k*.92)
    me.vertices.foreach_set('co', c.astype(np.float32).ravel()); me.update(); return o
def mask():
    S = hd.loft(FACE, **AX); L = []; W = 80.
    zt = lambda a: np.interp(RF*np.radians(wrapd(a)), [0, .007, .014, .024, .036, .052, .070, .090, .120], [1.8985, 1.8980, 1.8920, 1.8860, 1.8850, 1.8900, 1.9000, 1.9130, 1.9180])
    zb = lambda a: np.interp(RF*np.radians(wrapd(a)), [0, .018, .030, .052, .075, .100, .120], [1.7770, 1.7775, 1.7815, 1.7980, 1.8180, 1.8400, 1.8560])
    q = np.linspace(-W, W, 321); k = np.exp(-.5*(np.arange(-14, 15)/5.)**2); k /= k.sum(); zs = np.convolve(np.pad(zt(q), 14, 'edge'), k, 'valid'); zt = lambda a: np.interp(a, q, zs); ys = np.convolve(np.pad(zb(q), 14, 'edge'), k, 'valid'); zb = lambda a: np.interp(a, q, ys)
    O = lambda u, v: (lambda a: np.stack([a, zt(a)*(1-v)+zb(a)*v], -1))((2*u-1)*W); F = hd.patch(S, O, relief=[lambda u, v, P: sculpt(P)])
    L.append(relax(hd.plate('kabuto_mask', F, B, 'maskred', th=.0036, rim_r=.0021, rim_mat='maskred', edges='tblr', corner=.006, res=.00100, inner='gun2'), 9))
    ang = lambda x: degrees(float(np.arcsin(np.clip(x/RF, -1, 1)))); L.append(hd.shell('kabuto_mouth', S.lift(-.0110), B, 'dark', (-46, 46), (1.812, 1.858), res=.003))
    b = hd.Buf()
    def tooth(x, z, w, l, up=-1, out=-.004, c=0., lean=0.):
        a_ = np.array([ang(x)]); p0 = V(S(a_, np.array([z]))[0]); n = V(S.n(a_, np.array([z]))[0]); X = _nrm(np.cross(n, (0, 0, 1.))); q = np.linspace(0, 1, 12); ln = np.stack([p0+n*(out+c*sin(q_*pi*.62))+V((0, 0, up*l*q_))+X*(lean*q_*q_*l) for q_ in q]); r = np.maximum(w*np.sqrt(np.clip(1-q**(1.5 if c else 5), 0, 1)), w*.12); hd._sweep(b, ln, hd._circle(1., 14, 1., .8), 'ivory', np.tile(n, (12, 1)), r)
    for x in (-.0208, -.0150, -.0091, -.0030, .0030, .0091, .0150, .0208): tooth(x, 1.8465, .0029, .0115 if abs(x) > .01 else .0100); tooth(x*.96, 1.8215+(.0012 if abs(x) < .012 else 0), .0028, .0098, 1, -.0045)
    for s in (1, -1): tooth(s*.0290, 1.8510, .0050, .0300, -1, .0010, .0075, s*-.10); tooth(s*.0430, 1.8110, .0048, .0330, 1, .0010, .0065, s*.06); tooth(s*.0500, 1.8515, .0030, .0125, -1, -.003, .002)
    L.append(b.make('kabuto_teeth', B, 60))
    # chin boss: worn iron half round set in the chin
    C = hd.patch(S, lambda u, v: np.stack([(2*u-1)*np.interp(v, [0, .12, .35, .7, 1], [4.5, 9, 13, 15, 15.5]), 1.8025-.0195*v], -1), relief=[lambda u, v, P: u*0+.0102+.0034*np.cos((2*u-1)*pi/2)*np.sin(pi*np.clip(.15+.7*v, 0, 1))]); L.append(hd.plate('kabuto_chin', C, B, 'agedb', th=.0070, rim='plain', corner=.004, res=.0011, inner='gun2'))
    # the shadow over it: black visor, one straight slit, brow with furrows deep under the brim
    H = S.lift(-.0050); L.append(hd.shell('kabuto_visor', H, B, 'dark', (-88, 88), (1.872, 1.944), res=.003)); q = np.linspace(-1, 1, 90); x = .0510*q; a = np.degrees(np.arcsin(x/RF)); hh = .0022*np.clip(1-np.abs(q)**4, 0, 1)**.7+.0002; zc = 1.9040; b = hd.Buf(); k = V((-1, -.7, -.38, 0, .38, .7, 1))
    G = np.stack([H(a, zc+hh*y)+H.n(a, zc+hh*y)*(.0052-.0010*y*y) for y in k]); [b.grid(G[i:j], m, flip=True) for i, j, m in ((0, 3, 'slit'), (2, 5, 'slithot'), (4, 7, 'slit'))]; L.append(b.make('kabuto_slit', B, 60)); b = hd.Buf()
    for y in (-1, 1): hd._sweep(b, H(a, zc+y*(hh+.0014))+H.n(a, zc+0*a)*.0026, hd._circle(.0018, 10), 'gun2')
    L.append(b.make('kabuto_slit_frame', B, 50))
    zl = lambda a: 1.9105+.0050*hd.step(8, 60, wrapd(a)); Q = hd.patch(S.lift(-.001), lambda u, v: (lambda a: np.stack([a, 1.9440*(1-v)+zl(a)*v], -1))((2*u-1)*70.), relief=[lambda u, v, P: .0085*g(v, .72, .26)*(1-.6*hd.step(.3, 1., np.abs(2*u-1)))*(1-.55*g(2*u-1, 0, .055))+.0022*np.sin(v*15)*g(np.abs(2*u-1), .0, .16)]); L.append(hd.plate('kabuto_brow', Q, B, 'maskred', th=.0036, rim='plain', corner=.004, res=.0016, inner='gun2'))
    return L+guards()
def guards():
    """black cheek guards: three layered bands that run from the temple round the jaw"""
    S = hd.loft([(1.750, .0480, .0760), (1.770, .0560, .0840), (1.800, .0690, .0960), (1.840, .0825, .1060), (1.880, .0885, .1110), (1.945, .0910, .1140)], **AX); q = []; C = hd.curve([(73, 1.944), (76, 1.905), (77, 1.865), (71, 1.826), (52, 1.7960), (30, 1.7790)])
    for i in range(3):
        def O(u, v, i=i): p = C(v); f = hd.step(.35, 1., v)[..., None]; dr = V((15., -.001))*(1-f)+V((3., -.0085))*f; return p+dr*(i*.86+u)[..., None]
        F = hd.patch(S.lift(.0015+.0068*i), O, relief=[lambda u, v, P: .0085*u+.0020*np.sin(pi*np.clip(u, 0, 1))]); q.append(hd.plate(f'kabuto_guard{i}', F, B, 'ironk' if i != 1 else 'gun2', th=.0045, rim_r=.0021, rim_mat='ironk', edges='l', corner=.005, res=.0016, inner='gun2')); q.append(hd.rivets(f'kabuto_guard{i}_rivets', F, [(.55, v) for v in ((.42, .70), (.30, .60), (.50, .78))[i]], B, .0021, 'mechd', None))
    return hd.mirror(q)

# ------------------------------------------------------------------ neck
def throat():
    S = hd.loft([(1.690, .0800, .0800, 0, .006), (1.730, .0690, .0700, 0, .002), (1.780, .0640, .0670), (1.830, .0650, .0700), (1.860, .0680, .0740)], **AX); seg = lambda a, z: .0042*np.sqrt(np.clip(1-(2*np.mod((z-1.690)/.0150, 1)-1)**2, 0, 1))-.0050*g(wrapd(a), 0, 9)*0
    L = [hd.shell('kabuto_neck', S, 'Neck', 'shik', (0, 360), (1.692, 1.856), seg, .0021)]; q = []
    # hoses from the jaw down into the collar, clamps, throat bar
    A = [(.074, -.040, 1.822), (.071, -.070, 1.800), (.056, -.090, 1.772), (.040, -.094, 1.742), (.034, -.088, 1.706)]; q.append(hd.bellows('kabuto_hose', A, .0088, 'Neck', 'gun2', .0068, .22, 18)); D = [(.086, -.020, 1.815), (.086, -.050, 1.790), (.074, -.076, 1.758), (.060, -.084, 1.726), (.056, -.080, 1.700)]; q.append(hd.bellows('kabuto_hose2', D, .0074, 'Neck', 'shik', .0045, .14, 16)); E = [(.090, .008, 1.820), (.093, -.020, 1.790), (.086, -.046, 1.755), (.078, -.058, 1.715), (.076, -.056, 1.698)]; q.append(hd.bellows('kabuto_hose3', E, .0078, 'Neck', 'gun2', .0075, .20, 16))
    b = hd.Buf()
    for pts, r, at in ((A, .0088, (.30, .66)), (D, .0070, (.24, .58)), (E, .0078, (.42,))):
        P = hd._dense(pts, .002); T_ = _nrm(np.gradient(P, axis=0)); [hd._ring(b, hd.frame(P[int(c*len(P))], T_[int(c*len(P))]), r+.0026, r-.0014, .0085, 'mechd', 24, .0012, -.0042) for c in at]
    q.append(b.make('kabuto_hose_clamps', 'Neck', 35)); return L+hd.mirror(q)
def build(): hd.part('kabuto'); return bowl()+brim()+neckguard()+horns()+mask()+throat()
if __name__ == '__main__' and 'preview' in sys.argv:
    import time; t = time.time(); hd.reset(); O = build(); print('build', round(time.time()-t)); hd.stats(O); c = (0, -.02, 2.03); A = set(sys.argv); n = 'kab/'; X = .15
    if A & {'ref', 'all'}: hd.render(n+'ref.png', O, [((-.018, -.05, 2.032), 5, 0, 0, 311)], 900, 1020, 64, X)
    if A & {'close', 'all'}: hd.render(n+'close.png', O, [((0, -.10, 1.86), 3, 0, 0, 430), ((0, -.10, 1.86), 3, -32, 4, 430)], 800, 800, 64, X)
    if A & {'turn', 'all'}: hd.render(n+'turn.png', O, [(c, 4, x, y, 230) for x, y in ((-30, 4), (90, 3), (150, 10), (180, 12), (15, 53))], 500, 560, 40, X)
