"""Arms: hull-plate shoulders in three tiers, sleeves with machinery, square forearms with hydraulic rams, armoured fists round the haft."""
from kit import *
G = V(HANDT)
def shoulder(s):
    P = 'Pauldron_L'; a = (.440, .015, 1.955); b = (.560, .015, 1.45); ax = dict(a=a, b=b, soft=.007, p=24); an = (-30, 20, 90, 160, 210, 270)
    # one hull form, three plates cut from it, each stepping out from under the last. facets: front-in, front, outside, back, back-in, inside
    S = hull([(.0, .0006, .0006, .0006, .0006, .0006, .0006), (.012, .085, .10, .085, .10, .085, .075), (.060, .170, .195, .165, .195, .170, .145), (.150, .218, .248, .205, .248, .218, .190), (.265, .232, .268, .224, .268, .232, .200), (.42, .222, .258, .222, .258, .222, .190)], an, **ax)
    U = lambda u: .5+(u-.5)*284/360; c0 = lambda e: -.034*min(1, abs(e)/.78)**2-.090*step(.76, .94, abs(e))
    F = s.pl('shell1', S.lift(.018), box(-90, 270, .0004, .208, bot=c0), P, 'olive', [pan(U(.27), U(.73), .30, .80, .012, .020, .05, .35), pan(U(.05), U(.22), .36, .84, -.008, .016, .03, .35), pan(U(.78), U(.95), .36, .84, -.008, .016, .03, .35), tier(.18, .006, .03)], th=.022, rim='step', rim_r=.0085, edges='b', corner=0, res=.0045,
             bolts=[(U(.055), .90), (U(.245), .90), (.5, .90), (U(.755), .90), (U(.945), .90)], br=.0105, cuts=dict(u=[U(.245), U(.755)]))
    s.weld('shell1', F, [[(U(u), .165) for u in np.linspace(.02, .98, 24)]], P, .0045); s.add(hd.rivets('arms_shell1_rivets', F, [(U(.31+.076*i), .855) for i in range(6)], P, .0050, 'gun', None))
    # lifting eye and handling rail on the crown: gives scale
    M = F.frame(.5, .245, 0, .002); s.add(hd.block('arms_eyebase', (.075, .050, .016), M, P, 'gun', .005)); b = hd.Buf(); X = np.array([(.024*cos(t), 0, .010+.026*sin(t)) for t in np.linspace(-.35, pi+.35, 30)]); hd._sweep(b, hd._xf(M, X), hd._circle(.0068, 14), 'steel', None); s.add(b.make('arms_eye', P, 50))
    F2 = s.pl('shell2', S.lift(.001), box(-40, 220, .168, .312, bot=lambda e: -.034*abs(e)**2), P, 'olive2', [tier(.42, .009, .06), pan(.36, .64, .50, .92, .008, .025, .04, .3)], th=.018, rim_r=.0075, edges='blr', corner=.028, res=.0048, bolts=[(.06, .72), (.22, .72), (.78, .72), (.94, .72)], br=.0095)
    F3 = s.pl('shell3', S.lift(-.017), box(-16, 196, .280, .405, bot=lambda e: -.030*abs(e)**2+.008*(1-abs(e))), 'PauldronLow_L', 'olive', [tier(.42, .008, .06)], th=.016, rim_r=.0070, edges='blr', corner=.026, res=.0048, bolts=[(.08, .74), (.36, .74), (.64, .74), (.92, .74)], br=.009, vents=[(.43, .57, .56, .80)], vn=3)
    # inner frame that carries the plates, and the joint under them
    s.add(hd.shell('arms_shoframe', S.lift(-.020), P, 'dark', (-50, 230), (.02, .25), res=.012)); s.add(hd.joint('arms_shoj', frame(V(SHO)+(0, -.095, 0), (0, -1, 0), (0, 0, 1)), .072, .05, 'UpperArm_L', 'gun'), hd.joint('arms_shojb', frame(V(SHO)+(0, .095, 0), (0, 1, 0), (0, 0, 1)), .072, .05, 'UpperArm_L', 'gun'))
    s.add(hd.lathe('arms_shoball', [(0, -.10), (.075, -.10), (.092, -.07), (.092, .07), (.075, .10), (0, .10)], frame(SHO, (0, 1, 0)), 'UpperArm_L', 'gun2', 48), hd.block('arms_shoarm', (.16, .13, .10), frame((.335, .02, 1.63), (0, 0, 1)), 'Shoulder_L', 'gun2', .02))
