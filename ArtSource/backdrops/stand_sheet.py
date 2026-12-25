"""python stand_sheet.py <folder of a test=1 run> <sheet.png>: the four standing scenes, above without and below with the stand-in"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import png
N = ["garage_truck", "yard_build", "cavern_mineral", "mine_worker"]
png.write(sys.argv[2], np.concatenate([np.concatenate([png.resize(png.read(os.path.join(sys.argv[1], n + s + ".png")), 512) for n in N], 1) for s in ("", "_test")], 0))
