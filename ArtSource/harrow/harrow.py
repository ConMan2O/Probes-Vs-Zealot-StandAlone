"""Harrow, the executioner: animation, export, portrait. bl.sh harrow.py <mesh.blend> <steps> [clips]   (see run)
The scythe is aimed first (right grip, direction of the haft, side the blade points to); both hands are then solved onto the haft."""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); sys.dont_write_bytecode = True; sys.path[:0] = [H_, H_+'/../art-common']
import ac, bpy, sk, arms, numpy as np
from math import *
from mathutils import Vector, Matrix
from sk import HIP, KNEE, ANK, BALL, SHO, ELB, WRI, HANDT, HEAD
W0, E0, HT = Vector(WRI), Vector(ELB), Vector(HANDT); FO = Vector(ANK)-Vector(BALL)
def add(a, b): return tuple(x+y for x, y in zip(a, b))
def sym(P, b, x=0, y=0, z=0): P.rot(b+'_L', x, y, z); P.rot(b+'_R', x, -y, -z)
def foot(P, s, ball, pitch=0, yaw=0, knee=(.10, -1, 0), toe=None):
    """plant the ball of the foot (x outward); pitch > 0 lifts the heel, the toes stay flat near the ground"""
    sx = 1 if s == 'L' else -1; ball = (ball[0], ball[1], ball[2]+.034*max(0, sin(radians(min(pitch, 60)-4)))+P.d.get('Root', Vector()).z); q = ac.Euler([radians(pitch), 0, radians(yaw*sx)], 'XYZ').to_matrix(); a = Vector((ball[0]*sx, ball[1], ball[2]+BALL[2]))+q@Vector((FO.x*sx, FO.y, FO.z))
    P.ik('Thigh_'+s, 'Shin_'+s, 'Foot_'+s, a, (knee[0]*sx, knee[1], knee[2]), (pitch, 0, yaw*sx)); g = max(0, 1-(ball[2]-P.d.get('Root', Vector()).z)*2.2); P.rot('Toe_'+s, -pitch*g+(toe or 0))
def axes(a, b): a = a.normalized(); b = (b-a*b.dot(a)).normalized(); return Matrix((a, b, a.cross(b))).transposed()
ERR = {}
def grip(P, s, at, d, pole, roll=0, name='', back=None):
    """closes fist s round a rod that runs through `at` along d (index finger towards d). World coordinates"""
    sx = 1 if s == 'L' else -1; m = lambda v: Vector((v[0]*sx, v[1], v[2])); at = Vector(at); d = Vector(d).normalized(); p = Vector(pole).normalized(); f0 = m(W0-E0).normalized(); off = m(HT-W0); w = at-d*0+Vector((0, .02, .09))
    for _ in range(14):
        P.ik('UpperArm_'+s, 'Forearm_'+s, 'Hand_'+s, w, p, None, (sx*.45, .90, 0)); D = P.world('Forearm_'+s)[0]; f1 = D@f0; b = (f1-d*f1.dot(d))+(p-d*p.dot(d))*.10 if back is None else back; Hq = Matrix.Rotation(radians(roll*sx), 3, d)@axes(d, b)@axes(Vector((0, -1, 0)), f0).transposed(); v = Hq@f0; a = degrees(v.angle(f1)); Hq = Matrix.Rotation(radians(min(24, max(0, a-24)*.6)), 3, v.cross(f1) if a > 1 else d)@Hq; w = w.lerp(at-Hq@off, .8)
    P.q['Hand_'+s] = D.transposed()@Hq; e = (P.point('Hand_'+s, m(HT))-at).length; ERR.setdefault(s, []).append((round(e, 4), name)); return e
def haft(az, el, ro):
    """directions of haft and blade. az 0 = front, -90 = its right; el up; ro: 0 blade towards its left, 90 up, -90 down"""
    a, e, r = radians(az), radians(el), radians(ro); h = Vector((sin(a)*cos(e), -cos(a)*cos(e), sin(e))); e1 = Vector((cos(a), sin(a), 0)); e2 = h.cross(e1); return h, e1*cos(r)+e2*sin(r)
PR, PL = (-.75, .35, -.55), (.80, .30, -.50)
ARMS = {}
TRUNK = dict(c=(0, .0, .45), r=(.20, .17))
def arm(P, s):
    if s not in ARMS: ARMS[s] = arms.Arm(P, s, HANDT)
    return ARMS[s]
def wring(P, sides):
    """the forearm takes its part of the turn of the hand"""
    for s in sides: arms.twist(P, arm(P, s))
def wield(P, gR, az, el, ro, sR=0., sep=.42, pr=PR, pl=PL, left=True, rr=0, rl=0, name=''):
    """gR = right grip in the world, sR = its place on the haft (0 middle, + towards the blade), sep = distance of the left hand below it"""
    h, b = haft(az, el, ro); return hold(P, gR, h, b, sR, sep, pr, pl, left, rr, rl, name)
def hold(P, gR, h, b, sR=0., sep=.42, pr=PR, pl=PL, left=True, rr=0, rl=0, name='', backs=(None, None)):
    """the same with the directions of haft and blade"""
    h = Vector(h).normalized(); b = Vector(b); b = (b-h*b.dot(h)).normalized(); g = Vector(gR)+P.d.get('Root', Vector()); n = {k: len(v) for k, v in ERR.items()}
    for i in range(24):                                          # out of reach: the weapon comes to the hands, never a hand off the weapon
        for k in 'RL': ERR.setdefault(k, []); del ERR[k][n.get(k, 0):]
        e = grip(P, 'R', g, h, pr, rr, name, backs[0])
        if e > .0008: g += (P.point('Hand_R', Vector((-HT.x, HT.y, HT.z)))-g)*1.02; continue
        if not left: break
        e = grip(P, 'L', g-h*sep, h, pl, rl, name, backs[1])
        if e < .0008: break
        g += (P.point('Hand_L', HT)-(g-h*sep))*1.02
    DR, hh = P.world('Hand_R'); M = axes(h, b)@axes(Vector((0, -1, 0)), Vector((0, 0, 1))).transposed(); P.q['Scythe'] = DR.transposed()@M; P.d['Scythe'] = DR.transposed()@(g-h*sR-hh)-(P.h['Scythe']-P.h['Hand_R']); wring(P, 'RL' if left else 'R'); return h, b
