"""Every structure of the Probe as one family with strong, different outlines: shared slate hull, one accent colour each.
Authored in metres (x right, -y front, z up); make_clear.py divides by the game scale after the bake.
Only turns about z are allowed in clips: the game stretches buildings unevenly, any other axis would shear them."""
import sys, os
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '../art-common'), os.path.join(H, '../art-defence')]
import ac, grim, armour
from armour import mass, plate, sub, on, normal, spin, Hull, FACE, stud
from math import sin, cos, pi, radians
from mathutils import Vector
R = 'Root'; L = ac.hexlin
# ------------------------------------------------------------------ looks
ac.ROLES.update({ #  colour  metal rough edge  wear grime vary
 'hull':  ('667482', .16, .50, 'b4c2ce', .34, .42, .06, None), 'pale': ('98a5b0', .25, .42, 'dbe4ea', .30, .42, .05, None),
 'dark':  ('36414c', .18, .54, '7d8c99', .30, .35, .07, None), 'iron': ('171b21', .55, .46, '5a6672', .30, .25, .08, None),
 'trim':  ('8796a3', .85, .30, 'e4edf3', .30, .45, .05, None)})
#            paint     light     deep
ACCENT = dict(green=('1b7d4c','2cf08c','04301c'), amber=('b8721a','ffae34','3c2204'), teal=('137f84','35e6dc','032e30'), violet=('5b40a4','a274ff','1a0c44'),
 white=('a9c2ce','bfeaff','16323e'), orange=('a83416','ff6424','3c0e03'), blue=('22529c','4a96ff','061a44'), cyan=('1f7f9e','48d2ff','04283a'), magenta=('7e2f98','dc62ff','300640'), gold=('b58830','ffcb58','3e2904'))
def _light(col, p): return lambda N, c: dict(color=N.vm('SCALE', L(col), scale=.30), metal=0., rough=.35, emis=N.vm('SCALE', L(col), scale=p), height=0.)
def _plasma(hi, lo):
    """energy behind glass: thin upright streaks in a deep colour"""
    def f(N, c):
        s = N.noise(N.vm('MULTIPLY', c['local'], (9., 9., 1.3)), 1.3, 3, .5); b = N.ramp(s, .30, .74); col = N.mix(b, L(lo), L(hi))
        return dict(color=N.vm('SCALE', col, scale=.35), metal=0., rough=.10, emis=N.vm('SCALE', col, scale=N.m('ADD', .34, N.m('MULTIPLY', b, .34))), height=0.)
    return f
def _whirl(hi, lo):
    """the same seen from above: arms that wind into the middle"""
    def f(N, c):
        x = N.n('ShaderNodeSeparateXYZ'); N.set(x.inputs[0], c['local']); a, b = x.outputs[0], x.outputs[1]; q = N.m('SQRT', N.m('ADD', N.m('MULTIPLY', a, a), N.m('MULTIPLY', b, b))); t = N.m('ADD', N.m('ARCTAN2', b, a), N.m('MULTIPLY', q, 4.5))
        v = N.n('ShaderNodeCombineXYZ'); N.set(v.inputs[0], N.m('MULTIPLY', N.m('COSINE', t), 1.9)); N.set(v.inputs[1], N.m('MULTIPLY', N.m('SINE', t), 1.9)); N.set(v.inputs[2], N.m('MULTIPLY', q, 1.4)); w = N.ramp(N.noise(v.outputs[0], 1.5, 2, .5), .32, .72); col = N.mix(w, L(lo), L(hi))
        return dict(color=N.vm('SCALE', col, scale=.3), metal=0., rough=.2, emis=N.vm('SCALE', col, scale=N.m('MULTIPLY', N.ramp(q, .75, .1, .45, 1.), N.m('ADD', .30, N.m('MULTIPLY', w, .40)))), height=0.)
    return f
for n, (p, g, d) in ACCENT.items():
    ac.ROLES['p_'+n] = (p, .20, .40, 'e8eef0', .22, .40, .05, None); ac.CUSTOM['g_'+n] = _light(g, .85); ac.CUSTOM['q_'+n] = _plasma(g, p); ac.CUSTOM['w_'+n] = _whirl(g, d)
ac.CUSTOM['void'] = lambda N, c: dict(color=L('07090c'), metal=0., rough=.85, height=0.)
ac.CUSTOM['ore'] = lambda N, c: dict(color=L('2f7fe0'), metal=.1, rough=.18, emis=N.vm('SCALE', L('2f7fe0'), scale=.22), height=0.)
class Kit(armour.Kit): wide = .020
# ------------------------------------------------------------------ shapes
def disc(k, role, bone, r, z0, z1, ch=.05, verts=36, at=(0, 0), top=None, **kw):
    """round slab with a chamfered shoulder"""
    t = top or r-ch; k.lathe(role, bone, [(0, z0), (r, z0), (r, z1-ch), (t, z1), (0, z1)], (*at, 0), verts=verts, **{'detail': False, **kw})
def halo(k, role, bone, r, w, z, h=.03, at=(0, 0), verts=36, **kw): k.ring(role, bone, r, r-w, h, (*at, z), bevel=0 if h < .04 else h*.2, verts=verts, detail=False, **kw)
def tusk(k, role, bone, st, bevel=.022, detail=False, smooth=5, a=None):
    """curved horn in the x-z plane. st [(x, z, half width in the plane, thickness across)]; a turns it about z"""
    S = grim._smooth(st, smooth) if len(st) > 2 and smooth > 1 else st; V = []; n = len(S)
    for i, (x, z, w, d) in enumerate(S):
        p, q = S[max(i-1, 0)], S[min(i+1, n-1)]; t = Vector((q[0]-p[0], q[1]-p[1])).normalized(); nx, nz = t.y, -t.x
        for s, e in ((1, -1), (1, 1), (-1, 1), (-1, -1)): V.append((x+nx*w*s, e*d/2, z+nz*w*s))
    F = [(i*4+j, i*4+(j+1)%4, i*4+4+(j+1)%4, i*4+4+j) for i in range(n-1) for j in range(4)]+[(3, 2, 1, 0), tuple((n-1)*4+j for j in range(4))]
    with k.group(rot=(0, 0, a or 0)): k.mesh(role, bone, V, F, bevel=bevel, detail=detail)
def spine(k, role, bone, st, t0, t1, w=.03, out=.012, a=None):
    """line of light on the outer edge of a tusk with the same stations"""
    S = grim._smooth(st, 5); n = len(S); S = S[int(t0*n):max(int(t0*n)+2, int(t1*n))]; P = []
    for i, (x, z, h, d) in enumerate(S):
        p, q = S[max(i-1, 0)], S[min(i+1, len(S)-1)]; t = Vector((q[0]-p[0], q[1]-p[1])).normalized(); P.append((x+t.y*(h+out/2), z-t.x*(h+out/2), out, min(w, d*.5)))
    tusk(k, role, bone, P, bevel=0, smooth=1, a=a)
