# Oni: source
`BLENDER=/path/to/blender bash build.sh` rebuilds everything into `deliver/`.

- `ArtSource/zealot-hd/parts/`: the figure, built from code. `okit` and `omech` materials, scales, ropes, machinery; `kabuto` helmet, mask and visor; `bushi` body armour, core and scale shoulder; `arms` and `ashi` mechanical limbs; `hakama` skirt, trousers, belt and scabbard; `cape` torn cloak; `katana` burning sword. `gauntlets` and `undersuit` are shared with the knight.
- `hd.py`: modelling library. `assemble.py`: puts the parts on the skeleton, collision report, studio pictures (`--help`).
- `game/`: `low` light mesh, `bake`, `maps` textures (TUNE = brightness per material), `final` skinned mesh, `zoom` close looks.
- `ArtSource/art-units/oni.py`: all clips, FBX export. `oni_rig.py` holds the bones. The sword is aimed first, both hands follow by IK.

The line of the cutting edge is written down in `BladeEdge` in `HuntArt.cs`, where the heat of the blade hangs. Portraits are photographed in the game (`CareerShots`, part `faces`).