def follow(P, f, clip):
    """body, weapon and arms of a two-handed clip"""
    if clip.t is None: arm(P, 'L'); arm(P, 'R'); clip.solve(P, ARMS)
    clip.body(P, f); g, h, b, sR, sep, lk = clip.at(f); pr, pl = clip.poles(f); hold(P, g, h, b, sR, sep, pr, pl, left=lk >= 1, name=clip.name, backs=clip.backs(f))
    if lk < 1: q, d = clip.left(f, g, h, sep, lk); grip(P, 'L', q+P.d.get('Root', Vector()), d, pl, name='free', back=clip.backs(f)[1]); wring(P, 'L'); claw(P, 1-lk)
    return lk
def claw(P, k): ya = Vector((0, 1, 0)); P.q['Fingers_L'] = Matrix.Rotation(radians(-34*k), 3, ya); P.q['Thumb_L'] = Matrix.Rotation(radians(16*k), 3, ya)
def K_(f, gR, az, el, ro, sR=0., sep=.42, **o): return (f, gR, *haft(az, el, ro), sR, sep, o)
hump = lambda f, a, b: sin(pi*min(1, max(0, (f-a)/(b-a))))
def torso(P, hip, pitch, yaw, roll=(0, 0, 0), look=(0, 0), tilt=0, neck=.5):
    """hip offset, then (hips, spine, chest) pitch and yaw; the head keeps its own direction in the world"""
    P.loc('Hips', *hip); [P.rot(b, pitch[i], roll[i], yaw[i]) for i, b in enumerate(('Hips', 'Spine', 'Chest'))]
    w = sum(yaw); lean = sum(pitch); P.rot('Neck', -lean*neck*.55, 0, (look[1]-w)*.45); P.aim('Head', (look[0], tilt, look[1]))
def lean(P, b='Chest'): v = P.world(b)[0]@Vector((0, 0, 1)); return degrees(atan2(-v.y, v.z)) if v.z > -.2 else 90
def leg(P, s): v = P.world('Thigh_'+s)[0]@(Vector(KNEE)-Vector(HIP)); return degrees(atan2(v.y, -v.z))
def shin_(P, s): v = P.world('Shin_'+s)[0]@(Vector(ANK)-Vector(KNEE)); return degrees(atan2(v.y, -v.z))
def drape(P, fly=6, wave=2., ph=0., side=0., lift=0., skirt=None, spread=0., wind=None):
    """everything that hangs, angles in the world: 0 = the rest fall, positive trails behind. The robe never passes the back or a leg"""
    ln = lean(P); hp = lean(P, 'Hips'); tl, tr = leg(P, 'L'), leg(P, 'R'); sl, sr = shin_(P, 'L'), shin_(P, 'R'); yaw = degrees(atan2(*(lambda v: (v.x, -v.y))(P.world('Chest')[0]@Vector((0, -1, 0)))))
    for i, c in enumerate(sk.CAPE):
        k = (i-2)/2; q = (1-k)/2; near = max(tl*q**.5, tr*(1-q)**.5); ns = max(sl*q**.5, sr*(1-q)**.5); w = [wave*(.35+.40*j)*sin(ph-.85*j-.9*i) for j in range(5)]
        a = [max(fly*.55, ln-6), max(fly*.8, ln*.72, (ln+hp)*.4), max(fly*1.0, hp*.6, near*.55), max(fly*1.1, near*.80, ns*.45), max(fly*1.15, ns*.70)]
        for j in range(5): P.aim(f'Cape{c}{j+1}', (min(a[j]+w[j]+lift*(1-.10*j), 168), side*(.35+.25*j)+k*spread*(.5+.2*j)+wave*.45*cos(ph*.5+0*j-.7*j-i*1.3) if ph is not None else 0, yaw*(.92-.22*j)))
    f = fly*.8 if skirt is None else skirt
    for i, (c, t, s) in enumerate((('A', tl, sl), ('B', max(tl, tr*.5), sl), ('C', max(tl, tr), max(sl, sr)), ('D', max(tr, tl*.5), sr), ('E', tr, sr))):
        k = (i-2)/2; e = abs(k)
        for j in range(3): P.aim(f'Skirt{c}{j+1}', (max(f*(.55+.3*j), max(t, 0)*(.95-.25*e), (s*.55 if j == 2 else -90))+min(0, t)*.12*e+wave*.7*(.4+.4*j)*sin(ph-.9*j+i+.6), k*(2+3*j)+side*.3*j, 0))
    P.rot('TassetF', min(0, .80*(min(tl, tr)+hp))); [P.aim('Relic_'+x, (max(min(t, 4), -60)*.75+wave*.5*sin(ph+o), 0, 0)) for x, t, o in (('L', tl, 0), ('R', tr, 2))]; P.rot('HoodTip', -.25*lift*.4-fly*.06+wave*.8*sin(ph-1), wave*.6*sin(ph*.5), 0); floor(P)
def floor(P, z0=.045):
    """cloth lies down on the ground instead of passing through it"""
    for c, n in [('Cape'+c, 5) for c in sk.CAPE]+[('Skirt'+c, 3) for c in sk.SKIRT]:
        for j in range(n):
            b = f'{c}{j+1}'; pb = P.b[b]; R, h = P.world(b); v = R@(Vector(sk.BONES[b][1])-Vector(sk.BONES[b][0])); L = v.length; lo = z0+.012*j
            if h.z+v.z >= lo: continue
            z = max(-L*.98, min(L*.6, lo-h.z)); f = Vector((v.x, v.y, 0)); f = f if f.length > .02 else Vector((v.x, v.y+.05, 0)); w = f.normalized()*sqrt(max(L*L-z*z, 1e-6)); w.z = z; A = v.rotation_difference(w).to_matrix()@R; P.q[b] = P.world(pb.parent.name)[0].transposed()@A
def feathers(P, a=0., b=0.): sym(P, 'Pauldron', 0, -a); sym(P, 'PauldronLow', 0, -b)
def core(P, v): P.scale('Core', max(v, .02))
def eyes(P, v): P.scale('Eyes', max(v, .02))
def burn(P, v):
    """1 = the edge burns, 0 = the glowing skin has sunk into the steel"""
    v = max(0, min(1, v)); R = P.R['Burn_R']; x = .08+.92*min(1, v*2); k = 1 if v > .02 else .01; s = [1, 1, 1]; s[max((0, 2), key=lambda i: abs(R.col[i].x))] = x; P.scale('Burn_R', tuple(q*k for q in s))
