"""Below the waist: wide pleated trousers (soft, own bone chains), eight laced skirt panels, sash and thick rope with knot and tails, two scabbards at the left hip.
bl.sh parts/hakama.py preview [close]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from okit import *
g = lambda x, c, w: np.exp(-((x-c)/w)**2); I = np.interp
# ------------------------------------------------------------------ trousers
Z = [.30, .40, .60, .80, .95, 1.03, 1.12]; HEM = .318
def leg(a, z, d=0.):
    """left trouser leg: angle (0 front, 90 outside), height -> point. d = offset inwards"""
    r = np.radians(a); s, c = np.sin(r), np.cos(r); cx = I(z, [.3, .6, 1.12], [.150, .140, .108]); cy = I(z, [.3, .6, 1.12], [.015, -.022, .004])
    ro, ri, rf, rb = I(z, Z, [.172, .160, .144, .124, .100, .090, .080]), I(z, Z, [.128, .124, .116, .112, .106, .104, .102]), I(z, Z, [.186, .176, .155, .131, .116, .106, .100]), I(z, Z, [.212, .192, .158, .140, .130, .124, .118])
    pw = 2/2.25; se = lambda v: np.sign(v)*np.abs(v)**pw; t = np.clip((1.12-z)/(1.12-HEM), 0, 1); amp = .003+.0205*t**1.15
    w = a+7*np.sin(np.radians(2*a+40))+9*(t-.3)*np.sin(np.radians(a*1.5+80))+2.5*np.sin(z*17+a*.05); x = np.mod(w/360*15, 1); tri = np.where(x < .80, (x/.80)**1.25, ((1-x)/.20)**.8)-.5; wob = .35*np.sin(np.radians(a*4)+z*9)+.30*np.sin(np.radians(a*7)-z*14+1)
    k = np.where(s > 0, 1., .55); h = amp*(tri*1.25+wob*.55)*k+.0032*np.sin(z*46+.05*a+2*np.sin(np.radians(3*a)))*(1-t)*t*3-.0035*g(z, 1.0, .02)*np.sin(np.radians(a*9))-d
    X = cx+(np.where(s > 0, ro, ri)+h)*se(s); Y = cy-(np.where(c > 0, rf, rb)+h)*se(c); lim = .0035+d+I(z, [.3, .70, .92], [.018, .010, 0]); X = np.where(X < lim+.02, lim+.02*np.exp((X-lim-.02)/.02), X)
    return np.stack([X, Y, z+(1-t)*0+.006*np.sin(np.radians(a*3+20))*t**4], -1)
def trousers():
    n, m = 460, 250; A = np.linspace(0, 360, n, endpoint=False); z = 1.118-(1.118-HEM)*np.linspace(0, 1, m); A2, Z2 = np.meshgrid(A, z); b = hd.Buf(); O = leg(A2, Z2); In = leg(A2, Z2, .0042); uv = np.stack([A2/360*.95, -Z2], -1)
    hemz = np.stack([leg(A, np.full(n, HEM-.0016), d) for d in (.0008, .0034)]); G = np.concatenate([O, hemz, In[::-1]]); UV = np.concatenate([uv, uv[-1:]-(0, .003), uv[-1:]-(0, .006), uv[::-1]]); k = (len(G)-1)*n; mi = np.zeros(k, int); mi[(m+1)*n:] = 1
    ix = np.arange(len(G)*n).reshape(-1, n); ix = np.concatenate([ix, ix[:, :1]], 1); f = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4); b.add(G.reshape(-1, 3), f, (mi, ['hakama', 'hakama_in']), UV.reshape(-1, 2), True); o = b.make('cloth_hakama', 'Thigh_L', 180, 0)
    c = co(o); z = c[:, 2]; ctr = np.stack([I(z, [.3, .6, 1.12], [.150, .140, .108]), I(z, [.3, .6, 1.12], [.015, -.022, .004])], -1); d = _nrm(c[:, :2]-ctr); hip = hd.step(.94, 1.07, z); lo = 1-hd.step(.575, .70, z); l2 = 1-hd.step(.40, .54, z); W = {'Hips': hip, 'Thigh_L': (1-hip)*(1-lo)}
    for q, v in (('F', (0, -1)), ('O', (1, 0)), ('B', (0, 1)), ('I', (-1, 0))): p = np.clip(d@np.array(v), 0, 1)**2; W[f'Hak{q}1_L'] = lo*(1-l2)*p; W[f'Hak{q}2_L'] = lo*l2*p
    group(o, W); return hd.mirror([o])

# ------------------------------------------------------------------ skirt panels
SK = [(1.160, .190, .152), (1.110, .202, .166), (1.050, .220, .186), (.950, .246, .216), (.850, .266, .240), (.740, .286, .262), (.66, .300, .276)]
def panels():
    S = hd.loft(SK, (0, .006, 0), (0, .006, 1)); L = []
    for nm, a, sfx, n in (('F', (-19.5, 19.5), '', 5), ('A', (23, 62), '_L', 5), ('S', (66, 113), '_L', 5), ('C', (117, 157), '_L', 5), ('B', (161, 199), '', 5)):
        zb = .735 if nm in 'FB' else .755 if nm != 'S' else .775; bn = lambda i: f'Kus{nm}{1 if i < 3 else 2}{sfx}'; m = lambda i: 'blood' if i == 4 or (i == 1) else 'urushi'
        o, F = rows('kus_'+nm, S, n, a, (1.108, zb), m, bn, 9 if nm != 'S' else 11, up=.0066, lacing=np.linspace(.11, .89, 5), th=.0038, res=.0023, scale_h=.0036, left=lambda e: -1.1*(e+1), right=lambda e: 1.1*(e+1), bot=lambda e: -.004*(1-abs(e)**2)); o = list(o)
        b = hd.Buf()
        for u in np.linspace(.13, .87, 4):                        # cords the panel hangs on
            q = np.array([u]); P = [F[0](q, np.array([v]))[0]+F[0].n(q, np.array([v]))[0]*l for v, l in ((.62, -.0012), (.52, .0026), (.25, .0030))]; N = [F[0].n(q, np.array([.3]))[0]]*3; aa = a[0]+(a[1]-a[0])*u; P += [S(aa, 1.128)+S.n(aa, 1.128)*.004]; N += [S.n(aa, 1.128)]; ribbon(b, *smooth_path(P, N), .0062, .0021, 'cord')
        o.append(b.make(f'kus_{nm}_hang_seam', bn(0), 40)); L += hd.mirror(o) if sfx else o
    return L

# ------------------------------------------------------------------ sash, rope, knot, tails
def belt():
    S = hd.loft(SK, (0, .006, 0), (0, .006, 1)).lift(.004); L = []; fold = lambda a, z: .0030*np.sin((z-1.13)*420+1.4*np.sin(np.radians(a*2+30))+.8*np.sin(np.radians(a*5)))+.004*g(z, 1.145, .03); L.append(hd.shell('obi_sash', S, 'Hips', 'hakama_in', (0, 360), (1.096, 1.188), fold, .0026))
    ring = lambda z0, l, dz=0.: [tuple(S.lift(l)(a, z0+dz*np.cos(np.radians(a)))) for a in np.linspace(0, 360, 41)]
    L.append(rope('rope_main', ring(1.146, .0165, .010), .0190, 'Hips', 3, mats=('rope', 'rope', 'ropered'), n=14)); L.append(rope('rope_low', ring(1.112, .0120, .006), .0085, 'Hips', 3, mats=('cord',)))
    y = float(S(180, 1.146)[1]); K = lambda x, d, z: (x, y+d, z)                                        # the knot on the back: a flat double loop over a wound core
    L.append(rope('rope_knot', [K(-.045, .022, 1.150), K(-.020, .046, 1.168), K(.018, .054, 1.152), K(.034, .044, 1.122), K(.006, .040, 1.104), K(-.026, .050, 1.120), K(-.020, .062, 1.150), K(.016, .064, 1.164), K(.046, .030, 1.142)], .0185, 'Hips', 3, mats=('rope', 'rope', 'ropered'), n=14))
    for s in (1, -1): L.append(rope(f'rope_loop{s}', [K(s*.010, .040, 1.140), K(s*.060, .056, 1.166), K(s*.128, .040, 1.160), K(s*.158, .030, 1.118), K(s*.128, .046, 1.082), K(s*.066, .058, 1.098), K(s*.012, .044, 1.128)], .0150, 'Hips', 3, mats=('rope', 'rope', 'ropered'), n=12))
    for s, nm in ((1, 'CordA'), (-1, 'CordB')):
        P = [K(s*.012, .050, 1.118), K(s*.024, .078, 1.050), K(s*.034, .096, .960), K(s*.042, .112, .860), K(s*.050, .122, .760), K(s*.052, .128, .680)][: 6 if s > 0 else 5]; o = rope('rope_tail'+nm, P, .0150, nm+'1', 3, mats=('rope', 'rope', 'ropered'), n=12); e = V(P[-1]); d = _nrm(e-V(P[-2])); t = tassel('rope_tassel'+nm, tuple(e+d*.010), d, nm+'3', .125, .030, 'rope', 60, 9+s)
        b = hd.Buf(); M = hd.frame(tuple(e-d*.012), d); hd._lathe(b, [(.0150, -.012), (.0185, -.011), (.0195, -.006), (.0195, .008), (.0180, .012), (.0150, .013)], M, 'silver', 32); hd._ring(b, M, .0205, .0180, .004, 'silver', 32, z0=-.002); L.append(b.make('rope_ferrule'+nm, nm+'3', 40)); z = co(o)[:, 2]
        z1, z2 = .960, .835; w2 = 1-hd.step(z1-.05, z1+.05, z); w3 = 1-hd.step(z2-.05, z2+.05, z); group(o, {nm+'1': 1-w2, nm+'2': w2-w3, nm+'3': w3}); L += [o, t]
    return L

# ------------------------------------------------------------------ scabbards
def saya(name, pts, w, th, bone, mat, bands, glow=False):
    """flattened tube with a crisp ridge along the back, mouth collar, bands, end shoe"""
    P = hd._dense(pts, .005); T_ = _nrm(np.gradient(P, axis=0)); up = np.tile((0, 0, 1.), (len(P), 1)); a = np.linspace(0, 2*pi, 32, endpoint=False); q = np.linspace(0, 1, len(P)); se = lambda v, p: np.sign(v)*np.abs(v)**p; sec = np.stack([th*se(np.cos(a), .75), w*se(np.sin(a), .85)*(1-.03*(np.sin(a) > .9))], -1); b = hd.Buf(); hd._sweep(b, P, [tuple(x) for x in sec], mat, up, 1-.14*q**2); L = [b.make(name, bone, 40)]; Ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); b = hd.Buf()
    for t, l, k, m in bands:                                  # position (metres), length, extra thickness, material
        i = np.clip(np.linspace(np.interp(t, Ln, np.arange(len(P))), np.interp(t+l, Ln, np.arange(len(P))), 12), 0, len(P)-1); Q = np.stack([np.interp(i, np.arange(len(P)), P[:, j]) for j in range(3)], -1); x = np.linspace(0, 1, 12); s = (1-.14*np.interp(i, np.arange(len(P)), q)**2)*(1+k/th*np.minimum(1, np.minimum(x, 1-x)*9)**.5); hd._sweep(b, Q, [tuple(z) for z in sec], m, up[:12], s)
    L.append(b.make(name+'_bands', bone, 40)); return L, P, T_, Ln
def scabbards():
    L = []; B = 'Saya'; o, P, T_, Ln = saya('saya_long', [(.236, -.250, 1.150), (.256, .0, 1.075), (.284, .30, .972), (.318, .62, .872), (.352, .90, .806)], .0270, .0170, B, 'urushi', [(0, .034, .0030, 'silver'), (.050, .012, .0022, 'silver'), (.40, .030, .0024, 'silver'), (.80, .022, .0024, 'silver'), (Ln_end := 1.105, .110, .0034, 'silver')]); L += o
    o, Q, T2, Lq = saya('saya_short', [(.196, -.250, 1.222), (.222, .0, 1.160), (.250, .22, 1.098), (.276, .40, 1.052)], .0225, .0150, B, 'blood', [(0, .028, .0028, 'silver'), (.30, .020, .0022, 'silver'), (.590, .085, .0030, 'silver')]); L += o
    at = lambda P, Ln, t: V([np.interp(t, Ln, P[:, k]) for k in range(3)])
    # machined spine module on the long one, cords round both
    for t in (.13, .22, .31): c, d = at(P, Ln, t), _nrm(at(P, Ln, t+.01)-at(P, Ln, t)); x = _nrm(np.cross((0, 0, 1.), d)); x = x if x[0] > 0 else -x; M = hd.frame(tuple(c+x*.0165), x, d); b = hd.Buf(); hd._block(b, M, (.058, .024, .0070), 'silver', .0018, (.94, .8)); [hd._block(b, M@T((k, 0, .0036)), (.0040, .014, .0014), 'dark', .0004) for k in np.linspace(-.018, .018, 5)]; L.append(b.make(f'saya_module{t}', B, 35))
    for i, (PP, LL, t, r1, r2) in enumerate(((P, Ln, .215, .034, .024), (P, Ln, .262, .034, .024), (Q, Lq, .215, .029, .021))):
        c, d = at(PP, LL, t), _nrm(at(PP, LL, t+.02)-at(PP, LL, t)); x = _nrm(np.cross(d, (0, 0, 1.))); z = np.cross(x, d); a = np.linspace(0, 2*pi*2.02, 60); R_ = [tuple(c+x*np.cos(k)*r2+z*np.sin(k)*r1+d*(k/(2*pi)-1)*.0125) for k in a]; L.append(rope(f'saya_cord{i}', R_, .0062, B, 3, mats=('ropered',)))
    c = at(P, Ln, .24); L.append(rope('saya_tie', [tuple(c+(-.02, .0, .030)), tuple(V((.222, .02, 1.155))), (.214, .045, 1.150), tuple(c+(.006, .055, .034)), tuple(c+(.026, .05, -.02)), tuple(c+(.030, .035, -.105)), tuple(c+(.034, .045, -.185))], .0062, B, 3, mats=('ropered',))); L.append(tassel('saya_tassel', tuple(c+(.034, .046, -.192)), (0, .05, -1), B, .07, .014, 'ropered', 26, 2))
    # the short blade: hilt in front of the mouth, a burning line under the collar and along the scabbard (bone Blade_L)
    m, d = Q[0], -T2[0]; H = [tuple(m+d*x+V((0, 0, .06*x*x))) for x in np.linspace(.012, .158, 9)]; Hp = hd._dense(H, .003); up = np.tile((0, 0, 1.), (len(Hp), 1)); a = np.linspace(0, 2*pi, 20, endpoint=False); b = hd.Buf(); hd._sweep(b, Hp, [(.0112*cos(k), .0158*sin(k)) for k in a], 'gi', up); Tn, S_, N_ = hd._frames(Hp, up); s = np.linspace(0, 1, len(Hp))
    for sg in (1, -1):
        for ph in (0, pi): k = ph+sg*2*pi*s*3.; e = S_*(np.cos(k)*.0112)[:, None]+N_*(np.sin(k)*.0158)[:, None]; n = _nrm(S_*(np.cos(k)/.0112)[:, None]+N_*(np.sin(k)/.0158)[:, None]); ribbon(b, Hp+e+n*(.0004+.0008*(sg > 0)), n, .0085, .0016, 'cord')
    L.append(b.make('tanto_hilt', B, 45)); b = hd.Buf(); M = hd.frame(tuple(m+d*.010), d, (1, 0, 0)); a = np.linspace(0, 2*pi, 40, endpoint=False)
    for z0, z1, k in ((-.0028, .0028, 1.),): G = np.stack([np.stack([.024*k*r*np.cos(a), .030*k*r*np.sin(a), 0*a+z], -1) for r, z in ((.3, z0), (.94, z0), (1, z0+.0008), (1, z1-.0008), (.94, z1), (.80, z1-.0006), (.3, z1-.0006))]); b.grid(hd._xf(M, G.reshape(-1, 3)).reshape(G.shape), 'silver', loop_u=True)
    M = hd.frame(tuple(m+d*.158), d, (1, 0, 0)); G = np.stack([np.stack([.0125*r*np.cos(a), .0172*r*np.sin(a), 0*a+z], -1) for r, z in ((1.02, -.012), (1.10, -.011), (1.10, .004), (.98, .010), (.4, .012), (.02, .0122))]); b.grid(hd._xf(M, G.reshape(-1, 3)).reshape(G.shape), 'silver', loop_u=True); L.append(b.make('tanto_fittings', B, 40))
    b = hd.Buf(); t = np.linspace(.040, .285, 50); C = np.stack([at(Q, Lq, x) for x in t]); D = _nrm(np.gradient(C, axis=0)); X = _nrm(np.cross(np.tile((0, 0, 1.), (len(C), 1)), D)); X = X*np.sign(X[:, :1]); hd._sweep(b, C+X*.0147+V((0, 0, .004)), [(-.0020, -.001), (-.0020, .0012), (.0020, .0012), (.0020, -.001)][::-1], 'oni_glow', X, np.clip(np.minimum(np.arange(50), 49-np.arange(50))/6+.2, 0, 1)); L.append(b.make('tanto_glow', 'Blade_L', 40)); return L
def build(): hd.part('hakama'); return trousers()+panels()+belt()+scabbards()
if __name__ == '__main__' and 'preview' in sys.argv:
    import time; t = time.time(); hd.reset(); O = build(); print('build', round(time.time()-t)); hd.stats(O)
    if 'close' in sys.argv: hd.render('hakama_close.png', O, [((.15, -.1, 1.02), 1.7, 40, 8), ((0, .1, 1.0), 1.7, 180, 10)], 900, 900, 48)
    else: hd.render('hakama.png', O, [((0, 0, .75), 3.6, a, e) for a, e in ((0, 3), (40, 8), (90, 4), (180, 10), (15, 55))], 500, 620, 40)
