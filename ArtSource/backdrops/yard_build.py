"""Night foundry yard seen from slightly above: slab ground, cliff edge, far structure lights, haze, moonlight."""
from kit import *
AMBER = (1, .5, .18); MOON = (.55, .7, 1)

def lamp(x, y, z=0, h=3.4, on=True):
    with group((x, y, z)): cyl(.07, h, (0, 0, h / 2), steel()); box((.5, .5, .25), (0, 0, .12), concrete()); box((.5, .22, .12), (.18, 0, h), dark()); on and box((.36, .16, .03), (.2, 0, h - .07), glow((1, .72, .42), 14)); on and spot((.2, 0, h - .12), (.3, 0, 0), 100, (1, .72, .42), 420, .8)

def works(x, y, z, s, seed):
    """far factory block as a stepped silhouette with a few small lights"""
    q = random.Random(seed)
    with group((x, y, z), (0, 0, q.uniform(-12, 12)), s):
        for i in range(5):
            w, d, h = q.uniform(2.5, 6), q.uniform(2, 4), q.uniform(3, 9); X = (i - 2) * 3.6; box((w, d, h), (X, 0, h / 2), dark(), bevel=.15); box((w * .6, d * .7, 1.2), (X, 0, h + .6), steel(), bevel=.1)
            for k in range(3): box((q.uniform(.5, 1.2), .1, .22), (X + q.uniform(-w / 2.6, w / 2.6), -d / 2 - .06, q.uniform(1, h - .6)), glow(AMBER, 3 if q.random() < .6 else .8))
        for i in range(2): X = q.uniform(-8, 8); cyl(.7, 15, (X, 1.5, 7.5), dark(), r2=.45); cyl(.6, .5, (X, 1.5, 14.6), steel()); cyl(.12, .2, (X, .9, 13.4), glow((1, .16, .06), 30))

