"""The Oni, a samurai of the far future: movement, cloth, checks, export, portrait.   blender -b -P oni.py -- <steps> [clips]
steps: a = every clip, checked   e = export (all clips)   p = portrait   d = stand-in body instead of Hunter_Oni_mesh   r = the real parts from zealot-hd, thinned out   x = where they cut each other (with r)   f = front picture of the stance   s = contact sheets of the named clips
The sword is aimed first (fist, direction, edge); the hands are then closed round their hilts by IK, so no grip ever opens. The left hand rests on the second sword unless a clip needs it.
Everything that hangs (cape, tassels, skirt, shoulder plates) is simulated once per clip with the body as obstacle: weight, lag and follow-through come out by themselves."""
import sys, os; A_ = os.path.abspath(__file__).replace(chr(92), '/').split('/ArtSource/')[0]; sys.path[:0] = [A_+'/ArtSource/art-common', A_+'/ArtSource/art-units']; sys.dont_write_bytecode = True
import bpy, ac, numpy as np
from math import *
from mathutils import Vector, Matrix, Quaternion
NAME = 'Hunter_Oni'; OUT = os.environ.get('ONI_OUT', A_+'/deliver'); SC = os.environ.get('ONI_SHEETS', A_+'/ArtSource/zealot-hd/out/anim/')
import oni_rig; from oni_rig import HIP, KNEE, ANK, BALL, SHO, ELB, WRI, HANDT, HEAD, KUS, CAPE, ring as _ring; BONES = oni_rig.bones()
HT = Vector(HANDT); W0, E0 = Vector(WRI), Vector(ELB); up = Vector((0, 0, 1)); I3 = Matrix.Identity(3)
FO = Vector(ANK)-Vector(BALL)

# ------------------------------------------------------------------ body
def add(a, b): return tuple(x+y for x, y in zip(a, b))
def clamp(x, a, b): return max(a, min(b, x))
def sl(a, p): return sin(a-p)+sin(p)                           # a lagging breath that is 0 at the start of the loop
def ease(x): x = clamp(x, 0., 1.); return x*x*x*(x*(6*x-15)+10)
def axes(a, b): a = a.normalized(); b = (b-a*b.dot(a)).normalized(); return Matrix((a, b, a.cross(b))).transposed()
def sp(f, *keys):
    """smooth curve through keys (frame, value | tuple [, 'h']); 'h' = he comes to rest there, both neighbours of a held value rest as well"""
    T = [k[0] for k in keys]; V = [np.atleast_1d(np.array(k[1], float)) for k in keys]; n = len(keys)
    def m(i):
        if i in (0, n-1) or len(keys[i]) > 2: return V[0]*0
        a, b = (V[i]-V[i-1])/(T[i]-T[i-1]), (V[i+1]-V[i])/(T[i+1]-T[i]); h0, h1 = T[i]-T[i-1], T[i+1]-T[i]
        return V[0]*0 if not np.any(a) or not np.any(b) else (a*h1+b*h0)/(h0+h1)
    f = clamp(f, T[0], T[-1]); i = max(j for j in range(n-1) if T[j] <= f+1e-9); h = T[i+1]-T[i]; u = (f-T[i])/h
    r = (2*u**3-3*u*u+1)*V[i]+(u**3-2*u*u+u)*h*m(i)+(3*u*u-2*u**3)*V[i+1]+(u**3-u*u)*h*m(i+1); return float(r[0]) if len(r) == 1 else tuple(r)
def foot(P, s, ball, pitch=0, yaw=0, knee=None, toe=None):
    """plant the ball of the foot (x outward); pitch > 0 lifts the heel, the toes stay flat near the ground; the knee looks where the toes look"""
    sx = 1 if s == 'L' else -1; q = ac.Euler([radians(pitch), 0, radians(yaw*sx)], 'XYZ').to_matrix(); a = Vector((ball[0]*sx, ball[1], ball[2]+BALL[2]))+q@Vector((FO.x*sx, FO.y, FO.z)); k = knee or (tan(radians(clamp(yaw, 0, 55)*.8)), -1, 0)
    P.ik('Thigh_'+s, 'Shin_'+s, 'Foot_'+s, a, (k[0]*sx, k[1], k[2]), (pitch, 0, yaw*sx)); g = max(0, 1-ball[2]*2.2); P.rot('Toe_'+s, -pitch*g+(toe or 0))
CHIN = 11                                                              # the chin comes up this far, so the slit burns free under the brim
def torso(P, hip, pitch, yaw, roll=(0, 0, 0), look=(0, 0), tilt=0, neck=.5):
    """hip offset, then (hips, spine, chest) pitch and yaw; the head keeps its own direction in the world"""
    P.loc('Hips', *hip); [P.rot(b, pitch[i], roll[i], yaw[i]) for i, b in enumerate(('Hips', 'Spine', 'Chest'))]; w = sum(yaw); lean = sum(pitch); P.rot('Neck', -lean*neck*.55, 0, (look[1]-w)*.45); P.aim('Head', (look[0]-CHIN, tilt, look[1])); P.say = (0., 0., 0.)
def bend(p, y, k=(.36, .32, .32), j=(.34, .30, .36)): return tuple(p*x for x in k), tuple(y*x for x in j)
# The arms. A clip gives the path of the fists; where the elbow stands (phi: 0 = down and back, 90 = outwards) and how far the fist is rolled round its bar (rho) is found for the
# whole clip at once: the smoothest way through all frames that keeps wrist, forearm twist and elbow comfortable. So nothing can flip from one frame to the next.
N0, A0 = Vector((0, -1, -1)).normalized(), Vector((0, 1, -1)).normalized(); LU, LF = (E0-Vector(SHO)).length, (W0-E0).length; SLIP = 16
EREST = {'R': Vector((0, 0, -1)), 'L': Vector((0, 0, -1))}
def follow(P, s, C):
    """the shoulder follows a far reach"""
    sx = 1 if s == 'L' else -1; m = lambda v: Vector((v[0]*sx, v[1], v[2])); S = P.world('Shoulder_'+s)[0]; H = P.world('UpperArm_'+s)[1]; x = ((C-H).length-.06)/(LU+LF); c = (S@m(Vector(SHO)-Vector((.10, .01, 1.71)))).normalized(); v = (C-H).normalized(); an = radians(24*ease((x-.68)/.36)); ax = c.cross(v)
    if ax.length > 1e-4 and an > 0: P.q['Shoulder_'+s] = P.world('Chest')[0].transposed()@Matrix.Rotation(an, 3, ax.normalized())@S
def grip(d, e, rho): """orientation of a fist whose bar points along d, its knuckle side towards e, rolled by rho"""; return Matrix.Rotation(radians(rho), 3, d)@axes(d, e)@axes(Vector((0, -1, 0)), Vector((0, 0, -1))).transposed()
def base(D, sx, u): R = (D@N0).rotation_difference(u).to_matrix(); return R@(D@A0), R@(D@Vector((sx, 0, 0)))
def hand(P, s, C, d, e, pref):
    sx = 1 if s == 'L' else -1; C = Vector(C); d = Vector(d).normalized(); e = Vector(e) if e is not None else Vector((1, 0, 0)); follow(P, s, C); D = P.world('Chest')[0]; H = P.world('UpperArm_'+s)[1]
    k = getattr(P, 'clip', None)
    if k is None or k.arms is None:
        if k is not None: k.probe.append((s, np.array(C), np.array(d), np.array(e), npm(D), np.array(H), pref))
        phi, rho = 45., 0.
    else: phi, rho = k.arms[s](P.fr)
    m = lambda v: Vector((v[0]*sx, v[1], v[2])); o0 = m(W0-HT); fa = m(W0-E0).normalized(); G = grip(d, e, rho); sl = 0.
    for _ in range(4):
        Q = G; W = C+Q@o0
        if sl:                                                    # a wrist that would have to bend far lets the bar lie a little askew in the palm
            Q = Matrix.Rotation(radians(sl), 3, sax)@G; W = C+Q@o0
        u = (W-H).normalized(); a, b = base(D, sx, u); pl = a*cos(radians(phi))+b*sin(radians(phi)); P.ik('UpperArm_'+s, 'Forearm_'+s, 'Hand_'+s, W, pl, None, (sx*.45, .90, 0)); f_ = P.world('Forearm_'+s)[0]@fa; g_ = G@fa; an = degrees(g_.angle(f_)); ax = g_.cross(f_)
        if ax.length < 1e-3: break
        sax = ax.normalized(); sl = SLIP*tanh(max(0, an-12)/45)
    P.q['Hand_'+s] = P.world('Forearm_'+s)[0].transposed()@Q; return Q
def solve_arm(rec, s, loop, first=None, last=None):
    """rec: one entry per frame. Returns phi and rho per frame (Viterbi over a grid, then smoothed)"""
    sx = 1. if s == 'L' else -1.; PH = np.arange(-60, 170, 5.); free = s == 'L'; RH = np.arange(-180, 180, 10.) if free else np.arange(-70, 75, 10.); m = np.array([sx, 1, 1]); o0 = np.array(W0-HT)*m; fa = np.array((W0-E0).normalized())*m; ua = np.array((E0-Vector(SHO)).normalized())*m; cost = []
    ru = np.array(W0-Vector(SHO))*m; n0r = np.cross(ru, (sx*.45, .90, 0)); F0 = frame3(fa, n0r); ip, ir = np.meshgrid(np.arange(len(PH)), np.arange(len(RH)), indexing='ij')
    for _, C, d, e, D, H, pref in rec:
        Q = np.array([npm(grip(Vector(d), Vector(e), r_)) for r_ in RH]); W = C+Q@o0; v = W-H; L = np.linalg.norm(v, axis=1); u = v/L[:, None]; L2 = np.clip(L, abs(LU-LF)+1e-4, (LU+LF)*.9995); x = (LU**2-LF**2+L2**2)/(2*L2); h = np.sqrt(np.maximum(LU**2-x**2, 0)); AB = [base(Matrix(D.tolist()), sx, Vector(q)) for q in u]; A, B = np.array([npm(a) for a, _ in AB]), np.array([npm(b) for _, b in AB])
        pl = np.cos(np.radians(PH))[:, None, None]*A[None]+np.sin(np.radians(PH))[:, None, None]*B[None]; E = H+u[None]*x[None, :, None]+pl*h[None, :, None]; W2 = H+u*L2[:, None]; f_ = (W2[None]-E)/LF; hd_ = (Q@fa)[None]; bend_ = np.degrees(np.arccos(np.clip((f_*hd_).sum(2), -1, 1)))
        n1 = np.cross(np.broadcast_to(u[None], pl.shape), pl); n1 /= np.linalg.norm(n1, axis=2, keepdims=True); hand0 = np.einsum('rij,j->ri', Q, np.cross(fa, n0r)/np.linalg.norm(np.cross(fa, n0r)))            # twist: how the hand's side axis lies against the hinge of the elbow, seen along the forearm
        t = hand0[None]-f_*(hand0[None]*f_).sum(2, keepdims=True); c = np.cross(f_, n1); tw = np.degrees(np.arctan2((np.cross(np.broadcast_to(c, t.shape), t)*f_).sum(2), (c*t).sum(2)))
        El = (E-H)@D; Dc = D.T; mid = [(E*(1-q)+W2[None]*q) for q in (0, .35, .7)]; pen = 0
        for q in mid: w = (q-H)@D; w[..., 0] = w[..., 0]*sx+SHO[0]; w[..., 2] += SHO[2]; rad = np.sqrt((w[..., 0]/.27)**2+((w[..., 1]+.0)/.25)**2); pen = pen+np.where(w[..., 2] > 1.12, np.maximum(0, 1.10-rad), 0)**2*260
        g = (bend_/30)**2+(np.maximum(0, bend_-48)/4)**2+(np.maximum(0, np.abs(tw)-80)/14)**2+(tw/90)**2*.5+pen+((PH[:, None]-pref)/45)**2*(1.6+clamp((30-pref)/20, 0, 1)*60)+(np.maximum(0, L-(LU+LF)*.985)*200)[None]**2
        if not free: g = g+(RH[None]/28)**2+(np.maximum(0, np.abs(RH)-45)/6)[None]**2
        cost.append((g, tw))
    G = np.array([c[0] for c in cost]); T = np.array([c[1] for c in cost]); n = len(G); dr = np.abs(RH[:, None]-RH[None]); dr = np.minimum(dr, 360-dr) if free else dr; dp = np.abs(PH[:, None]-PH[None]); snap = lambda v, X: int(np.argmin(np.abs(((X-v+180) % 360)-180)))
    if loop: i = int(G.sum(0).argmin()); a, b = np.unravel_index(i, G[0].shape); return np.full(n, PH[a]), np.full(n, RH[b])
    if first: q = np.full_like(G[0], 1e9); q[snap(first[0], PH), snap(first[1], RH)] = 0; G[0] = q
    if last: q = np.full_like(G[0], 1e9); q[snap(last[0], PH), snap(last[1], RH)] = 0; G[-1] = q
    sh = G[0].shape; J = G[0].copy(); back = []
    for i in range(1, n):
        P1 = J[None]+(dp**2/170)[:, :, None]; a = P1.argmin(1); M = P1.min(1); P2 = M[:, None]+(dr**2/110)[None]; b = P2.argmin(2); J = P2.min(2)+G[i]; back.append((a, b))         # step in phi, then in rho
    i = int(J.argmin()); a, b = np.unravel_index(i, sh); path = [(a, b)]
    for A, Bk in reversed(back): b0 = Bk[a, b]; a0 = A[a, b0]; path.append((a0, b0)); a, b = a0, b0
    path = path[::-1]; phi = np.array([PH[a] for a, _ in path]); rho = np.degrees(np.unwrap(np.radians([RH[b] for _, b in path])))
    for q in (phi, rho):
        for _ in range(3): q[1:-1] = .25*q[:-2]+.5*q[1:-1]+.25*q[2:]
    return phi, rho
