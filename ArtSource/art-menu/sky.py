"""Title sky: real volumetric cloud banks rendered in Cycles as a panorama of light masks, so the game can relight them.
Azimuth -80..80 deg (0 = the eclipse), elevation -8..52 deg. R moon light from behind, G foundry glow from below, B lightning, A cover.
blender -b --factory-startup -P sky.py -- <width> <samples>"""
import bpy, sys, os, math, numpy as np
sys.path.insert(0, (__import__('os').path.abspath(__file__).replace(chr(92),'/').split('/ArtSource/')[0]+"/ArtSource/art-common")); import ac
A = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
W = int(A[0]) if A else 4096; H = W*3//8; SPP = int(A[1]) if len(A) > 1 else 96
OUT = os.path.dirname(os.path.abspath(__file__))+'/out'; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); ac.cycles(SPP); s = bpy.context.scene
s.world = bpy.data.worlds.new('W'); s.render.film_transparent = True; s.view_settings.view_transform = 'Raw'
s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.volume_bounces = 5; s.cycles.max_bounces = 6
try: s.cycles.volume_biased = True
except Exception: pass
s.cycles.volume_step_rate = 1.0; s.cycles.volume_max_steps = 512
def clouds(name, size, loc, cover, big, dens, seed, top, stretch=(1, 1, 1.7), clear=.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name; o.scale = size
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = ac._NT(nt)
    p = N.n('ShaderNodeNewGeometry').outputs['Position']; q = N.vm('ADD', p, (seed*7.1, seed*3.3, seed*1.7))
    sq = N.vm('MULTIPLY', q, stretch)
    warp = N.n('ShaderNodeTexNoise'); N.set(warp.inputs['Vector'], sq); warp.inputs['Scale'].default_value = big*1.7; warp.inputs['Detail'].default_value = 2
    sq2 = N.vm('ADD', sq, N.vm('SCALE', N.vm('SUBTRACT', warp.outputs[1], (.5, .5, .5)), scale=.55/big))
    base = N.noise(sq2, big, 3, .5); fine = N.noise(sq2, big*5.5, 7, .62)
    sep = N.n('ShaderNodeSeparateXYZ'); N.set(sep.inputs[0], p); z = sep.outputs[2]; lo = loc[2]-size[2]/2
    h = N.m('DIVIDE', N.m('SUBTRACT', z, lo), size[2])
    # flat bases, billowing tops, eroded by the fine noise
    shape = N.m('SUBTRACT', base, N.m('MULTIPLY', N.m('POWER', h, 1.4), top)); shape = N.m('SUBTRACT', shape, N.m('MULTIPLY', N.m('SUBTRACT', .62, fine), .42))
    # thinner cover in front of the eclipse, heavier towards both sides
    dirn = N.vm('NORMALIZE', N.vm('SUBTRACT', p, (0, -2, .1))); ds = N.n('ShaderNodeSeparateXYZ'); N.set(ds.inputs[0], dirn)
    ax = N.m('DIVIDE', ds.outputs[0], .30); az = N.m('DIVIDE', N.m('SUBTRACT', ds.outputs[2], .16), .17)
    hole = N.m('EXPONENT', N.m('MULTIPLY', N.m('ADD', N.m('MULTIPLY', ax, ax), N.m('MULTIPLY', az, az)), -1.)); shape = N.m('SUBTRACT', shape, N.m('MULTIPLY', hole, clear))
    d = N.m('MULTIPLY', N.ramp(shape, cover, cover+.10), N.m('MULTIPLY', N.ramp(h, .0, .10), dens))
    v = N.n('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value = (.97, .97, .97, 1); v.inputs['Anisotropy'].default_value = .52; N.set(v.inputs['Density'], d)
    o2 = N.n('ShaderNodeOutputMaterial'); nt.links.new(v.outputs[0], o2.inputs['Volume']); o.data.materials.append(m)
    try: m.cycles.homogeneous_volume = False
    except Exception: pass
# units: km. y is forward (towards the eclipse), x right
clouds('Bank', (110, 12, 5.0), (0, 14, 1.2), .30, .30, 5.0, 3, .26, clear=.13)              # towering bank on the horizon
clouds('Mid', (110, 12, 1.0), (0, 9, 3.5), .46, .40, 3.0, 9, .10, (.55, 1, 1.7), .22)      # torn middle layer
clouds('High', (110, 18, .4), (0, 9, 7.2), .50, .30, 1.5, 21, .05, (.4, 1.2, 1.7), .10)    # thin high sheet
def lamp(kind, loc, power, size=1, aim=None):
    l = bpy.data.lights.new(kind, kind); l.energy = power
    if kind == 'AREA': l.size = size
    elif kind != 'SUN': l.shadow_soft_size = size
    else: l.angle = math.radians(2)
    o = bpy.data.objects.new(kind, l); o.location = loc; o.visible_camera = False; bpy.context.collection.objects.link(o)
    if aim: from mathutils import Vector; o.rotation_euler = (Vector(aim)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
el = math.radians(13)
sets = [
 [lamp('SUN', (0, 60*math.cos(el), 60*math.sin(el)), 5.0, aim=(0, 0, 0)), lamp('POINT', (0, 17.5, 4.2), 900, .6)],
 [lamp('AREA', (6.2, 11, -1.6), 2600, 6, aim=(5.4, 12, 3)), lamp('POINT', (3.1, 9.3, .2), 160, .5), lamp('POINT', (8.5, 10, .1), 260, .5)],
 [lamp('POINT', (-3.9, 13.2, 1.9), 800, .35), lamp('POINT', (-7.2, 12.6, 1.4), 700, .3), lamp('POINT', (3.4, 13.4, 1.8), 700, .35), lamp('POINT', (6.6, 12.8, 2.2), 600, .35)],
]
c = bpy.data.cameras.new('C'); co = bpy.data.objects.new('C', c); bpy.context.collection.objects.link(co); s.camera = co; co.rotation_euler = (math.radians(90), 0, 0); co.location = (0, -2, .1)
c.type = 'PANO'
P = c if hasattr(c, 'panorama_type') else c.cycles
P.panorama_type = 'EQUIRECTANGULAR'; P.longitude_min = math.radians(-80); P.longitude_max = math.radians(80); P.latitude_min = math.radians(-8); P.latitude_max = math.radians(52)
s.render.resolution_x = W; s.render.resolution_y = H; s.render.resolution_percentage = 100
s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '32'
px = np.zeros((H, W, 4), np.float32)
for i, on in enumerate(sets):
    for g in sets:
        for o in g: o.hide_render = g is not on
    s.render.filepath = f'{OUT}/sky{i}.exr'; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(f'{OUT}/sky{i}.exr'); a = np.empty(W*H*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(H, W, 4)
    v = a[..., :3].mean(2); k = np.percentile(v, 99.7); print('SKY', i, 'p99.7', k, 'mean', v.mean()); px[..., i] = np.sqrt(np.clip(v/k, 0, 1))
    if i == 0: px[..., 3] = np.clip(a[..., 3], 0, 1)
ac.write_png(f'{OUT}/MenuSky.png', ac._u8(px))
o = px.copy(); o[..., 3] = 1; ac.write_png(f'{OUT}/sky_view.png', ac._u8(o[..., :3]))
for i in range(3): ac.write_png(f'{OUT}/sky_v{i}.png', ac._u8(np.repeat(px[..., i:i+1], 3, 2)))
