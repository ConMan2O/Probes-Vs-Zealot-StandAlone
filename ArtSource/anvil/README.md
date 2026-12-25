# Anvil

A siege engine in a sealed exo-suit with a two-handed forge hammer. Everything is built from code in headless Blender 5.2 (Cycles and EEVEE); nothing is modelled by hand.

`BL` below stands for `blender -b --factory-startup -P <script> --` followed by the arguments. Keep the folder layout: `ArtSource/anvil` next to `ArtSource/art-common` (the shared kit `ac.py`) and `ArtSource/art-units` (receives the skinned mesh). Output goes to `deliver/` beside `ArtSource/`.

1. `kit.py` holds the joints, the materials and the plate helpers on top of `hd.py`. `parts/*.py` build trunk, head, arms, legs and hammer (about 1.8 million faces).
   `BL assemble.py out=name views=front,game,ham pose=Idle@0` renders the film model.
2. `anim.py` holds the nine clips. The hammer is aimed in the world, the fists follow its haft with IK. `BL proxy.py clip=Attack,Move views=35:12,90:6` draws quick contact sheets, `BL check.py` prints size, foot slip, ground contact and the largest steps.
3. `game/all.sh low` makes the light mesh, bakes it in two halves, writes the four textures and the skinned mesh. Set the variable `BL` to the command that runs a Blender script.
4. `BL unit.py aeps` animates, checks, exports the FBX, draws the portrait and the overview sheet; `v` shows the baked mesh from all sides, `c <clips>` contact sheets.
5. `python clean.py <deliver folder>` takes file paths out of the FBX and the pictures. Run it after every export.
