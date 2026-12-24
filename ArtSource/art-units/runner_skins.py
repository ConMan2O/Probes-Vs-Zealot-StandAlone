"""Probe skins. Each one: paint, eye colour, base parts left out, and its own armour built on the same bones.
Coordinates are the base Probe's (before its 1.19 scale). Parts: fins, antenna, pads (second plate layer), bands (painted lines), wrap = nacelle caps."""
import grim, ac
from math import *
from mathutils import Vector
M = dict(mirror=True); N = dict(detail=False); MN = dict(mirror=True, detail=False)
POD = (.332, .110, .470); FIN = (.112, .165, .612)
def glow(a, b, k): return lambda n, c: dict(color=n.vm('SCALE', ac.hexlin(a), scale=.5), metal=0., rough=.2, emis=n.vm('SCALE', n.mix(n.ramp(n.noise(c['co'], 9, 3), .35, .7), ac.hexlin(a), ac.hexlin(b)), scale=k), height=0.)
ac.CUSTOM['soulglow'] = glow('3aa0ff', 'd8f0ff', .6)          # replaced per skin
grim.METAL['gilt'] = ('9a6d22', .30, 'ffdf98', .45)
def hinge(k): k.cyl('gunmetal', 'Fin_L', .026, .115, (0, .02, 0), axis='Y', bevel=.005, verts=16, **MN); k.piston('Body', 'Fin_L', (-.045, .045, -.045), (.060, .085, -.006), .0085, **M)
def blade(k, role, pts, th, z=0, bone='Fin_L', bevel=.005, **a): k.prism(role, bone, pts, th, (0, 0, z), axis='Z', bevel=bevel, **{**M, **a})
def lying(pts, d): return pts

def arctic(k):
    with k.group(loc=FIN, rot=(0, -58, 0)):          # square stabilisers, almost upright
        hinge(k); blade(k, 'gunmetal', [(0, -.05), (.10, -.02), (.21, .13), (.21, .27), (.04, .24), (-.01, .08)], .018); blade(k, 'bone', [(.03, -.04), (.10, -.01), (.20, .13), (.20, .16), (.03, .15)], .034, .001); blade(k, 'slate', [(.035, .165), (.20, .175), (.23, .29), (.045, .255)], .034, .001)
    # thick insulated collar behind the head and a second one at the back
    for y, w, h, d in ((-.155, .262, .705, .085), (.205, .225, .700, .060)):
        k.prism('bone', 'Body', [(-w, .47), (-w, .60), (-w*.60, h), (w*.60, h), (w, .60), (w, .47), (w-.045, .47), (w-.050, .585), (w*.53, h-.040), (-w*.53, h-.040), (-w+.050, .585), (-w+.045, .47)], d, (0, y, 0), axis='Y', bevel=.014)
        k.box('slate', 'Body', (w*.70, d*1.10, .020), (0, y, h-.002), bevel=.006)
    # heater drums on the tail, skis under the belly
    for x in (-1, 1): k.lathe('slate', 'Body', [(0, -.12), (.036, -.115), (.050, -.095), (.050, .095), (.036, .115), (0, .12)], (x*.105, .345, .640), axis='Y', verts=20); [k.ring('steel_worn', 'Body', .055, .046, .020, (x*.105, .345+o, .640), axis='Y', bevel=.003) for o in (-.055, .055)]
    k.prism('bone', 'Body', [(-.46, .335), (-.36, .235), (.40, .235), (.42, .255), (-.35, .257), (-.44, .345)], .075, (.185, 0, 0), axis='X', bevel=.006, **M); k.prism('slate', 'Body', [(-.30, .232), (.34, .232), (.34, .262), (-.30, .262)], .030, (.185, 0, 0), axis='X', bevel=.003, **M)
    for y in (-.12, .16): k.piston('Body', 'Body', (.12, y, .36), (.185, y, .262), .012, **M)
    k.prism('bone', 'Eye', [(-.150, -.30), (-.105, -.425), (.105, -.425), (.150, -.30), (.12, -.25), (-.12, -.25)], .030, (0, 0, .600), axis='Z', bevel=.010); k.box('slate', 'Eye', (.16, .022, .036), (0, -.418, .600), bevel=.006)
    with k.group(loc=POD): k.box('bone', 'Pod_L', (.17, .21, .050), (0, .02, .092), bevel=.016, **M); k.box('slate', 'Pod_L', (.11, .030, .058), (0, .02, .094), bevel=.006, **M)
    for x in (-.05, -.10): k.tube('black_steel', 'Antenna', [(x, .235, .65), (x-.005, .25, .86)], .0065); k.cyl('lamp_amber', 'Antenna', .011, .026, (x-.005, .25, .868), bevel=.003, verts=10, **N)

