#!/bin/bash
# light mesh -> bake in two halves -> textures -> skinned mesh
D="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"; B="bash ${BL:-$D/blender.sh}"; T="${1:-$D/../../Tex}"
rm -f $D/game/low.blend $D/game/raw_*.npz
$B $D/game/low.py 2>&1 | grep "^\[\|Error"
[ -f $D/game/low.blend ] || { echo "low.py failed"; exit 1; }
$B $D/game/bake.py a 0,3,4,6,8 4096 2>&1 | grep -i "error"
$B $D/game/bake.py b 1,2,5,7,9,10,11,12 4096 2>&1 | grep -i "error"
tail -n 2 $D/game/log_a.txt $D/game/log_b.txt
mkdir -p "$T"; python $D/game/maps.py "$T" 1.9
$B $D/game/final.py $D/game/Hunter_Harrow_mesh.blend 2>&1 | grep -v WARN | tail -50
