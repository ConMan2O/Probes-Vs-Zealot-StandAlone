"""The Oni, a duellist of the far future: skeleton, movement, export, portrait.   blender -b -P oni.py -- <steps: a(nimate, checked) e(xport) p(ortrait) x> [clips for contact sheets]
The sword is aimed first (fist, direction, edge); both hands are then closed round its hilt by IK, so the grip never opens."""
import sys, os; A_ = os.path.abspath(__file__).replace(chr(92), '/').split('/ArtSource/')[0]; sys.path[:0] = [A_+'/ArtSource/art-common', A_+'/ArtSource/art-units']; sys.dont_write_bytecode = True
import bpy, ac
from math import *
from mathutils import Vector, Matrix, Quaternion
NAME = 'Hunter_Oni'; OUT = os.environ.get('ONI_OUT', A_+'/deliver'); SC = os.environ.get('ONI_SHEETS', A_+'/ArtSource/zealot-hd/out/anim/')
HIP, KNEE, ANK, BALL = (.110, .0, 1.075), (.135, -.040, .595), (.145, .040, .120), (.160, -.115, .030); SHO, ELB, WRI, HANDT = (.265, .010, 1.690), (.365, .060, 1.375), (.415, -.045, 1.095), (.425, -.075, 1.000); HEAD = (0, -.010, 1.800)
HT = Vector(HANDT); W0, E0 = Vector(WRI), Vector(ELB); up = Vector((0, 0, 1))
def _ring(phi, z, r): a = radians(phi); return (sin(a)*r[0], .006-cos(a)*r[1], z)
KUS = dict(F=0, A=42.5, S=89.5, C=137, B=180)
BONES = {'Root': ((0, 0, 0), (0, 0, .2), None), 'Hips': ((0, .0, 1.08), (0, .0, 1.18), 'Root'), 'Spine': ((0, .0, 1.16), (0, .0, 1.34), 'Hips'), 'Chest': ((0, .0, 1.34), (0, .0, 1.70), 'Spine'),
 'Neck': ((0, .0, 1.73), (0, -.005, 1.80), 'Chest'), 'Head': (HEAD, (0, -.010, 2.0), 'Neck'), 'Core': ((0, -.175, 1.62), (0, -.26, 1.62), 'Chest'), 'Muzzle': ((0, -.65, 1.45), (0, -.85, 1.45), 'Chest', False),
 'Shoulder_L': ((.10, .01, 1.71), SHO, 'Chest'), 'Sode_L': ((.350, .012, 1.812), (.426, .012, 1.649), 'Shoulder_L'), 'SodeLow_L': ((.426, .012, 1.649), (.490, .012, 1.500), 'Sode_L'),
 'UpperArm_L': (SHO, ELB, 'Shoulder_L'), 'Forearm_L': (ELB, WRI, 'UpperArm_L'), 'Hand_L': (WRI, HANDT, 'Forearm_L'), 'Fingers_L': (HANDT, (HT.x, HT.y-.05, HT.z-.03), 'Hand_L'), 'Thumb_L': ((HT.x-.03, HT.y-.02, HT.z+.05), (HT.x-.03, HT.y-.05, HT.z-.02), 'Hand_L'),
 'Hilt_R': ((-HT.x, HT.y, HT.z), (-HT.x, HT.y-.09, HT.z), 'Hand_R'), 'Blade_R': ((-HT.x, HT.y-.10, HT.z), (-HT.x, HT.y-1.45, HT.z+.02), 'Hilt_R'),
 'Saya': ((.245, .0, 1.115), (.290, .36, .985), 'Hips'), 'Blade_L': ((.198, -.235, 1.218), (.228, .040, 1.145), 'Saya'), 'Age1': ((0, .172, 1.606), (0, .185, 1.40), 'Chest'),
 'Thigh_L': (HIP, KNEE, 'Hips'), 'Shin_L': (KNEE, ANK, 'Thigh_L'), 'Foot_L': (ANK, BALL, 'Shin_L'), 'Toe_L': (BALL, (BALL[0], BALL[1]-.12, .02), 'Foot_L')}
for k_, p_ in KUS.items(): s_ = '' if k_ in 'FB' else '_L'; BONES[f'Kus{k_}1{s_}'] = (_ring(p_, 1.105, (.203, .167)), _ring(p_, .905, (.255, .228)), 'Hips'); BONES[f'Kus{k_}2{s_}'] = (_ring(p_, .905, (.255, .228)), _ring(p_, .75, (.284, .260)), f'Kus{k_}1{s_}')
for k_, x_, y_ in (('F', .140, -.175), ('O', .285, -.015), ('B', .140, .135), ('I', .030, -.015)): BONES[f'Hak{k_}1_L'] = ((x_, y_, .635), (x_, y_*1.06, .475), 'Thigh_L'); BONES[f'Hak{k_}2_L'] = ((x_, y_*1.06, .475), (x_, y_*1.1, .32), f'Hak{k_}1_L')
for k_, x_ in (('A', 1), ('B', -1)):
    q_ = [(x_*.012, .222, 1.118), (x_*.034, .268, .960), (x_*.043, .284, .835), (x_*.052, .30, .62)]
    for j_ in range(3): BONES[f'Cord{k_}{j_+1}'] = (q_[j_], q_[j_+1], 'Hips' if j_ == 0 else f'Cord{k_}{j_}')
FO = Vector(ANK)-Vector(BALL)

# ------------------------------------------------------------------ body
def add(a, b): return tuple(x+y for x, y in zip(a, b))
def clamp(x, a, b): return max(a, min(b, x))
def axes(a, b): a = a.normalized(); b = (b-a*b.dot(a)).normalized(); return Matrix((a, b, a.cross(b))).transposed()
def foot(P, s, ball, pitch=0, yaw=0, knee=(.12, -1, 0), toe=None):
    """plant the ball of the foot (x outward); pitch > 0 lifts the heel, the toes stay flat near the ground"""
    sx = 1 if s == 'L' else -1; q = ac.Euler([radians(pitch), 0, radians(yaw*sx)], 'XYZ').to_matrix(); a = Vector((ball[0]*sx, ball[1], ball[2]+BALL[2]))+q@Vector((FO.x*sx, FO.y, FO.z)); P.ik('Thigh_'+s, 'Shin_'+s, 'Foot_'+s, a, (knee[0]*sx, knee[1], knee[2]), (pitch, 0, yaw*sx)); g = max(0, 1-ball[2]*2.2); P.rot('Toe_'+s, -pitch*g+(toe or 0)); P.fy = getattr(P, 'fy', {}); P.fy[s] = yaw*sx
