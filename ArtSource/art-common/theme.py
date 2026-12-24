"""One calm look for every structure: slate bodies, warm bronze armour, blue crystal. Little wear, little panel noise.
Import after ac. Units and vehicles keep their own brighter roles."""
import ac
from math import sin, cos, radians
ac.ROLES.update({
 #              colour  metal rough wear colour  wear grime vary
 'porcelain':  ('a08a63', .50, .38, 'd9c79c', .30, .45, .05, None),     # bronze plate
 'teal':       ('34506b', .45, .38, '8fb0c8', .30, .45, .06, None),     # steel blue
 'titanium':   ('66727f', .75, .38, 'b9c6d0', .30, .50, .06, None),
 'gold':       ('c08a3c', .85, .32, 'f2d69a', .35, .45, .06, None),
 'hull':       ('2f3e4e', .55, .44, '6f8496', .30, .40, .08, None),
 'dark_metal': ('1f2630', .65, .48, '596675', .30, .35, .10, None),
 'silver':     ('90a3b5', .70, .30, 'e2ecf4', .30, .40, .05, None),
 'obsidian':   ('252c40', .60, .28, '6a7596', .25, .25, .08, None),
 'hazard':     ('8d6a2c', .30, .45, 'c8a868', .30, .50, .06, None),     # no stripes: plain dark bronze
})
def petal(k, role, bone, ang, rows, th=.05, n=8, power=2., bevel=.014, detail=False):
    """curved armour leaf. rows [(z, radius, half width in degrees)], ang 0 = front, 90 = +X"""
    k.shell(role, bone, [(z, r, r, ang-w, ang+w) for z, r, w in rows], th=th, n=n, bevel=bevel, detail=detail, power=power)
def inlay(k, role, bone, ang, rows, w=3.2, power=2., out=.008):
    """thin line of colour along the spine of a petal"""
    k.shell(role, bone, [(z, r+out, r+out, ang-w, ang+w) for z, r in rows], th=.02, n=2, bevel=.002, detail=False, power=power)
def gem(k, role, bone, r, z0, z1, verts=6, loc=(0,0,0), rot=(0,0,0), waist=.55):
    h = z1-z0
    k.lathe(role, bone, [(0, z0), (r*.62, z0+h*.10), (r, z0+h*waist), (r*.58, z0+h*.84), (0, z1)], loc, rot, verts=verts, detail=False)
