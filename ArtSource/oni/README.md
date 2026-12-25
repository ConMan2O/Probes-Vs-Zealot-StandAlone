# Oni: source
`BLENDER=/path/to/blender bash build.sh` rebuilds everything into `deliver/`.

- `ArtSource/zealot-hd/parts/`: the figure, built from code. `okit` materials, scales, ropes; `kabuto` helmet and mask; `bushi` body armour and arms; `hakama` trousers, skirt panels, rope belt, scabbards; `ashi` greaves and boots; `katana` sword. `undersuit` and `gauntlets` are shared with the knight.
- `hd.py`: modelling library. `assemble.py`: puts the parts on the skeleton, collision report, studio pictures (`--help`).
- `game/`: `low` light mesh, `bake`, `maps` textures (TUNE = brightness per material), `final` skinned mesh, `zoom` close looks, `sheet` contact sheet.
- `ArtSource/art-units/oni.py`: bones, all nine clips, FBX export, portrait. The sword is aimed first, both hands follow by IK.

Glow colour ff2850. Move is made for 4.1 m/s.
`ArtSource/art-units/oni_blade.py` broadens the blade once, between `final` and `oni`. The textures in the game also went through `../zealots/grade.py`.
