"""flat stand-in textures, so that movement can be judged before the bake: python plain.py outdir"""
import sys,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from maps import png
o=sys.argv[1]; os.makedirs(o,exist_ok=True); f=lambda *c:np.tile(np.array(c,np.uint8),(8,8,1))
for k,c in(('BaseColor',(96,96,104)),('Normal',(128,128,255)),('Mask',(40,255,0,90)),('Emission',(0,0,0))): png(f'{o}/Hunter_Oni_{k}.png',f(*c))
