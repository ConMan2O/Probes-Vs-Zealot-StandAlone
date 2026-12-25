"""Skeleton and clips of Anvil. The hammer is aimed in the world, the fists follow its haft with IK, so the grip is always closed."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
[sys.path.insert(0, p) for p in (os.path.dirname(HERE)+'/art-common', HERE) if p not in sys.path]
import ac, bpy, arms, numpy as np
from math import *
from mathutils import Vector, Matrix
from kit import BONES, HIP, KNEE, ANK, BALL, SHO, ELB, WRI, HANDT, HA, HB, HF, NOZ, CY
FO = Vector(ANK)-Vector(BALL); LOG = {}
W0 = Vector(WRI)-Vector(HANDT); REACH = (Vector(ELB)-Vector(SHO)).length+(Vector(WRI)-Vector(ELB)).length
C, S_ = ac.curve, ac.spline
def add(a, b): return tuple(x+y for x, y in zip(a, b))
def sym(P, b, x=0, y=0, z=0): P.rot(b+'_L', x, y, z); P.rot(b+'_R', x, -y, -z)
def ax3(a, b): a = a.normalized(); b = (b-a*b.dot(a)).normalized(); return Matrix((a, b, a.cross(b))).transposed()
def foot(P, s, ball, pitch=0, yaw=0, knee=(.22, -1, 0), toe=None, roll=0):
    """plants the ball of the foot (x outward); pitch > 0 lifts the heel, the toes stay flat"""
    sx = 1 if s == 'L' else -1; e = (pitch, roll*sx, yaw*sx); q = ac.Euler([radians(v) for v in e], 'XYZ').to_matrix(); a = Vector((ball[0]*sx, ball[1], ball[2]+BALL[2]))+q@Vector((FO.x*sx, FO.y, FO.z))
    H = P.world('Thigh_'+s)[1]; L = (Vector(KNEE)-Vector(HIP)).length+(Vector(ANK)-Vector(KNEE)).length; d = (a-H).length
    if d > L*.9995: LOG.setdefault(LOG.get('clip', '?')+' leg', []).append((LOG.get('f'), s, round(d-L, 3)))
    P.ik('Thigh_'+s, 'Shin_'+s, 'Foot_'+s, a, (knee[0]*sx, knee[1], knee[2]), e); g = max(0, 1-ball[2]*3); P.rot('Toe_'+s, -pitch*g+(toe or 0))
def torso(P, hip, pitch, yaw=(0, 0, 0), roll=(0, 0, 0), look=(0, 0), tilt=0, neck=.5):
    P.loc('Hips', *hip); [P.rot(b, pitch[i], roll[i], yaw[i]) for i, b in enumerate(('Hips', 'Spine', 'Chest'))]; w, lean = sum(yaw), sum(pitch)
    P.rot('Neck', max(-22, min(22, -lean*neck*.5)), 0, (look[1]-w)*.4); P.aim('Head', (look[0], tilt, look[1]))
    D, N = P.world('Neck')[0], P.q['Head']; e = N.to_euler('XYZ'); lim = lambda v, a, b: max(radians(a), min(radians(b), v)); P.q['Head'] = ac.Euler((lim(e.x, -26, 20), lim(e.y, -10, 10), lim(e.z, -48, 48)), 'XYZ').to_matrix()      # the collar is a wall: the dome only turns inside it
def arm(P, s, grip, d, pole, twist=0, soft=1., back=None):
    """closes the fist s round a haft through `grip` with direction d (towards the head); the shoulder slides after the hand"""
    sx = 1 if s == 'L' else -1; g = Vector(grip); d = Vector(d).normalized(); r0 = Vector((W0.x*sx, W0.y, W0.z)); rest = ax3(Vector((0, -1, 0)), Vector((0, 0, 1))).transposed()
    P.q.pop('Shoulder_'+s, None); D0, h0 = P.world('Shoulder_'+s); v0 = Vector((SHO[0]*sx, SHO[1], SHO[2]))-P.h['Shoulder_'+s]; S0 = h0+D0@v0; u = S0-g
    for it in range(5):
        if back is not None: u = Vector(back)
        u = u-d*u.dot(d); u = u.normalized() if u.length > 1e-5 else Vector((0, 0, 1)); R = Matrix.Rotation(radians(twist*sx), 3, d)@ax3(d, u)@rest
        if it: v = R@F0[s]; a_ = degrees(v.angle(fd_)); R = Matrix.Rotation(radians(min(20, max(0, a_-24)*.6)), 3, v.cross(fd_) if a_ > 1 else d)@R      # a fist holds a haft a little aslant
        w = g+R@r0
        if it == 0:                                          # protraction: up to 24 degrees towards the wrist, more the farther it is
            to = w-h0; k = min(1, max(0, ((w-S0).length/REACH-.55)/.40)); a = D0@v0; q = a.rotation_difference(to); an = min(q.angle, radians(24))*k*soft; q = Matrix.Rotation(an, 3, q.axis) if q.angle > 1e-4 else Matrix.Identity(3); P.q['Shoulder_'+s] = D0.transposed()@q@D0
        P.ik('UpperArm_'+s, 'Forearm_'+s, 'Hand_'+s, w, (pole[0]*sx, pole[1], pole[2]), None, (sx*.35, .90, 0)); E = P.world('Forearm_'+s)[1]; fd_ = (P.world('Hand_'+s)[1]-E).normalized(); u = u*.35+(E-g).normalized()*.65
    v = Vector(((ELB[0]-SHO[0])*sx, ELB[1]-SHO[1], ELB[2]-SHO[2])); e = v.rotation_difference(P.q['UpperArm_'+s]@v)         # the plates ride up with the arm, without its twist
    for b, f, m in (('Pauldron_', .22, 22), ('PauldronLow_', .10, 11)): P.q[b+s] = Matrix.Rotation(min(e.angle*f, radians(m)), 3, e.axis) if e.angle > 1e-4 else Matrix.Identity(3)
    D = P.world('Forearm_'+s)[0]; P.q['Hand_'+s] = D.transposed()@R; H = P.world('Hand_'+s)[1]; return (H-w).length, H+R@(-r0)
POLE = (.75, .60, -.25); ARMS = {}; F0 = {'L': Vector((WRI[0]-ELB[0], WRI[1]-ELB[1], WRI[2]-ELB[2])).normalized(), 'R': Vector((ELB[0]-WRI[0], WRI[1]-ELB[1], WRI[2]-ELB[2])).normalized()}
TRUNK = dict(c=(0, CY-.02, .44), r=(.42, .40))
def armof(P, s):
    if s not in ARMS: ARMS[s] = arms.Arm(P, s, HANDT, (.35, .90, 0)); ARMS[s].mech = True; ARMS[s].slide = .16      # his wrists are turning joints
    return ARMS[s]
def hammer(P, at, d, s, aR=0., aL=-.32, poleR=POLE, poleL=POLE, lk=1., slide=True, free=None, backs=(None, None)):
    """`at` = the point of the haft where the right fist's rest place is, d = haft towards the head, s = striking direction.
    aR, aL = where the fists sit (metres from that point towards the head). A fist that cannot reach slides along the haft.
    lk = how far the left fist has closed on the haft (0: it hangs at `free` = (grip, direction, pole))"""
    at, d, s = Vector(at), Vector(d).normalized(), Vector(s); m = {}; s = (s-d*s.dot(d)).normalized(); w = d.cross(s)
    lo = min((at+d*(HA+a)+s*b+w*c).z for a, c in ((.137, .06), (.137, -.06), (.06, .137), (.06, -.137), (-.137, .06), (-.137, -.06), (-.06, .137), (-.06, -.137)) for b in (-.20, .238)); lo = min(lo, (at-d*(HB+.03)).z-.05)
    if lo < 0: at.z -= lo                                    # the block never sinks into the ground
    for sd, a0, pl in (('R', aR, poleR), ('L', aL, poleL)):
        if sd == 'L' and lk < 1:
            fg, fd, fp = free or LFREE; p1 = at+d*a0; g = Vector(fg).lerp(p1, lk)+Vector((.05, -.03, 0))*sin(pi*lk); arm(P, 'L', g, Vector(fd).normalized().lerp(d, lk), tuple(x+(y-x)*lk for x, y in zip(fp, pl)), back=backs[1]); P.rot('Fingers_L', 0, -34*sin(pi*lk), 0); continue
        best = None; bk = backs[0 if sd == 'R' else 1]
        for k in ([0]+[x*.01*q for x in range(1, 43) for q in (1, -1)] if slide else [0]):
            a = a0+k
            if not -.40 < a < .50: continue
            e, _ = arm(P, sd, at+d*a, d, pl, back=bk)
            if best is None or e < best[0]-1e-4: best = (e, a)
            if e < .002: break
        e, a = best; e, _ = arm(P, sd, at+d*a, d, pl, back=bk); m[sd] = a
        if e > .004: LOG.setdefault(LOG.get('clip', '?')+' reach', []).append((LOG.get('f'), sd, round(e, 3)))
        if abs(a-a0) > .001: LOG.setdefault(LOG.get('clip', '?')+' slide', []).append((LOG.get('f'), sd, round(a-a0, 2)))
    R = ax3(d, s)@ax3(Vector((0, -1, 0)), Vector((0, 0, 1))).transposed(); D, h = P.world('Hand_R'); want = at; P.d['Hammer'] = D.transposed()@(want-h)-(P.h['Hammer']-P.h['Hand_R']); P.q['Hammer'] = D.transposed()@R
    B, bh = P.world('Chest'); lo = 9
    for i in range(30):          # haft against the barrel of the chest, the belly and the pelvis
        p = at+d*(-HB-.06+(HA+HB)*i/29); q = B.transposed()@(p-bh)+Vector((0, .02, 1.28))
        if 1.24 < q.z < 1.72: lo = min(lo, sqrt((q.x/.40)**2+((q.y-CY)/.385)**2)-1)
        q = P.world('Hips')[0].transposed()@(p-P.world('Hips')[1])+Vector((0, .02, .99))
        if .84 < q.z < 1.18: lo = min(lo, sqrt((q.x/.30)**2+((q.y-CY)/.285)**2)-1)
    if lo < .02: LOG.setdefault(LOG.get('clip', '?')+' chest', []).append((LOG.get('f'), round(lo, 2)))
    return m
def H_(f, at, d, s, aR=0., aL=-.32, lk=1, **o):
    """one key of a course: at = place of the haft, d towards the head, s = striking direction, aR / aL = places of the fists"""
    d = Vector(d).normalized(); return (f, tuple(Vector(at)+d*aR), tuple(d), tuple(s), aR, aR-aL, dict(o, lk=lk))
out = lambda p: (-p[0], p[1], p[2])
def follow(P, f, clip, body=True):
    """body, hammer and arms of a clip"""
    if clip.t is None: armof(P, 'L'); armof(P, 'R'); clip.solve(P, ARMS)
    if body: clip.body(P, f)
    g, d, s, aR, sep, lk = clip.at(f); pr, pl = clip.poles(f); br, bl = clip.backs(f); lp, ld = clip.left(f, g, d, sep, lk); k = dict(free=(lp, ld, pl), lk=0) if lk < 1 else {}; r = hammer(P, g-d*aR, d, s, aR, aR-sep, out(pr), pl, backs=(br and -br, bl and -bl), **k)
    if lk < 1: P.rot('Fingers_L', 0, -34*sin(pi*lk), 0)
    return r
def seq(f, *k): return float(arms.hermite(f, [q[0] for q in k], [[q[1]] for q in k], [i for i, q in enumerate(k) if len(q) > 2])[0])      # a third value = dead stop
def legpitch(P, s): v = P.world('Thigh_'+s)[0]@(Vector(KNEE)-Vector(HIP)); return degrees(atan2(v.y, -v.z))
def hang(P, wave=1.5, ph=0., fly=0., side=0.):
    """apron, tassets: hang in the world, pushed by the thighs"""
    hp = P.world('Hips')[0]@Vector((0, 0, 1)); lean = degrees(atan2(-hp.y, hp.z)); tl, tr = legpitch(P, 'L'), legpitch(P, 'R'); fr, bk = min(tl, tr), max(tl, tr)
    P.aim('ApronF1', (min(fly+wave*sin(ph), fr*.62+8, 12+lean*.3) if fr < 0 else min(fly, 14)+wave*sin(ph), side*.6, 0)); P.aim('ApronF2', (min(fly*1.1+wave*1.6*sin(ph-.9), fr*.30+10), side, 0)); P.aim('ApronB1', (max(fly+wave*sin(ph+.5), bk*.60-6, lean*.2), side*.6, 0)); P.aim('ApronB2', (max(fly*1.2+wave*1.6*sin(ph-.5), bk*.55-8), side, 0))
    for s, t in (('L', tl), ('R', tr)): sx = 1 if s == 'L' else -1; P.rot('Tasset_'+s, .42*(t+lean), -sx*(5+abs(t+lean)*.10+wave*.6*sin(ph-.6)), 0)
def core(P, v): P.scale('Core', v)
def heat(P, face=1., jet=.25): P.scale('Blade_R', face); P.scale('Blade_L', (.55+.45*min(1, jet*1.4), jet, .55+.45*min(1, jet*1.4)) if jet > .02 else .02)
def valves(P, l, r=None): P.rot('Valve_L', -l); P.rot('Valve_R', -(l if r is None else r))
def plates(P, a, b=0):
    for s, sx in (('L', 1), ('R', -1)): P.rot('Pauldron_'+s, b, -a*sx, 0, add=True); P.rot('PauldronLow_'+s, b, a*.3*sx, 0, add=True)
hump = lambda f, a, b: sin(pi*min(1, max(0, (f-a)/(b-a))))
# ---------------------------------------------------------------- stance: planted wide, the head of the hammer on the ground by the right foot, both fists on the haft
FL, FR = ((.36, -.20, 0), 12), ((.40, .16, 0), 30); HP = (0, .02, -.080)
def grd(P, l=0, r=0): foot(P, 'L', FL[0], l, FL[1]); foot(P, 'R', FR[0], r, FR[1], (.34, -1, 0))
IDLE_D = Vector((-.07, -.12, -.99)).normalized(); IDLE_S = Vector((-.34, -.92, .08)); IDLE_H = Vector((-.70, -.60, .150))
def idlepose(P, br=0., lag=0., sway=0., look=0., nod=0., k=1.):
    """k blends nothing: every clip starts and ends in this exact pose (br = lag = sway = 0)"""
    torso(P, add(HP, (-.012+.012*sway, 0, -.006+.010*br)), (5-.5*br, 5-.9*br, 4-1.7*br), (-5+.8*sway, -3, -4+look*.06), (.8*sway, -.5*sway, -.4*sway), (5+nod+.6*lag, look)); grd(P)
IDLE_AT = IDLE_H-IDLE_D*HA; LFREE = ((.665, -.20, .80), (-.10, -.98, -.12), (.80, .55, -.2))
def lfree(a=(0, 0, 0)): return (add(LFREE[0], a), *LFREE[1:])
def idle(P, t, f):
    """a parked machine: slow bellows breath, valves tick open one after the other, the dome grinds round and back"""
    a = 2*pi*t; br = sin(2*a); lag = sin(2*a-.8); sway = sin(a); look = C(t, [(0, -6), (.16, -6), (.27, -30), (.42, -31), (.54, 0), (.64, 24), (.80, 25), (.93, -6), (1, -6)])
    idlepose(P, br, lag, sway, look, C(t, [(0, 0), (.42, 0), (.50, 4), (.58, 0), (1, 0)])); hammer(P, IDLE_AT, IDLE_D, IDLE_S, lk=0, free=lfree((.006*sway, .008*lag, .012*lag)))
    plates(P, 1.3*br+C(t, [(0, 0), (.30, 0), (.33, 3.5, 'out'), (.42, 0), (1, 0)]), .6*lag); hang(P, 1.0, 2*a); core(P, 1+.07*br); v = lambda c: C(t, [(0, 4), (c-.02, 4), (c+.012, 46, 'out'), (c+.05, 30), (c+.07, 40), (c+.16, 4), (1, 4)]); valves(P, v(.24)+3*sin(26*a)*.5, v(.70)); heat(P, 1, .16+.03*sin(9*a))
PLANT = ((-.02, -.62, .945), (.0, -.09, -.99), (.0, -.99, .09)); PW = (.95, .30, -.10)
def tower(P, br=0., lag=0., sway=0., look=0., k=0., up=0., yaw=0.):
    """the monument: square on both feet behind the planted hammer. k sinks into the knees, up straightens"""
    torso(P, (.010*sway, .015+.02*k, -.050+.004*br-.10*k+.014*up), (3-.5*br+5*k-3*up, 3-.8*br+6*k-4*up, 2-1.5*br+6*k-5*up), (-2+yaw*.4, -1+yaw*.3, -1+look*.06+yaw*.3), (.5*sway, -.3*sway, -.2*sway), (7+.5*lag+4*k-3*up, look), 0)
    foot(P, 'L', (.38, -.12, 0), 0, 16); foot(P, 'R', (.40, .10, 0), 0, 26, (.34, -1, 0))
def stalk(P, t, f):
    """title screen and hangar: a parked siege machine. The block stands on the deck before him, both fists on the haft; slow bellows, the dome turns and rests"""
    a = 2*pi*t; br = sin(2*a); lag = sin(2*a-.8)+sin(.8); sway = sin(a); look = C(t, [(0, 0), (.12, 0), (.27, -9), (.46, -9), (.62, 6), (.82, 6), (.97, 0), (1, 0)])
    tower(P, br, lag, sway, look); hammer(P, *PLANT, .0, -.26, PW, PW); v = lambda c: C(t, [(0, 6), (c, 6), (c+.02, 40, 'out'), (c+.07, 28), (c+.17, 6), (1, 6)])
    plates(P, 1.4*br, .7*(sin(2*a-.8)+sin(.8))); hang(P, 1.6, 2*a); core(P, 1+.10*br); valves(P, v(.22), v(.72)); heat(P, 1, .18)
def show_body(P, f): tower(P, 0, 0, 0, 0, seq(f, (0, 0), (8, .30), (24, -.05), (30, -.10, 1), (36, 1.15), (38.5, .75), (41, .95, 1), (60, 0)), seq(f, (0, 0), (8, 0), (25, 1), (30, 1.1, 1), (36, 0), (60, 0)), seq(f, (0, 0), (24, -10), (30, -11, 1), (36, 1), (40, 0), (60, 0)))
SHOW = arms.Two('Show', 60, show_body, TRUNK, [H_(0, *PLANT, .0, -.26, poleR=out(PW), poleL=PW, stop=1), H_(9, (-.06, -.61, 1.08), (-.18, -.09, -.98), (.04, -.99, .09), .03, -.26), H_(17, (-.10, -.66, 1.24), (-.80, -.16, -.58), (-.05, -.98, .18), .14, -.27), H_(25, (-.10, -.62, 1.28), (-.90, -.12, .40), (-.05, -.99, -.12), .16, -.28), H_(30, (-.10, -.62, 1.30), (-.87, -.12, .46), (-.05, -.99, -.12), .16, -.28, stop=1), H_(33.4, (-.07, -.64, 1.26), (-.66, -.16, -.70), (-.02, -.98, .16), .12, -.25), H_(36, *PLANT, .0, -.26, stop=1), H_(60, *PLANT, .0, -.26, poleR=out(PW), poleL=PW, stop=1)], hint=(.80, .40, -.45))
def show(P, t, f):
    """picked in the menu: he heaves the block off the deck, holds it at his shoulder (25-30) and rams it back into the deck on 36; every valve blows"""
    follow(P, f, SHOW); j = hump(f, 36, 50); plates(P, 5*hump(f, 4, 34)+9*j*cos(max(0, f-36)*.7), 0); hang(P, 1.6+4*j, 0 if f < 36 else (f-36)*.9*(1-t)); core(P, 1+.5*hump(f, 10, 60)); valves(P, 6+58*C(f, [(36, 0), (38, 1, 'out'), (46, .7), (60, 0)]), 6+58*C(f, [(36, 0), (39, 1, 'out'), (47, .7), (60, 0)])); heat(P, 1, .18+C(f, [(6, 0), (26, .30), (31, .35), (33, 1), (36, .5), (40, 0), (60, 0)]))
V_RUN = 4.1; N_RUN = 24; T_RUN = N_RUN/30; DUTY = .29
def move(P, t, f):
    """a pounding charge: body low and forward, every step lands like a drop hammer, the weapon swings at the right side"""
    a = 2*pi*t; s = DUTY; v = V_RUN*T_RUN; y0 = -.500; mid = s/2; c2 = cos(2*(a-2*pi*mid)); lat = cos(a-2*pi*mid); pump = cos(a+.25); hit = cos(2*(a-2*pi*(mid-.02)))
    torso(P, (.045*lat, -.02, -.128-.050*c2), (17+3*sin(2*a-.6), 9+2*sin(2*a-1.2), 6+2.5*sin(2*a-1.7)), (-12*pump, 6*pump, 10*cos(a+.05)), (-6*lat, 3.5*lat, 5*lat), (6+3*sin(2*a-1.5), 3*pump), -2*lat, .8)
    for sd, o in (('L', 0), ('R', .5)):
        p = (t+o) % 1
        if p <= s: u = p/s; y, z, pt = y0+v*p, .012, -7+7*min(1, u*4)+52*max(0, (u-.42)/.58)**1.5
        else:
            y, z, pt = S_(p, [(s, (y0+v*s, .012, 52.)), (.40, (.66, .20, 82.)), (.55, (.36, .34, 74.)), (.72, (-.20, .32, 26.)), (.87, (-.60, .17, -10.)), (.955, (-.60, .055, -11.)), (1, (y0, .012, -7.))], tan={0: (v, 1.2, 260), 6: (v*.7, -1.1, 50)}); z = max(z, .012)
        foot(P, sd, (.235+.03*min(1, z*3), y, z), pt, 5, (.16, -1, .10), toe=(-12*sin(pi*min(1, max(0, (p-s)/(1-s)))) if p > s else 0))
    q = cos(a+.05); D, h = P.world('Chest'); at = Vector((-.60+.02*q, -.10-.12*q, .95-.035*c2)); d = Vector((-.10-.06*q, .97, -.16+.12*sin(2*a-.7)))
    lq = cos(a+pi+.05); hammer(P, at, d, (-.45, .25, .85), .10, lk=0, free=((.60-.05*lq, -.18-.32*lq, .98+.10*lq*lq-.04*c2), (-.30, -.62+.28*lq, .52+.34*lq), (.75, .62, -.15))); plates(P, 3.5*sin(2*a+.3)+2, 5*cos(a-.5)); hang(P, 5, 2*a, 34); core(P, 1.12+.1*hit); valves(P, 26+16*sin(2*a), 26-16*sin(2*a)); heat(P, 1, .55+.12*sin(6*a))
def attack_body(P, f):
    y = ATY(f); p = seq(f, (0, 14), (2, 9), (4, 27), (6, 26), (8, 13), (10, 32), (13, 22), (20, 14)); d = seq(f, (0, 0), (2, .06), (4, -.15), (7, -.10), (10, -.25), (14, -.14), (20, 0)); h = seq(f, (0, 0), (2, -.05), (4, -.08), (7, -.03), (10, -.10), (14, -.05), (20, 0))
    torso(P, add(HP, (-.012, d, h-.006)), (p*.36, p*.36, p*.28), (y*.42, y*.25, y*.33), (0, seq(f, (0, 0), (2, -4), (4, 5), (10, 0), (20, 0)), 0), (6, y*.25-3)); k = C(f, [(0, 0), (1.2, 0), (4, 1, 'out'), (13, 1), (19, 0)]); up = max(hump(f, 1.2, 4), hump(f, 13, 19)*.7)
    foot(P, 'L', add(FL[0], (0, -.22*k, .07*up)), 0, FL[1]); foot(P, 'R', add(FR[0], (0, -.03*k, 0)), 26*k, FR[1], (.34, -1, 0))
def ATY(f): return seq(f, (0, -12), (2, -46), (4, 22), (5.8, 38), (8, 22), (10, -4), (13, -10), (20, -12))
FREE = lambda f: (LFREE[0], LFREE[1]); REST = dict(lk=0, poleR=out(POLE), poleL=LFREE[2]); HINT = (.80, .45, -.40)
SWEEP = arms.Two('Attack', 20, attack_body, TRUNK, [H_(0, IDLE_AT, IDLE_D, IDLE_S, 0, -.32, **REST), H_(2, (-.66, -.30, 1.00), (-.93, .20, -.32), (.16, -.96, -.1), .02, -.30, lk=.3), H_(3, (-.50, -.70, 1.00), (-.90, -.42, -.18), (.40, -.90, .05), .05, -.28, lk=.65), H_(4, (-.18, -.98, 1.00), (-.58, -.80, -.14), (.80, -.60, .05), .08, -.30), H_(5.8, (.12, -.90, 1.04), (.80, -.60, .04), (.58, .80, .1), .08, -.28), H_(8, (.06, -.70, 1.14), (.85, -.32, .40), (.25, .95, .2), .16, -.28), H_(10, (.02, -.90, 1.32), (.89, -.20, .38), (.14, .96, .2), .20, -.28, stop=1), H_(12, (.0, -.86, 1.27), (.84, -.34, .22), (.24, .94, .2), .16, -.28), H_(15.5, (-.40, -.70, 1.05), (.05, -.72, -.70), (.75, -.50, .4), .04, -.30, lk=.9), H_(20, IDLE_AT, IDLE_D, IDLE_S, 0, -.32, **REST)], free=FREE, hint=HINT)
def attack(P, t, f):
    """the block is dragged off the ground and sweeps across at hip height, jet burning (frame 4), carries him round, then he shoves the haft into the enemy's face (10)"""
    follow(P, f, SWEEP); yy = ATY(f)-ATY(max(0, f-2)); plates(P, 2*sin(pi*t)+6*hump(f, 2, 8)+6*hump(f, 9, 14), 0); hang(P, 2, f*.8, 0, max(-14, min(14, -yy*.35))); core(P, 1+.4*hump(f, 0, 14)); valves(P, 4+50*hump(f, 1, 9), 4+50*hump(f, 2, 11)); heat(P, 1+.05*hump(f, 0, 9), .16+C(f, [(0, 0), (1.5, .3), (2.6, 1.05), (4.5, 1.0), (8, .1), (20, 0)]))
