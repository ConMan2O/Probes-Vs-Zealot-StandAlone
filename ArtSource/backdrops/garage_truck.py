"""Transport vehicles: big garage, half open segment gate with cold night light behind, floor markings, tube lamps."""
from kit import *
COLD = (.55, .75, 1)

def build():
    camera((-1.3, -5.4, 2.0), (.3, 12, 1.75), 32, 5.6, .011); W, H = 6.6, 6.2
    wet = paint("wet", (.075, .08, .086), .34, .1, wear=.35, bump=.12)
    for i in range(-3, 4):
        for j in range(-2, 6): box((2.96, 2.96, .2), (i * 3, j * 3, -.1), wet, bevel=.02)
    yel = paint("line", (.34, .25, .06), .7, 0, wear=.2, grime=1); wh = paint("white", (.33, .34, .35), .7, 0, wear=.2, grime=1)
    for s in (-1, 1): box((.16, 17, .012), (s * 2.5, 4.4, .006), yel, bevel=0)
    for i in range(12): prism([(-.16, 0), (.16, 0), (.5, .7), (.18, .7)], .012, (i * .72 - 4.1, 9.6, .008), yel, "Z", bevel=0)
    for y in (1.2, 3.4, 5.6, 7.8): box((.14, 1.1, .012), (0, y, .006), wh, bevel=0)
    for s in (-1, 1):
        box((.3, 20, H), (s * (W + .15), 5, H / 2), dark())
        for i in range(5):
            y = i * 3 - .8; box((.5, .6, H), (s * (W - .2), y, H / 2), steel(), bevel=.04); box((.56, .66, 1.2), (s * (W - .2), y, .6), yel if i % 2 == 0 else plate(), bevel=.04); prism([(0, 0), (-s * 1.4, 0), (0, -1.4)], .3, (s * (W - .4), y, H - .5), steel(), bevel=.03)
            box((.1, 2.1, 2.2), (s * (W - .02), y + 1.5, 2.6), plate(), bevel=.05); box((.1, 2.1, 1), (s * (W - .02), y + 1.5, .8), steel(), bevel=.05)
        cyl(.14, 20, (s * (W - .6), 5, 4.7), steel(), "Y"); cyl(.08, 20, (s * (W - .55), 5, 4.35), plate(), "Y")
    box((15, 20, .2), (0, 5, H + .4), dark())
    for i in range(5):
        y = i * 3 - .8; box((13, .4, .55), (0, y, H - .1), steel(), bevel=.03)
        for k in range(-5, 6): box((.1, .3, .9), (k * 1.2, y, H - .5), dark(), (0, 45 * (-1) ** k, 0))
        box((13, .3, .14), (0, y, H - .9), steel())
    for y in (1.4, 5.9, 9.4):
        for x in (-3.3, 3.3): box((.3, 1.9, .16), (x, y, H - 1.05), dark()); box((.2, 1.8, .05), (x, y, H - 1.15), glow((.72, .86, 1), 9)); area((x, y, H - 1.2), (x, y, 0), .4, (.72, .86, 1), 210, 1.8)
    # gate
    with group((.2, 12.2, 0)):
        for s in (-1, 1): box((3.4, .5, H + 1), (s * 5.2, 0, H / 2), plate(), bevel=.05); box((.45, .75, H - 1), (s * 3.6, -.1, (H - 1) / 2), steel(), bevel=.05); [box((.47, .05, .32), (s * 3.6, -.49, .3 + k * .66), yel, (0, 0, 0)) for k in range(5)]; cyl(.13, .2, (s * 3.6, -.45, 4.35), glow((1, .45, .1), 5), bevel=.05)
        box((7.2, .9, 1.1), (0, 0, H - .9), steel(), bevel=.06)
        for k in range(4): box((6.9, .16, .66), (0, .02, 2.75 + k * .7), plate(), bevel=.05); [box((.5, .1, .4), (x, -.08, 2.75 + k * .7), steel(), bevel=.03) for x in (-2.4, -.8, .8, 2.4)]
        box((6.9, .3, .16), (0, 0, 2.36), yel); 
        for s in (-1, 1): chain([(s * 3.1, -.3, 5.2), (s * 3.1, -.3, 2.4)], .09, steel())
        box((60, .2, 24), (0, 30, 6), glow((.20, .3, .44), 3.6)); box((60, 30, .2), (0, 15.5, -.12), concrete())
        for x, h in ((-9, 5), (-4.5, 8), (1.2, 2.2), (4.6, 6), (11, 9)): box((3, 3, h), (x, 21, h / 2), dark())
        spot((1, 16, 7), (-.2, -8, -1.5), 50, COLD, 26000, .6, .6)
    area((.2, 12.6, 1.2), (.2, 0, .8), 6.4, COLD, 420, 2.2)
    for s in (-1, 1): area((s * 1.8, -4.8, 4.4), (s * 6.2, 4, 1.6), 1.6, (.7, .84, 1), 620)
    # sides
    ty = paint("tyre", (.03, .03, .032), .55, 0, wear=.3, bare=(.1, .1, .1))
    for x, y, n in ((-4.5, 4.0, 4), (-5.0, 5.4, 3), (4.9, 7.4, 4)):
        for k in range(n):
            with group((x + R.uniform(-.05, .05), y, .17 + k * .33), (90, 0, 0)): ring(.3, .58, .3, (0, 0, 0), ty, bevel=.08, n=40); ring(.2, .31, .22, (0, 0, 0), steel(), n=40)
    for x, y, m in ((4.9, 2.6, plate()), (5.0, 4.4, paint("red", (.13, .03, .022), .5, .4))):
        box((1.1, 1.5, 1.5), (x, y, .82), m, bevel=.05); [box((.03, 1.3, .2), (x - .56, y, .4 + k * .26), steel(), bevel=.02) for k in range(5)]
    cyl(.38, 1.15, (-5.0, 2.6, .58), paint("drum", (.05, .085, .1), .45, .5, rust=.5)); cyl(.38, 1.15, (4.3, 6.1, .58), plate())
    for x, y in ((-3.6, 6.8), (3.5, 5.2)): chain([(x, y, H - 1), (x, y, 2.9)], .1, steel()); box((.3, .3, .4), (x, y, 2.7), yel, bevel=.05)
    haze(.012, (-6.4, -5.3, 0), (6.6, 12, 6.2), (.88, .95, 1), .45); haze(.03, (-25, 12.6, 0), (25, 42, 16), (.85, .93, 1), .4)
    return dict(mean=.165)
