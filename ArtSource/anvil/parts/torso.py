"""Trunk: barrel chest with the furnace, belly lames, gorget, reactor pack with two exhaust stacks, pelvis, apron, tassets."""
from kit import *
CH = [(1.16, .185, .205, .225, .205, .185), (1.225, .215, .240, .275, .235, .205), (1.345, .312, .338, .352, .312, .262), (1.505, .326, .350, .362, .322, .272), (1.62, .278, .312, .345, .312, .262), (1.71, .195, .232, .268, .240, .205), (1.75, .16, .19, .215, .19, .16)]
BE = [(.96, .185, .212, .235, .205, .180), (1.04, .185, .212, .235, .205, .180), (1.14, .185, .210, .232, .205, .180), (1.24, .220, .238, .262, .230, .205), (1.34, .245, .262, .290, .250, .225)]
def chest(s):
    S = hull(CH); C = 'Chest'; s.add(hd.shell('torso_frame', S.lift(-.022), C, 'dark', (24, 336), (1.17, 1.745), res=.012))
    # breastplate: one heavy casting, hollowed round the furnace door
    B = S.lift(.016); W = 74; ua = lambda a: .5+a/(2*W); z0, z1 = 1.685, 1.285; vz = lambda z: (z0-z)/(z0-z1)
    door = (ua(-18.5), ua(18.5), vz(1.518), vz(1.396)); keel = lambda u, v, P: .020*np.clip(1-np.abs(u-.5)/.10, 0, 1)**1.4*np.clip((vz(1.36)-.02-v)/-.10, 0, 1)
    pec = pan(ua(27), ua(70), vz(1.662), vz(1.425), .013, .022, .09, .55); pec2 = pan(ua(-70), ua(-27), vz(1.662), vz(1.425), .013, .022, .09, .55); low = pan(ua(-62), ua(62), vz(1.362), 1.2, .012, .022, .10, .55); br = pan(ua(-23), ua(23), -.2, vz(1.560), .012, .022, .07, .55)
    sw = lambda u, v, P: .010*np.exp(-((np.abs(u-.5)-.20)/.055)**2)*np.exp(-((v-.55)/.30)**2)
    F = s.pl('breast', B, box(-W, W, z0, z1, top=lambda e: .030*e*e-.012, bot=lambda e: .035*(1-abs(e))**.8-.035), C, 'olive', [pec, pec2, low, br, sw, keel], th=.018, rim_r=.0075, corner=.035, res=.0042, holes=[door],
             bolts=[(ua(s_*a), vz(z)) for s_ in (1, -1) for a, z in ((34, 1.628), (62, 1.62), (61, 1.462), (46, 1.322))], br=.0095, cuts=dict(u=[ua(-48), ua(48)]))
    s.add(hd.rivets('torso_breast_rivets', F, [(ua(k*a), vz(1.302)+.02*abs(a/62)**2) for k in (1, -1) for a in range(8, 40, 6)], C, .0045, 'gun', None))
    s.F = F; s.loop('door', F, [(ua(a), vz(z)) for a, z in ((-14, 1.530), (14, 1.530), (21, 1.508), (21, 1.408), (14, 1.384), (-14, 1.384), (-21, 1.408), (-21, 1.508))], C, lip(.030, .030, .008, .030), 'gun', .002, .004, 3)
    s.loop('door2', F, [(ua(a), vz(z)) for a, z in ((-12, 1.517), (12, 1.517), (17.5, 1.499), (17.5, 1.416), (12, 1.397), (-12, 1.397), (-17.5, 1.416), (-17.5, 1.499))], C, lip(.007, .014, .002, .045), 'burnt', 0, .004, 3)
    s.add(hd.bolts('torso_door_hexs', F, [(ua(a), vz(z)) for a, z in ((-8, 1.5305), (8, 1.5305), (-8, 1.3835), (8, 1.3835), (21, 1.458), (-21, 1.458))], C, .0062, lift=.026))
    for k in (1, -1): s.weld('breast'+'ab'[k > 0], F, [(ua(k*28), .05), (ua(k*27), .30), (ua(k*30), .62), (ua(k*42), .80), (ua(k*70), .84)], C, .0045)
    for z in (1.488, 1.428): s.add(hd.hinge('torso_doorhinge%d' % (z*1000), F, (ua(-23.5), vz(z)), C, .034, .0075, 90, .010))
    s.add(hd.latch('torso_doorlatch', F, (ua(24), vz(1.458)), C, .052, 0, .008))
    for k in (1, -1):          # tow hooks low on the hull, handling rails above them
        M = F.frame(ua(k*52), vz(1.395), 0, .002); b = hd.Buf(); X = np.array([(x, 0, z) for x, z in ((-.045, -.004), (-.045, .016), (-.036, .026), (.036, .026), (.045, .016), (.045, -.004))]); hd._sweep(b, hd._xf(M, hd._dense(X, .003)), hd._circle(.0062, 12), 'steel2'); [hd._cyl(b, M@T((x, 0, -.002)), .013, .008, 'gun', 6) for x in (-.045, .045)]; s.add(b.make(f'torso_rail{k}', C, 45))
    # furnace: chamber walls, molten bed on the bone Core, cast grate bars that swell in the middle
    b = hd.Buf(); an = np.linspace(-19, 19, 24); zz = np.linspace(1.392, 1.522, 16); g = lambda a, z, d: B(a, z)+B.n(a, z)*(d if np.isscalar(d) else np.asarray(d)[..., None])
    e = np.array([(a, 1.522) for a in an]+[(19, z) for z in zz[::-1]]+[(a, 1.392) for a in an[::-1]]+[(-19, z) for z in zz]); b.grid(np.stack([g(e[:, 0], e[:, 1], d) for d in (-.004, -.04, -.090)]), 'burnt', loop_u=True); s.add(b.make('torso_chamber', C, 60))
    A, Z = np.meshgrid(np.linspace(-18.8, 18.8, 60), np.linspace(1.393, 1.521, 50)); rng = np.random.default_rng(3); P0 = B(A, Z); lump = sum(.0032*np.sin(A*f1+p1)*np.sin(Z*f2+p2) for f1, f2, p1, p2 in rng.uniform((.3, 80, 0, 0), (1.1, 240, 6, 6), (7, 4))); b = hd.Buf(); b.grid(P0+B.n(A, Z)*(-.074+lump)[..., None], 'coal', flip=True); s.add(b.make('torso_core', 'Core', 180))
    for i, a in enumerate((-12, -4, 4, 12)):
        q = np.linspace(1.388, 1.526, 40); X = g(np.full(40, a), q, -.012+.004*np.sin(np.linspace(0, pi, 40))); k = 1+.30*np.sin(np.linspace(0, pi, 40))**2; b = hd.Buf(); w = .0060; hd._sweep(b, X, [(-w, -.010), (-w, .002), (-w*.4, .0075), (w*.4, .0075), (w, .002), (w, -.010)][::-1], 'burnt', B.n(np.full(40, a), q), k); s.add(b.make(f'torso_grate{i}', C, 40))
    X = g(np.linspace(-19, 19, 50), np.full(50, 1.458), -.014); b = hd.Buf(); hd._sweep(b, X, [(-.008, -.008), (-.008, .003), (-.004, .008), (.004, .008), (.008, .003), (.008, -.008)][::-1], 'burnt', B.n(np.linspace(-19, 19, 50), np.full(50, 1.458))); s.add(b.make('torso_grateh', C, 40))
    # sides: radiator plates behind the breastplate's edge
    q = Set('torso'); G = q.pl('rib', S.lift(.004), box(70, 128, 1.60, 1.27, bot=lambda e: .02*e), C, 'gun', [pan(.10, .90, .08, .92, -.006, .06, .1, .8)], th=.012, vents=[(.30, .82, .16, .50), (.30, .82, .58, .88)], vn=7, bolts=[(.17, .10), (.17, .54), (.17, .92)], br=.007)
    s.add(hd.mirror(q.L)); q = Set('torso')
    # shoulder yoke: thick bridge over the collarbone that carries the pauldron
    Y = S.lift(.036); q.pl('yoke', Y, box(24, 98, 1.722, 1.628, top=lambda e: -.018*e*0+.006*e, bot=lambda e: -.018*e), C, 'gun', [pan(.10, .90, .22, .80, .007, .05, .1, .3)], th=.018, bolts=[(.16, .5), (.84, .5)], br=.010, corner=.022)
    s.add(hd.mirror(q.L))
    # back plate
    F2 = s.pl('back', S.lift(.012), box(118, 242, 1.70, 1.24, bot=lambda e: .03*abs(e)), C, 'olive2', [pan(.06, .30, .10, .90, .008, .04, .1, .7), pan(.70, .94, .10, .90, .008, .04, .1, .7)], th=.014, bolts=[(.10, .14), (.90, .14), (.10, .86), (.90, .86)], res=.005)
