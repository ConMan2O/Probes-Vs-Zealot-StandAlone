"""Transport vehicles: one parking bay in a vehicle hall. The whole hall is turned like the vehicle (22 degrees), so lines, joints and gate agree with it."""
from kit import *
COLD = (.55, .75, 1); WARM = (1, .72, .42); TURN = 22

def tyres(x, y, n, ty):
    for k in range(n):
        with group((x + R.uniform(-.05, .05), y + R.uniform(-.04, .04), .17 + k * .33), (90, 0, 0)): ring(.3, .58, .3, (0, 0, 0), ty, bevel=.08, n=40); ring(.2, .31, .22, (0, 0, 0), steel(), n=40)

def cabinet(x, y, m, w=1.2, h=1.5, n=5):
    box((w, .7, h), (x, y, h / 2 + .06), m, bevel=.04); box((w * .96, .6, .1), (x, y, .05), dark())
    for k in range(n): box((w * .9, .04, h / n * .8), (x, y - .36, .16 + (k + .4) * h / n), m, bevel=.015); box((w * .4, .05, .03), (x, y - .4, .16 + (k + .62) * h / n), steel())

def hatch(x0, x1, y, w, mat, step=.62):
    for i in range(int((x1 - x0) / step)): X = x0 + i * step; prism([(X, y), (X + .3, y), (X + .3 + w * .7, y + w), (X + w * .7, y + w)], .003, (0, 0, .004), mat, "Z", bevel=0)