def blade(P, v): v = max(v, .02); P.scale('Blade_R', v); P.scale('Blade_L', v)
def seq(f, *k): return float(arms.hermite(f, [q[0] for q in k], [[q[1]] for q in k], [i for i, q in enumerate(k) if len(q) > 2])[0])      # a third value = dead stop
def C(f, *k): return ac.curve(f, list(k))
# ---------------------------------------------------------------- the stance: hunched over the planted scythe
G0 = (-.215, -.400, 1.470); AZ, EL, RO = -106, 72, -84; S0 = -1.400+G0[2]/sin(radians(EL)); SEP = .34; P0R, P0L = (-.80, .25, -.60), (.75, .10, -.65)
FL, FR = ((.120, -.300, 0), 6), ((.190, .215, 0), 32); HP = (.010, .010, -.050); PI, YA = (1, 9, 13), (-5, -7, -8)
def feet(P, l=0, r=10): foot(P, 'L', FL[0], l, FL[1]); foot(P, 'R', FR[0], r, FR[1], (.26, -1, 0))
KEY0 = (G0, AZ, EL, RO, S0, SEP, P0R, P0L)
def idle(P, t, f):
    """leans on the scythe and breathes; the hood turns slowly and tips aside like a bird that listens"""
    a = 2*pi*t; br = sin(2*a); lag = sin(2*a-.9); sway = sin(a); look = C(t, (0, 0), (.16, -20), (.36, -22), (.52, 6), (.66, 16), (.84, 15), (1, 0)); tl = C(t, (0, 0), (.20, 0), (.30, 11), (.40, 11), (.52, 0), (.68, 0), (.76, -9), (.86, -8), (1, 0))
    torso(P, add(HP, (.014*sway, .006*cos(a), .007*br)), (PI[0]-.3*br, PI[1]-.7*br, PI[2]-1.4*br), (YA[0]+.8*sway, YA[1]+look*.05, YA[2]+look*.10), (.9*sway, -.5*sway, -.4*sway), (9+.7*lag, look-4), tl, .55); feet(P)
    wield(P, add(G0, (.004*sway, .004*br, 0)), AZ+.5*sway, EL, RO, S0, SEP, P0R, P0L, name='Idle'); sym(P, 'Shoulder', 0, -1.6*br); feathers(P, 1.5*lag, 2.0*sin(2*a-1.5)); drape(P, 6+1.2*lag, 3.0, 2*a, 1.5*sway); core(P, 1+.12*br)
LFREE = ((.385, -.075, 1.010), (-.12, -.97, -.22)); PLF = (.70, .62, -.30)
GS, AS, ES, RS = (-.440, -.265, 1.400), -100, 85, -80; SS = -1.400+GS[2]/sin(radians(ES)); PSR = (-.72, .30, -.62)
def stand(P, br=0., lag=0., sway=0., look=0., tilt=0., k=0., up=0., yaw=0.):
    """the statue: tall, the scythe grounded at his right, the left hand hangs open. k sinks and gathers, up reaches"""
    torso(P, (.010*sway+.015*k, -.005+.015*k, -.030+.0035*br-.085*k+.010*up), (1+3*k-2*up, 4-.6*br+6*k-5*up, 6-1.5*br+7*k-7*up), (-3+.3*sway+yaw*.35, -3+yaw*.3, -3+look*.1+yaw*.35), (.6*sway, -.3*sway, -.3*sway), (9+.5*lag+3*k-4*up, 1+look), 3+tilt)
    foot(P, 'L', (.120, -.235, 0), 0, 8); foot(P, 'R', (.170, .150, 0), 4, 28, (.26, -1, 0)); sym(P, 'Shoulder', 0, -1-1.8*br+2*k-4*up)
def stalk(P, t, f):
    """title screen and hangar: a statue that breathes. The scythe stands on the deck, the hood tips a little and rests, the robe stirs"""
    a = 2*pi*t; br = sin(2*a); lag = sin(2*a-.9)+sin(.9); sway = sin(a); look = C(t, (0, 0), (.12, 0), (.28, -6), (.46, -6), (.62, 3), (.82, 3), (.97, 0), (1, 0)); tl = C(t, (0, 0), (.14, 0), (.30, 4), (.46, 4), (.64, -1), (.82, -1), (.97, 0), (1, 0))
    stand(P, br, lag, sway, look, tl); wield(P, GS, AS, ES, RS, SS, .42, PSR, PLF, left=False, name='Stalk'); grip(P, 'L', add(LFREE[0], (0, .003*lag, .005*lag)), LFREE[1], PLF, name='free'); wring(P, 'L'); claw(P, 1+.12*lag)
    robe(P, 2*a); feathers(P, 1.5+1.2*sin(2*a-.9), 2.0*sin(2*a-1.5)); core(P, 1+.16*br)
def robe(P, ph, fly=0., side=0., spread=0.): drape(P, 11+2*(sin(ph-.6)+sin(.6))+fly, 5, ph, 3+1.5*sin(ph*.5)+side, spread=spread)
def show_body(P, f): stand(P, 0, 0, 0, seq(f, (0, 0), (24, -8, 1), (36, -3), (46, 0, 1), (75, 0)), seq(f, (0, 0), (26, -4, 1), (46, 2), (75, 0)), seq(f, (0, 0), (10, .35), (24, 0), (38, 0), (46, 1.0), (48, .85, 1), (58, .8, 1), (75, 0)), seq(f, (0, 0), (10, 0), (25, 1, 1), (34, .8), (45, 0), (75, 0)), seq(f, (0, 0), (10, -8), (24, -10), (36, 14), (46, -20, 1), (58, -18), (75, 0)))
SHOW = arms.Two('Show', 75, show_body, TRUNK, [K_(0, GS, AS, ES, RS, SS, .42, poleR=PSR, poleL=PLF, lk=0, stop=1), K_(9, (-.430, -.330, 1.62), -98, 82, -80, .04, .44, lk=.55), K_(16, (-.36, -.38, 1.90), -96, 50, -84, .02, .46), K_(24, (-.24, -.30, 2.13), -92, 8, -88, .0, .48, stop=1), K_(29, (-.23, -.32, 2.13), -84, 7, -88, .0, .48), K_(36, (-.14, -.50, 2.06), -40, 14, -88, .0, .48), K_(41.5, (-.31, -.46, 1.86), -72, 58, -84, .10, .46), K_(46, GS, AS, ES, RS, SS, .26, stop=1), K_(56, GS, AS, ES, RS, SS, .26, stop=1), K_(75, GS, AS, ES, RS, SS, .42, poleR=PSR, poleL=PLF, lk=0, stop=1)], free=lambda f: LFREE)
def show(P, t, f):
    """picked in the menu: the scythe leaves the deck, lies over the hood (24-29), swings round before him and is driven back into the deck on 46"""
    follow(P, f, SHOW); robe(P, 0, seq(f, (0, 0), (24, 8), (38, 14), (46, -2), (50, 26), (60, 8), (75, 0)), seq(f, (0, 0), (30, -4), (38, 10), (48, -3), (75, 0)), 7*hump(f, 45, 70)); feathers(P, 1.5+7*hump(f, 6, 40)+9*hump(f, 45, 58)-1.5*0-1.2*sin(.9), 10*hump(f, 10, 42)+16*hump(f, 45, 60)-2*sin(1.5)); core(P, 1+.6*hump(f, 14, 70)); eyes(P, 1+.3*hump(f, 40, 64))
