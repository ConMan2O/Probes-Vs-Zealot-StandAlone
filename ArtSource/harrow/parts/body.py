"""Harrow's body: thin ribbed suit, exposed spine and ribcage, armoured pelvis, belt with reliquaries."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hd, numpy as np, bpy, bmesh
from math import *
from mathutils import Vector, Matrix
from hd import V, HIP, KNEE, ANK, BALL, SHO, ELB, WRI, HANDT, step, _nrm
import kit
T = Matrix.Translation
def skin():
    """the suit itself: bellows at the joints, weave along the limbs; hands and soles are cut away"""
    v, f = hd._body_mesh(); v = np.array(v, float); e = 4e-4; n = np.empty_like(v); d0 = np.empty(len(v))
    for i in range(0, len(v), 200000): w = v[i:i+200000]; n[i:i+200000] = _nrm(np.stack([hd.sdf(w+V(d)*e)-hd.sdf(w-V(d)*e) for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], -1)); d0[i:i+200000] = hd.sdf(w)
    v = v-n*np.clip(d0, -.002, .002)[:, None]; p = v.copy(); sx = np.where(p[:, 0] < 0, -1., 1.); p[:, 0] = np.abs(p[:, 0]); h = np.zeros(len(p)); x, y, z = p.T
    win = lambda t, a, b, s=.02: step(a-s, a+s, t)*(1-step(b-s, b+s, t))
    def ribs(t, w, pitch, amp=.0028): q = np.abs(2*np.mod(t/pitch, 1)-1); return amp*w*((1-q**2.6)-.75)
    h += ribs(z-.10*y, win(z, 1.835, 1.925, .01)*(np.hypot(x, y) < .10), .0150)
    for J, a, b, r, w, pit in ((SHO, (.06, .01, 1.80), ELB, .13, .055, .0150), (ELB, SHO, WRI, .10, .066, .0140), (HIP, (HIP[0]*.7, 0, 1.33), KNEE, .15, .070, .0160), (KNEE, HIP, ANK, .10, .080, .0145), (ANK, KNEE, BALL, .085, .045, .0130)):
        d = _nrm(_nrm(V(J)-V(a))+_nrm(V(b)-V(J))); t = (p-V(J))@d; h += ribs(t, win(t, -w, w, .012)*(1-step(r*.85, r, np.linalg.norm(p-V(J), axis=1)))*((z < 1.20) if J == HIP else 1), pit)
    b = hd.Buf(); b.add(v+n*h[:, None], f, 'suit', np.stack([p[:, 1]+p[:, 0], p[:, 2]], -1)); o = b.make('body_skin', 'Root', sharp=180, weld=0)
    bm = bmesh.new(); bm.from_mesh(o.data); F = _nrm(V(WRI)-V(ELB)); bmesh.ops.delete(bm, geom=[q for q in bm.verts if (abs(q.co.x) > .29 and (V((abs(q.co.x), q.co.y, q.co.z))-V(ELB))@F > .296) or q.co.z < .016], context='VERTS'); bm.to_mesh(o.data); bm.free(); return hd.weights(o)
SP = [(.046, 1.215), (.052, 1.30), (.060, 1.40), (.078, 1.50), (.098, 1.60), (.104, 1.70), (.086, 1.79), (.055, 1.87), (.044, 1.93)]
ROWS = [(1.20, 'Hips'), (1.36, 'Spine'), (1.52, 'Chest'), (1.82, 'Chest'), (1.90, 'Neck')]
def spine():
    """vertebrae: machined drums with a swept thorn and two side fins, rubber discs, a loom on each side"""
    c = kit.smooth([(0, y, z) for y, z in SP], 400); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); D = _nrm(np.gradient(c, axis=0)); b = hd.Buf(); q = hd.Buf(); n = 19
    for i in range(n):
        s = L[-1]*(i+.5)/n; p = np.array([np.interp(s, L, c[:, k]) for k in range(3)]); d = np.array([np.interp(s, L, D[:, k]) for k in range(3)]); g = np.interp(i/n, (0, .35, .75, 1), (1.15, 1.0, .92, .72)); M = hd.frame(p, d, (1, 0, 0)); h = L[-1]/n
        hd._lathe(b, [(0, -h*.30), (.0240*g, -h*.30), (.0275*g, -h*.22), (.0275*g, -h*.10), (.0225*g, -h*.02), (.0225*g, h*.06), (.0275*g, h*.14), (.0275*g, h*.24), (.0240*g, h*.31), (0, h*.31)], M, 'bone2', 32); hd._lathe(q, [(.021*g, h*.28), (.0250*g, h*.36), (.0265*g, h*.50), (.0250*g, h*.64), (.021*g, h*.72)], M, 'rubber', 28)
        bk = V(M.col[1][:3]); bk = bk*np.sign(bk[1]); ln = np.interp(i/n, (0, .3, .6, .85, 1), (.050, .046, .060, .046, .022)); t = np.linspace(0, 1, 26); C = p+bk*(.016+ln*t)[:, None]-d*(ln*.62*t**1.6)[:, None]        # thorn
        hf = lambda t, g=g: .0130*g*(1-.80*t**1.2)+.0004; Tn, S, N = kit.frames(C, (1, 0, 0)); kit.sheet(b, C, S, N, hf, lambda x, t, s: 0*x, lambda s, t: .0125*g*(1-.62*t)*(1-np.abs(s)**2.4)**.7, 'bone2', 15)
        for sx in (-1, 1):
            t = np.linspace(0, 1, 16); wl = np.interp(i/n, (0, .3, .45, .9, 1), (.034, .032, .022, .018, .010)); C = p+V((sx, 0, 0))*(.018+wl*t)[:, None]+bk*(.006+.012*t)[:, None]+d*(.006*t*t)[:, None]; Tn, S, N = kit.frames(C, bk); kit.sheet(b, C, S, N, lambda t: .0085*g*(1-.45*t), lambda x, t, s: .002*(1-np.abs(s)), lambda s, t: .0070*(1-np.abs(s)**2.5)**.6, 'bone2', 11)
            if 6 < i: hd._cyl(b, hd.frame(p+V((sx, 0, 0))*(.020+wl)+bk*.021, bk), .0034, .0035, 'bronze', 12)
    o = [b.make('body_spine', 'Chest', 40), q.make('body_discs', 'Chest', 60)]
    for sx in (-1, 1):
        P = [(sx*.036, y-.004, z) for y, z in SP[:8]]; o.append(hd.cable(f'body_loom{sx}', P, 'Chest', 5, .0036, .0062, (.05, .22, .40, .58, .76, .93), seed=3+sx, twist=1.2))
    [kit.wz(x, ROWS) for x in o]; return o
# rib rings: height at the spine, half width, depth to the front, how far the front hangs lower, front angle where the rib ends
RIB = [(1.800, .096, .070, .030, 24), (1.765, .124, .092, .046, 17), (1.728, .141, .108, .062, 14), (1.688, .150, .117, .078, 12), (1.646, .152, .121, .092, 12), (1.602, .148, .119, .104, 15), (1.556, .139, .112, .112, 36), (1.508, .126, .100, .104, 62)]
def rib_line(k, n=90):
    z, rx, ry, dr, fr = RIB[k]; a = np.radians(np.linspace(166, fr, n)); s = np.linspace(0, 1, n); y0 = np.interp(z, [q[1] for q in SP], [q[0] for q in SP]); back = np.clip(-np.cos(a), 0, 1)
    y = .014-np.cos(a)*np.where(np.cos(a) > 0, ry, y0+.012-.014); x = rx*np.sin(a)**.86; zz = z+.012*np.sin(pi*s)-dr*step(.12, .80, s)+.020*step(.80, 1., s)*(k < 6); return np.stack([x, y, zz], -1)
def ribs():
    """eight pairs of sprung blades: flat sabre section with a ridge, a groove, a rivet eye at the spine and an actuator to the breastbone"""
    L = []; D = []
    for k in range(len(RIB)):
        C = rib_line(k); out = _nrm((C-V((0, .010, 0)))*(1, 1, .0)+(0, 0, .0002)); Tn, S, N = kit.frames(C, out); b = hd.Buf(); w0 = (.0085, .0110, .0125, .0130, .0130, .0125, .0115, .0100)[k]; fl = k > 5
        w = lambda t: w0*(.62+.55*np.sin(pi*np.clip(t*.92+.06, 0, 1)))*(np.maximum(1-np.clip((t-.62)/.38, 0, 1)**2, 0)**.7 if fl else 1-.25*step(.8, 1, t))+.0006
        h = lambda x, t, s: .0030*(1-np.abs(s))**1.3-.0011*np.exp(-((np.abs(s)-.52)/.13)**2)*step(.04, .15, t)*step(1, .85, t)+.0014*np.sin(9*t+k)*0
        kit.sheet(b, C, S, N, w, h, lambda s, t: .0062*(1-np.abs(s)**2.2)**.55+.0010, 'bone2', 19); q = hd.Buf()
        for t in (.05, .16, .52): i = int(t*(len(C)-1)); hd._cyl(q, hd.frame(C[i]+N[i]*.0050, N[i]), .0030, .0024, 'bronze', 12)
        if not fl:
            e = C[-1]; st = V((.016, stern(e[2]+.004)+.006, e[2]+.006)); d = _nrm(st-e); ln = np.linalg.norm(st-e); hd._cyl(b, hd.frame(e-d*.012, d), .0072, .018, 'mech', 20); hd._cyl(b, hd.frame(e, d), .0042, ln, 'blade', 16); hd._ring(b, hd.frame(e-d*.004, d), .0084, .006, .004, 'bronze', 20)
        L.append(b.make(f'body_rib{k}', 'Chest', 40)); D.append(q.make(f'body_ribpins{k}', 'Chest', 40)); kit.wz(L[-1], ROWS); 
    kit.det(D); return kit.mirror(L+D)
def stern(z): return float(np.interp(z, (1.44, 1.52, 1.62, 1.70, 1.765, 1.80), (-.112, -.122, -.122, -.110, -.088, -.070)))-.004
def sternum():
    """breastbone: a long keeled dagger with a caged lamp, clavicle bars, collar ring"""
    Zs = np.linspace(1.800, 1.435, 9); W = np.interp(Zs, (1.435, 1.50, 1.60, 1.66, 1.74, 1.80), (.004, .016, .026, .030, .034, .044)); P = [[(-w, stern(z)+.010, z), (-w*.55, stern(z)+.002, z), (0, stern(z), z), (w*.55, stern(z)+.002, z), (w, stern(z)+.010, z)] for z, w in zip(Zs, W)]
    F = hd.patch(hd.net(P, (0, .1, 1.62)), None, relief=[hd.flute([(.5, .02), (.5, .30)], .020, .0050), hd.flute([(.5, .60), (.5, .98)], .018, .0060), hd.flute([(.16, .05), (.24, .5), (.40, .95)], .008, .0016, 'groove'), hd.flute([(.84, .05), (.76, .5), (.60, .95)], .008, .0016, 'groove')])
    L = [hd.plate('body_sternum', F, 'Chest', 'bone2', th=.0060, rim='step', rim_r=.0016, rim_mat='bronze', corner=.003, res=.0017)]
    z = 1.625; y = stern(z); M = hd.frame((0, y-.004, z), (0, -1, 0)); b = hd.Buf(); hd._lathe(b, [(.0300, -.006), (.0300, .002), (.0285, .004), (.0245, .004), (.0235, .002), (.0215, .002), (.0205, .0075), (.0185, .0090), (.0165, .0085), (.0155, .003), (0, .003)], M, 'black2', 48); hd._ring(b, M, .0312, .0270, .0045, 'bronze', 48, z0=-.001)
    for a in range(0, 360, 60): hd._cyl(b, M@Matrix.Rotation(radians(a+30), 4, 'Z')@T((.0265, 0, .003)), .0017, .0020, 'mech', 10)
    for a in (45, 135, 225, 315): t = np.linspace(0, 1, 14); R = np.array(M@Matrix.Rotation(radians(a), 4, 'Z')); q = np.stack([.0225-.0180*t, 0*t, .007+.0085*np.sin(pi*t*.62)], -1)@R[:3, :3].T+R[:3, 3]; hd._sweep(b, q, hd._circle(1, 8), 'bone2', None, .0022*(1-.35*t))
    L.append(b.make('body_cage', 'Chest', 35)); b = hd.Buf(); hd._lathe(b, [(.0120, .0030), (.0118, .0060), (.0080, .0095), (0, .0110)], M, 'glow', 24); L.append(b.make('body_gem', 'Core', 40))
    b = hd.Buf()                                              # clavicles: sabre bars to the shoulders
    t = np.linspace(0, 1, 40); C = kit.smooth([(.020, stern(1.785)+.012, 1.795), (.075, -.052, 1.822), (.135, -.030, 1.832), (.195, -.004, 1.815)], 40); Tn, S, N = kit.frames(C, (0, -.75, .65)); kit.sheet(b, C, S, N, lambda t: .0115*(1-.30*np.sin(pi*t)), lambda x, t, s: .003*(1-np.abs(s)), lambda s, t: .0110*(1-np.abs(s)**2.4)**.6+.001, 'bone2', 15)
    for i in (4, 35): hd._cyl(b, hd.frame(C[i]+N[i]*.006, N[i]), .0046, .0030, 'bronze', 16)
    o = b.make('body_clavicle', 'Chest', 40); c = kit.verts(o); w = step(.09, .16, c[:, 0]); kit.put(o, {'Chest': 1-w, 'Shoulder_L': w}); L += kit.mirror([o])
    S = hd.wrap('torso', .010, 4)                              # shoulder blades, seen through the cape and from the sides
    F = hd.patch(S, hd.sides([(122, 1.770), (140, 1.785), (158, 1.780)], [(158, 1.780), (160, 1.70), (152, 1.60)], [(118, 1.660), (135, 1.615), (152, 1.60)], [(122, 1.770), (114, 1.72), (118, 1.660)]), relief=[hd.flute([(.05, .25), (.5, .32), (.98, .20)], .026, .0070)]); L += kit.mirror([hd.plate('body_scapula', F, 'Chest', 'bone2', th=.005, rim_r=.0030, corner=.012, res=.0028)])
    return L
def guts():
    """what glimmers between the ribs: two bellows, hoses to the pelvis, a machined diaphragm; four soft rods brace the open waist"""
    L = []; b = hd.Buf()
    for s in (-1, 1):
        L.append(hd.bellows(f'body_lung{s}', [(s*.062, -.066, 1.735), (s*.088, -.070, 1.66), (s*.080, -.072, 1.57), (s*.052, -.062, 1.50)], .024, 'Chest', 'rubber', .0115, .20, 22)); L.append(hd.tube(f'body_hose{s}', [(s*.030, -.070, 1.76), (s*.034, -.090, 1.66), (s*.040, -.086, 1.55), (s*.032, -.040, 1.46), (s*.044, .000, 1.36), (s*.060, -.010, 1.245)], .0072, 'Chest', 'rubber', 12))
        for k, (x, y, x2, y2) in enumerate(((.052, -.052, .070, -.046), (.074, .020, .090, .028))):
            a, e = V((s*x, y, 1.500)), V((s*x2, y2, 1.225)); o = hd.tube(f'body_rod{s}{k}', [a, (a+e)/2, e], [.0052]*30+[.0052]*20, 'Spine', 'blade', 14, step_=.006); q = hd.tube(f'body_rodsleeve{s}{k}', [a+(e-a)*.42, a+(e-a)*.7, e], [.0088, .0092, .0092, .0092, .0098], 'Spine', 'mech', 16, step_=.004); L += [o, q]
    S = hd.loft([(1.462, .050, .044, 0, -.022), (1.480, .076, .062, 0, -.008), (1.505, .092, .074), (1.530, .094, .074)]); F = hd.patch(S, hd.box(-178, 178, 1.530, 1.466), relief=[lambda u, v, P: .0030*np.abs(np.sin(u*pi*12))**.6]); L.append(hd.plate('body_diaphragm', F, 'Chest', 'black2', th=.004, rim_r=.0030, rim_mat='bronze', edges='tb', corner=0, res=.0030))
    [kit.wz(x, ROWS) for x in L]; return L
def pelvis():
    """two iliac wings like forged shovels, a keeled front plate, a tail lame; the belt lies on them"""
    S = hd.loft([(1.050, .082, .074), (1.085, .110, .092), (1.130, .130, .104), (1.180, .138, .106), (1.225, .140, .102), (1.262, .148, .104)]); L = []
    O = hd.sides([(24, 1.205), (50, 1.243), (88, 1.262), (130, 1.250), (164, 1.222)], [(164, 1.222), (166, 1.17), (160, 1.115)], [(44, 1.110), (84, 1.075), (124, 1.080), (160, 1.115)], [(24, 1.205), (27, 1.155), (44, 1.110)])
    hv = (.40, .62, .56, .76); F = hd.patch(S, O, relief=[hd.flute([(.03, .20), (.30, .16), (.65, .12), (.97, .18)], .022, .0050, 'round'), hd.flute([(.22, .95), (.27, .55), (.22, .25)], .022, .0050), hd.flute([(.78, .95), (.74, .55), (.80, .25)], .022, .0050)])
    q = [hd.plate('body_ilium', F, 'Hips', 'bone2', th=.0050, rim_r=.0036, corner=.016, res=.0026, holes=[hv]), hd.vent('body_iliumvent', F, hv, 'Hips', 5, 'black2', .010, .005)]; q += kit.det(hd.rivets('body_iliumriv', F, [(.10, .42), (.90, .42), (.5, .42), (.33, .88), (.68, .88)], 'Hips', .0034), hd.seam('body_iliumseam', F, [(.36, .92), (.34, .5), (.52, .36), (.68, .5), (.66, .92)], 'Hips', .0014, 'bone2')); L += kit.mirror(q)
    # front: long keeled dagger plate, two lames above it
    for k, (zt, zb, w, off, tip) in enumerate(((1.190, 1.120, 26, .004, .018), (1.150, 1.070, 24, .009, .022))):
        F = hd.patch(S.lift(off), hd.box(-w, w, zt, zb, bot=lambda e, tip=tip: -tip*(1-abs(e))), keel=.008, keel_w=.7); L.append(hd.plate(f'body_pubis{k}', F, 'Hips', 'black', th=.004, rim_r=.0026, rim_mat='bronze', edges='b', corner=.004, res=.0022))
    Z = np.linspace(1.120, .800, 8); W = np.interp(Z, (.80, .86, .98, 1.12), (.003, .026, .037, .032)); yy = lambda z: float(np.interp(z, (.80, 1.0, 1.12), (-.132, -.128, -.112))); P = [[(-w, yy(z)+.012, z), (-w*.5, yy(z)+.002, z), (0, yy(z)-.003, z), (w*.5, yy(z)+.002, z), (w, yy(z)+.012, z)] for z, w in zip(Z, W)]
    F = hd.patch(hd.net(P, (0, .2, .96)), None, relief=[hd.flute([(.5, .04), (.5, .97)], .016, .0060), hd.flute([(.17, .08), (.17, .5), (.42, .93)], .010, .0024, 'groove'), hd.flute([(.83, .08), (.83, .5), (.58, .93)], .010, .0024, 'groove')]); L.append(hd.plate('body_tasset', F, 'TassetF', 'black', th=.0048, rim_r=.0030, rim_mat='bronze', corner=.003, res=.0020)); L += kit.det(hd.rivets('body_tassetriv', F, [(.30, .07), (.70, .07)], 'TassetF', .0034))
    F = hd.patch(S.lift(.004), hd.box(158, 202, 1.200, 1.085, bot=lambda e: -.03*(1-abs(e))), keel=.010, keel_w=.6); L.append(hd.plate('body_sacrum', F, 'Hips', 'black', th=.0045, rim_r=.0028, rim_mat='bronze', edges='blr', corner=.006, res=.0026)); return L
def chain(b, P, r=.0062, wire=.0016, mat='mech'):
    """real links along a line"""
    P = V(P); d = kit.smooth(P, 400); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]); pit = r*1.55; n = int(L[-1]/pit); a = np.linspace(0, 2*pi, 17)[:-1]; T0 = _nrm(np.gradient(d, axis=0)); up = V((.3, -1, .2))
    for i in range(n):
        s = (i+.5)*L[-1]/n; p, t = [np.array([np.interp(s, L, X[:, k]) for k in range(3)]) for X in (d, T0)]; t = t/np.linalg.norm(t); x = _nrm(np.cross(t, up)); y = np.cross(t, x); c, s_ = (x+y, y-x) if i % 2 else (x-y, x+y); c = c/np.linalg.norm(c); nn = np.cross(t, c)
        R = p+t*(np.cos(a)*r*1.12)[:, None]+c*(np.sin(a)*r*.62)[:, None]; tt = _nrm(np.roll(R, -1, 0)-np.roll(R, 1, 0)); o = np.cross(tt, nn); q = np.linspace(0, 2*pi, 7)[:-1]; G = R[None]+wire*(np.cos(q)[:, None, None]*o[None]+np.sin(q)[:, None, None]*nn); G = np.concatenate([G, G[:1]]); b.grid(G, mat, loop_u=True, flip=True)
def relic(b, M, h, r, mat='black2', lamp=True):
    """small reliquary capsule: caged glass vial between two turned caps. M: origin at the ring, Z up"""
    p = [(0, -h), (r*.30, -h), (r*.42, -h+r*.25), (r*.34, -h+r*.5), (r*.80, -h+r*.95), (r, -h+r*1.2), (r, -h+r*1.7), (r*.80, -h+r*1.85), (r*.66, -h+r*1.9)]; q = [(r*.66, -r*2.0), (r*.82, -r*1.95), (r, -r*1.75), (r, -r*1.2), (r*.78, -r*.9), (r*.38, -r*.55), (r*.30, -r*.1), (0, 0)]
    hd._lathe(b, p, M, mat, 28); hd._lathe(b, q, M, mat, 28); hd._lathe(b, [(r*.60, -h+r*1.7), (r*.60, -r*1.9)], M, 'dark', 20)
    if lamp: hd._cyl(b, M@T((0, 0, -h+r*1.9)), r*.20, h-r*3.9, 'glow', 10)
    for a in np.linspace(0, 2*pi, 6, endpoint=False): hd._cyl(b, M@T((r*.80*cos(a), r*.80*sin(a), -h+r*1.6)), r*.12, h-r*3.2, 'bronze', 8)
    for z in (-r*1.45, -h+r*1.45): hd._ring(b, M@T((0, 0, z)), r*1.10, r*.8, r*.22, 'bronze', 28)
    a = np.linspace(0, 2*pi, 21)[:-1]; R = V(M.translation)+np.stack([r*.42*np.cos(a), 0*a, r*.42*np.sin(a)], -1)@np.array(M)[:3, :3].T; R = np.concatenate([R, R[:2]]); hd._sweep(b, R, hd._circle(r*.10, 6), 'mech', caps=False)
def belt():
    S = hd.loft([(1.09, .148, .114), (1.13, .1500, .1180), (1.18, .1520, .1190), (1.23, .156, .117)]); F = hd.patch(S, hd.box(-179, 179, 1.215, 1.105, top=lambda e: .012*cos(pi*e)-.006, bot=lambda e: .012*cos(pi*e)-.006)); L = []
    L.append(hd.strap('body_belt', F, [(.0, .30), (.25, .16), (.40, .30), (.5, .52), (.60, .30), (.75, .16), (1., .30)], 'Hips', .034, .0042, .5, 0)); L.append(hd.strap('body_belt2', F, [(.0, .62), (.22, .70), (.40, .92), (.5, .98), (.62, .72), (.80, .52), (1., .62)], 'Hips', .020, .0036, .60, 6, lift=.0035))
    b = hd.Buf(); r = lambda u, v, l=.010: V(F(np.array([u]), np.array([v]))[0]+F.n(np.array([u]), np.array([v]))[0]*l)
    for (u0, v0), (u1, v1), sag in (((.41, .62), (.27, .55), .085), ((.27, .55), (.12, .50), .10), ((.59, .62), (.73, .55), .070), ((.73, .55), (.90, .50), .11), ((.41, .62), (.12, .5), .16)):
        a, e = r(u0, v0), r(u1, v1); u = np.linspace(0, 1, 9); P = [r(u0+(u1-u0)*t, .55, .012+.016*sin(pi*t)) for t in u]; P = [V((p[0], p[1], (a[2]+(e[2]-a[2])*t)-sag*4*t*(1-t))) for p, t in zip(P, u)]; chain(b, P)
    for u, v in ((.41, .62), (.59, .62), (.27, .55), (.73, .55), (.12, .5), (.90, .5)): M = hd.frame(r(u, v, .004), F.n(np.array([u]), np.array([v]))[0]); hd._cyl(b, M, .0095, .006, 'black2', 24); hd._ring(b, M, .0112, .008, .004, 'bronze', 24)
    L.append(b.make('body_chains', 'Hips', 50))
    for s, items in ((1, ((.112, -.092, 1.080, .105, .0145, 1), (.146, -.056, 1.090, .075, .0115, 0), (.080, -.112, 1.095, .062, .0095, 0))), (-1, ((-.118, -.088, 1.080, .085, .0125, 1), (-.150, -.046, 1.085, .110, .0130, 0)))):
        b = hd.Buf()
        for x, y, z, h, rr, lamp in items: chain(b, [(x*.96, y*.96, z+.050), (x, y-.008, z+.025), (x, y-.010, z)], .0048, .0013); relic(b, hd.frame((x, y-.010, z), (0, 0, 1)), h, rr, lamp=bool(lamp))
        L.append(b.make('body_relics'+('L' if s > 0 else 'R'), 'Relic_L' if s > 0 else 'Relic_R', 40))
    return L
def build():
    hd.part('body'); return [skin()]+spine()+ribs()+sternum()+guts()+pelvis()+belt()
