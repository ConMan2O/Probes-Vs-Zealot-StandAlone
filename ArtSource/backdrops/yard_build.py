"""Buildings: building ground in a foundry yard at the cliff edge, slabs turned 24 degrees like the building, far works, moonlight."""
from kit import *
TURN = 24; AMBER = (1, .5, .18); MOON = (.55, .7, 1)

def works(x, y, z, s, seed):
    """far factory block as a stepped silhouette with a few small lights"""
    q = random.Random(seed)
    with group((x, y, z), (0, 0, q.uniform(-12, 12)), s):
        for i in range(5):
            w, d, h = q.uniform(2.5, 6), q.uniform(2, 4), q.uniform(3, 9); X = (i - 2) * 3.6; box((w, d, h), (X, 0, h / 2), dark(), bevel=.15); box((w * .6, d * .7, 1.2), (X, 0, h + .6), steel(), bevel=.1)
            for k in range(3): box((q.uniform(.5, 1.2), .1, .22), (X + q.uniform(-w / 2.6, w / 2.6), -d / 2 - .06, q.uniform(1, h - .6)), glow(AMBER, 3 if q.random() < .6 else .8))
        for i in range(2): X = q.uniform(-8, 8); cyl(.7, 15, (X, 1.5, 7.5), dark(), r2=.45); cyl(.6, .5, (X, 1.5, 14.6), steel()); cyl(.12, .2, (X, .9, 13.4), glow((1, .16, .06), 7 if seed in (1, 4) else 0))