def track1(phi, rho, loop):
    n = len(phi)
    def at(f):
        out = []
        for q in (phi, rho):
            i = int(floor_(f)); u = f-i; g = (lambda j: q[j % n]) if loop else (lambda j: q[clamp(j, 0, n-1)]); p0, p1, p2, p3 = g(i-1), g(i), g(i+1), g(i+2); out.append(.5*(2*p1+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u**3))
        return out
    return at
from math import floor as floor_
def frame3(d, l): d = np.asarray(d)/np.linalg.norm(d); l = l-d*(l@d); l = l/max(np.linalg.norm(l), 1e-6); return np.stack([d, l, np.cross(d, l)], 1)
def npm(M): return np.array(M)
SA, SB = Vector(oni_rig.SAYA[0]), Vector(oni_rig.SAYA[1]); SU = (SA-SB).normalized(); SG = SA-SU*.155     # where the left fist holds the second sword
def on_saya(P): D, h = P.world('Saya'); r = Vector(BONES['Saya'][0]); return h+D@(SG-r), D@SU
def mixgrip(a, b, w): d = Vector(a[1]).lerp(Vector(b[1]), w); return Vector(a[0]).lerp(Vector(b[0]), w), d.normalized()
PR, PL = 40, 40                                                    # where the elbows like to stand
SAF = (-9.3, 0, .012, -.010, .032)                                                 # what a raised left thigh does to it, per 30 degrees: roll, turn, x, y, z
def flexed(P): D = P.world('Hips')[0].transposed()@P.world('Thigh_L')[0]@Vector((0, 0, -1)); a = max(0., degrees(atan2(-D.y, max(-D.z, .2)))-18)/20; return 1.7*tanh(a/1.7)
def sword(P, G, d, e, left=None, pr=PR, pl=PL):
    """right fist at G, blade along d, edge towards e. left = (point, direction) of the left fist, otherwise it lies on the second sword"""
    d = Vector(d).normalized(); e = Vector(e); getattr(P, 'say', None) and saya(P, *P.say); hand(P, 'R', G, d, e, pr); q = left or on_saya(P); hand(P, 'L', q[0], q[1], None, pl); P.q['Hilt_R'] = P.world('Hand_R')[0].transposed()@grip(d, e, 0)
def cut(P, f, keys, left=None, pr=PR, pl=PL):
    """keys (frame, fist, direction, edge [, 'h'])"""
    v = sp(f, *[(k[0], (*k[1], *Vector(k[2]).normalized(), *Vector(k[3]).normalized()), *k[4:]) for k in keys]); sword(P, v[:3], v[3:6], v[6:9], left, pr, pl)
SAY, SAZ, SAL = -7, 0, (.022, -.022, 0)                                                          # the second sword stands off, so the skirt does not hide it
def saya(P, x=0., y=0., z=0.): 
    """where the second sword hangs; call it after the legs (sword() does it too) """
    k = flexed(P); P.say = (x, y, z); P.rot('Saya', x, y+SAY+SAF[0]*k, z+SAZ+SAF[1]*k); P.loc('Saya', *(a+b*k for a, b in zip(SAL, SAF[2:])))
def saya_up(P, z0=.045):
    """the end of the second sword lies on the ground, never in it"""
    D, h = P.world('Saya'); v = D@(SB-Vector(BONES['Saya'][0])); l = v.length
    if h.z+v.z >= z0: return
    w = Vector((v.x, v.y, 0)).normalized(); dz = clamp(z0-h.z, -l, l); w = w*sqrt(l*l-dz*dz)+Vector((0, 0, dz)); P.q['Saya'] = P.world(P.b['Saya'].parent.name)[0].transposed()@v.rotation_difference(w).to_matrix()@D
def core(P, v): P.scale('Core', v)
def blades(P, r): P.scale('Blade_R', (1.05 if r > 1 else max(r, .10), r, 1.05 if r > 1 else max(r, .10)))
def knees(P, D, h):
    """trousers: tied to the thigh above and to the shin below, they stretch over a bent knee"""
    for s, sx in (('L', 1), ('R', -1)):
        T, th = P.world('Thigh_'+s); S, K = P.world('Shin_'+s)
        for c in 'FOBI':
            b = f'Hak{c}_{s}'; B = P.b[b]; a = B.head_local; t = B.tail_local; p = th+T@(a-P.h['Thigh_'+s]); q = K+S@(t-P.h['Shin_'+s]); q = q+(p-q)*.04
            if c == 'F': n = (T@Vector((0, -1, 0))+S@Vector((0, -1, 0))).normalized(); w = ease(((T@up).angle(S@up)-.3)/1.2); q += n*.03*w; P.loc(b, *(T.transposed()@(n*.05*w))); p += n*.05*w
            if c == 'I': P.loc(b, -.012*sx, 0, 0); p += T@Vector((-.012*sx, 0, 0)); q += T@Vector((-.012*sx, 0, 0))
            v = q-p; bn = degrees((T@up).angle(S@up)); w = ease((bn-60)/55) if c in 'OI' else ease((bn-10)/34) if c == 'B' else 0; h_ = (T@(t-a)).normalized().lerp((S@(t-a)).normalized(), .45).normalized()*(t-a).length*.8; r = v.lerp(h_, w); v = r; P.q[b] = T.transposed()@((T@(t-a)).rotation_difference(r).to_matrix()@T); P.s[b] = (1, clamp(v.length/(t-a).length, .55, 1.7), 1)

# ------------------------------------------------------------------ cloth
CZ = [.40, .45, .50, .54, .58, .62, .68, .72, .78, .85, .92, 1.0, 1.12]; CR = [[0.1, 0.101, 0.102, 0.102, 0.103, 0.103, 0.12, 0.118, 0.116, 0.114, 0.092, 0.089, 0.085], [0.1, 0.104, 0.108, 0.112, 0.114, 0.115, 0.118, 0.118, 0.116, 0.112, 0.109, 0.106, 0.101], [0.1, 0.112, 0.125, 0.134, 0.135, 0.134, 0.151, 0.15, 0.149, 0.149, 0.128, 0.127, 0.125], [0.1, 0.107, 0.115, 0.123, 0.127, 0.13, 0.136, 0.137, 0.135, 0.133, 0.131, 0.13, 0.125]]    # width of a trouser leg: outside, inside, front, back
SKZ = [.83, .86, .90, .97, 1.08, 1.15]; SKX = [.240, .237, .233, .224, .208, .196]; SKY = [.237, .233, .227, .215, .192, .174]
def lerp(z, X, Y):
    z = clamp(z, X[0], X[-1]); i = next(i for i in range(1, len(X)) if z <= X[i]); return Y[i-1]+(Y[i]-Y[i-1])*(z-X[i-1])/(X[i]-X[i-1])
SOFT = .90                                                             # the wool gives way a little under the plates
def inside(q):
    """is a point (rest frame of the left leg) inside the trouser leg?"""
    if not .44 < q.z < 1.06: return False
    x, y = q.x-lerp(q.z, [.5, .7, 1.12], [.140, .140, .105]), q.y-lerp(q.z, [.5, .7, 1.12], [-.012, -.020, .002]); rx, ry = SOFT*lerp(q.z, CZ, CR[0 if x > 0 else 1]), SOFT*lerp(q.z, CZ, CR[2 if y < 0 else 3]); return abs(x/rx)**2.2+abs(y/ry)**2.2 < 1
PN = [(c, s) for c in KUS for s in (('_L', '_R') if c not in 'FB' else ('',))]
def _pan():
    out = []
    for c, s in PN:
        phi = KUS[c]; sx = -1 if s == '_R' else 1; n = Vector((sin(radians(phi))*sx, -cos(radians(phi)), 0)); p0 = Vector(_ring(phi, 1.150, (.190, .160))); p0.x *= sx; pts = []
        for dp in (-16, -8, 0, 8, 16):
            for z in (.835, .860, .900, .950): e = radians(phi+dp); pts.append(Vector((sin(e)*lerp(z, SKZ, SKX)*sx, .006-cos(e)*lerp(z, SKZ, SKY), z)))
        out.append((n, Vector((0, 0, -1)).cross(n), p0, pts))
    return out
PAN = _pan()
def panel(i, legs):
    """smallest swing of a skirt panel at which nothing of it lies inside a trouser leg. legs = (side, thigh rotation in the frame of the hips)"""
    n, k, p0, pts = PAN[i]
    def hit(a):
        R = Matrix.Rotation(radians(a), 3, k)
        for p in pts:
            w = p0+R@(p-p0)
            for s, Dt in legs:
                h = Vector((HIP[0]*s, HIP[1], HIP[2])); q = h+Dt@(w-h); q.x *= s
                if inside(q): return True
        return False
    a = -4.
    while hit(a) and a < 104: a += 6
    if a > -4:
        lo, hi = a-6, a
        for _ in range(7): m = (lo+hi)/2; lo, hi = (m, hi) if hit(m) else (lo, m)
        a = hi
    c, k = (45, .55) if PN[i][0] == 'S' else (64, .75); return a if a < c else c+(a-c)*k       # the side plates of a leg swung far forward slide past it
CH = 'ABCD'; RX = np.array([CAPE[c] for c in CH], float); RD = RX[:, 1:]-RX[:, :-1]; RL = np.linalg.norm(RD, axis=2); RU = RD/RL[..., None]; ROOT = ['Shoulder_L' if c in 'AB' else 'Chest' for c in CH]
TT = np.array([4., 3., 2., 1.])[None, :, None]*RU; FREST = TT-np.concatenate([TT[:, 1:], np.zeros((4, 1, 3))], 1)       # the pull that keeps the cape in its modelled, flaring shape
LAT = np.linalg.norm(RX[1:, 1:]-RX[:-1, 1:], axis=2)
def _samples():
    M = []; big = []; first = []                                              # particles, middles of the pieces, middles between two chains: all of them stay outside the body
    ix = lambda c, j: c*5+j
    def row(*q): r = np.zeros(20); [r.__setitem__(ix(c, j), w) for c, j, w in q]; M.append(r); big.append(q[0][0] <= 1); first.append(1. if all(c == 0 for c, _, _ in q) else .5 if q[0][0] == 0 else 0.)
    for c in range(4):
        for j in range(1, 5): row((c, j, 1.)); row((c, j, .5), (c, j-1, .5)) if j > 1 else None
        for j in range(1, 5): row((c, j, .5), (c+1, j, .5)) if c < 3 else None
        for j in range(2, 5): row((c, j, .25), (c+1, j, .25), (c, j-1, .25), (c+1, j-1, .25)) if c < 3 else None
    return np.array(M), np.array(big), np.array(first)[:, None]
