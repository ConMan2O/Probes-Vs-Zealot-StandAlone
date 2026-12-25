# The HD Zealot

The film-quality knight (about six million faces, built from code) and the steps that turn it into the game model.

1. `parts/*.py` build the thirteen parts, `assemble.py` puts them on the skeleton of `art-units/knight.py` (Blender, headless).
2. `game/list.py` lists the pieces, `game/low.py` makes the light mesh, throws away what is never seen and lays out one 4096 texture.
3. `game/bake.py a 1,3,5,7,9` and `game/bake.py b 0,2,4,6,8` bake colour, metal, roughness, occlusion, glow and relief.
4. `python game/maps.py <Tex folder>` writes the Unity textures, `game/final.py <art-units/Hunter_mesh.blend>` the skinned mesh.
5. `python game/skins.py <Tex folder>` recolours the eight suits. They share the body, the relief and the mask of the plain knight.
6. `art-units/knight.py base ae` animates and exports `Hunter.fbx`, `knight.py <suit> p` draws a portrait.