def build():
    stand(); H = 5.6; B = 9.2
    conc = deck("slab", (.105, .108, .112), .74); yel = decal("yellow", (.52, .33, .05), .92, .7, .42); white = decal("white", (.42, .43, .44), .7, .7, .4)
    mark = decal("tyremark", (.008, .008, .009), .72, .8, .44, 3, .35, .3, 60); oil = decal("oil", (.012, .011, .010), .75, .42, blob=True)
    hy = paint("hazard", (.40, .26, .045), .6, 0, wear=.4, grime=1)
    with group((0, 0, 0), (0, 0, TURN)):
        for i in range(-3, 6):
            for j in range(-3, 6): box((2.985, 2.985, .3), (i * 3 + 1.1, j * 3 - .6, -.15 + R.uniform(-.004, .004)), conc, bevel=.018)
        # the bay
        for s in (-1, 1): patch(.15, 8.2, (s * 2, .35, .004), yel)
        patch(4.15, .15, (0, 4.4, .0045), yel); patch(1.1, .15, (-1.45, -3.82, .0045), yel); patch(1.1, .15, (1.45, -3.82, .0045), yel)
        for s in (-1, 1): box((.95, .2, .16), (s * 1.02, 3.3, .08), hy, bevel=.04)
        for s in (-1, 1): patch(.44, 13, (s * 1.08, 3., .006), mark); patch(.4, 7, (s * 1.08 + .16, 2.6, .0065), mark, 2.2); patch(.42, 5.4, (s * 1.08 - .05, -3.4, .0068), mark, -1.5)
        for x, y, r in ((.2, -.6, 1.9), (-.9, 1.8, 1.4), (-2.9, -1.2, 1.1), (2.7, -.4, 1.3), (-1.6, 6, 1.6)): patch(r, r * 1.2, (x, y, .0075), oil, r * 90)
        for a, b, w, l in ((-.19, .3, .11, .8), (.0, -.15, .49, .13), (.13, -.05, .11, 1.5)): patch(w, l, (-2.56 + a, -2.0 + b, .005), white)      # bay number 4
        # square grate
        for x, y, w, l in ((-2.72, -.15, .62, .62),):
            box((w, l, .02), (x, y, -.004), dark(), bevel=0); [box((.05, l + .05, .03), (x + s * w / 2, y, .004), steel()) for s in (-1, 1)]; [box((w + .05, .05, .03), (x, y + s * l / 2, .004), steel()) for s in (-1, 1)]; [box((.028, l, .025), (x - w / 2 + (k + .5) * w / 9, y, .006), steel(), bevel=.004) for k in range(9)]
        hatch(-3, 3.2, 6.6, .9, yel); patch(6.6, .1, (0, 6.5, .0045), yel); patch(6.6, .1, (0, 7.6, .0045), yel)
        # back wall with the half open gate straight behind the vehicle
        g0, g1 = -2.7, 2.5
        for x0, x1 in ((-9, g0 - .3), (g1 + .3, 14)):
            box((x1 - x0, .4, H), ((x0 + x1) / 2, B + .3, H / 2), dark())
        for x in np.arange(3.9, 13, 1.72): box((1.62, .1, 2.6), (x, B + .06, 1.5), plate(), bevel=.05); box((1.62, .1, 1.5), (x, B + .06, 3.62), steel(), bevel=.05)
        for x in (6.4, 9.9): box((.34, .5, H), (x, B - .1, H / 2), steel(), bevel=.04)
        for x in (g0 - .2, g1 + .2):
            box((.42, .7, 4.7), (x, B - .1, 2.35), steel(), bevel=.05); [box((.44, .04, .24), (x, B - .47, .3 + k * .5), hy if k % 2 else dark()) for k in range(7)]; cyl(.12, .2, (x, B - .56, 3.98), dark(), "Z", bevel=.02); cyl(.1, .2, (x, B - .56, 4.14), glow((1, .42, .08), 6), bevel=.05); point((x, B - .85, 4.15), (1, .42, .08), 14, .1)
        box((g1 - g0 + 1, .8, .8), ((g0 + g1) / 2, B, 4.9), steel(), bevel=.05); gm = (g0 + g1) / 2; w = g1 - g0
        for k in range(5): box((w, .14, .5), (gm, B + .1, 2.15 + k * .53), plate(), bevel=.05); [box((.4, .08, .3), (gm + x, B + .02, 2.15 + k * .53), steel(), bevel=.03) for x in (-1.6, 0, 1.6)]
        box((w, .24, .16), (gm, B + .08, 1.83), hy)
        for s in (-1, 1): chain([(gm + s * 2.2, B - .15, 4.6), (gm + s * 2.2, B - .15, 1.9)], .07, steel())
        box((40, 14, .2), (0, B + 7.6, -.12), conc); box((50, .2, 16), (0, B + 17, 4), glow((.20, .3, .44), .75))
        area((gm, B + .5, 1.0), (gm, 0, -.4), 4.6, COLD, 70, 1.5)
        # workshop side
        tc = paint("red", (.15, .034, .024), .5, .35, wear=.6); cabinet(4.0, B - .55, tc, 1.3, 1.6); cabinet(5.35, B - .55, plate(), 1.2, 1.25, 4); box((.5, .4, .3), (5.2, B - .55, 1.5), hy, bevel=.04); cabinet(8.2, B - .55, plate(), 1.3, 2.0, 6)
        ty = paint("tyre", (.028, .028, .03), .6, 0, wear=.3, bare=(.1, .1, .1)); tyres(5.6, 6.3, 5, ty); tyres(6.9, 6.7, 3, ty); tyres(3.4, 7.4, 2, ty)
        cyl(.36, 1.1, (7.4, 7.6, .56), paint("drum", (.05, .085, .1), .5, .5, rust=.5))
        for x in (5.0, 7.7):      # hose reels on the wall with a hanging loop
            cyl(.42, .22, (x, B - .25, 3.45), hy, "Y"); cyl(.3, .3, (x, B - .25, 3.45), rubber(), "Y"); tube(hang((x + .25, B - .35, 3.3), (x + 1.3, B - .3, 3.0), .75), .035, rubber())
        for z, r in ((4.45, .11), (4.72, .07)): cyl(r, 12, (8.9, B - .3, z), steel(), "X"); 
        # tubes over the wall
        for x in (5.0, 8.6): box((1.9, .26, .14), (x, B - 1.5, 4.32), dark()); box((1.8, .15, .05), (x, B - 1.5, 4.23), glow((.8, .9, 1), 1.8)); area((x, B - 1.6, 4.15), (x, B - .4, 1), 1.6, (.8, .9, 1), 130, .3)
        point((4.6, B - 1.3, 2.3), WARM, 34, .3)
        haze(.012, (-8, -4, 0), (13, B - .2, 5.5), (.88, .95, 1), .4); haze(.11, (-20, B + .6, 0), (20, B + 16.5, 12), (.85, .93, 1), .3)
    pool((.95, .97, 1), 7500, (.1, -.5, 0), 46)
    area((6, -2, 6), (6, 7, .5), 2, (.6, .75, 1), 150)
    return dict(mean=.15, vignette=.5, contrast=1.3)