def torso(P, hip, pitch, yaw, roll=(0, 0, 0), look=(0, 0), tilt=0, neck=.5):
    """hip offset, then (hips, spine, chest) pitch and yaw; the head keeps its own direction in the world"""
    P.loc('Hips', *hip); [P.rot(b, pitch[i], roll[i], yaw[i]) for i, b in enumerate(('Hips', 'Spine', 'Chest'))]; w = sum(yaw); lean = sum(pitch); P.rot('Neck', -lean*neck*.55, 0, (look[1]-w)*.45); P.aim('Head', (look[0], tilt, look[1]))
def bend(p, y, k=(.36, .32, .32), j=(.34, .30, .36)): return tuple(p*x for x in k), tuple(y*x for x in j)
def hand(P, s, C, d, pole):
    """closes the fist round a bar through C along d (thumb side towards d); the wrist rolls round the bar to where the elbow is"""
    sx = 1 if s == 'L' else -1; m = lambda v: Vector((v[0]*sx, v[1], v[2])); C = Vector(C); d = Vector(d).normalized(); o0 = m(W0-HT); a0 = Vector((0, -1, 0)); S = P.world('Shoulder_'+s)[0]; H = P.world('UpperArm_'+s)[1]; reach = (E0-Vector(SHO)).length+(W0-E0).length
    r = ((C-H).length-.06)/reach                                  # the shoulder follows a far reach
    c = (S@m(Vector(SHO)-Vector((.10, .01, 1.71)))).normalized(); v = (C-H).normalized(); an = radians(clamp((r-.72)*95, 0, 24)); ax = c.cross(v); D0 = P.world('Chest')[0]
    if ax.length > 1e-4 and an > 0: P.q['Shoulder_'+s] = D0.transposed()@Matrix.Rotation(an, 3, ax.normalized())@S
    H = P.world('UpperArm_'+s)[1]; prior = (H-C).normalized()*.55+Vector((sx*.35, .15, .15)); E = H+(C-H)*.5+m(pole).normalized()*.15
    for _ in range(6):
        w = (E-C).normalized(); w = w-d*w.dot(d)+(prior-d*prior.dot(d))*.18; Q = axes(d, w)@axes(a0, o0).transposed(); P.ik('UpperArm_'+s, 'Forearm_'+s, 'Hand_'+s, C+Q@o0, m(pole), None, (sx*.45, .90, 0)); E = P.world('Forearm_'+s)[1]
    P.q['Hand_'+s] = P.world('Forearm_'+s)[0].transposed()@Q; return Q
GRIP = .215                                                       # metres between the two fists
SAYA = (Vector((.262, -.232, 1.142)), Vector((-.075, .957, -.28))*-1)
def katana(P, G, d, e, lh=1., free=None, poleR=(.75, .5, -.45), poleL=(.75, .35, -.55)):
    """right fist at G, blade along d, edge towards e. lh = 1: left fist on the hilt; 0: at free = (point, direction)"""
    d = Vector(d).normalized(); e = Vector(e); G = Vector(G); hand(P, 'R', G, d, poleR); g2, d2 = G-d*GRIP, d
    if lh < 1 and free: a = Vector(free[0]), Vector(free[1]).normalized(); g2 = a[0].lerp(g2, lh); d2 = (a[1]*(1-lh)+d*lh); d2 = d2.normalized() if d2.length > .05 else a[1]
    hand(P, 'L', g2, d2, poleL); P.q['Hilt_R'] = P.world('Hand_R')[0].transposed()@axes(d, e)@axes(Vector((0, -1, 0)), Vector((0, 0, -1))).transposed()
def on_saya(P): D, h = P.world('Saya'); r = Vector(BONES['Saya'][0]); return h+D@(SAYA[0]-r), D@SAYA[1]
def cut(P, f, keys, lh=1., free=None, pr=None, pl=None):
    """keys (frame, fist, direction, edge)"""
    v = ac.spline(f, [(k[0], (*k[1], *Vector(k[2]).normalized(), *Vector(k[3]).normalized())) for k in keys]); katana(P, v[:3], v[3:6], v[6:9], lh, free, pr or (.75, .5, -.45), pl or (.75, .35, -.55)); return v

# ------------------------------------------------------------------ everything that hangs
def pitch_of(v): return degrees(atan2(v.y, -v.z))
def lean(P, b='Chest'): v = P.world(b)[0]@up; return degrees(atan2(-v.y, v.z)) if v.z > -.2 else 90
def boards(P, k=.40, lag=0., out=0.):
    for s, sx in (('L', 1), ('R', -1)):
        S = P.world('Shoulder_'+s)[0]; U = P.world('UpperArm_'+s)[0]; u0 = Vector(((ELB[0]-SHO[0])*sx, ELB[1]-SHO[1], ELB[2]-SHO[2])).normalized(); a, b = S@u0, U@u0; q = a.rotation_difference(b); an = min(q.angle*k, radians(40)); R = Quaternion(q.axis, an).to_matrix() if q.angle > 1e-3 else Matrix.Identity(3)
        n = P.world('Chest')[0]@Vector((0, 1, 0)); g = Matrix.Rotation(radians(-sx*(out+4)), 3, n)@Matrix.Rotation(radians(lag), 3, 'X'); P.q['Sode_'+s] = S.transposed()@g@R@S; P.q['SodeLow_'+s] = S.transposed()@Quaternion(q.axis, an*.30).to_matrix()@Matrix.Rotation(radians(lag*.8), 3, 'X')@S if q.angle > 1e-3 else Matrix.Identity(3)
def knees(P):
    """the trouser front lies over the knee plate: its joint moves out in front of a bent knee"""
    for s, sx in (('L', 1), ('R', -1)):
        T, S = P.world('Thigh_'+s)[0], P.world('Shin_'+s)[0]; K = P.world('Shin_'+s)[1]; f = Vector((0, -1, 0)); n = (T@f+S@f).normalized(); bend = degrees((T@up).angle(S@up)); w = clamp((bend-8)/30, 0, 1); b = 'HakF1_'+s; P.loc(b); p = P.world(b)[1]; P.d[b] = T.transposed()@((K+n*.158+(T@up)*.012-p)*w)