def attack2_body(P, f):
    p = seq(f, (0, 14), (2.2, -10), (4, 44), (5.4, 38), (7, 42, 1), (10, 36), (14, 20), (20, 14)); d = seq(f, (0, 0), (2, .06), (4, .0), (8, .04), (13, .04), (20, 0)); h = seq(f, (0, 0), (2.2, .045), (4, -.20), (5.4, -.16), (7, -.20, 1), (10, -.17), (15, -.04), (20, 0)); y = seq(f, (0, -12), (2.2, -16), (4, 0), (9, 0), (14, -14), (20, -12))
    torso(P, add(HP, (-.012*(1-hump(f, 0, 20)), d, h-.006)), (p*.34, p*.36, p*.30), (y*.42, y*.25, y*.33), (0, 0, 0), (5+max(0, p-14)*.22, -6+6*hump(f, 0, 20))); k = C(f, [(0, 0), (1, 0), (4, 1, 'out'), (12, 1), (18, 0)]); up = max(hump(f, 1, 4), hump(f, 12, 18)*.6); foot(P, 'L', add(FL[0], (.03*k, -.14*k, .08*up)), 0, FL[1]+6*k); foot(P, 'R', add(FR[0], (0, 0, 0)), 10*k+10*hump(f, 0, 4), FR[1])