V_RUN = 4.1; N_RUN = 24; T_RUN = N_RUN/30; DUTY = .34
def move(P, t, f):
    """glides: the body stays level and low, long flat strides, both hands trail the scythe on its right, robe streaming"""
    a = 2*pi*t; s = DUTY; v = V_RUN*T_RUN; y0 = -.570; mid = s/2+.015; c2 = cos(2*(a-2*pi*mid)); lat = cos(a-2*pi*mid); pump = cos(a+.25)
    torso(P, (.016*lat, -.02, -.215-.016*c2), (22+1.0*sin(2*a-.6), 14+.8*sin(2*a-1.2), 8+1.0*sin(2*a-1.7)), (-9*pump, -2+4*pump, -10+3*cos(a+.05)), (-2.2*lat, 1.4*lat, 1.4*lat), (8+1.2*sin(2*a-1.5), 1.5*pump), -1.5*lat, .75)
    for sd, o in (('L', 0), ('R', .5)):
        p = (t+o) % 1
        if p <= s: u = p/s; y, z, pt = y0+v*p, .010, -7+7*min(1, u*3)+56*max(0, (u-.42)/.58)**1.5
        else:
            y, z, pt = ac.spline(p, [(s, (y0+v*s, .010, 56.)), (.44, (.76, .17, 84.)), (.57, (.44, .25, 76.)), (.72, (-.18, .19, 30.)), (.86, (-.68, .115, -6.)), (.95, (-.68, .045, -11.)), (1, (y0, .010, -7.))], tan={0: (v, 1.1, 280), 6: (v*.7, -.7, 60)}); z = max(z, 0)
        foot(P, sd, (.095+.02*min(1, z*3), y, z), pt, 3, (.05, -1, .10), toe=(-12*sin(pi*min(1, max(0, (p-s)/(1-s)))) if p > s else 0))
    b = sin(2*a-.5); q = cos(a+.1); wield(P, (-.400-.010*q, -.055-.022*q, .985+.010*b), -158+2.0*q, 7+1.3*b, 128+2*q, -.30, .46, (-.75, .60, -.10), (.75, .30, -.45), name='Move')
    sym(P, 'Shoulder', 3, -2, 0); feathers(P, 9+2.0*sin(2*a+.3), 17+4*sin(2*a-.5)); drape(P, 66+3*sin(2*a-.4), 8, 2*a, 4*sin(a-.4), skirt=52, spread=5); core(P, 1.12)
def attack_body(P, f):
    y = seq(f, (0, -20), (2, -58), (4, 18), (5.8, 46), (7.6, 46), (10, -14), (12, -44), (15, -34), (20, -20)); p = seq(f, (0, 23), (2, 18), (4, 34), (6, 33), (8, 27), (10, 33), (12.5, 27), (20, 23)); d = seq(f, (0, 0), (2, .05), (4, -.19), (7, -.20), (10, -.27), (13, -.19), (20, 0)); h = seq(f, (0, 0), (2, -.07), (4, -.17), (7, -.13), (10, -.16), (14, -.07), (20, 0)); r = seq(f, (0, 0), (2, -4), (4, 4), (7, 3), (10, -4), (13, -2), (20, 0))
    torso(P, add(HP, (seq(f, (0, 0), (2, -.04), (5, .04), (10, -.01), (12, -.03), (20, 0)), d, h)), (p*.22, p*.36, p*.42), (y*.34, y*.30, y*.36), (0, r, r), (9+(p-23)*.15, y*.2-3), y*.06)
    k = C(f, (0, 0), (1.0, 0), (4, 1, 'out'), (12.5, 1), (18.5, 0)); foot(P, 'L', (.150-.03*(1-k), -.300-.24*k, .06*hump(f, 1, 4)+.05*hump(f, 12.5, 18.5)), 0, 6); foot(P, 'R', (.190, .215, .030*k), 10+30*k, 34, (.24, -1, 0))
ENDS = dict(poleR=P0R, poleL=P0L)
REAP = arms.Two('Attack', 20, attack_body, TRUNK, [K_(0, *KEY0[:6], **ENDS), K_(2.1, (-.47, -.10, 1.34), -146, 14, -14, .02, .40), K_(3.1, (-.44, -.46, 1.26), -78, 0, 0, -.02, .42), K_(4, (-.13, -.68, 1.20), -16, -2, 2, -.04, .44), K_(5.4, (.20, -.58, 1.22), 50, 2, 14, -.02, .42), K_(6.8, (.28, -.44, 1.32), 78, 14, 66, .0, .40), K_(8.2, (.20, -.62, 1.36), 56, 16, 140, -.01, .40), K_(10, (-.02, -.70, 1.27), -20, 4, 180, -.02, .42), K_(11.6, (-.38, -.50, 1.28), -80, 8, 192, .02, .42), K_(13.6, (-.40, -.34, 1.37), -106, 28, 224, .07, .38), K_(20, G0, AZ, EL, RO+360, S0, SEP, **ENDS)])
def attack(P, t, f):
    """wide level reaping cut from its right to its left (frame 4), the blade turns over at the end of the swing and comes back (frame 10), then it leans on the scythe again"""
    follow(P, f, REAP); yw = lambda f: seq(f, (0, -20), (2, -58), (4, 18), (5.8, 46), (7.6, 46), (10, -14), (12, -44), (15, -34), (20, -20)); dy = yw(f)-yw(max(0, f-2.2)); q = min(1, abs(dy)/80); drape(P, 6+32*q, 3, f*.5, max(-30, min(30, -dy*.45)), spread=11*q); feathers(P, 11*q, 22*q); core(P, 1+.4*sin(pi*t))