SM, SBIG, SFIRST = _samples(); SW = (SM > 0)/np.maximum((SM**2).sum(1, keepdims=True), 1e-9)*SM
def scan(P, full):
    """what the cloth needs to know of one body pose"""
    pt = lambda b, p: np.array(P.point(b, p)); DC, _ = P.world('Chest'); DH, hh = P.world('Hips'); v = DC@Vector((0, -1, 0)); w = DH@Vector((0, -1, 0)); v = v*.6+w*.4; yaw = atan2(v.x, -v.y) if Vector((v.x, v.y)).length > .2 else None
    caps = [(pt('UpperArm_L', (.292, .024, 1.605)), pt('UpperArm_L', ELB), .105, 1), (pt('Forearm_L', ELB), pt('Forearm_L', WRI), .100, 1), (pt('Hand_L', WRI), pt('Hand_L', (HANDT[0], HANDT[1], HANDT[2]-.02)), .09, 0),
     (pt('Chest', (0, .01, 1.40)), pt('Chest', (0, .01, 1.62)), .19, 0), (pt('Hips', (0, .0, 1.10)), pt('Chest', (0, .01, 1.40)), .18, 0), (pt('Saya', SA.lerp(SB, .45)), pt('Saya', SB), .045, 0)]
    for s, sx in (('_L', 1), ('_R', -1)):
        m = lambda p: (p[0]*sx, p[1], p[2]); caps += [(pt('Thigh'+s, m((HIP[0]+.02, 0, 1.0))), pt('Thigh'+s, m(KNEE)), .150, 0), (pt('Shin'+s, m(KNEE)), pt('Shin'+s, m(ANK)), .13, 0), (pt('Foot'+s, m(ANK)), pt('Foot'+s, m(BALL)), .09, 0)]
    r = dict(pin=np.array([P.point(ROOT[i], CAPE[c][0]) for i, c in enumerate(CH)]), a=np.array([c[0] for c in caps]), b=np.array([c[1] for c in caps]), r=np.array([c[2] for c in caps]), out=np.array([c[3] for c in caps], bool), yaw=yaw, DC=npm(DC), DH=npm(DH), hh=np.array(hh), hc=np.array(P.world('Chest')[1]), skirt=None)
    r['tas'] = pt('Hips', BONES['Tassel1'][0]); r['bro'] = pt('Chest', BONES['Brooch1'][0]); r['side'] = np.array([DC@Vector((1., .05, .10)).normalized(), DC@Vector((.76, .60, .20)).normalized()]); r['lie'] = npm(DC)[2, 2] < .55
    S, sh = P.world('Shoulder_R'); T, th_ = P.world('UpperArm_R'); F_, fh = P.world('Forearm_R'); D, dh = P.world('Head'); r['sode_in'] = [npm(S), np.array(sh), npm(T), np.array(th_), npm(F_), np.array(fh), npm(D), np.array(dh), r['DC'], r['hc']]
    if full: L = [(1 if s == 'L' else -1, P.world('Thigh_'+s)[0].transposed()@DH) for s in 'LR']; r['kus'] = np.array([panel(i, [l for l in L if not PN[i][1] or (l[0] > 0) == (PN[i][1] == '_L')]) for i in range(8)])
    return r
SUB = 4; DT = 1/(ac.FPS*SUB)
# The big shoulder plate. It hangs from the shoulder, so it follows the upper arm (outwards most, forwards less) and is pushed on until it lies free over arm and elbow; its lower half
# hangs a little more upright. Helmet and chest push back. All of it on sample points of its inner face, for a grid of angles; the answer is the weighted mean, so it never jumps.
def _sode_rest():
    B, D = np.array((-.314, .012, 1.830)), np.array((-.140, 0, -.312)); D /= np.linalg.norm(D); N = np.array((D[2], 0, -D[0])); A, T = [q.ravel() for q in np.meshgrid(np.linspace(-1, 1, 7), (0., .07, .125, .13, .22, .315))]; k = T/.318; f = A*radians(85)*(.86+.14*np.clip(T/.16, 0, 1))-radians(11); c = np.cos(f)
    return B+D*T[:, None]+N*((.150+.034*k)*(np.sign(c)*np.abs(c)**.90-1)+.050*np.sin(k*pi/2*1.10)+.010*k*k-.0145)[:, None]+np.array((0, 1, 0))*((.158+.014*k)*np.sin(f))[:, None], T > .127
SOP, SOL = _sode_rest(); _g = [q.ravel() for q in np.meshgrid(np.arange(-12, 80, 6.), np.arange(-36, 73, 9.), np.arange(-32, 13, 5.5), indexing='ij')]; SOG = np.stack(_g, 1)
def _rx(a): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); o = 0*c; return np.stack([o+1, o, o, o, c, -s, o, s, c], -1).reshape(*np.shape(a), 3, 3)
def _ry(a): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); o = 0*c; return np.stack([c, o, s, o, o+1, o, -s, o, c], -1).reshape(*np.shape(a), 3, 3)
def sode_rot(q): return _ry(q[..., 0])@_rx(-q[..., 1]), _ry(q[..., 2])@_rx(-q[..., 3])       # plate, lower half
def _sode_pts(q): R, L = sode_rot(q); a, b = np.array(BONES['Sode_R'][0]), np.array(BONES['SodeLow_R'][0]); p = np.where(SOL[:, None], (SOP-b)@np.swapaxes(L, -1, -2)+b, SOP); return (p-a)@np.swapaxes(R, -1, -2)+a
_SG = np.concatenate([SOG, (-.12*SOG[:, 1])[:, None]], 1); _SGP = _sode_pts(_SG)                                                    # points of every angle, in the frame of the shoulder
def sode_free(x, p):
    """how deep points (shoulder frame) lie in arm, helmet, chest: summed squares, and the deepest"""
    S, sh, T, th_, F_, fh, D, dh, C, ch = x; w = (p-P_SH)@S.T+sh; e0, e1, e2 = [np.array((-q[0], *q[1:])) for q in (SHO, ELB, WRI)]; a, b = th_, T@(e1-e0)+th_; c = F_@(e2-e1)+fh; t = 0; m = 0
    for a_, b_, r0, r1 in ((a, b, .078, .086), (b, c, .088, .062)): d = b_-a_; k = np.clip(((w-a_)@d)/(d@d), 0, 1); g = np.maximum(r0+(r1-r0)*k-np.linalg.norm(w-a_-k[..., None]*d, axis=-1), 0); t = t+(g*g).sum(-1); m = np.maximum(m, g.max(-1))
    h = (w-dh)@D+np.array(HEAD); rr = np.hypot(h[..., 0], h[..., 1]+.0); lim = np.interp(h[..., 2], [1.74, 1.80, 1.86, 1.95, 2.02, 2.06], [.20, .305, .325, .27, .19, 0]); g = np.where((h[..., 2] > 1.74) & (h[..., 2] < 2.06), np.maximum(lim-rr, 0), 0); t = t+(g*g).sum(-1); m = np.maximum(m, g.max(-1))
    h = (w-ch)@C+np.array(BONES['Chest'][0]); g = np.where(h[..., 2] < 1.70, np.maximum(1-np.sqrt((h[..., 0]/.225)**2+(h[..., 1]/.175)**2), 0)*.18, 0); return t+(g*g).sum(-1), np.maximum(m, g.max(-1))
P_SH = np.array(BONES['Shoulder_L'][0])*(-1, 1, 1)
def sode(x):
    u0 = np.array(ELB)*(-1, 1, 1)-np.array(SHO)*(-1, 1, 1); u = x[0].T@(x[2]@u0); u0, u = [q/np.linalg.norm(q) for q in (u0, u)]; fo = degrees(atan2(-u[1], max(-u[2], .25))-atan2(-u0[1], -u0[2])); ou = degrees(asin(clamp(-u[0], -1, 1))-asin(-u0[0])) if u[2] < 0 else 90.
    po, pf = clamp(ou*.62, -4, 70), clamp(fo*.45, -20, 55); c = ((_SG[:, 0]-po)/16)**2+((_SG[:, 1]-pf)/20)**2+((_SG[:, 2]+.22*max(0, po))/11)**2+sode_free(x, _SGP)[0]*52000; w = np.exp(-(c-c.min())/1.1); return (_SG*w[:, None]).sum(0)/w.sum()