def build():
    camera((-1.2, -6.2, 3.7), (.3, 10, .5), 34, 6.8, .009)
    for i in range(-6, 7):
        for j in range(-3, 5): box((1.96, 1.96, .3), (i * 2 + .3, j * 2 + .4, -.15 + R.uniform(-.012, .012)), concrete(), (R.uniform(-.3, .3), R.uniform(-.3, .3), 0), .035)
    rk = rock("cliff", (.06, .064, .072)); edge = 9.3
    for i in range(16): boulder(R.uniform(1.1, 1.9), ((i - 8) * 1.7, edge + R.uniform(.2, .9), -1.3 + R.uniform(-.2, .15)), rk, i % 5, (1.2, 1, 1))
    for i in range(-8, 3):
        x = i * 1.5; box((.12, .12, 1.0), (x, 8.7, .5), steel()); box((.2, .2, .12), (x, 8.7, .05), dark())
    for z in (.55, .98): cyl(.04, 15, (-4.5, 8.7, z), steel(), "X")
    # valley, far works, far cliffs
    def ground(u, v): x, y = (u - .5) * 320, 14 + v * 260; return (x, y, -16 + 5 * fbm(Vector((x * .03, y * .03, 1))) + max(0, abs(x) - 60) * .2)
    sheet(ground, 90, 70, rk)
    for a in ((-24, 52, -13, 1.5, 1), (24, 62, -13, 1.8, 2), (-2, 118, -13, 1.9, 3), (62, 120, -13, 2.2, 4), (-70, 125, -12, 2.3, 5)): works(*a)
    def far(u, v): x = (u - .5) * 520; return (x, 230 - 30 * v, -16 + v * (34 + 18 * fbm(Vector((x * .012, 3, v * .6))) + abs(x) * .06))
    sheet(far, 110, 26, rk)
    # sky with a veiled moon
    m = bpy.data.materials.new("sky"); N = Nodes(m); P = N("ShaderNodeNewGeometry", 0); d = N("ShaderNodeVectorMath", 1, _set={"operation": "DISTANCE"}, i0=P, i1=(-62, 300, 84))
    c = N.noise(P, .012, 7, (1, 1, 2.6)); e = N.math("ADD", N.math("MULTIPLY", N.ramp(d, 0, 190, 1, 0), N.ramp(c, .35, .7, .12, 1.)), N.math("MULTIPLY", N.ramp(d, 5, 11, 1, 0), .8))
    N.out(N("ShaderNodeEmission", Color=(.5, .66, .9, 1), Strength=N.math("ADD", N.math("MULTIPLY", e, 1.1), .05))); box((900, 1, 500), (0, 301, 120), m, bevel=0)
    # rock bluffs across the gap with works on top
    def bluff(sx, y0, top, seed):
        for i in range(26):
            k = i % 3; r = R.uniform(3.2, 5.2) * (1 + .25 * k); x = sx * (8.5 + (i // 3) * 4.6 + R.uniform(-1, 1) + (2 - k) * -1.2)
            boulder(r, (x, y0 + (2 - k) * -1.6 + R.uniform(-.8, .8), top - r * .8 - (2 - k) * 5.5 + R.uniform(-.5, .5)), rk, (i + seed) % 6, (1.1, 1, 1.5), 5, .12)
    bluff(-1, 24, 2.6, 3); bluff(1, 27, 3.4, 4); works(-15, 33, 1.6, .62, 7); works(19, 40, 2.4, .7, 8)
    area((-6, 14, 12), (-22, 30, -4), 8, MOON, 7000); area((4, 16, 14), (22, 36, -2), 8, MOON, 8000); spot((1.5, 5, 11), (0, .6, 0), 50, MOON, 5200, .9, .8)
    # floor: furnace channel, drain grates, tyre marks, wet patches
    for x in (-2.9, 3.5): box((.5, 15, .02), (x, 1.5, .012), steel(), bevel=.004); [box((.42, .05, .03), (x, -5 + k * .3, .02), dark(), bevel=.004) for k in range(46)]
    # near sides: tanks, pipes, gantry
    for x, y, r, h in ((-6.9, 6.6, 1.2, 3.0), (6.9, 7.0, 1.3, 4.0)):
        cyl(r, h, (x, y, h / 2), plate(), bevel=.12, verts=48); [cyl(r + .05, .12, (x, y, z), steel(), verts=48) for z in (.4, h * .5, h - .4)]; cyl(r * .6, .4, (x, y, h + .15), steel())
    for z in (.35, .7): tube([(-9, 7.4, z), (-6, 7.4, z), (-4.9, 7.4, z), (-4.7, 7.9, z), (-4.7, 9, z)], .13, steel())
    for x in (4.3, 7.4):
        for y in (3.2, 6.0): box((.28, .28, 4.6), (x, y, 2.3), steel(), bevel=.03)
        box((.3, 3.6, .4), (x, 4.6, 4.6), plate())
    box((4.6, .5, .5), (5.6, 4.4, 5.0), plate(), bevel=.04); chain([(5.2, 4.4, 4.8), (5.2, 4.4, 2.6)], .1, steel()); box((.5, .4, .4), (5.2, 4.4, 2.4), dark())
    box((1.5, 1.1, 1), (4.6, 2.6, .5), plate(), (0, 0, 14), .05)
    for x, y, r, k in ((-9.6, 8.4, 3.0, 1), (-8.2, 10.6, 2.6, 2), (-11, 11, 4.4, 3), (10.8, 10.4, 3.2, 4), (5.4, 9.9, 1.5, 2), (7.4, 10.3, 2.1, 5)): boulder(r, (x, y, .3), rk, k, (1, 1, 1.25), 5)
    with group((-6.5, 4.6, 0), (0, 0, -14)):      # small casting furnace
        box((3.2, 2.6, 3.0), (0, 0, 1.5), plate(), bevel=.12); box((2.4, 1.9, 1), (0, 0, 3.4), steel(), bevel=.1); cyl(.45, 3.5, (-.4, .3, 5), steel()); box((.1, 1.3, .5), (1.62, 0, .95), glow((1, .3, .07), 5)); [box((.14, .07, .56), (1.66, a, .95), dark()) for a in (-.4, 0, .4)]; area((1.8, 0, 1), (5, .4, 0), .6, (1, .38, .12), 420, 1.3); area((0, -3, 5), (0, 0, 1.5), 1, (.6, .72, 1), 260)
    area((3.4, .2, 5.5), (6.2, 4.6, 2), 1.2, (.6, .72, 1), 900); lamp(-3.3, 8.0); lamp(3.5, 7.9)
    sun((.32, -.75, -.5), MOON, 6, 1.2); world((.012, .02, .035), 1); area((-2, -7, 6), (0, 3, 0), 5, MOON, 500)
    area((0, 60, 1), (0, 0, 12), 60, (.45, .6, .85), 42000, 16)
    haze(.008, (-160, 9.9, -17), (160, 229, 26), (.8, .9, 1), .45, (-8, 24)); haze(.012, (-12, -6, .0), (12, 9.8, 6), (.8, .9, 1), .5)
    return dict(mean=.165)