def attack2_body(P, f):
    p = seq(f, (0, 23), (2, 6), (4, 47), (6, 50, 1), (9, 25), (12, 17), (20, 23)); y = seq(f, (0, -20), (2, -18), (4, 0), (6, 1), (9, -26), (12, -32), (20, -20)); d = seq(f, (0, 0), (2, .05), (4, -.24), (6, -.26, 1), (9, -.02), (13, .02), (20, 0)); h = seq(f, (0, 0), (2, .02), (4.2, -.19), (6, -.22, 1), (9, -.14), (13, -.06), (20, 0))
    torso(P, add(HP, (0, d, h)), (p*.22, p*.36, p*.42), (y*.34, y*.30, y*.36), (0, 0, 0), (9+(p-23)*.22, y*.2), 0); k = C(f, (0, 0), (1, 0), (4, 1, 'out'), (12, 1), (18.5, 0)); foot(P, 'L', (.150-.03*(1-k), -.300-.26*k, .11*hump(f, 1, 4)+.06*hump(f, 12, 18.5)), 8*hump(f, 1, 4), 6, (.14, -1, 0)); foot(P, 'R', (.190, .215, .030*k), 10+34*seq(f, (0, 0), (4, 1), (6, 1), (9, .3), (20, 0)), 32, (.24, -1, 0))
HOOK = arms.Two('Attack2', 20, attack2_body, TRUNK, [K_(0, *KEY0[:6], **ENDS), K_(2.1, (-.24, -.30, 1.90), -40, 100, -90, .02, .40), K_(3.2, (-.16, -.56, 1.70), -8, 58, -90, -.02, .42), K_(4, (-.12, -.74, 1.24), 0, 17, -90, -.02, .44), K_(5, (-.12, -.73, 1.19), 0, 14, -90, -.02, .44, stop=1), K_(6.2, (-.12, -.72, 1.19), 0, 14, -90, -.02, .44, stop=1), K_(9, (-.33, -.34, 1.43), -30, 20, -98, .02, .40), K_(12, (-.38, -.36, 1.46), -72, 36, -96, .07, .38), K_(20, *KEY0[:6], **ENDS)])
def attack2(P, t, f):
    """the hook: up over the hood, point first into the ground before it (frame 4), then torn back towards itself (frame 9)"""
    follow(P, f, HOOK); drape(P, 6+seq(f, (0, 0), (2.6, 16), (5, 44), (7.5, 18), (10, 6), (20, 0)), 3, f*.5); feathers(P, 8*seq(f, (0, 0), (2, 1), (4, -.2), (9, .8), (20, 0)), 20*seq(f, (0, 0), (2.4, 1), (5, 0), (10, .8), (20, 0))); core(P, 1+.6*sin(pi*t))
def hit(P, t, f):
    k = seq(f, (0, 0), (2, 1), (5, .42), (10, 0)); j = seq(f, (0, 0), (3, 1), (6, .45), (10, 0)); torso(P, add(HP, (-.02*k, .085*k, -.05*j)), (PI[0]-8*k, PI[1]-9*k, PI[2]-10*k), (YA[0]+4*k, YA[1]+3*k, YA[2]+4*k), (0, -4*k, -6*k), (9-16*j, -4+18*j), -12*j, .55); feet(P, -5*k, 10-6*k)
    wield(P, add(G0, (-.02*k, .085*k, -.045*j)), AZ-6*k, EL-6*k, RO+4*j, S0-.05*k, SEP-.07*max(k, j), P0R, P0L, name='Hit'); drape(P, 6-4*k+18*j, 3, f*.8, 9*j); feathers(P, 9*k, 16*j); core(P, 1+.5*k)
def cast(P, t, f):
    """the scythe stands in its right hand; the left gathers at the lamp and opens towards the target on frame 9"""
    K = lambda *k: C(f, *k); g = K((0, 0), (5.6, 1), (9, 0, 'in')); o = K((6.2, 0), (9, 1, 'out'), (18, .94), (28, 0)); on = K((0, 0), (4, 1), (20, 1), (28, 0)); tr = .5*sin(f*2.7)*o; y = -20-22*g+40*o; p = 23-8*g-10*o
    torso(P, add(HP, (-.02*on, .04*g-.07*o, -.05*g-.02*o)), (p*.10, p*.38, p*.52+tr), (y*.3, y*.3, y*.4), (0, 0, 0), (9+8*g-8*o+tr, -4+4*o), -5*g+4*o, .55); feet(P, 0, 10+8*o)
    gr = Vector(G0).lerp(Vector((-.400, -.330, 1.420)), on); el = EL+(82-EL)*on; wield(P, gr, AZ+(-96-AZ)*on, el, RO+(-88-RO)*on, S0+(-1.400+1.420/sin(radians(82))-S0)*on, SEP, P0R, P0L, left=False, name='Cast')
    h, _ = haft(AZ, EL, RO); L0 = Vector(G0)-h*SEP; v = ac.spline(f, [(0, (*L0, *h, *P0L)), (2.6, (-.02, -.40, 1.26, -.15, .25, .95, .8, .1, -.5)), (5.6, (.035, -.335, 1.46, .55, .35, .75, .9, .2, -.3)), (7.4, (.12, -.50, 1.52, .45, .30, .85, .9, .2, -.3)), (9, (.20, -.75, 1.56, .10, .30, .95, .8, .2, -.5)), (18, (.21, -.74, 1.54, .10, .32, .95, .8, .2, -.5)), (22.5, (.08, -.55, 1.36, -.05, .28, .95, .8, .1, -.5)), (28, (*L0, *h, *P0L))])
    grip(P, 'L', v[:3], v[3:6], v[6:9], name='Cast free' if 0 < f < 28 else 'Cast'); wring(P, 'L'); w = P.world('Hand_L')[0]; op = K((1, 0), (4, .5), (6.5, .4), (9, 1, 'out'), (19, 1), (26.5, 0)); palm = K((5.6, 0), (9, 1, 'out'), (19, 1), (26, 0)); ax = (w@(HT-W0)).normalized(); P.q['Hand_L'] = P.q['Hand_L']@Matrix.Rotation(radians(-34*palm), 3, Vector((0, 1, 0))); ya = Vector((0, 1, 0)); P.q['Fingers_L'] = Matrix.Rotation(radians(-62*op), 3, ya); P.q['Thumb_L'] = Matrix.Rotation(radians(30*op), 3, ya)
    drape(P, 6+46*K((7, 0), (10.5, 1, 'out'), (18, .7), (28, 0)), 3+5*o, f*.8, skirt=5+26*o, spread=10*o); sym(P, 'Shoulder', 0, -5*o); feathers(P, 14*o-3*g, 26*K((7, 0), (10, 1, 'out'), (18, .8), (28, 0))); core(P, 1+1.0*o-.3*g); eyes(P, 1+.35*o)
