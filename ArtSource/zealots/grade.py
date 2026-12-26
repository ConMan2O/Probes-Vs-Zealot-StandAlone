"""Last colour pass over the baked textures of a Zealot, for the light of the game.
blender -b --factory-startup -P grade.py -- <folder of the delivered textures> <folder for the game> <Name>
Lights keep their own colour instead of burning out to white, cloth and paint are darker than the ground they stand on."""
import bpy,sys,os,numpy as np
src,dst,name=sys.argv[sys.argv.index('--')+1:][:3]
#        colour of the light,   its peak, metal, cloth and paint
LOOK={'Harrow':((.16,1.0,.56),.78,.86,(.50,.55,.57)),'Anvil':((1.0,.42,.10),.66,.80,(.74,.74,.70)),'Oni':((1.0,.12,.05),.80,.88,(.80,.74,.74))}[name]
def load(k):
    i=bpy.data.images.load(os.path.join(src,f'Hunter_{name}_{k}.png'));i.colorspace_settings.name='Non-Color'
    a=np.empty(i.size[0]*i.size[1]*4,'f');i.pixels.foreach_get(a);return i,a.reshape(-1,4)
def save(i,a,k):
    i.pixels.foreach_set(a.ravel());i.filepath_raw=os.path.join(dst,f'Hunter_{name}_{k}.png');i.file_format='PNG';i.save()
tone,peak,metal,cloth=LOOK
i,a=load('Emission');lum=a[:,:3].max(1);hot=np.clip((lum-.75)/.25,0,1)[:,None]
# A little paler in the hottest places only.
col=np.array(tone,'f')*(1-hot*.22)+hot*.22;a[:,:3]=col*(lum[:,None]*peak);save(i,a,'Emission')
# What glows is dark underneath, so lamps never wash its colour out.
under=1-.88*np.clip(lum*6,0,1)[:,None]
_,m=load('Mask');i,a=load('BaseColor');w=np.clip((m[:,:1]-.2)/.4,0,1)
a[:,:3]*=np.array(cloth,'f')*(1-w)+metal*w;a[:,:3]*=under;save(i,a,'BaseColor')
