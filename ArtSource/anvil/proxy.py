"""quick look at the clips with a decimated body. bl.sh proxy.py out=name clip=Idle frames=0,10 az=35 el=14 | anim check: all=1"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assemble import *; import anim, ac, hashlib, bmesh
a = dict(x.split('=') for x in sys.argv[sys.argv.index('--')+1:] if '=' in x); final = a.get('mesh')
SOFT = {}
def proxy():
    src = b''.join(open(f'{HERE}/{f}', 'rb').read() for f in ['kit.py', *[f'parts/{p}.py' for p in PARTS]]); f = f'{CACHE}/proxy_{hashlib.md5(src).hexdigest()[:10]}.blend'
    if not os.path.exists(f):
        K = Figure(); keep = []
        for o in K.objs:
            if any(k in o.name for k in ('_bolts', '_rivets', '_seam', '_weld', 'chain')) or max(o.dimensions) < .03: continue
            if o.get('bones') != 'weights': o.vertex_groups.clear(); g = o.vertex_groups.new(name=o['bone']); g.add(range(len(o.data.vertices)), 1, 'REPLACE')
            n = len(o.data.polygons); m = o.modifiers.new('D', 'DECIMATE'); m.ratio = min(1, max(260, n*.045)/n); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='D')
            c = {'olive': (.075, .08, .06), 'olive2': (.045, .05, .042), 'glow': (0, 0, 0), 'coal': (0, 0, 0), 'forge': (0, 0, 0), 'flame': (0, 0, 0)}
            for i, x in enumerate(o.data.materials):
                h = x['hd']; q = bpy.data.materials.get('P_'+h)
                if not q:
                    q = bpy.data.materials.new('P_'+h); q.use_nodes = True; p = q.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*c.get(h, (.10, .105, .115)), 1); p.inputs['Metallic'].default_value = .5; p.inputs['Roughness'].default_value = .45
                    if h in ('glow', 'coal', 'forge', 'flame'): p.inputs['Emission Color'].default_value = (1, .16, .02, 1); p.inputs['Emission Strength'].default_value = 2.
                o.data.materials[i] = q
            keep.append(o)
        for o in bpy.data.objects: o.select_set(o in keep)
        bpy.context.view_layer.objects.active = keep[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = 'proxy'; print('proxy', len(o.data.polygons)); bpy.data.libraries.write(f, {o})
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(f) as (x, y): y.objects = ['proxy']
    o = y.objects[0]; bpy.context.collection.objects.link(o); return o
DEF = dict(Idle='0,20,37,60,75,100,125,140', Stalk='0,22,45,67,90,112,135,157', Move='0,2,4,6,8,10,12,14,16,18,20,22', Attack='0,1,2,3,4,5,6,8,9,10,12,15', Attack2='0,1,2,3,4,5,6,7,9,12,15,18', Hit='0,1,2,3,5,7', Cast='0,3,5,7,8,9,10,12,16,20,24,28', Death='0,4,8,12,16,19,22,28,34,38,41,43,45,48,52,58', Spawn='3,6,8,9,10,12,15,20,25,29,33,38')
if __name__ == '__main__':
    if final: bpy.ops.wm.open_mainfile(filepath=final); o = bpy.data.objects['Hunter_Anvil']
    else: o = proxy()
    clips = a.get('clip', 'Idle').split(','); r = anim.animate(o, clips); ac.stage(); bpy.context.scene.view_settings.exposure = 1.3
    if 'ground' in a: ac.ground_check(r, o, -.03, 1)
    if a.get('look', '1') == '1':
        for n in clips:
            fr = [int(x) for x in a.get('frames', DEF[n]).split(',')]
            for v in a.get('views', '35:12').split(','):
                az, el = map(float, v.split(':')); tg = (0, -.2, 1.05); ac.tiles(f'{HERE}/out/a_{n}_{int(az)}.png', [(tg, 4.6, az, el)]*len(fr), 380, 380, 6 if len(fr) != 8 else 4, setup=lambda i: ac.use(r, n, fr[i]))
