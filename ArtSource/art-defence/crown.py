"""Run from project root with Blender -b -P ArtSource/art-defence/crown.py."""
import sys, os
sys.path.insert(0,os.path.dirname(__file__))
import defence as d, ac
families = ("Generator","Generator2","Generator3","Wall","Wall2","Wall3","Wall4","Turret","Turret2","Turret3","Turret4")
names = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else families
for n in names:
    if n not in families: raise ValueError(n)
    print("CROWN",n,flush=True)
    o=d.build(n)
    ac.bake(o,n,size=2048 if n.startswith("Generator") else 1024,samples=16,ss=2,ground=True)
    d.to_plot(o,d.SIZE[n[:3]])
    r=d.rig(o,n)
    ac.save("art-defence",n)
    ac.export_fbx(n,r,o)
    ac.verify(n)