DOWN = ((.0, -.92, .59), (.0, -.907, -.42), (.0, .42, -.907))
SLAM = arms.Two('Attack2', 20, attack2_body, TRUNK, [H_(0, IDLE_AT, IDLE_D, IDLE_S, 0, -.32, **REST), H_(1.2, (-.46, -.62, 1.34), (-.92, -.18, -.10), (-.10, -.98, .0), .06, -.30, lk=.55), H_(2.1, (-.16, -.50, 1.86), (-.50, .22, .84), (-.05, -.95, .28), .06, -.30), H_(3, (-.08, -.82, 1.62), (-.22, -.56, .80), (.0, -.82, -.57), .06, -.28), H_(4, *DOWN, .02, -.28), H_(5.4, (.0, -.92, .70), (.0, -.95, -.30), (.0, .30, -.95), .02, -.28), H_(7, *DOWN, .02, -.28, stop=1), H_(9, *DOWN, .02, -.28, stop=1), H_(14, (-.36, -.74, .98), (-.68, -.52, -.52), (.55, -.70, -.40), .02, -.30, lk=.9), H_(20, IDLE_AT, IDLE_D, IDLE_S, 0, -.32, **REST)], free=FREE, hint=HINT)
def attack2(P, t, f):
    """overhead: the block swings up past his right shoulder, then everything comes down at once (frame 4). It bounces off the ground, he drags it back"""
    follow(P, f, SLAM); j = hump(f, 4, 9); plates(P, 2*sin(pi*t)-7*hump(f, 0, 3.5)+12*j*cos((f-4)*1.1), 0); hang(P, 3+6*j, f*1.3); core(P, 1+.5*hump(f, 0, 12)); valves(P, 4+56*hump(f, 3, 13), 4+56*hump(f, 3.6, 15)); heat(P, 1+.05*hump(f, 0, 10), .16+C(f, [(0, 0), (1.6, .2), (2.6, 1.05), (4, .9), (5.5, 0), (20, 0)]))
