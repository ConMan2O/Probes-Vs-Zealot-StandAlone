"""Grey stand-ins for the live model, only for test pictures: is the ground right, does something stand on it?"""
from kit import *
def put(scene):
    g = paint("dummy", (.36, .37, .38), .5, .3, wear=.6); d = dark(); r = paint("dummytyre", (.02, .02, .022), .7, 0)
    if scene == "yard_build":
        with group((0, 0, 0), (0, 0, 24)): box((4, 4, .5), (0, 0, .25), d, bevel=.08); box((3.5, 3.5, 2.2), (0, 0, 1.5), g, bevel=.25); box((2, 2, 1.1), (.2, .2, 3.1), g, bevel=.2); [box((.6, .6, 1.4), (a, b, .7), d, bevel=.08) for a in (-1.8, 1.8) for b in (-1.8, 1.8)]
    elif scene == "cavern_mineral":
        for x, y, s, k in ((0, 0, 1.5, 0), (-1.1, .3, .9, 1), (1.1, -.2, 1., 2), (.3, -1.1, .6, 3)): boulder(s, (x, y, s * .35), g, k)
    elif scene == "mine_worker":
        with group((0, 0, 0), (0, 0, 22)):
            box((1.1, .9, 1.1), (0, 0, 1.5), g, bevel=.15); box((.6, .6, .45), (0, -.2, 2.25), g, bevel=.1)
            for s in (-1, 1): box((.35, .45, 1.1), (s * .4, 0, .5), d, bevel=.06); box((.5, .9, .2), (s * .42, -.12, .1), g, bevel=.05); box((.35, .4, 1.3), (s * .85, -.3, 1.35), g, (25, 0, 0), .08)
    else:
        with group((0, 0, 0), (0, 0, 22)):
            box((1.7, 5.6, .35), (0, 0, .75), d, bevel=.05); box((2.5, 3.7, 1.75), (0, 1.1, 1.85), g, bevel=.15); box((2.3, 1.5, 1.5), (0, -1.75, 1.6), g, bevel=.25); box((1.9, .1, .6), (0, -2.52, 1.95), d, (14, 0, 0)); box((2.4, .35, .4), (0, -2.75, .7), g, bevel=.08)
            for y in (-1.9, .9, 2.1):
                for s in (-1, 1): cyl(.52, .42, (s * 1.08, y, .52), r, "X", bevel=.08); cyl(.26, .46, (s * 1.08, y, .52), g, "X")