def stealth(k):
    # one folded black kite: four flat facets over the whole machine, no aerials, a lit slit
    def facet(bone, V, th=.018, role='bone'):
        P = [Vector(v) for v in V]; n = (P[1]-P[0]).cross(P[2]-P[0]).normalized(); n = n if n.z > 0 else -n; m = len(P); k.mesh(role, bone, [tuple(p) for p in P]+[tuple(p-n*th) for p in P], [tuple(range(m)), tuple(range(2*m-1, m-1, -1))]+[(i, i+m, (i+1) % m+m, (i+1) % m) for i in range(m)], bevel=.004, mirror=True)
    facet('Shell_L', [(.050, -.27, .640), (.050, .06, .725), (.250, .10, .655), (.215, -.20, .600)]); facet('Shell_L', [(.050, .07, .725), (.050, .34, .640), (.190, .40, .610), (.250, .11, .655)], role='bone_dark')
    facet('Shell_L', [(.258, .09, .652), (.200, .40, .606), (.530, .46, .500), (.500, .30, .520)], role='bone_dark'); facet('Shell_L', [(.222, -.20, .598), (.256, .08, .654), (.495, .285, .522), (.400, .02, .540)])
    for a, b in (((.405, .010, .546), (.506, .285, .527)), ((.506, .290, .527), (.534, .455, .507))): k.tube('soulglow', 'Shell_L', [a, b], .0045, smooth=False, **M)
    with k.group(loc=(.095, .30, .625), rot=(0, -52, 0)): k.cyl('gunmetal', 'Fin_L', .020, .10, axis='Y', bevel=.004, **MN); k.prism('bone', 'Fin_L', [(0, -.05), (.05, -.05), (.24, .16), (.24, .21), (.0, .07)], .016, axis='Z', bevel=.004, **M)
    facet('Eye', [(.0, -.470, .515), (.0, -.20, .650), (.130, -.19, .610), (.105, -.35, .545)]); facet('Eye', [(.012, -.470, .512), (.108, -.350, .542), (.125, -.24, .47), (.090, -.33, .44)], role='bone_dark')
    k.box('soulglow', 'Eye', (.13, .012, .010), (0, -.392, .492), bevel=.002, **N)
    k.box('bone_dark', 'Body', (.085, .52, .030), (0, .04, .706), bevel=.008); k.box('soulglow', 'Core', (.012, .24, .006), (0, .0, .723), bevel=.001, **N)
    k.cyl('gunmetal', 'Antenna', .010, .02, (-.062, .24, .62), bevel=.003, **N)

