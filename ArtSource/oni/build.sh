#!/bin/bash
# build.sh: the whole way from code to deliver files (about 20 minutes on a GPU). Needs bash, python with numpy, Blender 5.2 (BLENDER=path)
set -e; cd "$(dirname "$0")"; R="$(pwd -W 2>/dev/null || pwd)"; export HD_BL="$R/bl.sh" ONI_OUT="${ONI_OUT:-$R/deliver}" BL_LINES=60; Z="$R/ArtSource/zealot-hd"; mkdir -p "$ONI_OUT/Tex" "$ONI_OUT/Raw" "$Z/out/anim"
python "$Z/assemble.py" --nocheck --views none                    # build every part
for s in list low; do bash bl.sh "$Z/game/$s.py"; done            # light mesh, texture layout
bash bl.sh "$Z/game/bake.py" a 1,3,5,7,9,11,13 4096; bash bl.sh "$Z/game/bake.py" b 0,2,4,6,8,10,12 4096
python "$Z/game/maps.py" "$ONI_OUT/Raw" 1.9; bash bl.sh "$R/../zealots/grade.py" "$ONI_OUT/Raw" "$ONI_OUT/Tex" Oni; cp "$ONI_OUT/Raw/Hunter_Oni_Normal.png" "$ONI_OUT/Raw/Hunter_Oni_Mask.png" "$ONI_OUT/Tex/"
bash bl.sh "$R/../zealots/zones.py" "$Z/game" Oni "$ONI_OUT/Tex"  # which part takes which chroma colour
bash bl.sh "$Z/game/final.py" "$R/ArtSource/art-units/Hunter_Oni_mesh.blend"; bash bl.sh "$R/ArtSource/art-units/oni.py" ae       # skinned mesh, clips, FBX
