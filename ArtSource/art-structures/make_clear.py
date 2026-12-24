"""blender -b --factory-startup -P make_clear.py -- draft Name,Name out.png [az el]       quick unbaked line-up in true game size
blender -b --factory-startup -P make_clear.py -- make Name,Name <Art/Resources folder> [motion]    bake, rig, export, save the .blend (motion: keep the textures)"""
import sys, os, subprocess, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, clear, ac
from math import ceil
mode, names, out, *rest = sys.argv[sys.argv.index('--')+1:]; names = list(clear.MODELS) if names == 'all' else names.split(','); ac.GLOW = 1.4
if mode == 'draft':
    bpy.ops.wm.read_factory_settings(use_empty=True); x = 0; O = []
    row = []; w = 0
    for n in names:
        o = clear.build(n, False); q = clear.scale_of(n)[0]*1.08+.5; row.append((o, w+q/2)); w += q
    for o, p in row: o.location.x = p-w/2
    az, el = (float(rest[0]), float(rest[1])) if len(rest) > 1 else (0, 53); W = 1800; fov = 20; D = w/2/np.tan(np.radians(fov/2)*1)*1.0; H = int(rest[2]) if len(rest) > 2 else 620
    ac.stage(key=4.); ac._cam((0, 0, 1.0), w*1.02*H/W/2/np.tan(np.radians(fov/2)), az, el, fov); ac._render(out, W, H)
else:
    S = (__import__('tempfile').gettempdir().replace(chr(92),'/')+r"/nightfall/scratchpad")
    def lock(op):
        for _ in range(20):
            if subprocess.run(['python', S+'/tools/lock.py', op, 'gpu', 'structures'], capture_output=True).returncode == 0 or op == 'release': return
        raise SystemExit('gpu busy')
    for n in names:
        t = time.time()
        if n == 'Shop':                                    # the forge keeps its own builder, scale 1
            import shop; k = shop.KIT(n, seed=sum(map(ord, n)), **shop.KW); shop.build(k); o = k.build(); lock('acquire')
            try: ac.bake(o, n, size=2048, samples=24, out=out+'/Tex', ground=True)
            finally: lock('release')
            arm = ac.rig(o, shop.BONES); shop.anims(ac, arm); ac.save('art-structures', n); ac.export_fbx(n, arm, o, out=out); ac.verify(n, out=out); print('MADE', n, flush=True); continue
        m = clear.MODELS[n]; o = clear.build(n); G = clear.scale_of(n)
        if 'motion' in rest: ac.finish(o, n, out+'/Tex')
        else:
            lock('acquire')
            try: ac.bake(o, n, size=m['size'], samples=20, out=out+'/Tex', ground=True)
            finally: lock('release')
        me = o.data; c = np.empty(len(me.loops)*3, np.float32); me.corner_normals.foreach_get('vector', c); v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', v)
        me.vertices.foreach_set('co', (v.reshape(-1, 3)/np.array(G, np.float32)).ravel()); me.update(); me.normals_split_custom_set(c.reshape(-1, 3).tolist())
        b = {k: (tuple(x/g for x, g in zip(h, G)), p) for k, (h, p) in m['bones'].items()}; arm = ac.rig(o, {k: (h, (h[0], h[1], h[2]+.12), p) for k, (h, p) in b.items()}); m['clips'](arm, G)
        ac.save('art-structures', n); ac.export_fbx(n, arm, o, out=out); ac.verify(n, out=out); print('MADE', n, round(time.time()-t), 's', flush=True)