def gorget(s):
    """a wide armoured collar the head sinks into: open and low in front, high as a wall behind"""
    S = hull([(1.60, .275, .292, .315, .292, .27), (1.68, .250, .270, .292, .270, .25), (1.77, .222, .240, .258, .240, .222), (1.92, .215, .232, .250, .235, .222)], a=(0, .012, 0), b=(0, .012, 1), p=22); d = lambda e: np.clip((abs(e)*180-38)/74, 0, 1); sm = lambda x: x*x*(3-2*x); top = lambda e: 1.742+.140*sm(d(e))
    F = s.pl('gorget', S, box(-180, 180, 0, 1.655, top=top, bot=lambda e: -.018*(1-abs(e))), 'Chest', 'olive', [pan(.02, .30, .30, .84, .007, .03, .03, .4), pan(.70, .98, .30, .84, .007, .03, .03, .4)], th=.016, rim_r=.0070, edges='t', corner=0, bolts=[(.5+k*a/360, .58) for k in (1, -1) for a in (52, 86, 122, 158)], br=.0085, cuts=dict(u=[.325, .675]))
    s.add(hd.shell('torso_gorgetin', S.lift(-.040), 'Chest', 'rubber', (0, 360), (1.60, 1.78), h=lambda a, t: .006*np.sin(t*2*pi/.022), res=.006))
    s.add(sleeve('torso_neck', [(0, .01, 1.64), (0, -.005, 1.72), (0, -.02, 1.80)], [.135, .125, .115], 'Chest', 'Head', (0, -.01, 1.745), (0, 0, 1), .05, .022))
