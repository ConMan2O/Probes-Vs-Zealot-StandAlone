"""Build menu tiles without Unity: same view, framing and lights as HudIcons.Shoot. blender -b --factory-startup -P icons.py -- <blend folder> <output folder> Name,Name
Menu "Nightfall/Bake structure icons" in Unity overwrites these with its own version."""
import bpy, sys, math, os
from mathutils import Vector, Euler
src, dst, names, *opts = sys.argv[sys.argv.index('--')+1:]
portrait = opts == ['portraits']
def lin(c): return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c)
for n in names.split(','):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(src, n+'.blend')); S = bpy.context.scene
    for o in list(S.objects):
        if o.type in ('LIGHT', 'CAMERA') or o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers): bpy.data.objects.remove(o)
    mesh = next(o for o in S.objects if o.type == 'MESH'); arm = next(o for o in S.objects if o.type == 'ARMATURE')
    arm.animation_data_clear()
    for b in arm.pose.bones: b.matrix_basis.identity()
    top = arm
    while top.parent: top = top.parent
    top.rotation_mode = 'XYZ'; top.rotation_euler = (0, 0, math.radians(35)); mesh.hide_render = False; bpy.context.view_layer.update()
    cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); S.collection.objects.link(cam); S.camera = cam; cam.data.type = 'ORTHO'; cam.rotation_euler = (math.radians(60), 0, 0); bpy.context.view_layer.update()
    R = cam.rotation_euler.to_matrix(); P = [R.transposed()@(mesh.matrix_world@v.co) for v in mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices]
    a = Vector((min(p.x for p in P), min(p.y for p in P))); b = Vector((max(p.x for p in P), max(p.y for p in P))); h = (b-a)/2
    cam.data.ortho_scale = 2*max(h.x, h.y, .82*h.length)/.88; cam.location = R@Vector(((a.x+b.x)/2, (a.y+b.y)/2, max(p.z for p in P)+5))
    for d, e, c in (((.37, .64, -.67), 4.2, (1, 1, 1)), ((-.49, -.85, -.21), 2.4, (.24, .92, 1))):
        l = bpy.data.objects.new('L', bpy.data.lights.new('L', 'SUN')); S.collection.objects.link(l); l.data.energy = e*math.pi/2; l.data.color = lin(c); l.data.angle = .05; l.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler()
    w = S.world or bpy.data.worlds.new('W'); S.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); out = t.nodes.new('ShaderNodeOutputWorld'); mix = t.nodes.new('ShaderNodeMixShader'); path = t.nodes.new('ShaderNodeLightPath')
    A = t.nodes.new('ShaderNodeBackground'); A.inputs[0].default_value = (*lin((.48, .54, .63)), 1); A.inputs[1].default_value = 1.6; B = t.nodes.new('ShaderNodeBackground'); B.inputs[0].default_value = (*lin((.03, .10, .125)), 1)
    t.links.new(path.outputs['Is Camera Ray'], mix.inputs[0]); t.links.new(A.outputs[0], mix.inputs[1]); t.links.new(B.outputs[0], mix.inputs[2]); t.links.new(mix.outputs[0], out.inputs[0])
    S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'; S.view_settings.exposure = 0; S.view_settings.gamma = 1; S.use_nodes = False if hasattr(S, 'use_nodes') else None
    S.render.resolution_x = S.render.resolution_y = 256 if portrait else 192; S.render.resolution_percentage = 100; S.render.film_transparent = False; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGB'; S.render.filepath = os.path.join(dst, ('' if portrait else 'b_')+n+'.png')
    bpy.ops.render.render(write_still=True); print('ICON', n, S.render.engine)