def upper(s):
    U = 'UpperArm_L'; s.add(sleeve('arms_sleeve', [tuple(V(SHO)+(.02, 0, -.05)), hd.lerp(SHO, ELB, .5), hd.lerp(SHO, ELB, .85), ELB, hd.lerp(ELB, WRI, .15), hd.lerp(ELB, WRI, .3)], [.074, .078, .072, .066, .072, .076], U, 'Forearm_L', ELB, V(WRI)-V(SHO), .045, .026, .16))
    S = hull([(.12, .080, .088, .092, .088, .080), (.20, .094, .102, .104, .102, .094), (.315, .090, .098, .100, .098, .090)], (0, 45, 90, 135, 180), a=SHO, b=ELB, p=22, soft=.006)
    s.pl('band', S.lift(.004), box(-40, 220, .150, .318, bot=lambda e: -.02*(1-abs(e)), top=lambda e: .01), U, 'olive2', [pan(.30, .70, .16, .84, .008, .02, .04, .35), tier(.7, .004, .05)], th=.013, rim_r=.0055, bolts=[(.10, .2), (.10, .8), (.90, .2), (.90, .8)], br=.0075, corner=.02)
    d = _nrm(V(ELB)-V(SHO)); f = _nrm(V(WRI)-V(ELB)); x = _nrm(np.cross(d, f)); x = x if x[0] > 0 else -x
    for k in (1, -1): c = V(ELB)+x*k*.078; s.add(hd.joint(f'arms_elbj{k}', frame(c, x*k, d), .056, .044, 'Forearm_L', 'gun'), hd.block(f'arms_elbup{k}', (.050, .150, .016), frame(c-d*.075-x*k*.010, x*k, np.cross(d, x*k)), U, 'gun2', .005, (.8, .95)))
    s.add(hd.piston('arms_bicep', tuple(V(SHO)+d*.15+V((-.03, -.098, 0))), tuple(V(ELB)+f*.115+V((-.03, -.072, 0))), (U, 'Forearm_L'), .017)); s.add(hd.cable('arms_loom', [tuple(V(SHO)+d*.12+V((-.05, .095, 0))), tuple(V(SHO)+d*.28+V((-.065, .098, 0))), tuple(V(ELB)+V((-.065, .070, -.02))), tuple(V(ELB)+f*.12+V((-.06, .072, 0)))], U, 5, .0068, .0115, (.12, .5, .9)))
    # elbow guard
    e = V(ELB); out = _nrm(d-f)*1.; S = hull([(-.03, .045, .045, .045, .045, .045), (.0, .082, .078, .075, .078, .082), (.045, .100, .092, .085, .092, .100), (.12, .108, .098, .090, .098, .108)], (0, 45, 90, 135, 180), a=tuple(e+out*.128), b=tuple(e), front=tuple(d), p=18, soft=.008)
    s.pl('elbow', S, box(-180, 180, -.028, .072), 'Forearm_L', 'olive', [pan(.02, .98, .30, .62, .007, .06, 0, .4)], th=.014, rim_r=.0065, edges='b', corner=0, res=.0042, bolts=[(.06, .78), (.94, .78), (.44, .78), (.56, .78)], br=.007)
    M = frame(e+out*.150, out, tuple(x)); s.add(hd.lathe('arms_elbowboss', [(0, -.020), (.044, -.020), (.050, -.012), (.050, .002), (.044, .008), (.030, .008), (.028, .002), (.020, .002), (.018, .012), (0, .012)], M, 'Forearm_L', 'gun', 6))
