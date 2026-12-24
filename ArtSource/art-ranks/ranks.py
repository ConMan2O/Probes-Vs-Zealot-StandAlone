"""Rank emblems and level plates. bl.sh ranks.py <out folder> [names]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rk import *
out = sys.argv[sys.argv.index('--')+1]; only = sys.argv[sys.argv.index('--')+2:]; os.makedirs(out, exist_ok=True)
def shield(w, top, low, waist=.62, notch=.0):
    return [(0,low),(w*waist,low*.52),(w,-.02),(w*.96,top*.72),(w*.62,top),(0,top-notch),(-w*.62,top),(-w*.96,top*.72),(-w,-.02),(-w*waist,low*.52)]
def mark(sign, face, edge):
    """plus or minus on its own dark tab, lower right"""
    if not sign: return
    x, z, r = .62, -.60, .285; hexa = [(x+r*cos(pi/3*i), z+r*sin(pi/3*i)) for i in range(6)]
    plate(hexa, metal('tab','0b0e12',wear='39424c',rough=.42), y=-.36, h=.03, cut=.03, back=.2); ring(hexa, .05, edge, y=-.38, h=.04, cut=.012)
    a, b = .18, .056; g = metal('sign','fff1d0',glow=2.6)
    plate([(x-a,z-b),(x+a,z-b),(x+a,z+b),(x-a,z+b)], g, y=-.42, h=.02, cut=.008)
    if sign > 0: plate([(x-b,z-a),(x+b,z-a),(x+b,z+a),(x-b,z+a)], g, y=-.42, h=.02, cut=.008)
def D(s):
    iron = metal('iron','6b645d',wear='b0a698',rough=.55,grime=.9,tint2='3a2418',bump=.35); dark = metal('dk','2c2927',wear='5a544e',rough=.6,grime=.8,tint2='2a1a12',bump=.3); old = metal('old','8a847c',wear='c9c2b6',rough=.42,grime=.7,tint2='5a4636',bump=.25)
    p = shield(.74,.74,-.88); plate(p, iron, y=0, h=.07, cut=.05); plate(inset(p,.13), dark, y=-.08, h=.03, cut=.04, dome=.05, centre=(0,0))
    for x,z in ((-.60,.42),(.60,.42),(-.40,-.44),(.40,-.44)): bolt(x,z,.048,old,y=-.07)
    text('D',1.26,metal('dl','b5aea3',wear='efe8db',rough=.4,grime=.35,tint2='5a4636',bump=.02,lit=.3),x=0,z=.0,y=-.20); mark(s,old,old)
def C(s):
    steel = metal('steel','5d6670',wear='b9c2ca',rough=.40,grime=.6,bump=.2); bronze = metal('bronze','a8662f',wear='f0b878',rough=.34,grime=.6,tint2='4a2410'); dark = metal('dk','2a2320',wear='4d443d',rough=.5,lit=.4)
    p = shield(.72,.76,-.90)
    mirror(lambda k: (blade((k*.50,-.42),(k*1.02,.52),.34,steel,y=.10,h=.10,bow=-k*.05), blade((k*.42,-.60),(k*.92,.06),.26,bronze,y=.06,h=.08,bow=-k*.04)))
    plate(p, steel, y=0, h=.06, cut=.04); ring(p, .115, bronze, y=-.05, h=.07, cut=.035); plate(inset(p,.13), dark, y=-.05, h=.04, cut=.04, dome=.06, centre=(0,0))
    plate([(-.16,.70),(.16,.70),(.10,.94),(0,1.02),(-.10,.94)], bronze, y=-.06, h=.08, cut=.04, dome=.03)
    text('C',1.18,metal('brl','e8a765',wear='ffe2b8',rough=.28,grime=.3,tint2='8a4d24',bump=.02,lit=.6),z=0,y=-.20); mark(s,bronze,bronze)
def B(s):
    blue = metal('blue','3f6a92',wear='bfe0f8',rough=.26,grime=.45,tint2='173047'); pale = metal('pale','a9c6db',wear='f2fbff',rough=.22,grime=.35,tint2='5a83a6'); dark = metal('dk','10263a',wear='2f4a63',rough=.4,lit=.6); ice = metal('ice','59c4ff',glow=3.2)
    halo('2f9dff',1.1,1.15,inner=.35)
    mirror(lambda k: (blade((k*.36,.10),(k*1.08,.98),.30,pale,y=.14,h=.10,bow=-k*.08), blade((k*.42,-.18),(k*1.12,.46),.30,blue,y=.10,h=.10,bow=-k*.07), blade((k*.38,-.44),(k*1.00,-.04),.26,pale,y=.06,h=.09,bow=-k*.05)))
    p = [(0,-1.02),(.36,-.60),(.66,-.06),(.60,.52),(.30,.74),(0,.66),(-.30,.74),(-.60,.52),(-.66,-.06),(-.36,-.60)]
    plate(p, blue, y=0, h=.06, cut=.04); ring(p, .045, ice, y=-.055, h=.012, cut=.006); q = inset(p,.05); ring(q, .10, pale, y=-.05, h=.09, cut=.035); plate(inset(p,.15), dark, y=-.05, h=.04, cut=.04, dome=.06, centre=(0,0))
    plate([(0,.64),(.13,.80),(0,1.08),(-.13,.80)], ice, y=-.06, h=.05, cut=.04, dome=.05); ring([(0,.56),(.19,.80),(0,1.14),(-.19,.80)], .05, pale, y=-.05, h=.07, cut=.02)
    text('B',1.12,metal('bl','d4ecfb',wear='ffffff',rough=.2,grime=.2,tint2='8fb9d8',bump=.02,lit=.75),z=-.02,y=-.20); mark(s,pale,pale)
def A(s):
    red = metal('red','8e1420',wear='ff8d6a',rough=.24,grime=.5,tint2='2c040a',met=.85); gold = metal('gold','d59a3a',wear='fff0bd',rough=.22,grime=.4,tint2='7a430e'); dark = metal('dk','2a0b0f',wear='54262a',rough=.38,lit=.6); hot = metal('hot','ff4a1c',glow=4.2)
    halo('ff3312',1.0,1.18,inner=.35)
    mirror(lambda k: (blade((k*.22,.30),(k*.80,1.12),.24,gold,y=.18,h=.10,bow=-k*.06), blade((k*.36,.06),(k*1.13,.80),.30,red,y=.14,h=.11,bow=-k*.09), blade((k*.42,-.16),(k*1.14,.32),.24,gold,y=.10,h=.10,bow=-k*.07), blade((k*.40,-.36),(k*1.06,-.10),.24,red,y=.07,h=.10,bow=-k*.05), blade((k*.26,-.62),(k*.80,-.56),.20,gold,y=.05,h=.08,bow=-k*.05)))
    p = [(0,-1.06),(.26,-.78),(.60,-.22),(.64,.30),(.40,.66),(.16,.58),(0,.72),(-.16,.58),(-.40,.66),(-.64,.30),(-.60,-.22),(-.26,-.78)]
    plate(p, gold, y=0, h=.06, cut=.04); ring(inset(p,.02), .10, gold, y=-.05, h=.10, cut=.035); ring(inset(p,.115), .035, hot, y=-.06, h=.02, cut=.008); plate(inset(p,.145), dark, y=-.06, h=.04, cut=.03, dome=.06, centre=(0,-.05))
    plate([(0,.62),(.15,.84),(0,1.14),(-.15,.84)], red, y=-.10, h=.07, cut=.04, dome=.06); ring([(0,.54),(.21,.84),(0,1.20),(-.21,.84)], .055, gold, y=-.08, h=.09, cut=.02)
    text('A',1.08,metal('al','ffd98a',wear='fffbe6',rough=.18,grime=.2,tint2='d99a44',bump=.02,lit=.75),z=-.08,y=-.22); mark(s,gold,gold)
def S(tier):
    """a black sun: tier 0 S, 1 S1, 2 S10, 3 S50, 4 S100"""
    white = metal('white','efe2c4',wear='ffffff',rough=.16,grime=.25,tint2='c79a52'); gold = metal('gold','e0a440',wear='fff4cc',rough=.18,grime=.3,tint2='8a4e12'); dark = metal('dk','140e0a',wear='4a3b26',rough=.30,lit=.6); fire = metal('fire','ffb84a',glow=7); core = metal('core','fff0c8',glow=9)
    up = .10 if tier else .02; red = metal('red','a01420',wear='ff9a70',rough=.22,grime=.4,tint2='3a040c',met=.85); hot = metal('hot','ff3a14',glow=5)
    # Every step adds a layer: lower laurel, wings, a second pair with a crown, then all of it burning.
    halo(('ff9a2a','ff9a2a','ffa63a','ffa63a','ff5a24')[tier],(1.5,1.5,1.9,2.2,3.0)[tier],1.14,inner=.50,z=up,fall=(1.8,1.8,1.7,1.6,1.4)[tier])
    n = (12,12,12,10,10)[tier]
    for i in range(n):
        a = pi/2+2*pi*i/n; big = i%2 == 0; r1 = (1.02 if big else .84)-(.06 if tier >= 2 else 0)
        blade((.50*cos(a),up+.50*sin(a)), (r1*cos(a),up+r1*sin(a)), .22 if big else .15, white if big else gold, y=.16 if big else .20, h=.09, base=.7)
    if tier == 0 or tier == 1: mirror(lambda k: (blade((k*.30,up-.62),(k*.98,up-.12),.24,gold,y=.02,h=.10,bow=-k*.20),))
    if tier >= 2:
        ring(circle(.80,96,z=up), .040, gold, y=.04, h=.03, cut=.01)
        mirror(lambda k: (blade((k*.46,up-.20),(k*1.12,up+.74),.28,white,y=.03,h=.12,bow=-k*.15), blade((k*.42,up-.46),(k*1.10,up+.24),.25,red if tier == 4 else gold,y=0,h=.11,bow=-k*.14)))
    if tier >= 3:
        mirror(lambda k: (blade((k*.38,up-.58),(k*1.02,up-.14),.22,white,y=-.03,h=.11,bow=-k*.13),))
        for i,(x,t) in enumerate(((0,1.13),(-.27,1.02),(.27,1.02))): blade((x*.75,.60),(x,t),.20,(hot if tier == 4 else gold) if i == 0 else white,y=-.05,h=.11,base=.6)
    if tier >= 4:
        for x,t in ((-.50,.92),(.50,.92)): blade((x*.78,.52),(x,t),.17,red,y=-.03,h=.10,base=.6)
        for x,t in ((-.13,.90),(.13,.90)): blade((x*.8,.60),(x,t),.11,gold,y=-.08,h=.09,base=.6)
        ring(circle(.735,96,z=up), .040, hot, y=-.02, h=.03, cut=.012)
    ring(circle(.665,96,z=up), .055, core, y=-.03, h=.03, cut=.015); ring(circle(.62,96,z=up), .10, gold, y=-.05, h=.10, cut=.035); disc(.53, dark, y=-.06, h=.04, cut=.05, dome=.05, z=up)
    text('S',1.06,metal('sl','ffd27a',wear='fff6dc',rough=.14,grime=.2,tint2='f0b850',bump=.02,lit=1.1),z=up,y=-.22,bevel=.022)
    if tier:
        # The number is written here by the game.
        p = [(-.50,-.62),(-.42,-.50),(.42,-.50),(.50,-.62),(.50,-.78),(.36,-.92),(-.36,-.92),(-.50,-.78)]
        plate(p, metal('plq','0a0a0c',wear='3a3020',rough=.45,bump=.02,grime=.2), y=-.30, h=.02, cut=.02, back=.25); ring(p, .045, gold, y=-.32, h=.05, cut=.014)
        plate([(0,-.88),(.10,-.96),(0,-1.08),(-.10,-.96)], fire, y=-.33, h=.03, cut=.03, dome=.03)
def level(t):
    """hexagon with a flat empty face: never mistaken for a rank"""
    col, wear, line = (('55636c','b9cbd4','7fe6d8'),('3c6f78','a8ecec','4ff0e0'),('2c8a86','c8fff4','7dfff0'),('c9d8d6','ffffff','a8fff6'))[t-1]
    m = metal('m',col,wear=wear,rough=.32,grime=.5,tint2='1a2a30'); d = metal('d','10262b',wear='2c464c',rough=.45,bump=.03,grime=.2,lit=.7); g = metal('g',line,glow=1.6+.9*t)
    hexa = lambda r, z=0: [(r*cos(pi/6+pi/3*i), z+r*sin(pi/6+pi/3*i)) for i in range(6)]
    if t > 1: halo('38e0d0',.35+.18*t,1.12,inner=.5)
    if t >= 3:
        for i in range(6): a = pi/2+pi/3*i; plate([(1.06*cos(a)+.13*cos(a+pi/2),1.06*sin(a)+.13*sin(a+pi/2)),(.86*cos(a)+.24*cos(a+pi/2),.86*sin(a)+.24*sin(a+pi/2)),(.86*cos(a)-.24*cos(a+pi/2),.86*sin(a)-.24*sin(a+pi/2)),(1.06*cos(a)-.13*cos(a+pi/2),1.06*sin(a)-.13*sin(a+pi/2))], m, y=.02, h=.06, cut=.03)
    if t >= 2:
        for i in range(6): a = pi/6+pi/3*i; plate([((.90+.16*(t>3))*cos(a+o*.12)*s,(.90+.16*(t>3))*sin(a+o*.12)*s) for o,s in ((-1,1),(1,1),(.8,.86),(-.8,.86))], m, y=-.04, h=.06, cut=.02)
    plate(hexa(.92), m, y=0, h=.07, cut=.06); ring(hexa(.80), .035, g, y=-.075, h=.012, cut=.006); plate(hexa(.755), d, y=-.07, h=.03, cut=.05)
jobs = {}
for f,n in ((D,'D'),(C,'C'),(B,'B'),(A,'A')):
    for s,e in ((0,''),(-1,'_minus'),(1,'_plus')): jobs['rank_'+n+e] = (f,s)
for t,e in enumerate(('S','S1','S10','S50','S100')): jobs['rank_'+e] = (S,t)
for t in range(1,5): jobs[f'level_{t}'] = (level,t)
for name,(f,a) in jobs.items():
    if only and name not in only: continue
    reset(); f(a); render(f'{out}/{name}.png'); print('done', name)
