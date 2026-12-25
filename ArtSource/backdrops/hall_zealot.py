"""Hall of the black knight: gothic-industrial pillars, chains, banners, a furnace gate and light shafts."""
from kit import *
EMBER = (1, .17, .03)

def pointed(w, h0, n=11):
    """pointed arch outline from left foot to right foot: half width w, spring line h0"""
    r = 1.55 * w; q = math.acos((r - w) / r); L = [(-w + r - r * math.cos(q * i / n), h0 + r * math.sin(q * i / n)) for i in range(n + 1)]
    return [(-w, 0)] + L + [(-x, z) for x, z in L[-2::-1]] + [(w, 0)]

def pillar(x, y, H=6.2):
    with group((x, y, 0)):
        box((1.25, 1.25, .5), (0, 0, .25), stone(), bevel=.06); box((1.05, 1.05, .22), (0, 0, .61), steel(), bevel=.05)
        cyl(.36, H, (0, 0, H / 2), stone(), verts=8)
        for a in range(4):
            c, s = math.cos(a * math.pi / 2 + math.pi / 4), math.sin(a * math.pi / 2 + math.pi / 4); cyl(.15, H - 1, (.38 * c, .38 * s, H / 2), dark(), verts=20)
        for z in (2.3, 4.1): cyl(.56, .2, (0, 0, z), steel(), verts=8, bevel=.03)
        cyl(.42, .5, (0, 0, H - .2), steel(), r2=.75, verts=8, bevel=.04)

def banner(x, y, z, w, h, mat, seed, rot=0):
    q = random.Random(seed); cut = [q.uniform(0, .16) for _ in range(9)]
    def f(u, v):
        e = 1 - abs(u - .5) * .5 - np.interp(u * 8, range(9), cut); t = v * e
        return ((u - .5) * w * (1 - .06 * t), .09 * math.sin(u * 9 + seed) * (.3 + t) + .05 * math.sin(t * 7 + seed), -t * h)
    with group((x, y, z), (0, 0, rot)): sheet(f, 40, 50, mat); cyl(.05, w + .3, (0, 0, .03), steel(), "X"); [cyl(.07, .1, (s * (w / 2 + .17), 0, .03), dark(), "X") for s in (-1, 1)]

def build():
    camera((-.8, -3.2, 1.4), (.2, 12, 2.15), 32, 3.2, .013)
    H = 6.2; box((16, 24, .2), (0, 7, -.1), stone())
    for i in range(-2, 13):
        for j in range(-4, 5): box((.98, .98, .06), (j * 1.0 + .5 * (i % 2), i * 1.0, .0), stone(), (R.uniform(-.4, .4), R.uniform(-.4, .4), 0), .02)
    for i in range(5):
        y = i * 2.9 + .4
        for s in (-1, 1):
            if i: pillar(s * 2.75, y)
            box((.3, 2.2, 9), (s * 5.2, y + 1.45, 4.5), stone(), bevel=.05)
        I, O = pointed(2.3, 5.3), pointed(2.75, 5.35); band(I, O, .5, (0, y, 0), stone(), False, bevel=.04) if i else None
        if i: band(pointed(2.12, 5.3), pointed(2.3, 5.3), .16, (0, y, 0), steel(), False)
    for s in (-1, 1): box((.4, 24, 9), (s * 5.7, 7, 4.5), stone())
    box((14, 24, .3), (0, 7, 10), stone())
    # furnace gate
    with group((.15, 14.2, 0), (0, 0, 0), (1.35, 1, 1.75)):
        box((12, .5, 10), (0, .7, 5), stone()); band(pointed(1.45, 2.3), pointed(2.05, 2.5), .9, (0, 0, 0), steel(), False, bevel=.06); band(pointed(1.25, 2.2), pointed(1.45, 2.3), .5, (0, .1, 0), dark(), False)
        for k in range(12): t = k / 11; box((2.7, .1, .37), (0, .42, .18 + k * .365), glow((1, .13 + .14 * (1 - t) ** 2, .02 + .03 * (1 - t)), .3 + 2.4 * (1 - t) ** 2.4), bevel=0)
        for x in np.linspace(-1.05, 1.05, 6): box((.13, .16, 4.4), (x, .15, 2.1), dark(), bevel=.02)
        for z in (.35, 1.35, 2.5): box((2.7, .12, .17), (0, .08, z), dark(), bevel=.02)
        for s in (-1, 1): cyl(.3, 6, (s * 2.75, -.1, 3), dark(), verts=20); [cyl(.38, .16, (s * 2.75, -.1, z), steel()) for z in (1.2, 3, 4.8)]
    area((.15, 13.4, 3.0), (.15, 0, 2.2), 2.6, EMBER, 190, 5); point((.15, 12.4, .9), EMBER, 60, .5)
    red = cloth((.2, .018, .012), "banner")
    for x, y, h, s in ((-2.05, 3.0, 2.7, 1), (2.1, 5.9, 2.9, 2), (-2.1, 8.8, 2.8, 3), (2.2, 2.7, 2.3, 4)): banner(x, y, 5.1, 1.0, h, red, s, 8 * (-1) ** s)
    for a, b, d in (((-2.4, 1.4, 5.3), (2.4, 3.9, 5.6), .9), ((-2.4, 6.6, 5.3), (2.4, 6.2, 5.3), 1.0)): chain(hang(a, b, d), .11, steel())
    for x, y, z in ((-1.55, 2.0, 2.7), (1.75, 1.9, 3.0), (1.35, 4.7, 3.3), (-1.3, 5.6, 3.2)):
        chain([(x, y, 7), (x, y, z)], .1, steel()); ring(.07, .12, .05, (x, y, z - .06), steel(), n=24); tube([(x, y, z - .16), (x, y, z - .36), (x + .16, y, z - .48), (x + .2, y, z - .28)], .035, steel())
    for s, y, p in ((-1, 4.75, 26000), (-1, 7.65, 30000), (-1, 10.6, 16000), (1, 1.9, 5000)): spot((s * 5.0, y, 8.8), (-s * .6, y + .7, 0), 20, (.62, .72, .9), p, .5, .1)
    area((-3, -2.5, 5), (0, 5, 1.5), 2, (.55, .66, .85), 330); area((3.4, -2, 4), (2.2, 5, 2), 1.5, (.55, .66, .85), 200)
    e = glow((1, .3, .06), 9, "ember")
    for i in range(70):
        y = R.uniform(1, 12); x = R.uniform(-2.2, 2.2); 
        if abs(x) < .5 and y < 5: continue
        boulder(R.uniform(.006, .014), (x, y, abs(R.gauss(0, 1.5))), e, i % 3, sub=1)
    haze(.024, (-4.9, -3, 0), (4.9, 14, 9.5), (1, .97, .94), .3)
    return dict(mean=.16, sat=.8)