def paragon(k):
    with k.group(loc=FIN, rot=(0, -24, 0)):          # three feathers a side
        hinge(k)
        for i, (a, L, z) in enumerate(((0, 1.12, .010), (-24, 1.0, .0), (-50, .82, -.010))):
            with k.group(rot=(0, 0, a), loc=(0, 0, z*1.6)):
                blade(k, 'gilt', [(-.004, -.03), (.055, -.03), (.150*L, .20*L), (.185*L, .47*L), (.110*L, .30*L), (.0, .08)], .014); blade(k, 'bone', [(.012, -.035), (.050, -.025), (.140*L, .20*L), (.166*L, .39*L), (.105*L, .27*L), (.016, .07)], .024, .001)
    # broken halo carried behind the head
    with k.group(loc=(0, .235, .800), rot=(62, 0, 0)):
        for i in range(4): k.ring('gilt', 'Antenna', .205, .170, .026, bevel=.005, verts=40, arc=(90*i+8, 90*i+82)); k.ring('soulglow', 'Antenna', .166, .158, .012, bevel=0, verts=40, arc=(90*i+12, 90*i+78), **N)
        for i in range(8):
            with k.group(rot=(0, 0, 45*i+22.5)): k.prism('gilt', 'Antenna', [(.200, -.016), (.275 if i % 2 else .245, 0), (.200, .016)], .014, axis='Z', bevel=.003)
    k.tube('gunmetal', 'Antenna', [(0, .25, .62), (0, .30, .68), (0, .275, .71)], .014)
    k.prism('gilt', 'Eye', [(-.440, .560), (-.350, .665), (-.170, .700), (-.215, .610), (-.36, .575)], .030, axis='X', bevel=.007)          # crest
    k.prism('gilt', 'Eye', [(.040, -.425), (.125, -.350), (.165, -.215), (.140, -.215), (.100, -.330), (.040, -.390)], .034, (0, 0, .590), axis='Z', bevel=.006, **M)
    with k.group(loc=(POD[0], POD[1], POD[2]+.055), rot=(0, 13, 0)):          # pauldrons: two stacked arrow plates with gilt edges
        A = [(-.100, -.150), (.020, -.235), (.135, -.130), (.165, .080), (.090, .260), (-.070, .190)]
        for f, z, t in ((1., 0, .022), (.70, .030, .022)): k.prism('gilt', 'Pod_L', [(x*f, y*f) for x, y in A], t, (0, 0, z), axis='Z', bevel=.005, **M); k.prism('bone', 'Pod_L', [(x*f*.88, y*f*.90) for x, y in A], t, (0, 0, z+.011), axis='Z', bevel=.006, **M)
        k.box('soulglow', 'Pod_L', (.012, .16, .010), (.015, .01, .056), bevel=.001, **MN)
    k.surface('gilt', 'Shell_L', k.back, [(.556, .575, .06, .93, None, .020, .1), (.735, .755, .06, .90, None, .018, .1)], th=.012, gap=.002, **MN)
    k.ring('gilt', 'ArmB_L', .068, .050, .024, (.234, -.375, .335), (62, 0, -20), bevel=.004, **M)

def rust(k):
    # scrapyard repairs: one good fin, one snapped, odd plates, a smoking stack
    for s, b in ((1, 'Fin_L'), (-1, 'Fin_R')):
        with k.group(loc=(s*FIN[0], *FIN[1:]), rot=(0, -30*s, 0)):
            k.cyl('gunmetal', b, .026, .115, (0, .02, 0), axis='Y', bevel=.005); f = lambda P: [(s*x, y) for x, y in (P if s > 0 else P[::-1])]
            if s > 0:
                k.prism('gunmetal', b, f([(-.010, -.030), (.045, -.030), (.150, .160), (.250, .420), (.170, .300), (.060, .120), (-.010, .075)]), .016, axis='Z', bevel=.004); k.prism('slate', b, f([(.030, -.045), (.075, -.040), (.150, .10), (.110, .150), (.050, .06)]), .024, (0, 0, .003), axis='Z', bevel=.005); k.prism('bone', b, f([(.115, .160), (.155, .110), (.215, .245), (.180, .290)]), .026, (0, 0, .003), axis='Z', bevel=.005)
            else: k.prism('gunmetal', b, f([(-.010, -.030), (.045, -.030), (.120, .095), (.075, .110), (.085, .150), (.040, .118), (-.010, .075)]), .018, axis='Z', bevel=.004)
    k.cyl('burnt', 'Body', .034, .26, (-.115, .245, .735), (-8, 0, 0), bevel=.005, verts=16); k.ring('gunmetal', 'Body', .042, .030, .035, (-.115, .263, .860), (-8, 0, 0), bevel=.004); k.cyl('char', 'Body', .030, .010, (-.115, .264, .870), (-8, 0, 0), bevel=0, **N); k.cyl('gunmetal', 'Body', .046, .05, (-.115, .232, .640), (-8, 0, 0), bevel=.006)
    k.box('burnt', 'Body', (.10, .006, .02), (-.115, .235, .70), (-8, 0, 0), bevel=0, **N)
    bk = k.back
    k.surface('slate', 'Shell_L', bk, [(.60, .74, .40, .60, None, .022, .06)], th=.010, gap=0); k.bolts('steel_worn', 'Shell_L', [Vector(bk(u, v))+Vector((0, 0, .026)) for u, v in ((.615, .42), (.615, .58), (.725, .42), (.725, .58))], .008, (.3, 0, 1))
    k.surface('bone_dark', 'Shell_R', bk, [(.255, .42, .12, .29, None, .018, .04)], th=.010, gap=0); k.bolts('steel_worn', 'Shell_R', [Vector(bk(u, v))+Vector((0, 0, .022)) for u, v in ((.275, .14), (.275, .27), (.405, .14), (.405, .27))], .008, (-.3, 0, 1))
    k.surface('steel_worn', 'Shell_R', bk, [(.22, .36, .50, .68, None, .020, .10)], th=.010, gap=0)
    # ram bar, round search lamp, tool drum
    k.tube('burnt', 'Eye', [(.115, -.23, .420), (.115, -.40, .425), (.060, -.440, .425), (-.060, -.440, .425), (-.115, -.40, .425), (-.115, -.23, .420)], .015); k.tube('burnt', 'Eye', [(.062, -.44, .425), (.066, -.425, .520), (.060, -.36, .600)], .011, **M)
    k.box('gunmetal', 'Body', (.110, .055, .060), (.150, -.190, .690), (-8, 0, 0), bevel=.010); k.box('soulglow', 'Body', (.084, .008, .030), (.150, -.220, .690), (-8, 0, 0), bevel=0, **N); k.box('burnt', 'Body', (.124, .080, .010), (.150, -.200, .725), (-8, 0, 0), bevel=.003); k.tube('gunmetal', 'Body', [(.150, -.17, .60), (.150, -.18, .67)], .014)
    k.tube('black_steel', 'Antenna', [(-.04, .215, .62), (-.03, .24, .76), (.03, .30, .82), (.02, .36, .93)], .0055); k.tube('black_steel', 'Antenna', [(-.01, .215, .62), (.03, .25, .70), (.05, .33, .72)], .0055)
    with k.group(loc=POD): k.box('slate', 'Pod_L', (.13, .16, .014), (.0, .04, .088), (0, 0, 7), bevel=.003); k.box('bone_dark', 'Pod_R', (.15, .12, .014), (-2*POD[0], .01, .088), (0, 0, -9), bevel=.003)

