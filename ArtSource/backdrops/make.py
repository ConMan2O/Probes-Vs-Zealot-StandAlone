"""blender -b --factory-startup -P make.py -- <scene ...|all> [size=1024] [samples=600] [out=folder]"""
import sys, os, importlib, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
ALL = ["bay_probe", "hall_zealot", "yard_build", "mine_worker", "armory_merc", "garage_truck", "cavern_mineral"]
a = sys.argv[sys.argv.index("--") + 1:]; opt = dict(x.split("=") for x in a if "=" in x); names = [x for x in a if "=" not in x]
if names in ([], ["all"]): names = ALL
out = opt.get("out", kit.OUT); os.makedirs(out, exist_ok=True)
for i, n in enumerate(names):
    t = time.time(); kit.reset(ALL.index(n) + 1); g = importlib.import_module(n).build() or {}
    print("==", n, "objects", len(kit.bpy.data.objects), "build %.1fs" % (time.time() - t))
    kit.render(os.path.join(out, n + ".png"), int(opt.get("size", 1024)), int(opt.get("samples", 600)), **g); print("total %.1fs" % (time.time() - t))
