"""Send exports to another project copy: set NF_ART_OUT to its root before calling Blender. Import right after ac."""
import os, ac
root = os.environ.get('NF_ART_OUT')
RES = (root or ac.ROOT)+'/Assets/Hunt/Art/Resources'; TEX = RES+'/Tex'
if root:
    def swap(f): f.__defaults__ = tuple(TEX if d == ac.TEX else RES if d == ac.RES else d for d in f.__defaults__)
    for f in (ac.bake, ac.finish, ac.atlas, ac.export_fbx, ac.verify): swap(f)
    ac.RES, ac.TEX = RES, TEX
