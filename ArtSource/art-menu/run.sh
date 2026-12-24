# run.sh <script.py> [args]: runs one script in background Blender
cd "$(dirname "$0")"; f=$1; shift
"${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.2/blender.exe}" -b --factory-startup -P $f -- "$@" 2>&1 | grep "SKY\|AC \|Error\|error:\|Line\|KIT\|File"
