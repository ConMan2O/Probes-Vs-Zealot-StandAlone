"""builds parts (cached), shows them. bl.sh assemble.py out=name parts=a,b views=front,three w=.. s=.."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; import hashlib, time, importlib
PARTS = ('torso', 'head', 'arms', 'legs', 'hammer'); CACHE = HERE+'/out/cache'
def cached(p, fresh=False):
    src = open(f'{HERE}/parts/{p}.py', 'rb').read()+open(HERE+'/kit.py', 'rb').read()+open(HERE+'/hd.py', 'rb').read().split(b'# ------------------------------------------------------------------ materials')[0]; f = f'{CACHE}/{p}_{hashlib.md5(src).hexdigest()[:10]}.blend'
    if os.path.exists(f): o = hd.load_objs(f, p)
    else:
        t = time.time(); o = importlib.import_module(p).build(); import glob; [os.remove(x) for x in glob.glob(f'{CACHE}/{p}_*.blend')]; hd.save_objs(f, o); print(p, 'built', round(time.time()-t, 1), 's', len(o), 'objects', sum(len(x.data.polygons) for x in o), 'faces')
    for x in o: x['part'] = p
    return o
def bone_of(o): return 'soft' if o.get('bones') == 'weights' else o['bone']
class Figure:
    def __init__(s, parts=PARTS):
        hd.reset(); s.objs = [o for p in parts for o in cached(p)]; s.arm = None
    def rig(s):
        import anim; s.arm = anim.skeleton(); s.anim = anim
        for o in s.objs:
            if bone_of(o) != 'soft': o.vertex_groups.clear(); g = o.vertex_groups.new(name=o['bone']); g.add(range(len(o.data.vertices)), 1, 'REPLACE')
            o.parent = s.arm; m = o.modifiers.new('A', 'ARMATURE'); m.object = s.arm
        return s
    def pose(s, name):
        """'bind' or 'Clip@frame'"""
        if not s.arm: s.rig()
        if name == 'bind':
            for pb in s.arm.pose.bones: pb.matrix_basis = Matrix.Identity(4)
        else: n, f = name.split('@'); s.anim.pose(s.arm, n, float(f))
        bpy.context.view_layer.update()
c1 = (0, 0, 1.06)
VW = dict(front=(c1, 6.2, 0, 3, 85), three=(c1, 6.2, -32, 8, 85), side=(c1, 6.2, 90, 3, 85), back=(c1, 6.2, 180, 5, 85), backq=(c1, 6.2, 148, 12, 85), game=(c1, 6.6, 0, 55, 85), head=((0, -.05, 1.83), 1.5, -20, 6, 85), headf=((0, -.05, 1.83), 1.3, 0, 2, 85), bust=((0, 0, 1.55), 3.1, -26, 8, 85), core=((0, -.2, 1.42), 1.9, 18, 4, 85), packv=((0, .3, 1.55), 2.6, 155, 18, 85), pel=((0, 0, .92), 2.4, -30, 4, 85),
 sho=((.5, 0, 1.6), 2.0, 50, 14, 85), arm=((.58, 0, 1.1), 2.2, 60, 5, 85), armf=((.58, 0, 1.0), 2.0, -10, 5, 85), hand=((.605, -.09, .80), 1.0, 40, 12, 85), hand2=((.605, -.09, .80), 1.0, -60, 5, 85), leg=((.26, 0, .45), 2.6, 35, 6, 85), legb=((.26, 0, .45), 2.6, 150, 6, 85), foot=((.28, -.1, .15), 1.5, 25, 22, 85), ham=((-.605, -.85, .76), 2.2, -60, 12, 85), ham2=((-.605, -.85, .76), 2.2, -130, 12, 85), hamt=((-.605, -.85, .76), 2.2, -30, 55, 85))
if __name__ == '__main__':
    a = dict(x.split('=') for x in sys.argv[sys.argv.index('--')+1:]); K = Figure(a.get('parts', ','.join(p for p in PARTS if os.path.exists(f'{HERE}/parts/{p}.py'))).split(',')); hd.stats(K.objs)
    if 'pose' in a: K.pose(a['pose'])
    w = int(a.get('w', 480)); hd.render(a.get('out', 'x')+'.png', None, [VW[v] for v in a.get('views', 'front,three,side,back').split(',')], w, int(a.get('h', w*1.35)), int(a.get('s', 40)), float(a.get('e', .4)))
