"""Head: a low, wide dome sunk into the collar; one slit with three small lenses; jaw block with breather hoses."""
from kit import *
CYH = -.030; AX = dict(a=(0, CYH, 0), b=(0, CYH, 1)); B = 'Head'
def build():
    s = Set('head'); D = hull([(1.735, .112, .120, .122, .125, .125), (1.775, .142, .148, .150, .150, .150), (1.815, .160, .168, .168, .165, .160), (1.850, .162, .171, .174, .170, .162), (1.900, .158, .168, .172, .168, .160), (1.942, .122, .135, .140, .138, .135), (1.968, .070, .078, .085, .085, .085), (1.978, .030, .032, .034, .034, .034), (1.980, .004, .004, .004, .004, .004)], (0, 38, 90, 142, 180), p=20, soft=.006, **AX); W = 180
    vz = lambda z: (1.9795-z)/(1.9795-1.868); front = lambda u: np.clip(1-np.abs(u-.5)/.16, 0, 1); q3 = lambda x: x*x*(3-2*x)
    s.add(hd.shell('head_core', D.lift(-.026), B, 'dark', (0, 360), (1.74, 1.975), res=.006))
    # crown: cast dome with a raised centre band, two sunken side fields and a heavy brow lip
    crest = lambda u, v, P: .009*(1-step(.030, .036, np.abs(P[..., 0])))*step(1.880, 1.892, P[..., 2])
    brow = lambda u, v, P: .024*step(.55, .90, v)*np.clip((1-np.abs(u-.5)/.27)*2.2, 0, 1)
    ribs = lambda u, v, P: .0055*np.exp(-((np.abs(P[..., 0])-.082)/.010)**2)*step(1.89, 1.905, P[..., 2])
    F = s.pl('dome', D.lift(.004), box(-W, W, 1.9795, 1.868, bot=lambda e: -.030*q3(min(1, max(0, (abs(e)-.42)/.16)))), B, 'olive', [crest, brow, ribs], th=.013, rim='roll', rim_r=.0058, edges='b', corner=0, res=.0030, bolts=[(.5+k*x, y) for k in (1, -1) for x, y in ((.15, .72), (.235, .70), (.33, .70), (.42, .70))], br=.0062)
    s.weld('dome', F, [[(.5+k*x, .80) for x in np.linspace(.27, .485, 8)] for k in (1, -1)], B, .0030)
    s.add(hd.bolts('head_crest_hexs', F, [(.5, .56), (.5, .80)], B, .0070, lift=.009))
    # jaw: thick lower mask, stepped, with a prow and breather slots
    prow = lambda u, v, P: .020*np.clip(1-np.abs(u-.5)/.17, 0, 1)**.8*step(0, .25, v)
    J = s.pl('jaw', D.lift(.004), box(-112, 112, 1.836, 1.742, top=lambda e: .010*q3(min(1, max(0, (abs(e)-.56)/.2))), bot=lambda e: .026*abs(e)**2), B, 'gun', [prow, pan(.30, .43, .34, .82, -.006, .02, .02, .3), pan(.57, .70, .34, .82, -.006, .02, .02, .3), tier(.16, .005, .05)], th=.014, rim_r=.0045, edges='tb', corner=.012, res=.0030, bolts=[(.06, .5), (.94, .5), (.22, .30), (.78, .30)], br=.0065)
    s.add(hd.seam('head_breath_seam', J, [[(.5+k*(.095+.032*i), .42), (.5+k*(.090+.032*i), .76)] for i in range(4) for k in (1, -1)], B, .0060, 'gun', lift=-.002))
    # slit: dark machined trough, two rails, three lenses
    S = D.lift(-.010); b = hd.Buf(); A = np.linspace(-78, 78, 110); zc = 1.853; P = lambda z, d: S(A, np.full(110, z))+S.n(A, np.full(110, z))*d; b.grid(np.stack([P(z, d) for z, d in ((1.880, .006), (1.873, -.012), (1.833, -.012), (1.826, .006))]), 'dark', flip=True)
    pr = lambda w, h, c=.0010: [(-w, -h), (-w, h-c), (-w+c, h), (w-c, h), (w, h-c), (w, -h)][::-1]; N = S.n(A, np.full(110, zc))
    for z in (1.8395, 1.8665): hd._sweep(b, P(z, -.002), pr(.0028, .0075), 'gun2', N)
    s.add(b.make('head_slit', B, 35)); g = hd.Buf(); h = hd.Buf()
    for a, r in ((-25, .0078), (0, .0100), (25, .0078)):
        M = D.lift(.004 if a else .010).frame(a, zc, 0, -.006); hd._lathe(h, [(r*1.62, -.02), (r*1.62, .001), (r*1.50, .0035), (r*1.22, .0035), (r*1.12, .0010), (r*1.08, -.003), (r*1.0, -.006)], M, 'steel2', 40); x = np.linspace(0, pi/2, 9); hd._lathe(g, [(r*1.09*cos(t), -.0045+r*.42*sin(t)) for t in x[:-1]]+[(0, -.0045+r*.42)], M, 'glow', 32)
        for t in np.linspace(0, 2*pi, 6, endpoint=False): hd._cyl(h, M@T((r*1.37*cos(t), r*1.37*sin(t), .003)), r*.085, .0016, 'bronze', 8)
    s.add(h.make('head_bezels', B, 35), g.make('head_lens', B, 60))
    # cheek drums (jaw hinge) and hoses into the collar
    q = Set('head'); M = D.lift(.008).frame(93, 1.838, 0, -.004); q.add(hd.joint('head_hinge', M, .034, .030, B, 'gun'))
    # rear guard plate over the neck
    s.add(hd.mirror(q.L)); s.pl('nape', D.lift(.010), box(118, 242, 1.858, 1.775, top=lambda e: -.02*abs(e)*0), B, 'olive2', [pan(.12, .88, .25, .85, .005, .04, .06, .4)], th=.010, bolts=[(.08, .5), (.92, .5)], br=.006, res=.004); return s.L