class Cloth:
    """simulated state of a clip at every whole frame"""
    def __init__(s, T, N, loop, air, drag, hang, start=None, grav=None, warm=24):
        n = N*SUB; X = None; s.fl = .03; s.hang = hang; m = len(T); s.T = T; s.N = N; s.grav = grav or (lambda f: 1.); kus = np.array([T[i*SUB % m if loop else i*SUB]['kus'] for i in range(N+1)]); yaw = 0.
        for q in T:
            if q['yaw'] is None: q['yaw'] = yaw
            yaw = q['yaw']
        if loop: ac_ = lambda k: (T[(k+3) % m]['hh']-2*T[k % m]['hh']+T[(k-3) % m]['hh'])/(3*DT)**2
        else: ac_ = lambda k: (T[min(k+3, m-1)]['hh']-2*T[min(max(k, 0), m-1)]['hh']+T[max(k-3, 0)]['hh'])/(3*DT)**2 if 3 <= k < m-3 else np.zeros(3)
        q = T[0]; Y = s.rz(q['yaw']); n_ = range(0, len(T), 2); so_ = [sode(T[i]['sode_in']) for i in n_]
        for i, z in enumerate(T): j = i//2; z['sode'] = so_[j] if i % 2 == 0 else (so_[j]+so_[(j+1) % len(so_) if loop else min(j+1, len(so_)-1)])/2
        s.X = q['pin'][:, None]+(RX-RX[:, :1])@Y.T; s.th = kus[0].copy(); s.w = np.zeros(8); s.tp = np.array([q['tas'], q['tas']+(0, 0, -.117), q['tas']+(0, 0, -.252)]); s.bp = np.array([q['bro'], q['bro']+(0, 0, -.19)]); s.so = q['sode'].copy(); s.sv = np.zeros(4)
        if start is not None: s.X, s.th, s.tp, s.bp, s.so = [x.copy() for x in start]
        s.Xo, s.to, s.bo = s.X.copy(), s.tp.copy(), s.bp.copy(); s.rec = []
        def run(k, keep):
            i = k % m if loop else clamp(k, 0, m-1); f = i/SUB; j = int(f); u = f-j; j2 = (j+1) % N if loop else min(j+1, N); s.step(T[i], kus[j % N if loop else j]*(1-u)+kus[j2]*u, np.clip(ac_(k), -22, 22), f, air, drag, hang(f))
        if loop:
            cyc = max(2, ceil(90/N)+1); avg = 1 if N > 60 else 6; [run(k, 0) for k in range(-warm*SUB, (cyc-1)*n)]; R = []
            for k in range((cyc-1)*n, (cyc-1+avg)*n+1):
                if k % SUB == 0: R.append(s.state())
                run(k, 1)
            s.rec = [tuple(sum(R[f+N*c][i] for c in range(avg))/avg for i in range(5)) for f in range(N+1)]      # short loops: the mean of several rounds
            a, b = s.rec[0], s.rec[N]; s.seam = max(float(np.abs(x-y).max()) for x, y in zip(a[:1]+a[2:4], b[:1]+b[2:4]))
            for f in range(N+1): s.rec[f] = tuple(x+(p-q_)*ease(f/N) for x, p, q_ in zip(s.rec[f], a, b))
            if N > 60: s.quiet()
        else:
            if start is None: [s.step(T[0], kus[0], np.zeros(3), 0, air, drag, hang(0)) for _ in range(40*SUB)]
            for k in range(n+1):
                if k % SUB == 0: s.rec.append(s.state())
                run(k, 1)
    def quiet(s, keep=2):
        """a man who stands still has a still cloak: the solver may hop between two folds that are equally good. Only the slowest swings of the round stay."""
        out = []
        for i in range(5):
            A = np.array([r[i] for r in s.rec[:s.N]], float); F = np.fft.rfft(A, axis=0); F[keep+1:] = 0; F[1:] *= .7; B = np.fft.irfft(F, s.N, axis=0); out.append(np.concatenate([B, B[:1]]))
        s.rec = [tuple(o[f].copy() for o in out) for f in range(s.N+1)]
    def soften(s):
        """single hard flicks of the cape in a move are rounded off, first and last frame stay"""
        A = np.array([r[0] for r in s.rec])
        for _ in range(3): A[1:-1] = (A[:-2]+2*A[1:-1]+A[2:])/4
        s.rec = [(A[f], *r[1:]) for f, r in enumerate(s.rec)]
    def state(s): return s.X.copy(), s.th.copy(), s.tp.copy(), s.bp.copy(), s.so.copy()
    @staticmethod
    def rz(a): c, d = cos(a), sin(a); return np.array([[c, -d, 0], [d, c, 0], [0, 0, 1.]])
    def settle(s, goal, frames):
        """the last frames glide into the pose the next clip starts with"""
        for i in range(frames): f = s.N-i; w = ease(1-i/frames); s.rec[f] = tuple(x+(g-x)*w for x, g in zip(s.rec[f], goal))
    def step(s, q, kmin, acc, f, air, drag, hang):
        s.calm = getattr(s, 'calm', 0.); s.calm += ((1. if q['lie'] and f > 47 else 0.)-s.calm)*.06; s.fl += ((.11 if q['lie'] or q['hh'][2] < .80 else .03)-s.fl)*.05; Y = s.rz(q['yaw']); a = np.array(air(f, None), float); X, Xo = s.X, s.Xo; v = (X-Xo)/DT; v[:, 0] = 0
        sp_ = np.linalg.norm(v, axis=2, keepdims=True); v *= np.minimum(1, 9/np.maximum(sp_, 1e-6))
        fl = np.array([[air(f, (c, j)) for j in range(5)] for c in range(4)]) if len(a) == 3 else 0
        F = np.zeros_like(X); F[:, 1:] = (FREST@Y.T*hang+np.array([0, 0, -1.])*(1-hang))*9.81*1.15*s.grav(f); F += drag*(a+fl-v)
        dp = (q['pin']-X[:, 0])[:, None]*.50*np.array([1., .85, .65, .45, .3])[None, :, None]; N = X+dp+v*DT*.982+F*DT*DT; X = X+dp; N[:, 0] = q['pin']; s.solve(N, q); s.Xo = X.copy(); s.X = N
        g = N[..., 2] < .045; s.Xo[g] += (N[g]-s.Xo[g])*.35; s.Xo += (N-s.Xo)*(.30*s.calm)                                                # friction of the ground
        for p, o, ln, inv, key in ((s.tp, s.to, (.1168, .1352), 1, 'tas'), (s.bp, s.bo, (.1906,), 1, 'bro')):
            v = (p-o)/DT; dp = (q[key]-p[0])*.7; p += dp; o[:] = p; p += v*DT*.955+(np.array([0, 0, -13.])+2.4*(a-v))*DT*DT; p[0] = q[key]
            D, h, r0, lim = (q['DH'], q['hh'], Vector((0, 0, 1.08)), None) if key == 'tas' else (q['DC'], q['hc'], Vector((0, 0, 1.34)), None); r0 = np.array(r0)
            for _ in range(4):
                for j in range(1, len(p)):
                    d = p[j]-p[j-1]; p[j] = p[j-1]+d/max(np.linalg.norm(d), 1e-6)*ln[j-1]; w = r0+D.T@(p[j]-h)
                    if key == 'tas': th = radians(s.th[0]); zr = -(w[2]-1.150); yl = -.159-zr*tan(th+.30)-.045                 # never through the front plate of the skirt
                    else: yl = -.212
                    if w[1] > yl: w[1] = yl; p[j] = h+D@(w-r0)
                    p[j][2] = max(p[j][2], .03)
            for j in range(1, len(p)): d = p[j]-p[j-1]; p[j] = p[j-1]+d/max(np.linalg.norm(d), 1e-6)*ln[j-1]
        gv = q['DH'].T@(np.array([0, 0, -9.81])+1.2*a-.45*acc)/9.81; gv[2] = min(gv[2], -.25)
        for i in range(8):
            n = PAN[i][0]; tw = clamp(degrees(atan2(gv[0]*n.x+gv[1]*n.y, -gv[2])), -4, 60)*hang; s.w[i] += (150*(tw-s.th[i])-11*s.w[i])*DT; t = s.th[i]+s.w[i]*DT; lo = max(kmin[i], -4)
            if t < lo: s.w[i] = max(0, (lo-s.th[i])/DT*.35) if lo > s.th[i] else 0.; t = lo
            s.th[i] = t
        s.sv += (700*(q['sode']-s.so)-40*s.sv)*DT; s.so = s.so+s.sv*DT                              # a small lag, but never into the arm: what is too deep goes back towards the free place
        if sode_free(q['sode_in'], _sode_pts(s.so))[1] > sode_free(q['sode_in'], _sode_pts(q['sode']))[1]+.006: s.so = s.so+(q['sode']-s.so)*.45
    def solve(s, X, q):
        for it in range(14):
            for j in range(1, 5):
                d = X[:, j]-X[:, j-1]; L = np.linalg.norm(d, axis=1, keepdims=True); e = d/np.maximum(L, 1e-6)*(L-RL[:, j-1:j])
                if j == 1: X[:, 1] -= e
                else: X[:, j] -= e*.6; X[:, j-1] += e*.4
            for j in range(2, 5):                                 # no sharp folds along a chain
                d = X[:, j]-X[:, j-2]; L = np.linalg.norm(d, axis=1, keepdims=True); m = (RL[:, j-1]+RL[:, j-2])[:, None]*.88; e = d/np.maximum(L, 1e-6)*np.minimum(L-m, 0); X[:, j] -= e*.6
                if j > 2: X[:, j-2] += e*.4
            d = X[1:, 1:]-X[:-1, 1:]; L = np.linalg.norm(d, axis=2); e = (d/np.maximum(L, 1e-6)[..., None])*(L-np.clip(L, LAT*.86, LAT*1.12))[..., None]*.5; X[1:, 1:] -= e; X[:-1, 1:] += e
            if it % 2: s.collide(X, q)
        s.collide(X, q); [X.__setitem__((slice(None), j), X[:, j-1]+(X[:, j]-X[:, j-1])/np.maximum(np.linalg.norm(X[:, j]-X[:, j-1], axis=1, keepdims=True), 1e-6)*RL[:, j-1:j]) for j in range(1, 5)]
    def collide(s, X, q):
        p = SM@X.reshape(20, 3); ab = q['b']-q['a']; t = np.clip(((p[:, None]-q['a'])*ab).sum(2)/np.maximum((ab*ab).sum(1), 1e-9), 0, 1); d = p[:, None]-(q['a']+t[..., None]*ab); L = np.linalg.norm(d, axis=2); r = q['r'][None]; pen = r-L; pen[pen < 0] = 0
        n = d/np.maximum(L, 1e-6)[..., None]; b = np.outer(SBIG, q['out'] & (not q['lie']))
        sd = SFIRST*q['side'][0]+(1-SFIRST)*q['side'][1]; ax = ab/np.maximum(np.linalg.norm(ab, axis=1, keepdims=True), 1e-6); sk = sd[:, None]-ax[None]*(sd@ax.T)[..., None]; sk /= np.maximum(np.linalg.norm(sk, axis=2, keepdims=True), 1e-6); ds = (d*sk).sum(2); dt = np.sqrt(np.maximum(L*L-ds*ds, 0)); need = np.sqrt(np.maximum(r*r-dt*dt, 0))-ds
        need = np.where((b > 0) & (dt < r) & (ds > -.40), np.maximum(need, 0), 0); pen = np.where(b > 0, need, pen); n = np.where((b > 0)[..., None], sk, n); k = pen.argmax(1); i = np.arange(len(p)); mv = n[i, k]*pen[i, k][:, None]
        w = np.array(q['hh'])[2]; h = p-q['hh']; h = h@q['DH']; z = h[:, 2]+1.08; ok = (z > .80) & (z < 1.22); rx = np.interp(z, SKZ, SKX)+.035; ry = np.interp(z, SKZ, SKY)+.035; e = np.sqrt((h[:, 0]/rx)**2+((h[:, 1]-.006)/ry)**2); ok &= e < 1; e = np.maximum(e, .2); g = np.stack([h[:, 0]*(1/e-1), (h[:, 1]-.006)*(1/e-1), 0*e], 1)*ok[:, None]; g = g@q['DH'].T; mv = np.where(np.linalg.norm(g, axis=1, keepdims=True) > np.linalg.norm(mv, axis=1, keepdims=True), g, mv)
        low = s.fl-(p+mv)[:, 2]; mv[:, 2] += np.maximum(low, 0); c = (np.linalg.norm(mv, axis=1) > 1e-6).astype(float); D = SW.T@(mv); cnt = ((SW > 0).T@c); Y = X.reshape(20, 3); Y += D/np.maximum(cnt, 1)[:, None]; X[:, 0] = q['pin']; X[..., 2] = np.maximum(X[..., 2], s.fl-.01)
def wear(P, st):
    """puts the state of the cloth on the bones"""
    X, th, tp, bp, so = st; kD = {}
    for c in range(4):
        for j in range(4):
            lo_, hi_ = (0, 2) if c == 0 else (1, 3) if c == 3 else (c-1, c+1); wl = np.array([.45**(j-i) if i <= j else 0. for i in range(4)]); lat = lambda A: sum(w_*(A[hi_, i]+A[hi_, i+1]-A[lo_, i]-A[lo_, i+1]) for i, w_ in enumerate(wl)); D = frame3(X[c, j+1]-X[c, j], lat(X))@frame3(RX[c, j+1]-RX[c, j], lat(RX)).T; b = f'Cape{CH[c]}{j+1}'; P.q[b] = P.world(P.b[b].parent.name)[0].transposed()@Matrix(D.tolist())
    for p, names in ((tp, ('Tassel1', 'Tassel2')), (bp, ('Brooch1',))):
        for j, b in enumerate(names): B = P.b[b]; D = P.world(B.parent.name)[0]; v = D@(B.tail_local-B.head_local); P.q[b] = D.transposed()@v.rotation_difference(Vector(p[j+1]-p[j])).to_matrix()@D
    for i, (c, s) in enumerate(PN): k = PAN[i][1]; P.q[f'Kus{c}1{s}'] = Matrix.Rotation(radians(th[i]), 3, k); P.q[f'Kus{c}2{s}'] = Matrix.Rotation(radians(clamp(th[i]*.05, -2, 5)), 3, k)
    P.q['Sode_R'], P.q['SodeLow_R'] = [Matrix(R.tolist()) for R in sode_rot(np.asarray(so))]
def floor(P, z0=.035):
    """plates of the skirt lie down on the ground instead of sinking into it"""
    for b in ['Sode_R', 'SodeLow_R', 'Tassel1', 'Tassel2', 'Brooch1']+[f'Kus{c}{j}{s}' for c, s in PN for j in (1, 2)]:
        B = P.b[b]; D, h = P.world(b); v = D@(B.tail_local-B.head_local); l = v.length
        z1 = .12 if b[:3] == 'Kus' else .10 if b[:2] in ('Ta', 'Br') else z0
        if h.z+v.z >= z1: continue
        w = Vector((v.x, v.y, 0)); w = w.normalized() if w.length > .01 else Vector((0, 1, 0)); dz = clamp(z1-h.z, -l, l*.6); w = w*sqrt(max(0, l*l-dz*dz))+Vector((0, 0, dz)); P.q[b] = P.world(B.parent.name)[0].transposed()@v.rotation_difference(w).to_matrix()@D

# ------------------------------------------------------------------ the stance of the picture
HR, HL = ((.350, .040, 0), 28, (.42, -1, 0)), ((.255, -.170, 0), 12, (.18, -1, 0)); HHIP = (.004, .005, -.026)
H0 = ((-.430, -.120, .965), (-.27, -.60, -.75), (.30, .30, -1.))
PS = 2                                                             # elbow of the stance: close to the body, a little back
def stance(P, br=0., lag=0., sw=0., nod=0., turn=0.):
    torso(P, add(HHIP, (.006*sw, .0, .0035*br)), (1, -1.5-.5*br, -2.5-.9*br), (-2, 3.5+.3*sw, 6.5+.3*sw), (.25*sw, -.15*sw, -.2*sw), (15+nod+.4*lag, -2+turn), .5*sw+1.); foot(P, 'R', HR[0], 0, *HR[1:]); foot(P, 'L', HL[0], 0, *HL[1:])
