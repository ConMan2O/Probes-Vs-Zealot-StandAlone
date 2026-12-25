"""The helm: fluted pointed skull, swept brim, sharp visor and bevor, cheek plates, neck lames, layered sensor behind the slit, comms blade.
bl.sh parts/helm.py preview [close|round]   -> out/helm*.png"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hd, numpy as np
from math import pi, radians, cos, sin
from mathutils import Matrix, Vector
B = 'Head'; CY = -.010; T = Matrix.Translation
AX = dict(a=(0, CY, 0), b=(0, CY, 1))
# blackened steel: only the edges catch light. The visor line: white-red core that falls off to deep red across the strip (UV x, metres)
hd.RECIPE['helm_steel'] = lambda N, co: hd._metal(N, co, '2f3237', 'b4bac2', .43, .70, 1., ('120d0a', .30))
hd.RECIPE['helm_steel2'] = lambda N, co: hd._metal(N, co, '202226', '8f959e', .46, .60, 1., ('0f0c0a', .30))
hd.RECIPE['helm_black'] = lambda N, co: hd._metal(N, co, '1a1c20', '9aa0a9', .37, .42, 1., ('0a0807', .30))      # faces that look straight into the light
hd.RECIPE['helm_bronze'] = lambda N, co: hd._metal(N, co, '4d3f33', 'a8917a', .44, .75, 1., ('1a120d', .5), .5)
GW = .0030
def _burn(N, co):
    x, _ = hd._uv(N, GW, 1.); d = N.m('ABSOLUTE', x); hot = N.ramp(d, .42, .08); halo = N.ramp(d, 1., .12); c = N.mix(hot, (1., .006, .002), (1., .075, .030)); n = N.ramp(N.noise(co, 45, 3, .6), .3, .7, .8, 1.1)
    return dict(color=(.05, .002, .001), metal=0., rough=.4, emis=c, power=N.mul(n, N.add(.05, N.add(N.mul(N.mul(halo, halo), .75), N.mul(hot, 3.2)))), height=0., dist=.0001)
hd.RECIPE['helm_burn'] = _burn

# ------------------------------------------------------------------ surfaces shared by all plates
SK = [(1.944, .1015, .1230), (1.972, .1010, .1220), (2.002, .0970, .1165), (2.030, .0870, .1040), (2.056, .0715, .0855), (2.080, .0530, .0630, 0, -.002), (2.102, .0355, .0420, 0, -.005), (2.123, .0205, .0240, 0, -.008), (2.142, .0100, .0115, 0, -.010), (2.158, .0042, .0048, 0, -.012), (2.167, .0018, .0020, 0, -.013)]
ROW = [(1.735, .0960, .1000), (1.775, .1035, .1110), (1.800, .1070, .1170), (1.840, .1085, .1220), (1.875, .1075, .1235), (1.905, .1040, .1205), (1.945, .0960, .1080)]
def skull(): return hd.loft(SK, **AX)
def smoothstep_table(pts, soft):
    """even periodic function of the angle through (deg, value), softened"""
    x = np.arange(-540, 541.); y = np.interp(np.abs((x+180) % 360-180), *zip(*pts)); k = np.exp(-.5*(np.arange(-60, 61)/soft)**2); k /= k.sum(); y = np.convolve(np.pad(y, 60, 'edge'), k, 'valid'); return lambda a: np.interp((np.asarray(a)+180) % 360-180, x, y)
wrapd = lambda a: np.abs((np.asarray(a, float)+180) % 360-180)
def brim():
    """S(angle, s): s 0 inside the skull, 1 at the edge. Hangs low over the temples, a beak over the brow, a tail at the back"""
    zo = smoothstep_table([(0, 1.899), (22, 1.909), (48, 1.909), (86, 1.886), (130, 1.882), (180, 1.870)], 9)
    def f(a, s):
        r = np.radians(a); d = wrapd(a); beak = np.maximum(0, 1-d/46)**2; tail = np.maximum(0, 1-(180-d)/60)**2; q = np.clip(s, -.2, 1.2)
        rx = .0955+(.1680-.0955)*q; ry = .1165+(.1600-.1165)*q; zz = zo(a)-.003*beak; z = 1.946+(zz-1.946)*(1-np.sign(1-q)*np.abs(1-q)**1.6)
        return np.stack([rx*np.sin(r), CY-(ry+beak*.022*q+tail*.012*q)*np.cos(r), z], -1)
    return hd.Surf(f, .4, .004, lambda a, s: hd.V((0, CY, 1.80))+0*a[..., None], (20, .5))
def face(prow=1.):
    """visor surface: rounded cheeks that run into a sharp prow"""
    L = hd.loft(ROW, **AX)
    def f(a, z): d = wrapd(a); k = prow*np.interp(z, [1.735, 1.80, 1.855, 1.90, 1.945], [.026, .026, .028, .021, .004])*np.maximum(0, 1-d/68)**1.7; P = L(a, z).copy(); P[..., 1] -= k; return P
    return hd.Surf(f, .4, .0008, lambda a, t: np.stack([0*a, 0*a+CY, t], -1), (20, 1.86))
z_low = lambda a: 1.8760+.0190*(wrapd(a)/60)**1.15
z_up = lambda a: 1.8858+.0185*(wrapd(a)/60)**1.1
z_mid = lambda a: (z_low(a)+z_up(a))/2

# ------------------------------------------------------------------ pieces
def _seam(n, F, p, b, w): return hd.seam(n, F, p, b, w, 'helm_steel')
def _plate(*a, **k): return hd.plate(*a, inner='helm_steel2', **k)
def _dark(objs):
    """tools with fixed metals (rivets, bolts, vents): swap in the blackened ones"""
    for o in objs:
        for i, m in enumerate(o.data.materials):
            if m['hd'] in ('steel', 'steel2', 'bronze'): o.data.materials[i] = hd.mat('helm_'+m['hd'])
    return objs
def make_skull():
    S = skull(); L = []; z0, z1 = 2.167, 1.944; N = 10
    def flutes(u, v, P):                                         # scalloped: sharp ridges, hollow flanks; dies out above the lower band
        a = (u-.5)*360; r = np.hypot(P[..., 0], P[..., 1]-CY); d = wrapd(a); c = np.abs(np.sin(np.radians(a*N/2))); front = np.exp(-(d/11)**2)+.6*np.exp(-((180-d)/11)**2)
        k = np.clip(r/.10, 0, 1)*hd.step(1.968, 2.006, P[..., 2]); return .0052*(1-c)**1.7*k*(1+.55*front)-.0012*k+.0042*np.maximum(0, 1-d/9)*np.clip(r/.05, 0, 1)*(1-hd.step(1.968, 2.006, P[..., 2]))
    F = hd.patch(S, hd.box(-180, 180, z0, z1), relief=[flutes]); vz = lambda z: (z0-z)/(z0-z1); ua = lambda a: .5+a/360
    L.append(_plate('helm_skull', F, B, 'helm_steel', th=.0042, rim='step', rim_r=.0013, edges='b', corner=0, res=.0021))
    L.append(hd.rib('helm_crest', F, [(.5, vz(2.164)), (.5, vz(2.125)), (.5, vz(2.080))], B, .0018, 'helm_bronze', flat=1., taper=.05, lift=.0004)); L.append(hd.rib('helm_crestb', F, [(.0001, vz(2.164)), (.0001, vz(2.06)), (.0001, vz(1.948))], B, .0034, 'helm_steel2', flat=.8, taper=.05, lift=.0004))
    # frontal: a second skin over the brow that rises to a point along the keel
    A = hd.Surf(lambda a, t: F(ua(a), vz(t)), .5, .001, lambda a, t: np.stack([0*a, 0*a+CY, t], -1), (20, 2.0)); t = [(7, 2.050), (20, 2.012), (44, 1.989), (80, 1.974)]
    O = hd.sides([(-a, z) for a, z in t[::-1]]+[(0, 2.100), (0, 2.100)]+t, [(80, 1.974), (86, 1.964), (90, 1.950)], [(-90, 1.950), (0, 1.950), (90, 1.950)], [(-80, 1.974), (-86, 1.964), (-90, 1.950)]); Q = hd.patch(A.lift(.0030), O)
    L.append(_plate('helm_frontal', Q, B, 'helm_black', th=.0036, rim='step', rim_r=.0015, rim_mat='helm_bronze', edges='tlr', corner=.003, res=.0021)); L.append(hd.rib('helm_frontal_crest', Q, [(.5, .04), (.5, .5), (.5, .97)], B, .0021, 'helm_bronze', flat=1., taper=.05, lift=.0003))
    # side panels, inset machined plates with a vent; the comms blade stands on the right one
    G = lambda a0, a1, zt, zb, d=.0030: hd.patch(hd.Surf(lambda a, t: F(ua(a), vz(t)), .5, .001, lambda a, t: np.stack([0*a, 0*a+CY, t], -1), (20, 2.0)).lift(d), hd.box(a0, a1, zt, zb, left=lambda e: 5*e, right=lambda e: -5*e*0-3*e))
    for s, n in ((1, 'l'), (-1, 'r')):
        Q = G(*((120, 154) if s > 0 else (-154, -120)), 2.010, 1.970); h = (.22, .78, .30, .72); L.append(_plate('helm_port_'+n, Q, B, 'helm_steel2', th=.0040, rim='step', rim_r=.0015, corner=.006, res=.0018, holes=[h])); L.append(hd.vent('helm_portvent_'+n, Q, h, B, 4, 'mech', .0050, .003)); L.append(hd.bolts('helm_portbolts_'+n, Q, [(.10, .16), (.90, .16), (.10, .84), (.90, .84)], B, .0017))
    return L, F, ua, vz
def make_brim():
    S = brim(); L = []; ua = lambda a: .5+a/360
    def rel(u, v, P): d = wrapd((u-.5)*360); return .0038*np.maximum(0, 1-d/8)**1.3*hd.step(.05, .25, v)
    F = hd.patch(S, hd.box(-180, 180, .0, 1.), relief=[rel]); cu = [ua(a) for a in (-150, -106, -62, 62, 106, 150)]
    L.append(_plate('helm_brim', F, B, 'helm_steel', th=.0042, rim_r=.0031, rim_mat='helm_bronze', edges='b', corner=0, res=.0022, cuts=dict(u=cu)))
    q = np.linspace(-179.9, 179.9, 61); L.append(hd.rib('helm_brim_line', F, [(ua(a), .80) for a in q], B, .0013, 'helm_steel2', taper=0)); L.append(hd.rib('helm_brim_keel', F, [(.5, .14), (.5, .5), (.5, .955)], B, .0018, 'helm_bronze', taper=.12))
    L.append(hd.rib('helm_brim_seam', F, [(.0001, .3), (.0001, .6), (.0001, .97)], B, .0034, 'helm_steel2', taper=.05)); return L
def make_face():
    S = face(); L = []; W = 80; ua = lambda a: .5+a/(2*W)
    # visor: slit edge on top, a V at the bottom
    zb = 1.7480; O = lambda u, v: (lambda a: np.stack([a, z_low(a)*(1-v)+(zb+.066*(np.abs(a)/W)**.83)*v], -1))((2*u-1)*W)
    def dish(u, v, P):                                           # two hollows beside the crease make the cheekbones
        d = np.abs(2*u-1)*W; return -.0036*np.exp(-((d-31)/13)**2)*np.exp(-((v-.62)/.32)**2)+.0024*np.exp(-((d-47)/8)**2)*hd.step(.0, .3, v)*(1-hd.step(.6, 1, v))
    F = hd.patch(S, O, relief=[dish]); L.append(_plate('helm_visor', F, B, 'helm_steel', th=.0042, rim='roll', rim_r=.0026, rim_mat='helm_bronze', corner=.006, res=.0019))
    L.append(_seam('helm_breath', F, [[(ua(s*a), v-.0*a) for a in np.linspace(17, b, 6)] for v, b in ((.250, 39), (.345, 36.5), (.440, 34), (.535, 31.5), (.630, 29)) for s in (1, -1)], B, .0023))
    L.append(hd.rib('helm_visor_crease', F, [(.5, .06), (.5, .5), (.5, .95)], B, .0016, 'helm_bronze', flat=1., taper=.06))
    L.append(_seam('helm_visor_seam', F, [[(.5+s*x, y) for x, y in ((.052, .10), (.052, .50), (.043, .78), (.0, .93), (.0, .93))] for s in (1, -1)], B, .0006))
    b = hd.Buf(); M = S.frame(0, z_mid(0), 0, .0006); hd._block(b, M, (.0078, .0240, .0072), 'helm_steel', .0018, (.55, .86)); hd._block(b, M@T((0, 0, .0036)), (.0016, .0170, .0014), 'helm_bronze', .0004); L.append(b.make('helm_nose', B, 35))      # nasal bar: the only break of the slit
    # bevor under it
    O2 = lambda u, v: (lambda a: np.stack([a, (1.797+.036*(np.abs(a)/86)**1.1)*(1-v)+(1.7680+.0500*(np.abs(a)/86)**1.15)*v], -1))((2*u-1)*86)
    F2 = hd.patch(S.lift(-.0084), O2); L.append(_plate('helm_bevor', F2, B, 'helm_steel2', th=.0032, rim_r=.0024, rim_mat='helm_bronze', edges='b', corner=.005, res=.0021))
    # brow plate between slit and brim
    O3 = lambda u, v: (lambda a: np.stack([a, 1.9250*(1-v)+z_up(a)*v], -1))((2*u-1)*W); F3 = hd.patch(S, O3); L.append(_plate('helm_brow', F3, B, 'helm_steel2', th=.0042, rim='roll', rim_r=.0022, rim_mat='helm_steel', edges='b', corner=.004, res=.0021))
    # cheek plates
    C = S.lift(.0085); O4 = hd.sides([(47, 1.8930), (58, 1.9040), (78, 1.9110), (100, 1.9130), (118, 1.9080)], [(118, 1.9080), (123, 1.880), (119, 1.845), (110, 1.8150)], [(75, 1.8125), (75, 1.8125), (95, 1.8120), (110, 1.8150)], [(47, 1.8930), (56, 1.8770), (66, 1.8460), (75, 1.8125)])
    K = hd.patch(C, O4, relief=[hd.flute([(.10, .16), (.34, .46), (.44, .90)], .020, .0030, 'ridge', .25)]); q = []
    hv = (.58, .82, .67, .83); q.append(_plate('helm_cheek', K, B, 'helm_steel', th=.0042, rim_r=.0026, rim_mat='helm_bronze', corner=.008, res=.0020, holes=[hv])); q.append(hd.vent('helm_cheekvent', K, hv, B, 5, 'mech', .0056, .0042, across='u'))
    q.append(_seam('helm_cheek_seam', K, [(.16, .13), (.44, .20), (.52, .50), (.53, .93)], B, .0010)); q.append(hd.rivets('helm_cheek_rivets', K, [(.24, .82), (.90, .90), (.92, .12)], B, .0026)); q.append(hd.bolts('helm_cheek_bolts', K, [(.53, .60), (.90, .56)], B, .0018))
    # pivot
    M = K.frame(.67, .365, 0, .0002); b = hd.Buf(); M = M@Matrix.Scale(.86, 4); hd._lathe(b, [(.0185, -.003), (.0185, .0020), (.0175, .0030), (.0150, .0030), (.0146, .0018), (.0128, .0018), (.0124, .0046), (.0112, .0058), (.0070, .0062), (.0066, .0050), (.0050, .0050), (.0048, .0078), (.0038, .0088), (0, .0088)], M, 'mech', 48); hd._ring(b, M, .0190, .0158, .0040, 'helm_bronze', 48, z0=0)
    for t in np.linspace(0, 2*pi, 8, endpoint=False): hd._cyl(b, M@T((.0137*cos(t), .0137*sin(t), .0012)), .0010, .0016, 'helm_steel2', 8)
    for t in (0, 60, 120): hd._block(b, M@Matrix.Rotation(radians(t), 4, 'Z')@T((0, 0, .0060)), (.0205, .0016, .0012), 'helm_steel2', .0004)
    q.append(b.make('helm_pivot', B, 35)); L += hd.mirror(q); return L
def make_neck():
    L = []; q = []
    for k, (zt, zb) in enumerate(((1.918, 1.886), (1.900, 1.858), (1.871, 1.833), (1.846, 1.818))):
        g = .0018*(k == 3); S = hd.loft([(z, x-g, y-g) for z, x, y in ((zb-.02, .1110, .1265), (zb, .1090, .1240), (zt, .1015, .1140), (zt+.02, .0980, .1105))], **AX); a = 109-1*k
        F = hd.patch(S, hd.box(a, 360-a, zt, zb, bot=lambda e: -.009*(1-abs(e))**1.0), keel=.0050, keel_w=.16); L.append(_plate(f'helm_neck{k}', F, B, 'helm_black', th=.0032, rim_r=.0021, rim_mat='helm_bronze', edges='b', corner=.004, res=.0022))
    S = hd.loft([(z, x-.0135, y-.0135) for z, x, y in ROW], **AX); L.append(hd.shell('helm_liner', S, B, 'rubber', (65, 295), (1.822, 1.918), res=.004)); L.append(hd.shell('helm_linerf', face().lift(-.0150), B, 'dark', (-64, 64), (1.816, 1.859), res=.004)); return L
def make_sensor():
    """behind the slit: dark trough, two machined rails, a segmented emitter and lens barrels"""
    b = hd.Buf(); S = face(.35).lift(-.0130); A = np.linspace(-62, 62, 90); P = lambda a, dz=0., d=0.: S(a, z_mid(a)+dz)+S.n(a, z_mid(a))*(d if np.isscalar(d) else np.asarray(d)[:, None]); N = S.n(A, z_mid(A))
    G = np.stack([P(A, z, d) for z, d in ((.020, .006), (.0165, .0), (.012, -.0035), (-.012, -.0035), (-.0165, .0), (-.024, .009))]); b.grid(G, 'dark', flip=True)
    pr = lambda w, h, c=.0006: [(-w, -h), (-w, h-c), (-w+c, h), (w-c, h), (w, h-c), (w, -h)][::-1]
    for z in (-.0080, .0080): hd._sweep(b, P(A, z, .0010), pr(.0021, .0030), 'mech', N)
    for z in (-.0050, .0050): hd._sweep(b, P(A, z, .0000), pr(.0006, .0022, .0002), 'helm_bronze', N)
    for a in np.arange(-57, 58, 3.):                               # cooling teeth above and below, lost in the dark
        for z in (-.0052, .0052): hd._block(b, S.frame(a, z_mid(a)+z, 0, .0008), (.0014, .0034, .0036), 'mech', .0003)
    for a, r in [(s*a, r) for s in (1, -1) for a, r in ((20, .0056), (34, .0046))]:
        M = S.frame(a, z_mid(a), 0, -.0020); hd._lathe(b, [(r, -.003), (r, .0044), (r*.94, .0050), (r*.84, .0050), (r*.80, .0042), (r*.70, .0024), (r*.42, .0030), (0, .0036)], M, 'helm_steel2', 36)
    A = np.linspace(-60, 60, 140); k = np.array([-1, -.72, -.45, -.2, 0, .2, .45, .72, 1])*GW; fade = 1-.55*np.clip((np.abs(A)-34)/26, 0, 1)**1.5     # the burning line narrows to the temples
    G = np.stack([P(A, x*fade, .0036-abs(x)*.25) for x in k]); b.grid(G, 'helm_burn', np.stack([np.repeat(k[:, None], len(A), 1), np.repeat(A[None]*.0021, len(k), 0)], -1), flip=True)
    return [b.make('helm_sensor', B, 35)]
def make_comms(F, ua, vz):
    """short blade antenna on the right side; follows the skull backwards"""
    b = hd.Buf(); g = lambda a, z, d: Vector(F.frame(ua(a), vz(z), 0, d).translation); M = F.frame(ua(-93), vz(1.974), 0, .0020); hd._block(b, M, (.0150, .0170, .0056), 'helm_steel2', .0012, (.8, .82)); hd._cyl(b, M@T((0, -.0050, .0022)), .0014, .0016, 'helm_bronze', 10)
    c = hd.curve([g(-93, 1.974, .0050), g(-99, 1.996, .0055), g(-107, 2.018, .0060), g(-117, 2.040, .0070)]); q = np.linspace(0, 1, 32); C = []; Pq = c(q); D = hd._nrm(np.gradient(Pq, axis=0)); n0 = np.array(M.col[2][:3])
    for t, p, d in zip(q, Pq, D):
        n = n0-d*(n0@d); n = n/np.linalg.norm(n); fw = np.cross(d, n); w = .0062*(1-t)**.6+.0007; th = .0015*(1-t*.6); C.append([p+fw*(w*x)+n*(th*y) for x, y in ((1, 0), (.5, .8), (-.2, 1), (-.8, .5), (-1, 0), (-.8, -.5), (-.2, -1), (.5, -.8))])
    C = np.array(C); C = C[:, ::-1] if np.cross(C[0, 2]-C[0, 0], C[0, 4]-C[0, 0])@D[0] < 0 else C; b.grid(C, 'helm_steel2', loop_u=True); b.add(np.concatenate([C[-1], C[-1].mean(0)[None]]), [[i, (i+1) % 8, 8, 8] for i in range(8)], 'helm_steel2'); return [b.make('helm_comms', B, 35)]
def build():
    hd.part('helm'); L, F, ua, vz = make_skull(); L += make_brim()+make_face()+make_neck()+make_sensor()+make_comms(F, ua, vz); return _dark(L)
if __name__ == '__main__' and 'preview' in sys.argv:
    c = (0, -.01, 1.965); J = {'': ([(c, 1.15, 0, 3), (c, 1.15, -32, 7), (c, 1.15, 62, 4)], 660), 'close': ([((0, -.12, 1.880), .62, 0, 2), ((.03, -.10, 1.880), .62, 38, 4)], 900), 'detail': ([((.13, .0, 1.862), .50, 74, 3), ((-.115, .03, 2.0), .62, -118, 10), ((0, -.10, 1.80), .60, 25, -24)], 640), 'round': ([(c, 1.15, 90, 3), (c, 1.15, 180, 6), (c, 1.15, -140, 15), (c, 1.15, -40, 45)], 500)}
    sys.path.insert(0, hd.HERE+'/parts'); hd.reset(); import undersuit; U = undersuit.cached(); import time; t = time.time(); O = build(); print('build s', round(time.time()-t, 1)); hd.stats(O); w = [k for k in J if k in sys.argv] or list(J)
    try: import breastplate; hd.part('breastplate'); N = breastplate.gorget(); U += N
    except Exception as e: N = []; print('no gorget', e)
    if 'check' in sys.argv:
        from mathutils.bvhtree import BVHTree; tr = lambda o: BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons]); hd.clearance(O); X = [(o, tr(o)) for o in O if o.name in ('helm_visor', 'helm_bevor', 'helm_cheek', 'helm_cheekvent', 'helm_neck0', 'helm_neck1', 'helm_neck2', 'helm_neck3', 'helm_liner', 'helm_linerf', 'helm_brow', 'helm_brim', 'helm_skull', 'helm_sensor', 'helm_comms', 'helm_port_r', 'helm_port_l', 'helm_frontal')]; Y = [(o, tr(o)) for o in N]
        for o, t in X:
            for q, tq in Y+[z for z in X if z[0].name > o.name]:
                h = t.overlap(tq)
                if h: c = np.mean([o.data.polygons[i].center for i, _ in h], 0); print('HIT', o.name, q.name, len(h), np.round(c, 3))
    for k in w: hd.render('helm'+('_'+k if k else '')+'.png', U+O, J[k][0], J[k][1], int(J[k][1]*1.15), 48)
