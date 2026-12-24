"""review scenes at true game scale (AimCursor.ModelScale) from the saved .blend files. blender -b -P scene.py -- lineup|fort|convoy ..."""
import sys, random, bpy
sys.path.insert(0, (__import__('os').path.abspath(__file__).replace(chr(92),'/').split('/ArtSource/')[0]+"/ArtSource/art-common"))
import ac
from math import radians
D = (__import__('tempfile').gettempdir().replace(chr(92),'/')+"/nightfall/scratchpad/art-defence/")
bpy.ops.wm.read_factory_settings(use_empty=True); M = {}
def put(n, x, y, yaw=0, w=None):
    if n not in M:
        with bpy.data.libraries.load(f'{ac.ROOT}/ArtSource/art-defence/{n}.blend') as (a, b): b.objects = [o for o in a.objects if o == n]
        M[n] = b.objects[0].data
    o = bpy.data.objects.new(n, M[n]); o.location = (x, y, 0); o.rotation_euler = (0, 0, radians(yaw)); bpy.context.collection.objects.link(o)
    w = {'Gen': 4, 'Wal': 2, 'Tur': 2}.get(n[:3])
    if w: q = w*(1 if n[:4] == 'Wall' else .93); o.scale = (q, q, w**.5)
R = random.Random(5); wall = lambda n, x, y: put(n, x*2, y*2, 90*R.randrange(4))
for mode in sys.argv[sys.argv.index('--')+1:]:
    for o in list(bpy.data.objects):
        if o.name[:3] != 'AC_': bpy.data.objects.remove(o)
    if mode == 'lineup':
        for i in range(4): put('Wall'+(str(i+1) if i else ''), (i-1.5)*3.4, 5); put('Turret'+(str(i+1) if i else ''), (i-1.5)*3.4, 1.2)
        for i in range(3): put('Generator'+(str(i+1) if i else ''), (i-1)*4.8, -3.6)
        for n, x in (('TransportCar', -3.4), ('TransportTruck', 0), ('TransportTrain', 3.6)): put(n, x, -8.6)
        ac.shot(D+'scene_lineup.png', (0, -1.6, .6), 27, 14, 48, 35, 1500, 1500)
    if mode == 'fort':
        for i in range(-4, 5): wall('Wall%d' % (3 if i > 0 else 2), i, 1)
        for j in range(1, 5): wall('Wall2', -4, 1-j)
        for j in range(1, 4): wall('Wall4', 1, 1-j)
        for j in range(0, 4): wall('Wall3', 4, -j)
        for i in range(-3, -1): wall('Wall', i, -3)
        for n, x, y, a in (('Generator', -5, -1, 0), ('Generator3', 5, -1, 0), ('Turret', -6, -4, 20), ('Turret2', -2, -4, -25), ('Turret3', 4, -4.2, 30), ('Turret4', 6, -5.6, -15), ('TransportTruck', -.6, -.6, 25), ('TransportTrain', -.5, -8.2, 80), ('TransportCar', -4.4, -8.4, 60)): put(n, x, y, a)
        ac.shot(D+'scene_fort.png', (0, -2.2, .4), 27, 16, 50, 35, 1800, 1100)
        ac.shot_rts(D+'scene_fort_rts.png', (0, -2.2, .4), (1400, 900), 1)
