"""Mine gallery: support frames, a rail, work lamps, faint blue-green mineral in the walls."""
from kit import *
MIN = (.05, .55, .47); WARM = (1, .74, .46)

def track(y): return 1.75 - .11 * (y + 4) + .0045 * max(0, y - 2) ** 2      # the rail passes on the right and runs into the gallery behind

def ground(x, y): d = math.hypot(x, y); k = min(1, max(0, (d - 1.6) / 2)); return .012 * fbm(Vector((x * 2, y * 2, 0)), 6) + k * .06 * fbm(Vector((x * .8, y * .8, 4)), 5) + .05 * max(0, abs(x) - 2.6) ** 1.5 - .01

def build():
    stand(.022); rk = rock("mine", (.085, .08, .076), .5); fl = deck("minefloor", (.088, .082, .076), .86, crack=.5, stain=.6, scale=1.7, speck=.9)
    def floor(u, v): x, y = (u - .5) * 13, -5 + v * 30; return (x, y, ground(x, y))
    sheet(floor, 200, 380, fl)
    W, H = 3.7, 4.05
    def wall(u, v):      # a hall that narrows to the gallery at the back
        a = math.radians(-24 + 228 * u); y = -2 + v * 28; q = Vector((math.cos(a) * 1.6, y * .45, math.sin(a) * 1.6)); r = 1.12 + .15 * fbm(q, 6) + .1 * abs(fbm(q * 2.1 + Vector((0, 0, 9)), 4)); c, s = math.cos(a), math.sin(a)
        f = max(abs(c), abs(s)) ** -.55; return (W * 1.12 * r * f * c, y, .9 + (H - .3) * .92 * r * f * s)
    sheet(wall, 200, 300, rk)
    for i in range(90):
        s = R.choice((-1, 1)); y = R.uniform(2, 20); r = R.uniform(.1, .42); x = s * R.uniform(3., 3.9); boulder(r, (x, y, ground(x, y) + r * .2), rk, i % 6, sub=3)
    for i in range(520):
        y = R.uniform(-4.2, 9); x = R.uniform(-1, 1) * .25 * (y + 12.5); d = math.hypot(x, y)
        if d < 1.7 and R.random() < .8: continue
        r = R.uniform(.01, .04) if R.random() < .85 else R.uniform(.04, .1); boulder(r, (x, y, ground(x, y) + r * .25), rk, i % 6, (1.2, 1, .7), 3)
    # rail with its bed of gravel
    tie = paint("tie", (.055, .046, .04), .85, 0); rail = paint("railtop", (.2, .2, .2), .38, .95, rust=.6)
    for k in range(40):
        y = -4.6 + k * .58; box((1.36, .2, .1), (track(y), y, .02), tie, (0, 0, 6 + R.uniform(-2, 2)), .015)
    for i in range(700): y = R.uniform(-4.6, 9); boulder(R.uniform(.02, .055), (track(y) + R.gauss(0, .42), y, .015), rk, i % 6, (1.2, 1, .8), 3)
    for s in (-1, 1): tube([(s * .43 + track(-5 + t), -5 + t, .125) for t in np.linspace(0, 27, 30)], .034, rail); tube([(s * .43 + track(-5 + t), -5 + t, .075) for t in np.linspace(0, 27, 30)], .045, dark())
    # frames
    fr = paint("frame", (.07, .072, .075), .6, .6, rust=.7)
    for i in range(6):
        y = 5.2 + i * 2.9; w = 3.25 - .12 * i; h = 3.85
        with group((0, y, 0), (0, 0, R.uniform(-1, 1))):
            for s in (-1, 1):
                for d in (-.12, .12): box((.3, .04, h), (s * w, d, h / 2), fr, (0, s * -3, 0))
                box((.06, .26, h), (s * w, 0, h / 2), fr, (0, s * -3, 0)); box((.6, .5, .12), (s * (w + .09), 0, .06), fr); prism([(0, 0), (-s * .8, 0), (0, -.8)], .07, (s * (w - .25), 0, h - .1), fr); [cyl(.03, .32, (s * (w - .05), 0, z), steel(), "Y", verts=6) for z in (h - .25, h - .5, .5)]
            box((2 * w + .5, .32, .3), (0, 0, h + .05), fr, bevel=.02)
            for s in ((-1, 1) if i % 2 == 0 else ((1,) if i == 1 else (-1,))):      # lamps hang inside the posts
                with group((s * (w - .62), -.25, 3.12)): cyl(.02, .7, (0, 0, .4), dark()); cyl(.19, .12, (0, 0, .06), dark(), r2=.09); cyl(.085, .19, (0, 0, -.08), glow(WARM, 3.2), bevel=.03); [ring(.115, .13, .02, (0, 0, z), dark(), (90, 0, 0), 24) for z in (-.02, -.15)]
                point((s * (w - .62), -.25, 2.85), WARM, 60, .1)
    for i in range(5):
        y = 5.2 + i * 2.9
        for s, z in ((-1, 3.5), (1, 3.4), (-1, 3.3)): sag((s * (2.95 - .12 * i), y, z), (s * (2.83 - .12 * i), y + 2.9, z), .2, .028, rubber())
    point((-.6, 22, 2.2), (.7, .85, .9), 110, .6); area((-.6, 24, 2.4), (0, 0, 1), 4, (.6, .75, .8), 45)
    # mineral in the walls
    m = crystal((.10, .42, .38), .4)
    for x, y, z, s, sd, l in ((-3.5, 6.7, .1, 1.3, 1, (0, 26)), (3.6, 7.4, .1, 1.5, 2, (0, -26)), (-3.6, 9.6, 1.4, 1., 3, (0, 70)), (3.7, 4.1, .1, .9, 6, (0, -25)), (-3.2, 3.1, .0, .55, 5, (0, 25))):
        cluster((x, y, z), s, m, sd, 7, l); point((x * .8, y - .35, z + .35), MIN, 7, .3)
    # cart further back on the rail, tools on the left
    y = 9.2
    with group((track(y), y, 0), (0, 0, 5)): prism([(-.42, .3), (.42, .3), (.6, 1.05), (-.6, 1.05)], 1.3, (0, 0, 0), fr, bevel=.03); box((1.28, 1.4, .07), (0, 0, 1.05), steel()); [cyl(.18, .08, (a, b, .24), dark(), "X") for a in (-.43, .43) for b in (-.4, .4)]; [boulder(.26, (R.uniform(-.3, .3), R.uniform(-.4, .4), 1.1), rk, k, sub=3) for k in range(6)]
    box((.9, .6, .5), (-2.75, 6.2, .27), paint("chest", (.10, .11, .09), .6, .4), (0, 0, 14), .04); cyl(.28, .8, (-2.5, 7.3, .42), plate())
    pool((1, .93, .84), 5600, (.1, -.4, 0), 46); area((3, -2, 5.5), (3, 5, 1), 1.4, (.6, .75, .85), 60)
    haze(.014, (-4.5, -1.9, 0), (4.5, 25, 5), (.95, .97, 1), .35)
    return dict(mean=.145, vignette=.5, contrast=1.3)
