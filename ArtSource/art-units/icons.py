"""Unit pictures for the command card, rendered from our own models. blender -b -P icons.py -- <out dir> name..."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import miner; from unit import *; import grim
import numpy as np
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; OUT=A[0]; NAMES=A[1:]; SIDE=256; SS=2; BACK=(.03,.10,.125)     # same backdrop as Editor/HudIcons.cs
# tier: paint, light
TIER={0:('3f7f88','18d8ff'),1:('8d9ba1','cfe6ee'),2:('2f9a5c','5dff9c'),3:('1aa0b8','35e0ff'),4:('2343cc','4f7bff'),5:('7a3fc0','b874ff'),6:('c25a1e','ff8a3a'),7:('c99a2c','ffd24a'),8:('b8284a','ff5577'),9:('cfe9ea','b9fff4')}
FBX={'constructor':('Constructor',-38,30),'car':('TransportCar',-40,30),'vehicle':('TransportTruck',-40,26),'train':('TransportTrain',-46,34),
     'merc':('MercLight',-28,14,.60),'merc1':('MercLight',-28,14,.60),'merc2':('MercLight',34,16,.60),'merc3':('MercHeavy',-26,14,.62),'merc4':('MercMech',-32,16)}      # 4th value: show only this top share of the model
hexl=ac.hexlin
def sun(n,az,el,e,c,ang=6):
    l=bpy.data.lights.new(n,'SUN'); l.energy=e; l.color=c; l.angle=radians(ang); o=bpy.data.objects.new(n,l); bpy.context.collection.objects.link(o)
    d=Vector((sin(radians(az))*cos(radians(el)),-cos(radians(az))*cos(radians(el)),sin(radians(el)))); o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
def load(n,clip=None):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'{ac.RES}/{n}.fbx'); m=ac.atlas(n); obs=[o for o in bpy.data.objects if o.type=='MESH']
    for o in obs:
        for i in range(len(o.data.materials)): o.data.materials[i]=m
    for o in bpy.data.objects:
        if not o.animation_data: continue
        act=next((x for x in bpy.data.actions if clip and x.name.endswith(clip)),None)
        if act and o.type=='ARMATURE': o.animation_data.action=act; bpy.context.scene.frame_set(1)
        else: o.animation_data_clear()
    return obs
def shoot(name):
    tier=int(name[5:]) if name[:5]=='miner' and name[5:] else 0
    if name.startswith('miner'):
        paint,light=TIER[tier]
        # the paint is tinted by tier (muted, so the machine stays dark); the small tier plates, brass and lamps carry the full colour
        mixc=lambda a,b,k:''.join('%02x'%round(int(a[i:i+2],16)*(1-k)+int(b[i:i+2],16)*k) for i in(0,2,4)); P=grim.PAINT
        for r,(c,k) in dict(rig=('44484a',.42),slate=('3f474e',.42),rig_dark=('262c31',.22),slate_dark=('262c31',.22),tier=(paint,0)).items(): P[r]=(mixc(c,paint,k),*P[r][1:])
        grim.METAL['brass']=(mixc(paint,light,.4),*grim.METAL['brass'][1:])
        for r in('lens_cyan','lamp_amber','glow_dim'): ac.GLOWS[r]=(light,'f4ffff')
        ac.GLOW=2.2
        obs=[miner.geo(tier>5)]; az,el=-40,46; rim=hexl(light)
    else: n,az,el,*top=FBX[name]; ac.GLOW=1.3; obs=load(n,'Idle' if name[:4]=='merc' else None); top=top[0] if top else 0; rim=(.14,.85,1.)
    if name[:4]=='merc' and name[4:]: tier=int(name[4:]); light='ffc24a'      # hired level: amber bars
    s=bpy.context.scene; ac.cycles(96); s.cycles.use_denoising=True; s.render.film_transparent=True; s.view_settings.view_transform='Standard'; s.cycles.max_bounces=5
    w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; N=ac._NT(w.node_tree); w.node_tree.nodes.clear(); tc=N.n('ShaderNodeTexCoord'); z=N.n('ShaderNodeSeparateXYZ'); N.set(z.inputs[0],tc.outputs['Generated'])
    b=N.n('ShaderNodeBackground'); N.set(b.inputs[0],N.mix(N.ramp(z.outputs[2],-.3,.9),(.02,.06,.08),(.62,.74,.86))); b.inputs[1].default_value=.75; o=N.n('ShaderNodeOutputWorld'); N.set(o.inputs[0],b.outputs[0])
    dark=name.startswith('miner'); sun('key',az-50 if dark else az+42,52,4.2 if dark else 4.4 if name=='constructor' or name[:4]=='merc' else 3.0,(1,.95,.88)); sun('rim',az+205,24,4.,rim,3); sun('rim2',az+140,16,2.4,(.14,.85,1.),3); sun('fill',az+55 if dark else az-55,18,.9,(.55,.78,1))
    # orthographic 3/4 view, fitted to the silhouette
    a,e=radians(az),radians(el); d=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e))); q=d.to_track_quat('Z','Y'); X,Y=q@Vector((1,0,0)),q@Vector((0,1,0)); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); P=[]
    for ob in obs:
        ev=ob.evaluated_get(dg); P+=[ev.matrix_world@v.co for v in ev.to_mesh().vertices]
    if not name.startswith('miner') and top:       # head-and-shoulders crop: frame the body, let long guns run out of the picture
        zt=max(p.z for p in P if abs(p.x)<.22 and abs(p.y)<.25); P=[p for p in P if zt*(1-top)<p.z<=zt and abs(p.x)<.36 and abs(p.y)<.30]
    u=[p.dot(X) for p in P]; v=[p.dot(Y) for p in P]; W,H=max(u)-min(u),max(v)-min(v); size=max(W/.93,H/(.78 if tier else .90))
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=size; co=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(co); s.camera=co; co.rotation_euler=q.to_euler(); c.clip_end=100
    co.location=X*(max(u)+min(u))/2+Y*((max(v)+min(v))/2-(.070*size if tier else 0))+d*30
    n=SIDE*SS; s.render.resolution_x=s.render.resolution_y=n; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; t=f'{OUT}/{name}.tmp.png'; s.render.filepath=t; bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(t); im.colorspace_settings.name='Non-Color'; im.alpha_mode='CHANNEL_PACKED'; g=np.empty(n*n*4,np.float32); im.pixels.foreach_get(g); g=g.reshape(n,n,4); os.remove(t); al=g[...,3:]
    yy,xx=np.mgrid[0:n,0:n]/n; glow=np.exp(-(((xx-.5)/.36)**2+((yy-.52)/.30)**2))[...,None]
    bg=np.array(BACK)*(1+.45*glow); r=g[...,:3]*al+bg*(1-al)
    if tier:                          # tier mark: a short row of bars under the model
        k=tier if tier<6 else tier-5; bw,gap,bh=.080,.030,.050; x0=.5-(k*bw+(k-1)*gap)/2; col=np.array([int(light[i:i+2],16)/255 for i in(0,2,4)]); y0=.045
        for i in range(k):            # tiers 6-9 wear diamonds, so their count is not read as tiers 1-4
            if tier>5: l=.5+(i-(k-1)/2)*.105; e=(.043-np.abs(xx-l)-np.abs(yy-y0-.028))*.707
            else: sk=(yy-y0)*.35; l=x0+i*(bw+gap); e=np.minimum(np.minimum(xx-sk-l,l+bw-xx+sk),np.minimum(yy-y0,y0+bh-yy))
            inn=np.clip(e*n+.5,0,1)[...,None]; out=np.clip((e+.009)*n+.5,0,1)[...,None]
            r=r*(1-.75*out)+np.array((.01,.03,.04))*.75*out; r=r*(1-inn)+col*inn
    r=r.reshape(SIDE,SS,SIDE,SS,3).mean((1,3)); ac.write_png(f'{OUT}/{name}.png',ac._u8(r)); print('ICON',name,round(W,2),round(H,2))
for q in NAMES:
    T=(ac.ROLES,ac.GLOWS,grim.PAINT,grim.METAL); keep=[dict(t) for t in T]; shoot(q)
    for t,k in zip(T,keep): t.clear(); t.update(k)
