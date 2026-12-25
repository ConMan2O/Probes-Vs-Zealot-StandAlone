"""close looks at the light, textured mesh in a pose: zoom.py out.png clip@frame:x,y,z,dist,az,el ...   (texture folder: ONI_OUT/Tex)"""
import sys, os; A = os.path.dirname(os.path.abspath(__file__)).replace(chr(92), '/')+'/../../art-units'; sys.path[:0] = [A]; import oni, ac, bpy
a = sys.argv[sys.argv.index('--')+1:]; V = [x.split(':') for x in a[1:]]; ac.load('art-units', oni.NAME+'_mesh'); o = bpy.data.objects[oni.NAME]; [bpy.data.materials.remove(m) for m in list(bpy.data.materials)]; ac.finish(o, oni.NAME, oni.OUT+'/Tex')
r = oni.animate(o, {v[0].split('@')[0] for v in V}); ac.stage(); bpy.context.scene.view_settings.exposure = float(os.environ.get('EXPO', 1.1)); W = [[float(q) for q in v[1].split(',')] for v in V]; S = int(os.environ.get('PX', 560))
ac.tiles(a[0], [((w[0], w[1], w[2]), w[3], w[4], w[5]) for w in W], S, S, 4, setup=lambda i: ac.use(r, V[i][0].split('@')[0], int(V[i][0].split('@')[1])))
