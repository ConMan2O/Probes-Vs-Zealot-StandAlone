#!/bin/bash
# light mesh -> bake -> maps -> skinned mesh. BL = the command that runs a Blender script headless
H="$(cd "$(dirname "$0")/.." && (pwd -W 2>/dev/null || pwd))"; BL="${BL:?set BL to a command that runs: blender -b --factory-startup -P SCRIPT -- ARGS}"
[ "$1" = low ] && { $BL $H/game/list.py && $BL $H/game/low.py; }
$BL $H/game/bake.py a 0,1,4 && $BL $H/game/bake.py b 2,3,5,6 && mkdir -p $H/../../deliver/Tex $H/../art-units && python $H/game/maps.py $H/../../deliver/Tex && $BL $H/game/final.py $H/../art-units/Hunter_Anvil_mesh.blend