def hazard(k):
    # works machine: roll cage, flashing lamps, push bar, big fists
    for y in (-.13, .17): k.tube('bone', 'Body', [(.262, y, .480), (.268, y, .620), (.205, y, .765), (-.205, y, .765), (-.268, y, .620), (-.262, y, .480)], .017, steps=3); [k.cyl('black_steel', 'Body', .025, .035, (x*.262, y, .50), bevel=.004) for x in (-1, 1)]
    k.tube('bone', 'Body', [(.205, -.13, .765), (.205, .17, .765)], .015, smooth=False, **M); k.tube('bone', 'Body', [(.205, .17, .765), (.170, .33, .60)], .015, smooth=False, **M)
    for x in (-1, 1): k.cyl('black_steel', 'Body', .034, .020, (x*.13, .02, .775), bevel=.004); k.box('lamp_amber', 'Body', (.085, .030, .022), (x*.13, .02, .790), bevel=.004, **N)
    k.box('black_steel', 'Body', (.42, .06, .022), (0, .02, .765), bevel=.006)
    k.prism('bone', 'Eye', [(-.165, .375), (-.165, .465), (-.12, .485), (.12, .485), (.165, .465), (.165, .375), (.12, .355), (-.12, .355)], .040, (0, -.440, -.02), axis='Y', bevel=.010)
    for i in range(-2, 3): k.prism('slate_dark', 'Eye', [(.050*i-.026, .336), (.050*i-.002, .336), (.050*i+.030, .464), (.050*i+.006, .464)], .044, (0, -.440, 0), axis='Y', bevel=.001, **N)
    k.box('gunmetal', 'Eye', (.030, .16, .030), (.105, -.355, .400), bevel=.005, **M)
    with k.group(loc=(.112, .165, .612), rot=(0, -14, 0)): hinge(k); blade(k, 'slate_dark', [(0, -.05), (.10, -.05), (.17, .06), (.17, .24), (.06, .24), (.0, .10)], .026); blade(k, 'bone', [(.02, .10), (.17, .12), (.17, .155), (.03, .135)], .030, .001)
    with k.group(loc=POD):
        k.box('bone', 'Pod_L', (.215, .28, .050), (.0, .02, .088), bevel=.014, taper=(.86, .88), **M)
        for i in range(-2, 3): k.prism('slate_dark', 'Pod_L', [(-.088, .05*i-.02), (.088, .05*i+.012), (.088, .05*i+.036), (-.088, .05*i+.004)], .054, (0, .02, .0885), axis='Z', bevel=.001, **MN)
        k.box('black_steel', 'Pod_L', (.040, .30, .075), (.125, .02, .015), bevel=.012, **M)
    with k.along((.285, -.255, .365), (.205, -.455, .315)): k.box('bone', 'ArmB_L', (.120, .125, .125), (.010, 0, .105), bevel=.018, taper=(.85, .85), **M); k.box('slate_dark', 'ArmB_L', (.125, .130, .024), (.010, 0, .105), bevel=.004, **M)
    k.tube('black_steel', 'Antenna', [(-.06, .30, .62), (-.065, .33, .80)], .008); k.box('bone', 'Antenna', (.07, .006, .045), (-.030, .333, .79), bevel=.002)