def build():
    stand(.022); conc = deck("slab", (.10, .102, .106), .8, crack=.8, tone=.5); st = decal("oil", (.014, .012, .011), .7, .5, blob=True); yel = decal("yellow", (.5, .32, .05), .8, .75, .5); mark = decal("tyremark", (.008, .008, .009), .6, .8, .44, 3, .35, .3, 60)
    rk = rock("cliff", (.06, .064, .072)); hy = paint("hazard", (.36, .23, .045), .6, 0, wear=.4, grime=1); E = 8.4
    with group((0, 0, 0), (0, 0, TURN)):
        for i in range(-4, 7):
            for j in range(-3, 4):
                if j * 2.3 + 1.15 < E: box((2.27, 2.27, .3), (i * 2.3 + .35, j * 2.3 - .3, -.15 + R.uniform(-.008, .008)), conc, (R.uniform(-.15, .15), R.uniform(-.15, .15), 0), .022)
        # building ground: painted square with corner marks, anchor plates, a covered duct
        for a in (-1, 1):
            for b in (-1, 1):
                patch(1.3, .12, (a * 2.45, b * 3.04, .012), yel); patch(.12, 1.3, (a * 3.04, b * 2.45, .0125), yel); box((.5, .5, .035), (a * 2.72, b * 2.72, .014), steel(), bevel=.012); [cyl(.045, .05, (a * 2.72 + c, b * 2.72 + d, .035), plate(), verts=6, bevel=.008) for c in (-.16, .16) for d in (-.16, .16)]
        for k in range(26): box((.56, .44, .03), (-3.95, -6 + k * .46, .006), steel(), bevel=.008)
        for x, y, r in ((-2.4, -1.4, 1.6), (1.9, -2.2, 1.8), (.3, .4, 2.6), (-2.8, 3.6, 2.2), (3.6, 1.2, 1.7)): patch(r, r * 1.2, (x, y, .014), st, r * 80)
        patch(.42, 11, (-1.2, 1, .0135), mark, 9); patch(.42, 11, (.5, .8, .0135), mark, 9)
        # edge: kerb, rail, lamps, stacked goods
        box((40, .42, .34), (3, E + .1, .1), conc, bevel=.05)
        for i in range(-5, 12): box((.09, .09, 1.05), (i * 1.45 + .4, E + .1, .72), steel()); box((.24, .24, .05), (i * 1.45 + .4, E + .1, .29), dark())
        for z in (.75, 1.22): cyl(.035, 26, (4, E + .1, z), steel(), "X")
        for i in range(22): boulder(R.uniform(1., 1.7), ((i - 6) * 1.4, E + R.uniform(1.0, 1.7), -1.5 + R.uniform(-.2, .15)), rk, i % 5, (1.2, 1, 1))
        for x, y, w, h, m in ((3.9, 6.9, 1.5, .8, plate()), (4.1, 7.0, 1.2, 1.5, steel()), (5.9, 7.2, 1.3, 1.1, plate())): box((w, 1, h), (x, y, h / 2), m, (0, 0, 4), .05)
        cyl(.36, 1.05, (7.2, 7.3, .53), plate()); cyl(.36, 1.05, (8.0, 7.5, .53), hy)
        for k, (a, z) in enumerate(((0, .16), (.34, .16), (.17, .44))): cyl(.15, 2.8, (-.3, 6.6 + a, z), steel(), "X")
        for x, z in ((.2, 1), (8.1, 1)):      # lamps on the rail line, light turned down on the ground
            cyl(.06, 3.7, (x, E - .35, 1.85), steel()); box((.3, .3, .3), (x, E - .35, .15), conc); box((.24, .62, .1), (x, E - .6, 3.7), dark()); box((.16, .42, .03), (x, E - .66, 3.64), glow((1, .70, .40), 7)); spot((x, E - .66, 3.58), (x, E - 1.0, 0), 105, (1, .68, .38), 420, .9)
    # gantry leg on the right, tank on the left: dark frames of the view
    for x, y in ((5.1, 8.8), (5.6, 11.6)): box((.34, .34, 7), (x, y, 3.5), steel(), (0, 0, TURN), .03)
    # valley, far works, far cliffs
    def ground(u, v): x, y = (u - .5) * 320, 16 + v * 260; return (x, y, -16 + 5 * fbm(Vector((x * .03, y * .03, 1))) + max(0, abs(x) - 60) * .2)
    sheet(ground, 90, 70, rk)
    for a in ((-8.5, 46, -9, .95, 1), (9.5, 52, -10, 1.15, 2), (-1, 118, -13, 1.6, 3), (31, 120, -13, 1.9, 4), (-30, 125, -12, 2.0, 5)): works(*a)
    def far(u, v): x = (u - .5) * 520; return (x, 230 - 30 * v, -16 + v * (28 + 16 * fbm(Vector((x * .016, 3, v * .6))) + abs(x) * .06))
    sheet(far, 110, 26, rk)
    for i in range(30):
        s = 1 if i % 2 else -1; k = i // 2 % 3; r = R.uniform(2, 3.2); boulder(r, (s * (6.3 + (i // 6) * 2.4 + R.uniform(-.6, .6) - k * .6), 27 + (i // 6) * 3 + R.uniform(-1, 1), (1.4 if s < 0 else 2.2) - r * .8 - k * 3.2), rk, i % 6, (1.1, 1, 1.4), 5, .12)
    m = bpy.data.materials.new("sky"); N = Nodes(m); P = N("ShaderNodeNewGeometry", 0); d = N("ShaderNodeVectorMath", 1, _set={"operation": "DISTANCE"}, i0=P, i1=(-38, 300, 26))
    c = N.noise(P, .02, 7, (1, 1, 2.6)); e = N.math("ADD", N.math("MULTIPLY", N.ramp(d, 0, 130, 1, 0), N.ramp(c, .35, .7, .12, 1.)), N.math("MULTIPLY", N.ramp(d, 2.4, 5, 1, 0), .4))
    N.out(N("ShaderNodeEmission", Color=(.5, .66, .9, 1), Strength=N.math("ADD", N.math("MULTIPLY", e, .34), .03))); box((900, 1, 500), (0, 301, 120), m, bevel=0)
    pool((.70, .82, 1), 7600, (.1, -.5, 0), 48)
    area((-1, 3, 6), (2.2, 9, .6), 2, MOON, 330)
    sun((.32, .55, -.6), MOON, .5, 1.2); world((.012, .02, .035), .6); area((0, 95, -6), (0, 60, 40), 80, (.45, .6, .85), 16000, 16)
    haze(.007, (-160, 13, -17), (160, 229, 26), (.8, .9, 1), .45, (-8, 24)); haze(.008, (-9, -4, .0), (12, 12.8, 6), (.8, .9, 1), .4)
    return dict(mean=.145, vignette=.5, contrast=1.3)