def foot_q(P, s, a, y, k):
    """turn of the foot against the shin when it is planted as before the fall"""
    q = ac.Euler([radians(74), 0, radians(6*(1 if s == 'L' else -1))], 'XYZ').to_matrix(); return (P.world('Shin_'+s)[0].transposed()@q).to_quaternion()
def death(P, t, f, clip=False):
    """sinks onto its knees along the scythe, the robe settles round it, then it tips over to its left and the light goes out"""
    K = lambda *k: C(f, *k); fall = K((29, 0), (41, 1, 'in')); set_ = K((41, 0), (43.5, 1), (47, .0)); roll = -88*fall+4*set_
    hz = K((0, -.05), (6, -.02), (18, -.60, 'in'), (21, -.57), (25, -.60), (29, -.61), (41, -.880, 'in'), (44, -.862), (47, -.878), (58, -.878)); hx = K((0, .01), (18, .02), (29, .04), (41, .40, 'in'), (58, .40)); hy = K((0, .01), (7, .09), (18, .05), (58, .05)); pt = K((0, 23), (6, 4), (18, 40), (24, 48), (29, 52), (41, 40), (58, 44))
    P.loc('Hips', hx, hy, hz); M = Matrix.Rotation(radians(-roll), 3, 'Y')@Matrix.Rotation(radians(pt*.15), 3, 'X'); P.q['Hips'] = M; P.rot('Spine', pt*.42, K((29, 0), (41, -9), (58, -8)), K((0, -7), (18, -2), (58, 0))); P.rot('Chest', pt*.43, K((29, 0), (41, -11), (58, -10)), K((0, -8), (18, -2), (58, 0))); P.rot('Neck', K((0, -5), (6, -14), (18, 10), (29, 18), (41, 2), (58, 6)), K((29, 0), (38, -4), (44, 12), (58, 14)), 0); P.rot('Head', K((0, -4), (6, -16), (18, 12), (29, 20), (41, 0), (58, 6)), K((29, 0), (38, -4), (44, 10), (58, 13)), K((0, 6), (58, 4)))
    k = K((5, 0), (18, 1, 'in')); W = Matrix.Rotation(radians(-roll), 3, 'Y')
    for s, (q, y) in (('L', FL), ('R', FR)):
        sx = 1 if s == 'L' else -1; a = Vector((q[0]*(1-k)+.13*k, q[1]*(1-k)+.40*k, .055*k)); b = Vector((q[0], .52+(-.16 if s == 'L' else .02), .0))
        if fall <= 0: foot(P, s, a, (0 if s == 'L' else 10)*(1-k)+74*k, y*(1-k)+6*k, (.14, -1, -.35*k))
        else:                                                   # lying on its left side, knees drawn up
            H = P.world('Hips')[1]; T0 = Vector((a.x*sx, a.y, a.z+BALL[2]))+Vector((0, .10, .09)); T1 = Vector((.40+(.0 if s == 'L' else -.02)-.52, .44+(.0 if s == 'L' else .13), .10 if s == 'L' else .20)); T1 = H+Vector((-.58, .38 if s == 'L' else .22, -.055 if s == 'L' else .115)); tt = T0.lerp(T1, fall)+Vector((0, 0, .11*sin(pi*fall))); P.ik('Thigh_'+s, 'Shin_'+s, 'Foot_'+s, tt, Vector((sx*.12, -1, -.35)).lerp(Vector((-.55, -1, .12)), fall)); P.q['Foot_'+s] = foot_q(P, s, a, y, k).slerp(ac.Euler((radians(40), 0, 0)).to_quaternion(), fall).to_matrix(); P.rot('Toe_'+s, -72*(1-fall))
    if clip: return
    if FELL.t is None: arm(P, 'L'); arm(P, 'R'); FELL.solve(P, ARMS)
    g, h, b, sR, sep, lk = FELL.at(f); pr, pl = FELL.poles(f); hold(P, g, h, b, sR, sep, pr, pl, name='Death', backs=FELL.backs(f))
    lit = K((0, 1), (6, 1.6), (18, .9), (24, 1.1), (30, .8), (41, .5), (52, .02), (58, .02)); core(P, lit); eyes(P, K((0, 1), (40, .9), (43, .3), (46, .8), (53, .02), (58, .02))); burn(P, K((0, 1), (41, 1), (50, 0), (58, 0))); feathers(P, K((0, 0), (6, 9), (18, -2), (22, 6), (41, 3), (58, 0)), K((0, 0), (6, 16), (18, -3), (23, 10), (41, 8), (47, 0), (58, 0)))
    if fall > 0: P.rot('Pauldron_L', 0, -8*fall); P.rot('PauldronLow_L', 0, -12*fall)
    if fall <= 0: drape(P, K((0, 6), (6, 0), (15, 30), (21, 14), (29, 10)), 2, f*.5, skirt=K((0, 6), (10, 16), (18, 40), (29, 34)))
    else:                                                       # robe falls after the body and spreads on the ground behind it
        drape(P, 10, 2, 14.5, skirt=34); g = K((29, 0), (43, 1)); lay = K((29, 0), (38, .55), (47, 1, 'out'))
        for i, c in enumerate(sk.CAPE):
            q = (i-2)/2
            for j in range(5):
                n = f'Cape{c}{j+1}'; A = P.world(n)[0]; T_ = Matrix.Rotation(radians(90*1), 3, 'Y')@Matrix.Rotation(radians(16+5*j+6*q), 3, 'X') if 0 else Matrix.Rotation(radians(88-3*j+(1-q)*2), 3, 'Y')@Matrix.Rotation(radians(6+9*j-8*q), 3, 'X'); par = P.world(P.b[n].parent.name)[0]; P.q[n] = (par.transposed()@(A.to_quaternion().slerp(T_.to_quaternion(), lay)).to_matrix())
        for i, c in enumerate(sk.SKIRT):
            for j in range(3): n = f'Skirt{c}{j+1}'; A = P.world(n)[0]; T_ = Matrix.Rotation(radians(86+2*(i-2)), 3, 'Y')@Matrix.Rotation(radians(18+8*j), 3, 'X'); par = P.world(P.b[n].parent.name)[0]; P.q[n] = par.transposed()@(A.to_quaternion().slerp(T_.to_quaternion(), lay)).to_matrix()
        floor(P); [P.aim('Relic_'+x, (0, -80*g, 0)) for x in 'LR']; P.rot('TassetF', -10*g)
