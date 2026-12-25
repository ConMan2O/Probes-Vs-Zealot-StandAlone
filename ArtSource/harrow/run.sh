#!/bin/bash
# run.sh <steps> clips... : animate the rough mesh and print grip and ground errors
D="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"; M="${MESH:-$D/game/rough.blend}"
bash "${BL:-$D/blender.sh}" "$D/harrow.py" "$M" "$@" 2>&1 | grep -v "Saved\|WARN\|Read blend" | cut -c1-500
