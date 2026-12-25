#!/bin/bash
# blender.sh <script.py> [args]: Blender 5.2 without a window; set BLENDER if it is not on the path
s=$1; shift; "${BLENDER:-blender}" -b --factory-startup -P "$s" -- "$@"
