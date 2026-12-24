"""Portrait frames, profile banners and the title tag. bl.sh wear.py <out folder> [names]"""
import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rk import *
out = sys.argv[sys.argv.index('--')+1]; only = sys.argv[sys.argv.index('--')+2:]
def sq(r, c=.14): return [(-r+c,-r),(r-c,-r),(r,-r+c),(r,r-c),(r-c,r),(-r+c,r),(-r,r-c),(-r,-r+c)]
def corners(f):
    for x in (-1,1):
        for z in (-1,1): f(x,z)
def bracket(x, z, a, w, r, mat, y=0, h=.08):
    """L shaped corner piece"""
    p = [(r-a,r),(r-.10,r),(r,r-.10),(r,r-a),(r-w,r-a+w*.6),(r-w,r-w),(r-a+w*.6,r-w)]; plate([(x*u,z*v) for u,v in p], mat, y=y, h=h, cut=.03)
def frame(k):
    steel = metal('steel','65717b',wear='c4ced6',rough=.36,grime=.5,lit=.12); dark = metal('dk','262d34',wear='66727d',rough=.45,lit=.1)
    if k == 'plain': ring(sq(.97), .10, metal('p','39434c',wear='7d8a95',rough=.45,lit=.15), h=.05, cut=.03)
    if k == 'steel':
        ring(sq(.95), .11, dark, h=.05, cut=.03); corners(lambda x,z: bracket(x,z,.50,.17,1.03,steel,y=-.05)); corners(lambda x,z: bolt(x*.88,z*.88,.045,steel,y=-.13))
    if k == 'brass':
        br = metal('br','b98238',wear='ffe0a0',rough=.28,grime=.5,tint2='5a340e',lit=.15); ring(sq(.95), .12, br, h=.07, cut=.035); ring(sq(.90), .03, dark, y=-.07, h=.02, cut=.008)
        for a in range(4): t = pi/2*a; plate([(c*cos(t)-s*sin(t),c*sin(t)+s*cos(t)) for c,s in ((-.20,.86),(.20,.86),(.12,1.04),(0,1.09),(-.12,1.04))], br, y=-.07, h=.07, cut=.035)
        corners(lambda x,z: bolt(x*.86,z*.86,.06,dark,y=-.08))
    if k == 'ice':
        ic = metal('ic','8fbdd8',wear='f4fcff',rough=.18,grime=.4,tint2='2f6488',lit=.2); g = metal('g','58c8ff',glow=3); halo('2f9dff',.5,1.14,inner=.86,hole=True)
        ring(sq(.94), .11, metal('ib','2d5470',wear='a8d8f2',rough=.28,lit=.15), h=.05, cut=.03); ring(sq(.90), .025, g, y=-.055, h=.012, cut=.005)
        corners(lambda x,z: (blade((x*.80,z*.84),(x*1.10,z*1.10),.20,ic,y=-.08), blade((x*.94,z*.80),(x*1.04,z*.30),.13,ic,y=-.08), blade((x*.80,z*.94),(x*.30,z*1.04),.13,ic,y=-.08)))
    if k == 'fang':
        iron = metal('fi','3f3a3a',wear='a59a94',rough=.38,grime=.6,tint2='1c1212',lit=.12); bone = metal('bn','c9b793',wear='fff6df',rough=.4,met=.25,grime=.5,tint2='6a4a30',lit=.12); r = metal('fr','ff3b1e',glow=3)
        ring(sq(.95), .13, iron, h=.07, cut=.04); ring(sq(.885), .02, r, y=-.075, h=.01, cut=.004)
        for x in (-1,1):
            blade((x*.94,.72),(x*.56,1.12),.24,bone,y=-.08,bow=-x*.10); blade((x*.96,-.70),(x*.62,-1.12),.20,bone,y=-.08,bow=x*.08); blade((x*.93,.30),(x*1.12,.72),.15,iron,y=-.06); blade((x*.93,-.30),(x*1.12,-.02),.13,iron,y=-.06)
        plate([(-.13,-.90),(.13,-.90),(0,-1.12)], bone, y=-.09, h=.05, cut=.03)
    if k == 'ember':
        bl = metal('eb','241a18',wear='8a5a44',rough=.3,lit=.1); go = metal('eg','d58a34',wear='ffe9b0',rough=.2,grime=.4,tint2='70340a',lit=.18); h = metal('eh','ff5a1c',glow=5); halo('ff4a12',.7,1.14,inner=.86,hole=True)
        ring(sq(.95), .13, bl, h=.07, cut=.035); ring(sq(.90), .035, h, y=-.075, h=.015, cut=.006)
        corners(lambda x,z: (bracket(x,z,.42,.15,1.02,go,y=-.08), blade((x*.90,z*.90),(x*1.13,z*1.13),.16,go,y=-.14)))
        for s in (-1,1): plate([(-.10,s*.86),(0,s*.78),(.10,s*.86),(0,s*1.08)], go, y=-.09, h=.07, cut=.03, dome=.03)
    if k == 'night':
        wh = metal('nw','efe0bc',wear='ffffff',rough=.16,grime=.3,tint2='c08a40',lit=.25); go = metal('ng','e0a440',wear='fff4cc',rough=.2,grime=.4,tint2='8a4e12',lit=.18); c = metal('nc','fff0c8',glow=7); halo('ff9a2a',.9,1.14,inner=.86,hole=True)
        ring(sq(.94), .12, metal('nd','15100c',wear='7a6238',rough=.3,lit=.1), h=.06, cut=.035); ring(sq(.925), .03, c, y=-.065, h=.012, cut=.005); ring(sq(.85), .028, go, y=-.06, h=.04, cut=.01)
        for i in range(24):
            a = pi/12*i; t = 1/max(abs(cos(a)),abs(sin(a))); L = min(1.10, .98+.12*(i%2 == 0)); blade((.86*t*cos(a),.86*t*sin(a)),(min(1.13,max(-1.13,t*L*cos(a))),min(1.13,max(-1.13,t*L*sin(a)))),.10 if i%2 else .15,wh if i%2 == 0 else go,y=-.04)
        x = .0; ring(circle(.15,48,0,.98), .035, c, y=-.16, h=.02, cut=.008); disc(.12, metal('nx','070508',rough=.3), y=-.16, z=.98)