def belly(s):
    B = hull(BE); s.add(sleeve('torso_waist', [(0, CY, .99), (0, CY, 1.10), (0, CY, 1.22), (0, CY, 1.32)], [.150, .160, .175, .19], 'Hips', 'Chest', (0, CY, 1.18), (0, 0, 1), .11, .036, .16))
    # three lames, each tucked under the one above
    for i, (zt, zb, off, bone, w) in enumerate(((1.330, 1.205, .010, 'Chest', 116), (1.240, 1.125, .002, 'Spine', 112), (1.160, 1.050, -.008, 'Hips', 108))):
        n = 3; F = s.pl(f'lame{i}', B.lift(off), box(-w, w, zt, zb, bot=lambda e: -.030*(1-abs(e))**1.2, top=lambda e: -.018*(1-abs(e))), bone, ('olive', 'olive2', 'olive')[i], [tier(.38, .007, .10), pan(.40, .60, .30, .95, .007, .05, .05, .3)], th=.013, rim_r=.006, edges='blr', bolts=[(.5+k*x, .66) for k in (1, -1) for x in (.16, .30, .44)], br=.0068, corner=.02, res=.005)
    for i, (zt, zb, off, bone) in enumerate(((1.300, 1.190, .020, 'Chest'), (1.215, 1.110, .010, 'Spine'))): s.pl(f'lumbar{i}', B.lift(off), box(133, 227, zt, zb, bot=lambda e: -.022*(1-abs(e))), bone, ('gun', 'olive2')[i], [pan(.10, .90, .22, .82, .007, .03, .06, .4)], th=.013, rim_r=.0055, edges='tblr', bolts=[(.5, .5), (.15, .5), (.85, .5)], br=.0068, corner=.018)
    q = Set('torso'); a = hd.piston('torso_ram', (.205, .150, 1.075), (.262, .175, 1.30), ('Hips', 'Chest'), .019, x=(0, 1, 0)); q.add(a, hd.piston('torso_ram2', (.150, .195, 1.075), (.175, .245, 1.30), ('Hips', 'Chest'), .016, x=(0, 1, 0))); s.add(hd.mirror(q.L))
    s.add(sleeve('torso_spinehose', [(0, .245, 1.06), (0, .282, 1.13), (0, .312, 1.22), (0, .330, 1.31)], [.042]*4, 'Hips', 'Chest', (0, .27, 1.19), (0, 0, 1), .09, .020, .22))