def stalk(P, t, f):
    """menu and hangar: the picture, alive only by its breath and the slow wind"""
    a = 2*pi*t; stance(P, sin(2*a), sl(2*a, .9), sin(a), 0, 1.6*sl(a, .6)); sword(P, *H0, pr=PS, pl=32); core(P, 1+.12*sin(2*a)); blades(P, 1)
def hero(P): fn('Stalk')(P, 0., 0)
def show(P, t, f):
    """the player picks him: the blade rises in one arc and stands beside the mask, a dead stop, a short nod, one flick clears it, back into the stance"""
    r = sp(f, (0, 0), (5, 0), (24, 1, 'h'), (43, 1, 'h'), (52, 0, 'h'), (75, 0)); dip = sp(f, (0, 0), (7, 1), (20, 0, 'h'), (43, 0, 'h'), (49, .9), (63, 0), (75, 0)); nod = sp(f, (0, 0), (26, 0, 'h'), (33, 1), (41, .55, 'h'), (47, .5), (60, 0, 'h'), (75, 0)); y = sp(f, (0, 0), (7, -1.5), (24, 7, 'h'), (43, 7, 'h'), (51, -5), (64, 0), (75, 0))
    torso(P, add(HHIP, (.012*r, 0, -.020*dip+.006*r)), (1+1*dip, -1.5+1.5*dip-1.5*r, -2.5+2*dip-2*r), (-2, 3.5+y*.4, 6.5+y*.6), (0, 0, 0), (15-7*r+8*nod+2*dip, -2-2*r), 1.-2*nod); foot(P, 'R', HR[0], 0, *HR[1:]); foot(P, 'L', HL[0], 0, *HL[1:])
    cut(P, f, [(0, *H0), (5, add(H0[0], (.0, .012, -.012)), (-.25, -.76, -.60), H0[2]), (12, (-.520, -.330, 1.10), (-.30, -.95, -.08), (.10, .0, -1.)), (18, (-.455, -.390, 1.27), (-.22, -.62, .75), (-.30, -.70, -.62)), (24.5, (-.350, -.330, 1.335), (-.045, -.030, .998), (-.80, -.60, 0), 'h'), (42, (-.350, -.330, 1.335), (-.045, -.030, .998), (-.80, -.60, 0), 'h'),
     (46.5, (-.410, -.370, 1.30), (-.42, -.50, .75), (-.55, -.55, -.60)), (49.5, (-.535, -.330, 1.13), (-.72, -.67, -.05), (-.05, -.05, -1.)), (52.5, (-.560, -.200, 1.010), (-.52, -.63, -.58), (.10, .30, -1.)), (56, (-.550, -.175, .995), (-.45, -.68, -.58), (.15, .30, -1.)), (66, H0[0], (-.27, -.78, -.56), (.28, .30, -1.)), (75, *H0)], pr=sp(f, (0, PS), (16, 35, 'h'), (46, 35, 'h'), (62, PS, 'h'), (75, PS)), pl=32)
    core(P, 1+.5*sin(pi*clamp((f-14)/40, 0, 1))); blades(P, 1)

# ------------------------------------------------------------------ guard in the field: the same man, lower, the blade forward
FL, FR = ((.265, -.270, 0), 16), ((.320, .120, 0), 32); HP = (-.01, .010, -.110); PI, YA = 9, -12
G0 = ((-.455, -.330, .985), (-.34, -.90, -.22), (.65, .10, -.75))
def feet(P, dl=0, kl=1): foot(P, 'L', FL[0], 0, FL[1]); foot(P, 'R', FR[0], 0, FR[1])
def idle(P, t, f):
    """almost a statue: breath, one slow look to each side"""
    a = 2*pi*t; br = sin(2*a); lag = sl(2*a, .9); sw = sin(a); look = sp(t, (0, 0), (.12, 0, 'h'), (.30, -17, 'h'), (.42, -17, 'h'), (.66, 13, 'h'), (.80, 13, 'h'), (1, 0)); p, y = bend(PI-.9*br, YA+look*.06)
    torso(P, add(HP, (.008*sw, 0, .005*br)), p, y, (.3*sw, -.2*sw, -.2*sw), (7+.5*lag, look-3), 0.); feet(P); sword(P, add(G0[0], (.002*sw, 0, .006*lag)), add(G0[1], (0, 0, .010*lag)), G0[2]); core(P, 1+.08*br); blades(P, 1)
V_RUN = 4.1; N_RUN = 24; T_RUN = N_RUN/30; DUTY = .32
def move(P, t, f):
    """a low sprint: the left hand holds the second sword still, the long blade trails low on the right"""
    a = 2*pi*t; s = DUTY; v = V_RUN*T_RUN; y0 = -.500; mid = s/2+.01; c2 = cos(2*(a-2*pi*mid)); lat = cos(a-2*pi*mid); pump = cos(a+.25); pt = 34+1.6*sin(2*a-1.0)
    torso(P, (.018*lat, -.02, -.165-.030*c2), (pt*.46, pt*.28, pt*.26), (-8*pump, 2*pump-2, 6*pump-3), (-2.5*lat, 1.5*lat, 1.6*lat), (9+1.4*sin(2*a-1.5), 1.*pump), -.8*lat, .9)
    for sd, o in (('L', 0), ('R', .5)):
        p = (t+o) % 1
        if p <= s: u = p/s; y, z, q = y0+v*p, .014, -6+6*min(1, u*3)+58*max(0, (u-.36)/.64)**1.6
        else: y, z, q = ac.spline(p, [(s, (y0+v*s, .014, 58.)), (.43, (.80, .24, 96.)), (.56, (.50, .38, 90.)), (.71, (-.12, .27, 38.)), (.86, (-.60, .14, -6.)), (.95, (-.62, .06, -11.)), (1, (y0, .014, -6.))], tan={0: (v, 1.4, 290), 6: (v*.7, -1.0, 50)}); z = max(z, 0)
        foot(P, sd, (.110+.02*min(1, z*3), y, z), q, 4, (.14, -1, .10), toe=(-14*sin(pi*clamp((p-s)/(1-s), 0, 1)) if p > s else 0))
    saya(P, 7+2*sin(2*a-.7), 0, 0); sword(P, (-.480+.008*lat, .130+.045*pump, .900-.022*c2), (-.56, .80, -.17+.03*sin(2*a-.9)), (-.55, -.25, -.80), pr=45, pl=75); core(P, 1.10); blades(P, 1)
def attack(P, t, f):
    """one flat cut from right to left (frame 4), the wrist turns over, the way back cuts again (frame 10) and ends in the guard"""
    p = sp(f, (0, PI), (1.6, 11), (4, 19), (6.2, 17, 'h'), (7.6, 15), (10, 20), (13, 15), (20, PI)); y = sp(f, (0, YA), (1.6, -38, 'h'), (4, 14), (6.4, 34, 'h'), (7.6, 30), (10, -6), (12.6, -30, 'h'), (20, YA)); k = sp(f, (0, 0), (1.0, .08), (4, 1, 'h'), (12, 1, 'h'), (18.5, 0, 'h'), (20, 0)); h = sp(f, (0, 0), (1.6, -.025), (4, -.060), (7.2, -.035), (10, -.070), (13, -.045), (20, 0)); b = bend(p, y)
    torso(P, add(HP, (0, -.23*k, h)), *b, (0, sp(f, (0, 0), (1.6, -2), (4, 3), (10, -3), (20, 0)), 0), (7, y*.12-1.56), 0); u = sin(pi*clamp((f-.7)/3.3, 0, 1))+.8*sin(pi*clamp((f-12.5)/6, 0, 1))
    foot(P, 'L', (FL[0][0]-.03*k, FL[0][1]-.30*k, .055*u), 0, FL[1]); foot(P, 'R', FR[0], 26*k, FR[1]-4*k)
    cut(P, f, [(0, *G0), (1.8, (-.510, -.190, 1.100), (-.88, -.46, -.10), (.35, -.60, -.70)), (3.05, (-.385, -.520, 1.190), (-.70, -.71, -.01), (.65, -.65, -.2)), (4, (-.200, -.710, 1.225), (-.06, -.998, .00), (.99, -.08, -.1)), (4.9, (-.030, -.690, 1.240), (.68, -.73, .05), (.72, .68, -.05)), (6.2, (.075, -.630, 1.275), (.955, -.20, .20), (.15, .97, .10), 'h'), (7.6, (.035, -.640, 1.360), (.84, -.28, .46), (.10, -.20, -.95)), (8.9, (-.055, -.735, 1.300), (.52, -.80, .30), (-.30, -.20, -.90)), (10, (-.200, -.735, 1.150), (-.10, -.99, -.04), (-.42, .05, -.90)), (11.2, (-.380, -.580, 1.020), (-.72, -.62, -.32), (-.35, .25, -.88)), (13, (-.470, -.400, .980), (-.90, -.33, -.28), (.05, .15, -.98), 'h'), (20, *G0)], pr=sp(f, (0, PR), (5, PR), (7.6, 20, 'h'), (11, 20, 'h'), (15, PR, 'h'), (20, PR)))
    saya(P, 0, 0, 0); core(P, 1+.4*sin(pi*t)); blades(P, 1+.05*sin(pi*min(1, t*1.2)))
def attack2(P, t, f):
    """one heavy blow: the blade is thrown up beside the helmet and comes down with a long step (frame 4); it stops dead, low, and only then does he go back"""
    p = sp(f, (0, PI), (2.1, -2, 'h'), (4, 25), (5.4, 30, 'h'), (8.5, 29), (20, PI)); y = sp(f, (0, YA), (2.1, -24, 'h'), (4, -2), (5.4, 4, 'h'), (8.5, 3), (20, YA)); k = sp(f, (0, 0), (.8, .02), (3.9, 1, 'h'), (11.5, 1, 'h'), (18.3, 0, 'h'), (20, 0)); h = sp(f, (0, 0), (2.1, .055, 'h'), (4, -.085), (5.4, -.125, 'h'), (8.5, -.118), (20, 0)); b = bend(p, y)
    torso(P, add(HP, (0, -.29*k, h)), *b, (0, 0, 0), (7+sp(f, (0, 0), (2.1, -4), (5, 5), (20, 0)), y*.12-1.56), 0); u = sin(pi*clamp((f-.6)/3.2, 0, 1))+.8*sin(pi*clamp((f-11.8)/6.2, 0, 1))
    foot(P, 'L', (FL[0][0]-.03*k, FL[0][1]-.36*k, .085*u), 0, FL[1]); foot(P, 'R', FR[0], 32*k, FR[1]-4*k)
    cut(P, f, [(0, *G0), (1.05, (-.425, -.380, 1.260), (-.42, -.78, .46), (.35, -.35, -.87)), (2.2, (-.330, -.350, 1.600), (-.30, -.10, .95), (.20, -.95, -.05)), (3.15, (-.240, -.600, 1.500), (-.12, -.68, .72), (.05, -.72, -.68)), (4, (-.175, -.800, 1.130), (-.01, -.98, -.20), (.0, .20, -.98)), (5.2, (-.175, -.775, .950), (.0, -.915, -.40), (.0, .40, -.915), 'h'), (8.3, (-.180, -.770, .960), (-.01, -.92, -.385), (.0, .40, -.915), 'h'), (14, (-.330, -.520, .965), (-.22, -.92, -.31), (.30, .22, -.92)), (20, *G0)])
    core(P, 1+.6*sin(pi*t)); blades(P, 1+.06*sin(pi*min(1, t*1.2)))
def hit(P, t, f):
    """a blow against the breastplate: he gives way in the trunk, the feet stay"""
    k = sp(f, (0, 0), (1.8, 1, 'h'), (4.5, .55), (10, 0)); j = sp(f, (0, 0), (2.8, 1, 'h'), (5.5, .5), (10, 0)); b = bend(PI-17*k, YA+13*k); torso(P, add(HP, (.012*k, .075*k, -.028*j)), *b, (0, -3*k, -3*k), (7-9*j, -3+8*j), -5*j); feet(P)
    sword(P, add(G0[0], (-.025*k, .070*k, .035*j)), add(G0[1], (-.10*k, .05*k, .10*j)), G0[2]); core(P, 1+.5*k); blades(P, 1)