def hit(P, t, f):
    k = seq(f, (0, 0), (2, 1), (5, .4), (10, 0)); j = seq(f, (0, 0), (3, 1), (6, .4), (10, 0))
    torso(P, add(HP, (-.012+.01*k, .055*k, -.006-.03*j)), (5-4*k, 5-4*k, 4-6*k), (-5+5*k, -3+3*k, -4+6*k), (0, -2*k, -4*k), (5-9*j, -6+12*j), -5*j); grd(P); hammer(P, IDLE_AT+Vector((.01*k, .05*k, 0)), IDLE_D+Vector((0, -.06*k, 0)), IDLE_S, lk=0, free=lfree((.08*k, .06*k, .10*j)))
    plates(P, 9*j*cos(f*1.1), -3*k); hang(P, 5*j, f*1.4); core(P, 1+.35*k); valves(P, 4+44*k, 4+44*j); heat(P, 1, .16+.2*k)
def cast_body(P, f):
    g = seq(f, (0, 0), (5.5, 1), (9, 0), (28, 0)); o = C(f, [(8, 0), (9.4, 1, 'out'), (18, .85), (28, 0)]); p = seq(f, (0, 14), (5.5, -6), (9, 32), (11, 27), (18, 22), (28, 14)); b = C(f, [(0, 0), (6, 1), (18, 1), (28, 0)]); y = -12*(1-b); tr = .7*sin(f*2.6)*o
    torso(P, add(HP, (-.012*(1-b), .02*g-.05*o, .045*g-.12*o-.006)), (p*.36, p*.34, p*.30+tr), (y*.42, y*.25, y*.33), (0, 0, 0), (5-6*g+5*o, -6*(1-b)+tr)); st = hump(f, 1.5, 9); foot(P, 'L', add(FL[0], (.05*b, -.03*b, .20*st**1.2)), -10*st, FL[1]+4*b, (.35, -1, 0)); foot(P, 'R', FR[0], 0, FR[1], (.34, -1, 0))
