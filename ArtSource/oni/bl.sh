# bl.sh script.py [args]: runs a script in Blender 5.2 without a window. BLENDER = path of the program
s=$1; shift; "${BLENDER:-blender}" -b --factory-startup -P "$s" -- "$@" 2>&1 | tail -${BL_LINES:-25}
