"""Workers, vehicles and hired guns from the game's own models on the common stage.  bl.sh units.py <out dir> [names...|all]"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from stage import *
import stage
TIER={0:('','18c0ff'),1:('9fb0ba','cfe6ee'),2:('28b060','3dff8a'),3:('18b0cc','28e0ff'),4:('2a50e0','4a78ff'),5:('8440d8','a85cff'),6:('d8601a','ff7a20'),7:('dca828','ffc832'),8:('cc2a50','ff4068'),9:('e4f8fa','c8fff6')}
# model, clip, turn, tilt, picture size, looks at (x,z), rim
U={'constructor':('Constructor','Idle',-34,20,1.22,(0,0),CYAN),'car':('TransportCar','Idle',-38,22,1.75,(0,0),CYAN),'vehicle':('TransportTruck','Idle',-38,18,1.95,(0,0),CYAN),'train':('TransportTrain','Idle',-44,24,2.6,(0,0),CYAN),
   'merc':('MercLight','Idle',-26,8,.66,(0,.24),GOLD),'merc1':('MercLight','Idle',-26,8,.66,(0,.22),GOLD),'merc2':('MercLight','Idle',30,8,.66,(0,.22),GOLD),'merc3':('MercHeavy','Idle',-24,8,.72,(0,.20),GOLD),'merc4':('MercMech','Idle',-30,12,1.45,(0,0),GOLD)}
for i in range(10):U['miner'+(str(i) if i else '')]=('MinerElite' if i>5 else 'Miner','Idle',-38,34,1.62,(0,0),TIER[i][1])
def tint(m,col):
    """Paint over the light parts of the atlas, so a tier is known by its hull and not only by the mark below."""
    if not col:return m
    m=m.copy();n=m.node_tree;p=next(q for q in n.nodes if q.type=='BSDF_PRINCIPLED');s=p.inputs['Base Color'].links[0].from_socket;x=n.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='COLOR';x.inputs[0].default_value=.72;x.inputs[7].default_value=lin(col);n.links.new(s,x.inputs[6]);g=n.nodes.new('ShaderNodeGamma');g.inputs[1].default_value=.80;n.links.new(x.outputs[2],g.inputs[0]);n.links.new(g.outputs[0],p.inputs['Base Color']);return m
def marks(path,k,col,dia):
    """Tier marks burnt into the lower edge: bars, or diamonds for the upper four miners."""
    im=bpy.data.images.load(path);n=im.size[0];im.colorspace_settings.name='Non-Color';a=np.empty(n*n*4,np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im);r=a.reshape(n,n,4)[...,:3].copy();y,x=(np.mgrid[0:n,0:n]+.5)/n;c=np.array([int(col[i:i+2],16)/255 for i in(0,2,4)]);bw,gap,h=.115,.035,.070;y0=.075
    r*=(1-.55*np.clip((.21-y)/.10,0,1))[...,None]
    for i in range(k):
        if dia:l=.5+(i-(k-1)/2)*.17;e=(.064-abs(x-l)-abs(y-y0-.035))*.707
        else:sk=(y-y0)*.4;l=.5-(k*bw+(k-1)*gap)/2+i*(bw+gap);e=np.minimum(np.minimum(x-sk-l,l+bw-x+sk),np.minimum(y-y0,y0+h-y))
        gl=np.exp(np.minimum(e,0)*34)[...,None]*.45;r=r+gl*c*(1-r);o=np.clip((e+.012)*n+.5,0,1)[...,None];r=r*(1-.8*o);q=np.clip(e*n+.5,0,1)[...,None];r=r*(1-q)+(c*(.75+.45*((y-y0)/h))[...,None]).clip(0,1)*q
    save(path,r[::-1])
if __name__=='__main__':
    A=sys.argv[sys.argv.index('--')+1:];out=A[0];os.makedirs(out,exist_ok=True);setup()
    for n,(mo,cl,az,el,size,(tx,tz),rim) in U.items():
        if not(len(A)<2 or 'all' in A or n in A):continue
        k=int(n[-1]) if n[-1].isdigit() else 0;mine=n.startswith('miner')
        def make():
            aim(size*(1.10 if k else 1),el,0,(tx,0,tz-(.06*size if k else 0)));m=model(mo,cl).materials[0];show(mo,at(rz=az),tint(m,TIER[k][0]) if mine else None,cl,height=1 if not mine else .8);lamp((-1.4,-4,2.4),420,'fff4e6',1.2)
        try:
            render(n,make,rim,out,deep='1a6f8c' if rim==CYAN else '6a5030' if rim==GOLD else rim,glow=.8)
            if k:marks(os.path.join(out,n+'.png'),k-5 if mine and k>5 else k,rim if mine else 'ffc24a',mine and k>5)
        except Exception as e:import traceback;traceback.print_exc();print('FAILED',n,e)
    print('done')
