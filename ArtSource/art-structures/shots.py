"""Review pictures and icons from the baked .blend files.
blender -b -P shots.py -- <out dir> close A,B | row | icons A,B      icons: 192 px b_<Name>.png (Shop: 256 px portrait), framed like Editor/HudIcons.cs"""
import sys,os
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,os.path.join(H,'../art-common')]
import bpy,ac,grim,numpy as np
from math import *
from mathutils import Vector
OUT,mode,*rest=sys.argv[sys.argv.index('--')+1:]; W=dict(Depot=4,Library=4,Market=4,MercCenter=3,Repository=2,Detector=2,Shop=0); names=rest[0].split(',') if rest else list(W); ac.GLOW=1.4; T=OUT+'/_t.png'
def get(n,game=True):
    with bpy.data.libraries.load(f'{H}/{n}.blend') as (a,b): b.objects=[x for x in a.objects if x==n]
    o=b.objects[0]; bpy.context.collection.objects.link(o); o.parent=None; o.modifiers.clear(); w=W[n]
    if game and w: o.scale=(.93*w,.93*w,w**.5)
    return o
if mode=='row':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for n,p in zip(W,[(-7.5,3),(-2.5,3),(2.5,3),(7.5,3),(-5,-3),(-1.5,-3),(3.5,-3)]): get(n).location=(*p,0)
    ac.stage(key=5); bpy.data.objects['AC_fill'].data.energy=1.2; ac._cam((0,0,0),27,0,60,40); ac._render(T,1920,1080); ac.write_png(OUT+'/row.png',ac._px(T)[190:900,250:1670])
for n in names if mode!='row' else []:
    bpy.ops.wm.read_factory_settings(use_empty=True); o=get(n,mode=='close')
    if mode=='close':
        s=W[n] or 4; ac.stage(key=4.5); bpy.data.objects['AC_fill'].data.energy=.9; I=[]
        for v in(((0,0,.18*s),s*1.65,28,34,35),((0,0,.18*s),s*1.65,-55,32,35),((0,0,.18*s),s*1.65,205,34,35)): ac._cam(*v); ac._render(T,700,600); I.append(ac._px(T))
        ac.write_png(f'{OUT}/close_{n}.png',np.concatenate(I,1))
    else:
        SD=256 if n=='Shop' else 192; SS=3; s=bpy.context.scene; s.render.engine='BLENDER_EEVEE'; s.eevee.taa_render_samples=48; s.render.film_transparent=True; s.view_settings.view_transform='Standard'
        w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.48,.54,.63,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.1
        az,el=radians(-35),radians(30); d=Vector((sin(az)*cos(el),-cos(az)*cos(el),sin(el))); q=d.to_track_quat('Z','Y')
        for a,e,p,c in((-5,48,5.5,(1,.96,.9)),(-190,14,4.5,(.24,.80,1)),(-80,25,1.6,(.7,.8,1))):
            l=bpy.data.lights.new('s','SUN'); l.energy=p; l.color=c; l.angle=.08; lo=bpy.data.objects.new('s',l); bpy.context.collection.objects.link(lo); a,e=radians(a),radians(e); lo.rotation_euler=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e))).to_track_quat('Z','Y').to_euler()
        bpy.context.view_layer.update(); X,Y=q@Vector((1,0,0)),q@Vector((0,1,0)); P=[o.matrix_world@v.co for v in o.data.vertices]; u=[p.dot(X) for p in P]; v=[p.dot(Y) for p in P]; hw,hh=(max(u)-min(u))/2,(max(v)-min(v))/2
        c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=2*max(hw,hh,hypot(hw,hh)*.82)/.88; co=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(co); s.camera=co; co.rotation_euler=q.to_euler(); co.location=X*(max(u)+min(u))/2+Y*(max(v)+min(v))/2+d*20
        s.render.image_settings.color_mode='RGBA'; ac._render(T,SD*SS,SD*SS); im=bpy.data.images.load(T); im.colorspace_settings.name='Non-Color'; im.alpha_mode='CHANNEL_PACKED'; g=np.empty((SD*SS)**2*4,np.float32); im.pixels.foreach_get(g); g=g.reshape(SD*SS,SD*SS,4); r=g[...,:3]*g[...,3:]+np.array((.03,.10,.125))*(1-g[...,3:])
        ac.write_png(f'{OUT}/'+('Shop' if n=='Shop' else 'b_'+n)+'.png',ac._u8(r.reshape(SD,SS,SD,SS,3).mean((1,3))))
if os.path.exists(T): os.remove(T)