CZ = [.30, .40, .60, .80, .95, 1.03, 1.12]; CR = [[.172, .160, .144, .124, .100, .090, .080], [.128, .124, .116, .112, .106, .104, .102], [.186, .176, .155, .131, .116, .106, .100], [.212, .192, .158, .140, .130, .124, .118]]    # width of the trousers: outside, inside, front, back
SKZ = [.66, .74, .85, .95, 1.05]; SKX = [.300, .286, .266, .246, .220]; SKY = [.276, .262, .240, .216, .186]
def lerp(z, X, Y):
    z = clamp(z, X[0], X[-1]); i = next(i for i in range(1, len(X)) if z <= X[i]); return Y[i-1]+(Y[i]-Y[i-1])*(z-X[i-1])/(X[i]-X[i-1])
def inside(q):
    """is a point (rest frame of the left leg) inside the trouser leg?"""
    if not .40 < q.z < 1.04: return False
    x, y = q.x-lerp(q.z, [.3, .6, 1.12], [.150, .140, .108]), q.y-lerp(q.z, [.3, .6, 1.12], [.015, -.022, .004]); rx, ry = lerp(q.z, CZ, CR[0 if x > 0 else 1])+.012, lerp(q.z, CZ, CR[2 if y < 0 else 3])+.012; return abs(x/rx)**2.25+abs(y/ry)**2.25 < 1
def panel(P, phi, sx, a0, legs):
    """smallest swing of a skirt panel, from a0 up, at which nothing of it lies inside a trouser leg"""
    n = Vector((sin(radians(phi))*sx, -cos(radians(phi)), 0)); k = Vector((0, 0, -1)).cross(n); p0 = Vector(_ring(phi, 1.105, (.203, .167))); p0.x *= sx; pts = []
    for dp in (-15, -7, 0, 7, 15):
        for z in (.76, .82, .88, .95): e = radians(phi+dp); pts.append(Vector((sin(e)*lerp(z, SKZ, SKX)*sx, .006-cos(e)*lerp(z, SKZ, SKY), z)))
    def hit(a):
        R = Matrix.Rotation(radians(a), 3, k)
        for p in pts:
            w = p0+R@(p-p0)
            for s, D in legs:
                h = Vector((HIP[0]*s, HIP[1], HIP[2])); q = h+D.transposed()@(w-h); q.x *= s
                if inside(q): return True
        return False
    a = a0
    while hit(a) and a < 112: a += 6
    if a == a0: return a
    lo, hi = a-6, a
    for _ in range(7): m = (lo+hi)/2; lo, hi = (m, hi) if hit(m) else (lo, m)
    return hi if abs(phi-89.5) > 1 or hi < 30 else 30+(hi-30)*.35
def floor(P, z0=.035):
    """hanging things lie down on the ground instead of sinking into it"""
    names = [f'Hak{c}{j}_{s}' for s in 'LR' for c in 'FOBI' for j in (1, 2)]+[f'Cord{c}{j}' for c in 'AB' for j in (1, 2, 3)]+[f'Kus{c}{j}{s}' for c in KUS for s in (('',) if c in 'FB' else ('_L', '_R')) for j in (1, 2)]
    for b in names:
        B = P.b[b]; D, h = P.world(b); v = D@(B.tail_local-B.head_local); l = v.length
        if h.z+v.z >= z0: continue
        w = Vector((v.x, v.y, 0)); w = w.normalized() if w.length > .01 else Vector((0, 1, 0)); dz = clamp(z0-h.z, -l, l*.6); w = w*sqrt(max(0, l*l-dz*dz))+Vector((0, 0, dz)); P.q[b] = P.world(B.parent.name)[0].transposed()@v.rotation_difference(w).to_matrix()@D
def drape(P, fly=5, wave=1.5, ph=0., side=0., skirt=None, tail=None, ground=False):
    """angles in the world: 0 straight down, positive trails behind. Cloth never passes through a leg"""
    knees(P); DH = P.world('Hips')[0]; hp = lean(P, 'Hips'); f = fly if skirt is None else skirt; T = {}
    for s, sx in (('L', 1), ('R', -1)):                          # trousers: four chains round every knee
        yw = getattr(P, 'fy', {}).get(s, 0); Y = Matrix.Rotation(radians(-yw), 3, 'Z'); v = Y@(P.world('Shin_'+s)[0]@(Vector(ANK)-Vector(KNEE)).normalized()); t = P.world('Thigh_'+s)[0]@Vector(((KNEE[0]-HIP[0])*sx, KNEE[1]-HIP[1], KNEE[2]-HIP[2])); T[s] = t
        v = v.normalized(); sa = degrees(atan2(v.y, -v.z)) if (v.z < .15 or v.y > 0) else -90.; la = degrees(asin(clamp(v.x, -1, 1))); w = lambda j, o: wave*(.5+.6*j)*sin(ph-.9*j+o+sx)
        F = [min(fly+w(0, 0), sa+8), min(fly*1.25+w(1, 0), sa+11)]; B = [max(fly*.95+w(0, 2), sa-9), max(fly*1.30+w(1, 2), sa-11)]; F = [max(x, -95) for x in F]
        for j in (0, 1):
            m = (F[j]+B[j])/2
            for c, a, o in (('F', F[j], 0), ('B', B[j], 0), ('O', m, 3+2*j), ('I', m, -2)): P.aim(f'Hak{c}{j+1}_{s}', (a, -(la*.75+o*sx)+side*.3*(j+1), yw))
    gv = DH.transposed()@Vector((sin(radians(side))*.5, sin(radians(f)), -cos(radians(f)))); L = {s: DH.transposed()@T[s] for s in T}
    for c, phi in KUS.items():                                    # skirt panels: pushed by the thighs, pulled by gravity and wind
        for s, sx in ((('L', 1), ('R', -1)) if c not in 'FB' else (('', 1),)):
            n = Vector((sin(radians(phi))*sx, -cos(radians(phi)), 0)); lg = [L[s]] if s else list(L.values()); a = max(degrees(atan2(t.dot(n), max(-t.z, .02))) for t in lg); a = (a-5)*(.92 if s else .80); w = degrees(atan2(gv.dot(n), max(-gv.z, .05))); a = max(a, w-2, -2.); a = min(a, 100)
            k = Vector((0, 0, -1)).cross(n); q = wave*.5*(1+sin(ph+phi*.03+sx)); sf = '_'+s if s else ''; a = panel(P, phi, sx, max(-2., w-2)+q, [(1 if t == 'L' else -1, DH.transposed()@P.world('Thigh_'+t)[0]) for t in ((s,) if s else 'LR')]); P.q[f'Kus{c}1{sf}'] = Matrix.Rotation(radians(a), 3, k); P.q[f'Kus{c}2{sf}'] = Matrix.Rotation(radians(clamp(a*.06, -2, 5)+q*.6), 3, k)
    tl = fly*1.15 if tail is None else tail; bk = max(degrees(atan2((t).y, -t.z)) for t in T.values())
    for c, sx in (('A', 1), ('B', -1)):
        for j in range(3): P.aim(f'Cord{c}{j+1}', (max(tl*(.8+.25*j), hp*.8, bk*(.75, .9, .7)[j]-4)+wave*1.5*(.5+.5*j)*sin(ph-1.1*j+sx*.6), side*(.5+.4*j)-sx*2, 0))
    ln = lean(P); P.aim('Age1', (max(fly*.8, ln+1)+wave*sin(ph-.5), side*.5, degrees(atan2(*(lambda v: (v.x, -v.y))(P.world('Chest')[0]@Vector((0, -1, 0)))))*.9)); floor(P)
