"""Runner on SeatDriver + miners on Seat0.., view's rider sizes and facing. blender -b -P riders.py -- <vehicle> [clip frame] [raw .blend]"""
import sys, bpy
sys.path.insert(0, (__import__('os').path.abspath(__file__).replace(chr(92),'/').split('/ArtSource/')[0]+"/ArtSource/art-common"))
import ac
from mathutils import Matrix
from math import radians
A = (__import__('os').path.abspath(__file__).replace(chr(92),'/').split('/ArtSource/')[0]+"/ArtSource/"); D = (__import__('tempfile').gettempdir().replace(chr(92),'/')+"/nightfall/scratchpad/art-defence/")
v = sys.argv[sys.argv.index('--')+1]; R = {}
for n in ('Runner', 'Miner'):
    bpy.ops.wm.open_mainfile(filepath=A+'art-units/'+n+'.blend'); ob = bpy.data.objects[n]; arm = ob.find_armature(); ac.use(arm, 'Ride', 0)
    m = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); m.transform(ob.matrix_world); m.name = 'R_'+n
    bpy.ops.file.make_paths_absolute()
    print('BOX', n, [(round(min(q.co[i] for q in m.vertices), 3), round(max(q.co[i] for q in m.vertices), 3)) for i in range(3)])
    bpy.data.libraries.write(D+'r_'+n+'.blend', {m}, fake_user=True)
bpy.ops.wm.open_mainfile(filepath=A+'art-defence/'+v+'.blend'); arm = bpy.data.objects[v].find_armature(); ac.use(arm, 'Idle', 0)
for n in ('Runner', 'Miner'):
    with bpy.data.libraries.load(D+'r_'+n+'.blend') as (a, b): b.meshes = ['R_'+n]
    R[n] = b.meshes[0]
for b in arm.data.bones:
    if not b.name.startswith('Seat'): continue
    p = arm.matrix_world@arm.pose.bones[b.name].head; run = b.name == 'SeatDriver'; o = bpy.data.objects.new('rider', R['Runner' if run else 'Miner'])
    yaw = 0 if run or v == 'TransportCar' else 90 if p.x < 0 else -90
    o.matrix_world = Matrix.Translation(p)@Matrix.Rotation(radians(yaw), 4, 'Z')@Matrix.Scale(.8 if run else .85, 4); bpy.context.collection.objects.link(o)
d = {'TransportCar': 2.9, 'TransportTruck': 4.2, 'TransportTrain': 6.4}[v]; c = (0, 0, .55)
ac.tiles(D+'ride_'+v+'.png', [(c, d, 35, 32), (c, d, 0, 53), (c, d, 90, 8), (c, d, 215, 35)], 850, 650, 2)