FELL = arms.Two('Death', 58, lambda P, f: death(P, f/58, f, True), TRUNK, [K_(0, *KEY0[:6], **ENDS), K_(6, (-.24, -.34, 1.50), -108, 74, -84, .17, .29), K_(12, (-.22, -.39, 1.30), -104, 74, -85, -.04, .25), K_(18, (-.20, -.46, 1.02), -100, 74, -86, -.33, .28), K_(24, (-.20, -.47, .98), -100, 73, -86, -.375, .30), K_(29, (-.16, -.48, .95), -92, 73, -86, -.40, .30), K_(35, (.16, -.52, .88), 40, 62, -120, -.43, .30), K_(41, (.62, -.60, .13), 62, 3, -178, -.46, .30), K_(43.5, (.62, -.60, .15), 62, 5, -176, -.46, .30), K_(47, (.62, -.60, .125), 62, 2, -178, -.46, .30), K_(58, (.62, -.60, .125), 62, 2, -178, -.46, .30)])
def spawn_body(P, f):
    K = lambda *k: C(f, *k); P.loc('Root', 0, 0, K((0, 4.2), (9, 0, 'in')) if f < 9 else 0); c = K((0, .62), (8, .70), (10.5, 1, 'out'), (14, .95), (20, .92), (35, 0), (38, 0)); w = K((8, 1), (10.5, 0)); p = 23+K((0, 14), (8, 10), (10.5, 34, 'out'), (20, 30), (33, -4), (38, 0)); y = -20*K((18, 0), (38, 1))
    torso(P, add(HP, (0, .05*c, -.52*c+.03*w)), (p*.22, p*.36, p*.42), (y*.25, y*.35, y*.40), (0, 0, 0), (9+20*c-8*K((20, 0), (28, 1), (38, 0)), -4*K((20, 0), (38, 1))), K((16, 0), (25, 9), (34, 0)), .55)
    foot(P, 'L', (.120+.07*c, -.300+.02*c+.10*w, .05*w), 26*w+4*c, 6+12*c, (.30, -1, 0)); foot(P, 'R', (.190-.01*c, .215+.10*c-.06*w, .05*w), 10+44*c+14*w, 32-12*c, (.34, -1, 0))
BITE = arms.Two('Spawn', 38, spawn_body, TRUNK, [K_(0, (-.12, -.36, 1.72), -10, 80, -90, 0, .40), K_(6.5, (-.12, -.34, 1.76), -6, 84, -90, 0, .40), K_(9, (-.12, -.62, .93), 0, 23, -90, 0, .42), K_(11, (-.12, -.63, .87), 0, 22, -90, 0, .42), K_(18, (-.12, -.63, .87), 0, 22, -90, 0, .42), K_(23, (-.18, -.58, 1.08), -14, 30, -92, .02, .41), K_(29, (-.27, -.42, 1.36), -62, 52, -96, .10, .37), K_(34, (-.23, -.40, 1.45), -98, 68, -88, .16, .345), K_(38, *KEY0[:6], **ENDS)])
def spawn(P, t, f):
    """drops in folded up, robe high above it, the blade bites the ground on frame 9; then it unfolds slowly to its full height"""
    K = lambda *k: C(f, *k)
    follow(P, f, BITE)
    drape(P, K((0, 132), (8, 146), (11.5, 84, 'out'), (17, 30), (24, 24), (31, 10), (38, 6)), 5*K((0, 1), (20, .5), (38, .6)), f*.9, 0, skirt=K((0, 96), (8, 104), (12, 48, 'out'), (20, 36), (38, 5)), spread=K((0, 10), (8, 16), (14, 8), (30, 0))); feathers(P, K((0, 14), (8, 20), (11, -4, 'out'), (16, 2), (26, 7), (38, 0)), K((0, 30), (8, 40), (11.5, -4, 'out'), (17, 4), (27, 10), (38, 0)))
    blade(P, K((0, .05), (2.5, .05), (7.5, 1.06, 'out'), (11, 1))); core(P, K((0, .4), (9, 2.0, 'out'), (20, 1.1), (27, 1.6), (38, 1))); eyes(P, K((0, 1), (9, 1.3), (20, 1)))
CLIPS = [('Idle', 150, idle, True), ('Stalk', 180, stalk, True), ('Show', 75, show, False), ('Move', N_RUN, move, True), ('Attack', 20, attack, False), ('Attack2', 20, attack2, False), ('Hit', 10, hit, False), ('Cast', 28, cast, False), ('Death', 58, death, False), ('Spawn', 38, spawn, False)]
def animate(o, only=None):
    r = ac.rig(o, sk.BONES, 'Hunter_Harrow')
    for n, fr, fn, lp in CLIPS:
        if only and n not in only: continue
        ERR.clear(); ac.action(r, n, fr, fn, lp); print('GRIP', n, {s: max((e for e in v if 'free' not in e[1]), default=0) for s, v in ERR.items()}, 'frames off', {s: [i for i, e in enumerate(v) if e[0] > .004 and 'free' not in e[1]][:40] for s, v in ERR.items()})
    return r
SHEET = dict(Idle=(0, 8), Stalk=(0, 8), Show=(0, 8), Move=(90, 6), Attack=(0, 35), Attack2=(70, 10), Hit=(60, 12), Cast=(30, 12), Death=(20, 25), Spawn=(35, 12))
FRAMES = dict(Attack=[0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 12, 15], Attack2=[0, 1, 2, 3, 4, 6, 7, 8, 9, 11, 13, 16], Hit=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 10], Spawn=[4, 7, 9, 10, 12, 16, 20, 23, 26, 30, 34, 38], Death=[0, 5, 10, 15, 18, 24, 29, 33, 37, 41, 45, 58], Cast=[0, 2, 4, 6, 7, 8, 9, 10, 14, 18, 23, 26])
def look(path, r, n, fr, target, dist, az, el, w=330, h=350, cols=6):
    ac.stage(); bpy.context.scene.view_settings.exposure = .6; bpy.data.objects['AC_fill'].data.energy = 1.4; ac.tiles(path, [(target, dist, az, el)]*len(fr), w, h, cols, setup=lambda i: ac.use(r, n, fr[i]))
def sheets(r, names, out, az=None):
    for q in names:
        n, _, a = q.partition(':'); N = {c[0]: c[1] for c in CLIPS}[n]; z, e = SHEET[n]; z = float(a) if a else z; look(f'{out}/a_{n}{a}.png', r, n, FRAMES.get(n) or [round(N*i/12) for i in range(12)], (0, -.25, 1.15), 6.4, z, e)