def saya(P, x=0., y=0., z=0.): P.rot('Saya', x, y, z)
def core(P, v): P.scale('Core', v)
def blades(P, r, l=None): k = lambda s: (1.05 if s > 1 else max(s, .10), s, 1.05 if s > 1 else max(s, .10)); P.scale('Blade_R', k(r)); P.scale('Blade_L', k(r if l is None else l))
def seq(f, *k): return ac.spline(f, list(k))
def C_(f): return lambda *k: ac.curve(f, list(k))

# ------------------------------------------------------------------ guard: sideways, low, left foot forward, the long blade low and out behind the right hip
FL, FR = ((.150, -.390, 0), 6), ((.270, .330, 0), 52); HP = (-.015, .0, -.150); PI, YA = 15, -46
G0 = ((-.330, -.215, 1.000), (-.80, .47, -.33), (-.50, -.86, -.05))
def feet(P, l=0, r=6, kl=(.10, -1, 0), kr=(.62, -1, 0)): foot(P, 'L', FL[0], l, FL[1], kl); foot(P, 'R', FR[0], r, FR[1], kr)
def idle(P, t, f):
    """almost a statue: breath, a slow shift of weight, one slow turn of the head each way"""
    a = 2*pi*t; br = sin(2*a); lag = sin(2*a-.9); sw = sin(a); look = ac.curve(t, [(0, 0), (.14, 0), (.30, -24), (.44, -24), (.60, 3), (.70, 17), (.82, 17), (.96, 0), (1, 0)]); p, y = bend(PI-.7*br, YA+.8*sw+look*.05)
    torso(P, add(HP, (.014*sw, .010*cos(a), .006*br)), p, y, (.5*sw, -.3*sw, -.4*sw), (3+.5*lag, look*.9-2), .8*sin(a-.6)); feet(P); katana(P, add(G0[0], (.004*sw, .004*lag, .008*lag)), add(G0[1], (0, .010*sin(a-.8), .010*lag)), G0[2]); boards(P, lag=.5*lag, out=.8*br); drape(P, 4+1.2*lag, 1.6, 2*a, 1.0*sw); saya(P, .8*lag, 0, .8*sw); core(P, 1+.08*br); blades(P, 1)
def stalk(P, t, f):
    """title screen: upright, the left hand rests on the scabbard, the blade hangs from the right hand; slow wind in the cloth"""
    a = 2*pi*t; br = sin(2*a); lag = sin(2*a-.9); sw = sin(a); look = 12*sin(a-.5); p, y = bend(6-1.6*br, -20+2*sw+look*.12)
    torso(P, (.022*sw, .0, -.050+.007*br), p, y, (1.2*sw, -.8*sw, -.7*sw), (6+.8*lag, 2+look), 1.2*sin(a-.4)); foot(P, 'L', (.140, -.250, 0), 0, 8); foot(P, 'R', (.200, .200, 0), 4, 34, (.40, -1, 0)); saya(P, 1.0*lag, 0, 1.0*sw)
    katana(P, (-.470, -.170+.006*lag, 1.000+.010*lag), (-.42, -.66, -.50+.012*br), (-.20, -.62, .50), 0., on_saya(P), (.8, .6, -.2), (.8, .55, -.1)); boards(P, lag=.8*lag, out=1.2*br); drape(P, 13+4*lag, 4.0, 2*a, 4+2*sw); core(P, 1+.15*br); blades(P, 1)
V_RUN = 4.1; N_RUN = 24; T_RUN = N_RUN/30; DUTY = .32
def move(P, t, f):
    """a low sprint: trunk far forward and almost still, both fists at the right hip, the blade streaming behind"""
    a = 2*pi*t; s = DUTY; v = V_RUN*T_RUN; y0 = -.500; mid = s/2+.01; c2 = cos(2*(a-2*pi*mid)); lat = cos(a-2*pi*mid); pump = cos(a+.25); pt = 44+2.0*sin(2*a-1.0); yw = -15-5*pump
    torso(P, (.020*lat, -.02, -.205-.034*c2), (pt*.50, pt*.27, pt*.23), (-9*pump-3, -2+4*pump, -10+4*pump), (-3*lat, 1.8*lat, 2*lat), (10+1.8*sin(2*a-1.5), 1.5*pump), -1.*lat, .9)
    for sd, o in (('L', 0), ('R', .5)):
        p = (t+o)%1
        if p <= s: u = p/s; y, z, q = y0+v*p, .014, -6+6*min(1, u*3)+60*max(0, (u-.38)/.62)**1.5
        else:
            y, z, q = ac.spline(p, [(s, (y0+v*s, .014, 60.)), (.43, (.80, .24, 98.)), (.56, (.50, .38, 92.)), (.71, (-.12, .31, 38.)), (.86, (-.62, .17, -6.)), (.95, (-.62, .06, -11.)), (1, (y0, .014, -6.))], tan={0: (v, 1.4, 300), 6: (v*.7, -1.0, 50)}); z = max(z, 0)
        foot(P, sd, (.105+.02*min(1, z*3), y, z), q, 4, (.12, -1, .10), toe=(-14*sin(pi*min(1, max(0, (p-s)/(1-s)))) if p > s else 0))
    katana(P, (-.345+.010*lat, -.130+.014*sin(2*a-.6), .905-.030*c2), (-.40+.02*sin(a), .905, .05+.035*sin(2*a-.9)), (-.80, -.35, -.50), poleR=(.85, .55, .10), poleL=(.65, -.10, -.75))
    boards(P, .35, 14+4*sin(2*a-.8), 5+2*sin(2*a)); saya(P, 13+3*sin(2*a-.7), 0, 3*sin(a-.4)); drape(P, 50+5*sin(2*a-.4), 7, 2*a, 4*sin(a-.4), skirt=34+4*sin(2*a-.6), tail=74); core(P, 1.10); blades(P, 1)