def cast(P, t, f):
    """the blade stands upright before the mask, a breath, then it is swept down and points the way (frame 9)"""
    g = sp(f, (0, 0), (5.2, 1, 'h'), (6.8, 1, 'h'), (9, 0, 'h'), (28, 0)); o = sp(f, (0, 0), (6.8, 0, 'h'), (9.2, 1, 'h'), (17, .95, 'h'), (27, 0, 'h'), (28, 0)); p = PI-5*g+13*o; y = YA+18*g+14*o; b = bend(p, y)
    torso(P, add(HP, (.008*g, -.14*o, .040*g-.040*o)), *b, (0, 0, 0), (7+4*g-2*o, y*.12-1.56), 0); foot(P, 'L', FL[0], 0, FL[1]); foot(P, 'R', FR[0], 16*o, FR[1])
    cut(P, f, [(0, *G0), (2.6, (-.330, -.420, 1.200), (-.30, -.78, .55), (.0, -.55, -.83)), (5.2, (-.150, -.440, 1.360), (.02, -.09, .995), (.05, -.995, -.09), 'h'), (6.8, (-.150, -.440, 1.375), (.02, -.05, .998), (.05, -.998, -.05), 'h'), (8.1, (-.200, -.660, 1.400), (-.01, -.74, .67), (.0, -.67, -.74)), (9.3, (-.230, -.740, 1.240), (-.03, -.995, -.09), (.0, .09, -.995), 'h'), (17, (-.235, -.730, 1.225), (-.03, -.992, -.12), (.0, .10, -.995), 'h'), (23, (-.370, -.510, 1.080), (-.22, -.95, -.20), (.0, .15, -.99)), (28, *G0)])
    core(P, 1+1.0*o-.3*g); blades(P, 1+.06*o)
def trunk(P, w):
    """blends the trunk towards the first pose of the guard"""
    if w <= 0: return
    Q = ac.Pose.__new__(ac.Pose); Q.b, Q.h, Q.R = P.b, P.h, P.R; Q.clear(); b = bend(PI, YA); torso(Q, HP, *b, (0, 0, 0), (7, -3), 0)
    for n in ('Hips', 'Spine', 'Chest', 'Neck', 'Head'): P.q[n] = P.q[n].to_quaternion().slerp(Q.q[n].to_quaternion(), w).to_matrix()
    P.d['Hips'] = P.d['Hips'].lerp(Q.d['Hips'], w)
def death(P, t, f):
    """cut down: a stagger, both knees, he props himself on the blade and holds; the light goes, he falls forward on his face and the cape comes down over him"""
    C = lambda *k: ac.curve(f, list(k)); S = lambda *k: sp(f, *k); g = C((37, 0), (46.5, 1, 'in')); k = C((7, 0), (17, 1, 'in')); bo = C((46.5, 0), (48.5, 1, 'out'), (51.5, 0, 'in'))
    hz = C((0, HP[2]), (7, -.09), (17, -.510, 'in'), (20, -.480), (23, -.500), (35, -.515))*(1-g)+LIE[2]*g+.022*bo; hy = C((0, HP[1]), (8, .15), (17, .10), (36, .06))*(1-g)+LIE[1]*g; hx = C((0, HP[0]), (7, .01), (17, 0))*(1-g)+LIE[0]*g
    ph = C((0, PI*.36), (7, -4), (17, 10), (22, 6), (32, 11), (37, 13)); pt = C((0, PI*.32), (7, -3), (17, 9), (22, 6), (32, 11), (37, 13)); yw = C((0, YA), (7, 6), (17, -6), (32, -4))
    P.say = (0., 0., 0.); P.loc('Hips', hx, hy, hz); P.rot('Hips', ph+(LP-ph)*g, 5*g, yw*.34*(1-g)); P.rot('Spine', pt*(1-g)+1*g, 0, yw*.30*(1-g)); P.rot('Chest', pt*(1-g)-(7+3*bo)*g, 0, yw*.36*(1-g))
    P.rot('Neck', C((0, -2), (7, -8), (17, 12), (24, 2), (35, 18))*(1-g)-14*g+6*bo, 0, 10*g); P.rot('Head', C((0, 0), (7, -10), (17, 12), (24, -2), (35, 18))*(1-g)-16*g+6*bo, 0, C((0, 9), (7, 4), (17, 4))*(1-g)+26*g); trunk(P, 1-ease(f/7))
    if g <= 0:
        for s, (p, y) in (('L', FL), ('R', FR)): foot(P, s, (p[0]+(.20-p[0])*k, p[1]+(.46-p[1])*k, .045*k+.07*sin(pi*k)), 72*k, y*(1-k)+6*k, (tan(radians(y*.8))*(1-k)+.16*k, -1, -.3*k))
    else:
        m = 1-g
        for s, sx, a, b, w in (('L', 1, -3, 20, 9), ('R', -1, -13, 38, 16)): P.rot('Thigh_'+s, a*g+DEATH_T[0]*m, -sx*w*g+DEATH_T[3]*m*sx, 0); P.rot('Shin_'+s, b*g+DEATH_T[1]*m); P.rot('Foot_'+s, 48*g+DEATH_T[2]*m); P.rot('Toe_'+s, 0)
        lo = min([P.world(b+x)[1].z-m_ for x in '_L _R'.split() for b, m_ in (('Shin', .12), ('Foot', .07), ('Toe', .05))]+[(lambda w: (w[1]+w[0]@Vector((0, -.12, 0))).z-.03)(P.world('Toe'+x)) for x in ('_L', '_R')])
        if lo < 0: P.loc('Hips', hx, hy, hz-lo)                   # while he falls nothing of the legs may go through the ground
        saya(P); P.q['Saya'] = SU.rotation_difference(Vector((-.10, .06, .99))).to_matrix().to_quaternion().slerp(P.q['Saya'].to_quaternion(), m).to_matrix(); P.say = None
    Q = [(0, *G0), (7, (-.500, -.20, 1.10), (-.72, -.60, .12), (-.4, .1, -.9)), (14, (-.24, -.52, .98), (-.26, -.82, -.36), (-.1, .3, -.9)), (18, (-.030, -.56, .92), (.02, -.80, -.585), (0, .585, -.80), 'h'), (30, (-.030, -.58, .90), (.02, -.80, -.575), (0, .585, -.80)), (37, (-.040, -.62, .84), (.00, -.83, -.53), (0, .585, -.80)), (41.5, (-.22, -.78, .60), (-.16, -.92, -.35), (-.3, .3, -.80)), (44, (-.43, -.96, .34), (-.30, -.94, -.14), (-.7, .3, -.50)), (46.5, (-.66, -1.30, .075), (-.42, -.905, -.008), (-.905, .42, 0), 'h'), (58, (-.66, -1.30, .070), (-.42, -.905, -.004), (-.905, .42, 0), 'h')]
    v = sp(f, *[(q_[0], (*q_[1], *Vector(q_[2]).normalized()), *q_[4:]) for q_ in Q]); two = (Vector(v[:3])-Vector(v[3:6]).normalized()*.13, Vector(v[3:6]).normalized()); w = ease((f-7)/9); g <= 0 and saya(P); left = mixgrip(on_saya(P), two, w)
    if f > 37: q = sp(f, (37, (-.040, -.512, .909)), (41.5, (.24, -.74, .56)), (44, (.40, -.98, .32)), (46.5, (.60, -1.34, .085), 'h'), (58, (.60, -1.34, .085))); left = mixgrip((two[0] if f < 38 else Vector(q), two[1]), (Vector(q), Vector((-.15, -.98, -.05))), ease((f-37)/2 if f < 38 else 1)); left = (left[0], two[1].lerp(Vector((-.15, -.98, -.05)), ease((f-37)/8)).normalized())
    u = ease((f-37)/9); cut(P, f, Q, left, pr=PR-20*ease((f-6)/8)*(1-u)+50*u, pl=PL+25*ease((f-8)/8)*(1-u)+50*u)
    saya_up(P)
    core(P, C((0, 1), (7, 1.6), (17, .9), (24, .8), (40, .30), (56, .05))); blades(P, 1)
DEATH_T = (0., 0., 0., 0.); LIE, LP = (.02, -.36, -.795), 86      # lying: where the hips are, how far they are pitched
def lying(P, f):
    """the plates of skirt and shoulder sink to the ground with him"""
    if f > 14: floor(P)
def spawn(P, t, f):
    """drops out of the sky, lands on frame 9 on one knee, left fist on the ground, the blade held out behind; rises, flicks it clean, guard"""
    C = lambda *k: ac.curve(f, list(k)); rz = C((0, 4.2), (9, 0, 'in')) if f < 9 else 0.; P.loc('Root', 0, 0, rz); c = C((0, .30), (6, .16), (8.2, .22), (10.6, 1, 'out'), (13, .95), (18, .97), (29, 0), (38, 0)); w = C((8, 1), (11, 0)); gd = C((18, 0), (36, 1)); p = PI*gd+C((0, 6), (8, 10), (10.4, 46, 'out'), (18, 42), (27, 4), (38, 0)); y = YA*gd+C((0, -10), (9, -18), (18, -18), (30, 0)); b = bend(p, y)
    torso(P, add(HP, (0, -.02*c, -.378*c+.10*w)), *b, (0, 0, 0), (7+14*c-10*C((18, 0), (25, 1), (34, 0)), y*.05-3*gd), 0); trunk(P, ease((f-30)/8)); wf = C((5, 1), (9, 0)); cl = c if f < 12 else C((18, 1), (28, 0)); up_ = sin(pi*clamp((f-19)/9, 0, 1)); foot(P, 'L', (FL[0][0]-.08*wf, FL[0][1]+.05*wf, rz), 26*wf, FL[1]*(1-wf*.5)); foot(P, 'R', (FR[0][0]-.16*(1 if f < 12 else cl), FR[0][1]+.27*(1-wf if f < 12 else cl)-.05*wf, rz+.01*c+.045*up_), 30*wf+64*c, FR[1]-26*c, (tan(radians(FR[1]*.8))*(1-c)+.25*c, -1, -.12*c))
    saya(P); gl = (Vector((C((4, .33), (9, .215)), C((4, -.36), (9, -.585)), rz+C((3, 1.02), (7, .72), (8, .50), (9.6, .062, 'out'), (18, .062), (21, .30)))), Vector((-.45, -.87, -.05)).normalized()); left = mixgrip(on_saya(P), gl, C((0, .0), (2, .0), (8, 1), (18, 1), (27, 0), (38, 0)))
    Q = [(0, (-.520, -.300, 1.380), (-.50, .10, .86), (-.4, -.9, .1)), (4, (-.560, -.230, 1.400), (-.58, .34, .74), (-.5, -.8, .1)), (8, (-.630, .060, 1.250), (-.74, .60, .30), (-.55, -.75, -.3)), (10, (-.660, .100, .760), (-.76, .62, .19), (-.45, -.70, -.5), 'h'), (18, (-.660, .100, .745), (-.76, .62, .20), (-.45, -.70, -.5), 'h'), (23, (-.590, -.170, 1.060), (-.93, .10, .35), (-.3, -.75, -.6)), (26.5, (-.480, -.470, 1.240), (-.52, -.62, .58), (-.2, -.70, -.60)), (29.2, (-.520, -.420, 1.050), (-.66, -.60, -.44), (.0, .30, -.95)), (31.5, (-.500, -.370, 1.010), (-.55, -.74, -.38), (.0, .30, -.95)), (38, *G0)]; cut(P, f, [(q[0], add(q[1], (0, 0, rz)), *q[2:]) for q in Q], left)
    blades(P, C((0, .05), (3, .05), (8, 1.08, 'out'), (12, 1))); core(P, C((0, .4), (9, 2.0, 'out'), (20, 1.1), (27, 1.7), (38, 1)))

# ------------------------------------------------------------------ clips = body + simulated cloth
def wind(x, y, gust, n, N, flut=0., k=2):
    """air speed over the ground. n gusts per clip of N frames; flut = running waves in the cape"""
    def air(f, at):
        a = 2*pi*f/N
        if at is None: g = 1+.45*sin(n*a)+.2*sin(2*n*a+1); return (x*g, y*g, 0)
        c, j = at; q = gust*j/4; return (q*sin(n*a-.7*j-.5*c)+flut*.25*j*sin(k*a-1.5*j-.8*c), q*.7*sin(2*n*a-.9*j+.6*c)+flut*.10*j*sin(k*a-1.5*j), flut*.18*j*sin(k*a-1.5*j-.6*c+1))
    return air
