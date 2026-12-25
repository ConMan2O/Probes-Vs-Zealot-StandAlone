"""contact sheet of the finished light model: sheet.py out.png    top: front, side, back, beauty; then the view from above; then one row per clip"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)).replace(chr(92), '/')+'/../../art-units']; import oni, ac, bpy, numpy as np
out = sys.argv[sys.argv.index('--')+1]; ac.load('art-units', oni.NAME+'_mesh'); o = bpy.data.objects[oni.NAME]; [bpy.data.materials.remove(m) for m in list(bpy.data.materials)]; ac.finish(o, oni.NAME, oni.OUT+'/Tex'); r = oni.animate(o); ac.stage(ground='14181e'); s = bpy.context.scene; s.view_settings.exposure = 1.1
T = out+'.part.png'; px = lambda: ac._px(T); W = 2100; R = []
def fit(a): b = np.zeros((a.shape[0], W, 3), np.uint8); b[:, :a.shape[1]] = a[:, :W]; return b
ac.tiles(T, [((0, 0, 1.05), 4.6, a, e) for a, e in ((0, 4), (90, 4), (180, 6), (-32, 6))], 525, 720, 4, setup=lambda i: ac.use(r, 'Stalk' if i < 3 else 'Idle', 0)); R.append(px())
C = [('Idle', 0), ('Move', 5), ('Attack', 4), ('Attack2', 3), ('Cast', 6), ('Death', 58)]; ac.tiles(T, [((0, -.2, .75), 5.0, a, 53) for a in (0, 30, 0, 0, 0, 0)], 350, 350, 6, setup=lambda i: ac.use(r, *C[i])); R.append(fit(px()))
K = dict(Idle=[0, 20, 45, 65, 85, 110, 130], Stalk=[0, 30, 60, 90, 120, 150, 170], Move=[0, 3, 6, 9, 12, 16, 20], Attack=[0, 2, 4, 6, 8, 10, 14], Attack2=[0, 2, 3, 4, 7, 9, 13], Hit=[0, 1, 2, 3, 5, 7, 10], Cast=[0, 3, 6, 8, 9, 16, 25], Death=[0, 7, 14, 18, 34, 42, 58], Spawn=[7, 9, 11, 18, 23, 26, 38])
for n, f in K.items(): ac.tiles(T, [((0, -.25, 1.0), 5.6, -30 if n != 'Move' else 75, 10)]*7, 300, 300, 7, setup=lambda i: ac.use(r, n, f[i])); R.append(px())
os.remove(T); ac.write_png(out, np.concatenate(R[::-1])); print('SHEET OK')