def attack(P, t, f):
    """drawn from the hip and gone: flat cut to the left (frame 4), the wrists turn over, a cut back down to the right (frame 10), guard"""
    pit = lambda f: seq(f, (0, PI), (1.7, 20), (4, 25), (6.5, 22), (8.3, 14), (10, 27), (12.5, 24), (20, PI)); yw = lambda f: seq(f, (0, YA), (1.7, -66), (4, 14), (5.4, 34), (8.2, 42), (10, -8), (12, -44), (15, -52), (20, YA)); p, y = pit(f), yw(f)
    d = seq(f, (0, 0), (1.7, .05), (4, -.27), (7, -.29), (10, -.35), (13, -.24), (20, 0)); h = seq(f, (0, 0), (1.7, -.04), (4, -.07), (7, -.02), (8.3, .01), (10, -.09), (14, -.05), (20, 0)); b = bend(p, y)
    torso(P, add(HP, (0, d, h)), *b, (0, seq(f, (0, 0), (1.7, -3), (4, 5), (10, -5), (20, 0)), 0), (5+(p-PI)*.25, y*.10+2), 0); k = ac.curve(f, [(0, 0), (1.0, 0), (4, 1, 'out'), (12.5, 1), (19, 0)]); u = sin(pi*clamp((f-1)/3, 0, 1))+.6*sin(pi*clamp((f-12.5)/6.5, 0, 1))
    foot(P, 'L', (.150, -.390-.30*k, .06*u), -4*u, 6); foot(P, 'R', (.270, .330-.05*k, 0), 6+34*ac.curve(f, [(0, 0), (4, 1, 'out'), (12, 1), (19, 0)]), 52-14*k, (.45, -1, 0))
    cut(P, f, [(0, *G0), (1.7, (-.330, -.02, .985), (-.62, .77, -.16), (-.77, -.62, 0)), (3.1, (-.330, -.42, 1.14), (-.95, -.28, -.04), (.28, -.95, 0)), (4, (-.090, -.66, 1.20), (-.18, -.98, -.02), (.98, -.18, 0)), (4.8, (.090, -.65, 1.23), (.66, -.74, .06), (.74, .66, 0)), (6.0, (.215, -.50, 1.25), (.96, -.05, .20), (.05, .97, -.2)), (7.4, (.190, -.45, 1.37), (.86, .22, .45), (.0, -.45, -.9)), (8.6, (.120, -.52, 1.45), (.72, -.12, .68), (-.62, -.48, -.60)), (10, (-.110, -.74, 1.14), (-.12, -.95, -.28), (-.95, .10, -.35)), (11.4, (-.340, -.54, .97), (-.82, -.38, -.42), (-.40, .88, -.10)), (14, (-.350, -.30, .96), (-.86, .30, -.40), (-.30, -.86, .0)), (20, *G0)])
    dy = yw(f)-yw(max(0, f-1.8)); boards(P, .40, max(-10, min(10, -(p-PI)*.3)), abs(dy)*.14); saya(P, -2+min(10, abs(dy)*.12), 0, clamp(-dy*.10, -7, 7)); drape(P, 8+min(30, abs(dy)*.45), 3, f*.7, clamp(-dy*.55, -26, 26), skirt=6+min(16, abs(dy)*.25)); blades(P, 1+.06*sin(pi*min(1, t*1.2)), 1); core(P, 1+.4*sin(pi*t))
def attack2(P, t, f):
    """one long step, the blade falls from above the head (frame 4, low), turns over and tears upwards (frame 9)"""
    pit = lambda f: seq(f, (0, PI), (2, -4), (4, 38), (6, 42), (7.6, 36), (9.5, 8), (11.5, 4), (20, PI)); yw = lambda f: seq(f, (0, YA), (2, -30), (4, -2), (6.5, 14), (9.5, -22), (12, -48), (20, YA)); p, y = pit(f), yw(f)
    d = seq(f, (0, 0), (2, -.02), (4, -.38), (7, -.42), (9.5, -.40), (13, -.26), (20, 0)); h = seq(f, (0, 0), (2, .11), (3, .08), (4.3, -.17), (7, -.21), (9.5, .03), (13, -.02), (20, 0)); b = bend(p, y)
    torso(P, add(HP, (0, d, h)), *b, (0, 0, seq(f, (0, 0), (2, -4), (4, 2), (9.5, -5), (20, 0))), (4+(p-PI)*.25, y*.08+1), 0); k = ac.curve(f, [(0, 0), (.8, 0), (4, 1, 'out'), (13, 1), (19.5, 0)]); u = sin(pi*clamp((f-.8)/3.2, 0, 1))+.5*sin(pi*clamp((f-13)/6.5, 0, 1))
    foot(P, 'L', (.150, -.390-.37*k, .15*u), 10*u, 5, (.14, -1, 0)); foot(P, 'R', (.260, .330-.10*k, 0), 6+40*k, 52-24*k, (.40, -1, 0))
    cut(P, f, [(0, *G0), (1.0, (-.45, -.24, 1.42), (-.70, .52, .50), (-.65, -.60, -.30)), (2.1, (-.170, -.36, 1.98), (-.28, .72, .63), (-.10, -.66, .74)), (3.1, (-.060, -.66, 1.80), (-.08, -.30, .95), (.0, -.95, -.30)), (4.1, (-.020, -.82, 1.03), (.04, -.90, -.43), (0, .43, -.90)), (5.6, (.010, -.70, .88), (.12, -.86, -.50), (.05, .50, -.86)), (7.2, (.080, -.62, .86), (.46, -.74, -.50), (.85, .50, .10)), (8.2, (.060, -.74, .98), (.30, -.94, -.16), (.30, -.05, .95)), (9.3, (-.080, -.80, 1.34), (-.16, -.86, .48), (-.20, .45, .88)), (11, (-.300, -.48, 1.60), (-.72, -.10, .68), (-.60, .55, .58)), (14.5, (-.400, -.30, 1.22), (-.88, .42, .20), (-.45, -.88, -.1)), (20, *G0)])
    dp = pit(max(0, f-1.6))-p; fl = sin(pi*clamp((f-1.5)/5, 0, 1)); boards(P, .34, clamp(dp*.35, -14, 12), 4*fl); saya(P, clamp(-(p-PI)*.35, -10, 6), 0, 0); drape(P, 9+max(0, min(46, dp*.7+26*fl)), 3, f*.7, 0, skirt=6+14*fl); blades(P, 1+.08*sin(pi*min(1, t*1.2)), 1); core(P, 1+.6*sin(pi*t))
