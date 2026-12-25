"""Harrow's joints and bones (Z up, metres, faces -Y, +X = its LEFT). Tall and gaunt: long limbs, narrow shoulders, two-handed scythe on the right hand."""
HIP, KNEE, ANK, BALL = (.090, .008, 1.165), (.112, -.040, .650), (.122, .042, .118), (.134, -.112, .030)
SHO, ELB, WRI, HANDT = (.205, .015, 1.785), (.300, .068, 1.430), (.348, -.040, 1.120), (.358, -.070, 1.025)
HEAD = (0, -.008, 1.900); GRIP_R = .0165
HX = -HANDT[0]; HEADY = HANDT[1]-.95           # the scythe lies in the right fist, haft along Y, blade forward and standing up
CAPE = 'ABCDE'; CAPE_N = 5; SKIRT = 'ABCDE'; SKIRT_N = 3
def cape_pt(c, j):
    """rest line of cape chain c (0..4), joint j (0..5)"""
    e = (c-2)/2.; v = j/CAPE_N; return (-e*(.150+.36*v), .125+.045*(1-e*e)*(1-v)+.20*v-.05*abs(e)*v, 1.80-1.50*v)
def skirt_pt(c, j):
    from math import radians, sin, cos
    a = radians((100, 140, 180, 220, 260)[c]); v = j/SKIRT_N; r = .125+.13*v; return (r*sin(a), .012-r*cos(a)*.95, 1.150-.78*v)
H = HANDT
BONES = {'Root': ((0, 0, 0), (0, 0, .2), None), 'Hips': ((0, .010, 1.170), (0, .010, 1.270), 'Root'), 'Spine': ((0, .030, 1.270), (0, .040, 1.450), 'Hips'), 'Chest': ((0, .030, 1.450), (0, .020, 1.800), 'Spine'),
 'Neck': ((0, .012, 1.830), (0, -.004, 1.900), 'Chest'), 'Head': (HEAD, (0, -.008, 2.100), 'Neck'), 'HoodTip': ((0, .085, 2.150), (0, .215, 2.200), 'Head'), 'Core': ((0, -.105, 1.625), (0, -.190, 1.625), 'Chest'), 'Muzzle': ((0, -.65, 1.50), (0, -.85, 1.50), 'Chest', False),
 'TassetF': ((0, -.085, 1.130), (0, -.105, .860), 'Hips'), 'Relic_L': ((.112, -.060, 1.125), (.125, -.075, .900), 'Hips'), 'Relic_R': ((-.112, -.060, 1.125), (-.125, -.075, .900), 'Hips'),
 'Shoulder_L': ((.060, .015, 1.810), SHO, 'Chest'), 'Pauldron_L': ((.130, .015, 1.850), (.300, .015, 1.830), 'Shoulder_L'), 'PauldronLow_L': ((.255, .020, 1.800), (.310, .035, 1.520), 'Pauldron_L'),
 'UpperArm_L': (SHO, ELB, 'Shoulder_L'), 'Forearm_L': (ELB, WRI, 'UpperArm_L'), 'Hand_L': (WRI, HANDT, 'Forearm_L'), 'Fingers_L': (HANDT, (H[0], H[1]-.05, H[2]-.03), 'Hand_L'), 'Thumb_L': ((H[0]-.03, H[1]-.02, H[2]+.05), (H[0]-.03, H[1]-.05, H[2]-.02), 'Hand_L'),
 'Scythe': ((HX, H[1], H[2]), (HX, H[1]-.3, H[2]), 'Hand_R'), 'Blade_R': ((HX, HEADY, H[2]), (HX, HEADY, H[2]+.9), 'Scythe'), 'Blade_L': ((HX, HEADY, H[2]-.02), (HX, HEADY, H[2]-.2), 'Scythe'),
 'Eyes': ((0, -.085, 1.9875), (0, -.140, 1.9875), 'Head'), 'Burn_R': ((HX, HEADY, H[2]), (HX, HEADY, H[2]+.6), 'Blade_R'),
 'Thigh_L': (HIP, KNEE, 'Hips'), 'Shin_L': (KNEE, ANK, 'Thigh_L'), 'Foot_L': (ANK, BALL, 'Shin_L'), 'Toe_L': (BALL, (BALL[0], BALL[1]-.12, .02), 'Foot_L')}
for _c, _n in enumerate(CAPE):
    for _j in range(CAPE_N): BONES[f'Cape{_n}{_j+1}'] = (cape_pt(_c, _j), cape_pt(_c, _j+1), 'Chest' if _j == 0 else f'Cape{_n}{_j}')
for _c, _n in enumerate(SKIRT):
    for _j in range(SKIRT_N): BONES[f'Skirt{_n}{_j+1}'] = (skirt_pt(_c, _j), skirt_pt(_c, _j+1), 'Hips' if _j == 0 else f'Skirt{_n}{_j}')