still = wind(.10, .16, .12, 1, 40)
ONE = lambda f: 1.
class Clip:
    def __init__(s, body, N, loop=False, air=still, drag=2.2, hang=ONE, after=None, frm=None, to=None, settle=8, grav=None): s.__dict__.update(raw=body, N=N, grav=grav, arms=None, probe=[], loop=loop, air=air, drag=drag, hang=hang, after=after, frm=frm, to=to, settle=settle, c=None)
    def body(s, P, t, f): P.clip = s; P.fr = f; s.raw(P, t, f)
    def limbs(s, arm):
        s.arms = None; s.probe = []; P = ac.Pose(arm); [(P.clear(), s.body(P, i/s.N, i)) for i in range(s.N+(0 if s.loop else 1))]; A = {}
        for k in 'RL': rec = [q for q in s.probe if q[0] == k]; a, b = (K[n].get(arm) and K[n].arms[k](0) if n else None for n in (s.frm, s.to)); A[k] = track1(*solve_arm(rec, k, s.loop, a, b), s.loop)
        s.arms = A
    def track(s, arm):
        P = ac.Pose(arm); T = []
        for i in range(s.N*SUB+(0 if s.loop else 1)): P.clear(); s.body(P, i/SUB/s.N, i/SUB); T.append(scan(P, i % SUB == 0))
        return T
    def bake(s, arm):
        s.arm = arm; s.limbs(arm); st = K[s.frm].get(arm).rec[0] if s.frm else None; s.c = Cloth(s.track(arm), s.N, s.loop, s.air, s.drag, s.hang, st, s.grav)
        if s.to: s.c.settle(K[s.to].get(arm).rec[0], s.settle)
        if not s.loop: s.c.soften()
    def get(s, arm): s.c is None and s.bake(arm); return s.c
class _Arm:
    """ac.Pose only needs the bones of an armature"""
    def __init__(s, P): s.data = s; s.bones = P.b.values()
K = dict(Idle=Clip(idle, 150, True, wind(.14, .22, .16, 1, 150)), Stalk=Clip(stalk, 180, True, wind(.22, .30, .24, 2, 180)), Move=Clip(move, N_RUN, True, wind(0, 4.1, .0, 1, N_RUN, 3.0, 2), 2.8), Attack=Clip(attack, 20, frm='Idle', to='Idle', grav=lambda f: 1.35), Attack2=Clip(attack2, 20, frm='Idle', to='Idle', grav=lambda f: 1.6), Hit=Clip(hit, 10, frm='Idle', to='Idle', settle=6),
    Cast=Clip(cast, 28, frm='Idle', to='Idle', settle=10), Death=Clip(death, 58, frm='Idle', hang=lambda f: 1-ease((f-34)/10), after=lying), Spawn=Clip(spawn, 38, to='Idle', settle=12, grav=lambda f: 1+2.2*ease((f-8)/2)*(1-ease((f-24)/8))), Show=Clip(show, 75, air=wind(.22, .30, .24, 1, 90), frm='Stalk', to='Stalk', settle=22))
def fn(n):
    k = K[n]
    def pose(P, t, f):
        c = k.get(_Arm(P)); k.body(P, t, f); knees(P, None, None); wear(P, c.rec[min(k.N, max(0, round(f)))])
        if k.after: k.after(P, f)
    return pose
CLIPS = [(n, k.N, fn(n), k.loop) for n, k in K.items()]
def prepare(arm):
    """the folded legs of the death clip start from the kneeling pose: read its joint angles once"""
    global DEATH_T; P = ac.Pose(arm); P.clear(); death(P, 36/58, 36); e = [P.q[b].to_euler('XYZ') for b in ('Thigh_L', 'Shin_L', 'Foot_L')]; DEATH_T = tuple(degrees(x.x) for x in e)+(degrees(e[0].y),); K['Death'].c = K['Death'].arms = None
def animate(o, only=None):
    r = ac.rig(o, BONES, 'Hunter'); prepare(r)
    for n, fr, f_, lp in CLIPS:
        if not only or n in only: ac.action(r, n, fr, f_, lp)
    return r

# ------------------------------------------------------------------ checks
HIPT, TIPP = Vector((-HANDT[0], HANDT[1]-.12, HANDT[2]+.005)), Vector((-HANDT[0], HANDT[1]-1.30, HANDT[2]-.066))
JO = ['Shoulder_L', 'UpperArm_L', 'Forearm_L', 'Hand_L', 'Shoulder_R', 'UpperArm_R', 'Forearm_R', 'Hand_R', 'Thigh_L', 'Shin_L', 'Foot_L', 'Thigh_R', 'Shin_R', 'Foot_R', 'Hips', 'Spine', 'Chest', 'Head']
def seg(p1, q1, p2, q2):
    """distance of two line pieces"""
    a, b = np.linspace(0, 1, 25)[:, None], np.linspace(0, 1, 13)[:, None]; A, B = p1+(q1-p1)*a, p2+(q2-p2)*b; return float(np.linalg.norm(A[:, None]-B[None], axis=2).min())
def check(arm, names=None, full=False):
    """numbers a lead animator would ask for; every limit that is broken is marked with !!"""
    P = ac.Pose(arm); first = {}
    for n in ['Idle', 'Stalk']: P.clear(); fn(n)(P, 0, 0); first[n] = {b: P.basis(b) for b in P.b}
    for n, k in K.items():
        if names and n not in names: continue
        N = k.N; g = fn(n); S = []; bas = []
        for f in range(N+1):
            ff = f % N if k.loop else f; P.clear(); g(P, ff/N, ff); W = {b: P.world(b) for b in P.b}; pt = lambda b, p: W[b][1]+W[b][0]@(Vector(p)-P.h[b]); d = dict(q={b: P.q.get(b, I3).to_quaternion() for b in JO}, tip=np.array(pt('Blade_R', TIPP)), fist=np.array(pt('Hand_R', (-HANDT[0], *HANDT[1:]))), W=W); bas.append({b: P.basis(b) for b in P.b})
            for s, sx in (('L', 1), ('R', -1)):
                fa = (Vector((WRI[0]*sx, *WRI[1:]))-Vector((ELB[0]*sx, *ELB[1:]))).normalized(); q = P.q['Hand_'+s]; d['wr'+s] = degrees(fa.angle(q@fa)); sw = fa.rotation_difference(q@fa); tw = sw.inverted()@q.to_quaternion(); tw = 2*degrees(atan2(Vector((tw.x, tw.y, tw.z)).dot(fa), tw.w)); d['tw'+s] = (tw+180) % 360-180
                d['el'+s] = degrees((W['UpperArm_'+s][0]@(Vector((ELB[0]*sx, *ELB[1:]))-Vector((SHO[0]*sx, *SHO[1:])))).angle(W['Forearm_'+s][0]@(Vector((WRI[0]*sx, *WRI[1:]))-Vector((ELB[0]*sx, *ELB[1:]))))); d['ball'+s] = np.array(pt('Toe_'+s, (BALL[0]*sx, *BALL[1:]))); d['ank'+s] = np.array(W['Foot_'+s][1])
                d['stretch'+s] = (W['Hand_'+s][1]-W['UpperArm_'+s][1]).length/((E0-Vector(SHO)).length+(W0-E0).length)
            d['roll'] = degrees(P.q['Hilt_R'].to_quaternion().angle); a, b = np.array(pt('Blade_R', HIPT)), d['tip']; c = scan(P, False); body = [(c['a'][i], c['b'][i], (.07, .065, .06, .20, .17, .03, .15, .15, .10, .08, .15, .10, .08)[i][0] if 0 else r_) for i, r_ in enumerate((.075, .07, .06, .20, .17, .03, .15, .10, .07, .15, .10, .07))]+[(np.array(pt('Head', (0, 0, 1.80))), np.array(pt('Head', (0, 0, 2.0))), .15), (np.array(pt('Head', (-.18, .05, 1.88))), np.array(pt('Head', (.18, .05, 1.88))), .10), (np.array(pt('UpperArm_R', (-SHO[0], *SHO[1:]))), np.array(pt('UpperArm_R', (-ELB[0], *ELB[1:]))), .075)]
            cl = [seg(a, b, p, q)-r_ for p, q, r_ in body]; i = int(np.argmin(cl)); d['clear'] = (cl[i], i); d['sp'] = P.s.get('Blade_R', (1, 1, 1))[1]; S.append(d)
        w = lambda key: max((abs(s[key]), i) for i, s in enumerate(S)); out = [f'== {n} {N} frames']; flag = lambda bad: ' !!' if bad else ''
        v = {b: [degrees((S[i]['q'][b].rotation_difference(S[i+1]['q'][b])).angle) for i in range(N)] for b in JO}; v = {b: [min(x, 360-x) for x in y] for b, y in v.items()}; ac2 = {}
        for b in JO:
            R = [np.array((S[i+1]['q'][b]@S[i]['q'][b].inverted()).to_exponential_map())*57.3 for i in range(N)]; R = [r_ if np.linalg.norm(r_) < 181 else r_*(1-360/np.linalg.norm(r_)) for r_ in R]; ac2[b] = [float(np.linalg.norm(R[(i+1) % N]-R[i])) for i in range(N if k.loop else N-1)]
        top = sorted(((max(y), b, y.index(max(y))) for b, y in v.items()), reverse=True)[:4]; topa = sorted(((max(y), b, y.index(max(y))+1) for b, y in ac2.items()), reverse=True)[:4]
        out.append('  joint speed deg/frame '+', '.join(f'{b} {x:.0f}@{i}' for x, b, i in top)+'   change '+', '.join(f'{b} {x:.0f}@{i}' for x, b, i in topa))
        ts = [float(np.linalg.norm(S[i+1]['tip']-S[i]['tip'])) for i in range(N)]; ta = [float(np.linalg.norm(S[(i+2) % N if k.loop else i+2]['tip']-2*S[i+1]['tip']+S[i]['tip'])) for i in range(N-1)]; out.append('  tip m/frame '+(' '.join(f'{x:.2f}' for x in ts) if N < 80 else f'max {max(ts):.3f}')+f'   change max {max(ta):.2f}@{ta.index(max(ta))+1}')
        out.append('  wrist bend R %.0f@%d L %.0f@%d%s  twist R %.0f@%d L %.0f@%d  hilt rolls in the fist %.0f@%d  elbow bend R %.0f..%.0f L %.0f..%.0f  arm stretch R %.2f L %.2f'%(*w('wrR'), *w('wrL'), flag(max(w('wrR')[0], w('wrL')[0]) > 60), *w('twR'), *w('twL'), *w('roll'), min(s['elR'] for s in S), max(s['elR'] for s in S), min(s['elL'] for s in S), max(s['elL'] for s in S), w('stretchR')[0], w('stretchL')[0]))
        m = min(((s['clear'], i) for i, s in enumerate(S) if s['sp'] > .5)); PNM = 'armL foreL handL chest belly saya thighL shinL footL thighR shinR footR head brim armR'.split(); out.append(f"  blade to body {m[0][0]*1000:.0f} mm ({PNM[m[0][1]]}) @{m[1]}{flag(m[0][0] < 0)}   lowest tip {min((s['tip'][2], i) for i, s in enumerate(S))}")
        for s in 'LR':
            b = [x['ball'+s] for x in S]; a = [x['ank'+s] for x in S]
            if n == 'Move': sl = [abs((b[i+1]-b[i])[1]-V_RUN/30) for i in range(N) if max(b[i][2], b[i+1][2]) < .0475]; out.append(f'  foot {s}: {len(sl)} frames on the ground, slide {max(sl)*1000:.1f} mm/frame{flag(max(sl) > .004)}')
            else: sl = max((float(np.linalg.norm((b[i+1]-b[i])[:2])), i) for i in range(N)) if n != 'Death' else (0, 0); gr = max([(float(np.linalg.norm((b[i+1]-b[i])[:2])), i) for i in range(N) if max(b[i][2], b[i+1][2]) < .032] or [(0, 0)]); out.append(f'  foot {s}: moves on the ground {gr[0]*1000:.1f} mm/frame @{gr[1]}{flag(gr[0] > .004 and n not in ("Death", "Spawn"))}')
        def diff(a, b): return max((max((a[x][0]-b[x][0]).length, 2*(a[x][1].rotation_difference(b[x][1])).angle if a[x][1].rotation_difference(b[x][1]).angle < 3.2 else 0, max(abs(p-q) for p, q in zip(a[x][2], b[x][2]))), x) for x in a)
        if k.loop: s1 = diff(bas[N-1], bas[0]); s0, sb, sf = max((*diff(bas[i], bas[i+1]), i) for i in range(N-1)); out.append(f'  loop seam: step over it {s1[0]:.4f} ({s1[1]}), largest step inside {s0:.4f} ({sb}@{sf}), cloth drift before the join {k.c.seam*1000:.1f} mm{flag(s1[0] > s0*1.3)}')
        else:
            q = 'Stalk' if n == 'Show' else 'Idle'; a, b = diff(bas[0], first[q]), diff(bas[N], first[q]); out.append(f'  starts as {q}: {a[0]:.5f} ({a[1]}){flag(a[0] > 1e-3 and n != "Spawn")}   ends as {q}: {b[0]:.5f} ({b[1]}){flag(b[0] > 1e-3 and n != "Death")}')
        cp = [k.c.rec[i][0] for i in range(N+1)]; pen = 0, 0
        for i in range(N+1):
            c = k.c.T[(i % N)*SUB if k.loop else i*SUB]; p = SM@cp[i].reshape(20, 3); ab = c['b']-c['a']; t = np.clip(((p[:, None]-c['a'])*ab).sum(2)/(ab*ab).sum(1), 0, 1); L = np.linalg.norm(p[:, None]-(c['a']+t[..., None]*ab), axis=2); x = float((c['r']-L).max()); pen = max(pen, (x, i, PNM[int(np.unravel_index((c['r']-L).argmax(), L.shape)[1])]))if pen != (0, 0) or x > 0 else pen
        cs = max((float(np.linalg.norm(cp[i+1]-2*cp[i]+cp[i-1], axis=2).max()), i) for i in range(1, N)); out.append(f'  cape: deepest into its safety margin (30 mm outside the body) {pen}, lowest {min(float(c[..., 2].min()) for c in cp):.3f} m, change of speed max {cs[0]*1000:.0f} mm/frame² @{cs[1]}'); print('\n'.join(out))