RAM = ((-.02, -.72, .945), (.02, -.10, -.99), (.0, -.99, .1))
STAMP = arms.Two('Cast', 28, cast_body, TRUNK, [H_(0, IDLE_AT, IDLE_D, IDLE_S, 0, -.32, **REST), H_(3, (-.28, -.68, 1.18), (-.16, -.16, -.97), (-.20, -.96, .2), .05, -.29, lk=.5), H_(6, (-.04, -.68, 1.46), *RAM[1:], .10, -.22, stop=1), H_(9, *RAM, .10, -.22), H_(10.5, (-.02, -.72, .965), *RAM[1:], .10, -.22), H_(12, *RAM, .10, -.22, stop=1), H_(18, *RAM, .10, -.22, stop=1), H_(23, (-.40, -.68, 1.0), (-.10, -.12, -.98), (-.24, -.95, .1), .04, -.30, lk=.5), H_(28, IDLE_AT, IDLE_D, IDLE_S, 0, -.32, **REST)], free=FREE, hint=(.90, .35, -.25))
def cast(P, t, f):
    """stamps with the left foot, rams the block upright into the ground (frame 9), every valve blows open"""
    follow(P, f, STAMP); g = seq(f, (0, 0), (5.5, 1), (9, 0), (28, 0)); o = C(f, [(8, 0), (9.4, 1, 'out'), (18, .85), (28, 0)]); tr = .7*sin(f*2.6)*o
    plates(P, -4*g+13*o+2*tr, 0); hang(P, 3+8*o, f*1.1); core(P, 1-.2*g+.6*o); valves(P, 4+66*o+4*tr, 4+66*o-4*tr); heat(P, 1, .16+.8*C(f, [(4, 0), (6.5, 1), (9, .8), (11, 0)]))