def scout(k):
    with k.group(loc=FIN, rot=(0, -13, 0)):          # long glider wings
        hinge(k); blade(k, 'gunmetal', [(0, -.04), (.07, -.05), (.44, .19), (.50, .34), (.38, .285), (.02, .10)], .012); blade(k, 'bone', [(.04, -.055), (.075, -.055), (.42, .165), (.47, .275), (.36, .21), (.05, .045)], .022, .001); blade(k, 'mark_teal', [(.30, .100), (.34, .125), (.385, .225), (.34, .200)], .026, .001, bevel=.002, detail=False)
    # tracking dish on a mast
    with k.group(loc=(-.03, .235, .845), rot=(48, 0, 20), scale=.76):
        k.lathe('bone_dark', 'Antenna', [(0, -.030), (.06, -.022), (.115, .004), (.155, .046), (.148, .050), (.108, .012), (.055, -.010), (0, -.018)], verts=30); k.tube('gunmetal', 'Antenna', [(0, 0, -.02), (0, 0, .095)], .006, smooth=False); k.sphere('soulglow', 'Antenna', .012, (0, 0, .10), seg=12); k.cyl('gunmetal', 'Antenna', .036, .040, (0, 0, -.045), bevel=.006)
        for i in range(3):
            with k.group(rot=(0, 0, 120*i)): k.tube('gunmetal', 'Antenna', [(.125, 0, .022), (0, 0, .092)], .0035, smooth=False)
    k.tube('gunmetal', 'Antenna', [(-.03, .215, .62), (-.03, .225, .80)], .013, smooth=False)
    k.tube('black_steel', 'Body', [(.115, .235, .60), (.150, .30, .80), (.160, .40, 1.00)], .0045); k.tube('black_steel', 'Body', [(.085, .245, .60), (.100, .31, .76), (.105, .38, .90)], .0045)
    for x in (-1, 1): k.lens('Eye', .036, (x*.058, -.372, .612), (6, 0, 0), glow='lens_cyan')          # goggles pushed up
    k.box('gunmetal', 'Eye', (.24, .035, .030), (0, -.330, .612), bevel=.008)
    k.cyl('slate', 'Body', .052, .30, (0, .325, .640), axis='X', bevel=.014, verts=20)
    for x in (-.09, .09): k.ring('black_steel', 'Body', .056, .048, .020, (x, .325, .640), axis='X', bevel=.002)
    for y, z in ((-.06, .47), (.05, .465)): k.box('slate', 'Body', (.050, .095, .085), (.232, y, z), bevel=.012, **M); k.box('slate_dark', 'Body', (.056, .100, .030), (.233, y, z+.034), bevel=.008, **M)
    with k.group(loc=POD): k.tube('gunmetal', 'Pod_L', [(.06, -.16, .05), (.06, -.05, .105), (.06, .12, .105), (.06, .19, .04)], .008, **M)