GLOW = '7dffc0'
def pose_portrait(P, t, f):
    """the stance, but the scythe stands further out so that its blade frames the hood"""
    idle(P, .30, 45)
def portrait(r, out):
    """chest up, three quarter, transparent, hard rim and a breath of its own light from below"""
    ac.action(r, 'Portrait', 1, pose_portrait); ac.use(r, 'Portrait', 0); ac.stage(); s = bpy.context.scene; s.render.film_transparent = True; bpy.data.objects['AC_stage'].hide_render = True; s.eevee.taa_render_samples = 128; s.view_settings.exposure = .2
    L = bpy.data.objects; L['AC_key'].data.energy = 3.0; L['AC_key'].rotation_euler = [radians(a) for a in (58, 8, -30)]; L['AC_rim'].data.energy = 4; L['AC_rim'].rotation_euler = [radians(a) for a in (-64, 0, 30)]; L['AC_fill'].data.energy = .5
    for n, at, e, c in (('p1', (.4, -1.7, 1.05), 7, ac.hexlin(GLOW)), ('p2', (-1.7, .9, 2.5), 70, (.55, .75, 1)), ('p3', (1.9, .7, 2.3), 45, (.95, .92, .85)), ('p4', (-.3, -2.2, 1.95), 12, (1, .97, .92))):
        l = bpy.data.lights.new(n, 'AREA'); l.energy = e; l.color = c; l.size = .8; q = bpy.data.objects.new(n, l); bpy.context.collection.objects.link(q); q.location = at; q.rotation_euler = (Vector((0, -.2, 1.75))-q.location).to_track_quat('-Z', 'Y').to_euler()
    h = r.matrix_world@r.pose.bones['Head'].head; ac._cam((h.x-.03, h.y+.02, h.z+.0), 2.25, -20, -3, 24); s.render.image_settings.color_mode = 'RGBA'; os.makedirs(out+'/Portraits', exist_ok=True); ac._render(out+'/Portraits/Hunter_Harrow.png', 512, 512)
    s.render.film_transparent = False; s.render.image_settings.color_mode = 'RGB'; bpy.data.objects['AC_stage'].hide_render = False
def contact(r, path):
    """front, side, back, beauty, from above at 200 and 60 px, then key frames of every clip"""
    import numpy as np; ac.stage(); s = bpy.context.scene; s.view_settings.exposure = .9; bpy.data.objects['AC_fill'].data.energy = 1.4; t = path+'.t.png'
    def T(clip, f, target, dist, az, el, w, h, fov=35): ac.use(r, clip, f); ac._cam(target, dist, az, el, fov); ac._render(t, w, h); return ac._px(t)
    M = (0, 0, 1.20); a = [T('Stalk', 0, M, 5.4, z, 5, 480, 720) for z in (0, 90, 180)]+[T('Idle', 45, (-.12, -.1, 1.42), 3.9, -24, 6, 480, 720)]; g = [T('Idle', 0, (-.2, 0, 1), d, 0, 55, 480, 360, 40) for d in (31*.5, 9.4*.5)]; a.append(np.concatenate(g, 0)); rows = [np.concatenate(a, 1)]
    for n, fr, _, _ in CLIPS: z, e = SHEET[n]; F = [round(fr*i/10) for i in range(10)] if n not in FRAMES else FRAMES[n][:9]+FRAMES[n][-1:]; rows.append(np.concatenate([T(n, f, (0, -.25, 1.15), 6.2, z, e, 240, 240) for f in F], 1))
    os.remove(t); ac.write_png(path, np.concatenate(rows[::-1], 0))
def views(r, out):
    """the light mesh with its baked textures, from all sides and close"""
    L = [('Stalk', 0, (0, 0, 1.2), 4.6, z, 8) for z in (0, 45, 90, 135, 180, 225, 270, 315)]+[('Idle', 45, (0, -.25, 1.95), 1.5, z, 5) for z in (-25, 60, 180)]+[('Idle', 0, (0, -.1, 1.5), 2., 0, 10), ('Idle', 0, (0, 0, .5), 2.2, 30, 10), ('Idle', 0, (0, .1, 1.5), 2.2, 160, 20), ('Idle', 0, (-.9, -.3, 2.2), 2., -20, 5), ('Idle', 0, (0, 0, 1), 5.5, 0, 55)]
    ac.stage(); bpy.context.scene.view_settings.exposure = .9; bpy.data.objects['AC_fill'].data.energy = 1.4; ac.tiles(out, [x[2:] for x in L], 480, 620, 8, setup=lambda i: ac.use(r, *L[i][:2]))
def clean(path):
    """takes this machine's folder names out of an exported file (same length in the FBX, text chunks dropped in the PNG)"""
    import re, struct; d = open(path, 'rb').read()
    if path.endswith('.png'):
        o, i = d[:8], 8
        while i < len(d): n = struct.unpack('>I', d[i:i+4])[0]+12; o += b'' if d[i+4:i+8] == b'tEXt' else d[i:i+n]; i += n
        d = o
    else: d = re.sub(rb'[A-Za-z]:[\\\\/][ -~]*[\\\\/](?=Hunter_Harrow)', lambda m: b'_'*len(m[0]), d)
    open(path, 'wb').write(d)
if __name__ == '__main__':
    # harrow.py <mesh.blend> <letters> [clips]   a = check grips and ground, x = export, p = portrait, c = contact sheet, v = views; writes two folders up, or to HARROW_OUT
    A = sys.argv[sys.argv.index('--')+1:]; OUT = os.environ.get('HARROW_OUT') or os.path.normpath(H_+'/../..').replace('\\', '/'); w = A[1]; names = A[2:]
    bpy.ops.wm.open_mainfile(filepath=A[0]); o = bpy.data.objects['Hunter_Harrow']
    bpy.context.scene.render.fps = 30
    if 'rough' not in A[0]: ac.finish(o, 'Hunter_Harrow', OUT+'/Tex')
    r = animate(o, None if set(w) & set('axpcv') else {n.partition(':')[0] for n in names})
    if 'a' in w: ac.ground_check(r, o, -.03, 2)
    if 'x' in w: ac.export_fbx('Hunter_Harrow', r, o, OUT); clean(OUT+'/Hunter_Harrow.fbx')
    sheets(r, names, H_+'/out')
    if 'v' in w: views(r, H_+'/out/views.png')
    if 'c' in w: contact(r, OUT+'/sheet.png')
    if 'p' in w: portrait(r, OUT); clean(OUT+'/Portraits/Hunter_Harrow.png')
    if 'x' in w: ac.verify('Hunter_Harrow', OUT)