def death(P, t, f, clip=False):
    """staggers back, the knees crash down, the furnace gutters out, he topples forward over his own hammer and settles"""
    kn = C(f, [(9, 0), (19, 1, 'in')]); g = C(f, [(33, 0), (43, 1, 'in')]); sh = C(f, [(19, 0), (20.5, 1, 'out'), (25, 0)]); s2 = C(f, [(43, 0), (44.5, 1, 'out'), (50, 0)])
    pit = C(f, [(0, 14), (5, -6), (10, 4), (19, 22), (21.5, 34), (27, 20), (33, 26), (43, 92, 'in'), (45.5, 88, 'out'), (48, 91), (58, 91)]); hz = C(f, [(0, -.086), (6, -.06), (10, -.10), (19, -.475, 'in'), (21, -.455), (23.5, -.475), (33, -.475), (43, -.615, 'in'), (45.5, -.635, 'out'), (48, -.655), (58, -.655)]); hy = C(f, [(0, .02), (6, .16), (11, .10), (19, .06), (33, .04), (43, -.28), (58, -.28)]); y = C(f, [(0, -12), (6, 14), (12, 6), (19, -6), (33, 8), (43, 5), (58, 5)]); rl = C(f, [(0, 0), (6, -4), (12, 5), (19, -3), (28, 4), (43, -3), (58, -3)])
    P.loc('Hips', C(f, [(0, -.012), (6, -.03), (12, .03), (19, 0), (58, 0)]), hy, hz); w = C(f, [(0, .36), (33, .40), (43, .94), (58, .94)]); P.rot('Hips', pit*w, rl, y*.4); P.rot('Spine', pit*(1-w)*.55, 0, y*.3); P.rot('Chest', pit*(1-w)*.45, rl*.4, y*.3); P.rot('Neck', C(f, [(0, -4), (6, -12), (19, 12), (25, 4), (33, 14), (43, -14), (58, -10)]), 0, 0); P.rot('Head', C(f, [(0, -4), (6, -14), (19, 14), (25, 2), (33, 16), (43, -18), (46, -10), (58, -8)]), C(f, [(33, 0), (43, 8), (58, 9)]), C(f, [(0, 6), (12, -10), (33, 0), (43, 14), (58, 18)]))
    st = hump(f, 1, 6); s3 = hump(f, 5.5, 11)
    for s, (q, yw) in (('L', FL), ('R', FR)):
        b = C(f, [(1, 0), (6, 1)]) if s == 'L' else C(f, [(5.5, 0), (11, 1)]); y1 = q[1]+(.12 if s == 'L' else .10)*b; ky = .36 if s == 'L' else .40; yy = y1+(ky-y1)*kn+(.62-ky)*g; zz = (.07*st if s == 'L' else .06*s3)*(1-kn)+.075*kn*(1-g)+.10*g+.12*sin(pi*min(1, g*1.15)); foot(P, s, (q[0]*(1-.15*kn), yy, zz), 74*kn+14*g, yw*(1-kn)+8*kn, (.18, -1, -.35*kn-.6*g))
    q = IDLE_AT; low = lambda x: x
    if clip: return
    if f <= 33.: follow(P, f, FELL, False)
    else:                                                   # the left hand lets go, the hammer falls away under the right one
        v = S_(f, [(33, (-.34, -.86, .82, -.15, -.52, -.84, -.34, -.90, .2, 0)), (39, (-.56, -.92, .52, -.38, -.80, -.44, .30, -.80, .30, 0)), (43, (-.74, -.92, .155, -.46, -.89, .01, .89, -.46, .02, 0)), (45, (-.74, -.92, .175, -.46, -.89, .02, .89, -.46, .08, 0)), (47.5, (-.74, -.92, .155, -.46, -.89, .01, .89, -.46, .02, 0)), (58, (-.74, -.92, .155, -.46, -.89, .01, .89, -.46, .02, 0))]); e_ = C(f, [(33, 0), (42, 1), (58, 1)]); hammer(P, v[:3], v[3:6], v[6:9], 0, -.34, tuple(x+(y-x)*e_ for x, y in zip(POLE, (.8, .1, .6))), POLE, lk=0)
        u = S_(f, [(33, (-.295, -.704, 1.07, -.15, -.52, -.84, .75, .60, -.25)), (38, (.42, -.66, .62, .1, -.9, -.3, .8, .4, .1)), (43, (.72, -1.02, .125, .35, -.93, .0, .8, .1, .6)), (45, (.72, -1.02, .150, .35, -.93, .0, .8, .1, .6)), (48, (.72, -1.02, .125, .35, -.93, .0, .8, .1, .6)), (58, (.72, -1.02, .125, .35, -.93, .0, .8, .1, .6))]); arm(P, 'L', u[:3], u[3:6], u[6:9]); r = C(f, [(33, 0), (39, 1), (58, 1)]); P.rot('Fingers_L', 0, -38*r, 0)
    plates(P, C(f, [(0, 1), (6, -6), (19, 14), (23, -2), (28, 2), (43, 12), (46, -3), (58, 1)]), 0); hang(P, 2*(1-g), f*.6)
    if g > 0:
        for b, a0, a1 in (('ApronF1', 0, 84), ('ApronF2', 0, 88), ('ApronB1', 0, 86), ('ApronB2', 0, 88)): P.aim(b, (a0+(a1-a0)*C(f, [(33, .1), (45, 1), (58, 1)]), 0, 0))
        sym(P, 'Tasset', 0, -4, 0)
    core(P, C(f, [(0, 1), (6, 1.4), (14, .9), (17, 1.15), (21, .7), (25, .85), (32, .45), (36, .5), (44, .12), (50, .03)])); valves(P, C(f, [(0, 4), (6, 60), (12, 20), (20, 64), (30, 30), (44, 58), (58, 52)]), C(f, [(0, 4), (8, 50), (14, 10), (20, 60), (34, 14), (44, 40), (58, 30)])); heat(P, 1, C(f, [(0, .16), (8, .5), (12, .1), (16, .3), (22, .03), (58, .02)])); P.scale('Blade_R', C(f, [(0, 1), (30, 1), (40, .9), (50, .03)]))
