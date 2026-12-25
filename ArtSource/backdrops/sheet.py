"""python sheet.py <folder with portrait pngs> [more folders]: writes out/sheet.png, all seven at 512 px and below at 180 px with fitting portraits in front"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import png
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
FIT = {"bay_probe": ["Runner", "Runner_Stealth"], "hall_zealot": ["Hunter", "Hunter_Obsidian"], "yard_build": ["depot", "turret"], "mine_worker": ["miner", "cons"],
       "armory_merc": ["merc"], "garage_truck": ["truck"], "cavern_mineral": ["crys", "crystal"]}
find = lambda n: next((os.path.join(d, n + ".png") for d in sys.argv[1:] if os.path.exists(os.path.join(d, n + ".png"))), None)
G = 12; W = 4 * 512 + 5 * G; S = np.full((3 * G + 1024 + G + 2 * 180 + G, W, 3), .03, np.float32); small = []
for i, (n, fit) in enumerate(FIT.items()):
    a = png.read(os.path.join(OUT, n + ".png")); y, x = G + (i // 4) * (512 + G), G + (i % 4) * (512 + G); S[y:y + 512, x:x + 512] = png.resize(a, 512); b = png.resize(a, 180)
    small += [png.over(b, png.resize(png.read(find(f)), 180)) for f in fit if find(f)]
per = 7
for i, s in enumerate(small): r, c = divmod(i, per); y, x = 3 * G + 1024 + r * (180 + G), G + c * (180 + G); S[y:y + 180, x:x + 180] = s
png.write(os.path.join(OUT, "sheet.png"), S)
