# Harrow

The executioner Zealot, built from code. Blender 5.2, no window. Paths follow from the place of the scripts.

1. `harrow/look.py` builds the parts in `parts/` and draws them:
   `blender.sh look.py body,head,limbs,shoulders,cloth,scythe front,side,back 480 test`
   The finished parts (about 3.7 million faces) are cached in `harrow/out/cache`.
2. `harrow/bake.sh` makes the light mesh (`game/low.py`), bakes in two halves (`game/bake.py`), writes the textures
   (`game/maps.py`) and joins the skinned mesh `game/Hunter_Harrow_mesh.blend` (`game/final.py`).
3. `harrow/harrow.py <mesh.blend> <letters> [clips]` animates. Letters: `a` check grips and ground, `x` export the FBX,
   `p` portrait, `c` contact sheet, `v` views of the light mesh. Clip names draw contact sheets.
   `game/rough.py` makes a quick stand-in mesh for work on the animation.

`harrow/sk.py` holds the skeleton. The scythe hangs on the right hand; both hands are solved onto its haft in every frame.
Small helper scripts `run.sh` and `bake.sh` call `blender.sh`; set `BLENDER` to the program, `HARROW_OUT` to the target folder.
`art-common/ac.py` (rig, poses, export) is the shared library of the project.