def aegis(k):
    # guardian: a tower shield on each flank and a tall crest
    with k.group(loc=(POD[0]+.135, POD[1]-.02, POD[2]+.060), rot=(0, -38, 0)):
        O = [(-.360, .020), (-.235, .135), (.0, .160), (.200, .135), (.270, .020), (.215, -.150), (.0, -.215), (-.235, -.130)]; S = lambda s, dy=0: [(y*s+dy, z*s) for y, z in O]
        k.prism('gunmetal', 'Pod_L', S(1.), .024, axis='X', bevel=.006, **M); k.prism('slate', 'Pod_L', S(.96), .030, (.010, 0, 0), axis='X', bevel=.008, **M)
        for s0, r in ((1, 'bone'), (-1, 'bone')): k.prism(r, 'Pod_L', [(y*.80, z*.80+.008*s0) for y, z in (O[:5] if s0 > 0 else O[4:]+O[:1])], .030, (.022, 0, 0), axis='X', bevel=.008, **M)
        k.box('mark_teal', 'Pod_L', (.014, .46, .014), (.034, -.02, 0), bevel=.002, **MN); k.prism('gilt', 'Pod_L', [(-.110, 0), (-.030, .050), (.090, 0), (-.030, -.050)], .034, (.036, 0, 0), axis='X', bevel=.007, **M); k.box('soulglow', 'Pod_L', (.040, .070, .010), (.036, -.010, 0), bevel=.001, **MN)
    for z in (-.05, .06): k.box('gunmetal', 'Pod_L', (.10, .05, .035), (POD[0]+.10, POD[1], POD[2]+z), bevel=.006, **M)
    k.prism('slate', 'Eye', [(-.420, .575), (-.330, .720), (-.060, .770), (-.130, .650), (-.300, .600)], .034, axis='X', bevel=.008); k.prism('gilt', 'Eye', [(-.425, .570), (-.300, .640), (-.150, .650), (-.300, .590)], .046, axis='X', bevel=.005)
    k.prism('bone', 'Eye', [(.030, -.430), (.135, -.360), (.175, -.215), (.115, -.205), (.030, -.300)], .036, (0, 0, .592), axis='Z', bevel=.010, **M)
    with k.group(loc=FIN, rot=(0, -40, 0)): hinge(k); blade(k, 'gunmetal', [(0, -.04), (.09, -.04), (.19, .12), (.19, .23), (.05, .20), (0, .08)], .020); blade(k, 'bone', [(.02, -.045), (.095, -.035), (.20, .12), (.20, .20), (.05, .15)], .036, .001)
    k.surface('slate', 'Shell_L', k.back, [(.555, .765, .36, .43, None, .024, .10), (.555, .745, .60, .66, None, .022, .10)], th=.014, gap=.004, **M)
    A = (.150, -.170, .430); k.shell('bone', 'ArmA_L', [(-.065, .070, .080, -10, 190, 0, A[0]), (.0, .100, .105, -15, 195, 0, A[0]), (.060, .070, .078, -5, 185, 0, A[0])], .018, 10, loc=(.012, A[1], A[2]), bevel=.005, **M); k.shell('gilt', 'ArmA_L', [(-.014, .106, .111, 0, 180, 0, A[0]), (.014, .106, .111, 0, 180, 0, A[0])], .008, 10, loc=(.012, A[1], A[2]), bevel=.002, hard=True, **MN)
    k.tube('black_steel', 'Antenna', [(-.06, .22, .62), (-.065, .25, .80)], .0065); k.sphere('lamp_amber', 'Antenna', .009, (-.065, .25, .805), seg=10)

def nova(k):
    # crystal grown through the armour; broken energy rings turn round both nacelles
    def shard(bone, at, d, L, r, **a):
        p = Vector(at); q = p+Vector(d).normalized()*L
        with k.along(p, q): k.lathe('soulglow', bone, [(0, -L*.12), (r*.75, -L*.05), (r, L*.30), (r*.62, L*.72), (0, L)], verts=5, **{**MN, **a})
    for at, d, L, r in (((.10, .20, .62), (.35, .75, .62), .34, .040), ((.155, .14, .62), (.75, .50, .55), .26, .034), ((.06, .27, .60), (.12, .95, .45), .27, .030), ((.19, .02, .60), (.95, .05, .60), .16, .026), ((.12, -.03, .64), (.45, -.10, 1.), .13, .022)): shard('Fin_L' if at[1] > .1 else 'Shell_L', at, d, L, r)
    k.cyl('gunmetal', 'Fin_L', .050, .05, (.108, .185, .615), (20, 30, 0), bevel=.008, **M)
    with k.group(loc=POD):
        for i in range(3): k.ring('soulglow', 'Rotor_L', .186, .172, .012, (0, .0, .030), bevel=.002, verts=40, arc=(120*i+10, 120*i+92), **MN); k.ring('gunmetal', 'Rotor_L', .194, .180, .022, (0, 0, .030), bevel=.004, verts=40, arc=(120*i+14, 120*i+40), **MN)
        shard('Pod_L', (0, .04, .07), (.25, .55, .8), .15, .026)
    k.prism('bone', 'Eye', [(-.095, -.21), (-.145, -.33), (-.040, -.475), (.040, -.475), (.145, -.33), (.095, -.21)], .026, (0, 0, .598), axis='Z', bevel=.008); shard('Eye', (0, -.36, .60), (0, .62, .75), .17, .024, mirror=False); shard('Eye', (.075, -.32, .60), (.55, .55, .6), .11, .018)
    k.box('soulglow', 'Eye', (.17, .010, .008), (0, -.432, .584), bevel=.001, **N)
    k.cyl('gunmetal', 'Antenna', .012, .03, (-.063, .22, .625), bevel=.003, **N)

