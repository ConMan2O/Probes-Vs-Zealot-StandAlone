"""Mineral fields: open floor of rock and gravel in a dark cavern, big raw crystals that glow softly behind at the sides."""
from kit import *
MIN = (.14, .36, .52)

def ground(x, y):
    d = math.hypot(x, y * .9); k = min(1, max(0, (d - 2.) / 4))      # even where the model stands
    return .03 * fbm(Vector((x * .9, y * .9, 2)), 6) + k * (.34 * fbm(Vector((x * .33, y * .33, 7)), 4) + .05) + .035 * max(0, y - 5) ** 1.4 + .02 * max(0, abs(x) - 3.2) ** 2

def build():
    stand(.02); rk = rock("cave", (.07, .074, .082), .5)
    fl = deck("cavefloor", (.075, .078, .084), .82, crack=.9, stain=.7, scale=1.1, speck=.8)
    def floor(u, v): x, y = (u - .5) * 20, -5 + v * 24; return (x, y, ground(x, y))
    sheet(floor, 260, 310, fl)
    def wall(u, v):      # far wall, bent round at the sides, leaning over at the top
        a = math.radians(-20 + 220 * u); z = -1 + v * 10; q = Vector((math.cos(a) * 1.8, math.sin(a) * 1.8, z * .34)); r = 1 + .26 * fbm(q, 6) + .2 * abs(fbm(q * 2.2 + Vector((5, 0, 0)), 5)) - .035 * max(0, z - 2) ** 1.4 * .6
        return (7.6 * r * math.cos(a), 3 + 11.5 * r * math.sin(a), z)
    sheet(wall, 260, 130, rk)
    for i in range(44):
        a = R.uniform(0, 1); s = R.choice((-1, 1)); y = R.uniform(4.5, 13); x = s * R.uniform(.35, .75) * (y + 6) * .42; r = R.uniform(.25, .95) * (.5 + y / 14); boulder(r, (x, y, ground(x, y) + r * .1), rk, i % 6)
    for i in range(420):      # gravel, thinner where the model stands
        y = R.uniform(-4.2, 9); x = R.uniform(-1, 1) * .25 * (y + 12.5); d = math.hypot(x, y)
        if d < 2.2 and R.random() < .75: continue
        r = R.uniform(.012, .05) if d < 2.6 else R.uniform(.02, .12); boulder(r, (x, y, ground(x, y) + r * .25), rk, i % 6, (1.2, 1, .7), 3)
    m = crystal(MIN, .8); dim = crystal(MIN, .25, "dim")
    for x, y, s, sd, l, n in ((-3.5, 7.4, 3.4, 1, (6, 9), 8), (4.0, 8.8, 3.9, 2, (6, -12), 8), (-1.9, 11.9, 2.5, 3, (4, 9), 8), (1.3, 12.6, 1.9, 8, (4, -7), 7), (-4.6, 9.8, 3.6, 4, (0, 16), 7), (3.4, 5.0, 1.5, 5, (0, -18), 7), (-3.25, 3.9, 1.1, 6, (0, 20), 6), (2.4, 7.4, 1.0, 7, (0, -12), 6), (-2.3, 6.1, .7, 9, (0, 12), 6)):
        cluster((x, y, ground(x, y) - .05), s, m, sd, n, l, 30); point((x * .92, y - .8 * s * .35, .5 + s * .15), MIN, 11 * s * s, .3 * s)
    for x, y in ((-3.6, 2.6), (3.6, 3.2)): point((x, y, 1.1), MIN, 90, .5)
    for i in range(26):
        s = R.choice((-1, 1)); y = R.uniform(-1, 8); x = s * (.17 * (y + 12.5) + R.uniform(-.5, .4)); shard(.04, .18, (x, y, ground(x, y)), (R.uniform(-60, 60), R.uniform(-60, 60), 0), dim, i % 6)
    point((.2, 12.6, 4.4), (.4, .66, .85), 90, 1.0); area((-3, 3, 7), (-4, 10, 2), 3, (.5, .64, .82), 180); area((3, 3, 7), (4.5, 10, 2), 3, (.5, .64, .82), 150)
    pool((.78, .89, 1), 5600, (.1, -.4, 0), 48); world((.01, .016, .022), .5)
    haze(.012, (-7, -3.6, -.3), (7, 14, 7), (.85, .95, 1), .35)
    return dict(mean=.145, vignette=.5, contrast=1.3)
