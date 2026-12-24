"""The Watcher: a hooded stone figure leaning on its sword, beside the shop. Fills a 3 x 3 cell block."""
from common import *
from buildings import asset,A,B
import ac
from calm import *
from props import V,rock,Small
import mats
L=mats.L
def stone(N,c):
    co=c['geo'].outputs['Position']; a=N.noise(co,1.3,6,.62); b=N.noise(co,6,6,.68); f=N.noise(co,30,4,.7)
    v=N.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); N.set(v.inputs['Vector'],N.vm('ADD',co,N.vm('SCALE',(1,1,1),scale=N.m('MULTIPLY',b,.3)))); v.inputs['Scale'].default_value=1.1; cr=N.m('MULTIPLY',N.ramp(v.outputs[0],.0,.016,1.,0.),N.ramp(a,.46,.56))
    streak=N.noise(N.vm('MULTIPLY',co,(9,9,.7)),1.,4,.6)
    col=N.mix(N.ramp(a,.3,.7),L('474a4c'),L('6d6e6b')); col=N.mix(N.m('MULTIPLY',N.ramp(f,.55,.78),.3),col,L('8c8b84')); col=N.mix(N.m('MULTIPLY',N.ramp(streak,.52,.72),.55),col,L('2a2c2e'))
    edge=N.ramp(N.m('ADD',N.ao(.10,True),N.m('MULTIPLY',N.m('SUBTRACT',b,.5),.6)),.35,.75,1.,0.); col=N.mix(N.m('MULTIPLY',edge,.6),col,L('9d9b92'))
    up=N.n('ShaderNodeSeparateXYZ'); N.set(up.inputs[0],c['geo'].outputs['Normal']); moss=N.m('MULTIPLY',N.ramp(up.outputs[2],.35,.9),N.ramp(a,.50,.62)); col=N.mix(N.m('MULTIPLY',moss,.55),col,L('3b4630'))
    cav=N.ramp(N.ao(.45),.15,.85); col=N.mix(1.,col,N.vm('SCALE',(1,1,1),scale=N.fmix(cav,.22,1.05)),'MULTIPLY'); col=N.mix(N.m('MULTIPLY',cr,.8),col,L('0c0d0e'))
    return dict(color=col,metal=.0,rough=N.fmix(f,.70,.95),height=N.m('ADD',N.m('MULTIPLY',b,1.2),N.m('ADD',N.m('MULTIPLY',f,.5),N.m('MULTIPLY',cr,-1.4))))
ac.CUSTOM['stone']=stone
def robe(k,rows,n=72,folds=11,cut=None):
    """cloth in rings: (z, rx, ry, y offset, fold depth, twist)"""
    P=[];F=[]
    for z,rx,ry,oy,d,tw in rows:
        for i in range(n):
            a=2*pi*i/n; w=1+d*(.62*cos(folds*a+tw)+.38*cos((folds-4)*a+1.7-tw*1.6)); P.append((rx*w*sin(a),oy-ry*w*cos(a),z))
    m=len(rows)
    for j in range(m-1):
        for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    F+=[tuple(range(n))[::-1],tuple((m-1)*n+i for i in range(n))]
    k.mesh("stone",R,P,F,detail=False)
@asset(kit=Small,kw=dict(scale=2.2,wear=.6,groove=.012),size=2048)
def Statue(k):
    # plinth: three worn steps, one corner fallen
    for w,z,h in((1.42,.14,.28),(1.20,.40,.24),(.98,.66,.28)): k.prism("stone",R,[(w,-w*.72),(w,w*.72),(w*.72,w),(-w*.72,w),(-w,w*.72),(-w,-w*.72),(-w*.72,-w),(w*.72,-w)],h,(0,0,z),bevel=.035,axis='Z',detail=False)
    for i in range(4):
        with k.group(rot=(0,0,90*i)): k.box("black_steel",R,(.92,.05,.15),(0,-.985,.66),bevel=.02,detail=False)
    k.box("l_amber",R,(.30,.02,.022),(0,-1.013,.66),bevel=0,detail=False)
    # robe, falling straight and pooling on the plinth
    robe(k,[(.78,.74,.66,.02,.10,0),(.86,.71,.62,.02,.12,.1),(1.15,.60,.52,.03,.11,.3),(1.7,.52,.44,.04,.085,.5),(2.25,.49,.40,.05,.05,.6),(2.6,.55,.40,.05,.02,.6),(2.95,.63,.40,.06,0,.6),(3.14,.52,.36,.05,0,.6),(3.26,.26,.27,.02,0,.6)])
    # mantle over the shoulders, open in front
    for z0,z1,r0,r1,g in((2.32,3.02,.80,.58,26),(2.72,3.20,.70,.40,18)):
        k.shell("stone",R,[(z0,r0,r0*.66,g,360-g,.05),((z0+z1)/2,(r0+r1)/2+.05,(r0+r1)/2*.68,g*.9,360-g*.9,.05),(z1,r1,r1*.74,g*.7,360-g*.7,.04)],.05,40)
    # sleeves and hands folded on the pommel
    for s in(1,-1):
        k.tube("stone",R,[(.50*s,.02,2.92),(.57*s,-.14,2.66),(.54*s,-.32,2.42),(.38*s,-.52,2.34),(.20*s,-.66,2.40)],.165,verts=16)
        with k.along((.30*s,-.58,2.36),(.09*s,-.73,2.46)): k.lathe("stone",R,[(0,-.08),(.15,-.08),(.19,.10),(.20,.20),(.16,.21),(0,.16)],verts=16,detail=False)
        k.box("stone",R,(.17,.15,.12),(.055*s,-.75,2.47+.03*s),(0,18*s,14*s),bevel=.035,detail=False)
    # hood: two shells around a dark hollow, with one thin line of light inside
    k.sphere("char",R,.23,(0,.02,3.46),scale=(.92,.92,1.15),seg=18)
    k.shell("stone",R,[(3.08,.36,.36,34,326,.04),(3.28,.33,.35,40,320,.02),(3.50,.32,.37,40,320,0),(3.70,.27,.35,34,326,-.01),(3.86,.17,.25,24,336,.03),(3.95,.05,.08,8,352,.10)],.055,36)
    k.box("l_amber",R,(.17,.02,.020),(0,-.200,3.49),bevel=0,detail=False)
    # sword, point down
    k.prism("steel_worn",R,[(0,-.075),(.115,0),(0,.075),(-.115,0)],1.42,(0,-.76,1.53),bevel=.004,axis='Z',detail=False)
    k.box("black_steel",R,(.62,.12,.10),(0,-.76,2.26),bevel=.03,detail=False); k.cyl("black_steel",R,.048,.30,(0,-.76,2.40),bevel=.01,verts=12,detail=False); k.sphere("black_steel",R,.085,(0,-.76,2.58),seg=12)
    for i,(x,y,s) in enumerate(((1.02,-1.06,.26),(1.24,-.74,.17),(.74,-1.24,.15),(-1.18,.98,.20))): rock(k,"stone",50+i,(x,y,.12),(s,s*.85,s*.7),2,10)