# ------------------------------------------------------------------ pictures, export
def fast():
    s = bpy.context.scene; s.render.engine = 'BLENDER_WORKBENCH'; h = s.display.shading; h.light = 'STUDIO'; h.color_type = 'MATERIAL'; h.show_shadows = True; h.shadow_intensity = .45; h.show_cavity = True; h.cavity_type = 'BOTH'; h.show_object_outline = False; h.show_specular_highlight = True; h.show_backface_culling = False; s.display.render_aa = '8'; s.view_settings.view_transform = 'Standard'; s.view_settings.exposure = 1.6 if DUMMY else 1.; s.display.light_direction = (-.35, -.55, .75); h.background_type = 'VIEWPORT'; h.background_color = (.12, .13, .15)
    if 'AC_ground' in bpy.data.materials: bpy.data.materials['AC_ground'].diffuse_color = (.10, .11, .13, 1)
DUMMY = False
def look(path, r, n, fr, target, dist, az, el, w=360, h=380, cols=6, fov=35):
    def one(i): fast() if DUMMY else setattr(bpy.context.scene.view_settings, 'exposure', 1.1); ac.use(r, n, fr[i])
    ac.stage(); ac.tiles(path, [(target, dist, az, el)]*len(fr), w, h, cols, fov, setup=one)
FRAMES = dict(Attack=list(range(14))+[14, 15, 16, 18], Attack2=list(range(14))+[14, 15, 16, 18], Hit=list(range(0, 11)), Spawn=[0, 3, 6, 7, 8, 9, 10, 11, 12, 15, 18, 20, 22, 23, 24, 25, 26, 27, 28, 29, 30, 32, 35, 38], Death=[0, 3, 5, 7, 9, 11, 13, 15, 17, 20, 27, 34, 37, 39, 41, 42, 43, 44, 45, 46, 47, 49, 52, 58], Cast=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 18, 20, 22, 24, 26],
    Show=[0, 4, 8, 10, 12, 14, 16, 18, 20, 22, 25, 30, 34, 38, 42, 44, 46, 47, 48, 49, 50, 51, 52, 54, 57, 61, 66, 75], Move=list(range(0, 24, 2)), Idle=[0, 20, 45, 55, 75, 100, 120, 140], Stalk=[0, 22, 45, 67, 90, 112, 135, 157])
def sheets(r, names):
    """clip[@azimuth,elevation[,frames a-b-step]]"""
    for n in names:
        n, *v = n.split('@'); fr = FRAMES[n]; V = [(-20, 8), (0, 53)] if n not in ('Stalk', 'Show') else [(0, -2)]
        if v: q = v[0].split(','); V = [(float(q[0]), float(q[1]))]; fr = list(range(*[int(x) for x in q[2].split('-')])) if len(q) > 2 else fr
        for az, el in V: look(f'{SC}{n}_{int(az)}_{int(el)}.png', r, n, fr, (-.1, -.25, .95) if n != 'Spawn' else (-.1, -.1, 1.1), 5.4, az, el, 340, 380, 7 if len(fr) > 12 else 6)
def front(r):
    """the stance through the lens of the picture (low camera, 588 px per metre in the plane of the body) and where its marks fall"""
    ac.use(r, 'Stalk', 0); ac.stage(); fast() if DUMMY else None; s = bpy.context.scene; c = bpy.data.objects['AC_cam']; D = 5.6; z = .62; c.location = (0, -D, z); c.rotation_euler = (pi/2, 0, 0); c.data.sensor_fit = 'VERTICAL'; c.data.angle_y = 2*atan(768/588/D); c.data.shift_x = (512-605)/1536; c.data.shift_y = ((1405-768)/588-z)*588/1536; s.render.resolution_x = 1024; s.render.resolution_y = 1536; s.render.resolution_percentage = 100; s.render.image_settings.file_format = 'PNG'; s.render.filepath = SC+'front.png'; bpy.ops.render.render(write_still=True); a, b = ac._px(SC+'front.png'), ac._px(A_+'/ref.png'); ac.write_png(SC+'cmp.png', np.concatenate([b, a], 1)[::2, ::2]); c.data.shift_x = c.data.shift_y = 0
    P = ac.Pose(r); hero(P); X = lambda b, p: P.point(b, p); px = lambda v: (round(605+588*v.x*D/(D+v.y)), round(1405-588*(z+(v.z-z)*D/(D+v.y)))); hx, hy, hz = HANDT
    for n, b, p, ref in (('pommel', 'Hilt_R', (-hx, hy+.21, hz), (375, 710)), ('fist', 'Hand_R', (-hx, hy, hz), (310, 770)), ('guard', 'Hilt_R', (-hx, hy-.08, hz), (280, 840)), ('tip', 'Blade_R', TIPP, (20, 1345)), ('elbow R', 'Forearm_R', (-ELB[0], *ELB[1:]), (385, 580)), ('wrist R', 'Hand_R', (-WRI[0], *WRI[1:]), (300, 700)), ('shoulder R', 'UpperArm_R', (-SHO[0], *SHO[1:]), (445, 420)), ('visor', 'Head', (0, -.12, 1.895), (592, 287)), ('core', 'Core', (0, -.18, 1.556), (607, 490)), ('fist L', 'Hand_L', HANDT, (742, 705)), ('elbow L', 'Forearm_L', ELB, (812, 600)), ('hilt 2', 'Saya', SA, (685, 625)), ('scabbard end', 'Saya', SB, (850, 1060)), ('knee R', 'Shin_R', (-KNEE[0], *KNEE[1:]), (375, 1110)), ('knee L', 'Shin_L', KNEE, (735, 1110)), ('ankle R', 'Foot_R', (-ANK[0], *ANK[1:]), (325, 1290)), ('ankle L', 'Foot_L', ANK, (780, 1290)), ('toes R', 'Toe_R', (-BALL[0], BALL[1]-.1, .03), (290, 1395)), ('toes L', 'Toe_L', (BALL[0], BALL[1]-.1, .03), (835, 1395))): print(f'MARK {n:13} {px(X(b, p))}  picture {ref}')
def portrait(r, o, name):
    """chest up, three quarter, transparent; hard rims, a breath of the suit's own light from below"""
    ac.action(r, 'Portrait', 1, lambda P, t, f: hero(P)); ac.use(r, 'Portrait', 0); ac.stage(); s = bpy.context.scene; s.render.engine = 'BLENDER_EEVEE'; s.render.film_transparent = True; bpy.data.objects['AC_stage'].hide_render = True; s.eevee.taa_render_samples = 128; s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.exposure = .75
    L = bpy.data.objects; L['AC_key'].data.energy = 2.8; L['AC_key'].rotation_euler = [radians(a) for a in (52, 8, -38)]; L['AC_rim'].data.energy = 4; L['AC_rim'].rotation_euler = [radians(a) for a in (-64, 0, 30)]; L['AC_fill'].data.energy = .35; h = r.pose.bones['Head'].head.copy()
    for n, at, e, c in (('p1', (.5, -1.6, .75), 14, ac.hexlin('ff2850')), ('p2', (-1.7, .9, 2.5), 60, (.55, .75, 1)), ('p3', (1.9, .7, 2.3), 40, (1, .86, .74))): l = bpy.data.lights.new(n, 'AREA'); l.energy = e; l.color = c; l.size = .8; q = bpy.data.objects.new(n, l); bpy.context.collection.objects.link(q); q.location = Vector(at)+Vector((h.x, h.y, h.z-1.8)); q.rotation_euler = (Vector((h.x, h.y-.2, h.z-.05))-q.location).to_track_quat('-Z', 'Y').to_euler()
    ac._cam((h.x+.02, h.y+.02, h.z-.02), 2.95, -16, -2, 22); s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '8'; p = f'{OUT}/Portraits/{name}.png'; os.makedirs(os.path.dirname(p), exist_ok=True); s.render.resolution_x = s.render.resolution_y = 512; s.render.resolution_percentage = 100; s.render.filepath = p; bpy.ops.render.render(write_still=True); s.render.film_transparent = False; bpy.data.objects['AC_stage'].hide_render = False; print('PNG', p)
def rest(r):
    r.animation_data and setattr(r.animation_data, 'action', None)
    for b in r.pose.bones: b.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
def run(what, names):
    global DUMMY, NAME, OUT; DUMMY = bool(set('dr') & set(what)); os.makedirs(SC, exist_ok=True)
    if 'r' in what: import oni_fit; o = oni_fit.build('Oni_Fit'); bpy.context.scene.render.fps = ac.FPS; NAME = 'Oni_Fit'; OUT = SC+'standin'; os.makedirs(OUT, exist_ok=True)
    elif DUMMY: import oni_dummy; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = ac.FPS; o = oni_dummy.build('Oni_Standin'); NAME = 'Oni_Standin'; OUT = SC+'standin'; os.makedirs(OUT, exist_ok=True)
    else: ac.load('art-units', NAME+'_mesh'); o = bpy.data.objects[NAME]; [bpy.data.materials.remove(m) for m in list(bpy.data.materials)]; ac.finish(o, NAME, OUT+'/Tex')
    if 'a' in what or 'e' in what: only = None
    else: only = {n.split('@')[0] for n in names} | ({'Stalk'} if set(what) & set('fp') else set())
    r = animate(o, only)
    if set(what) & set('ac'): check(r, only)
    if 'a' in what or 'g' in what: ac.ground_check(r, o, -.012, 1)
    if 'x' in what: oni_fit.cuts(o, lambda n, f: ac.use(r, n, f) if n else rest(r), [(n, k.N) for n, k in K.items() if not only or n in only], 1 if only else 2)
    if 'f' in what: front(r)
    if 'e' in what: ac.export_fbx(NAME, r, o, OUT)
    sheets(r, names)
    if 'p' in what: portrait(r, o, NAME)
    if 'e' in what: ac.verify(NAME, OUT)
if __name__ == '__main__': A = sys.argv[sys.argv.index('--')+1:]; run(A[0], A[1:])