def fore(s):
    A = 'Forearm_L'; S = hull([(-.02, .070, .078, .080, .078, .070), (.035, .092, .100, .102, .100, .092), (.10, .118, .124, .122, .124, .118), (.20, .130, .138, .134, .138, .130), (.30, .132, .140, .136, .140, .132), (.345, .118, .126, .124, .126, .118), (.40, .100, .108, .106, .108, .100)], (0, 45, 90, 135, 180), a=ELB, b=WRI, p=24, soft=.006)
    s.add(hd.shell('arms_forecore', S.lift(-.020), A, 'dark', (0, 360), (.03, .385), res=.01))
    ch = lambda c, w: (lambda u, v, P: -.020*step(w, w*.62, np.abs(u-c))*step(.10, .18, v)*step(.90, .82, v)); F = s.pl('fore', S.lift(.002), box(-58, 172, .035, .352, top=lambda e: .010*e*e, bot=lambda e: .014*(1-abs(e))), A, 'olive', [ch(.42, .062), ch(.80, .062), pan(.05, .31, .14, .86, .009, .02, .04, .8), pan(.525, .695, .16, .84, .009, .02, .04, .8)], th=.018, rim_r=.0070, corner=.028, res=.0040, bolts=[(.075, .09), (.93, .09), (.075, .92), (.93, .92), (.18, .5), (.61, .5)], br=.0085)
    s.pl('forein', S.lift(-.006), box(178, 296, .055, .335), A, 'gun', [pan(.12, .88, .10, .90, -.007, .05, .06, .8)], th=.012, rim_r=.0055, vents=[(.28, .72, .22, .50)], vn=6, bolts=[(.5, .62), (.5, .84)], br=.0075, corner=.02)
    for u in (.42, .80):       # rams lie in their channels, the rods drive the wrist
        p = [F(u, v)+F.n(u, v)*d for v, d in ((.15, .012), (.93, .013))]; s.add(hd.piston(f'arms_ram{int(u*100)}', tuple(p[0]), tuple(p[1]+(p[1]-p[0])*.10), A, .0175, x=tuple(F(u+.02, .5)-F(u, .5)), stroke=.62))
        for v in (.24, .56): s.add(hd.block(f'arms_ramclamp{int(u*100)}{int(v*100)}', (.056, .020, .030), F.frame(u, v, 0, .010), A, 'gun', .006, (.72, .9)))
    s.weld('fore', F, [[(.345, v) for v in np.linspace(.12, .88, 14)], [(.505, v) for v in np.linspace(.12, .88, 14)]], A, .0036)
    # cuff
    C = hull([(.33, .125, .133, .130, .133, .125), (.36, .128, .136, .132, .136, .128), (.42, .118, .126, .122, .126, .118)], (0, 45, 90, 135, 180), a=ELB, b=WRI, p=22, soft=.004); s.pl('cuff', C.lift(.010), box(-180, 180, .352, .404), A, 'gun', [pan(.03+.12*i, .03+.12*i+.09, .22, .8, .006, .02, .02, .2) for i in range(8)], th=.018, rim_r=.0052, edges='tb', corner=0, bolts=[(.075+.12*i, .5) for i in range(8)], br=.0058)
    s.add(sleeve('arms_wrist', [hd.lerp(ELB, WRI, .93), WRI, hd.lerp(WRI, HANDT, .35)], [.078, .074, .066], A, 'Hand_L', WRI, V(HANDT)-V(WRI), .022, .014, .16))