FELL = arms.Two('Death', 33, lambda P, f: death(P, f/58, f, True), TRUNK, [H_(0, IDLE_AT, IDLE_D, IDLE_S, 0, -.32, **REST), H_(6, (-.60, -.40, 1.02), (-.15, -.32, -.93), (-.34, -.90, .3), 0, -.36, lk=0), H_(12, (-.50, -.62, .97), (-.12, -.30, -.94), (-.34, -.90, .2), 0, -.35, lk=.45), H_(19, (-.34, -.86, .82), (-.15, -.52, -.84), (-.34, -.90, .2), .0, -.34, stop=1), H_(26, (-.34, -.86, .82), (-.15, -.52, -.84), (-.34, -.90, .2), .0, -.34, stop=1), H_(33, (-.34, -.86, .82), (-.15, -.52, -.84), (-.34, -.90, .2), .0, -.34, stop=1, poleR=out(POLE), poleL=POLE)], free=FREE, hint=HINT)
def spawn_body(P, f):
    c = C(f, [(8, .15), (10, 1, 'out'), (12.5, .86), (15, .97), (19, .94), (31, 0), (38, 0)]); p = seq(f, (0, 4), (6, -4), (9, 26), (10.5, 36), (13, 31), (18, 33), (28, 17), (38, 14)); b = C(f, [(20, 1), (36, 0)]); y = -12*(1-b)
    torso(P, add(HP, (-.012*(1-b), (.03+.07)*c, -.27*c-.006)), (p*.34, p*.36, p*.30), (y*.42, y*.25, y*.33), (0, 0, 0), (6+16*c, -6*(1-b))); air = C(f, [(0, 1), (7, .8), (9, 0, 'in')]); s4 = hump(f, 26, 32)
    for s, (q, yw) in (('L', FL), ('R', FR)): foot(P, s, (q[0]+.06*b, q[1]+(.08 if s == 'L' else -.06)*b, .16*air+(.04*s4 if s == 'L' else .0)), 16*air, yw+6*b, (.45, -1, 0))
