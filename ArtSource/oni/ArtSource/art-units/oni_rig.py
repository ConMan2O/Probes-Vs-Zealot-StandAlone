"""Skeleton of the Oni. Bind pose, metres, Z up, he faces -Y, +X is his LEFT. Bones that end in _L exist mirrored as _R as well; bones that end in _R exist only there."""
from math import radians, sin, cos
HIP, KNEE, ANK, BALL = (.110, .0, 1.075), (.135, -.040, .595), (.145, .040, .120), (.160, -.115, .030)
SHO, ELB, WRI, HANDT = (.265, .010, 1.690), (.365, .060, 1.375), (.415, -.045, 1.095), (.425, -.075, 1.000); HEAD = (0, -.010, 1.800)
def ring(phi, z, r): a = radians(phi); return (sin(a)*r[0], .006-cos(a)*r[1], z)
KUS = dict(F=0, A=42.5, S=89.5, C=137, B=180)                 # skirt panels: angle from the front
CAPE = dict(                                                  # four chains, from the left shoulder down; A = front edge outside the left arm, D = middle of the back
    A=[(.340, -.100, 1.660), (.440, -.080, 1.420), (.500, .040, 1.140), (.550, .100, .840), (.600, .120, .520)],
    B=[(.360, .060, 1.700), (.470, .100, 1.420), (.530, .170, 1.120), (.570, .220, .800), (.600, .240, .460)],
    C=[(.240, .170, 1.680), (.300, .250, 1.400), (.340, .310, 1.080), (.370, .350, .740), (.390, .380, .380)],
    D=[(.020, .190, 1.660), (.040, .260, 1.380), (.060, .320, 1.060), (.080, .360, .720), (.090, .380, .360)])
SAYA = ((.135, -.300, 1.325), (.420, .130, .590))             # the second, sheathed sword at the left hip: end of its hilt, end of the scabbard
def bones():
    x, y, z = HANDT
    B = {'Root': ((0, 0, 0), (0, 0, .2), None), 'Hips': ((0, .0, 1.08), (0, .0, 1.18), 'Root'), 'Spine': ((0, .0, 1.16), (0, .0, 1.34), 'Hips'), 'Chest': ((0, .0, 1.34), (0, .0, 1.70), 'Spine'),
     'Neck': ((0, .0, 1.73), (0, -.005, 1.80), 'Chest'), 'Head': (HEAD, (0, -.010, 2.0), 'Neck'), 'Core': ((0, -.175, 1.556), (0, -.26, 1.556), 'Chest'), 'Muzzle': ((0, -.65, 1.45), (0, -.85, 1.45), 'Chest', False),
     'Shoulder_L': ((.10, .01, 1.71), SHO, 'Chest'), 'UpperArm_L': (SHO, ELB, 'Shoulder_L'), 'Forearm_L': (ELB, WRI, 'UpperArm_L'), 'Hand_L': (WRI, HANDT, 'Forearm_L'),
     'Fingers_L': (HANDT, (x, y-.05, z-.03), 'Hand_L'), 'Thumb_L': ((x-.03, y-.02, z+.05), (x-.03, y-.05, z-.02), 'Hand_L'),
     'Sode_R': ((-.350, .012, 1.812), (-.426, .012, 1.649), 'Shoulder_R'), 'SodeLow_R': ((-.426, .012, 1.649), (-.490, .012, 1.500), 'Sode_R'),
     'Hilt_R': ((-x, y, z), (-x, y-.09, z), 'Hand_R'), 'Blade_R': ((-x, y-.10, z), (-x, y-1.45, z+.02), 'Hilt_R'),
     'Saya': ((.225, -.165, 1.095), (.420, .130, .590), 'Hips'),
     'Tassel1': ((0, -.235, 1.205), (0, -.255, 1.09), 'Hips'), 'Tassel2': ((0, -.255, 1.09), (0, -.262, .955), 'Tassel1'), 'Brooch1': ((.130, -.200, 1.690), (.130, -.215, 1.50), 'Chest'),
     'Thigh_L': (HIP, KNEE, 'Hips'), 'Shin_L': (KNEE, ANK, 'Thigh_L'), 'Foot_L': (ANK, BALL, 'Shin_L'), 'Toe_L': (BALL, (BALL[0], BALL[1]-.12, .02), 'Foot_L')}
    for k, p in KUS.items(): s = '' if k in 'FB' else '_L'; B[f'Kus{k}1{s}'] = (ring(p, 1.150, (.200, .165)), ring(p, .970, (.250, .220)), 'Hips'); B[f'Kus{k}2{s}'] = (ring(p, .970, (.250, .220)), ring(p, .790, (.292, .262)), f'Kus{k}1{s}')
    for k, x, y in (('F', .140, -.185), ('O', .300, -.015), ('B', .140, .150), ('I', .020, -.015)): B[f'Hak{k}_L'] = ((x, y, .74), (x, y*1.06, .52), 'Thigh_L')   # the four sides of the bagging trouser over the knee
    for k, q in CAPE.items():
        for j in range(4): B[f'Cape{k}{j+1}'] = (q[j], q[j+1], ('Shoulder_L' if k in 'AB' else 'Chest') if j == 0 else f'Cape{k}{j}')
    return B
