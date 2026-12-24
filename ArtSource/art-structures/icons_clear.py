"""Build menu pictures from the baked .blend files: 256 px, low strong angle, rim light in the building's own colour, dark backdrop tinted by family.
blender -b --factory-startup -P icons_clear.py -- <Icons folder> [Name,Name]      writes b_<Name>.png and b_<Name>_<tier>.png for tiers that share a model"""
import sys, os
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, numpy as np, clear, ac
from math import *
from mathutils import Vector
OUT, *rest = sys.argv[sys.argv.index('--')+1:]; T = OUT+'/_t.png'; SD, SS = 256, 3
# name: (accent, family, azimuth, elevation, fill)
V = dict(Generator=('green', 0, -28, 26, .90), Generator2=('green', 0, -28, 24, .92), Generator3=('green', 0, -28, 20, .94), Market=('amber', 0, -30, 36, .96), Depot=('teal', 0, -34, 27, .96), Repository=('blue', 0, -26, 28, .90), Mine=('green', 0, -24, 42, .94), Mine2=('green', 0, -24, 30, .92),
 Library=('violet', 1, -8, 17, .95), Detector=('white', 1, -34, 14, .92), MercCenter=('orange', 1, -22, 26, .96), Wall=('cyan', 2, -28, 20, .92), Wall2=('blue', 2, -24, 18, .92), Wall3=('magenta', 2, -28, 17, .94), Wall4=('gold', 2, -28, 15, .94),
 Turret=('cyan', 2, -40, 26, .95), Turret2=('blue', 2, -58, 24, 1.0), Turret3=('magenta', 2, -52, 24, 1.0), Turret4=('gold', 2, -36, 14, .95))
TIERS = {'Wall3': {11: 1, 14: 2, 15: 3}, 'Wall4': {17: 1, 18: 2}, 'Turret4': {11: 1, 12: 2, 13: 3, 14: 4}, 'Mine': {1: 1, 4: 2, 8: 3}, 'Mine2': {12: 1, 16: 2}}
FAMILY = ((.020, .040, .046), (.034, .028, .056), (.022, .034, .060))
lin = lambda h: np.array(ac.hexlin(h)); srgb = lambda h: np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
def blur(a, r):
    for ax in (0, 1):
        for _ in range(3):
            p = np.concatenate([np.repeat(a.take([0], ax), r+1, ax), a, np.repeat(a.take([-1], ax), r, ax)], ax).cumsum(ax); n = a.shape[ax]; a = (p.take(range(2*r+1, 2*r+1+n), ax)-p.take(range(n), ax))/(2*r+1)
    return a
def picture(n, view, path, pips=0, hot=0.):
    acc, fam, az, el, fill = view; col = clear.ACCENT[acc][1]; s = bpy.context.scene; o = bpy.data.objects[n]
    for x in [x for x in bpy.data.objects if x.type in ('LIGHT', 'CAMERA')]: bpy.data.objects.remove(x)
    a, e = radians(az), radians(el); d = Vector((sin(a)*cos(e), -cos(a)*cos(e), sin(e))); q = d.to_track_quat('Z', 'Y')
    def sun(da, el, p, c):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = p; l.color = c; l.angle = .06; b = bpy.data.objects.new('s', l); bpy.context.collection.objects.link(b); a, e = radians(az+da), radians(el); b.rotation_euler = Vector((sin(a)*cos(e), -cos(a)*cos(e), sin(e))).to_track_quat('Z', 'Y').to_euler()
    sun(42, 40, 2.1, (1, .94, .86)); sun(-150, 20, 4.2, tuple(.22+.78*lin(col))); sun(140, 24, 3.6, tuple(.15+.85*lin(col))); sun(-60, 20, .45, (.72, .84, 1))
    bpy.context.view_layer.update(); X, Y = q@Vector((1, 0, 0)), q@Vector((0, 1, 0)); P = [o.matrix_world@v.co for v in o.data.vertices]; u = [p.dot(X) for p in P]; v = [p.dot(Y) for p in P]; hw, hh = (max(u)-min(u))/2, (max(v)-min(v))/2
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 2*max(hw, hh, hypot(hw, hh)*.80)/fill/.96; co = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(co); s.camera = co; co.rotation_euler = q.to_euler(); co.location = X*(max(u)+min(u))/2+Y*(max(v)+min(v))/2+d*30
    s.render.image_settings.color_mode = 'RGBA'; N = SD*SS; ac._render(T, N, N); im = bpy.data.images.load(T); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; g = np.empty(N*N*4, np.float32); im.pixels.foreach_get(g); bpy.data.images.remove(im); g = g.reshape(N, N, 4)
    rgb, al = g[..., :3], g[..., 3:]; y, x = np.mgrid[0:N, 0:N]/N-.5; r = np.sqrt(x*x+(y+.02)**2)[..., None]; C = srgb(col)
    back = np.array(FAMILY[fam])*(1.9-1.6*r)+C*(.24+.14*hot)*np.exp(-(r/.33)**2)
    if fam == 2: back = back+C*.030*(((x+y)*9 % 1) < .10)[..., None]*np.clip(1.2-2*r, 0, 1)              # defence: fine diagonal hatching
    if fam == 1: back = back+C*.05*np.exp(-((r-.42)/.006)**2)                                               # science and war: a thin ring
    glow = blur(al, 9); back = back*(1-.55*np.clip(blur(np.roll(al, -10, 0), 14), 0, 1))+C*.38*np.clip(glow-al, 0, 1)      # soft shadow, accent hem
    p = np.clip(rgb, 0, 1); p = p*(1.05+.25*p)*(1.06); lum = p.mean(2, keepdims=True); p = lum+(p-lum)*1.12; out = p*al+back*(1-al)
    li = np.clip(rgb.max(2, keepdims=True)-.72, 0, 1)*al*rgb; out = out+blur(li, 8)*.8+blur(li, 26)*.7
    for i in range(pips):                                                                                   # chevrons on the right edge count the step within a model
        cy = .36-.085*i; m = (np.abs(x-.405) < .052) & (np.abs((y-cy)+np.abs(x-.405)*.62) < .016); mm = blur(m[..., None].astype(np.float32), 5); out = out*(1-.55*np.clip(mm*2, 0, 1))+C*.5*mm; out = np.where(m[..., None], .35+.65*C, out)
    out = np.clip(out, 0, 1).reshape(SD, SS, SD, SS, 3).mean((1, 3)); sh = out-blur(out, 1); ac.write_png(path, ac._u8(np.clip(out+sh*.55, 0, 1)))
for n in rest[0].split(',') if rest else list(V):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(f'{HERE}/{n}.blend') as (a, b): b.objects = [x for x in a.objects if x == n]
    o = b.objects[0]; bpy.context.collection.objects.link(o); o.parent = None; o.modifiers.clear(); o.scale = clear.scale_of(n)
    s = bpy.context.scene; s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 32; s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('W'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.42, .50, .60, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .34
    view = V[n]; picture(n, view, f'{OUT}/b_{n}.png')
    for t, step in TIERS.get(n, {}).items():
        q = len(TIERS[n]); k = (step-1)/max(1, q-1); acc, fam, az, el, fill = view; picture(n, (acc, fam, az*(1-2*(step % 2 == 0)), el+4*(step-1), fill*(.92+.10*k)), f'{OUT}/b_{n}_{t}.png', step, k)
    print('ICON', n, flush=True)
if os.path.exists(T): os.remove(T)