SK = {
 'Arctic': dict(fn=arctic, skip=('fins', 'antenna', 'pads'), paint=dict(bone='aab3b7', bone_dark='6f7b82', slate='1f4560', slate_dark='182630', mark_teal='236a92'), lens=('48bfff', 'eefaff'), line=('48bfff', 'eefaff', .5)),
 'Stealth': dict(fn=stealth, skip=('fins', 'antenna', 'pads', 'bands', 'wraps'), paint=dict(bone='30353e', bone_dark='22262d', slate='1a1d22', slate_dark='121417', mark_teal='43367e'), lens=('7a4cff', 'e6dcff'), line=('7a4cff', 'c0a8ff', .8)),
 'Paragon': dict(fn=paragon, skip=('fins', 'antenna', 'bands'), paint=dict(bone='bdb6a4', bone_dark='9d9789', slate='4a4438', slate_dark='23222a', mark_teal='a8761f'), lens=('ffae30', 'fff2cc'), line=('ffb038', 'fff0c0', .9)),
 'Rust': dict(fn=rust, skip=('fins', 'antenna', 'bands'), paint=dict(bone='6a3a20', bone_dark='493024', slate='45544f', slate_dark='2b2622', mark_teal='8a5a2a'), lens=('ff8a24', 'ffe2b8'), line=('ffc070', 'fff2d8', 1.)),
 'Hazard': dict(fn=hazard, skip=('fins', 'antenna', 'bands', 'wraps'), paint=dict(bone='a07310', bone_dark='35373a', slate='35373a', slate_dark='16171a', mark_teal='16171a'), lens=('ff9a18', 'fff0c8'), line=('ff9a18', 'fff0c8', .8)),
 'Scout': dict(fn=scout, skip=('fins', 'antenna'), paint=dict(bone='6d6647', bone_dark='474531', slate='3d4a30', slate_dark='262a20', mark_teal='a08f5c'), lens=('58e860', 'ecffe4'), line=('58e860', 'ecffe4', .8)),
 'Aegis': dict(fn=aegis, skip=('fins', 'antenna'), paint=dict(bone='324a66', bone_dark='233446', slate='8b959b', slate_dark='1a2028', mark_teal='8a6420'), lens=('38b0ff', 'e8f8ff'), line=('48b8ff', 'e8f8ff', .9)),
 'Nova': dict(fn=nova, skip=('fins', 'antenna', 'bands'), paint=dict(bone='2f294a', bone_dark='221d38', slate='3f3560', slate_dark='17142a', mark_teal='9a40c8'), lens=('ff48c8', 'ffe4f8'), line=('a01ce0', 'e86cf0', .55)),
}
def dye(skin):
    """call before the geometry is built"""
    d = SK[skin]
    for r, c in d['paint'].items(): grim.PAINT[r] = (c, *grim.PAINT[r][1:])
    if skin == 'Paragon' or skin == 'Stealth':
        for r in ('bone', 'bone_dark'): p = grim.PAINT[r]; grim.PAINT[r] = (p[0], p[1]-.14, p[2], .7, .55, .4)          # kept clean
    if skin == 'Rust':
        for r in ('bone', 'bone_dark', 'slate'): p = grim.PAINT[r]; grim.PAINT[r] = (p[0], .72, '2e1a10', 1.0, .95, 1.)
    ac.GLOWS['lens_cyan'] = d['lens']; ac.GLOWS['glow_dim'] = (d['lens'][0], d['lens'][0]); ac.CUSTOM['soulglow'] = glow(*d['line'])
