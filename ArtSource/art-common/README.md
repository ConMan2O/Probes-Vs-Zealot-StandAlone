# art-common (`import ac`) - shared material / mesh / bake / rig / export / render kit
```python
import sys; sys.path.insert(0, r"C:\Users\maker\Desktop\PvZStandAlone\ArtSource\art-common"); import ac
k = ac.Kit("Turret", seed=1)          # empties scene
# all shapes: (role, bone, ..., loc=(x,y,z), rot=(degX,degY,degZ), bevel=m, segs=1, mirror=False, detail=True)
# mirror=True also makes the -X copy, bone suffix _L -> _R, and SHARES its UVs (double texel density). Model on +X = _L.
k.box  (role, bone, (sx,sy,sz), loc, rot, bevel, taper=(tx,ty), shear=(x,y))   # taper: scale of top face vs bottom
k.cyl  (role, bone, r, depth, loc, rot, bevel, r2=None, verts=20, axis='Z')     # axis X/Y/Z
k.ring (role, bone, r_out, r_in, depth, loc, rot, bevel, verts=28, axis='Z', arc=(0,360))
k.prism(role, bone, [(x,y)...], depth, loc, rot, bevel, axis='Y', scale2=1)     # extruded polygon; axis = extrude direction; pts are (x,z) for Y, (y,z) for X, (x,y) for Z
k.lathe(role, bone, [(r,z)...], loc, rot, verts=20, axis='Z')                   # revolved profile
k.sphere(role, bone, r, loc, rot, scale=(1,1,1), seg=16)
k.tube (role, bone, [(x,y,z)...], r, verts=8, smooth=True)                      # cable / pipe through points
k.mesh (role, bone, verts, faces, loc, rot, bevel)
k.shell(role, bone, [(z,rx,ry,a0,a1[,yoff[,xoff]])...], th, n)                # curved wraparound armour plate; angle 0 = front, 90 = +X
k.along(a,b)  # context manager: local +Z runs a->b, +X outward (limbs, barrels)
k.adopt(obj, role, bone, mirror=False)                                          # any object of your own
k.group(rot=, loc=, scale=)  # context manager: `with k.group(rot=(0,0,90)): ...` transforms everything inside (nestable)
obj = k.build()                        # join -> triangulate -> weighted normals -> vertex groups -> UV pack (mirrors overlap at u+1)
ac.bake(obj, "Turret", size=2048)      # -> Tex/Turret_{BaseColor,Normal,Mask,Emission}.png + swaps to one material "Turret_Atlas". Hold gpu lock.
arm = ac.rig(obj, {"Root":((0,0,0),(0,0,.2),None), "Yaw":((0,0,.4),(0,0,.6),"Root"), ...})   # head, tail, parent; rigid weights
ac.action(arm, "Attack", frames, fn, loop=False)   # fn(P, t, f): t 0..1; P.rot(bone,x,y,z) degrees in MODEL axes, P.loc(bone,x,y,z), P.scale(bone,s | (x,y,z)), P.ik(...)
ac.curve(t, [(0,0),(.2,1,'out'),(1,0)])            # keyed easing helper: 'smooth','lin','in','out','back','hold'
ac.save("art-defence","Turret"); ac.export_fbx("Turret", arm, obj)
ac.shot(path, target=(0,0,.5), dist=4, az=35, el=25); ac.shot_rts(path, objs...); ac.turntable(path); ac.sheet(path, arm, "Attack", n=8)
```
Roles: porcelain teal hull | carbon vermilion | titanium gold | dark_metal steel rubber copper | white_paint hazard vent glass |
glow_cyan glow_ember glow_hot glow_violet glow_gold glow_white glow_red glow_green (value = emissive map; `ac.GLOW` for strength).

## Checking animation after export
`ac.verify` checks scale, takes and weights only, not motion. Blender's FBX importer marks only-child bones as connected, and connected bones ignore translation, so re-imported clips look as if bodies never drop. The FBX is right. Clear `use_connect` on the imported edit bones before rendering or measuring; `art-units/fbxcheck.py` does this and compares each clip with its .blend.