def pack(s):
    """reactor pack: a boxy casting with radiators, bolted spine, two short stacks, heavy cables"""
    C = 'Chest'; ax = dict(a=(0, .395, 0), b=(0, .395, 1), front=(0, 1, 0)); S = hull([(1.255, .01, .01, .01, .01, .01), (1.262, .040, .075, .085, .075, .040), (1.285, .075, .125, .150, .125, .075), (1.345, .112, .175, .200, .160, .112), (1.42, .128, .193, .218, .175, .128), (1.68, .128, .193, .218, .175, .128), (1.765, .100, .165, .200, .165, .112), (1.815, .070, .122, .155, .122, .075), (1.832, .035, .065, .080, .065, .035), (1.836, .01, .01, .01, .01, .01)], (0, 48, 90, 132, 180), soft=.007, **ax)
    s.add(hd.shell('torso_packcore', S.lift(-.012), C, 'dark', (0, 360), (1.256, 1.835), res=.01))
    s.pl('packshell', S, box(-180, 180, 1.8355, 1.2555), C, 'olive', [pan(.32, .68, .20, .80, -.010, .035, .04, .7), pan(.05, .22, .22, .78, .008, .03, .03, .7), pan(.78, .95, .22, .78, .008, .03, .03, .7)], th=.012, edges='', corner=0, res=.0045, cuts=dict(v=[.16, .84], u=[.25, .75]), vents=[(.345, .455, .27, .70), (.545, .655, .27, .70)], vn=9, bolts=[(.335, .74), (.665, .74), (.335, .235), (.665, .235), (.12, .27), (.12, .73), (.88, .27), (.88, .73)], br=.008)
    D = S.lift(.004); s.pl('packspine', D, box(-14, 14, 1.80, 1.29, left=lambda e: 3*abs(e), right=lambda e: -3*abs(e)), C, 'gun', [pan(.22, .78, .06, .94, .010, .10, .2, 2.)], th=.022, bolts=[(.5, .12), (.5, .88)], br=.011, vents=[(.34, .66, .40, .60)], vn=4, vglow=True, corner=.02)
    F = hd.patch(S, box(-180, 180, 1.8355, 1.2555)); s.weld('pack', F, [[(.315, .22), (.315, .5), (.315, .78)], [(.685, .22), (.685, .5), (.685, .78)]], C, .0045)
    q = Set('torso'); z = Vector((.10, .22, 1)).normalized(); o = Vector((.128, .398, 1.79)); M = frame(o, z, (1, 0, 0))
    q.add(hd.lathe('torso_stack', [(.074, -.03), (.078, 0), (.078, .022), (.070, .030), (.062, .034), (.060, .060), (.0565, .064), (.0565, .070), (.060, .074), (.060, .088), (.0565, .092), (.0565, .098), (.060, .102), (.060, .116), (.0565, .120), (.0565, .190), (.0585, .196), (.066, .202), (.069, .210), (.069, .226), (.066, .232), (.056, .234), (.052, .230), (.050, .20), (.049, .15), (0, .15)], M, C, 'burnt', 72), hd.lathe('torso_ember', [(0, .152), (.040, .152), (.044, .150)], M, C, 'glow', 40))
    k = hd.Buf()
    for t in np.linspace(0, 2*pi, 10, endpoint=False): hd._cyl(k, M@T((.0705*cos(t), .0705*sin(t), .018)), .0062, .012, 'gun', 6)
    q.add(k.make('torso_stackhexs', C, 30)); H = hd.loft([(-.02, .073, .073), (.12, .073, .073)], M@Vector((0, 0, .06)), M@Vector((0, 0, 1)), (0, 1, 0)); G = hd.patch(H, box(-110, 110, .0, .10)); q.add(hd.plate('torso_heatshield', G, C, 'gun', th=.005, rim='roll', rim_r=.004, holes=[(.12+.20*i, .12+.20*i+.10, .24, .76) for i in range(4)], res=.004))
    # valve: a hinged lid that chatters in the exhaust
    ML = M@T((0, 0, .236)); hinge = ML@Vector((0, .066, .004)); q.add(hd.lathe('torso_valve', [(0, 0), (.058, 0), (.062, .003), (.062, .008), (.057, .012), (.030, .014), (.026, .020), (0, .021)], ML, 'Valve_L', 'gun', 56), hd.lathe('torso_valvepin', [(0, -.026), (.008, -.026), (.009, -.024), (.009, .024), (.008, .026), (0, .026)], frame(hinge, M.col[0][:3], z), 'Valve_L', 'steel', 20), hd.block('torso_valvearm', (.020, .060, .010), ML@T((0, .038, .012)), 'Valve_L', 'gun2', .003))
    # cables: pack -> flank, pack -> collar
    for i, (p, r) in enumerate((([(.195, .40, 1.40), (.275, .415, 1.36), (.325, .33, 1.31), (.315, .215, 1.33)], .021), ([(.205, .40, 1.47), (.310, .43, 1.45), (.372, .33, 1.40), (.345, .20, 1.43)], .017), ([(.16, .36, 1.79), (.20, .33, 1.86), (.235, .24, 1.85), (.225, .175, 1.76)], .015))):
        q.add(hd.bellows(f'torso_hose{i}', p, r, C, 'rubber', .012, .22, 20)); c = hd._dense(p, .004); b = hd.Buf()
        for j, e in ((2, 1), (-3, -1)): d = hd._nrm(c[j+1]-c[j-1])*e; hd._lathe(b, [(0, -.014), (r*1.45, -.014), (r*1.55, -.010), (r*1.55, .004), (r*1.30, .010), (r*1.30, .022), (r*1.05, .026), (0, .026)], frame(c[j], d), 'steel2', 28)
        for u in (.35, .65): m = int(u*(len(c)-1)); hd._ring(b, frame(c[m], c[m+1]-c[m-1]), r*1.16, r*.8, .012, 'bronze', 24, z0=-.006)
        q.add(b.make(f'torso_hosefit{i}', C, 35))
    s.add(hd.mirror(q.L))