def sky(top, low, glow, at=(0,0), size=1.5, power=1.0):
    m = bpy.data.materials.new('sky'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = lambda k: t.nodes.new('ShaderNode'+k); L = t.links
    co = N('TexCoord'); sp = N('SeparateXYZ'); L.new(co.outputs['Object'], sp.inputs[0]); mr = N('MapRange'); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1; L.new(sp.outputs['Z'], mr.inputs[0])
    cr = N('ValToRGB'); cr.color_ramp.elements[0].color = lin(low); cr.color_ramp.elements[1].color = lin(top); L.new(mr.outputs[0], cr.inputs[0])
    no = N('TexNoise'); no.inputs['Scale'].default_value = 1.6; no.inputs['Detail'].default_value = 8; no.inputs['Distortion'].default_value = .6; mp = N('Mapping'); mp.inputs['Scale'].default_value = (.55,1,1.9); L.new(co.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], no.inputs['Vector'])
    nr = N('MapRange'); nr.inputs[1].default_value = .35; nr.inputs[2].default_value = .75; nr.inputs[3].default_value = .35; nr.inputs[4].default_value = 1.7; L.new(no.outputs[0], nr.inputs[0])
    mu = N('Mix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; L.new(cr.outputs[0], mu.inputs[6]); L.new(nr.outputs[0], mu.inputs[7])
    em = N('Emission'); em.inputs[1].default_value = 1; o = N('OutputMaterial'); L.new(mu.outputs[2], em.inputs[0]); L.new(em.outputs[0], o.inputs[0])
    _add('sky', [(-6,4,-2),(6,4,-2),(6,4,2),(-6,4,2)], [(0,1,2,3)], m); halo(glow, power, size, y=3.6, x=at[0], z=at[1])
def flat(name, col, k=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0,0,0,1); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; b.inputs['Emission Color'].default_value = lin(col); b.inputs['Emission Strength'].default_value = k; return m
def range_(rng, base, amp, step, mat, y, spire=0.):
    x = -4.2; p = [(4.3,-1.4),(-4.3,-1.4)]
    pts = []
    while x < 4.3: pts.append((x, base+rng.uniform(-1,1)*amp+(spire if rng.random() < .16 else 0))); x += step*rng.uniform(.5,1.5)
    _add('range', [(px,y,pz) for px,pz in p+pts], [tuple(range(len(p+pts)))], mat)
from rk import _add
def banner(k):
    r = random.Random(hash(k) and sum(map(ord,k)))
    if k == 'dusk':
        sky('150f18','8a2f12','ff6a24',(1.7,-.35),1.7,1.6); disc(.34, flat('sun','ffb070',2.4), y=3, x=1.7, z=-.18)
        for i,(c,b,a,y) in enumerate((('4a1f18',-.28,.16,2.6),('26110f',-.50,.14,2.2),('0c0709',-.74,.10,1.8))): range_(r,b,a,.24,flat('r%d'%i,c),y,spire=.22 if i < 2 else 0)
        for x in (-.2,.35): plate([(x-.05,-1.2),(x+.05,-1.2),(x+.03,.55),(x-.02,.62)], flat('t','12090b'), y=2.4)
    if k == 'foundry':
        sky('0d1216','3a1a0c','ff5a18',(1.4,-.8),1.9,1.7); m = [flat('f%d'%i,c) for i,c in enumerate(('2a1712','170e0c','090706'))]
        for j in range(3):
            x = -4.0
            while x < 4: w = r.uniform(.14,.42); h = r.uniform(-.1,.75)-j*.32; plate([(x,-1.3),(x+w,-1.3),(x+w*.9,h),(x+w*.1,h)], m[j], y=2.8-j*.4); (r.random() < .5) and plate([(x+w*.3,h),(x+w*.5,h),(x+w*.48,h+.35),(x+w*.32,h+.35)], m[j], y=2.8-j*.4); x += w*r.uniform(.8,1.7)
        g = flat('lamp','ff8a3a',5)
        for _ in range(46): x = r.uniform(-3.8,3.8); z = r.uniform(-.85,.15); plate([(x,z),(x+.03,z),(x+.03,z+.05),(x,z+.05)], g, y=1.7, h=.01, cut=.004)
    if k == 'glacier':
        sky('0a1622','2f6a8c','9fe4ff',(1.5,.1),1.6,1.0); range_(r,-.25,.3,.35,flat('g1','1d4a66'),3); ic = metal('ic','6fb0d6',wear='ffffff',rough=.2,grime=.5,tint2='15415e',lit=.25)
        for i in range(26): x = -3.9+i*.31+r.uniform(-.1,.1); blade((x,-1.25),(x+r.uniform(-.28,.28),r.uniform(-.55,.62)),r.uniform(.24,.46),ic,y=1.6-r.random()*.6,h=.16)
    if k == 'storm':
        sky('090d18','24304c','8fb4ff',(1.35,.55),1.7,1.5); range_(r,-.62,.14,.2,flat('s1','070a12'),2,spire=.2); b = flat('bolt','dfeaff',14)
        def bolt_(x,z,dx,w,n):
            for _ in range(n):
                nx = x+dx+r.uniform(-.17,.17); nz = z-r.uniform(.14,.26); plate([(x-w,z),(x+w,z),(nx+w*.85,nz),(nx-w*.85,nz)], b, y=2.5, h=.004, cut=.001); (r.random() < .35 and w > .01) and bolt_(nx,nz,r.choice((-.13,.13)),w*.45,3); x, z = nx, nz
        bolt_(1.30,1.05,-.02,.022,9); bolt_(2.75,1.05,.05,.012,7)
    if k == 'rift':
        sky('07131a','0d2f38','35f0e0',(1.3,.0),1.8,1.4); g = flat('crack','a8fff4',10); rock = metal('rk','1e2c33',wear='6f8c96',rough=.6,met=.2,grime=.8,lit=.05)
        x = 1.0; up = []; lo = []
        for i in range(13): z = 1.1-i*.18; w = .075*sin(pi*(i+.6)/13.5)+.006; c = 1.3+r.uniform(-.13,.13); up.append((c+w,z)); lo.append((c-w,z))
        plate(up+lo[::-1], g, y=2.4, h=.01, cut=.003)
        for _ in range(44):
            a = r.uniform(0,2*pi); q = r.uniform(.35,2.6); x = 1.3+q*cos(a)*1.3; z = q*sin(a)*.55; s = r.uniform(.04,.17); n = r.randint(4,6); plate([(x+s*r.uniform(.6,1)*cos(2*pi*i/n+a),z+s*r.uniform(.6,1)*sin(2*pi*i/n+a)) for i in range(n)], rock, y=r.uniform(.8,2), h=.05, cut=.02, dome=.05)
    if k == 'crown':
        sky('0a0608','2c1608','ffa040',(1.4,.0),2.0,1.5); w = metal('cw','efe0bc',wear='ffffff',rough=.18,grime=.3,tint2='b07a34',lit=.3); go = metal('cg','d8983c',wear='fff0c0',rough=.2,lit=.2)
        for i in range(28): a = 2*pi*i/28; L = 1.35 if i%2 == 0 else .98; blade((1.4+.58*cos(a),.58*sin(a)),(1.4+L*cos(a),L*sin(a)),.15,w if i%2 == 0 else go,y=2)
        ring(circle(.66,96,1.4,0), .05, flat('co','ffe6b0',9), y=1.6, h=.03, cut=.01); ring(circle(.61,96,1.4,0), .07, go, y=1.5, h=.08, cut=.03); disc(.55, metal('cd','060407',rough=.3), y=1.5, x=1.4)
def tag():
    br = metal('br','8f9aa5',wear='f0f6fa',rough=.3,grime=.4,lit=.15); dk = metal('dk','10181e',wear='3a4650',rough=.45,lit=.5); g = metal('g','ffc860',glow=2.5)
    p = [(-1.0,-.36),(1.0,-.36),(1.1,0),(1.0,.36),(-1.0,.36),(-1.1,0)]; plate(p, dk, h=.03); ring(p, .09, br, y=-.03, h=.07, cut=.03)
    star = [(z*cos(pi/2+pi/4*i), z*sin(pi/2+pi/4*i)) for i,z in ((i,.25 if i%2 == 0 else .10) for i in range(8))]; plate(star, g, y=-.06, h=.05, cut=.02, dome=.03)
    for s in (-1,1): plate([(s*.38,-.05),(s*.80,-.05),(s*.80,.05),(s*.38,.05)], br, y=-.05, h=.03, cut=.02)
for k in ('plain','steel','brass','ice','fang','ember','night'):
    if not only or 'frame_'+k in only: reset(384,384); frame(k); render(f'{out}/frame_{k}.png')
for k in ('dusk','foundry','glacier','storm','rift','crown'):
    if not only or 'banner_'+k in only: reset(1000,260,span=7.7,samples=64,transparent=False); banner(k); render(f'{out}/banner_{k}.png')
if not only or 'title' in only: reset(256,256); tag(); render(f'{out}/title.png')
