"""game model of Anvil: animates, checks, exports, draws the portrait and the overview. bl.sh unit.py <steps> [clips]
steps: a(nimate and check) e(xport) p(ortrait) s(heet) v(iews of the bare model) c(ontact sheets of the clips named after it)"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); [sys.path.insert(0, p) for p in (HERE+'/../art-common', HERE)]
import bpy, ac, anim, numpy as np; from math import *; from mathutils import Vector
ROOT = HERE+'/../..'; OUT = os.path.abspath(ROOT+'/deliver').replace('\\', '/'); NAME = 'Hunter_Anvil'; TMP = HERE+'/out'
def portrait(r, o):
    ac.action(r, 'Portrait', 1, anim.portraitpose); ac.use(r, 'Portrait', 0); ac.stage(); s = bpy.context.scene; s.render.film_transparent = True; bpy.data.objects['AC_stage'].hide_render = True; s.eevee.taa_render_samples = 128; s.view_settings.exposure = .1
    L = bpy.data.objects; L['AC_key'].data.energy = 2.3; L['AC_key'].rotation_euler = [radians(a) for a in (52, 8, -38)]; L['AC_rim'].data.energy = 4; L['AC_rim'].rotation_euler = [radians(a) for a in (-64, 0, 30)]; L['AC_fill'].data.energy = .3
    for n, at, e, c in (('p1', (.4, -1.7, .75), 7, ac._lin('ff7a1e')), ('p2', (-1.9, .9, 2.6), 60, (.55, .75, 1)), ('p3', (2.1, .7, 2.4), 44, (1, .86, .74))):
        l = bpy.data.lights.new(n, 'AREA'); l.energy = e; l.color = c; l.size = .8; q = bpy.data.objects.new(n, l); bpy.context.collection.objects.link(q); q.location = at; q.rotation_euler = (Vector((0, -.2, 1.75))-q.location).to_track_quat('-Z', 'Y').to_euler()
    h = r.pose.bones['Head'].head; ac._cam((h.x-.01, h.y+.02, h.z-.115), 3.35, -21, 0, 22); s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '8'; os.makedirs(OUT+'/Portraits', exist_ok=True); ac._render(f'{OUT}/Portraits/{NAME}.png', 512, 512)
    s.render.film_transparent = False; bpy.data.objects['AC_stage'].hide_render = False; [bpy.data.objects.remove(bpy.data.objects[n]) for n in ('p1', 'p2', 'p3')]; bpy.data.actions.remove(bpy.data.actions['Portrait'])
def lamps(): L = bpy.data.objects; ac.stage(); L['AC_key'].data.energy = 4; L['AC_key'].rotation_euler = [radians(a) for a in (38, 14, 28)]; L['AC_rim'].data.energy = 2.2; L['AC_rim'].rotation_euler = [radians(a) for a in (-62, 0, -25)]; L['AC_fill'].data.energy = .8; bpy.context.scene.view_settings.exposure = 1.2
KEY = dict(Idle=[0, 37, 75, 105, 140], Stalk=[0, 45, 90, 120, 135], Show=[0, 17, 28, 34, 38], Move=[0, 5, 10, 15, 20], Attack=[1, 3, 4, 6, 10], Attack2=[2, 3, 4, 5, 13], Hit=[0, 1, 2, 5, 9], Cast=[3, 6, 9, 14, 23], Death=[6, 19, 28, 42, 58], Spawn=[8, 9, 11, 26, 38])
def sheet(r):
    lamps(); p = TMP+'/big.png'; pic = lambda v, w, h: (ac._cam(*v), ac._render(p, w, h), ac._px(p))[2]; T = []
    ac.use(r, 'Idle', 0); c = (0, -.12, 1.05)
    for v in ((c, 4.6, 0, 4, 35), (c, 4.6, 90, 4, 35), (c, 4.6, 180, 6, 35), ((-.1, -.15, 1.12), 4.1, -34, 9, 35)): T.append(pic(v, 540, 640))
    g = pic(((0, -.1, .95), 13.5, 0, 55, 12), 200, 200); G = np.zeros((640, 440, 3), np.uint8)+14; G[400:600, 120:320] = g; ac.use(r, 'Attack2', 4); G[60:260, 120:320] = pic(((0, -.4, .8), 13.5, 25, 55, 14), 200, 200); top = np.concatenate([*T, G], 1); rows = [top]; W = top.shape[1]; w = W//10
    fr = [(n, f) for n, *_ in anim.CLIPS for f in KEY[n]]; row = []
    for n, f in fr: ac.use(r, n, f); row.append(pic(((-.1, -.25, 1.0 if n != 'Spawn' or f > 8 else 1.9), 5.0, 32 if n != 'Move' else 78, 12, 35), w, w))
    while len(row) % 10: row.append(row[0]*0)
    for i in range(0, len(row), 10): q = np.concatenate(row[i:i+10], 1); k = np.zeros((w, W, 3), np.uint8); k[:, :q.shape[1]] = q; rows.append(k)
    ac.write_png(OUT+'/sheet.png', np.concatenate(rows[::-1], 0)); os.remove(p)
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--')+1:]; what = A[0]; ac.load('art-units', NAME+'_mesh'); o = bpy.data.objects[NAME]; [bpy.data.materials.remove(m) for m in list(bpy.data.materials)]; ac.finish(o, NAME, OUT+'/Tex'); os.makedirs(TMP, exist_ok=True)
    if 'v' in what:
        lamps(); f = dict(a=[((0, 0, 1.05), 4.3, z, e) for z, e in ((0, 4), (60, 6), (120, 8), (180, 6), (240, 8), (300, 6), (30, 50), (200, 50))], b=[((0, 0, 1.8), 1.7, 20, 10), ((0, -.1, 1.4), 1.8, -25, 4), ((.6, 0, 1.75), 1.7, 60, 20), ((.6, -.05, .95), 1.6, 50, 10), ((.27, -.05, .3), 1.6, 40, 15), ((-.6, -.9, .8), 1.7, -50, 25), ((0, .3, 1.7), 2.0, 160, 25), ((0, 0, 1.0), 1.8, 0, -5)], c=[((.55, 0, 1.4), .9, -20, -4), ((.28, -.12, .12), .8, 40, 25), ((.62, .0, 1.55), .9, 70, -8), ((.5, .1, 1.35), .9, 150, 0), ((.6, -.09, .8), .6, -40, 0), ((-.6, -.4, .8), 1.0, -60, 30), ((0, .3, 1.6), 1.2, 180, 5), ((0, 0, 1.85), 1.2, 0, 45)])
        for k, v in f.items(): ac.tiles(f'{TMP}/view_{k}.png', v, 600, 640, 4)
    if set('aepsc') & set(what):
        r = anim.animate(o)
        if 'a' in what: ac.ground_check(r, o, -.03, 1)
        if 'e' in what: ac.export_fbx(NAME, r, o, OUT)
        if 'c' in what:
            from proxy import DEF
            lamps()
            for n in A[1:]: fr = [int(x) for x in DEF[n].split(',')]; [ac.tiles(f'{TMP}/f_{n}_{az}.png', [((0, -.2, 1.05), 4.8, az, 12)]*len(fr), 380, 380, 6, setup=lambda i: ac.use(r, n, fr[i])) for az in (35, 90)]
        if 'p' in what: portrait(r, o)
        if 's' in what: sheet(r)
        if 'e' in what: ac.verify(NAME, OUT)