def plates(k, role, bone, rows, n, gap=3., th=.05, out=.02, a0=0, detail=True, skip=(), bevel=.014, alt=None):
    """separate armour plates round a turned body. rows [(z, radius)], gap in degrees; angle 0 = front"""
    for i in range(n):
        if i in skip: continue
        k.shell(alt[1] if alt and i in alt[0] else role, bone, [(z, r+out, r+out, a0+360/n*i+gap/2, a0+360/n*(i+1)-gap/2) for z, r in rows], th=th, n=max(3, 24//n), hard=True, bevel=bevel, detail=detail)
def bolts(k, bone, r, z, n, a0=0., s=.022): stud(k, bone, [(r*cos(radians(a0+360/n*i)), r*sin(radians(a0+360/n*i)), z) for i in range(n)], r=s)
def vent(k, bone, w, d, loc, a=0., n=4, tilt=0):
    """dark slotted panel lying on a deck"""
    with k.group(loc=loc, rot=(tilt, 0, a)):
        k.box('iron', bone, (w, d, .04), bevel=.008, detail=False)
        for i in range(n): k.box('trim', bone, (w*.84, d/n*.36, .03), (0, d*((i+.5)/n-.5), .022), (24, 0, 0), bevel=0, detail=False)
def gem(k, role, bone, r, z0, z1, verts=6, at=(0, 0), waist=.5): h = z1-z0; k.lathe(role, bone, [(0, z0), (r, z0+h*waist), (r*.92, z0+h*(waist+.08)), (0, z1)], (*at, 0), verts=verts, detail=False) if verts > 8 else ac.Kit.lathe(k, role, bone, [(0, z0), (r, z0+h*waist), (r*.90, z0+h*(waist+.10)), (0, z1)], (*at, 0), verts=verts, detail=False)
def foot(k, x, y, a, s=1., role='hull'):
    with k.group(loc=(x, y, 0), rot=(0, 0, a), scale=s): k.prism(role, R, [(-.16, 0), (.26, 0), (.26, .10), (.04, .26), (-.16, .26)], .40, bevel=.03, detail=False); k.box('trim', R, (.07, .20, .03), (.17, 0, .175), (0, 36, 0), bevel=.008, detail=False)
def arch(k, role, bone, rx, rz, th, y0, y1, z=0., x=0., n=18, bevel=.02, detail=False, a0=0, a1=180):
    """half-round vault along y"""
    V = []
    for i in range(n+1):
        t = radians(a0+(a1-a0)*i/n); c, s = cos(t), sin(t)
        for y in (y0, y1): V += [(x+rx*c, y, z+rz*s), (x+(rx-th)*c, y, z+(rz-th)*s)]
    F = []
    for i in range(n): o = i*4; F += [(o, o+2, o+6, o+4), (o+1, o+5, o+7, o+3), (o, o+4, o+5, o+1), (o+2, o+3, o+7, o+6)]
    F += [(0, 1, 3, 2), (n*4, n*4+2, n*4+3, n*4+1)]; k.mesh(role, bone, V, F, bevel=bevel, detail=detail)
MODELS = {}
def model(width, size=2048, **m):
    def w(f): MODELS[f.__name__] = dict(build=f, width=width, size=size, **m); return f
    return w
def osc(t, k=1): return sin(2*pi*k*t)

# ------------------------------------------------------------------ walls: a pillar with a cradled core. Low arms reach the cell's edges, so neighbours join into one parapet with a running line of light.
def wall_base(k, acc, r=.97, arm=.74, w=.56):
    disc(k, 'dark', R, r, 0, .15, .05); disc(k, 'hull', R, r-.12, .12, .27, .07)
    for i in spin(k, 4):
        k.prism('hull', R, [(.44, .10), (.999, .10), (.999, arm-.07), (.93, arm), (.44, arm+.10)], w, bevel=.03, detail=False)
        k.box('iron', R, (.54, .24, .06), (.729, 0, arm+.004), (0, 0, 0), bevel=0, detail=False); k.box('g_'+acc, R, (.46, .11, .03), (.769, 0, arm+.032), bevel=0, detail=False)
        for s in (1, -1): k.box('iron', R, (.05, .02, arm-.20), (.90, s*w/2, .06+arm/2), bevel=0, detail=False)
    for i in spin(k, 4, 45): k.box('p_'+acc, R, (.12, .20, .05), (.76, 0, .255), (0, 12, 0), bevel=.012, detail=False)
W = dict(size=1024, scale=1.25)
def wall_clips(tops, spinner=()):
    def f(arm, G):
        def run(P, t, f):
            P.loc('Core', 0, 0, .05*osc(t)/G[2]); P.rot('Core', 0, 0, 180*t)
            for i, b in enumerate(spinner): P.rot(b, 0, 0, (-120 if i % 2 else 120)*t); P.loc(b, 0, 0, .04*osc(t+.25+.3*i)/G[2])
        ac.action(arm, 'Idle', 180, run, loop=True)
        armour.spawn(arm, [('Body', .04, (0, 0, -1.2)), *[(b, .30+.06*i, (0, 0, .5)) for i, b in enumerate(tops)]], G); armour.death(arm, [('Body', (.12, .10), .30, 9), *[(b, (.25-.2*i, -.2+.12*i), .7, 24) for i, b in enumerate(tops)]], G)
    return f
def B(**b): return {'Root': ((0, 0, 0), None), **b}
@model(2, bones=B(Body=((0, 0, .2), R), Core=((0, 0, 1.78), 'Body'), Cap=((0, 0, 2.0), 'Body')), clips=wall_clips(('Core', 'Cap')), **W)
def Wall(k):                      # slim pillar with a lantern head
    b = 'Body'; c = 'cyan'; wall_base(k, c); k.lathe('dark', b, [(0, .2), (.52, .2), (.40, .55), (.31, 1.30), (.36, 1.46), (0, 1.46)], verts=28, detail=False)
    plates(k, 'hull', b, [(.28, .55), (.60, .43), (1.02, .365)], 4, 14, .06, .03, 7); plates(k, 'hull', b, [(1.06, .36), (1.34, .33), (1.44, .37)], 4, 14, .05, .03, 7, detail=False)
    for i in spin(k, 4): k.box('g_'+c, b, (.03, .045, .62), (.375, 0, .98), (0, -6, 0), bevel=0, detail=False)
    k.ring('trim', b, .43, .26, .08, (0, 0, 1.48), bevel=.02, verts=30, detail=False); k.lathe('q_'+c, 'Core', [(0, 1.52), (.17, 1.54), (.22, 1.78), (.17, 2.02), (0, 2.04)], verts=22, detail=False)
    st = [(.35, 1.44, .06, .15), (.40, 1.78, .045, .13), (.33, 2.10, .05, .13)]
    for a in (45, 135, 225, 315): tusk(k, 'pale', b, st, a=a, bevel=.014)
    k.lathe('dark', 'Cap', [(0, 2.05), (.36, 2.05), (.38, 2.12), (.30, 2.26), (.22, 2.34), (0, 2.34)], verts=28, detail=False); plates(k, 'hull', 'Cap', [(2.07, .375), (2.14, .365), (2.33, .215)], 4, 12, .05, .025, 7, detail=False)
    k.ring('trim', 'Cap', .235, .15, .09, (0, 0, 2.36), bevel=.02, verts=28, detail=False); k.sphere('q_'+c, 'Cap', .155, (0, 0, 2.34), scale=(1, 1, .75), seg=18); halo(k, 'g_'+c, 'Cap', .405, .05, 2.075, .035)
@model(2, bones=B(Body=((0, 0, .2), R), Core=((0, 0, 2.0), 'Body'), Ring1=((0, 0, 2.0), 'Body')), clips=wall_clips(('Core', 'Ring1'), ('Ring1',)), **W)
def Wall2(k):                     # tuning fork with a floating sphere
    b = 'Body'; c = 'blue'; wall_base(k, c, arm=.78); k.lathe('dark', b, [(0, .2), (.54, .2), (.42, .58), (.33, 1.18), (0, 1.2)], verts=28, detail=False)
    plates(k, 'hull', b, [(.28, .57), (.62, .45), (1.08, .38)], 4, 14, .06, .03, 7)
    for i in spin(k, 4): k.box('g_'+c, b, (.03, .045, .55), (.40, 0, .86), (0, -8, 0), bevel=0, detail=False)
    k.ring('trim', b, .46, .26, .10, (0, 0, 1.17), bevel=.02, verts=30, detail=False); halo(k, 'g_'+c, b, .28, .10, 1.225, .02)
    st = [(.26, 1.08, .15, .40), (.45, 1.46, .12, .38), (.50, 1.92, .10, .32), (.38, 2.42, .06, .22), (.24, 2.72, .015, .10)]
    for a in (0, 180): tusk(k, 'hull', b, st, a=a, detail=True); spine(k, 'g_'+c, b, st, .30, .82, .07, .02, a=a)
    for a in (0, 180):
        with k.group(rot=(0, 0, a)): k.box('p_'+c, b, (.11, .44, .15), (.46, 0, 1.46), (0, 14, 0), bevel=.03, detail=False)
    k.sphere('q_'+c, 'Core', .24, (0, 0, 2.0), seg=20); k.ring('trim', 'Ring1', .36, .30, .05, (0, 0, 2.0), rot=(14, 0, 0), bevel=.012, verts=28, detail=False)
@model(2, bones=B(Body=((0, 0, .2), R), Core=((0, 0, 1.75), 'Body'), Ring1=((0, 0, 1.25), 'Body')), clips=wall_clips(('Core', 'Ring1'), ('Ring1',)), **W)
def Wall3(k):                     # claw round a tall crystal
    b = 'Body'; c = 'magenta'; wall_base(k, c, arm=.82, w=.60); disc(k, 'dark', b, .62, .2, .62, .12); k.ring('trim', b, .53, .36, .07, (0, 0, .63), bevel=.02, verts=30, detail=False); halo(k, 'g_'+c, b, .40, .14, .66, .03)
    st = [(.64, .24, .15, .40), (.62, .80, .12, .36), (.56, 1.50, .10, .30), (.42, 2.25, .07, .22), (.17, 2.95, .012, .06)]
    for a in (45, 135, 225, 315): tusk(k, 'hull', b, st, a=a, detail=True); spine(k, 'g_'+c, b, st, .30, .80, .06, .02, a=a)
    for i in spin(k, 4, 45): k.prism('p_'+c, b, [(.62, .24), (.90, .24), (.88, .55), (.80, .78), (.70, .78)], .24, bevel=.03, detail=False)
    gem(k, 'q_'+c, 'Core', .225, .95, 2.55, 6, waist=.42); k.ring('pale', 'Ring1', .43, .37, .08, (0, 0, 1.25), bevel=.02, verts=30, detail=False)
    for i in spin(k, 3): k.box('g_'+c, 'Ring1', (.02, .10, .04), (.435, 0, 1.25), bevel=0, detail=False)
@model(2, bones=B(Body=((0, 0, .2), R), Core=((0, 0, 2.7), 'Body'), Ring1=((0, 0, 2.05), 'Body'), Ring2=((0, 0, 1.45), 'Body')), clips=wall_clips(('Ring2', 'Ring1', 'Core'), ('Ring1', 'Ring2')), **W)
def Wall4(k):                     # crowned obelisk with floating rings
    b = 'Body'; c = 'gold'; wall_base(k, c, arm=.86, w=.64); disc(k, 'dark', b, .66, .2, .60, .10); k.ring('p_gold', b, .60, .44, .08, (0, 0, .62), bevel=.02, verts=30, detail=False)
    mass(k, 'pale', b, [(.55, .36, .36, .10), (1.10, .30, .30, .09), (2.10, .20, .20, .07), (2.30, .14, .14, .05)], bevel=.02, detail=True)
    for i in spin(k, 4): k.mesh('iron', b, [(.355, -.09, .72), (.355, .09, .72), (.225, .06, 2.0), (.225, -.06, 2.0), (.30, -.09, .72), (.30, .09, .72), (.18, .06, 2.0), (.18, -.06, 2.0)], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], detail=False); k.mesh('g_gold', b, [(.362, -.035, .82), (.362, .035, .82), (.238, .022, 1.94), (.238, -.022, 1.94), (.33, 0, .82), (.21, 0, 1.94)], [(0, 1, 2, 3), (0, 3, 5, 4), (1, 4, 5, 2), (0, 4, 1), (3, 2, 5)], detail=False)
    st = [(.70, .24, .15, .30), (.66, .75, .10, .26), (.50, 1.15, .03, .12)]
    for i in range(4): tusk(k, 'hull', b, st, a=45+90*i)
    st = [(.10, 2.16, .07, .14), (.30, 2.34, .06, .13), (.34, 2.62, .045, .10), (.24, 2.96, .01, .05)]
    for i in range(4): tusk(k, 'p_gold', b, st, a=45+90*i, bevel=.012)
    gem(k, 'q_gold', 'Core', .16, 2.42, 3.02, 6)
    for z, r, n in ((2.05, .50, 'Ring1'), (1.45, .60, 'Ring2')):
        for j in range(3): k.ring('trim', n, r, r-.09, .09, (0, 0, z), bevel=.02, verts=30, arc=(120*j+8, 120*j+112), detail=False); k.ring('g_gold', n, r+.012, r-.02, .025, (0, 0, z), bevel=0, verts=30, arc=(120*j+22, 120*j+98), detail=False)

# ------------------------------------------------------------------ turrets: one round mount, four different weapons
PV = .56
def mount(k, acc, tier):
    disc(k, 'dark', R, .92, 0, .16, .05); disc(k, 'dark', R, .82, .14, .40, .16); plates(k, 'hull', R, [(.15, .82), (.25, .81), (.385, .67)], 8, 7, .05, .025, 22.5, alt=((0, 4), 'pale')); bolts(k, R, .745, .335, 8, 22.5+12, .02); disc(k, 'iron', R, .56, .38, .50, .03)
    for i in spin(k, 4, 45): foot(k, .72, 0, 0, .82); k.box('p_'+acc, R, (.10, .22, .05), (.70, 0, .27), (0, 40, 0), bevel=.012, detail=False)
    halo(k, 'g_'+acc, R, .60, .05, .43, .03)
    for i in range(tier):
        with k.group(rot=(0, 0, (i-(tier-1)/2)*13)): k.box('g_'+acc, R, (.06, .03, .06), (0, -.80, .30), (-45, 0, 0), bevel=0, detail=False)
    disc(k, 'trim', 'Yaw', .50, .50, PV+.04, .03)
def turret_clips(guns, kick, tops=(), idle=None):
    def f(arm, G):
        ac.action(arm, 'Idle', 120, lambda P, t, f: idle(P, t, G) if idle else None, loop=True)
        def attack(P, t, f):
            r = ac.curve(t, [(0, .55), (.12, 1, 'out'), (.30, .85, 'smooth'), (.86, 0, 'smooth'), (1, 0)])
            for g in guns: P.loc(g, 0, kick*r/G[1], 0)
        ac.action(arm, 'Attack', 12, attack)
        armour.spawn(arm, [('Root', 0, (0, 0, -.55)), ('Yaw', .22, (0, 0, .6)), *[(b, .44, (0, .6, 0)) for b in guns], *[(b, .5, (0, 0, .4)) for b in tops]], G); armour.death(arm, [('Yaw', (.26, .16), .26, 20), *[(b, (.10, -.12), .12, 14) for b in (*guns, *tops)]], G)
    return f
def tube(k, bone, x, z, y0, y1, r, acc, band=True):
    k.lathe('trim', bone, [(0, 0), (r, 0), (r*.86, y0-y1), (r*.5, y0-y1), (r*.5, y0-y1-.1), (0, y0-y1-.1)], (x, y0, z), (180, 0, 0), verts=18, axis='Y', detail=False)
    k.cyl('dark', bone, r*1.5, (y0-y1)*.42, (x, y0-(y0-y1)*.21, z), axis='Y', bevel=r*.2, verts=18, detail=False); k.cyl('void', bone, r*.52, .02, (x, y1+.05, z), axis='Y', bevel=0, verts=14, detail=False)
    k.ring('pale', bone, r*1.5, r*.6, (y0-y1)*.16, (x, y1+(y0-y1)*.08, z), axis='Y', bevel=r*.15, verts=18, detail=False)
    if band: k.ring('p_'+acc, bone, r*1.62, r*.9, (y0-y1)*.10, (x, y0-(y0-y1)*.44, z), axis='Y', bevel=r*.1, verts=18, detail=False)
T = dict(scale=1.25)
@model(2, bones=B(Yaw=((0, 0, PV), R), Barrel_L=((.42, -.3, .95), 'Yaw'), Barrel_R=((-.42, -.3, .95), 'Yaw'), Muzzle=((0, -1.25, .95), 'Yaw')), clips=turret_clips(('Barrel_L', 'Barrel_R'), .20), **T)
def Turret(k):                    # round dome with a gun on either side
    y = 'Yaw'; mount(k, 'cyan', 1); k.lathe('dark', y, [(0, .58), (.48, .58), (.52, .72), (.48, 1.00), (.34, 1.21), (.18, 1.29), (0, 1.31)], verts=30, detail=False); plates(k, 'hull', y, [(.61, .505), (.74, .525), (.98, .49)], 4, 8, .05, .02, 45); plates(k, 'hull', y, [(1.01, .475), (1.20, .355), (1.285, .20)], 5, 9, .05, .02, 36, skip=(4,), detail=False)
    bolts(k, y, .40, 1.16, 6, 30, .02); k.shell('pale', y, [(.70, .57, .57, -34, 34), (1.0, .53, .53, -30, 30), (1.22, .39, .39, -26, 26)], th=.06, n=10, bevel=.014, detail=False); k.box('iron', y, (.44, .10, .13), (0, -.50, .98), (-14, 0, 0), bevel=.02, detail=False); k.box('g_cyan', y, (.34, .03, .055), (0, -.555, .985), (-14, 0, 0), bevel=0, detail=False)
    disc(k, 'p_cyan', y, .20, 1.29, 1.39, .04, 20); k.box('dark', y, (.52, .30, .34), (0, .50, .86), bevel=.05, detail=False)
    for s, n in ((1, '_L'), (-1, '_R')): k.box('dark', y, (.30, .40, .30), (.50*s, .02, .92), bevel=.05, detail=False); tube(k, 'Barrel'+n, .52*s, .94, -.10, -1.22, .10, 'cyan'); k.cyl('hull', y, .19, .20, (.53*s, .26, .98), axis='X', bevel=.03, verts=20, detail=False)
@model(2, bones=B(Yaw=((0, 0, PV), R), Barrel=((0, -.5, .98), 'Yaw'), Muzzle=((0, -2.0, .98), 'Yaw')), clips=turret_clips(('Barrel',), .36), **T)
def Turret2(k):                   # siege gun: low wedge, one long heavy barrel
    y = 'Yaw'; c = 'blue'; mount(k, c, 2)
    k.prism('hull', y, [(-.72, .60), (-.60, .92), (-.05, 1.26), (.62, 1.22), (.82, .92), (.74, .60)], .92, bevel=.04, axis='X', detail=True)
    for s in (1, -1): k.prism('dark', y, [(-.50, .62), (-.42, .88), (.02, 1.10), (.60, 1.08), (.72, .62)], .20, (.54*s, 0, 0), bevel=.03, axis='X', detail=False); k.prism('p_'+c, y, [(-.36, .94), (-.02, 1.135), (.30, 1.13), (.30, 1.04), (.0, 1.04), (-.30, .86)], .10, (.56*s, 0, 0), bevel=.015, axis='X', detail=False)
    k.box('iron', y, (.46, .30, .36), (0, -.62, .92), bevel=.05, detail=False); tube(k, 'Barrel', 0, .98, -.56, -1.98, .135, c)
    k.box('pale', 'Barrel', (.44, .26, .24), (0, -1.84, .98), bevel=.04, detail=False); k.box('void', 'Barrel', (.46, .07, .12), (0, -1.79, .98), bevel=0, detail=False); k.box('void', 'Barrel', (.46, .07, .12), (0, -1.90, .98), bevel=0, detail=False); k.cyl('void', 'Barrel', .085, .02, (0, -1.972, .98), axis='Y', bevel=0, verts=16, detail=False)
    k.cyl('trim', 'Barrel', .05, .70, (.17, -.95, 1.08), axis='Y', bevel=.01, verts=12, detail=False); k.cyl('trim', 'Barrel', .05, .70, (-.17, -.95, 1.08), axis='Y', bevel=.01, verts=12, detail=False)
    plate(k, 'pale', y, [Vector(p) for p in ((-.42, -.50, .985), (.42, -.50, .985), (.40, -.10, 1.235), (-.40, -.10, 1.235))], th=.05, lift=.03, cut=.14, bevel=.012); k.cyl('dark', y, .15, .10, (.24, .52, 1.27), bevel=.02, verts=18, detail=False); k.box('iron', y, (.40, .36, .05), (0, .30, 1.25), bevel=.01, detail=False); [k.box('g_'+c, y, (.30, .05, .03), (0, .20+.10*i, 1.275), bevel=0, detail=False) for i in range(3)]
def glow3(P, t, G): P.scale('Plasma', (1, 1, 1+.10*osc(t, 2)))
@model(2, bones=B(Yaw=((0, 0, PV), R), Rails=((0, -.4, 1.1), 'Yaw'), Plasma=((0, -.9, 1.12), 'Rails'), Muzzle=((0, -2.0, 1.12), 'Yaw')), clips=turret_clips(('Rails',), .28, idle=glow3), **T)
def Turret3(k):                   # rail gun: two tall blades with light between them
    y = 'Yaw'; c = 'magenta'; mount(k, c, 3)
    for s in (1, -1): k.prism('hull', 'Rails', [(.46, .92), (.30, 1.46), (-.30, 1.42), (-1.30, 1.28), (-2.0, 1.20), (-2.0, 1.04), (-1.1, .94), (-.2, .84)], .13, (.20*s, 0, 0), bevel=.025, axis='X', detail=True); k.box('p_'+c, 'Rails', (.05, .50, .10), (.28*s, -.98, 1.12), (4, 0, 0), bevel=.012, detail=False); k.box('trim', 'Rails', (.17, .16, .22), (.20*s, -1.90, 1.12), bevel=.02, detail=False)
    k.box('q_'+c, 'Plasma', (.13, 1.86, .10), (0, -.98, 1.14), bevel=.02, detail=False)
    for i, r in enumerate((.36, .40, .36)): k.ring('dark' if i % 2 else 'pale', 'Rails', r, .25, .13, (0, .38-.30*i, 1.14), axis='Y', bevel=.025, verts=24, detail=False)
    k.ring('g_'+c, 'Rails', .385, .3, .03, (0, .23, 1.14), axis='Y', bevel=0, verts=24, detail=False); k.ring('g_'+c, 'Rails', .385, .3, .03, (0, -.07, 1.14), axis='Y', bevel=0, verts=24, detail=False)
    k.box('dark', y, (.62, .80, .30), (0, .12, .72), bevel=.05, detail=False)
    for s in (1, -1): k.prism('hull', y, [(-.34, .58), (-.20, 1.10), (.24, 1.14), (.46, .58)], .14, (.44*s, .06, 0), bevel=.03, axis='X', detail=False); k.cyl('trim', y, .10, .06, (.52*s, .06, .98), axis='X', bevel=.015, verts=18, detail=False)
    k.cyl('dark', 'Rails', .25, .30, (0, .60, 1.14), axis='Y', bevel=.05, verts=22, detail=False); k.cyl('g_'+c, 'Rails', .13, .02, (0, .755, 1.14), axis='Y', bevel=0, verts=18, detail=False)
def glow4(P, t, G): P.loc('Core', 0, 0, .04*osc(t)/G[2]); P.rot('Core', 0, 0, 180*t)
@model(2, bones=B(Yaw=((0, 0, PV), R), Lance=((0, -.2, 1.55), 'Yaw'), Core=((0, .18, 1.55), 'Yaw'), Muzzle=((0, -1.3, 1.55), 'Yaw')), clips=turret_clips(('Lance',), .30, ('Core',), glow4), **T)
def Turret4(k):                   # sun ring: a standing hoop that focuses one lance
    y = 'Yaw'; c = 'gold'; mount(k, c, 4); z = 1.55; k.lathe('dark', y, [(0, .58), (.48, .58), (.40, .78), (.24, .92), (0, .92)], verts=26, detail=False)
    for j in range(4): k.ring('pale', y, .84, .66, .20, (0, .08, z), axis='Y', bevel=.035, verts=44, arc=(90*j+45+7, 90*j+45+83), detail=False); k.ring('g_gold', y, .665, .635, .07, (0, .08, z), axis='Y', bevel=0, verts=44, arc=(90*j+45+12, 90*j+45+78), detail=False)
    for j in range(4):
        with k.group(loc=(0, .08, z), rot=(0, 45+90*j, 0)): k.prism('p_gold', y, [(.56, -.09), (.92, -.14), (1.00, 0), (.92, .14), (.56, .09)], .26, bevel=.025, axis='Y', detail=False)
    st = [(.42, .64, .13, .42), (.62, .92, .10, .36), (.72, 1.20, .06, .30)]
    for a in (0, 180): tusk(k, 'hull', y, st, a=a)
    k.sphere('q_gold', 'Core', .25, (0, .14, z), seg=20); [k.tube('trim', y, [(.62*cos(radians(90*j)), .08, z+.62*sin(radians(90*j))), (.27*cos(radians(90*j)), .10, z+.27*sin(radians(90*j)))], .03, smooth=False) for j in range(4)]
    k.lathe('hull', 'Lance', [(.30, 0), (.26, .18), (.13, .55), (.075, 1.10), (.03, 1.12), (.20, 0)], (0, -.12, z), (180, 0, 0), axis='Y', verts=20, detail=False)
    for q, r in ((.22, .285), (.50, .19)): k.ring('p_gold', 'Lance', r, r-.07, .06, (0, -.12-q, z), axis='Y', bevel=.012, verts=22, detail=False)
    k.sphere('g_gold', 'Lance', .07, (0, -1.24, z), seg=10)

# ------------------------------------------------------------------ Generator: caged column of green fire, three heights
def gen(k, stage):
    c = 'green'; b = 'Cap'; h = (1.55, 2.35, 3.25)[stage-1]; r = (.66, .66, .70)[stage-1]; z0 = .62; z1 = z0+h; n = (4, 4, 8)[stage-1]
    H_ = Hull([(.0, 1.82, 1.82, .62), (.22, 1.82, 1.82, .62), (.36, 1.66, 1.66, .56)]); mass(k, 'dark', R, [(0, 1.84, 1.84, .62), (.20, 1.84, 1.84, .62), (.34, 1.68, 1.68, .56)], bevel=.04, detail=True)
    disc(k, 'hull', R, 1.42, .30, .50, .10, 40, detail=True); disc(k, 'iron', R, 1.02, .46, .60, .04); k.lathe('hull', b, [(0, .46), (.98, .46), (.92, .62), (r+.12, z0+.14), (r+.06, z0+.20), (0, z0+.2)], verts=34, detail=False); halo(k, 'g_'+c, b, .955, .05, .56, .045)
    plates(k, 'hull', R, [(.44, 1.39), (.505, 1.30), (.515, 1.10)], 8, 5, .05, .02, 22.5, alt=((1, 3, 5, 7), 'pale') if stage == 3 else None); bolts(k, R, 1.05, .60, 16, 11, .026)
    for i in spin(k, 4): vent(k, R, .62, .24, (0, -1.60, .355)) if i else None
    k.cyl('q_'+c, 'Core', r, h, (0, 0, z0+h/2), bevel=0, verts=32, detail=False)                             # the fire
    top = [(0, z1-.12), (r+.10, z1-.12), (r+.16, z1), (r+.10, z1+.14), (r-.10, z1+.26), (0, z1+.28)]; k.lathe('dark', b, top, verts=34, detail=False); plates(k, 'hull', b, [(z1+.02, r+.155), (z1+.14, r+.09), (z1+.255, r-.10)], 6, 7, .05, .025, 0, alt=((0, 2, 4), 'pale')); disc(k, 'iron', b, r-.16, z1+.2, z1+.30, .03, 28); halo(k, 'p_'+c, b, r+.21, .10, z1+.01, .09)
    for i in range(3): k.cyl('dark', b, .10, .16, (.34*cos(radians(90+120*i)), .34*sin(radians(90+120*i)), z1+.30), bevel=.02, verts=16, detail=False); k.cyl('g_'+c, b, .06, .02, (.34*cos(radians(90+120*i)), .34*sin(radians(90+120*i)), z1+.385), bevel=0, verts=12, detail=False)
    st = [(1.50, .34, .20, .44), (1.36, .34+h*.30, .15, .36), (1.02, .55+h*.72, .11, .30), (r+.13, z1+.06, .09, .26)]
    for i in range(n):
        a = 45+360/n*i; m = i % 2 and n == 8; s = st if not m else [(x*.93, z, w*.7, d*.6) for x, z, w, d in st]
        tusk(k, 'pale' if m else 'hull', 'Pylon%d' % (i % 4), s, a=a, detail=not m); spine(k, 'g_'+c, 'Pylon%d' % (i % 4), s, .38, .80, .08, .02, a=a) if not m else None
    for i in spin(k, 4, 45): k.prism('p_'+c, R, [(1.30, .34), (1.86, .34), (1.82, .52), (1.66, .72), (1.44, .72)], .54, bevel=.04, detail=False)
    if stage < 3: zs = [z0+h*.55]
    else: zs = [z0+h*.40, z0+h*.72]
    for j, z in enumerate(zs if stage > 1 else []):
        for q in range(3): k.ring('trim', 'Ring%d' % (j+1), r+.22, r+.08, .13, (0, 0, z), bevel=.03, verts=36, arc=(120*q+7, 120*q+113), detail=False); k.ring('g_'+c, 'Ring%d' % (j+1), r+.235, r+.2, .04, (0, 0, z), bevel=0, verts=36, arc=(120*q+25, 120*q+95), detail=False)
    if stage == 1: k.ring('trim', 'Ring1', r+.06, r-.03, .10, (0, 0, z0+h*.55), bevel=.02, verts=34, detail=False)
    th = (.55, .85, 1.25)[stage-1]                                          # upright gas bottles on the flanks
    for s, t in ((1, 'Tank_L'), (-1, 'Tank_R')):
        for y in ((0,) if stage == 1 else (-.36, .36)):
            k.lathe('dark', t, [(0, .34), (.27, .34), (.27, .50), (0, .50)], (1.46*s, y, 0), verts=22, detail=False); k.lathe('q_'+c, t, [(0, .5), (.21, .5), (.21, .5+th*.7), (0, .5+th*.7)], (1.46*s, y, 0), verts=20, detail=False); k.lathe('hull', t, [(0, .5+th*.62), (.26, .5+th*.62), (.26, .5+th*.8), (.16, .5+th), (0, .52+th)], (1.46*s, y, 0), verts=22, detail=False)
    if stage == 3:
        st = [(r-.02, z1+.10, .10, .22), (r+.16, z1+.42, .08, .20), (r+.06, z1+.80, .05, .14), (r-.22, z1+1.08, .01, .05)]
        for i in range(4): tusk(k, 'pale', b, st, a=90*i, bevel=.014)
        k.sphere('q_'+c, 'Core', .30, (0, 0, z1+.52), seg=20)
    with k.group(loc=(0, -1.52, .36)): k.box('iron', R, (.70, .30, .16), (0, 0, .04), bevel=.03, detail=False); [k.box('g_'+c, R, (.12, .18, .02), (-.2+.2*i, 0, .125), bevel=0, detail=False) for i in range(stage)]
def gen_bones(z): return B(Cap=((0, 0, .4), R), Core=((0, 0, z), 'Cap'), Ring1=((0, 0, z), 'Cap'), Ring2=((0, 0, z), 'Cap'), Tank_L=((1.46, 0, .4), R), Tank_R=((-1.46, 0, .4), R), **{'Pylon%d' % i: ((0, 0, .4), R) for i in range(4)})
def gen_clips(arm, G):
    def run(P, t, f): P.rot('Core', 0, 0, 360*t); P.rot('Ring1', 0, 0, -120*t); P.rot('Ring2', 0, 0, 120*t); P.loc('Ring1', 0, 0, .10*osc(t)/G[2]); P.loc('Ring2', 0, 0, -.10*osc(t)/G[2])
    ac.action(arm, 'Idle', 300, run, loop=True); ac.action(arm, 'Work', 200, run, loop=True)
    out = [(cos(radians(45+90*i)), sin(radians(45+90*i))) for i in range(4)]
    armour.spawn(arm, [('Root', 0, (0, 0, -.45)), ('Cap', .10, (0, 0, -1.6)), ('Tank_L', .34, (.7, 0, 0)), ('Tank_R', .38, (-.7, 0, 0)), *[('Pylon%d' % i, .24+.06*i, (.8*x, .8*y, 0)) for i, (x, y) in enumerate(out)], ('Ring1', .54, (0, 0, .5)), ('Ring2', .58, (0, 0, .5))], G)
    armour.death(arm, [('Cap', (.05, -.10), .6, 6), ('Tank_L', (.24, -.05), .12, 14), ('Tank_R', (-.24, .05), .12, 14), *[('Pylon%d' % i, (.45*x, .45*y), .15, 20) for i, (x, y) in enumerate(out)], ('Ring1', (.16, .10), .3, 9)], G)
@model(4, bones=gen_bones(1.4), clips=gen_clips, scale=1.7)
def Generator(k): gen(k, 1)
@model(4, bones=gen_bones(1.8), clips=gen_clips, scale=1.7)
def Generator2(k): gen(k, 2)
@model(4, bones=gen_bones(2.2), clips=gen_clips, scale=1.7)
def Generator3(k): gen(k, 3)

# ------------------------------------------------------------------ Market: a round landing dish with a trade shuttle, freight stacked along the rim
def crate(k, x, y, z, a, role, bone=R, s=(.74, .40, .38)):
    with k.group(loc=(x, y, z), rot=(0, 0, a)):
        k.box(role, bone, s, (0, 0, s[2]/2), bevel=.03, detail=False)
        for i in (-1, 1): k.box('iron', bone, (.05, s[1]+.02, s[2]+.02), (i*s[0]*.36, 0, s[2]/2), bevel=.01, detail=False)
        k.box('dark', bone, (s[0]*.5, s[1]*.6, .02), (0, 0, s[2]+.004), bevel=0, detail=False)
def market_clips(arm, G):
    def run(P, t, h):
        u = ac.curve(t, [(0, 0), (.30, 0), (.50, 1), (.70, 1), (.92, 0), (1, 0)]); P.loc('Ship', 0, 0, (h*u+.02*osc(t, 4)*u)/G[2]); P.rot('Ship', 0, 0, 14*u*osc(t, 1)); P.rot('Boom', 0, 0, 26*osc(t))
    ac.action(arm, 'Idle', 300, lambda P, t, f: run(P, t, .28), loop=True); ac.action(arm, 'Work', 240, lambda P, t, f: run(P, t, .70), loop=True)
    armour.spawn(arm, [('Root', 0, (0, 0, -.7)), ('Dish', .16, (0, 0, -.8)), ('Boom', .40, (0, 0, .7)), ('Ship', .54, (0, 0, 1.6))], G); armour.death(arm, [('Dish', (.06, -.05), .30, 6), ('Boom', (-.3, .2), .8, 26), ('Ship', (.25, -.3), .4, 22)], G)
@model(4, bones=B(Dish=((0, 0, .5), R), Ship=((0, -.15, 1.0), 'Dish'), Boom=((-1.18, 1.12, 1.9), R), Core=((0, 0, .9), 'Dish')), clips=market_clips, scale=1.7)
def Market(k):
    c = 'amber'; d = 'Dish'; disc(k, 'dark', R, 1.50, 0, .24, .08, 40); k.lathe('hull', R, [(0, .2), (1.02, .2), (.80, .60), (0, .60)], verts=34, detail=False)
    for i in spin(k, 4, 45): foot(k, 1.56, 0, 0, 1.15); tusk(k, 'hull', R, [(1.62, .20, .10, .26), (1.52, .52, .08, .22), (1.34, .80, .08, .22)])
    k.lathe('hull', d, [(0, .56), (.95, .56), (1.72, .84), (1.82, .92), (1.82, 1.04), (1.72, 1.10), (1.60, 1.06), (1.50, .94), (0, .94)], verts=48, detail=False); disc(k, 'dark', d, 1.52, .92, .965, .01, 44)
    halo(k, 'p_'+c, d, 1.83, .07, .985, .07, verts=48); plates(k, 'hull', d, [(.86, 1.735), (.93, 1.79)], 12, 4, .04, .02, 0, alt=((3, 7, 11), 'pale')); halo(k, 'p_'+c, d, 1.18, .10, .972, .02, verts=44); halo(k, 'g_'+c, d, .74, .045, .975, .02)
    for i in spin(k, 4, 0): k.box('p_'+c, d, (.26, .12, .02), (.92, 0, .972), bevel=0, detail=False)
    for i in spin(k, 12, 15): k.box('g_'+c, d, (.09, .06, .04), (1.655, 0, 1.10), (0, -20, 0), bevel=0, detail=False)
    # shuttle, nose to the front
    with k.group(loc=(0, -.15, 0)):
        k.prism('pale', 'Ship', [(-.80, 1.12), (-.70, 1.24), (-.28, 1.46), (.50, 1.46), (.62, 1.34), (.62, 1.10), (-.60, 1.06)], .50, bevel=.05, axis='X', detail=True); k.prism('iron', 'Ship', [(-.66, 1.27), (-.31, 1.455), (-.10, 1.48), (-.18, 1.40), (-.56, 1.20)], .34, bevel=.02, axis='X', detail=False)
        for s in (1, -1): k.prism('p_'+c, 'Ship', [(.22*s, -.30), (.74*s, .22), (.74*s, .58), (.22*s, .50)][::s], .08, (0, 0, 1.24), bevel=.02, axis='Z', detail=False); k.cyl('dark', 'Ship', .13, .52, (.44*s, .38, 1.24), axis='Y', bevel=.03, verts=18, detail=False); k.cyl('g_'+c, 'Ship', .09, .02, (.44*s, .65, 1.24), axis='Y', bevel=0, verts=14, detail=False)
    # freight on the back rim, crane beside it
    for x, y, z, a, r in ((.15, 1.42, .96, 4, 'p_'+c), (.95, 1.18, .96, -36, 'pale'), (.34, 1.44, 1.34, 0, 'dark'), (1.42, .52, .96, -70, 'p_'+c), (1.05, 1.08, 1.34, -40, 'p_'+c)): crate(k, x, y, z, a, r, d)
    k.box('dark', R, (.42, .42, 1.2), (-1.18, 1.12, .62), bevel=.04, taper=(.7, .7), detail=False); k.box('hull', R, (.30, .30, .9), (-1.18, 1.12, 1.55), bevel=.03, detail=False)
    k.box('hull', 'Boom', (.46, .50, .34), (-1.18, 1.12, 2.08), bevel=.05, detail=False); k.box('g_'+c, 'Boom', (.30, .03, .10), (-1.18, .86, 2.12), bevel=0, detail=False)
    with k.along((-1.18, 1.0, 2.24), (-.05, .55, 2.50)): k.box('p_'+c, 'Boom', (.16, .16, 1.22), (0, 0, .61), bevel=.025, taper=(.6, .6), detail=False)
    with k.along((-1.18, 1.2, 2.24), (-1.62, 1.40, 2.32)): k.box('iron', 'Boom', (.26, .26, .40), (0, 0, .26), bevel=.03, detail=False)
    k.cyl('iron', 'Boom', .018, .52, (-.08, .56, 2.24), bevel=0, verts=8, detail=False); k.box('trim', 'Boom', (.26, .18, .10), (-.08, .56, 1.96), bevel=.02, detail=False)

# ------------------------------------------------------------------ Depot: vaulted hangar with a lit bay, control tower at its side
def depot_clips(arm, G):
    def run(P, t, d): P.rot('Radar', 0, 0, 360*t); P.loc('Door', 0, 0, -d*ac.curve(t, [(0, 0), (.35, 0), (.5, 1), (.7, 1), (.85, 0), (1, 0)])/G[2]); P.loc('Cart', 0, -.55*(.5-.5*cos(2*pi*t))/G[1], 0)
    ac.action(arm, 'Idle', 270, lambda P, t, f: run(P, t, 0), loop=True); ac.action(arm, 'Work', 210, lambda P, t, f: run(P, t, .42), loop=True)
    armour.spawn(arm, [('Root', 0, (0, 0, -1.4)), ('Tower', .30, (0, 0, -1.8)), ('Door', .42, (0, 0, .4)), ('Radar', .56, (0, 0, .5)), ('Cart', .5, (0, .8, 0))], G); armour.death(arm, [('Tower', (.2, -.1), .8, 12), ('Radar', (.1, -.1), 1.0, 30), ('Door', (0, -.2), .5, 10)], G)
@model(4, bones=B(Tower=((1.26, .35, .3), R), Radar=((1.26, .35, 2.75), 'Tower'), Door=((-.50, -1.0, 1.2), R), Cart=((-.50, -.6, .4), R), Core=((-.50, -1.1, .8), R)), clips=depot_clips, scale=1.7)
def Depot(k):
    c = 'teal'; X = -.50; mass(k, 'dark', R, [(0, 1.84, 1.84, .30), (.18, 1.84, 1.84, .30), (.28, 1.74, 1.74, .26)], bevel=.035, detail=True)
    arch(k, 'dark', R, 1.20, 1.56, .10, -1.02, 1.62, .24, X, bevel=0); mk = [(-1.02, -.50, 'hull'), (-.44, .06, 'hull'), (.12, .62, 'p_'+c), (.68, 1.18, 'hull')]
    for a, b, r in mk:                                              # roof plates in three strips, ribs between
        for u0, u1 in ((6, 58), (62, 118), (122, 174)): arch(k, r, R, 1.27, 1.63, .08, a+.02, b-.02, .24, X, n=8, bevel=.02, a0=u0, a1=u1, detail=r == 'hull')
    arch(k, 'hull', R, 1.25, 1.60, .08, 1.22, 1.64, .24, X, bevel=.02); [arch(k, 'iron', R, 1.24, 1.60, .10, y-.05, y+.05, .24, X, bevel=0) for y in (-.47, .09, .65, 1.2)]
    arch(k, 'pale', R, 1.38, 1.74, .24, -1.22, -.96, .24, X, bevel=.03); arch(k, 'g_'+c, R, 1.15, 1.51, .06, -1.235, -1.10, .24, X, bevel=0, a0=4, a1=176)
    arch(k, 'p_'+c, R, 1.40, 1.76, .10, -1.16, -1.04, .24, X, bevel=.015, a0=64, a1=116)
    k.prism('void', R, [(X+1.12*cos(radians(9*i)), .24+1.46*sin(radians(9*i))) for i in range(21)], .04, (0, -.30, 0), bevel=0, detail=False); k.box('hull', R, (2.0, .9, .05), (X, -.72, .30), bevel=.01, detail=True); [k.box('g_'+c, R, (.07, .80, .02), (X+q*.62, -.74, .335), bevel=0, detail=False) for q in (1, -1)]; [k.box('q_'+c, R, (.05, .5, .9), (X+q*1.03, -.62, .82), (0, q*-8, 0), bevel=0, detail=False) for q in (1, -1)]
    for i in range(4): k.box('q_'+c, R, (1.9-.40*i+.1*(i == 0), .03, .20), (X, -.335, .46+.27*i), bevel=0, detail=False)
    for s in (1, -1): k.box('hull', R, (.10, .10, 1.2), (X+s*.42, -.36, .86), bevel=.01, detail=False); vent(k, R, .30, .5, (1.32, .0, .29)) if s > 0 else None
    for i in range(3): k.box('hull', 'Door', (1.86-.34*i, .07, .17), (X, -.88, 1.20+.18*i), bevel=.02, detail=False)
    k.box('p_'+c, 'Door', (1.90, .09, .07), (X, -.89, 1.10), bevel=.015, detail=False)
    k.prism('hull', R, [(-1.84, .16), (-1.10, .32), (-1.0, .32), (-1.0, .10), (-1.84, .10)], 1.70, (X, 0, 0), bevel=.02, axis='X', detail=False); [k.box('g_'+c, R, (.06, .46, .02), (X+s*.74, -1.46, .262), (12, 0, 0), bevel=0, detail=False) for s in (1, -1)]
    with k.group(loc=(X, -.55, .32)):                                 # ore cart runs in and out
        k.box('trim', 'Cart', (.74, .56, .26), (0, 0, .19), bevel=.04, detail=False); [k.lathe('ore', 'Cart', [(0, -.16), (.12, -.05), (.10, .12), (0, .26)], (x, y, .40), (r, r*1.7, 0), verts=6, detail=False) for x, y, r in ((-.2, .05, -14), (.02, -.08, 8), (.2, .08, 16), (0, .14, -6))]
    # tower
    t = 'Tower'; mass(k, 'hull', t, [(.2, .46, .52, .10), (1.5, .36, .42, .09)], (1.26, .35), bevel=.03); mass(k, 'dark', t, [(1.46, .40, .46, .10), (1.62, .56, .62, .14), (1.70, .56, .62, .14)], (1.26, .35), bevel=.025, detail=False)
    mass(k, 'q_'+c, t, [(1.70, .49, .55, .13), (2.00, .53, .59, .14)], (1.26, .35), bevel=0, detail=False); [k.box('iron', t, (.05, .05, .34), (1.26+x*.50, .35+y*.42, 1.85), bevel=0, detail=False) for x in (-1, 1) for y in (-1, 0, 1)]; [k.box('iron', t, (.05, .05, .34), (1.26+x*.20, .35+y*.57, 1.85), bevel=0, detail=False) for x in (-1, 1) for y in (-1, 1)]
    mass(k, 'pale', t, [(1.99, .60, .66, .16), (2.10, .60, .66, .16), (2.22, .44, .50, .12)], (1.26, .35), bevel=.03, detail=True); k.cyl('iron', t, .06, .50, (1.26, .35, 2.42), bevel=0, verts=12, detail=False)
    k.box('p_'+c, 'Radar', (.92, .10, .20), (1.26, .35, 2.74), bevel=.03, detail=False); k.box('trim', 'Radar', (.12, .16, .28), (1.26, .35, 2.72), bevel=.02, detail=False)
    for z in (.62, 1.0): k.box('g_'+c, t, (.26, .03, .07), (1.26, -.135+z*.055, z), bevel=0, detail=False)
    for y, h in ((-.72, .50), (-1.14, .38)): k.box('p_'+c if h > .4 else 'pale', R, (.58, .36, h), (1.30, y, .26+h/2), bevel=.03, detail=False); k.box('iron', R, (.08, .38, h+.01), (1.30, y, .26+h/2), bevel=0, detail=False)
    [k.cyl('dark', R, .15, .22, (1.30, 1.25+.0*s, .34), bevel=.02, verts=18, detail=False) for s in (0,)]; k.lathe('hull', R, [(0, .28), (.30, .28), (.30, .95), (.18, 1.10), (0, 1.12)], (1.32, 1.32, 0), verts=22, detail=False); halo(k, 'g_'+c, R, .312, .03, .82, .05, (1.32, 1.32))

# ------------------------------------------------------------------ Library: a slender spire of three blades round a violet flame, floating rings of tablets
def lib_clips(arm, G):
    def run(P, t, a):
        for i, (b, d) in enumerate((('Ring1', 120), ('Ring2', -120))): P.rot(b, 0, 0, d*t); P.loc(b, 0, 0, a*osc(t+.33*i)/G[2])
        P.rot('Core', 0, 0, 180*t); P.loc('Core', 0, 0, .08*osc(t)/G[2])
    ac.action(arm, 'Idle', 330, lambda P, t, f: run(P, t, .08), loop=True); ac.action(arm, 'Work', 180, lambda P, t, f: run(P, t, .16), loop=True)
    armour.spawn(arm, [('Root', 0, (0, 0, -.6)), ('Spire', .12, (0, 0, -3.)), ('Core', .42, (0, 0, .5)), ('Ring1', .44, (0, 0, -.6)), ('Ring2', .50, (0, 0, -.6))], G); armour.death(arm, [('Spire', (.25, .15), 1.2, 14), ('Core', (0, -.2), 1.5, 20), ('Ring1', (.2, 0), .8, 10), ('Ring2', (-.2, .1), 1.4, 12)], G)
def ngon(r, n, rot=0): return [(r*cos(radians(rot+360*i/n)), r*sin(radians(rot+360*i/n))) for i in range(n)]
@model(4, bones=B(Spire=((0, 0, .5), R), Core=((0, 0, 2.9), 'Spire'), Ring1=((0, 0, 1.25), 'Spire'), Ring2=((0, 0, 2.1), 'Spire')), clips=lib_clips, scale=1.7)
def Library(k):
    c = 'violet'; s = 'Spire'; k.prism('dark', R, ngon(1.86, 6, 30), .22, (0, 0, .11), bevel=.04, axis='Z', detail=True); k.prism('hull', R, ngon(1.50, 6, 30), .20, (0, 0, .30), bevel=.04, axis='Z', detail=True); k.prism('dark', R, ngon(1.12, 6, 30), .16, (0, 0, .47), bevel=.03, axis='Z', detail=False)
    k.prism('g_'+c, R, ngon(1.53, 6, 30), .03, (0, 0, .225), bevel=0, axis='Z', detail=False)
    for i in spin(k, 3, 30): mass(k, 'hull', R, [(.18, .17, .17, .05), (.95, .10, .10, .03)], (1.52, 0), bevel=.02, detail=False); ac.Kit.lathe(k, 'q_'+c, R, [(0, .93), (.11, 1.08), (0, 1.45)], (1.52, 0, 0), verts=4, detail=False)
    for i in range(3): k.box('pale', R, (.70, .16, .06), (0, -1.36+.17*i, .27+.09*i), bevel=.015, detail=False)
    ac.Kit.lathe(k, 'dark', s, [(0, .5), (.50, .5), (.34, 1.3), (.26, 1.75), (.30, 1.85), (.30, 1.95), (0, 1.98)], verts=6, detail=True); k.prism('g_'+c, s, ngon(.24, 6), .03, (0, 0, 1.99), bevel=0, axis='Z', detail=False)
    st = [(.98, .50, .24, .56), (.82, 1.20, .20, .50), (.62, 2.10, .16, .40), (.52, 3.10, .12, .30), (.32, 3.90, .07, .18), (.08, 4.62, .01, .05)]
    for i in range(3): a = 90+120*i; tusk(k, 'hull', s, st, a=a, detail=True, bevel=.025); spine(k, 'g_'+c, s, st, .12, .86, .07, .022, a=a); tusk(k, 'p_'+c, s, [(1.16, .50, .11, .56), (1.04, .82, .08, .48), (.95, 1.08, .03, .40)], a=a)
    gem(k, 'q_'+c, 'Core', .30, 2.15, 3.65, 6, waist=.40)
    for z, r, b, n in ((1.30, 1.30, 'Ring1', 6), (2.65, .92, 'Ring2', 0)):
        for j in range(3): k.ring('pale', b, r, r-.11, .10, (0, 0, z), bevel=.02, verts=44, arc=(120*j+8, 120*j+112), detail=False); k.ring('g_'+c, b, r+.012, r-.02, .035, (0, 0, z), bevel=0, verts=44, arc=(120*j+14, 120*j+106), detail=False)
        for i in spin(k, n): k.box('hull', b, (.09, .36, .56), (r+.02, 0, z+.04), bevel=.02, detail=False); k.box('g_'+c, b, (.01, .22, .06), (r+.07, 0, z+.14), bevel=0, detail=False); k.box('g_'+c, b, (.01, .22, .06), (r+.07, 0, z-.02), bevel=0, detail=False)

# ------------------------------------------------------------------ Detector: one big tilted dish on a mast
def det_clips(arm, G):
    ac.action(arm, 'Idle', 300, lambda P, t, f: P.rot('Dish', 0, 0, 360*t), loop=True)
    armour.spawn(arm, [('Root', 0, (0, 0, -.5)), ('Dish', .30, (0, 0, -1.))], G); armour.death(arm, [('Dish', (.35, -.3), .9, 34)], G)
@model(2, bones=B(Dish=((0, 0, 1.0), R), Core=((0, -.42, 1.95), 'Dish')), clips=det_clips, scale=1.25)
def Detector(k):
    c = 'white'; d = 'Dish'; disc(k, 'dark', R, .72, 0, .16, .05); disc(k, 'hull', R, .52, .14, .30, .08); k.lathe('dark', R, [(0, .28), (.26, .28), (.17, .55), (.15, 1.0), (0, 1.0)], verts=22, detail=False)
    for a in (45, 135, 225, 315): tusk(k, 'hull', R, [(.92, .02, .09, .22), (.74, .26, .08, .20), (.40, .62, .06, .16), (.16, .92, .05, .13)], a=a); k.group
    for i in spin(k, 4, 45): k.box('p_cyan', R, (.18, .28, .08), (.90, 0, .05), bevel=.02, detail=False)
    halo(k, 'g_'+c, R, .46, .05, .305, .03)
    k.cyl('trim', d, .21, .12, (0, 0, 1.04), bevel=.03, verts=22, detail=False); [k.box('hull', d, (.08, .26, .46), (.17*s, .02, 1.28), bevel=.02, detail=False) for s in (1, -1)]; k.box('iron', d, (.24, .30, .26), (0, .22, 1.24), bevel=.03, detail=False)
    with k.group(loc=(0, .10, 1.52), rot=(38, 0, 0)):                      # bowl opens up and to the front
        bowl = [(.0, .0), (.30, .03), (.60, .13), (.90, .32)]; k.lathe('hull', d, [(0, -.12), (.22, -.10), (.55, .02), (.86, .22), (.93, .32), (.90, .335), (.58, .15), (.28, .05), (0, .02)], verts=40, detail=False)
        def f(u, v): r = .10+.76*v; return (r*cos(2*pi*u), r*sin(2*pi*u), .045+.27*(r/.88)**2)
        k.centre = Vector((0, 0, 9)); 
        cells = [(i/8, (i+1)/8, .02, .48, 'pale', 0, 0) for i in range(8)]+[(i/8, (i+1)/8, .54, .98, 'pale', 0, 0) for i in range(8)]
        P_ = lambda r: .05+.27*(r/.88)**2
        for r0, r1 in ((.10, .44), (.48, .84)):
            for i in range(8): _dishcell(k, 'pale', d, 45*i+1.6, 45*i+43.4, r0, r1, P_)
        _dishcell(k, 'g_cyan', d, 0, 360, .445, .475, lambda r: P_(r)+.004, 40); k.ring('p_cyan', d, .945, .885, .07, (0, 0, .325), bevel=.015, verts=44, detail=False)
        for a in (90, 210, 330): k.tube('trim', d, [(.74*cos(radians(a)), .74*sin(radians(a)), .26), (.05*cos(radians(a)), .05*sin(radians(a)), .74)], .022, smooth=False)
        k.lathe('dark', d, [(0, .64), (.09, .66), (.11, .76), (.07, .86), (0, .87)], verts=18, detail=False); k.sphere('g_'+c, 'Core', .075, (0, 0, .62), seg=12)
def _dishcell(k, role, bone, a0, a1, r0, r1, z, n=6):
    V = []; m = 4 if r1-r0 > .1 else 1
    for lift in (.018, -.01):
        for j in range(m+1):
            r = r0+(r1-r0)*j/m
            for i in range(n+1): a = radians(a0+(a1-a0)*i/n); V.append((r*cos(a), r*sin(a), z(r)+lift))
    q = (m+1)*(n+1); I = lambda l, j, i: l*q+j*(n+1)+i; F = []
    for j in range(m):
        for i in range(n): F += [(I(0, j, i), I(0, j, i+1), I(0, j+1, i+1), I(0, j+1, i)), (I(1, j, i), I(1, j+1, i), I(1, j+1, i+1), I(1, j, i+1))]
    for i in range(n): F += [(I(0, 0, i), I(1, 0, i), I(1, 0, i+1), I(0, 0, i+1)), (I(0, m, i), I(0, m, i+1), I(1, m, i+1), I(1, m, i))]
    if a1-a0 < 359:
        for j in range(m): F += [(I(0, j, 0), I(0, j+1, 0), I(1, j+1, 0), I(1, j, 0)), (I(0, j, n), I(1, j, n), I(1, j+1, n), I(0, j+1, n))]
    k.mesh(role, bone, V, F, bevel=0, detail=False)

# ------------------------------------------------------------------ MercCenter: horned keep with banner fins
def merc_clips(arm, G):
    def run(P, t, d): P.loc('Gate', 0, 0, d*ac.curve(t, [(0, 0), (.3, 1), (.6, 1), (.9, 0), (1, 0)])/G[2]); [P.loc('Fin%d' % i, 0, 0, .06*osc(t+.3*i)/G[2]) for i in range(3)]
    ac.action(arm, 'Idle', 240, lambda P, t, f: run(P, t, .06), loop=True); ac.action(arm, 'Work', 180, lambda P, t, f: run(P, t, .50), loop=True)
    armour.spawn(arm, [('Root', 0, (0, 0, -1.4)), ('Horn_L', .30, (.6, 0, -.6)), ('Horn_R', .34, (-.6, 0, -.6)), *[('Fin%d' % i, .42+.05*i, (0, .2, -.9)) for i in range(3)], ('Gate', .5, (0, 0, .5))], G); armour.death(arm, [('Horn_L', (.4, -.1), .8, 34), ('Horn_R', (-.4, -.1), .8, 34), *[('Fin%d' % i, (.2*(i-1), .3), .8, 30) for i in range(3)], ('Gate', (0, -.3), .3, 20)], G)
@model(3, bones=B(Gate=((0, -1.05, .6), R), Horn_L=((1.12, -.95, .5), R), Horn_R=((-1.12, -.95, .5), R), Fin0=((-.55, .45, 1.3), R), Fin1=((0, .55, 1.3), R), Fin2=((.55, .45, 1.3), R), Core=((0, -1.1, .6), R)), clips=merc_clips, scale=1.5)
def MercCenter(k):
    c = 'orange'; mass(k, 'dark', R, [(0, 1.38, 1.38, .34), (.16, 1.38, 1.38, .34), (.24, 1.32, 1.32, .32)], bevel=.03, detail=True)
    H_ = Hull([(.2, 1.16, 1.10, .26, .08), (.95, .94, .90, .22, .10), (1.18, .98, .94, .22, .10), (1.34, .96, .92, .22, .10)]); mass(k, 'hull', R, H_.rows, bevel=.035, detail=True); mass(k, 'iron', R, [(1.30, .78, .74, .18, .10), (1.35, .78, .74, .18, .10)], bevel=0, detail=False)
    for f, us in (('R', (.2, .5, .8)), ('L', (.2, .5, .8)), ('B', (.25, .75))):                  # arrow slits and buttresses
        for u in us: p = on(H_.f(f, 0), u, .62, .0); n = normal(H_.f(f, 0)); a = {'R': 90, 'L': -90, 'B': 180}[f]; k.box('g_'+c, R, (.07, .05, .26), tuple(p), (0, 0, a), bevel=0, detail=False)
    for x, y, a in ((1.10, 0, 0), (1.10, .72, 0), (-1.10, 0, 180), (-1.10, .72, 180)): tusk(k, 'dark', R, [(1.24, .2, .12, .22), (1.10, .72, .10, .20), (.98, 1.16, .08, .18)] if a == 0 else [(-1.24, .2, .12, .22), (-1.10, .72, .10, .20), (-.98, 1.16, .08, .18)], a=0) if y == 0 else None
    for x in (-.72, -.36, 0, .36, .72): k.box('pale', R, (.24, .16, .16), (x, -.76, 1.40), bevel=.025, detail=False)
    # gatehouse
    k.prism('dark', R, [(-.66, .20), (-.56, 1.04), (-.38, 1.22), (.38, 1.22), (.56, 1.04), (.66, .20)], .42, (0, -.96, 0), bevel=.035, detail=False); k.prism('g_'+c, R, [(-.40, .24), (-.36, .84), (-.26, .94), (.26, .94), (.36, .84), (.40, .24)], .03, (0, -1.175, 0), bevel=0, detail=False)
    k.prism('iron', R, [(-.50, .20), (-.44, .92), (-.30, 1.06), (.30, 1.06), (.44, .92), (.50, .20), (.40, .20), (.355, .85), (.255, .95), (-.255, .95), (-.355, .85), (-.40, .20)], .08, (0, -1.19, 0), bevel=0, detail=False)
    for i in range(5): k.box('iron', 'Gate', (.055, .05, .60), (-.28+.14*i, -1.20, .52), bevel=.01, detail=False)
    k.box('iron', 'Gate', (.68, .06, .07), (0, -1.20, .46), bevel=.01, detail=False); k.prism('p_'+c, R, [(-.20, 1.30), (0, 1.02), (.20, 1.30), (0, 1.40)], .10, (0, -1.20, 0), bevel=.02, detail=False); k.box('pale', R, (.92, .26, .08), (0, -1.28, .22), bevel=.02, detail=False)
    for s, n in ((1, 'Horn_L'), (-1, 'Horn_R')):
        with k.group(loc=(0, -.86, 0), rot=(0, 0, -14 if s > 0 else 194)):
            st = [(1.10, .20, .26, .50), (1.26, .80, .22, .44), (1.36, 1.40, .17, .36), (1.26, 2.05, .11, .25), (.94, 2.72, .015, .06)]; tusk(k, 'pale', n, st, detail=True, bevel=.03); spine(k, 'g_'+c, n, st, .40, .85, .06, .02); [k.box('p_'+c, n, (q, w, .13), (x, 0, z), (0, a, 0), bevel=.03, detail=False) for x, z, q, w, a in ((1.27, .86, .52, .50, 12), (1.36, 1.34, .40, .40, 0))]
    vent(k, R, .60, .40, (.38, -.30, 1.37), n=5); disc(k, 'dark', R, .26, 1.34, 1.42, .03, 24, (-.36, -.28)); k.box('p_'+c, R, (.34, .07, .03), (-.36, -.28, 1.43), (0, 0, 45), bevel=.008, detail=False); k.box('p_'+c, R, (.34, .07, .03), (-.36, -.28, 1.43), (0, 0, -45), bevel=.008, detail=False)
    for i, (x, h) in enumerate(((-.62, 2.45), (0, 3.0), (.62, 2.45))):              # standing banner blades, face to the front
        b = 'Fin%d' % i; y = .62; e = 0 if i == 1 else (-1 if x < 0 else 1)
        k.prism('p_'+c, b, [(x-.20, 1.45), (x-.25, h-.45), (x+.10*e, h), (x+.25, h-.45), (x+.20, 1.45)], .10, (0, y, 0), bevel=.02, detail=False); k.prism('iron', b, [(x-.09, 1.9), (x-.11, h-.55), (x+.03*e, h-.32), (x+.11, h-.55), (x+.09, 1.9), (x, 1.75)], .03, (0, y-.055, 0), bevel=0, detail=False); k.box('g_'+c, b, (.05, .03, h-2.35 if i != 1 else .72), (x, y-.075, (1.9+h-.55)/2), bevel=0, detail=False)
        k.box('dark', b, (.50, .26, .26), (x, y, 1.45), bevel=.03, detail=False); k.box('trim', b, (.54, .16, .05), (x, y, 1.60), bevel=.01, detail=False)

# ------------------------------------------------------------------ Repository: four round silos with blue domes
def rep_clips(arm, G):
    def run(P, t, a): [P.loc('Lid%d' % i, 0, 0, a*max(0, osc(t+.25*i))/G[2]) for i in range(4)]; P.rot('Valve', 0, 0, 360*ac.curve(t, [(0, 0), (.4, .5), (.5, .5), (.9, 1), (1, 1)]))
    ac.action(arm, 'Idle', 300, lambda P, t, f: run(P, t, .06), loop=True); ac.action(arm, 'Work', 200, lambda P, t, f: run(P, t, .12), loop=True)
    armour.spawn(arm, [('Root', 0, (0, 0, -1.4)), *[('Lid%d' % i, .34+.05*i, (0, 0, .6)) for i in range(4)], ('Valve', .5, (0, 0, .4))], G); armour.death(arm, [('Lid%d' % i, (.25*(1 if i in (0, 3) else -1), .25*(1 if i < 2 else -1)), .8, 26) for i in range(4)], G)
SILO = ((.45, .45, 1.62), (-.45, .45, 1.62), (-.45, -.45, 1.16), (.45, -.45, 1.16))
def _dome(k, role, bone, x, y, h):
    with k.group(loc=(x, y, 0)): plates(k, role, bone, [(h+.02, .375), (h+.07, .365), (h+.18, .28), (h+.265, .15)], 6, 6, .03, .02, 0, bevel=.008)
@model(2, bones=B(Valve=((0, 0, 1.3), R), Core=((0, -.9, .6), R), **{'Lid%d' % i: ((x, y, h), R) for i, (x, y, h) in enumerate(SILO)}), clips=rep_clips, scale=1.25)
def Repository(k):
    c = 'blue'; mass(k, 'dark', R, [(0, .93, .93, .20), (.12, .93, .93, .20), (.18, .89, .89, .18)], bevel=.025, detail=False)
    for i, (x, y, h) in enumerate(SILO):
        k.lathe('hull', R, [(0, .14), (.44, .14), (.44, .24), (.40, .28), (.40, h), (0, h)], (x, y, 0), verts=30, detail=False); [k.ring('dark', R, .425, .38, .06, (x, y, .28+(h-.28)*q), bevel=.01, verts=30, detail=False) for q in (.36, .72)]
        k.ring('trim', R, .445, .36, .08, (x, y, h-.02), bevel=.02, verts=30, detail=False); k.lathe('dark', 'Lid%d' % i, [(0, h), (.37, h), (.37, h+.05), (.29, h+.17), (.15, h+.26), (0, h+.29)], (x, y, 0), verts=30, detail=False); k.group; _dome(k, 'p_'+c, 'Lid%d' % i, x, y, h); k.cyl('pale', 'Lid%d' % i, .10, .09, (x, y, h+.31), bevel=.02, verts=16, detail=False)
        if y < 0: k.box('iron', R, (.17, .06, h-.50), (x, y-.39, .30+(h-.36)/2), bevel=.012, detail=False); k.box('g_'+c, R, (.085, .03, (h-.62)), (x, y-.42, .30+(h-.36)/2), bevel=0, detail=False)
    k.box('dark', R, (.26, .26, 1.1), (0, 0, .7), bevel=.02, detail=False); [k.tube('trim', R, [(0, 0, z), (x*.62, y*.62, z)], .055, smooth=False) for (x, y, h), z in zip(SILO, (1.2, 1.2, .95, .95))]
    k.cyl('trim', 'Valve', .035, .20, (0, 0, 1.32), bevel=0, verts=10, detail=False); k.ring('p_'+c, 'Valve', .17, .125, .045, (0, 0, 1.42), bevel=.012, verts=24, detail=False); [k.box('trim', 'Valve', (.28, .035, .03), (0, 0, 1.42), (0, 0, 60*i), bevel=0, detail=False) for i in range(3)]
    for x in (-.86, .86):
        for j in range(5): k.box('trim', R, (.03, .16, .025), (x, .45, .36+.24*j), bevel=0, detail=False)

# ------------------------------------------------------------------ mines: a fan over a glowing gas well
def rotor(k, bone, n, r0, r1, z, h, role, tip, sweep=34, w=26):
    """curved impeller blades, pitched so light falls differently on each"""
    for i in range(n):
        V = []; m = 5
        for j in range(m+1):
            u = j/m; r = r0+(r1-r0)*u; a = 360*i/n+sweep*u; q = w*(1-.35*u)/2
            for s, dz in ((-1, -h/2), (1, h/2)):
                t = radians(a+s*q); V += [(r*cos(t), r*sin(t), z+dz+.02), (r*cos(t), r*sin(t), z+dz-.02)]
        F = []
        for j in range(m): o = j*4; F += [(o, o+2, o+6, o+4), (o+1, o+5, o+7, o+3), (o, o+4, o+5, o+1), (o+2, o+3, o+7, o+6)]
        F += [(0, 1, 3, 2), (m*4, m*4+2, m*4+3, m*4+1)]; k.mesh(role, bone, V, F, bevel=0, detail=False)
def housing(k, c):
    disc(k, 'dark', R, .93, 0, .14, .04); k.lathe('hull', R, [(.92, .10), (.94, .22), (.90, .38), (.80, .44), (.72, .42), (.70, .30), (.70, .10)], verts=40, detail=False); disc(k, 'w_'+c, R, .71, .10, .19, 0.001, 32); plates(k, 'hull', R, [(.16, .925), (.36, .90)], 8, 6, .04, .02, 22.5); halo(k, 'p_'+c, R, .925, .09, .385, .06)
    for i in spin(k, 4, 45): foot(k, .95, 0, 0, .80); k.box('trim', R, (.20, .13, .06), (.83, 0, .45), bevel=.015, detail=False)
def mine_clips(second=False):
    def f(arm, G):
        def run(P, t, n): P.rot('Core', 0, 0, 360*n*t); second and P.rot('Fan', 0, 0, -360*n*t)
        ac.action(arm, 'Idle', 240, lambda P, t, f: run(P, t, 1), loop=True); ac.action(arm, 'Work', 240, lambda P, t, f: run(P, t, 2), loop=True)
        p = ['Core']+(['Stack', 'Fan'] if second else []); armour.spawn(arm, [('Root', 0, (0, 0, -.4)), *[(b, .3+.1*i, (0, 0, .5)) for i, b in enumerate(p)]], G); armour.death(arm, [(b, (.2-.3*i, .15), .3+.3*i, 22) for i, b in enumerate(p)], G)
    return f
@model(2, size=1024, bones=B(Core=((0, 0, .4), R)), clips=mine_clips(), scale=1.25)
def Mine(k):
    c = 'green'; housing(k, c); rotor(k, 'Core', 6, .16, .69, .36, .13, 'pale', 'p_'+c); k.lathe('hull', 'Core', [(0, .22), (.22, .24), (.22, .42), (.15, .56), (0, .62)], verts=24, detail=False); halo(k, 'g_'+c, 'Core', .228, .03, .43, .035); disc(k, 'p_'+c, 'Core', .10, .56, .66, .03, 16)
    for a in (0, 180): tusk(k, 'hull', R, [(.98, .10, .10, .24), (.96, .42, .08, .22), (.84, .66, .06, .18), (.66, .74, .02, .10)], a=a)
@model(2, size=1024, bones=B(Core=((0, 0, .4), R), Stack=((0, 0, .5), R), Fan=((0, 0, 1.45), 'Stack')), clips=mine_clips(True), scale=1.25)
def Mine2(k):
    c = 'green'; housing(k, c); rotor(k, 'Core', 8, .26, .69, .36, .13, 'pale', 'p_'+c, w=22); k.ring('hull', 'Core', .30, .20, .20, (0, 0, .36), bevel=.03, verts=28, detail=False); s = 'Stack'
    k.cyl('q_'+c, s, .20, .92, (0, 0, .82), bevel=0, verts=24, detail=False); [k.ring('trim', s, .245, .19, .06, (0, 0, z), bevel=.015, verts=26, detail=False) for z in (.60, .92)]
    st = [(.94, .12, .11, .24), (.92, .55, .09, .22), (.70, .98, .07, .19), (.36, 1.22, .06, .16)]
    for i in range(4): tusk(k, 'hull', R, st, a=90*i); spine(k, 'g_'+c, R, st, .30, .80, .06, .02, a=90*i)
    k.lathe('hull', s, [(0, 1.18), (.34, 1.18), (.52, 1.34), (.54, 1.46), (.46, 1.50), (.42, 1.42), (0, 1.40)], verts=32, detail=False); disc(k, 'w_'+c, s, .42, 1.38, 1.425, 0.001, 28); halo(k, 'p_'+c, s, .55, .07, 1.45, .07); rotor(k, 'Fan', 6, .08, .42, 1.50, .08, 'pale', 'p_'+c, -34); disc(k, 'dark', 'Fan', .12, 1.44, 1.60, .05, 18)
def scale_of(n): w = MODELS[n]['width']; q = w*(1 if n[:4] == 'Wall' else .93); return (q, q, w**.5)
def build(name, clear=True):
    m = MODELS[name]; k = Kit(name, seed=sum(map(ord, name)), groove=.006*m.get('scale', 1), scale=m.get('scale', 1), wear=.6, clear=clear); m['build'](k); return k.build()