def hit(P, t, f):
    k = ac.curve(f, [(0, 0), (1.6, 1, 'out'), (5, .45), (10, 0)]); j = ac.curve(f, [(0, 0), (2.6, 1, 'out'), (6, .4), (10, 0)]); b = bend(PI-24*k, YA+20*k); torso(P, add(HP, (-.02*k, .10*k, -.03*j)), *b, (0, -4*k, -5*k), (3-11*j, 12*j-2), -7*j); feet(P, -5*k, 6-4*k)
    katana(P, add(G0[0], (-.03*k, .05*k, .09*j)), add(G0[1], (0, .10*k, .22*j)), G0[2]); boards(P, .4, -9*j, 6*k); saya(P, -5*j, 0, 5*j); drape(P, 5-3*k+12*j, 3, f*.8, 7*j); core(P, 1+.5*k); blades(P, 1)
def cast(P, t, f):
    """the blade stands upright before the mask, a breath, then it is swept down to the ground line (frame 9)"""
    C = C_(f); g = C((0, 0), (5.5, 1), (7, 1), (9, 0, 'in')); o = C((7, 0), (9.3, 1, 'out'), (18, .92), (28, 0)); p = PI*(1-g)+4*g+C((7, 0), (9.4, 24, 'out'), (18, 20), (28, 0)); y = YA+C((0, 0), (5.5, 40), (9, 46), (18, 42), (28, 0)); tr = .5*sin(f*2.7)*o*(1-t); b = bend(p, y)
    torso(P, add(HP, (.01*g, -.10*o, .055*g-.055*o)), *b, (0, 0, 0), (4+5*g+tr, y*.1+2*g), 0); foot(P, 'L', (.150, -.390-.12*o, 0), 0, 6); foot(P, 'R', FR[0], 6+18*o, 52-8*o, (.55, -1, 0))
    cut(P, f, [(0, *G0), (2.6, (-.34, -.40, 1.16), (-.80, -.30, .45), (-.30, -.85, -.40)), (5.5, (-.030, -.475, 1.42), (.0, -.10, .995), (.0, -.995, -.10)), (7, (-.030, -.475, 1.45), (.0, -.06, .998), (.0, -.998, -.06)), (8.2, (-.030, -.68, 1.42), (.0, -.66, .75), (.0, -.75, -.66)), (9.2, (-.030, -.70, 1.06), (.0, -.92, -.39), (.0, .39, -.92)), (18, (-.040, -.69, 1.03), (-.03, -.91, -.41), (.0, .41, -.91)), (23, (-.30, -.50, 1.0), (-.72, -.46, -.42), (-.35, -.30, -.60)), (28, *G0)])
    boards(P, .40, 8*o*(1-t), 5*o); saya(P, -4*o, 0, 0); drape(P, 4+34*C((7, 0), (11, 1, 'out'), (18, .5), (28, 0)), 2+4*o, f*.8, skirt=4+18*C((7, 0), (11, 1, 'out'), (18, .4), (28, 0))); core(P, 1+1.0*o-.3*g); blades(P, 1+.08*o, 1)
