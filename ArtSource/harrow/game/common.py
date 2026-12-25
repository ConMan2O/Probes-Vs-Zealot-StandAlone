"""loads the finished parts (out/cache/p_*.blend) and hangs them on Harrow's skeleton"""
import sys, os; sys.dont_write_bytecode = True
G = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); H = os.path.dirname(G); R = os.path.dirname(os.path.dirname(H)); sys.path[:0] = [G, H, H+'/parts', H+'/../art-common']
import hd, sk, ac, bpy, numpy as np
PARTS = ('body', 'head', 'limbs', 'shoulders', 'cloth', 'scythe')
bone_of = lambda o: 'soft' if o.get('bones') == 'weights' else o['bone']
def sheen(): import rag; rag._sheen()
class Figure:
    def __init__(s, parts=PARTS):
        import look; hd.reset(); s.objs = []
        for p in parts: s.objs += look.load(p)
        d = bpy.data.objects.new('HD', bpy.data.meshes.new('HD')); bpy.context.scene.collection.objects.link(d); s.arm = ac.rig(d, sk.BONES, 'Harrow'); bpy.data.objects.remove(d); s.arm.hide_render = True
        for o in s.objs:
            if o.get('bones') == 'weights': o.parent = s.arm; m = o.modifiers.new('Armature', 'ARMATURE'); m.object = s.arm
            else: b = s.arm.data.bones[o['bone']]; o.parent = s.arm; o.parent_type = 'BONE'; o.parent_bone = o['bone']; o.matrix_parent_inverse = (b.matrix_local@hd.Matrix.Translation((0, b.length, 0))).inverted()
        bpy.context.view_layer.update()
    def pose(s, name):
        """bind or clip@frame"""
        import harrow; n, _, f = name.partition('@'); f = int(f or 0); P = ac.Pose(s.arm)
        if n != 'bind': fr, fn = next((c[1], c[2]) for c in harrow.CLIPS if c[0].lower() == n); fn(P, f/fr, f)
        for b in P.b: pb = s.arm.pose.bones[b]; pb.rotation_mode = 'QUATERNION'; pb.location, pb.rotation_quaternion, pb.scale = P.basis(b)
        bpy.context.view_layer.update(); return P