METEOR = arms.Two('Spawn', 38, spawn_body, TRUNK, [H_(0, (-.10, -.50, 1.84), (-.30, .10, .95), (.0, -.99, .1), .06, -.30), H_(4, (-.10, -.46, 1.90), (-.32, .30, .90), (.0, -.95, .30), .06, -.30), H_(7, (-.05, -.76, 1.72), (-.18, -.50, .85), (.0, -.86, -.50), .06, -.28), H_(9, *DOWN, .02, -.30), H_(11, (.0, -.92, .64), (.0, -.935, -.36), (.0, .36, -.935), .02, -.30), H_(13.5, *DOWN, .02, -.30, stop=1), H_(20, *DOWN, .02, -.30, stop=1), H_(28, (-.34, -.76, .96), (-.68, -.52, -.52), (.55, -.70, -.40), .02, -.32, lk=.95), H_(37, IDLE_AT, IDLE_D, IDLE_S, 0, -.32, **REST), H_(38, IDLE_AT, IDLE_D, IDLE_S, 0, -.32, **REST)], free=FREE, hint=HINT)
def spawn(P, t, f):
    """a meteor: curled over the block, both feet and the hammer hit on frame 9, deep recoil, slow heavy rise"""
    follow(P, f, METEOR)
    plates(P, C(f, [(0, -10), (8, -9), (10.5, 15, 'out'), (14, -2), (18, 4), (30, 0), (38, 0)]), 0); hang(P, 5*C(f, [(0, 1), (12, 1), (24, .2), (38, .2)]), f*1.1, 0); core(P, C(f, [(0, .5), (9, 1.6, 'out'), (20, 1.1), (27, 1.4), (38, 1)])); valves(P, C(f, [(0, 0), (9, 4), (11, 70, 'out'), (22, 40), (34, 4)]), C(f, [(0, 0), (9, 4), (12, 66, 'out'), (24, 36), (36, 4)])); heat(P, C(f, [(0, .05), (3, .05), (8, 1.05, 'out'), (12, 1)]), C(f, [(0, .05), (4, 1.05), (9, 1.1), (12, .2), (38, .16)])); P.loc('Root', 0, 0, C(f, [(0, 4.4), (9, 0, 'in')]) if f < 9 else 0)
CLIPS = [('Idle', 150, idle, True), ('Stalk', 180, stalk, True), ('Show', 60, show, False), ('Move', N_RUN, move, True), ('Attack', 20, attack, False), ('Attack2', 20, attack2, False), ('Hit', 10, hit, False), ('Cast', 28, cast, False), ('Death', 58, death, False), ('Spawn', 38, spawn, False)]
FN = {c[0]: c for c in CLIPS}
def portraitpose(P, t, f):
    torso(P, (0, 0, -.06), (3, 3, 2), (8, 4, 4), (0, 1, 1), (3, -8), 1.5); foot(P, 'L', (.37, -.12, 0), 0, 14); foot(P, 'R', (.38, .10, 0), 0, 22); hammer(P, IDLE_AT, IDLE_D, IDLE_S, lk=0); plates(P, 1); hang(P); heat(P); valves(P, 10)
FN['Portrait'] = ('Portrait', 1, portraitpose, False)
def skeleton():
    """the armature alone"""
    m = bpy.data.meshes.new('x'); o = bpy.data.objects.new('x', m); bpy.context.collection.objects.link(o); r = ac.rig(o, BONES, 'Hunter_Anvil'); bpy.data.objects.remove(o); return r
def pose(arm, name, f):
    """puts the armature into one frame of a clip without baking the clip"""
    n, N, fn, lp = FN[name]; P = ac.Pose(arm); LOG.update(clip=n, f=f); fn(P, (f/N) % 1. if lp else f/N, f % N if lp else f)
    for b in P.b: l, q, s = P.basis(b); pb = arm.pose.bones[b]; pb.location, pb.rotation_quaternion, pb.scale = l, q, s
def wrap(fn, n):
    def g(P, t, f): LOG.update(clip=n, f=f); fn(P, t, f)
    return g
def animate(o, only=None):
    r = ac.rig(o, BONES, 'Hunter_Anvil'); LOG.clear()
    for n, fr, fn, lp in CLIPS:
        if not only or n in only: ac.action(r, n, fr, wrap(fn, n), lp)
    for k, v in LOG.items():
        if isinstance(v, list): print('LOG', k, len(v), v[:14])
    return r
