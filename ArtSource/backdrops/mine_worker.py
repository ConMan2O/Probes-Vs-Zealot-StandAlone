"""Mine gallery: support frames, a rail, work lamps, faint blue-green mineral in the walls."""
from kit import *
MIN = (.05, .55, .47); WARM = (1, .74, .46)

def bend(y): return .012 * max(0, y - 2) ** 2      # the gallery turns gently right

def build():
    camera((-.75, -3.0, 1.4), (.25, 10, 1.6), 31, 3.0, .013)
    rk = rock("mine", (.085, .08, .076), .4)
    def wall(u, v):
        a = math.radians(-28 + 236 * u); y = -4 + v * 24; r = 1 + .16 * fbm(Vector((math.cos(a) * 1.4, y * .55, math.sin(a) * 1.4)), 6) + .1 * abs(fbm(Vector((math.cos(a) * 3, y * 1.3, math.sin(a) * 3 + 9)), 4))
        return (2.75 * r * math.cos(a) + bend(y), y, 1.25 + 2.35 * r * math.sin(a))
    sheet(wall, 150, 260, rk)
    def floor(u, v): x, y = (u - .5) * 7, -4 + v * 24; return (x + bend(y), y, .05 * fbm(Vector((x, y, 0)), 5) + .05 * abs(x) ** 2 * .3 - .04)
    sheet(floor, 60, 180, rock("ground", (.075, .07, .066), .35, .4))
    for i in range(46): s = R.choice((-1, 1)); y = R.uniform(.5, 14); boulder(R.uniform(.09, .34), (s * R.uniform(1.6, 2.3) + bend(y), y, .06), rk, i % 6, sub=3)
    # rail
    for k in range(34):
        y = -3 + k * .62; box((1.45, .2, .1), (bend(y), y, .03), paint("tie", (.05, .043, .038), .8, 0), (0, 0, R.uniform(-3, 3)), .015)
    for s in (-1, 1): tube([(s * .46 + bend(-4 + t), -4 + t, .13) for t in np.linspace(0, 22, 24)], .035, paint("railtop", (.2, .2, .2), .3, .95, rust=.5))
    # frames
    fr = paint("frame", (.07, .072, .075), .55, .7, rust=.7)
    for i in range(7):
        y = i * 2.15 + .3; x = bend(y); w = 1.95; h = 2.95
        with group((x, y, 0), (0, 0, -2 * i)):
            for s in (-1, 1):
                for d in (-.09, .09): box((.24, .035, h), (s * w, d, h / 2), fr, (0, s * -4, 0)); 
                box((.05, .2, h), (s * w, 0, h / 2), fr, (0, s * -4, 0)); box((.5, .4, .1), (s * (w + .09), 0, .08), fr); prism([(0, 0), (-s * .62, 0), (0, -.62)], .06, (s * (w - .2), 0, h - .1), fr)
            box((2 * w + .5, .26, .24), (0, 0, h + .05), fr, bevel=.02); [cyl(.03, .3, (s * (w - .05), 0, h - .2), steel(), "Y", verts=6) for s in (-1, 1)]
    for i in range(6):
        y = i * 2.15 + .3
        for s, z in ((-1, 2.6), (1, 2.45), (-1, 2.42)): sag((bend(y) + s * 1.72, y, z), (bend(y + 2.15) + s * 1.72, y + 2.15, z), .14, .022, rubber())
    # lamps
    for i, s in ((0, 1), (1, -1), (2, 1), (3, -1), (4, 1), (5, -1)):
        y = i * 2.15 + .3; x = bend(y) + s * 1.45
        with group((x, y - .2, 2.42)): cyl(.03, .3, (0, 0, .2), dark()); cyl(.15, .1, (0, 0, .05), dark(), r2=.08); cyl(.075, .17, (0, 0, -.07), glow(WARM, 7), bevel=.03); [ring(.1, .115, .02, (0, 0, z), dark(), (90, 0, 0), 24) for z in (-.02, -.13)]
        point((x, y - .2, 2.2), WARM, 26 if i else 16, .08)
    point((bend(14.5), 14.6, 2.0), (.7, .85, .9), 420, .6); point((bend(11), 10.5, 1.8), WARM, 45, .4)
    # mineral
    m = crystal((.10, .42, .38), .6)
    for x, y, z, s, sd, l in ((-2.25, 2.4, .25, 1.0, 1, (0, 32)), (2.45, 3.6, .3, 1.25, 2, (0, -30)), (-2.3, 5.6, 1.0, .9, 3, (0, 70)), (2.7, 6.8, 1.6, .8, 4, (0, -80)), (-1.9, 8.2, .1, .9, 5, (0, 25)), (2.6, 1.6, 1.5, .5, 6, (0, -85))):
        cluster((x + bend(y), y, z), s, m, sd, 7, l); point((x * .8 + bend(y), y - .35, z + .35), MIN, 7, .3)
    # cart
    with group((1.65, 5.0, 0), (0, 0, 6)): prism([(-.42, .3), (.42, .3), (.58, 1), (-.58, 1)], 1.1, (0, 0, 0), fr, bevel=.03); box((1.24, 1.2, .07), (0, 0, 1.0), steel()); [cyl(.17, .08, (a, b, .18), dark(), "X") for a in (-.42, .42) for b in (-.35, .35)]; [boulder(.24, (R.uniform(-.3, .3), R.uniform(-.35, .35), 1.05), rk, k, sub=3) for k in range(6)]
    area((-1.5, -3.2, 3), (.5, 4, 1), 1.4, (.6, .75, .85), 110); area((1.4, -3.2, 3), (2.6, 3.5, 1), 1.2, (.6, .75, .85), 70)
    haze(.027, (-2.6, -2.9, 0), (5, 14, 3.4), (.95, .97, 1), .35)
    return dict(mean=.16)
