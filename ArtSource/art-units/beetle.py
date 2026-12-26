"""Beetle: a flying rhinoceros scarab. Forked horn in front, wing cases that swing up like car doors, four beating frame wings."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from probe_kit import *
A, B, C = (.135, -.210, .470), (.250, -.330, .390), (.140, -.480, .345)
W1, W2, H0 = (.150, -.020, .640), (.150, .110, .625), (.022, .15, .715); HEAD = (0, -.330, .580)
BONES = {'Root': ((0, 0, 0), (0, 0, .15), None), 'Body': ((0, 0, .56), (0, 0, .70), 'Root'), 'Core': ((0, .12, .66), (0, .12, .75), 'Body'), 'Chest': ((0, 0, .56), (0, -.1, .56), 'Body', False), 'Eye': (HEAD, (0, -.45, .58), 'Body'), 'Muzzle': ((0, -.60, .36), (0, -.70, .34), 'Body', False),
 'Shell_L': (H0, (.12, .15, .70), 'Body'), 'Wing1_L': (W1, (.30, -.03, .66), 'Body'), 'Wing2_L': (W2, (.30, .16, .64), 'Body'), 'LegM_L': ((.150, .010, .480), (.29, .03, .40), 'Body'), 'LegB_L': ((.130, .200, .490), (.25, .29, .42), 'Body'), 'Tail': ((0, .36, .55), (0, .48, .54), 'Body'), **arm_bones(A, B, C, 1.)}
hand = Arms(A, B, C)
def wings(P, beat, amp, fold=0, lift=0):
    """beat in turns; the hind pair follows a quarter behind. fold 1 = laid back along the body"""
    for i, (b, ph, sw) in enumerate((('Wing1', 0, 66), ('Wing2', -.22, 46))):
        s = sin(2*pi*(beat+ph)); c = cos(2*pi*(beat+ph))
        for q, g in (('L', 1), ('R', -1)): P.rot(f'{b}_{q}', -14*c*amp*(1-fold), -g*((lift+amp*20*s)*(1-fold)-(4-5*i)*fold), g*sw*fold)
def own(P, n, t, f, o, k):
    C = lambda *q: ac.curve(f, list(q)); beat = {'Idle': 24*t, 'Move': 7*t, 'Build': 8*t, 'Hit': 2*t, 'Cast': 5*t, 'Death': 7*(1-(1-t)**2), 'Spawn': 6*t, 'Ride': 0}[n]
    amp = {'Idle': .8, 'Move': 1.0, 'Build': .8, 'Hit': 1.2, 'Cast': 1., 'Death': C((0, 1), (14, 1.2), (22, 0), (36, 0)), 'Spawn': C((0, 0), (12, 0), (17, 1.2), (26, .8)), 'Ride': 0}[n]; fold = {'Ride': 1, 'Spawn': C((0, 1), (10, 1), (15, 0), (26, 0))}.get(n, 0)
    lift = 10 if n != 'Death' else C((0, 10), (17, 26), (23, -4), (36, -6)); door = {'Ride': 0, 'Spawn': C((0, 0), (9, 0), (14, 1.15), (20, .96), (26, 1)), 'Move': .90, 'Cast': 1+.22*k, 'Death': C((0, 1), (17, 1.15), (23, .72), (26, .84), (36, .70))}.get(n, 1)
    for q, g in (('L', 1), ('R', -1)): P.rot('Shell_'+q, 16*door, 0, 0); P.rot('Shell_'+q, 0, -g*(56*door+3*(o-.3)), g*8*door, add=True)
    wings(P, beat, amp, fold, lift); a = 2*pi*t
    for b, ph, fw in (('LegM', 0, 0), ('LegB', 1.2, 0)):
        for q, g in (('L', 1), ('R', -1)): P.rot(f'{b}_{q}', {'Move': 26, 'Death': -8*k}.get(n, 0)+3*sin(2*a+ph), g*(3*sin(a+ph+g)+{'Ride': -42, 'Death': -22*k}.get(n, 0)), 0)
    P.rot('Tail', {'Move': -8, 'Death': 10*k}.get(n, 0)+4*sin(2*a+.8), 0, 5*sin(a))
def wing(k, bone, root, pts, ribs, cells):
    """frame wing: outline tube, ribs from the root, thin panes set into the gaps; local x outward, y back"""
    with k.group(loc=root):
        k.cyl('gunmetal', bone, .026, .060, (.0, 0, 0), axis='Y', bevel=.005, verts=14, **M); k.sphere('steel_worn', bone, .022, seg=10, **M)
        k.tube('steel_worn', bone, [(*p, 0) for p in pts], lambda t: .0105*(1-.45*t), verts=6, steps=2, **M)
        for r in ribs: k.tube('gunmetal', bone, [(*p, 0) for p in r], .0055, verts=6, steps=2, **M)
        for role, c in cells:
            k.prism(role, bone, c, .006, axis='Z', bevel=.001, **MN); m = [sum(p[i] for p in c)/len(c) for i in (0, 1)]                 # fine veins and an inner frame in every pane
            q = [(m[0]+(p[0]-m[0])*.80, m[1]+(p[1]-m[1])*.72) for p in c]
            for u, v in zip(q, q[1:]+q[:1]): k.tube('steel_worn', bone, [(*u, .0035), (*v, .0035)], .0016, verts=5, steps=1, **M)
            for u in q[::2]: k.tube('gunmetal', bone, [(*m, .0035), (*u, .0035)], .0016, verts=5, steps=1, **M)
        for i in range(2, len(pts)-2): k.cyl('black_steel', bone, .0125, .012, (*pts[i], 0), bevel=.003, verts=10, **MN)
        tip = max(pts, key=lambda p: p[0]); k.box('soulglow', bone, (.022, .010, .008), (tip[0]-.006, tip[1], 0), (0, 0, 60), .002, **MN)
def geo():
    dye(dict(bone=('2c4143', .34, '10211f', .8, .55, .45), bone_dark=('1e2c2e', .38, '0c1615', .8, .6, .5), slate='3a4146', slate_dark='1e2326', mark_teal='7a5c2c', deep_teal=('3d5253', .30, '10211f', .5, .4, .3)), ('38e0a8', 'e4fff4'), {'brass': ('6f5630', .36, 'c9a870', .7)})
    k = Kit('Runner_Beetle', seed=41, groove=.0040, scale=.62, wear=.50); k.centre = Vector((0, .05, .56))
    # body: dark core, ribbed abdomen, reactor under the wing cases
    k.shell('black_steel', 'Body', [(.435, .07, .17, -180, 180, .03), (.480, .135, .255, -180, 180, .03), (.560, .165, .300, -180, 180, .03), (.635, .140, .270, -180, 180, .04), (.675, .07, .18, -180, 180, .06)], .03, 14, power=2.5)
    for i in range(6): y = .045+.058*i; w = .165-.0035*i*i; k.ring('gunmetal' if i%2 else 'slate_dark', 'Body', 1, .86, .046, (0, y, .560), (0, 0, 0), .004, 26, 'Y') if False else k.shell('gunmetal' if i%2 else 'slate_dark', 'Body', [(-.022, w-.006, w*.80-.006, -180, 180), (0, w, w*.80, -180, 180), (.022, w-.006, w*.80-.006, -180, 180)], .014, 12, loc=(0, y, .560), rot=(-90, 0, 0), power=2.3, bevel=.003)
    k.box('gunmetal', 'Body', (.090, .250, .030), (0, .150, .690), bevel=.006); k.box('soulglow', 'Core', (.044, .200, .012), (0, .150, .708), bevel=.003, **N)
    for i in range(4): k.box('black_steel', 'Body', (.080, .020, .014), (0, .075+.050*i, .712), bevel=.003, **N)
    k.surface('slate', 'Body', lambda u, v: (.150*(1-.35*v*v)*sin((u-.5)*2.6), -.18+.52*v, .555-.150*cos((u-.5)*2.6)*(1-.35*(2*v-1)**2)), [(.02, .98, .02, .34, None, 0, .14), (.04, .96, .36, .66, 'slate_dark', .003, .12), (.08, .92, .68, .97, None, 0, .16)], th=.018, gap=.01); k.cyl('gunmetal', 'Body', .060, .03, (0, .06, .405), bevel=.006); k.cyl('soulglow', 'Body', .034, .008, (0, .06, .388), bevel=0, **N)
    k.lathe('burnt', 'Tail', [(.030, -.03), (.058, -.015), (.062, .030), (.044, .075), (.036, .075), (.040, .030)], (0, .385, .555), verts=20, axis='Y'); k.cyl('soulglow', 'Tail', .036, .006, (0, .425, .555), axis='Y', bevel=0, **N)
    for i in range(5): y = .074+.058*i; w = .150-.0035*i*i; k.box('soulglow' if i in (1, 3) else 'black_steel', 'Body', (.006, .016, .010), (w*.985, y, .548), bevel=.002, **MN); k.bolts('steel_worn', 'Body', [(w*.90, y, .610)], .0045, (1, 0, .6), **M)
    for y, z in ((.10, .665), (.22, .655)): k.ribs('steel_worn', 'Body', [(.045, y-.03, .690), (.085, y, z+.018), (.118, y+.03, z-.030)], .0070, mirror=True)
    k.ring('steel_worn', 'Body', .066, .056, .010, (0, .06, .398), bevel=.002, **N); k.louvre('Body', (.09, .046, .016), (0, -.200, .470), (22, 0, 0), 4)
    # pronotum: one heavy shield behind the head
    pro = dome(-.330, .000, [(0, .120), (.55, .215), (1, .190)], [(0, .640), (.6, .735), (1, .725)], [(0, .530), (1, .520)], p=2.5, half=100)
    k.surface('bone', 'Body', pro, [(.03, .30, .03, .97, 'bone_dark', 0, .16), (.305, .495, .02, .98, None, .006, .10), (.505, .695, .02, .98, None, .006, .10), (.70, .97, .03, .97, 'bone_dark', 0, .16)], th=.024, gap=.007)
    k.surface('brass', 'Body', pro, [(.03, .97, .945, .995, None, .013, 0), (.485, .515, .05, .92, None, .011, 0)], th=.012, gap=0, detail=False); k.surface('slate', 'Body', pro, [(.335, .455, .44, .86, None, .0135, .16), (.545, .665, .44, .86, None, .0135, .16)], th=.012, gap=.004); k.surface('deep_teal', 'Body', pro, [(.085, .250, .36, .84, None, .0070, .18), (.750, .915, .36, .84, None, .0070, .18)], th=.012, gap=.004)
    for i in range(4):
        for u in (.340, .612): k.surface('black_steel', 'Body', pro, [(u, u+.048, .12+.055*i, .145+.055*i, None, .0095, .1)], th=.008, gap=0, detail=False)
    k.bolts('steel_worn', 'Body', [Vector(pro(u, v))+(Vector(pro(u, v))-Vector((0, -.12, .52))).normalized()*.004 for u, v in ((.055, .20), (.055, .55), (.055, .88), (.945, .20), (.945, .55), (.945, .88))], .0055, (0, 0, 1))
    k.bolts('steel_worn', 'Body', [Vector(pro(u, .80))+Vector((0, 0, .010)) for u in (.40, .60)], .0075)
    # wing cases, modelled shut
    el = dome(.005, .480, [(0, .195), (.35, .222), (.70, .190), (1, .060)], [(0, .728), (.30, .752), (.70, .715), (1, .600)], [(0, .530), (.6, .520), (1, .545)], p=2.35, half=97)
    k.surface('bone', 'Shell_L', el, [(.508, .985, .0, 1., None, 0, .10)], th=.020, res=.030, **M); k.surface('brass', 'Shell_L', el, [(.512, .528, .03, .95, None, .006, 0), (.955, .980, .05, .90, None, .006, 0)], th=.012, res=.040, **MN)
    for u0, u1, v0, v1 in ((.555, .640, .08, .86), (.665, .750, .06, .84), (.775, .860, .07, .74)): k.surface('deep_teal', 'Shell_L', el, [(u0, u1, v0, v1, None, .008, .16)], th=.012, gap=.004, res=.040, **M)
    for u in (.6475, .7575):
        for i in range(9): v = .11+.077*i; k.bolts('brass', 'Shell_L', [Vector(el(u, v))+(Vector(el(u, v))-Vector((0, .2, .55))).normalized()*.0005], .0042, Vector(el(u, v))-Vector((0, .2, .55)), **M)
    k.surface('slate', 'Shell_L', el, [(.565, .628, .12, .30, None, .0145, .16), (.565, .628, .33, .52, None, .0145, .16), (.565, .628, .55, .80, None, .0145, .2)], th=.008, gap=.004, res=.040, **MN); k.surface('bone_dark', 'Shell_L', el, [(.875, .945, .08, .42, None, .006, .16), (.875, .945, .45, .80, None, .006, .16)], th=.010, gap=.005, res=.040, **M)
    for i in range(4): k.surface('black_steel', 'Shell_L', el, [(.692, .728, .66+.032*i, .676+.032*i, None, .0135, 0)], th=.007, gap=0, **MN)
    k.cyl('steel_worn', 'Shell_L', .016, .060, (.045, .020, .712), axis='X', bevel=.003, verts=12, **MN); k.box('gunmetal', 'Body', (.050, .030, .034), (.050, .012, .692), bevel=.005, **M)
    k.surface('soulglow', 'Shell_L', el, [(.650, .656, .30, .62, None, .006, 0)], th=.008, gap=0, **MN)
    k.piston('Shell_L', 'Shell_L', (.060, .10, .705), (.140, .12, .650), .009, **M)
    # head with the horn: one eye on each side of a wide lens
    X, Y, Z = HEAD; k.sphere('gunmetal', 'Eye', .088, (0, -.345, .585), scale=(1.15, 1, .85), seg=18); k.cables('Body', [(.05, -.24, .55), (.075, -.30, .53), (.05, -.33, .545)], 2, .007, .006, **M)
    k.prism('bone', 'Eye', [(-.105, -.300), (-.120, -.370), (-.065, -.440), (.065, -.440), (.120, -.370), (.105, -.300)], .034, (0, 0, .642), axis='Z', bevel=.010); k.prism('bone_dark', 'Eye', [(-.085, -.315), (-.095, -.380), (-.055, -.450), (.055, -.450), (.095, -.380), (.085, -.315)], .030, (0, 0, .530), axis='Z', bevel=.008)
    k.lens('Eye', .050, (0, -.432, .585), depth=1.); k.lens('Eye', .030, (.078, -.405, .588), (0, 0, 38), depth=1., **M)
    for a in range(8):
        with k.group(loc=(0, -.4555, .585), rot=(0, 45*a, 0)): k.cyl('steel_worn', 'Eye', .0040, .006, (.0585, 0, 0), axis='Y', bevel=.0008, verts=6, **N)
    k.surface('slate', 'Eye', lambda u, v: ((u-.5)*.150*(1-.25*v), -.312-.110*v, .6605-.006*v), [(.02, .36, .05, .95, None, 0, .2), (.64, .98, .05, .95, None, 0, .2)], th=.010, gap=.004); k.slots('Eye', (.078, -.330, .6625), 3, (.004, .030, .006), (.012, 0, 0), mirror=True)
    # jaws and feathered feelers
    k.prism('steel_worn', 'Eye', [(.052, -.430), (.082, -.470), (.078, -.530), (.030, -.572), (.052, -.520), (.050, -.478), (.026, -.445)], .020, (0, 0, .512), axis='Z', bevel=.004, **M); k.cyl('gunmetal', 'Eye', .013, .030, (.052, -.440, .512), bevel=.003, verts=12, **MN)
    k.tube('gunmetal', 'Eye', [(.098, -.395, .625), (.150, -.440, .668), (.205, -.505, .672)], lambda t: .0075*(1-.4*t), verts=8, **M); k.sphere('steel_worn', 'Eye', .011, (.098, -.395, .625), seg=10, **MN)
    for i in range(4):
        p = Vector((.205-.012*i, -.505+.014*i, .672)); k.tube('brass', 'Eye', [p, p+Vector((.034, -.018, .006)), p+Vector((.060, -.050, .002))], lambda t: .0042*(1-.45*t), verts=6, **M)
    horn = [(0, -.395, .655), (0, -.500, .690), (0, -.610, .765), (0, -.675, .880)]
    k.tube('bone', 'Eye', horn, lambda t: .036*(1-.55*t), verts=10); k.tube('brass', 'Eye', [(.0, -.660, .850), (.030, -.700, .905), (.080, -.715, .955)], lambda t: .017*(1-.75*t), verts=8, **M)
    for i, (p, r) in enumerate((((0, -.405, .658), .043), ((0, -.510, .696), .035), ((0, -.612, .768), .028))):
        with k.along(p, (p[0], p[1]-(.10, .085, .055)[i], p[2]+(.03, .055, .085)[i])): k.cyl('brass', 'Eye', r, .020, bevel=.004, verts=16, **N)
    for i, (p, d, r) in enumerate((((0, -.452, .674), (0, -.10, .036), .0385), ((0, -.560, .728), (0, -.10, .066), .0315), ((0, -.640, .815), (0, -.060, .10), .0245))):        # armour scales along the horn
        with k.along(p, Vector(p)+Vector(d), (1, 0, 0)): k.shell('slate', 'Eye', [(-.026, r*.96, r*.96, -70, 70), (0, r*1.08, r*1.08, -84, 84), (.026, r*1.0, r*1.0, -60, 60)], .006, 5, rot=(0, 0, 180), bevel=.0015, **N)
    k.slots('Eye', (0, -.470, .652), 3, (.022, .006, .008), (0, -.018, .0065))
    k.prism('bone', 'Eye', [(-.470, .690), (-.440, .755), (-.415, .690)], .020, axis='X', bevel=.004)
    # wings: root plates, then the frames
    for r, b in ((W1, 'Wing1_L'), (W2, 'Wing2_L')):
        with k.group(loc=r): k.prism('bone', b, [(.0, -.024), (.075, -.042), (.110, -.020), (.075, .018), (.0, .026)], .020, (0, 0, .004), axis='Z', bevel=.004, **M); k.bolts('steel_worn', b, [(.045, -.012, .014), (.080, -.018, .014)], .0045, **M); k.ring('steel_worn', b, .031, .022, .010, (0, -.026, 0), axis='Y', bevel=.002, verts=16, **MN); k.ring('steel_worn', b, .031, .022, .010, (0, .026, 0), axis='Y', bevel=.002, verts=16, **MN)
    k.cyl('gunmetal', 'Body', .034, .22, (.140, .045, .630), axis='Y', bevel=.008, **M)
    wing(k, 'Wing1_L', W1, [(0, 0), (.20, -.075), (.45, -.115), (.66, -.070), (.72, .010), (.62, .070), (.38, .085), (.16, .055), (0, 0)], [[(.02, 0), (.25, .0), (.50, -.02), (.70, -.01)], [(.24, -.080), (.26, .070)], [(.47, -.110), (.47, .080)]],
      [('deep_teal', [(.06, -.010), (.20, -.062), (.235, -.068), (.240, -.012)]), ('deep_teal', [(.255, -.080), (.455, -.104), (.462, -.030), (.260, -.014)]), ('deep_teal', [(.482, -.104), (.64, -.066), (.690, -.018), (.482, -.030)]), ('slate', [(.08, .010), (.246, .012), (.250, .060), (.17, .046)]), ('slate', [(.266, .012), (.460, -.006), (.460, .072), (.272, .070)]), ('slate', [(.482, -.006), (.695, .002), (.61, .060), (.482, .070)])])
    wing(k, 'Wing2_L', W2, [(0, 0), (.17, -.005), (.38, .045), (.50, .130), (.48, .215), (.36, .225), (.17, .130), (0, 0)], [[(.02, .005), (.20, .055), (.36, .120), (.47, .185)], [(.20, .0), (.19, .130)], [(.37, .045), (.33, .205)]],
      [('deep_teal', [(.07, .008), (.185, .004), (.182, .040)]), ('deep_teal', [(.208, .010), (.355, .050), (.340, .100), (.206, .046)]), ('deep_teal', [(.375, .055), (.485, .135), (.465, .170), (.356, .108)]), ('slate', [(.08, .030), (.180, .060), (.176, .115)]), ('slate', [(.204, .068), (.334, .122), (.318, .190), (.200, .130)]), ('slate', [(.352, .132), (.455, .192), (.440, .210), (.345, .205)])])
    # tucked legs
    for b, p, q, r in (('LegM_L', (.150, .010, .480), (.285, .020, .430), (.245, .060, .290)), ('LegB_L', (.130, .200, .490), (.240, .280, .455), (.215, .380, .320))):
        k.sphere('gunmetal', b, .032, p, seg=12, **M); k.cyl('black_steel', b, .024, .044, q, axis='Y', bevel=.004, verts=12, **M)
        for u, v, w in ((p, q, .026), (q, r, .022)):
            L = (Vector(v)-Vector(u)).length
            with k.along(u, v): k.box('gunmetal', b, (.022, .022, L), (0, 0, L/2), bevel=.003, taper=(.6, .6), **M); k.ring('brass', b, w*1.0, w*.6, .008, (0, 0, L*.90), bevel=.0015, verts=14, **MN); k.cyl('steel_worn', b, w*.55, .050, axis='Y', bevel=.002, verts=10, **MN); k.prism('bone_dark', b, [(w*1.0, L*.30), (w*1.75, L*.52), (w*1.0, L*.56)], .010, axis='Y', bevel=.002, **MN); k.shell('bone', b, [(L*.15, w*.8, w*.8, -30, 210), (L*.45, w*1.2, w*1.2, -40, 220), (L*.85, w*.7, w*.7, -20, 200)], .008, 5, bevel=.002, **M)
        with k.along(r, (r[0]-.01, r[1]+.02, r[2]-.05)): k.prism('steel_worn', b, [(-.010, 0), (.014, 0), (.004, .05), (-.022, .085), (-.012, .045)], .014, axis='Y', bevel=.002, **M)
    k.sphere('gunmetal', 'Body', .052, (A[0]-.02, A[1]+.02, A[2]+.01), seg=14, **M); arm(k, A, B, C, 1., 'bone', 'brass')
    return k.build()
if __name__ == '__main__': main('Runner_Beetle', geo, BONES, hover(hand, own, lean=15, low=(-.222, 3, -7), ride=(0, .05, -.235), ridelean=-16, armfall=(14, -40)), (0, 1, 2, 3, 4, 13), (0, -.05, .58), 2.7, (40, 26))
