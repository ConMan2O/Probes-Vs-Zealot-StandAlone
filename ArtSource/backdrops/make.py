"""blender -b --factory-startup -P make.py -- <scene ...|all> [size=1024] [samples=600] [out=folder] [test=1]
test=1 renders each scene twice: as it is, and as <name>_test.png with a grey stand-in for the model (dummy.py) at the same exposure"""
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
    a = int(opt.get("size", 1024)), int(opt.get("samples", 600)); e = kit.render(os.path.join(out, n + ".png"), *a, **g)
    if "test" in opt: import dummy; dummy.put(n); kit.render(os.path.join(out, n + "_test.png"), *a, **g, expo=e)
    print("total %.1fs" % (time.time() - t))
