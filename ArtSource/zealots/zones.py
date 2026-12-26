"""Zone map of a Zealot for its chromas: which part of the texture is main armour (R), second armour (G), cloth (B) and trim (A).
python zones.py <game folder with id.npz and ids.json> <Name> <Tex folder>      Prints the middle brightness of every zone for Skins.cs.
Needs numpy; the picture is read through Blender: blender -b --factory-startup -P zones.py -- <the same three>"""
import sys,os,json,re,numpy as np,bpy
g,name,tex=sys.argv[sys.argv.index('--')+1:][:3]
ZONES={'Harrow':(r'black|steel2|^blade$|carbon',r'bone|quill',r'cloth|cape|leather|fray',r'bronze'),'Anvil':(r'olive|^gun$',r'gun2|coal|burnt|steel|dull|^blade$',r'leather',r'bronze'),
 'Oni':(r'^gun|thigh|iron|steel|^shik$|horn|mech|soot',r'^lame|mask|^slat|saya|redcut',r'wool|leather|hide',r'silk|bronz|rope|brz|buck|band|agedb|capered|hem|gripwrap')}[name]
ids=json.load(open(g+'/ids.json'));I=np.load(g+'/id.npz')['i'][::1];n=I.shape[0]
i=bpy.data.images.load(f'{tex}/Hunter_{name}_BaseColor.png');i.colorspace_settings.name='Non-Color';a=np.empty(i.size[0]*i.size[1]*4,'f');i.pixels.foreach_get(a);a=a.reshape(i.size[1],i.size[0],4)[...,:3]
if I.shape[0]!=a.shape[0]:raise SystemExit('sizes differ')
lin=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);lum=lin@np.array([.2126,.7152,.0722]);out=np.zeros((n,n,4),'f');mids=[]
for z,pat in enumerate(ZONES):
    use=[k for k in ids if re.search(pat,k)];q=np.isin(I,[ids[k] for k in use]);out[...,z]=q;mids.append(round(float(np.median(lum[q])),4) if q.any() else 0);print('zone',z,use,round(float(q.mean()),3),mids[-1])
hold=(I>0).astype('f');half=lambda x:x.reshape(x.shape[0]//2,2,x.shape[1]//2,2,-1).mean((1,3))
while out.shape[0]>1024:out,hold=half(out*1.0),half(hold[...,None])[...,0]
# colours run over the gaps between the islands, so no seam shows from afar
out=np.where(hold[...,None]>.01,out/np.maximum(hold,.01)[...,None],0);
for _ in range(10):
    w=sum(np.roll(hold,s,x) for s in(-1,1) for x in(0,1));f=sum(np.roll(out*hold[...,None],s,x) for s in(-1,1) for x in(0,1))/np.maximum(w,1e-6)[...,None];new=(hold<=.01)&(w>.01);out[new]=f[new];hold[new]=1
o=bpy.data.images.new('z',1024,1024,alpha=True);o.alpha_mode='CHANNEL_PACKED';o.colorspace_settings.name='Non-Color';o.pixels.foreach_set(np.clip(out,0,1).astype('f').ravel());o.filepath_raw=f'{tex}/Hunter_{name}_Zones.png';o.file_format='PNG';o.save();print('MIDS',name,mids)
