"""Mineral fields: dark cavern, big raw crystals that glow softly at the back."""
from kit import *
MIN = (.14, .36, .52)

def build():
    camera((-.8, -3.4, 1.5), (.2, 10, 1.9), 32, 3.4, .008)
    rk = rock("cave", (.07, .074, .082), .3)
    def wall(u, v):
        a = math.radians(-12 + 204 * u); y = -4 + v * 20; q = Vector((math.cos(a) * 1.5, y * .32, math.sin(a) * 1.5)); taper = 1 - .5 * max(0, (y - 9) / 7) ** 2
        r = (1 + .3 * fbm(q, 6) + .22 * abs(fbm(q * 2.3 + Vector((5, 0, 0)), 4))) * taper; return (5.4 * r * math.cos(a), y, .3 + 5.2 * r * math.sin(a))
    sheet(wall, 170, 220, rk)
    def floor(u, v): x, y = (u - .5) * 14, -5 + v * 22; return (x, y, .20 * fbm(Vector((x * .5, y * .5, 2)), 3) + .035 * max(0, abs(x) - 1.4) ** 2 - .05 + .05 * max(0, y - 8))
    sheet(floor, 110, 170, rock("ground", (.06, .064, .072), .4, .3)); box((14, .3, 9), (0, 15.6, 3), rk)
    for i in range(34): s = R.choice((-1, 1)); y = R.uniform(1.5, 13); boulder(R.uniform(.25, .95), (s * R.uniform(2.3, 4.6), y, .15), rk, i % 6)
    done = {}
    for i in range(30):      # hanging and standing stone
        s = R.choice((-1, 1)); x, y, h = s * R.uniform(1.2, 4.2), R.uniform(2, 13), R.uniform(.7, 2.2); z = 5.3 - .16 * x * x
        n = R.randint(0, 5)
        def f(u, v, n=n): a = u * 2 * math.pi; r = (1 - v) ** 1.4 * .3 * (1 + .5 * fbm(Vector((math.cos(a) + n * 5, math.sin(a), v * 3)), 4)); return (r * math.cos(a), r * math.sin(a), v)
        if n not in done: done[n] = sheet(f, 20, 24, rk); done[n].hide_render = True
        place(done[n].data, rk, (x, y, z), (180, 0, 0), (1.5, 1.5, h))
    m = crystal(MIN, .8); dim = crystal(MIN, .3, "dim")
    for x, y, s, sd, l, n in ((-2.9, 9.4, 4.8, 1, (4, 10), 8), (3.3, 11.4, 5.2, 2, (4, -14), 8), (.6, 13.6, 2.4, 3, (0, 3), 7), (-4.3, 6.2, 1.9, 4, (0, 22), 7), (4.0, 7.0, 2.6, 5, (0, -20), 7), (-3.1, 3.4, 1.0, 6, (0, 20), 6), (3.2, 3.5, 1.25, 7, (0, -18), 7), (2.1, 8.2, .8, 8, (0, -8), 6), (-1.9, 6.6, .55, 9, (0, 8), 6)):
        cluster((x, y, 0), s, m, sd, n, l, 30); point((x * .92, y - .8 * s * .35, .5 + s * .15), MIN, 9 * s * s, .3 * s)
    point((.3, 12.6, 3.0), (.4, .66, .85), 170, 1.0); area((-3, -3, 5), (1, 5, 0), 3, (.55, .66, .8), 420); area((3.4, -2.6, 4.5), (4.5, 5, 1.5), 1.5, (.55, .66, .8), 260); spot((1.6, 7, 6.2), (.4, 8.6, 0), 34, (.6, .75, .95), 900, .7, .15)
    for i in range(120): boulder(R.uniform(.03, .1), (R.uniform(-3, 3), R.uniform(-1, 9), R.uniform(.0, .06)), rk, i % 6, (1.2, 1, .7), 3)
    for i in range(46): s = R.choice((-1, 1)); y = R.uniform(1, 9); boulder(R.uniform(.05, .16), (s * R.uniform(1.0, 3.2), y, .06), rk, i % 6, sub=3)
    for i in range(16): s = R.choice((-1, 1)); y = R.uniform(1.5, 9); shard(.045, .2, (s * R.uniform(1.3, 3.2), y, .05), (R.uniform(-60, 60), R.uniform(-60, 60), 0), dim, i % 6)
    haze(.018, (-6.5, -3.3, -.2), (6.5, 15, 6.4), (.85, .95, 1), .35)
    return dict(mean=.155)
