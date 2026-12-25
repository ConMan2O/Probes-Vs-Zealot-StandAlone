import sys; R=__import__('os').path.dirname(__import__('os').path.abspath(__file__)).replace(chr(92),'/')+'/../../..'; sys.path[:0]=[R+'/ArtSource/art-common',R+'/ArtSource/art-units']
import bpy,ac; ac.load('art-units','Hunter_mesh'); o=bpy.data.objects['Hunter']; [bpy.data.materials.remove(m) for m in list(bpy.data.materials)]; ac.finish(o,'Hunter',R+'/Assets/Hunt/Art/Resources/Tex'); ac.stage(); bpy.context.scene.view_settings.exposure=1.2
ac.tiles(R+'/pics/bind.png',[((0,0,1.08),4.3,24,6),((0,-.05,1.70),1.75,26,8),((0,0,1.08),4.3,155,14),((0,-.1,1.35),1.7,-28,5)],560,680,4)