def pelvis(s):
    H = 'Hips'; S = loft([R(.835, .075, .085, 2.6), R(.87, .115, .125, 2.8), R(.92, .175, .165, 3), R(.98, .225, .188, 3), R(1.05, .240, .195, 2.8), R(1.10, .238, .192, 2.6)]); s.add(hd.shell('torso_pelviscore', S.lift(-.014), H, 'dark', (0, 360), (.836, 1.099), res=.01))
    s.pl('pelvis', S, box(-180, 180, 1.06, .840), H, 'gun2', [pan(.40, .60, .20, .9, .008, .04, .05, .4)], th=.012, edges='', corner=0, cuts=dict(u=[.25, .75]), res=.006)
    # belt: heavy girdle in segments with a bolted hatch in front
    B = S.lift(.022); F = s.pl('belt', B, box(-180, 180, 1.082, 1.010), H, 'gun', [pan(.5*0+.02+.12*i, .02+.12*i+.10, .18, .82, .008, .02, .02, .3) for i in range(8) if i not in (3, 4)], th=.020, edges='tb', rim_r=.0055, corner=0, bolts=[(.07+.12*i, .5) for i in range(8) if i not in (3, 4)], br=.0085)
    s.pl('hatch', S.lift(.040), box(-23, 23, 1.098, .985, bot=lambda e: -.018*(1-abs(e)), left=lambda e: 3*abs(e), right=lambda e: -3*abs(e)), H, 'olive', [pan(.16, .84, .18, .80, .009, .07, .15, .7)], th=.022, bolts=[(.13, .5), (.87, .5), (.34, .5), (.66, .5)], br=.0085, corner=.022)
    q = Set('torso'); c = Vector((.352, .012, .985)); q.add(hd.joint('torso_hipj', frame(c, (1, 0, 0), (0, 1, 0)), .068, .05, 'Thigh_L', 'gun')); s.add(hd.mirror(q.L))
    # apron: forged plates on chains, four rows; the lower rows hang on a second bone
    for side, sy in (('F', -1), ('B', 1)):
        for r in range(4 if sy < 0 else 3):
            zt = 1.012-.083*r; hgt = .108; y = sy*(.232+.010*(r % 2)+.004*r)+(.012 if sy > 0 else 0); bone = f'Apron{side}{1 if r < 2 else 2}'; n = 3 if sy < 0 else 4; w = .072 if sy < 0 else .080
            for i in range(n):
                x = (i-(n-1)/2)*w*(1-.035*r); yy = y+sy*(-.35*x*x*2.2); G = loft([R(-.02, w*.545, .016, 2.2), R(0, w*.545, .018, 2.2), R(hgt, w*.50, .020, 2.2), R(hgt+.03, w*.48, .02, 2.2)], (x, yy-sy*.016, zt), (x, yy-sy*.016+sy*.010, zt-hgt), (0, sy, 0)); last = r == (3 if sy < 0 else 2)
                O = box(-84, 84, 0, hgt, bot=lambda e, l=last: .004-(.030 if l else .012)*(1-abs(e))); F = hd.patch(G, O, .004, .5, [tier(.40, .003, .12)]); m = ('olive2', 'gun2', 'olive2', 'gun2')[(r+i) % 2+1]
                s.add(hd.plate(f'torso_apron{side}{r}{i}', F, bone, 'dull', th=.011, rim='step', rim_r=.0036, rim_mat='dull', edges='blr', corner=.010, res=.004), hd.bolts(f'torso_apron{side}{r}{i}_bolts', F, [(.5, .28)], bone, .0055))
        # chain links seen between the rows
        b = hd.Buf(); rows = 4 if sy < 0 else 3
        for i in range(n+1):
            x = (i-n/2)*w*.94
            for k in range(rows*4): zz = 1.0-.0205*k; M = frame((x*(1-.0088*k), sy*(.219+.0014*k)+(.012 if sy > 0 else 0)-sy*.5*x*x, zz), (0, 1, 0) if k % 2 else (1, .3, 0), (0, 0, 1)); a = np.linspace(0, 2*pi, 14, endpoint=False); X = np.stack([.0145*np.cos(a), .0075*np.sin(a), 0*a], -1); X = hd._xf(M, X); N = np.repeat(np.array(M.col[2][:3])[None], 14, 0); t = _nrm(np.roll(X, -1, 0)-np.roll(X, 1, 0)); sd = np.cross(t, N); c = np.linspace(0, 2*pi, 7, endpoint=False); Gx = X[:, None]+.0030*(np.cos(c)[None, :, None]*sd[:, None]+np.sin(c)[None, :, None]*N[:, None]); b.grid(np.concatenate([Gx, Gx[:1]]), 'gun', loop_u=True)
        o = b.make(f'torso_chain{side}', f'Apron{side}1', 60); s.add(tag2(o, f'Apron{side}2', f'Apron{side}1', (0, 0, .858), (0, 0, 1), .012))
    # tassets: two hull plates over each hip
    q = Set('torso'); A = (.20, .01, 1.06); Bz = (.262, .01, .80); G = loft([R(-.02, .135, .180, 3), R(.03, .150, .192, 3), R(.12, .165, .200, 3.2), R(.30, .178, .205, 3.2)], A, Bz); TL = 'Tasset_L'
    q.pl('tasset2', G.lift(-.004), box(42, 138, .10, .262, bot=lambda e: -.022*e*e, left=lambda e: -4*e, right=lambda e: 4*e), TL, 'olive2', [pan(.12, .88, .30, .84, .008, .05, .1, .5)], th=.013, bolts=[(.13, .84), (.87, .84)], corner=.024)
    F = q.pl('tasset1', G.lift(.014), box(36, 144, -.012, .150, bot=lambda e: -.016*e*e+.008, left=lambda e: -5*e, right=lambda e: 5*e), TL, 'olive', [pan(.10, .90, .26, .82, .010, .05, .12, .5)], th=.015, bolts=[(.10, .20), (.5, .14), (.90, .20), (.18, .82), (.82, .82)], br=.0085, corner=.026); q.weld('tasset1', F, [(.12, .235), (.5, .235), (.88, .235)], TL, .0038)
    s.add(hd.mirror(q.L))
def build():
    s = Set('torso'); chest(s); gorget(s); belly(s); pack(s); pelvis(s); return s.L