def digit(name, y, r0, a0, a1, w, th, bone, sgn=1, shift=(0, 0, 0), mat='gun', joints=(.0, .36, .70)):
    """armoured finger: one swept form that swells over every phalanx and pinches at the joints; axis of the curl = Y through the grip"""
    n = 90; q = np.linspace(0, 1, n); an = np.radians(a0+(a1-a0)*q); c = G+V(shift)+V((0, y, 0)); f = np.zeros(n)
    for j, (u, v) in enumerate(zip(joints, (*joints[1:], 1.0))): x = np.clip((q-u)/(v-u), 0, 1); f = np.maximum(f, np.where((q >= u) & (q <= v), np.minimum(1, np.minimum(x/.13, (1-x)/.13))**.55*(1+.16*(1-x)), 0))
    f = .60+.40*f; tip = np.where(q > .93, np.sqrt(np.clip(1-((q-.93)/.07)**2, .02, 1)), 1); H = th*f*tip; W = w/2*(.90+.10*f)*np.where(q > .93, .5+.5*tip, 1)*(1-.08*q); m = 24; t = np.linspace(0, 2*pi, m, endpoint=False); k = lambda z: np.sign(z)*np.abs(z)**.55; L = []
    for i in range(n): rad = V((cos(an[i]), 0, sin(an[i]))); L.append(c+rad*(r0+H[i]*(.5+.5*k(np.sin(t))))[:, None]+V((0, 1, 0))*(W[i]*k(np.cos(t)))[:, None])
    L = np.array(L); b = hd.Buf(); b.grid(L, mat, loop_u=True); [b.grid(np.stack([L[i], np.repeat(L[i].mean(0)[None], m, 0)]), mat, loop_u=True) for i in (0, -1)]; o = [b.make(name, bone, 45)]
    b = hd.Buf()
    for j, (u, v) in enumerate(zip(joints, (*joints[1:], 1.0))):      # a riveted back plate on every phalanx
        qq = np.linspace(u+(v-u)*.17, u+(v-u)*(.83 if j < 2 else .72), 14); aa = np.radians(a0+(a1-a0)*qq); hh = np.interp(qq, q, H); X = np.array([c+V((cos(z), 0, sin(z)))*(r0+h+.0002) for z, h in zip(aa, hh)]); N = np.array([V((cos(z), 0, sin(z))) for z in aa]); e = w*.36; hd._sweep(b, X, [(-e, -.004), (-e, .0010), (-e*.72, .0052), (e*.72, .0052), (e, .0010), (e, -.004)][::-1], 'dull', N)
        i = 7; hd._cyl(b, frame(X[i]+N[i]*.0050, N[i], (0, 1, 0)), .0042, .0022, 'steel', 6)
    o.append(b.make(name+'_plates', bone, 40)); return o
def hand(s):
    H = 'Hand_L'; FI = 'Fingers_L'; ys = (-.066, -.022, .022, .066)
    for i, y in enumerate(ys): s.add(digit(f'arms_f{i}', y, GR+.0015, 34, -206, .0405, (.036, .038, .038, .035)[i], FI))
    s.add(digit('arms_thumb', -.040, GR+.034, 170, 268, .044, .034, 'Thumb_L', shift=(-.002, -.030, .004), joints=(0, .5)))
    # knuckle drums between the fingers
    s.add(hd.lathe('arms_knuckles', [(0, -.092), (.017, -.092), (.021, -.088), (.021, .088), (.017, .092), (0, .092)], frame(G+V((.058, 0, .034)), (0, 1, 0)), FI, 'gun2', 32))
    # palm block and the armoured back of the hand
    b = hd.Buf(); hd._block(b, frame(G+V((.014, 0, .068)), (0, 0, 1)), (.098, .172, .062), 'gun2', .020, (.80, .86), 4); hd._block(b, frame(G+V((-.040, -.012, .046)), (0, 0, 1)), (.040, .12, .050), 'gun2', .014, (.9, .9), 3); s.add(b.make('arms_palm', H, 40))
    S = hull([(-.03, .066, .066, .060, .066, .066), (.0, .082, .078, .068, .078, .082), (.04, .100, .092, .076, .092, .100), (.085, .104, .096, .078, .096, .104), (.11, .100, .092, .074, .092, .100)], (0, 45, 90, 135, 180), a=tuple(G+V((.006, 0, .122))), b=tuple(G+V((.026, 0, .025))), p=18, soft=.007)
    F = s.pl('handback', S, box(-2, 182, -.022, .090, bot=lambda e: -.012*e*e), H, 'olive', [pan(.24, .76, .16, .80, .008, .025, .05, .4)], th=.012, rim_r=.0055, corner=.016, res=.0034, bolts=[(.12, .5), (.88, .5)], br=.0068)
    s.add(hd.rivets('arms_handback_rivets', F, [(x, .905) for x in (.2, .4, .6, .8)], H, .0052, 'gun', None))
def build():
    s = Set('arms'); shoulder(s); upper(s); fore(s); hand(s); return hd.mirror(s.L)