def death(P, t, f):
    """cut down: a stagger, both knees, he props himself on the blade and holds; the light goes, he tips over to his right"""
    S = lambda *k: ac.spline(f, list(k)); C = C_(f); g = C((37, 0), (46.5, 1, 'in')); r = C((37, 0), (46.5, 84, 'in'), (49, 80, 'out'), (52, 83), (58, 83)); k = C((7, 0), (17, 1, 'in'))
    hz = C((0, -.15), (7, -.07), (17, -.52, 'in'), (20, -.49), (23, -.51), (34, -.525), (46.5, -.770, 'in'), (49, -.750, 'out'), (52, -.770), (58, -.770)); hx = C((0, -.015), (7, .01), (17, 0), (36, 0), (47, -.40), (58, -.42)); hy = C((0, 0), (8, .15), (17, .10), (58, .10)); pit = C((0, PI), (7, -14), (17, 30), (22, 18), (32, 34), (38, 38), (47, 24), (58, 26)); yw = C((0, YA), (7, -18), (17, -8), (32, -4), (47, -10), (58, -10))
    P.loc('Hips', hx, hy, hz); q = Matrix.Rotation(radians(-r), 3, 'Y')@ac.Euler((radians(pit*.36), 0, radians(yw*.4)), 'XYZ').to_matrix(); P.q['Hips'] = q; [P.rot(b, pit*.32, C((0, 0), (36, 0), (46, c), (58, c)), yw*.3) for b, c in (('Spine', SP), ('Chest', SP))]
    P.rot('Neck', C((0, -4), (7, -10), (17, 12), (24, 2), (34, 20), (58, 14)), C((0, 0), (40, 0), (47, HD+5), (50, HD-4), (58, HD)), 0); P.rot('Head', C((0, -6), (7, -14), (17, 12), (24, -2), (34, 22), (58, 12)), C((0, 0), (40, 0), (47, HD+5), (50, HD-3), (58, HD)), C((0, 40), (7, 20), (17, 6), (58, 8)))
    if g <= 0:
        for s, (p, y) in (('L', FL), ('R', FR)): foot(P, s, (p[0], p[1]+(.46-p[1])*k, .045*k), (0 if s == 'L' else 6)*(1-k)+72*k, y*(1-k)+6*k, (.16, -1, -.3*k))
    else:
        DH, hh = P.world('Hips')                                  # lying: the legs keep their pose in the frame of the hips and fold a little
        for s, sx, a, b, w in (('L', 1, -62+C((46, 0), (52, 6), (58, 6)), 96, LG), ('R', -1, -40, 78, -2)): m = (1-g); P.rot('Thigh_'+s, a*g+(-38)*m*0+DEATH_T[0]*m, sx*w*g, 0); P.rot('Shin_'+s, b*g+DEATH_T[1]*m); P.rot('Foot_'+s, 40*g+DEATH_T[2]*m); P.rot('Toe_'+s, 0); P.fy = getattr(P, 'fy', {}); P.fy[s] = 0
        lo = min([P.world(b+x)[1].z-m_ for x in '_L _R'.split() for b, m_ in (('Shin', .09), ('Foot', .07), ('Toe', .05))]+[(lambda w: (w[1]+w[0]@Vector((0, -.12, 0))).z-.03)(P.world('Toe'+x)) for x in ('_L', '_R')])
        if lo < 0: P.loc('Hips', hx, hy, hz-lo)                   # while he tips over nothing of the legs may go through the ground
    v = cut(P, f, [(0, *G0), (7, (-.42, -.16, 1.20), (-.90, .10, .25), (-.2, -.9, 0)), (14, (-.20, -.52, .98), (-.35, -.80, -.30), (-.3, .1, -.9)), (18, (-.030, -.56, .92), (.02, -.80, -.585), (0, .585, -.80)), (30, (-.030, -.58, .90), (.02, -.80, -.575), (0, .585, -.80)), (37, (-.035, -.60, .86), (.02, -.81, -.55), (0, .585, -.80)), (42, (-.30, -.62, .56), (-.10, -.93, -.32), (-.5, .3, -.80)), (46.5, (-.66, -.66, .080), (-.22, -.975, -.015), (-.97, .22, 0)), (58, (-.67, -.67, .066), (-.22, -.975, -.010), (-.97, .22, 0))], C((0, 1), (37, 1), (42, 0), (58, 0)), ((C((37, .02), (46, -.45), (58, -.46)), C((37, -.40), (46, -.56), (58, -.56)), C((37, .72), (46.5, .20, 'in'), (58, .14))), (-.2, -.9, -.35)), pl=(.4, .2, .3) if g > 0 else None)
    boards(P, .40, C((0, 0), (7, -8), (17, 8), (22, 0), (58, 0)), C((0, 0), (17, 7), (21, 1), (46.5, -6), (58, -8))); saya(P, C((0, 0), (17, -14), (58, -14)), 0, C((0, 0), (17, 0), (40, 0), (47, 8), (50, 2), (58, 4))); core(P, C((0, 1), (7, 1.6), (17, .9), (24, .8), (40, .30), (56, .05)))
    fl = C((0, 4), (7, -2), (17, 30), (23, 6), (37, 4), (58, 4)); drape(P, fl, 2*(1-g), f*.5, 0)
    if g > 0:                                                     # cloth sinks to the ground on the lower side
        DH = P.world('Hips')[0]; e = g*g
        for s, sx in (('L', 1), ('R', -1)):
            Sh = P.world('Shin_'+s)[0]
            for c in 'FOBI':
                for j in (1, 2): b = f'Hak{c}{j}_{s}'; pr = P.world(P.b[b].parent.name)[0]; now = P.world(b)[0]; tgt = Sh@Matrix.Rotation(radians({'F': 6, 'B': -4}.get(c, 0)), 3, 'X'); P.q[b] = pr.transposed()@now.to_quaternion().slerp(tgt.to_quaternion(), e).to_matrix()
        for c, sx in (('A', 1), ('B', -1)):
            for j in range(3): b = f'Cord{c}{j+1}'; pr = P.world(P.b[b].parent.name)[0]; now = P.world(b)[0]; tgt = Matrix.Rotation(radians((22, 45, 75)[j]), 3, Vector((-.75*sx-.2, .66, 0)).normalized() if 0 else 'X')@Matrix.Identity(3); P.q[b] = pr.transposed()@now.to_quaternion().slerp(tgt.to_quaternion(), e).to_matrix()
        b = 'Age1'; pr = P.world('Chest')[0]; P.q[b] = Matrix.Identity(3)
        for c in KUS:
            for s in (('_L', '_R') if c not in 'FB' else ('',)):
                for j in (1, 2): n = f'Kus{c}{j}{s}'; P.q[n] = P.q[n].to_quaternion().slerp((Matrix.Rotation(radians({'F': 26, 'A': 30, 'S': 6, 'C': -2, 'B': -2}[c]*(1 if j == 1 else .2)), 3, Vector((0, 0, -1)).cross(Vector((sin(radians(KUS[c]))*(-1 if s == '_R' else 1), -cos(radians(KUS[c])), 0))))).to_quaternion(), e).to_matrix()
    floor(P); blades(P, 1, C((0, 1), (40, 1), (54, .05)))
DEATH_T = (0., 0., 0.); LG, SP, HD = 21, 0, -11                 # lying: upper leg lowered, side bend of the trunk, of the head
def spawn(P, t, f):
    """drops out of the sky, lands on frame 9 on one knee, left hand on the ground, the blade held out behind; rises, flicks it clean, guard"""
    C = C_(f); P.loc('Root', 0, 0, C((0, 4.2), (9, 0, 'in')) if f < 9 else 0); c = C((8, .10), (10, 1, 'out'), (12, .95), (18, .97), (29, 0), (38, 0)); w = C((8, 1), (11, 0)); gd = C((18, 0), (36, 1)); p = PI*gd+C((0, 6), (8, 10), (10.4, 46, 'out'), (18, 42), (27, 4), (38, 0)); y = YA*gd+C((0, -10), (9, -18), (18, -18), (30, 0)); b = bend(p, y)
    torso(P, add(HP, (0, .02*c-.04*c, -.395*c+.10*w)), *b, (0, 0, 0), (6+16*c-12*C((18, 0), (25, 1), (34, 0)), y*.05), 0); foot(P, 'L', (.150+.05*c, -.390+.03*c+.16*w, 0), 26*w, 6+8*c, (.26, -1, 0)); foot(P, 'R', (.270-.05*c, .330+.05*c-.10*w, .01*c), 6+30*w+58*c, 52-40*c, (.40, -1, -.12*c))
    lg = C((0, 1), (4, 1), (8.4, 0), (10, 0), (19, 0), (26, 1), (38, 1)); gl = (.215, -.585, C((8, .35), (9.6, .062, 'out'), (18, .062), (21, .30)))
    cut(P, f, [(0, (-.22, -.40, 1.55), (-.40, .35, .85), (-.4, -.9, .2)), (4, (-.26, -.34, 1.60), (-.45, .50, .74), (-.4, -.8, .4)), (8, (-.62, .06, 1.30), (-.62, .74, .28), (-.7, -.7, 0)), (10, (-.66, .16, .74), (-.60, .78, .16), (-.78, -.62, 0)), (18, (-.66, .16, .72), (-.60, .78, .18), (-.78, -.62, 0)), (23, (-.56, -.18, 1.05), (-.78, .55, .30), (-.55, -.80, .1)), (26.5, (-.36, -.52, 1.30), (-.45, -.66, .60), (-.2, -.70, -.60)), (29, (-.46, -.42, 1.02), (-.70, -.45, -.55), (.0, .60, -.75)), (32, (-.42, -.34, 1.02), (-.86, -.02, -.50), (-.2, -.80, -.3)), (38, *G0)], lg, (gl, (-.45, -.87, -.05)), pr=(.8, .6, -.1) if f < 8 else (.35, .75, -.75))
    boards(P, .40, C((0, -16), (8, -14), (11, 12, 'out'), (17, 0), (38, 0)), C((0, 16), (8, 15), (11, -4, 'out'), (16, 2), (38, 0))); saya(P, C((0, 10), (8, 8), (10.5, -9, 'out'), (18, -8), (28, 0)), 0, 0); drape(P, C((0, 60), (8, 66), (11, 40, 'out'), (16, 14), (22, 14), (30, 8), (38, 4)), 4*C((0, 1), (20, .4), (38, .4)), f*.9, 0, skirt=C((0, 40), (8, 44), (12, 22, 'out'), (20, 8), (38, 4)), tail=C((0, 130), (8, 136), (12, 80, 'out'), (18, 24), (38, 5)))
    blades(P, C((0, .05), (3, .05), (8, 1.08, 'out'), (12, 1))); core(P, C((0, .4), (9, 2.0, 'out'), (20, 1.1), (27, 1.7), (38, 1)))
