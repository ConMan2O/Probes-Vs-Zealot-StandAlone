"""crystal + rock role materials (registered with ac.CUSTOM)"""
import ac
L=ac.hexlin
def crystal(deep,mid,tip,edge,glow):
    deep,mid,tip,edge,glow=map(L,(deep,mid,tip,edge,glow))
    def f(N,c):
        co=c['co']; z=c['z']; up=N.n('ShaderNodeSeparateXYZ'); N.set(up.inputs[0],c['geo'].outputs['Normal'])
        streak=N.noise(N.vm('MULTIPLY',co,(16,16,2.2)),1.,4,.6); cloud=N.noise(co,7.,3,.5)
        v=N.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); N.set(v.inputs['Vector'],N.vm('MULTIPLY',co,(1,1,.45))); v.inputs['Scale'].default_value=9.; crack=N.ramp(v.outputs[0],.0,.05,1.,0.)
        # facets catch different depths of the interior: per-face shift + height gradient + inner clouds
        d=N.m('ADD',N.m('MULTIPLY',z,.72),N.m('ADD',N.m('MULTIPLY',N.m('SUBTRACT',c['frand'],.5),.42),N.m('MULTIPLY',N.m('SUBTRACT',cloud,.5),.7)))
        d=N.m('ADD',d,N.m('MULTIPLY',N.ramp(up.outputs[2],0.,.9),.28)); d=N.m('ADD',d,N.m('MULTIPLY',N.m('SUBTRACT',streak,.5),.42))
        col=N.mix(N.ramp(d,.0,.5),deep,mid); col=N.mix(N.ramp(d,.42,1.05),col,tip)
        rim=N.ramp(N.ao(.03,True),.42,.88,1.,0.); crk=N.m('MULTIPLY',crack,N.m('MULTIPLY',N.ramp(cloud,.45,.7),.55)); hot=N.m('MAXIMUM',rim,crk)
        col=N.mix(N.m('MULTIPLY',hot,.8),col,edge); foot=N.ramp(N.ao(.14),.15,.75)
        col=N.mix(1.,col,N.vm('SCALE',(1,1,1),scale=N.fmix(foot,.4,1.)),'MULTIPLY')
        heart=N.m('MULTIPLY',N.ramp(cloud,.38,.72),N.ramp(streak,.4,.7))      # light trapped inside
        e=N.m('ADD',N.m('MULTIPLY',heart,.24),N.m('ADD',.025,N.m('MULTIPLY',hot,.12))); e=N.m('ADD',e,N.m('MULTIPLY',N.ramp(d,.55,1.1),.07))
        return dict(color=col,metal=0.,rough=N.fmix(streak,.06,.2),emis=N.vm('SCALE',N.mix(.35,glow,col),scale=e),height=N.m('MULTIPLY',crk,-.6))
    return f
ac.CUSTOM['crystal_blue']=crystal('010b3a','0550d8','3cc4ff','d8fbff','18a8ff')
ac.CUSTOM['crystal_gold']=crystal('3a0e00','d86400','ffc02c','fff6c8','ff9a10')
_g=crystal('a03000','ff8a10','ffd860','fffbe0','ffb030')
def core(N,c):
    d=_g(N,c); d['emis']=N.vm('SCALE',d['color'],scale=.62); return d
ac.CUSTOM['core_gold']=core
_v=crystal('2a0878','7a30f0','b890ff','f4ecff','9a5cff')
def corev(N,c):
    d=_v(N,c); d['emis']=N.vm('SCALE',d['color'],scale=.7); return d
ac.CUSTOM['core_violet']=corev
ac.ROLES.setdefault('banner',('b8260e',0.,.7,'e07050',.25,.4,.1,None))
def lava(N,c):
    co=c['geo'].outputs['Position']; w=N.noise(co,5,4,.6)
    v=N.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); N.set(v.inputs['Vector'],N.vm('ADD',co,N.vm('SCALE',(1,1,1),scale=N.m('MULTIPLY',w,.35)))); v.inputs['Scale'].default_value=6.
    hot=N.ramp(N.m('ADD',v.outputs[0],N.m('MULTIPLY',w,.12)),.03,.2,1.,0.); crust=N.mix(N.ramp(w,.3,.7),L('3a0a02'),L('b02a04'))
    col=N.mix(hot,crust,N.mix(N.ramp(hot,.5,1.),L('ff5a08'),L('ffd070')))
    return dict(color=col,metal=0.,rough=.5,emis=N.vm('SCALE',col,scale=N.fmix(hot,.35,.95)),height=N.m('MULTIPLY',hot,-1.))
ac.CUSTOM['lava']=lava
def rock(N,c):
    co=c['geo'].outputs['Position']; a=N.noise(co,3.2,6,.62); b=N.noise(co,11,6,.68); f=N.noise(co,48,4,.7)
    s=N.n('ShaderNodeSeparateXYZ'); N.set(s.inputs[0],co); strata=N.noise(N.vm('MULTIPLY',co,(1.2,1.2,15)),1.,4,.6)
    v=N.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); N.set(v.inputs['Vector'],N.vm('ADD',co,N.vm('SCALE',(1,1,1),scale=N.m('MULTIPLY',b,.12)))); v.inputs['Scale'].default_value=4.2; cr=N.ramp(v.outputs[0],.0,.035,1.,0.)
    col=N.mix(N.ramp(a,.3,.7),L('232b38'),L('4d5868')); col=N.mix(N.m('MULTIPLY',N.ramp(strata,.45,.65),.45),col,L('6a6660')); col=N.mix(N.m('MULTIPLY',N.ramp(f,.55,.75),.35),col,L('8a93a0'))
    edge=N.ramp(N.m('ADD',N.ao(.05,True),N.m('MULTIPLY',N.m('SUBTRACT',b,.5),.6)),.35,.75,1.,0.); col=N.mix(N.m('MULTIPLY',edge,.6),col,L('9aa6b4'))
    up=N.n('ShaderNodeSeparateXYZ'); N.set(up.inputs[0],c['geo'].outputs['Normal']); dust=N.m('MULTIPLY',N.ramp(up.outputs[2],.55,.95),N.ramp(b,.35,.6)); col=N.mix(N.m('MULTIPLY',dust,.4),col,L('5d665c'))
    cav=N.ramp(N.ao(.2),.2,.8); col=N.mix(1.,col,N.vm('SCALE',(1,1,1),scale=N.fmix(cav,.3,1.05)),'MULTIPLY'); col=N.mix(N.m('MULTIPLY',cr,.7),col,L('0c0f15'))
    return dict(color=col,metal=.05,rough=N.fmix(f,.62,.9),height=N.m('ADD',N.m('MULTIPLY',b,1.4),N.m('ADD',N.m('MULTIPLY',f,.5),N.m('MULTIPLY',cr,-1.2))))
ac.CUSTOM['rock']=rock
