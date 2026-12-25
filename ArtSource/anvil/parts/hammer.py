"""The hammer: machined haft, a block of a head with a white-hot face, a small thruster at the back. Bind: haft along Y in the right fist, face up."""
from kit import *
O = V((-HANDT[0], HANDT[1], HANDT[2])); AX, ST, SI = V((0, -1, 0)), V((0, 0, 1)), V((1, 0, 0))        # along the haft to the head, strike, side
P = lambda a, s=0., w=0.: O+AX*a+ST*s+SI*w; B = 'Hammer'
def build():
    s = Set('hammer'); M = frame(P(0), AX, ST); G = GR-.0004
    # haft: wound grip zones, machined collars, a ribbed pommel
    for n, z0, z1 in (('gripa', -.17, .17), ('gripb', -.39, -.21)):
        z = np.arange(z0, z1, .0016); s.add(hd.lathe(f'hammer_{n}', [(0, z0), *[(G-.0022*abs(sin(pi*x/.013))**6, x) for x in z], (0, z1)], M, B, 'leather', 40))
    s.add(hd.lathe('hammer_haft', [(0, .165), (G*.98, .165), (G*1.18, .172), (G*1.18, .196), (G*.95, .204), (G*.95, .30), (G*1.10, .306), (G*1.10, .318), (G*.95, .324), (G*.95, .47), (G*1.25, .482), (G*1.25, .505), (G*1.45, .520), (G*1.45, .60), (G*1.75, .625), (G*1.75, .72), (0, .72)], M, B, 'gun', 48))
    s.add(hd.lathe('hammer_midcollar', [(0, -.215), (G*1.15, -.215), (G*1.22, -.209), (G*1.22, -.196), (G*1.05, -.193), (G*1.05, -.187), (G*1.22, -.184), (G*1.22, -.171), (G*1.15, -.165), (0, -.165)], M, B, 'steel2', 48))
    s.add(hd.lathe('hammer_pommel', [(0, -HB-.075), (.020, -HB-.075), (.030, -HB-.066), (.046, -HB-.046), (.050, -HB-.030), (.050, -HB+.012), (.044, -HB+.020), (.044, -HB+.030), (.050, -HB+.036), (.050, -HB+.052), (.034, -HB+.070), (.030, -HB+.082), (0, -HB+.082)], M, B, 'gun', 8))
    for k in (1, -1): s.add(hd.tube(f'hammer_line{k}', [P(.20, k*.012, k*.034), P(.30, k*.014, k*.040), P(.42, k*.014, k*.040), P(.50, k*.02, k*.050), P(.62, k*.03, k*.064), P(.68, k*.05, k*.075)], .0075, B, 'rubber', 14)); s.add(hd.block(f'hammer_clamp{k}', (.075, .028, .030), frame(P(.312, 0, k*.022), SI*k, ST), B, 'steel2', .006, (.8, .9)))
    # head: a forged block, waisted in the middle, flaring to the face. angle 0 = towards the pommel's opposite end (AX), 90 = side
    c = P(HA); an = (0, 45, 90, 135, 180); S = hull([(-.200, .078, .092, .074, .092, .078), (-.170, .108, .124, .100, .124, .108), (-.085, .112, .128, .104, .128, .112), (-.060, .098, .112, .090, .112, .098), (.035, .098, .112, .090, .112, .098), (.070, .130, .150, .122, .150, .130), (.105, .142, .168, .134, .168, .142), (.205, .148, .176, .140, .176, .148), (.225, .140, .166, .132, .166, .140), (.232, .110, .130, .102, .130, .110)], an, a=tuple(c), b=tuple(c+ST), front=tuple(AX), p=30, soft=.0045)
    face = [pan(.045+.25*i, .205+.25*i, .60, .86, -.010, .012, .02, .4) for i in range(4)]
    F = s.pl('head', S, box(-180, 180, -.199, .228), B, 'gun', face+[lambda u, v, Q: .004*step(.0, .004, np.abs(v-.905)-.006)], th=.016, edges='', corner=0, res=.0036, cuts=dict(v=[.075, .575]))
    s.add(hd.shell('hammer_core', S.lift(-.02), B, 'dark', (0, 360), (-.19, .19), res=.012))
    s.F = F
    for i in range(4):          # cheek straps: bolted armour over the waist, one per side
        u0 = i*90-180+45; Q = s.pl(f'strap{i}', S.lift(.005), box(u0+14, u0+76, .150, -.150), B, 'olive' if i % 2 == 0 else 'olive2', [pan(.18, .82, .08, .92, .008, .04, .08, 1.6)], th=.016, rim_r=.0060, corner=.016, res=.0036, bolts=[(.5, .13), (.5, .87)], br=.0095); s.weld(f'strap{i}', Q, [[(.10, .5), (.10, .72)], [(.90, .5), (.90, .72)]], B, .0032)
    # eye: the socket the haft goes through, front cap with a hex nut
    s.add(hd.lathe('hammer_socket', [(0, .60), (.060, .60), (.072, .612), (.072, .672), (.064, .684), (.064, .72), (0, .72)], M, B, 'steel2', 8)); s.add(hd.lathe('hammer_nut', [(0, HA+.09), (.058, HA+.09), (.058, HA+.125), (.050, HA+.133), (.030, HA+.133), (.028, HA+.126), (0, HA+.126)], M, B, 'steel2', 6))
    # heated face: a separate slab in a deep steel frame, chequered like a forge hammer (bone Blade_R)
    fw, fs = .118, .110; Mf = frame(c+ST*.205, ST, AX); n = 90; X, Y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)); r = np.maximum(np.maximum(np.abs(X), np.abs(Y)), (np.abs(X)+np.abs(Y))/1.62); D = np.maximum(np.maximum(np.abs(X), np.abs(Y)), 1e-6); K = D/np.maximum(r, 1e-6)*1.; U, W = X*K*fw, Y*K*fs
    g = lambda x, L: np.abs(2*np.mod(x/L+.5, 1)-1); q = np.minimum(np.clip(g(U, fw/1.75)/.17, 0, 1), np.clip(g(W, fs/1.75)/.17, 0, 1)); Z = .030-.018*np.clip((D-.86)/.14, 0, 1)**2-.007*(1-q)+.006*(1-D**2); b = hd.Buf(); Pz = hd._xf(Mf, np.stack([U, W, Z], -1).reshape(-1, 3)).reshape(n, n, 3); b.grid(Pz, 'forge', np.stack([U, W], -1), flip=False)
    ed = np.concatenate([np.stack([U[0], W[0], Z[0]], -1)[:-1], np.stack([U[:, -1], W[:, -1], Z[:, -1]], -1)[:-1], np.stack([U[-1], W[-1], Z[-1]], -1)[:0:-1], np.stack([U[:, 0], W[:, 0], Z[:, 0]], -1)[:0:-1]]); lo = ed.copy(); lo[:, 2] = -.02; b.grid(np.stack([hd._xf(Mf, lo), hd._xf(Mf, ed)]), 'forge', np.stack([ed[:, :2], ed[:, :2]]), loop_u=True); s.add(b.make('hammer_blade', 'Blade_R', 40))
    X = np.array([hd._xf(Mf, V((x, y, .018))[None])[0] for x, y in zip(*[np.concatenate(z) for z in zip(*[(np.linspace(a[0], b_[0], 24, endpoint=False), np.linspace(a[1], b_[1], 24, endpoint=False)) for a, b_ in (lambda q: zip(q, q[1:]+q[:1]))([(x*(fw+.012), y*(fs+.012)) for x, y in ((.62, 1), (-.62, 1), (-1, .62), (-1, -.62), (-.62, -1), (.62, -1), (1, -.62), (1, .62))])])])]); s.add(ring('hammer_faceframe', X, np.repeat(ST[None], len(X), 0), B, lip(.022, .012, .004, .030), 'steel2', 1))
    # heat seams: thin glowing slots on the four cheeks, close behind the face
    for i in range(4):
        u = (i*90)/360; u = u if u > .02 else .0; b = hd.Buf(); Q0 = S.frame(i*90-180 if i else 180, .172, 0, 0)
        for k in (-1, 0, 1): hd._block(b, Q0@T((k*.030, 0, -.0075)), (.016, .046, .006), 'glow', .002)
        s.add(b.make(f'hammer_slot{i}', B, 35))
    # thruster: bell in a clamped housing, flame on the bone Blade_L
    Mt = frame(c-ST*.185, -ST, AX); s.add(hd.lathe('hammer_bell', [(.030, -.03), (.046, 0), (.050, .006), (.048, .012), (.052, .022), (.060, .034), (.064, .040), (.064, .046), (.058, .047), (.050, .034), (.038, .014), (.026, .0), (0, .0)], Mt, B, 'burnt', 56)); b = hd.Buf()
    for t in np.linspace(0, 2*pi, 8, endpoint=False): hd._block(b, Mt@Matrix.Rotation(t, 4, 'Z')@T((.066, 0, .012)), (.018, .014, .040), 'steel2', .004, (.7, .8))
    hd._ring(b, Mt, .074, .056, .014, 'gun', 48, z0=-.004); s.add(b.make('hammer_bellclamps', B, 35))
    for k in (1, -1): s.add(hd.bellows(f'hammer_fuel{k}', [P(HA-.095, -.02, k*.055), P(HA-.150, -.07, k*.070), P(HA-.150, -.145, k*.060), P(HA-.085, -.185, k*.040)], .013, B, 'rubber', .009, .22, 18))
    Mb = frame(c-ST*NOZ, -ST, AX); b = hd.Buf(); q = np.linspace(0, 1, 30); a = np.linspace(0, 2*pi, 28, endpoint=False)
    for r0, L, k in ((.050, .150, 1.), (.028, .10, .5)): rr = r0*(1-q)**.75*(1+.25*np.sin(q*pi)); X = np.stack([rr[:, None]*(1+.10*np.sin(5*a+q[:, None]*5))*np.cos(a), rr[:, None]*(1+.10*np.sin(5*a+q[:, None]*5))*np.sin(a), np.repeat((q*L-.012)[:, None], len(a), 1)], -1); b.grid(hd._xf(Mb, X.reshape(-1, 3)).reshape(X.shape), 'flame', np.stack([np.repeat(a[None]*.01, 30, 0), np.repeat(q[:, None], len(a), 1)], -1), loop_u=True)
    s.add(b.make('hammer_flame', 'Blade_L', 60)); return s.L