CLIPS = [('Idle', 150, idle, True), ('Stalk', 180, stalk, True), ('Move', N_RUN, move, True), ('Attack', 20, attack, False), ('Attack2', 20, attack2, False), ('Hit', 10, hit, False), ('Cast', 28, cast, False), ('Death', 58, death, False), ('Spawn', 38, spawn, False)]
def prepare(arm):
    """the folded legs of the death clip start from the kneeling pose: read its joint angles once"""
    global DEATH_T; P = ac.Pose(arm); P.clear(); death(P, 36/58, 36); e = [P.q[b].to_euler('XYZ') for b in ('Thigh_L', 'Shin_L', 'Foot_L')]; DEATH_T = tuple(degrees(x.x) for x in e)
def animate(o, only=None):
    r = ac.rig(o, BONES, 'Hunter'); prepare(r)
    for n, fr, fn, lp in CLIPS:
        if not only or n in only: ac.action(r, n, fr, fn, lp)
    return r

# ------------------------------------------------------------------ pictures, export
def look(path, r, n, fr, target, dist, az, el, w=360, h=380, cols=6): ac.stage(); bpy.context.scene.view_settings.exposure = 1.1; ac.tiles(path, [(target, dist, az, el)]*len(fr), w, h, cols, setup=lambda i: ac.use(r, n, fr[i]))
FRAMES = dict(Attack=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 17], Attack2=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 17], Hit=[0, 1, 2, 3, 4, 6, 8], Spawn=[4, 8, 9, 10, 12, 16, 20, 23, 25, 27, 29, 31, 34, 38], Death=[0, 4, 7, 11, 14, 17, 20, 27, 34, 38, 41, 44, 47, 58], Cast=[0, 2, 4, 6, 7, 8, 9, 10, 12, 16, 20, 23, 25, 27])
def sheets(r, names, views=((90, 10), (-25, 14))):
    for n in names:
        n, *v = n.split('@'); N = dict((c[0], c[1]) for c in CLIPS)[n]; fr = FRAMES.get(n) or [round(N*i/14) for i in range(14)]
        for az, el in ([tuple(float(x) for x in v[0].split(','))] if v else views): look(f'{SC}{n}_{int(az)}.png', r, n, fr, (0, -.2, 1.0), 5.4, az, el, 340, 380, 7)
def portrait(r, o, name):
    """chest up, three quarter, transparent; hard rims, a breath of the suit's own light from below"""
    ac.action(r, 'Portrait', 1, lambda P, t, f: idle(P, .05, 7)); ac.use(r, 'Portrait', 0); ac.stage(); s = bpy.context.scene; s.render.film_transparent = True; bpy.data.objects['AC_stage'].hide_render = True; s.eevee.taa_render_samples = 128; s.view_settings.exposure = .75
    L = bpy.data.objects; L['AC_key'].data.energy = 2.8; L['AC_key'].rotation_euler = [radians(a) for a in (52, 8, -38)]; L['AC_rim'].data.energy = 4; L['AC_rim'].rotation_euler = [radians(a) for a in (-64, 0, 30)]; L['AC_fill'].data.energy = .35; h = r.pose.bones['Head'].head.copy()
    for n, at, e, c in (('p1', (.5, -1.6, .75), 14, ac.hexlin('ff2850')), ('p2', (-1.7, .9, 2.5), 60, (.55, .75, 1)), ('p3', (1.9, .7, 2.3), 40, (1, .86, .74))): l = bpy.data.lights.new(n, 'AREA'); l.energy = e; l.color = c; l.size = .8; q = bpy.data.objects.new(n, l); bpy.context.collection.objects.link(q); q.location = Vector(at)+Vector((h.x, h.y, h.z-1.8)); q.rotation_euler = (Vector((h.x, h.y-.2, h.z-.05))-q.location).to_track_quat('-Z', 'Y').to_euler()
    ac._cam((h.x-.01, h.y+.02, h.z-.02), 2.75, -24, 0, 22); s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '8'; p = f'{OUT}/Portraits/{name}.png'; os.makedirs(os.path.dirname(p), exist_ok=True); s.render.resolution_x = s.render.resolution_y = 512; s.render.resolution_percentage = 100; s.render.filepath = p; bpy.ops.render.render(write_still=True); s.render.film_transparent = False; bpy.data.objects['AC_stage'].hide_render = False; print('PNG', p)
def slide(r):
    """how fast the planted foot travels over the ground during its contact, against V_RUN"""
    act = bpy.data.actions['Move']; out = []
    for f in range(0, N_RUN+1): ac.use(r, 'Move', f); q = r.pose.bones['Toe_L'].head; out.append((round(q.y, 3), round(q.z, 3)))
    print('SLIDE toe', out, 'per frame wanted', round(V_RUN/30, 3))
def run(what, names):
    ac.load('art-units', NAME+'_mesh'); o = bpy.data.objects[NAME]; [bpy.data.materials.remove(m) for m in list(bpy.data.materials)]; ac.finish(o, NAME, OUT+'/Tex'); r = animate(o, None if 'a' in what or 'e' in what or not names else [n.split('@')[0] for n in names])
    if 'a' in what: ac.ground_check(r, o, -.03, 1); slide(r)
    if 'e' in what: ac.export_fbx(NAME, r, o, OUT)
    sheets(r, names)
    if 'p' in what: portrait(r, o, NAME)
    if 'e' in what: ac.verify(NAME, OUT)
if __name__ == '__main__': A = sys.argv[sys.argv.index('--')+1:]; run(A[0], A[1:])
