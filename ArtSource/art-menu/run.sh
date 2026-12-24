# run.sh <script.py> [args]: Blender under the shared GPU lock
S=C:/Users/maker/AppData/Local/Temp/claude/s/287424207824/scratchpad; cd "$(dirname "$0")"; f=$1; shift
until python $S/tools/lock.py acquire gpu stage >/dev/null; do :; done; trap "python $S/tools/lock.py release gpu stage >/dev/null" EXIT
"C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P $f -- "$@" 2>&1 | grep "SKY\|AC \|Error\|error:\|Line\|KIT\|File" 
